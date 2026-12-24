#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.heizlerner -- HEIZLERNER_V1 (22.12.2026, Nutzer 22.12. 12:24; BAU_2026-12-81 Par. 6, Schutz nach BAU_2026-12-84): was braucht dieses Haus an Waerme?

Gleiche Form wie der Waermeplan: Bedarf der Stunde = kW je Kelvin x max(0, 20 Grad - aussen), an Tagen unter der Heizgrenze. Drei Beteiligte:
  modell.py        misst je Tag nur Rohwerte (~/modell/heizbedarf.csv, KOPF_ROH): Zaehlerstand, Leistung, Puffer, Holz, Solarthermie, Heizstab. Deutet nichts.
  waermefelder.py  schreibt den Rahmen (~/verteiler/heizbedarf.json): Angabe des Hauses, Leistungszahl und Speicher, wie der Plan sie rechnet, und die
                   Aussentemperatur jedes Tages aus derselben Quelle wie die Vorhersage. Plant mit auswerten()['wert'].
  lernkarte.py     zeigt dasselbe Ergebnis; das Ja oder Nein des Menschen steht bei den Ausnahmen (verteiler/lern_ausnahmen.json, werte.heizbedarf).
Aus einem Tag wird EIN Fall: Gradstunden und Heizwaerme. Woher die Waerme kommt, nach Vorrang (quelle):
  waerme   Zaehler der Waermepumpe fuer Heizwaerme
  strom    Zaehler Strom Heizen x Leistungszahl des Plans; ohne Puffer kuerzt sie sich heraus, der Plan teilt durch dieselbe
  leistung Stromaufnahme der Waermepumpe ueber den Tag; macht sie auch das Warmwasser, geht dessen Bedarf im Plan ab
