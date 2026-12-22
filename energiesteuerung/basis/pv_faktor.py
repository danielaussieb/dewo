#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.pv_faktor -- PV_FAKTOR_APP_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 5): liegt die PV-Prognose dauerhaft zu hoch, lernt die App das selbst --
auch wenn ein Haus nur eine Stundenkurve hat (eigene Prognose, evcc, Solcast) und die HA-Vorlage sensor.pv_faktor_7_tage fehlt.

Regel wie die Vorlage des Referenzstandorts (pv_faktor_7t.yaml): Summe gemessen / Summe vorhergesagt der letzten 7 vollen Tage, hoechstens 1,0 (eine Prognose
anheben ist die gefaehrliche Richtung). Vorhergesagt = der ganze Folgetag aus der rohen 48-h-Reihe (Attribut tage, vor dem Faktor), der letzte Stand vor
Mitternacht. Gemessen = die Rolle pv.heute_kwh. Erst ab MIN_TAGE vollen Tagen; vorher steht 1,0 mit 'lernt noch' im Status, der Plan rechnet wie bisher.
Ein Tag zaehlt nur mit Prognose vom Vortag und einer Messung nach der letzten Sonnenstunde der Prognose. Andere Quelle oder andere Module -> von vorn.
Grenze: regelt der Wechselrichter ab (Nulleinspeisung), misst er weniger, als die Sonne hergibt; der Faktor faellt dann zu niedrig aus.
Grenze: springt der Plan einen Tag auf eine andere Quelle, zaehlt dieser Tag mit (die 48-h-Reihe nennt ihre Quelle nicht).
Rein, ohne Netz und Dateien; start.py ruft an und legt ab. Kein Aufrufer am Referenzstandort (die Vorlage lebt dort)."""
import datetime as _dt
import hashlib
import json
import math
import sys

FASSUNG = 'PV_FAKTOR_APP_V1'
EID = 'sensor.pv_faktor_7_tage'
TAGE = 7            # wie die Vorlage
MIN_TAGE = 3        # ein einzelner trueber Tag ist kein Muster
ALT_TAGE = 14       # ein aelterer Tag sagt nichts mehr ueber die Prognose von heute
AB_STUNDE = 10      # davor kann ein Zaehler noch den Stand von gestern tragen (schlafender Wechselrichter, Neustart)
PROG_MIN_KWH = 0.1
IST_MAX_KWH = 300.0
SONNE_ANTEIL = 0.05
EINGEFROREN_H = 3    # so lange vor der letzten Sonnenstunde darf der Zaehler schon stehen
IN_KWH = {'kWh': 1.0, 'Wh': 0.001, 'MWh': 1000.0}


def _zahl(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def _zeit(x):
    try:
        t = _dt.datetime.fromisoformat(str(x).replace('Z', '+00:00'))
        return t if t.tzinfo else None
    except ValueError:
        return None


def schluessel(standort):
    """anlage.json (dict) -> Kennung der Prognose und der Messung: Rollen, Module und Normierung der PV. Aendert sie sich, passen alte Tage nicht mehr."""
    s = standort if isinstance(standort, dict) else {}
    pv = [{'rollen': {k: v for k, v in (d.get('rollen') or {}).items() if str(k).startswith('prognose') or k == 'heute_kwh'}, 'kennwerte': d.get('kennwerte') or {}}
          for d in (s.get('dinge') or []) if isinstance(d, dict) and d.get('platz') == 'pv']
    zu = {k: v for k, v in (s.get('zuordnung') or {}).items() if str(k).startswith('pv.prognose') or k == 'pv.heute_kwh'}
    nm = {k: v for k, v in (s.get('normierung') or {}).items() if str(k).startswith('pv.')}
    return hashlib.md5(json.dumps([pv, zu, nm], sort_keys=True).encode('utf-8')).hexdigest()[:12]


def nachziehen(alt, kennung, plan, ist, jetzt, tz):
    """alt = {'kennung', 'tage': {Datum: {'prog', 'bis_h', 'ist', 'ist_um'}}} oder None; plan = Zustand der 48-h-Reihe, ist = Zustand der Rolle pv.heute_kwh
    (je dict oder None) -> neuer Stand. Fehlt etwas, bleibt es weg. Wirft nie bei falschen Werten."""
    alt = alt if isinstance(alt, dict) else {}
    T = {d: dict(x) for d, x in alt['tage'].items() if isinstance(x, dict)} if alt.get('kennung') == kennung and isinstance(alt.get('tage'), dict) else {}
    lokal = jetzt.astimezone(tz)
    heute, morgen = lokal.date(), lokal.date() + _dt.timedelta(days=1)
    a = (plan or {}).get('attributes') or {}
    um = _zeit(a.get('publiziert_um'))
    R = (a.get('tage') or {}).get(morgen.isoformat()) if isinstance(a.get('tage'), dict) else None
    if str(a.get('tage_status')) == 'OK' and um is not None and abs((jetzt - um).total_seconds()) < 7200 and um.astimezone(tz).date() == heute and isinstance(R, list):
        w = [_zahl(x) for x in R]
        if 23 <= len(w) <= 25 and all(x is not None and x >= 0 for x in w) and sum(w) >= PROG_MIN_KWH:
            sp = max(w)
            T.setdefault(morgen.isoformat(), {}).update(prog=round(sum(w), 3), bis_h=max(i for i, x in enumerate(w) if x >= SONNE_ANTEIL * sp) + 1)
    v = _zahl((ist or {}).get('state'))
    je = IN_KWH.get(((ist or {}).get('attributes') or {}).get('unit_of_measurement'))
    seit = _zeit((ist or {}).get('last_changed') or (ist or {}).get('last_updated')) or jetzt
    seit = seit.astimezone(tz)
    # 0 gilt auch, wenn sie seit gestern steht (Schnee); jeder andere Stand von gestern nicht
    if v is not None and je and 0.0 <= v * je <= IST_MAX_KWH and lokal.hour >= AB_STUNDE and (v == 0 or seit.date() == heute):
        v *= je
        x = T.setdefault(heute.isoformat(), {})
        h = lokal.hour + round(lokal.minute / 60.0, 2)
        vor = _zahl(x.get('ist')) or 0.0
        if v >= vor or h < (_zahl(x.get('bis_h')) or 12):   # faellt der Zaehler, solange die Sonne scheint, war der alte Stand noch der von gestern; abends schlaeft er
            x['ist'] = round(v, 3)
            x['seit_h'] = h if v == 0 else seit.hour + round(seit.minute / 60.0, 2)
        x['ist_um'] = h
    ab = (heute - _dt.timedelta(days=ALT_TAGE)).isoformat()
    return {'kennung': kennung, 'tage': {d: x for d, x in sorted(T.items()) if d >= ab}}


def voll(stand, heute):
    """-> [(Datum, ist, prog)] der letzten TAGE vollen Tage vor heute"""
    L = []
    for d, x in sorted(((stand or {}).get('tage') or {}).items()):
        if (d < heute.isoformat() and all(_zahl(x.get(k)) is not None for k in ('prog', 'bis_h', 'ist', 'ist_um', 'seit_h'))
                and x['ist_um'] >= x['bis_h'] and x['seit_h'] >= x['bis_h'] - EINGEFROREN_H):
            L.append((d, x['ist'], x['prog']))
    return L[-TAGE:]


def zustand(stand, jetzt, tz):
    """-> Koerper fuer sensor.pv_faktor_7_tage; unter MIN_TAGE vollen Tagen 1,0 (nie unavailable: es ist nichts kaputt). Nie 0:
    das liest der Verteiler als Ausfall und rechnet mit der vollen Prognose."""
    heute = jetzt.astimezone(tz).date()
    L = voll(stand, heute)
    si, sp = sum(x[1] for x in L), sum(x[2] for x in L)
    genug = len(L) >= MIN_TAGE
    st = 'ok, %d Tage' % len(L) if len(L) == TAGE else 'ok, Anlauf %d von %d Tagen' % (len(L), TAGE) if genug else 'ok, lernt noch: %d von mindestens %d vollen Tagen' % (len(L), MIN_TAGE)
    return {'state': '%.4f' % (max(0.0001, min(1.0, si / sp)) if genug else 1.0),
            'attributes': {'friendly_name': 'PV Faktor 7 Tage', 'state_class': 'measurement', 'stand': jetzt.astimezone(tz).isoformat(timespec='seconds'), 'status': st,
                           'tage': len(L), 'ist_kwh': round(si, 1), 'prognose_kwh': round(sp, 1), 'roh': round(si / sp, 4) if sp > 0 else -1,
                           'alter_tage': (heute - _dt.date.fromisoformat(L[-1][0])).days if L else -1,
                           'historie': ';'.join('%s:%.1f:%.1f' % (d.replace('-', '')[2:], i, p) for d, i, p in L), 'quelle_nenner': 'Stundenprognose des Plans am Vorabend',
                           'fassung': FASSUNG}}


def selbsttest():
    import zoneinfo
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)
    tz = zoneinfo.ZoneInfo('Europe/Berlin')
    d0 = _dt.datetime(2026, 3, 25, tzinfo=tz)   # ueber die Umstellung am 29.03.

    def form(kwh):
        return [round(kwh * x, 4) for x in [0] * 8 + [.05, .1, .15, .2, .2, .15, .1, .05] + [0] * 8]

    def fahre(tage, prog=20.0, ist=lambda i: 14.0, stand=None, kenn='a', weg=lambda t: False, plan_kw=None, ist_kw=None, ab=0):
        """je halbe Stunde ein Aufruf wie in der App"""
        t = d0 + _dt.timedelta(days=ab)
        for i in range(48 * tage):
            j = _dt.datetime.fromtimestamp(t.timestamp() + 1800 * i, tz)
            if weg(j):
                continue
            m = j.date() + _dt.timedelta(days=1)
            p = {'state': '1', 'attributes': dict({'tage': {j.date().isoformat(): form(1.0), m.isoformat(): form(prog)}, 'tage_status': 'OK', 'publiziert_um': j.isoformat()}, **(plan_kw or {}))}
            k = (j.date() - d0.date()).days
            s = dict({'state': '%.3f' % (ist(k) * min(1.0, max(0.0, (j.hour + j.minute / 60.0 - 8) / 8.0))), 'attributes': {'unit_of_measurement': 'kWh'},
                      'last_changed': (j - _dt.timedelta(minutes=1)).isoformat()}, **(ist_kw or {}))
            stand = nachziehen(stand, kenn, p, s, j, tz)
        return stand, _dt.datetime.fromtimestamp(t.timestamp() + 86400 * tage, tz) + _dt.timedelta(minutes=30)
    leer = lambda z: z['state'] == '1.0000' and 'lernt noch' in z['attributes']['status']
    s, j = fahre(3)
    ck(leer(zustand(s, j, tz)), 'nach drei Tagen erst zwei volle (der erste hat keine Prognose vom Vortag) -> noch kein Faktor')
    s, j = fahre(9)
    z = zustand(s, j, tz)
    ck(z['state'] == '0.7000' and z['attributes']['tage'] == 7 and z['attributes']['status'] == 'ok, 7 Tage' and z['attributes']['alter_tage'] in (0, 1), 'dauerhaft 30 %% zu hoch -> 0,70 (%s)' % z)
    ck(zustand(fahre(9, ist=lambda i: 26.0)[0], j, tz)['state'] == '1.0000', 'zu niedrige Prognose wird nie angehoben')
    s2, j2 = fahre(5, ist=lambda i: 14.0)
    ck(zustand(s2, j2, tz)['attributes']['tage'] == 4 and 'Anlauf 4' in zustand(s2, j2, tz)['attributes']['status'], 'Anlauf mit vier Tagen')
    s3, j3 = fahre(1, stand=s, kenn='b', ab=9)
    ck(leer(zustand(s3, j3, tz)), 'andere Prognose oder andere Module -> von vorn')
    s4, j4 = fahre(9, weg=lambda t: t.date() == (d0 + _dt.timedelta(days=5)).date() and t.hour >= 15)
    ck(len(voll(s4, j4.date())) == 7 and all(d != '2026-03-30' for d, _i, _p in voll(s4, j4.date())), 'App ab 15 Uhr aus: der angebrochene Tag zaehlt nicht (%s)' % voll(s4, j4.date()))
    ck(voll(fahre(9, plan_kw={'tage_status': 'AUS: PV-Quelle FALLBACK Form'})[0], j.date()) == [], 'Formfallback ist keine Prognose')
    ck(voll(fahre(9, plan_kw={'publiziert_um': (d0 - _dt.timedelta(days=1)).isoformat()})[0], j.date()) == [], 'alter Plan zaehlt nicht')
    ck(voll(fahre(9, ist_kw={'last_changed': (d0 - _dt.timedelta(days=1)).isoformat()})[0], j.date()) == [], 'Zaehlerstand von gestern zaehlt nicht')
    ck(voll(fahre(9, ist_kw={'attributes': {'unit_of_measurement': 'W'}})[0], j.date()) == [], 'andere Einheit zaehlt nicht')
    sw = None
    for k in range(9):   # Zaehler in Wh
        for h in (12, 17):
            t = d0 + _dt.timedelta(days=k, hours=h)
            sw = nachziehen(sw, 'a', {'attributes': {'tage': {(t.date() + _dt.timedelta(days=1)).isoformat(): form(20.0)}, 'tage_status': 'OK', 'publiziert_um': t.isoformat()}},
                            {'state': '14000', 'attributes': {'unit_of_measurement': 'Wh'}, 'last_changed': t.isoformat()}, t, tz)
    ck(zustand(sw, j, tz)['state'] == '0.7000', 'Zaehler in Wh wird umgerechnet')
    sn, jn = fahre(9, ist=lambda i: 0.0, ist_kw={'last_changed': d0.isoformat()})
    ck(zustand(sn, jn, tz)['state'] == '0.0001' and zustand(sn, jn, tz)['attributes']['tage'] == 7, 'Schnee, neun Tage 0 kWh: Faktor fast 0, nie genau 0 (%s)' % zustand(sn, jn, tz))

    def tag9(folge):   # acht gute Tage, dann ein Tag mit [(Stunde, Stand, letzte Aenderung)]
        s_, _j = fahre(8)
        for h, w, seit in folge:
            t = d0 + _dt.timedelta(days=8, hours=h)
            s_ = nachziehen(s_, 'a', None, {'state': str(w), 'attributes': {'unit_of_measurement': 'kWh'}, 'last_changed': (d0 + _dt.timedelta(days=8, hours=seit)).isoformat()}, t, tz)
        return [x for x in voll(s_, (d0 + _dt.timedelta(days=9)).date()) if x[0] == (d0 + _dt.timedelta(days=8)).date().isoformat()]
    ck([x[1] for x in tag9([(10, 30.0, 9.5), (11, 1.0, 10.9), (15.5, 5.0, 15.4), (17, 5.0, 15.4), (20, 0.0, 19)])] == [5.0], 'Stand von gestern nach einem Neustart weicht dem echten; abends 0 zaehlt nicht')
    ck(tag9([(11, 3.0, 10.9), (17, 3.0, 10.9), (22, 3.0, 10.9)]) == [], 'Zaehler seit 11 Uhr eingefroren -> der Tag zaehlt nicht')
    ck(nachziehen({'kennung': 'a', 'tage': ['x']}, 'a', None, None, j, tz)['tage'] == {}, 'tage ist eine Liste: von vorn')
    ck(voll(fahre(9, ist_kw={'state': 'unavailable'})[0], j.date()) == [], 'tote Messung zaehlt nicht')
    # Schlafender Wechselrichter: nach Sonnenuntergang unavailable -> der Tag bleibt voll
    s5 = None
    for k in range(9):
        for h, w in ((11, 5.0), (15.5, 13.0), (16.5, 14.0), (18, None), (23.5, None)):
            t = d0 + _dt.timedelta(days=k, hours=h); m = (t.date() + _dt.timedelta(days=1)).isoformat()
            s5 = nachziehen(s5, 'a', {'attributes': {'tage': {m: form(20.0)}, 'tage_status': 'OK', 'publiziert_um': t.isoformat()}},
                            {'state': 'unavailable' if w is None else str(w), 'attributes': {'unit_of_measurement': 'kWh'}, 'last_changed': t.isoformat()}, t, tz)
    ck(zustand(s5, j, tz)['state'] == '0.7000', 'Zaehler schlaeft abends')
    ck(nachziehen({'kennung': 'a', 'tage': {'2026-03-24': 'x'}}, 'a', None, None, j, tz)['tage'] == {} and nachziehen(None, 'a', {'attributes': {'tage': 7}}, {'state': 'nan'}, j, tz)['tage'] == {}, 'kaputte Eingaben: leer, wirft nie')
    ck(len(fahre(30)[0]['tage']) <= ALT_TAGE + 2, 'der Stand waechst nicht ohne Ende')
    s6, j6 = fahre(9)
    ck(not leer(zustand(s6, j6, tz)) and leer(zustand(nachziehen(s6, 'a', None, None, j6 + _dt.timedelta(days=20), tz), j6 + _dt.timedelta(days=20), tz)), 'alte Tage verfallen')
    S = {'dinge': [{'platz': 'pv', 'rollen': {'prognose_kurve': 'sensor.x', 'w': 'sensor.w'}, 'kennwerte': {'dach1_kwp': 5}}, {'platz': 'netz', 'rollen': {}}]}
    S2 = json.loads(json.dumps(S)); S2['dinge'][0]['kennwerte']['dach1_kwp'] = 6
    S3 = json.loads(json.dumps(S)); S3['dinge'][0]['rollen']['w'] = 'sensor.anders'; S3['dinge'][1]['rollen']['w'] = 'sensor.n'
    ck(schluessel(S) != schluessel(S2) and schluessel(S) == schluessel(S3) and schluessel(None) == schluessel({}), 'Kennung: Module ja, fremde Rollen nein')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
