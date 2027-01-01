# -*- coding: ascii -*-
# ---------------- GEMEINSAM_AUTO_V1 (24.12.2026, doku BAU_2026-12-104 Stufe 4): der Rahmen fuer evcc aus der gemeinsamen Rechnung ----------------
# evcc fuehrt Wallboxen, Lademodus, Ladeziele und Ladeplaene (Betreiber 19.12.2026). Es plant aber nur bis zum naechsten Ziel und laedt unter dem Mindeststand sofort, auch in der teuersten
# Stunde. Hier rechnet der Plan die Autos ueber sieben Tage mit: was sie an Fahrten verbrauchen (aus ihren Ladestaenden gelernt), wann sie da sind, ihre Ziele aus evcc, Sonne, Preise und
# Hausakku. Ergebnis je Ladepunkt: lohnt es sich, JETZT aus dem Netz vorzuladen? Dann bekommt evcc eine Preisgrenze (smartCostLimit), sonst gilt der Wert des Menschen. Das Ladelimit in evcc
# bleibt die Obergrenze, der Modus Aus bleibt aus, und weniger als evcc von selbst laedt die App nie.
#   gem_auto_planen(E, out)     aus halten_und_laden() (vt_04), zuerst: E['_gem_auto'] und, wenn neu geladen wird, der Plan mit dieser Ladung
#   gem_auto_zusatz(E)          fuer rahmen_absicht() (vt_08): {Nummer des Ladepunkts: {wort, eur}} -- laden | nicht | egal; ob evcc einen neuen Wert bekommt, entscheidet der Treiber
#   ga_merken(E, jetzt)         nur ein scharfer Lauf: Fahrten merken (~/verteiler/fahrten.json)
# Nur mit Steller eigen am Stellweg evcc_rahmen. Ohne ihn, ohne Loeser, ohne Ladestand des Autos oder mit zu wenig Fahrten bleibt der Plan Zahl fuer Zahl der heutige (Grund in E['_gem_auto']).
# Gemessen (17 Wochen, Haus ohne Waermepumpe, ein Auto): Vorfahrt des Hausakkus (prioritySoc) aus derselben Rechnung brachte nichts, Hilfe aus dem Hausakku (bufferSoc) 0,1 bis 0,2 EUR je Woche
# bei bis zu 26 Wechseln -- beides darum nicht gebaut.
# Rueckweg: sed -i 's/^GEMEINSAM_AUTO = True/GEMEINSAM_AUTO = False/' in diesem Teil.
GEMEINSAM_AUTO = True
GA_ZEIT_S = 15.0            # laenger rechnet der Loeser nie (GA_RESTZEIT_V1: sonst so lange, wie die gemeinsame Zeit es zulaesst; ein schneller Rechner ist nach einer Sekunde fertig). Reicht die gemeinsame Zeit (GEM_FRIST_V1, vt_12) fuer die zweite Suche nicht, kommt keine neue Preisgrenze dazu
GA_ZEIT_MIN_S = 1.0         # mit weniger faengt er nicht an: evcc behaelt, was dort steht
GA_VOLL_S = 1.5            # je Rechnung fuers Auto mit 'Mit min. laden' (AUTO_IMMER_V1), bis zu viermal je Ladepunkt; ist mehr Zeit uebrig, entsprechend mehr
GA_KEINE_ZEIT = 'keine Zeit zum Nachrechnen'
GA_ENG = 'es passt gerade nicht unter die Grenze am Hausanschluss'
AUTO_VORSCHAU = True        # AUTO_VORSCHAU_V1 (24.12.2026): der Hausplan kennt die Fahrten der Autos. Vorher blieb jedes bis zum Ladelimit stecken und unsere eigene Preisgrenze stehen; der Hausakku hob Strom fuer ein Auto auf, das am Morgen fort war. Rueckweg: False
GA_GLEICH_CT = 0.01        # GA_OHNE_AUFSCHLAG_V1 (29.12.2026): naeher beieinander sind zwei Preise fuer den Loeser gleich; dann faengt kein Auto an und keins hoert auf. Vorher musste Vorladen 0,5 ct bringen
GA_TAUSCH_CT = 1.0         # passt unter die Grenze am Hausanschluss nur ein Auto: um so viel mehr muss dem anderen der Strom wert sein, bevor getauscht wird (sonst laden zwei gleiche abwechselnd)
GA_ETA = 0.85              # so rechnet evcc (soc.ChargeEfficiency)
GA_FEHLT_CT = 60.0         # je kWh, die einem Auto zum Ziel fehlt: teurer als jeder Strom
GA_RUHE_VIERTEL = 8        # so lange nach der Ankunft darf es unter dem Mindeststand stehen: evcc laedt es dann sofort, das kostet den Preis dieser Stunde
GA_AB_TAGE = 7             # so viele Tage muss die App die Fahrten kennen
GA_TAGE = 42               # so weit schaut sie zurueck
GA_WOCHENTAG = True        # GA_WOCHENTAG_V1 (24.12.2026): die Fahrten je Wochentag statt nur Werktag/Wochenende. Homeoffice am Dienstag heisst: Auto steht mittags in der Sonne. Rueckweg: False
GA_JE_TAG = 2              # so viele gleiche Wochentage muss die App gesehen haben, vorher gilt Werktag/Wochenende
GA_ZIELE_MERKEN = True     # LADEZIEL_KOSTEN_V1 (24.12.2026): welche Ladeziele evcc wann hatte, damit die App nachts rechnen kann, was sie gekostet haben. Rueckweg: False
GA_WETTER = True           # GA_WETTER_V1 (24.12.2026, Betreiber: ein Elektroauto braucht im Winter deutlich mehr): die Fahrten nach der Aussentemperatur, RECHERCHE_2026-12-77. Rueckweg: False
GA_KALT = 0.018            # je Grad unter 20 so viel mehr als bei 20 Grad: 0 Grad = 36 % mehr. Gemessen: Alltag Winter gegen Sommer 25 bis 31 %, 100 km bei 0 Grad 21 bis 30 % (ADAC), 23 km bei -7 Grad 38 bis 107 % (Green NCAP)
GA_HEISS = 0.01            # je Grad ueber 25 (Klimaanlage): bei 35 Grad etwa 10 bis 15 % (US-Energieministerium)
GA_ZUG = 2.0               # so viele Tage zaehlt der Schnitt von Werktag/Wochenende im Verbrauch des einzelnen Wochentags mit: eine Ausnahme macht noch keine Gewohnheit
GA_KLAR = True             # GA_KLAR_V1 (24.12.2026): eigens zaehlt ein Wochentag nur, wenn er sich klar von den uebrigen unterscheidet: das Auto steht da, die Uhrzeit oder der Verbrauch ist anders. Sonst rechnete der Plan mit sechs Fahrten statt mit dreissig. Rueckweg: False
GA_KLAR_H, GA_KLAR_ANTEIL = 1.0, 0.25   # so viele Stunden, so viel vom Verbrauch der uebrigen Tage gilt noch als gleich (beim Verbrauch auch, was in der Streuung liegt)
GA_MEIST = 0.5             # ab diesem Anteil gilt das Auto an diesem Wochentag als unterwegs; darunter steht es da, die Fahrt zaehlt mit ihrem Schnitt trotzdem
GA_VORRAT = 2.0            # hoechstens die Fahrten so vieler Zeitraeume (je sieben Tage) auf Vorrat
GA_MIN_KWH = 0.5           # kleinere Unterschiede im Ladestand sind keine Fahrt
GA_NACHTRAG_MIN = 90.0     # so lange nach dem Anstecken darf der Ladestand noch nach unten berichtigt werden (evcc fragt das Auto nicht sofort)
_GA_FASSUNG = 'FAHRTEN_V1'
_GA_DATEI = None           # None = ~/verteiler/fahrten.json; der Selbsttest setzt einen eigenen Pfad


