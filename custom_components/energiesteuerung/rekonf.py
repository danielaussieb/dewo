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

VERSION = 'REKONF_V1'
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
        if not isinstance(d, dict):
            continue
        p = d.get('platz')
        R = d.get('rollen') if isinstance(d.get('rollen'), dict) else {}
        verb = p is None or (PL.get(p) or {}).get('art') == 'verbraucher'
        if isinstance(p, str) and p in PL and p not in pl:
            pl.append(p)
        for f, r in sorted(R.items()):
            if not isinstance(r, dict):
                continue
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
            if k in NM and isinstance(NM[k], dict) and isinstance(NM[k].get('quelle'), str) and isinstance(w, str) and '.es_norm_' in w:
                w = NM[k]['quelle']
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
    if (set(_kern.baum(G)[0]) & pb) - weg != set(plaetze or ()) & pb:
        return A
    # was der Standort heute zeigt (Heizkurve, Netzladen, Geraete), geht vor einer aelteren Antwort: ein altes Nein naehme sonst gesetzte Werte still weg
    G = {k: w for k, w in G.items() if k == _kern.HEIZ_WAHL_ID or not (k in A and (k.startswith('frage.') or (w == 'nein' and A[k] != 'nein')))}
    return dict({k: w for k, w in A.items() if k not in G or k.startswith('adapter.')}, **G)


def quelle_statt_norm(S, NM, alle=False):
    """ROLLEN_NORM_V1 (21.12.2026): S (standort_aus_anzeige) mit der Quelle statt der internen Norm-Entity (NM = normierung des Standorts, GET standort).
    alle: auch Summe (Liste der Quellen) und Paar (Bezug; die Einspeisung in S['minus']) -- sonst bleiben sie, der Dialog fuehrt ihre Form selbst."""
    if S is None or not isinstance(NM, dict):
        return S
    W, minus = dict(S.get('wahl') or {}), {}
    for k, f in NM.items():
        if not isinstance(f, dict) or not isinstance(W.get(k), str) or '.es_norm_' not in W[k]:
            continue
        if isinstance(f.get('quelle'), str):
            W[k] = f['quelle']
        elif alle and isinstance(f.get('summe'), list):
            W[k] = list(f['summe'])
        elif alle and isinstance(f.get('paar'), list) and len(f['paar']) == 2:
            W[k], minus[k] = f['paar']
    return dict(S, wahl=W, minus=minus)


def fehlt_gespeichert(Q, KAT):
    """FEHLT_HIER_V1: fehlt_hier (Entwurf oder GET standort) -> set der Rollen des Katalogs, sonst leer."""
    L = (Q or {}).get('fehlt_hier') if isinstance(Q, dict) else None
    A = (Q or {}).get('antworten') if isinstance(Q, dict) else None
    L = (L if isinstance(L, list) else []) + ([x for k, w in A.items() if isinstance(k, str) and k.startswith('weg.') and isinstance(w, str) for x in w.split(',')] if isinstance(A, dict) else [])
    return {k for k in L if isinstance(k, str) and rolle_gueltig(KAT, k)[0]}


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
    if not (p in _kern.IMMER or p in pl_baum or art == 'umgebung'):
        return None, 'Platz nicht im Baum'
    if rolle in _kern.stellweg_aus(KAT, antworten):
        return None, 'wird hier nicht gesteuert'
    if e.get('adapter') in (KAT.get('adapter') or {}):
        return _kern.STEUERUNG, ''
    if art == 'umgebung':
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
