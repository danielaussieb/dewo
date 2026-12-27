#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.ladeziel -- LADEZIEL_KOSTEN_V1 (24.12.2026, RECHERCHE_2026-12-77): was ein taegliches Ladeziel in evcc gekostet hat. Nur Anzeige: stellt nichts, der Plan liest es nicht.

Gerechnet wird im Nachhinein, mit gemessener Sonne, gemessenem Verbrauch, echten Preisen und den Fahrten, die es wirklich gab, zweimal mit dem gemeinsamen Rechenkern: das Auto
haelt sein taegliches Ziel, und es haelt nur die Reserve (sein Mindeststand in evcc, wenigstens RESERVE_PCT). Der Unterschied ist, was das Ziel kostet. Beide Male laedt das Auto so
guenstig wie moeglich; wer sein Auto anders laedt, zahlt in beiden Faellen mehr. Ein einmaliges Ziel in evcc (eine weite Fahrt) gilt in beiden Rechnungen, und eine Fahrt, fuer die
es ohne das taegliche Ziel nicht gereicht haette, laedt auch die zweite vorher.

  modell.py                    ruft nachts rechnen() und schreibt ~/modell/ladeziel.json
  vt_15_gemeinsam_auto.py      merkt sich dafuer je Auto die Ziele aus evcc (fahrten.json: ziele, evcc)
  basis/nutzen.py, motor.py    geben anzeige() an die Seite weiter (GET /api/v1/kosten, Schluessel ladeziel)

