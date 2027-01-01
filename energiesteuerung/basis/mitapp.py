#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.mitapp -- MIT_APP_V1 (26.12.2026): was der Strom an einem Tag gekostet haette, haette die App gestellt, was sie in diesem Haus stellen kann. Fuer Haeuser, in denen sie nur zeigt.

GEMESSEN ist der Tag, wie er war (modell/kosten.csv, basis/nutzen.py). GERECHNET ist derselbe Tag, an dem Hausakku, Warmwasser und Autos tun, was die App ihnen aufgetragen haette:
  Was sie damals wusste   der Verteiler schreibt zu jedem Plan seine Eingaenge mit (verteiler/eingang/E_*.pkl.gz: Preise, Vorhersage fuer Sonne und Verbrauch von damals). Aus genau
                          diesen Eingaengen rechnet hier derselbe Verteiler den Plan noch einmal; ersetzt wird nur, was der gedachte Akku anders haette: sein Ladestand und was
                          ihm zuletzt aufgetragen war. Jeder Auftrag gilt erst ab dem Augenblick, in dem der Plan damals fertig war, und hoechstens PLAN_ALT_S lang.
  Was wirklich geschah    Sonne, Verbrauch und Preise kommen aus den Zaehlern dieses Tages. Traf die Vorhersage nicht, trifft es den gedachten Akku wie den echten.
Es zaehlt nur, was die App in genau diesem Haus stellen kann (E334, was_zaehlt): der Hausakku, Warmwasser-Waermepumpen und Elektroboiler mit eigener Messung (Speicher) und bei den Autos an evcc
unsere Preisgrenze, sonst nichts (Autos). Laedt ein Auto nach der Sonne, bekommt es im gedachten Haus soviel, wie evcc ihm neben dem gedachten Hausakku gaebe (SONNE_TEILEN_V1). Alles laeuft in einer Rechnung, dieselbe Sonne zaehlt einmal. Haushaltsgeraete, Heizstab am Puffer und die Waermepumpe der Heizung bleiben, wie sie gelaufen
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
RECHNUNG = 5          # hochzaehlen, wenn anders gerechnet wird: dann rechnet der Lauf neu, wovon es noch Rohwerte und Mitschnitte gibt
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


LAEDT_KW = 0.3         # SONNE_TEILEN_V1: darunter laedt ein Auto nicht (Standby der Wallbox)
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
            Z[d['fuehler']].update(state=str(x['t']), attributes={'unit_of_measurement': '\u00b0C'}, last_reported=jetzt.isoformat(), last_updated=jetzt.isoformat())   # der gedachte Speicher hat seinen eigenen Wert, von jetzt (FUEHLER_RUHIG_V1)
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
            ist['sonne'], ist['sofort'], ist['aus'] = self._sonne(E, j, lp, v), str(lp.get('mode') or '').lower() == 'now', str(lp.get('mode') or '').lower() == 'off'
            ist['plan_eur'] = max([y for y in (NZ._z(y.get('value')) for y in lp.get('plan') or () if isinstance(y, dict)) if y is not None], default=None) if isinstance(lp.get('plan'), list) else None
            ist['kw'] = (NZ._z(lp.get('effectiveMaxCurrent')) or 0.0) * (NZ._z(lp.get('phasesActive')) or NZ._z(lp.get('phasesConfigured')) or 3.0) * g['AUTO_U_V'] / 1000.0
            L[nr] = ist
            if merk.get(nr) is not None:
                lp['smartCostLimit'] = max(merk[nr], -9.0 if mensch is None else mensch)
            if x.get('weg'):
                neu = max(1.0, min(100.0, soc + 100.0 * x['weg'] / kap))   # SONNE_TEILEN_V1: es kann auch weniger darin sein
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

    def _sonne(self, E, j, lp, v=None):
        """SONNE_TEILEN_V1: wie evcc an diesem Ladepunkt die Sonne zwischen Hausakku und Auto teilt -> {} , wenn es nicht nach der Sonne laedt oder das nicht zu lesen ist. v: das Auto in evcc"""
        A = self.g['auto_ladung_lesen'](j, None, lp)
        if str(A.get('modus')) not in self.g['AUTO_MODI_PV'] or not A.get('p_min_kw') or not A.get('p_max_kw'):
            return {}
        z = lambda k: NZ._z(j.get(k)) or 0.0
        eins, mehr = A['p_min_kw'], A['p_max_kw']
        if NZ._z(lp.get('phasesConfigured')) == 0.0:   # evcc schaltet die Phasen selbst um: nach der Sonne beginnt es mit einer und geht bis zu allen, die das Auto kann
            eins, ph = A.get('p_immer_kw') or eins, NZ._z(lp.get('phasesActive')) or 3.0
            mehr *= max(1.0, (NZ._z((v or {}).get('phases')) or 3.0) / ph)
        am = self.g['auto_am_akku'](E)   # sonst gibt der Hausakku dem Auto dort nichts, auch wenn evcc es erlaubt
        return {'prio': z('prioritySoc'), 'an_ab': z('bufferStartSoc') if am else 0.0, 'halt_ab': z('bufferSoc') if am else 0.0, 'res': max(0.0, z('residualPower')) / 1000.0, 'min': eins, 'immer': (A.get('p_immer_kw') or eins) if A.get('immer') else 0.0,
                'max': mehr, 'rang': NZ._z(lp.get('effectivePriority')) or NZ._z(lp.get('priority')) or 0.0}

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
    A = [z for Z in T.values() for z in Z]
    spr = lambda v, z: None not in (v['soc'], z['laden']) and NZ._sprung(z, z['soc'] - v['soc'] - z['laden'] / K['rein'] + z['entladen'] / K['raus'], K)
    L = sorted(z['soc'] for v, z in zip([{'soc': None}] + A, A) if z['soc'] is not None and (z['entladen'] or 0.0) > ZEILE_KWH and not spr(v, z))   # nicht, wo die Anzeige erst hinsprang (HUB_SPRUNG_V1)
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


