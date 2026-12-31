#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.warmwasser -- WARMWASSER_PLAN_V1 (25.12.2026, doku BAU_2026-12-109): wann Warmwasser-Waermepumpe und Elektroboiler Strom nehmen.

Ein Geraet ist ein Ding mit geraet.wasser. Es gibt zwei Arten, es zu stellen:
  heben    PV-/SG-Eingang oder Betriebsart (Normalzustand aus): die App kann nur MEHR heizen, bis hoch_c. Sonst haelt das Geraet sein eigenes Soll (eigen_c, faellt um eigen_k, dann heizt es).
  sperren  Schalter vor Boiler oder Waermepumpe (Normalzustand an): die App sperrt und gibt frei; der Regler im Geraet steht auf hoch_c. Nie unter eigen_c - eigen_k: dort gibt der Treiber von
           selbst frei, ohne auf den Plan zu warten. Ohne Temperaturfuehler sperrt die App nicht.
Rechnung (planen): dynamische Optimierung ueber Temperatur, Zustand des eigenen Reglers und den Lauf gegen Legionellen, ueber die Viertel des Plans und die Stunden des Weitblicks. Strom kommt zuerst
aus dem Ueberschuss (kostet die Verguetung), dann aus dem Netz. Der Speicher ist EINE Temperatur (Schichtung kennt sie nicht).
Lauf gegen Legionellen (hygiene {c, halten_min, alle_tage}): einmal so lange am Stueck so heiss, spaetestens alle_tage nach dem letzten Mal. Erledigt ist er nur mit Messung: war das Wasser durch Sonne schon
heiss genug, entfaellt er. An der Frist laeuft er zu jedem Preis.
Verbrauch: geschaetzt aus den Personen, gelernt aus Fuehler und/oder gemessener Leistung (lernen). Merker ~/verteiler/warmwasser.json, geschrieben nur im echten Lauf.
Leser: Verteiler (vt_09), Treiber (untergrenze), grundlast.py (abzug). Standardbibliothek, kein Netz.
Aufruf: python3 -B basis/warmwasser.py --selbsttest | --mutanten"""
import datetime as dt
import json
import math
import os
import sys

FASSUNG = 'WARMWASSER_V1'
MERKER_REL = os.path.join('verteiler', 'warmwasser.json')
KWH_JE_L_K = 1.163e-3
RAUM_C = 18.0              # um den Speicher herum. Gesetzt
VERLUST_KW_300 = 0.06      # Warmhalten eines 300-l-Speichers bei 50 C (Annahme, rund 1,4 kWh am Tag); kleinere nach der Oberflaeche
KWH_PERSON = 1.6           # Waerme je Person und Tag: rund 40 l mit 45 C (Annahme, bis gelernt ist)
PERSONEN = 3
WEG_C = 10.0               # so weit darf ein gesperrter Boiler auskuehlen, solange niemand da ist
NUTZ_C = 40.0              # kaelter darf es beim Zapfen nicht werden
LUECKE_LAUF_H = 1.0        # LAUF_GANZ_V1: so lange Luecken schliesst sie; ist das Wasser waermer als gedacht, heizte sie sonst zu lange weiter
NIE_KAELTER_K = 0.5       # FAHRPLAN_V1: so genau rechnet der Plan die Temperatur; einen kaelteren Plan nimmt die gemeinsame Rechnung nicht
KALT_EUR = 2.0             # je K und Stunde darunter
WARM_EUR = 0.10            # je K und Stunde unter der Wunschtemperatur in einer Warmzeit
START_EUR, START_WP_EUR = 0.02, 0.05   # je Einschalten eines Heizstabs, eines Verdichters
OHNE_NETZ_EUR = 1.0        # je kWh Netzstrom, die die App ausloest, obwohl sie nur Sonne nehmen darf: mehr als jeder Preis, weniger als die Frist
NIE_EUR = 50.0             # OHNE_NETZ_V1: je kWh, die sogar nach der Vorhersage aus dem Netz kaeme: so ein Lauf wird nie gewaehlt. Ausnahme ist allein der Lauf gegen Legionellen
VOR_FRIST_H = 24.0         # ein Boiler ohne Netzstrom darf dafuer so lange vor der Frist ans Netz
ZUVIEL_EUR = 1.5           # je kWh ueber der Grenze am Hausanschluss (wie stromheizung.py)
FRIST_EUR = 5.0            # je Stunde ueber der Frist
LAUF_EUR = 0.05            # je Stunde des Laufs gegen Legionellen: ueber die Wunschtemperatur heizt die App nur dafuer, nicht als Vorrat
LIEB_EUR = 0.0005          # je kWh: entscheidet nur bei Gleichstand, ob die App oder der eigene Regler heizt
JE_K = 8                    # RASTER_FEIN_V1: Stufen je K, in denen der Plan rechnet. Mit 1 verschmierte der Speicher von Schritt zu Schritt: an 92 Plaenen des zweiten Hauses kostete das rund 2 ct je Plan
SONNE_RESERVE = 2.0        # voll zaehlt die Sonne erst, wenn so viel mehr vorhergesagt ist, wie das Geraet braucht
FRIST_NEU_H = 48.0         # nie ein heisses Mal gemessen: der erste Lauf spaetestens nach zwei Tagen
HYG_UEBER_K = 1.5          # so weit ueber die geforderte Temperatur heizt der Lauf, damit der Fuehler sie haelt
HYG_H_TAG = 8.0            # laenger heizt ein Lauf am Tag nicht (grosse Speicher: hyg_stunden): dann schafft das Geraet die Temperatur nicht, und das muss jemand erfahren
T_LO = 30                  # unterste Stufe der Rechnung (C)
QUARTER_H = 24.0           # so lange rechnet sie in Vierteln, danach in Stunden
LERN_TAGE, LERN_MIN_TAGE = 28, 4
LERN_TAG_H = 20.0          # so viele Stunden muss ein Tag gesehen sein
LERN_KLEMME = (0.25, 4.0)  # gegen die Schaetzung aus den Personen
RUHIG_H = 8.0              # FUEHLER_RUHIG_V1: so lange gilt der letzte Wert eines Fuehlers, der nur bei einer Aenderung meldet, solange das Wasser damit klar warm ist
RUHIG_K = 8.0              # FUEHLER_RUHIG_V1: klar warm heisst so weit ueber der Untergrenze
RUHIG_HEIZT_H = 1.0        # FUEHLER_RUHIG_V1: so lange darf geheizt werden, ohne dass er sich ruehrt; danach gilt er als ausgefallen
FUEHLER_LUECKE_H = 2.0     # AUSSETZER_LERNEN_V1: so lange wartet das Lernen auf den naechsten Wert des Fuehlers
LUECKE_H = 0.6
MELDE_MIN = 30.0           # so lange nach seiner letzten Meldung gilt der letzte Wert des Fuehlers als Nachweis noch
ALTER_H = 3.0              # so lange darf der Fuehler schweigen (wie RAUM_ALTER_H im Treiber)
EIGEN_K = 5.0              # Schaltabstand des eigenen Reglers, wenn niemand ihn nennt
PROFIL_TAGE = 11           # so lange nach dem Einrichten steckt sein Strom noch im gelernten Hausverbrauch (wie stromheizung.py)
AN_ANTEIL = 0.3            # ab diesem Anteil der Leistung gilt es als heizend
ZAPF = [0.01] * 6 + [0.16, 0.16, 0.06, 0.03, 0.02, 0.03, 0.05, 0.03, 0.02, 0.02, 0.03, 0.05, 0.09, 0.09, 0.05, 0.03, 0.01, 0.01]   # Anteil je Stunde ohne Messung (Annahme: morgens und abends)
TOT = ('unknown', 'unavailable', 'none', '', None)


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _zeit(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else None


def _iso(t):
    return t.isoformat(timespec='seconds')


# ---------------- das Geraet ----------------
def geraete(anlage):
    """-> [Geraet] nach Rang. Eins mit Befund fehlt hier (der Planer meldet es an seinem Stellweg)."""
    L = []
    for d in anlage.dinge():
        if not isinstance(d.get('geraet'), dict):
            continue
        try:
            g = anlage.geraet(d.get('id'))
            if isinstance(g.get('wasser'), dict):
                L.append(lesen(d.get('id'), g))
        except (KeyError, ValueError):
            continue
    return sorted(L, key=lambda d: (d['rang'], str(d['id'])))


def lesen(id_, g):
    """der Block des Geraets -> die Zahlen der Rechnung. Wirft bei fehlender Leistung oder Groesse (KeyError, ValueError)."""
    w = g['wasser']; sch = g.get('schalten') or {}; le = g.get('leistung') or {}; z = g.get('ziel') or {}
    kw = le.get('w'); kw = [x for x in (kw if isinstance(kw, list) else [kw.get('vorgabe') if isinstance(kw, dict) else kw])]
    kw = [_zahl(x) for x in kw if _zahl(x) is not None]; liter = _zahl(w.get('liter')); cop = _zahl(w.get('cop')) or 1.0
    if not kw or not kw[0] > 0 or not liter or not liter > 0 or not cop >= 1.0:
        raise ValueError('wasser: Leistung %r, liter %r, cop %r' % (le.get('w'), w.get('liter'), w.get('cop')))
    f = ((z.get('fuehler') or [{}])[0] or {}).get('entities') or []; f = f[0] if f else None
    m = le.get('messung')
    d = {'id': id_, 'name': g.get('name') or str(id_), 'stellweg': g.get('stellweg') or 'ding_%s' % id_, 'rang': g.get('rang') if isinstance(g.get('rang'), int) else 50,
         'weg': 'sperren' if sch.get('normal') == 'an' and sch.get('art') == 'schalter' else 'heben', 'kw': kw[0] / 1000.0, 'kw_alle': sum(kw) / 1000.0, 'cop': cop, 'liter': liter,
         'c_k': liter * KWH_JE_L_K, 'ua': VERLUST_KW_300 / (50.0 - RAUM_C) * (liter / 300.0) ** (2.0 / 3.0), 'fuehler': (f.get('entity') if isinstance(f, dict) else f) or w.get('fuehler') or None,
         'messung': [m] if isinstance(m, str) else [x for x in m or [] if isinstance(x, str)], 'kontakte': [k.get('entity') for k in sch.get('kontakte') or [] if isinstance(k, dict) and k.get('entity')],
         'art': sch.get('art'), 'hoch': w.get('hoch_c') if w.get('hoch_c') is not None else z.get('soll'), 'eigen_c': _zahl(w.get('eigen_c')), 'eigen_k': _zahl(w.get('eigen_k')) or EIGEN_K,
         'netz': w.get('netz') is True, 'warm': w.get('warm') or None, 'warm_c': _zahl(w.get('warm_c')), 'personen': _zahl(w.get('personen')) or PERSONEN, 'hygiene': None}
    h = w.get('hygiene')
    if isinstance(h, dict):
        d['hygiene'] = {'c': float(h['c']), 'halten_min': float(h['halten_min']), 'alle_tage': float(h['alle_tage'])}
    return d


def einsetzen(d, Z):
    """die Zahlen, die an einem Regler in Home Assistant haengen duerfen (Wunschtemperatur) -> Geraet mit hoch_c und eigen_c"""
    h = d['hoch']
    if isinstance(h, dict):
        v = _zahl((Z.get(h.get('entity')) or {}).get('state')) if h.get('entity') else None
        h = v if v is not None else _zahl(h.get('vorgabe'))
    h = _zahl(h)
    if h is None:
        raise ValueError('keine Wunschtemperatur')
    e = d['eigen_c'] if d['eigen_c'] is not None else h - 5.0
    return dict(d, hoch_c=max(h, e), eigen_c=min(e, h))


def eigener_zaehler(d, L):
    """misst sein Zaehler nur dieses Geraet? L: geraete(). Teilen sich zwei einen, zaehlte derselbe Strom doppelt"""
    return bool(d['messung']) and not any(set(d['messung']) & set(x['messung']) for x in L if x['id'] != d['id'])


def untergrenze(eigen_c, eigen_k):
    """hier gibt ein gesperrtes Geraet von selbst frei: so kalt wuerde es auch mit dem eigenen Regler. Eine Regel fuer Plan und Treiber."""
    return eigen_c - eigen_k


def darf_sperren(d):
    """Sperren nur mit Temperatur. Gemessen (25.12.2026, vier Wochen im Kreis): nur mit dem Stromzaehler wird es an Tagen mit viel Duschen kalt, und mit genug Vorsicht spart es nichts mehr."""
    return d['weg'] == 'heben' or bool(d['fuehler'])


def glaubhaft(v):
    """Grad Celsius eines Speichers oder None: genau 0 oder darunter und ab 100 ist ein Fuehler, der gerade nichts misst. Eine Regel fuer jeden, der so einen Wert liest."""
    return v if v is not None and 0.0 < v < 100.0 else None


def ruhig_ab(eigen_c, eigen_k):
    """FUEHLER_RUHIG_V1: ab so viel Grad gilt ein ruhiger Fuehler laenger. Eine Regel fuer Plan und Treiber, nicht vor einem gesperrten Boiler (weg 'sperren')."""
    return untergrenze(eigen_c, eigen_k) + RUHIG_K


def temperatur(Z, eid, ts=None, ruhig=None):
    """-> Grad Celsius oder None. ts (Sekunden): ein Fuehler, der sich seit ALTER_H nicht gemeldet hat, zaehlt nicht. Eine Regel fuer Plan und Treiber.
    ruhig (Grad, ruhig_ab): ab da zaehlt er bis RUHIG_H. Meldet er ganze Grad und nur bei einer Aenderung, steht ein warmer Speicher stundenlang still (Echtfall zweites Haus, 30.12.2026)."""
    z = Z.get(eid) or {}; v = _zahl(z.get('state'))
    if v is None:
        return None
    g = _zeit(z.get('last_reported')) or _zeit(z.get('last_updated'))
    if (z.get('attributes') or {}).get('unit_of_measurement') in ('\u00b0F', 'F'):
        v = (v - 32.0) / 1.8
    if ts is not None and g is not None and ts - g.timestamp() > (ALTER_H if ruhig is None or v < ruhig else RUHIG_H) * 3600.0:
        return None
    return glaubhaft(v)


def strom(d, Z):
    """-> (kW jetzt, 'gemessen' | None)"""
    if not d['messung']:
        return None, None
    v = [_zahl((Z.get(e) or {}).get('state')) for e in d['messung']]
    if any(x is None for x in v):
        return None, None
    f = [{'kW': 1000.0, 'MW': 1000000.0}.get(((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement'), 1.0) for e in d['messung']]
    return max(0.0, sum((abs(x) if len(v) > 1 else x) * y for x, y in zip(v, f))) / 1000.0, 'gemessen'   # mehrere sind Phasen: der Betrag, wegen der Einbaurichtung (wie wp.el_w)


def cop_bei(d, T):
    """Arbeitszahl bei dieser Speichertemperatur; angegeben ist sie bei 50 C (Quelle 15 C, je 5 K am Waermetauscher). Heizstab: 1"""
    if d['cop'] <= 1.05:
        return 1.0
    f = lambda x: (x + 278.15) / (x - 5.0)
    return max(1.0, d['cop'] * f(max(25.0, T)) / f(50.0))


# ---------------- Verbrauch ----------------
def schaetzung(d):
    """[kWh Waerme je Stunde des Tages] ohne Messung"""
    s = sum(ZAPF)
    return [d['personen'] * KWH_PERSON * x / s for x in ZAPF]


def gelernt(d, m):
    """-> ([kWh je Stunde], Tage) aus dem Merker oder None. Je Stunde das Mittel der Tage; mit Fuehler kennt die App die Tageszeit, ohne nur die Menge am Tag."""
    T = [t for t in (m.get('tage') or {}).values() if isinstance(t, dict) and _zahl(t.get('h')) is not None and t['h'] >= LERN_TAG_H and isinstance(t.get('zapf'), list) and len(t['zapf']) == 24]
    if len(T) < LERN_MIN_TAGE:
        return None
    s = schaetzung(d); ganz = sum(s)
    tag = sum(sum(t['zapf']) * 24.0 / t['h'] for t in T) / len(T)
    tag = max(LERN_KLEMME[0] * ganz, min(LERN_KLEMME[1] * ganz, tag))
    U = [t for t in T if t.get('uhr')]   # nur Tage, an denen der Fuehler durchgehend meldete, sagen etwas ueber die Tageszeit; die anderen zaehlen fuer die Menge
    if len(U) < LERN_MIN_TAGE:
        return [x * tag / ganz for x in s], len(T)
    je = [max(0.0, sum(t['zapf'][h] for t in U) / len(U)) for h in range(24)]
    r = min(1.0, len(U) / 14.0)   # die ersten zwei Wochen zaehlt die Annahme ueber die Tageszeit noch mit
    su = sum(je) or 1.0
    return [tag * (r * a / su + (1.0 - r) * b / ganz) for a, b in zip(je, s)], len(T)


def strom_gemessen(m):
    """STROM_TAG_V1: -> (kWh Strom am Tag, Tage) vom eigenen Zaehler des Geraets oder None. Alles, was es zieht: Zapfen, Verluste, Bereitschaft, Lauf gegen Legionellen."""
    T = [t for t in (m.get('tage') or {}).values() if isinstance(t, dict) and (_zahl(t.get('el_h')) or 0.0) >= LERN_TAG_H and _zahl(t.get('el')) is not None]
    return (sum(t['el'] * 24.0 / t['el_h'] for t in T) / len(T), len(T)) if len(T) >= LERN_MIN_TAGE else None


def verbrauch(d, m, aus=False):
    """-> ([kWh je Stunde], Text)"""
    if isinstance((m or {}).get('zapf_fest'), list):   # eingaenge(): was damals galt
        return list(m['zapf_fest']), 'von damals'
    g = None if aus else gelernt(d, m or {})
    return (g[0], 'gemessen an %d Tagen' % g[1]) if g else (schaetzung(d), 'gesch\u00e4tzt f\u00fcr %g Personen' % d['personen'])


# ---------------- ein Schritt des Speichers ----------------
def schritt(d, T, a, u, h, z, weg=False):
    """u: 0 = lassen (heben) bzw. sperren, 1 = mehr heizen bzw. freigeben, 2 = Lauf gegen Legionellen. a: heizt der Regler gerade? z = kWh, die gezapft werden. weg: niemand da, dann bleibt ein gesperrtes Geraet bis WEG_C aus (heben kann das nicht: dort gilt sein eigenes Soll).
    -> (Strom kWh, Temperatur danach, heizt danach). Rein."""
    e_, k_ = d['eigen_c'], d['eigen_k']
    if u == 0:
        if weg and d['weg'] == 'sperren':
            e_, k_ = WEG_C + 5.0, 5.0
        ziel, an = e_, a and T < e_ or T <= untergrenze(e_, k_)
    else:
        ziel = d['hygiene']['c'] + HYG_UEBER_K if u == 2 and d['weg'] == 'heben' else d['hoch_c']
        an = T < ziel - 0.5 if d['weg'] == 'heben' else (a and T < ziel - 0.25 or T <= ziel - k_)   # der Regler im Boiler springt erst nach seinem Schaltabstand an
    ab = z + d['ua'] * (T - RAUM_C) * h; e = 0.0; c = cop_bei(d, T)
    if an:
        e = max(0.0, min((d['kw_alle'] if u == 2 else d['kw']) * h, ((ziel - T) * d['c_k'] + ab) / c))
    n = T + (e * c - ab) / d['c_k']
    return e, n, bool(an and n < ziel - 0.25)


# ---------------- Rechnung ----------------
def in_fenster(warm, t):
    m = t.hour * 60 + t.minute
    for a, b in warm or []:
        a_, b_ = [int(x[:2]) * 60 + int(x[3:5]) for x in (a, b)]
        if (a_ <= m < b_) if a_ < b_ else (m >= a_ or m < b_):
            return True
    return False


def gruppieren(S):
    """die Viertel hinter QUARTER_H zu vollen Stunden zusammen -> [(Schritt, [Nummern der Viertel])]"""
    L, h, i = [], 0.0, 0
    while i < len(S):
        s = S[i]
        if h < QUARTER_H - 1e-9 or s['h'] > 0.3 or s['ab'].minute:
            L.append((s, [i])); h += s['h']; i += 1; continue
        J = [j for j in range(i, min(i + 4, len(S))) if S[j]['h'] < 0.3]; H = sum(S[j]['h'] for j in J)
        m = {'ab': s['ab'], 'h': H, 'pv': sum(S[j]['pv'] for j in J), 'ct': sum(S[j]['ct'] * S[j]['h'] for j in J) / H}
        if 'verg' in s:
            m['verg'] = sum(S[j].get('verg', 0.0) for j in J) / len(J)
        if 'frei' in s:
            m['frei'] = sum(S[j]['frei'] for j in J)
        if all(S[j].get('weg') for j in J):
            m['weg'] = True
        L.append((m, J)); h += H; i = J[-1] + 1
    return L


def planen(d, S, T0, a0, zapf, verguetung, frist=None, heiss_h=0.0, immer=None, preise=None, tafeln=None, nutz=NUTZ_C):
    """S = [{'ab' (Ortszeit), 'h', 'ct', 'pv', ('verg'), ('frei'), ('weg')}]; zapf = [kWh je Stunde des Tages]; frist: bis dahin muss der Lauf gegen Legionellen erledigt sein (None: nichts zu tun);
    heiss_h: so lange ist es schon am Stueck heiss. immer: 0 = nie eingreifen, 1 = immer mehr heizen (Vergleich, und fuer Geraete, die die App nicht stellt).
    preise (FAHRPLAN_V1): [ct je kWh] je Schritt aus der gemeinsamen Rechnung (basis/gemeinsam.py loese_mit): sie gelten statt Preis, Verguetung und Sonnenreserve; S sagt dann nur noch, wo Sonne da ist. None: so weit sieht sie nicht, dort gilt S.
    tafeln: ein dict, das der Aufrufer fuer weitere Rechnungen mit demselben Geraet, Verbrauch und Horizont behaelt (nur mit preise): was der Speicher je Zustand tut, haengt nicht am Preis.
    immer darf auch eine Liste von u je Schritt sein: genau dieser Plan, nachgerechnet. nutz: kaelter soll es beim Zapfen nicht werden.
    -> {'u', 'kwh', 'pv_kwh', 't' (am Anfang) je Schritt von S, 'eur', 'erledigt' (Beginn des Schritts oder None), 'eigen_eur' (was der Plan ausser dem Strom kostet: Starts, zu kalt, Frist, weniger der Rest im Speicher),
    'verboten' (kWh aus dem Netz, die die App ausloest, obwohl nur Sonne erlaubt ist)}. Rein."""
    hy = d['hygiene'] if frist is not None else None; heben = d['weg'] == 'heben'
    P = max(1, int(math.ceil(hy['halten_min'] / 15.0 - 1e-9))) if hy else 0
    EB = P + 1 if hy else 1   # ohne Lauf gegen Legionellen gibt es keinen Fortschritt zu rechnen
    p0 = min(P - 1, int(heiss_h * 4.0 + 1e-6)) if hy else 0
    t_lo = int(WEG_C) if d['weg'] == 'sperren' and any(s.get('weg') for s in S) else T_LO   # im Urlaub kuehlt ein gesperrter Boiler weiter aus, und das Aufheizen davor braucht seine Zeit
    hi = int(math.ceil(max([d['hoch_c'], T0] + ([hy['c'] + HYG_UEBER_K] if hy else [])))) + 1; n = (hi - t_lo) * JE_K
    ct = sorted(s['ct'] for s in S); med = ct[len(ct) // 2] / 100.0
    if preise is not None:   # FAHRPLAN_V1: der Platz am Hausanschluss und die Sonne stecken schon in diesen Preisen
        S = [dict({a: x for a, x in s.items() if a != 'frei'}, **(dict(ct=p, verg=p / 100.0) if p is not None else dict(verg=s.get('verg', verguetung)))) for s, p in zip(S, preise)]
    G = [(dict(s), J) for s, J in gruppieren(S)]
    U = (0, 1, 2) if hy and heben else (0, 1); c50 = cop_bei(d, 50.0)
    spaet = max(0.0, hy['c'] - d['eigen_c']) * d['c_k'] / c50 * (med + (0.0 if d['netz'] else OHNE_NETZ_EUR)) if hy else 0.0   # was ein Lauf ungefaehr kostet: einen Tag frueher als noetig kostet seinen Anteil davon


    def sonne(e, s):
        """so viel des Stroms kommt darauf gerechnet aus der Sonne"""
        return min(e, s['pv'] / SONNE_RESERVE)

    def darf(s, p):
        """OHNE_NETZ_V1: darf die App hier Netzstrom ausloesen, obwohl nur Sonne erlaubt ist? Nur beim Boiler (die Waermepumpe hat dafuer die eigene Handlung 2), kurz vor der Frist und bis der Lauf erledigt ist."""
        return hy is not None and not heben and p < P and s['ab'] >= frist - dt.timedelta(hours=VOR_FRIST_H)

    def zug(s, T, a, u, p):
        """-> (Kosten, T danach, a danach, Strom, davon Sonne, Kosten ohne den Strom)"""
        z = zapf[s['ab'].hour] * s['h'] if not s.get('weg') else 0.0
        e, T2, a2 = schritt(d, T, a, u, s['h'], z, bool(s.get('weg')))
        so = sonne(e, s); netz = e - so
        strom_ = so * s.get('verg', verguetung) + netz * s['ct'] / 100.0; k = 0.0
        if u == 2:
            k += LAUF_EUR * s['h']
        if u and not d['netz']:
            k += netz * OHNE_NETZ_EUR
            if u == 1 and not darf(s, p):
                k += max(0.0, e - s['pv']) * NIE_EUR
        if 'frei' in s:
            k += max(0.0, netz - s['frei']) * ZUVIEL_EUR
        if (e > 1e-9) and not a:
            k += START_EUR if d['cop'] <= 1.05 else START_WP_EUR
        if not s.get('weg'):
            k += max(0.0, nutz - T2) * s['h'] * KALT_EUR
            if d['warm_c'] is not None and in_fenster(d['warm'], s['ab']):
                k += max(0.0, d['warm_c'] - T2) * s['h'] * WARM_EUR
        return strom_ + k + s['lieb'] * e * (u > 0) + 1e-7 * u, T2, a2, e, min(e, s['pv']), k

    def weiter(s, p, T, T2):
        """der Fortschritt des Laufs -> (neu, Kosten)"""
        if p >= P:
            return p, 0.0
        q = p + int(round(s['h'] * 4.0)) if T >= hy['c'] - 1e-6 and T2 >= hy['c'] - 1e-6 else 0
        if q >= P:
            return P, spaet * max(0.0, (frist - s['ab']).total_seconds() / 86400.0) / hy['alle_tage']
        ende = s['ab'] + dt.timedelta(hours=s['h'])
        return q, FRIST_EUR * s['h'] if ende > frist else 0.0

    def wert(V, p, a, T):
        x = min(n - 1e-9, max(0.0, T - t_lo) * JE_K); i = int(x); r = x - i; v = V[p][a]
        return v[i] * (1.0 - r) + v[i + 1] * r + max(0.0, t_lo - T) * KALT_EUR

    e1 = max(1e-6, d['kw']); kost = []
    for s, _J in G:
        x = sonne(e1 * s['h'], s) / (e1 * s['h']); kost.append(x * s.get('verg', verguetung) * 100.0 + (1.0 - x) * s['ct'])
    for k, (s, _J) in enumerate(G):
        # Heizte der eigene Regler hier ohnehin, ist beides gleich teuer. Zu guenstigen Stunden loest es die App trotzdem selbst aus: ob er wirklich anspringt, haengt am Zapfen, und danach wird es teurer.
        nah = sorted(kost[k:k + 96]); s['lieb'] = -LIEB_EUR if kost[k] <= nah[len(nah) // 3] and (d['netz'] or s['pv'] >= e1 * s['h']) else 0.0
    V = None; ende_wert = [-(min(i / JE_K + t_lo, d['hoch_c']) - t_lo) * d['c_k'] / c50 * med * (0.0 if S[-1].get('weg') else 0.9) for i in range(n + 1)]
    if immer is None:
        V = [[[list(ende_wert), list(ende_wert)] for _p in range(EB)]]
        TAB = {} if tafeln is None else tafeln.setdefault('zeilen', {})   # (Dauer, gezapfte Waerme, weg) -> je Zustand und Handlung, was der Speicher tut: gleich fuer alle Tage und fuer alle Stunden mit gleichem Verbrauch

        def tafel(s):
            z = 0.0 if s.get('weg') else zapf[s['ab'].hour] * s['h']; schl = (round(s['h'], 4), z, bool(s.get('weg')))
            if schl not in TAB:
                tafel_ = []
                for a in (0, 1):
                    for i in range(n + 1):
                        T = t_lo + i / JE_K; Q = []
                        for u in U:
                            e, T2, a2 = schritt(d, T, bool(a), u, s['h'], z, schl[2])
                            x = min(n - 1e-9, max(0.0, T2 - t_lo) * JE_K); j = int(x)
                            Q.append((u, e, T2, int(a2), j, x - j, max(0.0, t_lo - T2) * KALT_EUR + (0.0 if schl[2] else max(0.0, nutz - T2) * s['h'] * KALT_EUR) + 1e-7 * u
                                      + (LAUF_EUR * s['h'] if u == 2 else 0.0) + ((START_EUR if d['cop'] <= 1.05 else START_WP_EUR) if e > 1e-9 and not a else 0.0), hy is not None and T >= hy['c'] - 1e-6 and T2 >= hy['c'] - 1e-6))
                        tafel_.append((a, i, Q))
                TAB[schl] = tafel_
            return TAB[schl]

        zahl = None
        if preise is not None:
            try:
                import numpy as zahl
            except Exception:   # noqa: BLE001 -- ohne das Paket dieselbe Rechnung zu Fuss
                zahl = None
        if zahl is not None:   # dieselbe Rechnung wie unten, alle Stufen auf einmal (Gegenprobe im Selbsttest)
            _rueckwaerts(zahl, V, G, tafel, {} if tafeln is None else tafeln.setdefault('felder', {}), d, hy, P, EB, frist, spaet, darf, t_lo)
        for s, _J in reversed(G) if zahl is None else ():
            nach = V[-1]; neu = [[[0.0] * (n + 1), [0.0] * (n + 1)] for _p in range(EB)]
            pv, vg, pr = s['pv'], s.get('verg', verguetung), s['ct'] / 100.0; frei = s.get('frei'); ohne = 0.0 if d['netz'] else OHNE_NETZ_EUR
            wc = d['warm_c'] if not s.get('weg') and d['warm_c'] is not None and in_fenster(d['warm'], s['ab']) else None
            zu_spaet = FRIST_EUR * s['h'] if hy and s['ab'] + dt.timedelta(hours=s['h']) > frist else 0.0; vier = int(round(s['h'] * 4.0))
            nie = [0.0 if d['netz'] or darf(s, p) else NIE_EUR for p in range(EB)]
            fertig_ = spaet * max(0.0, (frist - s['ab']).total_seconds() / 86400.0) / hy['alle_tage'] if hy else 0.0
            knapp, sperre = pv / SONNE_RESERVE, any(nie); heiss_ab = (hy['c'] - 1e-6 - t_lo) * JE_K if hy else 0.0   # die Schleife laeuft je Plan einige hunderttausend Mal: was fuer alle Stufen gleich ist, steht davor
            for a, i, Q in tafel(s):
                K = []
                for u, e, T2, a2, j, x, fest, heiss in Q:
                    k = fest; bezug = 0.0
                    if e:
                        if e > knapp:
                            netz = e - knapp; k += knapp * vg + netz * pr
                            if u and ohne:
                                k += netz * ohne
                            if frei is not None and netz > frei:
                                k += (netz - frei) * ZUVIEL_EUR
                        else:
                            k += e * vg
                        if u:
                            k += s['lieb'] * e
                            if sperre and u == 1 and e > pv:
                                bezug = e - pv
                    if wc is not None and T2 < wc:
                        k += (wc - T2) * s['h'] * WARM_EUR
                    K.append((k, a2, j, x, heiss, bezug))
                for p in range(EB):
                    if 0 < p < P and i < heiss_ab:   # noch nicht heiss: der Fortschritt beginnt ohnehin bei null
                        neu[p][a][i] = neu[0][a][i]; continue
                    b = None; teuer = nie[p]
                    for k, a2, j, x, heiss, bezug in K:
                        if bezug:
                            k += bezug * teuer
                        if not hy or p >= P:
                            v = nach[p][a2]
                        else:
                            q = p + vier if heiss else 0
                            if q >= P:
                                v = nach[P][a2]; k += fertig_
                            else:
                                v = nach[q][a2]; k += zu_spaet
                        k += v[j] * (1.0 - x) + v[j + 1] * x
                        if b is None or k < b:
                            b = k
                    neu[p][a][i] = b
            V.append(neu)
        V.reverse()
    N = len(S); r = {'u': [0] * N, 'kwh': [0.0] * N, 'pv_kwh': [0.0] * N, 't': [0.0] * N, 'eur': 0.0, 'eigen_eur': 0.0, 'erledigt': None, 'tmin': T0, 'verboten': 0.0}
    T, a, p = float(T0), bool(a0), p0; zust = []
    for k, (s, J) in enumerate(G):
        zust.append((T, a))
        if immer is None:
            u = None
            for u_ in U:
                k_, T2, a2, _e, _s, _f = zug(s, T, a, u_, p); p2, kp = weiter(s, p, T, T2) if hy else (0, 0.0)
                w = k_ + kp + wert(V[k + 1], p2, int(a2), T2)
                if u is None or w < u[0] - 1e-9:
                    u = (w, u_)
            u = u[1]
        else:
            u = immer[J[0]] if isinstance(immer, (list, tuple)) else immer
        _k, T2, a2, e, so, fest_ = zug(s, T, a, u, p); p2, kp = weiter(s, p, T, T2) if hy else (0, 0.0)
        if u == 1 and not d['netz'] and not darf(s, p):
            r['verboten'] += max(0.0, e - s['pv'])
        if hy and p2 >= P > p and r['erledigt'] is None:
            r['erledigt'] = s['ab']
        for m, j in enumerate(J):
            r['u'][j], r['kwh'][j], r['pv_kwh'][j], r['t'][j] = u, e / len(J), so / len(J), T + (T2 - T) * m / len(J)
        r['eigen_eur'] += fest_ + kp; r['eur'] += so * s.get('verg', verguetung) + (e - so) * s['ct'] / 100.0; T, a, p = T2, a2, p2; r['tmin'] = min(r['tmin'], T)
    if immer is None:
        _am_stueck(d, G, zust, zapf, r['u'], r['kwh'])
    r['t_ende'] = T; r['eigen_eur'] += wert([[ende_wert]], 0, 0, T)
    return r


def _am_stueck(d, G, zust, zapf, U, kwh):
    """LAUF_GANZ_V1 (29.12.2026, Echtfall zweites Haus: "Geplant 1:15 bis 1:30, danach 1:45 bis 3:15", dazwischen "Nachheizen"): heizt zwischen zwei Laeufen ohne Pause der eigene Regler, und zwar genau so viel, ist
    es ein Lauf. Sonst zerfaellt er in Stuecke, und wo die App selbst warm haelt, haengt mitten im Heizen alles daran, ob der Fuehler gerade unter der Grenze steht. Aendert nur U, weder Strom noch Temperatur."""
    def gleich(k):
        (s, J), (T, a) = G[k], zust[k]
        z = 0.0 if s.get('weg') else zapf[s['ab'].hour] * s['h']; x, y = (schritt(d, T, a, u, s['h'], z, bool(s.get('weg'))) for u in (0, 1))
        return x[0] > 1e-9 and abs(x[0] - y[0]) < 1e-9 and abs(x[1] - y[1]) < 1e-9 and x[2] == y[2] and (d['netz'] or s['pv'] / SONNE_RESERVE >= x[0])   # ohne Netzstrom nur, was der Plan ganz als Sonne zaehlt
    lauf = [k for k, (_s, J) in enumerate(G) if U[J[0]] == 1 and kwh[J[0]] > 1e-9]
    if d.get('lief') and zust[0][1]:   # die App liess schon heizen: auch mitten in der Luecke neu gerechnet bleibt es derselbe Lauf
        lauf.insert(0, -1)
    for k0, k1 in zip(lauf, lauf[1:]):
        if k1 > k0 + 1 and sum(G[k][0]['h'] for k in range(k0 + 1, k1)) <= LUECKE_LAUF_H + 1e-9 and all(U[G[k][1][0]] == 0 and gleich(k) for k in range(k0 + 1, k1)):
            for k in range(k0 + 1, k1):
                for j in G[k][1]:
                    U[j] = 1


def strom_tag(d, zapf):
    """STROM_TAG_V1: was das Geraet am Tag etwa an Strom braucht (kWh): die gezapfte Waerme und was der Speicher verliert, bei einer mittleren Temperatur. Rein."""
    T = (untergrenze(d['eigen_c'], d['eigen_k']) + d['hoch_c']) / 2.0
    return (sum(zapf) + d['ua'] * (T - RAUM_C) * 24.0) / cop_bei(d, T)


def _rueckwaerts(np, V, G, tafel, F, d, hy, P, EB, frist, spaet, darf, t_lo):
    """die Rueckwaertsrechnung von planen() mit preise in Feldern statt Schleifen: haengt je Schritt [Fortschritt][Regler][Stufe] an V. F: Felder je Tafel, zum Behalten."""
    ohne = 0.0 if d['netz'] else OHNE_NETZ_EUR; nach = np.array(V[-1]); q_ = np.arange(EB)[:, None, None, None]
    for s, _J in reversed(G):
        T_ = tafel(s)
        if id(T_) not in F:
            m = len(T_) // 2; f = lambda i, t: np.array([[[Q[u][i] for _a, _i, Q in T_[a * m:(a + 1) * m]] for u in range(len(T_[0][2]))] for a in (0, 1)], dtype=t)   # [Regler][Handlung][Stufe]
            F[id(T_)] = (T_, f(0, float), f(1, float), f(2, float), f(3, int), f(4, int), f(5, float), f(6, float), f(7, bool))
        _t, u, e, T2, a2, j, x, fest, heiss = F[id(T_)]; pr = s['ct'] / 100.0; pv = s['pv']; vier = int(round(s['h'] * 4.0))
        k = fest + e * pr + (u > 0) * (np.maximum(0.0, e - pv / SONNE_RESERVE) * ohne + s['lieb'] * e)
        if not s.get('weg') and d['warm_c'] is not None and in_fenster(d['warm'], s['ab']):
            k = k + np.maximum(0.0, d['warm_c'] - T2) * s['h'] * WARM_EUR
        nie = np.array([0.0 if d['netz'] or darf(s, p) else NIE_EUR for p in range(EB)])[:, None, None, None]
        k = k[None] + (u == 1) * np.maximum(0.0, e - pv) * nie
        if hy:
            q = np.where(heiss, q_ + vier, 0); fertig = q >= P; lauf = q_ < P
            q = np.where(lauf, np.minimum(q, P), q_); spaet_ = FRIST_EUR * s['h'] if s['ab'] + dt.timedelta(hours=s['h']) > frist else 0.0
            k = k + lauf * np.where(fertig, spaet * max(0.0, (frist - s['ab']).total_seconds() / 86400.0) / hy['alle_tage'], spaet_)
        else:
            q = np.zeros((1, 1, 1, 1), dtype=int)
        nach = (k + nach[q, a2, j] * (1.0 - x) + nach[q, a2, j + 1] * x).min(axis=2); V.append(nach)


# ---------------- Merker, Messung ----------------
def merker_lesen(heim):
    try:
        with open(os.path.join(heim, MERKER_REL), encoding='utf-8') as f:
            m = json.load(f)
        m = m if isinstance(m, dict) and m.get('fassung') == FASSUNG and isinstance(m.get('dinge'), dict) else {'fassung': FASSUNG, 'dinge': {}}
    except (OSError, ValueError):
        m = {'fassung': FASSUNG, 'dinge': {}}
    try:   # hat der Mensch alles Lernen angehalten, gilt die Schaetzung; gemessen wird weiter
        with open(os.path.join(heim, 'verteiler', 'lern_ausnahmen.json'), encoding='utf-8') as f:
            w = json.load(f).get('werte')
        if isinstance(w, dict) and isinstance(w.get('alles'), dict) and w['alles'].get('aus'):
            m = dict(m, lernen_aus=True)
    except (OSError, ValueError, AttributeError):
        pass
    return m


def merker_schreiben(heim, m):
    p = os.path.join(heim, MERKER_REL); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.neu', 'w', encoding='utf-8') as f:
        json.dump(m, f, sort_keys=True)
    os.replace(p + '.neu', p)


def bis_gemeldet(R, gemeldet, jetzt):
    """FUEHLER_STEHT_V1: der letzte Wert zaehlt nur bis kurz nach der letzten Meldung des Fuehlers -> R mit dem Ende als None. Ein Fuehler, der bei 61 Grad stehen bleibt, beweist nichts. gemeldet: Zeit | None."""
    if not R:
        return R
    e = max(gemeldet or R[-1][0], R[-1][0]) + dt.timedelta(minutes=MELDE_MIN)
    return R + [(e, None)] if e < jetzt else R


def _gueltig(R):
    """ein Wert gilt bis zum naechsten, hoechstens ALTER_H: danach ist der Fuehler stumm (None)"""
    L = []
    for i, (t, v) in enumerate(R):
        L.append((t, v)); e = t + dt.timedelta(hours=ALTER_H)
        if v is not None and i + 1 < len(R) and R[i + 1][0] > e:
            L.append((e, None))
    return L


def heiss_am_stueck(R, c, halten_min, bis, luecke_min=30.0):
    """R = [(Zeit, Wert in C oder None)] aufsteigend, bis = jetzt -> (Ende des letzten vollstaendigen heissen Stuecks | None, laengste Minuten am Stueck, Minuten des laufenden Stuecks).
    Ein Wert gilt bis zum naechsten. Ein Ausfall zaehlt nicht als heiss: bis luecke_min ueberbrueckt ihn ein heisser Wert danach, ohne mitzuzaehlen, laenger beginnt das Stueck neu. Rein."""
    fertig, lang, an, aus_seit = None, 0.0, 0.0, None; R = _gueltig(R)
    for i, (t, v) in enumerate(R):
        e = R[i + 1][0] if i + 1 < len(R) else bis
        m = max(0.0, (min(e, bis) - t).total_seconds() / 60.0)
        if v is None:
            aus_seit = (aus_seit or 0.0) + m
            if aus_seit > luecke_min:
                an = 0.0
            continue
        if v < c:
            an, aus_seit = 0.0, None; continue
        aus_seit = None
        vor = an; an += m; lang = max(lang, an)
        if an >= halten_min - 1e-6:
            fertig = min(e, bis) if vor >= halten_min else t + dt.timedelta(minutes=halten_min - vor)
            fertig = max(fertig, min(e, bis))   # solange es heiss bleibt, zaehlt das Ende
    return fertig, lang, an


def frist_von(d, hyg, jetzt, zurueck=None):
    """-> bis wann der naechste Lauf erledigt sein muss (None: keine Regel). hyg = Merker {zuletzt, seit}. zurueck: jemand ist verreist und kommt dann wieder: vorher braucht es niemand."""
    if not d['hygiene']:
        return None
    zl = _zeit((hyg or {}).get('zuletzt')); zl = min(zl, jetzt) if zl is not None else None; se = _zeit((hyg or {}).get('seit')) or jetzt
    f = zl + dt.timedelta(days=d['hygiene']['alle_tage']) if zl is not None else se + dt.timedelta(hours=FRIST_NEU_H)
    return max(f, zurueck) if zurueck is not None else f


def _soll_jetzt(d, alt, wort, std):
    """auf welche Temperatur der Regler des Geraets gerade heizt"""
    if d['weg'] == 'sperren':   # ohne Fuehler sperrt sie niemand: dann gilt immer ihr eigener Regler
        return d['hoch_c']
    zuletzt = alt.get('u2') if std > 0.25 + 1e-6 and alt.get('u2') in (0, 1, 2) else wort   # das zweite Viertel des letzten Plans
    return d['hygiene']['c'] + HYG_UEBER_K if zuletzt == 2 and d['hygiene'] else d['hoch_c'] if zuletzt else d['eigen_c']


def messwert(d, Z, jetzt, alt=None):
    """FUEHLER_RUHIG_V1 -> (Grad | None, Zeit der letzten Meldung, Stunden, die seitdem geheizt wurde). alt: Merker des Geraets. d: nach einsetzen()"""
    if not d['fuehler']:
        return None, None, 0.0
    z = Z.get(d['fuehler']) or {}; g = z.get('last_reported') or z.get('last_updated'); g = str(g) if g else None; ts = jetzt.timestamp()
    h = (_zahl((alt or {}).get('still_h')) or 0.0) if g is not None and (alt or {}).get('gemeldet') == g else 0.0
    return temperatur(Z, d['fuehler'], ts, ruhig_ab(d['eigen_c'], d['eigen_k']) if d['weg'] == 'heben' and h < RUHIG_HEIZT_H else None), g, h


def setzt_aus(d, Z, m, jetzt):
    """FUEHLER_RUHIG_V1: der Fuehler liefert gerade keine Zahl, hat es aber vor hoechstens FUEHLER_LUECKE_H noch getan: der Plan rechnet so lange mit der eigenen Rechnung weiter"""
    g = _zeit(m.get('t_gut'))
    return bool(d['fuehler']) and temperatur(Z, d['fuehler']) is None and g is not None and 0.0 <= (jetzt - g).total_seconds() <= FUEHLER_LUECKE_H * 3600.0


def fortschreiben(d, alt, Z, jetzt, zapf, weg=False):
    """Temperatur, Verbrauch und Zustand bis jetzt -> neuer Merker {stand, seit, t_c, t_mess, heizt, tage, hyg, wort}. zapf = [kWh je Stunde], womit die Rechnung ohne Fuehler weiterlaeuft.
    weg: niemand da, daraus lernt niemand seinen Verbrauch."""
    alt = alt if isinstance(alt, dict) else {}
    (ist, gemeldet, still_h), (kw, _wie) = messwert(d, Z, jetzt, alt), strom(d, Z); kurz = setzt_aus(d, Z, alt, jetzt)
    stand = _zeit(alt.get('stand')); std = (jetzt - stand).total_seconds() / 3600.0 if stand is not None else None
    T = _zahl(alt.get('t_c')); heizt = alt.get('heizt') is True; wort = alt.get('u') if alt.get('u') in (0, 1, 2) else 0
    if T is None:
        T = untergrenze(d['eigen_c'], d['eigen_k'])   # nie gesehen: so kalt, wie es mit dem eigenen Regler wird
    tage = {k: dict(v, zapf=list(v['zapf'])) for k, v in (alt.get('tage') or {}).items() if isinstance(v, dict) and isinstance(v.get('zapf'), list) and len(v['zapf']) == 24}
    if wort == 2 and not d['hygiene']:
        wort = 1
    offen = alt.get('offen') if isinstance(alt.get('offen'), dict) and all(_zahl(alt['offen'].get(k)) is not None for k in ('t', 'q', 'h')) else None; neu_offen = None
    if std is not None and std > 0:
        rest, T1, a1, strom_ = min(std, 72.0), T, heizt, 0.0
        while rest > 1e-9:   # in Vierteln weiterrechnen
            h = min(0.25, rest); uhr = (jetzt - dt.timedelta(hours=rest)).hour; z = 0.0 if weg else zapf[uhr] * h
            if kw is not None and std <= LUECKE_H:   # gemessen: der Strom ist bekannt
                e = kw * h; T1 += (e * cop_bei(d, T1) - z - d['ua'] * (T1 - RAUM_C) * h) / d['c_k']; a1 = kw >= AN_ANTEIL * d['kw']
            else:
                e, T1, a1 = schritt(d, T1, a1, wort, h, z, weg)
            strom_ += e; rest -= h
        if kw is not None and std <= LUECKE_H and ist is None and not kurz:   # ihr eigener Regler verraet die Temperatur: er hoert am Soll auf und faengt am unteren Rand an
            oben = _soll_jetzt(d, alt, wort, std)
            unten = untergrenze(oben, d['eigen_k'])
            if a1:   # springt sie gerade an, ist der untere Rand erreicht; laeuft sie noch, ist sie unter dem Soll
                T1 = unten if not heizt and oben == d['eigen_c'] else min(T1, oben - 0.5)
            elif _zahl(alt.get('kw')) is not None:   # sie duerfte und steht: warm genug
                T1 = oben if heizt else max(T1, unten + 0.5)
        if std <= LUECKE_H and not weg and (kw is not None or ist is not None):
            vor = _zahl(alt.get('t_mess')); q = strom_ * cop_bei(d, T)
            if kw is None and vor is not None and wort == 0:   # ohne Zaehler sagt die Temperatur, ob geheizt wird
                a1 = ist > vor + 0.05; q = d['kw'] * std * cop_bei(d, T) if a1 else 0.0
            heute = lambda: tage.setdefault(jetzt.date().isoformat(), {'zapf': [0.0] * 24, 'h': 0.0, 'uhr': True})
            if kw is not None:   # STROM_TAG_V1
                t = heute(); t['el'] = round((_zahl(t.get('el')) or 0.0) + strom_, 4); t['el_h'] = round((_zahl(t.get('el_h')) or 0.0) + std, 4)
            x, h_, da = q - d['ua'] * (T - RAUM_C) * std, std, ist is not None
            if kw is not None and d['fuehler'] and vor is None and offen is not None:   # AUSSETZER_LERNEN_V1: was seit dem letzten Wert zusammenkam
                x, h_, vor = x + offen['q'], h_ + offen['h'], offen['t']
            if kw is not None and not da and vor is not None and h_ <= FUEHLER_LUECKE_H:   # der Fuehler setzt aus: erst sein naechster Wert sagt, was im Speicher blieb und was gezapft ist
                neu_offen = {'t': vor, 'q': round(x, 4), 'h': round(h_, 4)}
            elif not da or vor is not None:
                t = heute()
                x -= (ist - vor) * d['c_k'] if da else 0.0
                t['zapf'][jetzt.hour] = round(t['zapf'][jetzt.hour] + x, 4); t['h'] = round(t['h'] + h_, 4); t['uhr'] = bool(t.get('uhr')) and da
        T, heizt = T1, a1
        still_h += min(std, LUECKE_H) if a1 else 0.0
    if ist is not None:
        T = ist
        if kw is not None:
            heizt = kw >= AN_ANTEIL * d['kw']
    T = max(5.0, min(95.0, T))
    r = {'stand': _iso(jetzt), 'seit': alt.get('seit') or _iso(jetzt), 't_c': round(T, 2), 't_mess': None if ist is None else round(ist, 2), 'heizt': heizt, 'kw': kw, 'tage': {k: tage[k] for k in sorted(tage)[-LERN_TAGE:]}}
    if neu_offen is not None:
        r['offen'] = neu_offen
    r.update(gemeldet=gemeldet, still_h=round(still_h, 3) or None, t_gut=_iso(jetzt) if ist is not None else alt.get('t_gut') if kurz else None)
    if isinstance(alt.get('hyg'), dict):
        r['hyg'] = dict(alt['hyg'])
    return r


def hyg_stunden(d):
    """so viele Stunden darf der Lauf am Tag heizen: das Anderthalbfache dessen, was dieser Speicher von unten an braucht, mindestens HYG_H_TAG"""
    c = d['hygiene']['c'] + HYG_UEBER_K
    return max(HYG_H_TAG, 1.5 * (max(0.0, c - untergrenze(d['eigen_c'], d['eigen_k'])) * d['c_k'] / (d['kw_alle'] * cop_bei(d, 60.0)) + d['hygiene']['halten_min'] / 60.0))


def hygiene_stand(d, hyg, jetzt, R=None, std=None, u=0, an=None, T=None):
    """HYGIENE_V1: was der Merker ueber den Lauf gegen Legionellen weiss -> neu. R = [(Zeit, C)] des Fuehlers seit hyg['gelesen'] (None: kein Fuehler oder nicht lesbar).
    Ohne Fuehler: u = was seit dem letzten Plan galt, std = Stunden seitdem, an = war der Kontakt oder Strom da (None: niemand weiss es), T = gerechnete Temperatur.
    {seit, zuletzt, wie ('gemessen' | 'ohne Temperatur'), minuten, heiss_min, gelesen, tag, tag_h, lang}. Nie erledigt ohne Messung: der Fuehler, sonst wenigstens der Strom oder der Kontakt. Rein."""
    r = dict(hyg or {}); hy = d['hygiene']
    if not hy:
        return r
    r.setdefault('seit', _iso(jetzt)); tag = jetzt.date().isoformat()
    if r.get('tag') != tag:
        r.update(tag=tag, tag_h=0.0, lang=0.0)
    if an is not False and (u == 2 or u == 1 and d['weg'] == 'sperren' and r.get('faellig')):   # nur, was wirklich heizt
        r['tag_h'] = round((r.get('tag_h') or 0.0) + min(std or 0.0, LUECKE_H), 3)
    if d['fuehler']:
        if R is not None:
            f, lang, jetzt_an = heiss_am_stueck(R, hy['c'], hy['halten_min'], jetzt)
            r.update(heiss_min=round(jetzt_an, 1), lang=round(max(r.get('lang') or 0.0, lang), 1))
            if f is not None and (_zeit(r.get('zuletzt')) is None or f > _zeit(r['zuletzt'])):
                r.update(zuletzt=_iso(f), wie='gemessen', minuten=int(lang), tag_h=0.0)
            if jetzt_an <= 0:
                r['gelesen'] = _iso(jetzt)   # hier faengt nichts Heisses an: davor muss niemand mehr lesen
        return r
    if u == 2 and std is not None and std <= LUECKE_H and an is True and T is not None and T >= hy['c']:
        r['heiss_min'] = round((r.get('heiss_min') or 0.0) + 60.0 * std, 1)
        if r['heiss_min'] >= hy['halten_min']:
            r.update(zuletzt=_iso(jetzt), wie='ohne Temperatur', minuten=int(r['heiss_min']), heiss_min=0.0, tag_h=0.0)
    elif u != 2:
        r['heiss_min'] = 0.0
    return r


# ---------------- vom Plan her ----------------
def grenzpreise(preis, bezug, einspeisung, verguetung, verlust=0.1, laden=None, eta=1.0, kwh=0.0):
    """was eine kWh mehr Last je Viertel wirklich kostet (ct): Netzbezug -> der Preis; Einspeisung -> steht im Ueberschuss, hier der Preis; dazwischen deckt der Akku den Bedarf: dann kostet sie, was er spaeter
    ersetzt (den naechsten Bezug), oder die Verguetung, wenn er vorher wieder voll wird und einspeist.
    SONNE_VOR_AKKU_V1 (28.12.2026, Echtfall zweites Haus: Warmwasser um 16 Uhr aus dem Akku statt mittags direkt mit Sonne): laedt die Sonne gerade den Akku (laden, kWh je Viertel), fehlt ihm von einer kWh
    nur, was davon angekommen waere (eta); so viel davon gibt es, wie er gerade laedt (kwh: was alle Geraete zusammen in einem Viertel ziehen, also eher zu wenig). Rein."""
    n = len(preis); r = [0.0] * n; nach = kauf = sorted(preis)[n // 2]; ueber = 0.0   # kauf: der naechste Bezug; ueber: was bis dahin noch eingespeist wird
    for k in range(n - 1, -1, -1):
        b = min(1.0, ueber / kwh) if kwh > 0.0 else 1.0; danach = b * nach + (1.0 - b) * max(nach, kauf)   # eine kWh im Akku nach diesem Viertel: so weit ihn spaeterer Ueberschuss wieder fuellt, nur die Verguetung
        if bezug[k] > 1e-4:
            nach = kauf = preis[k]; ueber = 0.0; r[k] = preis[k]; continue
        if einspeisung[k] > 1e-4:
            nach = verguetung * 100.0 / (1.0 - verlust); ueber += einspeisung[k]; r[k] = preis[k]
        else:
            r[k] = min(nach, preis[k])
        a = min(1.0, laden[k] / kwh) if laden is not None and kwh > 0.0 and laden[k] > 1e-4 else 0.0   # auch, wenn daneben eingespeist wird (Akku laedt schon so schnell er kann)
        r[k] = (1.0 - a) * r[k] + a * min(r[k], max(danach * eta, verguetung * 100.0))   # weniger als die Verguetung ist Sonne nie wert
    return r


def schritte(q, preis, pv, weit, ortszeit):
    """jedes Viertel des Plans, dann die Stunden des Weitblicks (tage: datum, ueberschuss_h, preis_h). Braucht kein Wetter: die Sonne steht schon im Ueberschuss."""
    S, ct = [], {}
    for k, x in enumerate(q):
        l = x.astimezone(ortszeit); c = float(preis[k]); ct.setdefault(l.hour, []).append(c)
        S.append({'ab': l, 'h': 0.25, 'ct': c, 'pv': max(0.0, float(pv[k]))})
    mittel = sum(float(x) for x in preis) / len(preis); x = q[-1].astimezone(dt.timezone.utc) + dt.timedelta(minutes=15)
    while x.astimezone(ortszeit).minute:
        x += dt.timedelta(minutes=15)
    for w in weit or []:
        while x.astimezone(ortszeit).date().isoformat() == w.get('datum'):   # der Tag der Zeitumstellung hat 23 oder 25 Stunden
            l = x.astimezone(ortszeit); u, p = _zahl((w.get('ueberschuss_h') or [None] * 24)[l.hour]), _zahl((w.get('preis_h') or [None] * 24)[l.hour])
            S.append({'ab': l, 'h': 1.0, 'ct': p if p is not None else sum(ct[l.hour]) / len(ct[l.hour]) if ct.get(l.hour) else mittel, 'pv': max(0.0, u or 0.0)})
            x += dt.timedelta(hours=1)
    return S


def mengen_dazu(S, preis, bezug, einspeisung, verguetung, verlust=0.1):
    """AKKU_MENGE_V1 (27.12.2026, Echtfall zweites Haus: ein Lauf mit 1,6 kWh stand mit 9 ct da, eingespeist wuerden in dieser Zeit nur 0,7 kWh): grenzpreise() sagt, was die ERSTE kWh aus dem Akku kostet.
    Hier kommt an jedes Viertel, in dem der Akku den Bedarf deckt und vor dem naechsten Bezug noch einspeist, wie viel es dafuer hoechstens gibt: 'akku' = {kwh, billig (ct), sonst (ct, der Bezug danach),
    strecke}. Nur fuer den Preis in Satz und Karte (ct_lauf), der Plan rechnet weiter mit grenzpreise(): im Kreis war er mit der Menge beim Elektroboiler teurer. Aendert S und gibt es zurueck."""
    nach = sorted(preis)[len(preis) // 2]; uebrig = 0.0; strecke = 0
    for k in range(len(preis) - 1, -1, -1):
        if bezug[k] > 1e-4:
            nach = preis[k]; uebrig = 0.0; strecke += 1
        elif einspeisung[k] > 1e-4:
            uebrig += einspeisung[k]
        elif uebrig > 0.0:
            S[k]['akku'] = {'kwh': uebrig * (1.0 - verlust), 'billig': min(verguetung * 100.0 / (1.0 - verlust), preis[k]), 'sonst': min(nach, preis[k]), 'strecke': strecke}
    return S


def sonne_dazu(S, ohne, laden):
    """SONNE_VOR_AKKU_V1, nur fuer Satz und Karte: 'direkt' = kWh Sonne, die in diesem Viertel sonst in den Akku gingen, 'rest_ct' = was der Strom darueber hinaus kostet (ohne: grenzpreise() ohne laden).
    Aendert S und gibt es zurueck."""
    for s, o, a in zip(S, ohne, laden):
        if a > 1e-4:
            s.update(direkt=a, rest_ct=o)
    return S


def ct_viertel(S, r, weg=None):
    """AKKU_MENGE_V1: was der Netz- und Akkustrom je Viertel dieses Plans kostet (ct). weg {strecke: kWh}: was hier und bei den Geraeten davor schon aus dem Akku kam, zaehlt weiter: das Billige gibt es nur einmal."""
    weg = {} if weg is None else weg; erst = {}; c = []
    for s, e, x in zip(S, r['kwh'], r['pv_kwh']):
        a = s.get('akku'); n = e - x
        if a is None:
            c.append(s['ct']); continue
        i = a['strecke']; erst.setdefault(i, a['kwh'])   # der Akku fuellt sich mit dem ersten Ueberschuss wieder auf: spaetere Viertel haben hoechstens, was danach noch kommt
        if n <= 1e-9:
            c.append(a['billig']); continue
        b = max(0.0, min(n, a['kwh'], erst[i] - weg.get(i, 0.0))); weg[i] = weg.get(i, 0.0) + n
        c.append((b * a['billig'] + (n - b) * a['sonst']) / n)
    return c


def _uhr(t):
    return t.strftime('%H:%M')


def _wann(t, jetzt):
    n = (t.date() - jetzt.date()).days
    return ('' if n == 0 else 'morgen ' if n == 1 else ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')[t.weekday()] + ' ' if n < 7 else t.strftime('%d.%m. ')) + _uhr(t)


def laeufe(r, S, n):
    """[(erstes, letztes + 1)] der Laeufe, die die App ausloest und in denen Strom fliesst"""
    L, k = [], 0
    while k < n:
        if not r['u'][k]:
            k += 1; continue
        j = k
        while j < n and r['u'][j]:
            j += 1
        if sum(r['kwh'][k:j]) > 0.02:
            L.append((k, j))
        k = j
    return L


def sonne_viertel(S, r):
    """SONNE_VOR_AKKU_V1: kWh je Viertel, die direkt von der Sonne kommen: der Ueberschuss und das, was sonst in den Akku ginge"""
    return [min(e, x + s.get('direkt', 0.0)) for s, e, x in zip(S, r['kwh'], r['pv_kwh'])]


def _sonne(r, k, j):
    return (r.get('sonne') or r['pv_kwh'])[k:j]


def _ct(S, r, k, j):
    """was eine kWh aus Netz und Akku in diesem Lauf kostet (ct); r['ct'] rechnet mit, wie viel es davon billig gibt"""
    c = r.get('ct') or [s['ct'] for s in S]; n = [x - y for x, y in zip(r['kwh'][k:j], _sonne(r, k, j))]
    c = [y if 'akku' in s else s.get('rest_ct', y) for s, y in zip(S[k:j], c[k:j])]
    return sum(x * y for x, y in zip(n, c)) / sum(n)


def laeufe_liste(r, S, n):
    """WW_KARTE_V1: dieselben Laeufe fuer die Karte der Seite: [{ab, bis, kwh, sonne 0..1, ct (Netzstrom dieses Laufs) | None, legionellen}]"""
    L = []
    for k, j in laeufe(r, S, n):
        e, so = sum(r['kwh'][k:j]), sum(_sonne(r, k, j)); netz = e - so; ct = _ct(S, r, k, j) if netz > 1e-3 else None
        L.append({'ab': _iso(S[k]['ab']), 'bis': _iso(S[j - 1]['ab'] + dt.timedelta(minutes=15)), 'kwh': round(e, 2), 'sonne': round(so / e, 2), 'ct': None if ct is None else round(ct, 1), 'legionellen': 2 in r['u'][k:j]})
    return L


def nachheizen(r, S, n, gezeigt=True):
    """NACHHEIZEN_V1 (28.12.2026, Echtfall zweites Haus: die geplante Temperatur stieg, ohne dass ein Lauf dastand): wann ausserhalb der gezeigten Laeufe geheizt wird, weil das Wasser zu weit
    abgekuehlt ist -> [{ab, bis, kwh}]. gezeigt=False: das Geraet regelt sich selbst, dann ist es jedes Heizen."""
    weg = {i for k, j in laeufe(r, S, n) for i in range(k, j)} if gezeigt else set(); L, k = [], 0
    while k < n:
        j = k
        while j < n and j not in weg and r['kwh'][j] > 1e-6:
            j += 1
        if sum(r['kwh'][k:j]) > 0.02:
            L.append({'ab': _iso(S[k]['ab']), 'bis': _iso(S[j - 1]['ab'] + dt.timedelta(minutes=15)), 'kwh': round(sum(r['kwh'][k:j]), 2)})
        k = max(j, k + 1)
    return L


def _satz(d, S, r, n):
    """kurz fuer die Karte: was jetzt gilt und wann es weitergeht"""
    L = laeufe(r, S, n)
    if not L:
        return 'l\u00e4dt in den n\u00e4chsten zwei Tagen nicht auf Vorrat'
    k, j = L[0]; e = sum(r['kwh'][k:j]); so = sum(_sonne(r, k, j)); netz = e - so
    ct = _ct(S, r, k, j) if netz > 1e-6 else 0.0
    bis = S[j - 1]['ab'] + dt.timedelta(minutes=15)
    woher = 'mit Sonne' if so >= 0.9 * e else '%d %% Sonne, sonst %.0f ct' % (round(100 * so / e), ct) if so >= 0.1 * e else 'Strom %.0f ct' % ct
    was = 'macht das Wasser einmal hei\u00df gegen Legionellen, ' if 2 in r['u'][k:j] and r['erledigt'] is not None and S[k]['ab'] <= r['erledigt'] <= bis else 'l\u00e4dt '
    return '%s%s bis %s (%s)' % (was, 'jetzt' if k == 0 else _wann(S[k]['ab'], S[0]['ab']), _uhr(bis), woher)


def reicht_bis(d, S, r, zapf):
    """bis wann das warme Wasser ohne weiteren Strom reicht -> Zeit oder None (laenger als der Horizont)"""
    T = r['t'][0]
    for s in S:
        T -= (zapf[s['ab'].hour] * s['h'] + d['ua'] * (T - RAUM_C) * s['h']) / d['c_k']
        if T < NUTZ_C:
            return s['ab']
    return None


def rechnen(L, Z, m, jetzt, S, verguetung, n_plan, scharf=None, weg=None, geschichte=None, zeigen=False, ohne=None, wahl=None, lagen=None):
    """alle Geraete nach Rang; jedes sieht nur die Sonne und den Platz am Hausanschluss, die das vorige uebrig laesst.
    -> ({id: Auskunft}, {id: neuer Merker}). Auskunft: wort, naechstes, grund, last (kWh je Viertel oder None), voraus, t_c, hygiene ...
    zeigen: die App zeigt gerade nur an (NUR_ZEIGEN_V1), dann stehen Ladezeiten und Temperaturverlauf auch fuer ein Geraet da, das noch nicht eingeschaltet ist (WUERDE_LADEN_V1).
    scharf(stellweg) -> bool; weg = {'von', 'wieder', 'bis'} der Abwesenheit oder None; geschichte(entity, ab) -> [(Zeit, C | None)] oder None.
    FAHRPLAN_V1: lagen (Liste) bekommt je Geraet, das die App stellt (oder beim reinen Zeigen stellen wuerde), was fahrplan() braucht; wahl = {id: [u je Schritt]} aus der gemeinsamen Rechnung gilt statt des eigenen Plans.
    Woerter: vorladen (mehr heizen bzw. freigeben, unabhaengig vom gemessenen Ueberschuss) \u00b7 frei (das Geraet regelt sich selbst) \u00b7 aus (gesperrt bis zur Untergrenze)."""
    A, M = {}, {}; S = [dict(s) for s in S]; da = S[0]['ab']; akku_weg = {}
    for d in L:
        i_ = str(d['id']); alt = (m.get('dinge') or {}).get(i_); alt = alt if isinstance(alt, dict) else {}
        try:
            d = einsetzen(d, Z); zapf, quelle = verbrauch(d, alt, bool(m.get('lernen_aus')))
            fort = weg is not None and weg['von'] <= jetzt < weg['bis']; stellt = (scharf is None or bool(scharf(d['stellweg']))) and darf_sperren(d)
            neu = fortschreiben(d, alt, Z, jetzt, zapf, fort); st = _zeit(alt.get('stand')); std = (jetzt - st).total_seconds() / 3600.0 if st is not None else None
            if d['hygiene']:
                h_ = alt.get('hyg') or {}; R = None
                if d['fuehler'] and geschichte is not None:
                    ab = _zeit(h_.get('gelesen')) or jetzt - dt.timedelta(days=d['hygiene']['alle_tage'] + 1)
                    R = geschichte(d['fuehler'], max(ab, jetzt - dt.timedelta(days=d['hygiene']['alle_tage'] + 1)))
                kw, _w = strom(d, Z); auf = [(Z.get(e) or {}).get('state') for e in d['kontakte']]
                an = kw is not None and kw >= AN_ANTEIL * d['kw'] or (kw is None and bool(auf) and all(x == 'on' for x in auf)) if d['messung'] or d['kontakte'] else None
                neu['hyg'] = hygiene_stand(d, h_, jetzt, R, std, alt.get('u') or 0, an, neu['t_c'])
            stumm = d['weg'] == 'heben' and bool(d['fuehler']) and neu['t_mess'] is None and not setzt_aus(d, Z, neu, jetzt)   # FUEHLER_STEHT_V1: ohne seinen Fuehler heizt die App nicht hoeher, der Treiber auch nicht
            hyg = neu.get('hyg') or {}; frist = frist_von(d, hyg, jetzt, (weg or {}).get('bis') if fort else None)
            zu_lang = bool(frist) and (hyg.get('tag_h') or 0.0) >= hyg_stunden(d)
            Sd = [dict(s, weg=True) if weg is not None and weg['von'] <= s['ab'] < weg['wieder'] else dict(s) for s in S]   # eigene Zeilen: unten geht der Strom dieses Geraets von S ab, fahrplan() rechnet spaeter mit dem, was es selbst vorfand
            fr = frist if frist is not None and stellt and not stumm and not zu_lang and frist < S[-1]['ab'] else None
            d = dict(d, lief=bool(stellt and alt.get('u') == 1))   # LAUF_GANZ_V1
            u_ = (wahl or {}).get(i_); r = planen(d, Sd, neu['t_c'], neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0, immer=0 if stumm else u_)
            if lagen is not None and not stumm and darf_sperren(d) and (stellt or zeigen):
                rv = r if not any('frei' in s for s in Sd) else dict(r, eigen_eur=planen(d, [{k_: v_ for k_, v_ in s.items() if k_ != 'frei'} for s in Sd], neu['t_c'], neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0, immer=r['u'])['eigen_eur'])   # der Platz am Hausanschluss steckt in der gemeinsamen Rechnung in den Grenzen des Hauses, bei allen Plaenen gleich
                lagen.append({'id': i_, 'name': d['name'], 'kw': max(d['kw'], d['kw_alle']), 'plan': rv, 'arg': (d, Sd, neu['t_c'], neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0)})
            rl = r if stellt else planen(d, Sd, neu['t_c'], neu['heizt'], zapf, verguetung, immer=0 if d['weg'] == 'heben' else 1)
        except (KeyError, ValueError, TypeError, IndexError) as e_:   # ein kaputtes Geraet nimmt den anderen nichts
            A[d['id']] = {'stellweg': d['stellweg'], 'fehler': '%s: %s' % (type(e_).__name__, e_)}
            if alt:
                M[i_] = alt
            continue
        r = dict(r, ct=ct_viertel(S, r, dict(akku_weg)), sonne=sonne_viertel(S, r)); rl = dict(rl, ct=ct_viertel(S, rl, akku_weg), sonne=sonne_viertel(S, rl))   # AKKU_MENGE_V1, vor dem Abzug der Sonne
        for s, e, x in zip(S, rl['pv_kwh'], rl['kwh']):
            s['pv'] = max(0.0, s['pv'] - e)
            if 'direkt' in s:
                s['direkt'] = max(0.0, s['direkt'] - (x - e))
            if 'frei' in s:
                s['frei'] = max(0.0, s['frei'] - (x - e))
        aus = 'frei' if d['weg'] == 'heben' or not darf_sperren(d) else 'aus'; w = lambda k: 'vorladen' if r['u'][k] else aus
        neu['u'], neu['u2'] = r['u'][:2] if stellt else ((0, 0) if d['weg'] == 'heben' else (1, 1)); neu['hyg'] = dict(hyg, faellig=fr is not None) if d['hygiene'] else None
        M[i_] = {k: v for k, v in neu.items() if v is not None}
        wuerde = zeigen and not stellt and darf_sperren(d); rz = r if stellt or wuerde else rl   # WUERDE_LADEN_V1 (26.12.2026, Echtfall zweites Haus): sonst sah niemand vor dem Einschalten, was die App vorhat
        zt = (ohne.get(str(d['id'])) or ('0' * 24,) * 2) if isinstance(ohne, dict) else ('01'[(jetzt - _zeit(neu['seit'])).total_seconds() >= PROFIL_TAGE * 86400] * 24,) * 2   # ABZUG_AB_V1: die Zeitreihe weiss je Tagesstunde, ob das Lastprofil (Werktag, Wochenende) den Strom noch enthaelt
        zaehlt = bool(d['messung']) and '1' in zt[0] + zt[1]
        gem = strom_gemessen(neu); rb = reicht_bis(d, S, r, zapf); voraus = [False] * n_plan
        for k, j in laeufe(r, S, n_plan):
            voraus[k:j] = [True] * (j - k)
        nur = 'der Temperaturf\u00fchler meldet sich nicht: sie h\u00e4lt ihr Warmwasser selbst' if stumm else '' if darf_sperren(d) else 'bleibt an: ohne Temperatur sperrt die App nicht'
        a_ = {'stellweg': d['stellweg'], 'name': d['name'], 'weg': d['weg'], 'wort': w(0), 'naechstes': w(1), 'grund': nur or _satz(d, S, r, n_plan), 'naechster_grund': nur or _satz(d, S[1:], {k: v[1:] if isinstance(v, list) else v for k, v in r.items()}, n_plan - 1),
              'ziel_c': [d['hygiene']['c'] + HYG_UEBER_K if x == 2 else None for x in r['u'][:2]], 't_c': neu['t_c'], 't_quelle': 'gemessen' if neu['t_mess'] is not None else 'gerechnet', 'reicht_bis': None if rb is None else _iso(rb), 'kw': d['kw'],
              'kwh_48h': round(sum(rl['kwh'][:n_plan]), 1), 'sonne_kwh_48h': round(sum(rl['sonne'][:n_plan]), 1), 'verbrauch_kwh_tag': round(sum(zapf), 1), 'strom_kwh_tag': round(gem[0] if gem else strom_tag(d, zapf), 1), 'strom_tage': gem[1] if gem else 0, 'verbrauch_aus': '' if m.get('lernen_aus') else ' und '.join((['dem Strom'] if d['messung'] else []) + (['der Temperatur'] if d['fuehler'] else [])), 'verbrauch_quelle': quelle, 'stellt': stellt, 'gezaehlt': zaehlt,
              'last': [x if zt[s['ab'].weekday() >= 5][s['ab'].hour] == '1' else 0.0 for s, x in zip(S, rl['kwh'][:n_plan])] if zaehlt else None, 'voraus': voraus if stellt or wuerde else [], 'verlauf': [round(x, 1) for x in rz['t'][:n_plan]],
              'ab': _iso(S[0]['ab']), 'laeufe': laeufe_liste(rz, S, n_plan) if stellt or wuerde else [], 'nachheizen': nachheizen(rz, S, n_plan, stellt or wuerde), 'profil': [round(x, 2) for x in zapf], 'hoch_c': d['hoch_c'], 'unter_c': untergrenze(d['eigen_c'], d['eigen_k']), 'warm': d['warm'], 'warm_c': d['warm_c']}
        if d['hygiene']:
            a_['hygiene'] = {'frist': _iso(frist), 'geplant': None if r['erledigt'] is None else _iso(r['erledigt']), 'zuletzt': hyg.get('zuletzt'), 'wie': hyg.get('wie'), 'minuten': hyg.get('minuten'), 'c': d['hygiene']['c'], 'alle_tage': d['hygiene']['alle_tage'],
                             'nicht_erreicht': zu_lang, 'ueberfaellig': jetzt > frist}
        A[d['id']] = a_
    return A, M


def fahrplan(lage, preise):
    """FAHRPLAN_V1: der guenstigste Plan dieses Geraets zu Preisen aus der gemeinsamen Rechnung ([ct je kWh] je Schritt), mit allem, was sonst auch gilt: eigener Regler, Untergrenze, Legionellen, Urlaub.
    -> wie planen(), oder None: Dabei wuerde das Wasser kaelter als mit dem Plan von vorher und als ohne App (NIE_KAELTER_K)."""
    if 'tief' not in lage:
        lage['tief'] = min(lage['plan']['tmin'], planen(*lage['arg'], immer=0 if lage['arg'][0]['weg'] == 'heben' else 1)['tmin']) - NIE_KAELTER_K
    nutz = max(NUTZ_C, lage['tief'] + NIE_KAELTER_K / 2)   # beim Suchen kostet es schon kurz davor, sonst waere der billigste Plan oft einer, der knapp zu kalt ist
    p = planen(*lage['arg'], preise=preise, tafeln=lage.setdefault('tafeln', {}), nutz=nutz)
    if p['tmin'] < lage['tief']:
        return None
    return p if nutz <= NUTZ_C or p['tmin'] >= nutz else planen(*lage['arg'], preise=preise, immer=p['u'])


def eingaenge(L, Z, m, zusatz):
    """MIT_APP_V1: was rechnen() jetzt weiss, damit basis/mitapp.py dieselbe Rechnung spaeter mit einem anderen Speicher wiederholen kann -> {'Z' {Entity: Zustand}, 'm' {Geraet: Merker,
    statt der gelernten Tage nur der Verbrauch je Stunde}, 'zusatz' (die Last der anderen Geraete)}. Aendert nichts. Wirft nie."""
    je = {}
    for d in L:
        a = (m.get('dinge') or {}).get(str(d['id'])); a = a if isinstance(a, dict) else {}
        try:
            je[str(d['id'])] = dict({k: v for k, v in a.items() if k != 'tage'}, zapf_fest=verbrauch(d, a, bool(m.get('lernen_aus')))[0])
        except (KeyError, ValueError, TypeError, IndexError):   # rechnen() meldet das Geraet als Fehler
            continue
    zu = lambda z: {k: z.get(k) for k in ('state', 'last_reported', 'last_updated') if z.get(k) is not None}
    return {'Z': {e: dict(zu(z), attributes={'unit_of_measurement': (z.get('attributes') or {}).get('unit_of_measurement')}) for e, z in Z.items() if isinstance(z, dict)}, 'm': je,
            'zusatz': dict(zusatz or {})}


def abzug(anlage, Z, schon=()):
    """fuer die Grundlast: [(Name, W, wie)] je Geraet mit eigener Messung; schon = Entities, die dort bereits abgezogen werden"""
    r = []; schon = set(schon)
    for d in geraete(anlage):
        if not d['messung'] or any(e in schon for e in d['messung']):
            continue
        schon.update(d['messung'])   # zwei Geraete an einem Zaehler: nur einmal
        kw, wie = strom(d, Z)
        r.append((d['name'], None if kw is None else kw * 1000.0, wie or 'unlesbar'))
    return r


# ---------------- Selbsttest ----------------
def selbsttest():
    import random
    R = []; ok = lambda n, b, i='': R.append((n, bool(b), i)); tz = dt.timezone(dt.timedelta(hours=1)); q0 = dt.datetime(2026, 3, 2, 18, 0, tzinfo=tz)

    def welt(weg='heben', **w):
        k = w.pop('kontakte', ['switch.probe']); m = w.pop('messung', None)
        g = {'name': 'Probe', 'schalten': {'art': 'schalter', 'normal': 'an' if weg == 'sperren' else 'aus', 'kontakte': [{'entity': e} for e in k]}, 'leistung': {'w': 2000 if weg == 'sperren' else 500, 'messung': m},
             'ziel': {}, 'wasser': dict(dict(liter=300, cop=1.0 if weg == 'sperren' else 3.0, eigen_c=50, eigen_k=5, hoch_c=62 if weg == 'sperren' else 55, netz=True, personen=4, fuehler='sensor.probe'), **w)}
        return lesen('probe', g)
    sonne = lambda t: max(0.0, 3.0 * math.sin((t.hour - 8) / 8.0 * math.pi)) if 8 <= t.hour < 16 else 0.0
    preis = lambda t: 18.0 if t.hour < 5 else 40.0 if 17 <= t.hour < 21 else 30.0

    def rows(ab=q0, tage=5, s=1.0, p=preis, n=96):
        q = [ab + dt.timedelta(minutes=15 * i) for i in range(n)]
        w = [{'datum': (ab + dt.timedelta(days=i)).date().isoformat(), 'ueberschuss_h': [s * sonne(ab.replace(hour=h)) for h in range(24)], 'preis_h': [p(ab.replace(hour=h)) for h in range(24)]} for i in range(tage)]
        return schritte(q, [p(x) for x in q], [s * sonne(x) * 0.25 for x in q], w, tz)
    ein = lambda d: einsetzen(d, {}); H = ein(welt()); B = ein(welt('sperren')); z = schaetzung(H); hy = {'c': 60, 'halten_min': 60, 'alle_tage': 7}
    netz = lambda r: sum(r['kwh']) - sum(r['pv_kwh'])

    # der Speicher
    ok('zu kalt: der eigene Regler heizt, auch gesperrt', all(schritt(d, untergrenze(d['eigen_c'], d['eigen_k']), False, 0, 0.25, 0.0)[0] > 0 for d in (H, B)))
    ok('darueber bleibt es aus', all(schritt(d, 46.0, False, 0, 0.25, 0.0)[0] == 0 for d in (H, B)))
    e, T2, _a = schritt(B, 50.0, True, 1, 0.25, 0.0); ok('Energie geht auf', abs((T2 - 50.0) * B['c_k'] - (e - B['ua'] * 32.0 * 0.25)) < 1e-9 and abs(e - 0.5) < 1e-9, (e, T2))
    ok('nie ueber die Wunschtemperatur', schritt(H, 54.9, True, 1, 1.0, 0.0)[1] <= 55.0 + 1e-6)
    ok('Arbeitszahl faellt mit der Temperatur, der Heizstab bleibt eins', cop_bei(H, 40) > cop_bei(H, 50) == 3.0 > cop_bei(H, 60) and cop_bei(B, 40) == 1.0)
    # SONNE_VOR_AKKU_V1: morgens Netz, mittags laedt die Sonne den Akku, abends deckt er das Haus, danach wieder Netz
    qs = [q0.replace(hour=0) + dt.timedelta(minutes=15 * i) for i in range(96)]; ps = [22.0] * 96; bs = [0.0 if 8 <= x.hour < 22 else 0.1 for x in qs]; ls = [0.3 if 9 <= x.hour < 14 else 0.05 if x.hour == 14 else 0.0 for x in qs]; e0 = [0.0] * 96
    gs = lambda **k: grenzpreise(ps, bs, e0, 0.08, **k); ga, gn = gs(), gs(laden=ls, eta=0.86, kwh=0.15); u_ = lambda h, g: g[h * 4]
    ok('Sonne, die sonst in den Akku ginge, kostet nur, was davon ankaeme', abs(u_(11, gn) - 22.0 * 0.86) < 1e-9 and u_(11, ga) == 22.0, (u_(11, gn), u_(11, ga)))
    ok('... nur so viel, wie er gerade laedt', abs(u_(14, gn) - (22.0 * 2 / 3 + 22.0 * 0.86 / 3)) < 1e-9, u_(14, gn))
    ok('... aus dem Akku und aus dem Netz bleibt der Preis, und ohne Ladung alles wie zuvor', all(u_(h, gn) == u_(h, ga) == 22.0 for h in (3, 8, 16, 20, 23)) and gs(laden=e0, eta=0.86, kwh=0.15) == ga)
    en = [0.02 if 9 <= x.hour < 14 else 0.0 for x in qs]; ge = grenzpreise(ps, bs, en, 0.08, laden=ls, eta=0.86, kwh=0.15)
    ok('... auch wenn daneben ein wenig eingespeist wird', abs(ge[13 * 4 + 3] - 22.0 * 0.86) < 1e-9 and ge[13 * 4 + 1] > 15.0 and all(8.0 <= x < 22.0 * 0.86 + 1e-9 for x in ge[36:56]), (ge[36], ge[53], ge[55]))
    ok('... und ist es viel, zaehlt nur die Verguetung', abs(grenzpreise(ps, bs, [x * 20 for x in en], 0.08, laden=ls, eta=0.86, kwh=0.15)[44] - 8.0) < 1e-9)
    ok('... nie unter der Verguetung und nie teurer als zuvor', grenzpreise([9.0] * 96, bs, e0, 0.08, laden=ls, eta=0.5, kwh=0.15)[44] == 8.0 and grenzpreise([5.0] * 96, bs, e0, 0.08, laden=ls, eta=0.86, kwh=0.15)[44] == 5.0)
    Hs = ein(welt(cop=3.0)); ws = lambda g: planen(Hs, sonne_dazu(schritte(qs, g, e0, None, tz), ga, ls), 54.0, False, z, 0.08); stunden = lambda r: [qs[k].hour for k in range(96) if r['u'][k] and r['kwh'][k] > 0]
    rs = ws(gn); ok('... das Warmwasser laeuft mittags mit Sonne statt danach aus dem Akku', stunden(rs) and all(9 <= h < 15 for h in stunden(rs) if 8 <= h < 22), stunden(rs))
    Ss = sonne_dazu(schritte(qs, gn, e0, None, tz), ga, ls); rk = {'u': [0] * 96, 'kwh': e0[:], 'pv_kwh': e0[:], 'erledigt': None}; [(rk['u'].__setitem__(k, 1), rk['kwh'].__setitem__(k, 0.15)) for k in range(54, 58)]   # 13:30 bis 14:30
    rk = dict(rk, ct=ct_viertel(Ss, rk), sonne=sonne_viertel(Ss, rk)); X = laeufe_liste(rk, Ss, 96); ok('Karte: die Sonne, die sonst in den Akku ginge, zaehlt als Sonne, der Rest kostet den vollen Preis', len(X) == 1 and abs(X[0]['sonne'] - 0.4 / 0.6) < 0.01 and X[0]['ct'] == 22.0, X)
    # der Plan
    welle = [{'ab': q0 + dt.timedelta(minutes=15 * i), 'h': 0.25, 'ct': 25.0 + 3.0 * math.sin((q0 + dt.timedelta(minutes=15 * i)).hour / 6.0 * math.pi), 'pv': 0.0} for i in range(192)]

    def summe(r):   # was der Plan minimiert: Strom, Starts und was am Ende noch im Speicher ist
        return r['eur'] - r['t_ende'] * H['c_k'] / 3 * 0.225 + START_WP_EUR * sum(1 for k, e in enumerate(r['kwh']) if e > 1e-9 and not (k and r['kwh'][k - 1] > 1e-9))
    e = sum(summe(planen(H, welle, T + 0.5, False, z, 0.08)) for T in range(46, 56, 3)); ok('RASTER_FEIN_V1: der Plan findet den guenstigen Lauf, auch zwischen zwei ganzen Grad', e < -0.19, e)
    # LAUF_GANZ_V1
    zick = [dict(s, ct=20.0 + (k % 3) * 0.6 + abs(k - 60) * 0.05) for k, s in enumerate(rows(s=0.0))]; teile = lambda r: [(j, i) for (_k, j), (i, _j) in zip(laeufe(r, zick, 96), laeufe(r, zick, 96)[1:]) if all(x > 1e-9 for x in r['kwh'][j:i])]
    ganz = [planen(H, zick, T + x / 4.0, False, z, 0.08) for T in range(46, 55) for x in (0, 2)]
    ok('LAUF_GANZ_V1: heizt es ohne Pause weiter, ist es ein Lauf', not any(teile(r) for r in ganz), [teile(r) for r in ganz if teile(r)][:3])
    G4 = [(dict(ab=q0 + dt.timedelta(minutes=15 * i), h=0.25, pv=0.0), [i]) for i in range(5)]; stueck = lambda d, T, a, U, e=(0.1,) * 5: (_am_stueck(d, G4, [(T, a)] * 5, [0.0] * 24, U, list(e)), U)[1]
    ok('... auch mehrere Viertel, aber nur zwischen zwei Laeufen', stueck(H, 45.0, True, [0, 1, 0, 0, 1]) == [0, 1, 1, 1, 1] and stueck(H, 45.0, True, [0, 1, 0, 0, 0]) == [0, 1, 0, 0, 0])
    ok('... auch mitten in der Luecke neu gerechnet, aber nur, wenn die App schon heizen liess und es noch heizt', stueck(dict(H, lief=True), 45.0, True, [0, 0, 1, 0, 0]) == [1, 1, 1, 0, 0] and stueck(H, 45.0, True, [0, 0, 1, 0, 0]) == [0, 0, 1, 0, 0] == stueck(dict(H, lief=True), 45.0, False, [0, 0, 1, 0, 0]))
    G7 = [(dict(ab=q0 + dt.timedelta(minutes=15 * i), h=0.25, pv=0.0), [i]) for i in range(7)]; lang = lambda U: (_am_stueck(H, G7, [(45.0, True)] * 7, [0.0] * 24, U, [0.1] * 7), U)[1]
    ok('... eine Stunde Luecke ja, laenger nicht', lang([1, 0, 0, 0, 0, 1, 0]) == [1] * 6 + [0] and lang([1, 0, 0, 0, 0, 0, 1]) == [1, 0, 0, 0, 0, 0, 1])
    lief_ = []; echt_ = planen; globals()['planen'] = lambda d, *a, **k: (lief_.append(d.get('lief')), echt_(d, *a, **k))[1]
    try:
        for x in (1, 0):
            rechnen([dict(welt(), id='p')], {'sensor.probe': {'state': '46'}}, {'fassung': FASSUNG, 'dinge': {'p': {'u': x, 'stand': _iso(q0 - dt.timedelta(minutes=5)), 't_c': 46.0, 'heizt': True}}}, q0, rows(), 0.08, 96)
    finally:
        globals()['planen'] = echt_
    ok('... rechnen() sagt dem Plan, ob die App schon heizen liess', lief_ == [True, False], lief_)
    ok('... nicht, wo der Regler ruht, anders heizt, ohne Netzstrom oder neben dem Lauf gegen Legionellen', stueck(H, 52.0, False, [0, 1, 0, 1, 0]) == [0, 1, 0, 1, 0] and stueck(H, 49.9, True, [0, 1, 0, 1, 0]) == [0, 1, 0, 1, 0]
       and stueck(dict(H, netz=False), 45.0, True, [0, 1, 0, 1, 0]) == [0, 1, 0, 1, 0] and stueck(H, 45.0, True, [0, 1, 2, 1, 0]) == [0, 1, 2, 1, 0])
    G4 = [(dict(x, pv=v), j) for v in (0.15,) for x, j in G4]; ok('... ohne Netzstrom nur, was ganz als Sonne zaehlt', stueck(dict(H, netz=False), 45.0, True, [0, 1, 0, 1, 0]) == [0, 1, 0, 1, 0])
    G4 = [(dict(x, pv=0.3), j) for x, j in G4]; ok('... dann aber schon', stueck(dict(H, netz=False), 45.0, True, [0, 1, 0, 1, 0]) == [0, 1, 1, 1, 0])
    ok('STROM_TAG_V1: Boiler Waerme und Verlust, Waermepumpe rund ein Drittel davon', sum(z) < strom_tag(B, z) < sum(z) + 3 and strom_tag(H, z) < 0.5 * strom_tag(B, z), (strom_tag(B, z), strom_tag(H, z), sum(z)))
    S = rows(); a = planen(H, S, 49.0, False, z, 0.08); b = planen(H, S, 49.0, False, z, 0.08, immer=0)
    ok('mit Sonne: weniger Netz als der eigene Regler', netz(a) < 0.8 * netz(b), (netz(a), netz(b), sum(a['kwh'])))
    ok('nicht teurer als der eigene Regler, bei gleichem Inhalt', a['eur'] - a['t_ende'] * H['c_k'] / 3 * .25 <= b['eur'] - b['t_ende'] * H['c_k'] / 3 * .25 + 0.02, (a['eur'], b['eur']))
    ok('und nicht kaelter', a['tmin'] >= b['tmin'] - 0.1, (a['tmin'], b['tmin']))
    knapp = [dict(s, pv={9: 0.3, 10: 0.3, 11: 0.3}.get(s['ab'].hour, 0.13 if 12 <= s['ab'].hour < 17 else 0.0), ct=30.0) for s in rows(q0.replace(hour=9), 3)]; r = planen(H, knapp, 47.0, False, z, 0.08); k_ = [s['ab'].hour for u, e, s in zip(r['u'], r['kwh'], knapp) if u and e > 0][:4]
    X = laeufe_liste(a, S, 96); ok('Karte: jeder Lauf mit Beginn, Ende, Strom und Sonnenanteil', X and len(X) == len(laeufe(a, S, 96)) and abs(sum(x['kwh'] for x in X) - sum(e for u, e in zip(a['u'][:96], a['kwh'][:96]) if u)) < 0.1 and all(x['ab'] < x['bis'] and 0 <= x['sonne'] <= 1 for x in X)
       and any(x['sonne'] > 0.9 and x['ct'] is None for x in X) and not any(x['legionellen'] for x in X), X)
    kalt = planen(dict(H, netz=False), [dict(s, pv=0.0) for s in S], 60.0, False, z, 0.08); N_ = nachheizen(kalt, S, 96); alle = sum(kalt['kwh'][:96])
    ok('NACHHEIZEN_V1: steigt die geplante Temperatur ohne Lauf, steht das Heizen trotzdem da', alle > 0.1 and abs(sum(x['kwh'] for x in N_) + sum(x['kwh'] for x in laeufe_liste(kalt, S, 96)) - alle) < 0.1 and N_, (alle, N_))
    ok('... und kein Heizen steht doppelt da', all(b['ab'] >= x['bis'] or b['bis'] <= x['ab'] for b in nachheizen(a, S, 96) for x in X) and sum(x['kwh'] for x in nachheizen(a, S, 96, False)) + 0.1 > sum(a['kwh'][:96]))
    ok('lieber die Stunden, in denen die Sonne reichlich da ist', k_ and max(k_) < 12, k_)
    ok('heizte der eigene Regler in der Sonne ohnehin, loest es die App aus', planen(H, rows(q0.replace(hour=12), 3), 44.9, False, z, 0.08)['u'][0] == 1)
    N = rows(s=0.0); a = planen(B, N, 50.0, False, z, 0.08); ct = sum((k - p) * s['ct'] for k, p, s in zip(a['kwh'], a['pv_kwh'], N)) / sum(a['kwh']); b = planen(B, N, 50.0, False, z, 0.08, immer=1)
    cb = sum(k * s['ct'] for k, s in zip(b['kwh'], N)) / sum(b['kwh']); ok('nur Tarif: der Boiler nimmt die billigen Stunden', ct < 23 < cb, (ct, cb))
    ok('und bleibt ueber der Untergrenze', a['tmin'] >= 44.0, a['tmin'])
    on = ein(welt(netz=False)); a = planen(on, N, 49.0, False, z, 0.08); ok('ohne Netzstrom loest die App ohne Sonne nichts aus', not any(u and k > 0 for u, k in zip(a['u'], a['kwh'])))
    ok('ihr eigener Regler darf trotzdem', sum(a['kwh']) > 1)
    for n_, d in (('Waermepumpe', ein(welt(netz=False, warm=[['06:00', '09:00']], warm_c=54))), ('Boiler', ein(welt('sperren', netz=False, warm=[['06:00', '09:00']], warm_c=60)))):
        a = planen(d, N, 47.0, False, z, 0.08); ok('%s ohne Netzstrom: auch nicht fuer die Warmzeit' % n_, not any(u and k > 0 for u, k in zip(a['u'], a['kwh'])), [(s['ab'], k) for u, k, s in zip(a['u'], a['kwh'], N) if u and k > 0][:3])
        a = planen(dict(d, hygiene=hy, hoch_c=66), N, 49.0, False, z, 0.08, q0 + dt.timedelta(hours=40)); ok('%s ohne Netzstrom: gegen Legionellen schon, kurz vor der Frist' % n_, a['erledigt'] is not None and q0 + dt.timedelta(hours=16) < a['erledigt'] <= q0 + dt.timedelta(hours=40), a['erledigt'])
    a = planen(dict(ein(welt('sperren', netz=False)), hygiene=hy, hoch_c=66), [dict(s, ct=5.0 if s['ab'] < q0 + dt.timedelta(hours=14) else 95.0) for s in N if s['ab'] < q0 + dt.timedelta(hours=48)], 49.0, False, z, 0.08, q0 + dt.timedelta(hours=40))
    ok('... auch wenn der Strom Tage vorher billiger ist', a['erledigt'] is not None and q0 + dt.timedelta(hours=16) < a['erledigt'] <= q0 + dt.timedelta(hours=40), a['erledigt'])
    F = [dict(s, frei=0.0 if s['ab'].hour < 5 else 9.0) for s in N]; a = planen(B, F, 50.0, False, z, 0.08); ok('kein Platz am Hausanschluss: laedt daneben', sum(k for k, s in zip(a['kwh'], F) if s['frei'] == 0.0) < 0.05)
    w_ = ein(welt('sperren', warm=[['14:00', '16:00']], warm_c=55)); a = planen(w_, N, 47.0, False, z, 0.08); b = planen(B, N, 47.0, False, z, 0.08); k6 = next(i for i, s in enumerate(N) if s['ab'].hour == 14)
    ok('zur Wunschzeit warm', a['t'][k6] >= 54.0 and w_['warm_c'] == 55, a['t'][k6])
    U = [dict(s, weg=True) for s in N]; a = planen(B, U, 50.0, False, z, 0.08); ok('niemand da: kein Vorrat', not any(a['u'][:96]) and sum(a['kwh']) < 0.1, sum(a['kwh'])); ok('auch hinter den Vierteln, wo der Plan in Stunden rechnet', (lambda G: len(G) < 192 and all(x.get('weg') for x, _j in G))(gruppieren([dict(s, weg=True) for s in rows(n=192, tage=2)])))
    U = [dict(s, weg=s['ab'] < q0 + dt.timedelta(days=4)) for s in N]; a = planen(B, U, 20.0, False, z, 0.08); da = next(i for i, s in enumerate(U) if not s['weg']); ok('zur Rueckkehr wieder warm', a['t'][da + 1] > 45.0, a['t'][da + 1])
    # gegen Legionellen
    L = ein(welt(hygiene=hy)); Lb = ein(welt('sperren', hygiene=hy, hoch_c=66)); frist = q0 + dt.timedelta(days=4)
    for n_, d in (('Waermepumpe', L), ('Boiler', Lb)):
        a = planen(d, S, 49.0, False, z, 0.08, frist); ok('%s: Lauf vor der Frist' % n_, a['erledigt'] is not None and a['erledigt'] < frist, a['erledigt'])
        heiss = [t for t, s in zip(a['t'], S) if a['erledigt'] and a['erledigt'] - dt.timedelta(minutes=30) <= s['ab'] <= a['erledigt']]; ok('%s: wirklich so heiss' % n_, heiss and min(heiss) >= 59.9, heiss)
        ok('%s: in der Sonne' % n_, a['erledigt'] is not None and 9 <= a['erledigt'].hour <= 18, a['erledigt'])
    a = planen(L, rows(s=0.0, p=lambda t: 90.0), 49.0, False, z, 0.08, q0 + dt.timedelta(hours=10)); ok('an der Frist zu jedem Preis', a['erledigt'] is not None and a['erledigt'] <= q0 + dt.timedelta(hours=10), a['erledigt'])
    a = planen(L, S, 61.0, False, z, 0.08, frist, 0.75); ok('schon heiss: nur noch das letzte Viertel', a['erledigt'] == q0, a['erledigt'])
    ok('ohne Frist kein Lauf', 2 not in planen(L, S, 49.0, False, z, 0.08)['u'])
    m5 = lambda i: q0 + dt.timedelta(minutes=5 * i)
    ok('sechzig Minuten am Stueck', heiss_am_stueck([(m5(0), 60.0), (m5(6), 61.0)], 60, 60, m5(12))[0] == m5(12))
    ok('ein einzelner heisser Wert reicht nicht', heiss_am_stueck([(m5(0), 61.0), (m5(1), 58.0)], 60, 60, m5(40))[0] is None)
    ok('unterbrochen zaehlt neu', heiss_am_stueck([(m5(0), 61.0), (m5(8), 59.0), (m5(9), 61.0)], 60, 60, m5(16))[0] is None)
    ok('langer Ausfall zaehlt nicht', heiss_am_stueck([(m5(0), 61.0), (m5(6), None), (m5(18), 61.0)], 60, 60, m5(24))[0] is None)
    ok('kurzer Ausfall zaehlt nicht mit, stoert aber nicht', heiss_am_stueck([(m5(0), 61.0), (m5(6), None), (m5(9), 61.0)], 60, 60, m5(15))[0] == m5(15) and heiss_am_stueck([(m5(0), 61.0), (m5(6), None), (m5(9), 61.0)], 60, 60, m5(14))[0] is None)
    st = [(m5(0), 50.0), (m5(12), 61.0)]; ok('der Fuehler steht seit Stunden heiss still: kein Nachweis', heiss_am_stueck(bis_gemeldet(st, m5(12), m5(2000)), 60, 60, m5(2000))[0] is None and heiss_am_stueck(st + [(m5(2000), 50.0)], 60, 240, m5(2001))[0] is None)
    ok('meldet er denselben Wert weiter, ist es einer', heiss_am_stueck(bis_gemeldet(st, m5(26), m5(27)), 60, 60, m5(27))[0] == m5(27) and bis_gemeldet([], None, m5(1)) == [])
    ohne = ein(welt(hygiene=hy, fuehler=None)); h0 = {'seit': _iso(q0)}
    ok('ohne Fuehler und ohne Strom oder Kontakt nie erledigt', 'zuletzt' not in hygiene_stand(ohne, dict(h0, heiss_min=59), q0, None, 0.5, 2, None, 61.0))
    ok('mit gemessenem Strom erledigt, aber so benannt', hygiene_stand(ohne, dict(h0, heiss_min=45), q0, None, 0.25, 2, True, 61.0).get('wie') == 'ohne Temperatur')
    ok('Fuehler unlesbar: nicht erledigt', 'zuletzt' not in hygiene_stand(L, h0, q0, None, 0.5, 2, True, 61.0))
    r = hygiene_stand(L, h0, m5(12), [(m5(0), 60.5), (m5(12), 60.5)], 0.25, 2, True, 60.5); ok('gemessen erledigt, die Frist zaehlt von da', r.get('wie') == 'gemessen' and frist_von(L, r, m5(12)) == m5(12) + dt.timedelta(days=7), r)
    ok('nie gemessen: spaetestens nach zwei Tagen', frist_von(L, h0, q0) == q0 + dt.timedelta(hours=FRIST_NEU_H)); rueck = q0 + dt.timedelta(days=12)
    ok('verreist: erst zur Rueckkehr', frist_von(L, r, q0, rueck) == rueck); ok('ohne Regel keine Frist', frist_von(H, {}, q0) is None)
    # Messung und Lernen
    zu = lambda **k: {('sensor.' + e): {'state': str(v), 'attributes': {}} for e, v in k.items()}
    ok('Fahrenheit', abs(temperatur({'sensor.probe': {'state': '122', 'attributes': {'unit_of_measurement': '\u00b0F'}}}, 'sensor.probe') - 50.0) < 1e-9)
    M = welt(messung='sensor.strom'); ok('Kilowatt', strom(M, {'sensor.strom': {'state': '0.5', 'attributes': {'unit_of_measurement': 'kW'}}})[0] == 0.5 and strom(M, zu(strom='unavailable'))[0] is None)

    def woche(d, tage, faktor, ab=q0.replace(hour=0), stumm=lambda i: False, start=None):
        """das Geraet regelt sich selbst, gezapft wird faktor x Annahme: was lernt der Merker?"""
        T, an, m = 48.0, False, start or {}; e = 0.0; woche.strom = 0.0
        for i in range(tage * 96):
            t = ab + dt.timedelta(minutes=15 * i); Z = {'sensor.probe': {'state': '0' if stumm(i) else str(round(T, 1))}, 'sensor.strom': {'state': str(e * 4000.0)}}
            m = fortschreiben(d, m, Z, t, schaetzung(d)); m['u'] = m['u2'] = 0; e, T, an = schritt(d, T, an, 0, 0.25, z[t.hour] * faktor * 0.25); woche.strom += e
        return m
    for n_, kw_, soll in (('Fuehler und Strom', {'messung': 'sensor.strom'}, 1.5), ('nur Strom', {'messung': 'sensor.strom', 'fuehler': None}, 1.5), ('nur Fuehler', {}, 1.5)):
        d = ein(welt(**kw_)); m = woche(d, 8, soll); g = gelernt(d, m); ok('lernt den Verbrauch: ' + n_, g is not None and 0.8 * soll * sum(z) < sum(g[0]) < 1.15 * soll * sum(z), None if g is None else (sum(g[0]), soll * sum(z)))
    # STROM_TAG_V1, AUSSETZER_LERNEN_V1
    d = ein(welt(messung='sensor.strom')); m = woche(d, 8, 1.5); g = strom_gemessen(m); ok('misst den Strom am Tag, samt Verlusten', g is not None and g[1] >= 7 and abs(g[0] - woche.strom / 8) < 0.08 * woche.strom / 8, (g, woche.strom / 8))
    ok('... erst nach genug Tagen und nie ohne Zaehler', strom_gemessen(woche(d, LERN_MIN_TAGE - 1, 1.5)) is None and strom_gemessen(woche(ein(welt()), 8, 1.5)) is None)
    glatt = gelernt(d, m); m = woche(d, 8, 1.5, stumm=lambda i: i % 7 in (3, 4)); g = gelernt(d, m)
    ok('AUSSETZER_LERNEN_V1: setzt der Fuehler kurz aus, stimmen Menge und Tageszeit trotzdem', g is not None and abs(sum(g[0]) - sum(glatt[0])) < 0.05 * sum(glatt[0]) and all(t['uhr'] for t in m['tage'].values()) and 'offen' not in woche(d, 2, 1.5), (sum(g[0]), sum(glatt[0])))
    m = woche(d, 8, 1.5, stumm=lambda i: 200 < i < 260); g = gelernt(d, m); ok('... faellt er lange aus, zaehlt der Tag fuer die Menge, nicht fuer die Tageszeit', [t['uhr'] for t in m['tage'].values()].count(False) == 1 and all(t['h'] > 22 for t in m['tage'].values()) and abs(sum(g[0]) - sum(glatt[0])) < 0.15 * sum(glatt[0]), ([(t['uhr'], t['h']) for t in m['tage'].values()], sum(g[0])))
    nachts = {'2026-01-%02d' % i: {'zapf': [6.0 if h == 3 else 0.0 for h in range(24)], 'h': 24.0, 'uhr': i != 2} for i in range(1, 9)}
    ok('... ein Tag ohne Fuehler nimmt den anderen die Tageszeit nicht', gelernt(d, {'tage': nachts})[0][3] > 2.5 and gelernt(d, {'tage': {k: dict(t, uhr=False) for k, t in nachts.items()}})[0][3] < 1.0, gelernt(d, {'tage': nachts})[0][3])
    A, _m = rechnen([dict(welt(messung='sensor.strom'), id='p')], zu(probe=48, strom=0), {'fassung': FASSUNG, 'dinge': {'p': dict(woche(d, 8, 1.5), u=0, u2=0)}}, q0.replace(hour=0) + dt.timedelta(days=8), rows(ab=q0.replace(hour=0) + dt.timedelta(days=8)), 0.08, 96)
    ok('... die Karte bekommt den gemessenen Strom und woraus die Waerme kommt', A['p']['strom_tage'] >= 7 and A['p']['verbrauch_aus'] == 'dem Strom und der Temperatur' and abs(A['p']['strom_kwh_tag'] - woche.strom / 8) < 0.1 * woche.strom / 8, (A['p']['strom_tage'], A['p']['strom_kwh_tag'], woche.strom / 8))
    ok('erst nach genug Tagen', gelernt(d, woche(d, LERN_MIN_TAGE - 1, 1.0)) is None); ok('Lernen aus: die Annahme', verbrauch(d, m, True)[0] == schaetzung(d))
    d = ein(welt(messung='sensor.strom', fuehler=None)); alt = {'stand': _iso(q0 - dt.timedelta(minutes=15)), 't_c': 30.0, 'kw': 0.0, 'heizt': False, 'u': 0, 'u2': 0}
    ok('ohne Fuehler: steht sie, ist es warm genug', fortschreiben(d, alt, zu(strom=0), q0, z)['t_c'] > 45.0); ok('schaltet sie ab, ist das Soll erreicht', fortschreiben(d, dict(alt, heizt=True, kw=0.5), zu(strom=0), q0, z)['t_c'] == 50.0)
    ok('laeuft sie noch, ist das Soll nicht erreicht', fortschreiben(d, dict(alt, heizt=True, kw=0.5, t_c=58.0), zu(strom=500), q0, z)['t_c'] < 50.0)
    # alles zusammen
    d = welt('sperren', messung='sensor.strom'); Z = zu(probe=52, strom=0); A, M_ = rechnen([d], Z, {}, q0, S, 0.08, 96); a = A['probe']
    ok('Auskunft vollstaendig', a['stellt'] and a['wort'] in ('aus', 'vorladen') and a['t_c'] == 52.0 and a['grund'] and len(a['voraus']) == 96 and M_['probe']['stand'] == _iso(q0), a)
    # ABZUG_AB_V1: q0 ist ein Montag
    JA_, NE_ = '1' * 24, '0' * 24; dm = welt(messung='sensor.strom'); fa = q0 + dt.timedelta(days=4); Sf = schritte([fa + dt.timedelta(minutes=15 * i) for i in range(96)], [30.0] * 96, [0.0] * 96, None, tz); l_ = lambda o_: rechnen([dm], zu(strom=0), {}, fa, Sf, 0.08, 96, ohne=o_)[0]['probe']
    voll_, we_, wt_ = l_({'probe': [JA_, JA_]}), l_({'probe': [NE_, JA_]}), l_({'probe': [JA_, NE_]})
    ok('ABZUG_AB_V1: gezaehlt wird, was nicht mehr im Lastprofil steckt, je Werktag und Wochenende (Freitag 18 Uhr: 24 Viertel bis Mitternacht)', voll_['gezaehlt'] and we_['last'] == [0.0] * 24 + voll_['last'][24:] and wt_['last'] == voll_['last'][:24] + [0.0] * 72 and sum(voll_['last'][24:]) > 0, (we_['last'], wt_['last']))
    h_ = max(s_['ab'].hour for x_, s_ in zip(voll_['last'], Sf) if x_ > 0); ab_ = l_({'probe': ['0' * h_ + '1' + '0' * (23 - h_)] * 2})['last']; ok('... und je Tagesstunde', h_ > 0 and sum(ab_) > 0 and ab_ == [x_ if s_['ab'].hour == h_ else 0.0 for x_, s_ in zip(voll_['last'], Sf)], ab_)
    ok('... sonst nicht; weiss die Zeitreihe nichts, nach 11 Tagen', [l_(o_)['gezaehlt'] for o_ in ({'probe': [NE_, NE_]}, {}, None)] == [False] * 3 and l_({})['last'] is None and rechnen([dm], zu(strom=0), {'dinge': {'probe': {'seit': _iso(fa - dt.timedelta(days=12))}}}, fa, Sf, 0.08, 96)[0]['probe']['gezaehlt'])
    ph_ = dict(dm, messung=['sensor.p1', 'sensor.p2', 'sensor.p3']); ok('drei Phasen zaehlen mit ihrem Betrag, ein einzelner Zaehler mit seinem Vorzeichen', strom(ph_, {'sensor.p1': {'state': '700'}, 'sensor.p2': {'state': '-700'}, 'sensor.p3': {'state': '600'}})[0] == 2.0 and strom(dm, {'sensor.strom': {'state': '-5'}})[0] == 0.0)
    g_ = globals(); al_ = g_['geraete']; g_['geraete'] = lambda a_: [dm, dict(dm, id='zwei')]
    try:
        ok('zwei Geraete an einem Zaehler: einmal abgezogen', [x[1] for x in abzug(None, zu(strom=600))] == [600.0] and abzug(None, zu(strom=600), ['sensor.strom']) == [], abzug(None, zu(strom=600)))
    finally:
        g_['geraete'] = al_
    # AKKU_MENGE_V1: 8 ct Verguetung, 10 % Verlust: 8,9 ct, aber nur fuer die 0,7 kWh (0,63 am Verbraucher), die bis zum naechsten Bezug (30 ct) eingespeist wuerden
    qa = [q0 + dt.timedelta(minutes=15 * i) for i in range(12)]; pa = [28.0] * 12; pa[8] = 30.0; bz = [0.0] * 12; bz[8] = 1.0; ei = [0.0] * 12; ei[5] = 0.7
    Sa = mengen_dazu(schritte(qa, grenzpreise(pa, bz, ei, 0.08), ei, None, tz), pa, bz, ei, 0.08); ra = lambda **e: (lambda K: {'u': [0] * 12, 'kwh': K, 'pv_kwh': [0.0] * 12, 'erledigt': None})([e.get('k%d' % i, 0.0) for i in range(12)])
    vg, x = 8.0 / 0.9, ct_viertel(Sa, ra(k0=0.4, k1=0.4, k2=0.4))
    ok('AKKU_MENGE_V1: das Billige reicht nur fuer 0,63 kWh, danach kostet der Lauf den naechsten Bezug, nie mehr als der Netzstrom von jetzt', [round(y, 3) for y in x[:3]] == [round(vg, 3), round((0.23 * vg + 0.17 * 28.0) / 0.4, 3), 28.0], x)
    ok('... passt der Lauf ganz hinein, kostet er die Verguetung', abs(ct_viertel(Sa, ra(k0=0.3, k1=0.3))[1] - vg) < 1e-9)
    ok('... was ein Geraet davor schon nahm, ist weg; hinter der Einspeisung und im Bezug gilt der Preis wie bisher', ct_viertel(Sa, ra(k0=0.4), {Sa[0]['akku']['strecke']: 0.63})[0] == 28.0 and all('akku' not in s for s in Sa[5:]) and ct_viertel(Sa, ra())[8] == 30.0)
    r_ = dict(ra(k0=0.4, k1=0.4, k2=0.4), u=[1, 1, 1] + [0] * 9); r_['ct'] = ct_viertel(Sa, r_); ok('... und so steht es auf der Karte und im Satz', laeufe_liste(r_, Sa, 12)[0]['ct'] == round(sum(r_['ct'][:3]) / 3, 1) > 17.0 and 'Strom 18 ct' in _satz(H, Sa, r_, 12), (laeufe_liste(r_, Sa, 12), _satz(H, Sa, r_, 12)))
    A, _m = rechnen([dict(d, fuehler=None)], Z, {}, q0, S, 0.08, 96); ok('Boiler ohne Fuehler wird nie gesperrt', not A['probe']['stellt'] and A['probe']['wort'] == A['probe']['naechstes'] == 'frei', A)
    A, _m = rechnen([d], Z, {}, q0, S, 0.08, 96, lambda w: False); ok('nicht scharf: stellt nicht, zaehlt nicht als Vorhaben', not A['probe']['stellt'] and not any(A['probe']['voraus']))
    B_, mz_ = rechnen([d], Z, {}, q0, S, 0.08, 96, lambda w: False, zeigen=True); C_, _m2 = rechnen([d], Z, {}, q0, S, 0.08, 96); x_, y_ = B_['probe'], C_['probe']
    ok('WUERDE_LADEN_V1: zeigt die App nur an, stehen dieselben Ladezeiten da, als wuerde sie stellen', not x_['stellt'] and any(y_['voraus']) and x_['voraus'] == y_['voraus'] and x_['laeufe'] == y_['laeufe'] and x_['verlauf'] == y_['verlauf'], (x_['laeufe'], y_['laeufe']))
    ok('WUERDE_LADEN_V1: gerechnet und gemerkt wird weiter, was das Geraet von selbst tut', x_['kwh_48h'] == A['probe']['kwh_48h'] and mz_ == _m and A['probe']['laeufe'] == [] and A['probe']['verlauf'] != y_['verlauf'], (x_['kwh_48h'], A['probe']['kwh_48h']))
    ohne = lambda A_: {i_: {k: v for k, v in a_.items() if k not in ('voraus', 'laeufe', 'nachheizen', 'verlauf')} for i_, a_ in A_.items()}; gl_, un_ = [], []   # der Plan selbst darf davon nichts merken: zwei Geraete, der Strom gemessen und schon lange da
    for weg_ in ('heben', 'sperren'):
        for t_ in (46, 49, 52, 57):
            L_ = [dict(welt(weg_, messung='sensor.strom'), id=i_, stellweg='ding_' + i_) for i_ in ('eins', 'zwei')]; m_ = {'dinge': {i_: {'seit': _iso(q0 - dt.timedelta(days=60))} for i_ in ('eins', 'zwei')}}
            r_ = [rechnen(L_, zu(probe=t_, strom=0), m_, q0, S, 0.08, 96, (lambda w: False) if not st_ else None, zeigen=zg_) for st_, zg_ in ((False, True), (False, False), (True, False))]
            gl_.append(ohne(r_[0][0]) == ohne(r_[1][0]) and r_[0][1] == r_[1][1] and all(a_['last'] is not None for a_ in r_[0][0].values())); un_.append([r_[0][0][i_][k] != r_[2][0][i_][k] for i_ in ('eins', 'zwei') for k in ('last', 'kwh_48h')])
    ok('WUERDE_LADEN_V1: Last, Strommenge, Wort und Merker sind mit und ohne Anzeige dieselben, auch fuer das zweite Geraet', all(gl_), gl_)
    ok('... und die Probe beisst: gestellt waere es eine andere Last und Menge', all(any(x[k] for x in un_) for k in range(4)), un_)
    A, _m = rechnen([dict(d, fuehler=None)], Z, {}, q0, S, 0.08, 96, lambda w: False, zeigen=True); ok('WUERDE_LADEN_V1: was die App nie sperren wuerde, zeigt sie auch nicht', not any(A['probe']['voraus']) and A['probe']['laeufe'] == [], A['probe']['laeufe'])
    A, _m = rechnen([dict(d, kw='x'), dict(welt(), id='zwei')], Z, {}, q0, S, 0.08, 96); ok('ein kaputtes Geraet nimmt den anderen nichts', 'fehler' in A['probe'] and A['zwei'].get('wort'), A)
    eng = [dict(s, pv=0.15 if s['h'] < 0.3 and 12 <= s['ab'].hour < 14 else 0.0) for s in rows(q0.replace(hour=10), p=lambda t: 30.0)]; A, _m = rechnen([dict(welt(), id=x, rang=i) for i, x in enumerate(('eins', 'zwei'))], zu(probe=49), {}, q0.replace(hour=10), eng, 0.08, 96)
    Sd2 = lambda: sonne_dazu([dict(x, pv=0.0, ct=20.0 if 12 <= x['ab'].hour < 14 else 30.0) for x in rows(ab=q0.replace(hour=0), tage=2)], [30.0] * 96, [0.1 if 12 <= x.hour < 14 else 0.0 for x in qs]); Z2, _m2 = rechnen([dict(welt(), id='x1'), dict(welt(), id='x2')], {'sensor.probe': {'state': '46'}}, {}, qs[0], Sd2(), 0.08, 96)
    ok('auch die Sonne, die sonst in den Akku ginge, nur einmal', 0.5 < Z2['x1']['sonne_kwh_48h'] + Z2['x2']['sonne_kwh_48h'] <= 0.8 + 0.11, (Z2['x1']['sonne_kwh_48h'], Z2['x2']['sonne_kwh_48h']))
    ok('jede Sonne nur einmal', A['eins']['sonne_kwh_48h'] + A['zwei']['sonne_kwh_48h'] <= sum(s['pv'] for s in eng[:96]) + 0.11, (A['eins']['sonne_kwh_48h'], A['zwei']['sonne_kwh_48h'], sum(s['pv'] for s in eng[:96])))
    spaet_ = {'dinge': {'probe': {'hyg': {'seit': _iso(q0 - dt.timedelta(days=9)), 'tag': q0.date().isoformat(), 'tag_h': HYG_H_TAG}}}}; A, _m = rechnen([dict(d, hygiene=hy, hoch=66)], Z, spaet_, q0, S, 0.08, 96, geschichte=lambda e, ab: [])
    ok('schafft das Geraet die Temperatur nicht, hoert der Lauf auf und meldet es', A['probe']['hygiene']['nicht_erreicht'] and A['probe']['hygiene']['ueberfaellig'] and A['probe']['hygiene']['geplant'] is None, A['probe']['hygiene'])
    gross = ein(welt('sperren', hygiene=hy, liter=800, hoch_c=66)); ok('ein grosser Speicher bekommt mehr Stunden, ein ueblicher acht', hyg_stunden(gross) > 12 and hyg_stunden(L) < 9, (hyg_stunden(gross), hyg_stunden(L)))
    ok('gezaehlt wird nur, was heizt', [hygiene_stand(L, dict(h0, tag=q0.date().isoformat(), tag_h=1.0), q0, [], 0.25, 2, an_)['tag_h'] for an_ in (True, None, False)] == [1.25, 1.25, 1.0])
    ok('ein Merker aus der Zukunft verschiebt die Frist nicht', frist_von(L, {'zuletzt': _iso(q0 + dt.timedelta(days=30))}, q0) == q0 + dt.timedelta(days=7))
    A, _m = rechnen([dict(welt(), hygiene=hy)], zu(probe='unavailable'), {'dinge': {'probe': 'kaputt'}}, q0, S, 0.08, 96); a = A['probe']
    ok('Waermepumpe, deren Fuehler schweigt: die App heizt nicht hoeher', a['stellt'] and a['wort'] == a['naechstes'] == 'frei' and not any(a['voraus']) and a['ziel_c'] == [None, None] and 'meldet sich nicht' in a['grund'], a)
    # FUEHLER_RUHIG_V1: ganze Grad, gemeldet nur bei einer Aenderung
    rz = lambda c, h_, wo=q0, **k: {'sensor.probe': dict({'state': str(c), 'last_reported': (wo - dt.timedelta(hours=h_)).isoformat()}, **k), 'sensor.strom': {'state': '0'}}; dh, ds = welt(messung='sensor.strom'), welt('sperren', messung='sensor.strom'); ug = untergrenze(ein(dh)['eigen_c'], ein(dh)['eigen_k']) + 8.0
    st_ = lambda d_, Z_, m_=None: (lambda a_: (a_['t_quelle'], 'meldet sich nicht' in a_['grund']))(rechnen([d_], Z_, {'dinge': {'probe': m_ or {}}}, q0, S, 0.08, 96)[0]['probe'])
    ok('FUEHLER_RUHIG_V1: klar warm gilt ein ruhiger Fuehler acht Stunden, sonst und vor einem gesperrten Boiler drei', [st_(dh, rz(ug, 7))[0], st_(dh, rz(ug, 9))[0], st_(dh, rz(ug - 1, 4))[0], st_(dh, rz(ug - 1, 2))[0], st_(ds, rz(ug, 4))[0]] == ['gemessen', 'gerechnet', 'gerechnet', 'gemessen', 'gerechnet'] and st_(dh, rz(ug, 7, attributes={'unit_of_measurement': '\u00b0F'}))[0] == 'gerechnet')
    d = ein(dh); m = {}
    for i in range(6):   # der Zaehler sagt: sie heizt, der Fuehler ruehrt sich nicht
        t = q0 + dt.timedelta(minutes=15 * i); m = fortschreiben(d, m, dict(rz(ug, 4), **{'sensor.strom': {'state': '500'}}), t, z); m['u'] = m['u2'] = 1
        if i == 3:
            da_ = m['t_mess']
    t += dt.timedelta(minutes=15); ok('... ruehrt er sich beim Heizen eine Stunde lang nicht, ist er ausgefallen, bis er sich wieder meldet', da_ == ug and m.get('t_mess') is None and fortschreiben(d, m, rz(ug, 0, t), t, z)['t_mess'] == ug, (da_, m))
    v_ = {'stand': _iso(q0 - dt.timedelta(minutes=15)), 't_c': 57.0, 'kw': 0.5, 'heizt': True, 'u': 0, 'u2': 0}; aus_ = {'sensor.probe': {'state': '0'}, 'sensor.strom': {'state': '0'}}; gut = lambda h_: dict(v_, t_gut=_iso(q0 - dt.timedelta(hours=h_)))
    ok('... setzt er kurz aus, rechnet der Plan mit der eigenen Rechnung weiter; nach zwei Stunden nicht mehr', [st_(dh, aus_, gut(1)), st_(dh, aus_, gut(3)), st_(dh, aus_)] == [('gerechnet', False), ('gerechnet', True), ('gerechnet', True)])
    k_ = fortschreiben(d, gut(1), aus_, q0, z); ok('... und die Temperatur bleibt, wo sie war, statt auf das eigene Soll zu springen', abs(k_['t_c'] - 57.0) < 1.0 and k_['t_gut'] == gut(1)['t_gut'] and fortschreiben(d, v_, aus_, q0, z)['t_c'] == d['eigen_c'], k_)
    db_ = ein(ds); bo_ = {'stand': _iso(q0 - dt.timedelta(minutes=15)), 't_c': 50.0, 'kw': 0.0, 'heizt': False, 'u': 0, 'u2': 0, 't_gut': _iso(q0 - dt.timedelta(minutes=15))}
    ok('... auch vor einem gesperrten Boiler', 48.0 < fortschreiben(db_, bo_, aus_, q0, z)['t_c'] <= 50.0, fortschreiben(db_, bo_, aus_, q0, z)['t_c'])
    # Zufallshaeuser: gezapft wird anders als angenommen; der Plan sieht nur die Messung. Kaelter als mit dem eigenen Regler darf es in der Summe nicht werden.
    rnd = random.Random(58); kalt = [0.0, 0.0]; eur = [0.0, 0.0]
    for i in range(6):
        weg = 'sperren' if i % 2 else 'heben'; d = welt(weg, liter=rnd.choice((150, 200, 300)), personen=rnd.choice((1, 3, 5))); ab = q0.replace(hour=rnd.randrange(24)); W_ = rows(ab, 4, rnd.choice((0.0, 0.3, 1.0)), n=48)
        zz = [x * rnd.uniform(0.0, 2.2) for x in schaetzung(d) * 2]
        for j, plan_ in enumerate((True, False)):
            T, an, m = 48.0, False, {}; dd = ein(d); selbst = dict(dd, hoch_c=dd['eigen_c'])
            for k in range(32):
                if plan_ and k % 2 == 0:
                    A, mm = rechnen([d], zu(probe=round(T, 1)), m, W_[k]['ab'], W_[k:], 0.08, 48 - k); m = {'dinge': mm}; ww_ = (A['probe']['wort'], A['probe']['naechstes'])
                u = plan_ and ww_[k % 2] == 'vorladen' or not plan_ and weg == 'sperren'; e, T, an = schritt(dd if plan_ else selbst, T, an, int(u), 0.25, zz[W_[k]['ab'].hour] * 0.25)
                kalt[j] += max(0.0, 45.0 - T) * 0.25; so = min(e, W_[k]['pv']); eur[j] += so * 0.08 + (e - so) * W_[k]['ct'] / 100.0
            eur[j] -= T * dd['c_k'] / dd['cop'] * 0.25
    ok('Zufallshaeuser: nicht kaelter als mit dem eigenen Regler', kalt[0] <= kalt[1] + 0.3, kalt); ok('Zufallshaeuser: billiger', eur[0] < eur[1], eur)
    import tempfile
    with tempfile.TemporaryDirectory() as h:
        ok('kein Merker ist kein Fehler', merker_lesen(h) == {'fassung': FASSUNG, 'dinge': {}} or not (merker_lesen(h).get('dinge')), merker_lesen(h)); merker_schreiben(h, {'fassung': FASSUNG, 'dinge': M_}); ok('Merker hin und zurueck', merker_lesen(h)['dinge'] == json.loads(json.dumps(M_)))
    return R


MUTANTEN = (
    ('LAUF_GANZ_V1: ein Lauf in Stuecken', "        _am_stueck(d, G, zust, zapf, r['u'], r['kwh'])\n", "        pass\n"),
    ('... auch, was anders heizt', "and abs(x[0] - y[0]) < 1e-9 and abs(x[1] - y[1]) < 1e-9 and x[2] == y[2] and", "and"),
    ('... auch mit verbotenem Netzstrom', "and (d['netz'] or s['pv'] / SONNE_RESERVE >= x[0])", "and True"),
    ('... mitten in der Luecke vergessen', "if d.get('lief') and zust[0][1]:", "if False:"), ('... auch wenn nichts mehr heizt', "if d.get('lief') and zust[0][1]:", "if d.get('lief'):"),
    ('... rechnen() sagt es nicht', "alt.get('u') == 1))", "False))"), ('... beliebig lange Luecken', "LUECKE_LAUF_H = 1.0 ", "LUECKE_LAUF_H = 9.0 "), ('... halbe Sonne reicht', "s['pv'] / SONNE_RESERVE >= x[0])", "s['pv'] >= x[0])"),
    ('STROM_TAG_V1: gerechnet, obwohl gemessen', "gem = strom_gemessen(neu);", "gem = None;"), ('... nach einem Tag schon gemessen', "if len(T) >= LERN_MIN_TAGE else None", "if T else None"),
    ('AUSSETZER_LERNEN_V1: jeder Aussetzer zaehlt als Zapfen', "vor is not None and h_ <= FUEHLER_LUECKE_H:", "False:"), ('... wartet ewig', "FUEHLER_LUECKE_H = 2.0 ", "FUEHLER_LUECKE_H = 99.0 "),
    ('... vergisst, was offen ist', "x, h_, vor = x + offen['q'], h_ + offen['h'], offen['t']", "h_, vor = h_ + offen['h'], offen['t']"), ('... ein schlechter Tag nimmt allen die Tageszeit', "U = [t for t in T if t.get('uhr')]", "U = T if all(t.get('uhr') for t in T) else []"),
    ('STROM_TAG_V1: ohne Arbeitszahl', "* 24.0) / cop_bei(d, T)", "* 24.0)"),
    ('SONNE_VOR_AKKU_V1: Umweg ueber den Akku vergessen', "max(danach * eta, verguetung * 100.0)", "max(danach, verguetung * 100.0)"),
    ('... nur ohne Einspeisung', "r[k] = (1.0 - a) * r[k] + a *", "r[k] = r[k] if einspeisung[k] > 1e-4 else (1.0 - a) * r[k] + a *"),
    ('... ein wenig Einspeisung fuellt den ganzen Akku', "b = min(1.0, ueber / kwh) if", "b = 1.0 if"),
    ('... unter der Verguetung', "max(danach * eta, verguetung * 100.0)", "(danach * eta)"),
    ('... mehr Sonne, als gerade laedt', "a = min(1.0, laden[k] / kwh) if", "a = 1.0 if"),
    ('... die Karte zeigt sie nicht', "min(e, x + s.get('direkt', 0.0))", "min(e, x)"),
    ('... der Rest zum gemischten Preis', "s.get('rest_ct', y)", "y"),
    ('... zwei Geraete, dieselbe Sonne', "s['direkt'] = max(0.0, s['direkt'] - (x - e))", "pass"),
    ('RASTER_FEIN_V1: grob', "JE_K = 8 ", "JE_K = 1 "),
    ('der Urlaub endet nach einem Tag', "            m['weg'] = True\n", "            pass\n"),
    ('Untergrenze vergessen', "ziel, an = e_, a and T < e_ or T <= untergrenze(e_, k_)", "ziel, an = e_, a and T < e_"),
    ('Sonne ohne Reserve', "SONNE_RESERVE = 2.0 ", "SONNE_RESERVE = 1.0 "),
    ('wartet auf den eigenen Regler', "LIEB_EUR = 0.0005 ", "LIEB_EUR = 0.0 "),
    ('Netzstrom trotz Verbot', "NIE_EUR = 50.0 ", "NIE_EUR = 0.0 "),
    ('Boiler darf auch zur Frist nicht ans Netz', "p < P and s['ab'] >= frist - dt.timedelta(hours=VOR_FRIST_H)", "False"),
    ('Boiler darf schon Tage vorher ans Netz', "VOR_FRIST_H = 24.0 ", "VOR_FRIST_H = 99.0 "),
    ('stehender Fuehler beweist es', "return R + [(e, None)] if e < jetzt else R", "return R"),
    ('langer alter Wert beweist es', "= None, 0.0, 0.0, None; R = _gueltig(R)", "= None, 0.0, 0.0, None"),
    ('zaehlt auch, was nicht heizt', "if an is not False and (u == 2", "if (u == 2"),
    ('grosser Speicher bricht ab', "return max(HYG_H_TAG, 1.5 *", "return min(HYG_H_TAG, 1.5 *"),
    ('Merker aus der Zukunft', "zl = min(zl, jetzt) if zl is not None else None", "pass"),
    ('FUEHLER_RUHIG_V1: nach drei Stunden ausgefallen', "RUHIG_H = 8.0 ", "RUHIG_H = 3.0 "), ('... gilt tagelang', "RUHIG_H = 8.0 ", "RUHIG_H = 99.0 "), ('... auch lauwarm', "RUHIG_K = 8.0 ", "RUHIG_K = 6.0 "),
    ('... auch vor einem gesperrten Boiler', "if d['weg'] == 'heben' and h < RUHIG_HEIZT_H else None), g, h", "if h < RUHIG_HEIZT_H else None), g, h"), ('... ruehrt sich beim Heizen nicht', "RUHIG_HEIZT_H = 1.0 ", "RUHIG_HEIZT_H = 99.0 "),
    ('... Aussetzer leert den Plan', "neu['t_mess'] is None and not setzt_aus(d, Z, neu, jetzt)", "neu['t_mess'] is None"), ('... Aussetzer dauert ewig', "<= FUEHLER_LUECKE_H * 3600.0", "<= 1e9"), ('... Aussetzer springt aufs eigene Soll', "ist is None and not kurz:", "ist is None:"),
    ('stummer Fuehler, trotzdem hoeher', "stumm = d['weg'] == 'heben' and", "stumm = False and"),
    ('Platz am Hausanschluss egal', "ZUVIEL_EUR = 1.5 ", "ZUVIEL_EUR = 0.0 "),
    ('Warmzeit egal', "WARM_EUR = 0.10 ", "WARM_EUR = 0.0 "),
    ('Frist egal', "zu_spaet = FRIST_EUR * s['h'] if", "zu_spaet = 0.0 if"),
    ('Lauf zu kuehl', "q = p + vier if heiss else 0", "q = p + vier"),
    ('einzelner Wert reicht', "if an >= halten_min - 1e-6:", "if an > 0:"),
    ('Unterbrechung zaehlt weiter', "an, aus_seit = 0.0, None; continue", "aus_seit = None; continue"),
    ('Ausfall zaehlt als heiss', "if aus_seit > luecke_min:", "if False:"),
    ('ohne Nachweis erledigt', "std <= LUECKE_H and an is True and T is not None", "std <= LUECKE_H and T is not None"),
    ('Urlaub egal', "return max(f, zurueck) if zurueck is not None else f", "return f"),
    ('Lauf ohne Ende', "zu_lang = bool(frist) and", "zu_lang = False and"),
    ('sperrt ohne Temperatur', "return d['weg'] == 'heben' or bool(d['fuehler'])", "return True"),
    ('Sonne doppelt vergeben', "s['pv'] = max(0.0, s['pv'] - e)", "pass"),
    ('steht und gilt als kalt', "T1 = oben if heizt else max(T1, unten + 0.5)", "pass"),
    ('Messung in kW verkannt', "{'kW': 1000.0, 'MW'", "{'kWx': 1000.0, 'MW'"),
    ('Fahrenheit verkannt', "v = (v - 32.0) / 1.8", "pass"),
    ('gleich mitgezaehlt', '>= PROFIL_TAGE * 86400', '>= 0'), ('was die Zeitreihe weiss, zaehlt nicht', "if isinstance(ohne, dict) else", "if False else"), ('Werktag und Wochenende vertauscht', "x if zt[s['ab'].weekday() >= 5]", "x if zt[s['ab'].weekday() < 5]"), ('nur die Tagesart', "[s['ab'].hour] == '1'", "[0] == '1'"), ('Phasen mit Vorzeichen', '(abs(x) if len(v) > 1 else x)', 'x'), ('ein Zaehler, zwei Abzuege', "        schon.update(d['messung'])", "        pass"),
    ('das Billige reicht fuer alles', "b = max(0.0, min(n, a['kwh'], erst[i] - weg.get(i, 0.0)))", 'b = n'), ('das Billige gibt es jedes Viertel neu', 'erst[i] - weg.get(i, 0.0)', 'erst[i]'),
    ('die Karte kennt die Menge nicht', "c = r.get('ct') or [", 'c = ['),
    ('NACHHEIZEN_V1: Heizen ohne Lauf fehlt', "while j < n and j not in weg and r['kwh'][j] > 1e-6:", "while False:"), ('NACHHEIZEN_V1: Laeufe stehen doppelt da', "for i in range(k, j)} if gezeigt else set()", "for i in range(k, j)} if False else set()"),
    ('ohne Zaehler lernt sie nichts beim Heizen', "q = d['kw'] * std * cop_bei(d, T) if a1 else 0.0", "q = 0.0"),
)


def mutanten():
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    q = open(os.path.abspath(__file__), encoding='utf-8').read(); kopf, rest = q.split('MUTANTEN = (', 1)

    def lauf(t):
        with tempfile.TemporaryDirectory() as h:
            p = os.path.join(h, 'warmwasser.py'); open(p, 'w', encoding='utf-8').write(t)
            return subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=300).returncode
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        r = list(pool.map(lambda m: kopf.count(m[1]) == 1 and lauf(kopf.replace(m[1], m[2]) + 'MUTANTEN = (' + rest) != 0, MUTANTEN))
    return [('unveraendert ist gruen', lauf(q) == 0)] + list(zip((m[0] for m in MUTANTEN), r))


if __name__ == '__main__':
    if '--mutanten' in sys.argv:
        R = mutanten(); [print('%s %s' % ('ok  ' if o else 'FEHL', n)) for n, o in R]
        print('MUTANTEN: %d von %d' % (sum(o for _, o in R), len(R))); sys.exit(not all(o for _, o in R))
    R = selbsttest(); [print('FEHL %s | %s' % (n, i)) for n, o, i in R if not o]
    print('SELBSTTEST %s: %d ok, %d FEHL' % (FASSUNG, sum(o for _, o, _i in R), sum(not o for _, o, _i in R))); sys.exit(not all(o for _, o, _i in R))
