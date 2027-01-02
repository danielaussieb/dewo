#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.warmwasser -- WARMWASSER_PLAN_V1 (25.12.2026, doku BAU_2026-12-109): wann Warmwasser-Waermepumpe und Elektroboiler Strom nehmen.

Ein Geraet ist ein Ding mit geraet.wasser. Es gibt zwei Arten, es zu stellen:
  heben    PV-/SG-Eingang oder Betriebsart (Normalzustand aus): die App kann nur MEHR heizen, bis hoch_c. Sonst haelt das Geraet sein eigenes Soll (eigen_c, faellt um eigen_k, dann heizt es).
  sperren  Schalter vor Boiler oder Waermepumpe (Normalzustand an): die App sperrt und gibt frei; der Regler im Geraet steht auf hoch_c. Nie unter eigen_c - eigen_k: dort gibt der Treiber von
           selbst frei, ohne auf den Plan zu warten. Ohne Temperaturfuehler sperrt die App nicht.
Rechnung (planen): dynamische Optimierung ueber Temperatur, Zustand des eigenen Reglers und den Lauf gegen Legionellen, ueber die Viertel des Plans und die Stunden des Weitblicks. Strom kommt zuerst
aus dem Ueberschuss (kostet die Verguetung), dann aus dem Netz. Der Speicher ist EINE Temperatur (Schichtung kennt sie nicht).
Lauf gegen Legionellen (hygiene {c, halten_min, alle_tage}): einmal so lange am Stueck so heiss, spaetestens alle_tage nach dem letzten Mal. Erledigt ist er, wenn der Fuehler
es zeigt; ohne Fuehler nach vorsichtiger Rechnung, sobald Strom, Kontakt oder Betriebsart zeigen, dass geheizt wird. War das Wasser durch Sonne schon heiss genug, entfaellt er. An der Frist laeuft er zu jedem Preis.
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
WEG_C = 10.0               # so weit darf ein gesperrter Boiler und eine Waermepumpe, die nur die App einschaltet, auskuehlen, solange niemand da ist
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
STILL_ZAPF = 2.0           # FUEHLER_STILL_V1: naeher an der Untergrenze so lange, wie das Wasser auch beim Doppelten des ueblichen Verbrauchs noch warm genug waere, hoechstens RUHIG_H. Rueckweg: 0.0 (dann nur klar warm)
RUHIG_HEIZT_H = 1.0        # FUEHLER_RUHIG_V1: so lange darf geheizt werden, ohne dass er sich ruehrt; danach gilt er als ausgefallen
# FUEHLER_REGT_V1 (Paket 77, 01.01.2027): seit das Lesetor die echte Zeit der letzten Meldung kennt (ALTER_ECHT_V1), sagt sie allein nichts mehr: ein haengender Fuehler wird weiter gemeldet.
# Darum zaehlt daneben, seit wann sein Wert steht und wie lange seitdem geheizt wurde. Rueckweg: sed -i 's/^REGT = True/REGT = False/' basis/warmwasser.py
REGT = True
REGT_HEIZT_H = 3.0         # so lange darf mit voller Leistung geheizt werden, ohne dass sich der Wert aendert, auch wenn der Fuehler sich weiter meldet
REGT_HUB_K, REGT_HOECHST_H = 20.0, 12.0   # regt_h: in einem grossen Speicher ruehrt sich oben nichts, bis er unten um so viel waermer ist; laenger wartet niemand
AN_OHNE_KW = 0.125         # eingeschaltet, aber die Messung zeigt keine Leistung: zaehlt zu einem Achtel. Meist hat ihr eigener Thermostat abgeschaltet; haengt auch die Messung, ist nach dem Achtfachen von regt_h Schluss, also nach einem bis vier Tagen
KALT_STILL_H = 24.0        # so lange gilt der Wert eines kalten Speichers, auch wenn der Fuehler schweigt: da aendert sich von selbst nichts mehr, und ohne Temperatur heizte ihn niemand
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


def _ruht(g):
    try:
        from basis.geraet_satz import ruhe_aus
    except ImportError:   # direkt aufgerufen
        from geraet_satz import ruhe_aus
    return ruhe_aus(g)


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
         'betriebsart': (sch.get('entity'), [x.get('wert') for x in sch.get('stufen') or [] if isinstance(x, dict) and x.get('wert')]) if sch.get('art') == 'betriebsart' and sch.get('entity') else None,
         'ruht': _ruht(g) and bool(f or w.get('fuehler')),   # URLAUB_WASSER_V1: nur die App heizt; ohne eingerichteten Fuehler laesst der Treiber sie an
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
    return dict(d, hoch_c=max(h, e), eigen_c=min(e, h), ruhe_c=e)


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


