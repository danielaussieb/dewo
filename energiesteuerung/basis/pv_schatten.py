#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.pv_schatten -- PV_SCHATTEN_V1 (25.12.2026, Nutzer 11:01 "Ja, still lernen"; BAU_2026-12-70_PREIS_PV Abschn. 13): Baum, Nachbarhaus oder Hang nehmen der PV
jeden Tag zur selben Zeit Sonne. Keine Prognose weiss davon; der 7-Tage-Faktor (basis/pv_faktor.py) kennt nur den ganzen Tag. Die App lernt es aus der Messung,
gefragt wird niemand.

Je volle Stunde (in UTC, die Zeitumstellung verschiebt den Schatten nicht) ein Faktor: gemessen / Prognose vom Vorabend der letzten LERN_TAGE Tage, bezogen auf
das Verhaeltnis des ganzen Tags. Er verschiebt nur, wann am Tag der Strom kommt; wie viel es ist, bleibt Sache des 7-Tage-Faktors. Der Verteiler wendet ihn so an,
dass keine Stunde ueber die Prognose steigt. Klare Tage zaehlen von selbst mehr (Summen, kein Mittel der Verhaeltnisse); abgeregelte Stunden und Stunden ohne
Zaehlerstand zaehlen nicht.

Selbstpruefung: fuer jeden der letzten PRUEF_TAGE Tage wird nachgerechnet, wie weit die Prognose mit und ohne den Faktor danebenlag, gelernt jeweils nur aus den
Tagen davor. Der Faktor gilt erst, wenn der Fehler mit ihm um mindestens 2 Prozent kleiner war, und nur, solange er (auch in den letzten sieben Tagen) nicht groesser ist als ohne. Gemessen am
Referenzstandort (60 gepruefte Herbsttage, Prognose 16 h vorher; Schatten kuenstlich dazugerechnet), Fehler je Stunde im Verhaeltnis zum Ertrag, ohne Lernen ->
mit Selbstpruefung: ohne Schatten 0,461 -> 0,458, bis 35 Prozent ab Mittag 0,457 -> 0,438, bis 70 Prozent ab Mittag 0,508 -> 0,407, bis 50 Prozent am Morgen
0,515 -> 0,452.
Grenze: ein Baum im Winter ist kahl, die Sonne steht jeden Monat anders -- das Gelernte hinkt rund zwei Wochen nach. Trueber Himmel wirft keinen Schatten: dort
nimmt der Faktor zu viel aus der einen und zu wenig aus der anderen Stunde.
Wo der 7-Tage-Faktor nahe 1 liegt, kann der Plan die uebrigen Stunden nicht ueber die Prognose heben: dort sinkt mit dem Schatten auch die Tagessumme (vorsichtige Seite).
Die Tage kommen aus dem Stand von basis/pv_faktor.py ({'tage': {Datum: {'w', 'h', 'abr', ...}}}). Rein, ohne Netz und Dateien; start.py ruft an und legt ab."""
import datetime as _dt
import json
import math
import sys

try:
    from basis import pv_faktor as _pf
except ImportError:
    import pv_faktor as _pf

FASSUNG = 'PV_SCHATTEN_V1'
EID = 'sensor.es_pv_schatten'
LERN_TAGE = 28
PRUEF_TAGE = 21
HALTEN_TAGE = LERN_TAGE + PRUEF_TAGE + 1
MIN_LERN = 5         # so viele Tage, bevor es ueberhaupt einen Faktor zu pruefen gibt
MIN_PRUEF = 7        # so viele Tage muss er sich bewaehrt haben
EIN, AUS = 0.98, 1.0   # Fehler mit / ohne: darunter schaltet er sich ein, darueber wieder aus
DAEMPFUNG = 0.1      # Anteil einer mittleren Tagesprognose, der je Stunde "kein Schatten" sagt: wenig Licht, wenig Aussage
KLEMME = (0.15, 1.6)
ZEIGEN_AB = 0.15     # erst eine Stunde mit so viel weniger heisst in der Anzeige Schatten
_utc = _dt.timezone.utc


def _utc_stunde(tag, h, tz):
    return _dt.datetime.combine(tag, _dt.time(h), tzinfo=tz).astimezone(_utc).hour


def tag_lesen(x, tag, tz):
    """ein Tag aus dem Stand von pv_faktor -> [[Prognose je UTC-Stunde], [gemessen je UTC-Stunde]] in kWh, None = zaehlt nicht; oder None (der Tag sagt nichts)"""
    if not isinstance(x, dict) or not isinstance(x.get('w'), list) or len(x['w']) != 24 or not isinstance(x.get('h'), dict) or _pf._zahl(x.get('ist')) is None:
        return None
    w = [_pf._zahl(v) for v in x['w']]
    if None in w or sum(w) < _pf.PROG_MIN_KWH:
        return None
    H = {int(h): _pf._zahl(v) for h, v in x['h'].items() if str(h).isdigit()}
    A = _pf.stunden_abgeregelt(x)
    A = set(A) | {h + d for h in A for d in (-1, 1)}
    P, M = [None] * 24, [None] * 24
    for h in range(24):
        a, b = 0.0 if h == 0 else H.get(h - 1), H.get(h)
        if w[h] <= 0.0 or a is None or b is None or h in A or b < a:   # b < a: der Zaehler sprang hier auf null; ohne Prognose (nachts) sagt die Stunde nichts, der Zaehler kann dort noch gestern tragen
            continue
        u = _utc_stunde(tag, h, tz)
        P[u], M[u] = round(w[h], 3), round(b - a, 3)
    hell = sum(p for p in P if p is not None)
    return [P, M] if hell >= _pf.REST_ANTEIL * sum(w) and hell >= _pf.PROG_MIN_KWH else None


def _paare(T):
    """[(Prognose, gemessen)] je Stunde, summiert ueber die Tage T"""
    S = [[0.0, 0.0] for _ in range(24)]
    for P, M in T:
        for u in range(24):
            if P[u] is not None and M[u] is not None:
                S[u][0] += P[u]; S[u][1] += M[u]
    return S


def form(T):
    """Tage [[P, M]] -> 24 Faktoren je UTC-Stunde; ueber alle Tage gerechnet bleibt die Prognose gleich gross. None ohne Messung"""
    S = _paare(T)
    wp, wm = sum(p for p, _m in S), sum(m for _p, m in S)
    if not T or wp <= 0 or wm <= 0:
        return None
    g, k = wm / wp, DAEMPFUNG * wp / len(T)
    F = [min(KLEMME[1], max(KLEMME[0], (m / g + k) / (p + k))) for p, m in S]
    s = sum(p * f for (p, _m), f in zip(S, F))
    return [f * wp / s for f in F]


def tagesfaktor(T):
    """wie basis/pv_faktor.py: gemessen / Prognose der letzten sieben Tage, hoechstens 1"""
    S = _paare(T[-_pf.TAGE:])
    p = sum(x[0] for x in S)
    return min(1.0, max(0.0001, sum(x[1] for x in S) / p)) if p > 0 else 1.0


def wirkt(f, fx):
    """der Faktor einer Stunde, wie ihn der Verteiler anwendet: mit dem Tagesfaktor fx zusammen nie ueber der Prognose"""
    return min(f, 1.0 / fx)


def pruefen(tage, heute):
    """{Datum: [P, M]} -> [(Datum, Fehler ohne, Fehler mit)] der letzten PRUEF_TAGE Tage in kWh, gelernt nur aus den Tagen davor"""
    D, L = sorted(d for d in tage if d < heute.isoformat()), []
    for i, d in enumerate(D):
        ab = (_dt.date.fromisoformat(d) - _dt.timedelta(days=LERN_TAGE)).isoformat()
        T = [tage[x] for x in D[:i] if x >= ab]
        f = form(T) if len(T) >= MIN_LERN else None
        if f is None:
            continue
        fx, (P, M) = tagesfaktor(T), tage[d]
        X = [(P[u] * fx, M[u], wirkt(f[u], fx)) for u in range(24) if P[u] is not None and M[u] is not None]
        L.append((d, sum(abs(p - m) for p, m, _f in X), sum(abs(p * k - m) for p, m, k in X)))
    return L[-PRUEF_TAGE:]


def bewaehrt(L, an):
    """die geprueften Tage L -> gilt der Faktor? Ueber alle Tage besser UND zuletzt nicht schlechter (Baum gefaellt, Laub weg)"""
    ohne, mit = sum(x[1] for x in L), sum(x[2] for x in L)
    return len(L) >= MIN_PRUEF and ohne > 0 and mit < (AUS if an else EIN) * ohne and sum(x[2] for x in L[-MIN_PRUEF:]) <= sum(x[1] for x in L[-MIN_PRUEF:])


def _datum(d):
    try:
        return _dt.date.fromisoformat(d).isoformat() == d
    except (TypeError, ValueError):
        return False


def nachziehen(alt, stand, heute, tz):
    """alt = {'kennung', 'tage': {Datum: [P, M]}, 'an', 'bis'} oder None; stand = der Stand von basis/pv_faktor.py -> neuer Stand. Ein Tag wird einmal uebernommen, sobald
    er vorbei ist; danach wird einmal neu entschieden, ob der Faktor gilt. Wirft nie bei falschen Werten."""
    stand = stand if isinstance(stand, dict) else {}
    alt = alt if isinstance(alt, dict) and alt.get('kennung') == stand.get('kennung') and alt.get('fassung') == FASSUNG and isinstance(alt.get('tage'), dict) else {}
    ab, T = (heute - _dt.timedelta(days=HALTEN_TAGE)).isoformat(), {}
    zahlen = lambda L: isinstance(L, list) and len(L) == 24 and all(v is None or (_pf._zahl(v) is not None and v >= 0) for v in L)
    for d, x in (alt.get('tage') or {}).items():
        if _datum(d) and ab <= d < heute.isoformat() and isinstance(x, list) and len(x) == 2 and zahlen(x[0]) and zahlen(x[1]):
            T[d] = x
    voll = {d for d, _i, _p in _pf.voll(stand, heute, None)} if stand.get('tage') else set()
    for d in sorted(voll):
        if _datum(d) and d not in T and d >= ab:
            x = tag_lesen(stand['tage'][d], _dt.date.fromisoformat(d), tz)
            if x is not None:
                T[d] = x
    an, bis = alt.get('an') is True, alt.get('bis')
    if T and max(T) != bis:
        L, bis = pruefen(T, heute), max(T)
        an = bewaehrt(L, an)
    return {'fassung': FASSUNG, 'kennung': stand.get('kennung'), 'tage': dict(sorted(T.items())), 'an': an and bool(T), 'bis': bis if T else None}


def zustand(neu, jetzt, tz):
    """-> Koerper fuer sensor.es_pv_schatten: state an | lernt | aus; Attribut faktor (24 Werte je UTC-Stunde) nur, wenn er gilt"""
    heute = jetzt.astimezone(tz).date()
    ab = (heute - _dt.timedelta(days=LERN_TAGE)).isoformat()
    T = [x for d, x in sorted(neu['tage'].items()) if ab <= d < heute.isoformat()]
    L = pruefen(neu['tage'], heute)
    f = form(T) if len(T) >= MIN_LERN else None
    an = bool(neu.get('an')) and f is not None
    ohne, mit = sum(x[1] for x in L), sum(x[2] for x in L)
    a = {'friendly_name': 'PV Schatten je Stunde', 'stand': jetzt.astimezone(tz).isoformat(timespec='seconds'), 'tage': len(T), 'geprueft_tage': len(L),
         'fehler_ohne_kwh': round(ohne, 1), 'fehler_mit_kwh': round(mit, 1), 'fassung': FASSUNG}
    if an:
        a['faktor'] = [round(x, 3) for x in f]
        a['stunden'] = stunden(T, f, heute, tz)
    return {'state': 'an' if an else 'lernt' if len(L) < MIN_PRUEF else 'aus', 'attributes': a}


def stunden(T, f, heute, tz):
    """fuer die Anzeige -> [[Ortsstunde, Anteil weniger]]: die Stunden, die gegen den Rest des Tages deutlich fehlen und an denen ueberhaupt etwas zu holen ist"""
    S = _paare(T)
    gross = max(p for p, _m in S)
    aus = []
    for h in range(24):
        u = _utc_stunde(heute, h, tz)
        if S[u][0] >= 0.1 * gross and f[u] <= 1.0 - ZEIGEN_AB:
            aus.append([h, round(1.0 - f[u], 2)])
    return aus


def selbsttest():
    import zoneinfo
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)
    tz = zoneinfo.ZoneInfo('Europe/Berlin')
    F24 = [0] * 8 + [1, 2, 3, 4, 4, 3, 2, 1] + [0] * 8   # Prognose je Ortsstunde, 20 kWh
    wetter = [1.0, 0.4, 0.8, 0.2, 1.0, 0.6, 0.9]

    def tage(k, schatten=lambda u: 0.0, d0=_dt.date(2026, 3, 1), hoch=1.0, abr=None):
        """k Tage wie im Stand von pv_faktor; schatten(UTC-Stunde) = Anteil, der fehlt (je klarer, desto mehr)"""
        T = {}
        for i in range(k):
            d, q, s, H = d0 + _dt.timedelta(days=i), wetter[i % 7], 0.0, {}
            for h in range(24):
                u = _utc_stunde(d, h, tz)
                s += F24[h] * q * hoch * (1.0 - schatten(u) * q)
                H[str(h)] = round(s, 3)
            T[d.isoformat()] = dict({'w': [float(x) for x in F24], 'prog': 20.0, 'bis_h': 16, 'ist': round(s, 3), 'ist_um': 23.9, 'seit_h': 15.9, 'h': H}, **({'abr': abr} if abr else {}))
        return {'kennung': 'a', 'tage': T}, d0 + _dt.timedelta(days=k)

    def fahre(k, **kw):
        S, _d = tage(k, **kw)
        s, d0 = None, kw.get('d0', _dt.date(2026, 3, 1))
        for i in range(1, k + 1):
            h = d0 + _dt.timedelta(days=i)
            s = nachziehen(s, {'kennung': 'a', 'tage': {d: x for d, x in S['tage'].items() if (h - _dt.timedelta(days=14)).isoformat() <= d < h.isoformat()}}, h, tz)
        return s, _dt.datetime.combine(d0 + _dt.timedelta(days=k), _dt.time(6), tzinfo=tz)
    nachm = lambda u: 0.6 if u >= 12 else 0.0
    s, j = fahre(30, schatten=nachm)
    z = zustand(s, j, tz)
    a = z['attributes']
    ck(z['state'] == 'an' and a['faktor'][13] < 0.75 < 1.0 < a['faktor'][10] and a['fehler_mit_kwh'] < 0.8 * a['fehler_ohne_kwh'], 'Schatten ab Mittag wird gelernt und bewaehrt sich (%s)' % z)
    ck(a['stunden'] and all(h >= 13 for h, _x in a['stunden']) and len(s['tage']) == 30, 'Anzeige nennt nur die Stunden im Schatten, in Ortszeit (%s)' % a.get('stunden'))
    S = _paare(list(s['tage'].values())[-28:])
    ck(abs(sum(p * f for (p, _m), f in zip(S, form(list(s['tage'].values())[-28:]))) / sum(p for p, _m in S) - 1.0) < 1e-9, 'die Tagessumme der Prognose bleibt')
    s0, j0 = fahre(30)
    ck(zustand(s0, j0, tz)['state'] == 'aus' and 'faktor' not in zustand(s0, j0, tz)['attributes'], 'ohne Schatten kein Faktor (%s)' % zustand(s0, j0, tz))
    s1, j1 = fahre(MIN_LERN + MIN_PRUEF - 1, schatten=nachm)
    s2, j2 = fahre(MIN_LERN + MIN_PRUEF, schatten=nachm)
    ck((zustand(s1, j1, tz)['state'], zustand(s2, j2, tz)['state']) == ('lernt', 'an'), 'nach zwoelf Tagen fruehestens (%s %s)' % (zustand(s1, j1, tz)['state'], zustand(s2, j2, tz)['state']))
    # der Schatten verschwindet (Baum gefaellt): der Faktor schaltet sich aus
    S1, S2 = tage(30, schatten=nachm)[0], tage(21, d0=_dt.date(2026, 3, 31))[0]
    alles, s3, weg = dict(S1['tage'], **S2['tage']), None, None
    for i in range(1, 52):
        h = _dt.date(2026, 3, 1) + _dt.timedelta(days=i)
        s3 = nachziehen(s3, {'kennung': 'a', 'tage': {d: x for d, x in alles.items() if (h - _dt.timedelta(days=14)).isoformat() <= d < h.isoformat()}}, h, tz)
        if i > 30 and not s3['an'] and weg is None:
            weg = i - 30
    ck(weg is not None and 3 <= weg <= 14, 'Baum gefaellt: nach %s Tagen aus' % weg)
    # Zeitumstellung am 29.03.: der Schatten bleibt in UTC stehen
    s4, j4 = fahre(28, schatten=lambda u: 0.6 if u >= 12 else 0.0, d0=_dt.date(2026, 3, 15))
    f4 = zustand(s4, j4, tz)['attributes'].get('faktor') or [1] * 24
    ck(f4[12] < 0.8 and f4[11] > 1.0 and all(h >= 14 for h, _x in zustand(s4, j4, tz)['attributes'].get('stunden') or [[0, 0]]), 'ueber die Zeitumstellung (%s)' % f4)
    # abgeregelt, Luecke im Zaehler, Sprung auf null: diese Stunden zaehlen nicht
    x = tage(1)[0]['tage']['2026-03-01']
    t = tag_lesen(dict(x, abr={'12': 12}), _dt.date(2026, 3, 1), tz)
    ck([t[0][u] for u in (9, 10, 11, 12, 13)] == [3.0, None, None, None, 2.0], 'abgeregelte Stunden samt Rand zaehlen nicht (%s)' % t[0])
    t = tag_lesen(dict(x, h={k: v for k, v in x['h'].items() if k != '10'}), _dt.date(2026, 3, 1), tz)
    ck(t[0][9] is None and t[0][10] is None and t[0][11] == 4.0, 'fehlt ein Zaehlerstand, fehlen beide Stunden daran')
    ck(tag_lesen(dict(x, h=dict(x['h'], **{'7': 30.0})), _dt.date(2026, 3, 1), tz)[0][7] is None, 'Stand von gestern am Morgen: der Sprung zaehlt nicht')
    L7 = lambda mit: [(None, 1.0, mit)] * MIN_PRUEF
    ck([bewaehrt(L7(m), an) for m, an in ((0.97, False), (0.99, False), (0.99, True), (1.01, True))] == [True, False, True, False] and not bewaehrt(L7(0.5)[1:], True), 'an erst ab 2 Prozent besser, aus sobald schlechter, nie mit zu wenig Tagen')
    dn = [[0.2 if u == 5 else 4.0 if 8 <= u < 14 else None for u in range(24)], [0.0 if u == 5 else 4.0 if 8 <= u < 14 else None for u in range(24)]]
    ck(stunden([dn] * 7, [0.3 if u == 5 else 1.0 for u in range(24)], _dt.date(2026, 6, 1), tz) == [], 'eine Stunde fast ohne Sonne steht nicht als Schatten in der Anzeige')
    t = tag_lesen(dict(x, h=dict(x['h'], **{'0': 25.0})), _dt.date(2026, 3, 1), tz)
    ck(t is not None and t[0][23] is None and t[0][0] is None, 'Neustart um Mitternacht, der Zaehler traegt noch gestern: ohne Prognose zaehlt die Stunde nicht')
    ck(list(nachziehen(dict(s, tage=dict(s['tage'], **{'2026-03-1x': [[1.0] * 24, [1.0] * 24]})), {'kennung': 'a', 'tage': {}}, j.date(), tz)['tage']) == list(nachziehen(s, {'kennung': 'a', 'tage': {}}, j.date(), tz)['tage']), 'kaputtes Datum im Stand faellt heraus')
    ck(tag_lesen(dict(x, h={'10': 3.0}), _dt.date(2026, 3, 1), tz) is None and tag_lesen({}, _dt.date(2026, 3, 1), tz) is None and tag_lesen(None, _dt.date(2026, 3, 1), tz) is None, 'Tag ohne Stundenwerte')
    ck(nachziehen(s, {'kennung': 'b', 'tage': {}}, j.date(), tz)['tage'] == {} and not nachziehen(s, {'kennung': 'b', 'tage': {}}, j.date(), tz)['an'], 'andere Module oder andere Prognose: von vorn')
    for kaputt in (None, 5, {'kennung': 'a', 'fassung': FASSUNG, 'tage': {'2026-03-20': [[1], 'x'], '2026-03-21': 7}, 'an': True}, {'kennung': 'a', 'fassung': FASSUNG, 'tage': 3}):
        k = nachziehen(kaputt, {'kennung': 'a', 'tage': {}}, _dt.date(2026, 3, 25), tz)
        ck(k['tage'] == {} and k['an'] is False and zustand(k, j, tz)['state'] == 'lernt', 'kaputter Stand: von vorn (%s)' % str(kaputt)[:30])
    ck(form([[[0.0] * 24, [0.0] * 24]]) is None and form([]) is None and tagesfaktor([]) == 1.0, 'ohne Sonne kein Faktor')
    sn = nachziehen(None, tage(9, hoch=0.0)[0], _dt.date(2026, 3, 10), tz)
    ck(zustand(sn, j, tz)['state'] in ('lernt', 'aus') and not sn['an'], 'neun Tage Schnee')
    ck(wirkt(1.4, 0.8) == 1.25 and wirkt(1.4, 1.0) == 1.0 and wirkt(0.5, 0.8) == 0.5, 'nie ueber der Prognose')
    ck(len(json.dumps(fahre(80, schatten=nachm)[0])) < 40000 and len(fahre(80, schatten=nachm)[0]['tage']) <= HALTEN_TAGE, 'der Stand waechst nicht ohne Ende')
    ck(all(math.isfinite(v) and v > 0 for v in a['faktor']), 'nur Zahlen')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