def ga_ziele(v, jetzt, tage=8):
    """die Ladeziele eines Fahrzeugs aus evcc (plan, repeatingPlans) -> [(Zeitpunkt, Prozent)] der naechsten Tage. Ein kaputter Eintrag nimmt nur sich selbst weg."""
    Z = []; pl = v.get('plan')
    for r in [dict(pl, einmal=True) if isinstance(pl, dict) else None] + (v['repeatingPlans'] if isinstance(v.get('repeatingPlans'), list) else []):
        try:
            if not isinstance(r, dict) or not _auto_zahl(r.get('soc')): continue
            if r.get('einmal'): Z.append((parse_iso(r['time']).astimezone(TZ), float(r['soc'])))
            elif r.get('active') is True:
                h, m = [int(x) for x in str(r.get('time')).split(':')[:2]]; z = ZoneInfo(str(r['tz'])) if r.get('tz') else TZ
                for t in range(tage + 1):
                    d = (jetzt.astimezone(z) + dt.timedelta(days=t)).replace(hour=h, minute=m, second=0, microsecond=0)
                    if (d.weekday() + 1) % 7 in (r.get('weekdays') or []): Z.append((d.astimezone(TZ), float(r['soc'])))   # evcc: 0 = Sonntag
        except Exception:
            continue
    return sorted(z for z in Z if z[0] > jetzt)


def ga_lesen(j, jetzt, aus=False):
    """aus: nur die abgewaehlten Ladepunkte (LADEPUNKT_WAHL_V1, fuer die Fahrten). evcc /api/state -> [je Auto-Ladepunkt: nr, titel, ladung (wie V29), min_soc, ziele, plan_an, preis_eur]. Wirft nie; Unlesbares fehlt."""
    try:
        j = j.get('result', j) if isinstance(j, dict) else {}; vs = j.get('vehicles') or {}; o = []
        if isinstance(vs, list): vs = {str(v.get('name')): v for v in vs if isinstance(v, dict)}
        for k, lp in enumerate(j.get('loadpoints') or []):
            if not (isinstance(lp, dict) and lp.get('esAus') if aus else lp_auto(lp)): continue
            A = auto_ladung_lesen(j, None, lp); v = vs.get(A.get('fahrzeug')) if A.get('fahrzeug') else None; v = v if isinstance(v, dict) else {}
            alle = {} if A.get('angesteckt') else {str(n_): ga_ziele(x, jetzt) for n_, x in vs.items() if isinstance(x, dict)}; ist = (_auto_zahl(lp.get('chargePower')) or 0.0) / 1000.0; gr = A.get('preisgrenze')
            voll = A.get('modus') == 'now' or bool(lp.get('planActive')) or gr is not None and _auto_zahl(j.get('tariffGrid')) is not None and j['tariffGrid'] <= gr   # nur dann laedt evcc mit allem, was geht
            o.append({'belegt': isinstance(lp.get('esGeraet'), dict), 'alle_ziele': alle, 'voll_kw': ist if voll and A.get('laedt') and ist >= 1.0 else None, 'nr': k + 1, 'titel': str(lp.get('title') or 'Ladepunkt %d' % (k + 1))[:40], 'ladung': A, 'min_soc': A.get('min_soc') or 0.0, 'auto': str(v.get('title') or '')[:40], 'ziele': ga_ziele(v, jetzt), 'einmal': ga_ziele({'plan': v.get('plan')}, jetzt),
                      'plan_an': bool(lp.get('planActive')), 'preis_eur': _auto_zahl(j.get('tariffGrid')) if j.get('smartCostAvailable') is True and j.get('smartCostType') != 'co2' else None})
        return o
    except Exception:
        return []


# ---- FAHRTAG_V1, ERWARTET_V1, LADE_KW_V1 (27.12.2026, doku BAU_2026-12-113)
# FAHRTAG_V1: sagt ein Signal aus Home Assistant, ob das Auto an einem Tag gebraucht wird (Wecker, Kalender, Arbeitstag, Schalter), gilt es vor dem Gelernten; ohne Signal bleibt alles, wie es war.
#   Der Auftrag an den Treiber (Ladeplaene in evcc aussetzen und ergaenzen) steht in ~/verteiler/fahrplan.json, in der Absicht nur ein Ja: Autos und Fahrtage stehen in keinem Protokoll.
# ERWARTET_V1: ein Auto, das gerade unterwegs ist, zaehlt mit seiner ueblichen Rueckkehr, seiner ueblichen Fahrt und den Ladezielen aus evcc im Plan. Kommt es GA_SPAET_H spaeter immer noch nicht, zaehlt es nicht mehr.
# LADE_KW_V1: die Ladeleistung ist die gemessene, nicht Hoechststrom mal Phasen: viele Autos laden weniger, als die Wallbox kann.
ERWARTET = True            # Rueckweg: False
GA_SPAET_H = 2.0
GA_KW_MESSWERTE, GA_KW_AB = 8, 3   # so viele Messungen merkt sie sich, so viele braucht sie
GA_KW_SOC = 80.0           # darueber regelt das Auto selbst herunter: das ist nicht seine Ladeleistung


def ga_signal(E, jetzt):
    """FAHRTAG_V1: fahrtag.json (Motor) -> E['_ga_signal'] {Auto: {tage, um}}, E['_ga_anpassen']. Wirft nie."""
    try:
        from basis import fahrplan as fp
        d = fp.lesen(os.path.join(_gt_motor_ordner(), fp.DATEI)); E['_ga_roh'] = d; E['_ga_signal'] = fp.tage(d, jetzt); E['_ga_anpassen'] = bool(E['_ga_signal']) and fp.anpassen(d)
    except Exception:
        E['_ga_roh'] = {}; E['_ga_signal'] = {}; E['_ga_anpassen'] = False