def still_h(d, v, seit, tag=None):
    """FUEHLER_STILL_V1 (01.01.2027, Echtfall zweites Haus: bei 51 Grad sprang die Waermepumpe nachts dreimal an, jedes Mal genau 3 h 15 min nach der letzten Meldung) -> so viele Stunden ab seit (mit Zone) liegt
    das Wasser auch ohne neue Meldung sicher ueber der Untergrenze. Ein Speicher ruht nachts viele Stunden auf demselben ganzen Grad. tag: kWh am Tag (None: geschaetzt). Eine Regel fuer Plan und Treiber. Rein."""
    if STILL_ZAPF <= 0.0 or seit is None:
        return 0.0
    unten = untergrenze(max(d['eigen_c'], d.get('ruhe_c') or 0.0) if d.get('ruht') else d['eigen_c'], d['eigen_k']); tag = d['personen'] * KWH_PERSON if tag is None else max(0.0, tag); s, n = sum(ZAPF), 0
    while n < RUHIG_H * 4.0:
        v -= (STILL_ZAPF * tag * ZAPF[(seit + dt.timedelta(minutes=15 * n)).hour] / s + d['ua'] * (v - RAUM_C)) * 0.25 / d['c_k']
        if v <= unten:
            break
        n += 1
    return n / 4.0


def regt_h(d):
    """FUEHLER_REGT_V1: nach so vielen Stunden mit voller Leistung muss sich der Wert geruehrt haben. Eine Regel fuer Plan und Treiber. d: lesen()"""
    return min(max(REGT_HEIZT_H, d['c_k'] * REGT_HUB_K / (d['kw'] * d['cop'])), REGT_HOECHST_H)


def gilt_noch(v, wert_h, melde_h, heiz_h, ruhig, regt=REGT_HEIZT_H, still=0.0):
    """gilt der Wert eines Fuehlers im Wasser noch? v: Grad; wert_h: Stunden, die der Wert schon steht; melde_h: Stunden seit der letzten Meldung; heiz_h: Stunden, die geheizt wurde, seit er steht.
    Bis ALTER_H immer. ruhig (Grad, ruhig_ab): ab da bis RUHIG_H. Meldet er ganze Grad und nur bei einer Aenderung, steht ein warmer Speicher stundenlang still (Echtfall zweites Haus, 30.12.2026).
    still: still_h(), so lange gilt er auch darunter (FUEHLER_STILL_V1).
    FUEHLER_REGT_V1: ebenso lange, wer denselben Wert weiter meldet, und unter der Untergrenze KALT_STILL_H, solange Heizen noch nichts bewegt haben muss. ruhig None (gesperrter Boiler): laenger nie, ein haengender Fuehler liesse das Wasser kalt werden."""
    if REGT and heiz_h >= regt:
        return False
    if wert_h < ALTER_H:
        return True
    if REGT and ruhig is not None and v < ruhig - RUHIG_K and heiz_h < RUHIG_HEIZT_H and melde_h < KALT_STILL_H:
        return True
    return ruhig is not None and wert_h < RUHIG_H and ((v >= ruhig or wert_h < still) and heiz_h < RUHIG_HEIZT_H or REGT and melde_h < ALTER_H)


def temperatur(Z, eid, ts=None, ruhig=None, heiz_h=0.0, regt=REGT_HEIZT_H, still=None):
    """-> Grad Celsius oder None. still: f(Grad, Sekunden) -> Stunden (still_h). ts (Sekunden): ein Fuehler, dessen Wert zu lange steht, zaehlt nicht (gilt_noch). Eine Regel fuer Plan und Treiber."""
    z = Z.get(eid) or {}; v = _zahl(z.get('state'))
    if v is None:
        return None
    g = _zeit(z.get('last_reported')) or _zeit(z.get('last_updated')); w = _zeit(z.get('last_updated')) or g
    if (z.get('attributes') or {}).get('unit_of_measurement') in ('\u00b0F', 'F'):
        v = (v - 32.0) / 1.8
    if ts is not None and g is not None and not gilt_noch(v, (ts - (w if REGT else g).timestamp()) / 3600.0, (ts - g.timestamp()) / 3600.0, heiz_h, ruhig, regt, still(v, (w if REGT else g).timestamp()) if still is not None else 0.0):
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