def sonnenladen(x, u, s, lade, ab, lief):
    """SONNE_TEILEN_V1: was evcc einem Auto gibt, das nach der Sonne laedt (kW). x: Planer._sonne, u: Sonne minus Haus ohne dieses Auto (kW), s: Ladestand des Hausakkus in Prozent, lade, ab: soviel nimmt und
    gibt er (kW), lief: laedt es schon. Unter prioritySoc nimmt zuerst der Akku. Ab bufferStartSoc beginnt es und ueber bufferSoc bleibt es mit der Mindestleistung, solange der Akku sie traegt. Wie auto_profil im Verteiler."""
    if s < x['prio']:
        u -= min(max(0.0, u), lade)
    if u - x['res'] >= x['min']:
        return min(u - x['res'], x['max'])
    if s >= x['prio'] and x['min'] - max(0.0, u) <= ab and (0.0 < x['an_ab'] <= s or lief and 0.0 < x['halt_ab'] < s):
        return x['min']
    return x['immer']


class Autos:
    """Die Autos an evcc. evcc fuehrt Modus, Ladeziele und Ladelimit; die App setzt nur die Preisgrenze je Ladepunkt (treiber_evcc PREISGRENZE_V1): laedt evcc darauf hin vor, steckt im
    Auto mehr als wirklich ('weg', kWh). Danach braucht evcc fuer Mindeststand, Ladeplan und Ladelimit entsprechend weniger. Gefahren wird, was wirklich gefahren wurde.
    SONNE_TEILEN_V1: Laedt es nach der Sonne, entscheidet der Ladestand des Hausakkus, wer sie bekommt. Steht der gedachte anders als der echte, laedt das gedachte Auto anders, und es kann ihm auch etwas fehlen (weg
    negativ). Das holt evcc nach, sobald es ohnehin aus dem Netz laedt. Alles andere laedt genau wie wirklich."""

    def __init__(self, R, stand=None):
        """R: {Titel des Ladepunkts: [kWh je Viertelstunde]}, '' der eine, den der Standort nennt"""
        self.R, self.weg = R, dict(stand or {})
        self.lief = {}   # {Auto: (das echte, das gedachte lud zuletzt)}
        self.ist, self.kw, self.lage = {}, {}, None   # kWh im echten Auto . kW des gedachten . der Plan, aus dem ist stammt

    def _kwh(self, x, i):
        """ohne eigenen Zaehler unter diesem Titel ist es der eine des Standorts, wenn nur dieser Ladepunkt uebrig bleibt"""
        R = self.R.get(x['titel']) or ([y for y in x['alle'] if y not in self.R] == [x['titel']] and self.R.get(''))
        return R[i] if R else None

    def lauf(self, i, h, plan, L, Z, akku=None):
        """ein Stueck der Viertelstunde i, h lang; plan: welcher Plan gilt, L: seine Lage aus Planer.autos (leer: kein Auto steckt), Z: der Tag -> kWh mehr als wirklich an allen Ladepunkten
        akku: {'n': kWh am Netzzaehler ohne Akku mit den echten Autos (negativ: Ueberschuss), 'echt', 's': Ladestand des echten und des gedachten Hausakkus, 'lade', 'ab': (kW, die der echte, der gedachte nimmt, gibt)}"""
        self.kw = {}
        if not L:
            return 0.0
        mehr = 0.0
        if self.lage != plan:   # ein Auto, das evcc nicht mehr kennt, hat auch kein Guthaben mehr
            self.weg = {a: y for a, y in self.weg.items() if y < 0.0 or a in next(iter(L.values())).get('kennt', [a])}   # was ihm fehlte, ist aber nicht geschenkt
        V = {n: self._kwh(x, i) for n, x in L.items()}
        if akku:
            u = [(-akku['n'] + h * sum(v for v in V.values() if v)) / h * 4.0] * 2   # Sonne minus Haus ohne Autos (kW), beim echten und beim gedachten
        for n, x in sorted(L.items(), key=lambda y: -(y[1].get('sonne') or {}).get('rang', 0.0)):
            a, v = x['auto'], V[n]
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
            netz = x['mensch'] is not None and p <= x['mensch'] + 1e-9 or not x.get('sonne') or x['plan_an'] and x['plan'] and v > 0.0   # evcc laedt ohne Ruecksicht auf die Sonne
            if unser:
                e = min(max(voll, v), platz(x['limit']))
            elif D < -1e-6 and not x.get('aus') and (y := self._nachholen(i, x, v, voll, D, ist, p, h, Z)) > v:
                e = y
            elif akku and not netz and ist >= x['min'] / 100.0 * x['kap'] - 1e-6:
                e = min(self._teilen(a, x['sonne'], v, u, akku, h, ist >= x['limit'] / 100.0 * x['kap'] - 0.01 * x['kap'] and D < -1e-6), max(platz(x['limit']), v - max(0.0, D) / EFF_AUTO))
            elif D <= 1e-6:
                e = v
            else:
                if ist < x['min'] / 100.0 * x['kap'] - 1e-6:
                    e = min(v, platz(x['min']))
                elif x['plan_an'] and x['plan'] and v > 0.0:
                    e = min(v, self._plan(i, x, platz(x['plan']), Z) * h)
                else:
                    e = min(v, platz(x['limit']))
                e = max(e, v - D / EFF_AUTO)   # weniger laedt es nur um das, was schon darin ist
            self.weg[a] = D + EFF_AUTO * (e - v)
            self.ist[a] = ist + EFF_AUTO * v
            self.kw[a] = e / h * 4.0
            self.lief[a] = (v / h * 4.0 > LAEDT_KW, self.kw[a] > LAEDT_KW)
            if akku:
                u = [u[0] - v / h * 4.0, u[1] - self.kw[a]]
            mehr += e - v
        self.lage = plan
        return mehr

    def _teilen(self, a, x, v, u, akku, h, voll):
        """SONNE_TEILEN_V1 -> kWh, die das gedachte Auto in diesem Stueck bekommt. Gemessen gilt, wo evcc bei beiden Hausakkus dasselbe taete. Laedt das echte anders als die Regel sagt, weil sein Ladestand knapp neben
        einer Schwelle steht, gilt der Abstand auch fuer den gedachten; ist es auch dann nicht zu erklaeren, laedt es wie wirklich. voll: das echte nimmt nichts mehr, dem gedachten fehlt noch etwas"""
        kw, lief = v / h * 4.0, self.lief.get(a, (False, False))
        ja = kw > LAEDT_KW
        for d in (0.0, 2.0, 4.0):
            t = d if ja else -d
            r = sonnenladen(x, u[0], akku['echt'] + t, akku['lade'][0], akku['ab'][0], lief[0])
            if (r > 0.0) == ja:
                break
        else:
            if not voll:
                return v
            t = 0.0
        g = sonnenladen(x, u[1], akku['s'] + t, akku['lade'][1], akku['ab'][1], lief[1])
        if g <= 0.0 or not ja:
            return g * 0.25 * h
        return max(0.0, min(max(x['max'], kw), kw + (g - r if abs(g - r) > 0.1 else 0.0))) * 0.25 * h

    def _nachholen(self, i, x, v, voll, D, ist, p, h, Z):
        """SONNE_TEILEN_V1: dem gedachten Auto fehlt etwas (D < 0). Laedt evcc ohnehin aus dem Netz, laeuft es dort laenger -> kWh in diesem Stueck"""
        viel, darin = min(max(v, voll), v - D / EFF_AUTO), ist + D
        if x['mensch'] is not None and p <= x['mensch'] + 1e-9 or x.get('sofort'):
            return min(viel, max(0.0, x['limit'] / 100.0 * x['kap'] - darin) / EFF_AUTO)
        if darin < x['min'] / 100.0 * x['kap'] - 1e-6:
            return max(v, min(viel, (x['min'] / 100.0 * x['kap'] - darin) / EFF_AUTO))
        t = dt.datetime.fromisoformat(Z[i]['viertel']).timestamp()
        if not x['plan'] or x['plan_bis'] is None or t >= x['plan_bis']:
            return v
        if x['plan_bis'] > dt.datetime.fromisoformat(Z[-1]['viertel']).timestamp() + VIERTEL_S and (x.get('plan_eur') is None or p > x['plan_eur'] + 1e-9):
            return v   # die Nacht steht noch aus: jetzt nur, wenn es so billig ist wie evccs teuerstes Stueck
        L = []
        for k in range(i, len(Z)):
            if k > i and dt.datetime.fromisoformat(Z[k]['viertel']).timestamp() >= x['plan_bis']:
                break
            frei = x['kw'] * 0.25 - (self._kwh(x, k) or 0.0)
            if frei > 0.01 and Z[k]['preis_ct'] is not None:
                L.append((Z[k]['preis_ct'], k, frei))
        fehlt = min(-D, x['plan'] / 100.0 * x['kap'] - darin) / EFF_AUTO
        for _p, k, frei in sorted(L):
            if k == i:
                return v + max(0.0, min(fehlt, frei * h, max(0.0, voll - v)))
            fehlt -= frei
            if fehlt <= 0.0:
                break
        return v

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
        return {a: {'weg': round(x, 3), 'kw': round(self.kw.get(a, 0.0), 3)} for a, x in self.weg.items() if abs(x) > 0.01}

    def kwh(self):
        return sum(self.weg.values()) / EFF_AUTO

    def ende(self):
        return {a: round(x, 4) for a, x in self.weg.items() if abs(x) > 0.01}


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
                    z, w_, q = self.Z[i], (t - self.t[i]) / float(VIERTEL_S), self.K
                    kann = lambda k, w: 4.0 * (q[k] if a.get(w) is None else min(q[k], max(0.0, a[w]) / 4000.0))   # was unser Auftrag dem gedachten erlaubt
                    anders = self.A.lauf(i, h, self.gilt[0], self.gilt[1][0][1].get('a'), self.Z, {'n': n * h, 's': x1, 'echt': self.v[i] + ((self.v[i] if z['soc'] is None else z['soc']) - self.v[i]) * w_,
                                                                                                 'lade': (4.0 * max(q['lade'], z['laden']), kann('lade', 'lade')), 'ab': (4.0 * max(q['entlade'], z['entladen']), kann('entlade', 'halt'))})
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
    """wasser: die Geraete aus warmwasser.lesen, die mitzaehlen (was_zaehlt), autos: die Ladepunkte an evcc, die mitzaehlen (ladepunkte), stellbar: kann die App den Hausakku hier stellen? Rechnet jeden fehlenden Tag der letzten TAGE_ZURUECK, der aelteste zuerst, danach die, die es nur noch nach einer aelteren RECHNUNG gibt. planer() -> Planer (erst, wenn einer gebraucht wird), akku: nutzen.angaben, frist: gegen uhr().
    -> (Zeilen je Tag, Zahl neuer Tage, noch offene Tage). Der gedachte Akku laeuft nur von einem gerechneten Tag in den naechsten durch. Stellt die App inzwischen selbst, rechnet er
    nichts mehr nach."""
    pf, ps, ordner = os.path.join(heim, TAG_REL), os.path.join(heim, STAND_REL), os.path.join(heim, EINGANG_REL)
    T = NZ.ordnen(NZ.roh_lesen(os.path.join(heim, NZ.ROH_REL)))
    ab = (heute - dt.timedelta(days=TAGE_ZURUECK)).isoformat()
    D, S, neu, P = tage_lesen(pf), stand_lesen(ps), 0, None
    da = [d for d in sorted(T) if ab <= d < heute.isoformat()]
    offen = lambda d: d not in D or D[d].get('rechnung') != RECHNUNG or D[d].get('grund') in NOCHMAL or D[d].get('grund') == 'fehler' and D[d].get('versuche', 0) < VERSUCHE and D[d].get('am') != heute.isoformat()

    veraltet = lambda d: D.get(d, {}).get('rechnung', RECHNUNG) != RECHNUNG   # es gibt ihn nur nach einer aelteren RECHNUNG
    danach = lambda d, n: (dt.date.fromisoformat(d) + dt.timedelta(days=n)).isoformat()

    def fertig():   # was angefangen war, wird nicht mehr gebraucht, und die App muss nicht noch einmal laufen
        if S.pop('halb', None) or S.pop('warte', None):
            S.pop('warte', None)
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
        S.pop('abend', None), S.pop('davor', None)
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
        S.pop('abend', None), S.pop('davor', None)
        _schreiben(ps, json.dumps(S))
        tage_schreiben(pf, D, 0, heute)
    faellig = [(d, 'gestellt' if any(z['stellt'] for z in T[d]) else 'null' if null else tag_grund(T[d], K0)) for d in da if offen(d)]
    faellig = [(d, g) for d, g in faellig if not (g and D.get(d, {}).get('grund') == g and D[d].get('rechnung') == RECHNUNG) and not (stellt and g is None)]
    faellig.sort(key=lambda x: veraltet(x[0]))   # NEUES_ZUERST_V1: wird nach einer neuen RECHNUNG alles noch einmal gerechnet, dauert das auf einem Raspberry Pi Tage. Der Tag von gestern wartet nicht darauf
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
        W, passt = S.get('halb'), lambda x: isinstance(x, dict) and x.get('schluessel') == schluessel
        if isinstance(W, dict) and not passt(W):   # NEUES_ZUERST_V1: ein neuer Tag kam dazwischen. Der angefangene alte wartet und geht danach weiter
            W, S['warte'] = S.get('warte'), W
        elif W is None:
            W = S.get('warte')
        if passt(W) and S.get('warte') is W:
            S.pop('warte')
        if not (passt(W) and isinstance(W.get('plaene'), dict) and isinstance(W.get('K'), dict)):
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
        Q = sorted((y for y in ({'d': d, 'ohne': ohne, 'weiter': R['weiter'], 'merk': merk['m']}, S.get('abend'), S.get('davor')) if isinstance(y, dict) and y.get('d')), key=lambda y: y['d'], reverse=True)
        S['abend'], S['davor'] = Q[0], next((y for y in Q[1:] if veraltet(danach(y['d'], 1))), None)   # der neueste gerechnete Tag . der letzte der alten, an den der naechste alte anschliesst
        return x

    for j, (d, grund) in enumerate(faellig):
        x = {'d': d, 'grund': grund, 'rechnung': RECHNUNG}
        if grund is None:
            V = next((V for V in (S.get('abend'), S.get('davor')) if isinstance(V, dict) and V.get('ohne') == ohne and V.get('d') == danach(d, -1) and isinstance(V.get('weiter'), dict) and all(k in V['weiter'] for k in WEITER)), None)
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/mitapp_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'mitapp', name)


def main(a):
    if '--selbsttest' in a:
        return __getattr__('selbsttest')()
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


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
