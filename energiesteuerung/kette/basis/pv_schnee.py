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
AKKU_PRUEF = True       # AKKU_PRUEF_V1: die Angabe 'der Hausakku steckt in diesem Messwert' am Messwert pruefen. Rueckweg: False (dann gilt die Angabe)
AKKU_PRUEF_W = 150.0    # gibt der Akku wenigstens so viel ab, muss es am Ausgang zu sehen sein: ...
AKKU_FEHLT, AKKU_DA = 0.1, 0.5   # ... unter diesem Anteil fehlt er dort, ab diesem kann er darin stecken, dazwischen sagt es nichts
AKKU_PROBEN, AKKU_STUNDEN, AKKU_SPANNE_H, AKKU_MEHR = 12, 3, 24, 2   # so viele Messungen in so vielen Stunden, die erste und die letzte so weit auseinander, widerlegen die Angabe, wenn es so viel mal mehr sind als die dafuer (ein Ausgang, der eine Nacht lang auf 0 haengt, reicht nicht) ...
AKKU_GROB_W = 1500.0    # zeigt ein Ausgang nur ganze kW, muss der Akku wenigstens so viel abgeben
AKKU_PRUEF_TAGE = 14    # ... aus den letzten Tagen: danach zaehlt sie nicht mehr, und die Angabe gilt wieder
SAGEN_W, SAGEN_W_JE_KWP, SAGEN_W_MAX = 30.0, 30.0, 100.0   # MESS_SAGEN_V1: genannt wird Leistung bei Nacht erst ab hier; darunter ist es der Eigenverbrauch, den mancher Sensor ohne Vorzeichen zeigt
ZUVIEL_K, ZUVIEL_W, ZUVIEL_KWP = 1.3, 50.0, 0.2   # mehr als das je kWp (und so viel dazu) bringt keine Flaeche im Mittel einer Stunde; unter einem Modul sagt die Groesse nichts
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
    for k in [k for k, m in M.items() if not isinstance(m, dict) or not isinstance(m.get('h', {}), dict) or any(m.get(x) is not None and _zahl(m[x]) is None for x in ('akku', 'still', 'nachts')) or not isinstance(m.get('lud', {}), dict) or any(_zahl(x) is None for x in m.get('lud', {})) or not all(isinstance(x, list) and len(x) == 5 for x in m.get('h', {}).values())]:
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


def _akku_wr(kennwerte, akku):
    """AKKU_PRUEF_V1: {Wechselrichter: (Schluessel, [Sensoren])}, an deren Messwert laut Angabe der Hausakku haengt; der Schluessel nennt auch die zwei Leistungen des Akkus"""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    if not AKKU_PRUEF or not isinstance(akku, (list, tuple)):
        return {}
    W = {w: [e for e in (x.strip() for x in str(k.get('wr%d_mess' % w) or '').split(',')) if e] for w in range(1, 7) if int(_zahl(k.get('wr%d_akku' % w)) or 0) == HYBRID_JA}
    return {w: ('+'.join(sorted(set(S)) + list(akku)), sorted(set(S))) for w, S in W.items() if S}


