#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.mitapp -- MIT_APP_V1 (26.12.2026): was der Strom an einem Tag gekostet haette, haette die App gestellt, was sie in diesem Haus stellen kann. Fuer Haeuser, in denen sie nur zeigt.

GEMESSEN ist der Tag, wie er war (modell/kosten.csv, basis/nutzen.py). GERECHNET ist derselbe Tag, an dem Hausakku, Warmwasser und Autos tun, was die App ihnen aufgetragen haette:
  Was sie damals wusste   der Verteiler schreibt zu jedem Plan seine Eingaenge mit (verteiler/eingang/E_*.pkl.gz: Preise, Vorhersage fuer Sonne und Verbrauch von damals). Aus genau
                          diesen Eingaengen rechnet hier derselbe Verteiler den Plan noch einmal; ersetzt wird nur, was der gedachte Akku anders haette: sein Ladestand und was
                          ihm zuletzt aufgetragen war. Jeder Auftrag gilt erst ab dem Augenblick, in dem der Plan damals fertig war, und hoechstens PLAN_ALT_S lang.
  Was wirklich geschah    Sonne, Verbrauch und Preise kommen aus den Zaehlern dieses Tages. Traf die Vorhersage nicht, trifft es den gedachten Akku wie den echten.
Es zaehlt nur, was die App in genau diesem Haus stellen kann (E334, was_zaehlt): der Hausakku, Warmwasser-Waermepumpen und Elektroboiler mit eigener Messung (Speicher) und bei den Autos an evcc
unsere Preisgrenze, sonst nichts (Autos). Alles laeuft in einer Rechnung, dieselbe Sonne zaehlt einmal. Haushaltsgeraete, Heizstab am Puffer und die Waermepumpe der Heizung bleiben, wie sie gelaufen
sind, und die Seite nennt sie (NICHT). Fehlt eine Angabe oder Messung, zaehlt das Geraet nicht mit; geschaetzt wird nichts.
Der gedachte Akku hat Groesse, Verluste, Leistung und Regelfehler des echten (nutzen.kennlinie). Er laeuft von Tag zu Tag durch; was abends mehr oder weniger darin ist als im echten,
steht zum mittleren Preis des Tages in 'mit' und wird am naechsten Tag wieder abgezogen (nutzen.rechnen, dieselbe Regel).
Aus dem Netz laden zaehlt an einem Akku ueber evcc erst nach bestandenem Schalt-Test, genau wie im echten Plan (vt_08 _ab_evcc_laedt).
Kein Tag, an dem die App selbst etwas gestellt hat, und keiner, dem Plaene oder Messwerte fehlen.

Aufrufe: python3 -B ~/basis/mitapp.py --cron [--sek 40]   rechnet fehlende Tage nach ~/modell/mitapp.json, hoert nach --sek auf und macht beim naechsten Mal dort weiter
         python3 -B ~/basis/mitapp.py --selbsttest
Leser: motor/motor.py (GET /api/v1/kosten, Feld mitapp). Stellt nichts, meldet nichts an Home Assistant, der Plan liest es nicht."""
import copy
import csv
import datetime as dt
import gzip
import io
import json
import math
import os
import pickle
import re
import shutil
import sys
import tempfile
import time
import types
import zoneinfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import nutzen as NZ   # noqa: E402
from basis import warmwasser as WW   # noqa: E402

FASSUNG = 'MIT_APP_V1'
RECHNUNG = 4          # hochzaehlen, wenn anders gerechnet wird: dann rechnet der Lauf neu, wovon es noch Rohwerte und Mitschnitte gibt
TAG_REL = os.path.join('modell', 'mitapp.json')          # die Tage, geht mit ins Kettenheim
STAND_REL = os.path.join('modell', 'mitapp_stand.json')   # wo der naechste Lauf weitermacht, bleibt beim Lernkern
GERAETE_REL = os.path.join('modell', 'geraete.csv')   # Strom und Temperatur je Viertelstunde (modell.py)
KOPF_GERAETE = ['viertel', 'ding', 'kwh', 't_c']
EINGANG_REL = os.path.join('verteiler', 'eingang')
GESPERRT = 0.3        # so viel von UNSICHER['grenze'] gilt, wenn der Akku ganz gesperrt ist: nur der Wechsel zwischen Sonne und Verbrauch in einer Viertelstunde bleibt ungesehen
STELLWEGE = ('hausakku', 'ladeziel', 'sg_ready')   # stellt die App einen davon, gilt der Tag als gestellt (start.py APP_STELLT_PLATZ, Spalte stellt in kosten.csv)
KANAL_REL = os.path.join('treiber', 'hausakku', 'kanal.json')
TAGE_ZURUECK = 30     # so weit zurueck rechnet er nach, und so viele Tage zeigt die Seite
TAGE_MAX = 400        # so lange bleibt ein gerechneter Tag stehen
TAGE_MIN = 7          # ab so vielen Tagen mit Vergleich nennt die Seite eine Summe (wie nutzen.TAGE_MIN)
PLAN_ALT_S = 1800.0   # so lange gilt ein Plan ohne Nachfolger, dann laeuft der Akku von selbst (dieselbe Frist wie im Treiber)
OHNE_PLAN_MAX_S = 3 * 3600.0   # fehlt an einem Tag laenger ein gueltiger Plan, gibt es fuer ihn keinen Vergleich
STELLEN_S = 50.0      # so lange dauert es vom fertigen Plan bis zum Geraet
PLANEN_S, PLANEN_MAX_S = 10.0, 300.0   # so lange plant der Verteiler, wenn die Zeit der Datei es nicht zeigt; was sie laenger zeigt, ist kopiert
SICHERN_S = 10.0      # so oft schreibt ein Lauf mitten im Tag weg, was er gerechnet hat: wird er beendet, geht nicht mehr verloren
VIERTEL_S = 900
TAG_RE = re.compile(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}\Z')
BODEN_PLAN_PCT = 15.0  # so weit leert der Plan einen Hausakku ohne eingetragene Untergrenze (basis/anlage.py FLOOR_VORGABE_PCT)
RAND_PCT = 1.0        # so nah an seinem Boden oder an 100 Prozent ist der gedachte Akku leer oder voll
ZEILE_KWH, ZEILE_LOCH_S, ZEILE_EUR, ZEILEN_MAX = 0.01, 1800, 0.05, 4   # zeilen(): ab so viel kWh je Viertelstunde macht der Akku etwas anders, so lange Pausen bleiben eine Zeile, kleinere Betraege stehen zusammen
UNSICHER = {'fest': 0.10, 'tag': 0.03, 'wr': 0.05, 'grenze': 0.25, 'boden': 0.02, 'wasser': 0.25, 'auto': 0.08, 'rest': 1.0}   # EUR je Zeitraum, EUR je Tag, Anteil fuer den Wirkungsgrad des Wechselrichters, Anteil des Unterschieds unter einer Leistungsgrenze, EUR je Tag ohne Angabe der Untergrenze, Anteil dessen, was Warmwasser und Autos anders kosteten, und was das, was am Ende noch darin steckt, spaeter mehr oder weniger erspart, als es gekostet hat
RUHE_KWH, VOLL_PCT = 0.002, 99.0   # MITGEHEN_V1: darunter steht der Akku in dieser Viertelstunde . ab da hat er seinen Ladestand neu bestimmt
SELBST = 0.5           # so viel von dem, was ein von selbst laufender Akku in einer Viertelstunde getan haette, muss der echte getan haben, damit er als von selbst laufend gilt
WECHSEL = (0.15, 0.6)  # so viel laedt er hoechstens nebenbei, waehrend das Haus ueber die Viertelstunde mehr braucht, als die Sonne gibt: kWh und Anteil der Sonne
NAH = (0.15, 0.005)    # so nah (Anteil, kWh) muessen sich zwei Viertelstunden sein, damit der gedachte Akku dasselbe tat wie der echte
KLASSEN = {('datetime', 'datetime'), ('datetime', 'date'), ('datetime', 'timedelta'), ('datetime', 'timezone'), ('datetime', 'time'), ('zoneinfo', 'ZoneInfo'),
           ('builtins', 'set'), ('builtins', 'frozenset'), ('collections', 'OrderedDict'), ('collections', 'defaultdict')}


def _zone(k, name):
    """so packt Python eine Zeitzone aus: getattr(ZoneInfo, '_unpickle'); jedes andere getattr ist nicht erlaubt"""
    if k is not zoneinfo.ZoneInfo or name != '_unpickle':
        raise pickle.UnpicklingError('nicht erlaubt: getattr')
    return zoneinfo.ZoneInfo._unpickle


EFF_AUTO = 0.85        # so viel vom Ladestrom kommt im Auto an: damit rechnet evcc (soc.ChargeEfficiency) und die App (GA_ETA)


class _Leser(pickle.Unpickler):
    """ein Mitschnitt traegt nur Zahlen, Texte, Listen und Zeiten: alles andere wird nicht geladen"""
    def find_class(self, modul, name):
        if (modul, name) == ('builtins', 'getattr'):
            return _zone
        if (modul, name) not in KLASSEN:
            raise pickle.UnpicklingError('nicht erlaubt: %s.%s' % (modul, name))
        return super().find_class(modul, name)


def mitschnitt_lesen(pf, auto=False):
    """auto: mit evccs Antwort und den Fahrten zu diesem Plan (verteiler mitschnitt_auto, Ordner auto daneben), wenn da ein Auto steckte"""
    with gzip.open(pf, 'rb') as f:
        snap = _Leser(io.BytesIO(f.read())).load()
    if auto and snap['E'].get('auto_mit'):
        try:
            with gzip.open(os.path.join(os.path.dirname(pf), 'auto', 'A' + os.path.basename(pf)[1:]), 'rb') as f:
                snap['auto'] = _Leser(io.BytesIO(f.read())).load()
        except FileNotFoundError:
            pass
    return snap


def mitschnitte(ordner, von, bis):
    """-> [(Zeitstempel im Namen JJJJMMTT_HHMMSS, Pfad)] der Mitschnitte dieser Tage (date, beide eingeschlossen), aeltester zuerst"""
    try:
        N = sorted(n for n in os.listdir(ordner) if n.startswith('E_') and n.endswith('.pkl.gz'))
    except OSError:
        return []
    a, b = von.strftime('%Y%m%d'), bis.strftime('%Y%m%d')
    return [(n[2:-7], os.path.join(ordner, n)) for n in N if a <= n[2:10] <= b]


# ---------------- der Plan von damals, mit dem Ladestand des gedachten Akkus ----------------
class Planer:
    """derselbe Verteiler wie im Betrieb, nur als Rechner geladen (main laeuft nicht): er liest nichts aus HA und schreibt nichts"""
    def __init__(self, pfad, kanal=None, akku=True):
        self.g = {'__file__': os.path.realpath(pfad), '__name__': 'mitapp_verteiler'}
        with open(pfad, encoding='utf-8') as f:
            exec(compile(f.read(), pfad, 'exec'), self.g)   # noqa: S102 -- der eigene Code der App
        self.P = copy.deepcopy(self.g['P'])
        if self.g['_ab_evcc']() and self.g['hat']('netzladen'):
            K = kanal if isinstance(kanal, dict) else {}
            F = K.get('faehigkeiten') if isinstance(K.get('faehigkeiten'), dict) else {}
            laedt = isinstance(F.get('woerter'), list) and 'laden' in F['woerter']
            self.g['_ab_evcc_laedt'] = lambda: laedt
        self.kann = self.g['_ab_akku_kann']()   # None: alles
        self.akku = akku   # stellt die App den Hausakku hier? Sonst gibt es fuer ihn keinen Auftrag
        # diese drei lesen im Betrieb Dateien von heute: hier gilt, was im Mitschnitt steht
        self.g.update(_rahmen_mensch=lambda feld, ist: ist, ga_fahrten=lambda *a: {}, _gt_anmeldungen=lambda: {})

    def wasser(self, snap, stand, merk, heim):
        """derselbe Weg fuer Warmwasser (vt_09 wasser_einplanen): aus dem Mitschnitt kommen Zustaende, Verbrauch und die Last der anderen Geraete, ersetzt wird, was der gedachte Speicher anders haette.
        stand: {Geraet: {'t' (Grad), 'heizt', 'kw', 'verlauf' [(s seit 1970, Grad)]}} -> f() -> ({Geraet: (Handlung jetzt, danach: 0 lassen oder sperren, 1 heizen, 2 gegen Legionellen, Wunschtemperatur, eigene Temperatur)}, merk neu)
        f erst rufen, wenn der ganze Plan steht: bis dahin kann die gemeinsame Rechnung noch einen anderen Lauf waehlen (FAHRPLAN_V1). heim: Ordner nur fuer diesen Aufruf, dort liegt der Merker.
        Setzt E['zusatz_last'] auf das, was der Plan dann gewusst haette."""
        g, E, jetzt, ein = self.g, snap['E'], snap['jetzt'], snap['E'].get('wasser_ein')
        L = [d for d in WW.geraete(g['_VT_ANLAGE']) if str(d['id']) in stand and nur_gezeigt(E, d)]
        if not L:
            return lambda: ({}, merk)
        Z, M = {e: dict(z) for e, z in ein['Z'].items()}, {k: dict(v) for k, v in ein['m'].items()}
        V = {}
        for d in L:
            i, x = str(d['id']), stand[str(d['id'])]
            M[i] = dict(M[i], **(merk.get(i) or {}))   # der eigene Lauf gegen Legionellen, die eigene letzte Handlung
            M[i].update(t_c=x['t'], heizt=x['heizt'], zapf_fest=ein['m'][i]['zapf_fest'])
            try:
                da = WW.messwert(WW.einsetzen(d, Z), Z, jetzt, M[i])[0]
            except (KeyError, ValueError):   # ohne Wunschtemperatur meldet es rechnen()
                da = WW.temperatur(Z, d['fuehler'], jetzt.timestamp())
            if da is None:
                continue   # damals stumm: das waere er auch fuer den gedachten Speicher
            M[i]['t_mess'] = x['t']
            Z[d['fuehler']].update(state=str(x['t']), attributes={'unit_of_measurement': '\u00b0C'}, last_reported=jetzt.isoformat())   # der gedachte Speicher hat seinen eigenen Wert, von jetzt (FUEHLER_RUHIG_V1)
            V[d['fuehler']] = [(dt.datetime.fromtimestamp(t, jetzt.tzinfo), str(v)) for t, v in x['verlauf']]
            for j, e in enumerate(d['messung']):
                Z[e] = dict(Z.get(e) or {}, state=str(0.0 if j else x['kw'] * 1000.0), attributes={'unit_of_measurement': 'W'})

        class Ha:
            def state(self, e):
                return Z[e]

            def history(self, e, a, b):
                return [(t, v) for t, v in V[e] if a <= t <= b]
        alt = g['_ss_scharf']
        gedacht = {d['stellweg'] for d in L}
        try:
            WW.merker_schreiben(heim, {'fassung': WW.FASSUNG, 'dinge': M})
            g['_ss_scharf'] = lambda s: s in gedacht or alt(s)
            E['zusatz_last'] = dict(ein['zusatz'])
            g['wasser_einplanen'](Ha(), E, jetzt, True, heim)
        finally:
            g['_ss_scharf'] = alt

        def fertig():
            N, W = WW.merker_lesen(heim)['dinge'], {}
            for d in L:
                a, m = (E.get('wasser') or {}).get(d['stellweg']) or {}, N.get(str(d['id'])) or {}
                if a.get('fehler') or 'wort' not in a or 'u' not in m:
                    continue   # fuer dieses Geraet gab es keinen Auftrag, fuer die anderen schon
                W[str(d['id'])] = [m['u'], m['u2'], a['hoch_c'], a['unter_c'] + d['eigen_k']]
            return W, dict(merk, **{i: {k: N[i][k] for k in ('stand', 'hyg', 'u', 'u2') if k in N[i]} for i in W})
        return fertig

    def autos(self, snap, stand, merk):
        """setzt evccs Antwort von damals (mitschnitt_auto, snap['auto']) noch einmal ein, mit dem Ladestand der gedachten Autos und unserer eigenen Preisgrenze. stand: {Auto: {'weg' (kWh mehr darin), 'kw' (laedt gerade)}},
        merk: {Ladepunkt: Grenze in EUR, die wir gesetzt haetten} -> {Ladepunkt: Lage fuer Autos.lauf}"""
        g, E, jetzt, a = self.g, snap['E'], snap['jetzt'], snap['auto']
        j, L = copy.deepcopy(a['evcc']), {}
        kennt = [str(n) for n in vs] if isinstance((vs := j.get('vehicles') or {}), dict) else [str(v.get('name')) for v in vs if isinstance(v, dict)]
        alle = [str(lp.get('title') or '')[:40] for lp in j.get('loadpoints') or [] if g['lp_auto'](lp)]
        vs = j.get('vehicles') or {}
        vs = {str(v.get('name')): v for v in vs if isinstance(v, dict)} if isinstance(vs, list) else vs
        for n, lp in enumerate(j.get('loadpoints') or []):
            if not isinstance(lp, dict) or not lp.get('connected') or not g['lp_auto'](lp):
                continue
            auto, v = str(lp.get('vehicleName') or ''), vs.get(lp.get('vehicleName')) or {}
            kap, soc, limit = NZ._z(v.get('capacity')), NZ._z(lp.get('vehicleSoc')), NZ._z(lp.get('effectiveLimitSoc'))
            if not (auto and kap and soc and limit):
                continue   # ohne Ladestand stellt die App dort nichts
            nr, x, mensch = str(n + 1), stand.get(auto) or {}, NZ._z(lp.get('smartCostLimit'))
            ist = {'auto': auto, 'titel': str(lp.get('title') or '')[:40], 'alle': alle, 'kennt': kennt, 'soc': soc, 'kap': kap, 'limit': limit, 'min': max(NZ._z(v.get('minSoc')) or 0.0, NZ._z(lp.get('effectiveMinSoc')) or 0.0),
                   'plan': NZ._z(lp.get('effectivePlanSoc')) or 0.0, 'plan_an': bool(lp.get('planActive')), 'plan_bis': _ts(lp.get('effectivePlanTime')), 'mensch': mensch, 'grenze': None}
            ist['kw'] = (NZ._z(lp.get('effectiveMaxCurrent')) or 0.0) * (NZ._z(lp.get('phasesActive')) or NZ._z(lp.get('phasesConfigured')) or 3.0) * g['AUTO_U_V'] / 1000.0
            L[nr] = ist
            if merk.get(nr) is not None:
                lp['smartCostLimit'] = max(merk[nr], -9.0 if mensch is None else mensch)
            if x.get('weg'):
                neu = min(100.0, soc + 100.0 * x['weg'] / kap)
                lp.update(vehicleSoc=round(neu), chargeRemainingEnergy=max(0.0, limit - neu) * kap * 10.0 / EFF_AUTO, charging=x['kw'] > 0.05, chargePower=x['kw'] * 1000.0)
                if ist['plan'] and isinstance(lp.get('plan'), list):   # mit mehr darin braucht evcc fuer sein Ziel nur die billigsten Stuecke
                    k = int(math.ceil(max(0.0, ist['plan'] - neu) / 100.0 * kap / EFF_AUTO / max(0.1, ist['kw']) * 4.0 - 1e-9))
                    lp['plan'] = sorted(sorted(lp['plan'], key=lambda y: NZ._z(y.get('value')) or 0.0)[:k], key=lambda y: str(y.get('start')))
                if ist['plan'] and neu >= ist['plan']:
                    lp.update(planActive=False, planProjectedStart=None, planProjectedEnd=None)
        E['auto_ladung'] = g['auto_ladung_lesen'](j)   # immer neu: im Mitschnitt kann schon stehen, was der Plan von damals selbst vorladen wollte
        x = stand.get(E['auto_ladung'].get('fahrzeug')) or {}
        if x.get('weg'):
            E['auto_kwh0'] = x['kw'] * 0.25
        E.pop('ladepunkte', None)
        g['ladepunkte_setzen'](E, j)
        for k in ('_gem_auto', '_spaet_auto', '_spaet_fest', '_auto_vorschau', '_ga_vor'):
            hand = E.get(k) if k == '_gem_auto' else None
            if hand:   # von Hand gestellte Grenze: davon wusste nur der Treiber
                self.hand = {str(n) for n, y in (hand.get('autos') or {}).items() if 'von Hand' in str(y.get('grund'))}
            E.pop(k, None)
        self.mensch = {str(n + 1): NZ._z(lp.get('smartCostLimit')) for n, lp in enumerate(a['evcc'].get('loadpoints') or []) if isinstance(lp, dict)}
        E['evcc_autos'] = g['ga_lesen'](j, jetzt)
        E['spaet_autos'], E['_ga_fahrten'] = E['evcc_autos'], copy.deepcopy(a['fahrten'])
        return L

    def grenzen(self, E, A, alt, ct=None):
        """was der Treiber in evcc gesetzt haette (preis_ziele): nur, wenn evcc jetzt sonst etwas anderes taete -> {Ladepunkt: EUR}; traegt es in die Lage A ein.
        ct: unser Preis der laufenden Viertelstunde, evcc rechnet vielleicht mit einem anderen"""
        zu, jetzt_eur = self.g['gem_auto_zusatz'](E), {str(l['nr']): l.get('preis_eur') for l in E.get('evcc_autos') or ()}
        neu = {}
        for n, x in A.items():
            e, p, g_ = zu.get(n) or {}, jetzt_eur.get(n), alt.get(n)
            tut = g_ is not None and p is not None and p <= g_ + 1e-9
            if e.get('wort') == 'laden' and not tut and e.get('eur') is not None:
                g_ = e['eur']
            elif e.get('wort') == 'nicht':
                g_ = None
            x.update(grenze=g_, preis=p, ct=ct)
            if g_ is not None:
                neu[n] = g_
        return neu

    def auftraege(self, snap, soc, merk, stand=None):
        """_auftraege, mit der Uhr von damals und allem eingeschaltet, was gedacht wird"""
        g, alt = self.g, {}
        self.hand, self.mensch = set(), {}   # wo in evcc von Hand gestellt war, und die Preisgrenze des Menschen dort
        if snap.get('auto'):
            sw = g['_sw_an']
            dazu = {'now_tz': lambda: snap['jetzt'], 'ga_an': lambda: True, '_sw_an': lambda n: n == 'evcc_rahmen' or sw(n), '_ga_hand': lambda l, j: str(l['nr']) in self.hand,
                    '_ga_grenze': lambda l: self.mensch.get(str(l['nr']))}
            alt = {k: g[k] for k in dazu}
            g.update(dazu)
        heim = tempfile.mkdtemp(prefix='mitapp_ww_')
        try:
            return self._auftraege(snap, soc, merk, stand, heim)
        finally:
            shutil.rmtree(heim, ignore_errors=True)
            g.update(alt)

    def _auftraege(self, snap, soc, merk, stand, heim):
        """snap: ein Mitschnitt, soc: Ladestand des gedachten Akkus in Prozent, merk: was der letzte Aufruf sich gemerkt hat ({} am Anfang), stand: die gedachten Warmwasserspeicher (wasser())
        -> ([(Beginn der Viertelstunde in s seit 1970, {'halt': W | None, 'netz': W | None, 'lade': W | None, mit Warmwasser 'w': {Geraet: [Handlung, Wunschtemperatur, eigene Temperatur]}})], merk neu)"""
        g, jetzt = self.g, snap['jetzt']
        g['P'].clear(); g['P'].update(copy.deepcopy(self.P)); g['P'].update(copy.deepcopy(snap['P']))
        g['NETZLADEN_MIN_KWH'] = g['nl_min_kwh'](g['P']['akku_p_max_kw']) or g['NL_MIN_CODE_KWH']   # setzt im Betrieb jeder Lauf beim Lesen der Eingaenge
        E = snap['E']
        ohne = not self.akku or 'hausakku' in (E.get('dinge_null') or ()) or g['akku_nicht_stellen'](E)
        if not ohne:
            E['soc_pct'], E['soc_stand'] = float(soc), jetzt
        g.get('_GEM_GEBER', {}).clear()   # nur, was dieser Aufruf selbst meldet
        A = self.autos(snap, stand.get('autos') or {}, merk.get('grenzen') or {}) if snap.get('auto') and stand and 'autos' in stand else {}
        stand = {i: x for i, x in (stand or {}).items() if i != 'autos'}
        wasser = self.wasser(snap, stand, merk.get('wasser') or {}, heim) if stand else lambda: ({}, merk.get('wasser'))
        w = lambda k: dict({'w': {i: [x[min(k, 1)], x[2], x[3]] for i, x in W.items()}} if W else {}, **({'a': A} if A and not k else {}))   # die Autos stehen in der ersten Zeile, fuer den ganzen Plan
        if ohne and not A:   # nur die Speicher: der Plan gilt so lange wie einer mit Akku
            t0 = int(jetzt.timestamp()) // VIERTEL_S * VIERTEL_S
            W, mw = wasser()
            return [(t0 + k * VIERTEL_S, dict({'halt': None, 'netz': None, 'lade': None}, **w(k))) for k in range(g['Z4B_VIERTEL_N'])], dict(merk, wasser=mw, grenzen={})
        E['speicher'] = [dict(x, soc_pct=float(soc), soc_stand=jetzt) if not ohne and isinstance(x, dict) and x.get('platz') == 'hausakku' else x for x in E.get('speicher') or []]
        Z = merk.get('zeilen') or []
        j = jetzt.timestamp()
        zuletzt = next((x for t, x in Z if t <= j < t + VIERTEL_S), {})
        if isinstance(E.get('z4b_in'), dict) and 'eigen' in E['z4b_in']:
            E['z4b_in'] = dict(E['z4b_in'], eigen={'grenze_w': zuletzt.get('halt'), 'netzladen': zuletzt.get('netz') is not None})
        if isinstance(E.get('vorplan'), dict):
            E['vorplan'] = dict(E['vorplan'], lade=None, gemeinsam=merk.get('gemeinsam'))   # gemessen hat der echte Akku, nicht der gedachte
        if E.get('mitte_ziel'):
            E['mitte_zu'] = soc >= E['deckel_pct'] - (g['MITTE_WIEDER_PCT'] if merk.get('zu') else 0.5)
        try:
            E['auto_frei_kwh'], E['auto_frei_info'] = g['auto_frei_eigen'](E, g['plane'](dict(E, auto_frei_kwh=0.0), jetzt))
        except Exception:   # noqa: BLE001 -- wie im Verteiler: dann bekommt das Auto nichts aus dem Akku
            E['auto_frei_kwh'] = None
        wp = snap.get('ergebnis', {}).get('wp_an')
        E['_wp_wunsch'] = wp   # auch in der gemeinsamen Rechnung (vt_14 _gem_suche)
        out = g['plane'](E, jetzt, wunsch=wp) if wp else g['optimiere'](E, jetzt)   # die Waermepumpe wie im Plan von damals: ihre Suche dauert, und hier geht es um den Akku
        out = g['halten_und_laden'](E, out)
        W, mw = wasser()   # FAHRPLAN_V1: jetzt erst ist gewaehlt
        merk = dict(merk, grenzen=self.grenzen(E, A, merk.get('grenzen') or {}, out['preis'][0]))
        f_ = g['z4b_marge']((E.get('z4b_in') or {}).get('band'), E['eta'], (E.get('z4b_in') or {}).get('ladefaktor'))[0]
        kann, L = self.kann, []
        for k in range(g['Z4B_VIERTEL_N']):
            nw = None if ohne else g['netzladen_w'](out, k)[0]
            gw = lw = None
            if nw is None and not ohne:
                gw = g['z4b_grenze'](E, out, k, nachbarn=lambda k=k: g['_glatt_plan'](E, out, k))[0]
                lw = g['z4b_drossel'](E, out, f_, k)[0]
            if kann is not None:   # was sein Geraet nicht kann, stellt die App auch nicht
                nw = nw if 'netzladen' in kann else None
                gw = gw if gw is None or ('halten' if gw == 0 else 'entladen_grenze') in kann else None
                lw = lw if lw is None or ('nicht_laden' if lw == 0 else 'laden_grenze') in kann else None
            L.append((int(out['q'][k].timestamp()), dict({'halt': gw, 'netz': nw, 'lade': lw}, **w(k))))
        return L, {'zeilen': L, 'gemeinsam': out.get('gemeinsam'), 'zu': bool(E.get('mitte_zu')), 'wasser': mw, 'grenzen': merk['grenzen']}


# ---------------- der gedachte Akku ----------------
def schritt(n, s, K, auftrag, h):
    """Ein Stueck Zeit. n: kWh am Netzzaehler ohne Akku (negativ: Ueberschuss), s: Ladestand in Prozent, K: nutzen.kennlinie, auftrag: {'halt', 'netz', 'lade'} (W, None: frei),
    h: Dauer in Viertelstunden -> (Bezug, Einspeisung, kWh in den Akku, davon aus dem Netz, kWh heraus, Ladestand danach). Verluste wie in nutzen.ohne_akku. Rein."""
    WR = NZ.WR
    rein, raus = min(K['lade'] * h, max(0.0, K.get('max_pct', 100.0) - s) * K['rein']), min(K['entlade'] * h, max(0.0, s - K['min_pct']) * K['raus'])
    l = netz = ab = 0.0
    if auftrag.get('netz') is not None:   # mindestens so viel, die Sonne zuerst; bleibt mehr Sonne uebrig, laedt auch sie
        sonne = max(0.0, -n) / WR
        l = min(rein, max(auftrag['netz'] / 4000.0 * h, sonne))
        netz = l - min(l, sonne)
        x = n + (l - netz) * WR + netz / WR
        return max(0.0, x), max(0.0, -x), l, netz, 0.0, s + l / K['rein']
    f = [y * h for y in K['folgt'][1 if n < 0 else 0]]
    grenze = auftrag.get('lade' if n < 0 else 'halt')
    kann = min(rein if n < 0 else raus, math.inf if grenze is None else max(0.0, grenze) / 4000.0 * h)
    m = (f[0] - f[1] - n) / WR   # folgt er, bleibt am Zaehler sein Regelfehler; an seiner Grenze, voll, leer oder gehalten der ganze Rest
    if abs(n) > 0.05 * h and m * n < 0 and abs(m) <= kann:
        b, e = f
    else:
        m = -math.copysign(min(abs(n) / WR, kann), n)
        b, e = max(0.0, n + m * WR), max(0.0, -n - m * WR)
    l, ab = max(0.0, m), max(0.0, -m)
    return b, e, l, 0.0, ab, s + l / K['rein'] - ab / K['raus']


def kennlinie(T, akku):
    """wie nutzen.kennlinie, aber leer ist der Akku da, wo er aufhoert abzugeben (danach sinkt sein Ladestand noch von selbst, das bekommt niemand mehr heraus): an der Untergrenze des Standorts,
    ohne Angabe wo der Plan aufhoert (BODEN_PLAN_PCT). Gab er darunter schon Strom ab, gilt das. 'angenommen': es gibt keine Angabe.
    'steht': dann blieb er an drei Tagen hoeher stehen, obwohl das Haus Strom brauchte, und gab nie darunter etwas ab. Ob er dort leer war oder ihn jemand festhielt, ist nicht zu
    erkennen, und jede Zahl waere geraten."""
    K = NZ.kennlinie(T, akku)
    if K is None:
        return None
    boden, steht = akku.get('min_pct'), False
    L = sorted(z['soc'] for Z in T.values() for z in Z if z['soc'] is not None and (z['entladen'] or 0.0) > ZEILE_KWH)
    L = L[int(0.01 * len(L)):][:1]
    if boden is None:
        S = []
        for Z in T.values():
            M = [y['soc'] for x, y in zip(Z, Z[1:]) if None not in (y['soc'], x['entladen'], y['entladen'], y['laden'], y['bezug'], y['einsp']) and x['entladen'] > ZEILE_KWH > y['entladen'] and NZ.ohne_akku(y, K) > NZ.NULL_KWH]
            if M and not any(z['stellt'] for z in Z):
                S.append(min(M))
        S.sort()
        steht = any(y <= x + RAND_PCT and x > BODEN_PLAN_PCT + RAND_PCT and all(x <= t + RAND_PCT for t in L) for x, y in zip(S, S[2:]))
    return dict(K, min_pct=min([BODEN_PLAN_PCT if boden is None else boden] + L), angenommen=boden is None, steht=steht)


# ---------------- der gedachte Warmwasserspeicher ----------------
WASSER_K = 0.7         # so weit (K) darf der gedachte Speicher vom echten weg sein und tut noch dasselbe wie er
WASSER_AN = 0.25       # ab diesem Anteil seiner Leistung heizte das Geraet in einer Viertelstunde
OHNE_AKKU = {'rein': 1.0, 'raus': 1.0, 'min_pct': 0.0, 'lade': 0.0, 'entlade': 0.0, 'folgt': ((0.0, 0.0), (0.0, 0.0)), 'steht': False, 'angenommen': False}   # Kennlinie eines Hauses ohne Hausakku
MESS_TAGE = 14         # aus so vielen Tagen davor misst Speicher Leistung und Abschalttemperatur
VERLAUF_N = 48         # so viele Viertelstunden Temperatur gehen in den naechsten Tag mit: laenger ist kein Lauf gegen Legionellen


class Speicher:
    """Ein Speicher mit Warmwasser-Waermepumpe oder Heizstab (basis/warmwasser.py), geheizt wie die App es wollte. Gezapft wird, was wirklich gezapft wurde: er ist um so viel waermer oder kaelter als der echte
    ('weg', K), wie ihm mehr oder weniger Strom zugefuehrt wurde (Strom mal Arbeitszahl), abzueglich dessen, was er dadurch mehr verliert. Ein Fehler in Groesse oder Verbrauch hebt sich so auf.
    Laesst die App das Geraet in Ruhe, heizt es wie wirklich: hoechstens bis dahin, wo es auch wirklich aufhoerte. Strom, der schon darin steckt, braucht es dann nicht mehr."""

    def __init__(self, d, R, stand=None, lang=()):
        """d: warmwasser.lesen, R: [(kWh, Grad am Ende) je Viertelstunde, None: nicht gemessen], stand: ende() des Vortags, lang: solche Reihen frueherer Tage (nur zum Messen)"""
        stand = stand or {}
        self.d, self.R = d, R
        self.weg, self.heizt = stand.get('weg', 0.0), bool(stand.get('heizt'))
        self.t0 = stand.get('t') if stand.get('t') is not None else next((x[1] for x in R if x[1] is not None), None)   # Grad des echten am Anfang
        self.nach = stand.get('nach')   # bis dahin heizt es noch nach, wo das echte schon aufgehoert hat
        self.kw, self.oben = self._messen(list(lang) + [R])
        self.ziel = self._ziele()
        self.t = self.t0   # der echte zuletzt
        self.jetzt_kw, self.i = 0.0, -1

    def _an(self, x):
        return x[0] is not None and x[0] * 4.0 >= WASSER_AN * self.d['kw']

    def _messen(self, L):
        """-> (Leistung im Lauf in kW, wo es aufhoert zu heizen): beides gemessen, wo es genug Laeufe gibt, sonst die Angabe"""
        voll, ende = [], []
        for R in L:
            for a, b, c in zip(R, R[1:], R[2:]):
                if self._an(a) and self._an(b) and self._an(c):
                    voll.append(b[0] * 4.0)
                if self._an(a) and self._an(b) and not self._an(c) and b[1] is not None:
                    ende.append(b[1])
        kw = NZ._mitte(voll) if len(voll) >= 4 else self.d['kw']
        return kw if 0.4 * self.d['kw'] <= kw <= 1.3 * self.d['kw_alle'] else self.d['kw'], NZ._mitte(ende) if len(ende) >= 3 else None

    def _ziele(self):
        """je Viertelstunde, in der es wirklich heizte: so warm wurde es in diesem Lauf"""
        Z, i, R = [None] * len(self.R), 0, self.R
        while i < len(R):
            if not self._an(R[i]):
                i += 1
                continue
            j = i
            while j < len(R) and self._an(R[j]):
                j += 1
            T = [x[1] for x in R[i:j + 1] if x[1] is not None]
            Z[i:j] = [max(T) if T else None] * (j - i)
            i = j
        return Z

    def da(self, i):
        return self.R[i][0] is not None and self.R[i][1] is not None and self.t is not None

    def lauf(self, i, von, h, auftrag):
        """ein Stueck der Viertelstunde i ab dem Anteil von, h lang; auftrag: [Handlung, Wunschtemperatur, eigene Temperatur] oder None (ohne Plan laeuft
        es wie wirklich) -> kWh Strom mehr als wirklich"""
        d, C = self.d, self.d['c_k']
        if von == 0.0 and i > self.i + 1 and self.R[i - 1][1] is not None:   # dazwischen fehlte die Messung am Zaehler
            self.t = self.R[i - 1][1]
        self.i = i
        if not self.da(i):   # ungemessen: beide tun dasselbe, der Unterschied kuehlt ab
            self.weg -= d['ua'] * self.weg * h * 0.25 / C
            if self.R[i][1] is not None and von + h > 1.0 - 1e-9:
                self.t = self.R[i][1]
            return 0.0
        el, t1 = self.R[i]
        u, hoch, eigen = auftrag or (0, None, None)
        Tr = self.t + (t1 - self.t) * (von + h / 2.0)
        T, e_ist, st = Tr + self.weg, el * h, h * 0.25
        D = dict(d, kw=self.kw, kw_alle=max(self.kw, d['kw_alle']) if d['kw_alle'] > d['kw'] else self.kw, hoch_c=hoch, eigen_c=eigen)
        z = max(0.0, el * WW.cop_bei(d, Tr) - (t1 - self.t) * C - d['ua'] * (Tr - WW.RAUM_C) * 0.25) * h
        an = self._an(self.R[i])
        if d['weg'] == 'heben' or auftrag is None:
            ziel = self.ziel[i] if an else self.nach
            if an:
                self.nach = ziel
            e = 0.0
            if ziel is not None and (an or self.weg < -WASSER_K):   # sein eigener Lauf
                fehlt = (ziel + (0.0 if abs(self.weg) < WASSER_K else -0.25) - T) * C + z
                e = e_ist if an and abs(self.weg) < WASSER_K else max(0.0, min((el * h if an else self.kw * st), fehlt / WW.cop_bei(d, T)))
            self.heizt = an and e > 0.0
            if u:
                x, _t, a = WW.schritt(D, T, self.heizt, u, st, z)
                if x > e:
                    e, self.heizt = x, a
        else:
            if self.oben is not None and abs(self.oben - hoch) <= 8.0:
                D['hoch_c'] = self.oben
            vor = i > 0 and self._an(self.R[i - 1])
            gleich = abs(self.weg) < WASSER_K and u and (self.heizt == an or an != vor) and (Tr < D['hoch_c'] + 1.0 if an else Tr > D['hoch_c'] - d['eigen_k'] - 1.0)
            if gleich:
                e, self.heizt = e_ist, an
            else:
                e, _t, self.heizt = WW.schritt(D, T, self.heizt, u, st, z)
        self.weg += (e * WW.cop_bei(d, T) - e_ist * WW.cop_bei(d, Tr) - d['ua'] * self.weg * st) / C
        self.weg = max(5.0 - Tr, min(95.0 - Tr, self.weg))
        self.jetzt_kw = e / st
        if von + h > 1.0 - 1e-9:
            self.t = t1
        return e - e_ist

    def stand(self, i, von):
        """was der Plan von ihm gewusst haette: jetzt, im Anteil von der Viertelstunde i"""
        if not self.da(i):
            return None
        return {'t': round(self.t + (self.R[i][1] - self.t) * von + self.weg, 2), 'heizt': self.heizt, 'kw': self.jetzt_kw}

    def kwh(self):
        """kWh Strom, die wegen des Unterschieds spaeter mehr (negativ) oder weniger noetig sind"""
        return self.weg * self.d['c_k'] / WW.cop_bei(self.d, 50.0)

    def ende(self):
        return {'weg': self.weg, 'heizt': self.heizt, 't': self.t, 'nach': self.nach}


def _ts(x):
    try:
        return dt.datetime.fromisoformat(str(x).replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


class Autos:
    """Die Autos an evcc. evcc fuehrt Modus, Ladeziele und Ladelimit; die App setzt nur die Preisgrenze je Ladepunkt (treiber_evcc PREISGRENZE_V1), und nur die ist hier gedacht: laedt evcc darauf hin vor, steckt im
    Auto mehr als wirklich ('weg', kWh). Danach braucht evcc fuer Mindeststand, Ladeplan und Ladelimit entsprechend weniger. Gefahren wird, was wirklich gefahren wurde. Ohne unsere Grenze
    laedt jedes Auto genau wie wirklich."""

    def __init__(self, R, stand=None):
        """R: {Titel des Ladepunkts: [kWh je Viertelstunde]}, '' der eine, den der Standort nennt"""
        self.R, self.weg = R, dict(stand or {})
        self.ist, self.kw, self.lage = {}, {}, None   # kWh im echten Auto . kW des gedachten . der Plan, aus dem ist stammt

    def _kwh(self, x, i):
        """ohne eigenen Zaehler unter diesem Titel ist es der eine des Standorts, wenn nur dieser Ladepunkt uebrig bleibt"""
        R = self.R.get(x['titel']) or ([y for y in x['alle'] if y not in self.R] == [x['titel']] and self.R.get(''))
        return R[i] if R else None

    def lauf(self, i, h, plan, L, Z):
        """ein Stueck der Viertelstunde i, h lang; plan: welcher Plan gilt, L: seine Lage aus Planer.autos (leer: kein Auto steckt), Z: der Tag -> kWh mehr als wirklich an allen Ladepunkten"""
        self.kw = {}
        if not L:
            return 0.0
        mehr = 0.0
        if self.lage != plan:   # ein Auto, das evcc nicht mehr kennt, hat auch kein Guthaben mehr
            self.weg = {a: y for a, y in self.weg.items() if a in next(iter(L.values())).get('kennt', [a])}
        for n, x in L.items():
            a, v = x['auto'], self._kwh(x, i)
            if self.lage != plan:
                self.ist[a] = x['soc'] / 100.0 * x['kap']
                if a in self.weg:   # mehr als voll geht nicht: es hat wohl unterwegs geladen
                    self.weg[a] = min(self.weg[a], max(0.0, x['kap'] - self.ist[a]))
            if v is None:
                continue
            v *= h
            D, ist, voll = self.weg.get(a, 0.0), self.ist[a], x['kw'] * 0.25 * h
            platz = lambda pct: max(0.0, pct / 100.0 * x['kap'] - ist - D) / EFF_AUTO
            p = Z[i]['preis_ct'] / 100.0 + (x['preis'] - x['ct'] / 100.0 if x.get('preis') is not None and x.get('ct') is not None else 0.0)
            unser = x['grenze'] is not None and p <= x['grenze'] + 1e-9 and not (x['mensch'] is not None and p <= x['mensch'] + 1e-9)
            if unser:
                e = min(max(voll, v), platz(x['limit']))
            elif D <= 1e-6:
                e = v
            elif ist < x['min'] / 100.0 * x['kap'] - 1e-6:
                e = min(v, platz(x['min']))
            elif x['plan_an'] and x['plan'] and v > 0.0:
                e = min(v, self._plan(i, x, platz(x['plan']), Z) * h)
            else:
                e = min(v, platz(x['limit']))
            e = max(e, v - D / EFF_AUTO)   # weniger laedt es nur um das, was schon darin ist
            self.weg[a] = max(0.0, D + EFF_AUTO * (e - v))
            self.ist[a] = ist + EFF_AUTO * v
            self.kw[a] = e / h * 4.0
            mehr += e - v
        self.lage = plan
        return mehr

    def _plan(self, i, x, fehlt, Z):
        """evcc laedt bis zu seinem Ziel in den billigsten Viertelstunden: von denen, in denen es wirklich lud, bleiben die billigsten -> kWh in Viertelstunde i"""
        L = []
        for k in range(i, len(Z)):
            v = self._kwh(x, k)
            if x['plan_bis'] is not None and dt.datetime.fromisoformat(Z[k]['viertel']).timestamp() >= x['plan_bis']:
                break
            if v and Z[k]['preis_ct'] is not None:
                L.append((Z[k]['preis_ct'], -k, v))
        for _p, k, v in sorted(L):
            if -k == i:
                return min(v, max(0.0, fehlt))
            fehlt -= v
        return 0.0

    def stand(self):
        return {a: {'weg': round(x, 3), 'kw': round(self.kw.get(a, 0.0), 3)} for a, x in self.weg.items() if x > 0.01}

    def kwh(self):
        return sum(self.weg.values()) / EFF_AUTO

    def ende(self):
        return {a: round(x, 4) for a, x in self.weg.items() if x > 0.01}


def ladepreis(T):
    """T: [(Tag aus nutzen.ordnen, [kWh des Geraets je Viertelstunde])] -> EUR je kWh, die es in dieser Zeit wirklich gekostet hat: soviel das Haus dabei kaufte, zum Preis der
    Viertelstunde, der Rest kam vom Dach und haette die Verguetung gebracht. 0.0, wenn es nichts verbrauchte: dann ist auch nichts, was es spaeter sparen koennte."""
    kwh = ct = 0.0
    for Z, V in T:
        for z, v in zip(Z, V):
            if v and None not in (z['bezug'], z['preis_ct'], z['verg_ct']):
                b = min(v, z['bezug'])
                kwh, ct = kwh + v, ct + b * z['preis_ct'] + (v - b) * z['verg_ct']
    return max(0.0, ct / kwh / 100.0) if kwh > 0.1 else 0.0


def nah(a, b):
    """hat der Akku in zwei Viertelstunden (kWh hinein, kWh heraus) dasselbe getan? Genauer als NAH kennt niemand seine Regelung."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) <= NAH[0] * max(a + b) + NAH[1]