# STAB_EINS_V1 (01.01.2027, frischer Blick 22): zum Lauf gegen Legionellen schaltet eine Waermepumpe ihren Heizstab dazu (jede Stufe ab der zweiten). Der macht aus 1 kWh Strom 1 kWh Waerme. Gerechnet war er
# mit der Arbeitszahl der Waermepumpe: aus 2,5 kW wurden 6, und ohne Temperaturfuehler galt der Lauf bei wirklich 56 Grad als geschafft. Rueckweg: STAB_EINS = False
STAB_EINS = True


def waerme_kw(d, kw, u, c):
    """was von kw Strom als Waerme ankommt. u wie in schritt(), c: Arbeitszahl der Waermepumpe. Rein."""
    stab = max(0.0, kw - d['kw']) if STAB_EINS and u == 2 and d['kw_alle'] > d['kw'] else 0.0
    return (kw - stab) * c + stab


def waerme_sicher(d, kw, c):
    """HYG_SICHER_V1: so viel Waerme (kW) kommt im Lauf gegen Legionellen mindestens an. kw: der gemessene Strom oder None. Mit Heizstab weiss niemand, ob die Waermepumpe daneben laeuft: dann ist 1 kWh
    Strom 1 kWh Waerme, und ohne Messung zaehlt nur der Stab. Ohne Heizstab: ein Fuenftel weniger als angegeben, so weit liegt manche Arbeitszahl daneben. Rein."""
    if d['kw_alle'] > d['kw']:
        return d['kw_alle'] - d['kw'] if kw is None else kw
    return max(1.0, 0.8 * c) * (d['kw'] if kw is None else kw)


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
def kuehlt_aus(d):
    """URLAUB_WASSER_V1: darf der Speicher auskuehlen, solange niemand da ist? Dieselbe Regel wie im Treiber (sperren, _ruhe_aus)."""
    return d['weg'] == 'sperren' or bool(d.get('ruht'))


def schritt(d, T, a, u, h, z, weg=False):
    """u: 0 = lassen (heben) bzw. sperren, 1 = mehr heizen bzw. freigeben, 2 = Lauf gegen Legionellen. a: heizt der Regler gerade? z = kWh, die gezapft werden. weg: niemand da, dann bleibt ein gesperrtes Geraet bis WEG_C aus, ebenso eine Waermepumpe, die nur die App einschaltet (ruht). Bei den anderen gilt ihr eigenes Soll.
    -> (Strom kWh, Temperatur danach, heizt danach). Rein."""
    e_, k_ = d['eigen_c'], d['eigen_k']
    if u == 0:
        if weg and kuehlt_aus(d):
            e_, k_ = WEG_C + 5.0, 5.0
        ziel, an = e_, a and T < e_ or T <= untergrenze(e_, k_)
    else:
        ziel = d['hygiene']['c'] + HYG_UEBER_K if u == 2 and d['weg'] == 'heben' else d['hoch_c']
        an = T < ziel - 0.5 if d['weg'] == 'heben' else (a and T < ziel - 0.25 or T <= ziel - k_)   # der Regler im Boiler springt erst nach seinem Schaltabstand an
    ab = z + d['ua'] * (T - RAUM_C) * h; e = 0.0; c = cop_bei(d, T)
    if an:
        kw = d['kw_alle'] if u == 2 else d['kw']; c = waerme_kw(d, kw, u, c) / kw if kw > d['kw'] else c; e = max(0.0, min(kw * h, ((ziel - T) * d['c_k'] + ab) / c))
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
    t_lo = int(WEG_C) if kuehlt_aus(d) and any(s.get('weg') for s in S) else T_LO   # im Urlaub kuehlt ein gesperrter Boiler weiter aus, und das Aufheizen davor braucht seine Zeit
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
                        for u in U if not schl[2] else (0,):   # URLAUB_WASSER_V1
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
            for u_ in U if not s.get('weg') else (0,):   # URLAUB_WASSER_V1: solange niemand da ist, schaltet die App nichts ein (Verteiler _gt_urlaub); dann darf es auch der Plan nicht erwarten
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
    """FUEHLER_STEHT_V1: der letzte Wert zaehlt nur bis kurz nach der letzten Meldung des Fuehlers -> R mit dem Ende als None. Ein Fuehler, der bei 61 Grad stehen bleibt, beweist nichts. gemeldet: Zeit | None.
    FUEHLER_REGT_V1: auch wer sich weiter meldet, hoechstens ALTER_H wie jeder Wert davor (_gueltig)."""
    if not R:
        return R
    e = max(gemeldet or R[-1][0], R[-1][0]) + dt.timedelta(minutes=MELDE_MIN)
    e = min(e, R[-1][0] + dt.timedelta(hours=ALTER_H, minutes=MELDE_MIN)) if REGT else e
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