Die Datei nennt keine Abfahrt und keine Ankunft, nur Betraege. Geprueft am Modellhaus ueber ein Jahr gegen zwei wirklich gefahrene Jahre: RECHERCHE_2026-12-77."""
import datetime as dt
import hashlib
import json
import math
import os
import sys
import time

FASSUNG = 'LADEZIEL_V1'
REL = os.path.join('modell', 'ladeziel.json')
RESERVE_PCT = 30.0         # weniger Reserve nehmen wir ohne das Ziel nie an, auch wenn in evcc kein Mindeststand steht
VERGLEICH_PCT = 50.0       # dazu die Frage: und mit diesem Ziel?
TAGE = 30                  # so viele Tage zeigt die Seite
AB_TAGE = 14               # so viele davon muessen gemessen sein und in der Fahrtenliste stehen
LUECKE = 0.1               # so viel Anteil der Stunden darf ohne Messung sein
ETA, ETA_AKKU, VERSCHLEISS_CT = 0.9, 0.93, 3.0   # Laden des Autos; Hausakku je Richtung, wenn sein Wirkungsgrad nicht angegeben ist; Abnutzung je kWh (E125)
FEHLT_CT = 60.0            # je kWh, die einem Auto fehlt: teurer als jeder Strom
ZEIT_S = 6.0               # je Rechnung


def _u(s):
    return dt.datetime.fromisoformat(s).timestamp()


def stunden(T, K, tage):
    """T aus zeugnis.ordnen, K aus nutzen.ordnen -> [{u (Beginn, s seit 1970), sonne, last (kWh, ohne Autos und ohne Hausakku), ct, verg}] fuer diese Tage (JJJJ-MM-TT) oder None, wenn
    zu viel fehlt. sonne und last sind schon gegeneinander verrechnet: was die Zaehler am Netz, am Akku und am Auto sagen, ist genau das."""
    out, loch = [], 0
    for d in tage:
        P = {}
        for z in K.get(d) or []:
            if z['preis_ct'] is not None: P.setdefault(int(_u(z['viertel']) // 3600), []).append((z['preis_ct'], z['verg_ct'] or 0.0))
        for z in T.get(d) or []:
            u = _u(z['stunde']); p = P.get(int(u // 3600)); W = [z[k] for k in ('bezug_ist', 'einsp_ist', 'laden_ist', 'entladen_ist', 'auto_ist')]
            if not p or None in W: loch += 1; continue
            n = W[1] - W[0] + W[2] - W[3] + W[4]   # was ohne Autos und Hausakku uebrig bliebe (+) oder fehlte (-)
            out.append({'u': u, 'sonne': max(0.0, n), 'last': max(0.0, -n), 'ct': sum(x[0] for x in p) / len(p), 'verg': sum(x[1] for x in p) / len(p)})
        loch += max(0, 23 - len(T.get(d) or []))
    out.sort(key=lambda z: z['u'])
    return out if out and loch <= LUECKE * 24.0 * len(tage) else None


def auto(v, S, ziel=None):
    """ein Auto aus fahrten.json -> Baustein fuer basis/gemeinsam.py ueber die Stunden S. ziel: None = seine taeglichen Ziele, sonst hoechstens so viel Prozent (0: keins). None: nicht zu rechnen."""
    e = v.get('evcc') or {}; kap = e.get('kap')
    if not kap or not e.get('kw'): return None
    n = len(S); U = [z['u'] for z in S]; voll = min(100.0, e.get('grenze') or 100.0); res = min(voll, max(RESERVE_PCT, e.get('min') or 0.0)) / 100.0 * kap; hoch = voll / 100.0 * kap
    da, weg, lo = [1.0] * n, [0.0] * n, [0.0] * n; seit = _u(v['seit'])
    i_ = lambda u: next((i for i in range(n) if U[i] + 3600.0 > u), n)
    for f in v.get('fahrten') or []:
        a, b = _u(f['ab']), _u(f['an'])
        if b <= U[0] or a >= U[-1] + 3600.0: continue
        for i in range(n): da[i] -= max(0.0, min(b, U[i] + 3600.0) - max(a, U[i])) / 3600.0
        i = i_(a)
        if a >= U[0] and i < n: weg[i] += f['kwh']; lo[max(0, i - 1)] = max(lo[max(0, i - 1)], min(hoch, res + f['kwh']))   # mit der Reserve kommt es zurueck
    da = [max(0.0, x) for x in da]
    for t, (pct, taeglich) in (v.get('ziele') or {}).items():
        i = i_(_u(t)) - (0 if _u(t) % 3600.0 else 1); p = pct if not taeglich or ziel is None else min(pct, ziel)   # am Ende der Stunde davor
        if 0 <= i < n and da[i] >= 0.5 and _u(t) >= max(U[0], seit): lo[i] = max(lo[i], min(p, 100.0) / 100.0 * kap); hoch = max(hoch, lo[i])
    return dict(name='', stand_kwh=res, min_kwh=lo, max_kwh=hoch, fahrt_kwh=weg, erlaubt=da, eta=ETA, max_kw=e['kw'], fehlt_ct=FEHLT_CT / ETA, ohne_akku=not e.get('akku'))


def hausakku(a):
    """nutzen.angaben() -> {kap_kwh, kw, eta je Richtung} oder None"""
    k = a.get('kap_kwh')
    if not k: return None
    W = [x for x in (a.get('lade_kw'), a.get('entlade_kw')) if x]
    return {'kap_kwh': float(k), 'kw': float(min(W) if W else min(5.0, 0.5 * k)), 'eta': math.sqrt(a['eta']) if a.get('eta') and 0.5 < a['eta'] <= 1.0 else ETA_AKKU}


def _kosten(S, A, akku, loese, start=None):
    """-> (ct, {Auto: Stand am Ende}, Stand des Hausakkus am Ende). Was am Ende mehr oder weniger im Speicher ist, zaehlt zum Preis der guenstigsten Stunden davor."""
    ct = [z['ct'] for z in S]; ende = sum(sorted(ct[-72:])[:9]) / 9.0; start = start or {}; haus = dict(dt_h=[1.0] * len(S), stromspeicher=[], autos=[])
    haus['strom'] = dict(preis_ct=ct, einspeisung_ct=[min(z['verg'], z['ct'] - 0.05) for z in S], pv_kwh=[z['sonne'] for z in S], last_kwh=[z['last'] for z in S])   # nie kaufen, um zu verkaufen
    if akku:
        kap, kw = akku['kap_kwh'], akku['kw']; lo = 0.1 * kap
        haus['stromspeicher'] = [dict(name='akku', jetzt_kwh=start.get('', 0.4 * kap), min_kwh=lo, max_kwh=kap, laden_kw=kw, entladen_kw=kw, eta_laden=akku['eta'], eta_entladen=akku['eta'], verschleiss_ct=VERSCHLEISS_CT, netzladen=False, ende_ct=ende * akku['eta'])]
    for k, a in A.items():
        x = dict(a, name=k, stand_kwh=min(a['max_kwh'], start.get(k, a['stand_kwh'])), ende_ct=ende / ETA)
        if akku and not a['ohne_akku']:   # evcc laedt voll oder nur mit der Sonne: neben dem Hausakku zieht das Auto immer auch aus dem Netz (wie vt_15)
            x['akku_anteil'] = [min(1.0, max(0.0, akku['kw'] - z['last']) / max(1e-6, a['max_kw'] - z['sonne'])) if a['max_kw'] > z['sonne'] else 1.0 for z in S]
        haus['autos'].append(x)
    r = loese(haus, zeit_s=ZEIT_S, luecke=1e-4)
    if r.get('status') != 'OK': raise RuntimeError(r.get('status'))
    E = {k: r['autos'][k]['stand'][-1] for k in A}
    if akku: E[''] = r['stromspeicher']['akku']['stand'][-1]
    g = sum((E[k] - start.get(k, A[k]['stand_kwh'])) * ende / ETA for k in A) + ((E[''] - start.get('', 0.4 * akku['kap_kwh'])) * ende * akku['eta'] if akku else 0.0)
    V = haus['strom']; return sum(p * n - q * e for p, q, n, e in zip(V['preis_ct'], V['einspeisung_ct'], r['netz'], r['export'])) - g + sum(VERSCHLEISS_CT * x for x in (r['stromspeicher']['akku']['entladen'] if akku else [])), E


def kosten(S, A, akku, loese):
    """zweimal: der zweite Lauf beginnt mit dem, was der erste am Ende uebrig hatte. Sonst schenkte ein volles Auto am Anfang der Rechnung ohne Ziel eine Ladung."""
    _c, E = _kosten(S, A, akku, loese); return _kosten(S, A, akku, loese, E)[0]


def taeglich(v, ab, bis):
    """-> das haeufigste taegliche Ziel (Prozent) zwischen ab und bis (s seit 1970) oder None"""
    Z = [z[0] for t, z in (v.get('ziele') or {}).items() if z[1] and ab <= _u(t) < bis]
    return max(set(Z), key=lambda p: (Z.count(p), p)) if Z else None


def rechnen(T, K, autos, akku, tage, loese):
    """was die taeglichen Ziele an diesen Tagen gekostet haben -> {Auto: {ziel, eur, eur50 oder None, tage}}; leer ohne taegliches Ziel oder ohne genug Messung. Wirft, wenn der Loeser fehlt."""
    S = stunden(T, K, tage); out = {}
    if not S: return out
    ab, bis = S[0]['u'], S[-1]['u'] + 3600.0; A = {k: a for k, a in ((k, auto(v, S)) for k, v in sorted(autos.items())) if a}
    mit = None
    for k in A:
        v = autos[k]; z = taeglich(v, ab, bis)
        if z is None or _u(v['seit']) > ab + 86400.0: continue
        mit = kosten(S, A, akku, loese) if mit is None else mit
        ohne = lambda p: (mit - kosten(S, dict(A, **{k: auto(v, S, p)}), akku, loese)) / 100.0
        e0 = ohne(0.0); out[k] = {'ziel': z, 'eur': round(max(0.0, e0), 2), 'eur50': round(max(0.0, e0 - ohne(VERGLEICH_PCT)), 2) if z >= VERGLEICH_PCT + 10.0 else None, 'tage': len(tage)}
    return out


def lesen(pf):
    """ladeziel.json -> {stand, status, letzte: {Auto: ...}, monate: {JJJJ-MM: {Auto: ...}}}; fehlt sie oder ist sie kaputt: leer. Wirft nie."""
    try:
        with open(pf, encoding='utf-8') as f: d = json.load(f)
        return d if d.get('fassung') == FASSUNG and isinstance(d.get('letzte'), dict) and isinstance(d.get('monate'), dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def nacht(alt, T, K, autos, akku, heute, loese, frist=math.inf):
    """der naechtliche Lauf: die letzten TAGE und, solange die Fahrten noch reichen, der volle Monat davor -> neuer Inhalt der Datei. alt aus lesen(). Ein Monat wird einmal
    gerechnet und bleibt. frist (time.monotonic): danach wartet der Monat auf die naechste Nacht."""
    neu = {'fassung': FASSUNG, 'stand': heute.isoformat(), 'status': 'OK', 'letzte': {}, 'monate': dict(alt.get('monate') or {}), 'noch': None}
    autos = {kuerzel(k): v for k, v in autos.items()}
    if not any(z[1] for v in autos.values() for z in (v.get('ziele') or {}).values()): return dict(neu, status='AUS: kein taegliches Ladeziel in evcc')   # LADEZIEL_AUS_V1: ohne Vorsatz galt es als gescheitert (motor.py lernen_lesen)
    reihe = lambda a, n: [(a + dt.timedelta(days=i)).isoformat() for i in range(n)]
    kennt = min((dt.datetime.fromisoformat(v['seit']).date() for v in autos.values()), default=heute) + dt.timedelta(days=1)   # der erste volle Tag
    ziele = min((dt.datetime.fromisoformat(t).date() for v in autos.values() for t, z in (v.get('ziele') or {}).items() if z[1]), default=heute)   # vorher wusste niemand, ob es ein Ziel gab
    ab = max(kennt, ziele, heute - dt.timedelta(days=TAGE)); n = (heute - ab).days
    if n < AB_TAGE: neu.update(status='ZU WENIG: %d Tage (mindestens %d)' % (max(0, n), AB_TAGE), noch=AB_TAGE - n)
    else: neu['letzte'] = rechnen(T, K, autos, akku, reihe(ab, n), loese)
    m1 = heute.replace(day=1); m0 = (m1 - dt.timedelta(days=1)).replace(day=1); k = m0.strftime('%Y-%m')
    if k not in neu['monate'] and max(kennt, ziele) <= m0 and (heute - m0).days <= 41 and time.monotonic() < frist:
        x = rechnen(T, K, autos, akku, reihe(m0, (m1 - m0).days), loese)
        if x: neu['monate'][k] = x
    return neu


def kuerzel(k):
    """das Auto in ladeziel.json: evcc nennt manche nach ihrem Fahrer, und die Datei darf weitergegeben werden"""
    return hashlib.sha256(str(k).encode('utf-8')).hexdigest()[:8]


def titel(pf):
    """fahrten.json -> {Auto: sein Name in evcc}. Der Name bleibt aus ladeziel.json heraus. Wirft nie."""
    try:
        with open(pf, encoding='utf-8') as f: return {kuerzel(k): str((v.get('evcc') or {}).get('titel') or '') for k, v in json.load(f)['autos'].items()}
    except Exception:   # noqa: BLE001
        return {}


def anzeige(pf, heute, namen=None):
    """-> [{auto, ziel, eur, eur50, tage, summe: {eur, monate, ab} oder None}] fuer die Seite; [] ohne Ziel, ohne Rechnung oder wenn sie aelter als drei Tage ist. Wirft nie."""
    try:
        d = lesen(pf)
        if not d or (heute - dt.date.fromisoformat(d['stand'])).days > 3: return []
        out = []
        for k, x in sorted(d['letzte'].items()):
            M = [(m, y[k]['eur']) for m, y in sorted(d['monate'].items()) if k in y][-12:]
            out.append(dict({f: x[f] for f in ('ziel', 'eur', 'eur50', 'tage')}, auto=(namen or {}).get(k) or 'Auto', summe={'eur': round(sum(e for _m, e in M), 2), 'monate': len(M), 'ab': M[0][0]} if len(M) > 1 else None))
        return out
    except Exception:   # noqa: BLE001 -- eine Anzeige kostet hoechstens sich selbst
        return []


def selbsttest():
    n = [0, 0]; z1 = dt.timezone(dt.timedelta(hours=1)); t0 = dt.datetime(2026, 10, 1, tzinfo=z1); iso = lambda t: t.isoformat(timespec='minutes')

    def ck(ok, was, x=''):
        n[0 if ok else 1] += 1; print('  %s %s%s' % ('ok  ' if ok else 'FEHL', was, '' if ok else ' -- %s' % (x,)))

    def welt(tage, preis=lambda h: 20.0 if h < 5 else 30.0, sonne=lambda h: 3.0 if 10 <= h < 15 else 0.0, auto_=lambda d, h: 0.0):   # Haus ohne Akku: 0,4 kWh je Stunde
        T, K = {}, {}
        for i in range(tage):
            for h in range(24):
                t = t0 + dt.timedelta(days=i, hours=h); d = iso(t)[:10]; a = auto_(i, h); g = 0.4 + a - sonne(h)
                T.setdefault(d, []).append({'stunde': iso(t), 'bezug_ist': max(0.0, g), 'einsp_ist': max(0.0, -g), 'laden_ist': 0.0, 'entladen_ist': 0.0, 'auto_ist': a})
                K.setdefault(d, []).extend({'viertel': iso(t + dt.timedelta(minutes=15 * q)), 'preis_ct': preis(h), 'verg_ct': 8.0} for q in range(4))
        return T, K

    def wagen(tage, pct=80.0, kwh=6.0, taeglich_=1, wo=lambda i: (t0 + dt.timedelta(days=i)).weekday() < 5, **e):   # werktags 7 bis 17 Uhr unterwegs
        W = [i for i in range(tage) if wo(i)]; b = lambda i, h: iso(t0 + dt.timedelta(days=i, hours=h))
        return {'seit': iso(t0 - dt.timedelta(days=3)), 'fahrten': [{'ab': b(i, 7), 'an': b(i, 17), 'kwh': kwh} for i in W], 'ziele': {b(i, 7): [pct, taeglich_] for i in range(tage)} if pct else {},
                'evcc': dict({'kap': 60.0, 'kw': 11.0, 'min': 0.0, 'grenze': 80.0, 'akku': True}, **e)}

    try:
        from basis.gemeinsam import loese
    except ImportError:
        from gemeinsam import loese
    T, K = welt(30); tage = sorted(T); S = stunden(T, K, tage)
    ck(len(S) == 720 and S[12] == {'u': S[12]['u'], 'sonne': 2.6, 'last': 0.0, 'ct': 30.0, 'verg': 8.0} and S[0]['last'] == 0.4, 'Stunden aus Zeugnis und Kosten', S and S[12])
    T2, _k = welt(30, auto_=lambda i, h: 5.0 if h == 2 else 0.0)
    ck(max(abs(a['last'] - b['last']) + abs(a['sonne'] - b['sonne']) for a, b in zip(S, stunden(T2, K, tage))) < 1e-9, 'was das Auto geladen hat, zaehlt nicht als Verbrauch des Hauses')
    T3 = json.loads(json.dumps(T)); T3[tage[3]] = [dict(z, bezug_ist=None) for z in T3[tage[3]]]; ck(len(stunden(T3, K, tage)) == 696, 'ein Tag ohne Messung faellt heraus')
    ck(stunden({d: Z[:15] for d, Z in T.items()}, K, tage) is None and stunden(T, {}, tage) is None, 'zu viel fehlt, oder kein Preis: keine Rechnung')
    A = auto(wagen(30), S); ck(A['erlaubt'][7:17] == [0.0] * 10 and A['erlaubt'][6] == A['erlaubt'][17] == 1.0 and A['fahrt_kwh'][7] == 6.0 and A['min_kwh'][6] == 48.0 and A['stand_kwh'] == 18.0, 'Auto: unterwegs von 7 bis 17 Uhr, um 7 Uhr 80 Prozent')
    A = auto(wagen(30), S, 0.0); ck(A['min_kwh'][6] == 24.0 and max(A['min_kwh']) == 24.0, 'ohne das Ziel: Reserve und Fahrt', max(A['min_kwh']))
    ck(auto(wagen(30, min=45.0), S, 0.0)['min_kwh'][6] == 33.0, 'der Mindeststand aus evcc gilt, wenn er hoeher ist')
    ck(auto(wagen(30, taeglich_=0), S, 0.0)['min_kwh'][6] == 48.0, 'ein einmaliges Ziel gilt in beiden Rechnungen')
    ck(auto(wagen(30, kwh=40.0), S, 0.0)['min_kwh'][6] == 48.0, 'eine weite Fahrt: voll bis zum Ladelimit')
    ck(auto(wagen(30, kap=None), S) is None, 'ohne Groesse kein Auto')
    r = rechnen(T, K, {'a': wagen(30)}, None, tage, loese)['a']; w = sum(1 for i in range(30) if (t0 + dt.timedelta(days=i)).weekday() < 5)
    # mit Ziel laedt es werktags 6 kWh nachts zu 20 ct, ohne wartet alles auf die Sonne am Wochenende zu 8 ct, soweit sie reicht (je Tag 5 mal 2,6 kWh mal 0,9)
    ck(r['ziel'] == 80.0 and 1.5 < r['eur'] <= w * 6 / ETA * 0.12 + 0.01 and r['eur50'] is not None and r['eur50'] < r['eur'], 'was das Ziel kostet: nicht mehr als der ganze Unterschied zwischen Nacht und Sonne (%s)' % r)
    ck(rechnen(T, K, {'a': wagen(30, 30.0)}, None, tage, loese)['a']['eur'] < 0.05, 'ein Ziel in Hoehe der Reserve kostet nichts')
    ck(rechnen(T, K, {'a': wagen(30, None)}, None, tage, loese) == {} and rechnen(T, K, {'a': wagen(30, taeglich_=0)}, None, tage, loese) == {}, 'ohne taegliches Ziel keine Zeile')
    T4, K4 = welt(30, preis=lambda h: 30.0, sonne=lambda h: 0.0); ck(rechnen(T4, K4, {'a': wagen(30)}, None, tage, loese)['a']['eur'] < 0.05, 'Festpreis ohne Sonne: es ist gleich, wann es laedt')
    e = rechnen(T, K, {'a': wagen(30), 'b': wagen(30, None, 0.5)}, hausakku({'kap_kwh': 10.0, 'eta': 0.865}), tage, loese); ck(list(e) == ['a'] and 0 < e['a']['eur'] < 10, 'zwei Autos und ein Hausakku: nur das mit Ziel', e)
    ck(rechnen(T, K, {'a': wagen(30), 'b': wagen(30, None)}, None, tage, loese)['a']['eur'] < r['eur'] / 5.0, 'braucht das andere Auto dieselbe Sonne, bringt das Warten fast nichts')
    X = auto(wagen(30), S, 0.0); Y = [kosten(S, {'a': dict(X, stand_kwh=s_)}, None, loese) for s_ in (12.0, 40.0)]; ck(abs(Y[0] - Y[1]) < 1.0, 'womit das Auto am Anfang losfaehrt, aendert den Betrag nicht', Y)
    X = _kosten(S[:24], {'a': dict(auto(wagen(30, None), S[:24]), fahrt_kwh=[0.0] * 24, min_kwh=[0.0] * 23 + [40.0])}, None, loese); ck(X[0] < 24 * 0.4 * 30.0, 'was am Ende mehr im Auto ist, ist nicht verloren', X)
    ck(hausakku({}) is None and hausakku({'kap_kwh': 10.0, 'lade_kw': 3.0, 'entlade_kw': 4.0})['kw'] == 3.0, 'Hausakku aus den Angaben')
    a_ = kuerzel('a'); heute = dt.date(2026, 10, 31); d = nacht({}, T, K, {'a': wagen(30)}, None, heute, loese); ck(d['status'] == 'OK' and d['letzte'][a_]['tage'] == 30 and d['monate'] == {}, 'nachts: die letzten 30 Tage', d)
    T5, K5 = welt(33); g = wagen(33); d = nacht(d, T5, K5, {'a': g}, None, dt.date(2026, 11, 3), loese); ck(list(d['monate']) == ['2026-10'] and d['monate']['2026-10'][a_]['tage'] == 31, 'nach dem Monatsende: der volle Monat', d['monate'])
    d2 = nacht(dict(d, monate={'2026-10': {a_: dict(d['monate']['2026-10'][a_], eur=7.0)}}), T5, K5, {'a': g}, None, dt.date(2026, 11, 3), loese); ck(d2['monate']['2026-10'][a_]['eur'] == 7.0, 'ein Monat wird einmal gerechnet und bleibt')
    ck(nacht({}, T5, K5, {'a': g}, None, dt.date(2026, 11, 3), loese, 0.0)['monate'] == {}, 'keine Zeit mehr: der Monat wartet')
    d3 = nacht({}, T, K, {'a': dict(wagen(30), seit=iso(t0 + dt.timedelta(days=20)))}, None, heute, loese); ck(d3['noch'] == 5 and d3['letzte'] == {} and d3['status'].startswith('ZU WENIG: '), 'erst nach genug Tagen', d3)
    d4 = nacht({}, T, K, {'a': wagen(30, taeglich_=0)}, None, heute, loese); d5 = nacht({}, T, K, {'a': wagen(30, pct=None)}, None, heute, loese); ck([x['status'] for x in (d4, d5)] == ['AUS: kein taegliches Ladeziel in evcc'] * 2 and not d4['letzte'], 'ohne taegliches Ziel ist es aus, nicht gescheitert', (d4, d5))
    h = wagen(30); h['ziele'] = {k: z for k, z in h['ziele'].items() if k >= iso(t0 + dt.timedelta(days=21))}; ck(nacht({}, T, K, {'a': h}, None, heute, loese)['letzte'] == {}, 'das Ziel ist erst seit neun Tagen bekannt: warten')
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 'x.json'); schreib = lambda x: open(p, 'w').write(json.dumps(x)) and None
        ck(anzeige(p, heute) == [], 'keine Datei: nichts'); schreib(dict(d, letzte={'a': {'ziel': 80.0, 'eur': 5.0, 'eur50': 1.0, 'tage': 30}}, monate={'2026-09': {'a': {'eur': 4.0}}, '2026-10': {'a': {'eur': 7.0}}}))
        ck(anzeige(p, dt.date(2026, 11, 4), {'a': 'Kombi'}) == [{'ziel': 80.0, 'eur': 5.0, 'eur50': 1.0, 'tage': 30, 'auto': 'Kombi', 'summe': {'eur': 11.0, 'monate': 2, 'ab': '2026-09'}}], 'fuer die Seite', anzeige(p, dt.date(2026, 11, 4)))
        ck(anzeige(p, dt.date(2026, 11, 9)) == [], 'eine alte Rechnung zeigt niemand'); open(p, 'w').write('{"fassung": 3'); ck(lesen(p) == {} and anzeige(p, heute) == [], 'kaputte Datei')
        ck('T' not in json.dumps(d).replace('"status"', ''), 'die Datei nennt keine Uhrzeit', d)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, n[0], n[1])); return 1 if n[1] else 0


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.exit(selbsttest())