lagern = NZ.lagern


class Tageslauf:
    """der gedachte Akku an einem Tag. plaene: [(fertig in s seit 1970, Schluessel)], auftraege(Schluessel, Ladestand) -> [(Beginn, Auftrag)] oder None: kein Plan, der alte gilt weiter.
    v: Ladestand des echten am Anfang, A: Autos oder None, gilt: (fertig, Zeilen) des letzten Plans, da: v ist das gemessene Ende der Viertelstunde davor"""
    def __init__(self, Z, G, K, v, plaene, auftraege, gilt=None, da=True, W=None, verlauf=None, A=None, loch=False, schuld=0.0):
        """W: {Geraet: Speicher} oder None, verlauf: {Geraet: [(s seit 1970, Grad)]} vom Vortag; mit W bekommt auftraege() als drittes, was der Plan von ihnen gewusst haette"""
        self.A, self.a_eur = A, 0.0
        self.lager, self.p = {}, None   # {Geraet oder 'auto': lagern()} . mittlerer Preis des Tages in EUR: soviel ist Strom im Hausakku wert
        self.W, self.verlauf, self.w_eur = W or {}, {i: list((verlauf or {}).get(i) or []) for i in W or {}}, 0.0
        self.t = [int(dt.datetime.fromisoformat(z['viertel']).timestamp()) for z in Z]
        self.Z, self.G, self.K, self.plaene, self.auftraege, self.gilt, self.da = Z, G, K, list(plaene), auftraege, gilt, da
        self.v, self.d, self.schuld, w = [], [], schuld, v   # Ladestand des echten vor jeder Viertelstunde . MITGEHEN_V1: so weit bewegte er sich darin, ohne dass Strom floss (was _tag schon einrechnet: 0) . siehe mitgehen()
        for i, z in enumerate(Z):
            self.v.append(v)
            d = 0.0
            if i not in G:
                loch, w = True, w if z['soc'] is None else z['soc']
            elif z['soc'] is None:
                w += z['laden'] / K['rein'] - z['entladen'] / K['raus']
            else:
                d = z['soc'] - w - z['laden'] / K['rein'] + z['entladen'] / K['raus']
                d, w, loch = 0.0 if d < 0.0 and (loch and d < -1.5 or NZ._sprung(z, d, K)) else d, z['soc'], False
            self.d.append(d)
            v = z['soc'] if z['soc'] is not None else v if None in (z['laden'], z['entladen']) else max(min(v, K['min_pct']), min(100.0, v + z['laden'] / K['rein'] - z['entladen'] / K['raus']))
        self.v_ende = v
        self.ohne_plan_s = 0.0
        self.je = {}   # {Geraet: EUR}, mit dem Akkustrom, den es bewegt hat (JE_GERAET_V1)
        self.grenze = 0.0   # EUR Unterschied in Viertelstunden, in denen die App seine Leistung begrenzt haette: da zaehlen auch die Spitzen dazwischen, und die sieht niemand
        self.spur = []   # je gerechneter Viertelstunde: (Beginn, Bezug, Einspeisung, hinein, davon Netz, heraus, Ladestand danach, 'leer', 'voll' oder was die App wollte,
        #   {Geraet: (kWh mehr, EUR mehr)} der Warmwasserspeicher)

    def auftrag(self, t):
        if self.gilt is None or not 0 <= t - self.gilt[0] < PLAN_ALT_S:
            return None
        return next((x for a, x in self.gilt[1] if a <= t < a + VIERTEL_S), None)

    def passt(self, a, n, v, z):
        """kann der echte Akku mit dem Ladestand v in dieser Viertelstunde nach dem Auftrag a gelaufen sein? Nur Auftraege ohne Netzladen. Sonne und Verbrauch wechseln in der Viertelstunde:
        er laedt und entlaedt dann beides, und kurze Spitzen schafft er nicht."""
        l, ab, WR = z['laden'], z['entladen'], NZ.WR
        for w, x in (('halt', ab), ('lade', l)):
            if a.get(w) is not None and x > max(0.0, a[w]) / 4000.0 * (1.0 + NAH[0]) + NAH[1]:
                return False
        if l - max(0.0, -n) / WR > max(NAH[0] * l + NAH[1], min(WECHSEL[0], math.inf if z['pv'] is None else WECHSEL[1] * z['pv'])):
            return False   # mehr als seine Sonne: jemand hat ihn aus dem Netz geladen
        F = schritt(n, v, self.K, a, 1.0)
        a_, b_ = F[2] - F[4], l - ab
        if n > 0.0 and a.get('halt') is not None or n < 0.0 and a.get('lade') is not None:   # gehalten, und das hat er; was sonst noch floss, war der Wechsel
            return ab >= SELBST * F[4] - NAH[1] and l >= SELBST * F[2] - NAH[1]
        return abs(a_ - b_) <= NAH[0] * max(F[2], F[4], l, ab) + NAH[1] or a_ * b_ > 0.0 and abs(b_) >= SELBST * abs(a_)

    def mitgehen(self, i, s, u, gleich=False, teil=1.0, voll=100.0):
        """MITGEHEN_V1: bewegte sich der Ladestand des echten Akkus, ohne dass Strom floss (er verliert im Stehen, seine Anzeige laeuft weg, und wird er voll, springt sie zurueck), geht der gedachte mit. So aendert den
        Unterschied der beiden nur Strom, der verschieden floss. Nach unten nur, bis er leer ist, darunter nur, waehrend der echte steht oder beide dasselbe tun (gleich); was er deshalb nicht mitging, bekommt er beim naechsten Mal nach oben auch nicht."""
        d, z, erl = self.d[i], self.Z[i], 0.0
        if d < 0.0:
            erl, d = -d * (1.0 - teil), d * teil
            unter = 0.0 if gleich or max(z['laden'], z['entladen']) < RUHE_KWH else min(s, u)
            x = max(unter, s + d)
            self.schuld += x - (s + d)
        else:
            x = s + max(0.0, d - self.schuld)
            self.schuld = max(0.0, self.schuld - d)
        if z['soc'] is not None and z['soc'] >= VOLL_PCT:
            self.schuld = erl + (self.schuld if self.v[i] >= VOLL_PCT else 0.0)   # voll ist voll: ab hier zaehlt seine Anzeige neu. Was ihm dort erlassen ist, bekommt er spaeter nicht noch einmal
        return max(0.0, min(voll, x))   # erst mitgehen, dann kappen: laeuft die Anzeige voll oder leer, tun es beide

    def weg(self, i, n, s):
        """fuer nutzen._tag: die Viertelstunde i, geteilt, wo ein neuer Plan fertig wird oder der alte ablaeuft. Tut der gedachte Akku, was der echte tat, gelten dessen Messwerte. Lief der
        echte von selbst, gelten sie auch, gekuerzt um das, was die App nicht erlaubt haette. So macht ein Fehler in Groesse oder Verlusten nur dort etwas aus, wo die App es anders gemacht
        haette. Sonst gilt die Rechnung (schritt)."""
        t, ende, S, s0, teile = self.t[i], self.t[i] + VIERTEL_S, [0.0] * 5, s, []
        zeit, x1, mehr, dazu = {}, s, [0.0] * 5, {}   # x1, mehr: Ladestand und Fluesse, wenn die Geraete anders laufen
        darin = dict({j: w.kwh() for j, w in self.W.items()}, **({'auto': self.A.kwh()} if self.A else {}))
        while t < ende:
            while self.plaene and self.plaene[0][0] <= t:
                f, k = self.plaene.pop(0)
                if self.W or self.A:
                    st = {j: x for j, x in ((j, w.stand(i, (t - self.t[i]) / float(VIERTEL_S))) for j, w in self.W.items()) if x and not x.update(verlauf=self.verlauf[j])}
                    L = self.auftraege(k, x1, dict(st, **({'autos': self.A.stand()} if self.A else {})))
                else:
                    L = self.auftraege(k, s)
                if L is not None:
                    self.gilt = (f, L)
            bis = min([ende] + [p[0] for p in self.plaene[:1]] + ([self.gilt[0] + PLAN_ALT_S] if self.gilt and self.gilt[0] + PLAN_ALT_S > t else []))
            a, h = self.auftrag(t), (bis - t) / float(VIERTEL_S)
            if a is None:
                self.ohne_plan_s += bis - t
            r = schritt(n * h, s, self.K, a or {}, h)
            if self.W or self.A:
                anders = 0.0
                if self.A and a is not None:
                    anders = self.A.lauf(i, h, self.gilt[0], self.gilt[1][0][1].get('a'), self.Z)
                    dazu['auto'] = dazu.get('auto', 0.0) + anders
                for j, w in self.W.items():
                    x = w.lauf(i, (t - self.t[i]) / float(VIERTEL_S), h, ((a or {}).get('w') or {}).get(j))
                    dazu[j] = dazu.get(j, 0.0) + x
                    anders += x
                q = schritt(n * h + anders, x1, self.K, a or {}, h) if anders or x1 != s else r
                mehr, x1 = [x + y - z_ for x, y, z_ in zip(mehr, q, r)], q[5]
            S = [x + y for x, y in zip(S, r)]
            s = r[5]
            wort = next((w for w in ('netz', 'halt', 'lade') if a and a.get(w) is not None), 'frei')
            teile.append((h, wort, a or {}, r))
            zeit[wort] = zeit.get(wort, 0.0) + h
            t = bis
        z, K, v = self.Z[i], self.K, self.v[i]
        x, y = sum(dazu.values()), 100.0 * (self.p or 0.0) * NZ.WR
        ct = (mehr[0] * z['preis_ct'] - mehr[1] * z['verg_ct'] + (mehr[4] - mehr[2]) * y) / x if abs(x) > 0.01 else z['preis_ct']
        for j, w in list(self.W.items()) + ([('auto', self.A)] if self.A else []):
            self.lager[j] = lagern(self.lager.get(j) or [darin[j], darin[j] * (self.p or 0.0)], w.kwh(), min(ct, max(z['preis_ct'], y)))
        ist = (z['laden'], z['entladen'])
        ganz = (z['bezug'], z['einsp'], z['laden'], min(z['laden'], z['bezug']), z['entladen'])
        u = min(s0, K['min_pct'])
        voll = max(K.get('max_pct', 100.0), s0, v, z['soc'] or 0.0)   # AKKU_LADEGRENZE_V1: war der echte darueber, gilt es auch fuer den gedachten
        kann = (s0 >= v or (s0 - u) * K['raus'] >= ist[1]) and (s0 <= v or (voll - s0) * K['rein'] >= ist[0])   # hat der gedachte Akku noch Strom oder Platz genug, um dasselbe zu tun?
        gleich = kann and nah((S[2], S[4]), ist)
        satt = v >= VOLL_PCT and ist[0] > max(RUHE_KWH, ist[1]) and ist[0] - max(0.0, -n) / NZ.WR <= NAH[0] * ist[0] + NAH[1]   # zeigt voll und nimmt noch Sonne
        v_ = min(v, 100.0 - ist[0] / K['rein']) if satt else max(v, min(100.0, K['min_pct'] + ist[1] / K['raus'])) if ist[1] > ist[0] else v   # zeigt er schon voll oder leer und nimmt oder gibt noch, geht seine Anzeige vor
        if kann and not gleich and 'netz' not in zeit and all(self.passt(x[2], n, v_, z) for x in teile):   # der echte lief schon so, wie die App es wollte: haette er auch bei diesem Ladestand dasselbe getan?
            R, x = [0.0] * 5, v
            for h, _w, a, _r in teile:
                r = schritt(n * h, x, K, a, h)
                R, x = [y + q for y, q in zip(R, r)], r[5]
            gleich = nah((S[2], S[4]), (R[2], R[4]))
        if gleich:
            S = list(ganz)
        elif zeit.get('netz', 0.0) < 1.0 and self.passt({}, n, v_, z):
            F, X = schritt(n, v_, K, {}, 1.0), schritt(n, 50.0, K, {}, 1.0)   # war der echte leer oder voll, haette einer mit Strom und Platz so viel mehr getan
            W = [x + y - f for x, y, f in zip(ganz, X, F)]
            W[0], W[1] = max(0.0, W[0]) + max(0.0, -W[1]), max(0.0, W[1]) + max(0.0, -W[0])
            W[3] = min(W[2], W[3])
            S = [0.0] * 5
            for h, wort, a, r in teile:
                if wort == 'netz':
                    S = [x + y for x, y in zip(S, r)]
                    continue
                b, e, l, netz, ab = (h * max(0.0, x) for x in W)
                x = max(0.0, ab - min(max(K['entlade'], z['entladen']) * h, math.inf if a.get('halt') is None else max(0.0, a['halt']) / 4000.0 * h))
                y = max(0.0, l - min(max(K['lade'], z['laden']) * h, math.inf if a.get('lade') is None else max(0.0, a['lade']) / 4000.0 * h))
                y0 = min(y, netz, b * NZ.WR)
                S = [p + q for p, q in zip(S, (b + x * NZ.WR - y0 / NZ.WR, e + (y - y0) * NZ.WR, l - y, max(0.0, min(netz - y0, l - y, b - y0 / NZ.WR)), ab - x))]

        def kappen(S, g=0.0):   # g: so weit geht er gleich noch mit (mitgehen) -> Ladestand danach, S bekommt nur, was der gedachte Akku hergibt und fasst
            s = s0 + S[2] / K['rein'] - S[4] / K['raus']
            if s < u - max(0.0, g):   # so viel war nicht mehr darin: es kommt aus dem Netz
                x = min(S[4], (u - max(0.0, g) - s) * K['raus'])
                S[4] -= x; S[0] += x * NZ.WR
            elif s > voll - min(0.0, g):   # so viel passt nicht mehr hinein: zuerst faellt das Laden aus dem Netz weg, dann geht Sonne hinaus
                x = min(S[2], (s - voll + min(0.0, g)) * K['rein'])
                y = min(x, S[3], S[0] * NZ.WR)
                S[2] -= x; S[3] -= y; S[0] -= y / NZ.WR; S[1] += (x - y) * NZ.WR
            return s
        if any(mehr) and not gleich:   # erst, was schon ohne die Geraete nicht ging: was sie nehmen, kann genau die Sonne sein, die nicht mehr hineinpasste
            kappen(S)
        if any(mehr):   # was die Geraete anders machen, kommt auf das drauf, was gemessen oder gerechnet ist
            k0, a0 = S[0] * z['preis_ct'] - S[1] * z['verg_ct'], S[4] - S[2]
            S = [x + y for x, y in zip(S, mehr)]
            if S[2] < 0.0:
                S[2], S[4] = 0.0, S[4] - S[2]
            if S[4] < 0.0:
                S[4], S[2] = 0.0, S[2] - S[4]
            S[0], S[1] = max(0.0, S[0]) + max(0.0, -S[1]), max(0.0, S[1]) + max(0.0, -S[0])
            k1 = (S[0] * z['preis_ct'] - S[1] * z['verg_ct'] - k0) / 100.0
            ka = (S[4] - S[2] - a0) * (self.p or 0.0) * NZ.WR   # Strom, den die Geraete aus dem Akku nehmen oder darin lassen: soviel ist er am Abend wert
        else:
            k1 = ka = 0.0
        genau_ = gleich and z['soc'] is not None and (self.da if i == 0 else i - 1 in self.G and self.Z[i - 1]['soc'] is not None)
        if genau_:   # sein Ladestand geht mit dem gemessenen, solange beide dasselbe tun
            dv = z['laden'] / K['rein'] - z['entladen'] / K['raus']
            s = s0 + dv + mehr[2] / K['rein'] - mehr[4] / K['raus']
            if any(mehr) and not max(0.0, u - max(0.0, -dv)) <= s <= voll:   # tut er dasselbe wie der echte, geht er mit ihm auch unter die Grenze
                s = kappen(S, self.d[i])
            s = self.mitgehen(i, s, u, True, voll=voll)
        else:
            s = max(min(u, s0), min(voll, kappen(S)))
            s = self.mitgehen(i, s, u, voll=voll, teil=min(1.0, S[2] / z['laden']) if z['laden'] > RUHE_KWH and (z['soc'] or 0.0) >= VOLL_PCT and z['laden'] - max(0.0, -n) / NZ.WR <= NAH[0] * z['laden'] + NAH[1] else 1.0)   # voll, und es fliesst noch Sonne hinein: das verliert der gedachte nur, soweit er ihn auch nahm
        S[3] = max(0.0, min(S[3], S[2], S[0]))
        L = [x[2][w] for x in teile for w in ('halt', 'lade') if x[2].get(w) is not None]
        if L:
            self.grenze += (1.0 if max(L) > 0.0 else GESPERRT) * abs((S[0] - z['bezug']) * z['preis_ct'] - (S[1] - z['einsp']) * z['verg_ct']) / 100.0
        self.spur.append((self.t[i], S[0], S[1], S[2], S[3], S[4], s, 'leer' if s <= K['min_pct'] + RAND_PCT else 'voll' if s >= K.get('max_pct', 100.0) - RAND_PCT else max(zeit, key=zeit.get), {}))
        if dazu:
            ganz_, summe = sum(abs(x) for x in dazu.values()), sum(dazu.values())

            def teile_(k):
                q = k / summe if abs(summe) > 0.2 * ganz_ else z['preis_ct'] / 100.0   # EUR je kWh; nimmt das eine mehr und das andere weniger, kostet das eine und spart das andere
                return {j: x * q + (k - q * summe) * abs(x) / ganz_ for j, x in dazu.items() if x}
            je = teile_(k1)
            for j, x in teile_(k1 + ka).items():
                self.je[j] = self.je.get(j, 0.0) + x
            self.spur[-1][8].update({j: (dazu[j], x) for j, x in je.items()})
            self.a_eur += abs(je.get('auto', 0.0))
            self.w_eur += sum(abs(x) for j, x in je.items() if j != 'auto')
            for j, w in self.W.items():
                if w.da(i):
                    self.verlauf[j].append((ende, round(w.t + w.weg, 1)))
        return tuple(S) + (s,)


