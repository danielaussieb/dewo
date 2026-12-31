# -*- coding: ascii -*-
"""rekonf.py -- REKONF_V1 (INTEGRATION_V19, 01.12.2026, Buendel e3312b; Auftrag 01.12.: Zahnrad Stufe 2 "Aendern ..." und Neu konfigurieren am Eintrag).

Die reinen Teile von "Neu konfigurieren" (config_flow.async_step_reconfigure): derselbe Baum wie die Einrichtung (kern.BAUM, kern.WERTE -- kein
zweiter Baum), vorbelegt mit dem, was der Standort heute traegt (das Anzeige-Modell /config/energiesteuerung/anzeige.json, ANZEIGE_V1 aus dem
Standort), und der Einsprung auf die Seite einer Rolle. Dazu das Vormerken der Rolle (energiesteuerung/aendern_vormerken der Seite, nur Admin):
ein Eintrag je Nutzer in einem Woerterbuch im Speicher (hass.data), laeuft nach VORMERK_S ab, wird beim Holen verbraucht.
Rein: keine Datei, kein Home Assistant, keine Uhr (die Zeit kommt als Zahl); das Gate auf LXC 107 laedt diese Datei mit Python 3.11.
Regeln: nie 'ja' ohne Platz am Standort (eine Antwort traegt der Standort, sonst 'nein'); nur Rollen des Katalogs (gruppe rolle, nicht entfallend);
eine Entity, die Home Assistant nicht kennt, wird nicht vorbelegt (dort steht der Vorschlag).
Der Rechenkern (kern.py) wird erst in den Funktionen des Dialogs geladen: das Gesicht (energiesteuerung/aendern_vormerken) braucht nur rolle_gueltig,
merken und holen und laedt den Kern nie."""


VERSION = 'REKONF_V3'   # V3 (GERAET_NAME_V1, 22.12.2026): app_geraete -- die Geraete, die die App schaltet, mit ihrem Messwert. V2 (HAUSBILD_V1, 22.12.2026): hb_antworten, Gezeigtes ist kein Platz, die halbe Akku-Leistung waehlt niemand
VORMERK = 'energiesteuerung_aendern_vormerk'   # Schluessel in hass.data: {user_id: (rolle, ablauf_monotonic)}
VORMERK_S = 600                                # die vorgemerkte Rolle gilt 10 min fuer den naechsten Neu-konfigurieren-Flow dieses Nutzers
VORMERK_MAX = 50                               # so viele Nutzer zugleich, mehr werden nie gemerkt


def rolle_gueltig(KAT, rolle):
    """Ist rolle eine Rolle des Katalogs, die der Dialog zuordnet (gruppe rolle, mit Platz, nicht entfallend)? -> (bool, Grund)."""
    K = (KAT or {}).get('eintraege') or {}
    e = K.get(rolle) if isinstance(rolle, str) else None
    if not isinstance(e, dict):
        return False, 'unbekannter Wert'
    if e.get('gruppe') == 'ableitung':
        return False, 'diesen Wert rechnet die Steuerung selbst'
    if e.get('gruppe') != 'rolle' or not isinstance(e.get('platz'), str) or (isinstance(e.get('entfaellt'), str) and e['entfaellt'].strip()):
        return False, 'diesen Wert ordnet die Einrichtung nicht zu'
    return True, ''


def merken(speicher, nutzer, rolle, jetzt, dauer=VORMERK_S):
    """Die Rolle fuer den naechsten Neu-konfigurieren-Flow dieses Nutzers vormerken (ueberschreibt eine aeltere). Abgelaufene fallen dabei weg.
    -> True, wenn gemerkt."""
    for u in [u for u, (_r, bis) in speicher.items() if bis <= jetzt]:
        speicher.pop(u, None)
    if not isinstance(nutzer, str) or not nutzer or not isinstance(rolle, str) or not rolle:
        return False
    if nutzer not in speicher and len(speicher) >= VORMERK_MAX:
        return False
    speicher[nutzer] = (rolle, jetzt + dauer)
    return True


def holen(speicher, nutzer, jetzt):
    """Die vorgemerkte Rolle dieses Nutzers (verbraucht: danach weg) oder None (keine, abgelaufen, kein Nutzer)."""
    if not isinstance(speicher, dict) or not isinstance(nutzer, str) or not nutzer:
        return None
    x = speicher.pop(nutzer, None)
    if not x or x[1] <= jetzt:
        return None
    return x[0]


def standort_aus_anzeige(anz, KAT):
    """Anzeige-Modell (ANZEIGE_V1) -> {'plaetze': [...], 'wahl': {rolle: entity | [entity]}, 'geraete': [entity], 'geraete_platz': {entity: platz | None}}
    oder None (falsche Form). plaetze = die Plaetze des Katalogs, die ein Ding des Standorts traegt; wahl = je Rolle des Katalogs (an ihrem Platz) die
    Entity bzw. die Liste; geraete = die Leistung (Feld w) der gemessenen Geraete (Platz der Art verbraucher oder Ding ohne Platz), wie die
    Geraete-Seite sie waehlt, mit ihrem Platz."""
    if not isinstance(anz, dict) or anz.get('version') != 'ANZEIGE_V1' or not isinstance(anz.get('dinge'), list):
        return None
    K = KAT['eintraege']
    PL = KAT.get('plaetze') or {}
    pl, wahl, ger, gpl = [], {}, [], {}
    for d in anz['dinge']:
        if not isinstance(d, dict) or d.get('art') == 'gezeigt':   # HAUSBILD_V1: nur im Bild, kein Platz des Standorts
            continue
        p = d.get('platz')
        R = d.get('rollen') if isinstance(d.get('rollen'), dict) else {}
        verb = p is None or (PL.get(p) or {}).get('art') == 'verbraucher'
        if isinstance(p, str) and p in PL and p not in pl:
            pl.append(p)
        for f, r in sorted(R.items()):
            if not isinstance(r, dict):
                continue
            r = r['zugeordnet'] if isinstance(r.get('zugeordnet'), dict) else r   # KESSEL_V1: davor steht nur in der Anzeige die Vorlage
            w = r.get('entity_ids') if isinstance(r.get('entity_ids'), list) else r.get('entity_id')
            ws = [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]
            if not ws:
                continue
            if verb:
                if f == 'w':
                    for x in ws:
                        if x not in ger:
                            ger.append(x)
                            gpl[x] = p if isinstance(p, str) and p in PL else None
                continue
            k = r.get('schluessel')
            if not rolle_gueltig(KAT, k)[0] or K[k].get('platz') != p:
                continue
            wahl[k] = list(ws) if K[k].get('liste') else ws[0]
    return {'plaetze': pl, 'wahl': wahl, 'geraete': ger, 'geraete_platz': gpl}


