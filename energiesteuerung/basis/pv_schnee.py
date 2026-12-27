#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.pv_schnee -- PV_SCHNEE_V1 (26.12.2026, Nutzer 11:38 "sagt ja eher nichts wie lange der Schnee liegt.. und das ist zumindest bei mir ja je nach pv Flaeche sehr
unterschiedlich", 11:41 "Waeren dann ja sogar einzelne mppts einzutragen"; BAU_2026-12-70_PREIS_PV Par. 17): wie lange der Schnee liegt, je Modulflaeche.

Bis dahin gab es EINE Schneedecke fuer die ganze Anlage (waermefelder WEITBLICK_V1), jeden Tag neu aus der Schneehoehe am Boden. Hier traegt jede Flaeche ihren eigenen Stand ueber
die Tage: bedeckt durch Neuschnee, frei nach genug Waerme und Sonne auf IHRER Ebene; je steiler, desto eher rutscht er ab, eine Fassade bleibt frei. Hat eine Flaeche einen
Messwert (Kennwert dach<n>_mess, ein oder mehrere Eingaenge des Wechselrichters; sonst der Messwert ihres Wechselrichters), entscheidet die Messung: liefert sie wieder, ist sie frei,
die anderen bleiben bedeckt; liefert sie nichts, obwohl die Rechnung sie frei nennt und Schnee lag, bleibt sie bedeckt. An einem gemeinsamen Eingang wird eine
bedeckte Flaeche erst frei, wenn mehr ankommt, als die schon freien allein bringen. Ein Messwert zaehlt erst nach einer stillen Nacht: bringt oder nimmt er auch im Dunkeln etwas,
steckt ein Akku darin; der Messwert eines ganzen Wechselrichters zaehlt in einem Haus mit Hausakku nur, wenn jemand gesagt hat, ob der Akku darin steckt (Kennwert wr<k>_akku,
HYBRID_PV_V1): steckt er darin, rechnet module_w ihn heraus, und es zaehlen nur Messungen, bei denen er gerade nichts abgibt. Jeder Lauf rechnet die letzten zwei Tage mit dem Wetter von jetzt neu, die Urteile
der Messung zu ihrer Stunde: so zaehlt auch Schnee, den die Vorhersage erst nachtraeglich nennt. Ein 'frei' der Messung ist kein Freibrief: kommt danach nichts mehr und laege nach dem
Wetter allein noch Schnee, ist die Flaeche wieder bedeckt (auch an einem Nebeltag; zwei sonnige Stunden machen sie wieder frei).

Die Grenzwerte sind am Winter 2025/26 des Referenzstandorts eingestellt (gemessene Leistung von Flaechen mit 3, 5 und 41 Grad gegen das Wetter derselben Stunden, 30.12. bis 25.02.):
Summe der Abweichungen je Tag 284 kWh ohne und 257 kWh mit Messwert gegen 388 bis 400 kWh der einen Decke, fuer den naechsten Tag 290 und 279 gegen 430 bis 439. Ein Winter, ein Ort.

