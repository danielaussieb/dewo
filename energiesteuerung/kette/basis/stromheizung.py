#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.stromheizung -- STROMHEIZUNG_PLAN_V1 (22.12.2026, BAU_2026-12-88 Teil A): wann elektrische Heizungen Strom nehmen.

Ein Geraet ist ein Ding mit geraet.waerme (Vertrag WAERME_V1, GERAET_V1 par. 8). Alle Bauarten sind dasselbe: ein Speicher mit Bedarf.
  speicher  Nachtspeicher: Inhalt = Leistung x Stunden bis voll. Der Schalter gibt das Laden frei, die Heizung hoert von selbst auf, wenn sie voll ist.
  raum      Infrarot, Konvektor, Heizluefter, Klimageraet: der Raum darf plus_k waermer werden, das haelt TAU_RAUM_H lang vor.
Rechnung (planen): dynamische Optimierung ueber die Viertel des 48-h-Plans und die Stunden danach. Strom kommt zuerst aus dem Ueberschuss, der sonst eingespeist
wuerde (kostet die Verguetung), dann aus dem Netz (kostet den Preis des Viertels). Dazu Verlust des Speichers, Startkosten und eine Strafe je fehlender kWh Waerme.
Bedarf je Grad: ohne Messung aus der Leistung (Annahmen unten), mit Leistungsmessung aus dem gemessenen Verbrauch der letzten Tage (lernen).
Der Merker ~/verteiler/stromheizung.json traegt je Geraet Inhalt und Tagessummen; geschrieben nur im echten Lauf.
Leser: Verteiler (vt_09: Wort und Last), grundlast.py (abzug). Standardbibliothek, kein Netz.
Aufruf: python3 -B basis/stromheizung.py --selbsttest | --mutanten"""
import datetime as dt
import json
import math
import os
import sys

FASSUNG = 'STROMHEIZUNG_V1'
MERKER_REL = os.path.join('verteiler', 'stromheizung.json')
GRENZE_C = 15.0            # Tagesmittel, ab dem nicht geheizt wird (wie waermefelder HEIZGRENZE_VORGABE_C)
NORM_C = -12.0             # Auslegungstemperatur ohne Angabe
RAUM_ANTEIL = 0.7          # Annahme ohne Messung: am Auslegungstag laeuft eine Raumheizung 70 % der Zeit
SICHER = 1.1               # Speicher: gemessener Bedarf mit 10 % Reserve, nachladen am Tag ist teuer oder gesperrt
SICHER_UNBEKANNT = 1.5     # Speicher ohne gemessenen Bedarf: vorsichtig rechnen. Zu viel freigegeben schadet nicht (die Heizung hoert selbst auf), zu wenig macht kalt
TAU_RAUM_H = 45.0          # Auskuehlzeit eines Raums ohne Messung (wie vt_01 OHNE_RAUM_V1)
VERLUST_H = 0.01           # Speicher: je Stunde geht 1 % des Inhalts verloren, ohne zu nuetzen (Annahme)
STRAFE_EUR = 2.0           # je kWh Waerme, die fehlt
VORRAT_H, VORRAT_EUR = 8.0, 0.1   # Speicher: die Waerme der naechsten 8 h soll immer drin sein (der Inhalt ist gerechnet, nicht gemessen); je kWh darunter und Stunde
START_EUR = 0.02           # je Einschalten: keine kurzen Laeufe fuer Bruchteile eines Cents
NX = 24                    # Stufen des Speicherinhalts
LERN_TAGE, LERN_MIN_TAGE, LERN_MIN_KH = 21, 4, 100.0   # Tagessummen: so viele aufheben; ab so vielen Tagen und Kelvinstunden gilt die Messung
LERN_TAG_H = 20.0          # ein Tag zaehlt, wenn so viele Stunden gemessen sind
LERN_KLEMME = (0.3, 2.5)   # gegen die Annahme aus der Leistung
LERN_LADUNG_KH = 150.0     # Speicher: mindestens so viele Kelvinstunden (rund ein halber Tag im Winter) von voll bis voll
LUECKE_H = 0.6             # aelterer Merker: Inhalt laeuft leer, der Tag zaehlt diese Zeit nicht
VOLL_ANTEIL = 0.3          # freigegeben, aber unter 30 % der Leistung gemessen (sie taktet nur noch nach): der Speicher ist voll
PROFIL_TAGE = 11           # das Lastprofil ist der Median aus 21 Tagen: so lange nach dem Einrichten steckt der Heizstrom noch darin und kommt nicht dazu
HEIZT_NICHT = ('off', 'cool', 'dry', 'fan_only')   # Zustand eines Thermostats, in dem die App nichts stellt
TOT = ('unknown', 'unavailable', 'none', '', None)


def _zahl(x):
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


# ---------------- das Geraet ----------------
def geraete(anlage):
    """-> [Geraet] in der Reihenfolge ihres Rangs. Ein Geraet mit Befund fehlt hier (der Planer meldet es an seinem Stellweg). Ohne Geraet mit waerme: []."""
    L = []
    for d in anlage.dinge():
        roh = d.get('geraet')
        if not isinstance(roh, dict):
            continue
        try:
            g = anlage.geraet(d.get('id'))
        except (KeyError, ValueError):
            continue
        if isinstance(g.get('waerme'), dict):
            L.append(lesen(d.get('id'), g))
    return sorted(L, key=lambda d: (d['rang'], str(d['id'])))


def lesen(id_, g):
    """der Block des Geraets -> die Zahlen der Rechnung. Wirft bei fehlender Leistung (KeyError, ValueError)."""
    w = g['waerme']; kw = float(w['kw']); cop = float(w.get('cop') or 1.0); art = w['bauart']
    if art not in ('speicher', 'raum') or not kw > 0 or not cop > 0:
        raise ValueError('waerme: bauart %r, kw %r' % (art, kw))
    norm = _zahl(w.get('norm_c')); norm = NORM_C if norm is None else norm
    sch = g.get('schalten') or {}
    d = {'id': id_, 'name': g.get('name') or str(id_), 'stellweg': g.get('stellweg') or 'ding_%s' % id_, 'rang': g.get('rang') if isinstance(g.get('rang'), int) else 50,
         'bauart': art, 'kw': kw, 'cop': cop, 'plus_k': float(w.get('plus_k') or 1.5), 'voll_h': float(w.get('voll_h') or 8.0), 'laden': w.get('laden') or None,
         'kontakte': [k.get('entity') for k in sch.get('kontakte') or [] if isinstance(k, dict) and k.get('entity')], 'normal_an': sch.get('normal') == 'an',
         'thermostat': sch.get('entity') if sch.get('art') == 'thermostat' else None}
    m = (g.get('leistung') or {}).get('messung')
    d['messung'] = [m] if isinstance(m, str) else [x for x in m or [] if isinstance(x, str)]
    z = g.get('ziel') or {}
    f = ((z.get('fuehler') or [{}])[0] or {}).get('entities') or []
    f = f[0] if f else None
    d['fuehler'] = f.get('entity') if isinstance(f, dict) else f
    d['soll'] = f.get('soll') if isinstance(f, dict) and f.get('soll') is not None else z.get('soll')
    if art == 'speicher':
        d['voll_kwh'] = kw * d['voll_h'] * cop   # Waerme; eine volle Ladung traegt den Auslegungstag
        d['je_k'] = d['voll_kwh'] / (24.0 * (GRENZE_C - norm))
        d['verlust_h'] = VERLUST_H
    else:
        d['je_k'] = RAUM_ANTEIL * kw * cop / (GRENZE_C - norm)
        d['voll_kwh'] = d['plus_k'] * TAU_RAUM_H * d['je_k']
        d['verlust_h'] = 1.0 / TAU_RAUM_H
    d['je_k_quelle'] = 'aus der Leistung geschaetzt'; d['sicher'] = SICHER_UNBEKANNT if art == 'speicher' else 1.0
    return d


def soll_c(d, Z):
    s = d.get('soll')
    if isinstance(s, dict):
        v = _zahl((Z.get(s.get('entity')) or {}).get('state')) if s.get('entity') else None
        return v if v is not None else _zahl(s.get('vorgabe'))
    return _zahl(s)


def strom(d, Z):
    """-> (kW jetzt, 'gemessen' | 'Schalter' | 'Thermostat' | None). None: nirgends zu erkennen, dann bleibt der Strom im gelernten Hausverbrauch."""
    if d['messung']:
        v = [_zahl((Z.get(e) or {}).get('state')) for e in d['messung']]
        if all(x is not None for x in v):
            f = [1000.0 if ((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement') == 'kW' else 1.0 for e in d['messung']]
            return max(0.0, sum(x * y for x, y in zip(v, f))) / 1000.0, 'gemessen'
        return None, None   # die Messung ist gerade tot: keine zweite Wahrheit
    if d['kontakte']:
        s = [(Z.get(e) or {}).get('state') for e in d['kontakte']]
        if any(x not in ('on', 'off') for x in s):
            return None, None
        return d['kw'] * s.count('on') / len(s), 'Schalter'
    if d['thermostat']:
        z = Z.get(d['thermostat']) or {}
        if z.get('state') == 'off':
            return 0.0, 'Thermostat'
        a = (z.get('attributes') or {}).get('hvac_action')
        if z.get('state') in TOT or not isinstance(a, str):
            return None, None
        return (d['kw'] if a in ('heating', 'preheating') else 0.0), 'Thermostat'
    return None, None


def ruht(d, Z):
    """steht das Thermostat auf aus oder auf Kuehlen? Dann stellt der Treiber nichts, und der Plan rechnet keine Waerme."""
    return bool(d['thermostat']) and (Z.get(d['thermostat']) or {}).get('state') in HEIZT_NICHT


def erkennbar(d, Z):
    """steht der Strom dieses Geraets getrennt vom Hausverbrauch? Nur dann kommt seine geplante Last in den Plan dazu (sonst zaehlte sie doppelt)."""
    if d['messung'] or d['kontakte']:
        return True
    return isinstance(((Z.get(d['thermostat']) or {}).get('attributes') or {}).get('hvac_action'), str)


# ---------------- Bedarf ----------------
def bedarf_kw(d, t_aussen, tag_c=None):
    """Waermebedarf in kW bei dieser Aussentemperatur; an Tagen ab GRENZE_C im Mittel keiner."""
    if tag_c is not None and tag_c >= GRENZE_C:
        return 0.0
    return d['je_k'] * max(0.0, GRENZE_C - t_aussen) * d['sicher']


def gelernt(d, m):
    """der gemessene Verbrauch je Kelvinstunde -> (kW Waerme je K, Text) oder None. m = Merker des Geraets.
    Raum: ganze Tage (der Thermostat holt sich immer, was er braucht). Speicher: von voll bis voll -- was dazwischen hineinging, war der Bedarf; die Tagessumme
    allein sagte nur, was wir freigegeben haben, und ein zu knapp geladener Speicher lernte zu wenig."""
    if d['bauart'] == 'speicher':
        v = [t for t in m.get('ladungen') or [] if isinstance(t, dict)]; wie = 'gemessen an %d Ladungen'
    else:
        v = [t for t in (m.get('tage') or {}).values() if isinstance(t, dict) and t.get('h', 0) >= LERN_TAG_H and t.get('kh', 0) > 0]; wie = 'gemessen an %d Tagen'
    kh = sum(t['kh'] for t in v); kwh = sum(t.get('kwh', 0.0) for t in v)
    if len(v) < LERN_MIN_TAGE or kh < LERN_MIN_KH or kwh <= 0:
        return None
    r = max(LERN_KLEMME[0], min(LERN_KLEMME[1], kwh * d['cop'] / kh / d['je_k']))
    return r * d['je_k'], wie % len(v)


# ---------------- Merker ----------------
def merker_lesen(heim):
    try:
        with open(os.path.join(heim, MERKER_REL), encoding='utf-8') as f:
            m = json.load(f)
        m = m if isinstance(m, dict) and m.get('fassung') == FASSUNG and isinstance(m.get('dinge'), dict) else {'fassung': FASSUNG, 'dinge': {}}
    except (OSError, ValueError):
        m = {'fassung': FASSUNG, 'dinge': {}}
    try:   # hat der Mensch alles Lernen angehalten, gilt die Schaetzung aus der Leistung; gemessen wird weiter
        with open(os.path.join(heim, 'verteiler', 'lern_ausnahmen.json'), encoding='utf-8') as f:
            w = json.load(f).get('werte')
        if isinstance(w, dict) and isinstance(w.get('alles'), dict) and w['alles'].get('aus'):
            m = dict(m, lernen_aus=True)
    except (OSError, ValueError, AttributeError):
        pass
    return m


def merker_schreiben(heim, m):
    p = os.path.join(heim, MERKER_REL)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.neu', 'w', encoding='utf-8') as f:
        json.dump(m, f, sort_keys=True)
    os.replace(p + '.neu', p)


def fortschreiben(d, alt, Z, t_aussen, jetzt, tag_kwh=None):
    """Inhalt und Tagessummen bis jetzt -> der neue Merker des Geraets {stand, inhalt_kwh, an, tage}. Der Raum misst sich selbst (Fuehler), der Speicher nicht.
    tag_kwh = Bedarf der naechsten 24 h laut Vorhersage: wird es tagsueber mild, laedt der Ofen weniger, als die kalte Nacht vermuten laesst (B19)."""
    alt = alt if isinstance(alt, dict) else {}
    kw, wie = strom(d, Z); n_tag = bedarf_kw(d, t_aussen); voll = False
    stand = _zeit(alt.get('stand')); x = _zahl(alt.get('inhalt_kwh'))
    std = (jetzt - stand).total_seconds() / 3600.0 if stand is not None else None
    if x is None:
        x = 0.5 * d['voll_kwh'] if d['bauart'] == 'speicher' else 0.0   # nie gesehen: ein halb voller Speicher
    tage = {k: dict(v) for k, v in (alt.get('tage') or {}).items() if isinstance(v, dict)}
    frei_vorher = alt.get('an') is True
    offen = wie == 'gemessen' or erlaubt(d['laden'], jetzt)   # ein geschlossener Schalter laedt nur, wenn der Nachtstrom frei ist
    if std is not None and std > 0:
        n = d['je_k'] * max(0.0, GRENZE_C - t_aussen) * d['sicher']
        q = (kw or 0.0) * d['cop'] if std <= LUECKE_H and offen else 0.0
        x = x * max(0.0, 1.0 - d['verlust_h'] * std) + (q - n) * std
        if wie == 'gemessen' and std <= LUECKE_H and not ruht(d, Z):
            t = tage.setdefault(jetzt.date().isoformat(), {'kwh': 0.0, 'kh': 0.0, 'h': 0.0})
            t['kwh'] = round(t['kwh'] + kw * std, 4); t['kh'] = round(t['kh'] + max(0.0, GRENZE_C - t_aussen) * std, 3); t['h'] = round(t['h'] + std, 4)
    lad = [dict(x_) for x_ in alt.get('ladungen') or [] if isinstance(x_, dict)]; seit = alt.get('seit_voll') if isinstance(alt.get('seit_voll'), dict) else None
    if seit is not None and std is not None and std > 0:
        seit = {'kwh': round(seit.get('kwh', 0.0) + kw * std, 4), 'kh': round(seit.get('kh', 0.0) + max(0.0, GRENZE_C - t_aussen) * std, 3)} if wie == 'gemessen' and std <= LUECKE_H else None
    auf = [(Z.get(e) or {}).get('state') == 'on' for e in d['kontakte']]
    frei = bool(auf) and all(auf); grenze = VOLL_ANTEIL * d['kw'] / max(1, len(d['kontakte']))   # bei mehreren Oefen: auch der letzte laedt nicht mehr
    lief = frei and wie == 'gemessen' and (kw >= grenze or alt.get('lief') is True)   # seit dieser Freigabe floss Strom
    if d['bauart'] == 'speicher' and lief and frei_vorher and kw < grenze and erlaubt(d['laden'], jetzt):
        x = max(x, min([d['voll_kwh'], 24.0 * n_tag] + ([] if tag_kwh is None else [tag_kwh])))   # sie hat geladen und nimmt nichts mehr: sie hat, was sie fuer einen Tag will. Physisch voll muss sie nicht sein (viele laden nach dem Wetter)
        if seit is None:
            seit = {'kwh': 0.0, 'kh': 0.0}
        elif seit['kh'] >= LERN_LADUNG_KH and alt.get('voll') is not True:   # eben voll geworden: eine Ladung ist abgeschlossen
            lad = (lad + [seit])[-LERN_TAGE:]; seit = {'kwh': 0.0, 'kh': 0.0}
        voll = True
    if d['bauart'] == 'raum':
        t_, s_ = None, None
        if d['thermostat']:
            a = (Z.get(d['thermostat']) or {}).get('attributes') or {}
            t_, s_ = _zahl(a.get('current_temperature')), _zahl(a.get('temperature'))
            if s_ is not None and alt.get('wort') == 'vorladen':
                s_ -= d['plus_k']   # wir haben angehoben
        elif d['fuehler']:
            t_, s_ = _zahl((Z.get(d['fuehler']) or {}).get('state')), soll_c(d, Z)
        if t_ is not None and s_ is not None:
            x = (t_ - s_) / d['plus_k'] * d['voll_kwh']
    x = max(0.0, min(d['voll_kwh'], x))
    r = {'ladungen': lad, 'seit_voll': seit, 'voll': voll, 'lief': lief} if d['bauart'] == 'speicher' and d['messung'] else {}
    return dict(r, **{'stand': jetzt.isoformat(timespec='seconds'), 'seit': alt.get('seit') or jetzt.isoformat(timespec='seconds'), 'inhalt_kwh': round(x, 3), 'an': bool(auf) and all(auf), 'tage': {k: tage[k] for k in sorted(tage)[-LERN_TAGE:]}})


# ---------------- Rechnung ----------------
def erlaubt(laden, t):
    """liegt der Zeitpunkt (Ortszeit) in einem Ladefenster? Ohne Fenster immer. Ein Fenster darf ueber Mitternacht gehen."""
    if not laden:
        return True
    m = t.hour * 60 + t.minute
    for a, b in laden:
        a_, b_ = [int(x[:2]) * 60 + int(x[3:5]) for x in (a, b)]
        if a_ == b_ or (a_ <= m < b_ if a_ < b_ else m >= a_ or m < b_):
            return True
    return False


def planen(d, S, x0, an0, verguetung, immer=None):
    """S = [{'ab', 'h', 't', 'tag_c', 'ct', 'pv'}] (pv = kWh Ueberschuss im Schritt) -> {'an': [bool], 'kwh': [Strom], 'fehlt_kwh', 'eur', 'inhalt': [am Anfang]}.
    immer: statt der Rechnung eine feste Regel (fuer Geraete, die die App nicht schaltet): True = laden, wann es geht, False = nur halten. Rein."""
    voll, cop = d['voll_kwh'], d['cop']; spe = d['bauart'] == 'speicher'; dx = voll / NX
    N = [bedarf_kw(d, s['t'], s.get('tag_c')) * s['h'] for s in S]
    F = [erlaubt(d['laden'], s['ab']) and (spe or n > 0.0) for s, n in zip(S, N)]   # ein Raum wird nur an Heiztagen angehoben, auch nicht mit geschenkter Sonne

    R = [min(voll / 3.0, VORRAT_H * n / s['h']) if spe else 0.0 for s, n in zip(S, N)]

    def schritt(k, x, an):
        """-> (Strom kWh, neuer Inhalt, fehlende Waerme, Kosten ohne Start, Mahnung fuer zu wenig Vorrat)"""
        s, n = S[k], N[k]; mx = d['kw'] * s['h']
        if an and spe and n <= 0.0 and x >= voll - 1e-9:
            e = 0.0
        elif an:
            e = min(mx, max(0.0, n + voll - x) / cop)
        else:
            e = 0.0 if spe else min(mx, max(0.0, n - x) / cop)
        y = x + e * cop - n; fehl = max(0.0, -y)
        y = min(voll, max(0.0, y)) * (1.0 - min(1.0, d['verlust_h'] * s['h']))
        sonne = min(e, s['pv'])
        return e, y, fehl, sonne * s.get('verg', verguetung) + (e - sonne) * s['ct'] / 100.0 + fehl * STRAFE_EUR, max(0.0, R[k] - y) * s['h'] * VORRAT_EUR

    if immer is None:
        ende = sum(s['ct'] for s in S) / len(S) / 100.0 / cop * 0.9 if N[-1] > 0.0 else 0.0   # was am Ende noch drin ist, spart spaeter Strom, wenn dann geheizt wird
        V = [[[-j * dx * ende] * 2 for j in range(NX + 1)]]

        def wahl(k, x, w):
            """w: die Werte nach dem Schritt je Stufe und Zustand -> ([Kosten je Zustand vorher], [einschalten je Zustand vorher])"""
            c = [None, None]
            for an in (0, 1):
                if an and not F[k]:
                    continue
                _e, y, _f, kost, vor = schritt(k, x, an)
                p = y / dx; i = min(NX - 1, int(p)); r_ = p - i
                c[an] = kost + vor + w[i][an] * (1.0 - r_) + w[i + 1][an] * r_
            u, a = [], []
            for war_ in (0, 1):
                ein = None if c[1] is None else c[1] + (0.0 if war_ else START_EUR)
                a.append(ein is not None and ein < c[0] - 1e-9)
                u.append(ein if a[-1] else c[0])
            return u, a
        for k in range(len(S) - 1, -1, -1):
            V.append([wahl(k, j * dx, V[-1])[0] for j in range(NX + 1)])
        V.reverse()   # V[k]: Wert VOR Schritt k
    x, war = max(0.0, min(voll, x0)), bool(an0)
    r = {'an': [], 'kwh': [], 'inhalt': [], 'fehlt_kwh': 0.0, 'eur': 0.0, 'pv_kwh': []}
    for k, s in enumerate(S):
        an = wahl(k, x, V[k + 1])[1][int(war)] if immer is None else bool(immer) and F[k]   # an der wirklichen Fuellung, nicht an der naechsten Stufe
        e, y, fehl, kost, _v = schritt(k, x, an)
        r['inhalt'].append(x); r['an'].append(an); r['kwh'].append(e); r['pv_kwh'].append(min(e, s['pv'])); r['fehlt_kwh'] += fehl
        r['eur'] += kost - fehl * STRAFE_EUR + (START_EUR if an and not war else 0.0)
        x, war = y, an
    return r


# ---------------- vom Plan her ----------------
def schritte(q, preis, pv, wetter, weit, ortszeit):
    """die Schritte der Rechnung: jedes Viertel des Plans, dann Stunden aus dem Weitblick. q: Beginn je Viertel (mit Zeitzone); preis ct/kWh; pv kWh Ueberschuss;
    ein Schritt darf 'verg' tragen (Euro je kWh, die seine Einspeisung braechte; 0 bei Abregelung), sonst gilt die eine Verguetung.
    wetter = Attribute des Waermeplans (zeiten, t_aussen, weit_tage); weit = tage des Weitblicks (datum, ueberschuss_h, preis_h). Wirft ohne Wetter ValueError."""
    z, t = wetter.get('zeiten'), wetter.get('t_aussen')
    if not (isinstance(z, list) and isinstance(t, list) and len(z) == len(t) and z):
        raise ValueError('keine Aussentemperatur im Waermeplan')
    T = {}
    for a, b in zip(z, t):
        a, b = _zeit(a), _zahl(b)
        if a is not None and b is not None:
            T[int(a.timestamp()) // 3600] = b
    tage = {k: _zahl(v.get('t')) for k, v in (wetter.get('weit_tage') or {}).items() if isinstance(v, dict)}
    je = {}
    for h, b in T.items():
        je.setdefault(dt.datetime.fromtimestamp(h * 3600, ortszeit).date().isoformat(), []).append(b)
    S = []; letzt = None; ct = {}
    for k, x in enumerate(q):
        l = x.astimezone(ortszeit); d_ = l.date().isoformat()
        b = T.get(int(x.timestamp()) // 3600)
        if b is None:
            b = letzt if letzt is not None else tage.get(d_)
        if b is None:
            raise ValueError('keine Aussentemperatur fuer %s' % l.strftime('%d.%m. %H Uhr'))
        letzt = b; c = float(preis[k]); ct.setdefault(l.hour, []).append(c)
        tm = tage.get(d_)
        S.append({'ab': l, 'h': 0.25, 't': b, 'tag_c': tm if tm is not None else sum(je[d_]) / len(je[d_]) if je.get(d_) else None, 'ct': c, 'pv': max(0.0, float(pv[k]))})
    mittel = sum(float(x) for x in preis) / len(preis)
    x = q[-1].astimezone(dt.timezone.utc) + dt.timedelta(minutes=15)   # in UTC weiterzaehlen: Ortszeit plus eine Stunde springt in der Umstellnacht
    while x.astimezone(ortszeit).minute:
        x += dt.timedelta(minutes=15)
    for w in weit or []:
        tm = tage.get(w.get('datum'))
        if tm is None:
            continue
        while x.astimezone(ortszeit).date().isoformat() == w['datum']:   # der Tag der Zeitumstellung hat 23 oder 25 Stunden
            l = x.astimezone(ortszeit)
            u, p = _zahl((w.get('ueberschuss_h') or [None] * 24)[l.hour]), _zahl((w.get('preis_h') or [None] * 24)[l.hour])
            S.append({'ab': l, 'h': 1.0, 't': tm, 'tag_c': tm, 'ct': p if p is not None else sum(ct[l.hour]) / len(ct[l.hour]) if ct.get(l.hour) else mittel, 'pv': max(0.0, u or 0.0)})
            x += dt.timedelta(hours=1)
    return S


def _uhr(t):
    return t.strftime('%H:%M')


def _grund(d, S, r, n):
    """ein kurzer Satz fuer die Karte: was jetzt gilt und wann es weitergeht"""
    was = 'l\u00e4dt' if d['bauart'] == 'speicher' else 'heizt vor'
    k = next((i for i in range(n) if r['an'][i] and r['kwh'][i] > 1e-6), None)
    if k is None:
        return ('l\u00e4dt in den n\u00e4chsten zwei Tagen nicht' if d['bauart'] == 'speicher' else 'h\u00e4lt die Soll-Temperatur') + (', es ist warm genug' if not any(r['kwh'][:n]) else '')
    j = k
    while j < n and r['an'][j]:
        j += 1
    if sum(r['kwh'][k:j]) < 0.05 * d['kw']:
        return 'gleicht nur aus, was der Speicher verliert' if d['bauart'] == 'speicher' else 'h\u00e4lt die Soll-Temperatur'
    e = sum(r['kwh'][k:j]); so = sum(r['pv_kwh'][k:j]); netz = e - so
    ct = sum((a - b) * s['ct'] for a, b, s in zip(r['kwh'][k:j], r['pv_kwh'][k:j], S[k:j])) / netz if netz > 1e-6 else None
    wann = 'jetzt bis %s' % _uhr(S[j - 1]['ab'] + dt.timedelta(minutes=15)) if k == 0 else '%s%s bis %s' % (
        '' if S[k]['ab'].date() == S[0]['ab'].date() else 'morgen ' if (S[k]['ab'].date() - S[0]['ab'].date()).days == 1 else S[k]['ab'].strftime('%d.%m. '),
        _uhr(S[k]['ab']), _uhr(S[j - 1]['ab'] + dt.timedelta(minutes=15)))
    woher = 'aus Sonne' if so >= 0.9 * e else ('%d %% Sonne, sonst %.0f ct' % (round(100 * so / e), ct) if so >= 0.1 * e else 'Strom %.0f ct' % ct)
    return '%s %s (%s)' % (was, wann, woher)


def rechnen(L, Z, m, jetzt, S, verguetung, n_plan, scharf=None):
    """Alle Geraete nacheinander nach Rang; jedes sieht nur die Sonne, die das vorige uebrig laesst.
    -> ({id: {wort, naechstes, grund, inhalt_pct, kwh, last, fehler, ...}}, {id: neuer Merker}). last = kWh je Viertel des Plans oder None (nicht dazurechnen).
    scharf(stellweg) -> bool: stellt die App dieses Geraet? Sonst traegt die Last, was es von selbst tut."""
    A, M = {}, {}
    S = [dict(s) for s in S]
    for d in L:
        alt = (m.get('dinge') or {}).get(str(d['id']))
        g = None if m.get('lernen_aus') else gelernt(d, alt or {})   # vor dem Fortschreiben: der Inhalt laeuft mit demselben Bedarf leer, mit dem geplant wird
        if g:
            f = g[0] / d['je_k']   # mehr Verlust je Grad heisst beim Raum auch mehr Masse
            d = dict(d, je_k=g[0], je_k_quelle=g[1], voll_kwh=d['voll_kwh'] * (f if d['bauart'] == 'raum' else 1.0), sicher=SICHER if d['bauart'] == 'speicher' else 1.0)
        neu = fortschreiben(d, alt, Z, S[0]['t'], jetzt, sum(bedarf_kw(d, s['t']) * s['h'] for s in S[:96]))   # 96 Viertel
        x0 = neu['inhalt_kwh']; an0 = (alt or {}).get('wort') in ('gern', 'vorladen')
        ruhig = ruht(d, Z); S_ = [dict(s, t=GRENZE_C) for s in S] if ruhig else S   # aus oder auf Kuehlen: kein Bedarf
        r = planen(d, S_, x0, an0, verguetung)
        stellt = scharf is None or bool(scharf(d['stellweg']))
        rl = r if stellt else planen(d, S_, x0, an0, verguetung, immer=d['bauart'] == 'speicher')
        ein, aus = ('gern', 'aus') if d['bauart'] == 'speicher' else ('vorladen', 'frei')
        wort = ein if r['an'][0] else aus
        neu['wort'] = wort if stellt else aus
        M[str(d['id'])] = neu
        seit = _zeit(neu['seit']); zaehlt = erkennbar(d, Z) and (jetzt - seit).total_seconds() >= PROFIL_TAGE * 86400
        S1, r1 = S[1:], {k: v[1:] if isinstance(v, list) else v for k, v in r.items()}   # das naechste Viertel hat seinen eigenen Satz
        ruhe_ = 'das Thermostat heizt gerade nicht, die App stellt nichts' if ruhig else None
        A[d['id']] = {'wort': wort, 'naechstes': ein if len(r['an']) > 1 and r['an'][1] else aus, 'grund': ruhe_ or _grund(d, S, r, n_plan), 'naechster_grund': ruhe_ or _grund(d, S1, r1, n_plan - 1), 'stellweg': d['stellweg'], 'bauart': d['bauart'], 'kw': d['kw'],
                      'inhalt_pct': int(round(100.0 * x0 / d['voll_kwh'])), 'kwh_48h': round(sum(rl['kwh'][:n_plan]), 1), 'sonne_kwh_48h': round(sum(rl['pv_kwh'][:n_plan]), 1),
                      'fehlt_kwh_48h': round(rl['fehlt_kwh'], 1), 'bedarf_quelle': d['je_k_quelle'], 'kw_je_k': round(d['je_k'], 4), 'stellt': stellt, 'gezaehlt': zaehlt,
                      'last': rl['kwh'][:n_plan] if zaehlt else None}
        for s, e in zip(S, rl['pv_kwh']):
            s['pv'] = max(0.0, s['pv'] - e)
    return A, M


def abzug(anlage, Z, schon=(), heim=None, jetzt=None):
    """fuer die Grundlast: [(Name, W, wie)] je Geraet, dessen Strom getrennt steht. schon = Entities, die dort bereits abgezogen werden. Ein Nachtspeicher ohne
    Messung, der nach der Rechnung voll ist, zieht nichts mehr."""
    r = []; m = None
    for d in geraete(anlage):
        if any(e in schon for e in d['messung']):
            continue
        kw, wie = strom(d, Z)
        if kw is None:
            if d['messung'] or d['kontakte']:
                r.append((d['name'], None, 'unlesbar'))
            continue
        if wie == 'Schalter' and d['laden'] and kw > 0 and not erlaubt(d['laden'], jetzt or dt.datetime.now().astimezone()):
            kw = 0.0   # der Schalter ist zu, aber der Nachtstrom gesperrt
        if wie == 'Schalter' and d['bauart'] == 'speicher' and kw > 0 and heim:
            m = m or merker_lesen(heim)
            x = _zahl(((m['dinge'].get(str(d['id'])) or {}).get('inhalt_kwh')))
            if x is not None and x >= 0.98 * d['voll_kwh']:
                kw = 0.0
        r.append((d['name'], kw * 1000.0, wie))
    return r


# ---------------- Selbsttest ----------------
def _block(art, **w):
    g = {'name': 'x', 'rang': 1, 'schalten': {'kontakte': [{'entity': 'switch.a'}], 'normal': 'an'}, 'leistung': {}, 'waerme': dict({'bauart': art, 'kw': 3}, **w)}
    if art == 'raum':
        g['ziel'] = {'soll': 20, 'fuehler': [{'entities': [{'entity': 'sensor.t'}]}]}
    return g


def selbsttest():
    T = []

    def ck(n, c, i=''):
        T.append((n, bool(c), str(i)[:200]))
    tz = dt.timezone(dt.timedelta(hours=1)); q0 = dt.datetime(2026, 12, 22, 18, 0, tzinfo=tz)

    def achse(t=0.0, sonne=0.5, ct=lambda h: 20.0 if h < 6 else 30.0, tage=4):
        A = [(q0 + dt.timedelta(minutes=15 * i), 0.25) for i in range(192)] + [(q0 + dt.timedelta(hours=48 + i), 1.0) for i in range(24 * tage)]
        return [{'ab': x, 'h': h, 't': t, 'tag_c': t, 'ct': ct(x.hour), 'pv': sonne * 4 * h * max(0.0, math.sin((x.hour - 8) / 8.0 * math.pi)) if 8 <= x.hour < 16 else 0.0} for x, h in A]
    zd = lambda s, **a: {'state': str(s), 'attributes': a}
    sp, ra = lesen('sp', _block('speicher')), lesen('ra', _block('raum'))
    ck('Speicher: 3 kW, 8 h = 24 kWh, Bedarf am Auslegungstag = eine Ladung', abs(sp['voll_kwh'] - 24.0) < 1e-9 and abs(24.0 * sp['je_k'] * 27.0 - 24.0) < 1e-9)
    ck('Raum: 1,5 K halten 45 h lang vor', abs(ra['voll_kwh'] - 1.5 * 45.0 * 0.7 * 3 / 27.0) < 1e-9, ra['voll_kwh'])
    ck('Bedarf: Speicher mit Reserve, Raum ohne, ueber der Heizgrenze null', abs(bedarf_kw(sp, 0.0) - SICHER_UNBEKANNT * 15 * sp['je_k']) < 1e-9 and abs(bedarf_kw(ra, 0.0) - 15 * ra['je_k']) < 1e-9 and bedarf_kw(sp, 5.0, 16.0) == 0.0)
    for art, b in (('andere', {'kw': 3}), ('speicher', {'kw': 0})):
        try:
            lesen('x', _block(art, **b)); ck('%s %s wirft' % (art, b), False)
        except ValueError:
            ck('%s %s wirft' % (art, b), True)
    try:
        L = _block('speicher'); L['waerme'].pop('kw'); lesen('x', L); ck('ohne Leistung wirft', False)
    except KeyError:
        ck('ohne Leistung wirft', True)
    # Rechnung (mit gemessenem Bedarf)
    un = sp; sp = dict(sp, sicher=SICHER)
    ck('ungemessen wird vorsichtiger geladen als gemessen', sum(planen(un, achse(), 12.0, False, 0.08)['kwh']) > 1.2 * sum(planen(sp, achse(), 12.0, False, 0.08)['kwh']))
    S = achse()
    r = planen(sp, S, 12.0, False, 0.08); im = planen(sp, S, 12.0, False, 0.08, immer=True)
    ck('Speicher: keine Waerme fehlt, billiger als immer an', r['fehlt_kwh'] < 0.01 and r['eur'] < 0.8 * im['eur'], (r['fehlt_kwh'], r['eur'], im['eur']))
    ck('Speicher: laedt nie teuer (30 ct ohne Sonne)', not any(e > 0.3 and s['ct'] > 25 and s['pv'] < 0.1 for e, s in zip(r['kwh'], S)))
    viel = achse(sonne=1.2); rv = planen(sp, viel, 12.0, False, 0.08); ck('Speicher: genug Sonne traegt fast alles', sum(rv['pv_kwh']) > 0.85 * sum(rv['kwh']), (sum(rv['pv_kwh']), sum(rv['kwh'])))
    vg = [dict(s, verg=0.0 if s['ab'].hour < 12 else 0.30) for s in viel]; hv = lambda R_: sum(e for e, s in zip(R_['pv_kwh'], viel) if s['ab'].hour < 12) / sum(R_['pv_kwh'])
    ck('Verguetung je Schritt: laedt mit der Sonne, die sonst nichts braechte', hv(planen(sp, vg, 12.0, False, 0.08)) > hv(rv) + 0.1, (hv(planen(sp, vg, 12.0, False, 0.08)), hv(rv)))
    ck('Verguetung je Schritt gleich der einen: gleiche Rechnung', planen(sp, [dict(s, verg=0.08) for s in viel], 12.0, False, 0.5)['kwh'] == rv['kwh'])
    ck('Bilanz: Strom = Bedarf + Verlust + Zuwachs', abs(sum(r['kwh']) - sum(bedarf_kw(sp, s['t'], s['tag_c']) * s['h'] for s in S)) < 0.35 * sum(r['kwh']) and max(r['inhalt']) <= 24.0 + 1e-9 and min(r['inhalt']) >= 0)
    ck('Speicher: der Vorrat fuer 8 h bleibt drin', min(planen(sp, achse(sonne=0.0, ct=lambda h: 30.0), 12.0, False, 0.08)['inhalt'][8:]) > 0.8 * 8 * bedarf_kw(sp, 0.0))
    ck('Strom fuer 1,20 EUR: es wird trotzdem warm', planen(sp, achse(sonne=0.0, ct=lambda h: 120.0), 2.0, False, 0.08)['fehlt_kwh'] < 0.05)
    f = lesen('sp', _block('speicher', laden=[['22:00', '06:00']])); rf = planen(f, S, 12.0, False, 0.08)
    ck('Ladefenster: Strom nur zwischen 22 und 6 Uhr, keine Waerme fehlt', all(e == 0 or s['ab'].hour >= 22 or s['ab'].hour < 6 for e, s in zip(rf['kwh'], S)) and rf['fehlt_kwh'] < 0.01, rf['fehlt_kwh'])
    ck('Starts: hoechstens vier am Tag', sum(a and not b for a, b in zip(r['an'], [False] + r['an'][:-1])) <= 4 * 6)
    flach = achse(sonne=0.0, ct=lambda h: 30.0); rr = planen(ra, flach, 0.0, False, 0.08)
    ck('Raum, fester Preis ohne Sonne: kein Vorheizen (nur Verlust)', not any(rr['an']) and rr['fehlt_kwh'] < 0.01 and sum(rr['kwh']) > 10)
    rr = planen(ra, achse(sonne=0.0), 0.0, False, 0.08); h = planen(ra, achse(sonne=0.0), 0.0, False, 0.08, immer=False)
    ck('Raum, billige Nacht: heizt in der Nacht vor und spart', any(rr['an']) and all(s['ab'].hour < 6 for a, s in zip(rr['an'], S) if a) and rr['eur'] < h['eur'], (rr['eur'], h['eur']))
    warm = planen(ra, achse(t=20.0), 1.0, False, 0.08); wsp = planen(sp, achse(t=20.0), 12.0, False, 0.08)
    ck('Sommer: niemand heizt, auch nicht mit geschenkter Sonne', sum(warm['kwh']) == 0 and not any(warm['an']) and sum(wsp['kwh']) == 0, (sum(warm['kwh']), sum(wsp['kwh'])))
    wk = achse(t=16.0)
    for s in wk:
        if (s['ab'] - q0).total_seconds() >= 24 * 3600:
            s['t'] = s['tag_c'] = 0.0
        elif 12 <= s['ab'].hour < 16:
            s['pv'] = 1.0
    ck('warmer Tag vor der Kaelte: der Raum wird heute nicht angehoben', not any(planen(ra, wk, 0.0, False, 0.0)['an'][:96]))
    wo = achse(sonne=0.0, ct=lambda h: 25.0)
    for i, s in enumerate(wo):
        s['ct'] += 0.3 * (i % 2)   # Preise, die um Bruchteile springen
    w_ = planen(sp, wo, 12.0, False, 0.08); st_ = sum(a and not b for a, b in zip(w_['an'], [False] + w_['an'][:-1]))
    ck("springt der Preis um Bruchteile, bleibt es bei wenigen Starts", st_ <= 30, st_)
    kalt = achse(t=8.0)
    for s in kalt[192:]:
        s['t'] = s['tag_c'] = -10.0
    eng = dict(lesen('sp', _block('speicher', laden=[['00:00', '04:00']])), sicher=SICHER); k = planen(eng, kalt, 4.0, False, 0.08); kl_ = planen(eng, achse(t=8.0), 4.0, False, 0.08)
    ck('Kaelteeinbruch in zwei Tagen, enges Fenster: vorher mehr geladen als ohne ihn', k['inhalt'][190] > kl_['inhalt'][190] + 2.0, (k['inhalt'][190], kl_['inhalt'][190]))
    ck('im Winter unter Auslegung: laedt so viel wie moeglich', planen(sp, achse(t=-20.0), 24.0, True, 0.08)['fehlt_kwh'] <= planen(sp, achse(t=-20.0), 24.0, True, 0.08, immer=True)['fehlt_kwh'] + 1.0)
    # Merker
    sp = un
    j = q0; m0 = {'stand': (j - dt.timedelta(minutes=15)).isoformat(), 'inhalt_kwh': 10.0, 'an': True, 'tage': {}}
    a = fortschreiben(sp, m0, {'switch.a': zd('on')}, 0.0, j)
    ck('Inhalt: Schalter an fuellt mit der Nennleistung', abs(a['inhalt_kwh'] - (10.0 * (1 - 0.0025) + 0.75 - 0.25 * 15 * sp['je_k'] * SICHER_UNBEKANNT)) < 2e-3, a)
    a = fortschreiben(sp, m0, {'switch.a': zd('off')}, 0.0, j); ck('Inhalt: Schalter aus leert', a['inhalt_kwh'] < 10.0 and a['an'] is False)
    a = fortschreiben(sp, dict(m0, stand=(j - dt.timedelta(hours=5)).isoformat()), {'switch.a': zd('on')}, 0.0, j); ck('Luecke von 5 h: Strom nicht dazugerechnet', a['inhalt_kwh'] < 10.0, a)
    mess = _block('speicher'); mess['leistung'] = {'messung': 'sensor.w'}; me = lesen('m', mess)
    a = fortschreiben(me, dict(m0, lief=True), {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, 0.0, j); ck('freigegeben und kein Strom mehr: voll', a['inhalt_kwh'] >= 24 * 15 * sp['je_k'], a)
    S_ = [dict(s, t=0.0 if i < 24 else 12.0) for i, s in enumerate(achse())]; ml_ = dict(m0, inhalt_kwh=2.0, lief=True)   # kalte Nacht, milder Tag
    a = rechnen([me], {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, {'dinge': {'m': ml_}}, j, S_, 0.08, 192)[1]['m']; b_ = sum(bedarf_kw(me, s['t']) * 0.25 for s in S_[:96])
    ck('kein Strom mehr, aber der Tag wird mild: nur so voll wie der Bedarf der naechsten 24 h', a['voll'] and abs(a['inhalt_kwh'] - b_) < 1e-3 and b_ < 0.5 * 24 * bedarf_kw(me, 0.0), (a, b_))
    a = fortschreiben(me, m0, {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, 0.0, j); ck('freigegeben, aber noch nie geladen (Rundsteuerung kommt spaeter): nicht voll', a['inhalt_kwh'] < 10.0 and not a['voll'], a)
    a = fortschreiben(me, dict(m0, lief=True, an=False), {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, 0.0, j); ck('eben erst wieder freigegeben: nicht voll', not a['voll'], a)
    zn_ = _block('speicher', laden=[['22:00', '06:00']]); zn_['leistung'] = {'messung': 'sensor.w'}
    a = fortschreiben(lesen('m', zn_), dict(m0, lief=True), {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, 0.0, j); ck('Nachtstrom gesperrt: kein Strom heisst nicht voll', not a['voll'], a)
    sf_ = lesen('sp', _block('speicher', laden=[['22:00', '06:00']])); a = fortschreiben(sf_, m0, {'switch.a': zd('on')}, 0.0, j); ck('Schalter an ausserhalb des Ladefensters fuellt nicht', a['inhalt_kwh'] < 10.0, a)
    zo_ = _block('speicher'); zo_['schalten']['kontakte'] = [{'entity': 'switch.a'}, {'entity': 'switch.b'}]; zo_['waerme']['kw'] = 4; zo_['leistung'] = {'messung': 'sensor.w'}
    a = fortschreiben(lesen('m', zo_), dict(m0, lief=True), {'switch.a': zd('on'), 'switch.b': zd('on'), 'sensor.w': zd(1000)}, 0.0, j); ck('der kleine von zwei Oefen laedt noch: nicht voll', not a['voll'], a)
    kg_ = _block('raum'); kg_['schalten'] = {'art': 'thermostat', 'entity': 'climate.a'}; kg_['leistung'] = {'messung': 'sensor.w'}
    a = fortschreiben(lesen('k', kg_), m0, {'climate.a': zd('cool', hvac_action='cooling'), 'sensor.w': zd(500)}, 0.0, j); ck('Kuehlen ist kein Heizbedarf', a['tage'] == {}, a)
    a = fortschreiben(me, m0, {'switch.a': zd('on'), 'sensor.w': zd(2.9, unit_of_measurement='kW')}, 0.0, j)
    ck('gemessen in kW: Tag zaehlt', abs(a['tage']['2026-12-22']['kwh'] - 0.725) < 1e-6 and abs(a['tage']['2026-12-22']['h'] - 0.25) < 1e-9 and abs(a['tage']['2026-12-22']['kh'] - 3.75) < 1e-9, a)
    a = fortschreiben(ra, None, {'switch.a': zd('off'), 'sensor.t': zd(20.75)}, 0.0, j); ck('Raum: der Fuehler sagt den Inhalt (halbe Anhebung)', abs(a['inhalt_kwh'] - ra['voll_kwh'] / 2) < 1e-3, a)
    kl = _block('raum'); kl['schalten'] = {'art': 'thermostat', 'entity': 'climate.a'}; kl = lesen('k', kl)
    Zk = {'climate.a': zd('heat', temperature=21.5, current_temperature=20.75, hvac_action='heating')}
    a = fortschreiben(kl, {'wort': 'vorladen'}, Zk, 0.0, j); ck('Thermostat: die eigene Anhebung zaehlt nicht als Wunsch', abs(a['inhalt_kwh'] - kl['voll_kwh'] / 2) < 1e-3, a)
    # Lernen
    tag = lambda n, f_, h_=24.0, d_=ra: {'2026-12-%02d' % (i + 1): {'kwh': 15 * 24 * d_['je_k'] * f_, 'kh': 360.0, 'h': h_} for i in range(n)}
    g = gelernt(ra, {'tage': tag(5, 0.6)}); ck('Raum gelernt: 60 % der Annahme', g and abs(g[0] / ra['je_k'] - 0.6) < 1e-9, g)
    ck('nicht gelernt: zu wenige oder halbe Tage', gelernt(ra, {'tage': tag(3, 0.6)}) is None and gelernt(ra, {'tage': tag(8, 0.6, 12.0)}) is None and gelernt(ra, {}) is None)
    ck('gelernt mit Klemme', abs(gelernt(ra, {'tage': tag(5, 9.0)})[0] / ra['je_k'] - LERN_KLEMME[1]) < 1e-9)
    ck('Speicher: Tagessummen zaehlen nicht, nur von voll bis voll', gelernt(sp, {'tage': tag(9, 0.6, 24.0, sp)}) is None and abs(gelernt(sp, {'ladungen': list(tag(5, 1.3, 24.0, sp).values())})[0] / sp['je_k'] - 1.3) < 1e-9)
    mm, jj = {'an': True}, j   # ein Haus, das 30 % mehr braucht: jede Nacht frei bis voll
    for i in range(8 * 96):
        jj += dt.timedelta(minutes=15); voll_ = i % 96 >= 40; frei_ = i % 96 >= 20
        mm = fortschreiben(me, mm, {'switch.a': zd('on' if frei_ else 'off'), 'sensor.w': zd(0 if voll_ or not frei_ else 1.3 * 15 * 24 * sp['je_k'] / 5.0 * 1000.0)}, 0.0, jj)
    g = gelernt(me, mm); ck('Speicher lernt aus dem Lauf: 30 % mehr', g and abs(g[0] / sp['je_k'] - 1.3) < 0.02, (g and g[0] / sp['je_k'], mm.get('ladungen')))
    # Strom und Grundlast
    ck('Strom: gemessen vor Schalter, tote Messung ist keine Null', strom(me, {'switch.a': zd('on'), 'sensor.w': zd(500)}) == (0.5, 'gemessen') and strom(me, {'switch.a': zd('on'), 'sensor.w': zd('unavailable')}) == (None, None))
    ck('Strom: Schalter, Thermostat', strom(sp, {'switch.a': zd('on')}) == (3.0, 'Schalter') and strom(kl, Zk) == (3.0, 'Thermostat') and strom(kl, {'climate.a': zd('heat')}) == (None, None)
       and strom(kl, {'climate.a': zd('off')}) == (0.0, 'Thermostat'))
    ck('erkennbar: Thermostat ohne hvac_action nicht', erkennbar(kl, Zk) and not erkennbar(kl, {'climate.a': zd('heat')}) and erkennbar(sp, {}))

    class An:
        def __init__(s, **b): s.b = b
        def dinge(s): return [{'id': k, 'geraet': v} for k, v in s.b.items()] + [{'id': 'ohne'}]
        def geraet(s, i):
            if i == 'krumm': raise ValueError('krumm')
            return s.b[i]
    zwei = _block('speicher'); zwei['rang'] = 9; zwei['name'] = 'zwei'
    an = An(a=zwei, b=_block('raum'), krumm=_block('raum'), c={'name': 'Luefter', 'rang': 0})
    ck('geraete: nach Rang, ohne Befund und ohne waerme', [d['id'] for d in geraete(an)] == ['b', 'a'] and geraete(An()) == [])
    ck('Grundlast: Schalter mit Nennleistung', [(n, w) for n, w, _ in abzug(an, {'switch.a': zd('on')})] == [('x', 3000.0), ('zwei', 3000.0)])
    ck('Grundlast: Schalter zu, Nachtstrom gesperrt: nichts abziehen', abzug(An(a=_block('speicher', laden=[['22:00', '06:00']])), {'switch.a': zd('on')}, (), None, j)[0][1] == 0.0 and abzug(An(a=_block('speicher', laden=[['22:00', '06:00']])), {'switch.a': zd('on')}, (), None, j.replace(hour=23))[0][1] == 3000.0)
    ck('Grundlast: unlesbar ist None, schon Abgezogenes nicht doppelt', abzug(An(a=zwei), {}) == [('zwei', None, 'unlesbar')] and abzug(An(a=mess), {'sensor.w': zd(5)}, ('sensor.w',)) == [])
    # rechnen
    Z = {'switch.a': zd('on'), 'sensor.t': zd(20.0)}
    alt_ = {'dinge': {k_: {'seit': (j - dt.timedelta(days=30)).isoformat()} for k_ in ('a', 'b', 'k')}}
    A, M = rechnen(geraete(an), Z, alt_, j, S, 0.08, 192)
    ck('rechnen: Worte, Last je Viertel, Merker', set(A) == {'a', 'b'} == set(M) and A['a']['wort'] in ('gern', 'aus') and A['b']['wort'] in ('vorladen', 'frei') and len(A['a']['last']) == 192, A['a']['wort'])
    so = [sum(x) for x in zip(*(planen(d, S, 0, False, 0.08)['pv_kwh'] for d in geraete(an)))]
    ck('rechnen: zusammen nie mehr Sonne als da ist', A['a']['sonne_kwh_48h'] + A['b']['sonne_kwh_48h'] <= sum(s['pv'] for s in S[:192]) + 0.11 and max(so) > 0)
    A2, M2 = rechnen(geraete(an), Z, alt_, j, S, 0.08, 192, lambda s: False)
    ck('nicht gestellt: die Last ist das, was sie von selbst tun', A2['a']['last'][0] > 0 and not A2['a']['stellt'] and M2['a']['wort'] == 'aus' and abs(sum(A2['a']['last']) - sum(A['a']['last'])) > 0)
    Ax, _ = rechnen([kl], {'climate.a': zd('heat', temperature=20, current_temperature=20)}, alt_, j, S, 0.08, 192); ck('ohne erkennbaren Strom keine Last', Ax['k']['last'] is None and not Ax['k']['gezaehlt'])
    An_, _ = rechnen(geraete(an), Z, {}, j, S, 0.08, 192); ck('frisch eingerichtet: der Strom steckt noch im Lastprofil und kommt nicht dazu', An_['a']['last'] is None and not An_['a']['gezaehlt'] and An_['a']['kwh_48h'] > 5)
    for zu_ in ('off', 'cool'):
        Ao, _ = rechnen([kl], {'climate.a': zd(zu_, temperature=20, current_temperature=20, hvac_action='idle')}, alt_, j, S, 0.08, 192)
        ck('Thermostat auf %s: keine Last, kein Vorheizen, der Satz sagt es' % zu_, sum(Ao['k']['last']) == 0 and Ao['k']['wort'] == 'frei' and 'heizt gerade nicht' in Ao['k']['grund'], Ao['k'].get('kwh_48h'))
    ck('das naechste Viertel hat seinen eigenen Satz', A['a']['naechster_grund'] and M2['a']['wort'] == 'aus')
    glatt_ = [dict(s, ct=25.0, pv=0.0, t=0.0, tag_c=0.0) for s in S]; ck('laeuft es schon, kostet Weiterlaufen keinen Start', planen(sp, glatt_, 7.0, True, 0.08)['eur'] <= planen(sp, glatt_, 7.0, False, 0.08)['eur'] - 0.5 * START_EUR)
    tg_ = {'dinge': {'ra': {'stand': (j - dt.timedelta(minutes=15)).isoformat(), 'tage': tag(5, 2.0), 'seit': alt_['dinge']['a']['seit']}}}
    Ar, Mr = rechnen([ra], {'switch.a': zd('off'), 'sensor.t': zd(21.5)}, tg_, j, S, 0.08, 192); ck('Raum mit doppeltem Verlust speichert auch doppelt so viel', abs(Mr['ra']['inhalt_kwh'] - 2.0 * ra['voll_kwh']) < 1e-2, Mr['ra']['inhalt_kwh'])
    Aa, Ma = rechnen([ra], {'switch.a': zd('off'), 'sensor.t': zd(21.5)}, dict(tg_, lernen_aus=True), j, S, 0.08, 192); ck('Lernen angehalten: es gilt die Schaetzung, gemessen wird weiter', Aa['ra']['bedarf_quelle'] == ra['je_k_quelle'] != Ar['ra']['bedarf_quelle'] and Ma['ra']['tage'], Aa['ra']['bedarf_quelle'])
    lg_ = {'dinge': {'m': {'stand': (j - dt.timedelta(minutes=15)).isoformat(), 'ladungen': list(tag(5, 1.0, 24.0, sp).values()), 'inhalt_kwh': 10.0, 'an': False}}}
    _, Ml = rechnen([me], {'switch.a': zd('off'), 'sensor.w': zd(0)}, lg_, j, S, 0.08, 192)
    ck('Speicher mit gemessenem Bedarf laeuft mit 10 % Reserve leer', abs(Ml['m']['inhalt_kwh'] - (10.0 * 0.9975 - 0.25 * 15 * sp['je_k'] * SICHER)) < 2e-3, Ml['m']['inhalt_kwh'])
    ck('Grund nennt Uhrzeit und Herkunft', 'bis' in A['a']['grund'] and ('ct' in A['a']['grund'] or 'Sonne' in A['a']['grund']), A['a']['grund'].encode('ascii', 'replace'))
    ck('Fenster ueber Mitternacht', erlaubt([['22:00', '06:00']], q0.replace(hour=23)) and erlaubt([['22:00', '06:00']], q0.replace(hour=5)) and not erlaubt([['22:00', '06:00']], q0.replace(hour=6)) and erlaubt(None, q0))
    # Schritte
    q = [q0 + dt.timedelta(minutes=15 * i) for i in range(192)]
    we = {'zeiten': [(q0 + dt.timedelta(hours=i)).isoformat() for i in range(46)], 't_aussen': [1.0] * 46, 'weit_tage': {'2026-12-24': {'t': 3.0}, '2026-12-25': {'t': -5.0}}}
    s_ = schritte(q, [30.0] * 192, [0.0] * 191 + [-1.0], we, [{'datum': '2026-12-24', 'ueberschuss_h': [0.0] * 24, 'preis_h': [22.0] * 24}, {'datum': '2026-12-25', 'ueberschuss_h': [2.0] * 24, 'preis_h': [None] * 24}], tz)
    ck('Schritte: 192 Viertel, Rest vom 24. und der 25. in Stunden, lueckenlos', len(s_) == 192 + 6 + 24 and all(b['ab'] - a['ab'] == dt.timedelta(hours=a['h']) for a, b in zip(s_, s_[1:])), len(s_))
    ck('Schritte: Werte', s_[191]['pv'] == 0.0 and s_[190]['t'] == 1.0 and s_[192]['ct'] == 22.0 and s_[-1]['ct'] == 30.0 and s_[-1]['t'] == -5.0 and s_[-1]['pv'] == 2.0)
    from zoneinfo import ZoneInfo
    try:
        be_ = ZoneInfo('Europe/Berlin')
    except Exception:
        be_ = None   # ohne Zeitzonen-Daten faellt nur diese Probe aus
    if be_:
        u0 = dt.datetime(2026, 10, 23, 0, 0, tzinfo=be_); qu = [(u0.astimezone(dt.timezone.utc) + dt.timedelta(minutes=15 * i)).astimezone(be_) for i in range(192)]
        wu = {'zeiten': [x_.isoformat() for x_ in qu[::4]], 't_aussen': [5.0] * 48, 'weit_tage': {'2026-10-%02d' % d_: {'t': 5.0} for d_ in (25, 26, 27)}}
        su = schritte(qu, [30.0] * 192, [0.0] * 192, wu, [{'datum': '2026-10-%02d' % d_} for d_ in (25, 26, 27)], be_)
        ck('Zeitumstellung: 25 Stunden am 25.10., danach geht es weiter', len(su) == 192 + 25 + 24 + 24, len(su))
    try:
        schritte(q, [30.0] * 192, [0.0] * 192, {'zeiten': []}, [], tz); ck('ohne Wetter wirft', False)
    except ValueError:
        ck('ohne Wetter wirft', True)
    import tempfile
    with tempfile.TemporaryDirectory() as h_:
        merker_schreiben(h_, {'fassung': FASSUNG, 'dinge': M}); ck('Merker: geschrieben und gelesen', merker_lesen(h_)['dinge'] == M and os.listdir(os.path.join(h_, 'verteiler')) == ['stromheizung.json'])
        for w_, soll_ in (({'alles': {'aus': {'um': 'x'}}}, True), ({'akku': {'aus': {'um': 'x'}}}, None), ('x', None)):
            open(os.path.join(h_, 'verteiler', 'lern_ausnahmen.json'), 'w').write(json.dumps({'werte': w_})); ck('Lernen angehalten: %s' % w_, merker_lesen(h_).get('lernen_aus') is soll_)
        os.remove(os.path.join(h_, 'verteiler', 'lern_ausnahmen.json'))
        open(os.path.join(h_, MERKER_REL), 'w').write('{'); ck('Merker kaputt: leer', merker_lesen(h_)['dinge'] == {})
        merker_schreiben(h_, {'fassung': FASSUNG, 'dinge': {'a': {'inhalt_kwh': 24.0}}}); ck('Grundlast: voller Nachtspeicher ohne Messung zieht nichts', abzug(An(a=zwei), {'switch.a': zd('on')}, (), h_)[0][1] == 0.0)
    return T


MUTANTEN = (   # (Name, alt, neu): jeder muss den Selbsttest rot machen
    ('Verguetung vergessen', "sonne * s.get('verg', verguetung) + (e - sonne)", 'sonne * s["ct"] / 100.0 + (e - sonne)'),
    ('Verguetung je Schritt egal', "s.get('verg', verguetung) + (e", 'verguetung + (e'),
    ('Anhalten ohne Wirkung', "None if m.get('lernen_aus') else gelernt(d, alt or {})", 'gelernt(d, alt or {})'),
    ('Fenster egal', "F = [erlaubt(d['laden'], s['ab']) and", 'F = [True and'),
    ('Raum im Sommer', '(spe or n > 0.0)', 'True'),
    ('Strafe weg', 'fehl * STRAFE_EUR, max', 'fehl * 0.0, max'),
    ('Vorrat weg', 'VORRAT_H, VORRAT_EUR = 8.0', 'VORRAT_H, VORRAT_EUR = 0.0'),
    ('Startkosten weg', 'START_EUR = 0.02', 'START_EUR = 0.0'),
    ('Verlust umgekehrt', "(1.0 - min(1.0, d['verlust_h'] * s['h']))", "(1.0 + min(1.0, d['verlust_h'] * s['h']))"),
    ('Voll-Erkennung weg', "x = max(x, min([d['voll_kwh'], 24.0 * n_tag] + ([] if tag_kwh is None else [tag_kwh])))", 'pass'),
    ('Milder Tag zaehlt nicht', '[] if tag_kwh is None else [tag_kwh]', '[]'),
    ('kW als W', "[1000.0 if", "[1.0 if"),
    ('tote Messung faellt auf Schalter', 'return None, None   # die Messung', 'pass   # die Messung'),
    ('Luecke egal', 'if std <= LUECKE_H and offen', 'if True and offen'),
    ('Anhebung als Wunsch', "s_ -= d['plus_k']", 's_ -= 0.0'),
    ('halbe Tage lernen', "t.get('h', 0) >= LERN_TAG_H", 'True'),
    ('Klemme weg', 'r = max(LERN_KLEMME[0], min(LERN_KLEMME[1], ', 'r = max(0.0, min(99.0, '),
    ('Sonne doppelt vergeben', "s['pv'] = max(0.0, s['pv'] - e)", 'pass'),
    ('ungestellt wie gestellt', 'rl = r if stellt else', 'rl = r if True else'),
    ('Last ohne Beleg', 'if zaehlt else None}', 'if True else None}'),
    ('Rang egal', "key=lambda d: (d['rang'], str(d['id']))", "key=lambda d: str(d['id'])"),
    ('Grundlast doppelt', "if any(e in schon for e in d['messung']):", 'if False:'),
    ('voller Speicher zieht weiter', ">= 0.98 * d['voll_kwh']", ">= 9.0 * d['voll_kwh']"),
    ('Weitblick faellt weg', "'pv': max(0.0, u or 0.0)", "'pv': 0.0"),
    ('nie geladen gilt als voll', "lief = frei and wie == 'gemessen' and (kw >= grenze or", "lief = frei and wie == 'gemessen' and (True or"),
    ('eben freigegeben gilt als voll', 'lief and frei_vorher and kw', 'lief and kw'),
    ('Voll ausserhalb des Fensters', "kw < grenze and erlaubt(d['laden'], jetzt):", 'kw < grenze:'),
    ('fuellt ausserhalb des Fensters', "offen = wie == 'gemessen' or erlaubt(d['laden'], jetzt)", 'offen = True'),
    ('Kuehlen als Heizen', "and not ruht(d, Z):", 'and True:'),
    ('Last trotz Thermostat aus', 'if ruhig else S ', 'if False else S '),
    ('gleich mitgezaehlt', '>= PROFIL_TAGE * 86400', '>= 0'),
    ('Wort trotz nicht gestellt', "neu['wort'] = wort if stellt else aus", "neu['wort'] = ein"),
    ('gemessener Bedarf ohne Reserve', "sicher=SICHER if d['bauart']", "sicher=1.0 if d['bauart']"),
    ('Raum-Masse nicht mitskaliert', "voll_kwh=d['voll_kwh'] * (f if", "voll_kwh=d['voll_kwh'] * (1.0 if"),
    ('ein Ofen genuegt', "/ max(1, len(d['kontakte']))", '/ 1'),
    ('Grundlast im Sperrfenster', 'and not erlaubt(d[\'laden\'], jetzt or', 'and not (True or'),
    ('Startzustand egal', 'war = max(0.0, min(voll, x0)), bool(an0)', 'war = max(0.0, min(voll, x0)), False'),
    ('Reserve weg', 'SICHER_UNBEKANNT if art', '1.0 if art'),
    ('Tagessumme als Bedarf', "if d['bauart'] == 'speicher':\n        v = ", "if False:\n        v = "),
    ('Ladung nie abgeschlossen', "elif seit['kh'] >= LERN_LADUNG_KH and", 'elif False and'),
    ('ohne Wetter weiter', "raise ValueError('keine Aussentemperatur im Waermeplan')", "return []"),
)


def mutanten():
    import subprocess
    import tempfile
    q = open(os.path.abspath(__file__), encoding='utf-8').read(); kopf, rest = q.split('MUTANTEN = (', 1)
    aus = []
    with tempfile.TemporaryDirectory() as h:
        def lauf(t):
            p = os.path.join(h, 'stromheizung.py'); open(p, 'w', encoding='utf-8').write(t)
            return subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=300).returncode
        aus.append(('unveraendert ist gruen', lauf(q) == 0))
        for n, a, b in MUTANTEN:
            aus.append((n, kopf.count(a) == 1 and lauf(kopf.replace(a, b) + 'MUTANTEN = (' + rest) != 0))
    return aus


if __name__ == '__main__':
    if '--mutanten' in sys.argv:
        R = mutanten(); [print('%s %s' % ('ok  ' if o else 'FEHL', n)) for n, o in R]
        print('MUTANTEN: %d von %d' % (sum(o for _, o in R), len(R))); sys.exit(not all(o for _, o in R))
    R = selbsttest(); [print('FEHL %s | %s' % (n, i)) for n, o, i in R if not o]
    print('SELBSTTEST %s: %d ok, %d FEHL' % (FASSUNG, sum(o for _, o, _i in R), sum(not o for _, o, _i in R))); sys.exit(not all(o for _, o, _i in R))