def app_geraete(st):
    """GERAET_NAME_V1: GET standort -> [{'id', 'messung'}] der Geraete, die die App selbst schaltet: die allein stehenden aus ihrem Overlay und die an einem Geraet
    der Einrichtung (geraete_da, app). Ohne Antwort leer."""
    L = {}
    st = st if isinstance(st, dict) and st.get('ok') else {}
    ov = st.get('overlay') if isinstance(st.get('overlay'), dict) else {}
    for x in ov.get('dinge_dazu') if isinstance(ov.get('dinge_dazu'), list) else ():
        if isinstance(x, dict) and isinstance(x.get('id'), str):
            le = x['geraet'].get('leistung') if isinstance(x.get('geraet'), dict) else None
            L[x['id']] = le.get('messung') if isinstance(le, dict) else None
    for x in st.get('geraete_da') if isinstance(st.get('geraete_da'), list) else ():
        if isinstance(x, dict) and x.get('app') is True and isinstance(x.get('id'), str):
            L[x['id']] = x.get('w') or L.get(x['id'])
    return [{'id': i, 'messung': m if isinstance(m, str) else None} for i, m in L.items()]


def standort_aus_entwurf(E, KAT):
    """REKONF_ENTWURF_V1 (19.12.2026): der gesendete Entwurf (kern.entwurf_bauen, Marke entwurf) -> dieselbe Form wie standort_aus_anzeige und dazu
    'ziele' {ziel: wert} (nur Ziele und Werte des Katalogs), oder None (falsche Form). Rollen stehen im Entwurf als {feld: entity | [entity]}."""
    if not isinstance(E, dict) or E.get('entwurf') is not True or not isinstance(E.get('dinge'), list):
        return None
    dinge = []
    NM = E.get('normierung') if isinstance(E.get('normierung'), dict) else {}   # NORM_EINRICHTUNG_V1: die Wahl ist die Quelle, nicht die Norm-Entity
    for d in E['dinge']:
        if not isinstance(d, dict):
            continue
        R = d.get('rollen') if isinstance(d.get('rollen'), dict) else {}
        p = d.get('platz')
        RR = {}
        for f, w in R.items():
            k = None
            if isinstance(p, str):
                k = next((k_ for k_, e_ in sorted(KAT['eintraege'].items()) if e_.get('gruppe') == 'rolle' and e_.get('platz') == p and e_.get('feld') == f), None)
            if isinstance(NM.get(k), dict) and NM[k].get('nur') and isinstance(w, str) and '.es_norm_' in w:   # AKKU_EVCC_V1: wie quelle_statt_norm -- eine Haelfte waehlt niemand
                if k in _halb(KAT, NM):   # AKKU_RICHTUNG_V1: diese hat der Mensch eingerichtet, der Dialog fuehrt ihre Form
                    RR[f] = {'schluessel': k, 'entity_id': w}
                continue
            if k in NM and isinstance(NM[k], dict) and isinstance(NM[k].get('quelle'), str) and isinstance(w, str) and '.es_norm_' in w:
                w = NM[k]['quelle']
            if isinstance(w, list) and isinstance(NM.get(k), dict) and any('.es_norm_' in str(x) for x in w):   # LISTE_NORM_V1: wie quelle_statt_norm
                w = quellen_liste(NM[k])
            RR[f] = {'schluessel': k, 'entity_ids': w} if isinstance(w, list) else {'schluessel': k, 'entity_id': w}
        dinge.append({'platz': p, 'rollen': RR})
    S = standort_aus_anzeige({'version': 'ANZEIGE_V1', 'dinge': dinge}, KAT)
    ZK = KAT.get('ziele') or {}
    Z = E.get('ziele') if isinstance(E.get('ziele'), dict) else {}
    S['ziele'] = {z: w for z, w in sorted(Z.items()) if z in ZK and w in ((ZK[z] or {}).get('werte') or [])}
    return S


def antworten_aus_plaetzen(plaetze, geraete=()):
    """Die Antworten des Baums (kern.BAUM), die der Standort traegt -> {knoten: wert} fuer jeden Knoten. Je Knoten die Antwort, deren Plaetze alle am
    Standort sind (die mit den meisten Plaetzen zuerst); ein Knoten ohne eigenen Platz (speicher, heizen) traegt die Antwort, die seine Kinder
    brauchen, sobald eins davon nicht nein ist; geraete ist ja mit gemessenen Geraeten. Sonst nein -- nie ja ohne Platz."""
    from . import kern as _kern
    P = set(plaetze or ())
    A = {}
    for kid, _el, _t, aw in _kern.BAUM:
        best = None
        for w, pl_, _f in aw:
            if pl_ and set(pl_) <= P and (best is None or len(pl_) > len(best[1])):
                best = (w, pl_)
        if best is not None:
            A[kid] = best[0]
    for kid, _el, _t, aw in reversed(_kern.BAUM):   # die Kinder stehen in BAUM hinter den Eltern
        if kid in A:
            continue
        ohne = [w for w, pl_, _f in aw if not pl_]
        if kid == _kern.GERAETE_KNOTEN:
            if geraete and ohne:
                A[kid] = ohne[0]
            continue
        brauchen = {el2[1] for k2, el2, _t2, _a2 in _kern.BAUM if el2 is not None and el2[0] == kid and A.get(k2, 'nein') != 'nein'}
        if len(brauchen) == 1 and next(iter(brauchen)) in ohne:
            A[kid] = next(iter(brauchen))
    if A.get('warmwasser') == 'wp' and 'waermepumpe' not in P:   # BAUM_V2: Warmwasser mit Speicher ohne Waermepumpe kommt von einer anderen Heizung
        A['warmwasser'] = 'heizung'
    w_ = _kern.ww_annahme(A)   # BAUM_V2: Speicher und Heizstab an einer eigenen Heizung -> das Warmwasser von ihr, der Heizstab zusaetzlich (wie die Einrichtung)
    if w_ != A.get('warmwasser'):
        A['warmwasser'] = w_; A['heizstab'] = 'ja'
    return {kid: A.get(kid, 'nein') for kid, _el, _t, _aw in _kern.BAUM}


