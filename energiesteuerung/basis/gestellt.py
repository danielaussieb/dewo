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


def main(heim, heute, anlage, frist=float('inf')):
    """aus mitapp.main. Wirft nie: eine Anzeige, der Lernkern laeuft ohne sie weiter"""
    try:
        B, fehlt = wasser(anlage)
        L, A, N = was_zaehlt(anlage)
        n, m = lauf(heim, heute, L, A, N + fehlt, B, frist=frist)
        return '%s Laeufe %d, Tage mit Autos %d' % (FASSUNG, n, m)
    except Exception as e:   # noqa: BLE001
        return '%s FEHLER: %s: %s' % (FASSUNG, type(e).__name__, str(e)[:200])


def selbsttest():
    import tempfile
    os.environ['TZ'] = 'Europe/Berlin'; time.tzset()
    n = [0, 0]

    def ck(ok, was, x=''):
        n[0 if ok else 1] += 1
        print('  %s  %s %s' % ('ok  ' if ok else 'FEHL', was, '' if ok else x))
    B = lambda s: dt.datetime.fromisoformat(s).timestamp()
    t0 = B('2026-12-01T00:00:00+01:00')
    iso = lambda t: dt.datetime.fromtimestamp(t).astimezone().isoformat(timespec='seconds')
    # ---- G Haushaltsgeraete
    spuel = lambda q0, kwh=(0.2, 0.3, 0.05, 0.0, 0.25, 0.1): {t0 + V * q: (kwh[q - q0] if 0 <= q - q0 < len(kwh) else 0.0005) for q in range(96 * 3)}
    um, seit = t0 + V * 104, t0 + V * 90   # am 2.12. um 2:00 statt am 1.12. um 22:30
    D, g = lauf_teile(spuel(104), um, um, seit, 1e12)
    ck(g is None and abs(sum(D.values())) < 1e-9 and abs(D[um] + 0.2) < 1e-9 and abs(D[seit] - 0.2) < 1e-9 and abs(sum(v for t, v in D.items() if t < um) - 0.9) < 1e-9, 'G1 derselbe Lauf, nur frueher: kein Strom kommt dazu und keiner geht verloren', (g, D))
    D, g = lauf_teile(spuel(104), um, um, seit + 300.0, 1e12)
    ck(abs(sum(D.values())) < 1e-9 and abs(D[seit] - 0.2 * 2 / 3) < 1e-9 and abs(D[seit + V] - 0.2 / 3 - 0.3 * 2 / 3) < 1e-9, 'G2 auf die Minute verschoben, nicht auf Viertelstunden gerundet', D)
    D, g = lauf_teile(spuel(104, (0.2, 0.3, 0.0, 0.0, 0.0, 0.25)), um, um, seit, 1e12); ck(abs(D[seit + 5 * V] - 0.25) < 1e-9, 'G3 eine Pause von drei Viertelstunden gehoert zum Lauf', D)
    D, g = lauf_teile(spuel(104, (0.2, 0.3, 0.0, 0.0, 0.0, 0.0, 0.25)), um, um, seit, 1e12); ck(abs(sum(v for v in D.values() if v > 0) - 0.5) < 1e-9, 'G4 nach einer Stunde Ruhe ist er zu Ende', D)
    X = spuel(104); X[um + V] = None; ck(lauf_teile(X, um, um, seit, 1e12) == (None, 'messung'), 'G5 eine Luecke im Lauf: er zaehlt nicht')
    ck(lauf_teile({t: v for t, v in spuel(104).items() if t < um + V}, um, um, seit, 1e12) == (None, 'offen') and lauf_teile(spuel(200), um, um, seit, um + 4 * V) == (None, 'leer'), 'G6 noch nicht gemessen ist etwas anderes als nicht gelaufen')
    D, g = lauf_teile(spuel(104, (0.2,) * 40), um, um, t0, 1e12); ck(abs(sum(v for v in D.values() if v > 0) - 0.2 * LAUF_H * 4) < 1e-9, 'G7 ein Lauf hat ein Ende')
    D, g = lauf_teile(spuel(104, (0.2,) * 12), um, um, seit, um + 4 * V); ck(abs(sum(v for v in D.values() if v > 0) - 0.8) < 1e-9, 'G7b beim naechsten Start faengt der naechste Lauf an', D)
    ck(lauf_teile(spuel(110), um, um, seit, 1e12) == (None, 'leer') and lauf_teile(spuel(105), um, um, seit, 1e12)[1] is None and lauf_teile(spuel(110), um, um + 6 * V, seit, 1e12)[1] is None,
       'G16 beginnt er lange nach dem Befehl, hat ihn jemand anders gestartet; es zaehlt der letzte Befehl')
    ck(lauf_teile(spuel(101, (0.2,) * 12), um, um, seit, 1e12) == (None, 'leer'), 'G20 lief es schon vor dem Befehl, hat es jemand anders gestartet')
    td = tempfile.mkdtemp()
    try:
        ps = os.path.join(td, 's.csv')
        open(ps, 'w').write('start,quelle\n%s,sensor.a\n%s,sensor.a\nx,sensor.a\n2026-12-01T00:00:00,sensor.a\n%s,\n' % (iso(um), iso(um), iso(um)))
        ck(starts_lesen(ps) == {'sensor.a': [um]} and starts_lesen(ps + 'x') == {}, 'G8 Starts: jeder einmal, Unlesbares faellt weg', starts_lesen(ps))
    finally:
        import shutil
        shutil.rmtree(td)
    E_ = {0: {}, 1: {'_anm_stellweg': {'ding_s': {'seit': iso(seit)}}}, 2: {'_anm_stellweg': {'ding_s': {'seit': iso(um + 9000)}}}, 3: {'_anm_stellweg': None}}
    les = lambda pf: {'E': E_[pf]}
    M = [(seit - 60, 0), (um - 600, 1), (um + 300, 0)]
    ck(angemeldet(M, 'ding_s', um, les) == seit and angemeldet(M, 'ding_x', um, les) is None, 'G9 der letzte Plan vor dem Start weiss, seit wann es angemeldet war')
    ck(angemeldet([(um - 60, 0), (um + 300, 1)], 'ding_s', um, les) == seit and angemeldet([(um - 60, 3), (um - 9, 2), (um - 5, 'fehlt')], 'ding_s', um, les) is None, 'G10 war er schneller als der Plan, der naechste danach; eine Anmeldung nach dem Start ist eine andere')
    alt_ = {'_anm_stellweg': {'ding_s': {'seit': iso(um - 9000)}}}; E_.update({4: alt_, 5: {'_anm_stellweg': {'ding_s': {'seit': iso(um - 60)}}}})
    ck(angemeldet([(um - 900, 4), (um - 300, 0), (um + 300, 0)], 'ding_s', um, les) is None and angemeldet([(um - 300, 4), (um + 300, 5)], 'ding_s', um, les) == um - 60, 'G17 eine alte Anmeldung gehoert zum vorigen Lauf')
    ck([abgemeldet(M_, 'ding_s', um, um - 9000, les) for M_ in ([(um + 600, 4), (um + 1200, 'fehlt'), (um + 1800, 0), (um + 2400, 0)], [(um + 600, 4), (um + 1200, 0), (um + 1800, 4)], [(um + 600, 5)], [(um - 600, 0)])]
       == [um + 1800, float('inf'), um + 600, float('inf')], 'G18 er endet, wenn der Plan ihn nicht mehr kennt; ein Aussetzer beendet ihn nicht')
    ck(angemeldet([(um + 40 * 3600.0, 1)], 'ding_s', um + 40 * 3600.0, les) is None, 'G11 stand die Anmeldung laenger als anderthalb Tage, war es keine fuer diesen Lauf')
    Q = {t0 + V * q: ('2026-12-0%d' % (1 + q // 96), q % 96) for q in range(96 * 3)}
    ding = [{'id': 's', 'name': 'Spueler', 'sw': 'ding_s', 'messung': ['sensor.a']}]
    M = [(seit + 60, 1)]
    L = laeufe([], ding, {'sensor.a': [um - 130, um]}, {'s': spuel(104)}, Q, M, um + 86400, les)
    ck(len(L) == 1 and L[0]['starts'] == [iso(um - 130), iso(um)] and set(L[0]['teile']) == {'2026-12-01', '2026-12-02'} and abs(sum(v for x in L[0]['teile'].values() for v in x.values())) < 1e-4 and L[0]['seit'] == iso(seit),
       'G12 zwei Startbefehle fuer dieselbe Anmeldung sind ein Lauf', L)
    zw = {**spuel(104), **{t: v for t, v in spuel(112).items() if v > 0.01}}; L2 = laeufe([], ding, {'sensor.a': [um]}, {'s': zw}, Q, [(seit + 60, 1), (um + 300, 1), (um + 6 * V + 60, 0)], um + 86400, les)
    ck(abs(sum(v for x in L2[0]['teile'].values() for v in x.values() if v > 0) - 0.9) < 1e-4, 'G19 die zweite Ladung, die jemand gleich danach von Hand startet, zaehlt nicht mit', L2)
    ck(laeufe(L, ding, {'sensor.a': [um - 130, um]}, {}, {}, [], um + 86400, les) == L, 'G13 was gerechnet ist, steht fest, auch wenn die Mitschnitte laengst weg sind')
    ck(laeufe([], ding, {'sensor.a': [um]}, {'s': {}}, Q, M, um + 86400, les) == [] and laeufe([], ding, {'sensor.a': [um]}, {'s': {}}, Q, M, um + 9 * 86400, les)[0]['grund'] == 'messung', 'G14 erst warten, dann sagen, dass die Messung fehlt')
    ck(laeufe([], ding, {'sensor.a': [um]}, {'s': spuel(104)}, Q, [], um + 86400, les)[0]['grund'] == 'anmeldung', 'G15 ohne Anmeldung kein Vergleich')
    # ---- A Autos
    tz = lambda q: iso(t0 + V * q)
    preis = lambda q: 20.0 if q % 96 < 16 else 40.0 if 68 <= q % 96 < 84 else 30.0
    zeile = lambda q, v=0.0, sonne=0.0, last=0.1: dict(viertel=tz(q), preis_ct=preis(q), verg_ct=8.0, bezug=max(0.0, last + v - sonne), einsp=max(0.0, sonne - last - v), laden=0.0, entladen=0.0, soc=None, stellt='')

    def evcc(soc, q, **k):
        lp = dict(dict(title='Platz', connected=True, vehicleName='db:1', vehicleSoc=soc, effectiveLimitSoc=80, mode='pv', smartCostLimit=None, effectiveMaxCurrent=16, effectiveMinCurrent=6, phasesActive=3, phasesConfigured=3, alwaysCharge='off'), **{a: b for a, b in k.items() if a not in ('minSoc', 'mensch')})
        return {'evcc': {'loadpoints': [lp], 'vehicles': {'db:1': {'capacity': 50.0, 'minSoc': k.get('minSoc', 0)}}, 'smartCostAvailable': True, 'tariffGrid': preis(q) / 100.0,
                         'forecast': {'grid': [[t0 + V * j, t0 + V * j + V, preis(j) / 100.0] for j in range(q, q + 96)]}}, 'mensch': {'1': k.get('mensch')}}

    def welt(tage, laedt, sonne=lambda q: 0.0, da=lambda q: True, soc0=40.0, stand=None, ab=0, **k):
        """laedt(q) -> kWh; k: evccs Felder, fest oder als Funktion der Viertelstunde -> [(Autos, W, gewirkt)] je Tag"""
        soc, S, out, weg = soc0, {}, [], 0.0
        for q in range(ab, ab + 96 * tage):
            if da(q):
                S[q] = evcc(soc, q, **{a: b(q) if callable(b) else b for a, b in k.items()})
            soc = min(100.0, soc + laedt(q) * MA.EFF_AUTO * 2.0)
        for d in range(tage):
            r_ = range(ab + d * 96, ab + d * 96 + 96)
            Z = [zeile(q, laedt(q), sonne(q)) for q in r_]
            A, W, an, f_ = auto_tag(Z, {'Platz': [laedt(q) for q in r_]}, [(t0 + V * q + 1.0, q) for q in sorted(S) if r_[0] - 1 <= q <= r_[-1] + 1], stand, weg, S.get)
            stand, weg = A.ende(), W[-1]
            out.append((A, W, an, f_))
        return out
    unser = lambda q: 0.25 if q % 96 < 16 or q % 96 >= 95 else None
    vier = lambda q: 2.0 if q in (4, 5, 6, 7) else 0.0
    r_ = welt(1, vier, smartCostLimit=unser)[0]
    ck(r_[2] and abs(r_[1][-1] + 8.0) < 1e-6 and abs(r_[0].fehlt['db:1'] - 8.0 * MA.EFF_AUTO) < 1e-3 and r_[1][3] == 0.0, 'A1 nur unsere Grenze liess es laden: ohne sie fehlen ihm diese 8 kWh', r_[1][-1])
    ck(not welt(1, vier, smartCostLimit=unser, mensch=0.25)[0][2] and welt(1, vier, smartCostLimit=0.25, mensch=0.25)[0][1][-1] == 0.0, 'A2 Gegenprobe: haette die Grenze des Menschen auch laden lassen, bringt unsere nichts')
    ck(welt(1, vier, smartCostLimit=None)[0][1][-1] == 0.0 and welt(1, vier, smartCostLimit=unser, mode='now')[0][1][-1] == 0.0, 'A3 ohne unsere Grenze oder im Modus Schnell laedt das gedachte wie das echte')
    r_ = welt(1, vier, smartCostLimit=unser, minSoc=90, effectiveLimitSoc=95)[0]; ck(abs(r_[1][-1]) < 1e-6, 'A4 unter seinem Mindeststand haette es ohnehin geladen', r_[1][-1])
    r_ = welt(2, vier, smartCostLimit=unser, minSoc=lambda q: 0 if q < 96 else 50, soc0=40.0)[1]; ck(abs(r_[1][-1] + 8.0 - 10.0 / 2.0 / MA.EFF_AUTO) < 0.01, 'A5 steigt der Mindeststand, holt nur das leerere Auto nach, bis dorthin', r_[1][-1])
    mittag = lambda q: 1.6 if q in range(44, 56) else 0.0
    r_ = welt(1, vier, sonne=mittag, smartCostLimit=unser)[0]; ck(abs(r_[1][-1]) < 1e-3 and r_[1][43] < -7.9, 'A6 scheint die Sonne, laedt das leerere Auto mit dem, was sonst eingespeist wurde', (r_[1][43], r_[1][-1]))
    r_ = welt(1, vier, sonne=lambda q: 0.6 if q in range(44, 56) else 0.0, smartCostLimit=unser)[0]; ck(abs(r_[1][-1] + 8.0) < 1e-3, 'A7 zu wenig Sonne fuer die Mindestleistung: es laedt nicht', r_[1][-1])
    r_ = welt(1, vier, smartCostLimit=unser, alwaysCharge='on')[0]; ck(-6.0 < r_[1][7] < -3.5 and abs(r_[1][-1]) < 1e-3, "A8 mit 'Immer laden' holt es mit der Mindestleistung nach", (r_[1][7], r_[1][-1]))
    r_ = welt(2, vier, smartCostLimit=unser, effectivePlanSoc=60, effectivePlanTime=tz(96 + 28), effectiveLimitSoc=lambda q: 80)
    ck(abs(r_[1][1][-1]) < 0.3 and r_[0][1][-1] < -7.9, 'A9 mit einem Ladeplan holt es bis zu seinem Ziel nach', (r_[0][1][-1], r_[1][1][-1]))
    spaet = [q for q in range(1, 192) if abs(sum((r_[0][1] + r_[1][1])[q - k] * (-1) ** k for k in (0, 1))) > 0.01 and q > 8]
    ck(spaet and all(preis(q) == 20.0 for q in spaet), 'A10 und zwar in den billigsten Viertelstunden bis dahin', [(q, preis(q)) for q in spaet][:9])
    r_ = welt(1, vier, smartCostLimit=unser, da=lambda q: q < 12)[0]; ck(abs(r_[1][-1] + 8.0) < 1e-3, 'A11 faehrt es weg, bleibt der Unterschied stehen', r_[1][-1])
    a = welt(1, vier, smartCostLimit=unser, da=lambda q: q < 12)[0][0].ende()
    ck(welt(1, lambda q: 0.0, ab=96, soc0=95.0, stand=a)[0][0].ende()['fehlt'] == {} and welt(1, lambda q: 0.0, ab=96, soc0=30.0, stand=a)[0][0].ende()['fehlt'] != {}, 'A12 kommt es voller zurueck, hat es unterwegs geladen: dann fehlt dem gedachten nichts mehr')
    r_ = welt(1, lambda q: 0.0, ab=96, soc0=4.0, stand=a)[0]; ck(r_[0].fehlt['db:1'] <= 2.0 + 1e-9 and abs(r_[1][-1] - 4.8 / MA.EFF_AUTO) < 1e-3 and r_[3] == {'0': r_[1][-1]}, 'A13 leerer als leer geht nicht: was ihm nicht mehr fehlen kann, hat niemand geladen', r_[3])
    r_ = welt(1, lambda q: 0.0, ab=96, soc0=95.0, stand=a)[0]; ck(abs(r_[3].get('0', 0.0) - 8.0) < 1e-3, 'A12b so viel ist damit aus der Rechnung', r_[3])
    r_ = welt(1, vier, smartCostLimit=unser, vehicleName='')[0]; ck(r_[1][-1] == 0.0 and not r_[2], 'A14 ein Auto, das evcc nicht kennt, stellt die App nicht')
    ck(welt(1, vier, smartCostLimit=unser, mode='off')[0][1][-1] == 0.0, 'A15 im Modus Aus gilt keine Grenze')
    r_ = [welt(1, lambda q: 0.0, ab=96, soc0=50.0, stand=a, **k)[0][1][-1] for k in (dict(mode='off', minSoc=60), dict(smartCostLimit=0.25, mensch=0.25), dict(mode='now'), {})]
    ck(r_[0] == 0.0 and abs(r_[1] - 8.0) < 0.01 and abs(r_[2] - 8.0) < 0.01 and r_[3] == 0.0, 'A17 am Tag danach holt es nach, wenn die Grenze des Menschen oder Schnell es laden laesst, sonst nicht', r_)
    r_ = welt(1, lambda q: 0.5 if q == 140 else 0.0, ab=96, soc0=50.0, stand=a)[0]; ck(r_[1][-1] == 0.0, 'A18 was das echte aus eigenem Grund laedt, laedt das gedachte mindestens auch', r_[1][-1])
    halb = auto_tag([zeile(q, 1.0 if q == 4 else 0.0) for q in range(96)], {'Platz': [1.0 if q == 4 else 0.0 for q in range(96)]}, [(t0 + V * 4 - 60, 0), (t0 + V * 4 + 420, 1), (t0 + V * 5 + 420, 2)], None, 0.0,
                    {0: evcc(40, 4), 1: evcc(40, 4), 2: evcc(42, 5, smartCostLimit=0.25)}.get)
    ck(abs(halb[1][-1] + 1.0) < 1e-6, 'A16 kam unsere Grenze mitten in der Viertelstunde, gehoert der ganze Strom dieser Viertelstunde ihr', halb[1][-1])
    # zwei Autos, 8 kWh Vorsprung jedes, und Sonne fuer eines
    zwei = dict(evcc(56.0, 40)); lp_ = zwei['evcc']['loadpoints'][0]; zwei['evcc']['loadpoints'] = [lp_, dict(lp_, title='Hof', vehicleName='db:2')]; zwei['evcc']['vehicles']['db:2'] = zwei['evcc']['vehicles']['db:1']
    A, W, an, f_ = auto_tag([zeile(q, 0.0, 1.7 if 40 <= q < 44 else 0.0) for q in range(96)], {'Platz': [0.0] * 96, 'Hof': [0.0] * 96}, [(t0 + V * q + 1.0, 0) for q in range(96)], {'fehlt': {'db:1': 6.8, 'db:2': 6.8}}, -16.0, lambda _p: zwei)
    ck(abs(W[-1] + 16.0 - 4 * 1.6) < 0.01, 'A19 dieselbe Sonne laedt nur ein Auto', W[-1] + 16.0)
    # ---- L der Lauf
    H = tempfile.mkdtemp()
    try:
        import gzip
        import pickle
        os.makedirs(os.path.join(H, 'modell')); os.makedirs(os.path.join(H, MA.EINGANG_REL, 'auto'))
        sp = spuel(104)
        with open(os.path.join(H, NZ.ROH_REL), 'w', newline='') as f:
            w = csv.DictWriter(f, NZ.KOPF_ROH); w.writeheader(); w.writerows(dict(dict.fromkeys(NZ.KOPF_ROH, ''), **{k: '' if v is None else v for k, v in zeile(q, vier(q) + sp[t0 + V * q]).items()}) for q in range(96 * 3))
        with open(os.path.join(H, MA.GERAETE_REL), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(MA.KOPF_GERAETE)
            for q in range(96 * 3):
                w.writerow([tz(q), 'lauf:s', sp[t0 + V * q], '']); w.writerow([tz(q), 'auto:Platz', vier(q), ''])
        open(os.path.join(H, STARTS_REL), 'w').write('start,quelle\n%s,sensor.a\n' % iso(um))
        name = lambda t: dt.datetime.fromtimestamp(t).strftime('%Y%m%d_%H%M%S')

        def packe(pf, x):
            with gzip.open(os.path.join(H, MA.EINGANG_REL, pf), 'wb') as f:
                pickle.dump(x, f)
        packe('E_%s.pkl.gz' % name(um - 300), {'E': {'_anm_stellweg': {'ding_s': {'seit': iso(seit)}}}, 'jetzt': None})
        for q in range(96 * 3):
            packe('auto/A_%s.pkl.gz' % name(t0 + V * q + 1), evcc(40.0 + 3.4 * max(0, min(4, q - 4)), q, smartCostLimit=unser(q)))
        tag = lambda k: dt.date(2026, 12, 1) + dt.timedelta(days=k)
        les = lambda pf: MA._Leser(gzip.open(pf)).load()
        dabei = (ding, {'auto:Platz': 'sensor.w'}, [['Bad', 'heizung']])
        e = lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les)
        X = NZ.gestellt_lesen(os.path.join(H, NZ.GESTELLT_REL))
        ck(e == (1, 3) and X['auto_an'] == ['2026-12-01'] and X['seit'] == {'geraete': '2026-12-02', 'auto': '2026-12-01'} and X['zaehlt'] == ['Spueler', 'auto'] and X['nicht'] == [['Bad', 'heizung']], 'L1 ein Haus mit beidem', (e, {k: v for k, v in X.items() if k != 'auto'}))
        vor = open(os.path.join(H, NZ.GESTELLT_REL)).read()
        ck(lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les) == (1, 3) and open(os.path.join(H, NZ.GESTELLT_REL)).read() == vor, 'L2 ein zweiter Lauf aendert nichts')
        spaet = json.loads(vor); spaet['auto'].pop('2026-12-01'); open(os.path.join(H, NZ.GESTELLT_REL), 'w').write(json.dumps(spaet)); lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les)
        ck(lesen(os.path.join(H, NZ.GESTELLT_REL))['auto'] == spaet['auto'], 'L2b kommt ein alter Tag nach, wird die Reihe nicht rueckwaerts gerechnet')
        os.remove(os.path.join(H, NZ.GESTELLT_REL))
        for k in (1, 2, 3):
            lauf(H, tag(k), *dabei, jetzt=t0 + k * 86400, lesen_=les)
        Y = NZ.gestellt_lesen(os.path.join(H, NZ.GESTELLT_REL)); ck(Y == X, 'L3 Tag fuer Tag kommt dasselbe heraus wie auf einmal', (Y['stand'], X['stand']))
        a = NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3))
        soll = sum(sp[um + V * k] * (preis(90 + k) - preis(104 + k)) for k in range(6)) / 100.0
        ck(abs(a['summe']['geraete'] - soll) < 0.011 and a['summe']['auto'] == 0.0 and [x['name'] for t in a['tage'] for x in t['laeufe']] == ['Spueler'] and a['tage'][1]['teile']['geraete'] == a['summe']['geraete'],
           'L4 auf der Seite steht, was der Lauf gebracht hat, und das Auto noch nicht: sein Strom fehlt dem gedachten ja noch', (a['summe'], soll, a['tage']))
        ck(a['gestellt'] == {'zaehlt': ['Spueler', 'auto'], 'nicht': [['Bad', 'heizung']], 'seit': {'geraete': '2026-12-02', 'auto': '2026-12-01'}}, 'L5 und was mitzaehlt', a['gestellt'])
        NZ.GESTELLT = False; r_ = NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3)); NZ.GESTELLT = True; ck(r_['summe']['geraete'] is None and r_['summe']['auto'] is None, 'L5b Rueckweg: ausgeschaltet zaehlt beides nicht', r_['summe'])
        os.remove(os.path.join(H, NZ.GESTELLT_REL))
        ck(lauf(H, tag(3), [], {}, [], jetzt=t0 + 3 * 86400) == (0, 0) and not os.path.exists(os.path.join(H, NZ.GESTELLT_REL)), 'L6 ein Haus ohne beides bekommt keine Datei')
        open(os.path.join(H, NZ.GESTELLT_REL), 'w').write('{"fassung": "GESTELLT_V1", "laeufe": 3}')
        ck(lesen(os.path.join(H, NZ.GESTELLT_REL)) == {} and NZ.gestellt_lesen(os.path.join(H, NZ.GESTELLT_REL)) == {} and lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les) == (1, 3), 'L7 eine kaputte Datei wird neu gerechnet')
        gut = json.load(open(os.path.join(H, NZ.GESTELLT_REL))); boese = []
        for aendern in (lambda S: S['laeufe'][0].pop('um'), lambda S: S['laeufe'][0].pop('name'), lambda S: S['laeufe'][0].update(seit='gestern'), lambda S: S['laeufe'][0].update(seit='2026-12-01T22:30:00'), lambda S: S['laeufe'].append(3),
                        lambda S: S['laeufe'][0]['teile'].update(x={}), lambda S: S['auto_an'].append([]), lambda S: S['auto'].update({'2026-12-01': ['x']}), lambda S: S['auto'].update({'2026-12-01': [float('inf')]}), lambda S: S['auto_frei'].update({'2026-12-01': 5}),
                        lambda S: S['seit'].update(auto=7), lambda S: S.update(nicht=[3]), lambda S: S.pop('auto_an')):
            S_ = json.loads(json.dumps(gut)); aendern(S_); open(os.path.join(H, NZ.GESTELLT_REL), 'w').write(json.dumps(S_)); r_ = NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3))
            boese.append(lesen(os.path.join(H, NZ.GESTELLT_REL)) == {} and len(r_['tage']) == 3 and r_['summe']['geraete'] is None)
        ck(all(boese) and lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les) == (1, 3) and json.load(open(os.path.join(H, NZ.GESTELLT_REL))) == gut, 'L8 falsche Felder darin: die Karte steht ohne sie da, der naechste Lauf rechnet sie neu', boese)
        open(os.path.join(H, NZ.GESTELLT_REL), 'w').write('[' * 200000); ck(lesen(os.path.join(H, NZ.GESTELLT_REL)) == {} and NZ.gestellt_lesen(os.path.join(H, NZ.GESTELLT_REL)) == {}, 'L9 auch eine, an der das Lesen scheitert')
        json.dump(gut, open(os.path.join(H, NZ.GESTELLT_REL), 'w')); heil, NZ._anders = NZ._anders, lambda *_a: 1 / 0
        try:
            r_ = NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3))
        finally:
            NZ._anders = heil
        ck(len(r_['tage']) == 3 and r_['summe']['geraete'] is None and r_['gestellt'] is None, 'L10 scheitert die Rechnung an ihr, steht der Rest der Karte trotzdem da', r_['gestellt'])
        os.remove(os.path.join(H, NZ.GESTELLT_REL)); heil, globals()['auto_tag'] = auto_tag, lambda *a_: auto_heil(*a_)[:3] + ({'7': 1.5},)
        auto_heil = heil
        try:
            lauf(H, tag(3), *dabei, jetzt=t0 + 3 * 86400, lesen_=les)
        finally:
            globals()['auto_tag'] = heil
        ck(NZ.gestellt_lesen(os.path.join(H, NZ.GESTELLT_REL))['auto_frei'] == {'2026-12-0%d' % k: {'7': 1.5} for k in (1, 2, 3)}, 'L11 was unterwegs geladen wurde, steht in der Datei')
    finally:
        shutil.rmtree(H)
    # ---- Z was zaehlt
    import types
    dinge = [{'id': 's', 'rollen': {'w': 'sensor.a'}, 'geraet': {'name': 'Spueler', 'stellweg': 'ding_s', 'ziel': {'art': 'einmal'}, 'leistung': {'messung': 'sensor.b'}}}, {'id': 't', 'geraet': {'name': 'Trockner', 'ziel': {'art': 'einmal'}}},
             {'id': 'b', 'geraet': {'name': 'Bad', 'ziel': {'art': 'temperatur_halten'}}}, {'id': 'k', 'geraet': {'name': 'Kurve', 'ziel': {'art': 'sollwert'}}}, {'id': 'w', 'platz': 'waermepumpe', 'geraet': {'name': 'WP', 'ziel': {'art': 'speicher'}}},
             {'id': 'nur', 'geraet': {'name': 'Nur gezeigt', 'ziel': {'art': 'einmal'}}}, {'id': 'l', 'geraet': {'name': 'Luefter', 'ziel': {'art': 'waerme_verschieben'}}}, {'id': 'x'}, {'id': 'hs', 'platz': 'heizstab', 'text': 'Heizstab'},
             {'id': 'nur2', 'geraet': {'name': 'Boiler', 'vorlage': 'elektroboiler', 'stellweg': 'ding_nur', 'ziel': {'art': 'speicher'}}}]
    AN = types.SimpleNamespace(dinge=lambda: dinge, geraet=lambda i: next(d for d in dinge if d['id'] == i)['geraet'], hat_platz=lambda p: p == 'zusatzakku', stellweg=lambda n_: {'steller': 'niemand' if n_ == 'ding_nur' else 'eigen'})
    r_ = was_zaehlt(AN, ({}, None))
    ck([x['name'] for x in r_[0]] == ['Spueler'] and r_[0][0]['messung'] == ['sensor.a', 'sensor.b'] and r_[2] == [['Trockner', 'strom'], ['Bad', 'heizung'], ['Luefter', 'geraet'], ['Heizstab', 'selbst'], ['Boiler', 'selbst'], ['Zusatzakku', 'geraet']],
       'Z1 nur, was die App hier stellt; der Rest mit Grund, was sie nur zeigt gar nicht, ausser elektrischem Warmwasser', r_)
    ck(was_zaehlt(AN, ({}, 'strom'))[2][-1] == ['auto', 'strom'] and was_zaehlt(AN, ({'auto:': 'sensor.w'}, None))[1] == {'auto:': 'sensor.w'}, 'Z2 Autos mit und ohne Messung')
    ck(main('/gibt/es/nicht', dt.date(2026, 12, 1), None).startswith('GESTELLT_V1 FEHLER'), 'Z3 ein Fehler haelt den Lernkern nicht auf')
    _wasser_test(ck, tag)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


