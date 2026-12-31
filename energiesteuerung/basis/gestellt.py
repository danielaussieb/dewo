#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.gestellt -- GESTELLT_V1 (26.12.2026): was Haushaltsgeraete und Autos ohne die App anders gemacht haetten, wo sie sie stellt. Gemessen ist, wie sie liefen; gedacht ist nur der Unterschied,
in kWh je Viertelstunde. Was er in Euro ausmacht, rechnet basis/nutzen.py im selben Haus wie Hausakku und Waermepumpe: dieselbe Sonne zaehlt so nur einmal.

  Haushaltsgeraete   die App hat den Lauf selbst gestartet (modell/app_starts.csv) und das Geraet war dafuer angemeldet (_anm_stellweg 'seit' in den Eingaengen des Plans, verteiler/eingang/E_*.pkl.gz).
                     Ohne sie waere derselbe Lauf mit demselben Verbrauch sofort losgegangen. Ohne Anmeldung, ohne Messung oder mit einer Luecke darin zaehlt ein Lauf nicht.
  Autos an evcc      evcc fuehrt Modus, Ladeziele und Ladelimit; die App setzt nur die Preisgrenze je Ladepunkt. Wo ohne sie zu diesem Preis nicht geladen worden waere (evccs Antwort zu jedem Plan,
                     eingang/auto/A_*.pkl.gz), fehlt dem gedachten Auto der Strom; es holt ihn nach evccs eigenen Regeln nach: Mindeststand, Ladeplan, Preisgrenze des Menschen, Sonne.
  Warmwasser         mit Strom gemacht (basis/warmwasser.py), WASSER_GESTELLT_V1: aus Strom und Temperatur steht fest, was gezapft wurde. Ohne die App haette das Geraet dieselbe Menge mit seinem eigenen
                     Regler warm gehalten (Angaben der Einrichtung: bis eigen_c, wieder ab eigen_c - eigen_k; den Regler am Boiler hat jemand erst fuer die App auf hoch_c gedreht). Was nicht die App
                     ausgeloest hat (Hand, sein eigenes Programm), und der Lauf gegen Legionellen zaehlen an einer Waermepumpe in beiden Haeusern gleich.
Es zaehlt nur, was die App in genau diesem Haus stellt (E334, was_zaehlt); der Rest steht mit Grund da.