Die App (start.py PV_SCHNEE_APP_V1) legt zustand() alle fuenf Minuten als sensor.es_pv_schnee ins Lesetor. weit_schnee hat die Form des Waermeplans ('h', 'h_frei', 'start', 'rest'), je
Tag 24 Zahlen: Ertrag mit Schnee / Ertrag ohne Schnee der ganzen Anlage, je Stunde und je Wechselrichter begrenzt (basis/pv_ersatz.kappen). Als Verhaeltnis gilt es auch fuer eine
fremde Prognose, die ihre Flaechen nicht einzeln nennt. frei_ab: ab diesem Verhaeltnis gemessen/Prognose der ganzen Anlage sind auch die nicht gemessenen Flaechen frei -- umso hoeher, je
mehr die schon freien davon allein erklaeren (ohne freie Flaeche 0,6 wie vt_10 SCHNEE_FREI_R). Ein Messwert einer Flaeche zaehlt nie in die Leistung der Anlage.
Wetter: die Abfragen der eigenen Prognose (basis/pv_ersatz.url mit Schnee und den letzten VOR_TAGE Tagen), kein eigener Abruf. Rein, ohne Netz und Dateien."""
import datetime as _dt
import hashlib
import json
import math
import sys

try:
    from basis import pv_ersatz as _pe
    from basis import norm as _no
except ImportError:
    import norm as _no
    import pv_ersatz as _pe

FASSUNG = 'PV_SCHNEE_V1'
EID = 'sensor.es_pv_schnee'
VOR_TAGE = _pe.SCHNEE_VOR_TAGE
TAGE = 7                # heute + 6, wie der Weitblick
STEIL_GRAD = 75.0       # ab hier haelt sich kein Schnee (Fassade, Balkon)
NEU_CM_H = 0.3          # so viel Neuschnee in einer Stunde bedeckt die Module ...
NEU_CM_12H = 0.7        # ... oder so viel in zwoelf Stunden (leiser Dauerschnee) ...
LEICHT_CM = 0.2         # so viel Schnee seit der letzten Messung 'frei' genuegt, wenn die Messung selbst nichts mehr sieht (Reif, Eis, leiser Schnee)
NEU_T_MAX_C = 1.0       # ... bei hoechstens dieser Temperatur
BODEN_M = 0.01          # so viel Schnee am Boden heisst: es liegt noch welcher in der Naehe
BODEN_START_M = 0.02    # so viel heisst beim ersten Lauf: auch auf den Modulen (duenne Reste am Boden liegen im Frost noch wochenlang, wenn die Module laengst frei sind)
BODEN_NACH_H = 6        # der schneefreie Boden (halbes BODEN_M) gibt die Module fruehestens so lange nach dem letzten Neuschnee frei
PUNKTE_K = 1.0          # Tauen: Punkte je Grad ueber null und Stunde ...
PUNKTE_W = 0.01         # ... und je W/m2 auf der Ebene der Module und Stunde ...
SONNE_T_C = 5.0         # ... die Sonne voll ab null Grad, bei so viel Frost gar nicht mehr, dazwischen anteilig
PUNKTE_30 = 25.0        # so viele Punkte machen eine Flaeche mit 30 Grad frei
PUNKTE_MAX = 60.0       # je steiler, desto weniger (1/sin der Neigung, wie der Hangabtrieb), flach hoechstens so viele
REST = 0.1              # was eine bedeckte Flaeche noch bringt
FREI_AB = 0.4           # gemessen / schneefrei erwartet: ab hier liefert die Flaeche wieder ...
BEDECKT_BIS = 0.15      # ... bis hier liegt noch Schnee darauf, dazwischen sagt die Messung nichts
FREI_R = 0.6            # wie vt_10 SCHNEE_FREI_R
SONNE_W_JE_KWP = 20.0   # eine Stunde zaehlt erst mit so viel erwarteter Leistung
SONNE_WH_JE_KWP = 100.0   # so viel erwarteter Ertrag gehoert zu einem Urteil ...
URTEIL_H = 2            # ... aus mindestens so vielen Stunden ...
URTEIL_SICHER_H = 4     # ... so viele, wo eine andere freie Flaeche am selben Messwert mitliefert (und jede davon muss es tragen) ...
GEMEINSAM_K = 1.3       # so viel heller als vorhergesagt darf es sein, ohne dass eine freie Flaeche ihre bedeckte Nachbarin am selben Messwert frei spricht
URTEIL_ALT_H = 30       # ... die hoechstens so lange her sind
PROBEN_MIN = 6          # so viele Messungen braucht eine Stunde (Takt 5 min: die halbe Stunde)
SPUR_TAGE = 2           # so lange nach dem letzten Schnee am Boden glaubt die App einer stummen Flaeche noch den Schnee
NACHT_W, NACHT_W_JE_KWP = 5.0, 4.0   # bringt ein Messwert nachts im Mittel mehr (oder nimmt er so viel), steckt ein Akku darin: er sagt nichts ueber die Module. Unter dem, was am Tag schon
                        # fuer ein Urteil reicht (FREI_AB x SONNE_W_JE_KWP = 8 W je kWp); reine PV-Wechselrichter am Referenzstandort: nachts 0 bis 2 W
NACHT_TAGE, AKKU_TAGE = 7, 60   # so lange gilt eine stille Nacht; so lange die Beobachtung, dass ein Akku darin steckt (im Winter ist er oft tagelang leer)
HALTEN_H = 48
RUECK_H = 48            # so weit rechnet jeder Lauf mit dem Wetter von jetzt neu: eine Vorhersage, die den Schnee zu spaet oder zur falschen Stunde nannte, wird so berichtigt
ANTEIL_MAX = 3.0        # misst der Messwert ein Vielfaches des Erwarteten, gehoert er nicht zu dieser Flaeche (falsche Einheit, ganze Anlage)
HYBRID_JA, HYBRID_NEIN = 1, 2   # HYBRID_PV_V1: Kennwert wr<k>_akku: der Messwert traegt den Hausakku mit; er zeigt nur die Module; 0 = weiss niemand
ANTEIL_MIN = 0.1        # was eine Flaeche am gemeinsamen Messwert ausmachen muss, damit er etwas ueber sie sagt


def _zahl(x):
    return _pe._zahl(x)


def reihen(antwort):
    """Antwort von Open-Meteo -> {Stundenanfang unix: (W/m2, Grad, cm Neuschnee, m Schneehoehe oder None)}. Strahlung und Neuschnee gelten fuer die Stunde VOR ihrem Zeitstempel."""
    h = (antwort or {}).get('hourly') if isinstance(antwort, dict) else None
    L = [h.get(k) for k in ('time', 'global_tilted_irradiance', 'temperature_2m', 'snowfall', 'snow_depth')] if isinstance(h, dict) else [None]
    if not all(isinstance(x, list) and len(x) == len(L[0]) for x in L):
        raise ValueError('Wetter ohne Schnee')
    R = {}
    for t, g, c, s, d in zip(*L):
        t, g, c = _zahl(t), _zahl(g), _zahl(c)
        if t is not None and g is not None and c is not None:
            R[t - 3600.0] = (max(0.0, g), c, max(0.0, _zahl(s) or 0.0), _zahl(d))
    if not R:
        raise ValueError('Wetter ohne Werte')
    return R


def schwelle(neigung):
    """so viele Tau-Punkte, bis eine Flaeche mit dieser Neigung frei ist"""
    s = math.sin(math.radians(max(0.0, min(90.0, neigung))))
    return min(PUNKTE_MAX, PUNKTE_30 * 0.5 / s) if s > 0.0 else PUNKTE_MAX


def _neu(R, h, ab):
    """deckt der Neuschnee der Stunde h die Module zu? ab: Schnee davor zaehlt nicht (da lieferte die Flaeche)"""
    g, c, s, d = R[h]
    if s <= 0.0 or c > NEU_T_MAX_C or h < ab:
        return False
    return s >= NEU_CM_H or sum(R[h - 3600.0 * i][2] for i in range(12) if h - 3600.0 * i in R and h - 3600.0 * i >= ab) >= NEU_CM_12H


def laufen(z, R, stunden, neigung):
    """z = {'b': bedeckt, 'p': Punkte, 'neu': Stunde des letzten Neuschnees, 'ab': ab da zaehlt Neuschnee} -> (z danach, [bedeckt je Stunde]). Aendert z nicht."""
    z, L = dict(z), []
    for h in stunden:
        x = R.get(h)
        if x is not None and neigung < STEIL_GRAD:
            if _neu(R, h, z.get('ab') or 0.0):
                z.update(b=True, p=0.0, neu=h)
            elif z['b']:
                z['p'] += max(0.0, x[1]) * PUNKTE_K + x[0] * PUNKTE_W * max(0.0, min(1.0, 1.0 + x[1] / SONNE_T_C))
                if z['p'] >= schwelle(neigung) or x[3] is not None and x[3] < BODEN_M / 2.0 and h - (z.get('neu') or 0.0) >= BODEN_NACH_H * 3600.0 and not (
                        z.get('q') == 'gemessen' and h - (z.get('m') or 0.0) <= URTEIL_ALT_H * 3600.0):   # der Boden nach dem Wetterdienst ueberstimmt die Messung nicht
                    z.update(b=False, p=0.0)
        L.append(z['b'])
    return z, L


def gruppen(kennwerte, D, akku=False):
    """-> [{'flaechen': [nr], 'sensoren': [entity], 'art': 'flaeche' | 'wr'}]: was zusammen gemessen wird. Flaechen mit einem gemeinsamen Messwert gehoeren zusammen; der Messwert eines
    Wechselrichters gilt nur, wenn keine seiner Flaechen einen eigenen hat. akku: False = kein Hausakku, (Laden, Entladen) = seine zwei Leistungen, True = er ist da, sie fehlen.
    HYBRID_PV_V1: 'grund' = warum der Messwert hier nichts sagt, 'akku' = die zwei Leistungen, die aus dem Ausgang herauszurechnen sind."""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    G = []
    hyb = {w: int(_zahl(k.get('wr%d_akku' % w)) or 0) if akku else HYBRID_NEIN for w in {int(_zahl(k.get('dach%d_wr' % d['nr'])) or 0) for d in D} if w > 0}
    aus = {x.strip(): w for w, a in hyb.items() if akku and a == HYBRID_JA for x in str(k.get('wr%d_mess' % w) or '').split(',') if x.strip()}   # HYBRID_PV_V1: diese Ausgaenge tragen den Akku mit
    for d in D:
        S = [e for e in (x.strip() for x in str(k.get('dach%d_mess' % d['nr']) or '').split(',')) if e]
        w = int(_zahl(k.get('dach%d_wr' % d['nr'])) or 0)
        if S and all(aus.get(e) == w for e in S) and not [1 for x in D if int(_zahl(k.get('dach%d_wr' % x['nr'])) or 0) == w for e in str(k.get('dach%d_mess' % x['nr']) or '').split(',') if e.strip() and aus.get(e.strip()) != w]:   # derselbe Ausgang wie an ihrem Wechselrichter: dort ist der Akku herausgerechnet
            continue
        if S:
            g = {'flaechen': [d['nr']], 'sensoren': S, 'art': 'flaeche'}
            for a in [a for a in G if set(a['sensoren']) & set(S)]:
                G.remove(a)
                g['flaechen'], g['sensoren'] = a['flaechen'] + g['flaechen'], a['sensoren'] + g['sensoren']
            G.append(dict(g, sensoren=sorted(set(g['sensoren']))))
    eigen, benutzt = {n for g in G for n in g['flaechen']}, {e for g in G for e in g['sensoren']}
    W = {}
    for d in D:
        W.setdefault(int(_zahl(k.get('dach%d_wr' % d['nr'])) or 0), []).append(d['nr'])
    for g in G:   # der Ausgang steht an einer Flaeche: dort rechnet den Akku niemand heraus
        if set(aus) & set(g['sensoren']):
            g['grund'] = 'in diesem Messwert steckt der Hausakku'
    for w, L in sorted(W.items()):
        S = sorted({e for e in (x.strip() for x in str(k.get('wr%d_mess' % w) or '').split(',')) if e}) if w > 0 else []
        if S and not benutzt & set(S) and not eigen & set(L):
            g = {'flaechen': L, 'sensoren': S, 'art': 'wr'}
            if hyb[w] == HYBRID_JA and list(hyb.values()).count(HYBRID_JA) > 1:
                g['grund'] = 'der Hausakku haengt nur an einem Wechselrichter'
            elif hyb[w] == HYBRID_JA and not isinstance(akku, (list, tuple)):
                g['grund'] = 'Laden und Entladen des Hausakkus misst niemand'
            elif hyb[w] == HYBRID_JA:
                g['akku'] = list(akku)
            elif set(aus) & set(S):
                g['grund'] = 'in diesem Messwert steckt der Hausakku'
            elif hyb[w] != HYBRID_NEIN:
                g['grund'] = 'Wechselrichter in einem Haus mit Akku'
            G.append(g)
            benutzt |= set(S)
        elif benutzt & set(S) & set(aus) and not eigen & set(L):
            G.append({'flaechen': L, 'sensoren': S, 'art': 'wr', 'grund': 'in diesem Messwert steckt der Hausakku'})
    return G


def _name(g):
    return '+'.join(g['sensoren'] + g.get('akku', []))   # mit dem Akku ist es ein anderer Messwert: was ohne ihn gemessen wurde, zaehlt nicht mehr


def _watt(z):
    a = (z or {}).get('attributes') if isinstance(z, dict) else None
    v, je = _zahl((z or {}).get('state')) if isinstance(z, dict) else None, {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get((a or {}).get('unit_of_measurement'))
    return None if v is None or je is None else v * je


def messen(stand, G, hole, jetzt):
    """eine Messung je Gruppe in den Stand: je Stunde [Anzahl, Summe W, kleinster, groesster, ohne Wert]. Fehlt einer von mehreren Eingaengen, zaehlt die Messung nicht (die Summe waere
    zu klein und saehe aus wie Schnee). hole(entity) -> Zustand (dict) oder None (darf werfen)."""
    M = stand.setdefault('mess', {})
    if not isinstance(M, dict):
        M = stand['mess'] = {}
    for k in [k for k, m in M.items() if not isinstance(m, dict) or not isinstance(m.get('h', {}), dict) or any(m.get(x) is not None and _zahl(m[x]) is None for x in ('akku', 'still')) or not isinstance(m.get('lud', {}), dict) or any(_zahl(x) is None for x in m.get('lud', {})) or not all(isinstance(x, list) and len(x) == 5 for x in m.get('h', {}).values())]:
        del M[k]   # beschaedigt gespeichert: von vorn
    h = str(int(jetzt.timestamp() // 3600 * 3600))
    for g in G:
        if g.get('grund'):
            continue
        W = []
        for e in g['sensoren'] + g.get('akku', []):
            try:
                W.append(_watt(hole(e)))
            except Exception:   # noqa: BLE001   eine tote Quelle ist keine Messung
                W.append(None)
        S = M.setdefault(_name(g), {}).setdefault('h', {})
        if g.get('akku') and None not in W[:-2]:   # HYBRID_PV_V1: der Ausgang ohne den Akku. Gibt er gerade etwas ab oder fehlt sein Wert, ist es keine Messung (auch keine stille Nacht)
            t = (sum(W[:-2]), W[-2], W[-1])
            if None not in t and t[1] > _no.HYBRID_RUHE_W and t[0] >= -_no.HYBRID_RUHE_W:   # der Akku laedt, und aus dem Haus kommt es nicht sichtbar: wohl von den Modulen
                M[_name(g)].setdefault('lud', {})[h] = 1
            if not _no.module_klar(*t):
                continue
            W = [_no.module_w(*t)]
        x = S.setdefault(h, [0, 0.0, None, None, 0])
        if None in W:
            x[4] += 1
        else:
            w = sum(W)
            S[h] = [x[0] + 1, round(x[1] + w, 1), round(w if x[2] is None else min(x[2], w), 1), round(w if x[3] is None else max(x[3], w), 1), x[4]]
    for k in [k for k in M if k not in {_name(g) for g in G}]:
        del M[k]
    for m in M.values():
        for k in [k for k in m['h'] if float(k) < jetzt.timestamp() - HALTEN_H * 3600]:
            del m['h'][k]
        for k in [k for k in m.get('lud') or {} if float(k) < jetzt.timestamp() - HALTEN_H * 3600]:
            del m['lud'][k]


def _steht(x):
    """stundenlang genau derselbe Wert, und nicht null: er steht nur noch da"""
    return x[0] > 0 and x[2] == x[3] != 0.0


def _nachts(m, erw, kwp, jetzt_h, hybrid=False):
    """fuehrt in m, wann der Messwert zuletzt nachts etwas ('akku') oder nichts ('still') brachte; ein schlafender Wechselrichter ohne Wert bringt nichts, ein stehender Wert sagt nichts.
    hybrid (HYBRID_PV_V1): der Akku ist herausgerechnet. Schaltet nachts etwas ein oder laedt der Akku aus dem Netz, passen Ausgang und Akku einen Augenblick lang nicht zusammen: dass
    der Akku noch darin steckt, sagt nur eine Stunde, in der jeder Wert zu gross ist; sonst fiele die Messung danach zwei Monate aus."""
    for k, x in m['h'].items():
        h = float(k)
        if h < jetzt_h and all(erw.get(h + 3600.0 * i) == 0.0 for i in (-1, 0, 1)) and x[0] + x[4] >= PROBEN_MIN:
            g = max(NACHT_W, NACHT_W_JE_KWP * kwp)
            f = 'akku' if x[0] and abs(x[1]) / x[0] > g else 'still'
            if hybrid and f == 'akku' and x[2] <= g:   # einzelne Ausreisser: hoechstens einer, dann war es still, sonst sagt die Stunde nichts
                if (x[1] - x[3]) / max(1, x[0] - 1) > g:
                    continue
                f = 'still'
            if f == 'still' or not _steht(x):
                m[f] = max(h, m.get(f) or 0.0)


def _mittel(x, hybrid=False):
    """W im Mittel einer Stunde; hybrid: ohne den groessten Wert (ein Augenblick, in dem Ausgang und Akku nicht zusammenpassen, spricht nichts frei)"""
    return max(0.0, x[1] - x[3]) / (x[0] - 1) if hybrid and x[0] > 1 else max(0.0, x[1]) / x[0]


def urteil(m, erw, kwp, jetzt_h, ab, stunden=URTEIL_H, hybrid=False):
    """-> (Anteil gemessen / schneefrei erwartet, [Stunden, juengste zuerst]) aus den juengsten vollen Stunden nach der Stunde ab; reicht es nicht, ist der Anteil None"""
    s = e = 0.0
    L = []
    for h in sorted((float(k) for k in m['h']), reverse=True):
        x = m['h'][str(int(h))]
        if h >= jetzt_h or (erw.get(h) or 0.0) < SONNE_W_JE_KWP * kwp or x[0] < PROBEN_MIN or _steht(x):
            continue
        if h <= ab or h < jetzt_h - URTEIL_ALT_H * 3600.0:
            break
        s, e = s + _mittel(x, hybrid), e + erw[h]
        L.append(h)
        if len(L) >= stunden and e >= SONNE_WH_JE_KWP * kwp:
            return s / e, L
    return None, L


def _leicht(R, H):
    """die Stunde, seit der bis H wenigstens LEICHT_CM Schnee gefallen sind (0.0: keiner); was davor gemessen wurde, sagt ueber jetzt nichts mehr"""
    s = 0.0
    for h in sorted((h for h in R if h < H), reverse=True):
        s += R[h][2] if R[h][1] <= NEU_T_MAX_C else 0.0
        if s >= LEICHT_CM - 1e-9:
            return h
    return 0.0


def schluessel(D):
    return hashlib.md5(json.dumps([[d['nr'], d['neigung'], d['azimut']] for d in D]).encode('utf-8')).hexdigest()[:12]


def _beginn(d, r):
    """der Stand einer Flaeche beim ersten Lauf; r: derselbe Stand ohne die Messung, nur aus dem Wetter"""
    b = d['neigung'] < STEIL_GRAD and (r[min(r)][3] or 0.0) >= BODEN_START_M
    return {'b': b, 'p': 0.0, 'neu': None, 'ab': None, 'q': 'gerechnet', 'seit': None, 'm': None, 'r': {'b': b, 'p': 0.0, 'neu': None}}


def _heil(stand, D):
    """traegt der Stand einen Anker mit allen Flaechen, und sind es dieselben Flaechen?"""
    a = stand.get('anker')
    F = a.get('fl') if isinstance(a, dict) else None
    return stand.get('module') == schluessel(D) and isinstance(F, dict) and _zahl(a.get('h')) is not None and isinstance(stand.get('urteile'), list) and all(
        isinstance(F.get(str(d['nr'])), dict) and set(_beginn(d, {0: (0, 0, 0, 0)})) <= set(F[str(d['nr'])]) and all(F[str(d['nr'])][k] is None or _zahl(F[str(d['nr'])][k]) is not None
                                                                                                                for k in ('p', 'neu', 'ab', 'seit', 'm')) for d in D) and all(isinstance(u, dict) and {'h', 'g', 'ab', 'frei', 'zu'} <= set(u) for u in stand['urteile'])


def _anwenden(F, u, N):
    """ein Urteil der Messung in den Stand F: frei = liefert wieder, zu = liefert nichts. ab: was bis zur juengsten gemessenen Stunde fiel, hat die freien nicht zugedeckt"""
    for i in u['frei']:
        z = F[str(i)]
        z.update(seit=u['h'] if z['b'] else z['seit'], b=False, p=0.0, ab=u['ab'], q='gemessen', m=u['h'])
    for i in u['zu']:
        z, s = F[str(i)], schwelle(N[i])
        z.update(seit=z['seit'] if z['b'] else u['h'], b=True, p=min(z['p'], s / 2.0) if z['b'] else s / 2.0, q='gemessen', m=u['h'])


def _gemeinsam(g, F, N, je, kennwerte, kurz, lang, stunde):
    """was der gemeinsame Messwert einer Gruppe ueber ihre Flaechen sagt -> ([nr] liefert, [nr] liefert nicht mehr). kurz, lang = (Anteil am schneefrei Erwarteten, Stunden) aus wenigen und
    aus mehr Stunden, stunde = {Stunde: Anteil}. Geurteilt wird je Neigung, die steilste zuerst: gleich steile tauen zusammen. Was die uebrigen freien allein braechten, zaehlt nicht fuer eine Flaeche."""
    def traegt(S, L):   # was diese Flaechen allein braechten, Anteil am Ganzen (am begrenzten Wechselrichter mehr als ihr Teil der Module)
        e, k = _pe.kappen({n: je[n] for n in g['flaechen']}, kennwerte), _pe.kappen({n: je[n] for n in S}, kennwerte) if S else {}
        return sum(k.get(h, 0.0) for h in L) / sum(e[h] for h in L)
    (w, L), (wl, LL) = kurz, lang
    stufen = [[n for n in g['flaechen'] if schwelle(N[n]) == s] for s in sorted({schwelle(N[n]) for n in g['flaechen']})]
    S = [n for n in g['flaechen'] if not F[str(n)]['b']]
    neu, zu, klein = [], [], []
    for T in stufen:   # von den bedeckten: wer liefert wieder?
        T = [n for n in T if n not in S]
        if not T:
            continue
        if any(N[n] >= STEIL_GRAD for n in S):   # neben einer Fassade nicht: der Schnee am Boden macht sie viel heller, als die Vorhersage rechnet
            break
        x, X = (wl, LL) if S else (w, L)
        if x is None:
            break
        a, b = traegt(S, X), traegt(S + T, X)
        if b - a < ANTEIL_MIN:   # zu klein fuer ein eigenes Urteil: sie folgt der naechsten, flacheren
            klein += T
            continue
        if x <= BEDECKT_BIS or x < GEMEINSAM_K * a + FREI_AB * (b - a) or S and any(stunde[h] < GEMEINSAM_K * traegt(S, [h]) + FREI_AB * (traegt(S + T, [h]) - traegt(S, [h])) for h in X):
            break
        S, neu, klein = S + klein + T, neu + klein + T, []
    if neu:
        return S, []
    ja = []
    for T in stufen[::-1]:   # von den freien, die flachste zuerst: wer liefert nicht mehr (nur, wo nach dem Wetter allein noch Schnee laege), wer liefert sicher?
        T = [n for n in T if n in S]
        O = [n for n in S if n not in T]
        if not T:
            continue
        x, X = (wl, LL) if O else (w, L)
        if x is not None and all(F[str(n)]['r']['b'] for n in T):
            a, b = traegt(O, X), traegt(S, X)
            if b - a >= ANTEIL_MIN and x <= GEMEINSAM_K * a + BEDECKT_BIS * (b - a):
                S, zu = O, zu + T
                continue
        a, b = traegt(O, L), traegt(S, L)
        if b - a >= ANTEIL_MIN and w > BEDECKT_BIS and w >= a + FREI_AB * (b - a):
            ja += T
    return ja, zu


def nachziehen(stand, D, R, je, G, kennwerte, jetzt):
    """fuehrt den Stand bis zur laufenden Stunde. R = {nr: reihen()}, je = {nr: {Stunde: Wh schneefrei}}. Vom Anker (RUECK_H zurueck) an rechnet jeder Lauf neu: das Wetter Stunde fuer Stunde,
    so wie es jetzt bekannt ist, und darin die Urteile der Messung ('urteile') zu ihrer Stunde; danach das Urteil von jetzt. Aendert stand."""
    H = jetzt.timestamp() // 3600 * 3600.0
    a0 = min(h for x in R.values() for h in x)
    N = {d['nr']: d['neigung'] for d in D}
    if not _heil(stand, D) or not a0 <= stand['anker']['h'] <= H:
        stand.update(module=schluessel(D), anker={'h': a0, 'fl': {str(d['nr']): _beginn(d, R[d['nr']]) for d in D}}, urteile=[])
        for m in (stand.get('mess') or {}).values():   # was noch gemessen vorliegt, zaehlt von neuem
            m.pop('u', None)
    # --- welcher Messwert taugt
    kwp, B, taugt = {d['nr']: d['kwp'] for d in D}, [], {}
    for g in G:
        m = (stand.get('mess') or {}).get(_name(g))
        b = {'flaechen': g['flaechen'], 'art': g['art'], 'anteil': None, 'grund': None}
        B.append(b)
        if g.get('grund') or not m:
            b['grund'] = g.get('grund') or 'noch keine Messung'
            continue
        e = _pe.kappen({n: je[n] for n in g['flaechen']}, kennwerte)
        _nachts(m, e, sum(kwp[n] for n in g['flaechen']), H, bool(g.get('akku')))
        if (m.get('akku') or 0.0) > H - AKKU_TAGE * 86400.0:
            b['grund'] = 'liefert auch nachts'
        elif (m.get('still') or 0.0) <= H - NACHT_TAGE * 86400.0:
            b['grund'] = 'erst nach der ersten Nacht'
        else:
            taugt[_name(g)] = (g, m, e, b)
    U = [u for u in stand['urteile'] if u['g'] in taugt and u['h'] <= H]   # ein Messwert, der nicht mehr taugt, nimmt seine Urteile mit
    for i, u in enumerate(U):   # HYBRID_PV_V1: danach lud der Akku von den Modulen: 'bedeckt' ist widerlegt
        g, m, e, _b = taugt[u['g']]
        if u['zu'] and g.get('akku') and any(float(x) >= u['ab'] and (e.get(float(x)) or 0.0) > 0.0 for x in m.get('lud') or {}):
            U[i] = dict(u, zu=[])
    geteilt = {str(n) for g in G if len({schwelle(N[n]) for n in g['flaechen']}) > 1 for n in g['flaechen']}
    # --- vom Anker bis jetzt
    F = {k: dict(z) for k, z in stand['anker']['fl'].items()}
    A, h = max(stand['anker']['h'], H - RUECK_H * 3600.0), stand['anker']['h']
    while True:
        if h == A:
            stand['anker'] = {'h': A, 'fl': {k: dict(z) for k, z in F.items()}}
        for i, z in F.items():
            if z['q'] == 'gemessen' and h - (z['m'] or 0.0) > URTEIL_ALT_H * 3600.0:   # zu alt: es zaehlt wieder als gerechnet, die ganze Anlage darf sie frei sprechen
                z['q'] = 'gerechnet'
                if i in geteilt and z['b'] and not z['r']['b']:   # nach dem Wetter allein liegt nichts mehr: das gilt, wo der Messwert die Flaeche nicht allein wieder frei sprechen kann
                    z.update(b=False, p=0.0, seit=h)
        for u in U:
            if u['h'] == h:
                _anwenden(F, u, N)
        if h >= H:
            break
        for d in D:
            z = F[str(d['nr'])]
            n = laufen(z, R[d['nr']], [h], d['neigung'])[0]
            if n['b'] != z['b']:
                n.update(seit=h, q='gerechnet')
            F[str(d['nr'])] = dict(n, r=laufen(z['r'], R[d['nr']], [h], d['neigung'])[0])
        h += 3600.0
    # --- das Urteil von jetzt
    spur = {d['nr']: max([h for h, x in R[d['nr']].items() if h < H and ((x[3] or 0.0) >= BODEN_M or _neu(R[d['nr']], h, 0.0))] or [0.0]) for d in D}
    for k, (g, m, e, b) in taugt.items():
        leicht = {n: _leicht(R[n], H) for n in g['flaechen']}
        a = max([F[str(n)]['neu'] or 0.0 for n in g['flaechen']] + list(leicht.values()))
        p = sum(kwp[n] for n in g['flaechen'])
        hy = bool(g.get('akku'))
        w, L = urteil(m, e, p, H, a, hybrid=hy)
        if w is None:
            b['grund'] = 'zu wenig Sonne' if len(L) < URTEIL_H else 'zu wenig Ertrag erwartet'
            continue
        b['anteil'] = round(w, 2)
        if w > ANTEIL_MAX:
            b['grund'] = 'Messwert passt nicht zur Flaeche'
            continue
        if m.get('u') == [L[0], a]:   # dieses Urteil ist schon verrechnet; danach zaehlt wieder das Wetter (eine warme Nacht). Nennt es nachtraeglich Schnee, wird neu geurteilt
            b['grund'] = m.get('ug')
            continue
        m['u'], m['ug'] = [L[0], a], None
        lang = urteil(m, e, p, H, a, URTEIL_SICHER_H, hy)
        stunde = {h: _mittel(m['h'][str(int(h))], hy) / e[h] for h in L + lang[1]}
        frei, zu = _gemeinsam(g, F, N, je, kennwerte, (w, L), lang, stunde)
        if stunde[L[0]] < FREI_AB * w:   # die juengste Stunde faellt schon wieder ab: die davor sprechen nicht mehr frei
            frei = []
        if w <= BEDECKT_BIS:   # nur, wo Schnee in der Naehe ist (sonst Nebel, abgeschaltet), und nicht, wenn sie schon wieder lieferte und seitdem nichts fiel
            zu = zu + [n for n in g['flaechen'] if n not in zu and N[n] < STEIL_GRAD and spur[n] > H - SPUR_TAGE * 86400.0 and (F[str(n)]['b'] or (F[str(n)]['ab'] or 0.0) <= leicht[n])]
        if hy and zu and any(max(a, H - 86400.0) < float(x) and (e.get(float(x)) or 0.0) > 0.0 for x in m.get('lud') or {}):   # HYBRID_PV_V1: der Akku wurde geladen, vielleicht von diesen Modulen; ist er jetzt voll und regelt der Wechselrichter ab, sieht das aus wie Schnee
            zu, b['grund'] = [], 'der Hausakku wurde geladen, was fehlt, kann auch abgeregelt sein'
            m['ug'] = b['grund']
        u = {'h': H, 'g': k, 'ab': L[0] + 3600.0, 'frei': [n for n in frei if n not in zu], 'zu': zu}
        if u['frei'] or u['zu']:
            U.append(u)
            _anwenden(F, u, N)
    stand.update(bis=H, fl=F, urteile=[u for u in U if u['h'] >= A])
    return B


def faktoren(je, f, kennwerte, D):
    """je = {nr: {Stunde: Wh schneefrei}}, f = {nr: {Stunde: 0..1}} -> {Stunde: Ertrag mit Schnee / ohne Schnee} der ganzen Anlage"""
    O, M = _pe.kappen(je, kennwerte), _pe.kappen({n: {h: w * f[n].get(h, 1.0) for h, w in x.items()} for n, x in je.items()}, kennwerte)
    p = sum(d['kwp'] for d in D)
    return {h: min(1.0, M[h] / w) if w > 0.0 else sum(d['kwp'] * f[d['nr']].get(h, 1.0) for d in D) / p for h, w in O.items()}


def zustand(stand, antworten, kennwerte, jetzt, tz, akku=False):
    """-> {'state', 'attributes'} fuer EID; fuehrt den Stand fort (aendert ihn). akku wie gruppen: im Haus ist ein Hausakku -- der Wechselstrom eines Wechselrichters kann dann null
    sein, obwohl die Module liefern (er laedt), oder da sein, obwohl sie nichts liefern. Ohne Wetter oder Flaechen unavailable mit grund. Wirft nie."""
    def tot(g):
        return {'state': 'unavailable', 'attributes': {'grund': str(g)[:200], 'fassung': FASSUNG}}
    try:
        D, B = _pe.daecher(kennwerte)
        if B or not D:
            return tot(B[0] if B else 'keine Flaechen angegeben')
        vl = _zahl(kennwerte.get('pv_verlust_pct'))
        R = {d['nr']: reihen((antworten or {}).get(d['nr'])) for d in D}
        je = {d['nr']: _pe.dach_wh(antworten[d['nr']], d, _pe.VERLUST_VORGABE_PCT if vl is None else vl) for d in D}
        G = gruppen(kennwerte, D, akku)
        try:
            gem = nachziehen(stand, D, R, je, G, kennwerte, jetzt)
        except (KeyError, TypeError, ValueError, AttributeError):   # der gespeicherte Stand passt nicht: von vorn, mit demselben Wetter
            for k in ('module', 'anker', 'urteile'):
                stand.pop(k, None)
            gem = nachziehen(stand, D, R, je, G, kennwerte, jetzt)
        H, F = stand['bis'], stand['fl']
        heute = jetzt.astimezone(tz).date()
        a0 = _dt.datetime.combine(heute, _dt.time(0), tzinfo=tz).timestamp()
        hs = sorted(h for h in set.intersection(*(set(x) for x in R.values())) if h >= H)
        kom, W, fl = {}, {}, []
        for d in D:
            z = F[str(d['nr'])]
            L = kom[d['nr']] = laufen(z, R[d['nr']], hs, d['neigung'])[1]
            offen = z['b'] and z['q'] != 'gemessen'   # nur wer nicht gemessen ist, kann durch die ganze Anlage frei gesprochen werden
            W[d['nr']] = {'h': L, 'h_frei': laufen(dict(z, b=False, p=0.0, ab=H), R[d['nr']], hs, d['neigung'])[1] if offen else L, 'offen': offen}
            frei = next((h for h, b in zip(hs, L) if not b), None) if z['b'] else None
            fl.append({'nr': d['nr'], 'zustand': 'bedeckt' if z['b'] else 'frei', 'woher': z['q'], 'seit': None if z['seit'] is None else _dt.datetime.fromtimestamp(z['seit'], tz).isoformat(),
                       'frei_ab': None if frei is None else _dt.datetime.fromtimestamp(frei, tz).isoformat()})
        sch = {}
        for nm in ('h', 'h_frei'):
            f = {n: {h: REST if b else 1.0 for h, b in zip(hs, w[nm])} for n, w in W.items()}
            for d in D:   # was heute schon vorbei ist, traegt den Stand von jetzt
                f[d['nr']].update({h: REST if W[d['nr']][nm][:1] == [True] else 1.0 for h in je[d['nr']] if a0 <= h < H})
            T = {}
            for h, x in faktoren(je, f, kennwerte, D).items():
                o = _dt.datetime.fromtimestamp(h, tz)
                if heute <= o.date() < heute + _dt.timedelta(days=TAGE):
                    v = T.setdefault(o.date().isoformat(), [1.0] * 24)
                    v[o.hour] = round(min(v[o.hour], x), 3)   # die doppelte Stunde im Herbst: die vorsichtige
            sch[nm] = {t: v for t, v in sorted(T.items()) if min(v) < 1.0}
        n_b = sum(z['zustand'] == 'bedeckt' for z in fl)
        start = 'frei' if not n_b else 'bedeckt' if n_b == len(fl) else 'teils'
        if sch['h'] or sch['h_frei']:
            bis = {d['nr']: sum(w for h, w in je[d['nr']].items() if a0 <= h < H) for d in D}
            bis = bis if sum(bis.values()) > 0.0 else {d['nr']: d['kwp'] for d in D}
            a = {o: sum(w * (FREI_R if o else REST if kom[n][:1] == [True] else 1.0) for n, w in bis.items() if W[n]['offen'] == o) for o in (True, False)}   # was die bekannten bringen und 0,6 des Rests
            sch.update(start=start, rest=REST, frei_ab=round(sum(a.values()) / sum(bis.values()), 3), flaechen='%d von %d' % (n_b, len(fl)))
        else:
            sch = {}
        return {'state': start, 'attributes': {'friendly_name': 'Schnee auf den PV-Modulen', 'weit_schnee': sch, 'flaechen': fl, 'gemessen': gem,
                                               'stand': jetzt.isoformat(timespec='seconds'), 'fassung': FASSUNG}}
    except Exception as x:   # noqa: BLE001
        return tot('pv_schnee: %s: %s' % (type(x).__name__, str(x)[:80]))


def selbsttest():
    from zoneinfo import ZoneInfo
    tz, utc = ZoneInfo('Europe/Berlin'), _dt.timezone.utc
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t)
            print('FEHL ' + t)
    j0 = _dt.datetime(2027, 1, 12, 11, 0, tzinfo=utc)
    u0 = _dt.datetime(2027, 1, 12, tzinfo=utc).timestamp()

    def om(g=150.0, t=-5.0, neu=(), sd=0.0, warm=()):
        """neu: {(Tag, Stunde UTC): cm}, warm: {Tag: Grad}; Tag 0 = heute"""
        T = [u0 + 3600.0 * i for i in range(-24 * VOR_TAGE, 24 * _pe.TAGE)]
        neu, warm, boden, S, D_, C = dict(neu), dict(warm), sd, [], [], []
        for x in T:
            tag, st = divmod(int((x - 3600.0 - u0) // 3600), 24)
            s, c = neu.get((tag, st), 0.0), warm.get(tag, t)
            boden = max(0.0, boden + s / 100.0 - max(0.0, c) * 0.002)
            S.append(s), D_.append(round(boden, 4)), C.append(c)
        return {'hourly': {'time': T, 'global_tilted_irradiance': [g if 8 <= int(x - 3600.0) // 3600 % 24 < 14 else 0.0 for x in T], 'temperature_2m': C, 'snowfall': S, 'snow_depth': D_}}
    K = {'dach1_kwp': 10, 'dach1_neigung_grad': 5, 'dach1_richtung_grad': 180, 'dach2_kwp': 10, 'dach2_neigung_grad': 45, 'dach2_richtung_grad': 180, 'dach3_kwp': 2, 'dach3_neigung_grad': 90, 'dach3_richtung_grad': 180}
    w = lambda e, einheit='W': {'state': str(e), 'attributes': {'unit_of_measurement': einheit}}
    zust = lambda z: {f['nr']: f['zustand'] for f in z['attributes']['flaechen']}
    tag = lambda z, n, nm='h': (z['attributes']['weit_schnee'].get(nm) or {}).get((j0.date() + _dt.timedelta(days=n)).isoformat())

    def lauf(wetter, k=K, werte=None, std=26, st=None, akku=False, ende=j0):
        """von std Stunden vorher bis ende, alle 10 min eine Messung; werte(entity, zeit) -> Zustand"""
        st = {} if st is None else st
        D = _pe.daecher(k)[0]
        G = gruppen(k, D, akku)
        A = {d['nr']: wetter for d in D}
        z = None
        for i in range(-6 * std, 1):
            t = ende + _dt.timedelta(minutes=10 * i)
            if werte:
                messen(st, G, lambda e: werte(e, t), t)
            if i % 6 == 0:
                z = zustand(st, A, k, t, tz, akku)
        return z, st
    # --- Rechnung ohne Messwert
    ck(abs(schwelle(30) - PUNKTE_30) < 1e-9 and schwelle(45) < PUNKTE_30 < schwelle(20) < schwelle(5) == PUNKTE_MAX and schwelle(0) == PUNKTE_MAX, 'je steiler, desto eher frei')
    z, st = lauf(om())
    ck(z['state'] == 'frei' and z['attributes']['weit_schnee'] == {}, 'kein Schnee -> keine Angabe (%s)' % z)
    sn = om(neu={(-1, 2): 8.0}, warm={-1: 1.0, 2: 4.0})
    z, st = lauf(sn, std=1)
    ck(zust(z) == {1: 'bedeckt', 2: 'frei', 3: 'frei'}, 'Schnee gestern bei einem Grad, dann Frost: 45 Grad frei, 5 Grad bedeckt, Fassade frei (%s)' % z['attributes']['flaechen'])
    h1 = tag(z, 1)
    ck(h1 is not None and abs(h1[10] - 13.0 / 22.0) < 0.01 and h1[14] == h1[10] and tag(z, 2)[14] == 1.0 and tag(z, 3) is None, 'der Faktor gewichtet nach Ertrag: rund die Haelfte, bis die flache frei ist (%s)' % h1)
    ck(z['state'] == 'teils' and z['attributes']['flaechen'][0]['frei_ab'] is not None, 'die flache nennt, wann sie frei wird')
    z6, _ = lauf(om(neu={(-1, h): 0.2 for h in range(0, 8)}), std=1)
    ck(zust(z6)[1] == 'bedeckt' and zust(lauf(om(neu={(-1, h): 0.05 for h in range(0, 8)}), std=1)[0])[1] == 'frei', 'leiser Dauerschnee (1,6 cm in 8 h) deckt zu, 0,4 cm nicht')
    kalt, mild = (lauf(om(g=300.0, t=c, neu={(-2, 2): 3.0}), std=1)[0] for c in (-7.0, -1.0))   # Referenzstandort 10./11.01.2026 (-7 Grad, viel Sonne, bei 41 Grad nichts) und 05.01.2026 (frei bei -2)
    ck(zust(kalt) == {1: 'bedeckt', 2: 'bedeckt', 3: 'frei'} and zust(mild) == {1: 'bedeckt', 2: 'frei', 3: 'frei'}, 'in strengem Frost taut die Sonne nichts, knapp unter null die steile Flaeche (%s, %s)' % (zust(kalt), zust(mild)))
    ck(zust(lauf(om(neu={(-1, 2): 5.0}, t=2.0), std=1)[0])[1] == 'frei', 'Schneeregen bei 2 Grad deckt nicht zu')
    zk, _ = lauf(om(neu={(1, 2): 5.0}), std=1)
    ck(zk['state'] == 'frei' and tag(zk, 0) is None and tag(zk, 1)[9] < 0.2 and tag(zk, 1, 'h_frei')[9] < 0.2, 'Neuschnee morgen: heute voll, morgen bedeckt, in beiden Fassungen')
    # --- Stand ueber die Tage
    lg = om(sd=0.12, g=50.0, t=0.3)
    ck(zust(lauf(lg, std=1)[0]) == {1: 'bedeckt', 2: 'frei', 3: 'frei'}, 'erster Lauf mit Schnee am Boden: bedeckt vor fuenf Tagen, seitdem getaut, was getaut ist')
    ck(zust(lauf(om(sd=0.015, g=0.0), std=1)[0])[1] == 'frei', 'ein duenner Rest am Boden heisst nicht, dass die Module bedeckt sind')
    z, st = lauf(om(sd=0.05, g=0.0), std=1)
    ck(zust(z) == {1: 'bedeckt', 2: 'bedeckt', 3: 'frei'} and z['state'] == 'teils' and z['attributes']['weit_schnee']['frei_ab'] == round((2 * 1 + 20 * 0.6) / 22, 3), 'ohne Sonne bleibt auch die steile bedeckt; frei_ab nach Leistung (%s)' % z['attributes']['weit_schnee'])
    p1 = st['fl']['1']['p']
    st['anker']['fl']['1']['p'] = PUNKTE_MAX - 1.0
    lauf(om(sd=0.05, warm={0: 1.0}, g=0.0), std=1, st=st, ende=j0 + _dt.timedelta(hours=2))
    ck(p1 == 0.0 and st['fl']['1']['b'] is False and st['fl']['1']['seit'] == u0, 'der Stand geht ueber die Laeufe weiter (%s)' % st['fl']['1'])
    st2 = json.loads(json.dumps(st))
    zustand(st2, {n: om(sd=0.05, g=0.0) for n in (1, 2, 3)}, dict(K, dach1_neigung_grad=10), j0 + _dt.timedelta(hours=2), tz)
    ck(st2['fl']['1']['b'] is True and st2['module'] != st['module'], 'andere Neigung -> von vorn')
    # --- Messwerte
    KM = dict(K, dach1_mess='sensor.a', dach2_mess='sensor.b1,sensor.b2')
    ck(gruppen(KM, _pe.daecher(KM)[0]) == [{'flaechen': [1], 'sensoren': ['sensor.a'], 'art': 'flaeche'}, {'flaechen': [2], 'sensoren': ['sensor.b1', 'sensor.b2'], 'art': 'flaeche'}], 'je Flaeche ein oder mehrere Eingaenge')
    KZ = dict(K, dach1_mess='sensor.a', dach2_mess='sensor.a', dach3_wr=1, wr1_mess='sensor.w', dach1_wr=2, wr2_mess='sensor.x')
    ck([(g['flaechen'], g['art']) for g in gruppen(KZ, _pe.daecher(KZ)[0])] == [([1, 2], 'flaeche'), ([3], 'wr')], 'zwei Flaechen an einem Eingang zusammen; Wechselrichter nur ohne eigenen Messwert seiner Flaechen')
    tags = lambda t: 8 <= t.hour < 14
    z, st = lauf(sn, KM, lambda e, t: w(1.2 + t.minute / 100.0 if tags(t) else 0.0, 'kW') if e == 'sensor.a' else w(10 + t.minute if tags(t) else 0))
    ck(zust(z) == {1: 'frei', 2: 'bedeckt', 3: 'frei'} and [f['woher'] for f in z['attributes']['flaechen']] == ['gemessen', 'gemessen', 'gerechnet'], 'die Messung entscheidet je Flaeche: flach liefert (frei), steil liefert nichts (bedeckt) (%s)' % (z['attributes'],))
    ck(z['attributes']['weit_schnee'].get('h') and tag(z, 0) == tag(z, 0, 'h_frei'), 'gemessene Flaechen macht die ganze Anlage nicht frei')
    ck(0.5 < tag(z, 0)[12] < 0.65 and tag(z, 1)[12] < 0.65 and tag(z, 2)[14] == 1.0 and tag(z, 3) is None and st['fl']['2']['p'] <= schwelle(45) / 2, 'gemessen bedeckt: der Rest des Tauens steht noch aus')
    z7, _ = lauf(om(neu={(-1, 2): 5.0}, warm={0: 3.0}), KM, lambda e, t: w(0) if t < j0 else w(0), std=26, ende=j0 + _dt.timedelta(hours=12))
    ck(zust(z7)[2] == 'frei', 'nach dem letzten Urteil zaehlt das Wetter weiter: warme Nacht -> frei (%s)' % z7['attributes']['flaechen'][1])
    zn, _ = lauf(om(neu={(-1, 2): 5.0, (0, 9): 5.0}), KM, lambda e, t: w(1200 + t.minute if tags(t) else 0))
    ck(zust(zn) == {1: 'bedeckt', 2: 'bedeckt', 3: 'frei'}, 'neuer Schnee nach der Messung deckt wieder zu (%s)' % zust(zn))
    ne, _ = lauf(om(), KM, lambda e, t: w(5 + t.minute if tags(t) else 0))
    ck(ne['state'] == 'frei', 'wenig Ertrag ohne Schnee ist kein Schnee')
    # ein 'frei' der Messung ist kein Freibrief (Zweitpruefer 26.12.2026): liegt nach dem Wetter noch Schnee und kommt nichts mehr, ist sie wieder bedeckt; taut es, macht ein Nebeltag nichts
    fr = j0 - _dt.timedelta(hours=20)
    nebel = lambda e, t: w((1200 + t.minute if t < fr or t > j0 else 20 + t.minute) if tags(t) else 0)
    kn = om(neu={(-2, 2): 5.0})
    nb, stn = lauf(kn, KM, nebel, std=50)
    nb2, _ = lauf(kn, KM, nebel, st=stn, std=3, ende=j0 + _dt.timedelta(hours=3))
    nw, _ = lauf(om(neu={(-2, 2): 5.0}, warm={-1: 6.0}), KM, nebel, std=50)
    ck([zust(x)[1] for x in (nb, nb2, nw)] == ['bedeckt', 'frei', 'frei'], 'frei gemessen, dann nichts mehr: bedeckt, nach zwei sonnigen Stunden wieder frei; nach Tauwetter zaehlt der Nebel nicht (%s)' % [zust(x)[1] for x in (nb, nb2, nw)])
    rf, _ = lauf(om(neu={(-2, 2): 5.0, (-1, 20): 0.15, (-1, 23): 0.15}), KM, lambda e, t: w((1200 + t.minute if t < fr['t'] else 20 + t.minute) if tags(t) else 0), std=50)   # Referenzstandort 31.01. bis 02.02.2026: vereist nach 0,1 cm je Stunde
    ck(zust(rf)[1] == zust(rf)[2] == 'bedeckt', 'wenig Schnee, den die Rechnung nicht zaehlt, und danach kein Ertrag: gemessen bedeckt (%s)' % rf['attributes'])
    halb, _ = lauf(sn, KM, lambda e, t: (w(1200 + t.minute if tags(t) else 0) if e != 'sensor.b2' else None))
    ck([g['anteil'] for g in halb['attributes']['gemessen']][1] is None, 'fehlt einer von zwei Eingaengen, zaehlt die Messung nicht')
    fest, _ = lauf(sn, KM, lambda e, t: w(1200))
    ck(fest['attributes']['gemessen'][0]['anteil'] is None, 'ein stehender Wert ist keine Messung')
    na, _ = lauf(sn, KM, lambda e, t: w(1200 + t.minute))
    ck(na['attributes']['gemessen'][0]['grund'] == 'liefert auch nachts' and zust(na)[1] == 'bedeckt', 'liefert er auch nachts, steckt ein Akku darin (%s)' % na['attributes']['gemessen'])
    KW = dict(K, dach1_wr=1, wr1_mess='sensor.w', dach2_wr=2, wr2_mess='sensor.v')
    fw = lambda e, t: (w(1200 + t.minute) if tags(t) else {'state': 'unavailable', 'attributes': {}}) if e == 'sensor.w' else w(3 + t.minute if tags(t) else 0)
    wr, _ = lauf(sn, KW, fw)
    ck(zust(wr) == {1: 'frei', 2: 'bedeckt', 3: 'frei'}, 'Messwert des Wechselrichters, nachts stumm (%s)' % wr['attributes'])
    wa, _ = lauf(sn, KW, fw, akku=True)
    ck(zust(wa) == {1: 'bedeckt', 2: 'frei', 3: 'frei'} and wa['attributes']['gemessen'][0]['grund'] == 'Wechselrichter in einem Haus mit Akku', 'mit Hausakku sagt der Wechselstrom nichts: er kann aus dem Akku kommen oder hineingehen')
    # --- HYBRID_PV_V1: am Wechselrichter haengt der Hausakku, sein Ausgang traegt ihn mit
    KH, AK = dict(K, dach1_wr=1, wr1_mess='sensor.w', wr1_akku=1), ('sensor.lade', 'sensor.entlade')

    def haus(module, last):   # Module (W) und Last des Hauses hinter dem Wechselrichter: der Akku laedt mit dem Rest und gibt ab, was fehlt; abends voll, um 2 Uhr leer
        def werte(e, t):
            p, l = module(t), last(t) + t.minute / 10.0
            en = max(0.0, l / 0.96 - p) if not 2 <= t.hour < 8 else 0.0
            la = max(0.0, p - l / 0.96)
            return w({'sensor.w': min(l, (p + en) * 0.96) if p + en > 0 else -21.0, 'sensor.lade': la, 'sensor.entlade': en}[e])
        return werte
    voll = lambda t: 1290.0 + t.minute if tags(t) else 0.0
    he = lambda k, akku, m, l: lauf(sn, k, haus(m, l), akku=akku)[0]
    h1_, h2_, h3_ = he(KH, AK, voll, lambda t: 300.0), he(KH, AK, lambda t: 15.0 if tags(t) else 0.0, lambda t: 900.0), he(KH, AK, lambda t: 0.0, lambda t: 0.0)
    ck(zust(h1_)[1] == 'frei' and 0.9 < h1_['attributes']['gemessen'][0]['anteil'] < 1.2, 'Hybrid: 1300 W Module, davon 300 ins Haus und der Rest in den Akku: sie liefert (%s)' % h1_['attributes']['gemessen'])
    ck(zust(h2_)[1] == 'bedeckt' and h2_['attributes']['gemessen'][0]['anteil'] is None, 'Hybrid: das Haus lebt aus dem Akku, die Module sind bedeckt: der Ausgang spricht sie nicht frei (%s)' % h2_['attributes']['gemessen'])
    ck(zust(h3_)[1] == 'bedeckt' and h3_['attributes']['gemessen'][0]['anteil'] == 0.0, 'Hybrid: es kommt nichts und der Akku ruht: gemessen bedeckt (%s)' % h3_['attributes']['gemessen'])
    gr = lambda k, akku, m=voll: he(k, akku, m, lambda t: 300.0)['attributes']['gemessen'][0]
    ck([gr(k, a)['grund'] for k, a in ((KH, True), (dict(KH, wr1_akku=0), AK), (dict(KH, dach2_wr=2, wr2_akku=1), AK))] == ['Laden und Entladen des Hausakkus misst niemand', 'Wechselrichter in einem Haus mit Akku', 'der Hausakku haengt nur an einem Wechselrichter'],
       'Hybrid: ohne die Leistung des Akkus, ohne Antwort oder mit zweien sagt der Ausgang nichts')
    ck(he(dict(KH, dach1_mess='sensor.w'), AK, lambda t: 0.0, lambda t: 0.0)['attributes']['gemessen'][0]['anteil'] == 0.0, 'Hybrid: derselbe Ausgang an der Flaeche und an ihrem Wechselrichter zaehlt dort, ohne den Akku')
    ck([gruppen(dict(KH, dach2_mess='sensor.w'), _pe.daecher(KH)[0], AK)[0].get('grund'), gruppen(dict(KH, dach2_wr=2, wr2_mess='sensor.w', wr2_akku=2), _pe.daecher(KH)[0], AK)[-1].get('grund'), gruppen(dict(KH, dach1_mess='sensor.w', dach2_wr=1, dach2_mess='sensor.m2'), _pe.daecher(KH)[0], AK)[0].get('grund')] == ['in diesem Messwert steckt der Hausakku'] * 3,
       'Hybrid: der Ausgang an einer fremden Flaeche oder ein zweites Mal misst nichts')
    ck(zust(he(dict(KH, dach1_mess='sensor.w'), AK, voll, lambda t: 300.0))[1] == 'frei', 'Hybrid: derselbe Ausgang doppelt eingetragen misst weiter')
    ck(zust(he(dict(KH, dach1_mess='sensor.w'), AK, lambda t: 15.0 if tags(t) else 0.0, lambda t: 900.0))[1] == 'bedeckt', 'Hybrid: doppelt eingetragen spricht der Akku nichts frei')
    # Nulleinspeisung: der Akku ist ab 10 Uhr voll, der Wechselrichter regelt auf 30 W Last ab. Vorher hat er von den Modulen geladen: das ist kein Schnee
    K2_ = dict(K, dach2_wr=1, wr1_mess='sensor.w', wr1_akku=1)
    ab_ = lambda von, last=30.0, bis=600: lauf(sn, K2_, lambda e, t: w({'sensor.w': last + t.minute / 60.0 if tags(t) else -3.0, 'sensor.entlade': 0.0, 'sensor.lade': 900.0 if von * 60 <= t.hour * 60 + t.minute < bis else 0.0}[e]), akku=AK, std=30)[0]
    ck(zust(ab_(8))[2] == 'frei' and zust(ab_(10))[2] == 'bedeckt', 'Hybrid: voller Akku, abgeregelt auf die Last, ist kein Schnee; ohne Laden zaehlt die Messung (%s)' % ab_(8)['attributes']['gemessen'])
    ck([(zust(z_)[2], bool(z_['attributes']['gemessen'][0]['grund'])) for z_ in (ab_(8, 60.0, 500), ab_(8, 100.0, 500), ab_(8, 100.0, 480))] == [('frei', True), ('frei', True), ('bedeckt', False)],
       'Hybrid: dasselbe bei mehr Last und nach 20 Minuten voll; ohne Laden bedeckt')
    gl_ = lambda e, t: w({'sensor.w': (30.0 if t.date() < j0.date() else 1.0) + t.minute / 60.0 if tags(t) else -3.0, 'sensor.entlade': 0.0, 'sensor.lade': 900.0 if t.date() < j0.date() and tags(t) else 0.0}[e])   # noqa: E731
    ck(zust(lauf(om(neu={(-1, 18): 0.3}), K2_, gl_, akku=AK, std=30)[0])[2] == 'bedeckt', 'Hybrid: Laden vor dem letzten Schnee entschuldigt heute nichts')
    rs_ = lambda la: zust(lauf(sn, K2_, lambda e, t: w({'sensor.w': (30.0 if t.hour >= 10 and t.date() == j0.date() else 1.0) + t.minute / 60.0 if tags(t) else -3.0, 'sensor.entlade': 0.0,   # noqa: E731
                                                                     'sensor.lade': la if t.hour == 10 and t.date() == j0.date() else 0.0}[e]), akku=AK, std=32, ende=j0 + _dt.timedelta(hours=2))[0])[2]
    ck((rs_(0.0), rs_(900.0)) == ('bedeckt', 'frei'), 'Hybrid: laedt der Akku nach einem gemessenen bedeckt, ist es widerlegt (%s)' % [rs_(0.0), rs_(900.0)])
    z_, st_ = lauf(sn, K2_, lambda e, t: w({'sensor.w': 30.0 + t.minute / 60.0 if tags(t) else -3.0, 'sensor.entlade': 0.0, 'sensor.lade': 900.0 if t.hour in (8, 9) else 0.0}[e]), akku=AK)
    ck(z_['attributes']['gemessen'][0]['grund'] and zustand(st_, {n: sn for n in (1, 2, 3)}, K2_, j0, tz, AK)['attributes']['gemessen'] == z_['attributes']['gemessen'], 'der Grund steht auch beim naechsten Lauf derselben Stunde da')
    # Laden aus dem Netz mit 3 kW, die Module sind verschneit. mittags zeigt der Ausgang 0 statt minus; nachts ist der Akkuwert eine Messung lang aelter als der Ausgang
    nl = lambda von, bis, aus, nach=0: (lambda e, t: w({'sensor.w': (aus + t.minute / 10.0) if von <= t.hour < bis else 2.0 + t.minute / 10.0, 'sensor.entlade': 0.0,   # noqa: E731
                                                       'sensor.lade': 3000.0 + t.minute if von * 60 + nach <= t.hour * 60 + t.minute < bis * 60 + nach else 0.0}[e]))
    n1_, n2_ = lauf(sn, KH, nl(9, 13, 0.0), akku=AK)[0], lauf(sn, KH, nl(1, 3, -3100.0, 10), akku=AK)[0]
    ck(zust(n1_)[1] == 'bedeckt', 'Hybrid: Laden aus dem Netz am Tag spricht verschneite Module nicht frei (%s)' % n1_['attributes']['gemessen'])
    ck(n2_['attributes']['gemessen'][0]['grund'] is None and n2_['attributes']['gemessen'][0]['anteil'] is not None, 'Hybrid: Laden aus dem Netz in der Nacht laesst die Messung weiter gelten (%s)' % n2_['attributes']['gemessen'])
    m_ = {'h': {'0': [12, 3000.0, 0.0, 3000.0, 0]}}
    _nachts(m_, {-3600.0: 0.0, 0.0: 0.0, 3600.0: 0.0}, 10.0, 7200.0, True); m2_ = {'h': {'0': [12, 3000.0, 0.0, 3000.0, 0]}}
    _nachts(m2_, {-3600.0: 0.0, 0.0: 0.0, 3600.0: 0.0}, 10.0, 7200.0)
    m3_ = {'h': {'0': [12, 9000.0, 700.0, 800.0, 0]}}
    _nachts(m3_, {-3600.0: 0.0, 0.0: 0.0, 3600.0: 0.0}, 10.0, 7200.0, True)
    ck('still' in m_ and 'akku' in m2_ and 'akku' in m3_, 'Hybrid: ein einzelner Ausreisser der Nacht ist kein Akku, eine ganze Stunde schon')
    fz = lambda e, t: fw('sensor.w', t) if e in ('sensor.w', 'sensor.w2') else None
    ck([zust(lauf(sn, dict(KW, **x), f, akku=a)[0])[1] for x, f, a in (({'wr1_akku': 2}, fw, AK), ({'wr1_akku': 2}, fw, True), ({'wr1_akku': 1}, fw, False), ({'wr1_akku': 2, 'wr1_mess': 'sensor.w,sensor.w2'}, fz, AK))] == ['frei'] * 4,
       'ohne Akku im Messwert (Eingaenge der Module, anderer Wechselrichter, kein Hausakku) zaehlt er wie sonst; mehrere zaehlen zusammen')
    wn, _ = lauf(sn, KW, fw, std=3)
    ck(wn['attributes']['gemessen'][0]['grund'] == 'erst nach der ersten Nacht' and zust(wn)[1] == 'bedeckt', 'ein Messwert zaehlt erst nach einer stillen Nacht')
    # --- zwei Flaechen an einem Messwert (Zweitpruefer 26.12.2026)
    KG = dict(K, dach1_mess='sensor.a', dach2_mess='sensor.a')
    nur = lambda mal: (lambda e, t: w((1290 * mal + t.minute) if tags(t) else 0))
    zz = om(neu={(-1, 2): 8.0})   # auch die steile nach der Rechnung noch bedeckt
    E_ = [zust(lauf(x, KG, nur(m))[0]) for x, m in ((sn, 0.95), (sn, 1.9), (zz, 0.9), (zz, 1.9), (zz, 0.05))]
    ck([(e[1], e[2]) for e in E_] == [('bedeckt', 'frei'), ('frei', 'frei'), ('bedeckt', 'frei'), ('frei', 'frei'), ('bedeckt', 'bedeckt')], 'was die freie Flaeche allein bringt, spricht die bedeckte nicht frei; die steilste zuerst (%s)' % E_)
    kg, _ = lauf(zz, dict(KG, dach1_wr=1, dach2_wr=1, wr1_kw=1), nur(0.8))
    kg2, _ = lauf(zz, dict(KG, dach1_wr=1, dach2_wr=1, wr1_kw=1), nur(1.2))
    ck(zust(kg)[1] == zust(kg2)[1] == 'bedeckt', 'am begrenzten Wechselrichter reicht eine Flaeche fuer alles: ueber die andere sagt er nichts (%s)' % zust(kg))
    heller = lambda e, t: w((1290 * (1.45 if t.date() == j0.date() and t.hour >= 9 else 1.0) + t.minute) if tags(t) else 0)
    kh, _ = lauf(om(neu={(-1, 2): 8.0}), KG, heller)
    kh2, _ = lauf(sn, KG, nur(1.5))
    ck((zust(kh)[1], zust(kh)[2]) == (zust(kh2)[1], zust(kh2)[2]) == ('bedeckt', 'frei'), 'zwei Stunden heller als vorhergesagt sprechen die bedeckte Nachbarin nicht frei (%s)' % zust(kh))
    # --- der Schnee kommt anders als vorhergesagt: sie lieferte bis zuletzt, dann nichts mehr
    bisher = lambda e, t: w((1290 * (1 if '1' in e or t.hour < 9 or t.date() < j0.date() else 0) + t.minute) if tags(t) else 0)
    K1 = dict(K, dach1_mess='sensor.x')
    spaeter, stp = lauf(om(neu={(0, 2): 5.0}), K1, bisher)
    halb1, sth = lauf(om(), K1, bisher)
    halb2, _ = lauf(om(neu={(0, 2): 5.0}), K1, bisher, st=json.loads(json.dumps(sth)), std=1, ende=j0 + _dt.timedelta(hours=1))
    ck(zust(halb1)[1] == 'frei' and zust(spaeter)[1] == zust(halb2)[1] == 'bedeckt', 'gestern voll, heute nichts: Schnee der Nacht zaehlt, auch wenn ihn die Vorhersage erst mittags nennt (%s %s)' % (zust(spaeter), zust(halb2)))
    faellt, _ = lauf(om(neu={(0, 6): 5.0}), K1, lambda e, t: w((1290 if t < j0 - _dt.timedelta(hours=1) else 3) + t.minute % 7 if tags(t) else 0), ende=j0 + _dt.timedelta(hours=2))
    faellt2, _ = lauf(om(neu={(0, 6): 5.0}), K1, lambda e, t: w((1290 if t < j0 - _dt.timedelta(hours=2) else 3) + t.minute % 7 if tags(t) else 0), ende=j0 - _dt.timedelta(hours=1))
    ck(zust(faellt2)[1] == 'bedeckt', 'eine gute Stunde und dann nichts spricht nicht frei')
    ck(zust(faellt)[1] == 'bedeckt', 'der Schnee fiel spaeter als vorhergesagt: das Urteil davor gilt nicht mehr (%s)' % faellt['attributes']['flaechen'][0])
    zwei, stz = lauf(om(), KG, nur(1.0))
    zwei3, _ = lauf(zz, KG, nur(1.0), st=json.loads(json.dumps(stz)), std=0)
    zwei2, _ = lauf(zz, KG, nur(1.0), st=json.loads(json.dumps(stz)), std=1, ende=j0 + _dt.timedelta(hours=1))
    ck(zust(zwei) == {1: 'frei', 2: 'frei', 3: 'frei'} and {f['woher'] for f in zwei['attributes']['flaechen']} == {'gerechnet'} and zust(zwei2)[1] == zust(zwei3)[1] == 'bedeckt', 'die Haelfte von zwei Flaechen bestaetigt keine: nachtraeglich gemeldeter Schnee zaehlt (%s)' % zust(zwei2))
    # --- gemeinsamer Messwert, drittes Gegenlesen: was gestern beide brachten, eine hellere Sonne oder eine Fassade spricht die flache nicht frei
    beide = lambda bis, mal, k=KG, x=om(neu={(-1, 8): 5.0}), h=0: zust(lauf(x, k, lambda e, t: w((1290 * mal * (2 if t < bis else 1) + t.minute) if tags(t) else 0), std=40, ende=j0 + _dt.timedelta(hours=h))[0])
    ck(beide(j0 - _dt.timedelta(hours=21), 1.25, h=1)[1] == 'bedeckt', 'der Schnee fiel sechs Stunden spaeter als vorhergesagt, heute 25 % heller: die flache ist wieder bedeckt')
    wechsel = lambda e, t: w((1290 * (1.1 if t.hour % 2 == 0 else 2.6) + t.minute) if tags(t) else 0)
    ck(zust(lauf(sn, KG, wechsel)[0])[1] == 'bedeckt', 'jede der Stunden muss es tragen, nicht nur ihr Mittel')
    fa, _ = lauf(sn, dict(K, dach1_mess='sensor.a', dach3_mess='sensor.a', dach3_kwp=10), nur(1.9))
    ck(zust(fa)[1] == 'bedeckt', 'neben einer Fassade sagt der gemeinsame Messwert nichts ueber die flache (%s)' % zust(fa))
    KK_ = dict(K, dach1_mess='sensor.a', dach2_mess='sensor.a', dach2_kwp=0.8)
    ck(zust(lauf(zz, KK_, nur(1.05))[0])[1] == 'frei', 'eine kleine steile Flaeche am selben Eingang haelt das Urteil ueber die grosse nicht auf')
    le = {'hourly': dict(om(neu={(-3, 5): 0.25})['hourly'])}
    le['hourly']['snow_depth'] = [0.08] * len(le['hourly']['time'])
    for d_ in (0, 1, 2):   # beim ersten Lauf nicht schon bedeckt
        le['hourly']['snow_depth'][d_] = 0.0
    trueb = lambda e, t: w(((100 if t.date() == j0.date() - _dt.timedelta(days=2) else 2530) + t.minute) if tags(t) else 0)
    KF = dict(K, dach1_mess='sensor.a', dach3_mess='sensor.a', dach3_kwp=10)
    lt = [zust(lauf(le, KF, trueb, std=x, ende=j0 + _dt.timedelta(hours=x - 63))[0])[1] for x in (31, 63)]
    ck(lt == ['bedeckt', 'frei'], 'leichter Schnee und ein trueber Tag an einem gemeinsamen Eingang: ohne neue Messung gilt nach gut einem Tag wieder das Wetter (%s)' % lt)
    tau = {'hourly': dict(om(neu={(-4, 5): 5.0})['hourly'])}
    tau['hourly']['temperature_2m'] = [6.0 if x < u0 - 3 * 86400.0 and x > u0 - 4 * 86400.0 + 7 * 3600.0 else c for x, c in zip(tau['hourly']['time'], tau['hourly']['temperature_2m'])]
    tau['hourly']['snow_depth'] = [0.05] * len(tau['hourly']['time'])
    ei2, _ = lauf(tau, K1, lambda e, t: None if j0 - _dt.timedelta(hours=46) < t else w(25 + t.minute % 7 if tags(t) else 0), std=90)
    ck(zust(lauf(tau, std=90)[0])[1] == 'frei' and zust(ei2)[1] == 'bedeckt', 'mit eigenem Messwert bleibt sie nach einer Luecke bedeckt, bis er wieder etwas bringt (%s)' % ei2['attributes']['flaechen'][0])
    # --- der Schnee von heute frueh wird erst nach dem Urteil gemeldet, seitdem kam keine neue Sonnenstunde
    e0 = j0 + _dt.timedelta(hours=3)
    s1_ = lauf(om(), K1, lambda e, t: w((1290 if t < j0 - _dt.timedelta(minutes=30) else 3) + t.minute % 7 if tags(t) else 0), ende=e0)[1]
    s2_, _ = lauf(om(neu={(0, 10): 5.0}), K1, lambda e, t: w(0), st=s1_, std=1, ende=e0 + _dt.timedelta(hours=1))
    ck(zust(s2_)[1] == 'bedeckt', 'nennt das Wetter nachtraeglich Schnee, wird neu geurteilt (%s)' % s2_['attributes']['flaechen'][0])
    # --- der Boden nach dem Wetterdienst
    bo = om(neu={(-1, 2): 2.0})
    bo['hourly']['snow_depth'] = [0.0] * len(bo['hourly']['snow_depth'])
    bod, _ = lauf(bo, K1, lambda e, t: w(3 + t.minute % 7 if tags(t) else 0))
    ck(zust(bod)[1] == 'bedeckt' and tag(bod, 1) is not None, 'misst die Flaeche nichts, spricht der schneefreie Boden der Rechnung sie nicht frei (%s)' % bod['attributes']['weit_schnee'])
    # --- Akku am Messwert
    for nacht, tagw in ((300, 520), (60, 520), (-2000, 520), (-300, 1200)):
        ha, _ = lauf(zz, KM, lambda e, t: w((tagw if tags(t) else nacht) + t.minute / 60.0))
        ck(zust(ha)[1] == zust(ha)[2] == 'bedeckt' and ha['attributes']['gemessen'][0]['grund'] == 'liefert auch nachts', 'nachts %d W: er sagt nichts (%s)' % (nacht, ha['attributes']['gemessen']))
    spaet, st4 = lauf(zz, KM, lambda e, t: w(1200 + t.minute if tags(t) else 0))
    ck(zust(spaet)[1] == 'frei', 'erst frei gemessen')
    spaet, st4 = lauf(zz, KM, lambda e, t: w(1200 + t.minute if tags(t) else 400 + t.minute), st=st4, std=10, ende=j0 + _dt.timedelta(hours=12))
    ck(zust(spaet)[1] == 'bedeckt', 'steckt doch ein Akku darin, gilt auch sein Urteil von vorhin nicht mehr (%s)' % spaet['attributes']['flaechen'][0])
    steht, _ = lauf(zz, KM, lambda e, t: w(1200 + t.minute if tags(t) else 1200 if t.day == 11 else 0))
    ck(steht['attributes']['gemessen'][0]['grund'] != 'liefert auch nachts', 'ein ueber Nacht stehender Wert ist kein Akku')
    drei, _ = lauf(zz, KM, lambda e, t: w(1200 + t.minute if tags(t) else 3))
    ck(zust(drei)[1] == 'frei', 'steht nachts immer dasselbe Watt da, ist die Nacht trotzdem still (%s)' % drei['attributes']['gemessen'][0])
    # --- Vorhersage kam zu spaet, Messwert faellt aus, passt nicht, Stand unvollstaendig
    vs, st5 = lauf(om(), std=3)
    vs2, _ = lauf(sn, st=json.loads(json.dumps(st5)), std=1, ende=j0 + _dt.timedelta(hours=1))
    ck(vs['state'] == 'frei' and zust(vs2) == {1: 'bedeckt', 2: 'frei', 3: 'frei'}, 'Schnee, den die Vorhersage erst nachtraeglich nennt, zaehlt noch (%s)' % zust(vs2))
    to, st6 = lauf(zz, KM, lambda e, t: w(0))
    to2, _ = lauf(om(neu={(-1, 2): 8.0}), KM, lambda e, t: None, st=json.loads(json.dumps(st6)), std=34, ende=j0 + _dt.timedelta(hours=34))
    ck([f['woher'] for f in to['attributes']['flaechen'][:2]] == ['gemessen'] * 2 and [f['woher'] for f in to2['attributes']['flaechen'][:2]] == ['gerechnet'] * 2 and not tag(to2, 1, 'h_frei') and tag(to2, 1),
       'ein Messwert, der seit gestern schweigt, sperrt die ganze Anlage nicht mehr (%s)' % to2['attributes']['flaechen'])
    ei, _ = lauf(zz, KM, lambda e, t: w(20 + t.minute if tags(t) else 0, 'kW'))
    ck(zust(ei)[1] == 'bedeckt' and ei['attributes']['gemessen'][0]['grund'] == 'Messwert passt nicht zur Flaeche', 'ein Vielfaches des Moeglichen ist nicht diese Flaeche (%s)' % ei['attributes']['gemessen'])
    halb_ = json.loads(json.dumps(st6))
    halb_['anker']['fl']['1'] = {}
    ck(zust(zustand(halb_, {n: zz for n in (1, 2, 3)}, KM, j0, tz))[1] == 'bedeckt' and set(halb_['anker']['fl']['1']) == set(halb_['anker']['fl']['2']), 'ein unvollstaendiger Stand faengt von vorn an')
    krumm = [json.loads(json.dumps(st6)) for _ in range(4)]
    krumm[0]['mess'][list(krumm[0]['mess'])[0]] = None
    krumm[1]['anker']['fl']['1'].update(r=7)
    krumm[3]['anker']['fl']['1']['seit'] = 'gestern'
    krumm[2]['urteile'] = [{'h': 'x', 'g': 1, 'ab': None, 'frei': 3, 'zu': None}]
    ck([lauf(zz, KM, lambda e, t: w(0), st=x, std=2)[0]['state'] for x in krumm] == ['teils'] * 4, 'falsche Werte im gespeicherten Stand: von vorn, nicht stumm')
    # --- Kappung, Fehlerwege, Speichern
    kap, _ = lauf(sn, dict(K, dach1_wr=1, dach2_wr=1, wr1_kw=1), std=1)
    ck(tag(kap, 1)[10] == 1.0, 'am begrenzten Wechselrichter fuellt die freie Flaeche die Luecke der bedeckten')
    ck(zustand({}, {}, K, j0, tz)['state'] == 'unavailable' and zustand({}, {1: om()}, {}, j0, tz)['attributes']['grund'] == 'keine Flaechen angegeben' and zustand({'fl': 7, 'bis': 'x', 'mess': {}}, {n: sn for n in (1, 2, 3)}, K, j0, tz)['state'] == 'teils',
       'ohne Wetter oder Flaechen unavailable; ein kaputter Stand faengt von vorn an')
    ohne = om()
    del ohne['hourly']['snowfall']
    ck('Wetter ohne Schnee' in zustand({}, {n: ohne for n in (1, 2, 3)}, K, j0, tz)['attributes']['grund'], 'Antwort ohne Schnee: der Grund')
    st3 = json.loads(json.dumps(st))
    ck(zustand(st3, {n: sn for n in (1, 2, 3)}, KM, j0, tz) == zustand(st, {n: sn for n in (1, 2, 3)}, KM, j0, tz) and len(json.dumps(st)) < 9000, 'der Stand uebersteht Schreiben und Lesen und bleibt klein (%d)' % len(json.dumps(st)))
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