def antworten_heute(S, KW):
    """Die Antworten, die der Standort S traegt (antworten_aus_plaetzen), mit den Haken der Heizung. KW = Kennwerte je Platz (GET standort oder Entwurf):
    nennt der Heizstab den Puffer als Speicher, ist er der Haken an der Heizung und nicht der im Warmwasser (HEIZSTAB_PUFFER_V1); nennt der Puffer das
    Warmwasser, laedt er den Boiler (WW_VOM_PUFFER_V1)."""
    from . import kern as _kern
    P = set(S['plaetze'])
    ip = 'puffer' in P and str(((KW or {}).get('heizstab') or {}).get('speicher') or '') == 'puffer'
    A = antworten_aus_plaetzen(P - {'heizstab'} if ip else P, S['geraete'])
    h = _kern.heiz_aus_plaetzen(P, ip) if _kern.HEIZ_WAHL else []   # HEIZ_WAHL_V1: die Haken aus den Plaetzen (WP + Heizstab bleibt WP)
    if h:
        A['heizung'] = _kern.heiz_wert(h)[0]
        A[_kern.HEIZ_WAHL_ID] = ','.join(h)
    if {'puffer', 'warmwasser'} <= P and str(((KW or {}).get('puffer') or {}).get('speicher') or '') == 'warmwasser':
        A['warmwasser'] = 'puffer'
    return A


def antworten_gespeichert(A, Q, plaetze):
    """ANTWORTEN_V1 (21.12.2026): die gespeicherten Antworten (Q['antworten'], Entwurf oder GET standort) vor den aus den Plaetzen gelesenen A -- nur wenn sie
    genau die Plaetze des Baums ergeben, die der Standort traegt (sonst wurde er anders geaendert, dann gilt A). Antworten zu Stellwegen bleiben aus A."""
    from . import kern as _kern
    G = (Q or {}).get('antworten') if isinstance(Q, dict) else None
    if not isinstance(G, dict) or not all(isinstance(k, str) and isinstance(w, str) for k, w in G.items()):
        return A
    weg = {k[4:] for k in G if k.startswith('weg.')}   # Teile, die "Gibt es bei mir nicht" wegnahm: der Mensch hat sie trotzdem genannt
    G = {k: w for k, w in G.items() if k.startswith('frage.') or any(k == b[0] for b in _kern.BAUM)}
    pb = {p for _k, _e, _t, aw in _kern.BAUM for _w, pl, _f in aw for p in pl}
    if 'heizstab' not in set(plaetze or ()) and _kern.heizstab_puffer(G):   # HEIZSTAB_PUFFER_V1: angekreuzt, als die App ihn neben WP oder Holz noch nicht plante
        weg.add('heizstab')
    if (set(_kern.baum(G)[0]) & pb) - weg != set(plaetze or ()) & pb:
        return A
    # was der Standort heute zeigt (Heizkurve, Netzladen, Geraete), geht vor einer aelteren Antwort: ein altes Nein naehme sonst gesetzte Werte still weg
    G = {k: w for k, w in G.items() if k == _kern.HEIZ_WAHL_ID or not (k in A and (k.startswith('frage.') or (w == 'nein' and A[k] != 'nein')))}
    return dict({k: w for k, w in A.items() if k not in G or k.startswith('adapter.')}, **G)


def hb_weg(G):
    """HAUSBILD_V1: gespeicherte Antworten G -> die Pl\u00e4tze, die Home Assistant hier nicht misst. weg.<platz> nennt die Werte, an denen es liegt: was nur mit einem anderen Teil
    wegfiel, folgt im Hausbild daraus."""
    from . import kern as _kern
    KE = _kern._A().katalog()['eintraege']
    return {k[4:] for k, w in (G or {}).items() if isinstance(k, str) and k.startswith('weg.') and any((KE.get(x) or {}).get('platz') == k[4:] for x in str(w).split(','))}


def hb_antworten(A, S, KW, Q, steller=None):
    """HAUSBILD_V1 (22.12.2026): die Antworten der Fragen zum Haus aus dem Standort S -> {hb.<frage>: text, alte Knoten, adapter.*, frage.* wie in A}. KW = Kennwerte je Platz, Q = GET standort
    oder Entwurf (antworten, nur_gezeigt), steller = wer je Stellweg stellt. Die gespeicherten Antworten gelten nur, wenn sie genau diesen Standort ergeben (Pl\u00e4tze,
    Wege der W\u00e4rme, nur Gezeigtes); sonst die aus dem Standort gelesenen -- was er nicht sagt, fragt die Einrichtung."""
    from . import kern as _kern
    HB = _kern.hausbild()
    if HB is None:
        return A
    P, KW, Q, st = set(S['plaetze']) & set(HB.PLAETZE), KW if isinstance(KW, dict) else {}, Q if isinstance(Q, dict) else {}, steller if isinstance(steller, dict) else {}
    kw = {p: {k: w for k, w in v.items() if k in ('speicher', 'zapf_kwh_tag')} for p, v in KW.items() if isinstance(v, dict)}
    ng = [x for x in Q.get('nur_gezeigt') or () if isinstance(x, dict)]
    G = Q.get('antworten') if isinstance(Q.get('antworten'), dict) else {}
    ohne = hb_weg(G)

    T = {k: w for k, w in G.items() if isinstance(k, str) and k.startswith(_kern.HB_VOR) and isinstance(w, str)}
    try:
        gut = bool(T) and HB.ergibt(HB.aus_text(T), P, kw, ng, ohne)
    except Exception:   # noqa: BLE001 -- unlesbar Gespeichertes gilt nicht
        gut = False
    if not gut:
        am = {k for k, w in S['wahl'].items() if k.startswith('auto.') and w not in (None, '', [])}
        pr = S['wahl'].get(_kern.PREIS_ROLLE)
        fest = _kern.preis_zonen_heute(Q.get('normierung'))[0]   # PREIS_ZEITEN_V1: die Preisreihe bildet die App aus festen Preisen
        mehr = {'geraete': bool(S['geraete']), 'vertrag': ('zeiten' if _kern.zeiten_aus(fest) else 'fest') if fest else 'dynamisch' if pr else 'fest' if (KW.get('netz') or {}).get('bezug_ct_kwh') is not None else None,
                'stab_app': False, 'kabel': 'auto' in P and st.get('auto') == 'niemand' and am <= {'auto.w'}, 'neu': not ng and not T}
        T = HB.zu_text(HB.aus_standort(P, kw, ng, S.get('ziele') or {}, mehr, ohne))
    alt = {b[0] for b in _kern.BAUM} | {_kern.HEIZ_WAHL_ID}
    F = {k: w for k, w in G.items() if isinstance(k, str) and k.startswith('frage.') and isinstance(w, str)}   # was der Standort nicht zeigt (zweiter Schreiber); was er zeigt, geht vor
    return _kern.antworten_neu(dict(F, **dict({k: w for k, w in A.items() if k not in alt}, **T)))