def frist_von(d, hyg, jetzt, weg=None):
    """-> bis wann der naechste Lauf erledigt sein muss (None: keine Regel). hyg = Merker {zuletzt, seit}. weg: die Abwesenheit {'von', 'bis'}: ein Lauf, der erst dann faellig wird, hat Zeit bis zur
    Rueckkehr, auch wenn noch alle da sind (URLAUB_WASSER_V1, 31.12.2026, Echtfall zweites Haus: am Abend vor der Abreise stand der Lauf fuer den naechsten Mittag im Plan)."""
    if not d['hygiene']:
        return None
    zl = _zeit((hyg or {}).get('zuletzt')); zl = min(zl, jetzt) if zl is not None else None; se = _zeit((hyg or {}).get('seit')) or jetzt
    f = zl + dt.timedelta(days=d['hygiene']['alle_tage']) if zl is not None else se + dt.timedelta(hours=FRIST_NEU_H)
    return max(f, weg['bis']) if weg is not None and jetzt < weg['bis'] and max(f, jetzt) >= weg['von'] else f


def _soll_jetzt(d, alt, wort, std):
    """auf welche Temperatur der Regler des Geraets gerade heizt"""
    if d['weg'] == 'sperren':   # ohne Fuehler sperrt sie niemand: dann gilt immer ihr eigener Regler
        return d['hoch_c']
    zuletzt = alt.get('u2') if std > 0.25 + 1e-6 and alt.get('u2') in (0, 1, 2) else wort   # das zweite Viertel des letzten Plans
    return d['hygiene']['c'] + HYG_UEBER_K if zuletzt == 2 and d['hygiene'] else d['hoch_c'] if zuletzt else d['eigen_c']


def messwert(d, Z, jetzt, alt=None):
    """FUEHLER_RUHIG_V1 -> (Grad | None, sein Wert, wie er dasteht, Stunden, die geheizt wurde, seit er so dasteht). alt: Merker des Geraets. d: nach einsetzen()"""
    if not d['fuehler']:
        return None, None, 0.0
    alt = alt or {}; vor = _zahl(alt.get('still_wert')); v = _zahl((Z.get(d['fuehler']) or {}).get('state')); v = vor if v is None else v   # setzt er kurz aus, steht er danach immer noch
    h = (_zahl(alt.get('still_h')) or 0.0) if v is not None and v == vor else 0.0
    tag = d.get('tag'); tag = round(sum(verbrauch(d, alt)[0]), 1) if tag is None else tag
    still = lambda c, ts: still_h(d, c, dt.datetime.fromtimestamp(ts, jetzt.tzinfo), tag)
    return temperatur(Z, d['fuehler'], jetzt.timestamp(), ruhig_ab(d['eigen_c'], d['eigen_k']) if d['weg'] == 'heben' else None, h, regt_h(d), still), v, h


def setzt_aus(d, Z, m, jetzt):
    """FUEHLER_RUHIG_V1: der Fuehler liefert gerade keine Zahl, hat es aber vor hoechstens FUEHLER_LUECKE_H noch getan: der Plan rechnet so lange mit der eigenen Rechnung weiter"""
    g = _zeit(m.get('t_gut'))
    return bool(d['fuehler']) and temperatur(Z, d['fuehler']) is None and g is not None and 0.0 <= (jetzt - g).total_seconds() <= FUEHLER_LUECKE_H * 3600.0


