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
GRENZE_PLANEN = True       # GRENZE_STROMHEIZUNG_V1 (Einstellung netz_max_kw): die Heizungen legen sich im Plan unter die Grenze am Hausanschluss, statt dass der Treiber sie dort abwirft. Rueckweg: False
ZUVIEL_EUR = 1.5           # je kWh ueber der Grenze: mehr als jeder uebliche Preisabstand. Fehlende Waerme kostet immer mehr (STRAFE_EUR und dies): passt es nirgends, wird trotzdem geheizt. Laeuft sie schon, zaehlt das laufende Viertel nicht: sonst schaltete jede kleine Aenderung der Vorhersage sie aus und wieder ein. Ist es wirklich zu viel, wirft der Treiber sie ab
GRENZE_FENSTER = True      # GRENZE_FENSTER_V1 (24.12.2026, Entwurf E5): wer nur nachts laden darf, bekommt unter der Grenze den Platz zuerst, wenn es sonst jemandem an Waerme fehlt. Rueckweg: False
FENSTER_BLICK_H = 24.0        # so weit schaut der Vergleich der beiden Reihenfolgen
FENSTER_TOLERANZ, FENSTER_GEWINN = 0.01, 0.05   # kWh: so viel mehr darf dem anderen fehlen (Rundung); so viel muss der Tausch insgesamt bringen
KNAPP_KWH = 1.0               # laedt ein Geraet in 24 h so viel ueber der Grenze, nennt der Satz den Hausanschluss
LAEUFT_WIRKLICH = True     # LAEUFT_WIRKLICH_V1 (24.12.2026): eine Heizung, die der Treiber an der Grenze ausgeschaltet hat, gilt im Plan nicht mehr als laufend. Rueckweg: False
NX = 24                    # Stufen des Speicherinhalts
KNAPP_H, NIE_KNAPPER = 48.0, 1.0   # FAHRPLAN_V1: so weit schaut der Vergleich, wie leer der Speicher wird; um so viele kWh mal Stunden darf ein neuer Plan ihn hoechstens knapper halten
NIE_KAELTER_KWH = 0.05     # FAHRPLAN_V1: so viel mehr Waerme darf einem Plan aus der gemeinsamen Rechnung hoechstens fehlen (Rundung)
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
         'grenze': min(GRENZE_C, GRENZE_C if _zahl((g.get('woraus') or {}).get('draussen_unter_c')) is None else float(g['woraus']['draussen_unter_c'])),   # DRAUSSEN_V1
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


def grad_echt(t):
    """NULL_AUSSETZER_V1 (28.12.2026): um 0 Grad meldet im Raum nur ein ausgefallener Fuehler -> None; sonst luede der Plan ein Haus, das er fuer eiskalt haelt, und hoebe den Thermostat an."""
    try:
        from basis import norm
    except ImportError:   # die Datei allein aufgerufen
        import norm
    return None if t is None or abs(t) < 1.0 or t < -50.0 or t > norm.hoechstens(60.0) else t   # FUEHLER_ECHT_V1: auch nach oben, wie basis/norm.py ECHT_LUFT