def _halb(KAT, NM):
    """AKKU_RICHTUNG_V1: die Rollen, deren Haelfte eines Werts mit Vorzeichen ein Mensch eingerichtet hat (nicht evccs eigener Wert)."""
    from . import kern as _kern
    return _kern.akku_halb_heute(KAT, NM)


def quellen_liste(f):
    """LISTE_NORM_V1, rein: Form einer Listen-Rolle -> [Quelle, ...], [] wenn sie keine Liste traegt."""
    f = f if isinstance(f, dict) else {}
    return [f['quelle']] if isinstance(f.get('quelle'), str) else [x for x in f.get('summe') or () if isinstance(x, str)]


def quelle_statt_norm(S, NM, alle=False, KAT=None):
    """ROLLEN_NORM_V1 (21.12.2026): S (standort_aus_anzeige) mit der Quelle statt der internen Norm-Entity (NM = normierung des Standorts, GET standort).
    alle: auch Summe (Liste der Quellen) und Paar (Bezug; die Einspeisung in S['minus']) -- sonst bleiben sie, der Dialog fuehrt ihre Form selbst. Ebenso (KAT) Laden und Entladen
    aus einem Wert mit Vorzeichen (AKKU_RICHTUNG_V1); evccs eigener faellt."""
    if S is None or not isinstance(NM, dict):
        return S
    W, minus = dict(S.get('wahl') or {}), {}
    halb = _halb(KAT, NM) if KAT is not None else {}
    for k, e in (KAT or {}).get('eintraege', {}).items():   # AUS_TEXT_WAHL_V1: diese Rolle leitet die App selbst aus einem Text ab (norm.rollen_aus_text), sie steht nur in der Anzeige -- als Wahl kaeme sie ohne ihre Umrechnung in den Entwurf, und "Neu konfigurieren" bliebe haengen
        if e.get('aus_text') and k not in NM and '.es_norm_' in str(W.get(k) or ''):
            del W[k]
    for k, f in NM.items():
        if isinstance(f, dict) and isinstance(W.get(k), list) and any('.es_norm_' in str(x) for x in W[k]):   # LISTE_NORM_V1: die Quellen einer Liste, auch ohne alle -- die Form entsteht beim Bauen neu
            W[k] = quellen_liste(f)
            continue
        if not isinstance(f, dict) or not isinstance(W.get(k), str) or '.es_norm_' not in W[k]:
            continue
        if k in halb:
            W[k] = (f['quelle'] if isinstance(f.get('quelle'), str) else list(f.get('summe') or ())) if alle else W[k]   # AKKU_MEHRERE_V1
        elif f.get('nur'):   # AKKU_EVCC_V1: eine Haelfte eines Werts mit Vorzeichen waehlt niemand -- kern.akku_teilen setzt sie beim Bauen wieder
            del W[k]
        elif isinstance(f.get('quelle'), str):
            W[k] = f['quelle']
        elif alle and isinstance(f.get('summe'), list):
            W[k] = list(f['summe'])
        elif alle and isinstance(f.get('paar'), list) and len(f['paar']) == 2:
            W[k], minus[k] = f['paar']
    return dict(S, wahl=W, minus=minus)


def umgekehrt(st):
    """HINWEIS_KLAR_V1, rein: welche Rollen die App heute umkehrt -> {Schluessel}: aus umkehren und, wo der Sensor dazu umgerechnet wird (kW), aus der Umrechnung."""
    U, N = (st or {}).get('umkehren'), (st or {}).get('normierung')
    return {k for k in (U if isinstance(U, list) else ()) if isinstance(k, str)} | {k for k, f in (N.items() if isinstance(N, dict) else ()) if isinstance(f, dict) and f.get('umkehren') is True}


def heute_rollen(S, NM, KAT=None):
    """HEUTE_BLEIBT_V1 (22.12.2026, dritter Blick des Zweitpruefers), rein: die Entities des Standorts S (standort_aus_*; NM seine Umrechnungen) -> {entity: [rolle]}; Quellen
    statt Norm-Entity, gemessene Geraete mit []."""
    from . import kern as _kern
    S = quelle_statt_norm(S, NM, alle=True, KAT=KAT) or {}
    E = {x: [] for x in S.get('geraete') or []}
    for W in (S.get('wahl') or {}, S.get('minus') or {}):
        for k, w in sorted(W.items()):
            for x in liste(w):
                if x == _kern.preis_fest_eid():   # PREIS_ZEITEN_V1: gibt es in Home Assistant nie
                    continue
                if '.es_norm_' not in x and k not in E.setdefault(x, []):
                    E[x].append(k)
    return E