def tag_rechnen(Z, K, vor, plaene, auftraege, W=None, A=None, eigen=None):
    """Ein Tag aus nutzen.ordnen mit dem Akku nach der App. vor: Ergebnis 'weiter' des Vortags oder None (dann faengt der gedachte Akku beim echten an)
    W, A: die gedachten Speicher und Autos, eigen: {Geraet oder 'auto': ladepreis}, nur fuer die Unsicherheit. Fehlt heute die Messung eines Geraets, bleibt sein Unterschied vom Vortag stehen, wie er war.
    -> {'mehr' (EUR, die der Tag mit der App mehr gekostet haette), 'um', 'abend', 'morgen' (EUR davon fuer den Unterschied im Akku am Abend, und was davon schon am Vortag stand), 'spur', 'ohne_plan_s', 'weiter'}"""
    G = {i for i, z in enumerate(Z) if NZ.heil(z) and NZ._hat_akku(z)}
    soc = [z['soc'] for z in Z if z['soc'] is not None]
    if vor is None:
        erst = next(i for i, z in enumerate(Z) if z['soc'] is not None)
        s0 = soc[0] - (Z[erst]['laden'] or 0.0) / K['rein'] + (Z[erst]['entladen'] or 0.0) / K['raus']   # ein Ladestand steht am Ende seiner Viertelstunde
        vor = {'s': s0, 'v': s0, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': erst == 0}
    L = Tageslauf(Z, G, K, vor['v'], plaene, auftraege, vor['gilt'], vor['da'], W, vor.get('verlauf'), A, vor['loch'], vor.get('schuld') or 0.0)
    p = sum(Z[i]['preis_ct'] for i in G) / len(G) / 100.0
    L.p, L.lager = p, {j: list(x) for j, x in (vor.get('lager') or {}).items()}
    eur, s, um, loch = NZ._tag(Z, G, K, vor['s'], vor['v'], vor['loch'], None, L.weg, p=p)
    rest = (L.v_ende - s) * K['raus'] * NZ.WR * p - sum(x[1] for x in L.lager.values())
    offen = sum(max(abs(x[1] - x[0] * y) for y in (p, (eigen or {}).get(j, p))) for j, x in L.lager.items())
    teil = sum(Z[i]['bezug'] * Z[i]['preis_ct'] - Z[i]['einsp'] * Z[i]['verg_ct'] for i in G) / 100.0
    netz = {i: min(Z[i]['laden'], Z[i]['bezug']) for i in G}
    um_ist = sum((Z[i]['entladen'] + netz[i]) * Z[i]['preis_ct'] - (Z[i]['laden'] - netz[i]) * Z[i]['verg_ct'] for i in G) / 100.0
    je = {j: L.je.get(j, 0.0) - L.lager[j][1] + ((vor.get('lager') or {}).get(j) or [0.0, 0.0])[1] for j in L.lager}   # was davon an welchem Geraet liegt, der Vorrat zum bezahlten Preis
    je['akku'] = eur - teil + rest - vor['rest'] - sum(je.values())
    T = {int(dt.datetime.fromisoformat(z['viertel']).timestamp()): z for z in Z}
    luecke = eur - sum(x[1] * T[x[0]]['preis_ct'] - x[2] * T[x[0]]['verg_ct'] for x in L.spur) / 100.0
    return {'je': je, 'luecke': luecke, 'mehr': eur - teil + rest - vor['rest'], 'um': um - um_ist, 'abend': rest, 'morgen': -vor['rest'], 'spur': L.spur, 'ohne_plan_s': L.ohne_plan_s, 'grenze': L.grenze, 'w_eur': L.w_eur, 'a_eur': L.a_eur, 'offen': offen,
            'weiter': {'s': s, 'v': L.v_ende, 'rest': rest, 'loch': loch, 'schuld': L.schuld, 'gilt': L.gilt, 'da': len(Z) - 1 in G and Z[-1]['soc'] is not None,
                       'lager': L.lager, 'wasser': dict(vor.get('wasser') or {}, **{j: w.ende() for j, w in L.W.items()}), 'verlauf': dict(vor.get('verlauf') or {}, **{j: x[-VERLAUF_N:] for j, x in L.verlauf.items()}),
                       'autos': A.ende() if A else vor.get('autos') or {}}}


# ---------------- was die App wann anders gemacht haette ----------------
def _zeile_art(d, warum=''):
    """d: Unterschied einer Viertelstunde (Bezug, Einspeisung, Sonne in den Akku, Netz in den Akku, heraus) gedacht minus gemessen, warum: aus Tageslauf.spur -> was der Akku anders macht, oder None"""
    _b, _e, sonne, netz, ab = d
    k = max((sonne, netz, ab), key=abs)
    if abs(k) < ZEILE_KWH:
        return None
    name = ('sonne', 'netz', 'haus')[(sonne, netz, ab).index(k)] + ('_mehr' if k > 0 else '_weniger')
    return {('haus_weniger', 'leer'): 'haus_leer', ('sonne_weniger', 'voll'): 'sonne_voll'}.get((name, warum), name)   # das hat niemand so entschieden, es ging nicht mehr


def zeilen(Z, spur, morgen, abend, luecke=0.0):
    """Der Tag in hoechstens ZEILEN_MAX Zeilen und dem, was uebrig bleibt -> [{'art', 'von', 'bis' ('HH:MM'), 'ct' (mittlerer Preis der Zeit), 'kwh', 'eur' (so viel mehr haette es gekostet)}].
    art: haus_weniger (Akku geschont), haus_leer (Akku schon leer), haus_mehr (Akku genutzt), netz_mehr / netz_weniger (aus dem Netz geladen oder nicht), sonne_mehr / sonne_weniger, sonne_voll
    (Akku schon voll), wasser_mehr / wasser_weniger (das Geraet 'wer' heizte mehr oder weniger als wirklich), auto_mehr / auto_weniger (an den Ladepunkten), 'morgen' (Unterschied im Akku vom Vortag, dort schon gezaehlt), 'klein' (alles uebrige), 'abend' (Unterschied im Akku am Abend). Die Betraege ergeben zusammen genau den Unterschied des Tages, auf den Cent."""
    T, L = {int(dt.datetime.fromisoformat(z['viertel']).timestamp()): z for z in Z}, []
    for t, b, e, l, netz, ab, _s, w, *g in spur:
        z, geraete = T[t], g[0] if g else {}
        n0 = min(z['laden'], z['bezug'])
        d = (b - z['bezug'], e - z['einsp'], (l - netz) - (z['laden'] - n0), netz - n0, ab - z['entladen'])
        eur = (d[0] * z['preis_ct'] - d[1] * z['verg_ct']) / 100.0
        art = _zeile_art(d, w)
        X = [(art, None, 0.0 if art is None else abs(d[{'s': 2, 'n': 3, 'h': 4}[art[0]]]), eur - sum(x[1] for x in geraete.values()))]
        X += [(None if abs(k) < ZEILE_KWH else ('auto' if j == 'auto' else 'wasser') + ('_mehr' if k > 0 else '_weniger'), j, abs(k), x) for j, (k, x) in sorted(geraete.items())]
        for art, j, kwh, eur in X:
            v = next((x for x in reversed(L) if x['art'] == art and x['wer'] == j and t - x['t1'] <= ZEILE_LOCH_S), None) if art else None
            if v is None:
                L.append({'art': art, 'wer': j, 't0': t, 't1': t + VIERTEL_S, 'kwh': kwh, 'eur': eur, 'p': [z['preis_ct']]})
            else:
                v['t1'] = t + VIERTEL_S; v['kwh'] += kwh; v['eur'] += eur; v['p'].append(z['preis_ct'])
    gross = sorted((x for x in L if x['art'] and abs(x['eur']) >= ZEILE_EUR), key=lambda x: -abs(x['eur']))[:ZEILEN_MAX]
    uhr = lambda t: dt.datetime.fromtimestamp(t).strftime('%H:%M')
    out = [{'art': x['art'], **({'wer': x['wer']} if x['wer'] not in (None, 'auto') else {}), 'von': uhr(x['t0']), 'bis': uhr(x['t1']), 'ct': round(sum(x['p']) / len(x['p']), 1), 'kwh': round(x['kwh'], 1), 'eur': round(x['eur'], 2)} for x in sorted(gross, key=lambda x: x['t0'])]
    ganz = round(sum(x['eur'] for x in L) + morgen + abend + luecke, 2)   # luecke: EUR aus Messluecken, sie stehen bei 'klein'
    morgen, abend = (0.0, 0.0) if abs(morgen + abend) < ZEILE_EUR else (round(morgen, 2), round(abend, 2))   # morgens derselbe Unterschied im Akku wie abends: dazu ist nichts zu sagen
    klein = round(ganz - morgen - abend - sum(x['eur'] for x in out), 2)
    zu = lambda a, x: [{'art': a, 'eur': x}] if x else []
    return zu('morgen', morgen) + out + zu('klein', klein) + zu('abend', abend)


# ---------------- Dateien ----------------
GRUENDE = ('gestellt', 'messung', 'plan', 'null', 'akku', 'boden', 'fehler')   # die App stellte selbst . Messwerte fehlen . Plaene fehlen . die Anlage darf nicht einspeisen . kein Hausakku mit bekannter Groesse . seine Untergrenze ist nicht angegeben und nicht zu erkennen . die Rechnung brach ab
NOCHMAL = ('null', 'akku', 'boden')   # das kann sich klaeren: solche Tage sieht jeder Lauf neu an
VERSUCHE = 3          # so oft rechnet er einen Tag, an dem die Rechnung abbrach, hoechstens einmal am Tag
WEITER = ('s', 'v', 'rest', 'loch', 'gilt', 'da', 'lager')   # was ein Tag an den naechsten gibt (tag_rechnen)


def tage_lesen(pf):
    """mitapp.json -> {Tag: {'d', 'rechnung', 'grund' oder 'ist', 'mit', 'um', 'unsicher', 'zeilen'}}. Fehlt sie oder ist sie nicht zu lesen: {}; ein kaputter Tag faellt weg. Wirft nie."""
    def heil(x):
        try:
            W = [x['ist'], x['mit'], x['um'], x.get('unsicher', 0.0)]
            return all(isinstance(w, (int, float)) and math.isfinite(w) for w in W) and W[3] >= 0.0
        except (LookupError, OverflowError):
            return False
    try:
        with open(pf, encoding='utf-8') as f:
            T = json.load(f)['tage']
        return {d: x for d, x in T.items() if isinstance(x, dict) and TAG_RE.match(d) and (x.get('grund') in GRUENDE or heil(x))}
    except (OSError, ValueError, LookupError, TypeError, AttributeError):
        return {}


def offen_lesen(pf):
    """So viele Tage nennt mitapp.json als offen, 0 ohne Datei oder Zahl. Wirft nie."""
    try:
        with open(pf, encoding='utf-8') as f:
            return int(json.load(f)['offen'])
    except (OSError, ValueError, LookupError, TypeError, OverflowError):
        return 0


def _schreiben(pf, text):
    os.makedirs(os.path.dirname(pf), exist_ok=True)
    with open(pf + '.tmp', 'w', encoding='utf-8', newline='') as f:
        f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(pf + '.tmp', pf)


def haus_lesen(pf):
    """was mitapp.json ueber den Standort sagt: {'namen': {Geraet: Name}, 'nicht': [[Name, Grund aus NICHT]]}. Wirft nie."""
    try:
        with open(pf, encoding='utf-8') as f:
            H = json.load(f)['haus']
        return {'namen': {str(k): str(v) for k, v in H['namen'].items()}, 'nicht': [[str(a), str(b)] for a, b in H['nicht'] if b in NICHT]}
    except (OSError, ValueError, LookupError, TypeError, AttributeError):
        return {'namen': {}, 'nicht': []}


def tage_schreiben(pf, D, offen, heute, haus=None):
    """offen: so viele Tage fehlen noch (start.py gibt dann den naechsten Platz im Takt), haus: wie haus_lesen, None: wie es dort steht"""
    haus = haus or haus_lesen(pf)
    ab = (heute - dt.timedelta(days=TAGE_MAX)).isoformat()
    _schreiben(pf, json.dumps({'fassung': FASSUNG, 'offen': offen, 'haus': haus, 'tage': {d: D[d] for d in sorted(D) if d >= ab}}, sort_keys=True, allow_nan=False))


def geraete_lesen(pf):
    """modell/geraete.csv -> {Geraet: {Beginn der Viertelstunde wie in kosten.csv: (kWh | None, Grad am Ende | None)}}; {} ohne Datei. Wirft nie."""
    G = {}
    try:
        with open(pf, encoding='utf-8', newline='') as f:
            for z in csv.DictReader(f):
                if z.get('viertel') and z.get('ding'):
                    G.setdefault(z['ding'], {})[z['viertel']] = (NZ._z(z.get('kwh')), WW.glaubhaft(NZ._z(z.get('t_c'))))   # FUEHLER_NULL_V1: 0 Grad waren sonst geschenkte Waerme
    except (OSError, ValueError, csv.Error):
        pass
    return G


def stand_lesen(pf):
    try:
        with open(pf, encoding='utf-8') as f:
            S = json.load(f)
        return S if isinstance(S, dict) and S.get('fassung') == FASSUNG and S.get('rechnung') == RECHNUNG else {}
    except (OSError, ValueError):
        return {}


# ---------------- der Lauf ----------------
class OhnePlaner(Exception):
    """der Verteiler laesst sich nicht laden: dieser Lauf sagt nichts ueber irgendeinen Tag"""


class Spaet(Exception):
    """die Zeit dieses Laufs ist um: was gerechnet ist, steht im Stand, der naechste Lauf macht dort weiter"""


def tag_grund(Z, K):
    """warum es fuer diesen Tag (Zeilen aus nutzen.ordnen) keinen Vergleich gibt (GRUENDE), oder None"""
    if any(z['stellt'] for z in Z):
        return 'gestellt'
    if not NZ.zaehlt(Z):
        return 'messung'
    if K is None or not any(z['soc'] is not None for z in Z):
        return 'akku'
    if K['steht']:
        return 'boden'
    return None if NZ._da(Z, 'laden', 'entladen', 'soc') else 'messung'


def nur_gezeigt(E, d):
    """steht in diesem Mitschnitt, was die Rechnung fuers Warmwasser vom Geraet d wusste, und zeigte die App dort nur? Stellt sie es schon wirklich, ist nichts zu denken."""
    ein = E.get('wasser_ein') or {}
    return str(d['id']) in (ein.get('m') or {}) and (ein.get('zeigt') is True or ((E.get('wasser') or {}).get(d['stellweg']) or {}).get('stellt') is False)


def plan_fertig(name, pf):
    """wann der Plan zu diesem Mitschnitt beim Geraet war, in s seit 1970. Der Name traegt die Ortszeit, zu der die Rechnung begann; geschrieben wird die Datei, wenn sie fertig ist."""
    t = dt.datetime.strptime(name, '%Y%m%d_%H%M%S')
    j = t.timestamp()
    if j != t.replace(fold=1).timestamp():   # die Stunde, die es im Herbst zweimal gibt
        try:
            j = mitschnitt_lesen(pf)['jetzt'].timestamp()
        except Exception:   # noqa: BLE001 -- nicht zu lesen: ist auch kein Plan
            pass
    d = os.stat(pf).st_mtime - j
    return j + (d if 0.0 <= d < PLANEN_MAX_S else PLANEN_S) + STELLEN_S


def lauf(heim, heute, planer, akku, frist=math.inf, uhr=time.monotonic, melde=lambda s: None, wasser=(), autos=(), stellbar=True):
    """wasser: die Geraete aus warmwasser.lesen, die mitzaehlen (was_zaehlt), autos: die Ladepunkte an evcc, die mitzaehlen (ladepunkte), stellbar: kann die App den Hausakku hier stellen? Rechnet jeden fehlenden Tag der letzten TAGE_ZURUECK, der aelteste zuerst. planer() -> Planer (erst, wenn einer gebraucht wird), akku: nutzen.angaben, frist: gegen uhr().
    -> (Zeilen je Tag, Zahl neuer Tage, noch offene Tage). Der gedachte Akku laeuft nur von einem gerechneten Tag in den naechsten durch. Stellt die App inzwischen selbst, rechnet er
    nichts mehr nach."""
    pf, ps, ordner = os.path.join(heim, TAG_REL), os.path.join(heim, STAND_REL), os.path.join(heim, EINGANG_REL)
    T = NZ.ordnen(NZ.roh_lesen(os.path.join(heim, NZ.ROH_REL)))
    ab = (heute - dt.timedelta(days=TAGE_ZURUECK)).isoformat()
    D, S, neu, P = tage_lesen(pf), stand_lesen(ps), 0, None
    da = [d for d in sorted(T) if ab <= d < heute.isoformat()]
    offen = lambda d: d not in D or D[d].get('rechnung') != RECHNUNG or D[d].get('grund') in NOCHMAL or D[d].get('grund') == 'fehler' and D[d].get('versuche', 0) < VERSUCHE and D[d].get('am') != heute.isoformat()

    def fertig():   # was angefangen war, wird nicht mehr gebraucht, und die App muss nicht noch einmal laufen
        if S.pop('halb', None):
            _schreiben(ps, json.dumps(S))
        if offen_lesen(pf):
            tage_schreiben(pf, D, 0, heute)

    leer = all(z[k] is None for d in da for z in T[d] for k in ('laden', 'entladen', 'soc'))
    null = NZ._null(T)   # mit dem wirklichen Akku, auch wenn er gleich nicht mehr mitrechnet
    ohne = not stellbar or not akku.get('kap_kwh') and not any(z['soc'] is not None or z['laden'] or z['entladen'] for d in da for z in T[d])   # ein Haus ohne Hausakku, oder mit einem, den die App nicht stellt: er bleibt im Zaehler, wie er lief
    mehr = bool(wasser or autos)
    if ohne and mehr:
        T = {d: [dict(z, laden=0.0, entladen=0.0, soc=50.0) for z in Z] for d, Z in T.items()}
    dabei = ([] if ohne else ['akku']) + sorted(str(g['id']) for g in wasser) + (['auto'] if autos else [])
    stellt = any(z['stellt'] for z in T[da[-1]]) if da else False
    raus = [] if stellt else [d for d, x in D.items() if not x.get('grund') and not set(x.get('zaehlt', ['akku'])) <= set(dabei)]
    if raus and not (leer and not mehr):   # da zaehlte etwas mit, das die App hier nicht mehr stellt: diese Tage werden ohne es neu gerechnet
        D = {d: x for d, x in D.items() if d not in raus}
        S.pop('abend', None)
        _schreiben(ps, json.dumps(S))
        tage_schreiben(pf, D, 0, heute)
    if not any(map(offen, da)) or (leer or ohne) and not mehr:   # nichts zu tun
        fertig()
        return D, 0, 0
    K0 = dict(OHNE_AKKU) if ohne else kennlinie(T, akku)
    G = geraete_lesen(os.path.join(heim, GERAETE_REL)) if mehr else {}
    reihe = lambda j, d: [G.get(j, {}).get(z['viertel'], (None, None)) for z in T[d]]
    weg = 'null' if null else 'boden' if K0 and K0['steht'] else None
    if weg and not stellt and any(not D[d].get('grund') for d in da if d in D):   # erst jetzt zu erkennen: dann waeren auch die Tage davor geschoent
        D = {d: x if x.get('grund') or d not in da else {'d': d, 'grund': weg, 'rechnung': RECHNUNG} for d, x in D.items()}
        S.pop('abend', None)
        _schreiben(ps, json.dumps(S))
        tage_schreiben(pf, D, 0, heute)
    faellig = [(d, 'gestellt' if any(z['stellt'] for z in T[d]) else 'null' if null else tag_grund(T[d], K0)) for d in da if offen(d)]
    faellig = [(d, g) for d, g in faellig if not (g and D.get(d, {}).get('grund') == g and D[d].get('rechnung') == RECHNUNG) and not (stellt and g is None)]
    if not faellig:
        fertig()
        return D, 0, 0
    dauer, gerechnet = 0.0, 0   # der laengste Plan dieses Laufs, und wie viele es waren

    def sichern(offen_):
        _schreiben(ps, json.dumps(dict(S, fassung=FASSUNG, rechnung=RECHNUNG)))
        tage_schreiben(pf, D, offen_, heute)

    def rechne(d, Z, V, rest):
        """ein Tag -> seine Zeile; V: Stand vom Vortag oder None"""
        nonlocal P, dauer, gerechnet
        tag, x = dt.date.fromisoformat(d), {'d': d, 'grund': None, 'rechnung': RECHNUNG}
        schluessel = json.dumps([d, V, dabei, len(Z), round(sum(z['bezug'] or 0.0 for z in Z), 6)], sort_keys=True)
        W = S.get('halb')
        if not (isinstance(W, dict) and W.get('schluessel') == schluessel and isinstance(W.get('plaene'), dict) and isinstance(W.get('K'), dict)):
            W = {'schluessel': schluessel, 'plaene': {}, 'K': K0}
        K, merk, fehler, zuletzt = W['K'], {'m': (V or {}).get('merk') or {}}, [0], uhr()   # die Kennlinie bleibt fuer den ganzen Tag die, mit der er angefangen hat
        M = mitschnitte(ordner, tag, tag)
        if V is None:   # der Plan vom Abend davor gilt um Mitternacht noch
            M = mitschnitte(ordner, tag - dt.timedelta(days=1), tag - dt.timedelta(days=1))[-1:] + M

        def auftraege(k, soc, stand=None):
            nonlocal P, dauer, gerechnet, zuletzt
            n, p = k
            if n not in W['plaene']:
                t0 = uhr()
                if t0 - zuletzt >= SICHERN_S:
                    S['halb'], zuletzt = W, t0
                    sichern(rest)
                if gerechnet and t0 + dauer >= frist:   # einen schafft jeder Lauf, sonst kaeme ein langsamer Rechner nie weiter
                    S['halb'] = W
                    raise Spaet
                if P is None:
                    try:
                        P = planer()
                    except Exception as e:   # noqa: BLE001
                        raise OhnePlaner('%s: %s' % (type(e).__name__, str(e)[:150]))
                try:
                    L, m = P.auftraege(mitschnitt_lesen(p, A is not None), soc, merk['m'], *([stand] if stand is not None else []))
                    W['plaene'][n] = json.loads(json.dumps([L, m]))
                except Exception as e:   # noqa: BLE001 -- ein Mitschnitt, mit dem dieser Verteiler nicht rechnen kann, ist kein Plan
                    W['plaene'][n] = None
                    melde('%s: %s: %s' % (n, type(e).__name__, str(e)[:120]))
                dauer, gerechnet = max(dauer, uhr() - t0), gerechnet + 1
            if W['plaene'][n] is None:
                fehler[0] += 1
                return None
            L, merk['m'] = W['plaene'][n]
            return L
        Ws, nicht, A, R_ = {}, {}, None, []   # die gedachten Speicher, was heute nicht mitzaehlt, die gedachten Autos
        if mehr:
            for _n, p in M[:1] + M[-1:]:
                try:
                    R_.append(mitschnitt_lesen(p)['E'])
                except Exception:   # noqa: BLE001 -- nicht zu lesen: ist auch kein Plan
                    pass
        if autos:
            heute_ = {z['viertel'] for z in T[d]}
            L_ = {j[5:]: [x_[0] for x_ in reihe(j, d)] for j in G if j.startswith('auto:') and (j in autos or not heute_.isdisjoint(G[j]))}   # einen umbenannten gibt es ab dem Tag nicht mehr
            if not any('auto_mit' in E for E in R_):
                nicht['auto'] = 'aufzeichnung'
            elif not L_ or set(autos) - {'auto:' + j for j in L_} or any(sum(1 for y in x_ if y is None) > NZ.LUECKE for x_ in L_.values()):
                nicht['auto'] = 'messung'
            elif any(E.get('auto_mit') for E in R_):
                A = Autos(L_, ((V or {}).get('weiter') or {}).get('autos'))
        for g in wasser:
            j = str(g['id'])
            r_ = reihe(j, d)
            if sum(1 for a, b in r_ if None in (a, b)) > NZ.LUECKE:
                nicht[j] = 'messung'
            elif not any(nur_gezeigt(E, g) for E in R_):
                if not any(j in ((E.get('wasser_ein') or {}).get('m') or {}) for E in R_):   # sonst stellt sie es schon selbst: das rechnet basis/gestellt.py (WASSER_GESTELLT_V1), wie bei den Autos
                    nicht[j] = 'aufzeichnung'
            else:
                Ws[j] = Speicher(g, r_, ((V or {}).get('weiter', {}).get('wasser') or {}).get(j), [reihe(j, x_) for x_ in da if x_ < d][-MESS_TAGE:])
        davor = [x_ for x_ in da if x_ <= d][-MESS_TAGE:]
        kosten = lambda js: ladepreis([(T[x_], V_) for x_ in davor for j in js for V_ in [[y[0] for y in reihe(j, x_)]]])
        eigen = dict({j: kosten([j]) for j in Ws}, auto=kosten([j for j in G if j.startswith('auto:')]))
        R = tag_rechnen(Z, K, (V or {}).get('weiter'), sorted((plan_fertig(n, p), (n, p)) for n, p in M), auftraege, Ws, A, eigen)
        if fehler[0]:
            melde('%s: %d von %d Mitschnitten nicht zu rechnen' % (d, fehler[0], len(M)))
        if R['ohne_plan_s'] > OHNE_PLAN_MAX_S:
            return dict(x, grund='fehler' if fehler[0] else 'plan')
        ist = sum(z['bezug'] * z['preis_ct'] - z['einsp'] * z['verg_ct'] for z in Z if NZ.heil(z)) / 100.0
        x.update(ist=round(ist, 5), mit=round(ist + R['mehr'], 5), um=round(R['um'], 5), unsicher=round(UNSICHER['grenze'] * R['grenze'] + (UNSICHER['boden'] if K0.get('angenommen') else 0.0) + UNSICHER['wasser'] * R['w_eur'] + UNSICHER['auto'] * R['a_eur'], 5), zeilen=zeilen(Z, R['spur'], R['morgen'], R['abend'], R['luecke']))
        x['je'] = {j: round(y, 5) for j, y in R['je'].items()}   # JE_GERAET_V1: nur EUR, so darf es ins Protokoll
        if mehr:
            x.update(zaehlt=([] if ohne else ['akku']) + sorted(Ws) + (['auto'] if A else []), nicht=nicht, rest=round(R['offen'], 5))
        if V is None:
            x['neu'] = True   # schliesst nicht an den Vortag an
        S['abend'] = {'d': d, 'ohne': ohne, 'weiter': R['weiter'], 'merk': merk['m']}
        return x

    for j, (d, grund) in enumerate(faellig):
        x = {'d': d, 'grund': grund, 'rechnung': RECHNUNG}
        if grund is None:
            V = S.get('abend')
            V = V if isinstance(V, dict) and V.get('ohne') == ohne and V.get('d') == (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat() and isinstance(V.get('weiter'), dict) and all(k in V['weiter'] for k in WEITER) else None
            try:
                x = rechne(d, T[d], V, len(faellig) - j)
            except Spaet:
                sichern(len(faellig) - j)
                return D, neu, len(faellig) - j
            except OhnePlaner:
                raise
            except Exception as e:   # noqa: BLE001 -- ein Tag haelt die anderen nicht auf
                melde('%s: %s: %s' % (d, type(e).__name__, str(e)[:120]))
                x['grund'] = 'fehler'
                S.pop('abend', None)
        S.pop('halb', None)
        if x['grund'] == 'fehler':
            x.update(am=heute.isoformat(), versuche=(D.get(d) or {}).get('versuche', 0) + 1)
        if x['grund'] in ('plan', 'fehler') and d in D and not D[d].get('grund'):
            x = dict(D[d], rechnung=RECHNUNG, alt=D[d].get('alt', D[d].get('rechnung', 1)))   # 'alt': mit dieser Rechnung entstand die Zahl; die Mitschnitte sind weg, seit anders gerechnet wird: besser die alte Zahl als keine
        D[d] = x
        neu += 1
        if grund is None or j == len(faellig) - 1:
            sichern(len(faellig) - j - 1)
    return D, neu, 0


# ---------------- fuer die Seite ----------------
def genau(L):
    """so viele EUR kann die Summe dieser Tage danebenliegen (gemessen an nachgebauten Haeusern, siehe UNSICHER). Der offene Rest zaehlt am letzten Tag jeder Folge: am naechsten faengt die Rechnung neu an"""
    return UNSICHER['fest'] + UNSICHER['tag'] * len(L) + UNSICHER['wr'] * abs(sum(x['um'] for x in L)) + sum(x.get('unsicher', 0.0) for x in L) + UNSICHER['rest'] * sum(x.get('rest', 0.0) for x, y in zip(L, L[1:] + [None]) if x.get('rest') and (y is None or y.get('neu') or (dt.date.fromisoformat(y['d']) - dt.date.fromisoformat(x['d'])).days != 1))


def anzeige(pf, heute, stellt=False):
    """mitapp.json, stellt: stellt die App gerade selbst? -> None (nichts gerechnet, oder die App stellt schon immer selbst) oder {'tage': [{'d', 'ist', 'mit', 'zeilen'}] der letzten TAGE_ZURUECK Tage mit Vergleich,
    'summe': {'m' (Tage), 'ist', 'mit', 'genau'} oder None, 'vergleich': gibt es genug Tage, 'noch': so viele fehlen, 'jetzt': die App zeigt gerade nur (sonst sind es Tage von frueher),
    'grund': warum es an den letzten Tagen keinen Vergleich gab (GRUENDE) oder None,
    'zaehlt': [Name] was in der Summe mitzaehlt ('akku' und 'auto' bleiben so stehen), 'teils': [[Name, an so vielen der Tage]], was davon nicht an allen Tagen mitzaehlte, 'nicht': [[Name, Grund aus NICHT oder NICHT_TAG]] was die App hier stellen kann und noch nicht mitzaehlt}."""
    ab = (heute - dt.timedelta(days=TAGE_ZURUECK)).isoformat()
    A = [x for d, x in sorted(tage_lesen(pf).items()) if ab <= d < heute.isoformat()]
    L = [x for x in A if not x.get('grund')]
    if not A or not L and stellt:
        return None
    c = lambda x: round(x, 2)
    S = {'m': len(L), 'ist': c(sum(x['ist'] for x in L)), 'mit': c(sum(x['mit'] for x in L)), 'genau': c(genau(L))} if L else None
    G = [x.get('grund') for x in A[-3:]]
    haus, letzter = haus_lesen(pf), L[-1] if L else {}
    name = lambda j: j if j in ('akku', 'auto') else haus['namen'].get(j, j)
    alle = [j for x in reversed(L) for j in x.get('zaehlt', ['akku'])]   # was in der Summe steckt, auch wenn am letzten Tag Messwerte fehlten
    zaehlt = [j for i, j in enumerate(alle) if j not in alle[:i] and (j in ('akku', 'auto') or j in haus['namen'] or j in letzter.get('zaehlt', []))]
    teils = [[name(j), n] for j, n in ((j, sum(1 for x in L if j in x.get('zaehlt', ['akku']))) for j in zaehlt) if n < len(L)]
    nicht = [[name(j), g] for j, g in sorted((letzter.get('nicht') or {}).items()) if g in NICHT_TAG and j not in zaehlt and (j == 'auto' or j in haus['namen'])]
    return {'tage': [{'d': x['d'], 'ist': c(x['ist']), 'mit': c(x['mit']), 'zeilen': x.get('zeilen') or []} for x in L], 'summe': S, 'vergleich': len(L) >= TAGE_MIN, 'noch': max(0, TAGE_MIN - len(L)),
            'jetzt': not stellt, 'grund': G[-1] if G[-1] != 'gestellt' and all(G) else None,
            'zaehlt': [name(j) for j in zaehlt], 'teils': teils, 'nicht': nicht + haus['nicht']}


NICHT_TAG = ('messung', 'aufzeichnung')   # und an einem einzelnen Tag: Messwerte fehlten . die Mitschnitte sind aelter als diese Rechnung
NICHT = ('groesse', 'strom', 'fuehler', 'heizung', 'geraet')   # warum etwas nicht mitzaehlt, das die App hier stellen kann: Speichergroesse nicht eingetragen . keine Strommessung . keine Temperatur . dafuer
#   braeuchte es ein Modell von Haus und Puffer . wann es ohne die App angefangen haette, weiss niemand


def ladepunkte(anlage, S=None, weitere=None):
    """die Autos an evcc, wo die App dort den Rahmen stellen kann. S, weitere: grundlast.standort_lesen und ladepunkte_gemerkt -> ({'auto:' oder 'auto:<Titel>': Leistungsmessung in HA}, None) oder ({}, None: hat die
    App hier nichts zu stellen, 'strom': ein Ladepunkt hat keine Messung)"""
    try:
        if not anlage.hat_platz('auto') or anlage.stellweg('evcc_rahmen').get('steller') != 'eigen':
            return {}, None
    except (KeyError, ValueError):
        return {}, None
    if S is None:
        import grundlast
        S, weitere = grundlast.standort_lesen(), grundlast.ladepunkte_gemerkt()
    e = next((x[1] for x in S.get('abzug') or () if x[0] == 'auto.w'), None)
    if not isinstance(e, str) or not all(x['entity'] for x in weitere or ()):
        return {}, 'strom'
    return dict({'auto:': e}, **{'auto:' + x['titel'][:40]: x['entity'] for x in weitere or ()}), None


def was_zaehlt(anlage):
    """E334: gezaehlt wird nur, was die App in genau diesem Haus stellen kann. anlage: das Modul basis.anlage -> ([Geraet aus warmwasser.lesen, das mitzaehlt], {Ladepunkt: Messung} der Autos an evcc (ladepunkte), stellt sie den
    Hausakku?, [(Name, Grund aus NICHT)]). Was sie hier nicht stellen kann (kein Stellweg, nur Anzeige, ein anderer fuehrt es), steht nirgends."""
    def stellt(name):
        try:
            return anlage.stellweg(name)['steller'] not in (None, 'niemand')
        except (KeyError, ValueError):
            return False
    L, N, W = [], [], {str(d['id']): d for d in WW.geraete(anlage)}
    for x in anlage.dinge():
        if not isinstance(x.get('geraet'), dict):
            continue
        i, g = str(x.get('id')), x['geraet']
        if not stellt(g.get('stellweg') or 'ding_%s' % i):
            continue
        d, name = W.get(i), g.get('name') or i
        if d:
            fehlt = 'strom' if not WW.eigener_zaehler(d, W.values()) else 'fuehler' if not d['fuehler'] else None
            if fehlt:
                N.append((name, fehlt))
            else:
                L.append(d)
        else:
            N.append((name, 'groesse' if g.get('vorlage') in ('ww_waermepumpe', 'elektroboiler') else 'heizung' if isinstance(g.get('waerme'), dict) else 'geraet'))
    if stellt('sg_ready') and anlage.hat_platz('waermepumpe'):
        N.append(('W\u00e4rmepumpe', 'heizung'))
    A, fehlt = ladepunkte(anlage)
    if fehlt:
        N.append(('auto', fehlt))
    return L, A, stellt('hausakku'), N


def main(a):
    if '--selbsttest' in a:
        return selbsttest()
    heim = os.path.expanduser('~')
    kette = os.path.dirname(os.path.realpath(os.path.join(heim, 'verteiler.py')))   # im Lernkern der App ist sie ein Verweis ins Kettenheim, dort liegt auch die Auskunft des Akku-Treibers
    sek = float(a[a.index('--sek') + 1]) if '--sek' in a else 40.0
    ende = time.monotonic() + sek
    try:
        from basis import anlage as AN
        from basis import gestellt   # was die App wirklich gestellt hat: eine eigene Rechnung, sie braucht keine Plaene
        print(gestellt.main(heim, dt.date.today(), AN, time.monotonic() + sek / 2))
        akku = NZ.angaben(AN.kennwert, heim)
        wasser, autos, stellbar, nicht = was_zaehlt(AN)
        haus = {'namen': {str(x['id']): (x.get('geraet') or {}).get('name') or str(x['id']) for x in AN.dinge() if any(d['id'] == x['id'] for d in wasser)}, 'nicht': [list(x) for x in nicht]}
        if haus != haus_lesen(os.path.join(heim, TAG_REL)):
            tage_schreiben(os.path.join(heim, TAG_REL), tage_lesen(os.path.join(heim, TAG_REL)), offen_lesen(os.path.join(heim, TAG_REL)), dt.date.today(), haus)

        def planer():
            try:
                with open(os.path.join(kette, KANAL_REL), encoding='utf-8') as f:
                    k = json.load(f)
            except (OSError, ValueError):
                k = None
            return Planer(os.path.join(kette, 'verteiler.py'), k, stellbar)
        D, n, offen = lauf(heim, dt.date.today(), planer, akku, ende, melde=lambda s: print('  ' + s), wasser=wasser, autos=autos, stellbar=stellbar)
    except Exception as e:   # noqa: BLE001 -- eine Anzeige: der Lernkern laeuft ohne sie weiter
        print('%s FEHLER: %s: %s' % (FASSUNG, type(e).__name__, str(e)[:200]))
        return 1
    L = [x for d, x in sorted(D.items()) if not x.get('grund')]
    print('%s %s neu %d, offen %d, mit Vergleich %d%s' % (dt.datetime.now().isoformat(timespec='seconds'), FASSUNG, n, offen, len(L), ''.join(' . %s bezahlt %.2f, mit der App %.2f EUR' % (x['d'], x['ist'], x['mit']) for x in L[-1:])))
    return 0


def selbsttest():
    n, schlecht = 0, []

    def ck(name, ok, mehr=''):
        nonlocal n
        n += 1
        if not ok:
            schlecht.append(name)
        print('  %-6s%s %s' % ('ok' if ok else 'FEHL', name, '' if ok else mehr))
    H = tempfile.mkdtemp(prefix='mitapp_')
    try:
        _selbsttest(ck, H)
    finally:
        shutil.rmtree(H)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, n - len(schlecht), len(schlecht)))
    return 1 if schlecht else 0