def fuehler_c(d, Z):
    """der Raumfuehler -> Grad oder None; ein Thermostat nennt sie nur als Zusatzangabe (FUEHLER_KLIMA_V1, wie treiber_geraet._fuehler_roh)"""
    e = d.get('fuehler'); z = Z.get(e) or {} if e else {}
    if z.get('state') in TOT:
        return None
    return grad_echt(_zahl((z.get('attributes') or {}).get('current_temperature') if e.split('.', 1)[0] in ('climate', 'water_heater') else z.get('state')))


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
            f = [{'kW': 1000.0, 'MW': 1000000.0}.get(((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement'), 1.0) for e in d['messung']]   # MESSUNG_KW_V1: auch MW
            return max(0.0, sum((abs(x) if len(v) > 1 else x) * y for x, y in zip(v, f))) / 1000.0, 'gemessen'   # mehrere sind Phasen: der Betrag, wegen der Einbaurichtung (wie wp.el_w)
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


def mittel(R, von, bis, hoch=None, laden=None):
    """SPEICHER_VERLAUF_V1: Zeitmittel eines Verlaufs [(Zeit, Zustand)] -> Zahl (an = 1, aus = 0) oder None: weniger als die halbe Zeit bekannt. Werte ueber hoch sind Messfehler; steht das laenger
    als eine Minute je Viertelstunde da, stimmt eher die eingetragene Leistung nicht: None. laden: vor dem Ladefenster (Ortszeit) floss nichts, egal wie der Schalter stand."""
    ab = von
    while laden and ab < bis and not erlaubt(laden, ab):
        ab = min(bis, ab.replace(second=0, microsecond=0) + dt.timedelta(minutes=1))
    if ab > von:
        m = mittel(R, ab, bis, hoch) if ab < bis else 0.0
        return None if m is None else m * ((bis - ab).total_seconds() / (bis - von).total_seconds())
    s = h = weg = 0.0; R = sorted(R, key=lambda x: x[0])
    for (a, w), b in zip(R, [x[0] for x in R[1:]] + [bis]):
        v = {'on': 1.0, 'off': 0.0}.get(w, _zahl(w)); d_ = (min(b, bis) - max(a, von)).total_seconds()
        if v is not None and d_ > 0 and hoch is not None and abs(v) > hoch:
            weg += d_
        elif v is not None and d_ > 0:
            s += v * d_; h += d_
    if weg * 15.0 > (bis - von).total_seconds():
        return None
    return s / h if h > 0.5 * (bis - von).total_seconds() > 0 else None


def hoechst(d, z):
    """mehr als das Doppelte seiner Leistung zeigt kein Zaehler, in der Einheit des Zaehlers"""
    return 2000.0 * d['kw'] / {'kW': 1000.0, 'MW': 1000000.0}.get((z.get('attributes') or {}).get('unit_of_measurement'), 1.0)


def strom_seither(d, Z, kw):
    """SPEICHER_VERLAUF_V1: kW im Mittel seit dem letzten Plan, aus dem Verlauf (Z[..]['mittel']); ohne ihn der Augenblickswert kw. Schaltete der Plan den Ofen eben ein und gleich
    wieder ab, zaehlte der Augenblick eine ganze Viertelstunde Ladung, und der Speicher war leer, waehrend der Plan ihn fuer gefuellt hielt."""
    e = d['messung'] or d['kontakte']; v = [_zahl((Z.get(x) or {}).get('mittel')) for x in e]
    if d['bauart'] != 'speicher' or kw is None or not v or any(x is None for x in v):
        return kw
    if not d['messung']:
        return d['kw'] * sum(v) / len(v)
    return strom(d, {x: dict(Z[x], state=y) for x, y in zip(e, v)})[0]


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
    """Waermebedarf in kW bei dieser Aussentemperatur; an Tagen ab GRENZE_C (oder der eigenen Grenze, DRAUSSEN_V1) im Mittel keiner."""
    if tag_c is not None and tag_c >= d.get('grenze', GRENZE_C):
        return 0.0
    return je_grad(d, max(0.0, GRENZE_C - t_aussen)) * d['sicher']


KALT_VORSICHT = True   # KALT_VORSICHT_V1 (01.01.2027, frischer Blick 21): ein Haus, das erst unter 13 Grad heizt, braucht bei Frost viel mehr je Grad, als es im milden Herbst zeigt. Der Ofen
# lud in der ersten Kaelte zu wenig, wurde nie mehr voll, lernte darum nichts dazu, und abends war es wochenlang kalt. Gemessenes gilt jetzt nur so weit, wie es kalt war, als gemessen
# wurde; fuer jedes Grad darunter gilt die vorsichtige Schaetzung ohne Messung. Dann wird er auch in der Kaelte voll und lernt sie. Rueckweg: KALT_VORSICHT = False
KALT_LADUNGEN = 3      # so viele der kaeltesten Ladungen sagen, was er dort braucht
KALT_ALT_K = 5.0       # eine Ladung aus der Zeit davor sagt nicht, wie kalt es war: sie zaehlt, als waeren es so viele Kelvin unter GRENZE_C gewesen


def ladungen(m):
    """die gelernten Ladungen des Merkers, jede mit Dauer 'h'. Alte ohne Dauer zaehlen als mild gemessen: wer sie wegwirft, lernt nach dem Update aus wenigen neuen, und waren die sparsam (niemand da,
    Kaminofen), wird der Ofen nie mehr voll"""
    return [t if t.get('h') else dict(t, h=t['kh'] / KALT_ALT_K) for t in m.get('ladungen') or [] if isinstance(t, dict) and t.get('kh')]


def je_grad(d, x):
    """kW Waerme, wenn es x Kelvin unter der Heizgrenze ist: je_k je Kelvin, mit 'kurve' [(x, kW)] (kalt_kurve) Stueck fuer Stueck, darueber hinaus 'steil' je Kelvin"""
    a = p = 0.0
    for b, q in d.get('kurve') or []:
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
        a, p = b, q
    return p + (d['steil'] if a else d['je_k']) * (x - a)


def kalt_kurve(d, m, g):
    """KALT_VORSICHT_V1: d = der Speicher mit seiner Schaetzung, g = gelernt(): kW je Kelvin im Mittel aller Ladungen -> {'kurve', 'steil'}: dieses Mittel, dann die kaeltesten Ladungen"""
    v = sorted(ladungen(m), key=lambda t: t['kh'] / t['h'])
    je = lambda L: max(LERN_KLEMME[0] * d['je_k'], min(LERN_KLEMME[1] * d['je_k'], sum(t['kwh'] for t in L) * d['cop'] / sum(t['kh'] for t in L)))
    x = lambda L: sum(t['kh'] for t in L) / sum(t['h'] for t in L)
    K = [(x(v), g * x(v))]; k = v[-KALT_LADUNGEN:]
    if x(k) > K[0][0] + 1.0:
        K.append((x(k), max(g, je(k)) * x(k)))
    return {'kurve': K, 'steil': max(d['je_k'] * SICHER_UNBEKANNT / SICHER, K[-1][1] / K[-1][0])}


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


def fortschreiben(d, alt, Z, t_aussen, jetzt, tag_kwh=None, weg=False):
    """Inhalt und Tagessummen bis jetzt -> der neue Merker des Geraets {stand, inhalt_kwh, an, tage}. Der Raum misst sich selbst (Fuehler), der Speicher nicht.
    tag_kwh = Bedarf der naechsten 24 h laut Vorhersage: wird es tagsueber mild, laedt der Ofen weniger, als die kalte Nacht vermuten laesst (B19).
    weg (URLAUB_ALLE_V1): niemand da, das Haus ist abgesenkt oder heizt wieder auf -- daraus lernt niemand seinen Bedarf."""
    alt = alt if isinstance(alt, dict) else {}
    kw, wie = strom(d, Z); n_tag = bedarf_kw(d, t_aussen); voll = False
    stand = _zeit(alt.get('stand')); x = _zahl(alt.get('inhalt_kwh'))
    std = (jetzt - stand).total_seconds() / 3600.0 if stand is not None else None
    if x is None:
        x = 0.5 * d['voll_kwh'] if d['bauart'] == 'speicher' else 0.0   # nie gesehen: ein halb voller Speicher
    tage = {k: dict(v) for k, v in (alt.get('tage') or {}).items() if isinstance(v, dict)}
    frei_vorher = alt.get('an') is True; km = strom_seither(d, Z, kw)
    offen = wie == 'gemessen' or erlaubt(d['laden'], jetzt)   # ein geschlossener Schalter laedt nur, wenn der Nachtstrom frei ist
    if std is not None and std > 0:
        n = je_grad(d, max(0.0, GRENZE_C - t_aussen)) * d['sicher']
        q = (km or 0.0) * d['cop'] if std <= LUECKE_H and offen else 0.0
        x = x * max(0.0, 1.0 - d['verlust_h'] * std) + (q - n) * std
        if wie == 'gemessen' and std <= LUECKE_H and not ruht(d, Z) and not weg:
            t = tage.setdefault(jetzt.date().isoformat(), {'kwh': 0.0, 'kh': 0.0, 'h': 0.0})
            t['kwh'] = round(t['kwh'] + km * std, 4); t['kh'] = round(t['kh'] + max(0.0, GRENZE_C - t_aussen) * std, 3); t['h'] = round(t['h'] + std, 4)
    lad = [dict(x_) for x_ in alt.get('ladungen') or [] if isinstance(x_, dict)]; seit = alt.get('seit_voll') if isinstance(alt.get('seit_voll'), dict) and ('h' in alt['seit_voll'] or not KALT_VORSICHT) and not weg else None   # eine angefangene Ladung ohne Dauer stammt von vorher: von vorn
    if seit is not None and std is not None and std > 0:
        seit = {'kwh': round(seit.get('kwh', 0.0) + km * std, 4), 'kh': round(seit.get('kh', 0.0) + max(0.0, GRENZE_C - t_aussen) * std, 3), 'h': round(seit.get('h', 0.0) + (std if t_aussen < GRENZE_C else 0.0), 3)} if wie == 'gemessen' and std <= LUECKE_H else None
    auf = [(Z.get(e) or {}).get('state') == 'on' for e in d['kontakte']]
    frei = bool(auf) and all(auf); grenze = VOLL_ANTEIL * d['kw'] / max(1, len(d['kontakte']))   # bei mehreren Oefen: auch der letzte laedt nicht mehr
    lief = frei and wie == 'gemessen' and (kw >= grenze or alt.get('lief') is True)   # seit dieser Freigabe floss Strom
    if d['bauart'] == 'speicher' and lief and frei_vorher and kw < grenze and erlaubt(d['laden'], jetzt):
        x = max(x, min([d['voll_kwh'], 24.0 * n_tag] + ([] if tag_kwh is None else [tag_kwh])))   # sie hat geladen und nimmt nichts mehr: sie hat, was sie fuer einen Tag will. Physisch voll muss sie nicht sein (viele laden nach dem Wetter)
        if seit is None:
            seit = None if weg else {'kwh': 0.0, 'kh': 0.0, 'h': 0.0}
        elif seit['kh'] >= LERN_LADUNG_KH and alt.get('voll') is not True:   # eben voll geworden: eine Ladung ist abgeschlossen
            lad = (lad + [seit])[-LERN_TAGE:]; seit = {'kwh': 0.0, 'kh': 0.0, 'h': 0.0}
        voll = True
    if d['bauart'] == 'raum':
        t_, s_ = None, None
        if d['thermostat']:
            a = (Z.get(d['thermostat']) or {}).get('attributes') or {}
            t_, s_ = grad_echt(_zahl(a.get('current_temperature'))), _zahl(a.get('temperature'))
            if s_ is not None and alt.get('wort') == 'vorladen':
                s_ -= d['plus_k']   # wir haben angehoben
        elif d['fuehler']:
            t_, s_ = fuehler_c(d, Z), soll_c(d, Z)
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


def planen(d, S, x0, an0, verguetung, immer=None, preise=None, tafeln=None, vorrat=VORRAT_EUR):
    """S = [{'ab', 'h', 't', 'tag_c', 'ct', 'pv'}] (pv = kWh Ueberschuss im Schritt; 'frei' darf fehlen: so viele kWh passen neben den anderen Lasten noch durch den Hausanschluss) -> {'an': [bool], 'kwh': [Strom], 'fehlt_kwh', 'eur', 'inhalt': [am Anfang]}.
    immer: statt der Rechnung eine feste Regel (fuer Geraete, die die App nicht schaltet): True = laden, wann es geht, False = nur halten; eine Liste je Schritt: genau dieser Plan, nachgerechnet.
    preise (FAHRPLAN_V1): [ct je kWh] je Schritt aus der gemeinsamen Rechnung (basis/gemeinsam.py loese_mit): sie gelten statt Preis und Verguetung, der Platz am Hausanschluss steckt darin. None: so weit sieht sie nicht, dort gilt S.
    tafeln: ein dict, das der Aufrufer fuer weitere Preise mit demselben Geraet und Horizont behaelt. vorrat: so viel kostet zu wenig Vorrat. Dazu 'knapp' (kWh mal Stunden unter dem Vorrat, der drin sein soll, in den ersten KNAPP_H) und 'eigen_eur': was der Plan ausser dem Strom kostet (Starts, fehlende Waerme, zu wenig Vorrat, weniger der Rest im Speicher). Rein."""
    voll, cop = d['voll_kwh'], d['cop']; spe = d['bauart'] == 'speicher'; dx = voll / NX
    N = [bedarf_kw(d, s['t'], s.get('tag_c')) * s['h'] for s in S]
    F = [erlaubt(d['laden'], s['ab']) and (spe or n > 0.0 and not s.get('weg')) for s, n in zip(S, N)]   # ein Raum wird nur an Heiztagen angehoben, auch nicht mit geschenkter Sonne

    N = [n + s.get('auf', 0.0) for s, n in zip(S, N)]   # URLAUB_ALLE_V1: das Aufheizen vor der Rueckkehr
    R = [min(voll / 3.0, VORRAT_H * n / s['h']) if spe else 0.0 for s, n in zip(S, N)]
    ende = sum(s['ct'] for s in S) / len(S) / 100.0 / cop * 0.9 if N[-1] > 0.0 else 0.0   # was am Ende noch drin ist, spart spaeter Strom, wenn dann geheizt wird
    if preise is not None:
        S = [dict({a: x for a, x in s.items() if a != 'frei'}, **({} if p is None else {'ct': p, 'verg': p / 100.0})) for s, p in zip(S, preise)]

    def schritt(k, x, an):
        """-> (Strom kWh, neuer Inhalt, fehlende Waerme, Kosten ohne Start, Mahnung fuer zu wenig Vorrat und zu viel Last am Hausanschluss)"""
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
        return e, y, fehl, sonne * s.get('verg', verguetung) + (e - sonne) * s['ct'] / 100.0 + fehl * STRAFE_EUR, max(0.0, R[k] - y) * s['h'] * vorrat + (((0.0 if k == 0 and an and an0 else max(0.0, e - sonne - s['frei'])) + fehl / cop) * ZUVIEL_EUR if 'frei' in s else 0.0)

    if immer is None:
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
        if preise is not None:
            _rueckwaerts(V, S, F, schritt, dx, verguetung, {} if tafeln is None else tafeln)
        for k in range(len(S) - 1, -1, -1) if preise is None else ():
            V.append([wahl(k, j * dx, V[-1])[0] for j in range(NX + 1)])
        V.reverse()   # V[k]: Wert VOR Schritt k
    x, war = max(0.0, min(voll, x0)), bool(an0)
    r = {'an': [], 'kwh': [], 'inhalt': [], 'fehlt_kwh': 0.0, 'eur': 0.0, 'pv_kwh': [], 'eigen_eur': 0.0, 'knapp': 0.0}; std = 0.0
    for k, s in enumerate(S):
        an = wahl(k, x, V[k + 1])[1][int(war)] if immer is None else bool(immer[k] if isinstance(immer, (list, tuple)) else immer) and F[k]   # an der wirklichen Fuellung, nicht an der naechsten Stufe
        e, y, fehl, kost, vor_ = schritt(k, x, an)
        r['inhalt'].append(x); r['an'].append(an); r['kwh'].append(e); r['pv_kwh'].append(min(e, s['pv'])); r['fehlt_kwh'] += fehl
        r['eur'] += kost - fehl * STRAFE_EUR + (START_EUR if an and not war else 0.0); r['eigen_eur'] += fehl * STRAFE_EUR + vor_ + (START_EUR if an and not war else 0.0)
        r['knapp'] += max(0.0, R[k] - y) * s['h'] if std < KNAPP_H else 0.0; std += s['h']
        x, war = y, an
    r['eigen_eur'] -= x * ende
    return r


def _rueckwaerts(V, S, F, schritt, dx, verguetung, tafeln):
    """FAHRPLAN_V1: dieselbe Rechnung wie in planen(), alle Stufen auf einmal; V waechst um V[k] je Schritt, hinten zuerst. Was der Speicher tut, haengt nicht am Preis: es steht in tafeln."""
    import numpy as np
    T = tafeln.get('t')
    if T is None:
        T = []
        for k, s in enumerate(S):
            Z = [[schritt(k, j * dx, an) for j in range(NX + 1)] for an in ((0, 1) if F[k] else (0,))]
            e = np.array([[z[0] for z in x] for x in Z]); y = np.array([[z[1] for z in x] for x in Z]) / dx; i = np.minimum(NX - 1, y.astype(int))
            T.append((np.minimum(e, s['pv']), e - np.minimum(e, s['pv']), i, y - i, np.array([[z[2] * STRAFE_EUR + z[4] for z in x] for x in Z])))
        tafeln['t'] = T
    w = np.array(V[0]).T   # je Zustand (aus, an) und Stufe
    for k in range(len(S) - 1, -1, -1):
        s = S[k]; so, netz, i, r_, fest = T[k]; an = np.arange(len(so))[:, None]
        c = so * s.get('verg', verguetung) + netz * (s['ct'] / 100.0) + fest + w[an, i] * (1.0 - r_) + w[an, i + 1] * r_
        w = np.array([c[0], c[0]]) if len(c) == 1 else np.array([np.where(c[1] + st < c[0] - 1e-9, c[1] + st, c[0]) for st in (START_EUR, 0.0)])
        V.append(w.T.tolist())


def fahrplan(lage, preise):
    """FAHRPLAN_V1: der guenstigste Plan dieses Geraets zu Preisen aus der gemeinsamen Rechnung ([ct je kWh] je Schritt) -> wie planen(), oder None: dabei fehlte mehr Waerme als im Plan von vorher,
    oder der Speicher waere in den naechsten zwei Tagen leerer als mit ihm (sein Inhalt ist gerechnet, nicht gemessen: was knapp ist, kann kalt werden). Dann zaehlt der Vorrat erst mehr, bevor es keinen Plan gibt."""
    alt = lage['plan']; gut = lambda p: p['fehlt_kwh'] <= alt['fehlt_kwh'] + NIE_KAELTER_KWH and p['knapp'] <= alt['knapp'] + NIE_KNAPPER
    for mal in (1.0, 4.0, 16.0):
        p = planen(*lage['arg'], preise=preise, tafeln=lage.setdefault('tafeln', {}).setdefault(mal, {}), vorrat=mal * VORRAT_EUR)
        if gut(p):
            return p if mal == 1.0 else planen(*lage['arg'], preise=preise, immer=p['an'])
    return None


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


def _laeufe(d, S, r, n):
    """[(erstes, letztes Viertel) | (erstes, None)]: die Laeufe des Plans. None: er gleicht nur aus, was verloren geht.
    VOLL_IST_VOLL_V1: Ein Speicher bleibt bis zum Ende der billigen Zeit freigegeben, auch wenn er laengst voll ist und nur noch nachschiebt, was der Raum ihm nimmt. Geladen wird
    vom ersten bis zum letzten Viertel, das mindestens die halbe Leistung braucht -- sonst stuenden bis zu 2,6 von 18 h zu viel im Zeitplan."""
    L, k = [], 0
    while k < n:
        if not r['an'][k]:
            k += 1; continue
        j = k
        while j < n and r['an'][j]:
            j += 1
        V = [i for i in range(k, j) if d['bauart'] != 'speicher' or r['kwh'][i] >= 0.5 * d['kw'] * S[i]['h']]
        if V and sum(r['kwh'][V[0]:V[-1] + 1]) >= 0.05 * d['kw']:
            L.append((V[0], V[-1] + 1))
        elif any(e > 1e-6 for e in r['kwh'][k:j]):
            L.append((k, None))
        k = j
    return L


def _grund(d, S, r, n):
    """ein kurzer Satz fuer die Karte: was jetzt gilt und wann es weitergeht"""
    was = 'l\u00e4dt' if d['bauart'] == 'speicher' else 'heizt vor'
    L = _laeufe(d, S, r, n)
    if not L:
        return ('l\u00e4dt in den n\u00e4chsten zwei Tagen nicht' if d['bauart'] == 'speicher' else 'h\u00e4lt die Soll-Temperatur') + (', es ist warm genug' if not any(r['kwh'][:n]) else '')
    k, j = L[0] if L[0][0] == 0 else next((x for x in L if x[1]), L[0])   # was jetzt gilt, sonst der naechste richtige Lauf
    if j is None:
        return 'gleicht nur aus, was der Speicher verliert' if d['bauart'] == 'speicher' else 'h\u00e4lt die Soll-Temperatur'
    e = sum(r['kwh'][k:j]); so = sum(r['pv_kwh'][k:j]); netz = e - so
    ct = sum((a - b) * s['ct'] for a, b, s in zip(r['kwh'][k:j], r['pv_kwh'][k:j], S[k:j])) / netz if netz > 1e-6 else None
    wann = 'jetzt bis %s' % _uhr(S[j - 1]['ab'] + dt.timedelta(minutes=15)) if k == 0 else '%s%s bis %s' % (
        '' if S[k]['ab'].date() == S[0]['ab'].date() else 'morgen ' if (S[k]['ab'].date() - S[0]['ab'].date()).days == 1 else S[k]['ab'].strftime('%d.%m. '),
        _uhr(S[k]['ab']), _uhr(S[j - 1]['ab'] + dt.timedelta(minutes=15)))
    woher = 'aus Sonne' if so >= 0.9 * e else ('%d %% Sonne, sonst %.0f ct' % (round(100 * so / e), ct) if so >= 0.1 * e else 'Strom %.0f ct' % ct)
    return '%s %s (%s)' % (was, wann, woher)


def _voraus(d, S, r, n):
    """GEPLANT_GERAETE_V1: je Viertel, ob hier geladen oder vorgeheizt wird -- dieselben Laeufe wie im Satz (_grund)"""
    aus = [False] * n
    for k, j in _laeufe(d, S, r, n):
        if j is not None:
            aus[k:j] = [True] * (j - k)
    return aus


def mit_urlaub(d, S, weg):
    """URLAUB_ALLE_V1: die Schritte S eines Geraets, wenn niemand da ist -> S. weg = {'von', 'wieder', 'dk'}: von 'von' bis 'wieder' gilt eine um dk Grad tiefere Raumtemperatur
    (so, als waere es draussen dk Grad waermer) und niemand heizt vor; danach holt eine Raumheizung die dk Grad wieder auf. Rein."""
    if weg is None:
        return S
    r, voll = [], None
    for s in S:
        s = dict(s)
        if weg['von'] <= s['ab'] < weg['wieder']:
            s.update(t=s['t'] + weg['dk'], weg=True)
            if s.get('tag_c') is not None:
                s['tag_c'] += weg['dk']
        elif s['ab'] >= weg['wieder'] and d['bauart'] == 'raum':
            voll = weg['auf_kwh'] if voll is None else voll
            s['auf'] = e = max(0.0, min(voll, (d['kw'] * d['cop'] - bedarf_kw(d, s['t'], s.get('tag_c'))) * s['h'])); voll -= e
            if (s['t'] if s.get('tag_c') is None else s['tag_c']) >= GRENZE_C:   # so warm ist es draussen: das Haus kommt von selbst wieder hoch
                s['auf'] = 0.0
        elif weg.get('mehr') and weg['wieder'] <= s['ab'] < weg['bis']:   # Speicherheizung: das Haus ist noch kuehl und braucht mehr als an einem gewoehnlichen Tag
            s['t'] -= weg['dk']
            if s.get('tag_c') is not None:
                s['tag_c'] -= weg['dk']
        r.append(s)
    return r


SPEICHER_AUF_H = 48.0   # so lange vor der Rueckkehr laedt eine Speicherheizung wieder: zwei Naechte. Gesetzt


# AUFHEIZEN_GEMESSEN_V1 (Paket 49): Ein schwerer Raum kuehlt langsam aus und braucht genauso lange, bis er wieder warm ist. Mit fester Auskuehlzeit (45 h) und 20 Grad Soll kam er nach einer Woche mit
# 17 Grad an. Jetzt misst er in jeder Abwesenheit selbst: beim Auskuehlen, wie langsam er abkuehlt (tau_h); an der Notgrenze und beim Aufheizen, wie viel Waerme er je Grad braucht (leer_je_k).
# Im leeren Haus waermen weder Menschen noch Geraete: gerechnet wird mit GEWINN_LEER_K statt mit der Heizgrenze. Gerechnet wird mit dem schlechtesten Fall, den die Heizung am kaeltesten Tag schafft; misst sie noch mehr, gilt das.
GEWINN_LEER_K = 1.0           # so viel waermer als draussen ist ein leeres Haus ohne Heizung (Annahme; mehr heisst nur, dass sie etwas zu frueh anfaengt)
KUEHL_MIN_K = 1.5             # so weit muss er gefallen (oder beim Aufheizen gestiegen) sein, bevor die Messung gilt
KUEHL_KLEMME = (10.0, 300.0)  # h
KUEHL_ENDE_K = 0.3            # so nah an der Notgrenze haelt schon das Thermostat
KUEHL_AUS = 0.05              # Anteil der Leistung, unter dem die Heizung aus ist
KUEHL_LUECKE_H = 3.0          # so lange darf der Raumfuehler beim Messen fehlen
HALT_H = 6.0                  # so lange muss sie die Notgrenze halten, bevor ihr Strom zaehlt
ZURUECK_H = 6.0               # begonnenes Aufheizen endet nur, wenn es erst so viel spaeter noetig waere (ein Fehlwert hatte es ausgeloest)
RAUM_C = (-20.0, 50.0)        # was ein Raumfuehler sagen kann (wie die Vorlage)


def raum_stand(d, Z, alt, fort, stunde):
    """-> (Raumtemperatur | None, {Stunde: Soll} der letzten 24 Stunden mit Angabe). Das Soll der Bewohner ist das hoechste davon: Wer waehrend der Nachtabsenkung abreist, will es trotzdem warm.
    fort: Ein Thermostat steht dann auf der Notgrenze. Weder die noch der erste Lauf danach (der Treiber hat es noch nicht zurueckgestellt) sagt, was die Bewohner wollen."""
    a = (Z.get(d['thermostat']) or {}).get('attributes') or {} if d['thermostat'] else {}
    t = grad_echt(_zahl(a.get('current_temperature'))) if d['thermostat'] else fuehler_c(d, Z)
    s = _zahl(a.get('temperature')) if d['thermostat'] else soll_c(d, Z)
    if d['thermostat'] and (fort or alt.get('fort') or ruht(d, Z)):
        s = None
    if s is not None and d['thermostat'] and alt.get('wort') == 'vorladen':
        s -= d['plus_k']   # wir haben angehoben
    solls = {k: v for k, v in (alt['solls'] if isinstance(alt.get('solls'), dict) else {}).items() if _zahl(v) is not None}
    if s is not None:
        solls[stunde] = max(s, solls.get(stunde, s))
    return t if t is not None and RAUM_C[0] <= t <= RAUM_C[1] else None, {k: solls[k] for k in sorted(solls)[-24:]}


def leer_messen(d, alt, t, soll, grenze, t_aussen, jetzt, kw, wie):
    """ein Schritt der Messung in der Abwesenheit -> was der Merker davon behaelt: 'tau_h', 'leer_je_k' (bleiben fuer das naechste Mal), 'kuehl', 'halt', 'auf' (laufende Messungen), 'hoechst' (waermer
    kann er nicht mehr sein: so weit kuehlt auch das traegste Haus aus; ein stehengebliebener Fuehler faellt damit nicht auf 'es fehlt nichts' herein). kw = Leistung der Heizung oder None."""
    r = gemerkt(alt); draussen = t_aussen + GEWINN_LEER_K
    std = (jetzt - (_zeit(alt.get('stand')) or jetzt)).total_seconds() / 3600.0; std = std if 0 <= std <= KUEHL_LUECKE_H else 0.0
    h = _zahl(alt.get('hoechst')); h = soll if h is None or not alt.get('fort') else h; r['hoechst'] = round(max(grenze, h - max(0.0, h - draussen) * std / KUEHL_KLEMME[1]), 3)
    tief = _zahl(alt.get('tief')) if alt.get('fort') else None; neu_tief = t is not None and (tief is None or t < tief)   # nur ein neuer Tiefststand ist Auskuehlen: haelt die Heizung oder faellt nach dem Heizen bloss die warme Luft, sagt das nichts ueber die Waende
    if t is not None or tief is not None:
        r['tief'] = t if neu_tief else tief
    lauf = {k: alt[k] for k in ('kuehl', 'halt', 'auf') if isinstance(alt.get(k), dict) and all(_zahl(alt[k].get(x)) is not None for x in ('ab', 'kh', 'kwh', 'h')) and _zeit(alt[k].get('bis'))}
    if t is None:
        return dict(r, **lauf)   # eine kurze Luecke ueberbrueckt der naechste Wert
    was = 'auf' if alt.get('auf_bis') is not None else 'halt' if t <= grenze + KUEHL_ENDE_K else 'kuehl'
    if was == 'auf' and h is not None:
        r['hoechst'] = h   # seit sie heizt, gilt der Wert vom Beginn
    if was == 'kuehl' and (kw or 0.0) > KUEHL_AUS * d['kw'] or was != 'kuehl' and kw is None or was == 'halt' and wie == 'Thermostat' or was == 'auf' and t > soll - KUEHL_MIN_K:
        return r   # hier sagt der Schritt nichts: sie heizt noch, oder niemand weiss, wie stark (ein Thermostat meldet nur, dass es heizt; beim Aufheizen ist das volle Leistung)
    m = lauf.get(was) or {'ab': t, 'kh': 0.0, 'kwh': 0.0, 'h': 0.0, 'bis': jetzt.isoformat(timespec='seconds')}
    e = (jetzt - _zeit(m['bis'])).total_seconds() / 3600.0
    if not 0 <= e <= KUEHL_LUECKE_H:
        m, e = {'ab': t, 'kh': 0.0, 'kwh': 0.0, 'h': 0.0}, 0.0
    m = {'ab': m['ab'], 'kh': round(m['kh'] + (t - draussen) * e, 3), 'kwh': round(m['kwh'] + (kw or 0.0) * d['cop'] * e, 4), 'h': round(m['h'] + e, 4), 'bis': jetzt.isoformat(timespec='seconds')}
    dt_, klemme = t - m['ab'], lambda x: round(min(LERN_KLEMME[1] * d['je_k'], max(LERN_KLEMME[0] * d['je_k'], x)), 5)
    if was == 'kuehl' and neu_tief and -dt_ >= KUEHL_MIN_K and m['kh'] > 0:
        r['tau_h'] = round(min(KUEHL_KLEMME[1], max(KUEHL_KLEMME[0], m['kh'] / -dt_)), 1)
    elif was == 'halt' and m['h'] >= HALT_H and m['kh'] > 0:
        r['leer_je_k'] = klemme(m['kwh'] / m['kh'])
    elif was == 'auf' and dt_ >= KUEHL_MIN_K and r.get('tau_h') and m['kh'] > 0:
        r['leer_je_k'] = klemme(m['kwh'] / (r['tau_h'] * dt_ + m['kh']))
    return dict(r, **{was: m})


def gemerkt(alt):
    """was ein Raum aus frueheren Abwesenheiten weiss: seine Auskuehlzeit und seinen Bedarf je Grad im leeren Haus"""
    return {k: alt[k] for k in ('tau_h', 'leer_je_k') if _zahl(alt.get(k))}


def aufheizen(d, S, w, t, soll, grenze, tau, je_k):
    """-> (Beginn | None, fehlende kWh Waerme bei diesem Beginn): der spaeteste Schritt, ab dem die Heizung den Raum bis zur Rueckkehr auf sein Soll bringt; reicht es nie, der erste. Bis dahin
    kuehlt er aus und haelt dann die Notgrenze. Gerechnet mit dem Bedarf des warmen Raums: das ist die Reserve. Rein."""
    bis = w['bis']; T, x = [], t
    for s in S:   # so kalt ist er zu Beginn jedes Schritts, wenn bis dahin niemand heizt
        T.append(x)
        if s['ab'] >= w['von']:
            x = min(soll, max(grenze, x - (x - GEWINN_LEER_K - s['t']) * s['h'] / tau))
    frei = lambda s: max(0.0, d['kw'] * d['cop'] - je_k * max(0.0, soll - GEWINN_LEER_K - s['t']))
    luecke = max(0.0, (bis - S[-1]['ab']).total_seconds() / 3600.0 - S[-1]['h'])   # so weit liegt die Rueckkehr hinter dem letzten bekannten Schritt
    hat = frei(S[-1]) * luecke; brauch = lambda i: je_k * tau * max(0.0, soll - T[i]); ab, kwh = None, 0.0
    if luecke >= SPEICHER_AUF_H or hat >= brauch(-1):   # noch lange hin: das Wetter der Rueckkehr kennt niemand; oder es reicht, danach zu beginnen
        return None, brauch(-1)
    for i in reversed(range(len(S))):
        s = S[i]
        if not w['von'] <= s['ab'] < bis:
            continue
        hat += frei(s) * s['h']; ab, kwh = s['ab'], brauch(i)
        if hat >= kwh:
            break
    return ab, kwh


def rueckkehr(d, S, weg, alt, jetzt, raum=None, soll=None):
    """URLAUB_ALLE_V1 -> weg fuer dieses Geraet: ab wann heizt es wieder? Ein Raum so frueh, wie seine Heizung bei diesem Wetter fuer die fehlenden Grad braucht (AUFHEIZEN_GEMESSEN_V1; vorher immer
    gleich viele Stunden: ein grosser Raum mit kleiner Heizung war bei der Rueckkehr kalt). raum None: so kalt wie die Notgrenze; soll None: weg['soll'], ohne diese Angabe dk Grad darueber. Hat es begonnen, bleibt es dabei. Rein."""
    w = dict(weg); bis = weg.get('bis'); da = S[0]['ab']; alt = alt or {}   # das laufende Viertel zaehlt ganz: gerechnet wird um :07, das Viertel begann um :00
    fort = weg['von'] <= jetzt
    if fort:
        w['von'] = min(weg['von'], da)
    if bis is None:
        return w
    if d['bauart'] != 'raum':
        v_ = weg.get('vorlauf') or weg['von']; w['von'] = min(v_, da) if v_ <= jetzt else v_; w['wieder'] = min(weg['wieder'], bis - dt.timedelta(hours=SPEICHER_AUF_H))
        w['mehr'] = weg.get('begann') is None or weg['begann'] < w['wieder']   # war es ueberhaupt kuehler?
        return w
    grenze = weg['grenze']; soll = weg.get('soll', grenze + weg['dk']) if soll is None else soll; w['dk'] = max(0.0, soll - grenze)
    ist = raum = raum if raum is not None else grenze if fort else soll
    if fort:
        raum = min(raum, _zahl(alt.get('hoechst')) or raum)
    tau = _zahl(alt.get('tau_h')) or TAU_RAUM_H; je_k = _zahl(alt.get('leer_je_k')) or 0.0
    je_k = max(d['je_k'] / RAUM_ANTEIL, je_k)   # die Messung hebt den schlechtesten Fall an, sie senkt ihn nie: sonst bricht ein Raum mit schnell warmer Luft und kalten Waenden das Aufheizen ab
    ab, w['auf_kwh'] = aufheizen(d, S, w, raum, soll, grenze, tau, je_k)
    if alt.get('auf_bis') == int(bis.timestamp()) and (ab is None or (ab - da).total_seconds() < ZURUECK_H * 3600.0):
        ab, w['auf_kwh'] = da, je_k * tau * max(0.0, soll - ist)
    if ab is not None:
        w['wieder'] = min(w['wieder'], ab)
    return w


def platz(S, last_kw, grenze_kw):
    """GRENZE_STROMHEIZUNG_V1 -> die Schritte mit 'frei': so viele kWh passen neben dem, was das Haus dort sonst aus dem Netz zieht (last_kw je Viertel des Plans), noch unter grenze_kw.
    Dahinter, wo nur der Weitblick reicht, gilt die mittlere Last derselben Stunde. grenze_kw None: unveraendert. Rein."""
    if grenze_kw is None or not GRENZE_PLANEN:
        return S
    je = {}
    for s, x in zip(S, last_kw):
        je.setdefault(s['ab'].hour, []).append(max(0.0, x))
    alle = sum(sum(v) for v in je.values()) / max(1, sum(len(v) for v in je.values())); mittel = {k: sum(v) / len(v) for k, v in je.items()}
    return [dict(s, frei=max(0.0, grenze_kw - (max(0.0, last_kw[k]) if k < len(last_kw) else mittel.get(s['ab'].hour, alle))) * s['h']) for k, s in enumerate(S)]


def fehlt_bald(d, S, x0, kwh, stunden=FENSTER_BLICK_H):
    """GRENZE_FENSTER_V1 -> kWh Waerme, die diesem Geraet mit dem Strom kwh in den naechsten Stunden fehlen. Dieselbe Bilanz wie planen(). Rein."""
    x, f, h = max(0.0, min(d['voll_kwh'], x0)), 0.0, 0.0
    for s, e in zip(S, kwh):
        if h >= stunden - 1e-9:
            break
        y = x + e * d['cop'] - bedarf_kw(d, s['t'], s.get('tag_c')) * s['h'] - s.get('auf', 0.0); h += s['h']
        f += max(0.0, -y); x = min(d['voll_kwh'], max(0.0, y)) * max(0.0, 1.0 - d['verlust_h'] * s['h'])
    return f


def _reihe(V, S, verguetung, wahl=None):
    """die Geraete V in dieser Reihenfolge planen; jedes sieht nur Sonne und Platz, die das vorige uebrig laesst -> ({id: {r, rl, S, S_}}, kWh ueber der Grenze in FENSTER_BLICK_H). wahl: {id: [an je Schritt]}, das gilt statt des eigenen Plans"""
    S = [dict(s) for s in S]; R = {}; n = int(FENSTER_BLICK_H / S[0]['h']) if S else 0
    for v in V:
        d = v['d']; vor = [dict(s) for s in S]
        S_ = [dict(s, t=GRENZE_C) for s in vor] if v['ruhig'] else mit_urlaub(d, vor, v['weg'])   # aus oder auf Kuehlen: kein Bedarf
        r = planen(d, S_, v['x0'], v['an0'], verguetung, immer=(wahl or {}).get(str(d['id'])))
        rl = r if v['stellt'] else planen(d, S_, v['x0'], v['an0'], verguetung, immer=d['bauart'] == 'speicher')
        R[d['id']] = z = {'r': r, 'rl': rl, 'S': vor, 'S_': S_, 'zuviel': 0.0}
        for k, (s, e, x) in enumerate(zip(S, rl['pv_kwh'], rl['kwh'])):
            s['pv'] = max(0.0, s['pv'] - e)
            if 'frei' in s:
                z['zuviel'] += max(0.0, x - e - s['frei']) if k < n else 0.0
                s['frei'] = max(0.0, s['frei'] - (x - e))
    return R, sum(z['zuviel'] for z in R.values())


def _fenster_zuerst(V):
    """GRENZE_FENSTER_V1: dieselben Geraete, wer ein Ladefenster hat vor denen ohne; was von selbst heizt, bleibt ganz vorn"""
    return sorted(V, key=lambda v: (v['stellt'], v['stellt'] and not v['d']['laden']))


def rechnen(L, Z, m, jetzt, S, verguetung, n_plan, scharf=None, weg=None, pause=None, ohne=None, wahl=None, lagen=None):
    """Alle Geraete nacheinander nach Rang; jedes sieht nur die Sonne, die das vorige uebrig laesst.
    -> ({id: {wort, naechstes, grund, inhalt_pct, kwh, last, fehler, ...}}, {id: neuer Merker}). last = kWh je Viertel des Plans oder None (nicht dazurechnen).
    scharf(stellweg) -> bool: stellt die App dieses Geraet? Sonst traegt die Last, was es von selbst tut.
    weg (URLAUB_ALLE_V1): None oder {'von', 'wieder', 'bis', 'dk', 'speicher'} -- speicher False: ohne Raumfuehler laedt eine Speicherheizung wie immer.
    pause(stellweg) -> bool (LAEUFT_WIRKLICH_V1): hat der Treiber dieses Geraet gerade an der Grenze am Hausanschluss ausgeschaltet?
    GRENZE_FENSTER_V1: fehlt es unter der Grenze einem mit Ladefenster an Waerme, plant ein zweiter Durchgang die mit Fenster zuerst. Er gilt nur, wenn es keinem ohne Fenster schadet:
    der Rang entscheidet, wer warm bleibt, nicht, wer die billigste Stunde bekommt.
    FAHRPLAN_V1: lagen (Liste) bekommt je Geraet, das die App stellt und dessen Strom ganz im Plan steht, was fahrplan() braucht; wahl = {id: [an je Schritt]} aus der gemeinsamen Rechnung gilt statt des eigenen Plans."""
    A, M, V = {}, {}, []
    S = [dict(s) for s in S]
    if S and 'frei' in S[0] and scharf is not None:   # was von selbst heizt, weicht nicht: es belegt den Hausanschluss zuerst (und bekommt damit auch die Sonne zuerst, selbst wenn die Grenze nie greift)
        L = sorted(L, key=lambda d: bool(scharf(d['stellweg'])))
    for d in L:
        alt = (m.get('dinge') or {}).get(str(d['id']))
        g = None if m.get('lernen_aus') else gelernt(d, alt or {})   # vor dem Fortschreiben: der Inhalt laeuft mit demselben Bedarf leer, mit dem geplant wird
        if g:
            if d['bauart'] == 'speicher' and KALT_VORSICHT:
                d = dict(d, **kalt_kurve(d, alt or {}, g[0]))
            f = g[0] / d['je_k']   # mehr Verlust je Grad heisst beim Raum auch mehr Masse
            d = dict(d, je_k=g[0], je_k_quelle=g[1], voll_kwh=d['voll_kwh'] * (f if d['bauart'] == 'raum' else 1.0), sicher=SICHER if d['bauart'] == 'speicher' else 1.0)
        stellt = scharf is None or bool(scharf(d['stellweg']))
        w_ = weg if stellt and (d['bauart'] == 'raum' or (weg or {}).get('speicher')) else None
        fort = weg is not None and weg['von'] <= jetzt < weg['bis']; t_ = s_ = None; mess = {}
        if d['bauart'] == 'raum':
            t_, solls = raum_stand(d, Z, alt or {}, fort, jetzt.isoformat(timespec='hours')); s_ = max(solls.values(), default=None); mess = gemerkt(alt or {})   # gilt auch beim naechsten Mal
            if fort and w_ is not None:
                steht = _zahl(((Z.get(d['thermostat']) or {}).get('attributes') or {}).get('temperature')) if d['thermostat'] and (alt or {}).get('fort') else None   # manches Thermostat geht nicht bis zur Notgrenze: dann haelt es schon darueber
                mess = leer_messen(d, alt or {}, t_, weg.get('soll', weg['grenze'] + weg['dk']) if s_ is None else s_, max(weg['grenze'], steht or 0.0), S[0]['t'], jetzt, *strom(d, Z))
            mess.update({'solls': solls} if solls else {}, **({'fort': True} if fort else {}))
        w_ = rueckkehr(d, S, w_, dict(alt or {}, **dict(mess, **({'tau_h': None, 'leer_je_k': None} if m.get('lernen_aus') else {}))), jetzt, t_, s_) if w_ is not None else None; Sd = mit_urlaub(d, S, w_)
        neu = fortschreiben(d, alt, Z, Sd[0]['t'], jetzt, sum(bedarf_kw(d, s['t']) * s['h'] for s in Sd[:96]), fort)   # 96 Viertel; auch wer selbst herunterstellt, verfaelscht sonst das Gelernte
        neu.update(mess)
        if w_ is not None and d['bauart'] == 'raum' and max(w_['von'], w_['wieder']) <= jetzt < w_['bis']:
            neu['auf_bis'] = int(w_['bis'].timestamp())   # begonnen bleibt begonnen
        V.append({'d': d, 'neu': neu, 'stellt': stellt, 'weg': w_, 'ruhig': ruht(d, Z), 'x0': neu['inhalt_kwh'],
                  'an0': (alt or {}).get('wort') in ('gern', 'vorladen') and not (LAEUFT_WIRKLICH and pause is not None and bool(pause(d['stellweg'])))})
    R, zuviel = _reihe(V, S, verguetung); eng = GRENZE_FENSTER and bool(S) and 'frei' in S[0]
    fehlt = lambda R_: {v['d']['id']: fehlt_bald(v['d'], R_[v['d']['id']]['S_'], v['x0'], R_[v['d']['id']]['rl']['kwh']) for v in V}
    F = fehlt(R) if eng else {}
    W = _fenster_zuerst(V) if eng and any(v['stellt'] and v['d']['laden'] for v in V) else V
    if [v['d']['id'] for v in W] != [v['d']['id'] for v in V] and (zuviel > FENSTER_GEWINN or any(F[v['d']['id']] > FENSTER_GEWINN for v in V if v['stellt'] and v['d']['laden'])):
        R2, zuviel2 = _reihe(W, S, verguetung); F2 = fehlt(R2)
        if all(F2[v['d']['id']] <= F[v['d']['id']] + FENSTER_TOLERANZ for v in V if not v['d']['laden']) and sum(F2.values()) + zuviel2 < sum(F.values()) + zuviel - FENSTER_GEWINN:
            R, F = R2, F2
        else: W = V
    else: W = V
    if wahl:   # wer nicht mitverhandelt hat, behaelt seinen Plan: sonst plante er still um die neuen Laeufe herum, und niemand saehe, ob es dort kalt wird
        R = _reihe(W, S, verguetung, dict({str(i_): x_['r']['an'] for i_, x_ in R.items()}, **wahl))[0]
    for v in V:
        d, neu, stellt, w_, ruhig, x0 = v['d'], v['neu'], v['stellt'], v['weg'], v['ruhig'], v['x0']; r, rl, Sv = (R[d['id']][k] for k in ('r', 'rl', 'S'))
        knapp = ', mehr passt nicht durch den Hausanschluss' if stellt and R[d['id']]['zuviel'] > KNAPP_KWH else ''   # geplant wird es trotzdem: ohne Waerme ist schlimmer. Der Treiber schaltet dort ab, wo es wirklich zu viel wird
        ein, aus = ('gern', 'aus') if d['bauart'] == 'speicher' else ('vorladen', 'frei')
        wort = ein if r['an'][0] else aus
        neu['wort'] = wort if stellt else aus
        M[str(d['id'])] = neu
        zt = (ohne.get(str(d['id'])) or ('0' * 24,) * 2) if isinstance(ohne, dict) else ('01'[(jetzt - _zeit(neu['seit'])).total_seconds() >= PROFIL_TAGE * 86400] * 24,) * 2   # ABZUG_AB_V1: die Zeitreihe weiss je Tagesstunde, ob das Lastprofil (Werktag, Wochenende) den Strom noch enthaelt
        zaehlt = erkennbar(d, Z) and '1' in zt[0] + zt[1]
        if lagen is not None and stellt and not ruhig and zaehlt and zt[0] + zt[1] == '1' * 48:   # steckt der Strom noch im Lastprofil, weiss niemand, was er dem Haus gerade kostet
            S_ = [{k_: y_ for k_, y_ in s.items() if k_ != 'frei'} for s in R[d['id']]['S_']]; arg = (d, S_, x0, v['an0'], verguetung)   # der Platz am Hausanschluss steckt in der gemeinsamen Rechnung in den Grenzen des Hauses
            lagen.append({'id': str(d['id']), 'name': d['name'], 'kw': d['kw'], 'arg': arg, 'plan': planen(*arg, immer=r['an'])})
        S1, r1 = Sv[1:], {k: x[1:] if isinstance(x, list) else x for k, x in r.items()}   # das naechste Viertel hat seinen eigenen Satz
        ruhe_ = 'das Thermostat heizt gerade nicht, die App stellt nichts' if ruhig else None
        A[d['id']] = {'wort': wort, 'naechstes': ein if len(r['an']) > 1 and r['an'][1] else aus, 'grund': ruhe_ or _grund(d, Sv, r, n_plan) + knapp, 'naechster_grund': ruhe_ or _grund(d, S1, r1, n_plan - 1) + knapp, 'stellweg': d['stellweg'], 'bauart': d['bauart'], 'kw': d['kw'],
                      'inhalt_pct': int(round(100.0 * x0 / d['voll_kwh'])), 'kwh_48h': round(sum(rl['kwh'][:n_plan]), 1), 'sonne_kwh_48h': round(sum(rl['pv_kwh'][:n_plan]), 1),
                      'fehlt_kwh_48h': round(rl['fehlt_kwh'], 1), 'bedarf_quelle': d['je_k_quelle'], 'kw_je_k': round(d['je_k'], 4), 'stellt': stellt, 'gezaehlt': zaehlt,
                      'wieder': w_['wieder'].isoformat() if w_ is not None else None,
                      'last': [x if zt[s['ab'].weekday() >= 5][s['ab'].hour] == '1' else 0.0 for s, x in zip(Sv, rl['kwh'][:n_plan])] if zaehlt else None, 'voraus': _voraus(d, Sv, r, n_plan) if stellt and not ruhig else []}
    return A, M


def abzug(anlage, Z, schon=(), heim=None, jetzt=None):
    """fuer die Grundlast: [(Name, W, wie)] je Geraet, dessen Strom getrennt steht. schon = Entities, die dort bereits abgezogen werden. Ein Nachtspeicher ohne
    Messung, der nach der Rechnung voll ist, zieht nichts mehr."""
    r = []; m = None; schon = set(schon)
    for d in geraete(anlage):
        if any(e in schon for e in d['messung']):
            continue
        schon.update(d['messung'])   # zwei Geraete an einem Zaehler: nur einmal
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/stromheizung_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'stromheizung', name)


if __name__ == '__main__':
    if '--mutanten' in sys.argv:
        R = __getattr__('mutanten')(); [print('%s %s' % ('ok  ' if o else 'FEHL', n)) for n, o in R]
        print('MUTANTEN: %d von %d' % (sum(o for _, o in R), len(R))); sys.exit(not all(o for _, o in R))
    R = __getattr__('selbsttest')(); [print('FEHL %s | %s' % (n, i)) for n, o, i in R if not o]
    print('SELBSTTEST %s: %d ok, %d FEHL' % (FASSUNG, sum(o for _, o, _i in R), sum(not o for _, o, _i in R))); sys.exit(not all(o for _, o, _i in R))