def _wasser_test(ck, tag):
    """WASSER_GESTELLT_V1: dasselbe Haus zweimal, einmal stellt die App, einmal nicht; aus der Aufzeichnung des ersten muss das zweite herauskommen"""
    import shutil
    import tempfile
    d = {'id': 'w', 'name': 'Warmwasser', 'stellweg': 'ding_w', 'weg': 'heben', 'kw': 0.6, 'kw_alle': 0.6, 'cop': 3.0, 'liter': 300.0, 'c_k': 300 * WW.KWH_JE_L_K, 'ua': 0.0019, 'fuehler': 'sensor.t', 'messung': ['sensor.w'], 'hoch': 60.0, 'hoch_c': 60.0,
         'eigen_c': 50.0, 'eigen_k': 5.0, 'hygiene': {'c': 60.0, 'halten_min': 30.0, 'alle_tage': 7.0}}
    echt = {'eigen_c': 53.0}   # sein Regler steht anders als angegeben
    b = dict(d, art_='sperren', weg='sperren', kw=2.0, kw_alle=2.0, cop=1.0, hoch=62.0, hoch_c=62.0, hygiene=None)
    zapf = lambda h: 2.0 if h in (6.0, 18.0) else 0.05   # kWh je Viertelstunde

    def haus(d, u, tage=3, T=52.0, hand=lambda i: False, ruhe=0.0, eigen=None):
        """u(i): was die App auftrug -> [(kWh, Grad)] je Viertelstunde"""
        R, an, D, dreht = [], False, dict(d, **(eigen or {})), False
        for i in range(tage * 96):
            z = zapf((i % 96) / 4.0)
            dreht = hand(i) and (dreht or not i or not hand(i - 1)) and T < 58.0
            x = 1 if dreht else u(i)
            e, T, an = WW.schritt(dict(D, hoch_c=58.0) if dreht else D, T, an, x, 0.25, z)
            R.append((e + ruhe, T))
        return R
    def Z_(k):
        t = dt.datetime.combine(tag(k), dt.time(0)).astimezone()
        return [{'viertel': (t + dt.timedelta(minutes=15 * i)).isoformat(timespec='minutes')} for i in range(96)]
    def rechne(d, R, u, stellt=lambda i: True, stand=None, tage=3):
        """-> (kWh mehr ohne die App, [Tag], Stand am Ende, Regel)"""
        S, L, G, regel = stand or {}, [], {'w': {}}, []
        for k in range(tage):
            G['w'].update((z['viertel'], (round(e, 4), round(T, 1))) for z, (e, T) in zip(Z_(k), R[96 * k:]))
        for k in range(tage):
            t0 = dt.datetime.fromisoformat(Z_(k)[0]['viertel']).timestamp()
            P = [(t0 + V * i, t0 + V * (i + 1), {'w': (stellt(96 * k + i), (u(96 * k + i),) * 2, d)}) for i in range(96)]
            e, S, _an, regel = wasser_tag(Z_(k), [d], G, P, S)
            L.append(e)
        return sum(sum(e['mehr']) for e in L), L, S, regel
    kwh = lambda R: sum(e for e, _T in R)
    mittags, nie = lambda i: 1 if 48 <= i % 96 < 60 else 0, lambda i: 0
    mit, ohne = haus(d, mittags), haus(d, nie)
    m, L, S, regel = rechne(d, mit, mittags)
    ck(abs(kwh(ohne) - kwh(mit)) > 0.3 and abs(m - (kwh(ohne) - kwh(mit))) < 0.25 and abs(S['w']['weg'] - (ohne[-1][1] - mit[-1][1])) < 0.8 and max(S['w']['enden']) < 51.5, 'W1 mittags hoeher geheizt: das Haus ohne die App kommt heraus', (m, kwh(ohne) - kwh(mit), S, ohne[-1], mit[-1]))
    ck(all(abs(x['steht'][-1] - y['vor']) < 1e-4 for x, y in zip(L, L[1:])) and L[0]['vor'] == 0.0 and regel == [['Warmwasser', 50.0, 45.0, 'eigen']], 'W2 ein Tag schliesst an den anderen an, und die Regel steht dabei', regel)
    hand = lambda i: 40 <= i % 96 < 60
    ck(abs(rechne(d, haus(d, nie, hand=hand), nie)[0]) < 1e-6 and kwh(haus(d, nie, hand=hand)) > kwh(ohne) + 0.3, 'W3 was jemand von Hand heizt, haette er ohne die App auch geheizt')
    leg = lambda i: 2 if 130 <= i < 170 else 0
    ck(abs(rechne(d, haus(d, leg), leg)[0]) < 0.12, 'W4 der Lauf gegen Legionellen zaehlt auf beiden Seiten', rechne(d, haus(d, leg), leg)[0])
    m0, L0, S0, _r = rechne(d, mit, mittags, stellt=lambda i: False)
    ck(m0 == 0.0 and not any(L0[0]['steht']) and all('weg' not in x for x in S0.values()), 'W5 solange die App es nur zeigt, ist nichts zu denken', (m0, S0))
    m1 = rechne(d, haus(d, mittags, ruhe=0.002), mittags)[0]
    x = rechne(d, haus(d, mittags, ruhe=0.002), mittags)[1]
    ck(abs(m1 - m) < 0.05 and not any(1e-9 < abs(v) < 0.0021 for e in x for v in e['mehr']), 'W6 was es im Stehen braucht, spart niemand', (m, m1))
    nachts = lambda i: 1 if i % 96 < 24 else 0
    bm, bo, frueher = haus(b, nachts, T=60.0), haus(dict(b, hoch_c=50.0), lambda i: 1, T=60.0), haus(b, lambda i: 1, T=60.0)   # ohne die App stuende sein Regler noch auf 50 Grad
    x = rechne(b, bm, nachts)
    netto = lambda m, L: m - L[-1]['steht'][-1]   # ohne das, was am Ende noch im Wasser steht
    wahr = kwh(bo) - kwh(bm) - (bo[-1][1] - bm[-1][1]) * b['c_k']
    ck(abs(netto(*x[:2]) - wahr) < 0.12 and abs(wahr) > 0.3 and x[3] == [['Warmwasser', 50.0, 45.0, 'sperren']], 'W7 Boiler: verglichen wird mit dem Regler, wie er vor der App stand', (netto(*x[:2]), wahr, x[3]))
    x = rechne(b, frueher, lambda i: 1); wahr = kwh(bo) - kwh(frueher) - (bo[-1][1] - frueher[-1][1]) * b['c_k']
    ck(abs(netto(*x[:2]) - wahr) < 0.12 and wahr < -0.3, 'W8 ein durchgehend frei gegebener kostet mehr als vorher: er steht hoeher', (netto(*x[:2]), wahr))
    ck(rechne(dict(d, art_='aus'), haus(d, mittags, eigen=echt), mittags, stand={'w': {'enden': [53.0] * 9}})[3] == [['Warmwasser', 50.0, 45.0, 'aus']], 'W8 wer nie von selbst heizt, hat keinen Regler, den man messen koennte')
    x = rechne(d, haus(d, mittags, eigen=echt), mittags, stand={'w': {'enden': [53.0, 52.9, 53.1]}})
    ck(x[3] == [['Warmwasser', 53.0, 48.0, 'eigen']] and abs(x[0] - kwh(haus(d, nie, eigen=echt)) + kwh(haus(d, mittags, eigen=echt))) < 0.3, 'W9 gemessen geht vor Angabe', (x[0], x[3]))
    ck(rechne(d, mit, mittags, stand={'w': {'enden': [69.0] * 9}}, tage=1)[3] == regel, 'W10 aber nur, wenn es zur Angabe passt')
    aus = lambda i: i < 60
    x = rechne(d, haus(d, lambda i: mittags(i) if aus(i) else 0, tage=3), lambda i: mittags(i) if aus(i) else 0, stellt=aus)
    ck(max(x[1][0]['mehr'][60:]) > 0.05 and 'weg' not in x[2]['w'], 'W11 stellt sie es nicht mehr, laeuft es aus, bis beide gleich warm sind', (x[2], x[1][0]['mehr'][60:]))
    w = Wasser(d, [(0.0, 46.0)] * 12, {'weg': -3.0, 't': 46.0, 'heizt': True, 'kw': 0.6, 'enden': []})   # beide gleich warm, aber der gedachte heizt gerade
    x = [w.viertel(i, True, 0, d) for i in range(12)]
    ck(sum(x) > 0.5 and x[-1] == 0.0 and abs(46.0 + w.weg - 50.0) < 1.5, 'W22 heizt der gedachte gerade allein, macht er seinen Lauf zu Ende, auch wenn beide unterwegs gleich warm sind', (x, w.weg))
    voll = {'weg': -4.0, 't': 48.0, 'heizt': False, 'gleich': False, 'kw': 0.6, 'enden': []}
    w = Wasser(d, [(0.15, 48.0 + 1.25 * (i + 1)) for i in range(8)] + [(0.0, 58.0)] * 2, dict(voll, weg=-1.0)); x = [w.viertel(i, True, 0, d) for i in range(10)]
    ck(abs(sum(x)) < 0.05 and abs(w.weg) < 1.1, 'W23 heizt jemand von Hand bis 58 Grad, tut es der gedachte auch', (x, w.weg))
    w = Wasser(d, [(0.15, 48.0 + 1.25 * (i + 1)) for i in range(4)] + [(0.0, 53.0)] * 2, dict(voll, weg=0.0)); x = [w.viertel(i, True, 1 if i < 2 else 0, d) for i in range(6)]
    ck(all(abs(v + 0.15) < 1e-9 for v in x[:4]) and w.enden == [], 'W24 ein Lauf der App bleibt ihrer, auch wenn sie ihn schon beendet hat und er noch auslaeuft', (x, w.enden))
    # ---- der Fuehler zeigt 5 Grad zu wenig: sein Regler hoert dann bei 57 statt bei 62 auf, und frueher war es ebenso
    x = lambda R: [(e, T - 5.0) for e, T in R]
    y = rechne(b, x(haus(b, nachts, T=60.0, tage=6)), nachts, tage=6); wahr = [haus(k_, u_, T=60.0, tage=6) for k_, u_ in ((dict(b, hoch_c=50.0), lambda i: 1), (b, nachts))]
    wahr = [sum(e for e, _T in R[4 * 96:]) + R[4 * 96 - 1][1] * b['c_k'] - R[-1][1] * b['c_k'] for R in wahr]; netto_ = sum(sum(e['mehr']) for e in y[1][4:]) + y[1][3]['steht'][-1] - y[1][-1]['steht'][-1]
    ck(abs(netto_ - (wahr[0] - wahr[1])) < 0.15 and y[3][0][1] == 50.0, 'W30 zeigt der Fuehler zu wenig, gilt das auch fuer den alten Regler', (netto_, wahr[0] - wahr[1], y[2]['w']['enden']))
    # ---- die App gibt den Boiler wieder ab, sein Regler bleibt oben
    u_, da_ = (lambda i: nachts(i) if i < 2 * 96 else 1), (lambda i: i < 2 * 96)
    y = rechne(b, haus(b, u_, T=60.0, tage=5), u_, stellt=da_, tage=5)
    ck('weg' not in y[2]['w'] and not any(y[1][4]['mehr']) and abs(y[1][3]['steht'][-1]) < 0.2, 'W31 gibt die App den Boiler wieder ab, laufen beide gleich weiter, und die Rechnung endet', (y[2], [round(sum(e['mehr']), 2) for e in y[1]]))
    zurueck = haus(b, u_, T=60.0, tage=2); zurueck += haus(dict(b, hoch_c=50.0), lambda i: 1, T=zurueck[-1][1], tage=4)
    y = rechne(b, zurueck, u_, stellt=da_, tage=6)
    ck('weg' not in y[2]['w'] and not any(any(e['mehr']) for e in y[1][4:]) and y[1][4]['vor'] == 0.0, 'W32 auch wenn jemand den Regler wieder zurueckdreht', (y[2], [round(sum(e['mehr']), 2) for e in y[1]]))
    w = Wasser(d, [(0.0, 40.0)] * 8, dict(voll, weg=-1.0, t=40.0, heizt=True)); x = [w.viertel(i, True, 0, dict(d, urlaub=True)) for i in range(8)]
    w = Wasser(dict(d, art_='aus'), [(0.0, 40.0)] * 8, dict(voll, weg=-1.0, t=40.0, heizt=True)); y = [w.viertel(i, True, 0, dict(d, art_='aus', urlaub=True)) for i in range(8)]
    ck(not any(x[4:]) and all(v > 0.1 for v in y[:7]), 'W32 eine Waermepumpe mit eigenem Regler laesst die App im Urlaub nicht kalt werden: steht sie ohne Strom, ist sie aus. Eine, die nie von selbst heizt, schon', (x, y))
    # ---- Sicherung aus: zehn Tage kein Strom, gezapft wird nicht
    def pause(d, u, T):
        R, an, z_ = [], False, lambda i: 0.0 if 96 <= i < 5 * 96 else zapf((i % 96) / 4.0)
        for i in range(7 * 96):
            weg_ = 96 <= i < 5 * 96
            e, T, an = WW.schritt(d, T, an and not weg_, u(i), 0.25, z_(i)) if not weg_ else (0.0, T - d['ua'] * 8 * (T - WW.RAUM_C) * 0.25 / d['c_k'], False)
            R.append((e, T))
        return R
    for x_, u_, T_ in ((b, nachts, 60.0), (d, mittags, 50.0)):
        w = Wasser(x_, pause(x_, u_, T_), {'weg': 0.0, 't': T_}); x = [w.viertel(i, True, u_(i), x_) for i in range(7 * 96)]
        ck(sum(1 for v in x[2 * 96:5 * 96] if abs(v) > 1e-9) == 0 and any(abs(v) > 0.01 for v in x[5 * 96:]), 'W27 ist es ganz ohne Strom, heizt auch das gedachte nicht; danach geht es weiter', (x_['weg'], [round(sum(x[96 * k:96 * k + 96]), 2) for k in range(7)]))
    still_ = lambda n_, **k_: [w_.viertel(i, True, 1 if i < 4 else 0, dict(b, **k_)) for w_ in (Wasser(b, [(0.0, 41.0 if i < 6 else 43.0) for i in range(n_)], dict(voll, weg=-14.0, t=41.0, kw=2.0)),) for i in range(n_)]
    x = still_(12)
    ck(sum(x[:3]) > 0.5 and not any(x[4:]), 'W27 und bleibt es, bis wieder Strom fliesst', x)
    ck(sum(still_(12, urlaub=True)) > sum(x) + 1.0, 'W27 im Urlaub laesst die App es kalt werden: das ist kein Ausfall', still_(12, urlaub=True))
    w = Wasser(b, [(0.5, 49.0 + i) for i in range(4)], dict(voll, weg=0.0, t=48.0, kw=2.0)); x = [w.viertel(i, True, 0, b) for i in range(4)]
    ck(all(abs(v + 0.5) < 1e-9 for v in x), 'W27 ein gesperrter Boiler, der trotzdem heizt, haette es mit seinem alten Regler hier nicht getan', x)
    # ---- ein Fuehler, der springt
    R = [(0.0, 50.0 - i / 50.0) for i in range(96)]; spr = lambda *f: [(e, 5.0 - i / 100.0 if i in f else T) for i, (e, T) in enumerate(R)]
    ck([sum(1 for _e, T in fuehler_heil(d, X, 50.0) if T is None) for X in (R, spr(40), spr(*range(40, 60)), spr(0, 1, 2))] == [0, 1, 20, 3] and fuehler_heil(d, mit[:96]) == mit[:96] and Wasser(d, spr(40)).R[40][1] is None, 'W28 Aussetzer des Fuehlers zaehlen nicht als kaltes Wasser')
    ck(Wasser(d, spr(0, 1, 2), {'t': 50.0}).R[1][1] is None and Wasser(d, spr(0, 1, 2)).R[1][1] is not None, 'W28 auch ueber Mitternacht')
    zapft = [(0.0, 50.0)] * 5 + [(0.0, 20.0)] * 5; steil = [(0.0, 60.0), (0.0, 35.0), (0.0, 10.0)]; ck(fuehler_heil(b, zapft) == zapft and fuehler_heil(b, steil) == steil and [T for _e, T in fuehler_heil(b, [(0.0, 50.0), (0.0, 50.0), (0.0, 90.0), (0.0, 89.0), (0.0, 49.0)])] == [50.0, 50.0, None, None, 49.0], 'W28 leer gezapft ist kein Aussetzer, viel zu heiss schon')
    fremd = [(0.0, 30.0)] * 3 + [(0.0, 60.0)] * 3; ck(fuehler_heil(b, fremd) == fremd and fuehler_heil(b, fremd, 30.0) == fremd, 'W28 ohne Sturz davor hat vielleicht etwas anderes geheizt: dann bleibt es')
    t0, still = dt.datetime.fromisoformat(Z_(0)[0]['viertel']).timestamp(), {'w': {z['viertel']: (0.0, 58.0) for z in Z_(0)}}
    x = wasser_tag(Z_(0), [d], still, [], {'w': dict(voll, weg=-5.0, t=58.0)})
    ck(x[1]['w'].get('weg', 0.0) < -3.0 and not x[2] and x[0]['vor'] < 0.0, 'W25 stellt sie es nicht mehr, geht der Unterschied im Wasser nicht verloren', x[1])
    P, G = [(t0, t0 + V, {'w': (True, (1, 0), d)})], {'w': {z['viertel']: (0.15 if i < 2 else 0.0, 50.0 + 1.25 * min(i, 2)) for i, z in enumerate(Z_(0))}}
    ck(wasser_tag(Z_(0), [d], G, P, {})[0]['mehr'][:3] == [-0.15, -0.15, 0.0], 'W26 je Plan gilt zuerst, was er fuer diese Viertelstunde sagte', wasser_tag(Z_(0), [d], G, P, {})[0]['mehr'][:3])
    # ---- was ein Plan auftrug
    t0 = dt.datetime.fromisoformat(Z_(0)[0]['viertel']).timestamp()
    sn = lambda u, u2, stellt=True, zeigt=False: {'E': {'wasser': {'ding_w': {'stellt': stellt}}, 'wasser_ein': {'Z': {}, 'm': {'w': {'u': u, 'u2': u2}}, 'zeigt': zeigt}}}
    D = {'a': sn(9, 9), 'b': sn(1, 0), 'c': sn(0, 2, zeigt=True), 'k': None, 'n': sn(0, 0, stellt=False)}
    P = wasser_plaene([d], [(t0 + 420, 'a'), (t0 + 1320, 'b'), (t0 + 2220, 'c')], lambda pf: D[pf])
    ck([(x[2]['w'][0], x[2]['w'][1]) for x in P] == [(True, (1, 0)), (True, (0, 2)), (False, (None, None))] and [x[1] - t0 for x in P] == [900.0, 1800.0, 2700.0] and P[0][0] > t0 + 420, 'W12 was ein Plan auftrug, steht im naechsten; zeigt die App nur, stellt sie nichts', P)
    x = {k_: wasser_plaene([d], [(t0 + 420, 'u')], lambda pf: {'E': dict(sn(0, 0)['E'], urlaub=k)})[0][2]['w'][2]['urlaub'] for k_, k in enumerate(({'ab_ts': t0, 'bis_ts': t0 + 9e5}, {'ab_ts': None, 'bis_ts': t0 + 9e5}, {'ab_ts': t0 + 9e4, 'bis_ts': t0 + 9e5}, {'ab_ts': t0 - 9e5, 'bis_ts': t0}, {'ab_ts': None, 'bis_ts': None}))}
    ck(list(x.values()) == [True, True, False, False, False], 'W12 der Urlaub steht im Mitschnitt', x)
    ck(wasser_plaene([d], [(t0 + 420, 'n')], lambda pf: D[pf])[0][2]['w'][0] is False, 'W12 auch dann, wenn nur dieses Geraet nicht gestellt wird')
    ck(len(wasser_plaene([d], [(t0 + 420, 'a'), (t0 + 1320, 'k'), (t0 + 2220, 'c')], lambda pf: D[pf])) == 1, 'W13 ein kaputter Mitschnitt zaehlt nicht')
    ck(wasser_plaene([d], [(t0, 'a'), (t0 + MA.PLAN_ALT_S + 60, 'b')], lambda pf: D[pf])[0][2]['w'][1] == (None, None), 'W14 nach einer langen Pause weiss niemand, was galt')
    # ---- was mitzaehlt
    import types
    ge = lambda **x: dict({'name': 'G', 'leistung': {'w': 600, 'messung': 'sensor.w'}, 'ziel': {'fuehler': [{'entities': ['sensor.t']}], 'soll': 60}, 'schalten': {'art': 'schalter', 'normal': 'aus'}, 'wasser': {'liter': 300, 'cop': 3, 'eigen_c': 50}}, **x)
    F = {'nie': ge(vorlage='ww_waermepumpe', schalten={'art': 'betriebsart', 'normal': 'off'}, leistung={'w': 600, 'messung': 'sensor.' + 'nie'}), 'gut': ge(leistung={'w': 600, 'messung': 'sensor.' + 'gut'}), 'zwei_a': ge(leistung={'w': 600, 'messung': 'sensor.' + 'zwei'}), 'zwei_b': ge(leistung={'w': 600, 'messung': 'sensor.' + 'zwei'}), 'ohne_strom': ge(leistung={'w': 600}), 'ohne_grad': ge(ziel={'soll': 60}, leistung={'w': 600, 'messung': 'sensor.g'}), 'ohne_soll': ge(wasser={'liter': 300, 'cop': 3}, leistung={'w': 600, 'messung': 'sensor.s'}), 'ohne_block': dict(ge(vorlage='ww_waermepumpe'), wasser=None), 'zeigt_nur': ge(stellweg='nur'), 'kein_wasser': {'name': 'x'}}
    AN = types.SimpleNamespace(dinge=lambda: [{'id': i, 'geraet': dict(g, name=i)} for i, g in sorted(F.items())], geraet=lambda i: dict(F[i], name=i), hat_platz=lambda p_: False, stellweg=lambda n_: {'steller': 'niemand' if n_ == 'nur' else 'eigen'})
    x = wasser(AN)
    ck([(g['id'], g['art_']) for g in x[0]] == [('gut', 'eigen'), ('nie', 'aus')] and sorted(map(tuple, x[1])) == [('ohne_block', 'groesse'), ('ohne_grad', 'fuehler'), ('ohne_soll', 'eigen'), ('ohne_strom', 'strom'), ('zwei_a', 'strom'), ('zwei_b', 'strom')], 'W15 es zaehlt, was die App stellt und was messbar ist; der Rest mit Grund', x)
    ck(not any(n_ in ('gut', 'ohne_block') for n_, _g in was_zaehlt(AN, ({}, None))[2]), 'W16 und steht nicht noch einmal mit einem anderen Grund da', was_zaehlt(AN, ({}, None))[2])
    # ---- der Lauf
    H = tempfile.mkdtemp(prefix='gestellt_w_')
    try:
        os.makedirs(os.path.join(H, 'modell')); os.makedirs(os.path.join(H, MA.EINGANG_REL)); pf = os.path.join(H, NZ.GESTELLT_REL)
        def schreiben(bis, ohne=()):
            with open(os.path.join(H, NZ.ROH_REL), 'w', newline='') as f, open(os.path.join(H, MA.GERAETE_REL), 'w') as g:
                w = csv.DictWriter(f, NZ.KOPF_ROH, restval=''); w.writeheader(); g.write('viertel,ding,kwh,t_c\n')
                for k in (k for k in range(3) if k not in ohne):
                    for i, z in enumerate(Z_(k)):
                        e, T = mit[96 * k + i]
                        w.writerow(dict(z, preis_ct=20.0 if 40 <= i < 64 else 40.0, verg_ct=8.0, bezug=round(0.1 + e, 4), einsp=0.0, laden=0.0, entladen=0.0))
                        if k < bis:
                            g.write('%s,w,%.4f,%.1f\n' % (z['viertel'], e, T))
        for k in range(3):
            for i in range(96):
                open(os.path.join(H, MA.EINGANG_REL, 'E_%s.pkl.gz' % (dt.datetime.fromisoformat(Z_(k)[i]['viertel']) + dt.timedelta(seconds=30)).strftime('%Y%m%d_%H%M%S')), 'w').close()
        def les(p_):   # der Merker ist der des Plans davor
            t = dt.datetime.strptime(os.path.basename(p_)[2:-7], '%Y%m%d_%H%M%S'); i = t.hour * 4 + t.minute // 15 - 1
            return sn(mittags(i), mittags(i + 1))
        lies = lambda: json.load(open(pf))
        schreiben(2); lauf(H, tag(3), [], {}, [], [d], lesen_=les); a = lies()
        ck(sorted(a['wasser']) == [tag(k).isoformat() for k in (0, 1)] and a['wasser_zaehlt'] == ['Warmwasser'] and a['seit']['wasser'] == tag(0).isoformat(), 'W17 je Tag eine Zeile; fehlt die Messung von gestern, wartet er', a.get('wasser_stand'))
        schreiben(3); lauf(H, tag(3), [], {}, [], [d], lesen_=les); a = lies(); lauf(H, tag(3), [], {}, [], [d], lesen_=les)
        ck(sorted(a['wasser']) == [tag(k).isoformat() for k in (0, 1, 2)] and lies() == a, 'W18 danach kommt er nach, und noch ein Lauf aendert nichts')
        x = NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3))
        wahr = sum((e_ - f_) * (0.2 if 40 <= i % 96 < 64 else 0.4) for i, ((e_, _a), (f_, _b)) in enumerate(zip(ohne, mit))) + (mit[-1][1] - ohne[-1][1]) * d['c_k'] / 3.0 * 0.3
        ck(x['summe']['wasser'] is not None and abs(x['summe']['wasser'] - wahr) < 0.12 and x['gestellt']['wasser'] == ['Warmwasser'] and x['gestellt']['regel'] == regel and 'wasser' in x['tage'][-1]['teile'], 'W19 und auf der Karte stehen die Euro', (x['summe'], wahr))
        lauf(H, tag(3), [], {}, [], [], lesen_=les)
        ck(lies()['wasser'] == a['wasser'] and lies()['wasser_zaehlt'] == [], 'W20 stellt die App es nicht mehr, bleiben die Tage', lies()['wasser_zaehlt'])
        # ---- zwei Geraete: eines zeigt sie nur, eines misst nichts
        nur, stumm = dict(d, id='n', name='Boiler Keller', stellweg='ding_n'), dict(d, id='s', name='Boiler stumm', stellweg='ding_w')
        os.remove(pf); schreiben(3); lauf(H, tag(3), [], {}, [], [d, nur, stumm], lesen_=les); x = lies()
        ck(x['wasser_zaehlt'] == ['Warmwasser'] and x['wasser_wartet'] == ['Boiler Keller', 'Boiler stumm'] and [y_[0] for y_ in x['wasser_regel']] == ['Warmwasser'] and sorted(x['wasser']) == sorted(a['wasser']), 'W29 genannt wird nur, was wirklich gezaehlt hat, und wer nichts misst, haelt die anderen nicht auf', (x['wasser_zaehlt'], x['wasser_wartet'], sorted(x['wasser'])))
        os.remove(pf); schreiben(3, ohne=(1,)); lauf(H, tag(3), [], {}, [], [d], lesen_=les); x = lies()['wasser']
        ck(sorted(x) == [tag(k).isoformat() for k in (0, 2)] and x[tag(2).isoformat()]['vor'] == 0.0 and abs(x[tag(0).isoformat()]['steht'][-1]) > 0.005, 'W20 nach einem Tag ohne Messung faengt es neu an', (sorted(x), [(x_['vor'], x_['steht'][-1]) for x_ in x.values()]))
        schreiben(3); boese = []
        for aendern in (lambda S: S['wasser'].update({'gestern': 1}), lambda S: S['wasser'][tag(1).isoformat()].pop('vor'), lambda S: S['wasser'][tag(1).isoformat()]['mehr'].append(1), lambda S: S.update(wasser_regel=[[1, 2, 3]]), lambda S: S.update(wasser_regel=[[1, 50.0, 45.0, 'eigen']]), lambda S: S.update(wasser_je=5), lambda S: S.update(wasser_wartet=[5]), lambda S: S.update(wasser_zaehlt=[5]), lambda S: S.update(wasser_stand={'d': 5}), lambda S: S.update(wasser_stand={'d': '2026-12-01', 'je': {'w': {'weg': 'x'}}})):
            S_ = json.loads(json.dumps(a)); aendern(S_); open(pf, 'w').write(json.dumps(S_)); boese.append(lesen(pf) == {} and len(NZ.anzeige(os.path.join(H, NZ.ROH_REL), None, tag(3))['tage']) == 3)
        ck(all(boese), 'W21 falsche Felder darin: die Karte steht trotzdem da, der naechste Lauf rechnet neu', boese)
    finally:
        shutil.rmtree(H)


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv or '--selftest' in sys.argv else 2)