class _ProbePlaner:
    """statt des Verteilers: wort(jetzt, Ladestand) -> Auftrag fuer die laufende Viertelstunde und die drei danach"""
    offen = False

    def __init__(self, wort):
        self.wort, self.n = wort, 0

    def auftraege(self, snap, soc, merk):
        self.n += 1
        t = int(snap['jetzt'].timestamp()) // VIERTEL_S * VIERTEL_S
        return [(t + i * VIERTEL_S, dict({'halt': None, 'netz': None, 'lade': None}, **self.wort(dt.datetime.fromtimestamp(t + i * VIERTEL_S), soc))) for i in range(4)], {'n': merk.get('n', 0) + 1}


def _probehaus(H, tage, wort, preis, last, pv=lambda t: 0.0, kap=10.0, eta=0.9, stellt='', plaene=True, soc0=50.0, ab=dt.datetime(2026, 11, 2)):
    """ein Haus, dessen Akku wort(Zeit) folgt, Viertelstunde fuer Viertelstunde -> kosten.csv und Mitschnitte in H, bezahlte EUR"""
    K = {'rein': kap / 100.0, 'raus': kap * eta / 100.0, 'min_pct': 10.0, 'lade': 1.25, 'entlade': 1.25, 'folgt': ((0.0, 0.0), (0.0, 0.0))}
    s, Z, eur = soc0, [], 0.0
    os.makedirs(os.path.join(H, 'modell'), exist_ok=True); os.makedirs(os.path.join(H, EINGANG_REL), exist_ok=True)
    for i in range(tage * 96):
        t = ab + dt.timedelta(minutes=15 * i)
        b, e, l, netz, aus, s = schritt(last(t) - pv(t), s, K, wort(t), 1.0)
        eur += (b * preis(t) - e * 8.0) / 100.0
        z = dict.fromkeys(NZ.KOPF_ROH, '')
        z.update(viertel=t.astimezone().isoformat(), preis_ct=preis(t), verg_ct=8.0, bezug=b, einsp=e, laden=l, entladen=aus, wp=0.0, pv=pv(t), geregelt=0.0, soc=s, stellt=stellt)
        Z.append(z)
        if plaene:
            j = t + dt.timedelta(minutes=7)
            with gzip.open(os.path.join(H, EINGANG_REL, 'E_%s.pkl.gz' % j.strftime('%Y%m%d_%H%M%S')), 'wb', compresslevel=1) as f:
                pickle.dump({'jetzt': j.astimezone(), 'E': {}, 'P': {}}, f)
    with open(os.path.join(H, NZ.ROH_REL), 'w', encoding='utf-8') as f:
        f.write(','.join(NZ.KOPF_ROH) + '\n' + ''.join(','.join(str(z[k]) for k in NZ.KOPF_ROH) + '\n' for z in Z))
    return eur, s