def ga_auftrag(E, jetzt, ordner=None):
    """FAHRTAG_V1: nur ein scharfer Lauf: ~/verteiler/fahrplan.json fuer den Treiber. Ohne Signal nur, wenn dort noch eins steht. -> Text. Wirft nie."""
    try:
        from basis import fahrplan as fp
        p = os.path.join(ordner or os.path.join(HOME, 'verteiler'), fp.AUFTRAG); D = E.get('_ga_fahrten') or ({} if lern_aus('alles') else ga_fahrten())
        if not E.get('_ga_signal') and not fp.lesen(p).get('autos'): return 'Fahrtage: kein Signal'
        def ab(k, tag):
            m = ga_muster(D.get(k) or {}, jetzt); f = _ga_tag(dict(m, signal={tag: True}), dt.date.fromisoformat(tag)) if m else None
            return f[1] if f else None
        a = fp.auftrag(E.get('_ga_roh') or {}, jetzt, ab)
        with open(p + '.neu', 'w', encoding='ascii') as fh: json.dump(a, fh, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(p + '.neu', p); return 'Fahrtage: %d Autos' % len(a['autos'])
    except Exception as e:
        return ('Fahrtage FEHLER: %s' % type(e).__name__)


def ga_kw(E):
    """LADE_KW_V1: in jeder gelesenen Ladung die Hoechstleistung der Wallbox durch die gemessene des Autos ersetzen, wo sie kleiner ist. Wirft nie."""
    try:
        D = E['_ga_fahrten'] = E.get('_ga_fahrten') or ({} if lern_aus('alles') else ga_fahrten())
        for A in [E.get('auto_ladung') or {}] + [l['ladung'] for l in E.get('evcc_autos') or ()] + [x['ladung'] for x in E.get('ladepunkte') or ()] + [l['ladung'] for l in E.get('_ga_aus') or ()]:
            p = A.get('p_box_kw') or A.get('p_max_kw'); M = ((D.get(A.get('fahrzeug')) or {}).get('kw') or {}).get('%.1f' % p) or [] if p else []
            if len(M) >= GA_KW_AB: A['p_box_kw'] = p; A['p_max_kw'] = min(p, max(A.get('p_min_kw') or 0.0, round(sorted(M)[len(M) // 2], 2)))
    except Exception:
        pass


def _ga_tag(m, d, je=None):
    """FAHRTAG_V1: was das Auto am Tag d tut -> (kWh, Abfahrt, Ankunft, Anteil) oder None. Das Signal geht vor; faehrt es an einem sonst freien Tag, gilt seine uebliche Fahrt. Rein."""
    w = d.weekday(); f = (je or m.get('tage') or {i: m[i >= 5] and m[i >= 5] + (1.0,) for i in range(7)})[w]; s = (m.get('signal') or {}).get(d.isoformat())
    if s is None: return f
    if s is False: return None
    f = f or next((x + (1.0,) for x in (m[w >= 5], m[w < 5]) if x), None)
    return f and (f[0] / max(0.25, f[3]), f[1], f[2], 1.0)


def ga_urlaub(E, jetzt):
    """URLAUB_AUTO_V1 (31.12.2026, Echtfall zweites Haus: Urlaub eingetragen, das Auto stand trotzdem fuer den naechsten Mittag im Plan) -> (von, bis) der Abwesenheit oder None. Wirft nie."""
    try: w = _gt_weg(E, jetzt)
    except Exception: return None
    return (w['von'], w['bis']) if w else None


def ga_steht(u, jetzt, m=None):
    """URLAUB_AUTO_V1: ein Auto, das waehrend der Abwesenheit steckt, ist dageblieben: es faehrt bis zur Rueckkehr nicht -> {Tag: False} wie ein Signal (FAHRTAG_V1). Vor der Abreise {}: ob es mitfaehrt, weiss niemand. Der Tag der Rueckkehr gilt wie immer, wenn die uebliche Abfahrt (m: ga_muster) erst danach liegt. Rein."""
    if not u or not u[0] <= jetzt < u[1]: return {}
    a, b = u[0].astimezone(TZ).date(), u[1].astimezone(TZ).date()
    f = m and _ga_tag(m, b); x = u[1].astimezone(TZ); n = (b - a).days + (0 if f and f[1] >= x.hour + x.minute / 60.0 else 1)
    return {(a + dt.timedelta(days=i)).isoformat(): False for i in range(n)}


def ga_erwartet(l, D, S, jetzt, q0, preis, W=None, urlaub=None):
    """ERWARTET_V1: ein freier Ladepunkt, dessen Auto unterwegs ist -> die Vorschau fuer auto_profil (vt_02) mit 'erwartet' (so steckt es nach der Rueckkehr) oder None. urlaub: ga_urlaub(). Rein."""
    A = l['ladung']; pm = A.get('p_max_kw')
    if not (ERWARTET and AUTO_VORSCHAU) or l.get('belegt') or A.get('angesteckt') or A.get('modus') not in AUTO_MODI_PV + ('now',) or not pm or not A.get('p_min_kw'): return None
    K = [(v['weg'], k) for k, v in D.items() if v.get('lp') == l['nr'] and v.get('steckt') is False and v.get('weg') and v.get('soc') and (v.get('evcc') or {}).get('kap') and (v['evcc'].get('grenze') or 0) > 0]
    if not K: return None
    k = max(K, key=lambda x: parse_iso(x[0]))[1]; v = D[k]; m = ga_muster(v, jetzt, W)
    if m is None: return None
    m['signal'] = (S.get(k) or {}).get('tage') or {}; weg = parse_iso(v['weg']).astimezone(TZ); f = _ga_tag(dict(m, signal={}), weg.date()) or _ga_tag(dict(m, signal={weg.date().isoformat(): True}), weg.date())
    if not f: return None
    an = dt.datetime.combine(weg.date(), dt.time(0), TZ) + dt.timedelta(hours=f[2])
    if an <= weg or (jetzt - an).total_seconds() > GA_SPAET_H * 3600.0: return None
    if urlaub and urlaub[0] <= an < urlaub[1]: return None   # URLAUB_AUTO_V1: verreist, es kommt heute nicht zur ueblichen Zeit heim
    i0 = max(1, int(math.ceil((an - q0).total_seconds() / 900.0)))
    if i0 >= N: return None
    kap = v['evcc']['kap']; ziel = float(v['evcc']['grenze']); kwh = f[0] / (f[3] if f[3] >= 0.25 else 1.0) * (_ga_mehr(_ga_grad(W, weg)) if W else 1.0); soc = max(5.0, min(ziel, v['soc'] - 100.0 * kwh / kap)); mn = min(float(v['evcc'].get('min') or 0.0), ziel)
    M = (v.get('kw') or {}).get('%.1f' % pm) or []; pm = min(pm, max(A['p_min_kw'], sorted(M)[len(M) // 2])) if len(M) >= GA_KW_AB else pm
    da, w = _ga_da(m, q0 + dt.timedelta(minutes=15 * i0), N - i0, True, W); da = [False] * i0 + da; w = [0.0] * i0 + w; plan = [0.0] * N
    for t, z in (l.get('alle_ziele') or {}).get(k) or ():   # evcc laedt bis zum Ladeziel in den billigsten Vierteln, bei gleichem Preis spaet
        i1 = min(N, int((t - q0).total_seconds() // 900))
        if i1 <= i0: continue   # schon vor der Rueckkehr
        if any(w[i0:i1]): break
        fehlt = max(0.0, min(z, 100.0) - soc) / 100.0 * kap / GA_ETA - sum(plan)
        for i in sorted(range(i0, i1), key=lambda i: (preis[i], -i)):
            x = max(0.0, min(fehlt, pm * DT_H - plan[i])); plan[i] += x; fehlt -= x
    return dict(da=da, weg=[x / GA_ETA for x in w], ueber_min=max(0.0, ziel - mn) / 100.0 * kap / GA_ETA, grenze=A.get('preisgrenze'), kwh=plan,
                erwartet=dict(status='OK: erwartet', angesteckt=True, rest_kwh=(ziel - soc) / 100.0 * kap / GA_ETA, soc=soc, ziel=ziel, min_soc=mn, kap_kwh=kap, p_max_kw=pm, p_min_kw=min(pm, A['p_min_kw']), ladeplan=None, plan_von=None, plan_bis=None))


# ---- Fahrten lernen
def ga_datei():
    return _GA_DATEI or os.path.join(HOME, 'verteiler', 'fahrten.json')


def ga_fahrten():
    """-> {Fahrzeug: {seit, steckt, lp, soc, weg, fahrten: [{ab, an, kwh}], ziele: {Zeitpunkt: [Prozent, 1 taeglich | 0 einmal]}, evcc: {kap, kw, min, grenze, akku, titel}}} ({} fehlt/kaputt/fremd). Wirft nie."""
    try:
        with open(ga_datei(), encoding='utf-8') as fh:
            j = json.load(fh)
        from basis import fahrplan as fp
        kein = fp.kein_auto(os.path.dirname(ga_datei()))   # KEIN_AUTO_V1: ein Planlauf, der beim Ankreuzen schon lief, kann es noch einmal eingetragen haben
        return {str(k): dict(v, fahrten=[x for x in v.get('fahrten') or [] if _ga_heil(x)], ziele=_ga_ziele_heil(v.get('ziele')), **({'kw': _ga_kw_heil(v['kw'])} if 'kw' in v else {})) for k, v in j['autos'].items() if k not in kein and _ga_heil(v, True)} if j.get('fassung') == _GA_FASSUNG else {}
    except Exception:
        return {}


def _ga_kw_heil(K):
    """gemessene Ladeleistungen: nur lesbare Listen und Zahlen"""
    return {x: [z for z in map(_auto_zahl, m) if z is not None] for x, m in K.items() if isinstance(m, list)} if isinstance(K, dict) else {}


def _ga_ziele_heil(z):
    """nur lesbare Ladeziele: ein kaputtes darf das Merken der Fahrten nicht anhalten"""
    o = {}
    for k, x in z.items() if isinstance(z, dict) else ():
        try: parse_iso(k); o[k] = [float(x[0]), int(x[1])]
        except Exception: pass
    return o


def _ga_heil(x, auto=False):
    """ist der Eintrag lesbar? auto: das Auto selbst, sonst eine Fahrt. Ein kaputter nimmt nur sich selbst weg."""
    try:
        for k in ('seit', 'weg') if auto else ('ab', 'an'):
            if k in x or k != 'weg': parse_iso(x[k])
        return all(x.get(k) is None or _auto_zahl(x[k]) is not None for k in ('soc', 'vor')) and isinstance(x.get('fahrten'), list) if auto else _auto_zahl(x['kwh']) is not None and (x.get('c') is None or isinstance(x['c'], (int, float)))
    except Exception:
        return False


def ga_wetter(ha, jetzt):
    """GA_WETTER_V1: die Aussentemperatur aus dem Waermeplan -> {'h': {volle Stunde seit 1970: Grad}, 'd': {Datum: Tagesmittel}, 'jetzt': Mittel der naechsten 24 h}; {} ohne frisches Wetter,
    dann rechnen die Fahrten ohne Temperatur wie bisher. Wirft nie."""
    if not GA_WETTER: return {}
    try:
        z = ha.state(ent('aus.waermeplan_48h')); w = z.get('attributes') or {}
        if str(z.get('state')) in ('unknown', 'unavailable') or not 0 <= (jetzt - parse_iso(w['publiziert_um'])).total_seconds() + 900 < 6 * 3600: return {}
        gut = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and -40.0 <= x <= 45.0
        h = {int(parse_iso(a).timestamp() // 3600): float(b) for a, b in zip(w['zeiten'], w['t_aussen']) if gut(b)}; j = int(jetzt.timestamp() // 3600); v = [h[j + i] for i in range(24) if j + i in h]
        return {'h': h, 'd': {k: float(x['t']) for k, x in (w.get('weit_tage') or {}).items() if isinstance(x, dict) and gut(x.get('t'))}, 'jetzt': sum(v) / len(v)} if len(v) >= 12 else {}
    except Exception: return {}


def _ga_grad(W, t):
    """Aussentemperatur zur Zeit t: Stunde, sonst Tagesmittel, sonst wie heute; None ohne Wetter"""
    if not W: return None
    h = int(t.timestamp() // 3600); return W['h'][h] if h in W['h'] else W['d'].get(t.astimezone(TZ).date().isoformat(), W['jetzt'])


def _ga_mehr(c):
    """so viel mal braucht das Auto bei c Grad, was es bei 20 Grad braucht"""
    return 1.0 if c is None else 1.0 + GA_KALT * max(0.0, 20.0 - c) + GA_HEISS * max(0.0, c - 25.0)


def ga_fortschreiben(D, L, jetzt, akku=True, W=None):
    """die Antwort von evcc (ga_lesen) in die gemerkten Fahrten D einarbeiten -> neues D. akku: gibt der Hausakku den Autos hier Strom? Rein."""
    D = json.loads(json.dumps(D)); t = iso(jetzt); c = _ga_grad(W, jetzt)
    def fort(v):
        v['steckt'] = False; v['weg'] = t
        if c is not None: v['weg_c'] = round(c, 1)
    for l in L:
        A = l['ladung']
        if not A.get('angesteckt'):
            for v in D.values():
                if v.get('steckt') and v.get('lp') == l['nr']: fort(v)
            continue
        f, s, kap = A.get('fahrzeug'), A.get('soc'), A.get('kap_kwh')
        if not f or not s or not kap or not 0 < s <= 100: continue
        for k, v in D.items():   # an diesem Ladepunkt steckt jetzt ein anderes
            if k != f and v.get('steckt') and v.get('lp') == l['nr']: fort(v)
        v = D.setdefault(f, {'seit': t, 'fahrten': []}); fa = v.setdefault('fahrten', [])
        if v.get('soc') is not None and v.get('steckt') is False and v.get('weg'):
            k_ = (v['soc'] - s) * kap / 100.0; v['vor'] = v['soc']
            g = [x for x in (v.get('weg_c'), c) if x is not None]; fa.append(dict({'ab': v['weg'], 'an': t, 'kwh': round(max(0.0, k_), 2)}, **({'c': round(sum(g) / len(g), 1)} if g else {})))   # GA_WETTER_V1
        elif fa and v.get('vor') is not None and v.get('steckt') and s < v['soc'] and (jetzt - parse_iso(fa[-1]['an'])).total_seconds() <= GA_NACHTRAG_MIN * 60.0:
            fa[-1]['kwh'] = round(max(fa[-1]['kwh'], (v['vor'] - s) * kap / 100.0), 2)   # der Ladestand kam erst nach dem Anstecken
        v.update(steckt=True, lp=l['nr'], soc=s); v.pop('weg', None); v.pop('weg_c', None)
        ab = jetzt - dt.timedelta(days=GA_TAGE); v['fahrten'] = [x for x in fa if parse_iso(x['an']) >= ab][-200:]
        if GA_ZIELE_MERKEN:   # LADEZIEL_KOSTEN_V1: nur fuer basis/ladeziel.py, der Plan liest es nicht
            v['ziele'] = dict({k: z for k, z in (v.get('ziele') or {}).items() if ab <= parse_iso(k) <= jetzt}, **{iso(z): [p, 0 if (z, p) in (l.get('einmal') or ()) else 1] for z, p in l['ziele'] if z <= jetzt + dt.timedelta(hours=36)})
            kb = A.get('p_box_kw') or A.get('p_max_kw')
            if l.get('voll_kw') and kb and s < GA_KW_SOC: K = v.get('kw') or {}; K = {x: K[x] for x in list(K)[-2:]}; K['%.1f' % kb] = ((v.get('kw') or {}).get('%.1f' % kb) or [])[-(GA_KW_MESSWERTE - 1):] + [round(l['voll_kw'], 2)]; v['kw'] = K   # LADE_KW_V1
            v['evcc'] = {'kap': kap, 'kw': A.get('p_max_kw'), 'min': l['min_soc'], 'grenze': A.get('ziel'), 'akku': bool(akku), 'titel': l.get('auto') or ''}
    return D


def ga_merken(E, jetzt):
    """nur ein scharfer Lauf -> Text. Schreibt nur, wenn sich etwas aendert. Wirft nie."""
    try:
        L = E.get('evcc_autos')
        if not GEMEINSAM_AUTO or not L or lern_aus('alles'): return 'Fahrten: nichts zu merken'
        D = ga_fahrten(); n = ga_fortschreiben(D, L + (E.get('_ga_aus') or []), jetzt, auto_am_akku(E), E.get('ga_wetter'))
        if n == D: return 'Fahrten gleich'
        p = ga_datei(); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.neu', 'w', encoding='utf-8') as fh:
            json.dump({'fassung': _GA_FASSUNG, 'stand': iso(jetzt), 'autos': n}, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(p + '.neu', p); return 'Fahrten gemerkt'
    except Exception as e:
        return ('Fahrten FEHLER: %s' % e)[:120]


def ga_muster(v, jetzt, W=None):
    """die gemerkten Fahrten eines Autos -> {False (Werktag) | True (Wochenende): (kWh je Tag, Abfahrt h, Ankunft h; ueber 24 = am naechsten Tag) oder None (faehrt da nicht)},
    dazu 'tage': {0 (Montag) .. 6: (kWh je Tag, Abfahrt, Ankunft, Anteil der Tage, an denen es dann fort ist) oder None} (GA_WOCHENTAG_V1, sonst None); None, solange die App es nicht lange genug kennt.
    W: das Wetter (ga_wetter); damit gelten die kWh fuer 20 Grad, und _ga_auto rechnet sie auf den Tag der Fahrt um. Eine Fahrt ohne gemerkte Temperatur zaehlt, als waere sie heute gewesen. Rein."""
    try: seit = parse_iso(v['seit']).astimezone(TZ)
    except Exception: return None
    d0 = max(seit.date(), (jetzt - dt.timedelta(days=GA_TAGE)).astimezone(TZ).date()); h = jetzt.astimezone(TZ).date(); alle = [d0 + dt.timedelta(days=i) for i in range((h - d0).days)]
    if len(alle) < GA_AB_TAGE or not v.get('fahrten'): return None
    tag = {}
    for x in v['fahrten']:
        ab, an = parse_iso(x['ab']).astimezone(TZ), parse_iso(x['an']).astimezone(TZ)
        if x['kwh'] < GA_MIN_KWH: continue
        e = tag.setdefault(ab.date(), [0.0, 24.0, 0.0]); e[0] += x['kwh'] / _ga_mehr(x.get('c', W['jetzt']) if W else None); e[1] = min(e[1], ab.hour + ab.minute / 60.0); e[2] = max(e[2], min(47.0, (an.date() - ab.date()).days * 24.0 + an.hour + an.minute / 60.0))
    o = {}
    for we in (False, True):
        T = [d for d in alle if (d.weekday() >= 5) == we]; F = [tag[d] for d in T if d in tag]; mitte = lambda i: sorted(f[i] for f in F)[len(F) // 2]
        o[we] = (sum(f[0] for f in F) / len(T), mitte(1), mitte(2)) if F else None
    if not GA_WOCHENTAG: o['tage'] = None; return o
    reise = [(parse_iso(x['ab']).astimezone(TZ).date(), parse_iso(x['an']).astimezone(TZ).replace(tzinfo=None)) for x in v['fahrten'] if x['kwh'] >= GA_MIN_KWH]   # wer mehrere Tage nicht ansteckt, ist auch an den Tagen nach der Abfahrt fort
    def noch(d, gr):   # -> [0 kWh, uebliche Abfahrt, Rueckkehr] an einem Tag, an dem es zu dieser Zeit noch von einer frueheren Fahrt fort ist, sonst None
        t = dt.datetime(d.year, d.month, d.day); an = max([(b - t).total_seconds() / 3600.0 for a, b in reise if a < d] or [0.0]); return [0.0, gr[1], min(47.0, an)] if an > gr[1] else None
    o['tage'] = {w: _ga_wochentag([tag.get(d) or (o[w >= 5] and noch(d, o[w >= 5])) for d in alle if d.weekday() == w and not any(a < d <= b.date() and (b.date() - a).days > 7 for a, b in reise)], o[w >= 5]) for w in range(7)}   # eine lange Reise (ueber 7 Tage) ist keine Gewohnheit
    return o


def _ga_wochentag(T, gr):
    """GA_WOCHENTAG_V1: ein Wochentag. T: je gesehenem Tag [kWh, Abfahrt, Ankunft] oder None (steht da); gr: Werktag/Wochenende aus ga_muster -> (kWh, Abfahrt, Ankunft, Anteil) oder None. Rein."""
    if gr is None: return None
    F = [x for x in T if x]; n = len(T)
    if n < GA_JE_TAG: return gr + (1.0,)
    k = (sum(x[0] for x in F) + GA_ZUG * gr[0]) / (n + GA_ZUG); mitte = lambda i: sorted(x[i] for x in F)[len(F) // 2]
    if not F: return (k, gr[1], gr[2], 0.0)
    r = (k, mitte(1), mitte(2), len(F) / float(n)); m = sum(x[0] for x in F) / n; streut = (sum((x[0] - m) ** 2 for x in F) / max(1, len(F) - 1) / n) ** 0.5
    wie_sonst = r[3] >= GA_MEIST and abs(r[1] - gr[1]) <= GA_KLAR_H and abs(r[2] - gr[2]) <= GA_KLAR_H and abs(m - gr[0]) <= max(GA_KLAR_ANTEIL * gr[0], 2.0 * streut)
    return gr + (1.0,) if GA_KLAR and wie_sonst else r


# ---- rechnen
def ga_an():
    """Stellt die App hier den Rahmen fuer evcc?"""
    try: return bool(GEMEINSAM and GEMEINSAM_AUTO and hat('auto') and _VT_ANLAGE.stellweg('evcc_rahmen').get('steller') == 'eigen')
    except Exception: return False


def _ga_da(m, t0, n, zurueck=False, W=None):
    """-> (steckt das Auto in diesem Viertel?, was es faehrt: kWh im Viertel der Abfahrt) fuer n Viertel ab t0, aus den gelernten Fahrten (ga_muster). Rein."""
    da = [True] * n; weg = [0.0] * n
    je = m.get('tage') or {w: m[w >= 5] and m[w >= 5] + (1.0,) for w in range(7)}; alt = None
    for i in range(n):
        lt = (t0 + dt.timedelta(minutes=15 * i)).astimezone(TZ); h = lt.hour + lt.minute / 60.0; d = lt.date()
        if d != alt: g = _ga_tag(m, d - dt.timedelta(days=1), je); f = _ga_tag(m, d, je); alt = d
        fort = bool(f and f[3] >= GA_MEIST and f[1] <= h < f[2] or g and g[3] >= GA_MEIST and h + 24.0 < g[2])
        da[i] = not fort or ((zurueck or i < 4) and not any(weg))   # es steckt gerade; in der naechsten Stunde faehrt es nur ab, wenn seine Zeit erst kommt
        if f and i and h <= f[1] < h + 0.25: weg[i] = f[0] * (_ga_mehr((_ga_grad(W, lt) + _ga_grad(W, lt + dt.timedelta(hours=f[2] - f[1]))) / 2.0) if W else 1.0); da[i] = False
    return da, weg


def _ga_auto(l, m, spannen, t0, ende_ct, zurueck=False, W=None):
    """ein Ladepunkt mit angestecktem Auto -> der Baustein fuer basis/gemeinsam.py. spannen: je Schritt (erstes Viertel, Zahl der Viertel). zurueck: es war heute schon
    unterwegs und steckt wieder, also bleibt es bis zur naechsten Abfahrt. Rein."""
    A = l['ladung']; kap = A['kap_kwh']; stand = A['soc'] / 100.0 * kap; mn = min(l['min_soc'], A['ziel']) / 100.0 * kap; n = spannen[-1][0] + spannen[-1][1]
    da, weg = _ga_da(m, t0, n, zurueck, W); lo = [0.0] * n; seit = 0 if stand < mn else GA_RUHE_VIERTEL
    for i in range(n):
        seit = seit + 1 if da[i] and not weg[i] else 0
        if seit > GA_RUHE_VIERTEL: lo[i] = mn
    hoch = min(A['ziel'] / 100.0 * kap, max(stand, mn + GA_VORRAT * sum(weg)))   # nicht mehr, als es in absehbarer Zeit verfaehrt: was Strom in Monaten kostet, weiss niemand
    for t, soc in l['ziele']:
        i = int((t - t0).total_seconds() // 900) - 1
        if 0 <= i < n and da[i]: lo[i] = max(lo[i], soc / 100.0 * kap); hoch = max(hoch, soc / 100.0 * kap)
    im = {}
    if A.get('immer') and A.get('p_immer_kw'):   # AUTO_IMMER_V1: evcc laedt bis zum Ladelimit immer wenigstens mit der Mindestleistung; genau gerechnet, bis es so voll waere oder abfaehrt
        voll = A['ziel'] / 100.0 * kap; hoch = max(hoch, voll); bis = next((i for i in range(n) if weg[i]), n); bis = min(bis, int((voll - stand) / GA_ETA / (A['p_immer_kw'] * DT_H)) + 2)
        im = dict(immer_kw=min(A['p_immer_kw'], A['p_max_kw']), immer_bis_kwh=voll, immer_fein=sum(a < bis for a, _z in spannen))
    su = lambda r: [sum(r[a:a + z]) for a, z in spannen]
    return dict(im, name=str(l['nr']), stand_kwh=stand, min_kwh=[max(lo[a:a + z]) for a, z in spannen], max_kwh=hoch, fahrt_kwh=su(weg), erlaubt=[sum(da[a:a + z]) / float(z) for a, z in spannen], eta=GA_ETA,
                max_kw=A['p_max_kw'], fehlt_ct=GA_FEHLT_CT / GA_ETA, ende_ct=ende_ct)


def _ga_haus(E, out):
    """-> (Haus ohne die Autos, Preise, Ueberschuss je Schritt): Sonne, Haushalt, Waermepumpe wie im Plan, der Hausakku frei. Dieselben Grenzen wie _gem_haus (vt_12), ohne Zusatzakku."""
    R = out['R']; jetzt = out.get('jetzt') or out['q'][0]; W = _gem_wochenreihe(E, out, jetzt + dt.timedelta(days=GEM_TAGE)); dts = [DT_H] * N + [w[0] for w in W]
    netto = [R['akku_ein'][i] + R['export'][i] + R['auto'][i] - R['akku_aus'][i] - R['netz'][i] for i in range(N)] + [w[1] - w[2] for w in W]
    pr = [float(x) for x in out['preis']] + [float(w[3]) for w in W]   # GA_OHNE_AUFSCHLAG_V1: vorhergesagte Preise zaehlen, wie sie sind, wie im uebrigen Plan. Bis dahin 10 % weniger (warten sei freier als laden): das kostete in jedem gerechneten Jahr Geld, auch bei doppelt so grossem Fehler der Vorhersage
    ei = out.get('einsp'); e_ = P['einspeisung_eur'] * 100.0
    haus = dict(dt_h=dts, strom=dict(preis_ct=pr, einspeisung_ct=[e_ if ei is None else ei['v'][i] * 100.0 for i in range(N)] + [e_] * len(W), pv_kwh=[max(0.0, x) for x in netto], last_kwh=[max(0.0, -x) for x in netto]), stromspeicher=[])
    if 'hausakku' not in (E.get('dinge_null') or ()) and kap_plan(E) > 0:
        g, d = _gem_haus(E, out); a = g['stromspeicher'][0]; lo = min(d['s0'], d['fl']) - 1e-4
        haus['stromspeicher'] = [dict({k: a[k] for k in ('name', 'jetzt_kwh', 'max_kwh', 'laden_kw', 'eta_laden', 'eta_entladen', 'verschleiss_ct', 'warten_ct_h', 'ende_ct')}, min_kwh=lo, entladen_kw=d['em'], **{k: a[k] for k in ('netz', 'netzladen') if k in a})]
    return haus, pr, netto


def _ga_hand(l, jetzt):
    """laesst der Treiber diese Wallbox nach einem Handgriff in Ruhe (preis_hand)? Dann plant die App dort kein Vorladen."""
    try:
        with open(os.path.join(HOME, 'treiber', 'evcc_rahmen', 'zustand.json'), encoding='utf-8') as fh: H = json.load(fh)['rahmen']['preis_hand']
        return any(h['bis'] > jetzt.timestamp() and (h['titel'][:40] == l['titel'] if h.get('titel') else k == str(l['nr'])) for k, h in H.items())
    except Exception: return False


def _ga_grenze(l):
    """die Preisgrenze, die nach unserer wieder gilt: die des Menschen, solange in evcc gerade unsere steht (Treiber, zustand.json), sonst die gelesene. Wirft nie."""
    ist = l['ladung'].get('preisgrenze')
    try:
        with open(os.path.join(HOME, 'treiber', 'evcc_rahmen', 'zustand.json'), encoding='utf-8') as fh: P = json.load(fh)['rahmen']['preis']
        p = next(p for k, p in P.items() if (p['titel'][:40] == l['titel'] if p.get('titel') else k == str(l['nr']))); return p['mensch'] if abs(p['wir'] - ist) < 1e-6 else ist
    except Exception: return ist


def _ga_vorschau(l, m, t0, zurueck, W=None):
    """AUTO_VORSCHAU_V1 -> was auto_profil (vt_02) ueber ein angestecktes Auto wissen muss: wann es da ist, was ihm eine Fahrt nimmt (kWh an der Wallbox), wie viel zwischen Mindeststand und
    Ladelimit liegt, welche Preisgrenze hinter diesem Viertel gilt. Was die gemeinsame Rechnung es laden laesst ('kwh'), kommt in _ga_rechnen dazu."""
    A = l['ladung']; da, weg = _ga_da(m, t0, N, zurueck, W)
    return dict(da=da, weg=[x / GA_ETA for x in weg], ueber_min=max(0.0, A['ziel'] - l['min_soc']) / 100.0 * A['kap_kwh'] / GA_ETA, grenze=_ga_grenze(l))


def _ga_zurueck(v, jetzt):
    """kam es in den letzten 20 Stunden schon von einer Fahrt zurueck?"""
    F = [x for x in v.get('fahrten') or [] if x['kwh'] >= GA_MIN_KWH]
    return bool(F) and (jetzt - parse_iso(F[-1]['ab'])).total_seconds() < 20 * 3600.0


def _ga_zeit(E, out):
    """GA_RESTZEIT_V1: so viele Sekunden darf die Rechnung fuers Auto jetzt noch dauern. Danach kommen der zweite Plan mit der Ladung, angemeldete Geraete (vt_14) und die Akkus; ihre Zeit bleibt frei."""
    je_s = (out.get('opt') or {}).get('rechenzeit_s') or 0.0   # so lang sucht optimiere() auf diesem Rechner
    return gem_rest(E, GA_ZEIT_S, GEM_AKKU_S + je_s + (2.0 * je_s + GEM_GER_ZEIT_S if E.get('_anmeldung') else 0.0))


def _ga_grund(ja, jetzt, wert):
    """der Satz zur Entscheidung: nie zwei gleiche Zahlen als Vergleich, nie 'guenstiger', wo beides gleich viel kostet"""
    if '%.1f' % jetzt == '%.1f' % wert:
        return 'jetzt ist es so g\u00fcnstig wie sp\u00e4ter' if ja else 'sp\u00e4ter ist es nicht teurer'
    if not ja:
        return 'sp\u00e4ter ist es g\u00fcnstiger'
    nk = int('%.0f' % jetzt == '%.0f' % wert)
    return ('jetzt %.*f ct, sp\u00e4ter m\u00fcsste es f\u00fcr rund %.*f ct laden' % (nk, jetzt, nk, wert)).replace('.', ',')


def _ga_rechnen(E, out):
    L = E.get('evcc_autos') or []; jetzt = out.get('jetzt') or out['q'][0]; D = E['_ga_fahrten'] = E.get('_ga_fahrten') or ({} if lern_aus('alles') else ga_fahrten())   # LERN_AUS_V1: angehalten = wie ohne Fahrten
    erg = {}; B = []; vor = E['_ga_vor'] = {}; ul = ga_urlaub(E, jetzt)
    for l in L:
        A = l['ladung']; nr = str(l['nr']); m = ga_muster(D.get(A.get('fahrzeug')) or {}, jetzt, E.get('ga_wetter')); g = None; S = E.get('_ga_signal') or {}
        if m: m['signal'] = (S.get(A.get('fahrzeug')) or {}).get('tage') or {}; m['signal'] = dict(m['signal'], **ga_steht(ul, jetzt, m))   # FAHRTAG_V1, URLAUB_AUTO_V1
        if not A.get('angesteckt'):
            g = 'nicht angesteckt'; x = ga_erwartet(l, D, S, jetzt, out['q'][0], out['preis'], E.get('ga_wetter'), ul)
            if x: vor[nr] = x
        elif A.get('modus') not in AUTO_MODI_PV: g = 'Modus in evcc: %s' % (A.get('modus') or '?')
        elif not str(A.get('status', '')).startswith('OK') or not A.get('soc') or not A.get('kap_kwh') or not A.get('ziel') or not A.get('p_max_kw'): g = 'evcc nennt keinen Ladestand'
        elif A['soc'] >= A['ziel']: g = 'voll bis zum Ladelimit'
        elif l['preis_eur'] is None: g = 'evcc kennt keinen wechselnden Strompreis'
        elif l['plan_an'] or A['soc'] < l['min_soc']: g = 'evcc laedt schon von selbst'
        elif _ga_hand(l, jetzt): g = 'die Preisgrenze ist von Hand gestellt'
        elif m is None: g = 'die App lernt die Fahrten noch'
        erg[nr] = {'wort': 'nicht' if g and g != 'evcc laedt schon von selbst' else 'egal', 'eur': None, 'grund': g, 'titel': l['titel']}
        zu = _ga_zurueck(D[A['fahrzeug']], jetzt) if m else False
        if AUTO_VORSCHAU and m and A.get('angesteckt') and A.get('modus') in AUTO_MODI_PV + ('now',) and str(A.get('status', '')).startswith('OK') and A.get('kap_kwh') and A.get('ziel') and A.get('p_max_kw'): vor[nr] = _ga_vorschau(l, m, out['q'][0], zu, E.get('ga_wetter'))
        if g is None: B.append((l, m, zu))
    if not B: return erg
    haus, pr, netto = _ga_haus(E, out); sp = []; k = 0
    for d in haus['dt_h']: z = max(1, int(round(d * 4))); sp.append((k, z)); k += z
    nacht = sorted(p for p, (a, z) in zip(pr, sp) if a >= k - 96 for _ in range(z))[:16]; ende = sum(nacht) / len(nacht) / GA_ETA
    haus['autos'] = [_ga_auto(l, m, sp, out['q'][0], ende, z, E.get('ga_wetter')) for l, m, z in B]
    s = haus['strom']; nl = [((x.get('netz') or {}).get('max_kw') or [0.0] * len(sp)) for x in haus['stromspeicher']]; s['ein_zaehler'] = True   # gekauft wird nur, was nach der Sonne fehlt
    s['netz_max_kw'] = [max(0.0, (s['last_kwh'][i] - s['pv_kwh'][i]) / d + sum(a['max_kw'] * a['erlaubt'][i] for a in haus['autos']) + sum(x[i] for x in nl)) for i, d in enumerate(haus['dt_h'])]
    gr_ = E.get('anschluss_last_kw'); eng = None   # ANSCHLUSS_AUTO_V1: evcc laedt auf unsere Grenze hin immer mit voller Leistung; wo die neben Haus und Waermepumpe nicht unter die Grenze am Hausanschluss passt, bleibt die Sonne (und die Mindestleistung)
    lauf = lambda l: l['ladung'].get('preisgrenze') is not None and l['preis_eur'] <= l['ladung']['preisgrenze'] + 1e-9; luft = lambda l: 0.0   # laedt es schon auf die Grenze hin?
    if gr_ is not None:
        from basis import anschluss as _an
        dort = [l['ladung'] for l, _m, _z in B]; gr_ = _an.plan_kw(gr_); luft = lambda l: _an.LUFT_KW if lauf(l) else 0.0; eng = [(s['last_kwh'][i] - s['pv_kwh'][i]) / d for i, d in enumerate(haus['dt_h'])]
        s['netz_max_kw'] = [min(x, max(gr_ + (0.0 if i else max(luft(l) for l, _m, _z in B)), e + sum(a.get('immer_kw', 0.0) * a['erlaubt'][i] for a in haus['autos'])) + 1e-6) for i, (x, e) in enumerate(zip(s['netz_max_kw'], eng))]   # mehr nur, wo es schon ohne unser Vorladen mehr ist
        eng[0] += sum(l['ladung'].get('p_max_kw') or 0.0 for l in L + list(E.get('_ga_aus') or ()) if l['ladung'].get('laedt') and not any(l['ladung'] is x for x in dort))   # was evcc gerade von sich aus laedt, auch an einem abgewaehlten Ladepunkt (LADEPUNKT_WAHL_V1)
        for a, (l, _m, _z) in zip(haus['autos'], B): a['hoechstens_kw'] = [a['max_kw'] if e + a['max_kw'] <= gr_ + 1e-6 + (0.0 if i else luft(l)) else max(a.get('immer_kw', 0.0), min(a['max_kw'], -e), 0.0) for i, e in enumerate(eng)]   # wer laedt, darf die Luft unter der Grenze nutzen: sonst schaltete er an der Kante jede Viertelstunde um
    if not auto_am_akku(E):   # am Referenzstandort gibt der Hausakku dem Auto fast nichts, das setzt ein eigener Regler durch
        for a in haus['autos']: a['ohne_akku'] = True
    elif haus['stromspeicher']:   # evcc laedt voll oder nur mit der Sonne: neben dem Hausakku zieht das Auto immer auch aus dem Netz
        ak = haus['stromspeicher'][0]['entladen_kw']; ak = ak if isinstance(ak, (list, tuple)) else [ak] * len(sp)
        for a in haus['autos']:
            a['akku_anteil'] = [min(1.0, max(0.0, ak[i] * d - s['last_kwh'][i]) / max(1e-6, a['max_kw'] * d - s['pv_kwh'][i])) for i, d in enumerate(haus['dt_h'])]
            if a.get('immer_kw'):   # zwischen Mindestleistung und voll: die gerade Linie zwischen dem, was der Hausakku bei beiden traegt
                aus = lambda i, d, p: min(max(0.0, p * d - s['pv_kwh'][i]), max(0.0, ak[i] * d - s['last_kwh'][i])); im, mx = a['immer_kw'], a['max_kw']
                a['akku_anteil'] = [min(1.0, (aus(i, d, mx) - aus(i, d, im)) / max(1e-6, (mx - im) * d)) for i, d in enumerate(haus['dt_h'])]
                a['akku_fest'] = [max(0.0, aus(i, d, im) - a['akku_anteil'][i] * im * d) for i, d in enumerate(haus['dt_h'])]
    zeit = lambda: _ga_zeit(E, out); knapp = lambda: [e.update(wort='egal', eur=None, grund=GA_KEINE_ZEIT) for e in (erg[str(l['nr'])] for l, _m, _z in B)] and erg
    if zeit() < GA_ZEIT_MIN_S: return knapp()
    r = _gem_kern().loese(haus, zeit_s=zeit(), luecke_ct=GEM_LUECKE_CT, luecke=1e-4)
    if 'time limit' in str(r['status']).lower(): return knapp()   # noch gar kein Plan: evcc behaelt seine Werte, ein ladendes Auto hoert deshalb nicht auf
    if r['status'] != 'OK': raise RuntimeError(r['status'])
    for b in haus['autos']:
        if b['name'] in vor: vor[b['name']]['kwh'] = r['autos'][b['name']]['laden'][:N]
    voll_s = lambda: max(GA_VOLL_S, zeit() / (4.0 * len(B)))
    R = r['rechner']; R.fest(r['x']); im_ = sum(a.get('immer_kw', 0.0) for a in haus['autos']); frei = lambda l, a: gr_ + luft(l) + 1e-6 - eng[0] - im_ + a.get('immer_kw', 0.0) - a['max_kw']   # so viel Platz bliebe unter der Grenze, wenn dieses Auto voll laedt
    warten = eng is not None and gr_ < eng[0] + sum(a['max_kw'] for a in haus['autos']); wahl = []; kauf = R.g['kauf'].get(0); richtung = [w for w in R.frei if w[0] in set(R.g['kauf'].values())]
    if eng is not None:   # fuer den Vergleich darf der Hausakku jetzt auch weniger oder nichts aus dem Netz laden: das Auto braucht den Platz
        z0 = {b['z'][0] for b in R.g['stromspeicher'] if b['z']}
        for j0, lo, hi in [w for w in R.frei if w[0] in z0]: R.grenze(j0, lo, hi)
    mit_sonne = lambda l, b: max(b.get('immer_kw', 0.0) * DT_H, netto[0] - (l['ladung'].get('res_kw') or 0.0) * DT_H, 0.0)
    for (l, _m, _z), b, g in zip(B, haus['autos'], R.g['autos']):   # was eine kWh jetzt wert ist: einmal mit voller Ladung in diesem Viertel, einmal nur mit der Sonne
        j = g['p'][0]; lo, hi = R.m.lo[j], R.m.hi[j]; voll = min(hi, (b['max_kwh'] - b['stand_kwh']) / GA_ETA - 1e-6); sonne = min(voll, mit_sonne(l, b)); ct = []
        if eng and frei(l, b) < 0: erg[str(l['nr'])].update(wort='nicht', grund=GA_ENG); continue
        if voll < 0.05: erg[str(l['nr'])].update(wort='nicht', grund='es ist genug darin'); continue
        if voll - sonne < 0.05: erg[str(l['nr'])]['grund'] = 'die Sonne reicht'; continue
        if b.get('immer_kw') and zeit() < GA_ZEIT_MIN_S: erg[str(l['nr'])]['grund'] = GA_KEINE_ZEIT; continue   # noch ist nichts verstellt
        if b.get('immer_kw'): R.frei_voll(b['name'], voll_s())
        offen = 0.0; still = [(k_[0], R.m.lo[k_[0]], R.m.hi[k_[0]], max(R.m.lo[k_[0]], min(R.m.hi[k_[0]], mit_sonne(l2, b2)))) for (l2, _a, _b), b2, k_ in ((x, y, z['p']) for x, y, z in zip(B, haus['autos'], R.g['autos'])) if b2 is not b] if warten else []
        for j2, lo2, _hi2, so2 in still: R.grenze(j2, lo2, so2)   # nicht alle zugleich: jedes wird fuer sich verglichen, das wertvollste bekommt den Platz
        for x in (sonne, voll):
            R.grenze(j, x, x); o = R.rechne()
            if kauf is not None:   # der Zaehler laeuft mit dem Auto vielleicht anders herum als im Plan: die andere Richtung auch rechnen, die billigere gilt
                k0 = R.m.lo[kauf]; R.grenze(kauf, 1.0 - k0, 1.0 - k0); o2 = R.rechne(); R.grenze(kauf, k0, k0)
                if o2['status'] == 'OK' and (o['status'] != 'OK' or o2['ct'] < o['ct']): o = o2
            ct.append(o.get('ct')); offen += o.get('offen_ct', 1e9)
        spaeter = None in ct and bool(richtung); eilig = spaeter and zeit() < GA_ZEIT_MIN_S; spaeter = spaeter and not eilig   # kein Ausstieg hier: die Grenzen der anderen Autos sind noch verstellt
        if spaeter:   # GA_RICHTUNG_V1: der Plan kauft spaeter zu Preisen unter der Einspeisung fuer dieses Auto; ist es dann schon voll, laeuft der Zaehler dort andersherum. Beide Faelle mit freier Richtung
            R.frei_stellen(richtung, voll_s()); ct = []; offen = 0.0
            for x in (sonne, voll): R.grenze(j, x, x); o = R.rechne(); ct.append(o.get('ct')); offen += o.get('offen_ct', 1e9)
        R.grenze(j, lo, hi)
        for j2, lo2, hi2, _so2 in still: R.grenze(j2, lo2, hi2)
        if b.get('immer_kw') or spaeter: R.fest(r['x'])
        if None in ct: erg[str(l['nr'])]['grund'] = GA_KEINE_ZEIT if eilig or b.get('immer_kw') or spaeter else 'f\u00fcr dieses Auto geht die Rechnung nicht auf'; continue   # die anderen behalten ihr Ergebnis
        wert = pr[0] + (ct[0] - ct[1]) / (voll - sonne)
        if (b.get('immer_kw') or spaeter) and offen > GA_GLEICH_CT * (voll - sonne) and abs(wert - pr[0]) <= offen / (voll - sonne): erg[str(l['nr'])]['grund'] = GA_KEINE_ZEIT; continue   # so ungenau, dass auch das Gegenteil stimmen kann: evcc behaelt, was dort steht
        gr = l['ladung'].get('preisgrenze'); laeuft = lauf(l)
        ja = pr[0] <= wert + (GA_GLEICH_CT if laeuft else -GA_GLEICH_CT); e = erg[str(l['nr'])]
        if ja: wahl.append((pr[0] - wert - (GA_TAUSCH_CT if laeuft else 0.0), not l['ladung'].get('laedt'), str(l['nr']), l, b))
        e.update(wort='laden' if ja else 'nicht', im_plan=laeuft and pr[0] <= 100.0 * gr + 1e-6, plan_ct=max(pr[0], round(wert, 1)), wert_ct=round(wert, 1), jetzt_ct=round(pr[0], 1), eur=math.ceil(1e4 * (l['preis_eur'] + max(0.0, wert - pr[0]) / 100.0) - 1e-6) / 1e4 if ja else None,
                 grund=_ga_grund(ja, pr[0], wert))
    for _w, _n, nr, l, b in sorted(wahl, key=lambda x: x[:3]) if warten else ():
        if frei(l, b) < 0: erg[nr].update(wort='nicht', eur=None, im_plan=False, grund=GA_ENG)
        else: eng[0] += b['max_kw'] - b.get('immer_kw', 0.0)
    return erg


def gem_auto_planen(E, out):
    """GEMEINSAM_AUTO_V1 -> der Plan; E['_gem_auto'] = {status, stand, autos}. Wirft nie; geht etwas nicht auf, bleibt der heutige Plan, und evcc behaelt seine Werte."""
    st = iso(out.get('jetzt') or out['q'][0]); alt = E.get('_gem_auto')
    if isinstance(alt, dict) and alt.get('stand') == st: return out   # derselbe Eingang noch einmal gerechnet: die Ladung steht schon darin
    E.pop('_gem_auto', None); E.pop('_auto_vorschau', None)
    if not E.get('evcc_autos') or not ga_an(): return out
    t0 = time.time()
    try:
        erg = _ga_rechnen(E, out); g = E['_gem_auto'] = {'status': 'OK', 'stand': st, 'autos': erg}
        neu = {nr: e for nr, e in erg.items() if e['wort'] == 'laden' and not e['im_plan']}; plan = out   # im_plan: evcc hat die Grenze schon, und der Plan rechnet mit ihr
        je_s = (out.get('opt') or {}).get('rechenzeit_s') or 0.0
        if neu and gem_rest(E, danach=GEM_AKKU_S) < je_s:   # so lang sucht optimiere() auf diesem Rechner; keine Zeit, den Plan mit der Ladung zu pruefen: evcc behaelt, was dort steht
            for e in neu.values(): e.update(wort='egal', eur=None, grund=GA_KEINE_ZEIT)
            neu = {}
        if neu and not _sw_an('evcc_rahmen'):   # RAHMEN_AUS_V1: eingetragen, aber nicht eingeschaltet: evcc bekommt die Grenze nie, dann stuende diese Ladung in jedem Plan neu und Akku und Geraete machten ihr Platz
            for e in neu.values(): e.update(wort='egal', eur=None, grund='der Rahmen f\u00fcr evcc ist nicht eingeschaltet')
            neu = {}
        vor = E.pop('_ga_vor', None) if gem_rest(E, danach=GEM_AKKU_S) >= je_s else None
        if neu or vor:
            erst = next((l for l in E['evcc_autos'] if l['ladung'].get('fahrzeug') and l['ladung']['fahrzeug'] == (E.get('auto_ladung') or {}).get('fahrzeug')), None); E1 = {}
            if erst is None: erst = next((l for l in E['evcc_autos'] if str(l['nr']) in vor and 'erwartet' in vor[str(l['nr'])] and l['titel'] == (E.get('auto_ladung') or {}).get('lp_titel')), None) if vor else None   # ERWARTET_V1: es steckt keins
            if vor and not _sw_an('evcc_rahmen'): vor = {nr: {k: x for k, x in v.items() if k != 'kwh' or 'erwartet' in v} for nr, v in vor.items()}   # ohne unsere Grenze laedt evcc nicht, was die gemeinsame Rechnung will
            if vor: E1['_auto_vorschau'] = dict(vor, **({'auto': vor[str(erst['nr'])]} if erst and str(erst['nr']) in vor else {}))
        if neu:   # bis evcc die Grenze hat, kennt der Plan sie von hier
            noch = min(1.0, max(0.0, 1.0 - ((out.get('jetzt') or out['q'][0]) - out['q'][0]).total_seconds() / 900.0))
            mit = lambda A, e: dict(A, preisgrenze=max(e['plan_ct'] / 100.0, *[x for x in [A.get('preisgrenze')] if x is not None], -9.0), gleich=noch)
            if erst and str(erst['nr']) in neu: E1['auto_ladung'] = mit(E['auto_ladung'], neu[str(erst['nr'])])
            if E.get('ladepunkte'): E1['ladepunkte'] = [dict(x, ladung=mit(x['ladung'], neu[str(x['nr'])])) if str(x['nr']) in neu else x for x in E['ladepunkte']]
        if neu or vor:
            p = optimiere(dict(E, **E1), out.get('jetzt') or out['q'][0])
            if len(pruefe(dict(E, **E1), p) + pruefe_zeiten(dict(E, **E1), p)) <= len(pruefe(E, out) + pruefe_zeiten(E, out)): E.update(E1); plan = p
            elif neu:
                for e in neu.values(): e.update(wort='nicht', eur=None, grund='der Plan h\u00e4tte eine Hausregel verletzt')
                g['status'] = 'RUECKFALL: Hausregel'
        g['zeit_s'] = round(time.time() - t0, 2); return plan
    except Exception as e:   # noqa: BLE001 -- im Zweifel bleibt evcc bei seinen Werten
        E['_gem_auto'] = {'status': ('Loeser fehlt: %s' % e if isinstance(e, ImportError) else 'FEHLER: %s: %s' % (type(e).__name__, e))[:200], 'stand': st, 'autos': {}}; return out


def gem_auto_zusatz(E):
    """-> {Nummer: {'wort': 'laden' | 'nicht' | 'egal', 'eur': Grenze | None}} fuer den Stellweg evcc_rahmen; {} ohne brauchbare Rechnung (dann setzt der Treiber zurueck auf den Menschen)."""
    g = E.get('_gem_auto') or {}
    return {nr: {'wort': e['wort'], 'eur': e['eur']} for nr, e in (g.get('autos') or {}).items()} if str(g.get('status')).startswith(('OK', 'RUECKFALL')) else {}


def gem_auto_satz(E):
    """-> 'Auto laedt jetzt vor: ...' oder '' (fuer den Grund am Stellweg)"""
    L = [(e['titel'], e['grund']) for e in ((E.get('_gem_auto') or {}).get('autos') or {}).values() if e['wort'] == 'laden']
    return ' . '.join('%s l\u00e4dt jetzt vor: %s' % x for x in L)[:200]
