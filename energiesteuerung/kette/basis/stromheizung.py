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
        n = d['je_k'] * max(0.0, GRENZE_C - t_aussen) * d['sicher']
        q = (km or 0.0) * d['cop'] if std <= LUECKE_H and offen else 0.0
        x = x * max(0.0, 1.0 - d['verlust_h'] * std) + (q - n) * std
        if wie == 'gemessen' and std <= LUECKE_H and not ruht(d, Z) and not weg:
            t = tage.setdefault(jetzt.date().isoformat(), {'kwh': 0.0, 'kh': 0.0, 'h': 0.0})
            t['kwh'] = round(t['kwh'] + km * std, 4); t['kh'] = round(t['kh'] + max(0.0, GRENZE_C - t_aussen) * std, 3); t['h'] = round(t['h'] + std, 4)
    lad = [dict(x_) for x_ in alt.get('ladungen') or [] if isinstance(x_, dict)]; seit = alt.get('seit_voll') if isinstance(alt.get('seit_voll'), dict) and not weg else None
    if seit is not None and std is not None and std > 0:
        seit = {'kwh': round(seit.get('kwh', 0.0) + km * std, 4), 'kh': round(seit.get('kh', 0.0) + max(0.0, GRENZE_C - t_aussen) * std, 3)} if wie == 'gemessen' and std <= LUECKE_H else None
    auf = [(Z.get(e) or {}).get('state') == 'on' for e in d['kontakte']]
    frei = bool(auf) and all(auf); grenze = VOLL_ANTEIL * d['kw'] / max(1, len(d['kontakte']))   # bei mehreren Oefen: auch der letzte laedt nicht mehr
    lief = frei and wie == 'gemessen' and (kw >= grenze or alt.get('lief') is True)   # seit dieser Freigabe floss Strom
    if d['bauart'] == 'speicher' and lief and frei_vorher and kw < grenze and erlaubt(d['laden'], jetzt):
        x = max(x, min([d['voll_kwh'], 24.0 * n_tag] + ([] if tag_kwh is None else [tag_kwh])))   # sie hat geladen und nimmt nichts mehr: sie hat, was sie fuer einen Tag will. Physisch voll muss sie nicht sein (viele laden nach dem Wetter)
        if seit is None:
            seit = None if weg else {'kwh': 0.0, 'kh': 0.0}
        elif seit['kh'] >= LERN_LADUNG_KH and alt.get('voll') is not True:   # eben voll geworden: eine Ladung ist abgeschlossen
            lad = (lad + [seit])[-LERN_TAGE:]; seit = {'kwh': 0.0, 'kh': 0.0}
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
    gd_ = dict(_block('raum'), woraus={'draussen_unter_c': 10}); gd_ = lesen('d', gd_); gw_ = lesen('w', dict(_block('raum'), woraus={'draussen_unter_c': 22}))   # DRAUSSEN_V1
    ck('eigene Grenze draussen: darueber kein Bedarf, darunter wie sonst; eine hoehere als die Heizgrenze macht keinen Bedarf dazu', [bedarf_kw(gd_, 5.0, t_) > 0 for t_ in (9.9, 10.0)] == [True, False] and bedarf_kw(gd_, 5.0, 9.0) == bedarf_kw(ra, 5.0, 9.0) and bedarf_kw(gw_, 5.0, 16.0) == 0.0)
    dr_ = [{'fuehler': 'sensor.t', 'thermostat': None, 'soll': 21.0}, {'fuehler': 'climate.t', 'thermostat': 'climate.t', 'soll': 21.0}]
    r_ = [raum_stand(d_, {'sensor.t': zd(x_), 'climate.t': dict(zd('heat'), attributes={'current_temperature': x_, 'temperature': 21.0})}, {}, True, 'h')[0] for d_ in dr_ for x_ in ('0', '0.4', '-127', '20.5', '-5', '-25', '85', '3276.7')]
    ck('NULL_AUSSETZER_V1: 0 Grad im Raum sind ein ausgefallener Fuehler, kein kalter Raum; FUEHLER_ECHT_V1: 85 und 3276,7 Grad kein warmer', r_ == [None, None, None, 20.5, -5.0, None, None, None] * 2, r_)
    ck('FUEHLER_ECHT_V1: dieselben Grenzen wie basis/norm.py', [grad_echt(t_) for t_ in (-50.1, -50.0, 60.0, 60.1)] == [None, -50.0, 60.0, None])
    try:
        from basis import norm
    except ImportError:   # die Datei allein aufgerufen
        import norm
    norm.FUEHLER_ECHT = False; r_ = grad_echt(3276.7); norm.FUEHLER_ECHT = True
    ck('FUEHLER_ECHT_V1: ein Schalter fuer alle Grenzen nach oben (basis/norm.py)', r_ == 3276.7, r_)
    ck('Raumfuehler: Sensor, Thermostat ohne Sensor, tot', [fuehler_c({'fuehler': e_}, {e_: z_}) for e_, z_ in (('sensor.t', zd('20.5')), ('climate.t', dict(zd('heat'), attributes={'current_temperature': 19.5, 'temperature': 22})), ('climate.t', dict(zd('unavailable'), attributes={})), ('climate.t', zd('off')), (None, {}))] == [20.5, 19.5, None, None, None])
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
    # FAHRPLAN_V1: Preise aus der gemeinsamen Rechnung
    import random
    zu_ = random.Random(5); fp_ = []
    for n_ in range(8):
        d_ = [sp, ra, lesen('f', _block('speicher', laden=[['21:00', '07:00']])), lesen('q', _block('raum', kw=1.2, cop=3.0, plus_k=1.0))][n_ % 4]; A_ = achse(t=zu_.uniform(-8, 13), sonne=zu_.uniform(0, 1.5)); pr_ = [round(zu_.uniform(4, 45), 2) for _ in A_]
        x_ = zu_.uniform(0, d_['voll_kwh']); an_ = bool(n_ % 3 == 0); glatt = planen(d_, A_, x_, an_, 0.08)
        z_ = planen(d_, A_, x_, an_, 0.08, preise=[None] * len(A_)); fp_.append(('ohne Preise', z_['an'] == glatt['an'] and abs(z_['eur'] - glatt['eur']) < 1e-9))
        t_ = {}; a_ = planen(d_, A_, x_, an_, 0.08, preise=pr_, tafeln=t_); b_ = planen(d_, [dict(s_, ct=p_, verg=p_ / 100.0) for s_, p_ in zip(A_, pr_)], x_, an_, 0.08); wert_ = lambda q_: sum(e_ * p_ for e_, p_ in zip(q_['kwh'], pr_)) / 100.0 + q_['eigen_eur']
        fp_.append(('billigster zu diesen Preisen', wert_(a_) <= min(wert_(planen(d_, A_, x_, an_, 0.08, preise=pr_, immer=i_)) for i_ in (glatt['an'], b_['an'], True, False)) + 0.02))
        c_ = planen(d_, A_, x_, an_, 0.08, preise=pr_[::-1], tafeln=t_); fp_.append(('Tafeln noch einmal benutzt', c_['an'] == planen(d_, A_, x_, an_, 0.08, preise=pr_[::-1])['an']))
        n2_ = planen(d_, A_, x_, an_, 0.08, immer=a_['an']); fp_.append(('nachgerechnet derselbe Plan', n2_['kwh'] == a_['kwh'] and abs(n2_['eigen_eur'] - a_['eigen_eur']) < 1e-9 and n2_['an'] == a_['an']))
        fp_.append(('eigene Kosten: alles ausser Strom, weniger der Rest', abs(glatt['eigen_eur'] - (glatt['eur'] - sum(e_ * (s_['ct'] / 100.0) - v_ * (s_['ct'] / 100.0 - 0.08) for e_, v_, s_ in zip(glatt['kwh'], glatt['pv_kwh'], A_)) + glatt['fehlt_kwh'] * STRAFE_EUR)) < 40.0 * VORRAT_EUR * 24))
    ck('FAHRPLAN_V1: Plan zu Preisen des Hauses', all(b_ for _n, b_ in fp_), [n_ for n_, b_ in fp_ if not b_][:5])
    k_ = dict(sp, kw=1.0); A_ = achse(t=-12.0); vor_ = planen(k_, A_, 3.0, False, 0.08, immer=True); la_ = {'arg': (k_, A_, 3.0, False, 0.08), 'plan': vor_}; bil_ = fahrplan(la_, [5.0] * len(A_)); sp_ = STRAFE_EUR
    ck('FAHRPLAN_V1: nie weniger Waerme als vorher', bil_ is not None and fahrplan(dict(la_, plan=dict(vor_, fehlt_kwh=vor_['fehlt_kwh'] - 1.0)), [5.0] * len(A_)) is None and planen(*la_['arg'], preise=[400.0 if i_ < 60 else 1.0 for i_ in range(len(A_))])['fehlt_kwh'] > vor_['fehlt_kwh'] + 1.0 and (lambda p_: p_ is None or p_['fehlt_kwh'] <= vor_['fehlt_kwh'] + NIE_KAELTER_KWH)(fahrplan(la_, [400.0 if i_ < 60 else 1.0 for i_ in range(len(A_))])), (vor_['fehlt_kwh'], bil_ and bil_['fehlt_kwh']))
    A_ = achse(t=-3.0, sonne=0.0); pr_ = [70.0 if i_ < 100 else 5.0 for i_ in range(len(A_))]; vor_ = planen(sp, A_, 14.0, False, 0.08); la_ = {'arg': (sp, A_, 14.0, False, 0.08), 'plan': vor_}; roh_ = planen(sp, A_, 14.0, False, 0.08, preise=pr_); p_ = fahrplan(la_, pr_)
    ck('FAHRPLAN_V1: der Speicher wird nicht knapper als vorher, auch wenn es sich rechnete', roh_['knapp'] > vor_['knapp'] + 5.0 and p_ is not None and p_['knapp'] <= vor_['knapp'] + NIE_KNAPPER and abs(p_['eigen_eur'] - planen(sp, A_, 14.0, False, 0.08, immer=p_['an'])['eigen_eur']) < 1e-9, (roh_['knapp'], vor_['knapp'], p_ and p_['knapp']))
    # Merker
    sp = un
    j = q0; m0 = {'stand': (j - dt.timedelta(minutes=15)).isoformat(), 'inhalt_kwh': 10.0, 'an': True, 'tage': {}}
    a = fortschreiben(sp, m0, {'switch.a': zd('on')}, 0.0, j)
    ck('Inhalt: Schalter an fuellt mit der Nennleistung', abs(a['inhalt_kwh'] - (10.0 * (1 - 0.0025) + 0.75 - 0.25 * 15 * sp['je_k'] * SICHER_UNBEKANNT)) < 2e-3, a)
    a = fortschreiben(sp, m0, {'switch.a': zd('off')}, 0.0, j); ck('Inhalt: Schalter aus leert', a['inhalt_kwh'] < 10.0 and a['an'] is False)
    a = fortschreiben(sp, dict(m0, stand=(j - dt.timedelta(hours=5)).isoformat()), {'switch.a': zd('on')}, 0.0, j); ck('Luecke von 5 h: Strom nicht dazugerechnet', a['inhalt_kwh'] < 10.0, a)
    mess = _block('speicher'); mess['leistung'] = {'messung': 'sensor.w'}; me = lesen('m', mess)
    a = fortschreiben(me, dict(m0, lief=True), {'switch.a': zd('on'), 'sensor.w': zd(20, unit_of_measurement='W')}, 0.0, j); ck('freigegeben und kein Strom mehr: voll', a['inhalt_kwh'] >= 24 * 15 * sp['je_k'], a)
    v_ = j - dt.timedelta(minutes=15); R_ = [(v_ + dt.timedelta(minutes=9), '3000'), (v_, '0'), (v_ + dt.timedelta(minutes=12), 'unavailable')]
    ck('SPEICHER_VERLAUF_V1: das Mittel nach Zeit; was unbekannt ist, zaehlt nicht mit', abs(mittel(R_, v_, j) - 3000 * 3 / 12.0) < 1e-6 and mittel([(v_, 'on'), (v_ + dt.timedelta(minutes=5), 'off')], v_, j) == 1 / 3.0 and mittel(R_[2:], v_, j) is None and mittel([], v_, j) is None and mittel(R_, j, j) is None)
    m1_ = dict(m0, stand=v_.isoformat()); f_ = lambda **k_: fortschreiben(me, m1_, {'switch.a': zd('on'), 'sensor.w': dict(zd(3000, unit_of_measurement='W'), **k_)}, 0.0, j); x_ = [f_(), f_(mittel=0.0), f_(mittel=1000.0), f_(mittel=None)]
    ck('SPEICHER_VERLAUF_V1: es zaehlt, was seit dem letzten Plan floss, nicht der Augenblick; ohne Verlauf wie bisher', abs(x_[0]['inhalt_kwh'] - x_[1]['inhalt_kwh'] - 0.75) < 2e-3 and abs(x_[2]['inhalt_kwh'] - x_[1]['inhalt_kwh'] - 0.25) < 2e-3 and x_[3] == x_[0] and [round(z_['tage'][j.date().isoformat()]['kwh'], 3) for z_ in x_] == [0.75, 0.0, 0.25, 0.75], x_)
    ck('SPEICHER_VERLAUF_V1: drei von 15 Minuten bekannt ist zu wenig; vor und nach der Zeit zaehlt nicht; ein Messfehler ist unbekannt', mittel([(v_, '5'), (v_ + dt.timedelta(minutes=3), 'unknown')], v_, j) is None and mittel([(v_ - dt.timedelta(minutes=45), '4'), (v_ + dt.timedelta(minutes=10), '1'), (j + dt.timedelta(minutes=30), '9')], v_, j) == 3.0 and mittel([(v_, '0'), (v_ + dt.timedelta(minutes=5), '1e9'), (v_ + dt.timedelta(minutes=6), '30')], v_, j, 100.0) == 270.0 / 14.0 and [hoechst(me, zd(1, unit_of_measurement=u_)) for u_ in ('W', 'kW')] == [2000.0 * me['kw'], 2.0 * me['kw']], mittel([(v_, '0'), (v_ + dt.timedelta(minutes=5), '1e9'), (v_ + dt.timedelta(minutes=6), '30')], v_, j, 100.0))
    zw_ = dict(me, messung=['a', 'b']); q_ = lambda m_, n_, u_='kW': strom_seither(zw_, {'a': dict(zd(9, unit_of_measurement=u_), mittel=m_), 'b': dict(zd(9, unit_of_measurement=u_), mittel=n_)}, 7.0)
    ck('SPEICHER_VERLAUF_V1: kW und Phasen; fehlt eine, zaehlt der Augenblick; tote Messung bleibt tot', q_(1.0, -2.0) == 3.0 and q_(1.0, None) == 7.0 and strom_seither(me, {'sensor.w': dict(zd('unavailable'), mittel=500.0)}, None) is None and strom_seither(dict(me, bauart='raum'), {'sensor.w': dict(zd(1), mittel=500.0)}, 1.5) == 1.5)
    x_ = [fortschreiben(me, dict(m1_, seit_voll={'kwh': 5.0, 'kh': 10.0}), {'switch.a': zd('on'), 'sensor.w': dict(zd(3000, unit_of_measurement='W'), **k_)}, 0.0, j)['seit_voll']['kwh'] for k_ in ({}, {'mittel': 1000.0})]; ck('SPEICHER_VERLAUF_V1: auch der Bedarf wird aus dem gelernt, was floss', x_ == [5.75, 5.25], x_)
    ju_ = q0.replace(hour=22, minute=7); f_ = lambda R__, v0_=15: mittel([(ju_ - dt.timedelta(minutes=a__), w__) for a__, w__ in R__], ju_ - dt.timedelta(minutes=v0_), ju_, None, [['22:00', '06:00']])
    x_ = [f_([(15, 'on')]), f_([(15, 'off'), (1, 'on')]), f_([(15, 'on'), (1, 'off')]), f_([(5, 'on')], 5), mittel([(ju_ - dt.timedelta(minutes=30), 'on')], ju_ - dt.timedelta(minutes=30), ju_ - dt.timedelta(minutes=15), None, [['22:00', '06:00']])]; ck('SPEICHER_VERLAUF_V1: vor dem Ladefenster floss nichts, danach zaehlt jede Minute', all(abs(a__ - b__) < 1e-9 for a__, b__ in zip(x_, (7 / 15.0, 1 / 15.0, 6 / 15.0, 1.0, 0.0))), x_)
    ck('SPEICHER_VERLAUF_V1: ist die Leistung viel zu klein eingetragen, gilt der Verlauf nicht', mittel([(v_, '0'), (v_ + dt.timedelta(minutes=9), '2500')], v_, j, 2400.0) is None)
    x_ = [fortschreiben(sp, m1_, {'switch.a': dict(zd('on'), mittel=q_)}, 0.0, j)['inhalt_kwh'] for q_ in (1.0, 0.5)]; ck('SPEICHER_VERLAUF_V1: ohne Messung zaehlt, wie lange der Schalter an war', abs(x_[0] - x_[1] - 0.125 * sp['kw'] * sp['cop']) < 2e-3, x_)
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
    r_ = [round(strom(me, {'switch.a': zd('on'), 'sensor.w': zd(x_, unit_of_measurement=u_)})[0], 6) for x_, u_ in ((2900, 'W'), (2.9, 'kW'), (0.0029, 'MW'))]
    ck(r_ == [2.9] * 3, 'MESSUNG_KW_V1: 2900 W, 2,9 kW und 0,0029 MW sind dieselbe Leistung %s' % r_)
    a = fortschreiben(me, m0, {'switch.a': zd('on'), 'sensor.w': zd(2.9, unit_of_measurement='kW')}, 0.0, j)
    ck('gemessen in kW: Tag zaehlt', abs(a['tage']['2026-12-22']['kwh'] - 0.725) < 1e-6 and abs(a['tage']['2026-12-22']['h'] - 0.25) < 1e-9 and abs(a['tage']['2026-12-22']['kh'] - 3.75) < 1e-9, a)
    a = fortschreiben(ra, None, {'switch.a': zd('off'), 'sensor.t': zd(20.75)}, 0.0, j); ck('Raum: der Fuehler sagt den Inhalt (halbe Anhebung)', abs(a['inhalt_kwh'] - ra['voll_kwh'] / 2) < 1e-3, a)
    kl = _block('raum'); kl['schalten'] = {'art': 'thermostat', 'entity': 'climate.a'}; kl = lesen('k', kl)
    Zk = {'climate.a': zd('heat', temperature=21.5, current_temperature=20.75, hvac_action='heating')}
    a = fortschreiben(kl, {'wort': 'vorladen'}, Zk, 0.0, j); ck('Thermostat: die eigene Anhebung zaehlt nicht als Wunsch', abs(a['inhalt_kwh'] - kl['voll_kwh'] / 2) < 1e-3, a)
    a = [fortschreiben(kl, dict(m0, inhalt_kwh=2.0), dict(Zk, **{'climate.a': zd('heat', temperature=20, current_temperature=x_)}), 0.0, j)['inhalt_kwh'] for x_ in (0.0, 0)]; ck('NULL_AUSSETZER_V1: 0 Grad am Thermostat heisst nicht leer', min(a) > 1.0, a)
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
    ck('Grundlast: zwei Heizungen an einem Zaehler: einmal abgezogen; Phasen zaehlen mit ihrem Betrag', [w for _n, w, _ in abzug(An(a=mess, b=mess), {'sensor.w': zd(2000)})] == [2000.0] and strom(dict(lesen('a', mess), messung=['p', 'q', 'r']), {'p': zd(700), 'q': zd(-700), 'r': zd(600)})[0] == 2.0, abzug(An(a=mess, b=mess), {'sensor.w': zd(2000)}))
    ck('Grundlast: unlesbar ist None, schon Abgezogenes nicht doppelt', abzug(An(a=zwei), {}) == [('zwei', None, 'unlesbar')] and abzug(An(a=mess), {'sensor.w': zd(5)}, ('sensor.w',)) == [])
    # rechnen
    Z = {'switch.a': zd('on'), 'sensor.t': zd(20.0)}
    alt_ = {'dinge': {k_: {'seit': (j - dt.timedelta(days=30)).isoformat()} for k_ in ('a', 'b', 'k')}}
    A, M = rechnen(geraete(an), Z, alt_, j, S, 0.08, 192)
    ck('rechnen: Worte, Last je Viertel, Merker', set(A) == {'a', 'b'} == set(M) and A['a']['wort'] in ('gern', 'aus') and A['b']['wort'] in ('vorladen', 'frei') and len(A['a']['last']) == 192, A['a']['wort'])
    so = [sum(x) for x in zip(*(planen(d, S, 0, False, 0.08)['pv_kwh'] for d in geraete(an)))]
    ck('rechnen: zusammen nie mehr Sonne als da ist', A['a']['sonne_kwh_48h'] + A['b']['sonne_kwh_48h'] <= sum(s['pv'] for s in S[:192]) + 0.11 and max(so) > 0)
    la_ = []; A3, M3 = rechnen(geraete(an), Z, alt_, j, platz(S, [0.5] * 192, 6.0), 0.08, 192, lagen=la_); n_ = {x_['id']: fahrplan(x_, [5.0 if 60 <= k_ < 90 else 40.0 for k_ in range(len(S))]) for x_ in la_}; A4, M4 = rechnen(geraete(an), Z, alt_, j, platz(S, [0.5] * 192, 6.0), 0.08, 192, wahl={i_: p_['an'] for i_, p_ in n_.items()})
    ck('FAHRPLAN_V1: Lage je Geraet, ohne die Grenze am Hausanschluss; der gewaehlte Plan steht in Last, Wort und Merker', [x_['id'] for x_ in la_] == ['b', 'a'] and all(x_['plan']['kwh'][:192] == A3[x_['id']]['last'] and 'frei' not in x_['arg'][1][0] for x_ in la_)
       and all(A4[i_]['last'] == p_['kwh'][:192] and A4[i_]['last'] != A3[i_]['last'] and A4[i_]['wort'] == ({'a': ('gern', 'aus'), 'b': ('vorladen', 'frei')}[i_][0 if p_['an'][0] else 1]) and M4[i_]['wort'] == A4[i_]['wort'] for i_, p_ in n_.items())
       and {i_: {k_: v_ for k_, v_ in m_.items() if k_ != 'wort'} for i_, m_ in M3.items()} == {i_: {k_: v_ for k_, v_ in m_.items() if k_ != 'wort'} for i_, m_ in M4.items()})
    vi_ = An(a=dict(_block('raum', kw=3), rang=1), b=dict(_block('speicher', kw=4), rang=2)); hs_ = {'a': ['1' * 24] * 2, 'b': ['1' * 18 + '0' * 6, '1' * 24]}; Sg_ = platz(achse(t=0.0, sonne=0.0), [0.5] * 192, 5.0); lh_ = []
    r1_ = rechnen(geraete(vi_), Z, alt_, j, Sg_, 0.08, 192, ohne=hs_, lagen=lh_)[0]; wa_ = {'a': [s_['ab'].hour >= 22 or s_['ab'].hour < 6 for s_ in Sg_]}; r2_ = rechnen(geraete(vi_), Z, alt_, j, Sg_, 0.08, 192, ohne=hs_, wahl=wa_)[0]
    ck('FAHRPLAN_V1: wer halb im Lastprofil steckt, verhandelt nicht und behaelt seinen Plan', [x_['id'] for x_ in lh_] == ['a'] and r1_['a']['last'] != r2_['a']['last'] and r1_['b']['kwh_48h'] == r2_['b']['kwh_48h'] > 10 and r1_['b']['voraus'] == r2_['b']['voraus'] and r1_['b']['wort'] == r2_['b']['wort'], (r1_['b']['kwh_48h'], r2_['b']['kwh_48h']))
    lb_ = []; rechnen(geraete(an), Z, alt_, j, S, 0.08, 192, lambda s_: s_ == 'ding_a', lagen=lb_); lc_ = []; rechnen(geraete(an), Z, {}, j, S, 0.08, 192, ohne={'a': ['1' * 24, '1' * 23 + '0'], 'b': ['1' * 24] * 2}, lagen=lc_)
    ck('FAHRPLAN_V1: nur was die App stellt und was ganz im Plan steht', [[x_['id'] for x_ in l_] for l_ in (lb_, lc_)] == [['a'], ['b']], [[x_['id'] for x_ in l_] for l_ in (lb_, lc_)])
    A2, M2 = rechnen(geraete(an), Z, alt_, j, S, 0.08, 192, lambda s: False)
    ck('nicht gestellt: die Last ist das, was sie von selbst tun', A2['a']['last'][0] > 0 and not A2['a']['stellt'] and M2['a']['wort'] == 'aus' and abs(sum(A2['a']['last']) - sum(A['a']['last'])) > 0)
    Ax, _ = rechnen([kl], {'climate.a': zd('heat', temperature=20, current_temperature=20)}, alt_, j, S, 0.08, 192); ck('ohne erkennbaren Strom keine Last', Ax['k']['last'] is None and not Ax['k']['gezaehlt'])
    JA_, NE_ = '1' * 24, '0' * 24; fr_ = dt.timedelta(days=(4 - j.weekday()) % 7); Sf_ = [dict(s_, ab=s_['ab'] + fr_) for s_ in S]   # ab einem Freitag
    vo_, wo_, wt_ = (rechnen(geraete(an), Z, {}, j + fr_, Sf_, 0.08, 192, ohne={'a': o_})[0]['a'] for o_ in ([JA_, JA_], [NE_, JA_], [JA_, NE_])); we_ = [s_['ab'].weekday() >= 5 for s_ in Sf_[:192]]
    ck('ABZUG_AB_V1: gezaehlt wird, was nicht mehr im Lastprofil steckt, je Werktag und Wochenende', vo_['gezaehlt'] and any(we_) and not all(we_) and wo_['last'] == [x_ if w_ else 0.0 for x_, w_ in zip(vo_['last'], we_)] and wt_['last'] == [0.0 if w_ else x_ for x_, w_ in zip(vo_['last'], we_)] and wo_['last'] != wt_['last'], we_.count(True))
    ab_ = rechnen(geraete(an), Z, {}, j + fr_, Sf_, 0.08, 192, ohne={'a': ['0' * 12 + '1' * 12] * 2})[0]['a']['last']; ck('... und je Tagesstunde', ab_ == [x_ if s_['ab'].hour >= 12 else 0.0 for x_, s_ in zip(vo_['last'], Sf_)] and ab_ != vo_['last'] and any(ab_))
    ck('... sonst nicht, auch wenn es lange eingerichtet ist', [rechnen(geraete(an), Z, alt_, j, S, 0.08, 192, ohne=o_)[0]['a']['last'] for o_ in ({'a': [NE_, NE_]}, {})] == [None, None])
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
    # VOLL_IST_VOLL_V1: im Zeitplan endet das Laden, wenn der Speicher voll ist, nicht erst mit der billigen Zeit
    nv_, An_ = lesen('sp', _block('speicher', laden=[['22:00', '06:00']])), achse(t=0.0, sonne=0.0, ct=lambda h: 20.0 if h >= 22 or h < 6 else 30.0); uv_ = lambda x_, S_: (lambda r_: (r_, _voraus(nv_, S_, r_, 192), _grund(nv_, S_, r_, 192)))(planen(nv_, S_, x_, False, 0.08))
    rv_, vv_, gv_ = uv_(0.6 * nv_['voll_kwh'], An_); la_ = [i for i in range(192) if rv_['an'][i]]; ge_ = [i for i in range(192) if vv_[i]]; st1 = sum(1 for i in la_ if i < 60); ze1 = sum(1 for i in ge_ if i < 60)
    ck('Zeitplan: geladen wird, bis der Speicher voll ist; freigegeben bleibt er bis zum Ende der billigen Zeit', st1 == 32 and 0 < ze1 < 28 and abs(ze1 * 0.25 * nv_['kw'] - sum(rv_['kwh'][i] for i in ge_ if i < 60)) <= 0.25 * nv_['kw'], (st1, ze1))
    ck('Zeitplan: der Satz nennt dieselben Zeiten wie der Balken', '%s bis %s' % (_uhr(An_[ge_[0]]['ab']), _uhr(An_[ge_[ze1 - 1] + 1]['ab'])) in gv_, gv_.encode('ascii', 'replace'))
    k1 = ge_[ze1 - 1] + 2; Nn_ = An_[k1:]; rn_ = planen(nv_, Nn_, rv_['inhalt'][k1], True, 0.08); vn_, gn_ = _voraus(nv_, Nn_, rn_, 150), _grund(nv_, Nn_, rn_, 150)
    ck('Zeitplan: eben voll geworden und noch freigegeben -- jetzt gleicht er nur aus, die naechste Nacht steht da', rn_['an'][0] and not any(vn_[:24]) and any(vn_[60:]) and gn_.startswith('gleicht nur aus'), (gn_.encode('ascii', 'replace'), sum(vn_)))
    rs_ = dict(rn_, an=[False] + rn_['an'][1:]); ck('Zeitplan: kommt das Ausgleichen erst, nennt der Satz den naechsten richtigen Lauf', '22:' in _grund(nv_, Nn_, rs_, 150) or '23:' in _grund(nv_, Nn_, rs_, 150), _grund(nv_, Nn_, rs_, 150).encode('ascii', 'replace'))
    Kn_ = [dict(s_, t=-15.0) for s_ in An_]; rk_, vk_, _g = uv_(0.0, Kn_); ck('Zeitplan: reicht die Nacht nicht, steht sie ganz da', [i for i in range(192) if vk_[i]] == [i for i in range(192) if rk_['an'][i]] and sum(vk_) == 64, sum(vk_))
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
    # URLAUB_ALLE_V1: niemand da von +6 h bis +60 h, zurueck bei +72 h
    U = achse(); weg = {'von': q0 + dt.timedelta(hours=6), 'wieder': q0 + dt.timedelta(hours=60), 'bis': q0 + dt.timedelta(hours=72), 'dk': 6.0, 'grenze': 14.0, 'speicher': True}; wega = dict(weg, auf_kwh=6.0 / ra['plus_k'] * ra['voll_kwh']); Zu = {'switch.a': zd('off'), 'sensor.t': zd(20.0), 'sensor.w': zd(0)}; mu_ = {'dinge': {}}
    Su = mit_urlaub(ra, U, wega); i6, i60 = (next(i for i, s in enumerate(U) if s['ab'] >= weg[k_]) for k_ in ('von', 'wieder'))
    pn, pu = planen(ra, U, 0.0, False, 0.08), planen(ra, Su, 0.0, False, 0.08)
    ck('Urlaub: davor wie immer, darin weniger Bedarf und nie vorgeheizt', Su[:i6] == U[:i6] and any(pn['an'][i6:i60]) and not any(pu['an'][i6:i60]) and 0 < sum(pu['kwh'][i6:i60]) < 0.75 * sum(pn['kwh'][i6:i60]), (sum(pu['kwh'][i6:i60]), sum(pn['kwh'][i6:i60])))
    auf = sum(s.get('auf', 0.0) for s in Su); ck('Urlaub: vor der Rueckkehr werden die 6 Grad wieder aufgeheizt, so schnell sie kann', abs(auf - 6.0 / ra['plus_k'] * ra['voll_kwh']) < 1e-6 and all(s.get('auf', 0) == 0 for s in Su[:i60]) and pu['kwh'][i60] > 0.99 * ra['kw'] * U[i60]['h'], auf)
    ck('Urlaub: kein Urlaub aendert nichts', mit_urlaub(ra, U, None) is U and all('auf' not in s for s in mit_urlaub(sp, U, weg)))
    R_ = lambda d, w, **k_: rechnen([d], Zu, mu_, q0, U, 0.08, 192, weg=w, **k_)[0][d['id']]['kwh_48h']
    weit = dict(weg, wieder=q0 + dt.timedelta(hours=130), bis=q0 + dt.timedelta(hours=142))
    ck('Urlaub: Speicherheizung laedt weniger, ohne Raumfuehler im Haus wie immer, ein Geraet ohne die App auch', R_(sp, weit) < R_(sp, None) == R_(sp, dict(weit, speicher=False)) and R_(ra, weit, scharf=lambda n: False) == R_(ra, None, scharf=lambda n: False) > R_(ra, weit), (R_(sp, weit), R_(sp, None)))
    st_ = lambda x: (x - q0).total_seconds() / 3600.0; ge = dict(ra, je_k_quelle='gemessen'); klein = dict(ge, kw=ra['kw'] / 1.15); w3 = [st_(rueckkehr(d_, U, weg, None, q0)['wieder']) for d_ in (dict(ge, kw=ra['kw'] * 5), klein)]
    r3 = rueckkehr(klein, U, weg, None, q0); hub = sum(max(0.0, klein['kw'] * klein['cop'] - klein['je_k'] / RAUM_ANTEIL * (19.0 - s['t'])) * s['h'] for s in U if r3['wieder'] <= s['ab'] < weg['bis'])
    ck('Urlaub: eine kleine Heizung faengt frueher an, genau so frueh, wie sie braucht; eine grosse nie spaeter als eingestellt', w3[0] == 60.0 and 6.0 < w3[1] < 60.0 and hub >= r3['auf_kwh'] > hub - 2.0 * klein['kw'] * klein['cop'], (w3, hub, r3['auf_kwh']))
    fr_ = dict(weg, von=q0, wieder=q0 + dt.timedelta(hours=5), bis=q0 + dt.timedelta(hours=5)); ck('Urlaub: begonnenes Aufheizen bleibt fuer diese Rueckkehr', st_(rueckkehr(ge, U, fr_, {'auf_bis': int(fr_['bis'].timestamp()), 'tau_h': 10.0}, q0, 20.0, 20.0)['wieder']) == 0.0 < st_(rueckkehr(ge, U, fr_, {'tau_h': 10.0}, q0, 20.0, 20.0)['wieder']) and st_(rueckkehr(ge, U, weg, {'auf_bis': 5}, q0)['wieder']) > 0.0
       and rechnen([ra], Zu, mu_, q0, U, 0.08, 192, weg=dict(weg, von=q0, wieder=q0))[1]['ra'].get('auf_bis') == int(weg['bis'].timestamp()) and 'auf_bis' not in rechnen([ra], Zu, mu_, q0, U, 0.08, 192, weg=weg)[1]['ra'])
    ws = rueckkehr(sp, U, dict(weit, vorlauf=q0, begann=weit['von']), None, q0); Sp = mit_urlaub(sp, U, ws); a_, b_ = (next(i for i, s in enumerate(U) if s['ab'] >= x_) for x_ in (ws["wieder"], q0 + dt.timedelta(hours=142)))
    ck('Urlaub: die Speicherheizung laedt zwei Naechte vor der Rueckkehr wieder, und mehr als sonst', st_(ws["wieder"]) == 94.0 and ws['von'] == q0 and Sp[a_ - 1]['t'] == U[a_ - 1]['t'] + 6.0 and Sp[a_]['t'] == U[a_]['t'] - 6.0 and Sp[b_]['t'] == U[b_]['t'], st_(ws['wieder']))
    heiss = mit_urlaub(ra, [dict(s, t=28.0, tag_c=28.0) for s in U], wega); ck('Urlaub: ist es draussen warm, heizt vor der Rueckkehr niemand auf', all(not s.get('auf') for s in heiss) and heiss[0]['t'] == 28.0)
    j7 = q0 + dt.timedelta(minutes=7); w7 = dict(weg, von=j7, vorlauf=j7)
    ck('Urlaub: gerechnet wird um :07, trotzdem zaehlt das laufende Viertel ganz zur Abwesenheit und zum begonnenen Aufheizen', all(rueckkehr(d_, U, w7, None, j7)['von'] == q0 and mit_urlaub(d_, U, rueckkehr(d_, U, w7, None, j7))[0]['t'] == U[0]['t'] + 6.0 for d_ in (ra, sp))
       and rueckkehr(ge, U, w7, {'auf_bis': int(weg['bis'].timestamp()), 'tau_h': 300.0}, j7)['wieder'] == q0 and rueckkehr(ra, U, w7, None, q0)['von'] == j7)
    Uk = [dict(s, t=-10.0) for s in U]; e7 = U[-1]['ab'] + dt.timedelta(hours=U[-1]['h']); fern = lambda d_, S_, h_: st_(rueckkehr(d_, S_, dict(weg, von=q0, wieder=e7 + dt.timedelta(hours=h_ - 1), bis=e7 + dt.timedelta(hours=h_)), None, q0)['wieder']) - st_(e7)
    zu_klein = dict(ra, kw=0.1); f_ = (fern(zu_klein, Uk, 300), fern(zu_klein, Uk, 10), fern(dict(ge, kw=ra['kw'] * 5), U, 10))
    ck('Urlaub: liegt die Rueckkehr weit hinter dem bekannten Wetter, heizt noch niemand auf; liegt sie knapp dahinter, zaehlt die Luecke mit', f_[0] == 299.0 and f_[1] < 0.0 and f_[2] == 9.0, f_)
    kurz = rueckkehr(sp, U, dict(weg, begann=q0 + dt.timedelta(hours=30)), None, q0); ck('Urlaub: war es kaum weg, aendert sich an der Speicherheizung nichts', kurz['mehr'] is False and mit_urlaub(sp, U, dict(kurz, von=q0 + dt.timedelta(hours=30))) == U, kurz)
    au_ = {'stand': (q0 - dt.timedelta(minutes=15)).isoformat(), 'inhalt_kwh': 5.0, 'seit_voll': {'kwh': 3.0, 'kh': 20.0}}; w1 = dict(weg, von=q0); mr, ms = dict(ra, messung=['sensor.w']), dict(sp, messung=['sensor.w'])
    M_ = lambda d, w, **k_: rechnen([d], Zu, {'dinge': {d['id']: au_}}, q0, U, 0.08, 192, weg=w, **k_)[1][d['id']]
    ck('Urlaub: aus der Abwesenheit lernt niemand den Bedarf, eine angefangene Ladung zaehlt nicht', M_(mr, None)['tage'] and not M_(mr, w1)['tage'] and not M_(mr, w1, scharf=lambda n: False)['tage'] and M_(ms, None)['seit_voll'] and M_(ms, w1)['seit_voll'] is None, (M_(mr, w1), M_(ms, w1)))
    # AUFHEIZEN_GEMESSEN_V1: ein gerechneter Raum faehrt durch eine Abwesenheit, alle 15 min fragt er leer_messen und rueckkehr. gewinn = so viel waermer als draussen ist er ohne Heizung
    def raum_faehrt(tau, soll=20.0, aussen=-3.0, stunden=120, d=ra, merk=None, mehr=1.0, gewinn=1.0, wie='Schalter', sieht=lambda i, t: t, haelt=14.0, wand=None):
        weg_ = {'von': q0, 'bis': q0 + dt.timedelta(hours=stunden), 'dk': 6.0, 'grenze': 14.0}; weg_['wieder'] = weg_['bis'] - dt.timedelta(hours=12)
        t = tief = tw_ = soll; m_ = dict(merk or {}); beginn, kw_, U_, kwh = None, 0.0, d['kw'] * d['cop'] / 27.0 * RAUM_ANTEIL * mehr, 0.0
        for i in range(4 * stunden):
            j = q0 + dt.timedelta(minutes=15 * i); S_ = [{'ab': j + dt.timedelta(hours=k), 'h': 1.0, 't': aussen} for k in range(168)]; f_ = sieht(i, t)
            mess = leer_messen(d, m_, f_, soll, 14.0, aussen, j, None if wie is None else d['kw'] if wie == 'Thermostat' and kw_ > 0 else kw_, wie)
            r_ = rueckkehr(d, S_, dict(weg_, von=j), dict(m_, **mess), j, f_, soll); auf_ = r_['wieder'] <= j
            m_ = dict(mess, fort=True, stand=j.isoformat(), **({'auf_bis': int(weg_['bis'].timestamp())} if auf_ else {})); beginn = stunden - i / 4.0 if auf_ and beginn is None else beginn if auf_ else None
            zu = U_ * (t - gewinn - aussen); a_, zw = (1.0, 0.0) if wand is None else (wand[0], wand[1] * U_ * (t - tw_)); heiz = min(d['kw'] * d['cop'], max(0.0, zu + zw + U_ * tau * a_ * ((soll if auf_ else haelt) - t) / 0.25))
            t += (heiz - zu - zw) * 0.25 / (U_ * tau * a_); tw_ += zw * 0.25 / (U_ * tau * (1.0 - a_)) if zw else 0.0; tief = min(tief, t); kw_ = heiz / d['cop']; kwh += kw_ * 0.25
        return round(t, 2), round(tief, 2), beginn, m_, round(kwh, 1)
    f1, f4 = raum_faehrt(90.0), raum_faehrt(15.0, d=ge); alt_ = lambda t_: [x for x in ('kuehl', 'halt', 'auf') if x in t_[3]]
    ck('Aufheizen gemessen: ein schwerer Raum ist nach einer Woche warm und war unterwegs trotzdem auf der Notgrenze', raum_faehrt(90.0, stunden=178)[0] >= 19.8 and raum_faehrt(90.0, stunden=178)[1] < 14.1, raum_faehrt(90.0, stunden=178))
    ck('Aufheizen gemessen: ein leichter Raum faengt kaum frueher an als eingestellt', f4[0] >= 19.8 and 12.0 <= f4[2] <= 18.0, f4)
    ck('Aufheizen gemessen: Auskuehlzeit und Bedarf stimmen und bleiben fuer das naechste Mal', abs(f1[3]['tau_h'] - 90.0) < 2.0 and abs(f4[3]['tau_h'] - 15.0) < 2.0 and abs(f1[3]['leer_je_k'] / ra['je_k'] - 1.0) < 0.05, (f1[3], f4[3]))
    v_ = [raum_faehrt(90.0, soll=c_, aussen=a_, stunden=178, gewinn=g_, wie=w_) for c_, a_, g_, w_ in ((24.0, 0.0, 5.0, 'Thermostat'), (22.0, 8.0, 3.0, 'Schalter'), (24.0, 3.0, 1.0, 'Schalter'), (22.0, -5.0, 0.5, None))]
    ck('Aufheizen gemessen: auch bis 22 und 24 Grad, bei mildem Wetter und mit mehr oder weniger geschenkter Waerme', all(x_[0] >= c_ - 0.2 for x_, c_ in zip(v_, (24.0, 22.0, 24.0, 22.0))), [x_[:3] for x_ in v_])
    f6 = [raum_faehrt(45.0, mehr=1.35, stunden=h_, wie=w_) for h_, w_ in ((34, 'Schalter'), (82, 'Schalter'), (120, 'Thermostat'), (120, None))]
    ck('Aufheizen gemessen: braucht der Raum ein Drittel mehr als gedacht, wird er trotzdem warm, auch wenn niemand die Leistung misst', all(x_[0] >= 19.8 for x_ in f6) and abs(f6[1][3]['leer_je_k'] / ra['je_k'] - 1.35) < 0.07, f6)
    f7 = raum_faehrt(60.0, mehr=1.7, wie='Thermostat', merk={'tau_h': 60.0}); f8 = raum_faehrt(60.0, mehr=1.7, wie='Thermostat', merk={k_: f7[3][k_] for k_ in ('tau_h', 'leer_je_k') if k_ in f7[3]})
    ck('Aufheizen gemessen: das Aufheizen selbst zeigt den Bedarf; braucht der Raum mehr als den schlechtesten Fall, faengt sie beim naechsten Mal frueher an', abs(f7[3].get('leer_je_k', 0) / ra['je_k'] - 1.7) < 0.09 and f8[0] >= 19.8 and f8[2] > f7[2] + 3.0, (f7, f8))
    fw = [raum_faehrt(90.0, aussen=0.0, mehr=1.3, stunden=h_, wand=(a_, k_)) for a_, k_ in ((0.1, 10.0), (0.2, 8.0), (0.3, 8.0)) for h_ in (58, 82, 130)]
    ck('Aufheizen gemessen: schnell warme Luft vor kalten Waenden bricht das Aufheizen nicht ab', all(x_[0] >= 19.5 for x_ in fw), [x_[:3] for x_ in fw])
    f5 = raum_faehrt(90.0, d=dict(ge, kw=ra['kw'] * 0.62)); ck('Aufheizen gemessen: reicht die Heizung kaum, kuehlt er nur so weit aus, wie sie wieder aufholt', f5[0] >= 19.5 and f5[1] > 16.0, f5[:3])
    f9 = [raum_faehrt(90.0, stunden=178, sieht=x_)[:3] for x_ in (lambda i, t: None if i > 400 else t, lambda i, t: None if i % 8 == 3 else t, lambda i, t: 20.0, lambda i, t: 20.0 if i > 40 else t)]
    ck('Aufheizen gemessen: Raumfuehler tot, zeitweise tot oder stehengeblieben -- der Raum wird trotzdem warm', all(x_[0] >= 19.5 for x_ in f9), f9)
    fx, fy = [raum_faehrt(150.0, d=ge, stunden=82, aussen=3.0, merk={'tau_h': 150.0}, sieht=x_) for x_ in (lambda i, t: -15.0 if i == 30 else t, lambda i, t: t)]; ck('Aufheizen gemessen: ein einzelner Fehlwert laesst nicht bis zur Rueckkehr durchheizen', fx[0] >= 19.8 and fx[2] < fy[2] + 6.0 and fx[4] < fy[4] + 3.0, (fx, fy))
    lm_ = lambda t_: leer_messen(ge, {'fort': True, 'tief': 15.0, 'tau_h': 80.0, 'hoechst': 20.0, 'stand': q0.isoformat(), 'kuehl': {'ab': 19.0, 'kh': 60.0, 'kwh': 0.0, 'h': 4.0, 'bis': q0.isoformat()}}, t_, 20.0, 14.0, 0.0, q0 + dt.timedelta(minutes=15), 0.0, 'Schalter')
    ck('Aufheizen gemessen: faellt nach dem Heizen nur die warme Luft, ist das kein Auskuehlen; erst ein neuer Tiefststand zaehlt', lm_(16.0)['tau_h'] == 80.0 and lm_(16.0)['tief'] == 15.0 and lm_(14.9)['tau_h'] < 40.0 and lm_(14.9)['tief'] == 14.9, (lm_(16.0), lm_(14.9)))
    fh = raum_faehrt(45.0, d=ge, wie='Thermostat', stunden=240, haelt=16.0); ck('Aufheizen gemessen: ein Klimageraet, das nicht unter 16 Grad geht, haelt dort -- das ist kein Auskuehlen', fh[0] >= 19.8 and fh[3]['tau_h'] < 60.0, fh)
    zu_ = {'bis': (q0 - dt.timedelta(minutes=15)).isoformat(), 'kwh': 0.0, 'h': 5.75}; au2 = {'fort': True, 'stand': zu_['bis'], 'hoechst': 19.0, 'kuehl': dict(zu_, ab=20.0, kh=100.0), 'halt': dict(zu_, ab=14.0, kh=80.0, kwh=5.0), 'tau_h': 70.0}
    A_ = lambda t_=17.0, kw_=0.0, wie_='Schalter', **k_: leer_messen(ra, dict(au2, **k_), t_, 20.0, 14.0, -3.0, q0, kw_, wie_); alt1 = (q0 - dt.timedelta(hours=4)).isoformat()
    ck('Aufheizen gemessen: ausgekuehlt wird nur ohne Heizung, ab 1,5 Grad, hoechstens 3 Stunden ohne Fuehler', A_()['tau_h'] == round((100.0 + 19.0 * 0.25) / 3.0, 1) and A_(kw_=0.5)['tau_h'] == 70.0 == A_(t_=19.0)['tau_h'] == A_(auf_bis=1)['tau_h'] and 'kuehl' not in A_(kw_=0.5)
       and A_(kuehl=dict(au2['kuehl'], bis=alt1))['kuehl']['ab'] == 17.0 and A_(t_=None)['kuehl'] == au2['kuehl'] and A_(kuehl={})['kuehl']['ab'] == 17.0, (A_(), A_(kw_=0.5), A_(t_=19.0)))
    ck('Aufheizen gemessen: der Strom an der Notgrenze zaehlt ab 6 Stunden, vom Thermostat nie, hoechstens das 2,5-fache', abs(A_(t_=14.0, kw_=0.4)['leer_je_k'] - 5.1 / 84.0) < 1e-4 and 'leer_je_k' not in A_(t_=14.0, kw_=0.4, wie_='Thermostat') and 'leer_je_k' not in A_(t_=14.0, halt=dict(au2['halt'], h=5.5))
       and abs(A_(t_=14.0, halt=dict(au2['halt'], kwh=50.0))['leer_je_k'] - 2.5 * ra['je_k']) < 1e-4, A_(t_=14.0, kw_=0.4))
    kt = _block('raum'); kt['schalten'] = {'art': 'thermostat', 'entity': 'climate.a'}; kt = lesen('k', kt); Zt = lambda s_, z_='heat', t_=20.0: {'climate.a': dict(zd(z_), attributes={'temperature': s_, 'current_temperature': t_})}
    Rt = lambda Z_, w_, alt_: rechnen([kt], Z_, {'dinge': {'k': alt_}}, q0, U, 0.08, 192, weg=w_); wg = dict(weg, von=q0); so_ = lambda *x_: max(Rt(*x_)[1]['k']['solls'].values()); tag_ = {'wort': 'frei', 'solls': {'2025-01-01T10': 22.0}}
    ck('Aufheizen gemessen: das Soll kommt aus dem Alltag -- nicht von der Notgrenze, nicht aus der Kuehlung, nicht vom ersten Lauf danach, nicht vom Vorladen, nicht nur aus der Nacht', so_(Zt(22.0), None, {}) == 22.0 == so_(Zt(23.5), None, {'wort': 'vorladen'})
       and so_(Zt(17.0), None, tag_) == 22.0 == so_(Zt(26.0, 'cool'), None, tag_) == so_({}, None, tag_) and Rt(Zt(14.0, t_=15.0), wg, tag_)[1]['k']['solls'] == tag_['solls'] == Rt(Zt(14.0), None, dict(tag_, fort=True))[1]['k']['solls'], Rt(Zt(17.0), None, tag_)[1]['k'])
    mk_ = {'fort': True, 'stand': (q0 - dt.timedelta(minutes=15)).isoformat(), 'tau_h': 45.0, 'tief': 17.0, 'hoechst': 20.0, 'kuehl': {'ab': 20.0, 'kh': 400.0, 'kwh': 0.0, 'h': 20.0, 'bis': (q0 - dt.timedelta(minutes=15)).isoformat()}}
    K_ = lambda s_, t_: Rt({'climate.a': dict(zd('heat'), attributes={'temperature': s_, 'current_temperature': t_, 'hvac_action': 'idle'})}, wg, mk_)[1]['k']
    ck('Aufheizen gemessen: ein Thermostat, das nur bis 16 Grad geht, haelt dort; das Halten zaehlt nicht als Auskuehlen', K_(16.0, 16.2)['tau_h'] == 45.0 and K_(14.0, 16.2)['tau_h'] > 90.0, (K_(16.0, 16.2), K_(14.0, 16.2)))
    vi_ = {'2025-01-%02dT%02d' % (1 + i // 24, i % 24): (25.0 if i < 5 else 21.0) for i in range(40)}; ck('Aufheizen gemessen: es zaehlen die letzten 24 Stunden mit Angabe', so_(Zt(20.0), None, {'wort': 'frei', 'solls': vi_}) == 21.0 and len(Rt(Zt(20.0), None, {'wort': 'frei', 'solls': vi_})[1]['k']['solls']) == 24)
    ck('Aufheizen gemessen: eine kaputte Tabelle stuerzt nicht ab', all(so_(Zt(20.0), None, dict(tag_, solls=x_)) == 20.0 for x_ in ([], [1], 'x', 7, {'a': 'x'})))
    la_ = lambda x, **k_: _zeit(rechnen([kt], Zt(14.0, t_=14.0), dict({'dinge': {'k': x}}, **k_), q0, U, 0.08, 192, weg=wg)[0]['k']['wieder']); mh = dict(tag_, tau_h=20.0, leer_je_k=kt['je_k'], fort=True)
    ck('Aufheizen gemessen: ein Raum, der 22 Grad soll oder langsam auskuehlt, faengt frueher an', la_(dict(mh, tau_h=60.0)) < la_(dict(mh, tau_h=60.0, solls={'x': 20.0})) < la_(mh), [la_(dict(mh, tau_h=60.0)), la_(mh)])
    ck('Aufheizen gemessen: hat der Mensch das Lernen angehalten, gilt die Annahme', la_(mh, lernen_aus=True) < la_(mh) and Rt(Zt(20.0), None, mh)[1]['k']['tau_h'] == 20.0 == Rt(Zt(14.0, t_=14.0), wg, mh)[1]['k']['tau_h'], (la_(mh), la_(mh, lernen_aus=True)))
    w8 = rueckkehr(ge, U, wg, {'auf_bis': int(weg['bis'].timestamp()), 'tau_h': 300.0, 'hoechst': 15.0}, q0, 18.0, 20.0); ck('Aufheizen gemessen: hat es begonnen, zaehlt nur noch, was fehlt', w8['wieder'] == q0 and abs(w8['auf_kwh'] - 2.0 * 300.0 * ge['je_k'] / RAUM_ANTEIL) < 1e-9, w8)
    # URLAUB_WUNSCH_V1: niemand kennt das Soll -- im Haus mit Wunsch 17 Grad (Notgrenze 14, im Mittel 1 Grad kuehler) wird der Raum wieder 17 Grad warm, nicht 15; ohne diese Angabe wie bisher dk Grad darueber
    wk = dict(wg, dk=1.0, soll=17.0); r9 = [rueckkehr(ge, U, x_, None, q0, None, s_)['dk'] for x_, s_ in ((wk, None), (wk, 21.0), (dict(wg, dk=1.0), None), (wg, None))]; h9 = [Rt(Zt(14.0, t_=14.5), x_, {})[1]['k'].get('hoechst') for x_ in (wk, wg)]
    ck('Urlaub: kennt niemand das Soll, gilt die Wunschtemperatur des Hauses', r9 == [3.0, 7.0, 1.0, 6.0] and 16.5 < h9[0] <= 17.0 and 19.5 < h9[1] <= 20.0, (r9, h9))
    # GRENZE_STROMHEIZUNG_V1: drei Speicher zu 3 kW wollen in dieselben billigen Stunden, der Hausanschluss traegt weniger
    trio = [lesen(n, _block('speicher')) for n in ('g1', 'g2', 'g3')]; [d.update(stellweg='ding_' + d['id']) for d in trio]
    dunkel = achse(t=3.0, sonne=0.0); heim_ = [2.0 if s['ab'].hour in (18, 19, 20) else 0.5 for s in dunkel[:192]]
    def zieht(S_, sch=lambda n: True, L_=trio):
        A_, _m = rechnen(L_, {}, {'dinge': {d['id']: {'seit': (q0 - dt.timedelta(days=30)).isoformat(), 'inhalt_kwh': 12.0, 'stand': q0.isoformat()} for d in L_}}, q0, S_, 0.08, 192, sch)
        return [4.0 * sum(a['last'][k] for a in A_.values()) for k in range(192)], sum(a['fehlt_kwh_48h'] for a in A_.values()), A_
    frei_, eng_ = zieht(dunkel), zieht(platz(dunkel, heim_, 7.0)); zu = lambda X_, g=7.0: max(a + b for a, b in zip(X_[0], heim_)) - g
    ck('Grenze: ohne sie laden alle zugleich, mit ihr passt es, und keine Waerme fehlt', zu(frei_) > 2.0 and zu(eng_) < 0.05 and eng_[1] <= frei_[1] + 0.05 and abs(sum(eng_[0]) - sum(frei_[0])) < 0.12 * sum(frei_[0]), (zu(frei_), zu(eng_), frei_[1], eng_[1], sum(eng_[0]), sum(frei_[0])))
    ck('Grenze: keine eingetragen heisst dieselbe Rechnung', platz(dunkel, heim_, None) is dunkel and zieht(platz(dunkel, heim_, 99.0))[0] == frei_[0])
    knapp = zieht(platz(dunkel, heim_, 2.0)); ck('Grenze: passt keine Heizung darunter, wird es trotzdem warm', knapp[1] <= frei_[1] + 0.05 and sum(knapp[0]) > 0.8 * sum(frei_[0]), (frei_[1], knapp[1], sum(knapp[0])))
    halb_ = zieht(platz(dunkel, heim_, 7.0), lambda n: n != 'ding_g3'); ck('Grenze: was die App nicht stellt, belegt den Anschluss zuerst', zu(halb_) < 0.05, zu(halb_))
    hell = [dict(s, frei=0.0) for s in achse(sonne=1.2)]; rh = planen(sp, hell, 12.0, False, 0.08); ck('Grenze: Strom vom Dach braucht den Hausanschluss nicht', sum(rh['pv_kwh']) >= sum(rv['pv_kwh']) - 0.01 and rh['fehlt_kwh'] < 0.01, (sum(rh['pv_kwh']), sum(rv['pv_kwh']), rh['eur']))
    kn_ = [dict(s, ct=20.0 if i < 8 else 30.0, frei=0.5) for i, s in enumerate(dunkel)]; ck('Grenze: laeuft sie schon, schaltet ein knappes Viertel sie nicht aus; steht sie, wartet sie', planen(trio[0], kn_[:1] + [dict(s, frei=9.0) for s in kn_[1:]], 9.0, True, 0.08)['an'][0] and not planen(trio[0], kn_[:1] + [dict(s, frei=9.0) for s in kn_[1:]], 9.0, False, 0.08)['an'][0])
    pl = platz(dunkel, heim_, 7.0); ck('Grenze: hinter dem Plan zaehlt die uebliche Last der Stunde', all(abs(s['frei'] - (5.0 if s['ab'].hour in (18, 19, 20) else 6.5)) < 1e-9 for s in pl[192:]) and abs(pl[0]['frei'] - 1.25) < 1e-9 and platz(dunkel, [9.0] * 192, 7.0)[0]['frei'] == 0.0)
    # GRENZE_FENSTER_V1: vorn zwei, die jederzeit laden duerfen, dahinter eine nur von 22 bis 6 Uhr. Alle wollen in die billige Nacht, der Hausanschluss traegt dort nur eine
    nur_n = dict(lesen('g3', _block('speicher', laden=[['22:00', '06:00']])), stellweg='ding_g3'); kalt_ = achse(t=0.0, sonne=0.0); gl = globals(); drei = (trio[0], trio[1], nur_n); alle_ = lambda n: True

    def fz(an, S_, L_=drei, sch=alle_, x_=8.0):
        """-> (Auskunft, {Geraet: fehlende kWh Waerme in 24 h}, kWh ueber der Grenze in 24 h)"""
        gl['GRENZE_FENSTER'] = an
        try:
            A_ = rechnen(list(L_), {}, {'dinge': {d['id']: {'seit': (q0 - dt.timedelta(days=30)).isoformat(), 'inhalt_kwh': x_, 'stand': q0.isoformat()} for d in L_}}, q0, S_, 0.08, 192, sch)[0]
        finally:
            gl['GRENZE_FENSTER'] = True
        zug = [sum(A_[d['id']]['last'][k] for d in L_) for k in range(96)]
        return A_, {d['id']: fehlt_bald(d, S_, x_, A_[d['id']]['last']) for d in L_}, sum(max(0.0, x - s.get('frei', 99.0)) for x, s in zip(zug, S_))
    nacht = platz(kalt_, heim_, 4.0); v_, t_ = fz(False, nacht), fz(True, nacht); fehl_ = lambda X_: sum(X_[1].values()) + X_[2]
    ck('Grenze: wer nur nachts laden darf, kommt zuerst dran, und den anderen fehlt nichts', fehl_(v_) > fehl_(t_) + 1.0 and all(t_[1][i] <= v_[1][i] + 0.0101 for i in ('g1', 'g2')), (v_[1:], t_[1:]))
    ck('Grenze: Fenster egal, solange keine eingetragen ist oder genug Platz bleibt', fz(True, kalt_) == fz(False, kalt_) and fz(True, platz(kalt_, heim_, 99.0)) == fz(False, platz(kalt_, heim_, 99.0)))
    ck('Grenze: was von selbst heizt, bleibt auch vor einem Ladefenster', [v['d']['id'] for v in _fenster_zuerst([{'d': trio[0], 'stellt': False}, {'d': trio[1], 'stellt': True}, {'d': nur_n, 'stellt': True}])] == ['g1', 'g3', 'g2'])
    ck('Grenze: der Satz nennt den Hausanschluss nur, wenn es an ihm liegt', 'Hausanschluss' in fz(False, platz(kalt_, heim_, 2.0))[0]['g3']['grund'] and 'Hausanschluss' not in t_[0]['g3']['grund'] and 'Hausanschluss' not in fz(True, platz(kalt_, heim_, 99.0), (dict(nur_n, kw=0.5),))[0]['g3']['grund'], (fz(False, platz(kalt_, heim_, 2.0))[0]['g3']['grund'], t_[0]['g3']['grund']))
    echt_ = _reihe; zahl_ = []   # ein Tausch, bei dem einer ohne Fenster kaelter wuerde (an 4000 Zufallshaeusern kam das nie vor): der zweite Durchgang nimmt g1 den Strom, spart aber insgesamt
    def boese(V_, S_, vg_, *_a):
        R_, u_ = echt_(V_, S_, vg_); zahl_.append(1)
        return (R_, u_) if len(zahl_) == 1 else (dict(R_, g1=dict(R_['g1'], rl=dict(R_['g1']['rl'], kwh=[0.0] * len(S_)))), -999.0)
    gl['_reihe'] = boese
    try:
        schlecht = fz(True, nacht)
    finally:
        gl['_reihe'] = echt_
    ck('Grenze: ein Tausch, der eine ohne Fenster kaelter macht, gilt nicht', len(zahl_) == 2 and schlecht[0] == v_[0], schlecht[1:])
    # LAEUFT_WIRKLICH_V1: vom Treiber abgeworfen heisst nicht mehr laufend
    vl_ = [dict(s, frei=0.5 if i < 1 else 9.0) for i, s in enumerate(dunkel)]; lw = lambda p_: rechnen([trio[0]], {}, {'dinge': {'g1': {'wort': 'gern', 'inhalt_kwh': 9.0, 'stand': q0.isoformat()}}}, q0, [dict(s, ct=20.0 if i < 8 else 30.0) for i, s in enumerate(vl_)], 0.08, 192, lambda n: True, None, p_)[0]['g1']['wort']
    ck('Grenze: laeuft sie, laedt sie weiter; hat der Treiber sie ausgeschaltet, wartet der Plan', lw(None) == lw(lambda n: False) == lw(lambda n: n == 'ding_g2') == 'gern' and lw(lambda n: n == 'ding_g1') == 'aus', (lw(None), lw(lambda n: n == 'ding_g1')))
    return T


MUTANTEN = (
    ('FUEHLER_ECHT_V1: 3276,7 Grad im Raum gilt als warm', ' or t > norm.hoechstens(60.0) else t', ' else t'), ('FUEHLER_ECHT_V1: der Rueckweg laesst eine Grenze stehen', 't > norm.hoechstens(60.0)', 't > 60.0'),
    ('NULL_AUSSETZER_V1: 0 Grad gilt', 'abs(t) < 1.0 or ', ''), ('NULL_AUSSETZER_V1: 0 Grad am Thermostat laedt', "t_, s_ = grad_echt(_zahl(a.get('current_temperature'))), ", "t_, s_ = _zahl(a.get('current_temperature')), "),
    ('DRAUSSEN_V1: die eigene Grenze egal', "tag_c >= d.get('grenze', GRENZE_C)", 'tag_c >= GRENZE_C'), ('FUEHLER_KLIMA_V1: der Zustand statt der Messung', "if e.split('.', 1)[0] in ('climate', 'water_heater') else z.get('state')", "if False else z.get('state')"),
    ('Zeitplan: Satz nur zum ersten Lauf', "k, j = L[0] if L[0][0] == 0 else next((x for x in L if x[1]), L[0])", 'k, j = L[0]'),
    ('Zeitplan: voll zaehlt als laden', "if d['bauart'] != 'speicher' or r['kwh'][i] >= 0.5 * d['kw'] * S[i]['h']", 'if True'), ('Zeitplan: Satz bis zum Ende der Freigabe', "            L.append((V[0], V[-1] + 1))", "            L.append((V[0], j if S[0]['h'] > 1 else V[-1] + 2))"),
    ('Zeitplan: ausgleichen als laden', "        elif any(e > 1e-6 for e in r['kwh'][k:j]):\n            L.append((k, None))", "        elif any(e > 1e-6 for e in r['kwh'][k:j]):\n            L.append((k, j))"),
    ('Aufheizen: feste Auskuehlzeit', "tau = _zahl(alt.get('tau_h')) or TAU_RAUM_H", 'tau = TAU_RAUM_H'), ('Aufheizen: immer 20 Grad', "soll = weg.get('soll', grenze + weg['dk']) if soll is None else soll", "soll = grenze + weg['dk']"), ('Urlaub: ohne Soll nur wenig ueber die Notgrenze', "soll = weg.get('soll', grenze + weg['dk'])", "soll = grenze + weg['dk']"), ('Urlaub: die Messung kennt den Wunsch nicht', "weg.get('soll', weg['grenze'] + weg['dk'])", "weg['grenze'] + weg['dk']"),
    ('Aufheizen: geschenkte Waerme wie im Alltag', 'draussen = t_aussen + GEWINN_LEER_K', 'draussen = t_aussen + soll - GRENZE_C'), ('Aufheizen: Bedarf wie im Alltag', 'max(0.0, soll - GEWINN_LEER_K - s[', 'max(0.0, GRENZE_C - s['),
    ('Aufheizen: misst bei laufender Heizung', "was == 'kuehl' and (kw or 0.0) > KUEHL_AUS * d['kw'] or ", ''), ('Aufheizen: Luecke egal', 'if not 0 <= e <= KUEHL_LUECKE_H:', 'if False:'), ('Aufheizen: zu frueh gemessen', 'KUEHL_MIN_K = 1.5', 'KUEHL_MIN_K = 0.5'),
    ('Aufheizen: Thermostat als Leistung', "was == 'halt' and wie == 'Thermostat' or ", ''), ('Aufheizen: Mehrbedarf ohne Grenze', "min(LERN_KLEMME[1] * d['je_k'], max(LERN_KLEMME[0] * d['je_k'], x))", 'x'), ('Aufheizen: Mehrbedarf sofort', 'HALT_H = 6.0', 'HALT_H = 0.2'),
    ('Aufheizen: Mehrbedarf egal', "je_k = _zahl(alt.get('leer_je_k')) or 0.0", 'je_k = 0.0'), ('Aufheizen: ohne Messung kein schlechtester Fall', "max(d['je_k'] / RAUM_ANTEIL, je_k)", "max(d['je_k'], je_k)"),
    ('Aufheizen: das Thermostat haelt ueber der Notgrenze', "max(weg['grenze'], steht or 0.0)", "weg['grenze']"), ('Aufheizen: die Messung senkt den Bedarf', "max(d['je_k'] / RAUM_ANTEIL, je_k)", "je_k or d['je_k'] / RAUM_ANTEIL"), ('Aufheizen: fallende Luft zaehlt als Auskuehlen', "was == 'kuehl' and neu_tief and", "was == 'kuehl' and"),
    ('Aufheizen: falsche Tabelle stuerzt ab', "alt['solls'] if isinstance(alt.get('solls'), dict) else {}", "alt.get('solls') or {}"),
    ('Aufheizen: lernt nicht beim Aufheizen', "elif was == 'auf' and dt_ >=", "elif False and dt_ >="), ('Aufheizen: Fuehler steht still', "raum = min(raum, _zahl(alt.get('hoechst')) or raum)", 'pass'), ('Aufheizen: Fuehler tot verwirft die Messung', 'return dict(r, **lauf)', 'return r'),
    ('Aufheizen: Fehlwert heizt durch', '(ab is None or (ab - da).total_seconds() < ZURUECK_H * 3600.0)', 'True'), ('Aufheizen: Soll der Notgrenze', "(fort or alt.get('fort') or ruht(d, Z))", '(ruht(d, Z))'), ('Aufheizen: Soll vom ersten Lauf danach', "fort or alt.get('fort') or ruht", 'fort or ruht'),
    ('Aufheizen: Soll der Kuehlung', "alt.get('fort') or ruht(d, Z))", "alt.get('fort'))"), ('Aufheizen: Soll nur von jetzt', 'for k in sorted(solls)[-24:]', 'for k in sorted(solls)[-1:]'), ('Aufheizen: Soll fuer immer', 'for k in sorted(solls)[-24:]', 'for k in sorted(solls)'),
    ('Aufheizen: Lernen angehalten egal', "{'tau_h': None, 'leer_je_k': None} if m.get('lernen_aus') else {}", '{}'), ('Aufheizen: vergisst', "for k in ('tau_h', 'leer_je_k') if", 'for k in () if'), ('Aufheizen: begonnen zaehlt voll', 'max(0.0, soll - ist)', 'max(0.0, soll - raum)'),
    ('Urlaub: heizt vor', " and not s.get('weg'))", ')'), ('Urlaub: kein Aufheizen', "s['auf'] = e =", 'e ='), ('Urlaub: voller Bedarf', "t=s['t'] + weg['dk'], weg", "t=s['t'], weg"),
    ('Urlaub: heizt immer gleich lang vor', "w['wieder'] = min(w['wieder'], ab)", "pass"), ('Urlaub: Aufheizen vergisst', "if alt.get('auf_bis') == int(bis.timestamp()) and", 'if False and'), ('Urlaub: Speicher ohne Zuschlag', "s['t'] -= weg['dk']", 'pass'),
    ('Urlaub: wer selbst stellt, verfaelscht', "for s in Sd[:96]), fort)", "for s in Sd[:96]), fort and w_ is not None)"),
    ('Urlaub: lernt daraus', 'and not ruht(d, Z) and not weg:', 'and not ruht(d, Z):'), ('Urlaub: Speicher ohne Raumfuehler', "(d['bauart'] == 'raum' or (weg or {}).get('speicher'))", 'True'), ('Urlaub: ohne die App', 'w_ = weg if stellt and (', 'w_ = weg if (' ),
    ('Urlaub: angefangene Ladung zaehlt', "if isinstance(alt.get('seit_voll'), dict) and not weg else", "if isinstance(alt.get('seit_voll'), dict) else"),   # (Name, alt, neu): jeder muss den Selbsttest rot machen
    ('Verguetung vergessen', "sonne * s.get('verg', verguetung) + (e - sonne)", 'sonne * s["ct"] / 100.0 + (e - sonne)'),
    ('Verguetung je Schritt egal', "s.get('verg', verguetung) + (e", 'verguetung + (e'),
    ('Anhalten ohne Wirkung', "None if m.get('lernen_aus') else gelernt(d, alt or {})", 'gelernt(d, alt or {})'),
    ('Fenster egal', "F = [erlaubt(d['laden'], s['ab']) and", 'F = [True and'),
    ('Raum im Sommer', 'spe or n > 0.0 and', 'spe or'),
    ('Grenze: egal', "ZUVIEL_EUR = 1.5 ", 'ZUVIEL_EUR = 0.0 '), ('Grenze: wichtiger als Waerme', " + fehl / cop) * ZUVIEL_EUR", ") * ZUVIEL_EUR"), ('Grenze: jeder fuer sich', "s['frei'] = max(0.0, s['frei'] - (x - e))", 'pass'),
    ('Grenze: bricht laufende ab', '0.0 if k == 0 and an and an0 else ', ''), ('Grenze: Sonne zaehlt mit', "max(0.0, e - sonne - s['frei'])", "max(0.0, e - s['frei'])"), ('Grenze: Haushalt egal', "grenze_kw - (max(0.0, last_kw[k]) if k < len(last_kw) else mittel.get(s['ab'].hour, alle))", 'grenze_kw'),
    ('Grenze: das Ungestellte kommt nach seinem Rang', "L = sorted(L, key=lambda d: bool(scharf(d['stellweg'])))", 'pass'), ('Grenze: hinter dem Plan leer', "mittel.get(s['ab'].hour, alle)", '0.0'), 
    ('Strafe weg', 'fehl * STRAFE_EUR, max', 'fehl * 0.0, max'),
    ('Vorrat weg', 'VORRAT_H, VORRAT_EUR = 8.0', 'VORRAT_H, VORRAT_EUR = 0.0'),
    ('Startkosten weg', 'START_EUR = 0.02', 'START_EUR = 0.0'),
    ('Verlust umgekehrt', "(1.0 - min(1.0, d['verlust_h'] * s['h']))", "(1.0 + min(1.0, d['verlust_h'] * s['h']))"),
    ('Voll-Erkennung weg', "x = max(x, min([d['voll_kwh'], 24.0 * n_tag] + ([] if tag_kwh is None else [tag_kwh])))", 'pass'),
    ('Milder Tag zaehlt nicht', '[] if tag_kwh is None else [tag_kwh]', '[]'),
    ('kW als W', "{'kW': 1000.0, 'MW': 1000000.0}.get(((Z.get(e)", "{}.get(((Z.get(e)"),
    ('tote Messung faellt auf Schalter', 'return None, None   # die Messung', 'pass   # die Messung'),
    ('Luecke egal', 'if std <= LUECKE_H and offen', 'if True and offen'),
    ('Anhebung als Wunsch', "s_ -= d['plus_k']", 's_ -= 0.0'),
    ('halbe Tage lernen', "t.get('h', 0) >= LERN_TAG_H", 'True'),
    ('Klemme weg', 'r = max(LERN_KLEMME[0], min(LERN_KLEMME[1], ', 'r = max(0.0, min(99.0, '),
    ('Sonne doppelt vergeben', "s['pv'] = max(0.0, s['pv'] - e)", 'pass'),
    ('ungestellt wie gestellt', "rl = r if v['stellt'] else", 'rl = r if True else'),
    ('Last ohne Beleg', 'if zaehlt else None, ', 'if True else None, '),
    ('Rang egal', "key=lambda d: (d['rang'], str(d['id']))", "key=lambda d: str(d['id'])"),
    ('Grundlast doppelt', "if any(e in schon for e in d['messung']):", 'if False:'),
    ('voller Speicher zieht weiter', ">= 0.98 * d['voll_kwh']", ">= 9.0 * d['voll_kwh']"),
    ('Weitblick faellt weg', "'pv': max(0.0, u or 0.0)", "'pv': 0.0"),
    ('nie geladen gilt als voll', "lief = frei and wie == 'gemessen' and (kw >= grenze or", "lief = frei and wie == 'gemessen' and (True or"),
    ('eben freigegeben gilt als voll', 'lief and frei_vorher and kw', 'lief and kw'),
    ('Voll ausserhalb des Fensters', "kw < grenze and erlaubt(d['laden'], jetzt):", 'kw < grenze:'),
    ('fuellt ausserhalb des Fensters', "offen = wie == 'gemessen' or erlaubt(d['laden'], jetzt)", 'offen = True'),
    ('Kuehlen als Heizen', "and not ruht(d, Z) and not weg:", 'and not weg:'),
    ('Last trotz Thermostat aus', "if v['ruhig'] else mit_urlaub(", 'if False else mit_urlaub('),
    ('gleich mitgezaehlt', '>= PROFIL_TAGE * 86400', '>= 0'), ('was die Zeitreihe weiss, zaehlt nicht', "if isinstance(ohne, dict) else", "if False else"), ('Werktag und Wochenende vertauscht', "x if zt[s['ab'].weekday() >= 5]", "x if zt[s['ab'].weekday() < 5]"), ('nur die Tagesart', "[s['ab'].hour] == '1'", "[0] == '1'"),
    ('Phasen mit Vorzeichen', '(abs(x) if len(v) > 1 else x)', 'x'), ('ein Zaehler, zwei Abzuege', "        schon.update(d['messung'])", "        pass"),
    ('Wort trotz nicht gestellt', "neu['wort'] = wort if stellt else aus", "neu['wort'] = ein"),
    ('gemessener Bedarf ohne Reserve', "sicher=SICHER if d['bauart']", "sicher=1.0 if d['bauart']"),
    ('Raum-Masse nicht mitskaliert', "voll_kwh=d['voll_kwh'] * (f if", "voll_kwh=d['voll_kwh'] * (1.0 if"),
    ('ein Ofen genuegt', "/ max(1, len(d['kontakte']))", '/ 1'),
    ('Grundlast im Sperrfenster', 'and not erlaubt(d[\'laden\'], jetzt or', 'and not (True or'),
    ('Startzustand egal', 'war = max(0.0, min(voll, x0)), bool(an0)', 'war = max(0.0, min(voll, x0)), False'),
    ('Reserve weg', 'SICHER_UNBEKANNT if art', '1.0 if art'),
    ('Tagessumme als Bedarf', "if d['bauart'] == 'speicher':\n        v = ", "if False:\n        v = "),
    ('Ladung nie abgeschlossen', "elif seit['kh'] >= LERN_LADUNG_KH and", 'elif False and'),
    ('Urlaub: laufendes Viertel zaehlt als zu Hause', "        w['von'] = min(weg['von'], da)\n", "        pass\n"),
    ('Urlaub: Speicherheizung, laufendes Viertel zu Hause', "min(v_, da) if v_ <= jetzt else v_", "v_"),
    ('Urlaub: begonnenes Aufheizen ab dem naechsten Viertel', "ab, w['auf_kwh'] = da, je_k", "ab, w['auf_kwh'] = jetzt, je_k"),
    ('Urlaub: heizt im Sommer auf', "                s['auf'] = 0.0\n", "                pass\n"),
    ('Urlaub: heizt schon Wochen vorher auf', "if luecke >= SPEICHER_AUF_H or hat", "if hat"),
    ('Urlaub: Luecke hinter dem Wetter zaehlt nicht', "hat = frei(S[-1]) * luecke", "hat = 0.0"),
    ('Fenster zuerst: nie', 'W = _fenster_zuerst(V) if eng and', 'W = V if eng and'), ('Fenster zuerst: auch vor dem, was von selbst heizt', "key=lambda v: (v['stellt'], v['stellt'] and not v['d']['laden'])", "key=lambda v: not v['d']['laden']"),
    ('Fenster zuerst: auf Kosten der anderen', "if all(F2[v['d']['id']] <= F[v['d']['id']] + FENSTER_TOLERANZ for v in V if not v['d']['laden']) and", 'if'), ('Satz: Hausanschluss ist immer schuld', "R[d['id']]['zuviel'] > KNAPP_KWH", 'True'),
    ('abgeworfen gilt als laufend', "and not (LAEUFT_WIRKLICH and", "and not (False and"),
    ('Verlauf: der Augenblick zaehlt fuer die ganze Zeit', "km = strom_seither(d, Z, kw)", "km = kw"), ('Verlauf: beim Lernen zaehlt der Augenblick', "t['kwh'] + km * std", "t['kwh'] + kw * std"),
    ('Verlauf: jeder Wert zaehlt gleich lang', "s += v * d_; h += d_", "s += v; h += 1.0"), ('Verlauf: ein kurzer Rest gilt fuers Ganze', "return s / h if h > 0.5 * (bis - von).total_seconds() > 0 else None", "return s / h if h > 0 else None"), ('Verlauf: was vorher war, zaehlt mit', "- max(a, von)).total", "- a).total"), ('Verlauf: was spaeter ist, zaehlt mit', "(min(b, bis) - max", "(b - max"),
    ('Verlauf: ein Messfehler zaehlt', "and hoch is not None and abs(v) > hoch:", "and False:"), ('Verlauf: eine fehlende Phase zaehlt als null', "or any(x is None for x in v):", "or all(x is None for x in v):"), ('Verlauf: die Einheit fehlt', "{x: dict(Z[x], state=y)", "{x: dict(state=y)"),
    ('Verlauf: die Schwankung lernt der Augenblick', "seit.get('kwh', 0.0) + km * std", "seit.get('kwh', 0.0) + kw * std"), ('Verlauf: auch fuer den Raum', "if d['bauart'] != 'speicher' or kw is None", "if kw is None"), ('Verlauf: vor dem Ladefenster geladen', "while laden and ab < bis and not erlaubt(laden, ab):", "while False:"), ('Verlauf: das Fenster zaehlt ganz', "return None if m is None else m * ((bis - ab).total_seconds() / (bis - von).total_seconds())", "return m"), ('Verlauf: falsch eingetragene Leistung', "if weg * 15.0 > (bis - von).total_seconds():", "if False:"), ('Verlauf: der Schalter zaehlt nicht nach Zeit', "return d['kw'] * sum(v) / len(v)", "return kw"),
    ('Fahrplan: kaelter als vorher', "p['fehlt_kwh'] <= alt['fehlt_kwh'] + NIE_KAELTER_KWH and", ''), ('Fahrplan: der Speicher wird leerer als vorher', "and p['knapp'] <= alt['knapp'] + NIE_KNAPPER", ''), ('Fahrplan: gibt gleich auf', "for mal in (1.0, 4.0, 16.0):", "for mal in (1.0,):"), ('Fahrplan: Starts zaehlen nicht', "for st in (START_EUR, 0.0)", "for st in (0.0, 0.0)"),
    ('Fahrplan: fehlende Waerme zaehlt nicht', "z[2] * STRAFE_EUR + z[4]", "z[4]"), ('Fahrplan: der Rest zaehlt nicht', "r['eigen_eur'] -= x * ende", "pass"), ('Fahrplan: die Wahl gilt nicht', "immer=(wahl or {}).get(str(d['id']))", "immer=None"), ('Fahrplan: wer nicht mitverhandelt, plant still neu', "dict({str(i_): x_['r']['an'] for i_, x_ in R.items()}, **wahl)", "wahl"),
    ('Fahrplan: halb im Lastprofil verhandelt mit', "and zt[0] + zt[1] == '1' * 48:", ":"), ('Fahrplan: verhandelt, was die App nicht stellt', "if lagen is not None and stellt and", "if lagen is not None and"),
    ('ohne Wetter weiter', "raise ValueError('keine Aussentemperatur im Waermeplan')", "return []"),
)


def mutanten():
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    q = open(os.path.abspath(__file__), encoding='utf-8').read(); kopf, rest = q.split('MUTANTEN = (', 1)

    def lauf(t):
        with tempfile.TemporaryDirectory() as h:
            p = os.path.join(h, 'stromheizung.py'); open(p, 'w', encoding='utf-8').write(t)
            open(os.path.join(h, 'norm.py'), 'w', encoding='utf-8').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'norm.py'), encoding='utf-8').read())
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