def fortschreiben(d, alt, Z, jetzt, zapf, weg=False):
    """Temperatur, Verbrauch und Zustand bis jetzt -> neuer Merker {stand, seit, t_c, t_mess, heizt, tage, hyg, wort}. zapf = [kWh je Stunde], womit die Rechnung ohne Fuehler weiterlaeuft.
    weg: niemand da, daraus lernt niemand seinen Verbrauch."""
    alt = alt if isinstance(alt, dict) else {}
    (ist, still_wert, still_h), (kw, _wie) = messwert(d, Z, jetzt, alt), strom(d, Z); kurz = setzt_aus(d, Z, alt, jetzt)
    stand = _zeit(alt.get('stand')); std = (jetzt - stand).total_seconds() / 3600.0 if stand is not None else None
    T = _zahl(alt.get('t_c')); heizt = alt.get('heizt') is True; wort = alt.get('u') if alt.get('u') in (0, 1, 2) else 0
    if T is None:
        T = untergrenze(d['eigen_c'], d['eigen_k'])   # nie gesehen: so kalt, wie es mit dem eigenen Regler wird
    tage = {k: dict(v, zapf=list(v['zapf'])) for k, v in (alt.get('tage') or {}).items() if isinstance(v, dict) and isinstance(v.get('zapf'), list) and len(v['zapf']) == 24}
    if wort == 2 and not d['hygiene']:
        wort = 1
    offen = alt.get('offen') if isinstance(alt.get('offen'), dict) and all(_zahl(alt['offen'].get(k)) is not None for k in ('t', 'q', 'h')) else None; neu_offen = None
    sieht = heizt_er(d, Z, kw); Ts = None
    if std is not None and std > 0:
        rest, T1, a1, strom_ = min(std, 72.0), T, heizt, 0.0
        if HYG_SICHER and not d['fuehler'] and (wort == 2 or d['hygiene'] and _zahl(alt.get('t_sicher')) is not None and (alt.get('hyg') or {}).get('lief')):
            Ts = T if _zahl(alt.get('t_sicher')) is None else alt['t_sicher']
            wort = 0 if kw is None and sieht is False else wort   # der Kontakt ist offen, die Betriebsart eine andere: dann heizt auch hier nichts
        while rest > 1e-9:   # in Vierteln weiterrechnen
            h = min(0.25, rest); uhr = (jetzt - dt.timedelta(hours=rest)).hour; z = 0.0 if weg else zapf[uhr] * h
            if kw is not None and std <= LUECKE_H:   # gemessen: der Strom ist bekannt
                e = kw * h; T1 += (waerme_kw(d, kw, wort, cop_bei(d, T1)) * h - z - d['ua'] * (T1 - RAUM_C) * h) / d['c_k']; a1 = kw >= AN_ANTEIL * d['kw']
            else:
                e, T1, a1 = schritt(d, T1, a1, wort, h, z, weg)
            strom_ += e; rest -= h
            if Ts is not None:
                q = (0.0 if std > LUECKE_H or not sieht and kw is None else waerme_sicher(d, kw, cop_bei(d, Ts)) * h) - z - d['ua'] * (Ts - RAUM_C) * h
                Ts = min(d['hygiene']['c'] + HYG_UEBER_K, Ts + q / d['c_k'])
        if kw is not None and std <= LUECKE_H and ist is None and not kurz:   # ihr eigener Regler verraet die Temperatur: er hoert am Soll auf und faengt am unteren Rand an
            oben = _soll_jetzt(d, alt, wort, std)
            unten = untergrenze(oben, d['eigen_k'])
            if a1 and not heizt and d.get('ruht') and wort == 0:   # FUEHLER_STILL_V1: das war die App (RUHE_AUS), es sagt nichts ueber das Wasser: aus 51 Grad wurden sonst 45. Danach regelt sie selbst
                pass
            elif a1:   # springt sie gerade an, ist der untere Rand erreicht; laeuft sie noch, ist sie unter dem Soll
                T1 = unten if not heizt and oben == d['eigen_c'] else min(T1, oben - 0.5)
            elif Ts is not None and wort == 2:   # sie steht: geschafft hat sie es nur, wenn genug Waerme hineinging und sie weiter durfte. Sonst hoert ihr eigener Regler frueher auf, oder der Versorger sperrt
                if heizt and steht_auf_an(d, Z) and T1 >= d['hygiene']['c'] - HYG_NAH_K:
                    T1 = Ts = oben
            elif _zahl(alt.get('kw')) is not None:   # sie duerfte und steht: warm genug
                T1 = oben if heizt else max(T1, unten + 0.5)
        if std <= LUECKE_H and not weg and (kw is not None or ist is not None):
            vor = _zahl(alt.get('t_mess')); q = waerme_kw(d, strom_ / std, wort, cop_bei(d, T)) * std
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
        still_h += min(std, LUECKE_H) * (1.0 if a1 else AN_OHNE_KW if wort and d['weg'] == 'heben' else 0.0)
    if ist is not None:
        T = ist
        if kw is not None:
            heizt = kw >= AN_ANTEIL * d['kw']
    T = max(5.0, min(95.0, T))
    r = {'stand': _iso(jetzt), 'seit': alt.get('seit') or _iso(jetzt), 't_c': round(T, 2), 't_mess': None if ist is None else round(ist, 2), 'heizt': heizt, 'kw': kw, 'tage': {k: tage[k] for k in sorted(tage)[-LERN_TAGE:]}}
    if neu_offen is not None:
        r['offen'] = neu_offen
    if Ts is not None:
        r['t_sicher'] = round(Ts, 2)
    r.update(still_wert=still_wert, still_h=round(still_h, 3) or None, t_gut=_iso(jetzt) if ist is not None else alt.get('t_gut') if kurz else None)
    if isinstance(alt.get('hyg'), dict):
        r['hyg'] = dict(alt['hyg'])
    return r


