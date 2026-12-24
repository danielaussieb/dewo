#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.pv_letzte -- PV_LETZTE_V1 (22.12.2026, Gesamtpruefung Paket 1, Fund 1): faellt die Solarprognose aus, plante die App still mit 0 kWh Sonne.

zeitreihe.py merkt sich je Lauf die Stundenprognose, die gerade gilt (merken). Fehlt spaeter ein Tag des Plans, kommt er aus ersetzen():
  1. derselbe Tag aus dem letzten brauchbaren Stand (die Prognose von vorhin oder gestern),
  2. sonst das Mittel je Stunde ueber die bekannten Tage der Naehe (NAHE_TAGE), nur fuer die Tage des 48-h-Plans,
  3. sonst nichts: der Plan rechnet dort ohne Sonne, und genau das steht im Zeichen.
Zeichen (Attribut pv_ersatz der 48-h-Reihe, nur wenn etwas ersetzt ist): {'art', 'seit', 'tage', 'text'}
  seit = seit wann heute oder morgen ohne Prognose sind (der erste Lauf, der es sah; None bei 'keine' und 'kurz')
  art 'ausfall' (heute oder morgen fehlt), 'keine' (und es gibt auch keinen alten Stand), 'kurz' (die Quelle reicht nur nicht bis zum Plan-Ende: kein Fehler).
