#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.zeugnis -- ZEUGNIS_V1 (22.12.2026, Nutzer 22.12. 14:14 und 14:27; BAU_2026-12-83 B, BAU_2026-12-84 Regel 11): wie gut trifft der Plan, und war er zu mutig?

Zwei Beteiligte, wie beim Heizbedarf:
  modell.py      legt je Stunde des vergangenen Tages nebeneinander, was der erste Plan des Tages erwartet hat und was die Zaehler sagen (~/modell/zeugnis.csv, KOPF_ROH).
                 Deutet nichts. Eine leere Zelle heisst: nicht messbar. 0 heisst: gibt es an diesem Haus nicht, oder es war null.
  dieses Modul   deutet, jedes Mal neu aus den Rohwerten: guete() je Groesse Fehler und Schieflage, tor() den Netz-Vergleich fuer lernregel.netz_tor().
Leser: lernkarte.py (Karte zeugnis), heizlerner.py (Tor). Stellt nichts.

Netz-Tor: gemessener Bedarf = Bezug - Einspeisung - Akkuladung + Entladung - Auto - Heizstab. Die zwei holen sich Ueberschuss, wenn er da ist; ihr Verbrauch sagt nichts
darueber, ob der Plan zu mutig war. Dagegen: Haushalt + Strom der Waermepumpe - PV-Prognose OHNE den gelernten Sonnen-Faktor. Stunden, in denen PV abgeregelt oder
Einspeisung nicht gezaehlt sein kann, zaehlen nicht (abgeregelt). Fehlt ein Zaehler, zaehlt der Tag nicht: das Tor bleibt zu, und zu ist die sichere Seite."""
import csv
import datetime as dt
import math
import os
import statistics

try:
    from basis import lernregel
except ImportError:
    import lernregel

FASSUNG = 'ZEUGNIS_V1'
ROH_REL = os.path.join('modell', 'zeugnis.csv')
PLAN = ('pv_roh', 'pv_plan', 'haus_plan', 'wp_plan', 'bezug_plan', 'einsp_plan', 'auto_plan')
IST = ('pv_ist', 'haus_ist', 'wp_ist', 'bezug_ist', 'einsp_ist', 'laden_ist', 'entladen_ist', 'auto_ist', 'stab_ist', 'zusatz_ist')   # kWh je Stunde; zusatz: Abgabe minus Laden des Zusatzakkus
# stunde: Beginn, Ortszeit mit Versatz; soc_ist: Prozent am Ende der Stunde, leer ohne Hausakku; einsp_spitze: hoechste Einspeisung der Stunde in kW (Proben alle 5 min),
# einsp_dort: wie viele der 12 Proben hoechstens BAND darunter liegen; laden_dort: dasselbe fuer das Laden des Hausakkus
KOPF_ROH = ['stunde', 'plan'] + list(PLAN) + list(IST) + ['soc_ist', 'einsp_spitze', 'einsp_dort', 'laden_dort']
TAGE_MAX = 120            # so viele Tage bleiben in der Datei
NULL_KWH = 0.2            # so nah an null gilt der Netzzaehler als null (er darf um null danebenliegen; Pruefer 22.12.: 'genau null' kippt schon bei 1 W Versatz)
VOLL_PCT = 98.0
ANSCHLAG = 0.95           # ab diesem Anteil der hoechsten Ladung der letzten GRENZ_TAGE steht der Akku am Ladeanschlag
GRENZ_TAGE = 10           # so weit zurueck gilt eine Hoechstleistung (Laden, Einspeisen): Akkus altern, Grenzen werden umgestellt
GRENZE = 0.9              # ab diesem Anteil der hoechsten Einspeisung kann eine Einspeisegrenze wirken (basis/pv_faktor.py abgeregelt)
BAND = 0.05               # so ruhig haelt ein Regler seine Grenze
SPEIST_KWH = 0.3          # so viel muss in EINER Stunde ins Netz gegangen sein, dann speist das Haus ein (ein Ueberschwinger des Reglers schafft das nicht)
UEBRIG_KWH = 0.5          # so viel Sonne sollte in der Stunde uebrig sein und nichts kam am Netz an: der Beleg fuer ein Haus ohne Einspeisung
FLACH_E = 10              # so viele von 12 Proben gleich hoch: eine Einspeisegrenze, auch wenn das Haus frueher mehr durfte
FLACH_N = 6               # laedt der Akku die halbe Stunde gleich stark, steht er an einer Grenze (eigene oder eine der App), auch wenn er frueher schneller lud
DORT_N = 2                # so viele Proben an der Obergrenze genuegen: dort begann oder endete die Abregelung (ABR_RAND_N)
STILL_KWH = 0.05          # weniger bewegt der Akku nur aus Eigenverbrauch
LUECKE_H = 2              # so viele Stunden eines Tages duerfen ungemessen sein
STUNDEN_MIN = 8           # so viele Stunden muessen nach dem Auslassen der Null-Stunden bleiben
FENSTER, FENSTER_T, TAGE_MIN = 14, 30, 5   # Guete: die juengsten 14 Tage, hoechstens 30 alt, ab 5 gibt es ein Urteil
ALT_T = 4                 # aelter: gemessen wird gerade nicht, keine Aussage
GROESSEN = {'sonne': ('pv_plan', 'pv_ist'), 'verbrauch': ('haus_plan', 'haus_ist'), 'wp': ('wp_plan', 'wp_ist'), 'netz': ('bezug_plan', 'bezug_ist')}


def _z(v):
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def roh_lesen(pf):
    """zeugnis.csv -> [Zeile]; fehlt sie oder ist sie nicht zu lesen: [], der naechste Lauf legt sie neu an."""
    try:
        with open(pf, encoding='utf-8', errors='replace', newline='') as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error):
        return []


def lesen(heim):
    """-> {JJJJ-MM-TT: [Zeile mit Zahlen oder None]}, je Stunde eine; Unlesbares faellt weg. Wirft nie."""
    return ordnen(roh_lesen(os.path.join(heim, ROH_REL)))


def ordnen(roh):
    je = {}
    for z in roh:
        s = str(z.get('stunde') or '')
        try:
            dt.datetime.fromisoformat(s)
        except ValueError:
            continue
        x = dict({k: _z(z.get(k)) for k in KOPF_ROH[2:]}, stunde=s)
        if x['pv_ist'] is None and x['pv_roh'] == 0.0:   # nachts schlaeft der Wechselrichter: nicht messbar heisst dort null (wie grundlast.py)
            x['pv_ist'] = 0.0
        je.setdefault(s[:10], {})[s] = x
    return {d: [je[d][s] for s in sorted(je[d], key=lambda s: dt.datetime.fromisoformat(s).timestamp())] for d in sorted(je)}


def _ohne_netz(z):
    """Haette in dieser Stunde Sonne ins Netz gehen muessen, und es kam nichts an? Laut Plan war genug uebrig, der Akku voll oder oben untaetig, der Netzzaehler bei null."""
    if (z['pv_roh'] or 0.0) - (z['haus_plan'] or 0.0) - (z['wp_plan'] or 0.0) <= UEBRIG_KWH or None in (z['bezug_ist'], z['einsp_ist'], z['laden_ist'], z['entladen_ist']):
        return False
    if max(z['bezug_ist'], z['einsp_ist']) > NULL_KWH or z['entladen_ist'] > STILL_KWH:
        return False
    return z['soc_ist'] >= VOLL_PCT or (z['laden_ist'] <= STILL_KWH and z['soc_ist'] >= 80.0) if z['soc_ist'] is not None else z['laden_ist'] <= STILL_KWH


def grenzen(T):
    """{Tag: Zeilen} -> {Tag: (hoechste Ladung je Stunde in kWh, hoechste Einspeisung in kW, speist dieses Haus ein)}, die Hoechstwerte aus den letzten GRENZ_TAGE samt
    diesem Tag. Eine einzelne Probe zaehlt nicht: faellt eine Last weg, schiesst der Regler ueber seine Grenze hinaus. 'Speist nicht ein' braucht einen Beleg (_ohne_netz):
    im Winter kommt auch bei voller Einspeisung wochenlang nichts. Hat das Haus frueher eingespeist, zaehlt nur der Beleg der letzten GRENZ_TAGE (umgestellt)."""
    da = lambda z: z['einsp_spitze'] if (z['einsp_dort'] or 0) >= DORT_N else None
    M = {d: tuple(max([w(z) for z in Z if w(z) is not None] or [0.0]) for w in (lambda z: z['laden_ist'], da, lambda z: z['einsp_ist'])) for d, Z in T.items()}
    ein, ohne = {d for d in M if M[d][2] >= SPEIST_KWH}, {d for d, Z in T.items() if any(_ohne_netz(z) for z in Z)}
    ab, out = lambda d: (dt.date.fromisoformat(d) - dt.timedelta(days=GRENZ_TAGE)).isoformat(), {}
    for d in M:
        W = {e for e in M if ab(d) < e <= d}
        out[d] = tuple(max(M[e][i] for e in W) for i in (0, 1)) + (bool(ein & W) or not (ohne & W if ein else ohne),)
    return out


def abgeregelt(z, g=(0.0, 0.0, True)):
    """Kann in dieser Stunde PV abgeregelt oder Einspeisung nicht gezaehlt sein? True | False | None (nicht zu sagen). g aus grenzen()."""
    if (z['pv_roh'] or 0.0) <= 0.0:
        return False
    b, e, l, o = (z[k] for k in ('bezug_ist', 'einsp_ist', 'laden_ist', 'entladen_ist'))
    if None in (b, e, l, o):
        return None
    if not g[2]:   # ein Haus ohne Einspeisung: was der Akku nicht nimmt, wird abgeregelt, auch wenn er zwischendurch abgibt
        return True
    if z['einsp_spitze'] and z['einsp_spitze'] >= GRENZE * g[1] and (z['einsp_dort'] or 0) >= DORT_N:   # Einspeisegrenze
        return True
    if e > NULL_KWH and (z['einsp_dort'] or 0) >= FLACH_E:
        return True
    if b > NULL_KWH or e > NULL_KWH or o > STILL_KWH:
        return False
    return l <= STILL_KWH or (z['soc_ist'] is not None and z['soc_ist'] >= VOLL_PCT) or l >= ANSCHLAG * g[0] or (z['laden_dort'] or 0) >= FLACH_N   # Nulleinspeisung


def tag_d(Z, g=(0.0, 0.0, True)):
    """Ein Tag -> gemessener Bedarf minus Bedarf laut Plan in kWh, oder None (Luecke). Die PV steht darin ohne ihren Lernwert; der Bedarf an Strom und Waerme steht so, wie der Plan
    ihn sah. Eine womoeglich abgeregelte Stunde faellt nur heraus, wenn die PV unter der Vorhersage blieb: sonst waere sie ein Beleg GEGEN Mehrbedarf, und der zaehlt."""
    s, n, offen = 0.0, 0, 24 - min(24, len(Z))   # Zeitumstellung: 23 Stunden sind keine Luecke mehr als 1
    for z in Z:
        x = abgeregelt(z, g)
        if x and not (z['pv_ist'] is not None and z['pv_ist'] >= z['pv_roh']):
            continue
        W = [z[k] for k in ('bezug_ist', 'einsp_ist', 'laden_ist', 'entladen_ist', 'zusatz_ist', 'auto_ist', 'stab_ist', 'haus_plan', 'wp_plan', 'pv_roh')]
        if x is None or None in W:
            offen += 1
            continue
        b, e, l, o, zu, au, st, h, w, p = W
        s += (b - e - l + o + zu - au - st) - (h + w - p)
        n += 1
    return s if offen <= LUECKE_H and n >= STUNDEN_MIN else None


def tor(T, aus=(), heute=None):
    """{Tag: Zeilen} aus lesen(), ausgenommene Tage und Urlaub -> {'offen', 'mittel' (kWh je Tag, None ohne Tag), 'n', 'letzter'}. Ohne einen gemessenen Tag seit
    REGEL['verfall_t'] ist es zu: was vor Wochen stimmte, belegt heute nichts. heute: date, ohne Angabe der juengste Tag der Datei."""
    D, letzter, g = [], None, grenzen(T)
    for d in sorted(T):
        if d in aus:
            continue
        x = tag_d(T[d], g[d])
        if x is not None:
            D.append(x)
            letzter = d
    F = D[-lernregel.TOR_N[0]:]
    frisch = letzter is not None and ((heute or dt.date.fromisoformat(max(T))) - dt.date.fromisoformat(letzter)).days <= lernregel.REGEL['verfall_t']
    return {'offen': frisch and lernregel.netz_tor(D), 'mittel': round(sum(F) / len(F), 2) if F else None, 'n': len(F), 'letzter': letzter}


def _ohne_auto(z):
    """Eine Stunde -> dieselbe mit dem Netzbezug, den das Haus ohne die Autos gehabt haette, in Plan und Messung (None: ihre Ladung ist nicht messbar). Wann ein Auto laedt,
    entscheiden evcc und der Mensch: eine ungeplante Ladung ist kein Fehler des Plans (Zweitpruefer 23.12.: zwei Ladungen in 14 Tagen machten 4,3 kWh am Tag daraus)."""
    ab = lambda b, a: None if b is None or a is None else max(0.0, b - a)
    return dict(z, bezug_plan=ab(z['bezug_plan'], z['auto_plan'] or 0.0), bezug_ist=ab(z['bezug_ist'], z['auto_ist']))


def guete(T, heute, aus=()):
    """-> {Groesse: {'fehler', 'schief' (Plan minus Messung), 'ist', 'n', 'ohne' (Fehler ohne den Lernwert, nur sonne), 'schlechter', 'ohne_auto' (nur netz: Autos sind abgezogen)}}
    in kWh je Tag. Verglichen werden je Tag dieselben Stunden; bei der Sonne ohne die Stunden, in denen sie abgeregelt sein kann."""
    ab, out, gr = (heute - dt.timedelta(days=FENSTER_T)).isoformat(), {}, grenzen(T)
    je = {g: [] for g in GROESSEN}
    for d in sorted(T):
        if d < ab or d >= heute.isoformat() or d in aus:
            continue
        for g, (p, i) in GROESSEN.items():
            Z = [z for z in (map(_ohne_auto, T[d]) if g == 'netz' else T[d]) if z[p] is not None and z[i] is not None]
            if len(Z) < len(T[d]) - LUECKE_H or len(Z) < 23 - LUECKE_H:
                continue
            if g == 'sonne':
                Z = [z for z in Z if not abgeregelt(z, gr[d])]
            je[g].append((sum(z[p] for z in Z), sum(z[i] for z in Z), sum(z['pv_roh'] or 0.0 for z in Z) if g == 'sonne' else None))
    for g, L in je.items():
        L = L[-FENSTER:]
        if len(L) < TAGE_MIN or not any(p or i for p, i, _r in L):   # den Verbraucher gibt es hier nicht, oder er stand die ganze Zeit
            continue
        m = lambda W: sum(W) / len(W)
        o = {'fehler': round(m([abs(p - i) for p, i, _r in L]), 2), 'schief': round(m([p - i for p, i, _r in L]), 2), 'ist': round(m([i for _p, i, _r in L]), 2), 'n': len(L)}
        if g == 'sonne':
            v = [abs(p - i) - abs(r - i) for p, i, r in L]
            o.update({'ohne': round(m([abs(r - i) for _p, i, r in L]), 2), 'schlechter': len(v) >= 10 and m(v) > 2.0 * statistics.stdev(v) / math.sqrt(len(v)) and m(v) > 0.1})
        if g == 'netz':
            o['ohne_auto'] = any((z['auto_ist'] or 0.0) > 0.0 or (z['auto_plan'] or 0.0) > 0.0 for d in T if ab <= d < heute.isoformat() for z in T[d])
        out[g] = o
    return out


def karte(heim, heute, aus=()):
    """-> die Karte 'zeugnis' oder None, solange es nichts zu sagen gibt oder gerade nicht gemessen wird. Wirft nie bei krummen Dateien."""
    T = lesen(heim)
    if not T or max(T) < (heute - dt.timedelta(days=ALT_T)).isoformat():
        return None
    g = guete(T, heute, aus)
    return {'id': 'zeugnis', 'bis': max(T), 'werte': [dict(g[k], id=k) for k in GROESSEN if k in g]} if g else None


def selbsttest():
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t); print('  [FEHL] %s' % t)
    H = dt.date(2026, 6, 30)
    SONNE = [0.0] * 7 + [0.5, 1.5, 2.5, 3.0, 3.5, 3.5, 3.0, 2.5, 1.5, 0.5] + [0.0] * 7

    def stunde(d, h, pv=1.0, haus=0.4, **k):   # der Plan erwartet SONNE und 0,4 kWh Haushalt; gemessen: pv und haus als Faktor bzw. kWh, der Rest geht ins Netz
        p = SONNE[h] * pv; n = haus - p
        z = {'stunde': '%sT%02d:00:00+02:00' % (d, h), 'plan': 'x', 'pv_roh': SONNE[h], 'pv_plan': SONNE[h] * 0.9, 'haus_plan': 0.4, 'wp_plan': 0.0, 'bezug_plan': max(0, 0.4 - SONNE[h] * .9), 'einsp_plan': 0.0, 'auto_plan': 0.0,
             'pv_ist': p, 'haus_ist': haus, 'wp_ist': 0.0, 'bezug_ist': max(0.0, n), 'einsp_ist': max(0.0, -n), 'laden_ist': 0.0, 'entladen_ist': 0.0, 'auto_ist': 0.0, 'stab_ist': 0.0, 'zusatz_ist': 0.0, 'soc_ist': ''}
        z.update(k)
        return dict({'einsp_spitze': z['einsp_ist'], 'einsp_dort': 6 if z['einsp_ist'] else 0, 'laden_dort': 0}, **z)   # sechs Proben nahe am Hoechstwert: eine Stunde ohne Grenze

    def tage(n, f=lambda i, h: {}, **k):
        out = []
        for i in range(n):
            d = (H - dt.timedelta(days=n - i)).isoformat(); r = 1.0 + 0.04 * ((i * 3) % 7 - 3)
            out += [stunde(d, h, **dict(dict(k, pv=k.get('pv', 1.0) * r), **f(i, h))) for h in range(24)]
        return ordnen([{a: str(b) for a, b in z.items()} for z in out])
    ck(ordnen([{'stunde': 'x'}, {}, {'stunde': '2026-06-01T00:00:00+02:00', 'pv_ist': 'nan', 'haus_ist': '1e9'}])['2026-06-01'][0]['pv_ist'] is None, 'krumme Zeilen')
    x = tor(tage(21)); ck(x['offen'] is False and abs(x['mittel']) < 0.5 and x['n'] == 21, 'der Plan passt: Tor zu %s' % x)
    x = tor(tage(21, pv=0.7)); ck(x['offen'] is True and 4.5 < x['mittel'] < 8, 'ein Drittel weniger Sonne als gesagt: Tor auf %s' % x)
    x = tor(tage(21, haus=0.6)); ck(x['offen'] is True and 4 < x['mittel'] < 5.5, 'mehr Verbrauch als geplant: Tor auf %s' % x)
    x = tor(tage(21, haus=0.3)); ck(x['offen'] is False and x['mittel'] < -2, 'sparsames Haus: Tor zu %s' % x)
    ck(tor(tage(13, pv=0.7))['offen'] is False and tor({})['mittel'] is None, 'unter 14 Tagen bleibt es zu')
    zu = lambda i, h: {'einsp_ist': 0.0, 'pv_ist': min(0.3, SONNE[h]), 'bezug_ist': max(0.0, 0.3 - SONNE[h]), 'haus': 0.3}   # Nulleinspeisung: die Sonne wird abgeregelt, das Haus ist sparsam
    x = tor(tage(21, zu)); ck(x['offen'] is False and x['mittel'] < 0, 'abgeregelte PV sieht nicht wie Mehrbedarf aus %s' % x)
    alt = globals()['abgeregelt']
    try:
        globals()['abgeregelt'] = lambda z, m: False
        x = tor(tage(21, zu)); ck(x['offen'] is True, 'Gegenprobe: ohne Auslassen der Null-Stunden geht es auf %s' % x)
    finally:
        globals()['abgeregelt'] = alt
    x = tor(tage(21, lambda i, h: dict(zu(i, h), bezug_ist=zu(i, h)['bezug_ist'] + 0.06))); ck(x['offen'] is False, 'Netzzaehler 60 W neben null: Tor bleibt zu %s' % x)
    # Einspeisegrenze: die Vorhersage stimmt, das Haus braucht 0,08 kWh je Stunde weniger als geplant -> das Tor muss zubleiben
    def grenze(kw, mal=1.0):
        def f(i, h):
            r = 1.0 + 0.04 * ((i * 3) % 7 - 3); p = SONNE[h] * mal * r; frei = max(0.0, p - 0.32); e = min(kw, frei)
            return {'pv_roh': SONNE[h] * mal, 'haus_ist': 0.32, 'bezug_ist': max(0.0, 0.32 - p), 'einsp_ist': e, 'pv_ist': min(p, 0.32 + kw), 'einsp_spitze': e, 'einsp_dort': 12 if frei >= kw else 3}
        return f
    G_ = [(kw, mal, tor(tage(21, grenze(kw, mal)))) for kw, mal in ((99.0, 1.0), (2.1, 1.0), (4.2, 2.0), (0.8, 1.0))]
    ck(all(x['offen'] is False and x['mittel'] < 0.3 and x['n'] == 21 for _k, _m, x in G_), 'Einspeisegrenze sieht nicht wie Mehrbedarf aus %s' % G_)
    alt, runter = (GRENZE, FLACH_E), lambda i, h: grenze(99.0 if i < 24 else 1.8)(i, h)   # abends vor sechs Tagen wurde die Grenze gesenkt: die alten Hoechstwerte gelten noch
    x = tor(tage(30, runter)); ck(x['offen'] is False, 'Einspeisegrenze gesenkt: die flache Einspeisung zeigt sie %s' % x)
    try:
        globals()['FLACH_E'] = 99
        y = tor(tage(30, runter)); ck(y['mittel'] > x['mittel'] + 0.5, 'Gegenprobe: ohne den Blick auf die flache Einspeisung sieht es nach Mehrbedarf aus %s' % y)
        globals()['GRENZE'] = 9.0
        x = tor(tage(21, grenze(0.8))); ck(x['offen'] is True, 'Gegenprobe: ohne den Blick auf die Obergrenze geht es auf %s' % x)
    finally:
        globals()['GRENZE'], globals()['FLACH_E'] = alt
    x = tor(tage(21, pv=0.7)); ck(x['offen'] is True, 'ein Haus ohne Grenze, dem wirklich Sonne fehlt: das Tor geht trotzdem auf %s' % x)
    # ein Akku an seiner eigenen Grenze; einmal hat das Haus eingespeist, die Null-Stunden allein muessen es zeigen
    alt_l = lambda i, h: dict(zu(i, h), laden_ist=(3.0 if i == 0 else 1.0) if 8 <= h <= 15 else 0.0, soc_ist=50.0, **({'einsp_ist': 0.4, 'einsp_spitze': 0.5} if (i, h) == (0, 16) else {}))
    x = [tor(tage(21, lambda i, h: dict(alt_l(i, h), laden_dort=n)))['offen'] for n in (0, 12)]; ck(x == [True, False], 'der Akku lud nur einmal schneller: erst das gleichmaessige Laden zeigt die Grenze %s' % x)
    ck(tor(tage(40, alt_l))['offen'] is False and {g[0] for g in grenzen(tage(40, alt_l)).values()} == {3.0, 1.0}, 'der Akku lud frueher schneller: gemessen wird am Hoechstwert der letzten Tage')
    # Haus ohne Einspeisung, dessen Akku zwischen Wolken kurz abgibt: die abgeregelte Sonne steckt in halben Stunden
    halb = lambda i, h: dict(dict(zu(i, h), laden_ist=0.8 if 8 <= h <= 15 else 0.0, entladen_ist=0.1 if 8 <= h <= 15 else 0.0, soc_ist=60.0, einsp_ist=0.02 if h == 12 else 0.0),
                             **({'laden_ist': 0.0, 'entladen_ist': 0.0, 'soc_ist': 99.0} if h == 14 and i % 9 == 4 else {}))   # alle neun Tage wird der Akku voll: der Beleg
    X = [tor(tage(21, lambda i, h: dict(halb(i, h), **k(i, h)))) for k in (lambda i, h: {}, lambda i, h: {'einsp_spitze': 0.6, 'einsp_dort': 2} if h == 16 else {}, lambda i, h: {'soc_ist': 60.0, 'laden_ist': 0.8 if 8 <= h <= 15 else 0.0, 'entladen_ist': 0.1})]
    ck([x['offen'] for x in X] == [False, False, True], 'Nulleinspeisung mit Akku und Wolken: Tor bleibt zu, auch wenn der Regler ueberschiesst; Gegenprobe: ohne eine Stunde mit vollem Akku fehlt der Beleg, es geht auf %s' % X)
    x = tor(tage(40, lambda i, h: dict(halb(i, h), **({'einsp_ist': 0.6, 'einsp_spitze': 0.8, 'einsp_dort': 4} if h == 16 and i < 8 else {})))); ck(x['offen'] is False, 'von voller auf Nulleinspeisung umgestellt: spaetestens nach zehn Tagen zaehlt der neue Beleg %s' % x)
    # der Regler der Einspeisegrenze schiesst einmal ueber, wenn eine Last wegfaellt: eine Probe ist kein Hoechstwert
    spitz = lambda n: lambda i, h: dict(dict(grenze(2.1)(i, h), einsp_dort=8 if SONNE[h] else 0), **({'einsp_spitze': 3.2, 'einsp_dort': n} if h == 12 and i % 5 == 0 else {}))
    x = [tor(tage(21, spitz(n)))['offen'] for n in (1, 2)]; ck(x == [False, True], 'Einspeisegrenze: ein Ueberschwinger verdeckt sie nicht %s' % x)
    x = tor(tage(60, lambda i, h: {} if i < 5 else {'einsp_ist': 0.0, 'einsp_spitze': 0.0, 'einsp_dort': 0, 'pv_roh': SONNE[h] * 0.1, 'pv_ist': SONNE[h] * 0.05, 'bezug_ist': 0.45 - SONNE[h] * 0.05, 'haus_ist': 0.45}))
    ck(x['offen'] is True, 'Winter ohne Einspeisung, im Herbst gab es welche: das Tor geht auf %s' % x)
    # Winterhaus mit Akku, das noch nie eingespeist hat: alles geht in den Akku, die Sonne bringt nur 60 Prozent. Kein Beleg fuer Nulleinspeisung, die Stunden zaehlen
    win = lambda i, h: {'einsp_ist': 0.0, 'pv_roh': SONNE[h] * 0.3, 'pv_plan': SONNE[h] * 0.3, 'pv_ist': SONNE[h] * 0.18, 'bezug_ist': 0.0 if SONNE[h] else 0.3, 'laden_ist': max(0.0, SONNE[h] * 0.18 - 0.3),
                        'entladen_ist': 0.1 if not SONNE[h] else 0.0, 'soc_ist': 40.0}
    T = tage(30, win); x = tor(T); ck(x['offen'] is True and guete(T, H).get('sonne', {}).get('n') == 14, 'Winter, Akku, noch nie eingespeist: das Tor geht auf, und die Sonne steht auf der Karte %s' % x)
    x = [tor(dict(T, **{d: [dict(z, bezug_ist=None) for z in T[d]] for d in sorted(T)[-n:]}))['offen'] for n in (7, 8)]; ck(x == [True, False], 'Netzzaehler weg: nach sieben Tagen ist das Tor zu %s' % x)
    ck(tor(tage(21, pv=0.7), heute=H + dt.timedelta(days=20))['offen'] is False, 'die Datei selbst ist alt: zu')
    voll = lambda i, h: dict(zu(i, h), laden_ist=2.0 if h == 9 else 1.0 if h == 10 else 0.0, soc_ist=99.0 if h >= 10 else 50.0)
    T = tage(21, voll); d = max(T)
    ck([bool(abgeregelt(z, (2.0, 0.0, True))) for z in T[d]] == [7 <= h <= 16 for h in range(24)], 'Null-Stunden: am Ladeanschlag, voll, untaetig')
    ck([abgeregelt(dict(T[d][9], **k), (4.0, 9.0, True)) for k in ({}, {'entladen_ist': 0.5}, {'einsp_ist': 0.5}, {'bezug_ist': None}, {'pv_roh': 0.0})] == [False, False, False, None, False] and abgeregelt(T[d][9], (4.0, 9.0, False)), 'laedt mit halber Kraft: zaehlt, ausser das Haus speist nie ein')
    weg = lambda feld, n: lambda i, h: {feld: ''} if h < n else {}
    ck([tor(tage(21, weg(f, n), pv=0.7))['n'] for f, n in (('bezug_ist', 2), ('bezug_ist', 3), ('stab_ist', 24), ('auto_ist', 24), ('laden_ist', 24), ('pv_ist', 24), ('haus_ist', 24))] == [21, 0, 0, 0, 0, 21, 21], 'Netz, Akku, Auto und Heizstab muessen gemessen sein, PV und Haushalt nicht')
    ck(tor(tage(21, lambda i, h: {'stab_ist': 1.5, 'bezug_ist': 1.9 - min(1.9, SONNE[h]), 'einsp_ist': max(0.0, SONNE[h] - 1.9)} if 9 <= h <= 14 else {}))['offen'] is False, 'ein Heizstab am Ueberschuss ist kein Mehrbedarf')
    T = tage(30, pv=0.7); ck(tor(T, aus=set(sorted(T)[:20]))['n'] == 10 and tor(T, aus=set(sorted(T)[:20]))['offen'] is False, 'ausgenommene Tage zaehlen nicht')
    lang = tage(1); d = max(lang); ck(tag_d(lang[d][:-1]) is not None and tag_d(lang[d][:-3]) is None, 'Tag mit 23 Stunden zaehlt, mit 21 nicht')
    G = guete(tage(21, pv=0.8), H)
    ck(set(G) == {'sonne', 'verbrauch', 'netz'} and G['sonne']['n'] == 14 and 1.5 < G['sonne']['schief'] < 3 and G['sonne']['ohne'] > G['sonne']['fehler'] and not G['sonne']['schlechter'], 'Sonne: der Lernwert hilft %s' % G)
    G = guete(tage(21), H); ck(G['sonne']['schlechter'] is False and guete(tage(21, pv=1.06), H)['sonne']['schlechter'] is True and G['verbrauch'] == {'fehler': 0.0, 'schief': 0.0, 'ist': 9.6, 'n': 14}, 'Sonne: der Lernwert schadet, aber erst mit klarem Abstand %s' % G)
    ck(guete(tage(4), H) == {} and guete(tage(21), H + dt.timedelta(days=30)) == {} and 'sonne' not in guete(tage(21, lambda i, h: {'pv_ist': ''} if 9 <= h <= 11 else {}), H), 'zu wenige, zu alte, lueckige Tage: kein Urteil')
    G = guete(tage(21, lambda i, h: {'pv_ist': ''} if not SONNE[h] else {}, pv=0.8), H); ck(G['sonne']['n'] == 14, 'der Wechselrichter schlaeft nachts: der Tag zaehlt %s' % G)
    # Autos: ein Plan, der stimmt, und zweimal laedt eins ungeplant 30 kWh; dann ein geplantes, das nicht kommt; und eins, das nur Sonne laedt
    lad = lambda i, h: {'auto_ist': 7.5, 'bezug_ist': 7.9} if i in (10, 15) and h < 4 else {}
    G = guete(tage(21, lad), H); G0 = guete(tage(21), H)
    ck(G['netz'] == dict(G0['netz'], ohne_auto=True) and G0['netz']['ohne_auto'] is False and G0['netz']['fehler'] < 0.5, 'ein ungeplant geladenes Auto ist kein Fehler des Plans %s' % G['netz'])
    G = guete(tage(21, lambda i, h: {'auto_plan': 7.5, 'bezug_plan': 7.9} if h < 4 else {}), H); ck(G['netz'] == dict(G0['netz'], ohne_auto=True), 'ein geplantes, das nicht kam, auch nicht %s' % G['netz'])
    G = guete(tage(21, lambda i, h: {'auto_ist': 2.0, 'einsp_ist': 0.5} if h == 12 else {}), H); ck(G['netz'] == dict(G0['netz'], ohne_auto=True), 'laedt es aus der Sonne, bleibt der Netzbezug null %s' % G['netz'])
    ck('netz' not in guete(tage(21, weg('auto_ist', 24)), H) and 'verbrauch' in guete(tage(21, weg('auto_ist', 24)), H), 'ein Auto, das niemand misst: der Netzbezug laesst sich nicht vergleichen')
    import tempfile
    with tempfile.TemporaryDirectory() as h_:
        ck(karte(h_, H) is None, 'ohne Datei keine Karte')
        os.makedirs(os.path.join(h_, 'modell'))
        with open(os.path.join(h_, ROH_REL), 'w', newline='') as f:
            w = csv.DictWriter(f, KOPF_ROH); w.writeheader()
            for Z in tage(21, pv=0.7).values():
                w.writerows(Z)
        k = karte(h_, H); ck(k and [x['id'] for x in k['werte']] == ['sonne', 'verbrauch', 'netz'] and k['bis'] == '2026-06-29', 'Karte %s' % k)
        ck(karte(h_, H + dt.timedelta(days=4)) is None, 'gemessen wird nicht mehr: keine Karte')
        with open(os.path.join(h_, ROH_REL), 'wb') as f:
            f.write(b'\xff\x00{')
        ck(karte(h_, H) is None, 'kaputte Datei: nichts')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