def hyg_stunden(d):
    """so viele Stunden darf der Lauf am Tag heizen: das Anderthalbfache dessen, was dieser Speicher von unten an braucht, mindestens HYG_H_TAG"""
    c = d['hygiene']['c'] + HYG_UEBER_K; kw = waerme_kw(d, d['kw_alle'], 2, cop_bei(d, 60.0))
    if HYG_SICHER and not d['fuehler']:   # hier ist er erst nach der vorsichtigen Rechnung fertig: so lange muss er duerfen
        s = waerme_sicher(d, d['kw_alle'] if d['messung'] else None, cop_bei(d, 60.0)); kw = max(0.3 * s, s - sum(schaetzung(d)) / 24.0 - d['ua'] * (60.0 - RAUM_C))
    return max(HYG_H_TAG, 1.5 * (max(0.0, c - untergrenze(d['eigen_c'], d['eigen_k'])) * d['c_k'] / kw + d['hygiene']['halten_min'] / 60.0))


def steht_auf_an(d, Z):
    """ist sein Kontakt zu, oder meldet er die Betriebsart, in der der Lauf gegen Legionellen heizt (die letzte Stufe)? True | False | None (niemand weiss es)"""
    if d['kontakte']:
        return all((Z.get(e) or {}).get('state') == 'on' for e in d['kontakte'])
    ba = d.get('betriebsart') if HYG_PAUSE else None; ist = (Z.get(ba[0]) or {}).get('state') if ba and ba[1] else None
    return None if ist in (None, 'unknown', 'unavailable') else ist == ba[1][-1]


def heizt_er(d, Z, kw):
    """sieht man, dass er gerade heizt? True | False | None (niemand weiss es). kw: strom(). Der gemessene Strom, sonst der Kontakt oder die Betriebsart (HYG_PAUSE_V1)."""
    if kw is not None:
        return kw >= AN_ANTEIL * d['kw']
    return steht_auf_an(d, Z) if d['kontakte'] or not d['messung'] else False


# HYG_PAUSE_V1 (01.01.2027, frischer Blick 22): ohne Temperaturfuehler zaehlte nur, was in genau dem Augenblick heizte, und jede Heizpause setzte die heisse Zeit auf null. Der Lauf galt nie als
# geschafft, und das Wasser blieb rund um die Uhr ueber 60 Grad. Jetzt zaehlt wie im Plan jede Minute, in der das Wasser nach der Rechnung heiss genug ist, sobald Strom, Kontakt oder Betriebsart
# einmal gezeigt haben, dass der Lauf heizt. Rueckweg: HYG_PAUSE = False
HYG_PAUSE = True
# HYG_SICHER_V1 (01.01.2027, zweiter Leser): was ohne Fuehler als geschafft gilt, rechnet eine zweite, vorsichtige Temperatur mit (t_sicher). Hoert das Geraet bei 55 Grad von selbst auf, sperrt der Versorger
# oder geht der Kontakt wieder auf, galt der Lauf sonst als geschafft. Ob ein Geraet ohne Strommesser wirklich heizt, weiss trotzdem niemand, darum sagt die Seite dann: die Temperatur ist nicht
# gemessen. Rueckweg: HYG_SICHER = False
HYG_SICHER = True
HYG_NAH_K = 4.0            # schaltet das Geraet im Lauf selbst ab, war es fertig, wenn die Rechnung hoechstens so weit darunter liegt