def akku_pruefen(stand, kennwerte, akku, hole, jetzt):
    """AKKU_PRUEF_V1 (31.12.2026, zweites Haus: ein Mikro-Wechselrichter mit 6 W stand mit 1,7 kW da, weil der Hausakku als mitgemessen angegeben war): eine Probe je Wechselrichter, an dem
    der Hausakku haengen soll. Gibt der Akku kraeftig ab und am Ausgang kommt nichts davon an, steckt er nicht darin; das gilt bei Tag und Nacht, denn Module machen den Ausgang nur
    groesser. Laden sagt nichts: bei Sonne geht alles in den Akku, und mancher Ausgang zeigt beim Netzladen 0. Fuehrt stand['akku_pruef'] = {Schluessel: {Stunde: [fehlt, da]}} und
    stand['akku_nicht'] = [[Wechselrichter, sein Messwert], ...], deren Angabe widerlegt ist (mit Messwert: nach einer Aenderung der Einrichtung gilt es nicht mehr). stand['akku_ab'] =
    die letzte Abgabe des Akkus: steht sie still, ist es keine neue Messung."""
    P = stand.get('akku_pruef')
    P = {n: {h: x for h, x in S.items() if _zahl(h) is not None and float(h) >= jetzt.timestamp() - AKKU_PRUEF_TAGE * 86400.0 and isinstance(x, list) and len(x) == 2 and all(type(y) is int and y >= 0 for y in x)}
         for n, S in P.items() if isinstance(S, dict)} if isinstance(P, dict) else {}
    W, h, nicht = _akku_wr(kennwerte, akku), str(int(jetzt.timestamp() // 3600 * 3600)), []
    ab = stand.get('akku_ab')
    for w, (n, S) in sorted(W.items()):
        L, grob = [], False
        for e in S + list(akku):
            try:
                z = hole(e)
                L.append(_watt(z))
                grob = grob or (e in S and z['attributes'].get('unit_of_measurement') == 'kW' and '.' not in str(z['state']))
            except Exception:   # noqa: BLE001   eine tote Quelle ist keine Probe
                L.append(None)
        neu = L[-1] is not None and ab is not None and L[-1] != ab
        stand['akku_ab'] = L[-1]
        J = P.setdefault(n, {})
        if None not in L and neu and L[-1] >= (AKKU_GROB_W if grob else AKKU_PRUEF_W) and L[-2] <= _no.HYBRID_RUHE_W:
            a = sum(L[:-2]) / L[-1]
            if abs(a) < AKKU_FEHLT or a >= AKKU_DA:
                x = J.setdefault(h, [0, 0])
                x[0 if abs(a) < AKKU_FEHLT else 1] += 1
        f, d, H = sum(x[0] for x in J.values()), sum(x[1] for x in J.values()), [t for t, x in J.items() if x[0] > x[1]]
        if f >= AKKU_PROBEN and len(H) >= AKKU_STUNDEN and max(map(float, H)) - min(map(float, H)) >= AKKU_SPANNE_H * 3600.0 and f >= AKKU_MEHR * d:   # am Tag kann auch ein Wechselrichter ohne Akku so viel bringen, wie der Akku gerade abgibt
            nicht.append([w, ','.join(S)])
    stand['akku_pruef'], stand['akku_nicht'] = {n: P[n] for n, _s in W.values()}, nicht
    return nicht


def wirksam(kennwerte, nicht):
    """AKKU_PRUEF_V1, rein: die Kennwerte, mit denen gerechnet wird: wo die Messung den Akku am Ausgang widerlegt hat, zeigt der Messwert nur die Module"""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    if not AKKU_PRUEF or not isinstance(nicht, list):
        return k
    N = [x for x in nicht if isinstance(x, (list, tuple)) and len(x) == 2 and type(x[0]) is int and isinstance(x[1], str)]
    return dict(k, **{'wr%d_akku' % w: HYBRID_NEIN for w, m in N if int(_zahl(k.get('wr%d_akku' % w)) or 0) == HYBRID_JA and ','.join(sorted({e.strip() for e in str(k.get('wr%d_mess' % w) or '').split(',')} - {''})) == m})


def _zuviel(m, kwp):
    """bringt der Messwert im Mittel einer Stunde mehr, als diese Module je koennen? Dann misst er etwas anderes (die ganze Anlage, falsche Einheit), oder die Groesse stimmt nicht"""
    return kwp >= ZUVIEL_KWP and any(x[0] >= PROBEN_MIN and x[1] / x[0] > ZUVIEL_K * 1000.0 * kwp + ZUVIEL_W for x in m['h'].values())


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
                if f == 'akku' and x[1] / x[0] > min(max(SAGEN_W, SAGEN_W_JE_KWP * kwp), SAGEN_W_MAX):   # er bringt etwas (ein Eigenverbrauch bei Nacht ist kein falscher Messwert)
                    m['nachts'] = max(h, m.get('nachts') or 0.0)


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
        if (m.get('nachts') or 0.0) > max(m.get('still') or 0.0, H - 2 * 86400.0):   # MESS_SAGEN_V1: nur, solange die juengste Nacht es zeigt
            b['falsch'] = 'akku' if g.get('akku') else 'nachts'   # 'akku': gerechnet aus Ausgang und Akku, die nicht zusammenpassen
        elif _zuviel(m, sum(kwp[n] for n in g['flaechen'])):
            b['falsch'] = 'akku' if g.get('akku') else 'zuviel'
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/pv_schnee_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'pv_schnee', name)


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