Leser: Verteiler (Status), Waechter (Meldung), basis/pv_faktor.py (lernt nicht aus Geschaetztem).
Rein: kein Netz, keine Datei, keine Uhr ausser Argument; nur Standardbibliothek. Zeiten sind Ortszeit des Standorts (aware)."""
import datetime as _dt
import math
import sys

FASSUNG = 'PV_LETZTE_V1'
NAHE_TAGE = 10       # so weit darf ein Tag weg sein, der fuer das Mittel zaehlt
BEHALTEN_TAGE = 14
RAND = 0.15          # so viel der Spitze darf am Rand eines ganzen Tages stehen (Quellen, die nur die Tagesstunden nennen)
LUECKE = 0.1         # so viel eines Tages darf in den Stunden liegen, die eine Quelle nicht nennt; mehr ist eine Luecke
MITTEL_TAGE = 7


def _zahl(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0 else None


def _tag(d):
    try:
        t = _dt.date.fromisoformat(d)
        return t if t.isoformat() == d else None
    except (TypeError, ValueError):
        return None


def _stand(alt):
    """gemerkter Stand -> {date: [24 x Wh oder None]}; Kaputtes faellt weg"""
    T = alt.get('tage') if isinstance(alt, dict) and alt.get('fassung') == FASSUNG else None
    return {_tag(d): [_zahl(x) for x in L] for d, L in T.items() if _tag(d) and isinstance(L, list) and len(L) == 24 and any(_zahl(x) is not None for x in L)} if isinstance(T, dict) else {}


def _um(alt):
    """wann die Prognose je Tag zuletzt da war -> {Datum: ISO}"""
    u = alt.get('um') if isinstance(alt, dict) and alt.get('fassung') == FASSUNG else None
    return {k: v for k, v in u.items() if _tag(k) and _wann(v)} if isinstance(u, dict) else {}


def _wann(v):
    try:
        t = _dt.datetime.fromisoformat(v)
        return t if t.tzinfo else None
    except (TypeError, ValueError):
        return None


def _seit(alt):
    v = alt.get('fehlt_seit') if isinstance(alt, dict) and alt.get('fassung') == FASSUNG else None
    return v if _wann(v) else None


def _ganz(L):
    """deckt der Tag seine Sonnenstunden? Fehlen darf nur, was am Rand liegt und bei Nacht waere: Luecken innen oder ein Abbruch bei Sonne nicht"""
    L = [0.0 if x is None and 0 < i <= 4 and L[i - 1] == 0 and L[i + 1] == 0 else x for i, x in enumerate(L)]   # UMSTELLTAG_V1: die Stunde, die es im Maerz nicht gibt
    w = [i for i, x in enumerate(L) if x is not None]
    if not w or w[-1] - w[0] + 1 != len(w):
        return False
    sp = max(x for x in L if x is not None)
    return (w[0] == 0 or L[w[0]] <= RAND * sp and w[0] <= 10) and (w[-1] == 23 or L[w[-1]] <= RAND * sp and w[-1] >= 14)


def merken(alt, wh, jetzt, zeichen=None):
    """alt = voriger Stand oder None, wh = {Stunde (Ortszeit, aware): Wh} der Quelle, die gerade gilt -> neuer Stand. Beginnt sie heute erst ab jetzt (evcc),
    bleiben die Stunden davor vom vorigen Stand. zeichen = das Zeichen aus ersetzen() (haelt fest, seit wann etwas fehlt). wh leer: der Stand bleibt."""
    T = _stand(alt)
    N = {}
    for t, x in wh.items():
        if _zahl(x) is not None and t.date() >= jetzt.date():
            N.setdefault(t.date(), [None] * 24)[t.hour] = round(N.get(t.date(), [None] * 24)[t.hour] or 0.0, 1) + round(float(x), 1)   # die doppelte Stunde der Zeitumstellung zaehlt zusammen
    for d, L in N.items():
        a = T.get(d)   # nennt die Quelle eine Stunde nicht mehr (beginnt erst jetzt, bricht ab), bleibt der vorige Wert
        T[d] = [a[h] if L[h] is None and a else L[h] for h in range(24)]
    ab = jetzt.date() - _dt.timedelta(days=BEHALTEN_TAGE)
    um = {**_um(alt), **{d.isoformat(): jetzt.isoformat(timespec='seconds') for d in N}}
    aus = {'fassung': FASSUNG, 'um': {k: v for k, v in sorted(um.items()) if k >= ab.isoformat()}}
    if zeichen and zeichen.get('art') in ('ausfall', 'keine'):
        aus['fehlt_seit'] = _seit(alt) or jetzt.isoformat(timespec='seconds')
    return {**aus, 'tage': {d.isoformat(): [None if x is None else round(x, 1) for x in T[d]] for d in sorted(T) if d >= ab}}


def _mittel(T, tag):
    """-> [24 x Wh] aus den hoechstens MITTEL_TAGE naechsten ganzen Tagen oder None"""
    G = sorted((abs((d - tag).days), d) for d, L in T.items() if abs((d - tag).days) <= NAHE_TAGE and _ganz(L))[:MITTEL_TAGE]
    return [sum(T[d][h] or 0.0 for _n, d in G) / len(G) for h in range(24)] if G else None


def _luecke(L, stunden, M):
    """fehlt L in stunden ein merklicher Teil des Tages (gemessen am Mittel M)?"""
    return bool(M) and sum(M[h] for h in stunden if L[h] is None) > LUECKE * sum(M)


def ersetzen(alt, wh, stunden, jetzt, fehlt_tage=(), still=()):
    """wh = {Stunde: Wh}, was die Quellen liefern; stunden = die Stunden des Plans (Ortszeit); fehlt_tage: Tage, deren Wert in wh keine Prognose ist (Sensor tot, keine
    Rolle); still: davon die, zu denen dieser Standort nie eine hat (kein Ausfall). -> (wh, Zeichen oder None). Was die Quelle nennt, bleibt; ein ersetzter Tag ist ganz da."""
    plan, Q = {}, {}
    for t in stunden:
        plan.setdefault(t.date(), []).append(t)
    for t, x in wh.items():
        if t.date() not in fehlt_tage:
            L = Q.setdefault(t.date(), [None] * 24); L[t.hour] = (L[t.hour] or 0.0) + x
    T = _stand(alt)
    neu, art_je = None, {}
    for d in sorted(plan):
        std = {t.hour for t in plan[d]}
        if d in Q and all(Q[d][h] is not None for h in std):
            continue
        M = _mittel({k: v for k, v in {**T, **Q}.items() if k != d}, d)
        S = T.get(d)
        R = S or M
        if d == jetzt.date() and d not in Q and d not in fehlt_tage and R and sum(R[h] or 0.0 for h in std) <= LUECKE * sum(x or 0.0 for x in R):
            continue   # nach Sonnenuntergang nennt eine Quelle, die nur kommende Tagesstunden kennt, heute gar nicht mehr: nichts fehlt
        if d in Q and not _luecke(Q[d], std, M):
            continue
        if S is not None and (d in Q or not _luecke(S, std, M)):
            L, art_je[d] = [x if x is not None else M[h] if M and _luecke(S, std, M) else 0.0 for h, x in enumerate(S)], 'stand'
        else:
            L, art_je[d] = M or [0.0] * 24, 'mittel' if M else 'nichts'
        if neu is None:
            neu = {t: x for t, x in wh.items() if t.date() not in fehlt_tage}
        a = _dt.datetime.combine(d, _dt.time(0), tzinfo=plan[d][0].tzinfo)
        for t in [a + _dt.timedelta(hours=h) for h in range(24)] + plan[d]:
            if t.date() == d and not (d in Q and Q[d][t.hour] is not None):
                neu[t] = L[t.hour]
    if neu is None:
        return wh, None
    nah = [d for d in sorted(art_je) if (d - jetzt.date()).days <= 1 and d not in still]
    art = 'kurz' if not nah else 'keine' if all(art_je[d] == 'nichts' for d in nah) else 'ausfall'
    um = _um(alt)
    von = min((_wann(um[d.isoformat()]) for d in nah if art_je[d] == 'stand' and d.isoformat() in um), default=None)   # der aelteste Stand, mit dem heute oder morgen rechnet
    return neu, {'art': art, 'seit': (_seit(alt) or jetzt.isoformat(timespec='seconds')) if art == 'ausfall' else None, 'tage': [d.isoformat() for d in sorted(art_je)],
                 'text': _text(art, von, art_je, nah, jetzt)}


def _text(art, von, art_je, nah, jetzt):
    if art == 'kurz' and jetzt.date() in art_je:
        return 'F\u00fcr heute nennt die Quelle keine Solarprognose, der Plan rechnet ' + ({'nichts': 'ohne Sonne', 'stand': 'mit der von gestern'}.get(art_je[jetzt.date()], 'mit dem Mittel der bekannten Tage'))
    if art == 'kurz':
        return 'Die Solarprognose reicht nicht bis zum Ende des Plans, danach rechnet er mit dem Mittel der bekannten Tage' if 'nichts' not in art_je.values() else \
            'Die Solarprognose reicht nicht bis zum Ende des Plans, danach rechnet er ohne Sonne'
    if art == 'keine':
        return 'Keine Solarprognose: Der Plan rechnet ohne Sonne'
    wo = {0: 'heute', 1: 'morgen'}
    w = ' und '.join(wo[(d - jetzt.date()).days] for d in nah)
    v = von.astimezone(jetzt.tzinfo) if von else None
    s = 'von vorher' if v is None else 'von %s Uhr' % v.strftime('%H:%M') if v.date() == jetzt.date() else 'vom %s Uhr' % v.strftime('%d.%m., %H:%M')
    arten = {art_je[d] for d in nah}
    womit = 'der letzten Prognose ' + s if arten == {'stand'} else 'dem Mittel der letzten Tage' if arten == {'mittel'} else 'der letzten Prognose %s und dem Mittel der letzten Tage' % s if 'nichts' not in arten else 'einem alten Stand, zum Teil ohne Sonne'
    return 'Die Solarprognose f\u00fcr %s fehlt, der Plan rechnet mit %s' % (w, womit)


def selbsttest():
    import zoneinfo
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)
    tz = zoneinfo.ZoneInfo('Europe/Berlin')

    def std(ab, anz):
        a = ab.replace(minute=0, second=0, microsecond=0).timestamp()
        return [_dt.datetime.fromtimestamp(a + 3600 * i, tz) for i in range(anz)]
    J = _dt.datetime(2026, 12, 22, 9, 0, tzinfo=tz)
    H = [0] * 8 + [100, 300, 600, 900, 900, 600, 300, 100] + [0] * 8

    def quelle(j, tage, f=lambda d: 1.0):
        return {t: H[t.hour] * f(t.date()) for t in std(j.replace(hour=0), 24 * tage)}
    kwh = lambda w, d: round(sum(x for t, x in w.items() if t.date() == d) / 1000.0, 3)   # noqa: E731
    d0, d1, d2 = (J.date() + _dt.timedelta(days=i) for i in range(3))
    Q = quelle(J, 8, lambda d: 1.0 + 0.1 * (d - d0).days)
    P = std(J, 48)
    w, z = ersetzen(None, Q, P, J)
    ck(w is Q and z is None, 'alles da: unveraendert, kein Zeichen')
    S = merken(None, Q, J)
    ck(len(S['tage']) == 8 and merken(S, Q, J) == S, 'gemerkt, 8 Tage')
    j2 = J + _dt.timedelta(hours=2); j9_ = J + _dt.timedelta(hours=9)
    w, z = ersetzen(S, {}, std(j2, 48), j2)
    ck(z['art'] == 'ausfall' and z['seit'] == j2.isoformat() and kwh(w, d1) == kwh(Q, d1) and kwh(w, d2) == kwh(Q, d2) and len(z['tage']) == 3 and '09:00' in z['text'] and 'heute und morgen' in z['text'], 'Ausfall: der letzte Stand (%s)' % z)
    w, z = ersetzen(S, {t: 5.0 for t in std(J, 15)} | {t: 0.0 for t in P if t.date() == d1}, P, J, fehlt_tage=[d1])
    ck(kwh(w, d1) == kwh(Q, d1) and w[P[0]] == 5.0 and z['tage'][0] == d1.isoformat() and 'morgen' in z['text'] and 'heute' not in z['text'], 'nur morgen tot: heute bleibt (%s)' % z)
    w, z = ersetzen(S, {t: 7.0 for t in std(J.replace(hour=0) + _dt.timedelta(days=1), 24)}, P, J, fehlt_tage=[d0])
    ck(d0.isoformat() in z['tage'] and d1.isoformat() not in z['tage'] and w[P[1]] == Q[P[1]], 'nur heute tot')
    X, seit = S, set()   # heute lebt, morgen bleibt sechs Stunden tot: seit und der genannte Stand duerfen nicht mitwandern
    for i in range(1, 25):
        jj = J + _dt.timedelta(minutes=15 * i)
        heute_ = {t: x for t, x in Q.items() if t.date() == d0}
        w, z = ersetzen(X, heute_, std(jj, 48), jj)
        X = merken(X, heute_, jj, z); seit.add(z['seit'])
    ck(seit == {(J + _dt.timedelta(minutes=15)).isoformat()} and '09:00' in z['text'] and kwh(w, d1) == kwh(Q, d1), 'langer Teilausfall: %s, %s' % (seit, z['text']))
    X = merken(X, Q, jj, ersetzen(X, Q, std(jj, 48), jj)[1])
    ck('fehlt_seit' not in X and ersetzen(X, {}, std(jj, 48), jj)[1]['seit'] == jj.isoformat(), 'wieder da: der naechste Ausfall zaehlt neu')
    Y = merken(S, {}, j2, {'art': 'ausfall'})
    ck(Y['tage'] == S['tage'] and Y['um'] == S['um'] and merken(Y, {}, j9_, {'art': 'ausfall'})['fehlt_seit'] == j2.isoformat(), 'ganz tot: der Stand bleibt, nur seit wann kommt dazu')
    w, z = ersetzen(None, {}, P, J)
    ck(z['art'] == 'keine' and z['seit'] is None and sum(w.values()) == 0 and set(P) <= set(w) and 'ohne Sonne' in z['text'], 'nie eine Prognose: 0, aber gesagt')
    w, z = ersetzen(None, quelle(J, 2), P, J)
    ck(z['art'] == 'kurz' and z['tage'] == [d2.isoformat()] and w[P[-1].replace(hour=8)] == 100 and kwh(w, d2) == 3.8, 'Quelle nur zwei Tage: uebermorgen Mittel, kein Ausfall (%s)' % z)
    j9 = J + _dt.timedelta(days=9)
    w, z = ersetzen(S, {}, std(j9, 48), j9)
    ck(z['art'] == 'ausfall' and kwh(w, j9.date() + _dt.timedelta(days=1)) > 3.8 and 'Mittel' in z['text'] and '22.12.' not in z['text'], 'neun Tage tot: Mittel (%s)' % z)
    j30 = J + _dt.timedelta(days=30)
    ck(ersetzen(S, {}, std(j30, 48), j30)[1]['art'] == 'keine', 'nach einem Monat gilt kein alter Stand mehr')
    E = {t: x for t, x in Q.items() if t >= J + _dt.timedelta(hours=3) and t.date() <= d1}   # evcc: erst ab jetzt
    S2 = merken(S, E, J + _dt.timedelta(hours=3))
    ck(S2['tage'][d0.isoformat()] == S['tage'][d0.isoformat()] and d2.isoformat() in S2['tage'], 'Quelle ab jetzt: der Vormittag bleibt')
    S3 = merken(None, E, J + _dt.timedelta(hours=3))
    ck(ersetzen(S3, {}, std(j2 + _dt.timedelta(days=1), 48), j2 + _dt.timedelta(days=1))[1]['art'] == 'ausfall', 'halber Tag allein: morgen zaehlt trotzdem')
    ck(not _ganz(S3['tage'][d0.isoformat()]) and _ganz(S['tage'][d0.isoformat()]) and not _ganz(H[:12] + [None] * 12), 'ein halber Tag ist kein ganzer')
    halb = {t: x for t, x in Q.items() if t.date() == d0 or t.date() == d1 and t.hour < 12}   # die Quelle bricht morgen um 12 ab
    w, z = ersetzen(S, halb, P, J)
    ck(z['art'] == 'ausfall' and z['tage'][0] == d1.isoformat() and kwh(w, d1) == kwh(Q, d1), 'Abbruch mitten am Tag: der Rest vom letzten Stand (%s, %s)' % (kwh(w, d1), z))
    ck(merken(S, halb, j2)['tage'][d1.isoformat()] == S['tage'][d1.isoformat()], 'Abbruch: der gemerkte ganze Tag bleibt')
    w, z = ersetzen(None, halb, P, J)
    ck(z['art'] == 'ausfall' and kwh(w, d1) > 3.7 and 'Mittel' in z['text'], 'Abbruch ohne Stand: der Rest aus dem Mittel (%s)' % z)
    hell = lambda j, n_: {t: x for t, x in quelle(j, n_).items() if 8 <= t.hour <= 15}   # noqa: E731   nur Tagesstunden, Rand 11 % der Spitze
    ck(ersetzen(None, hell(J, 8), P, J) == (hell(J, 8), None), 'nur Tagesstunden: vollstaendig, nichts zu ersetzen')
    w, z = ersetzen(merken(None, hell(J, 8), J), {}, std(j2, 48), j2)
    ck(z['art'] == 'ausfall' and kwh(w, d1) == 3.8, 'nur Tagesstunden gemerkt: gilt bei Ausfall (%s)' % z)
    ja = J.replace(hour=17); abend = {t: x for t, x in hell(J, 8).items() if t > ja}
    w, z = ersetzen(S, abend, std(ja, 48), ja)
    ck(w is abend and z is None, 'abends nennt die Quelle heute nicht mehr: kein Ausfall (%s)' % z)
    ck(ersetzen(S, abend, P, J)[1]['art'] == 'ausfall', 'am Morgen ist dasselbe einer')
    X = None
    for i in range(5):   # nur die Rolle morgen, heute nie: gestern sagte morgen
        jj = J + _dt.timedelta(days=i); m_ = {t: x for t, x in quelle(jj, 2).items() if t.date() != jj.date()}
        w, z = ersetzen(X, m_, std(jj, 48), jj, [jj.date()], [jj.date()]); X = merken(X, m_, jj, z)
        ck(z['art'] == 'kurz' and z['seit'] is None and 'fehlt_seit' not in X and sum(x for t, x in w.items() if t.date() == jj.date()) > 0 and ('gestern' in z['text']) == (i > 0), 'keine Rolle fuer heute ist kein Ausfall (%d, %s)' % (i, z))
    for a in (7, [], {'fassung': FASSUNG, 'tage': [1]}, {'fassung': FASSUNG, 'tage': {'x': 1, d1.isoformat(): ['a'] * 24}}, {'tage': S['tage']}, dict(S, tage=3, um=[1], fehlt_seit=5)):
        ck(ersetzen(a, {}, P, J)[1]['art'] == 'keine' and len(merken(a, Q, J)['tage']) >= 8, 'kaputter Stand %s' % str(a)[:30])
    X = S
    for i in range(60):
        X = merken(X, quelle(J + _dt.timedelta(days=i), 8), J + _dt.timedelta(days=i))
    ck(len(X['tage']) == BEHALTEN_TAGE + 8, 'waechst nicht ohne Ende (%d)' % len(X['tage']))
    for tag in (_dt.date(2027, 3, 27), _dt.date(2027, 10, 30)):   # der Tag danach ist der Umstelltag
        j = _dt.datetime.combine(tag, _dt.time(9), tzinfo=tz)
        Sx = merken(None, quelle(j, 8), j)
        w, z = ersetzen(Sx, {}, std(j, 48), j)
        ck(kwh(w, tag + _dt.timedelta(days=1)) == 3.8 and z['art'] == 'ausfall' and len(w) >= 47, 'Umstelltag %s (%s)' % (tag, kwh(w, tag + _dt.timedelta(days=1))))
    j = _dt.datetime(2027, 3, 27, 18, tzinfo=tz)
    w, z = ersetzen(None, {t: x for t, x in quelle(j, 8).items() if j <= t and t.date() <= _dt.date(2027, 3, 28)}, std(j, 48), j)   # frisch eingerichtet, die Quelle reicht bis morgen
    ck(kwh(w, _dt.date(2027, 3, 29)) == 3.8 and z['art'] == 'kurz' and 'Mittel' in z['text'], 'UMSTELLTAG_V1 im Maerz ist ein ganzer Tag (%s)' % z)
    ck(not _ganz([0.0] * 3 + [None] + [50.0] * 20) and not _ganz([0.0, None, None] + H[3:]) and not _ganz(H[:10] + [None] + H[11:]), 'UMSTELLTAG_V1 jede andere Luecke bleibt eine')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