Mit Puffer kommt dazu, was er an Inhalt verloren hat; ab geht, was er selbst abkuehlt und was er ans Warmwasser gibt. Ein Tag, an dem etwas geheizt hat, das keiner
zaehlt (Holz, Solarthermie), zaehlt nicht: das waere Raten. Wann ein Wert gilt, sagt basis.lernregel. Standardbibliothek."""
import csv
import datetime as dt
import json
import math
import os

try:
    from basis import lernregel, zeugnis
except ImportError:
    import lernregel
    import zeugnis

FASSUNG = 'HEIZLERNER_V1'
RAHMEN_FASSUNG = 'HEIZRAHMEN_V1'
RAHMEN_REL, ROH_REL = os.path.join('verteiler', 'heizbedarf.json'), os.path.join('modell', 'heizbedarf.csv')
AUSNAHME_REL, URLAUB_REL = os.path.join('verteiler', 'lern_ausnahmen.json'), os.path.join('modell', 'urlaub.csv')
TEMP_TAGE = 75            # so viele Tage Aussentemperatur bleiben im Rahmen (lernregel fenster_t 60)
GRADSTUNDEN = 84000.0     # 3500 Gradtage x 24 h, wie waermefelder.py (WF_ANGABE_V1) und heizverbrauch.py
HEIZGRENZE_C = 15.0
STUNDEN_MIN = 22          # so viele Stunden eines Tages muessen gemessen sein
GRAD_MIN = 240.0          # Gradstunden: im Mittel 10 Grad unter 20; an milderen Tagen heizen Sonne und Bewohner so viel mit, dass der Wert zu klein kaeme
RUHE_T = 45               # so viele Tage nach einem Ja kommt kein neuer Vorschlag
FREMD_MIN = 60.0          # Minuten Solarthermie, ab denen ihre Waerme fehlt
JE_K = (0.01, 5.0)        # kW/K, dieselben Grenzen wie VERLUST_MIN_KW_K, VERLUST_MAX_KW_K
COP = {'sole': 4.3}; COP_LUFT = 3.4            # = Verteiler WP_COP_VORGABE_V1 und grundlast.py (Selbsttest vergleicht)
WW_KWH_JE_PERSON, WW_KWH = 5.82 / 3.5, 6.0     # = Verteiler WW_KWH_JE_PERSON_TAG und die Vorgabe ohne Angabe
WW_LITER = 300.0                               # = Verteiler WW_FREMD_L
PUFFER_KWH_K = 4.641                           # Referenz-Puffer (3990 Liter), mal puffer_faktor()
STEH_KWH_H_K = 0.71 / 36.0                     # = fortschreibung.py STEH_ANKER (fest20), mal puffer_faktor()
STILL, FEHLT = 'W\u00e4rmepumpe stand still', 'Z\u00e4hler der W\u00e4rmepumpe fehlt'
KOPF_ROH = ['datum', 'quelle', 'menge_kwh', 'stunden', 'puffer_von_c', 'puffer_bis_c', 'puffer_mittel_c', 'holz', 'solar_min', 'heizstab_kwh']


def _z(v):
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


# ---------------- ein Tag ----------------
def fall(datum, aussen, quelle, menge, cop=None, ab_kwh=0.0, puffer=None, holz=False, solar_min=0.0, grenze_c=HEIZGRENZE_C):
    """Ein voller Kalendertag -> Zeile. aussen: 24 Stundenmittel (None = fehlt); menge: kWh der Quelle an diesem Tag; cop: Leistungszahl des Plans (strom,
    leistung); ab_kwh: Waerme darin, die nicht ins Haus ging (Warmwasser, Abkuehlen des Puffers), negativ, wenn etwas Gezaehltes dazukam (Heizstab);
    puffer: (Inhalt zu Beginn, am Ende) in kWh oder None ohne Puffer; holz, solar_min: None = nicht messbar, der Tag zaehlt nicht."""
    t = [x for x in (_z(v) for v in aussen or []) if x is not None]
    mittel = sum(t) / len(t) if t else None
    grad = sum(max(0.0, 20.0 - x) for x in t) * 24.0 / len(t) if t else 0.0
    m, c, w = _z(menge), _z(cop), _z(ab_kwh)
    waerme, dp = None, 0.0
    if puffer is not None:
        a, b = (_z(puffer[0]), _z(puffer[1])) if len(puffer) == 2 else (None, None)
        dp = a - b if a is not None and b is not None else None
    if len(t) < STUNDEN_MIN:
        g = 'Au\u00dfentemperatur fehlt'
    elif mittel >= grenze_c or grad < GRAD_MIN:
        g = 'zu mild'
    elif m is None or m < 0:
        g = FEHLT
    elif m == 0:
        g = STILL   # sie war aus, oder der Zaehler schwieg: beides sagt nichts ueber das Haus
    elif holz is None or holz:
        g = 'mit Holz geheizt' if holz else 'Holzkessel nicht messbar'
    elif solar_min is None or solar_min > FREMD_MIN:
        g = 'Solarthermie nicht messbar' if solar_min is None else 'Solarthermie hat mitgeheizt'
    elif dp is None or w is None:
        g = 'Puffer nicht gemessen'
    elif quelle != 'waerme' and (c is None or c <= 0):
        g = 'Leistungszahl fehlt'
    else:
        waerme = m * (1.0 if quelle == 'waerme' else c) - w + dp
        g = 'OK' if waerme > 0 and JE_K[0] <= waerme / grad <= JE_K[1] else 'unm\u00f6glicher Wert'
    r = lambda x, n: None if x is None else round(x, n)
    return {'datum': datum, 'quelle': quelle, 'waerme_kwh': r(waerme, 2), 'gradstunden': r(grad, 1), 'kw_k': r(waerme / grad, 4) if waerme is not None else None,
            'aussen_c': r(mittel, 1), 'gueltig': 1 if g == 'OK' else 0, 'grund': g}


# ---------------- der Rahmen: was der Plan von diesem Haus weiss ----------------
def boiler_verlust(w):
    """BOILER_VERLUST_V1 (24.12.2026): kWh, die der Boiler am Tag an den Raum verliert, wie der Verteiler sie seit V167 rechnet (ww_verlust_tag, EU 812/2013): nur mit
    Personen oder Litern, zapf_kwh_tag enthaelt sie schon. Ohne ihn zaehlte er hier zur Heizung und im Plan noch einmal beim Duschwasser."""
    if _z(w.get('zapf_kwh_tag')) or not (_z(w.get('personen')) or _z(w.get('volumen_l'))):
        return 0.0
    return (12.0 + 5.93 * (_z(w.get('volumen_l')) or WW_LITER) ** 0.4) * 24.0 / 1000.0


def rechnung(dinge, wp_quelle=None, puffer_faktor=1.0):
    """Die Dinge des Standorts -> womit der Plan rechnet: cop, ww_kwh (Warmwasser je Tag, das aus der Waerme der Waermepumpe kommt) je Quelle, Heizstab, Puffer."""
    D = {d.get('platz'): d for d in dinge if d.get('platz')}
    kw = lambda p: (D.get(p) or {}).get('kennwerte') or {}
    ids = {str(d.get('id')): p for p, d in D.items()}
    ziele = lambda p, sonst: [ids.get(x.strip()) for x in str(kw(p)['speicher']).split(',')] if 'speicher' in kw(p) else [sonst]
    puffer = 'puffer' in D
    boiler = 0.0
    if 'warmwasser' in D:
        w = kw('warmwasser')
        boiler = _z(w.get('zapf_kwh_tag')) or ((_z(w.get('personen')) or 0.0) * WW_KWH_JE_PERSON) or WW_KWH
        boiler += boiler_verlust(w)
    aus_puffer = puffer and 'warmwasser' in (ziele('puffer', None))
    direkt = 'warmwasser' in D and ('warmwasser' in ziele('waermepumpe', None) if 'speicher' in kw('waermepumpe') else not puffer)   # ohne Angabe wie hausbild.kette_ohne
    fest = (_z(kw('puffer').get('zapf_kwh_tag')) or 0.0) if puffer else 0.0
    return {'cop': _z(kw('waermepumpe').get('cop')) or COP.get(wp_quelle, COP_LUFT),
            'ww_kwh': {'leistung': round(fest + (boiler if direkt or aus_puffer else 0.0), 3), 'zaehler': round(fest + (boiler if aus_puffer else 0.0), 3)},   # die Zaehler fuers Heizen tragen das direkt geladene Warmwasser nicht
            'heizstab': None if 'heizstab' not in D else 'haus' if set(ziele('heizstab', 'warmwasser')) & {'puffer', 'haus'} else 'ww',
            'puffer_kwh_k': round(PUFFER_KWH_K * puffer_faktor, 4) if puffer else None, 'steh_kwh_h_k': round(STEH_KWH_H_K * puffer_faktor, 6) if puffer else 0.0,
            'grenze_c': _z(kw('haus').get('heizgrenze_c')) or HEIZGRENZE_C}


def wp_am_haus(dinge):
    """Heizt die Waermepumpe das Haus, direkt oder ueber den Puffer? Ohne Angabe ja."""
    D = {d.get('platz'): d for d in dinge if d.get('platz')}
    if 'haus' not in D or 'waermepumpe' not in D:
        return False
    sp = (D['waermepumpe'].get('kennwerte') or {}).get('speicher')
    return sp is None or bool({x.strip() for x in str(sp).split(',')} & {str(D[p]['id']) for p in ('haus', 'puffer') if p in D})


def rahmen_neu(alt, angabe, text, geschaetzt, rech, stunden, jetzt):
    """Der Rahmen dieses Laufs: alt (letzter Rahmen oder None) mit der Aussentemperatur von heute. stunden: [(JJJJ-MM-TTTHH:MM Ortszeit, Grad)]. Rein."""
    heute, ab = jetzt.date().isoformat(), (jetzt.date() - dt.timedelta(days=TEMP_TAGE)).isoformat()
    T = {k: v for k, v in ((alt or {}).get('temp') or {}).items() if ab <= k <= heute and isinstance(v, list)}
    t = [_z(v) for z, v in stunden if str(z)[:10] == heute]
    if len([x for x in t if x is not None]) >= STUNDEN_MIN:
        T[heute] = t
    return {'fassung': RAHMEN_FASSUNG, 'stand': jetzt.isoformat(timespec='seconds'), 'angabe': angabe, 'text': text, 'geschaetzt': bool(geschaetzt), 'rechnung': rech, 'temp': T}


def _json(p):
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def rahmen_lesen(heim):
    d = _json(os.path.join(heim, RAHMEN_REL))
    return d if d and d.get('fassung') == RAHMEN_FASSUNG and _z(d.get('angabe')) and isinstance(d.get('rechnung'), dict) and isinstance(d.get('temp'), dict) else None


def rahmen_schreiben(heim, rahmen):
    p = os.path.join(heim, RAHMEN_REL)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(rahmen, f)
    os.replace(p + '.tmp', p)


# ---------------- vom Rohwert zum Ergebnis ----------------
def _csv(p):
    try:
        with open(p, encoding='utf-8', errors='replace', newline='') as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error):
        return []


def urlaub_tage(zeilen):
    """Zeilen urlaub.csv (an, ende, bis) -> Menge der Tage, dazu einer danach (das Haus heizt nach)."""
    T = set()
    for z in zeilen:
        try:
            a, b = (dt.date.fromisoformat(str(x)[:10]) for x in (z['an'], z.get('ende') or z['bis']))
        except (KeyError, TypeError, ValueError):
            continue
        for i in range(min(400, (b - a).days + 2)):
            T.add((a + dt.timedelta(days=i)).isoformat())
    return T


def tage(roh, rahmen):
    """Rohzeilen (modell.py) + Rahmen -> Zeilen wie fall(). Die Deutung (Leistungszahl, Warmwasser) ist immer die von heute."""
    r, aus = rahmen['rechnung'], []
    for z in roh:
        d, q = str(z.get('datum'))[:10], z.get('quelle')
        if q not in ('waerme', 'strom', 'leistung'):
            continue
        m, hs = _z(z.get('menge_kwh')), _z(z.get('heizstab_kwh'))
        if q == 'leistung' and (_z(z.get('stunden')) or 0.0) < STUNDEN_MIN:
            m = None
        ww = _z((r.get('ww_kwh') or {}).get('leistung' if q == 'leistung' else 'zaehler')) or 0.0
        ab, pu = ww, None
        if r.get('puffer_kwh_k'):
            a, b, mi = (_z(z.get(k)) for k in ('puffer_von_c', 'puffer_bis_c', 'puffer_mittel_c'))
            pu = (None if a is None else a * r['puffer_kwh_k'], None if b is None else b * r['puffer_kwh_k'])
            ab = None if mi is None else ww + 24.0 * r['steh_kwh_h_k'] * max(0.0, mi - 20.0)
        if r.get('heizstab') and ab is not None:
            ab = None if hs is None else ab - (hs if r['heizstab'] == 'haus' else min(hs, ww))
        ho = _z(z.get('holz'))
        aus.append(fall(d, rahmen['temp'].get(d), q, m, r.get('cop'), ab, pu, None if ho is None else ho > 0, _z(z.get('solar_min')), r.get('grenze_c') or HEIZGRENZE_C))
    return aus


def ja_gilt(ja, start_kw_k, quelle=None, cop=None, geschaetzt=None):
    """Gilt das Ja noch? Nur solange der Mensch dieselbe Zahl angegeben hat (bei, geschaetzt) und der Plan Strom mit derselben Leistungszahl in Waerme umrechnet (cop)."""
    j = ja or {}
    bei, neu, c = (_z(j.get(k)) for k in ('bei', 'wert', 'cop'))
    return (bei is not None and neu is not None and abs(bei - start_kw_k) < 1e-4 and JE_K[0] <= neu <= JE_K[1]
            and not (c is not None and cop is not None and quelle != 'waerme' and abs(c - cop) > 1e-6)
            and not (geschaetzt is not None and j.get('geschaetzt') is not None and bool(j['geschaetzt']) != bool(geschaetzt)))


def lernen(zeilen, quelle, start_kw_k, heute, ja=None, aus=(), regel=None, tor=True, ausgesetzt=None, cop=None, geschaetzt=None):
    """Zeilen fall() -> das Ergebnis fuer Plan und Karte. Nur Faelle der heutigen Quelle: Strom und Waerme mischt niemand. ja: {'wert', 'bei', 'um'} -- der Mensch hat
    einen Vorschlag angenommen; es gilt, solange die Angabe des Hauses (bei) dieselbe ist, und RUHE_T Tage lang kommt kein neuer Vorschlag. aus: ausgenommene Tage (JJJJ-MM-TT)."""
    angenommen = ja_gilt(ja, start_kw_k, quelle, cop, geschaetzt)
    s = _z(ja['wert']) if angenommen else start_kw_k
    F = []
    nachher = set()   # nach einem Tag ohne Zaehlung traegt der naechste die Menge mit (Zaehler, der nur alle paar Tage meldet)
    for z in zeilen:
        if quelle != 'leistung' and isinstance(z, dict) and z.get('grund') in (STILL, FEHLT):
            try:
                nachher.add((dt.date.fromisoformat(z['datum']) + dt.timedelta(days=1)).isoformat())
            except (KeyError, TypeError, ValueError):
                continue
    for z in zeilen:
        try:
            if str(z['gueltig']) == '1' and z['quelle'] == quelle and z['datum'] not in aus and z['datum'] not in nachher:
                F.append({'d': z['datum'], 'x': float(z['gradstunden']), 'y': float(z['waerme_kwh'])})
        except (KeyError, TypeError, ValueError):
            continue
    e = lernregel.nachspielen(F, s, heute, regel, tor, ausgesetzt)
    try:
        if angenommen and (heute - dt.date.fromisoformat(str(ja.get('um'))[:10])).days < RUHE_T:
            e['vorschlag'] = None
    except ValueError:
        pass
    kwh = lambda v: None if v is None else int(round(v * GRADSTUNDEN, -2))
    e.update({'angabe': start_kw_k, 'angenommen': angenommen, 'quelle': quelle, 'kwh_jahr': kwh(e['wert']), 'messwert_kwh_jahr': kwh(e['messwert']),
              'vorschlag_kwh_jahr': kwh(e['vorschlag']), 'faelle': [{'d': f['d'], 'w': round(f['y'] / f['x'], 4)} for f in F]})
    return e


def auswerten(heim, heute, rahmen=None):
    """Der eine Weg vom Haus zum Wert, fuer Plan, Karte und Motor -> lernen() oder None ohne Rahmen. Der Schalter 'Lernen aus' gibt den Startwert."""
    R = rahmen or rahmen_lesen(heim)
    if R is None:
        return None
    A = _json(os.path.join(heim, AUSNAHME_REL)) or {}
    A = A if A.get('fassung') == 'LERN_AUSNAHME_V1' else {}   # wie Verteiler, modell.py und Karte: eine fremde Fassung sagt nichts
    W = A.get('werte') if isinstance(A.get('werte'), dict) else {}
    w = W.get('heizbedarf') or {}
    T = tage(_csv(os.path.join(heim, ROH_REL)), R)
    aus = set(A.get('tage') or ()) | urlaub_tage(_csv(os.path.join(heim, URLAUB_REL)))
    tor = 'heizbedarf' in lernregel.VON_SELBST and zeugnis.tor(zeugnis.lesen(heim), aus, heute)['offen']   # sonst gilt nichts von selbst, nur das Ja des Menschen
    e = lernen(T, T[-1]['quelle'] if T else None, float(R['angabe']), heute, w.get('ja'), aus, tor=tor, ausgesetzt=w.get('ausgesetzt'),
               cop=_z(R['rechnung'].get('cop')), geschaetzt=bool(R.get('geschaetzt')))
    e['geschaetzt'], e['cop'] = bool(R.get('geschaetzt')), None if e['quelle'] == 'waerme' else _z(R['rechnung'].get('cop'))
    e['letzter_grund'] = T[-1]['grund'] if T else None
    if lernregel.lern_aus(W, 'heizbedarf'):
        e.update({'wert': e['start'], 'kwh_jahr': int(round(e['start'] * GRADSTUNDEN, -2)), 'zustand': 'aus', 'vorschlag': None, 'vorschlag_kwh_jahr': None})
    return e


def selbsttest():
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t); print('  [FEHL] %s' % t.encode('ascii', 'replace').decode())
    A = [5.0] * 24   # 360 Gradstunden
    f = lambda q='waerme', m=72.0, **k: fall('2026-12-01', k.pop('aussen', A), q, m, **k)
    ck(f()['kw_k'] == 0.2 and f()['gueltig'] == 1 and f()['grund'] == 'OK', 'Waermezaehler %s' % f())
    ck(f('strom', 18.0, cop=4.0)['kw_k'] == 0.2 and f('leistung', 20.0, cop=4.0, ab_kwh=8.0)['kw_k'] == 0.2, 'Strom mal Leistungszahl, Warmwasser geht ab')
    ck(f(m=62.0, puffer=(30.0, 20.0))['kw_k'] == 0.2 and f(m=82.0, puffer=(20.0, 30.0))['kw_k'] == 0.2, 'Inhalt des Puffers zaehlt mit')
    ck(f(aussen=[None] + [5.0] * 23)['kw_k'] == 0.2, 'eine fehlende Stunde')
    for k, w in (({'aussen': [None] * 3 + [5.0] * 21}, 'Au\u00dfen'), ({'aussen': [16.0] * 24}, 'mild'), ({'aussen': None}, 'Au\u00dfen'), ({'m': None}, 'fehlt'), ({'m': -1}, 'fehlt'), ({'m': 0}, 'still'),
                 ({'holz': True}, 'Holz'), ({'solar_min': 90}, 'Solar'), ({'puffer': (None, 3)}, 'Puffer'), ({'q': 'strom'}, 'Leistungszahl'), ({'m': 5e4}, 'unm'), ({'ab_kwh': 100}, 'unm'), ({'holz': None}, 'nicht messbar'), ({'solar_min': None}, 'nicht messbar'), ({'ab_kwh': None}, 'Puffer')):
        z = f(**k); ck(z['gueltig'] == 0 and w in z['grund'], '%s -> %s' % (k, z['grund']))
    H = dt.date(2026, 12, 1)
    Z = [dict(fall((H - dt.timedelta(days=i)).isoformat(), [2.0 + (i % 7)] * 24, 'strom', 0.3 * 24 * (18 - i % 7) / 4 * (1 + .03 * ((i % 3) - 1)), cop=4.0)) for i in range(1, 31)]
    e = lernen(Z, 'strom', 0.2, H)
    ck(abs(e['wert'] - 0.23) < 1e-9 and abs(e['vorschlag_kwh_jahr'] - 25200) <= 800 and e['kwh_jahr'] == 19300, 'gebremst, Vorschlag im Jahr %s' % e)
    j = lernen(Z, 'strom', 0.2, H, {'wert': 0.3, 'bei': 0.2})
    ck(j['angenommen'] and abs(j['wert'] - 0.3) < 0.01 and j['vorschlag'] is None and j['angabe'] == 0.2, 'nach dem Ja %s' % j)
    ck(lernen(Z, 'strom', 0.25, H, {'wert': 0.3, 'bei': 0.2})['angenommen'] is False, 'neue Angabe: das alte Ja gilt nicht mehr')
    ck(lernen(Z, 'waerme', 0.2, H)['n'] == 0, 'andere Quelle zaehlt nicht')
    ck(lernen(Z, 'strom', 0.2, H, aus={z['datum'] for z in Z})['zustand'] == 'startwert', 'ausgenommene Tage zaehlen nicht')
    j = lernen(Z, 'strom', 0.2, H, {'wert': 0.2001, 'bei': 0.2, 'um': '2026-11-01T10:00'}); k = lernen(Z, 'strom', 0.2, H, {'wert': 0.2001, 'bei': 0.2, 'um': '2026-10-01T10:00'})
    ck(j['vorschlag'] is None and k['vorschlag'], 'nach einem Ja 45 Tage Ruhe')
    zwei = [dict(z) if i % 2 else dict(fall(z['datum'], [5.0] * 24, 'strom', 0, cop=4.0)) for i, z in enumerate(Z)]
    ck(lernen(zwei[:-1], 'strom', 0.2, H)['n'] == 0, 'Zaehler meldet jeden zweiten Tag: kein Fall')
    ck(lernen([{'datum': 'x'}, {'gueltig': '1', 'quelle': 'strom', 'datum': '2026-11-20', 'gradstunden': '', 'waerme_kwh': '3'}], 'strom', 0.2, H)['n'] == 0, 'krumme Zeilen')
    # Rohwerte, Rahmen, Dateien
    D = lambda p, i=None, **k: {'id': i or p, 'platz': p, 'kennwerte': k}
    ck([wp_am_haus(x) for x in ([D('haus'), D('waermepumpe')], [D('haus'), D('waermepumpe', speicher='ww')], [D('haus'), D('puffer', 'pu'), D('waermepumpe', speicher='ww,pu')], [D('haus')])] == [True, False, True, False], 'heizt die Waermepumpe das Haus')
    r = rechnung([D('haus'), D('waermepumpe')], 'sole'); ck(r['cop'] == 4.3 and r['ww_kwh'] == {'leistung': 0.0, 'zaehler': 0.0} and r['puffer_kwh_k'] is None and r['heizstab'] is None, 'ohne Puffer %s' % r)
    r = rechnung([D('haus', 'h'), D('warmwasser', 'ww', personen=3), D('waermepumpe', speicher='ww, h', cop=3)]); ck(r['cop'] == 3.0 and abs(r['ww_kwh']['leistung'] - 6.670) < .001 and r['ww_kwh']['zaehler'] == 0, 'Warmwasser direkt: nur in der Leistung %s' % r)
    for x, soll in (((D('haus'), D('warmwasser', personen=4), D('waermepumpe')), 5.82 / 3.5 * 4 + 1.682), ((D('haus'), D('warmwasser', personen=4, zapf_kwh_tag=8.5), D('waermepumpe')), 8.5), ((D('haus'), D('warmwasser', volumen_l=200), D('waermepumpe')), 7.473), ((D('haus'), D('warmwasser'), D('waermepumpe')), 6.0), ((D('haus'), D('puffer'), D('warmwasser'), D('waermepumpe')), 0.0), ((D('haus'), D('waermepumpe')), 0.0)):
        ck(abs(rechnung(x)['ww_kwh']['leistung'] - soll) < .001, 'ohne Angabe heizt sie wie im Plan %s' % [d['platz'] for d in x])
    J5 = {'wert': 0.3, 'bei': 0.2, 'cop': 3.4, 'geschaetzt': True}
    ck([ja_gilt(J5, .2, 'strom', 3.4, True), ja_gilt(J5, .2, 'strom', 4.5, True), ja_gilt(J5, .2, 'waerme', 4.5, True), ja_gilt(J5, .2, 'strom', 3.4, False), ja_gilt({'wert': .3, 'bei': .2}, .2, 'strom', 3.4, True), ja_gilt(None, .2)]
       == [True, False, True, False, True, False], 'das Ja verfaellt mit neuer Angabe oder Leistungszahl')
    r = rechnung([D('haus'), D('puffer', 'pu', speicher='ww'), D('warmwasser', 'ww'), D('waermepumpe', speicher='pu'), D('heizstab', speicher='ww,pu')], None, 0.5)
    ck(r['ww_kwh'] == {'leistung': 6.0, 'zaehler': 6.0} and r['heizstab'] == 'haus' and abs(r['puffer_kwh_k'] - 2.3205) < 1e-9, 'Warmwasser aus dem Puffer, Heizstab am Puffer %s' % r)
    j_ = dt.datetime(2026, 12, 1, 23, 0); st = [('2026-12-01T%02d:00' % h, 5.0) for h in range(24)] + [('2026-12-02T00:00', 1.0)]
    R = rahmen_neu({'temp': {'2026-01-01': A, '2026-11-30': A}}, 0.2, 'x', False, r, st, j_); ck(sorted(R['temp']) == ['2026-11-30', '2026-12-01'] and R['temp']['2026-12-01'] == A, 'Rahmen: heute dazu, Altes weg')
    ck('2026-12-01' not in rahmen_neu(None, 0.2, 'x', False, r, st[:9], j_)['temp'], 'Rahmen: halber Tag zaehlt nicht')
    roh = {'datum': '2026-12-01', 'quelle': 'strom', 'menge_kwh': '20', 'stunden': '24', 'puffer_von_c': '40', 'puffer_bis_c': '40', 'puffer_mittel_c': '40', 'holz': '0', 'solar_min': '0', 'heizstab_kwh': '1'}
    z = tage([roh], R)[0]; ck(z['gueltig'] == 1 and abs(z['waerme_kwh'] - (20 * 3.4 - 6.0 - 24 * .5 * STEH_KWH_H_K * 20 + 1)) < .01, 'Rohzeile mit Puffer %s' % z)
    ck(all(tage([dict(roh, **{k: ''})], R)[0]['gueltig'] == 0 for k in ('menge_kwh', 'puffer_von_c', 'puffer_mittel_c', 'holz', 'solar_min', 'heizstab_kwh')) and tage([dict(roh, quelle='')], R) == [], 'fehlt ein Rohwert, zaehlt der Tag nicht')
    ck(tage([dict(roh, quelle='leistung', stunden='20')], R)[0]['grund'] == FEHLT, 'Leistung mit Luecken')
    ck(urlaub_tage([{'an': '2026-12-01T04:00', 'ende': '2026-12-02T10:00', 'bis': ''}, {'an': 'x'}]) == {'2026-12-01', '2026-12-02', '2026-12-03'}, 'Urlaub und der Tag danach')
    import tempfile
    with tempfile.TemporaryDirectory() as H_:
        ck(auswerten(H_, H) is None, 'ohne Rahmen nichts')
        R0 = {'fassung': RAHMEN_FASSUNG, 'angabe': 0.2, 'text': 'x', 'rechnung': rechnung([D('haus'), D('waermepumpe', cop=4)]), 'temp': {(H - dt.timedelta(days=i)).isoformat(): [2.0 + (i % 7)] * 24 for i in range(1, 31)}}
        rahmen_schreiben(H_, R0); os.makedirs(os.path.join(H_, 'modell'))
        with open(os.path.join(H_, ROH_REL), 'w', newline='') as f_:
            w_ = csv.DictWriter(f_, KOPF_ROH); w_.writeheader()
            for i in range(30, 0, -1):
                w_.writerow({'datum': (H - dt.timedelta(days=i)).isoformat(), 'quelle': 'strom', 'menge_kwh': 0.3 * 24 * (18 - i % 7) / 4 * (1 + .03 * ((i % 3) - 1)), 'stunden': 24, 'holz': 0, 'solar_min': 0})
        x = auswerten(H_, H); ck(x['zustand'] == 'tor_zu' and x['wert'] == 0.2 and x['vorschlag'] and len(x['faelle']) == 30, 'aus den Dateien %s' % {k: v for k, v in x.items() if k != 'faelle'})
        for w, soll in (({'aus': {'um': 'x'}}, ('aus', 0.2)), ({'ja': {'wert': 0.3, 'bei': 0.2, 'um': '2026-11-30T10:00'}}, ('startwert', 0.3)), ({'ausgesetzt': {'bis': None, 'grund': 'x'}}, ('ausgesetzt', 0.2))):
            with open(os.path.join(H_, AUSNAHME_REL), 'w') as f_:
                json.dump({'fassung': 'LERN_AUSNAHME_V1', 'werte': {'heizbedarf': w}}, f_)
            x = auswerten(H_, H); ck(abs(x['wert'] - soll[1]) < 0.003 and x['zustand'] in (soll[0], 'lernt', 'tor_zu') and x['vorschlag'] is None, '%s -> %s %s' % (w, x['zustand'], x['wert']))
        with open(os.path.join(H_, AUSNAHME_REL), 'w') as f_:
            json.dump({'fassung': 'LERN_AUSNAHME_V1', 'werte': {'alles': {'aus': {'um': 'x'}}}}, f_)
        ck(auswerten(H_, H)['zustand'] == 'aus', 'das ganze Lernen angehalten')
        with open(os.path.join(H_, AUSNAHME_REL), 'w') as f_:
            json.dump({'fassung': 'X', 'werte': {'alles': {'aus': {'um': 'x'}}}}, f_)
        ck(auswerten(H_, H)['zustand'] == 'tor_zu', 'eine fremde Fassung haelt nichts an')
        os.remove(os.path.join(H_, AUSNAHME_REL))
        alt_ = (lernregel.VON_SELBST, zeugnis.tor)
        try:   # von selbst nur mit beidem: die Richtung ist belegt UND der Netzzaehler zeigt, dass der Plan zu mutig war
            soll = []
            for vs in (frozenset(), frozenset({'heizbedarf'})):
                for offen in (False, True):
                    lernregel.VON_SELBST, zeugnis.tor = vs, lambda T_, aus_=(), heute_=None, offen=offen: {'offen': offen}
                    soll.append(auswerten(H_, H)['zustand'])
            ck(soll == ['tor_zu', 'tor_zu', 'tor_zu', 'gilt'], 'Tor und Freigabe %s' % soll)
        finally:
            lernregel.VON_SELBST, zeugnis.tor = alt_
        for kaputt in ('{', '[]', '{"fassung": "HEIZRAHMEN_V1", "angabe": "x"}'):
            with open(os.path.join(H_, RAHMEN_REL), 'w') as f_:
                f_.write(kaputt)
            ck(auswerten(H_, H) is None, 'kaputter Rahmen: nichts')
    hier = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'grundlast.py')
    if os.path.exists(hier):
        ck("WP_COP_VORGABE = {'sole': 4.3}; WP_COP_VORGABE_LUFT = 3.4" in open(hier, encoding='ascii').read() and (COP, COP_LUFT) == ({'sole': 4.3}, 3.4), 'dieselbe Leistungszahl wie grundlast.py')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
