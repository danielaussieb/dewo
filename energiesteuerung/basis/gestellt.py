#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.gestellt -- GESTELLT_V1 (26.12.2026): was Haushaltsgeraete und Autos ohne die App anders gemacht haetten, wo sie sie stellt. Gemessen ist, wie sie liefen; gedacht ist nur der Unterschied,
in kWh je Viertelstunde. Was er in Euro ausmacht, rechnet basis/nutzen.py im selben Haus wie Hausakku und Waermepumpe: dieselbe Sonne zaehlt so nur einmal.

  Haushaltsgeraete   die App hat den Lauf selbst gestartet (modell/app_starts.csv) und das Geraet war dafuer angemeldet (_anm_stellweg 'seit' in den Eingaengen des Plans, verteiler/eingang/E_*.pkl.gz).
                     Ohne sie waere derselbe Lauf mit demselben Verbrauch sofort losgegangen. Ohne Anmeldung, ohne Messung oder mit einer Luecke darin zaehlt ein Lauf nicht.
  Autos an evcc      evcc fuehrt Modus, Ladeziele und Ladelimit; die App setzt nur die Preisgrenze je Ladepunkt. Wo ohne sie zu diesem Preis nicht geladen worden waere (evccs Antwort zu jedem Plan,
                     eingang/auto/A_*.pkl.gz), fehlt dem gedachten Auto der Strom; es holt ihn nach evccs eigenen Regeln nach: Mindeststand, Ladeplan, Preisgrenze des Menschen, Sonne.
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
from basis import mitapp as MA   # noqa: E402
from basis import nutzen as NZ   # noqa: E402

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
        elif d.get('platz') != 'waermepumpe' and ziel != 'sollwert':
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


# ---------------- der Lauf ----------------
def lesen(pf):
    try:
        with open(pf, encoding='utf-8') as f:
            S = json.load(f)
        A = S.get('stand')
        return S if NZ.gestellt_heil(S) and S.get('rechnung') == RECHNUNG and isinstance(A, dict) and (not A or isinstance(A.get('d'), str) and NZ._z(A.get('weg')) is not None and isinstance(A.get('autos'), dict)
                                                                                                     and all(isinstance(x, dict) and all(NZ._z(v) is not None for v in x.values()) for x in A['autos'].values())) else {}
    except (OSError, ValueError, AttributeError, RecursionError):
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


def lauf(heim, heute, dinge, autos, nicht, jetzt=None, frist=float('inf'), uhr=time.monotonic, lesen_=MA.mitschnitt_lesen):
    """rechnet, was fehlt, und schreibt modell/gestellt.json -> (Laeufe, die zaehlen, Tage mit Autos). heute: date, dinge, autos, nicht: was_zaehlt()"""
    pf, ordner, jetzt = os.path.join(heim, NZ.GESTELLT_REL), os.path.join(heim, MA.EINGANG_REL), time.time() if jetzt is None else jetzt
    S = lesen(pf)
    alt = json.dumps(S, sort_keys=True)
    if not S and not dinge and not autos:   # dieses Haus hat nichts davon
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
    if json.dumps(S, sort_keys=True) != alt:
        MA._schreiben(pf, json.dumps(S))
    return sum(1 for x in S['laeufe'] if 'teile' in x), len(S['auto'])


def main(heim, heute, anlage, frist=float('inf')):
    """aus mitapp.main. Wirft nie: eine Anzeige, der Lernkern laeuft ohne sie weiter"""
    try:
        n, m = lauf(heim, heute, *was_zaehlt(anlage), frist=frist)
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
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv or '--selftest' in sys.argv else 2)
