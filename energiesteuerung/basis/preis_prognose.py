#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.preis_prognose -- PREIS_PROGNOSE_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 6): der Strompreis hinter den bekannten Preisen.

Quelle: EPEX Predictor (github.com/b3nn0/epexpredictor, BSD-3; freie Instanz epexpredictor.batzill.com, ohne Anmeldung, ohne Gewaehr, massvolle Nutzung).
Antwort von /prices_short: {"s": [unix], "t": [ct/kWh netto]} je Viertel, bekannte Boersenpreise und dahinter die Vorhersage. Nach aussen gehen Preiszone, Tag und Stundenzahl.

Echte Preise gehen immer vor: die Reihe beginnt erst hinter dem letzten bekannten Viertel des Hauses.
Umrechnung auf den Preis des Hauses (umrechnen): Preis = a x Boerse + b aus den Vierteln, deren Boersenpreis beim Abruf sicher feststand (der Tag des
Abrufs) -- gegen eine Schaetzung angepasst waere sie falsch. Sind es zu wenige, gilt die letzte gute Umrechnung. Passt die Gerade nicht (fester Tarif,
Zeitzonen-Netzentgelt, falsche Zone), gibt es keine Vorhersage, der Plan wiederholt wie bisher den letzten bekannten Tag.
Preis nach Uhrzeit (ZONEN_V1, basis/preis_quelle.py; zeitvariables Netzentgelt): die Fenster stehen am Preis-Sensor. Sie werden vor dem Umrechnen abgezogen und hinter den
bekannten Preisen wieder dazugerechnet; ohne das passte keine Gerade.
Laufender Vergleich (nachziehen): einmal je Tag wird fuer den ersten Tag ohne Preis beides festgehalten, Vorhersage und Wiederholung; ist der Preis da, zaehlt
der mittlere Fehler je Stunde. NUR_AUSFALL_V1 (30.12.2026): das ist nur noch eine Messung. Die Wiederholung gilt, wenn es keine Vorhersage gibt, nicht mehr, wenn sie einige Tage
schlechter traf: drei Feiertage hatten ein Haus umgeschaltet, und schon am zweiten Tag hinter den bekannten Preisen liegt die Wiederholung im Jahresmittel weit daneben.
Rein (kein Netz, keine Dateien, keine Uhr ausser Argument), nur Standardbibliothek. start.py holt und legt zustand() als Overlay EID ins Lesetor;
Verteiler und zeitreihe.py lesen beide ueber lesen()."""
import datetime as _dt
import math
import sys

FASSUNG = 'PREIS_PROGNOSE_V1'
EID = 'sensor.es_preis_prognose'
ZIEL = 'preis_prognose'      # Katalog ziele.preis_prognose
AN = 'epex_predictor'
BASIS = 'https://epexpredictor.batzill.com/prices_short'
QUELLE = 'EPEX Predictor (epexpredictor.batzill.com)'
ZONEN = {'DE': 'DE', 'LU': 'DE', 'AT': 'AT', 'BE': 'BE', 'NL': 'NL', 'FR': 'FR', 'ES': 'ES'}   # Laender mit einer einzigen Preiszone in MEZ (Portugal erst, wenn der Plan andere Ortszeiten kennt)
STUNDEN = 168
VIERTEL_S = 900
CT_MAX = 1000.0
ALT_MAX_S = 26 * 3600        # aelter: das Wetter dahinter stimmt nicht mehr
HAUS_TAGE = 7                # HAUSPREIS_WEG_V1: so lange gelten die letzten Preise des Hauses und ihre Umrechnung (wie _PREIS_OHNE_TAGE im Verteiler)
TAGE = 7                     # so viele Tage zeigt der Vergleich
NICHT_GENAU = 'Dein Strompreis folgt dem B\u00f6rsenpreis nicht genau genug'
A_VON, A_BIS = 0.9, 1.4      # Mehrwertsteuer und Verluste; ausserhalb ist es nicht derselbe Boersenpreis
REST_CT = 0.5
SPREIZUNG_CT = 1.0


def zone(land):
    """Land aus HA /api/config -> Preiszone oder None. Ohne Angabe DE: passt sie nicht, faellt es beim Umrechnen auf."""
    return 'DE' if land in (None, '') else ZONEN.get(land)


def url(z, jetzt, tz):
    a = _dt.datetime.combine(jetzt.astimezone(tz).date(), _dt.time(0), tzinfo=tz).astimezone(_dt.timezone.utc)
    return '%s?region=%s&unit=CT_PER_KWH&hours=%d&startTs=%s' % (BASIS, z, STUNDEN, a.strftime('%Y-%m-%dT%H:%M:%SZ'))


def _zahl(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None


def reihe(antwort):
    """Antwort -> {Viertel (unix): ct netto}; wirft ValueError mit Grund. Stunden- und Halbstundenwerte werden auf Viertel gelegt, Luecken bleiben Luecken."""
    s, t = (antwort.get('s'), antwort.get('t')) if isinstance(antwort, dict) else (None, None)
    if not isinstance(s, list) or not isinstance(t, list) or len(s) != len(t) or len(s) < 24:
        raise ValueError('EPEX Predictor: Antwort unlesbar')
    p = []
    for a, b in zip(s, t):
        a, b = _zahl(a), _zahl(b)
        if a is None or b is None or a < 1e9 or a % VIERTEL_S or abs(b) > CT_MAX:
            raise ValueError('EPEX Predictor: Eintrag unplausibel')
        p.append((int(a), b))
    p.sort()
    schritt = min(y[0] - x[0] for x, y in zip(p, p[1:]))
    if schritt not in (900, 1800, 3600):
        raise ValueError('EPEX Predictor: Raster %s s' % schritt)
    return {a + k: b for a, b in p for k in range(0, schritt, VIERTEL_S)}


def echte(zustand, jetzt, tz):
    """Preis-Sensor des Hauses in Tibber-Form (heute_viertel, morgen_viertel, viertel_abruf) -> {Viertel (unix): ct brutto}. Eine Liste mit falscher Laenge zaehlt nicht."""
    a = (zustand or {}).get('attributes') or {}
    try:
        tag = _dt.datetime.fromisoformat(str(a.get('viertel_abruf')).replace('Z', '+00:00'))
        tag = (tag.astimezone(tz) if tag.tzinfo else tag).date()
    except ValueError:
        tag = jetzt.astimezone(tz).date()
    out = {}
    for k, name in enumerate(('heute_viertel', 'morgen_viertel')):
        q, L = _viertel(tag + _dt.timedelta(days=k), tz), a.get(name)
        if not isinstance(L, list) or len(L) != len(q):
            continue
        for s, v in zip(q, L):
            if isinstance(v, dict):
                w = _zahl(v.get('ct'))
                if w is None:
                    e = _zahl(next((v[x] for x in ('total', 'price', 'eur') if x in v), None))
                    w = None if e is None else e * 100.0
            else:
                w = _zahl(v)
            if w is not None:
                out[s] = w
    return out


def haus_gemerkt(h, eid, jetzt):
    """HAUSPREIS_WEG_V1: die zuletzt gelesenen Preise des Hauses {'eid', 'zonen', 'preise'} -> ({Viertel: ct}, Fenster) oder None (andere Entity, kaputt, aelter als HAUS_TAGE)"""
    try:
        W = {int(s): _zahl(w) for s, w in h['preise']}
        if h['eid'] != eid or not W or None in W.values() or not 0 <= jetzt.timestamp() - min(W) <= HAUS_TAGE * 86400:
            return None
        Z = h.get('zonen')
        return W, Z if Z is not None and not _pq().zonen_fehler(Z) else None
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


def haus_lesen(z, jetzt):
    """HAUSPREIS_WEG_V1, fuer zeitreihe.py (der Verteiler hat seinen eigenen Zwischenspeicher): die letzten bekannten Preise des Hauses am Zustand der EID, solange seine Quelle
    schweigt -> {Viertel (unix): ct brutto}, sonst {}. Wirft nie."""
    try:
        a = z.get('attributes') or {}
        t = _dt.datetime.fromisoformat(a['stand'])
        h = haus_gemerkt({'eid': 0, 'preise': a['haus']}, 0, jetzt) if a.get('fassung') == FASSUNG and abs((jetzt - t).total_seconds()) <= 7200 else None
        return h[0] if h else {}
    except Exception:   # noqa: BLE001
        return {}


def _viertel(tag, tz):
    a = _dt.datetime.combine(tag, _dt.time(0), tzinfo=tz).timestamp()
    b = _dt.datetime.combine(tag + _dt.timedelta(days=1), _dt.time(0), tzinfo=tz).timestamp()
    return [int(a) + VIERTEL_S * i for i in range(int(round((b - a) / VIERTEL_S)))]


def _je_stunde(R):
    """Viertel -> der Mittelwert ihrer Stunde (nur ganze Stunden)"""
    H = {}
    for s, w in R.items():
        H.setdefault(s // 3600, []).append(w)
    return {h * 3600 + k: sum(L) / 4.0 for h, L in H.items() if len(L) == 4 for k in range(0, 3600, VIERTEL_S)}


def anpassen(R, E):
    """Boerse R und Preise des Hauses E -> {'a', 'b', 'rest', 'stunden': bool} oder {'grund'}. Rechnet der Anbieter stundenweise ab, wird auch die Boerse je Stunde gemittelt."""
    if len(E) < 40:
        return {'grund': 'zu wenige bekannte Preise zum Umrechnen'}
    best = None
    for stunden in (False, True):
        X = _je_stunde(R) if stunden else R
        P = [(X[s], w) for s, w in E.items() if s in X]
        if len(P) < 40:
            continue
        mx, my = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        sxx = sum((p[0] - mx) ** 2 for p in P)
        if max(p[0] for p in P) - min(p[0] for p in P) < SPREIZUNG_CT:
            return {'grund': 'bekannte Preise fast gleich, Umrechnung nicht moeglich'}
        a = sum((p[0] - mx) * (p[1] - my) for p in P) / sxx
        b = my - a * mx
        rest = sorted(abs(a * p[0] + b - p[1]) for p in P)[int(0.95 * (len(P) - 1))]
        if best is None or rest < best['rest']:
            best = {'a': round(a, 5), 'b': round(b, 4), 'rest': round(rest, 3), 'stunden': stunden}
    if best is None:
        return {'grund': 'keine gemeinsamen Viertel zum Umrechnen'}
    if not A_VON <= best['a'] <= A_BIS or best['rest'] > REST_CT:
        return {'grund': NICHT_GENAU}
    return best


def _mez(jahr_tag, stunde):
    import zoneinfo
    return _dt.datetime.combine(jahr_tag, _dt.time(stunde), tzinfo=zoneinfo.ZoneInfo('Europe/Berlin')).timestamp()


def _mez_tag(s):
    import zoneinfo
    return _dt.datetime.fromtimestamp(s, zoneinfo.ZoneInfo('Europe/Berlin')).date()


def umrechnen(R, E, abruf, letzte=None):
    """-> wie anpassen(). abruf (unix) = wann R geholt wurde, letzte = die letzte gute Umrechnung oder None. Gleiche Viertel am Anfang von E zaehlen nicht:
    Quellen, die erst ab jetzt liefern, sind dort aufgefuellt (basis/preis_quelle.py)."""
    L = sorted(E.items())
    k = next((i for i, (_s, w) in enumerate(L) if w != L[0][1]), len(L))
    if k == len(L) and len(L) >= 40:
        return anpassen(R, E)   # ein flacher Preis: der Grund steht dort
    E = dict(L[k:])
    ende = _mez(_mez_tag(abruf) + _dt.timedelta(days=1), 0)
    fest = {s: w for s, w in E.items() if s < ende and s in R}
    if len(fest) >= 40:
        u = anpassen(R, fest)
        if 'grund' not in u or u['grund'] == NICHT_GENAU:
            return u
    if isinstance(letzte, dict) and _zahl(letzte.get('a')) is not None and _zahl(letzte.get('b')) is not None:
        return dict(letzte, stunden=bool(letzte.get('stunden')))
    u = anpassen(R, E)   # noch keine Umrechnung: stand morgen beim Abruf schon fest, passt sie auch darueber
    return {'grund': 'Noch zu wenige bekannte Preise zum Umrechnen'} if u.get('grund') == NICHT_GENAU else u


def zonen(zustand):
    """ZONEN_V1: die Fenster am Preis-Sensor oder None (keine, kaputt)"""
    Z = ((zustand or {}).get('attributes') or {}).get('zonen')
    return Z if Z is not None and not _pq().zonen_fehler(Z) else None


def _pq():
    """basis/preis_quelle.py neben dieser Datei (der Verteiler laedt diese Datei per Pfad; er braucht nur lesen())"""
    import importlib.util as ilu
    import os
    sp = ilu.spec_from_file_location('es_basis_preis_quelle', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preis_quelle.py'))
    m = ilu.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def mit_zonen(W, Z, tz, vz=1):
    """ZONEN_V1: {Viertel: ct} plus (vz 1) oder minus (vz -1) die Fenster; ohne Fenster dasselbe Objekt"""
    if not Z or not W:
        return W
    zu = _pq().zuschlag
    return {s: round(w + vz * zu(Z, s, tz), 4) for s, w in W.items()}


def dahinter(R, E, u):
    """-> {Viertel: ct brutto} nur hinter dem letzten bekannten Viertel des Hauses"""
    ab = max(E)
    X = _je_stunde(R) if u['stunden'] else R
    return {s: round(u['a'] * w + u['b'], 3) for s, w in sorted(X.items()) if s > ab}


def _tag_h(W, tag, tz):
    """{Viertel: ct} -> 24 Stundenmittel des Ortstags (None: Stunde fehlt)"""
    H = {}
    for s in _viertel(tag, tz):
        if s in W:
            H.setdefault(_dt.datetime.fromtimestamp(s, tz).hour, []).append(W[s])
    return [round(sum(H[h]) / len(H[h]), 3) if len(H.get(h, ())) >= 4 else None for h in range(24)]


def nachziehen(alt, kennung, E, V, tz, abruf=None):
    """Der laufende Vergleich. alt = {'kennung', 'offen': {Tag: {'p', 'w'}}, 'tage': {Tag: [Fehler Vorhersage, Fehler Wiederholung]}} oder None; E = echte Preise,
    V = Vorhersage dahinter ({}: keine), abruf (unix) = wann sie geholt wurde: ab 12 Uhr MEZ am Vortag koennen die Boersenpreise schon darin stehen, dann
    zaehlt sie nicht als Vorhersage. Ein gewerteter Tag wird nie neu angelegt. -> neuer Stand."""
    alt = alt if isinstance(alt, dict) and alt.get('kennung') == kennung else {}
    offen, tage = alt.get('offen'), alt.get('tage')   # Kaputtes faellt weg, statt den Lauf fuer immer zu werfen
    offen = {d: x for d, x in offen.items() if _datum(d) and isinstance(x, dict) and all(isinstance(x.get(k), list) and len(x[k]) == 24
             and all(v is None or _zahl(v) is not None for v in x[k]) for k in ('p', 'w'))} if isinstance(offen, dict) else {}
    tage = {d: x for d, x in tage.items() if _datum(d) and isinstance(x, list) and len(x) == 2 and None not in (_zahl(x[0]), _zahl(x[1]))} if isinstance(tage, dict) else {}
    if E:
        letzter = _dt.datetime.fromtimestamp(max(E), tz).date()
        w = _tag_h(E, letzter, tz)
        ziel = letzter + _dt.timedelta(days=1)
        for d in list(offen):
            t = _dt.date.fromisoformat(d)
            ist = _tag_h(E, t, tz)
            if all(x is not None for x in ist) or sum(x is not None for x in ist) >= 23:
                T = [(i, p, q) for i, p, q in zip(ist, offen[d]['p'], offen[d]['w']) if None not in (i, p, q)]
                if len(T) >= 22:
                    tage[d] = [round(sum(abs(p - i) for i, p, _q in T) / len(T), 3), round(sum(abs(q - i) for i, _p, q in T) / len(T), 3)]
                del offen[d]
            elif t < letzter:
                del offen[d]   # der Tag ist vorbei, seine Preise sah die App nie
        if V and ziel.isoformat() not in tage and (abruf is None or abruf < _mez(letzter, 12)) and sum(x is not None for x in w) >= 23:
            p = _tag_h(V, ziel, tz)
            if sum(x is not None for x in p) >= 23:
                offen.setdefault(ziel.isoformat(), {'p': p, 'w': w})   # der erste Stand zaehlt
    return {'kennung': kennung, 'offen': offen, 'tage': {d: tage[d] for d in sorted(tage)[-TAGE:]}}


def _datum(d):
    try:
        return _dt.date.fromisoformat(d).isoformat() == d
    except (TypeError, ValueError):
        return False


def urteil(stand):
    """-> {'tage', 'fehler_prognose_ct', 'fehler_wiederholung_ct'}; nur zum Ansehen, schaltet nichts um (NUR_AUSFALL_V1)"""
    L = list(((stand or {}).get('tage') or {}).values())
    p, w = sum(x[0] for x in L), sum(x[1] for x in L)
    return {'tage': len(L), 'fehler_prognose_ct': round(p / len(L), 2) if L else None, 'fehler_wiederholung_ct': round(w / len(L), 2) if L else None}


def zustand(V, u, ur, abruf, jetzt, tz, grund=None, haus=None):
    """-> Koerper fuer EID. state: 'gilt' oder 'wiederholung' (dann ohne reihe, mit grund). haus: die gemerkten Preise des Hauses, nur solange seine Quelle schweigt"""
    if grund is None and not V:
        grund = 'keine Vorhersage hinter den bekannten Preisen'
    a = {'friendly_name': 'Strompreis-Vorhersage', 'reihe_einheit': 'ct/kWh', 'quelle': QUELLE, 'abruf': abruf, 'stand': jetzt.astimezone(tz).isoformat(timespec='seconds'),
         'umrechnung': u if u and 'a' in u else None, 'vergleich': ur, 'grund': grund, 'fassung': FASSUNG}
    a['viertel'] = [] if grund else [[s, w] for s, w in sorted(V.items())]
    if haus:
        a['haus'] = [[s, w] for s, w in sorted(haus.items())]
    return {'state': 'wiederholung' if grund else 'gilt', 'attributes': a}


def zu_alt(abruf, jetzt):
    try:
        t = _dt.datetime.fromisoformat(str(abruf))
        return t.tzinfo is None or not -600 <= (jetzt - t).total_seconds() <= ALT_MAX_S
    except ValueError:
        return True


def lesen(z, jetzt):
    """Fuer Verteiler und zeitreihe.py: Zustand der EID -> {Viertel (unix): ct brutto}; {} wenn sie fehlt, nicht gilt, zu alt oder kaputt ist. Wirft nie."""
    try:
        a = z.get('attributes') or {}
        if z.get('state') != 'gilt' or a.get('fassung') != FASSUNG or zu_alt(a.get('abruf'), jetzt):
            return {}
        out = {}
        for s, w in a['viertel']:
            w = _zahl(w)
            if w is None or abs(w) > CT_MAX or int(s) % VIERTEL_S:
                return {}
            out[int(s)] = w
        return out
    except Exception:   # noqa: BLE001
        return {}


def selbsttest():
    import zoneinfo
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)

    def wirft(f, wort):
        try:
            f()
        except ValueError as x:
            return wort in str(x)
        return False
    tz = zoneinfo.ZoneInfo('Europe/Berlin')
    J = _dt.datetime(2026, 12, 22, 14, 5, tzinfo=tz)
    d0 = J.date()
    bo = lambda s, k=0.0: 10.0 + 6.0 * math.sin(s / 86400.0 * 2 * math.pi) + 1.5 * math.sin(s / 900.0) + k   # noqa: E731

    def antw(tag=d0, tage=6, m=15, f=bo):
        a = _viertel(tag, tz)[0]
        s = list(range(a, a + tage * 86400, m * 60))
        return {'s': s, 't': [round(f(x), 4) for x in s]}

    def haus(tag=d0, morgen=True, f=lambda s: 1.19 * (bo(s) + 14.0), form=lambda s, w: {'t': 'x', 'ct': w}):
        g = lambda t: [form(s, f(s)) for s in _viertel(t, tz)]   # noqa: E731
        return {'state': '30', 'attributes': {'heute_viertel': g(tag), 'morgen_viertel': g(tag + _dt.timedelta(days=1)) if morgen else [], 'viertel_abruf': J.replace(day=tag.day).isoformat()}}
    R = reihe(antw())
    E = echte(haus(), J, tz)
    ck(len(R) == 576 and len(E) == 192 and max(E) == _viertel(d0 + _dt.timedelta(days=1), tz)[-1], 'Laengen %d %d' % (len(R), len(E)))
    u = anpassen(R, E)
    ck(abs(u['a'] - 1.19) < 1e-3 and abs(u['b'] - 1.19 * 14) < 0.02 and u['rest'] < 0.01 and not u['stunden'], 'Umrechnung findet Steuer und Aufschlag selbst (%s)' % u)
    V = dahinter(R, E, u)
    ck(min(V) == max(E) + 900 and len(V) == 384 and abs(V[min(V)] - 1.19 * (bo(min(V)) + 14)) < 0.02, 'nur hinter dem letzten echten Viertel, im Preis des Hauses')
    ck(echte(haus(form=lambda s, w: w), J, tz) == E and all(abs(echte(haus(form=lambda s, w: {'total': w / 100}), J, tz)[s] - E[s]) < 1e-9 for s in E), 'Zahl und EUR-Eintrag wie ct')
    uh = anpassen(R, echte(haus(f=lambda s: 1.19 * (sum(bo(s // 3600 * 3600 + 900 * k) for k in range(4)) / 4 + 14)), J, tz))
    ck(uh.get('stunden') is True and uh['rest'] < 0.01, 'Anbieter rechnet je Stunde ab (%s)' % uh)
    ck('grund' in anpassen(R, echte(haus(f=lambda s: 32.0), J, tz)), 'fester Preis -> keine Vorhersage')
    ck('grund' in anpassen(R, echte(haus(f=lambda s: 20.0 if s // 3600 % 24 < 6 else 35.0), J, tz)), 'Tag/Nacht-Tarif -> keine Vorhersage')
    ck('grund' in anpassen(R, echte(haus(f=lambda s: 1.19 * (bo(s + 20000) + 14)), J, tz)), 'andere Boerse -> keine Vorhersage')
    ck('grund' in anpassen(reihe(antw(f=lambda s: 10.0 + (s % 1800) / 1e4)), E) and 'grund' in anpassen(R, {}), 'flache Boerse oder nichts bekannt -> keine Vorhersage')
    ck(len(reihe(antw(m=60))) == 576 and len(set(list(reihe(antw(m=60)).values())[:4])) == 1, 'Stundenwerte auf Viertel gelegt')
    ck(wirft(lambda: reihe(None), 'unlesbar') and wirft(lambda: reihe({'s': [1], 't': [1]}), 'unlesbar') and wirft(lambda: reihe(antw(f=lambda s: 9999.0)), 'unplausibel')
       and wirft(lambda: reihe({'s': antw()['s'], 't': [None] * 576}), 'unplausibel') and wirft(lambda: reihe(antw(m=120)), 'Raster'), 'kaputte Antworten werfen')
    ck(url('DE', J, tz) == BASIS + '?region=DE&unit=CT_PER_KWH&hours=168&startTs=2026-12-21T23:00:00Z' and url('DE', _dt.datetime(2026, 12, 22, 23, 30, tzinfo=_dt.timezone.utc), tz).endswith('2026-12-22T23:00:00Z'), 'url ab Mitternacht Ortszeit')
    ck(zone('DE') == 'DE' and zone('LU') == 'DE' and zone(None) == 'DE' and zone('AT') == 'AT' and zone('SE') is None, 'Zonen')
    ur0 = urteil(None)
    z = zustand(V, u, ur0, J.isoformat(), J, tz)
    ck(z['state'] == 'gilt' and lesen(z, J) == V and lesen(z, J + _dt.timedelta(hours=27)) == {} and lesen(None, J) == {} and lesen({'state': 'unavailable'}, J) == {}, 'lesen: gilt / zu alt / fehlt')
    zk = {'state': 'gilt', 'attributes': dict(z['attributes'], viertel=[[min(V), None]])}
    ck(lesen(zk, J) == {} and lesen(zustand(V, u, ur0, J.isoformat(), J, tz, 'x'), J) == {} and lesen(zustand({}, u, ur0, J.isoformat(), J, tz), J) == {}, 'lesen: kaputt, mit Grund, leer -> {}')

    def laufe(fehler_p, tage=10, k='DE', st=None, aus=()):
        """je Tag 14 Uhr; echte Boerse springt je Tag um 4 ct, die Vorhersage liegt um fehler_p(tag) daneben"""
        echt = lambda s: bo(s) + 4.0 * ((s // 86400) % 2)   # noqa: E731
        for i in range(tage):
            t = d0 + _dt.timedelta(days=i)
            if i in aus:
                continue
            j = _dt.datetime.combine(t, _dt.time(14), tzinfo=tz)
            H = {'attributes': {'heute_viertel': [1.19 * echt(s) + 17 for s in _viertel(t, tz)], 'morgen_viertel': [1.19 * echt(s) + 17 for s in _viertel(t + _dt.timedelta(days=1), tz)], 'viertel_abruf': j.isoformat()}}
            e = echte(H, j, tz)
            r = reihe(antw(t, f=lambda s: echt(s) + (fehler_p(i) if s > max(e) else 0.0)))
            for _ in range(2):
                st = nachziehen(st, k, e, dahinter(r, e, anpassen(r, e)), tz)
        return st
    s1 = laufe(lambda i: 1.0)
    u1 = urteil(s1)
    ck(u1['tage'] == 7 and abs(u1['fehler_prognose_ct'] - 1.19) < 0.01 and u1['fehler_wiederholung_ct'] > 3.0 and len(s1['offen']) == 1, 'Vergleich: Vorhersage besser (%s)' % u1)
    s2 = laufe(lambda i: 9.0)
    u2 = urteil(s2)
    z2 = zustand(V, u, u2, J.isoformat(), J, tz)
    ck(u2['fehler_prognose_ct'] > u2['fehler_wiederholung_ct'] and z2['state'] == 'gilt' and lesen(z2, J) == V and z2['attributes']['vergleich'] == u2, 'NUR_AUSFALL_V1: traf sie schlechter, gilt sie trotzdem, der Vergleich bleibt sichtbar')
    ck(nachziehen(s2, 'AT', {}, {}, tz) == {'kennung': 'AT', 'offen': {}, 'tage': {}}, 'andere Zone -> von vorn')
    # Funde des Zweitpruefers 22.12.2026
    ab = J.replace(hour=11, minute=57).timestamp()
    Rs = reihe(antw(f=lambda s: bo(s) + (3.0 * math.cos(s / 7000.0) if s >= _viertel(d0 + _dt.timedelta(days=1), tz)[0] else 0.0)))   # morgen beim Abruf noch geschaetzt
    ck('grund' in anpassen(Rs, E) and abs(umrechnen(Rs, E, ab)['a'] - 1.19) < 1e-3, 'neue Preise nach dem Abruf: die Umrechnung bleibt')
    Em = {s: w for s, w in E.items() if s >= _viertel(d0 + _dt.timedelta(days=1), tz)[0]}
    ck(umrechnen(Rs, Em, ab, u)['a'] == u['a'] and 'zu wenige' in umrechnen(Rs, Em, ab)['grund'], 'am Tag danach: die letzte gute Umrechnung, ohne sie ein wahrer Grund')
    for h_ in (2, 12, 20):   # Quelle ab jetzt: davor aufgefuellt
        n_ = J.replace(hour=h_, minute=0).timestamp()
        Ef = {s: (E[int(n_)] if s < n_ else w) for s, w in E.items()}
        ck(abs(umrechnen(R, Ef, n_).get('a', 0) - 1.19) < 1e-3, 'Quelle liefert erst ab jetzt (%d Uhr)' % h_)
    ck(umrechnen(R, {s: 32.0 for s in E}, ab, u).get('grund') and umrechnen(R, echte(haus(f=lambda s: 20.0 if s // 3600 % 24 < 6 else 35.0), J, tz), ab, u)['grund'] == NICHT_GENAU, 'fester Preis und Zeitzonen auch mit alter Umrechnung: keine Vorhersage')
    Eh = {s: w for s, w in E.items() if s < _viertel(d0 + _dt.timedelta(days=1), tz)[0]}
    V1 = dahinter(R, Eh, u)
    ck(len(nachziehen(None, 'DE', Eh, V1, tz, ab)['offen']) == 1 and nachziehen(None, 'DE', Eh, V1, tz, ab + 3600)['offen'] == {}, 'nach 12 Uhr geholt: morgen zaehlt nicht als Vorhersage')
    g_ = nachziehen(nachziehen(None, 'DE', Eh, {s: w + 25 for s, w in V1.items()}, tz, ab), 'DE', E, V, tz, ab)
    ck(nachziehen(g_, 'DE', Eh, V1, tz, ab)['tage'] == g_['tage'] and list(nachziehen(g_, 'DE', Eh, V1, tz, ab)['offen']) == list(g_['offen']), 'ein gewerteter Tag wird nicht neu angelegt')
    for k_ in ({'offen': {'x': {}}}, {'offen': [1]}, {'tage': {'2026-12-20': [None, 1]}}, {'offen': {'2026-12-23': {}}}, {'tage': 3}):
        ck(urteil(nachziehen(dict({'kennung': 'DE'}, **k_), 'DE', E, V, tz, ab))['tage'] <= 1, 'kaputter Vergleich %s' % k_)
    ck(urteil(laufe(lambda i: 1.0, aus=(3, 4)))['tage'] >= 4 and len(laufe(lambda i: 1.0, aus=(3, 4))['offen']) == 1, 'Tage ohne App zaehlen nicht')
    # ZONEN_V1
    Z3 = [{'von': '16:45', 'bis': '20:15', 'ct': 3.6}, {'von': '23:45', 'bis': '04:45', 'ct': -5.87}]
    zu_ = _pq().zuschlag
    Hz = haus(f=lambda s: 1.19 * (bo(s) + 14.0) + zu_(Z3, s, tz))
    Hz['attributes']['zonen'] = Z3
    Ez = echte(Hz, J, tz)
    Eo = mit_zonen(Ez, zonen(Hz), tz, -1)
    ck('grund' in umrechnen(R, Ez, ab) and abs(umrechnen(R, Eo, ab)['a'] - 1.19) < 1e-3, 'Fenster: ohne Abzug passt keine Gerade, mit Abzug die richtige')
    Vz = mit_zonen(dahinter(R, Eo, umrechnen(R, Eo, ab)), Z3, tz)
    ck(min(Vz) == max(Ez) + 900 and all(abs(w - 1.19 * (bo(s) + 14) - zu_(Z3, s, tz)) < 0.03 for s, w in Vz.items()), 'Fenster: die Vorhersage traegt sie wieder')
    ck(zonen(haus()) is None and zonen({'attributes': {'zonen': [{}]}}) is None and zonen(None) is None and mit_zonen(E, None, tz) is E, 'ohne oder mit kaputten Fenstern: nichts')
    for t_ in (_dt.date(2027, 3, 27), _dt.date(2027, 10, 30)):   # der Tag danach ist der Umstelltag
        j = _dt.datetime.combine(t_, _dt.time(14), tzinfo=tz)
        H = lambda t: {'attributes': {'heute_viertel': [1.19 * bo(s) + 17 for s in _viertel(t, tz)], 'morgen_viertel': [], 'viertel_abruf': _dt.datetime.combine(t, _dt.time(9), tzinfo=tz).isoformat()}}   # noqa: E731
        e = echte(H(t_), j, tz)
        r = reihe(antw(t_))
        st = nachziehen(None, 'DE', e, dahinter(r, e, anpassen(r, e)), tz)
        e2 = echte(H(t_ + _dt.timedelta(days=1)), j, tz)
        ck(len(st['offen']) == 1 and list(nachziehen(st, 'DE', e2, {}, tz)['tage'].values())[0][0] < 0.01, 'Umstelltag %s' % t_)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 0 if not n[1] else 1


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