def hygiene_stand(d, hyg, jetzt, R=None, std=None, u=0, an=None, T=None, steht=False):
    """HYGIENE_V1: was der Merker ueber den Lauf gegen Legionellen weiss -> neu. R = [(Zeit, C)] des Fuehlers seit hyg['gelesen'] (None: kein Fuehler oder nicht lesbar).
    Ohne Fuehler: u = was seit dem letzten Plan galt, std = Stunden seitdem, an = war der Kontakt oder Strom da (None: niemand weiss es), T = gerechnete Temperatur, steht = er duerfte und nimmt keinen Strom.
    {seit, zuletzt, wie ('gemessen' | 'ohne Temperatur'), minuten, heiss_min, gelesen, tag, tag_h, lang}. Nie erledigt, wenn niemand sieht, dass es heizt: am Fuehler, sonst am Strom, am Kontakt oder an der Betriebsart. Rein."""
    r = dict(hyg or {}); hy = d['hygiene']
    if not hy:
        return r
    r.setdefault('seit', _iso(jetzt)); tag = jetzt.date().isoformat()
    if r.get('tag') != tag:
        r.update(tag=tag, tag_h=0.0, lang=0.0); r.pop('tag_s', None)
    if an is not False and (u == 2 or u == 1 and d['weg'] == 'sperren' and r.get('faellig')):   # nur, was wirklich heizt
        r['tag_h'] = round((r.get('tag_h') or 0.0) + min(std or 0.0, LUECKE_H), 3)
    if steht and u == 2 and not d['fuehler']:   # eigene Grenze zu tief, oder die Rechnung liegt daneben: auch das hoert nach hyg_stunden fuer heute auf und wird gemeldet
        r['tag_s'] = round((r.get('tag_s') or 0.0) + min(std or 0.0, LUECKE_H), 3)
    if d['fuehler']:
        if R is not None:
            f, lang, jetzt_an = heiss_am_stueck(R, hy['c'], hy['halten_min'], jetzt)
            r.update(heiss_min=round(jetzt_an, 1), lang=round(max(r.get('lang') or 0.0, lang), 1))
            if f is not None and (_zeit(r.get('zuletzt')) is None or f > _zeit(r['zuletzt'])):
                r.update(zuletzt=_iso(f), wie='gemessen', minuten=int(lang), tag_h=0.0)
            if jetzt_an <= 0:
                r['gelesen'] = _iso(jetzt)   # hier faengt nichts Heisses an: davor muss niemand mehr lesen
        return r
    heiss = T is not None and T >= hy['c']; lief = u == 2 and an is True
    if HYG_PAUSE:   # HYG_PAUSE_V1
        lief = lief or r.get('lief') is True and (u == 2 or heiss); r['lief'] = lief
    if std is not None and std <= LUECKE_H and lief and heiss:
        r['heiss_min'] = round((r.get('heiss_min') or 0.0) + 60.0 * std, 1)
        if r['heiss_min'] >= hy['halten_min']:
            r.update(zuletzt=_iso(jetzt), wie='ohne Temperatur', minuten=int(r['heiss_min']), heiss_min=0.0, tag_h=0.0); r.pop('lief', None); r.pop('tag_s', None)
    elif u != 2 or HYG_PAUSE and not heiss:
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
        T -= ((0.0 if s.get('weg') else zapf[s['ab'].hour] * s['h']) + d['ua'] * (T - RAUM_C) * s['h']) / d['c_k']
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
            d = einsetzen(d, Z); zapf, quelle = verbrauch(d, alt, bool(m.get('lernen_aus'))); d['tag'] = round(sum(zapf), 1)
            fort = weg is not None and weg['von'] <= jetzt < weg['bis']; stellt = (scharf is None or bool(scharf(d['stellweg']))) and darf_sperren(d)
            d = dict(d, ruht=bool(d.get('ruht') and (stellt or zeigen)))   # wen die App nicht stellt, den schaltet in der Abwesenheit auch niemand aus
            neu = fortschreiben(d, alt, Z, jetzt, zapf, fort); st = _zeit(alt.get('stand')); std = (jetzt - st).total_seconds() / 3600.0 if st is not None else None
            if d['hygiene']:
                h_ = alt.get('hyg') or {}; R = None
                if d['fuehler'] and geschichte is not None:
                    ab = _zeit(h_.get('gelesen')) or jetzt - dt.timedelta(days=d['hygiene']['alle_tage'] + 1)
                    R = geschichte(d['fuehler'], max(ab, jetzt - dt.timedelta(days=d['hygiene']['alle_tage'] + 1)))
                kw, _w = strom(d, Z); neu['hyg'] = hygiene_stand(d, h_, jetzt, R, std, alt.get('u') or 0, heizt_er(d, Z, kw), neu.get('t_sicher') if HYG_SICHER else neu['t_c'], HYG_SICHER and kw is not None and not heizt_er(d, Z, kw) and steht_auf_an(d, Z) is True)
            stumm = d['weg'] == 'heben' and bool(d['fuehler']) and neu['t_mess'] is None and not setzt_aus(d, Z, neu, jetzt)   # FUEHLER_STEHT_V1: ohne seinen Fuehler heizt die App nicht hoeher, der Treiber auch nicht
            hyg = neu.get('hyg') or {}; frist = frist_von(d, hyg, jetzt, weg)
            zu_lang = bool(frist) and max(hyg.get('tag_h') or 0.0, hyg.get('tag_s') or 0.0) >= hyg_stunden(d)
            Sd = [dict(s, weg=True) if weg is not None and weg['von'] <= max(s['ab'], jetzt) < weg['wieder'] else dict(s) for s in S]   # das laufende Viertel zaehlt ab jetzt; eigene Zeilen: unten geht der Strom dieses Geraets von S ab, fahrplan() rechnet spaeter mit dem, was es selbst vorfand
            fr = frist if frist is not None and stellt and not stumm and not zu_lang and frist < S[-1]['ab'] else None
            d = dict(d, lief=bool(stellt and alt.get('u') == 1))   # LAUF_GANZ_V1
            T0 = neu['t_sicher'] if fr is not None and hyg.get('lief') and neu.get('t_sicher') is not None else neu['t_c']   # mitten im Lauf ohne Fuehler: er geht weiter, bis auch die vorsichtige Rechnung ihn geschafft hat
            u_ = (wahl or {}).get(i_); r = planen(d, Sd, T0, neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0, immer=0 if stumm else u_)
            if lagen is not None and not stumm and darf_sperren(d) and (stellt or zeigen):
                rv = r if not any('frei' in s for s in Sd) else dict(r, eigen_eur=planen(d, [{k_: v_ for k_, v_ in s.items() if k_ != 'frei'} for s in Sd], T0, neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0, immer=r['u'])['eigen_eur'])   # der Platz am Hausanschluss steckt in der gemeinsamen Rechnung in den Grenzen des Hauses, bei allen Plaenen gleich
                lagen.append({'id': i_, 'name': d['name'], 'kw': max(d['kw'], d['kw_alle']), 'plan': rv, 'arg': (d, Sd, T0, neu['heizt'], zapf, verguetung, fr, (hyg.get('heiss_min') or 0.0) / 60.0)})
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
        gem = strom_gemessen(neu); rb = reicht_bis(d, Sd, r, zapf); voraus = [False] * n_plan
        for k, j in laeufe(r, S, n_plan):
            voraus[k:j] = [True] * (j - k)
        nur = 'der Temperaturf\u00fchler meldet sich nicht: sie h\u00e4lt ihr Warmwasser selbst' if stumm else '' if darf_sperren(d) else 'bleibt an: ohne Temperatur sperrt die App nicht'
        a_ = {'stellweg': d['stellweg'], 'name': d['name'], 'weg': d['weg'], 'wort': w(0), 'naechstes': w(1), 'grund': nur or _satz(d, S, r, n_plan), 'naechster_grund': nur or _satz(d, S[1:], {k: v[1:] if isinstance(v, list) else v for k, v in r.items()}, n_plan - 1),
              'ziel_c': [d['hygiene']['c'] + HYG_UEBER_K if x == 2 else None for x in r['u'][:2]], 't_c': T0, 't_quelle': 'gemessen' if neu['t_mess'] is not None else 'gerechnet', 'reicht_bis': None if rb is None else _iso(rb), 'kw': d['kw'],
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/warmwasser_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'warmwasser', name)


if __name__ == '__main__':
    if '--mutanten' in sys.argv:
        R = __getattr__('mutanten')(); [print('%s %s' % ('ok  ' if o else 'FEHL', n)) for n, o in R]
        print('MUTANTEN: %d von %d' % (sum(o for _, o in R), len(R))); sys.exit(not all(o for _, o in R))
    R = __getattr__('selbsttest')(); [print('FEHL %s | %s' % (n, i)) for n, o, i in R if not o]
    print('SELBSTTEST %s: %d ok, %d FEHL' % (FASSUNG, sum(o for _, o, _i in R), sum(not o for _, o, _i in R))); sys.exit(not all(o for _, o, _i in R))