def heute_marken(Z, HR, KAT):
    """HEUTE_BLEIBT_V1: was heute eingerichtet ist, traegt in den Zustaenden Z 'heute' (seine Rollen). Kennt Home Assistant es gerade nicht (Integration entfernt oder noch
    nicht geladen, Entity umbenannt), steht es wie eine Entity ohne Wert da ('heute_fehlt'): es bleibt waehlbar und vorgewaehlt, statt dass die Suche eine andere
    an seine Stelle setzt. Aendert Z."""
    K = KAT['eintraege']
    for x, L in (HR or {}).items():
        if x in Z and not Z[x].get('heute_fehlt'):
            Z[x] = dict(Z[x], heute=list(L))
            continue
        e = next((K[k] for k in L if k in K), {'einheit': 'W', 'klasse': {'device_class': 'power'}} if not L else {})
        at = dict(e.get('klasse') or {})
        u = next(iter(e.get('zustand_aus') or ()), None) if x.startswith('sensor.') and e.get('zustand_aus') else e.get('einheit')
        if u is not None:
            at['unit_of_measurement'] = u
        Z[x] = {'entity_id': x, 'state': 'unavailable', 'attributes': at, 'last_updated': None, 'heute': list(L), 'heute_fehlt': True}
    return Z


def _ohne_wert(z):
    """Home Assistant kennt die Entity nicht, sie liefert gerade nichts oder nennt keine Einheit."""
    z = z if isinstance(z, dict) else {}
    return str(z.get('state')).lower() in ('unknown', 'unavailable', 'none', '') or bool(z.get('heute_fehlt')) or not (z.get('attributes') or {}).get('unit_of_measurement')