def _selbsttest(ck, H):
    akku = {'kap_kwh': 10.0, 'eta': 0.9, 'lade_kw': 5.0, 'entlade_kw': 5.0, 'min_pct': 10.0}
    K = NZ.kennlinie({'2026-11-02': [{'soc': 50.0, 'laden': 0.0, 'entladen': 0.0, 'preis_ct': 30.0, 'verg_ct': 8.0, 'bezug': 0.0, 'einsp': 0.0}]}, akku)
    WR, frei, um8 = NZ.WR, {}, lambda t: 40.0 if 17 <= t.hour < 21 else 20.0
    last = lambda t: 0.25
    halten = lambda t, s=None: {'halt': 0.0} if t.hour < 17 or t.hour >= 21 else {}
    ruhig = lambda t, s=None: {}
    morgen = lambda i: dt.date(2026, 11, 2) + dt.timedelta(days=i)

    # --- eine Viertelstunde
    r = schritt(0.48, 50.0, K, frei, 1.0)
    ck('S1 frei: das Haus lebt aus dem Akku', r[0] == r[1] == 0.0 and abs(r[4] - 0.5) < 1e-9 and abs(r[5] - (50.0 - 0.5 / 0.09)) < 1e-9, r)
    r = schritt(0.48, 50.0, K, {'halt': 0.0}, 1.0)
    ck('S2 gehalten: alles aus dem Netz, der Ladestand bleibt', r[0] == 0.48 and r[4] == 0.0 and r[5] == 50.0, r)
    r = schritt(0.48, 50.0, K, {'halt': 800.0}, 1.0)
    ck('S3 Grenze 800 W: 0,2 kWh aus dem Akku, der Rest aus dem Netz', abs(r[4] - 0.2) < 1e-9 and abs(r[0] - (0.48 - 0.2 * WR)) < 1e-9, r)
    r = schritt(0.2, 50.0, K, {'netz': 2000.0}, 1.0)
    ck('S4 laden 2000 W: das Netz traegt Haus, Akku und Umwandlung', abs(r[2] - 0.5) < 1e-9 and abs(r[3] - 0.5) < 1e-9 and abs(r[0] - (0.2 + 0.5 / WR)) < 1e-9 and abs(r[5] - 55.0) < 1e-9, r)
    r = schritt(-0.96, 50.0, K, {'netz': 2000.0}, 1.0)
    ck('S5 laden bei Sonne: zuerst und auch darueber hinaus die Sonne', abs(r[2] - 1.0) < 1e-9 and r[3] == 0.0 and r[0] == 0.0 and abs(r[1]) < 1e-9, r)
    r = schritt(-0.96, 50.0, K, {'lade': 0.0}, 1.0)
    ck('S6 nicht laden: die Sonne geht ins Netz', r[1] == 0.96 and r[2] == 0.0 and r[5] == 50.0, r)
    r = schritt(0.48, 10.0, K, frei, 1.0)
    ck('S7 leer: alles aus dem Netz', r[0] == 0.48 and r[4] == 0.0, r)
    r = schritt(-0.96, 99.0, K, frei, 1.0)
    ck('S8 fast voll: nur so viel, wie hineinpasst', abs(r[2] - 0.1) < 1e-9 and abs(r[5] - 100.0) < 1e-9 and abs(r[1] - (0.96 - 0.1 * WR)) < 1e-9, r)
    r, q = schritt(-0.96, 89.0, dict(K, max_pct=90.0), frei, 1.0), schritt(-0.96, 95.0, dict(K, max_pct=90.0), frei, 1.0)
    ck('S8b AKKU_LADEGRENZE_V1: er endet an der Ladegrenze, darueber laedt er nicht und verliert nichts', abs(r[5] - 90.0) < 1e-9 and q[2] == 0.0 and q[5] == 95.0, (r, q))
    for n_, a in ((0.4, {'halt': 0.0}), (0.4, {}), (-0.4, {}), (0.1, {'netz': 3000.0})):
        a_, b_ = schritt(n_, 50.0, K, a, 1.0), schritt(n_ / 2, 50.0, K, a, 0.5)
        c_ = schritt(n_ / 2, b_[5], K, a, 0.5)
        ck('S9 zwei halbe sind eine ganze %s %s' % (n_, a), all(abs(x - y - z) < 1e-9 for x, y, z in zip(a_[:5], b_, c_)) and abs(a_[5] - c_[5]) < 1e-9, (a_, b_, c_))

    # --- ein Haus, das von selbst laeuft, und eine App, die den Akku fuer den teuren Abend aufhebt: der Unterschied ist bekannt
    A = os.path.join(H, 'a')
    ist, s1 = _probehaus(A, 8, ruhig, um8, last)
    wahr, s2 = _probehaus(os.path.join(H, 'a2'), 8, halten, um8, last)
    P = _ProbePlaner(halten)
    D, n, offen = lauf(A, morgen(8), lambda: P, akku)
    dif = sum(x['mit'] - x['ist'] for x in D.values())
    ck('L1 acht Tage, nichts offen, kein Grund', (n, offen, len(D)) == (8, 0, 8) and not any(x['grund'] for x in D.values()), (n, offen, D))
    ck('L2 der bekannte Unterschied kommt heraus', abs(dif - (wahr - ist) - (s1 - s2) * 0.09 * WR * 0.2333) < 0.06 and dif < -0.1, (dif, wahr - ist, s1, s2))
    ck('L3 bezahlt ist die Messung', abs(sum(x['ist'] for x in D.values()) - ist) < 1e-3, ist)
    ck('L4 die Zeilen jedes Tages ergeben seinen Unterschied auf den Cent', all(abs(sum(z['eur'] for z in x['zeilen']) - (x['mit'] - x['ist'])) < 0.0051 for x in D.values()), [x['zeilen'] for x in D.values()])
    Z1 = D['2026-11-02']['zeilen']
    ck('L5 erster Tag: tagsueber geschont, abends genutzt, in dieser Reihenfolge', [z['art'] for z in Z1 if z['art'] in ('haus_weniger', 'haus_mehr')][:2] == ['haus_weniger', 'haus_mehr'] and
       next(z for z in Z1 if z['art'] == 'haus_mehr')['von'] == '17:00' and next(z for z in Z1 if z['art'] == 'haus_mehr')['ct'] == 40.0, Z1)
    ck('L6 kein zweites Mal', lauf(A, morgen(8), lambda: P, akku)[1:] == (0, 0))

    # --- dieselbe Steuerung wie die App: Soll null, an jedem Tag; auch wenn Groesse und Verluste falsch angegeben sind
    B = os.path.join(H, 'b')
    _probehaus(B, 8, halten, um8, last)
    for name, an in (('richtig', akku), ('20 % zu gross', dict(akku, kap_kwh=12.0)), ('Verluste falsch', dict(akku, eta=0.75))):
        for r_ in (TAG_REL, STAND_REL):
            if os.path.exists(os.path.join(B, r_)):
                os.unlink(os.path.join(B, r_))
        D, n, _o = lauf(B, morgen(8), lambda: _ProbePlaner(halten), an)
        ck('N1 Soll null, Angaben ' + name, n == 8 and all(abs(x['mit'] - x['ist']) < 0.01 and x['zeilen'] == [] for x in list(D.values())[1:]) and abs(D['2026-11-02']['mit'] - D['2026-11-02']['ist']) < 0.07, [(x['mit'] - x['ist'], x['zeilen']) for x in D.values()])

    # --- eine App, die es schlechter macht: das steht genauso da
    C = os.path.join(H, 'c')
    _probehaus(C, 8, halten, um8, last)
    D, n, _o = lauf(C, morgen(8), lambda: _ProbePlaner(lambda t, s: {'netz': 2000.0} if 17 <= t.hour < 19 else {}), akku)
    x = anzeige(os.path.join(C, TAG_REL), morgen(8))
    ck('M1 schlechter ist schlechter', x['summe']['mit'] > x['summe']['ist'] + 0.5 and any(z['art'] == 'netz_mehr' and z['eur'] > 0 for t in x['tage'] for z in t['zeilen']), x['summe'])
    ck('A1 Anzeige: acht Tage, Vergleich, laeuft noch', x['vergleich'] and x['summe']['m'] == 8 and x['noch'] == 0 and x['jetzt'] and x['grund'] is None and x['summe']['genau'] > 0.0, x)
    x = anzeige(os.path.join(C, TAG_REL), morgen(5))
    ck('A2 vor sieben Tagen kein Vergleich, noch zwei', not x['vergleich'] and x['noch'] == 2, x)

    # --- die Zeit reicht nicht: der naechste Lauf macht weiter und kommt auf dasselbe
    E = os.path.join(H, 'e')
    shutil.copytree(C, E)
    for r_ in (TAG_REL, STAND_REL):
        os.unlink(os.path.join(E, r_))
    uhr, P = [0.0], _ProbePlaner(lambda t, s: {'netz': 2000.0} if 17 <= t.hour < 19 else {})
    alt = P.auftraege

    def langsam(*a):
        uhr[0] += 1.0
        return alt(*a)
    P.auftraege = langsam
    laeufe = 0
    while laeufe < 40:
        laeufe += 1
        E_, _n, offen = lauf(E, morgen(8), lambda: P, akku, uhr[0] + 50.0, lambda: uhr[0])
        if not offen:
            break
    ck('Z1 in Stuecken: jeder Plan einmal gerechnet, dasselbe Ergebnis', P.n == 8 * 96 and laeufe > 10 and E_ == D, (P.n, laeufe))
    with open(os.path.join(E, TAG_REL), encoding='utf-8') as f:
        ck('Z2 am Ende nichts offen', json.load(f)['offen'] == 0)

    P, uhr[0] = _ProbePlaner(halten), 0.0   # jeder Plan dauert laenger als ein ganzer Lauf, und jeder Lauf wird mittendrin beendet
    alt2 = P.auftraege
    P.auftraege = lambda *a: (uhr.__setitem__(0, uhr[0] + 60.0), alt2(*a))[1]
    X = os.path.join(H, 'x')
    _probehaus(X, 1, ruhig, um8, last)
    for _ in range(3):
        lauf(X, morgen(1), lambda: P, akku, uhr[0] + 40.0, lambda: uhr[0])
    ck('Z3 ein Plan dauert laenger als der Lauf: jeder Lauf schafft einen', P.n == 3, P.n)

    class Tot(BaseException):
        pass

    def stirbt(*a):
        if P.n == 20:
            raise Tot
        uhr[0] += 4.0
        return alt2(*a)
    P.auftraege, P.n = stirbt, 0
    try:
        lauf(X, morgen(1), lambda: P, akku, math.inf, lambda: uhr[0])
    except Tot:
        pass
    ck('Z4 der Lauf wird beendet: was er gerechnet hat, steht schon da', len(stand_lesen(os.path.join(X, STAND_REL)).get('halb', {}).get('plaene', {})) >= 18, P.n)
    with open(os.path.join(X, STAND_REL), 'w', encoding='utf-8') as f:
        json.dump({'fassung': FASSUNG, 'rechnung': RECHNUNG, 'abend': {'d': '2026-11-01', 'weiter': {'s': 3}}, 'halb': {'schluessel': 1}}, f)
    ck('Z5 ein kaputter Stand haelt nichts auf', lauf(X, morgen(1), lambda: _ProbePlaner(halten), akku)[1:] == (1, 0) and tage_lesen(os.path.join(X, TAG_REL))['2026-11-02']['grund'] is None)

    # --- was am Rand passiert: der bekannte Unterschied kommt auch hier heraus, und gleiche Steuerung bleibt null
    n_, st = [0], {'preis': lambda t: 40.0 if 17 <= t.hour < 21 else 25.0, 'pv': lambda t: 1.6 if 10 <= t.hour < 14 else 0.0}
    abends = lambda t, s=None: {'halt': 0.0} if 17 <= t.hour < 23 else {}
    schwach = lambda t: 0.5 if 17 <= t.hour < 23 else 0.027   # nachts 108 W
    haus = lambda t: 0.1 if 6 <= t.hour < 18 else 0.2

    def fall(name, last_, echt, app, stoer=None, tage=6, soll=0.08, **kw):
        n_[0] += 1
        A_, B_ = os.path.join(H, 'r%d' % n_[0]), os.path.join(H, 's%d' % n_[0])
        kw = dict({'pv': st['pv']}, **kw)
        i_, s1_ = _probehaus(A_, tage, echt, st['preis'], last_, **kw)
        w_, s2_ = _probehaus(B_, tage, app, st['preis'], last_, **dict(kw, plaene=False))
        if stoer:
            Z_ = NZ.roh_lesen(os.path.join(A_, NZ.ROH_REL))
            for k_, z_ in enumerate(Z_):
                stoer(k_ % 96, z_)
            with open(os.path.join(A_, NZ.ROH_REL), 'w', encoding='utf-8') as f_:
                f_.write(','.join(NZ.KOPF_ROH) + '\n' + ''.join(','.join(str(z_[k_]) for k_ in NZ.KOPF_ROH) + '\n' for z_ in Z_))
        D_, _n, _o = lauf(A_, morgen(tage), lambda: _ProbePlaner(app), akku)
        wahr_, ger_ = w_ - i_ + (s1_ - s2_) * 0.09 * WR * 0.275, sum(x_['mit'] - x_['ist'] for x_ in D_.values() if not x_['grund'])
        ck('R%d %s: wahr %+.2f' % (n_[0], name, wahr_), len(D_) == tage and not any(x_['grund'] for x_ in D_.values()) and abs(ger_ - wahr_) < soll, 'gerechnet %+.2f' % ger_)
        return D_

    def ohne(*L_, felder=('soc',)):
        def f_(i_, z_):
            if i_ in L_:
                z_.update(dict.fromkeys(felder, ''))
        return f_
    D = fall('nachts kleine Last, der gedachte Akku ist schon leer', schwach, abends, ruhig)
    ck('R1b und die Zeile sagt es', any(z['art'] == 'haus_leer' for x in D.values() for z in x['zeilen']), [x['zeilen'] for x in D.values()])
    D = fall('dasselbe umgekehrt', schwach, ruhig, abends)
    ck('R2b voll statt nicht geladen, geschont statt leer', any(z['art'] == 'sonne_voll' for x in D.values() for z in x['zeilen']) and any(z['art'] == 'haus_weniger' for x in D.values() for z in x['zeilen']), [x['zeilen'] for x in D.values()])
    fall('Ladestand nur in ganzen Prozent', haus, abends, ruhig, lambda i_, z_: z_.update(soc=str(round(float(z_['soc'])))))
    fall('Ladestand nur in ganzen Prozent, gleiche Steuerung', haus, ruhig, ruhig, lambda i_, z_: z_.update(soc=str(round(float(z_['soc'])))))
    fall('Ladestand fehlt beim Laden, gleiche Steuerung', haus, ruhig, ruhig, ohne(41, 43, 45, 47))
    fall('Ladestand fehlt ueber Mitternacht, gleiche Steuerung', haus, ruhig, ruhig, ohne(93, 94, 95, 0))
    fall('Ladestand und Leistung fehlen ueber Mitternacht, gleiche Steuerung', haus, ruhig, ruhig, ohne(93, 94, 95, 0, felder=('soc', 'laden', 'entladen')))

    fall('dasselbe ohne Messung der Sonne', haus, ruhig, ruhig, lambda i_, z_: z_.update(pv=''))
    ohne_ = dict(akku, min_pct=None)
    for boden_ in (10.0, 20.0):   # _probehaus kennt nur 10: der Ladestand wird verschoben
        W_ = os.path.join(H, 'boden%d' % boden_)
        _probehaus(W_, 6, ruhig, st['preis'], haus, st['pv'])
        T_ = NZ.ordnen(NZ.roh_lesen(os.path.join(W_, NZ.ROH_REL)))
        for Z_ in T_.values():
            for z_ in Z_:
                z_['soc'] += boden_ - 10.0
        ck('B1 ohne Angabe, steht bei %d Prozent: bis dahin zaehlt der Plan, darueber fragt die App' % boden_, kennlinie(T_, ohne_)['min_pct'] == min(boden_, BODEN_PLAN_PCT) and kennlinie(T_, ohne_)['steht'] is (boden_ > 16.0), kennlinie(T_, ohne_))
        ck('B2 zwei Tage reichen dafuer nicht', not kennlinie(dict(list(T_.items())[:2]), ohne_)['steht'])
    K_ = kennlinie(T_, dict(akku, min_pct=12.0))
    ck('B3 mit Angabe gilt sie', K_['min_pct'] == 12.0 and not K_['steht'] and tag_grund(T_[max(T_)], K_) is None and tag_grund(T_[max(T_)], kennlinie(T_, ohne_)) == 'boden', (K_, tag_grund(T_[max(T_)], K_)))
    X = os.path.join(H, 'spaet')   # steht bei 20 Prozent und wird nie voll
    _probehaus(X, 6, ruhig, st['preis'], haus, lambda t: 0.25 * st['pv'](t))
    A_ = [dict(z_, soc=str(float(z_['soc']) + 10.0)) for z_ in NZ.roh_lesen(os.path.join(X, NZ.ROH_REL))]

    def roh_(L_):
        with open(os.path.join(X, NZ.ROH_REL), 'w', encoding='utf-8') as f_:
            f_.write(','.join(NZ.KOPF_ROH) + '\n' + ''.join(','.join(str(z_[k_]) for k_ in NZ.KOPF_ROH) + '\n' for z_ in L_))
    roh_(A_[:192])   # die ersten zwei Tage: noch nicht zu erkennen
    D1 = lauf(X, morgen(2), lambda: _ProbePlaner(ruhig), ohne_)[0]
    roh_(A_)
    D2, D3 = lauf(X, morgen(6), lambda: _ProbePlaner(ruhig), ohne_)[0], lauf(X, morgen(6), lambda: _ProbePlaner(ruhig), dict(akku, min_pct=20.0))[0]
    ck('B9 erst spaeter zu erkennen: die Tage davor gelten nicht mehr, mit der Angabe rechnet er alle neu', not any(x['grund'] for x in D1.values()) and len(D1) == 2 and [x['grund'] for x in D2.values()] == ['boden'] * 6
       and len(D3) == 6 and not any(x['grund'] for x in D3.values()) and abs(sum(x['mit'] - x['ist'] for x in D3.values())) < 0.05, (D1, D2, D3))
    haelt = lambda t, s=None: {} if 18 <= t.hour < 22 else {'halt': 0.0}   # ab 22 Uhr haelt ihn jemand fest: er steht, ist aber nicht leer
    W_ = os.path.join(H, 'haelt')
    _probehaus(W_, 8, haelt, st['preis'], lambda t: 0.3, lambda t: 0.8 if 9 <= t.hour < 15 else 0.0)
    T_ = NZ.ordnen(NZ.roh_lesen(os.path.join(W_, NZ.ROH_REL)))
    tief_ = min(z_['soc'] for Z_ in list(T_.values())[1:] for z_ in Z_)
    ck('B4 festgehalten sieht genauso aus: auch dann fragt sie', tief_ > 30.0 and kennlinie(T_, ohne_)['steht'], (tief_, kennlinie(T_, ohne_)))
    W_ = os.path.join(H, 'boden20')
    T_ = NZ.ordnen(NZ.roh_lesen(os.path.join(W_, NZ.ROH_REL)))
    for d_, Z_ in T_.items():
        for z_ in Z_:
            z_['soc'] += 10.0 if d_ != min(T_) else 8.5
    fest_ = {d_: [dict(z_) for z_ in Z_] for d_, Z_ in T_.items()}
    for d_, Z_ in list(fest_.items())[-3:]:   # an drei Abenden festgehalten, sonst geht er bis unten
        Z_[:70] = [dict(z_, entladen=0.0) for z_ in Z_[:70]]
        Z_[70].update(soc=58.0, entladen=0.1, bezug=0.0); Z_[71].update(soc=58.0, entladen=0.0, laden=0.0, bezug=0.3, einsp=0.0)
        Z_[72:] = [dict(z_, soc=58.0, entladen=0.0, laden=0.0) for z_ in Z_[72:]]
    for Z_ in fest_.values():
        for z_ in Z_:
            z_['soc'] = z_['soc'] if z_['soc'] >= 30.0 else z_['soc'] - 10.0
    ck('B10 an drei Abenden festgehalten, sonst nachweislich tiefer entladen: keine Frage', not kennlinie(fest_, ohne_)['steht'], kennlinie(fest_, ohne_))
    ck('B5 ein Tag daneben aendert nichts', kennlinie(T_, ohne_)['steht'], kennlinie(T_, ohne_))
    for Z_ in T_.values():
        Z_[0]['stellt'] = 'hausakku'
    ck('B6 Tage, an denen die App stellte, zaehlen dafuer nicht', not kennlinie(T_, ohne_)['steht'])
    ck('B7 ohne Angabe ist die Zahl ungenauer', kennlinie(T_, ohne_)['angenommen'] and not kennlinie(T_, akku)['angenommen'] and abs(genau([{'um': 0.0, 'unsicher': 0.02}] * 10) - genau([{'um': 0.0}] * 10) - 0.2) < 1e-9)

    # --- eine Viertelstunde fuer sich: Leistungsgrenzen, geteilte Viertelstunden, Bilanz am Zaehler
    K_ = kennlinie(T_, akku)
    t0_ = int(dt.datetime(2026, 11, 2, 12).timestamp())

    def viertel(auftrag, s=50.0, v=50.0, ab_=0.0, **z_):
        z_ = dict({'viertel': dt.datetime.fromtimestamp(t0_).astimezone().isoformat(), 'bezug': 0.0, 'einsp': 0.0, 'laden': 0.0, 'entladen': 0.0, 'soc': None, 'pv': None, 'preis_ct': 30.0, 'verg_ct': 8.0, 'stellt': '', 'wp': 0.0}, **z_)
        L_ = Tageslauf([z_], {0}, K_, v, [(t0_ + ab_, 0)], lambda k, soc: [(t0_ + ab_, dict({'halt': None, 'netz': None, 'lade': None}, **auftrag))])
        n_ = NZ.ohne_akku(z_, K_)
        S_ = L_.weg(0, n_, s)
        return S_, abs((S_[0] - S_[1]) - (n_ - S_[4] * NZ.WR + S_[3] / NZ.WR + (S_[2] - S_[3]) * NZ.WR)), L_.grenze
    S_, b_, g_ = viertel({'lade': 400.0}, bezug=0.1, laden=0.6, pv=1.0)
    ck('L1 Laden gekuerzt: zuerst faellt das Netz weg, dann geht Sonne hinaus', abs(S_[2] - 0.1) < 1e-9 and S_[0] < 0.005 and S_[3] <= S_[0] and S_[1] > 0.35 and b_ < 0.005, (S_, b_))
    ck('L2 und der Unterschied zaehlt als ungenau', abs(g_ - abs((S_[0] - 0.1) * 0.30 - S_[1] * 0.08)) < 1e-9 and g_ > 0.05, g_)
    S_, b_, _g = viertel({'lade': 400.0}, ab_=450.0, bezug=0.1, laden=0.6, pv=1.0)
    ck('L3 ab der Mitte der Viertelstunde nur halb', abs(S_[2] - 0.35) < 1e-9 and b_ < 0.005, (S_, b_))
    S_, b_, _g = viertel({'halt': 400.0}, bezug=0.0, entladen=0.5)
    ck('L4 Entladen begrenzt', abs(S_[4] - 0.1) < 1e-9 and abs(S_[0] - 0.4 * NZ.WR) < 1e-9 and b_ < 1e-9, (S_, b_))
    S_, b_, _g = viertel({'lade': 9000.0}, v=100.0 - 0.2 / K_['rein'], einsp=1.5, laden=0.3, pv=2.0)
    ck('L5 der echte war voll: der gedachte laedt mehr, aber nie ueber seine Leistung', 0.3 < S_[2] <= K_['lade'] + 1e-9 and b_ < 1e-9, (S_, b_, K_))
    S_, b_, _g = viertel({'halt': 9000.0}, v=K_['min_pct'] + 0.2 / K_['raus'], bezug=2.0, entladen=0.3)
    ck('L6 der echte war leer: der gedachte gibt mehr ab, aber nie ueber seine Leistung', 0.3 < S_[4] <= K_['entlade'] + 1e-9 and b_ < 1e-9, (S_, b_, K_))
    S_, b_, g_ = viertel({'lade': 0.0}, einsp=0.2, laden=0.5, pv=1.0)
    ck('L11 ganz gesperrt zaehlt nur zum Teil als ungenau', abs(g_ - GESPERRT * (S_[1] - 0.2) * 0.08) < 1e-9 and g_ > 0.0, (S_, g_))
    S_, b_, _g = viertel({'lade': 0.0}, bezug=0.17, laden=0.05, entladen=0.05, pv=0.3)
    ck('L7 ohne Laden kein Laden aus dem Netz', S_[2] == 0.0 and S_[3] == 0.0, S_)
    S_, b_, _g = viertel({}, s=100.0, bezug=0.1, laden=0.3, pv=1.0)
    ck('L8 der gedachte ist voll: auch kein Rest aus dem Netz', S_[2] == 0.0 and S_[3] == 0.0 and S_[1] > 0.15, S_)
    z_ = {'bezug': 0.1, 'einsp': 0.0, 'laden': 0.3, 'entladen': 0.0, 'pv': None}
    ck('L9 ohne Messung der Sonne gilt etwas Bezug beim Laden nicht als Netzladen', Tageslauf([], set(), K_, 50.0, [], None).passt({}, NZ.ohne_akku(z_, K_), 50.0, z_) and not Tageslauf([], set(), K_, 50.0, [], None).passt({}, NZ.ohne_akku(z_, K_), 50.0, dict(z_, pv=0.0)))
    z_ = dict(T_[min(T_)][50], soc=22.0, stellt='', laden=0.0, einsp=0.0)
    drei = lambda **y_: {'2026-11-0%d' % i_: [dict(z_, entladen=0.1, bezug=0.0), dict(z_, entladen=0.0, **y_)] for i_ in (2, 3, 4)}
    ck('B8 stehen geblieben ist er nur, wenn das Haus Strom brauchte', kennlinie(drei(bezug=0.2), ohne_)['steht'] and not kennlinie(drei(bezug=0.0, einsp=0.2), ohne_)['steht'])
    D = fall('mit Leistungsgrenze', haus, ruhig, lambda t, s=None: {'halt': 400.0}, soll=0.3)
    ck('L10 und die Tage sagen, wie ungenau das ist', all(x['unsicher'] > 0.005 for x in D.values()), [x['unsicher'] for x in D.values()])
    X = os.path.join(H, 'rest')
    _probehaus(X, 3, abends, st['preis'], haus, st['pv'])
    lauf(X, morgen(3), lambda: _ProbePlaner(ruhig), akku)
    with open(os.path.join(X, TAG_REL), encoding='utf-8') as f:
        x_ = json.load(f)
    _schreiben(os.path.join(X, TAG_REL), json.dumps(dict(x_, offen=2)))
    _schreiben(os.path.join(X, STAND_REL), json.dumps(dict(stand_lesen(os.path.join(X, STAND_REL)), halb={'schluessel': 1})))
    lauf(X, morgen(3), lambda: _ProbePlaner(ruhig), akku)
    ck('Z5 nichts mehr zu tun: der angefangene Tag ist weg, und kein Tag gilt noch als offen', offen_lesen(os.path.join(X, TAG_REL)) == 0 and 'halb' not in stand_lesen(os.path.join(X, STAND_REL)) and len(tage_lesen(os.path.join(X, TAG_REL))) == 3)
    billig = dict(st, preis=lambda t: 12.0 if 11 <= t.hour < 14 else 35.0)
    netzt = lambda t, s=None: {'netz': 5000.0} if 11 <= t.hour < 14 else {}
    st = billig
    for pv_ in (0.2, 0.35, 0.6):
        fall('der echte laedt mittags bei %.2f kWh Sonne aus dem Netz, die App nicht' % pv_, haus, netzt, ruhig, pv=lambda t, p=pv_: p if 10 <= t.hour < 15 else 0.0)
    fall('und umgekehrt', haus, ruhig, netzt, pv=lambda t: 0.35 if 10 <= t.hour < 15 else 0.0)

    # --- der Vortag und der Abend haben eigene Zeilen, und was sich aufhebt, steht nicht da
    Z = [{'viertel': (dt.datetime(2026, 11, 2) + dt.timedelta(minutes=15 * i)).astimezone().isoformat(), 'bezug': 0.2, 'einsp': 0.0, 'laden': 0.0, 'entladen': 0.0, 'preis_ct': 30.0, 'verg_ct': 8.0} for i in range(96)]
    s_ = [(int(dt.datetime.fromisoformat(z['viertel']).timestamp()), 0.2, 0.0, 0.0, 0.0, 0.0, 50.0, 'frei') for z in Z]
    ck('V1 Vortag und Abend', zeilen(Z, s_, 0.4, -0.7) == [{'art': 'morgen', 'eur': 0.4}, {'art': 'abend', 'eur': -0.7}] and zeilen(Z, s_, 0.4, -0.41) == [{'art': 'klein', 'eur': -0.01}] and zeilen(Z, s_, 0.4, -0.4) == [], zeilen(Z, s_, 0.4, -0.7))

    # --- im Herbst gibt es eine Stunde zweimal: der Name des Mitschnitts sagt nicht, welche
    j = dt.datetime(2026, 10, 25, 1, 7, tzinfo=dt.timezone.utc)
    if j.astimezone().replace(tzinfo=None) == dt.datetime(2026, 10, 25, 2, 7):   # nur in dieser Zeitzone
        pf = os.path.join(H, 'E_20261025_020700.pkl.gz')
        with gzip.open(pf, 'wb') as f:
            pickle.dump({'jetzt': j.astimezone()}, f)
        ck('H1 die zweite 02:07 Uhr', plan_fertig('20261025_020700', pf) == j.timestamp() + PLANEN_S + STELLEN_S)
        os.utime(pf, (j.timestamp() + 95.0,) * 2)
        ck('H2 ein langsamer Plan gilt erst, wenn er fertig war', plan_fertig('20261025_020700', pf) == j.timestamp() + 95.0 + STELLEN_S)

    # --- die App beginnt zu stellen, oder etwas wird erst spaeter klar
    W = os.path.join(H, 'w')
    _probehaus(W, 3, ruhig, um8, last)
    lauf(W, morgen(2), lambda: _ProbePlaner(halten), akku)
    with open(os.path.join(W, NZ.ROH_REL), encoding='utf-8') as f:
        t_ = f.read().split('\n')
    with open(os.path.join(W, NZ.ROH_REL), 'w', encoding='utf-8') as f:
        f.write('\n'.join([x + 'A' if x.startswith('2026-11-04') else x for x in t_]))
    D, n, _o = lauf(W, morgen(3), lambda: 1 / 0, akku)
    x = anzeige(os.path.join(W, TAG_REL), morgen(3), True)
    ck('W1 stellt sie selbst, bleiben die Tage davor stehen', [y['grund'] for y in D.values()] == [None, None, 'gestellt'] and x['jetzt'] is False and x['summe']['m'] == 2, (D, x))
    os.unlink(os.path.join(W, TAG_REL))
    ck('W2 und sie rechnet nichts Altes nach', lauf(W, morgen(3), lambda: 1 / 0, akku)[1:] == (1, 0))
    W = os.path.join(H, 'w3')
    _probehaus(W, 2, ruhig, um8, last)
    D, n, _o = lauf(W, morgen(2), lambda: 1 / 0, dict(akku, kap_kwh=None))
    D2, n2, _o = lauf(W, morgen(2), lambda: _ProbePlaner(halten), akku)
    ck('W3 die Groesse des Akkus kommt spaeter: die Tage werden nachgeholt', [x['grund'] for x in D.values()] == ['akku'] * 2 and [x['grund'] for x in D2.values()] == [None] * 2, (D, D2))

    W = os.path.join(H, 'w4')
    _probehaus(W, 2, ruhig, um8, last)

    def kein_planer():
        raise OSError('weg')
    try:
        lauf(W, morgen(2), kein_planer, akku); gut = False
    except OhnePlaner:
        gut = True
    ck('F1 der Verteiler laesst sich nicht laden: kein Tag ist verloren', gut and lauf(W, morgen(2), lambda: _ProbePlaner(halten), akku)[1:] == (2, 0))
    for r_ in (TAG_REL, STAND_REL):
        os.unlink(os.path.join(W, r_))
    kaputt = _ProbePlaner(lambda t, s: 1 / 0)
    D, n, _o = lauf(W, morgen(2), lambda: kaputt, akku)
    ck('F2 kein Plan zu rechnen: am selben Tag kein zweites Mal', [x['grund'] for x in D.values()] == ['fehler'] * 2 and lauf(W, morgen(2), lambda: 1 / 0, akku)[1:] == (0, 0), D)
    ck('F3 am naechsten Tag noch einmal', [x['grund'] for x in lauf(W, morgen(3), lambda: _ProbePlaner(halten), akku)[0].values()] == [None] * 2)
    with open(os.path.join(W, TAG_REL), encoding='utf-8') as f:
        alt_ = json.load(f)
    for x in alt_['tage'].values():
        x['rechnung'] = 0
    with open(os.path.join(W, TAG_REL), 'w', encoding='utf-8') as f:
        json.dump(alt_, f)
    shutil.rmtree(os.path.join(W, EINGANG_REL))
    D, n, _o = lauf(W, morgen(3), lambda: 1 / 0, akku)
    ck('F4 neu zu rechnen, aber die Mitschnitte sind weg: die alte Zahl bleibt', n == 2 and [x['grund'] for x in D.values()] == [None] * 2 and [x['alt'] for x in D.values()] == [0, 0], D)
    W = os.path.join(H, 'w5')
    _probehaus(W, 2, ruhig, um8, last)
    Z = NZ.roh_lesen(os.path.join(W, NZ.ROH_REL))
    with open(os.path.join(W, NZ.ROH_REL), 'w', encoding='utf-8') as f:
        f.write(','.join(NZ.KOPF_ROH) + '\n' + ''.join(','.join('' if k_ in ('laden', 'entladen', 'soc') else str(z_[k_]) for k_ in NZ.KOPF_ROH) + '\n' for z_ in Z))
    ck('F5 ein Haus ohne Hausakku: nichts', lauf(W, morgen(2), lambda: 1 / 0, akku) == ({}, 0, 0) and not os.path.exists(os.path.join(W, TAG_REL)))

    # --- Tage ohne Vergleich
    F = os.path.join(H, 'f')
    _probehaus(F, 2, ruhig, um8, last, stellt='A')
    D, n, _o = lauf(F, morgen(2), lambda: 1 / 0, akku)
    ck('G1 die App stellt selbst: kein Vergleich, kein Planer, nichts auf der Seite', [x['grund'] for x in D.values()] == ['gestellt'] * 2 and anzeige(os.path.join(F, TAG_REL), morgen(2), True) is None, D)
    x = anzeige(os.path.join(F, TAG_REL), morgen(2))
    ck('G1b seit heute zeigt sie nur: noch sieben Tage', x['jetzt'] and x['noch'] == 7 and x['grund'] is None and x['tage'] == [], x)
    F = os.path.join(H, 'g')
    _probehaus(F, 2, ruhig, um8, last, plaene=False)
    D, n, _o = lauf(F, morgen(2), lambda: 1 / 0, akku)
    x = anzeige(os.path.join(F, TAG_REL), morgen(2))
    ck('G2 keine Mitschnitte: kein Vergleich, die Seite sagt warum', [x_['grund'] for x_ in D.values()] == ['plan'] * 2 and x['grund'] == 'plan' and x['summe'] is None and x['tage'] == [], (D, x))
    ck('G2b und behauptet nicht, der Hausakku zaehle mit', x['zaehlt'] == [], x['zaehlt'])
    ck('G3 ohne Groesse des Akkus kein Vergleich', tag_grund([{'stellt': '', 'preis_ct': 1.0, 'verg_ct': 1.0, 'bezug': 0.0, 'einsp': 0.0, 'soc': 5.0}] * 96, None) == 'akku')
    F = os.path.join(H, 'h')
    _probehaus(F, 2, ruhig, um8, last)
    for n_ in sorted(os.listdir(os.path.join(F, EINGANG_REL)))[96 + 20:96 + 34]:
        os.unlink(os.path.join(F, EINGANG_REL, n_))
    D, n, _o = lauf(F, morgen(2), lambda: _ProbePlaner(halten), akku)
    ck('G4 dreieinhalb Stunden ohne Plan: dieser Tag nicht, der andere schon', [x_['grund'] for x_ in D.values()] == [None, 'plan'], [x_['grund'] for x_ in D.values()])
    ck('G5 ohne kosten.csv: nichts gerechnet, nichts geschrieben', lauf(os.path.join(H, 'leer'), morgen(2), lambda: 1 / 0, akku) == ({}, 0, 0) and not os.path.exists(os.path.join(H, 'leer')))
    ck('G6 nichts da: keine Anzeige', anzeige(os.path.join(H, 'leer', TAG_REL), morgen(2)) is None)

    # --- ein Plan gilt erst, wenn er fertig ist, und nicht laenger als seine Frist
    Z = NZ.ordnen(NZ.roh_lesen(os.path.join(A, NZ.ROH_REL)))['2026-11-02']
    t0 = dt.datetime.fromisoformat(Z[0]['viertel']).timestamp()
    L = Tageslauf(Z, set(range(96)), K, 50.0, [(t0 + 480.0, 'x')], lambda k, s: [(int(t0) + i * VIERTEL_S, {'halt': 0.0, 'netz': None, 'lade': None}) for i in range(4)])
    e = [L.weg(i, 0.25, 50.0)[4] for i in range(4)]
    ck('P1 erst ab dem fertigen Plan, bis zu seiner Frist', 0.0 < e[0] < 0.25 / WR and e[1] == 0.0 and 0.0 < e[2] < 0.25 / WR and abs(e[3] - 0.25 / WR) < 0.02 and L.ohne_plan_s == 480.0 + 420.0 + 900.0, (e, L.ohne_plan_s))

    # --- Warmwasser: der gedachte Speicher neben dem echten
    d = {'id': 'w', 'stellweg': 'ding_w', 'weg': 'sperren', 'kw': 2.0, 'kw_alle': 2.0, 'cop': 1.0, 'c_k': 0.25, 'ua': 0.002, 'eigen_c': 45.0, 'eigen_k': 5.0, 'hoch_c': 60.0, 'hygiene': None, 'fuehler': 'x', 'messung': ['y']}
    R = [(0.0, 50.0 - 0.1 * i) for i in range(1, 97)]
    S = Speicher(d, R)
    e = [S.lauf(i, 0.0, 1.0, None) for i in range(96)]
    ck('W1 ohne Plan laeuft er genau wie der echte', e == [0.0] * 96 and abs(S.weg) < 1e-9, (sum(e), S.weg))
    S = Speicher(d, R)
    e = [S.lauf(i, 0.0, 1.0, [1 if i < 8 else 0, 60.0, 45.0]) for i in range(96)]
    ck('W2 frueher geheizt: mehr Strom, waermer, und der Rest ist etwas wert', 1.5 < sum(e) < 4.5 and S.weg > 1.0 and 0.0 < S.kwh() < sum(e), (sum(e), S.weg, S.kwh()))
    ck('W2b mehr als dieser Strom kann nicht darin sein', S.weg * d['c_k'] < sum(e), (S.weg, sum(e)))
    R = [(0.5 if i % 24 in (0, 1, 2, 3) else 0.0, 45.0 + (i % 24 if i % 24 < 5 else 5.0 - (i % 24 - 4) * 0.25)) for i in range(96)]
    S = Speicher(d, R)
    e = [S.lauf(i, 0.0, 1.0, [0, 60.0, 30.0]) for i in range(96)]
    ck('W3 gesperrt: weniger Strom, kaelter', sum(e) < -1.0 and S.weg < -1.0 and S.kwh() < 0.0, (sum(e), S.weg))
    S = Speicher(d, [(0.0, 57.0 - 0.05 * i) for i in range(96)], {'weg': -8.0})
    e = [S.lauf(i, 0.0, 1.0, [1, 62.0, 45.0]) for i in range(96)]
    ck('W3a wer heizt, heizt am echten vorbei bis zu seiner Abschalttemperatur weiter', sum(e[:12]) > 2.5, sum(e[:12]))
    ck('W3b kaelter als seine eigene Temperatur laesst es ihn nicht werden', min(R[95][1] + S.weg, 99.0) > 20.0, S.weg)
    h = Speicher(dict(d, weg='heben', cop=3.0, eigen_c=48.0), R)
    e = [h.lauf(i, 0.0, 1.0, [0, 60.0, 48.0]) for i in range(96)]
    ck('W4 laesst die App ein Geraet in Ruhe, das sie nur zum Heizen anstossen kann, laeuft es wie wirklich', e == [0.0] * 96, sum(e))
    h = Speicher(d, [(None, None)] * 96)
    ck('W5 ungemessen: kein Unterschied, kein Urteil', all(h.lauf(i, 0.0, 1.0, [1, 60.0, 45.0]) == 0.0 for i in range(96)) and h.stand(0, 0.0) is None)
    S2 = Speicher(d, R, json.loads(json.dumps(S.ende())))
    ck('W6 der Unterschied geht in den naechsten Tag', S2.weg == S.weg and S2.t == S.t, S2.weg)
    ck('W7 was die App wirklich stellt, ist nichts Gedachtes; beim reinen Zeigen schon', [nur_gezeigt({'wasser_ein': {'m': {'w': {}}, 'zeigt': z}, 'wasser': {'ding_w': {'stellt': y}}}, d) for z, y in ((False, True), (False, False), (True, True))] == [False, True, True] and not nur_gezeigt({}, d))

    # --- Autos: nur unsere Preisgrenze
    Zt = [{'viertel': (dt.datetime(2026, 11, 2) + dt.timedelta(minutes=15 * i)).astimezone().isoformat(), 'preis_ct': 10.0 if i < 8 else 30.0} for i in range(96)]
    lage = lambda **x: {'1': dict({'auto': 'a', 'titel': 'Platz', 'alle': ['Platz'], 'soc': 50.0, 'kap': 60.0, 'limit': 80.0, 'min': 20.0, 'plan': 0.0, 'plan_an': False, 'plan_bis': None, 'mensch': None, 'grenze': None, 'kw': 11.0, 'preis': None, 'ct': None}, **x)}
    R = [0.0] * 40 + [2.0] * 8 + [0.0] * 48

    def autotag(L, R=R, W=None):
        A = Autos({'': R}, W)
        return A, [A.lauf(i, 1.0, 'p', L, Zt) for i in range(96)]
    A, e = autotag(lage())
    ck('A1 ohne unsere Grenze laedt es wie wirklich', e == [0.0] * 96 and A.ende() == {}, sum(e))
    A, e = autotag(lage(grenze=0.12))
    ck('A2 unsere Grenze: zur billigen Zeit voll, hoechstens bis zum Ladelimit, spaeter entsprechend weniger', abs(e[0] - 2.75) < 1e-9 and abs(sum(max(0.0, x) for x in e) - 18.0 / EFF_AUTO) < 1e-6 and abs(sum(e) - max(0.0, 18.0 / EFF_AUTO - 16.0)) < 1e-6 and e[40] == -2.0, (e[0], sum(e)))
    ck('A2b was mehr darin ist, steht zu seinem Wert', abs(A.kwh() - sum(e)) < 1e-6, (A.kwh(), sum(e)))
    ck('A3 die Grenze des Menschen ist nicht unsere: evcc laedt damit auch ohne die App', autotag(lage(grenze=0.12, mensch=0.15))[1] == [0.0] * 96)
    ck('A4 teurer als unsere Grenze: nichts', autotag(lage(grenze=0.05))[1] == [0.0] * 96)
    ck('A5 kein Auto angesteckt: nichts', autotag({})[1] == [0.0] * 96)
    ck('A6 ohne Messung an diesem Ladepunkt: nichts', autotag(lage(grenze=0.12), [None] * 96)[1] == [0.0] * 96)
    ck('A7 zwei Ladepunkte ohne eigenen Zaehler: keiner bekommt den des anderen', autotag(lage(grenze=0.12, alle=['Platz', 'Hof']))[1] == [0.0] * 96)
    A, e = autotag(lage(plan=60.0, plan_an=True), [0.0] * 6 + [2.5] * 4 + [0.0] * 86, {'a': 3.0})
    ck('A8 mit mehr darin braucht evccs Ladeplan nur die billigsten Viertelstunden', e[7] == 0.0 and -2.5 < e[6] < 0.0 and e[8] < 0.0 and abs(sum(e) + 3.0 / EFF_AUTO) < 1e-6 and A.ende() == {}, (e[6:10], A.ende()))
    A, e = autotag(lage(soc=10.0, min=20.0), [2.0] * 4 + [0.0] * 92, {'a': 3.0})
    ck('A9 der Mindeststand ist frueher erreicht', e[0] == 0.0 and abs(sum(e) + 3.0 / EFF_AUTO) < 1e-6 and A.ende() == {}, (e[:4], sum(e)))
    ck('A10 der Unterschied geht in den naechsten Tag', Autos({'': R}, json.loads(json.dumps(autotag(lage(grenze=0.12))[0].ende()))).stand().get('a', {}).get('weg', 0.0) > 1.0)
    n = Planer.grenzen(types.SimpleNamespace(g={'gem_auto_zusatz': lambda E: E['z']}), *(lambda z, alt: ({'z': z, 'evcc_autos': [{'nr': i, 'preis_eur': 0.1} for i in (1, 2, 3, 4)]}, {str(i): {} for i in (1, 2, 3, 4)}, alt))(
        {'1': {'wort': 'laden', 'eur': 0.12}, '2': {'wort': 'nicht', 'eur': None}, '3': {'wort': 'laden', 'eur': 0.2}, '4': {'wort': 'egal', 'eur': None}}, {'2': 0.3, '3': 0.15, '4': 0.05}))
    ck('A11 die Grenze wie im Treiber: laden setzt sie, nicht nimmt sie weg, wirkt sie schon, bleibt sie', n == {'1': 0.12, '3': 0.15, '4': 0.05}, n)

    x = {'1': {}}
    Planer.grenzen(types.SimpleNamespace(g={'gem_auto_zusatz': lambda E: {}}), {'evcc_autos': [{'nr': 1, 'preis_eur': 0.25}]}, x, {}, 20.0)
    ck('A11b evccs Preis und unserer stehen nebeneinander', x == {'1': {'grenze': None, 'preis': 0.25, 'ct': 20.0}}, x)
    A, e = autotag(lage(grenze=0.12, preis=0.25, ct=20.0))
    ck('A12 rechnet evcc mit einem anderen Preis, gilt unsere Grenze gegen seinen: hier 5 Cent mehr, also nie', e == [0.0] * 96, sum(e))
    ck('A12b und wo beide gleich rechnen, wie sonst', autotag(lage(grenze=0.12, preis=0.2, ct=20.0))[1] == autotag(lage(grenze=0.12))[1])
    A, e = autotag(lage(soc=95.0, limit=100.0), [0.0] * 96, {'a': 9.0, 'verkauft': 7.0})
    ck('A13 mehr als voll geht nicht', A.ende().get('a') == 3.0, A.ende())
    ck('A13b ein Auto, das evcc nicht mehr kennt, spart nichts mehr', 'verkauft' not in autotag(lage(kennt=['a']), [0.0] * 96, {'a': 1.0, 'verkauft': 7.0})[0].ende())
    ck('A13c ein anderes, das nur gerade nicht am Kabel steckt, behaelt seinen Vorrat', autotag(lage(kennt=['a', 'b']), [0.0] * 96, {'b': 7.0})[0].ende() == {'b': 7.0})
    z = [{'bezug': b, 'preis_ct': 30.0, 'verg_ct': 8.0} for b in (0.0, 1.0, 5.0, None)]
    ck('A14 was das Laden wirklich kostet: Sonne nur die Verguetung, Netz seinen Preis', abs(ladepreis([(z, [2.0, 2.0, 2.0, 2.0])]) - (0.08 + (0.3 + 0.08) / 2 + 0.3) / 3) < 1e-9 and ladepreis([(z, [0.0, None, 0.0, 0.0])]) == 0.0, ladepreis([(z, [2.0, 2.0, 2.0, 2.0])]))

    ck('L1 vorgezogen zu 20 und 30 ct, dann halb verbraucht: der Rest steht zu dem, was er gekostet hat', lagern(lagern(lagern([0.0, 0.0], 2.0, 20.0), 4.0, 30.0), 2.0, 99.0) == [2.0, 0.5], lagern(lagern(lagern([0.0, 0.0], 2.0, 20.0), 4.0, 30.0), 2.0, 99.0))
    ck('L2 weggelassen: es fehlt noch und steht mit dem da, was es gespart hat', lagern(lagern([0.0, 0.0], -2.0, 30.0), -1.0, 10.0) == [-1.0, -0.3] and lagern([-1.0, -0.3], 1.0, 20.0) == [1.0, 0.2] and lagern([1.0, 0.2], 0.0, 9.0) == [0.0, 0.0])
    ck('L3 wer fuers Laden Geld bekommt, hat es schon: der Vorrat ist dann nichts mehr wert', lagern([0.0, 0.0], 2.0, -5.0) == [2.0, 0.0])

    # --- ein Tag ohne Messung am Ladepunkt: was vorgeladen war, bleibt stehen, es ist weder verloren noch gespart
    Zg = NZ.ordnen(NZ.roh_lesen(os.path.join(H, 'a', NZ.ROH_REL)))['2026-11-03']
    v0 = {'s': 50.0, 'v': 50.0, 'rest': -1.2, 'loch': False, 'gilt': None, 'da': False, 'lager': {'auto': [4.0, 1.2]}, 'autos': {'a': 5.0}, 'wasser': {'w': {'weg': 2.0}}}
    x, y = tag_rechnen(Zg, K, v0, [], lambda *a: None), tag_rechnen(Zg, K, dict(v0, rest=0.0, lager={}), [], lambda *a: None)
    ck('T1 ein Tag ohne Messung bucht den Vorrat im Auto nicht aus', abs(x['mehr'] - y['mehr']) < 1e-9 and x['weiter']['autos'] == {'a': 5.0} and x['weiter']['lager'] == {'auto': [4.0, 1.2]} and x['weiter']['wasser'] == {'w': {'weg': 2.0}}, (x['mehr'], y['mehr'], x['weiter']['autos']))

    # --- gegen eine zweite Rechnung: dasselbe Haus wirklich so gefahren (Akku, Sonne, ein Geraet, das mehr und spaeter weniger nimmt)
    class _Fest:   # ein Geraet, das genau programm (kWh je Viertelstunde) mehr nimmt
        def __init__(self, programm, x=0.0):
            self.p, self.x, self.t, self.weg = programm, x, 50.0, 0.0

        def lauf(self, i, von, h, a):
            self.x += self.p[i] * h
            return self.p[i] * h
        kwh, da, stand = lambda self: self.x, lambda self, i: True, lambda self, i, v: {'t': 50.0}
        ende = lambda self: {'x': self.x}
    Kf = {'rein': 0.1, 'raus': 0.09, 'min_pct': 10.0, 'lade': 1.25, 'entlade': 1.25, 'folgt': ((0.0, 0.0), (0.0, 0.0)), 'steht': False, 'angenommen': False}

    Jw, Jv = [], []   # je Geraet: fuer STV6

    def beide(sonne, wort, mehr_ab, tage=3):
        s_, sw, vor_, x_, wahr, summe = 50.0, 50.0, None, 0.0, 0.0, 0.0
        for d_ in range(tage):
            Zf, prog = [], [0.75 if mehr_ab <= i < mehr_ab + 8 else -0.75 if 68 <= i < 76 else 0.0 for i in range(96)]
            for i in range(96):
                n, pr = 0.2 - (sonne if 36 <= i < 64 else 0.0), 15.0 if i < 20 else 40.0 if 68 <= i < 84 else 28.0
                b, e, l, _nz, ab_, s_ = schritt(n, s_, Kf, {}, 1.0)
                bw, ew, _l, _n, _ab, sw = schritt(n + prog[i], sw, Kf, wort(i), 1.0)
                wahr += ((bw - b) * pr - (ew - e) * 8.0) / 100.0
                Zf.append({'viertel': (dt.datetime(2026, 11, 2 + d_) + dt.timedelta(minutes=15 * i)).astimezone().isoformat(), 'bezug': b, 'einsp': e, 'laden': l, 'entladen': ab_, 'soc': s_, 'pv': 0.0, 'wp': 0.0, 'stellt': '', 'preis_ct': pr, 'verg_ct': 8.0})
            t0 = int(dt.datetime.fromisoformat(Zf[0]['viertel']).timestamp())
            x = tag_rechnen(Zf, Kf, json.loads(json.dumps(vor_)) if vor_ else None, [(t0 + 900 * i, i) for i in range(96)],
                            lambda k, q, _st=None: [(t0 + 900 * (k + j), dict({'halt': None, 'netz': None, 'lade': None}, **wort(k + j))) for j in range(4)], {'w': _Fest(prog, x_)})
            vor_, summe = x['weiter'], summe + x['mehr']
            Jw.append((x['je'], x['mehr']))
            x_ = vor_['wasser']['w']['x']
        return summe, wahr + (s_ - sw) * Kf['raus'] * WR * sum(z['preis_ct'] for z in Zf) / 9600.0
    nachts_ = lambda i: {'netz': 3000.0} if i < 12 else {'halt': 0.0} if i < 68 else {}
    F_ = [(so, n_, ab_m) + beide(so, w_, ab_m) for so in (0.0, 0.6, 1.2, 2.5) for n_, w_ in (('frei', lambda i: {}), ('nachts', nachts_)) for ab_m in (4, 40)]
    ck('Z1 Sonne, voller Akku und ein Geraet dazu: Cent fuer Cent wie wirklich gefahren', all(abs(a - b) < 0.01 for *_x, a, b in F_), [x for x in F_ if abs(x[3] - x[4]) >= 0.01])

    def vorrat(sonne, ab_m):   # nur vorgezogen, am Abend noch alles darin
        Zf = [{'viertel': (dt.datetime(2026, 11, 2) + dt.timedelta(minutes=15 * i)).astimezone().isoformat(), 'bezug': max(0.0, 0.2 - (sonne if 36 <= i < 64 else 0.0)), 'einsp': max(0.0, (sonne if 36 <= i < 64 else 0.0) - 0.2), 'laden': 0.0, 'entladen': 0.0,
               'soc': 50.0, 'pv': 0.0, 'wp': 0.0, 'stellt': '', 'preis_ct': 15.0 if i < 20 else 28.0, 'verg_ct': 8.0} for i in range(96)]
        x = tag_rechnen(Zf, dict(OHNE_AKKU), None, [(0, 0)], lambda *a: None, {'w': _Fest([0.75 if ab_m <= i < ab_m + 8 else 0.0 for i in range(96)])})
        Jv.append(x['je'])
        Jv.append(tag_rechnen(Zf, dict(OHNE_AKKU), x['weiter'], [], lambda *a: None, {'w': _Fest([0.0] * 96, 6.0)})['je'])   # am Tag danach ruehrt sich nichts
        return x['weiter']['lager']['w'] + [x['mehr']]
    x = [vorrat(2.5, 40), vorrat(0.0, 40), vorrat(0.0, 4)]
    ck('Z2 vorgezogen und noch nicht verbraucht: weder gespart noch verloren, der Vorrat steht zu dem, was er gerade kostete (Sonne 8, mittags 28, nachts 15 ct)',
       all(abs(a - 6.0) < 1e-9 and abs(b - 0.06 * c) < 1e-9 and abs(m_) < 1e-9 for (a, b, m_), c in zip(x, (8.0, 28.0, 15.0))), x)
    Tl = Tageslauf([dict(z_, viertel='2026-11-02T0%d:00:00+01:00' % i) for i, z_ in enumerate([{'bezug': 1.0, 'einsp': 0.0, 'laden': 0.0, 'entladen': 0.0, 'soc': 50.0, 'pv': 0.0, 'preis_ct': 20.0, 'verg_ct': 8.0}] * 2)], {0, 1}, dict(OHNE_AKKU), 50.0, [], lambda *a: None,
                   W={'a': _Fest([6.0, 1.0]), 'b': _Fest([-2.0, -1.0])})
    Tl.weg(0, 1.0, 50.0), Tl.weg(1, 1.0, 50.0)
    x = [{j: round(y[1], 6) for j, y in q[8].items()} for q in Tl.spur]
    ck('Z3 das eine mehr, das andere weniger: jedes mit seinem Vorzeichen', x == [{'a': 1.2, 'b': -0.4}, {'a': 0.2, 'b': -0.2}] and abs(Tl.w_eur - 2.0) < 1e-9, (x, Tl.w_eur))
    x = [{'d': '2026-11-0%d' % i, 'um': 0.0, 'rest': 1.0} for i in (2, 3, 5)]
    ck('Z4 was am Ende einer Folge von Tagen noch offen ist, macht die Summe ungenauer', abs(genau(x) - genau([dict(y, rest=0.0) for y in x]) - 2.0 * UNSICHER['rest']) < 1e-9 and genau([x[0], dict(x[1], neu=True), x[2]]) - genau(x) == UNSICHER['rest'] and UNSICHER['rest'] > 0.5)

    # --- der Verteiler als Rechner: liest nichts von heute, und wo es keinen Hausakku zu stellen gibt, sind seine Auftraege leer
    pf = os.path.join(H, 'verteiler_probe.py')
    with open(pf, 'w', encoding='utf-8') as f:
        f.write('P = {"akku_p_max_kw": 5.0}\nNL_MIN_CODE_KWH, Z4B_VIERTEL_N = 1.0, 8\n_ab_evcc = lambda: False\n_ab_akku_kann = lambda: None\nnl_min_kwh = lambda x: None\nakku_nicht_stellen = lambda E: False\n'
                'def heute(*a):\n    raise OSError("liest eine Datei von heute")\n_rahmen_mensch = ga_fahrten = _gt_anmeldungen = heute\ndef optimiere(E, jetzt):\n    raise ValueError("plant den Hausakku")\n')
    P_ = Planer(pf, None, False)
    try:
        x = [P_.g['_rahmen_mensch']('prio', 7), P_.g['ga_fahrten'](), P_.g['_gt_anmeldungen']()]
    except OSError as e:
        x = str(e)
    ck('V1 im Verteiler als Rechner liest nichts eine Datei von heute', x == [7, {}, {}], x)
    j_ = dt.datetime(2026, 11, 2, 1, 7).astimezone()
    x = P_.auftraege({'jetzt': j_, 'E': {}, 'P': {'akku_p_max_kw': 5.0}}, 50.0, {}, {'autos': {}})[0]
    ck('V2 kein Hausakku zu stellen und gerade kein Auto am Kabel: ein Plan mit leeren Auftraegen, nicht keiner', len(x) == 8 and x[0] == (int(j_.timestamp()) // 900 * 900, {'halt': None, 'netz': None, 'lade': None}), x[:1])
    try:
        Planer(pf, None, True).auftraege({'jetzt': j_, 'E': {}, 'P': {'akku_p_max_kw': 5.0}}, 50.0, {}, {'autos': {}}); gut = False
    except Exception:   # noqa: BLE001
        gut = True
    ck('V3 (Gegenprobe: mit Stellweg wird er geplant)', gut)

    # --- ein Geraet, mit dem der Plan nicht rechnen konnte, nimmt den anderen nichts
    d2 = [dict(d, id=i, stellweg='ding_' + i, fuehler='f' + i, messung=['p' + i]) for i in 'uv']
    alt_w = {k: getattr(WW, k) for k in ('geraete', 'temperatur', 'merker_schreiben', 'merker_lesen')}
    try:
        WW.geraete, WW.temperatur, WW.merker_schreiben = lambda a: d2, lambda *a: 50.0, lambda *a: None
        WW.merker_lesen = lambda h_: {'dinge': {'u': {'u': 1, 'u2': 0, 'stand': 1}, 'v': {}}}

        def einplanen(ha, E, *a):
            E['wasser'] = {'ding_u': {'wort': 'laden', 'hoch_c': 60.0, 'unter_c': 45.0}, 'ding_v': {'fehler': 'kaputt'}}
        P_ = types.SimpleNamespace(g={'_VT_ANLAGE': None, '_ss_scharf': lambda s_: False, 'wasser_einplanen': einplanen})
        sn = {'jetzt': dt.datetime(2026, 11, 2, 1).astimezone(), 'E': {'wasser_ein': {'Z': {'f' + i: {} for i in 'uv'}, 'm': {i: {'zapf_fest': None} for i in 'uv'}, 'zeigt': True, 'zusatz': {}}}}
        f = Planer.wasser(P_, sn, {i: {'t': 50.0, 'heizt': False, 'kw': 0.0, 'verlauf': []} for i in 'uv'}, {'v': {'stand': 7}}, '')
        x = f()
        WW.merker_lesen = lambda h_: {'dinge': {'u': {'u': 0, 'u2': 1, 'stand': 1}, 'v': {}}}
        ck('W9 waehlt die gemeinsame Rechnung danach einen anderen Lauf, gilt der', f()[0] == {'u': [0, 1, 60.0, 50.0]}, f())
        ck('W8 fuer ein Geraet gab es keinen Auftrag: die anderen zaehlen weiter', x == ({'u': [1, 0, 60.0, 50.0]}, {'u': {'u': 1, 'u2': 0, 'stand': 1}, 'v': {'stand': 7}}), x)
    finally:
        for k, f in alt_w.items():
            setattr(WW, k, f)

    # --- ganze Tage im Haus ohne Hausakku, oder mit einem, den die App nicht stellt
    class _AutoPlaner(_ProbePlaner):
        def auftraege(self, snap, soc, merk, stand=None):
            L, m = _ProbePlaner.auftraege(self, snap, soc, merk)
            self.soc = soc
            L[0][1]['a'] = lage(grenze=0.21, auto='a')
            return L, m
    H_ = os.path.join(H, 'x1')
    teuer = lambda t: 20.0 if t.hour < 4 else 40.0
    _probehaus(H_, 3, halten, teuer, lambda t: 0.25 + (2.0 if 17 <= t.hour < 19 else 0.0), kap=10.0)
    for n_ in os.listdir(os.path.join(H_, EINGANG_REL)):
        with gzip.open(os.path.join(H_, EINGANG_REL, n_), 'rb') as f:
            y = _Leser(f).load()
        y['E']['auto_mit'] = True
        with gzip.open(os.path.join(H_, EINGANG_REL, n_), 'wb', compresslevel=1) as f:
            pickle.dump(y, f)
    Zr = NZ.roh_lesen(os.path.join(H_, NZ.ROH_REL))

    def zaehler(namen):
        with open(os.path.join(H_, GERAETE_REL), 'w', encoding='utf-8') as f:
            f.write('viertel,ding,kwh,t_c\n' + ''.join('%s,%s,%s,\n' % (z_['viertel'], namen(z_['viertel'][:10]), 2.0 if 'T17' <= z_['viertel'][10:13] < 'T19' else 0.0) for z_ in Zr))
    zaehler(lambda d_: 'auto:')
    P_ = _AutoPlaner(ruhig)
    D, n, _o = lauf(H_, morgen(3), lambda: P_, akku, autos={'auto:': 'x'}, stellbar=False)
    x = anzeige(os.path.join(H_, TAG_REL), morgen(3))
    ck('X1 der Hausakku ohne Stellweg zaehlt nicht mit, das Auto schon', [y.get('zaehlt') for y in D.values()] == [['auto']] * 3 and x['zaehlt'] == ['auto'] and P_.soc == 50.0, [(y['grund'], y.get('zaehlt'), y.get('nicht')) for y in D.values()])
    ck('X2 und nur aus dem Laden des Autos kommt der Unterschied', all(y['mit'] < y['ist'] and {q['art'] for q in y['zeilen']} <= {'auto_mehr', 'auto_weniger', 'klein', 'abend', 'morgen'} for y in D.values()), [(y['ist'], y['mit'], [q['art'] for q in y['zeilen']]) for y in D.values()])
    spar = sum(y['ist'] - y['mit'] for y in D.values())
    ck('X3 gespart ist hoechstens der Preisunterschied dessen, was es wirklich lud', 0.0 < spar <= 3 * 16.0 * 0.2 + 0.05, spar)
    Dv, n, _o = lauf(H_, morgen(3), lambda: _AutoPlaner(halten), akku, autos={'auto:': 'x'})
    ck('X7 kommt der Hausakku dazu, bleiben die fertigen Tage, wie sie sind', n == 0 and Dv == D, n)
    for r_ in (TAG_REL, STAND_REL):
        os.unlink(os.path.join(H_, r_))
    Dv, n, _o = lauf(H_, morgen(2), lambda: _AutoPlaner(halten), akku, autos={'auto:': 'x'})
    Dn, n2, _o = lauf(H_, morgen(3), lambda: _AutoPlaner(halten), akku, autos={'auto:': 'x'}, stellbar=False)
    ck('X8 stellt die App den Hausakku nicht mehr, wird jeder Tag ohne ihn neu gerechnet, und kein Rest von ihm bleibt haengen',
       [y['zaehlt'] for y in Dv.values()] == [['akku', 'auto']] * 2 and n2 == 3 and {d_: (y['mit'], y['zaehlt']) for d_, y in Dn.items()} == {d_: (y['mit'], y['zaehlt']) for d_, y in D.items()}, [(y['mit'], y.get('zaehlt')) for y in list(Dv.values()) + list(Dn.values())])
    S_ = stand_lesen(os.path.join(H_, STAND_REL))
    ck('X9 der Stand sagt, ob der Hausakku dabei war', S_['abend']['ohne'] is True, S_.get('abend', {}).get('ohne'))
    D0, n, _o = lauf(H_, morgen(3), lambda: 1 / 0, akku, stellbar=False)
    ck('X10 zaehlt gar nichts mehr mit, stehen auch keine alten Tage mehr da', not any(not y.get('grund') for y in D0.values()) and anzeige(os.path.join(H_, TAG_REL), morgen(3)) is None, D0)
    alt_n = NZ._null
    NZ._null = lambda T_: all(z_['soc'] == 50.0 for Z_ in T_.values() for z_ in Z_)
    try:
        Dn, n, _o = lauf(H_, morgen(3), lambda: _AutoPlaner(ruhig), akku, autos={'auto:': 'x'}, stellbar=False)
    finally:
        NZ._null = alt_n
    ck('X11 ob die Anlage abregelt, liest sie am wirklichen Akku ab, auch wenn er nicht mitzaehlt', [y['grund'] for y in Dn.values()] == [None] * 3, [y['grund'] for y in Dn.values()])
    lauf(H_, morgen(3), lambda: _AutoPlaner(halten), akku, autos={'auto:': 'x'})
    with open(os.path.join(H_, NZ.ROH_REL), encoding='utf-8') as f:
        roh_t = f.read()
    with open(os.path.join(H_, NZ.ROH_REL), 'w', encoding='utf-8') as f:
        f.write('\n'.join(z_ + ('A' if z_.startswith('2026-11-04') else '') for z_ in roh_t.split('\n')))   # letzte Spalte: stellt
    Dn, n, _o = lauf(H_, morgen(3), lambda: 1 / 0, akku, stellbar=False, autos={'auto:': 'x'})
    ck('X13 stellt sie inzwischen selbst, bleiben die Tage davor stehen: neu gerechnet wuerden sie nicht mehr', all(d_ in Dn and not Dn[d_].get('grund') for d_ in ('2026-11-02', '2026-11-03')), {d_: y.get('grund') for d_, y in Dn.items()})
    with open(os.path.join(H_, NZ.ROH_REL), 'w', encoding='utf-8') as f:
        f.write(roh_t)
    x = []
    for weg_ in (False, True):   # zwei Tage ohne ihn, der dritte mit
        for r_ in (TAG_REL, STAND_REL):
            if os.path.exists(os.path.join(H_, r_)):
                os.unlink(os.path.join(H_, r_))
        lauf(H_, morgen(2), lambda: _AutoPlaner(ruhig), akku, autos={'auto:': 'x'}, stellbar=False)
        if weg_:
            os.unlink(os.path.join(H_, STAND_REL))
        y = lauf(H_, morgen(3), lambda: _AutoPlaner(ruhig), akku, autos={'auto:': 'x'})[0]['2026-11-04']
        x.append((y['mit'], y['zaehlt']))
    ck('X12 der Hausakku kommt dazu: er faengt beim echten an, nicht beim Stand der Tage ohne ihn', x[0] == x[1] and x[0][1] == ['akku', 'auto'], x)
    for wie, namen, soll in (('X6 ein Ladepunkt, den die Aufzeichnung nicht kennt, neben einem gemessenen: auch dann nicht', lambda d_: 'auto:', [{'auto': 'messung'}] * 3), ('X4 ein umbenannter Ladepunkt verdirbt nur, was vor dem neuen Namen lag', lambda d_: 'auto:' if d_ == '2026-11-02' else 'auto:Hof', [{'auto': 'messung'}, {}, {}]),
                             ('X5 ein Ladepunkt ohne Messung: der Tag zaehlt ohne die Autos', lambda d_: 'auto:Hof' if d_ != '2026-11-03' else 'w', [{}, {'auto': 'messung'}, {}])):
        zaehler(namen)
        for r_ in (TAG_REL, STAND_REL):
            if os.path.exists(os.path.join(H_, r_)):
                os.unlink(os.path.join(H_, r_))
        D, n, _o = lauf(H_, morgen(3), lambda: _AutoPlaner(ruhig), akku, autos={'auto:Hof': 'x'}, stellbar=False)
        ck(wie, [y.get('nicht') for y in D.values()] == soll, [(y['grund'], y.get('nicht'), y.get('ist'), y.get('mit')) for y in D.values()])

    # --- was zaehlt: nur, was die App hier stellen kann
    def anl(wege, dinge=(), plaetze=()):
        def sw(n):
            if n not in wege:
                raise KeyError(n)
            return {'steller': wege[n]}
        return types.SimpleNamespace(stellweg=sw, dinge=lambda art=None: list(dinge), hat_platz=lambda p: p in plaetze)
    g = lambda i, **x: {'id': i, 'geraet': dict({'name': i.upper(), 'stellweg': 'ding_' + i}, **x)}
    w = {'leistung': {'w': 2000, 'messung': 'sensor.w'}, 'schalten': {'art': 'schalter', 'normal': 'an', 'kontakte': [{'entity': 'switch.x'}]}, 'ziel': {'soll': 60}, 'vorlage': 'elektroboiler',
         'wasser': {'liter': 200, 'eigen_c': 45, 'hoch_c': 60, 'fuehler': 'sensor.t'}}
    ohne = lambda k: {x: dict(y) if isinstance(y, dict) else y for x, y in w.items() if x != k}
    je = lambda i: dict(w, leistung={'w': 2000, 'messung': 'sensor.w_' + i})
    D = [g('a', **je('a')), g('b', **je('b')), g('c', **ohne('wasser')), g('e', **dict(w, leistung={'w': 2000})), g('f', **dict(je('f'), wasser={'liter': 200, 'eigen_c': 45, 'hoch_c': 60})), g('h', vorlage='haushaltsgeraet_stecker'), g('i', waerme={'x': 1})]
    alt_g = WW.geraete
    WW.geraete = lambda a: [WW.lesen(x['id'], x['geraet']) for x in a.dinge() if x['geraet'].get('wasser')]
    try:
        x = was_zaehlt(anl({'ding_' + i: 'ha_profil' for i in 'acefhi'} | {'ding_b': 'niemand', 'sg_ready': 'evcc'}, D, ('waermepumpe',)))
        z = was_zaehlt(anl({'ding_a': 'ha_profil', 'ding_b': 'niemand'}, [g('a', **w), g('b', **w)]))
        ck('teilen sich zwei Geraete einen Zaehler, zaehlt derselbe Strom nicht doppelt', (z[0], z[3]) == ([], [('A', 'strom')]), z)
        ck('E334 gezaehlt wird nur, was einen Stellweg hat', [d_['id'] for d_ in x[0]] == ['a'], [d_['id'] for d_ in x[0]])
        ck('E334 was die App stellen kann und nicht mitzaehlt, steht mit Grund da; was sie nicht stellen kann, gar nicht', x[3] == [('C', 'groesse'), ('E', 'strom'), ('F', 'fuehler'), ('H', 'geraet'), ('I', 'heizung'), ('W\u00e4rmepumpe', 'heizung')], x[3])
        ck('E334 ein Hausakku ohne Stellweg zaehlt nicht', [was_zaehlt(anl(k_))[2] for k_ in ({'hausakku': 'evcc'}, {'hausakku': 'niemand'}, {'hausakku': None}, {})] == [True, False, False, False])
        ck('E334 ohne Stellweg fuer die Waermepumpe kein Wort ueber sie', was_zaehlt(anl({'sg_ready': 'niemand'}, (), ('waermepumpe',)))[3] == [])
    finally:
        WW.geraete = alt_g
    S = {'abzug': [('auto.w', 'sensor.lp', 1.0)]}
    ck('E334 Autos nur, wo die App evcc den Rahmen gibt', [ladepunkte(anl(k, (), pl), S, []) for k, pl in (({'evcc_rahmen': 'eigen'}, ('auto',)), ({'evcc_rahmen': 'evcc'}, ('auto',)), ({}, ('auto',)), ({'evcc_rahmen': 'eigen'}, ()))] == [({'auto:': 'sensor.lp'}, None), ({}, None), ({}, None), ({}, None)])
    k = anl({'evcc_rahmen': 'eigen'}, (), ('auto',))
    ck('E334 Autos nur gemessen', ladepunkte(k, {'abzug': []}, []) == ({}, 'strom') and ladepunkte(k, S, [{'titel': 'Hof', 'entity': None}]) == ({}, 'strom') and ladepunkte(k, S, [{'titel': 'Hof', 'entity': 'sensor.h'}])[0] == {'auto:': 'sensor.lp', 'auto:Hof': 'sensor.h'})
    pf = os.path.join(H, 'haus', 'mitapp.json')
    tage_schreiben(pf, {'2026-11-02': {'d': '2026-11-02', 'ist': 1.0, 'mit': 0.5, 'um': 0.0, 'grund': None, 'zaehlt': ['akku', 'b', 'auto'], 'nicht': {'c': 'messung', 'weg': 'messung'}}}, 0, dt.date(2026, 11, 3), {'namen': {'b': 'Boiler', 'c': 'Kessel'}, 'nicht': [['Trockner', 'geraet']]})
    tage_schreiben(pf, tage_lesen(pf), 0, dt.date(2026, 11, 3))
    x = anzeige(pf, dt.date(2026, 11, 3))
    ck('E334 die Seite nennt, was mitzaehlt und was nicht', x['zaehlt'] == ['akku', 'Boiler', 'auto'] and x['nicht'] == [['Kessel', 'messung'], ['Trockner', 'geraet']], (x['zaehlt'], x['nicht']))

    T_ = {'2026-11-0%d' % i: {'d': '2026-11-0%d' % i, 'ist': 1.0, 'mit': 0.5, 'um': 0.0, 'grund': None, 'zaehlt': z_} for i, z_ in ((2, ['akku']), (3, ['akku', 'auto']), (4, ['akku', 'b', 'auto']))}
    tage_schreiben(pf, T_, 0, dt.date(2026, 11, 5))
    x = anzeige(pf, dt.date(2026, 11, 5))
    ck('E334 und was nur an einem Teil der Tage mitzaehlte', x['teils'] == [['Boiler', 1], ['auto', 2]], x['teils'])
    T_['2026-11-04'].update(zaehlt=['akku', 'auto'], nicht={'b': 'messung'}); T_['2026-11-03']['zaehlt'] = ['akku', 'b', 'auto']
    tage_schreiben(pf, T_, 0, dt.date(2026, 11, 5)); x = anzeige(pf, dt.date(2026, 11, 5))
    ck('E334 eine Messluecke am letzten Tag nimmt nichts aus der Summe: Boiler zaehlt an einem Tag mit und steht nicht unter nicht mitgerechnet', x['zaehlt'] == ['akku', 'auto', 'Boiler'] and ['Boiler', 1] in x['teils'] and 'Boiler' not in [w_ for w_, _ in x['nicht']], (x['zaehlt'], x['teils'], x['nicht']))

    # --- Mitschnitte sind Daten, kein Programm
    pf = os.path.join(H, 'boese.gz')
    for b in (b'cos\nsystem\n(S"true"\ntR.', b'cbuiltins\ngetattr\n(cdatetime\ndatetime\nS"now"\ntR.', pickle.dumps(os.getcwd)):
        with gzip.open(pf, 'wb') as f:
            f.write(b)
        try:
            mitschnitt_lesen(pf); gut = False
        except pickle.UnpicklingError:
            gut = True
        ck('U1 fremder Code im Mitschnitt wird nicht geladen', gut, b[:20])
    with gzip.open(pf, 'wb') as f:
        pickle.dump({'jetzt': dt.datetime(2026, 11, 2, 1, tzinfo=zoneinfo.ZoneInfo('Europe/Berlin')), 'E': {'x': {1}, 'y': dt.timezone.utc}}, f)
    ck('U2 Zeiten mit Zone gehen', mitschnitt_lesen(pf)['jetzt'].utcoffset() == dt.timedelta(hours=1))
    with open(pf, 'w', encoding='utf-8') as f:
        f.write('{"tage": {"2026-11-02": {"ist": 1}, "x": 3, "2026-11-03": {"ist": 1, "mit": 2, "um": 0, "grund": null}}}')
    ck('U3 ein kaputter Tag faellt weg, der Rest bleibt', list(tage_lesen(pf)) == ['2026-11-03'], tage_lesen(pf))

    # --- FUEHLER_NULL_V1
    pf = os.path.join(H, 'fuehler.csv')
    with open(pf, 'w', encoding='utf-8') as f:
        f.write('viertel,ding,kwh,t_c\n' + ''.join('v%d,w,0.002,%s\n' % (i, t_) for i, t_ in enumerate(('52.0', '0', '0.0', '-127', '100', '', '51.9'))))
    x = [geraete_lesen(pf)['w']['v%d' % i] for i in range(7)]
    ck('FN1 ein Fuehler, der aussetzt und 0 Grad meldet, ist keine Temperatur, sein Strom zaehlt weiter', [y_[1] for y_ in x] == [52.0, None, None, None, None, None, 51.9] and all(y_[0] == 0.002 for y_ in x), x)

    # --- MITGEHEN_V1, SPRUNG_V1, LUECKE_V1, JE_GERAET_V1
    Kv = K
    ck('STV2 Luecke: was der gedachte nicht mehr hatte, kommt aus dem Netz', abs(NZ._luecke(12.0, -10.0, Kv, 40.0, 0.2) - 8.0 * 0.09 * WR * 0.4) < 1e-9 and abs(NZ._luecke(12.0, -10.0, Kv, None, 0.2) - 8.0 * 0.09 * WR * 0.2) < 1e-9
       and NZ._luecke(50.0, -10.0, Kv, 40.0, 0.2) == 0.0 and NZ._luecke(12.0, 10.0, Kv, 40.0, 0.2) == 0.0 and abs(NZ._luecke(5.0, -1.0, Kv, 40.0, 0.2) - 1.0 * 0.09 * WR * 0.4) < 1e-9)

    def tagv(V, luecke=(), verlust=0.02, start=(50.0, 12.0), auftrag=None, ab=0.0, spaet=False, W=None):
        """der echte Akku steht gehalten bei start[0] und verliert (verlust: Zahl oder f(Stelle)), der gedachte (start[1]) laeuft von selbst oder nach auftrag; luecke: {Stelle: Prozentpunkte}, die der echte
        ungemessen verlor, spaet: der Ladestand springt erst danach; ab: kWh je Viertelstunde, die der echte abgibt"""
        Z, v, t0 = [], start[0], dt.datetime(2026, 11, 2).astimezone()
        for i in range(96):
            v -= dict(luecke).get(i - 1 if spaet else i, 0.0 if spaet and i in dict(luecke) else verlust(i) if callable(verlust) else verlust) + ab / V['raus']
            z = {'viertel': (t0 + i * dt.timedelta(minutes=15)).isoformat(), 'preis_ct': 30.0, 'verg_ct': 8.0, 'bezug': 0.1, 'einsp': 0.0, 'laden': 0.0, 'entladen': ab, 'wp': 0.0, 'pv': 0.0, 'geregelt': 0.0, 'soc': v, 'stellt': ''}
            Z.append(dict(z, bezug=None, laden=None, entladen=None) if i in dict(luecke) else z)
        return tag_rechnen(Z, V, {'s': start[1], 'v': start[0], 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}, [(t_, t_) for t_ in range(int(t0.timestamp()), int(t0.timestamp()) + 86400, 900)] if auftrag else [],
                           lambda k, s, _st=None: [(k, dict({'halt': None, 'netz': None, 'lade': None}, **auftrag))], W)
    a_, b_ = tagv(Kv), tagv(Kv, verlust=0.0)
    ck('STV3 leer steht auch der gedachte nicht umsonst: sein Ladestand sinkt weiter', 8.0 < a_['weiter']['s'] < 8.4 and b_['weiter']['s'] == 10.0, (a_['weiter']['s'], b_['weiter']['s']))
    ck('STV4 stehen beide leer, macht das keinen Unterschied', abs(tagv(Kv, start=(10.0, 10.0))['mehr']) < 1e-9, tagv(Kv, start=(10.0, 10.0))['mehr'])
    c_, e_ = tagv(Kv, {40: 10.0}), tagv(Kv, {40: 0.02})
    s_ = lambda *a, **k: tagv(Kv, *a, **k)['weiter']['s']
    ck('STV7 gibt der echte ab, was seine Anzeige zeigt, verliert der gedachte im Stehen nichts dazu', abs(s_(verlust=0.0, start=(50.0, 50.0), auftrag={'halt': 0.0}, ab=0.02) - 50.0) < 1e-6 and abs(s_(verlust=0.0, start=(50.0, 10.0), ab=0.02) - 10.0) < 1e-6, s_(verlust=0.0, start=(50.0, 50.0), auftrag={'halt': 0.0}, ab=0.02))
    ck('STV8 stehen beide, geht er genau mit dem echten, auch in Stufen, leer und mit einem Geraet daneben', all(abs(s_(start=(x_, x_), verlust=lambda i: 0.64 if i % 32 == 9 else 0.0, auftrag={'halt': 0.0}, W=w_) - (x_ - 1.92)) < 1e-6 for x_ in (50.0, 10.0)
       for w_ in (None, {'w': _Fest([0.1] * 96)})), [s_(start=(x_, x_), verlust=lambda i: 0.64 if i % 32 == 9 else 0.0, auftrag={'halt': 0.0}) for x_ in (50.0, 10.0)])
    x = tagv(Kv, start=(50.0, 50.0))
    ck('STV9 gibt der gedachte ab, geht er trotzdem mit, wenn der echte im Stehen verliert, unter seine Untergrenze aber nur im Stehen', abs(x['weiter']['s'] - (50.0 - sum(y_[5] for y_ in x['spur']) / 0.09 - 0.02 * 96)) < 1e-6 and sum(1 for y_ in x['spur'] if y_[5] > 0.05) > 20, x['weiter']['s'])
    def luecke_(Zl, **k):
        R_ = tag_rechnen(Zl, Kv, dict({'s': 10.0, 'v': 50.0, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}, **k), [], lambda k_, s: None)   # von selbst
        return R_, sum(z['eur'] for z in zeilen(Zl, R_['spur'], R_['morgen'], R_['abend'], R_['luecke'])) - R_['mehr']
    def tagz(soc, fluss, weg_):   # soc, fluss (kWh, positiv: gibt ab) je Stelle, weg_: Stellen ohne Messung am Zaehler
        t0 = dt.datetime(2026, 11, 2).astimezone()
        return [dict({'viertel': (t0 + i * dt.timedelta(minutes=15)).isoformat(), 'preis_ct': 30.0, 'verg_ct': 8.0, 'wp': 0.0, 'pv': 0.0, 'geregelt': 0.0, 'soc': soc(i), 'stellt': ''},
                     **({'bezug': None, 'einsp': None, 'laden': None, 'entladen': None} if i in weg_ else {'bezug': max(0.0, 0.1 - fluss(i) * WR), 'einsp': max(0.0, fluss(i) * WR - 0.1), 'laden': 0.0, 'entladen': fluss(i)})) for i in range(96)]
    x, y = luecke_(tagz(lambda i: 50.0 if i < 40 else 30.0, lambda i: 0.0, (40,)))
    ck('STV11 die Zeilen ergeben den Unterschied auch mit einer Luecke', abs(y) < 0.0051 and x['luecke'] > 0.4, (y, x['luecke'], x['mehr']))
    x, _y = luecke_(tagz(lambda i: 10.0 - 0.01 * (i + 1) if i < 9 or i >= 90 else None, lambda i: 0.0, (8,)), v=10.0)
    ck('STV17 80 Viertelstunden ohne Ladestand: was er im Stehen verlor, ist kein Sprung', abs(x['luecke']) < 1e-3 and abs(x['mehr']) < 1e-3, (x['luecke'], x['mehr']))
    # der echte wird gehalten (kein Strom), der gedachte auch: jeder Unterschied waere geschenkt oder verloren
    def mg(soc, s, fluss=lambda i: 0.0, weg_=(), v=None, halt=True, **k):
        Zl = tagz(soc, fluss, weg_); t_ = int(dt.datetime.fromisoformat(Zl[0]['viertel']).timestamp())
        return tag_rechnen(Zl, Kv, dict({'s': s, 'v': soc(0) if v is None else v, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}, **k), [(t_ + q_ * 900, 0) for q_ in range(96)] if halt else [], lambda k_, s_: [(t_ + q_ * 900, {'halt': 0.0, 'netz': None, 'lade': None}) for q_ in range(96)])
    x = [mg(lambda i: 60.0 if i < 40 else 100.0, a_)['weiter']['s'] for a_ in (60.0, 40.0, 80.0)]
    ck('MG1 springt der echte ohne Strom auf voll, geht der gedachte gleich weit mit, hoechstens bis voll', max(abs(p_ - q_) for p_, q_ in zip(x, (100.0, 80.0, 100.0))) < 1e-9, x)
    x = [mg(lambda i: 60.0 if i < 40 else 45.0, a_) for a_ in (80.0, 12.0)]
    ck('MG2 faellt er ohne Luecke und ohne Strom, war seine Messung stehen geblieben: der gedachte gibt so viel ab, was fehlt, kommt aus dem Netz', abs(x[0]['weiter']['s'] - 65.0) < 1e-9 and abs(x[0]['luecke']) < 1e-9 and abs(x[1]['weiter']['s'] - 10.0) < 1e-9 and abs(x[1]['luecke'] - 13.0 * 0.09 * WR * 0.3) < 1e-9, [(y_['weiter']['s'], y_['luecke']) for y_ in x])
    ab_ = lambda i: 0.0 if i >= 60 else 0.045   # die Anzeige faellt beim Abgeben doppelt so schnell, wie es stimmt, und kommt am Ende zurueck
    an_ = lambda i: 95.0 - 1.0 * min(i + 1, 60) + (30.0 if i >= 80 else 0.0)
    x = mg(an_, 95.0, ab_, v=95.0)
    ck('MG3 laeuft die Anzeige weg und kommt zurueck, bleibt genau der Strom, der verschieden floss', abs(x['weiter']['s'] - 95.0) < 1e-6 and abs(x['weiter']['s'] - x['weiter']['v'] - 60 * 0.045 / 0.09) < 1e-6, (x['weiter']['s'], x['weiter']['v']))
    x = mg(an_, 10.0, ab_, v=95.0)
    ck('MG4 was der leere gedachte nicht mitging, bekommt er beim Sprung zurueck auch nicht', abs(x['weiter']['s'] - 10.0) < 1e-6 and abs(x['weiter']['schuld']) < 1e-6, (x['weiter']['s'], x['weiter']['schuld']))
    x = mg(lambda i: an_(i) if i < 70 else an_(69), 10.0, ab_, v=95.0)['weiter']
    y = mg(lambda i: 35.0 if i < 5 else 65.0, x['s'], schuld=x['schuld'], v=35.0)['weiter']
    ck('MG5 auch nicht am naechsten Tag, und voll faengt neu an', abs(x['schuld'] - 30.0) < 1e-6 and abs(y['s'] - 10.0) < 1e-6 and mg(lambda i: 90.0 if i < 5 else 99.5, x['s'], schuld=30.0, v=90.0)['weiter']['schuld'] == 0.0, (x['schuld'], y['s']))
    x = mg(lambda i: 60.0 if i < 95 else 90.0, 80.0)['weiter']['s']
    y = mg(lambda i: 30.0, 10.0, v=33.0, loch=True)
    ck('MG9 am Rand des Tages: mehr als voll geht nicht, und was in einer Luecke ueber Mitternacht fehlte, zaehlt einmal', x == 100.0 and abs(y['weiter']['s'] - 10.0) < 1e-9 and y['weiter']['schuld'] == 0.0 and abs(y['luecke'] - 3.0 * 0.09 * WR * 0.3) < 1e-9, (x, y['weiter'], y['luecke']))
    x = [NZ._sprung({'laden': l_, 'entladen': e_}, d_, K) for l_, e_, d_ in ((0.0, 0.0, -8.0), (0.0, 2.25, -8.0), (0.0, 2.25, -14.0), (2.0, 0.0, 9.0), (0.4, 0.0, 35.0), (0.0, 0.0, 4.0))]
    ck('MG10 ein Sprung ist, was der gemessene Strom auch bei ungenauer Groesse nicht erklaert', x == [True, False, True, False, True, False], x)
    x = mg(lambda i: 50.0 if i < 40 else 52.0 if i < 60 else 50.0, 30.0)['weiter']['s']
    ck('MG6 kleine Bewegungen der Anzeige gehen hin und zurueck', abs(x - 30.0) < 1e-9, x)
    x = mg(lambda i: 60.0 if i < 40 else 100.0, 60.0, lambda i: 0.1 if i == 40 else 0.0, halt=False)['weiter']
    ck('MG7 auch wo beide dasselbe tun, zaehlt der Sprung nur einmal', x['s'] <= 100.0 and x['v'] == 100.0 and mg(lambda i: 60.0 if i < 40 else 90.0, 50.0)['weiter']['s'] == 80.0, x['s'])
    K1, Z1 = dict(K, rein=0.1, raus=0.09), tagz(lambda i: 60.0 if i < 40 else 100.0, lambda i: 0.0, ())
    x = NZ._tag([dict(z, bezug=0.0) for z in Z1], set(range(96)), K1, 40.0, 60.0, False, None)
    y = [NZ._tag(tagz(lambda i: None if i in fehlt_ else 60.0 - 5.0 * min(max(i - 39, 0), 4), lambda i: 0.45 if 40 <= i < 44 else 0.0, ()), set(range(96)), K1, 60.0, 60.0, False, None)[:2] for fehlt_ in ((), (40, 41, 42))]
    ck('MG8 ohne die App (nutzen._tag) zaehlt nur Strom: kein Sprung, und fehlt sein Ladestand, waehrend er abgibt, aendert das nichts', abs(x[1] - 40.0) < 1e-9 and y[0] == y[1], (x[1], y))

    def eins(v_, soc_, laden, entladen, a_=None, K_=Kv, s_=None, einsp=0.0, schuld=0.0, bezug=0.0, W=None, alles=False, pv=0.0):   # ruhiges Haus, Stelle 40 bis 49: der echte laedt oder gibt ab, seine Anzeige geht von v_ auf soc_
        Zl = [dict(z, pv=pv if 40 <= i < 50 else 0.0, bezug=bezug if 40 <= i < 50 else 0.0, einsp=einsp if 40 <= i < 50 else 0.0, laden=laden if 40 <= i < 50 else 0.0, entladen=entladen if 40 <= i < 50 else 0.0) for i, z in enumerate(tagz(lambda i: v_ if i < 40 else soc_, lambda i: 0.0, ()))]
        t_ = int(dt.datetime.fromisoformat(Zl[0]['viertel']).timestamp())
        r_ = tag_rechnen(Zl, K_, {'s': v_ if s_ is None else s_, 'v': v_, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True, 'schuld': schuld}, [(t_ + q_ * 900, 0) for q_ in range(96)] if a_ else [], lambda k_, s_, *g_: [(t_ + q_ * 900, a_) for q_ in range(96)], W)
        return r_ if alles else (r_['weiter']['s'], round(r_['mehr'], 6))
    x = eins(99.0, 100.0, 0.05, 0.0), eins(4.0, 0.0, 0.0, 0.045, K_=dict(Kv, min_pct=0.0)), eins(0.0, 0.0, 0.0, 0.045, K_=dict(Kv, min_pct=0.0), schuld=5.0)
    ck('MG11 laeuft die Anzeige bei gleichem Strom zu frueh voll oder leer, bleiben beide gleich', x == ((100.0, 0.0), (0.0, 0.0), (0.0, 0.0)), x)
    x = eins(100.0, 100.0, 0.2, 0.0, {'halt': None, 'netz': None, 'lade': 0.0})
    ck('MG12 der volle echte nimmt noch Strom, ohne dass seine Anzeige steigt: der gedachte verliert nichts, was er nicht nahm', abs(x[0] - 100.0) < 1e-9, x)
    x = eins(60.0, 60.0, 0.2, 0.0, {'halt': None, 'netz': None, 'lade': 0.0})[0], eins(100.0, 100.0, 0.05, 0.0, s_=50.0, einsp=0.24)[0]
    ck('MG13 unter voll geht er mit (es kommt beim naechsten Sprung zurueck), und wo der volle echte die Sonne hinausliess, nimmt der gedachte genau sie dazu', abs(x[0] - 40.0) < 1e-9 and abs(x[1] - 75.0) < 1e-9, x)
    nichts, nur = {'halt': None, 'netz': None, 'lade': 0.0}, lambda **k: dict({'halt': None, 'netz': None, 'lade': None}, **k)
    x = [eins(100.0, 100.0, 0.3, 0.0, einsp=0.1, W={'w': _Fest([q_ if 40 <= i < 50 else 0.0 for i in range(96)], 0.0)})[1] for q_ in (0.0, 0.01)]
    y = [eins(0.0, 0.0, 0.0, 0.09, K_=dict(Kv, min_pct=0.0), W={'w': _Fest([q_ if 40 <= i < 50 else 0.0 for i in range(96)], 0.0)})[1] for q_ in (0.0, 0.001)]
    z_ = eins(100.0, 100.0, 0.3, 0.0, einsp=0.1, W={'w': _Fest([-0.05 if 40 <= i < 50 else 0.0 for i in range(96)], 1.0)}, alles=True)['spur'][40]
    ck('MG14 nimmt ein Geraet ein wenig mehr, aendert das am vollen oder leeren Akku nur dieses wenige', x[0] == y[0] == 0.0 and abs(x[1]) < 0.03 and abs(y[1]) < 0.01 and abs(z_[2] - 0.15) < 1e-6 and abs(z_[3] - 0.3) < 1e-6, (x, y, z_))
    x = eins(100.0, 100.0, 0.2, 0.0, nichts, alles=True)['weiter']['schuld']
    y = mg(lambda i: 80.0 if i < 40 else 100.0, 50.0, schuld=20.0, v=80.0)['weiter']['s']
    ck('MG15 was dem vollen gedachten erlassen ist, bekommt er beim Sprung zurueck nicht noch einmal', abs(x - 20.0) < 1e-6 and abs(y - 50.0) < 1e-9, (x, y))
    x = eins(100.0, 100.0, 0.3, 0.0, nur(netz=1200.0), bezug=0.3 / WR + 0.05)
    y = eins(100.0, 100.0, 0.34, 0.0, s_=60.0, bezug=0.1375, pv=0.22)
    ck('MG16 das gilt nur fuer Sonne: laedt der echte bei voller Anzeige aus dem Netz, lief er nicht von selbst, und beide tragen den Verlust', abs(x[1]) < 0.05 and abs(y[0] - 46.85) < 0.1, (x, y))
    Zl = [dict(z, bezug=0.19 - 0.02 * WR if 40 <= i < 50 else 0.0, einsp=0.0, entladen=0.02 if 40 <= i < 50 else 0.0) for i, z in enumerate(tagz(lambda i: 60.0 - 0.2222 * min(max(i - 39, 0), 10), lambda i: 0.0, ()))]
    x = tag_rechnen(Zl, Kv, {'s': 60.0, 'v': 60.0, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}, [(int(dt.datetime.fromisoformat(Zl[0]['viertel']).timestamp()), 0)], lambda k_, s_: None)['weiter']['s']
    ck('MG17 ein mitten im Bereich gehaltener echter lief nicht von selbst: der gedachte versorgt das Haus', abs(x - 60.0 + 10 * 0.19 / WR / 0.09) < 0.5, x)
    x = [eins(70.0, 90.0, 0.0, 0.0, K_=dict(Kv, max_pct=90.0), s_=q_)[0] for q_ in (60.0, 80.0, 95.0)]
    y = [tag_rechnen([dict(z, bezug=None if i == 40 else 0.0, einsp=0.0) for i, z in enumerate(tagz(lambda i: 50.0 if i < 40 else 90.0, lambda i: 0.0, ()))], dict(Kv, max_pct=90.0), {'s': q_, 'v': 50.0, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}, [], lambda k_, s_: None)['weiter']['s'] for q_ in (30.0, 70.0)]
    ck('MG18 AKKU_LADEGRENZE_V1: beim Mitgehen kommt der gedachte nicht ueber die Ladegrenze, und wer schon darueber steht, bleibt es', x == [80.0, 90.0, 95.0] and y == [70.0, 90.0], (x, y))
    x, _y = luecke_(tagz(lambda i: 80.0 if i < 40 else None if i < 43 else 80.0 - 30.0 / 9.0 * 10.0, lambda i: 1.0 if 40 <= i < 43 else 0.0, (39,)), s=80.0, v=80.0)
    W = os.path.join(H, 'stv')
    _probehaus(W, 2, halten, um8, last)
    with open(os.path.join(W, NZ.ROH_REL), encoding='utf-8') as f:
        R_ = list(csv.DictReader(f))
    for z in R_[70:74]:
        z.update(bezug='', laden='', entladen='', einsp='')
    with open(os.path.join(W, NZ.ROH_REL), 'w', encoding='utf-8', newline='') as f:
        c = csv.DictWriter(f, NZ.KOPF_ROH); c.writeheader(); c.writerows(R_)
    D, _n, _o = lauf(W, morgen(2), lambda: _ProbePlaner(ruhig), akku)
    xw = D['2026-11-02']
    ck('STV15 und so stehen sie auch in der Datei', not xw['grund'] and abs(sum(z['eur'] for z in xw['zeilen']) - (xw['mit'] - xw['ist'])) < 0.0051, xw)
    ck('STV12 fehlt nach der Luecke noch der Ladestand, zaehlt das Gemessene kein zweites Mal', abs(x['luecke']) < 1e-6 and abs(x['mehr']) < 0.02, (x['luecke'], x['mehr']))
    y_ = luecke_(tagz(lambda i: 10.0 - 0.05 * (i + 1), lambda i: 0.004, ()), v=10.0, s=10.0)[0]
    ck('STV13 gibt der leere echte noch ein paar Wattstunden ab, geht der gedachte mit ihm', abs(y_['mehr']) < 1e-6, y_['mehr'])
    ka_ = lambda prog, x0, vor_: tag_rechnen(tagz(lambda i: 80.0, lambda i: 0.0, ()), K, vor_, [(0, 0)], lambda *a: None, {'w': _Fest(prog, x0)})
    vor_ = {'s': 80.0, 'v': 80.0, 'rest': 0.0, 'loch': False, 'gilt': None, 'da': True}
    x = ka_([0.25 if 40 <= i < 48 else 0.0 for i in range(96)], 0.0, vor_)
    y = ka_([-0.25 if 40 <= i < 48 else 0.0 for i in range(96)], 2.0, x['weiter'])
    ck('STV14 lebt ein Geraet aus dem Akku, steht sein Vorrat nicht als Gewinn da', abs(x['je']['w']) < 0.02 and abs(x['je']['w'] + y['je']['w']) < 0.02, (x['je'], y['je']))
    ck('STV5 eine Luecke schenkt dem gedachten nichts: am Ende fehlen dem echten 10 Prozentpunkte, dem gedachten der Strom aus dem Netz', abs(c_['mehr'] - e_['mehr']) < 0.01 and abs(tagv(Kv, {40: 10.0}, spaet=True)['mehr'] - e_['mehr']) < 0.01, (c_['mehr'], e_['mehr'], tagv(Kv, {40: 10.0}, spaet=True)['mehr']))
    Je = [x for w_, _o, F in os.walk(H) for f in F if f == os.path.basename(TAG_REL) for x in tage_lesen(os.path.join(w_, f)).values() if not x.get('grund') and 'je' in x]
    ck('STV6 je Geraet: die Teile ergeben den Unterschied', len(Je) > 20 and any('auto' in x['je'] for x in Je) and all(abs(sum(j_.values()) - m_) < 1e-9 for j_, m_ in Jw) and any(abs(j_['w']) > 0.1 for j_, _m in Jw) and all(abs(j_['w']) < 1e-9 and abs(j_['akku']) < 1e-9 for j_ in Jv) and len(Jv) == 6
       and all(abs(sum(x['je'].values()) - (x['mit'] - x['ist'])) < 1e-4 for x in Je)
       and list(a_['je']) == ['akku'] and abs(a_['je']['akku'] - a_['mehr']) < 1e-9, (len(Je), [x['je'] for x in Je][-3:]))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