Schreibt modell/gestellt.json. Aufruf: von basis/mitapp.py main, einmal je Lauf. Selbsttest: python3 -B ~/basis/gestellt.py --selbsttest
Leser: basis/nutzen.py (gestellt_lesen). Stellt nichts, meldet nichts an Home Assistant, der Plan liest es nicht. Die Datei bleibt am Haus: sie sagt, wann ein Auto da war."""
import csv
import datetime as dt
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import geraet_satz as GS   # noqa: E402
from basis import mitapp as MA   # noqa: E402
from basis import nutzen as NZ   # noqa: E402
from basis import warmwasser as WW   # noqa: E402

FASSUNG = 'GESTELLT_V1'
RECHNUNG = 1          # hochzaehlen, wenn anders gerechnet wird: dann rechnet der Lauf neu, wovon es noch Messwerte und Mitschnitte gibt
STARTS_REL = os.path.join('modell', 'app_starts.csv')
V = 900               # s
LAUF_H = 8            # laenger laeuft kein Haushaltsgeraet; der Lauf endet vorher, wenn es RUHE_N Viertelstunden lang weniger als RUHE_KWH braucht
RUHE_N, RUHE_KWH = 4, 0.005
VORHER_KWH = 0.025    # so viel in der Viertelstunde vor dem ersten Befehl: es lief schon
ANLAUF_S = 900.0      # beginnt der Lauf spaeter nach dem Startbefehl, hat ihn jemand anders gestartet
ANM_H = 36            # stand die Anmeldung laenger, war es keine fuer diesen Lauf
WARTEN_TAGE = 3       # so lange kann modell.py eine Messung noch nachholen
WEG_S = 2700.0        # so lange keine Antwort mit diesem Auto: es war weg
FREMD_PCT = 2.0       # kommt ein Auto mit so viel mehr zurueck, als es wegfuhr, hat es unterwegs geladen
U_V = 230.0           # evcc rechnet die Leistung als Strom x Phasen x 230 V


def leistung(d, g):
    """die Strommessung eines Geraets, wie start.py kern_app_starts sie nennt -> [Entity]"""
    return sorted({x for x in ((g.get('leistung') or {}).get('messung'), (d.get('rollen') or {}).get('w')) if isinstance(x, str)})


def einmal(anlage):
    """die Haushaltsgeraete, die die App hier startet -> [{'id', 'name', 'sw' (Stellweg), 'messung': [Entity]}]"""
    L = []
    for d in anlage.dinge():
        if not isinstance(d.get('geraet'), dict):
            continue
        try:
            g = anlage.geraet(d['id'])
        except (KeyError, ValueError):   # ein kaputtes Geraet: die anderen zaehlen
            continue
        if (g.get('ziel') or {}).get('art') == 'einmal' and stellt(anlage, g.get('stellweg') or 'ding_%s' % d['id']):
            L.append({'id': str(d['id']), 'name': str(g.get('name') or d['id']), 'sw': g.get('stellweg') or 'ding_%s' % d['id'], 'messung': leistung(d, g)})
    return L


def stellt(anlage, name):
    try:
        return anlage.stellweg(name)['steller'] not in (None, 'niemand')
    except (KeyError, ValueError):
        return False


def was_zaehlt(anlage, autos=None):
    """-> ([Haushaltsgeraet aus einmal(), das mitzaehlt], {Ladepunkt: Messung}, [[Name, Grund]] was die App hier stellt und noch nicht mitzaehlt: 'strom' keine Strommessung . 'heizung' ohne sie heizte es anders, das laesst
    sich noch nicht nachrechnen . 'geraet' dafuer fehlt noch eine Rechnung . 'selbst' elektrisches Warmwasser, das hier nicht die App regelt). Hausakku, Waermepumpe und Heizkurve stehen hier nicht: die einen rechnet nutzen.py, die andere braucht keinen Strom."""
    L, N, E = [], [], {x['id']: x for x in einmal(anlage)}
    for d in anlage.dinge():
        g, i = d.get('geraet'), str(d.get('id'))
        if not isinstance(g, dict) or not stellt(anlage, g.get('stellweg') or 'ding_%s' % i):
            if d.get('platz') == 'heizstab' or isinstance(g, dict) and g.get('vorlage') in ('ww_waermepumpe', 'elektroboiler', 'heizstab_ww', 'heizstab_stufenlos', 'heizstab_freigabe'):   # danach fragt jeder: also sagen, warum es fehlt
                N.append([str((g or {}).get('name') or d.get('text') or i), 'selbst'])
            continue
        ziel = (g.get('ziel') or {}).get('art')
        if i in E:
            if E[i]['messung']:
                L.append(E[i])
            else:
                N.append([E[i]['name'], 'strom'])
        elif d.get('platz') != 'waermepumpe' and ziel != 'sollwert' and not (isinstance(g.get('wasser'), dict) or g.get('vorlage') in ('ww_waermepumpe', 'elektroboiler')):   # die: wasser()
            N.append([g.get('name') or i, 'heizung' if ziel == 'temperatur_halten' or isinstance(g.get('waerme'), dict) else 'geraet'])
    if anlage.hat_platz('zusatzakku') and stellt(anlage, 'd2'):
        N.append(['Zusatzakku', 'geraet'])
    A, fehlt = MA.ladepunkte(anlage) if autos is None else autos
    if fehlt:
        N.append(['auto', fehlt])
    return L, A, N


# ---------------- Haushaltsgeraete ----------------
def starts_lesen(pf):
    """app_starts.csv -> {Entity: [s seit 1970]}; ohne Datei {}. Wirft nie."""
    out = {}
    try:
        with open(pf, encoding='utf-8', errors='replace', newline='') as f:
            for z in csv.DictReader(f):
                t = MA._ts(z.get('start'))
                if t is not None and z.get('quelle') and dt.datetime.fromisoformat(z['start'].replace('Z', '+00:00')).tzinfo:
                    out.setdefault(z['quelle'], set()).add(t)
    except (OSError, ValueError, csv.Error):
        pass
    return {q: sorted(t) for q, t in out.items()}


def angemeldet(M, sw, t, lesen=MA.mitschnitt_lesen):
    """seit wann war der Stellweg angemeldet, als die App ihn zur Zeit t startete? M: [(s seit 1970, Pfad)] der Mitschnitte, der aelteste zuerst. Der Plan gleich danach weiss es am besten, denn
    eine Anmeldung bleibt, bis der Lauf fertig ist; kennt er keine oder schon eine neuere, gilt der Plan davor -> s seit 1970 | None"""
    k = sum(1 for x, _p in M if x <= t)
    for F in (M[k:k + 2], M[max(0, k - 2):k][::-1]):
        for _x, pf in F:
            try:
                s = _seit(lesen(pf), sw)
            except Exception:   # noqa: BLE001 -- ein kaputter Mitschnitt: der daneben
                continue
            if s is not None and s <= t + 60.0 and t - s <= ANM_H * 3600.0:
                return s
            break
    return None


def _seit(m, sw):
    return MA._ts(((m['E'].get('_anm_stellweg') or {}).get(sw) or {}).get('seit'))


def abgemeldet(M, sw, um, s, lesen=MA.mitschnitt_lesen):
    """bis wann gehoert der Strom hoechstens zu dem Lauf, der seit s angemeldet war und um startete? Ist er fertig, kennt ihn der naechste Plan nicht mehr: was danach laeuft, hat jemand anders gestartet -> s seit 1970 | inf"""
    N, ende = [x for x in M if um < x[0] <= um + LAUF_H * 3600.0], None
    for t, pf in N:
        try:
            da = _seit(lesen(pf), sw)
        except Exception:   # noqa: BLE001
            continue
        if da is not None and abs(da - s) < 1.0:
            ende = None
        elif ende is None:
            ende = t
    return float('inf') if ende is None else ende


def lauf_teile(R, start, um, seit, bis):
    """R: {Beginn der Viertelstunde in s seit 1970: kWh | None}; start: erster Startbefehl, um: der letzte, seit: Anmeldung, bis: da ist er spaetestens zu Ende (abgemeldet() oder der naechste fremde Start, sonst inf)
    -> ({Beginn: kWh, die das Geraet ohne die App in dieser Viertelstunde mehr gebraucht haette}, None) oder (None, Grund: 'offen' die Messung reicht noch nicht so weit, 'messung' sie hat eine Luecke, 'leer' es lief nichts)"""
    t, still, L = int(start // V) * V, 0, []
    ende = min(start + LAUF_H * 3600.0, bis)
    while t < ende and still < RUHE_N:
        if t not in R:
            return None, 'offen'
        if R[t] is None:
            return None, 'messung'
        still = still + 1 if R[t] < RUHE_KWH and L else 0
        if R[t] >= RUHE_KWH or L:
            L.append((t, R[t]))
        t += V
    while L and L[-1][1] < RUHE_KWH:   # was es danach im Leerlauf braucht, braucht es immer
        L.pop()
    if not L or L[0][0] > um + ANLAUF_S or (R.get(int(start // V) * V - V) or 0.0) >= VORHER_KWH:
        return None, 'leer'
    D, s = {}, um - seit
    for t, v in L:
        D[t] = D.get(t, 0.0) - v
        a = t - s
        q = int(a // V) * V
        teil = (a - q) / V   # so viel davon faellt in die Viertelstunde danach
        D[q] = D.get(q, 0.0) + v * (1.0 - teil)
        D[q + V] = D.get(q + V, 0.0) + v * teil
    return {t: v for t, v in D.items() if abs(v) > 1e-9}, None


def laeufe(alt, dinge, starts, R, Q, M, jetzt, lesen=MA.mitschnitt_lesen):
    """alt: [Lauf] was schon gerechnet ist, dinge: einmal(), starts: starts_lesen(), R: {id: {s seit 1970: kWh | None}}, Q: {s seit 1970: (Tag, Stelle in nutzen.ordnen)}
    -> [{'ding', 'name', 'start', 'um' (ISO: erster und letzter Startbefehl), 'starts', 'seit', 'teile': {Tag: {Stelle: kWh}}} oder {..., 'grund'}], der aelteste zuerst. Ein Lauf steht fest, sobald er gerechnet ist."""
    iso = lambda t: dt.datetime.fromtimestamp(t).astimezone().isoformat(timespec='seconds')
    D = {(x['ding'], x['start']): x for x in alt}
    for d in dinge:
        S = sorted({t for e in d['messung'] for t in starts.get(e, ())})
        je, da = {}, {t for x in alt if x['ding'] == d['id'] for t in x['starts']}
        for t in S:
            if iso(t) in da or t < jetzt - NZ.TAGE_MAX * 86400.0:
                continue
            s = angemeldet(M, d['sw'], t, lesen)
            je.setdefault(s if s is not None else ('ohne', t), []).append(t)
        for s, L in je.items():
            x = {'ding': d['id'], 'name': d['name'], 'start': iso(L[0]), 'um': iso(L[-1]), 'starts': [iso(t) for t in L]}
            if isinstance(s, tuple):
                teile, grund = None, 'anmeldung'
            else:
                teile, grund = lauf_teile(R.get(d['id']) or {}, L[0], L[-1], s, min([t for t in S if t > L[-1]][:1] + [abgemeldet(M, d['sw'], L[-1], s, lesen)]))
                x['seit'] = iso(s)
            if teile is not None and any(t not in Q for t in teile):
                teile, grund = None, 'offen'
            if grund == 'offen':
                if jetzt - L[-1] < (WARTEN_TAGE + 1) * 86400.0:
                    continue   # die Messung kommt noch
                grund = 'messung'
            if grund:
                x['grund'] = grund
            else:
                x['teile'] = {}
                for t, v in sorted(teile.items()):
                    tag, i = Q[t]
                    x['teile'].setdefault(tag, {})[str(i)] = round(v, 5)
            D[(d['id'], x['start'])] = x
    ab = iso(jetzt - NZ.TAGE_MAX * 86400.0)
    return sorted((x for x in D.values() if x['start'] >= ab), key=lambda x: x['start'])


# ---------------- Autos an evcc ----------------
def lage(a):
    """evccs Antwort zu einem Plan (verteiler mitschnitt_auto) -> {Ladepunkt: was dort gerade gilt}; nur angesteckte Autos, deren Ladestand evcc kennt: anderswo stellt die App nichts"""
    j, m, L = a['evcc'], a.get('mensch') or {}, {}
    j = j.get('result', j)
    vs = j.get('vehicles') or {}
    vs = {str(v.get('name')): v for v in vs if isinstance(v, dict)} if isinstance(vs, list) else vs
    z = NZ._z
    fc = [x if isinstance(x, (list, tuple)) else [x.get('start'), x.get('end'), x.get('value')] for x in (j.get('forecast') or {}).get('grid') or [] if isinstance(x, (list, tuple)) and len(x) > 2 or isinstance(x, dict)]
    fc = [(t, z(p)) for t, p in ((z(b) if z(b) is not None else MA._ts(b), p) for b, _e, p in fc) if t is not None and z(p) is not None]   # [Beginn in s seit 1970 oder Text, Ende, Preis], soweit evcc ihn kennt
    alle = [str(lp.get('title') or '')[:40] for lp in j.get('loadpoints') or [] if isinstance(lp, dict) and not lp.get('chargerFeatureHeating')]
    for n, lp in enumerate(j.get('loadpoints') or []):
        if not isinstance(lp, dict) or not lp.get('connected') or lp.get('chargerFeatureHeating'):
            continue
        auto, v = str(lp.get('vehicleName') or ''), vs.get(lp.get('vehicleName')) or {}
        kap, soc, limit, nr = z(v.get('capacity')), z(lp.get('vehicleSoc')), z(lp.get('effectiveLimitSoc')), str(n + 1)
        if not (auto and kap and soc and limit):
            continue
        ph = z(lp.get('phasesActive')) or z(lp.get('phasesConfigured')) or 3.0
        eins, drei = (1.0, 3.0) if z(lp.get('phasesConfigured')) == 0.0 else (ph, ph)   # schaltet evcc die Phasen selbst um, laedt es ab der Mindestleistung einer Phase
        grenze, modus = z(lp.get('smartCostLimit')), str(lp.get('mode') or '')
        L[nr] = {'auto': auto, 'titel': str(lp.get('title') or '')[:40], 'alle': alle, 'soc': soc, 'kap': kap, 'limit': limit, 'min': max(z(v.get('minSoc')) or 0.0, z(lp.get('effectiveMinSoc')) or 0.0),
                 'plan': z(lp.get('effectivePlanSoc')) or 0.0, 'plan_an': bool(lp.get('planActive')), 'plan_bis': MA._ts(lp.get('effectivePlanTime')), 'grenze': grenze, 'mensch': z(m[nr]) if nr in m else grenze,
                 'preis': z(j.get('tariffGrid')) if j.get('smartCostAvailable') is True and j.get('smartCostType') != 'co2' else None, 'modus': modus, 'prio': z(j.get('prioritySoc')) or 0.0,
                 'immer': str(lp.get('alwaysCharge') or 'off').lower() not in ('off', 'false', '0', '') or modus == 'minpv',
                 'kw': (z(lp.get('effectiveMaxCurrent')) or 0.0) * drei * U_V / 1000.0, 'kw_min': (z(lp.get('effectiveMinCurrent')) or 6.0) * eins * U_V / 1000.0, 'preise': fc}
    return L


class Autos:
    """Das Gegenstueck zu mitapp.Autos: dort laedt das gedachte Auto unter unserer Preisgrenze vor, hier fehlt ihm, was das echte unter ihr geladen hat ('fehlt', kWh im Auto)."""

    def __init__(self, R, stand=None):
        """R: {Titel des Ladepunkts: [kWh je Viertelstunde]}, '' der eine, den der Standort nennt. stand: ende() vom Vortag"""
        s = stand or {}
        self.R = R
        self.fehlt, self.soc, self.da, self.voll = (dict(s.get(k) or {}) for k in ('fehlt', 'soc', 'da', 'voll'))   # kWh . letzter Ladestand . wann (s seit 1970) . so viel laedt es hoechstens in einer Viertelstunde, gemessen
        self.unser = 0   # so oft hat an diesem Tag unsere Grenze laden lassen
        self.ist = {}   # kWh im echten Auto
        self.frei = 0.0   # kWh an der Wallbox, die dem gedachten nicht mehr fehlen, ohne dass es sie geladen haette

    _kwh = MA.Autos._kwh

    def neu(self, L, t):
        """ein neuer Plan zur Zeit t: L aus lage()"""
        for x in L.values():
            a = x['auto']
            self.ist[a] = x['soc'] / 100.0 * x['kap']
            if a in self.fehlt:
                if t - self.da.get(a, t) > WEG_S and x['soc'] > self.soc.get(a, 100.0) + FREMD_PCT:   # unterwegs geladen: wie viel es dort ohne uns geladen haette, weiss niemand
                    neu = 0.0
                else:   # leerer als leer geht nicht
                    neu = min(self.fehlt[a], self.ist[a])
                self.frei += (self.fehlt[a] - neu) / MA.EFF_AUTO
                self.fehlt[a] = neu
            self.soc[a], self.da[a] = x['soc'], t

    def von_selbst(self, t, h, x, soll, sonne, p):
        """so viel laedt evcc ab der Zeit t, h Viertelstunden lang, ohne unsere Grenze ein Auto, in dem soll kWh stecken: kWh an der Wallbox. sonne: was uebrig ist, kWh je Viertelstunde"""
        voll = min(x['kw'] * 0.25, self.voll.get(x['auto'], 1e9)) * h
        platz = lambda pct: max(0.0, pct / 100.0 * x['kap'] - soll) / MA.EFF_AUTO
        if x['modus'] == 'off':
            return 0.0
        if soll < x['min'] / 100.0 * x['kap'] - 1e-6:
            return min(voll, platz(x['min']))
        if x['modus'] == 'now' or x['mensch'] is not None and p is not None and p <= x['mensch'] + 1e-9:
            return min(voll, platz(x['limit']))
        if x['plan'] and x['plan_bis'] and self.im_plan(t, x, platz(x['plan']), voll / h):
            return min(voll, platz(x['plan']))
        s = min(voll, max(0.0, sonne) * h)
        if s < x['kw_min'] * 0.25 * h - 1e-6:
            s = min(voll, x['kw_min'] * 0.25 * h) if x['immer'] else 0.0
        return min(s, platz(x['limit']))

    @staticmethod
    def im_plan(t, x, fehlt, voll):
        """evcc legt fehlt kWh in die billigsten Viertelstunden bis zu seinem Ziel: gehoert die von t dazu? Kennt niemand die Preise, laedt es zuletzt."""
        if fehlt <= 0.0 or voll <= 1e-6 or t >= x['plan_bis']:
            return False
        n, q = int(fehlt / voll + 0.999999), int(t // V) * V
        if q + n * V >= x['plan_bis']:
            return True
        K = [(p, -b) for b, p in x['preise'] if q <= b < x['plan_bis']]
        return (len(K) >= n and -q in [b for _p, b in sorted(K)[:n]]) if K else False

    def viertel(self, i, z, stuecke):
        """Viertelstunde i, z ihre Zeile; stuecke: [(Beginn in s seit 1970, Anteil an der Viertelstunde, L aus lage(), faengt der Plan hier an?, {Ladepunkt: (Preisgrenze, die des Menschen)}, die in dem Stueck galten)]
        -> kWh, die die Autos ohne die App in ihr mehr geladen haetten"""
        mehr, je = 0.0, {}

        def lage_(n, x, G):
            g, m = G.get(n, (x['grenze'], x['mensch']))
            p = None if z['preis_ct'] is None or x['preis'] is None else z['preis_ct'] / 100.0 + x.get('ab', 0.0)
            return dict(x, mensch=m), p, g is not None and p is not None and p <= g + 1e-9 and not (m is not None and p <= m + 1e-9) and x['modus'] not in ('now', 'off')
        for n in sorted({n for s in stuecke for n in s[2]}):
            S = [(t, h, L[n], frisch, G) for t, h, L, frisch, G in stuecke if n in L]
            v = self._kwh(S[0][2], i)
            if v is None or len({x['auto'] for _t, _h, x, _f, _G in S}) > 1:   # nicht gemessen, oder das Auto hat gewechselt
                continue
            akku = 0.0 if None in (z['laden'], z['entladen']) or z['soc'] is None or z['soc'] < S[0][2]['prio'] else z['laden'] - z['entladen']
            sonne, W = v + (z['einsp'] or 0.0) - (z['bezug'] or 0.0) + akku, []   # was evcc fuer dieses Auto als Ueberschuss sieht
            for t, h, x, frisch, G in S:   # wann in der Viertelstunde lief es wohl? Wo es einen Grund dazu gab
                ist = x['soc'] / 100.0 * x['kap'] if frisch else self.ist.get(x['auto'], x['soc'] / 100.0 * x['kap'])
                y, p, unser = lage_(n, x, G)
                W.append(x['kw'] * 0.25 * h if unser else self.von_selbst(t, h, y, ist, sonne, p))
            s, H = sum(W), sum(y[1] for y in S)
            je[n] = [v * (w / s if s > 1e-9 else y[1] / H) for w, y in zip(W, S)], sonne
        for t, h, L, frisch, G in stuecke:
            if frisch:
                self.neu(L, t)
            andere = 0.0   # kWh, die die anderen Autos in diesem Stueck schon mehr nehmen: dieselbe Sonne laedt nur eines
            for n, x in L.items():
                if n not in je:
                    continue
                v, (y, p, unser), a = je[n][0].pop(0), lage_(n, x, G), x['auto']
                ist, F = self.ist[a], self.fehlt.get(a, 0.0)
                if unser and v > 0.05 * h:
                    self.unser += 1
                    self.voll[a] = max(self.voll.get(a, 0.0), min(x['kw'] * 0.25, v / h))
                if not unser and F <= 1e-6:
                    e = v
                else:   # mehr als wirklich nur, was ihm fehlt
                    e = min(self.von_selbst(t, h, y, ist - F, je[n][1] - andere / h, p), v + F / MA.EFF_AUTO)
                    e = e if unser else max(v, e)
                self.fehlt[a] = max(0.0, F + MA.EFF_AUTO * (v - e))
                self.ist[a], self.da[a] = ist + MA.EFF_AUTO * v, t
                mehr, andere = mehr + e - v, andere + e - v
        return mehr

    def ende(self):
        r = lambda D: {a: round(x, 4) for a, x in D.items()}
        return {'fehlt': {a: x for a, x in r(self.fehlt).items() if x > 0.01}, 'soc': r(self.soc), 'da': r(self.da), 'voll': r(self.voll)}


def auto_tag(Z, R, M, stand, weg, lesen=lambda pf: MA.mitschnitt_lesen(pf)):
    """Ein Tag: Z aus nutzen.ordnen, R wie Autos, M: [(s seit 1970, Pfad)] der Auto-Mitschnitte vom letzten vor dem Tag bis zum ersten danach, weg: kWh, die alle Autos bis dahin mehr geladen haetten
    -> (Autos, [weg je Viertelstunde], hat unsere Grenze gewirkt?, {Stelle: kWh, um die weg sich dort aendert, ohne dass jemand geladen haette}). Eine Antwort gilt bis zur naechsten, hoechstens mitapp.PLAN_ALT_S; welche Preisgrenze nach ihr galt, steht erst in der naechsten."""
    A, W, P, F = Autos(R, stand), [], [], {}
    t0 = [dt.datetime.fromisoformat(z['viertel']).timestamp() for z in Z]
    for t, pf in M:
        try:
            L = lage(lesen(pf))
        except Exception:   # noqa: BLE001 -- ein kaputter Mitschnitt: so lange gilt der davor
            continue
        i = sum(1 for x in t0 if x <= t) - 1
        ct = Z[i]['preis_ct'] if i >= 0 and t < t0[i] + V else None
        for x in L.values():   # evcc rechnet vielleicht mit einem anderen Preis als wir
            x['ab'] = x['preis'] - ct / 100.0 if x['preis'] is not None and ct is not None else 0.0
        P.append((t, L))
    fertig, ab = set(), 0
    for i, z in enumerate(Z):
        S = []
        for k in range(ab, len(P)):
            t, L = P[k]
            if t >= t0[i] + V:
                break
            folgt = k + 1 < len(P) and P[k + 1][0] - t <= MA.PLAN_ALT_S
            a, b = max(t, t0[i]), min(P[k + 1][0] if folgt else t + MA.PLAN_ALT_S, t0[i] + V)
            if b <= a:
                ab = k + 1 if b <= t0[i] else ab
                continue
            N = P[k + 1][1] if folgt else {}
            S.append((a, (b - a) / V, L, k not in fertig, {n: (N[n]['grenze'], N[n]['mensch']) for n, x in L.items() if n in N and N[n]['auto'] == x['auto']}))
            fertig.add(k)
        weg += A.viertel(i, z, S) if S else 0.0
        if A.frei > 1e-6:
            F[str(i)], weg, A.frei = round(A.frei, 5), weg + A.frei, 0.0
        W.append(round(weg, 5))
    return A, W, A.unser > 0, F


# ---------------- elektrisches Warmwasser ----------------
WASSER_ENDE_K = 0.5   # stellt die App es nicht mehr, rechnet es weiter, bis beide Speicher bis auf so viel gleich warm sind
WASSER_ENDE_TAGE = 2  # laenger nicht: dreht jemand seinen Regler zurueck, werden sie nie gleich warm
TOT_N, TOT_K = 4, 3.0  # so viele Viertelstunden ohne Strom, obwohl es so weit unter der Grenze seines Reglers liegt: es ist aus (Sicherung, Hand)
SPRUNG_K = 8.0        # so viel schneller, als es heizen kann, darf der Fuehler in einer Viertelstunde steigen (Schichten im Speicher); mehr ist ein Aussetzer


def wasser(anlage):
    """-> ([Geraet aus warmwasser.lesen, das die App hier stellt und das mitzaehlt], [[Name, Grund]]: 'groesse' die Angaben zum Speicher fehlen . 'strom' keine Strommessung . 'fuehler' keine Temperatur
    . 'eigen' niemand hat gesagt, wie warm es ohne die App waere)"""
    L, N, W = [], [], {str(d['id']): d for d in WW.geraete(anlage)}
    for x in anlage.dinge():
        g, i = x.get('geraet'), str(x.get('id'))
        if not isinstance(g, dict) or not (i in W or g.get('vorlage') in ('ww_waermepumpe', 'elektroboiler')) or not stellt(anlage, g.get('stellweg') or 'ding_%s' % i):
            continue
        d = W.get(i)
        fehlt = 'groesse' if d is None else 'strom' if not WW.eigener_zaehler(d, W.values()) else 'fuehler' if not d['fuehler'] else 'eigen' if d['eigen_c'] is None else None
        if fehlt:
            N.append([str(g.get('name') or i), fehlt])
        else:
            L.append(dict(d, art_='sperren' if d['weg'] == 'sperren' else 'aus' if GS.ruhe_aus(g) else 'eigen'))
    return L, N


def wasser_plaene(L, M, lesen=MA.mitschnitt_lesen):
    """M: [(s seit 1970, Pfad)] der Mitschnitte, der aelteste zuerst -> [(gilt ab, Ende der Viertelstunde, in der er entstand, {Geraet: (stellt die App es?, was der Plan fuer diese und die naechste Viertelstunde
    auftrug, Geraet mit seinen Temperaturen)})]. Was ein Plan auftrug, steht als Merker im naechsten."""
    P, vor, zahl = [], None, lambda v: NZ._z(v) if v is not None else None
    for t, pf in list(M) + [(None, None)]:
        try:
            E = lesen(pf)['E'] if pf else {}
        except Exception:   # noqa: BLE001 -- ein kaputter Mitschnitt: der Merker im naechsten gehoert dann zu ihm
            vor = None
            continue
        ein = E.get('wasser_ein') or {}
        if vor:
            t0, S = vor
            m = (ein.get('m') or {}) if t is not None and t - t0 < MA.PLAN_ALT_S else {}
            P.append((t0 + MA.PLANEN_S + MA.STELLEN_S, (int(t0 // V) + 1) * V, {i: (an, ((m.get(i) or {}).get('u'), (m.get(i) or {}).get('u2')), d) for i, (an, d) in S.items()}))
        S, U = {}, E.get('urlaub') or {}
        weg = t is not None and zahl(U.get('bis_ts')) is not None and (zahl(U.get('ab_ts')) or 0.0) <= t < zahl(U['bis_ts'])   # dann laesst die App das Wasser kalt werden
        for d in L if ein else ():
            i = str(d['id'])
            try:
                S[i] = (((E.get('wasser') or {}).get(d['stellweg']) or {}).get('stellt') is True and ein.get('zeigt') is not True, dict(WW.einsetzen(d, ein.get('Z') or {}), urlaub=weg))
            except (KeyError, ValueError, TypeError):
                continue
        vor = (t, S) if t is not None else None
    return P


def fuehler_heil(d, R, davor=None):
    """[(kWh, Grad)] ohne die Strecken, in denen der Fuehler falsch stand: schneller, als das Geraet heizen kann, wird kein Wasser warm. Dann stand er davor zu tief, wenn er dorthin auch gefallen war, oder
    er steht danach zu hoch, weit ueber der Wunschtemperatur. davor: Grad am Ende des Vortags"""
    T, hoch = [davor] + [x[1] for x in R], d['kw_alle'] * 0.25 * d['cop'] * 1.5 / d['c_k'] + SPRUNG_K
    zu_heiss = (d['hoch'] if isinstance(d['hoch'], (int, float)) else 65.0) + 12.0
    for i in range(1, len(T)):
        if None in (T[i - 1], T[i]) or T[i] - T[i - 1] <= hoch:
            continue
        if T[i] > zu_heiss:
            ende = next((j for j in range(i, len(T)) if T[j] is not None and T[j] <= zu_heiss), len(T))
            T[i:ende] = [None] * (ende - i)
            continue
        j = next((j for j in range(i - 1, 0, -1) if None not in (T[j - 1], T[j]) and T[j - 1] - T[j] > hoch / 2.0), None)
        if j is not None:
            T[j:i] = [None] * (i - j)
    return [(x[0], t) for x, t in zip(R, T[1:])]


class Wasser(MA.Speicher):
    """Das Gegenstueck zu mitapp.Speicher: dort heizt der gedachte Speicher, wie die App es wollte, hier so, wie sein eigener Regler es ohne sie getan haette. Gezapft wird, was wirklich gezapft wurde."""
    def __init__(self, d, R, stand=None, lang=()):
        super().__init__(d, fuehler_heil(d, R, (stand or {}).get('t')), stand, lang)
        self.tot = int((stand or {}).get('tot') or 0)
        self.app = bool((stand or {}).get('app'))   # diesen Lauf hat die App ausgeloest
        x = None if 'enden' in (stand or {}) or d['weg'] == 'sperren' else self._messen(lang)[1]   # am Anfang aus den Tagen davor, da stellte die App es noch nicht
        self.enden = list((stand or {}).get('enden') or ([] if x is None else [x] * 3))   # so warm wurde es, wo sein eigener Regler aufhoerte
        self.gleich = bool((stand or {}).get('gleich', True))   # beide Speicher laufen gerade im Gleichschritt
        self.gilt = None

    def regel(self, d):
        """bis wohin heizt sein eigener Regler? Gemessen, wenn es zur Angabe passt -> Geraet"""
        x = NZ._mitte(self.enden) if len(self.enden) >= 3 and d.get('art_') != 'aus' else None   # wer nie von selbst heizt, hat keinen
        if x is not None and d['weg'] == 'sperren':   # sein Regler steht fuer die App hoeher, auf hoch_c. Hoert er bei weniger auf, zeigt der Fuehler so viel zu wenig, auch weiter unten
            x += d['eigen_c'] - d['hoch_c']
        return dict(d, eigen_c=x) if x is not None and abs(x - d['eigen_c']) <= 8.0 else d

    def viertel(self, i, stellt, u, d):
        """u: 0 die App laesst es in Ruhe (heben) oder sperrt (sperren), 1 sie laedt oder gibt frei, 2 Lauf gegen Legionellen, None: kein Plan; d: das Geraet mit seinen Temperaturen -> kWh Strom mehr als wirklich"""
        C = d['c_k']
        if i > self.i + 1 and self.R[i - 1][1] is not None:   # dazwischen fehlte die Messung am Zaehler
            self.t = self.R[i - 1][1]
        self.i = i
        if not self.da(i):
            self.weg -= d['ua'] * self.weg * 0.25 / C
            self.t = self.R[i][1] if self.R[i][1] is not None else self.t
            return 0.0
        el, t1 = self.R[i]
        an = self._an(self.R[i])
        if i and not an and self._an(self.R[i - 1]) and self.R[i - 1][1] is not None and (stellt and u in (1, 2) if d['weg'] == 'sperren' else not (stellt and self.app)):   # beim Boiler nur, wo ihn niemand sperrte
            self.enden = (self.enden + [self.R[i - 1][1]])[-9:]
        d, sperren = self.regel(d), d['weg'] == 'sperren'
        self.tot = 0 if an else self.tot + 1 if self.tot >= TOT_N or not (d.get('urlaub') and d.get('art_') in ('sperren', 'aus')) and t1 < WW.untergrenze(d['eigen_c'], d['eigen_k']) - TOT_K else 0
        self.app = an and stellt and (self.app or u in (1, 2))
        Tr = (self.t + t1) / 2.0
        T, e_ist = Tr + self.weg, el if an else 0.0   # was es im Stehen braucht, braucht es immer
        D = dict(d, kw=self.kw, kw_alle=max(self.kw, d['kw_alle']) if d['kw_alle'] > d['kw'] else self.kw)
        z = max(0.0, e_ist * WW.cop_bei(d, Tr) - (t1 - self.t) * C - d['ua'] * (Tr - WW.RAUM_C) * 0.25)
        allein = not stellt or not sperren and u not in (1, 2) and not self.app   # sein eigener Regler oder eine Hand
        self.gleich = allein and abs(self.weg) < MA.WASSER_K and (self.gleich or an or not self.heizt)   # heizt der gedachte gerade allein, macht er seinen Lauf zu Ende
        if self.tot >= TOT_N:   # aus ist es in beiden Haeusern
            e, self.heizt = e_ist, False
        elif self.gleich:   # ohne die App dasselbe: es gilt der gemessene Strom
            e, self.heizt = e_ist, an
        elif an and not self.app and not sperren:
            e = max(0.0, min(self.kw * 0.25, ((self.ziel[i] - T) * C + z) / WW.cop_bei(d, T)))
            self.heizt = e > 0.0
        else:
            e, _t, self.heizt = WW.schritt(dict(D, hoch_c=d['eigen_c']) if sperren and stellt else D, T, self.heizt, 1 if sperren else 2 if u == 2 and self.app and d['hygiene'] else 0, 0.25, z)
        self.weg += (e * WW.cop_bei(d, T) - e_ist * WW.cop_bei(d, Tr) - d['ua'] * self.weg * 0.25) / C
        self.weg = max(5.0 - Tr, min(95.0 - Tr, self.weg))
        self.t = t1
        return e - e_ist

    def ende(self):
        return dict(super().ende(), app=self.app, gleich=self.gleich, tot=self.tot, enden=self.enden)


def wasser_tag(Z, L, G, P, stand, lang=()):
    """Ein Tag: Z aus nutzen.ordnen, L: wasser(), G: mitapp.geraete_lesen, P: wasser_plaene, stand: {Geraet: Wasser.ende()} vom Vortag, lang: die Tage davor (nur zum Messen der Leistung)
    -> ({'mehr', 'steht', 'vor'} fuer nutzen._Wasser, {Geraet: ende()}, {Geraete, die die App an diesem Tag gestellt hat}, [[Name, so warm haelt es sein eigener Regler, ab da heizt er wieder, 'eigen' | 'aus' er
    heizt nie von selbst | 'sperren' Boiler hinter einem Schalter]])"""
    t0 = [dt.datetime.fromisoformat(z['viertel']).timestamp() for z in Z]
    out, neu, an, regel = {'mehr': [0.0] * len(Z), 'steht': [0.0] * len(Z), 'vor': 0.0}, {}, set(), []
    for d in L:
        i = str(d['id'])
        reihe = lambda T, g=G.get(i, {}): [g.get(z['viertel'], (None, None)) for z in T]
        w, k = Wasser(d, reihe(Z), stand.get(i), [reihe(x) for x in lang]), 0
        out['vor'] += w.kwh()
        lief = 'weg' in stand.get(i, {})
        try:
            w.gilt = WW.einsetzen(d, {})
        except ValueError:   # seine Wunschtemperatur haengt an einem Regler: die nennt erst ein Mitschnitt
            pass
        for n, t in enumerate(t0):
            m = t + V / 2.0
            while k + 1 < len(P) and P[k + 1][0] <= m:
                k += 1
            da = P and P[k][0] <= m < P[k][0] + MA.PLAN_ALT_S and P[k][2].get(i)
            s, u, d_ = da or (False, (None, None), None)
            if s and d_ and w.da(n):
                lief = True
                an.add(i)
            w.gilt = d_ or w.gilt
            if lief and w.gilt:   # davor ist nichts zu denken: beide Haeuser sind dasselbe
                out['mehr'][n] += w.viertel(n, s, (u[0] if m < P[k][1] else u[1]) if da else None, w.gilt)
            out['steht'][n] += w.kwh()
        if lief or i in stand:
            ohne = 0 if i in an else int(stand.get(i, {}).get('ohne') or 0) + 1   # Tage, an denen die App es nicht mehr stellte
            neu[i] = dict(w.ende(), ohne=ohne) if lief and (i in an or ohne < WASSER_ENDE_TAGE and abs(w.weg) > WASSER_ENDE_K) else {'enden': w.enden}
        if lief and w.gilt:
            x = w.gilt if d['weg'] == 'sperren' else w.regel(w.gilt)
            regel.append([str(d['name']), round(x['eigen_c'], 1), round(x['eigen_c'] - x['eigen_k'], 1), d.get('art_', 'eigen')])
    return {k: [round(x, 5) for x in v] if isinstance(v, list) else round(v, 5) for k, v in out.items()}, neu, an, regel


# ---------------- der Lauf ----------------
def lesen(pf):
    try:
        with open(pf, encoding='utf-8') as f:
            S = json.load(f)
        A, W = S.get('stand'), S.get('wasser_stand') or {}
        zahl = lambda v: NZ._z(v) is not None
        if W and not (isinstance(W.get('d'), str) and all(isinstance(x, dict) and all(zahl(v) for v in x.get('enden') or []) and all(zahl(x.get(k)) for k in ('weg', 't', 'tot', 'ohne') if k in x and (k != 't' or x[k] is not None)) for x in W['je'].values())):
            return {}
        return S if NZ.gestellt_heil(S) and S.get('rechnung') == RECHNUNG and isinstance(A, dict) and (not A or isinstance(A.get('d'), str) and NZ._z(A.get('weg')) is not None and isinstance(A.get('autos'), dict)
                                                                                                     and all(isinstance(x, dict) and all(NZ._z(v) is not None for v in x.values()) for x in A['autos'].values())) else {}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return {}


def zeiten(ordner, art='E'):
    """-> [(s seit 1970, Pfad)] der Mitschnitte E_* oder A_*, der aelteste zuerst. Der Name nennt die Ortszeit ohne Versatz: in der doppelten Stunde im Herbst gilt die Zeit der Datei."""
    out = []
    try:
        N = os.listdir(ordner)
    except OSError:
        return out
    for n in N:
        try:
            if not (n.startswith(art + '_') and n.endswith('.pkl.gz')):
                continue
            pf, t = os.path.join(ordner, n), dt.datetime.strptime(n[2:-7], '%Y%m%d_%H%M%S')
            a, b = t.timestamp(), t.replace(fold=1).timestamp()
            out.append((a if a == b else min((a, b), key=lambda x: abs(x - os.path.getmtime(pf))), pf))
        except (OSError, ValueError):
            continue
    return sorted(out)


def lauf(heim, heute, dinge, autos, nicht, boiler=(), jetzt=None, frist=float('inf'), uhr=time.monotonic, lesen_=MA.mitschnitt_lesen):
    """rechnet, was fehlt, und schreibt modell/gestellt.json -> (Laeufe, die zaehlen, Tage mit Autos). heute: date, dinge, autos, nicht: was_zaehlt(), boiler: wasser()"""
    pf, ordner, jetzt = os.path.join(heim, NZ.GESTELLT_REL), os.path.join(heim, MA.EINGANG_REL), time.time() if jetzt is None else jetzt
    S = lesen(pf)
    alt, alt_w = json.dumps(S, sort_keys=True), {k: S[k] for k in ('wasser', 'wasser_stand', 'wasser_regel', 'wasser_je') if k in S}
    if not S and not dinge and not autos and not boiler:   # dieses Haus hat nichts davon
        return 0, 0
    T = {d: Z for d, Z in NZ.ordnen(NZ.roh_lesen(os.path.join(heim, NZ.ROH_REL))).items() if d < heute.isoformat()}
    G, zeit = MA.geraete_lesen(os.path.join(heim, MA.GERAETE_REL)), lambda s: dt.datetime.fromisoformat(s).timestamp()
    ab = (heute - dt.timedelta(days=NZ.TAGE_MAX)).isoformat()
    S = {'fassung': FASSUNG, 'rechnung': RECHNUNG, 'seit': S.get('seit') or {}, 'laeufe': S.get('laeufe') or [], 'auto': {d: W for d, W in (S.get('auto') or {}).items() if d >= ab},
         'auto_an': [d for d in S.get('auto_an') or [] if d >= ab], 'auto_frei': {d: F for d, F in (S.get('auto_frei') or {}).items() if d >= ab}, 'stand': S.get('stand') or {},
         'zaehlt': [d['name'] for d in dinge] + (['auto'] if autos else []), 'nicht': nicht}
    if dinge:
        Q = {zeit(z['viertel']): (d, i) for d, Z in T.items() for i, z in enumerate(Z)}
        R = {d['id']: {zeit(v): x[0] for v, x in G.get('lauf:' + d['id'], {}).items()} for d in dinge}
        S['laeufe'] = laeufe(S['laeufe'], dinge, starts_lesen(os.path.join(heim, STARTS_REL)), R, Q, zeiten(ordner), jetzt, lesen_)
        ok = [x['um'][:10] for x in S['laeufe'] if 'teile' in x]
        if ok:
            S['seit'].setdefault('geraete', min(ok))
    if autos:
        M = zeiten(os.path.join(ordner, 'auto'), 'A')
        for d in sorted(T):
            if d in S['auto'] or d <= S['stand'].get('d', '') or not M or not T[d] or zeit(T[d][-1]['viertel']) + V < M[0][0]:
                continue
            if uhr() > frist:
                break
            R = {j[5:]: [G.get(j, {}).get(z['viertel'], (None, None))[0] for z in T[d]] for j in autos}
            a, b = zeit(T[d][0]['viertel']), zeit(T[d][-1]['viertel']) + V
            m = [x for x in M if a - MA.PLAN_ALT_S <= x[0] < b + MA.PLAN_ALT_S]
            if m and any(all(v is None for v in L) for L in R.values()) and (heute - dt.date.fromisoformat(d)).days <= WARTEN_TAGE:
                break   # der Strom der Autos kommt noch
            A, W, an, F = auto_tag(T[d], R, m, S['stand'].get('autos'), S['stand'].get('weg', 0.0), lambda p: lesen_(p))
            S['auto'][d], S['stand'] = W, {'d': d, 'autos': A.ende(), 'weg': W[-1]}
            if an:
                S['auto_an'].append(d)
            if F:
                S['auto_frei'][d] = F
            S['seit'].setdefault('auto', d)
    if boiler or alt_w:   # WASSER_GESTELLT_V1
        S.update(wasser={d: e for d, e in (alt_w.get('wasser') or {}).items() if d >= ab}, wasser_stand=alt_w.get('wasser_stand') or {}, wasser_regel=alt_w.get('wasser_regel') or [], wasser_je=alt_w.get('wasser_je') or {})
        M = zeiten(ordner) if boiler else []
        da = sorted(T)
        for n, d in enumerate(da):
            vor = S['wasser_stand']
            if d <= vor.get('d', '') or not M or not T[d] or zeit(T[d][-1]['viertel']) + V < M[0][0]:
                continue
            if uhr() > frist:
                break
            misst = lambda b, x: any(G.get(str(b['id']), {}).get(z['viertel'], (None, None))[0] is not None for z in T[x])
            heil = [misst(b, d) for b in boiler]
            if not (any(heil) and all(h or not any(misst(b, x) for x in da[max(0, n - WARTEN_TAGE):n]) for b, h in zip(boiler, heil))) and (heute - dt.date.fromisoformat(d)).days <= WARTEN_TAGE:
                break   # die Messung kommt noch
            a, b = zeit(T[d][0]['viertel']), zeit(T[d][-1]['viertel']) + V
            folgt = vor.get('d') == (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
            e, neu, an, regel = wasser_tag(T[d], boiler, G, wasser_plaene(boiler, [x for x in M if a - MA.PLAN_ALT_S <= x[0] < b + MA.PLAN_ALT_S], lesen_), {i: x if folgt else {'enden': x['enden']} for i, x in (vor.get('je') or {}).items()}, [T[x] for x in da[max(0, n - 14):n]])
            S['wasser_stand'] = {'d': d, 'je': neu}
            if an or e['vor'] or any('weg' in x for x in neu.values()):
                S['wasser'][d], S['wasser_regel'] = e, regel or S['wasser_regel']
                S['seit'].setdefault('wasser', d)
            for i in an:
                S['wasser_je'].setdefault(i, d)
        S['wasser_zaehlt'], S['wasser_wartet'] = ([str(b['name']) for b in boiler if (str(b['id']) in S['wasser_je']) == x] for x in (True, False))
    if json.dumps(S, sort_keys=True) != alt:
        MA._schreiben(pf, json.dumps(S))
    return sum(1 for x in S['laeufe'] if 'teile' in x), len(S['auto'])


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/gestellt_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'gestellt', name)


def main(heim, heute, anlage, frist=float('inf')):
    """aus mitapp.main. Wirft nie: eine Anzeige, der Lernkern laeuft ohne sie weiter"""
    try:
        B, fehlt = wasser(anlage)
        L, A, N = was_zaehlt(anlage)
        n, m = lauf(heim, heute, L, A, N + fehlt, B, frist=frist)
        return '%s Laeufe %d, Tage mit Autos %d' % (FASSUNG, n, m)
    except Exception as e:   # noqa: BLE001
        return '%s FEHLER: %s: %s' % (FASSUNG, type(e).__name__, str(e)[:200])


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv or '--selftest' in sys.argv else 2)