def norm_behalten(S, NM, Z, KAT):
    """NORM_BEHALTEN_V1 (Zweitpruefer 22.12.2026), rein: Entwurf S; eine Umrechnung von heute (NM) bleibt, wenn der Mensch dieselbe Quelle gewaehlt hat und sie
    gerade nichts liefert (nach einem Neustart fehlen Einheit und Attribute) -- sonst ginge mit ihr Umrechnung oder Aufschlag verloren."""
    from copy import deepcopy
    from . import kern as _kern
    K, N = KAT['eintraege'], _kern._A()._norm
    da, neu = dict(S.get('normierung') or {}), {}
    D = {d.get('platz'): d for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    for k, f in (NM or {}).items():
        e = K.get(k) or {}
        q = f.get('quelle') if isinstance(f, dict) else None
        d = D.get(e.get('platz'))
        z = ((Z or {}).get(q) or {}) if isinstance(q, str) else {}
        if k in da and ('zustand_aus' in e or 'zustand_text' in e) and z.get('heute_fehlt') and isinstance(da[k], dict) and da[k].get('quelle') == q:   # ZUSTAND_TEXT_V1: Home Assistant kennt sie gerade nicht -- geraten ist die Einheit, gewusst die Form von heute
            neu[k] = (e['platz'], e['feld'], deepcopy(f)); continue
        if e.get('liste') and k not in da and d is not None and quellen_liste(f) and (d.get('rollen') or {}).get(e.get('feld')) == quellen_liste(f):   # LISTE_NORM_V1: fehlt eine Quelle gerade, fehlt ihre Einheit
            if any(_ohne_wert((Z or {}).get(x)) for x in quellen_liste(f)):
                neu[k] = (e['platz'], e['feld'], deepcopy(f))
            continue
        if k in da or not isinstance(q, str) or d is None or (d.get('rollen') or {}).get(e.get('feld')) != q:
            continue
        if str(z.get('state')).lower() in ('unknown', 'unavailable', 'none', '') or f.get('reihe') or f.get('an_wenn_text'):   # ZUSTAND_TEXT_V1: auch, wenn er gerade einen Text zeigt, den die App nicht kennt
            neu[k] = (e['platz'], e['feld'], deepcopy(f))
    halb = {k: f for k, f in (NM or {}).items() if isinstance(f, dict) and f.get('nur') and k in K and K[k].get('platz') in D and k not in _halb(KAT, NM)}   # AKKU_EVCC_V1: evcc ist gerade weg
    if halb and not any((D[K[k]['platz']].get('rollen') or {}).get(K[k]['feld']) or k in (S.get('fehlt_hier') or ()) for k in halb):
        neu.update({k: (K[k]['platz'], K[k]['feld'], deepcopy(f)) for k, f in halb.items()})
    if not neu:
        return S
    S = deepcopy(S)
    D = {d.get('platz'): d for d in S['dinge'] if d.get('platz')}
    for k, (p, fe, f) in neu.items():
        D[p]['rollen'][fe] = N.rolle_wert(k, K[k])
        S.setdefault('normierung', {})[k] = f
        if k in (S.get('umkehren') or []):
            S['umkehren'] = [x for x in S['umkehren'] if x != k]
    return S


def kennwerte_geaendert(S, stand, antworten, leer=()):
    """KENNWERT_WEG_V1 (Zweitpruefer 22.12.2026), rein: Entwurf S -> S mit 'kennwerte_geaendert' {platz: [kennwert]} -- was gegen heute (stand: kennwerte,
    antworten, geaendert) anders ist oder wegfaellt. Das Uebernehmen behaelt sonst jeden Kennwert, den der Entwurf nicht nennt: ein Heizstab, der vom Puffer ins
    Warmwasser zieht, bliebe im Plan am Puffer. leer: Angaben, die der Mensch geleert hat. Was die Antworten nicht aendern, bleibt wie heute."""
    from copy import deepcopy
    from . import kern as _kern
    # die Plaetze, die es wirklich gibt: ein Puffer ohne Fuehler steht in den Antworten, aber weder am Standort noch im Entwurf
    baum = lambda a, da: _kern.baum_kennwerte(a, set(_kern.baum(a)[0]) & set(da))
    alt, neu, KW = baum(stand['antworten'], stand['plaetze']), baum(antworten, {d.get('platz') for d in S.get('dinge') or []}), stand['kennwerte']
    HB = _kern.hausbild()   # HAUSBILD_V1: sagte der Standort von heute nicht alles, hat erst die Antwort den Weg der W\u00e4rme bestimmt
    offen = HB is not None and any(str(k).startswith(_kern.HB_VOR) for k in stand['antworten']) and bool(HB.runde(HB.aus_text(stand['antworten'])))
    weg = lambda x: {p: k['speicher'] for p, k in x.items() if (k or {}).get('speicher')}
    S = deepcopy(S); W = {}
    for d in S.get('dinge') or []:
        p = d.get('platz')
        if not p:
            continue
        H, N = KW.get(p) or {}, d.setdefault('kennwerte', {})
        L = set(((stand.get('geaendert') or {}).get(p)) or ())
        for k, w in H.items():
            a_, n_ = (alt.get(p) or {}).get(k), (neu.get(p) or {}).get(k)
            if n_ is not None and a_ == n_ and w != n_:   # dieselbe Antwort wie vorher: der Wert des Standorts gilt
                N[k] = w
            if (k in N and N[k] != w) or (k not in N and ((a_ is not None and n_ is None and (w == a_ or k == 'zapf_kwh_tag')) or (offen and n_ is None and k == 'speicher') or '%s.%s' % (p, k) in leer)):
                L.add(k)
        if HB is not None and weg(alt) == weg(neu) and 'speicher' in H and 'speicher' not in N and 'speicher' not in L:   # WEG_AUS_ENTWURF_V1: der Motor nimmt den Weg der W\u00e4rme nur aus dem Entwurf -- was die Antworten nicht \u00e4ndern, steht darum da
            N['speicher'] = H['speicher']
        if N.get('speicher') and 'speicher' not in H:   # VERKNUEPFT_V1: unter Konfigurieren abgew\u00e4hlt ('' im Overlay), hier wieder gew\u00e4hlt -- die Antwort von jetzt gilt
            L.add('speicher')
        if L:
            W[p] = sorted(L)
    if W:
        S['kennwerte_geaendert'] = W
    return S


LEER_ROLLEN = 'leer.rollen'   # FELD_LEER_V1: Antwort im Entwurf: die Rollen, die der Mensch geleert hat, mit Komma


def leer_gespeichert(Q, st, wahl, KAT):
    """FELD_LEER_V1 (26.12.2026), rein: was der Mensch geleert hat -> {Rolle}: in der Einrichtung (Q = Entwurf oder GET standort: Antwort leer.rollen) oder unter Konfigurieren (Overlay
    der App: Rolle null). Was heute wieder einen Wert hat (wahl), zaehlt nicht."""
    A = (Q or {}).get('antworten') if isinstance(Q, dict) else None
    L = set(str((A if isinstance(A, dict) else {}).get(LEER_ROLLEN) or '').split(','))
    ov = (st or {}).get('overlay') if isinstance(st, dict) else None
    R = ov.get('rollen') if isinstance(ov, dict) else None
    L |= {k for k, w in (R if isinstance(R, dict) else {}).items() if w is None}
    return {k for k in L if k in KAT['eintraege'] and not (wahl or {}).get(k)}


def fehlt_gespeichert(Q, KAT):
    """FEHLT_HIER_V1: fehlt_hier (Entwurf oder GET standort) -> set der Rollen des Katalogs, sonst leer."""
    L = (Q or {}).get('fehlt_hier') if isinstance(Q, dict) else None
    A = (Q or {}).get('antworten') if isinstance(Q, dict) else None
    L = (L if isinstance(L, list) else []) + ([x for k, w in A.items() if isinstance(k, str) and k.startswith('weg.') and isinstance(w, str) for x in w.split(',')] if isinstance(A, dict) else [])
    return {k for k in L if isinstance(k, str) and rolle_gueltig(KAT, k)[0]}


def weg_werte(Q, KAT, Z):
    """WEG_SONST_V1 (23.12.2026): was der Mensch an einem Teil gewaehlt hat, das nur mit einem anderen wegfiel (antworten weg.wert.<rolle>) -> {rolle: entity | [entity]}, nur was Home
    Assistant heute kennt."""
    A, R = (Q or {}).get('antworten') if isinstance(Q, dict) else None, {}
    for k, w in (A if isinstance(A, dict) else {}).items():
        k = k[9:] if isinstance(k, str) and k.startswith('weg.wert.') else ''
        L = [x for x in w.split(',') if x] if isinstance(w, str) else []
        if L and rolle_gueltig(KAT, k)[0] and all(x in (Z or {}) for x in L) and (KAT['eintraege'][k].get('liste') or len(L) == 1):
            R[k] = L if KAT['eintraege'][k].get('liste') else L[0]
    return R


def liste(w):
    """Der Wert einer Rolle (Entity, Liste oder nichts) -> [entity]."""
    return [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]


def wahl_vor(S, Z):
    """Die Zuordnung des Standorts, soweit Home Assistant die Entities kennt -> {rolle: entity | [entity]} (eine Liste nur mit bekannten Entities)."""
    out = {}
    for k, w in sorted(((S or {}).get('wahl') or {}).items()):
        if isinstance(w, list):
            ws = [x for x in w if x in Z]
            if ws and len(ws) == len(w):
                out[k] = ws
        elif w in Z:
            out[k] = w
    return out


def seite_der_rolle(KAT, rolle, antworten):
    """Die Werte-Seite, auf der die Rolle steht (kern.WERTE, kern.STEUERUNG, geraete) -> (gid, '') oder (None, Grund)."""
    from . import kern as _kern
    ok, grund = rolle_gueltig(KAT, rolle)
    if not ok:
        return None, grund
    e = KAT['eintraege'][rolle]
    p = e['platz']
    PL = KAT.get('plaetze') or {}
    art = (PL.get(p) or {}).get('art')
    if art == 'verbraucher':   # die gemessenen Geraete haengen am Knoten geraete, nie an einem Platz des Baums
        return (_kern.GERAETE_KNOTEN, '') if antworten.get(_kern.GERAETE_KNOTEN) == 'ja' else (None, 'keine Geraete im Baum')
    pl_baum = _kern.baum(antworten)[0]
    if not (p in _kern.IMMER or p in pl_baum or (_kern.kessel_da(antworten) if p == _kern.KESSEL_PLATZ else art == 'umgebung')):
        return None, 'Platz nicht im Baum'
    if rolle in _kern.stellweg_aus(KAT, antworten):
        return None, 'wird hier nicht gesteuert'
    if e.get('adapter') in (KAT.get('adapter') or {}):
        return _kern.STEUERUNG, ''
    if p in _kern.umgebung_plaetze(PL):
        return 'umgebung', ''
    for gid, gpl in _kern.WERTE:
        if p in gpl:
            return gid, ''
    return None, 'keine Werte-Seite'


def einsprung(KAT, seiten, rolle, antworten, ohne_frage=()):
    """Die Werte-Seiten (kern.werte_seiten) mit der Rolle als erstem Feld ihrer Seite -> (seiten, index, ''); fehlt ihre Seite (alle Werte dort sicher
    erkannt), kommt sie an ihrer Stelle der Reihenfolge dazu. Ohne Einsprung (seiten unveraendert, None, Grund). Eine sicher erkannte Rolle zaehlt dann
    nicht mehr als sicher (sie ist ein Feld)."""
    from . import kern as _kern
    gid, grund = seite_der_rolle(KAT, rolle, antworten)
    if gid is None:
        return seiten, None, grund
    S = [(g, list(r), n) for g, r, n in seiten]
    for i, (g, r, n) in enumerate(S):
        if g == gid:
            if gid != _kern.GERAETE_KNOTEN:
                S[i] = (g, [rolle] + [x for x in r if x != rolle], n - (1 if rolle in ohne_frage and rolle not in r and n > 0 else 0))
            return S, i, ''
    if gid == _kern.GERAETE_KNOTEN:
        return seiten, None, 'keine Geraete-Seite'
    reihe = [g for g, _p in _kern.WERTE] + [_kern.STEUERUNG]
    j = next((i for i, (g, _r, _n) in enumerate(S) if g in reihe and reihe.index(g) > reihe.index(gid)), len(S))
    S.insert(j, (gid, [rolle], 0))
    return S, j, ''


def name_eigen(e):
    """NAME_STATT_KENNUNG_V1 (31.12.2026, Durchgaenge ohne Vorwissen: beim Uebernehmen standen Kennungen statt Namen), rein: wie ein Wert heisst, den die App selbst holt oder rechnet
    (Home Assistant kennt ihn nicht) -> Text oder None."""
    from . import kern as _kern
    return {_kern.PROGNOSE_APP: _kern.PROGNOSE_APP_NAME, _kern.PROGNOSE_EVCC: 'Solar-Prognose aus evcc', _kern.BOERSE_EID: 'B\u00f6rsenpreis, den die App holt', _kern.preis_fest_eid(): 'dein eingetragener Preis'}.get(e) \
        or ('von der App berechnet' if str(e).startswith(('sensor.es_norm_', 'binary_sensor.es_norm_')) else None)


def doppelt_klar(KAT, name_von, grund):
    """DOPPELT_KLAR_V1 (31.12.2026, Durchgang ohne Vorwissen), rein: die App lehnt einen Messwert ab, der schon woanders steht, und nennt dabei nur Kennungen ("geraet.x_w und pv.w: dieselbe Entity sensor.y")
    -> derselbe Satz mit Namen. Jeder andere Grund bleibt, wie er ist."""
    import re
    E = (KAT or {}).get('eintraege') or {}

    def rolle(k):
        e = E.get(k.split('[')[0]) or {}
        return '\u201e%s\u201c' % str(e.get('anzeige') or e.get('text')).split(' (')[0] if e else 'ein Ger\u00e4t'

    def satz(m):
        a, b = dict.fromkeys((rolle(m[1]), rolle(m[2]))), '\u201e%s\u201c' % (name_von(m[3]) or name_eigen(m[3]) or m[3])
        if m[1] != m[2] and m[1].startswith('Ding ') and m[2].startswith('Ding '):
            a = ('ein Ger\u00e4t', 'ein zweites')
        return '%s ist schon zugeordnet und kann nicht %s. Bitte w\u00e4hle einen anderen Messwert.' % (b, 'zugleich f\u00fcr %s gelten' % ' und '.join(a) if len(a) > 1 else 'zweimal f\u00fcr %s z\u00e4hlen' % next(iter(a)))
    K_ = r'(Ding [^\s:]+|[\w.]+(?:\[\d+\])?)'
    return re.sub(K_ + ' und ' + K_ + r': dieselbe Entity ([a-z_]+\.[a-z0-9_]+)[.;]?', satz, str(grund))


def aenderungen(KAT, einzeln, name_von):
    """UEB_KLARTEXT_V1 (25.12.2026, Nutzer nach dem Uebernehmen: mir ist nicht klar, was uebernommen ist und was nicht), rein: die Antwort der App (einzeln: anders, gleich) ->
    {'anders': [{'art', 'platz', 'teil', 'was', 'alt', 'neu'}], 'gleich': [Teil], 'mehr': n}. alt/neu None = gab es nicht bzw. faellt weg; mehr = Aenderungen ohne Namen fuer Laien.
    name_von(entity) -> ihr Name in Home Assistant."""
    from . import kern as _kern
    from .teile import NAMEN   # der Teil heisst wie in der Uebersicht
    PL, K = KAT.get('plaetze') or {}, KAT.get('eintraege') or {}
    E = einzeln if isinstance(einzeln, dict) else {}
    texte = {}

    def teil(p, text=None):
        if text and text != (PL.get(p) or {}).get('text'):
            texte[p] = str(text).split(' (')[0]
        return texte.get(p) or NAMEN.get(p) or str((PL.get(p) or {}).get('text') or (p[5:] if p.startswith('ding_') else p)).split(' (')[0]

    def sensoren(L, L2):
        if not L:
            return None
        n = lambda x: name_von(x) or name_eigen(x) or '%s (in Home Assistant gerade nicht da)' % x   # noqa: E731
        N = [n(x) for x in L]
        if L2 and sorted(N) == sorted(n(x) for x in L2):   # derselbe Name: dann sagt nur die Kennung, was anders ist
            N = ['%s (%s)' % (n(x), x) for x in L]
        return ' + '.join(N)

    def zahl(w, e):
        if w is None:
            return None
        if isinstance(w, bool):
            return 'ja' if w else 'nein'
        if isinstance(w, (int, float)):
            u = str((e or {}).get('einheit') or '')
            return (_kern._zahl_text(w) + ('' if u in ('', '1') else ' ' + u))   # noqa: SLF001
        if isinstance(w, list) and all(isinstance(x, list) and len(x) == 2 for x in w):
            return ', '.join('%s bis %s Uhr' % (x[0], x[1]) for x in w) or None
        return None

    def steller(sw, w):
        return _kern.STELLER_TEXT.get(w) or _kern.GRIFF_STELLER_TEXT.get(sw) or _kern.STELLEN_STELLER_TEXT
    A, mehr = [], 0
    from .basis.hausbild import ANDERE
    direkt = dict(ANDERE)['strom']   # KESSEL_V1: Strom direkt ist kein Teil des Kessels
    T_ = {x[1]: x for x in E.get('anders') or [] if isinstance(x, list) and len(x) == 4 and x[0] == 'teil'}
    dopp = 'andere' in T_ and _kern.KESSEL_PLATZ in T_ and (T_['andere'][3] is None) == (T_[_kern.KESSEL_PLATZ][3] is None)   # KESSEL_V1: derselbe Kessel als Kasten im Bild und mit Messwerten -- eine Zeile
    if dopp:
        N_ = str(T_['andere'][3] or T_['andere'][2]).split(' + ')
        teil(_kern.KESSEL_PLATZ, ' + '.join(n for n in N_ if n != direkt))
        dopp = direkt not in N_ or 'direkt'
    for x in E.get('anders') or []:
        if not (isinstance(x, list) and len(x) == 4) or dopp is True and x[:2] == ['teil', 'andere']:
            continue
        art, k, alt, neu = x
        if dopp == 'direkt' and x[:2] == ['teil', 'andere']:
            alt, neu = alt and direkt, neu and direkt
        if art == 'teil':
            z = {'platz': k, 'teil': teil(k, None if dopp and k == _kern.KESSEL_PLATZ else neu or alt), 'was': None, 'alt': None if alt is None else 'vorhanden', 'neu': None if neu is None else 'vorhanden'}
        elif art in ('wert', 'richtung') and (k in K or '/' in k):
            p = (K.get(k) or {}).get('platz') or k.split('/')[0]
            was = _kern.anzeige(KAT, k) if k in K else 'Leistung'
            z = {'platz': p, 'teil': teil(p), 'was': was, 'alt': sensoren(alt, neu), 'neu': sensoren(neu, alt)} if art == 'wert' else {
                'platz': p, 'teil': teil(p), 'was': was, 'alt': 'umgedreht' if alt else 'wie gemessen', 'neu': 'umgedreht' if neu else 'wie gemessen'}
        elif art == 'umrechnung' and any('aufschlag_ct_kwh' in (x or {}) for x in (alt, neu)):
            p = (K.get(k) or {}).get('platz') or 'netz'
            ct = lambda f: None if _kern.preis_teile(f)[0] is None else _kern._zahl_text(_kern.preis_teile(f)[0]) + ' ct/kWh'   # noqa: SLF001 -- mit Mehrwertsteuer, wie ihn der Mensch eingibt
            z = {'platz': p, 'teil': teil(p), 'was': 'Aufschlag auf den B\u00f6rsenpreis', 'alt': ct(alt), 'neu': ct(neu)}
        elif art == 'nur_bild':   # NUR_BILD_V1 (27.12.2026, Durchgang ohne Vorwissen: "Puffer faellt weg", er steht aber weiter im Bild)
            w = lambda nur: 'steht nur im Bild deines Hauses' if nur else 'plant die App mit'
            z = {'platz': k, 'teil': teil(k), 'was': teil(k), 'alt': w(alt), 'neu': w(neu)}
        elif art == 'baustein':
            z = {'platz': 'hausakku', 'teil': teil('hausakku'), 'was': 'Aus dem Netz laden, wenn der Strom billig ist', 'alt': 'ja' if alt else 'nein', 'neu': 'ja' if neu else 'nein'}
        elif art == 'angabe':
            p, n = k.split('.', 1)
            e = ((PL.get(p) or {}).get('kennwerte') or {}).get(n) or {}
            z = {'platz': p, 'teil': teil(p), 'was': e.get('anzeige'), 'alt': zahl(alt, e), 'neu': zahl(neu, e)}
            wa = _kern.ANGABEN_WAHL.get((p, n))   # "45 \u00b0C bei Frost", gefragt war "Fu\u00dfbodenheizung oder Heizk\u00f6rper?": die Antwort in den Worten der Frage
            if wa and {alt, neu} - {None} <= {x_ for x_, _t in wa[2]}:
                z.update(was=wa[0], alt=dict(wa[2]).get(alt), neu=dict(wa[2]).get(neu))
        elif art == 'ziel':
            e = (KAT.get('ziele') or {}).get(k) or {}
            t = str(e.get('anzeige') or '')
            t = t[:t.index('?') + 1] if '?' in t else t
            W = e.get('werte_anzeige') or {}
            z = {'platz': None, 'teil': 'Ziele', 'was': t or None, 'alt': W.get(alt), 'neu': W.get(neu)}
            if z['alt'] and alt == e.get('vorgabe'):   # vielleicht hat das nie jemand beantwortet: dann galt die Vorgabe
                z['alt'] += ' (voreingestellt)'
        elif art == 'steller':
            p = ((KAT.get('stellwege') or {}).get(k) or {}).get('platz') or k
            z = {'platz': p, 'teil': teil(p), 'was': 'Wer schaltet: ' + ('Ladeziel' if k == 'ladeziel' else str(((KAT.get('stellwege') or {}).get(k) or {}).get('text') or teil(p)).split(':', 1)[0]), 'alt': steller(k, alt), 'neu': steller(k, neu)}
        elif art == 'geraet':
            z = {'platz': k, 'teil': teil(k), 'was': 'Wor\u00fcber geschaltet wird', 'alt': sensoren(alt, neu) or 'bisher', 'neu': sensoren(neu, alt) or 'ge\u00e4ndert'}
        else:
            z = None
        if z is None or (art != 'teil' and not z['was']) or z['alt'] == z['neu']:
            mehr += 1
            continue
        A.append(dict(z, art=art))
    return {'anders': A, 'gleich': list(dict.fromkeys(teil(p, None if p in PL else t) for p, t in E.get('gleich') or [])), 'mehr': mehr}
