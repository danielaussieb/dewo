#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""basis.lernkarte -- LERNKARTE_V1 (22.12.2026, Nutzer 22.12. 11:18: sehen, was die App gelernt hat, woraus und was es bewirkt; 11:29: einen Tag oder ein
Geraet vom Lernen ausnehmen und das zuruecknehmen).

karten(heim, jetzt) -> [{id, ...}] fuer die Karte "Was die App gelernt hat". Nur Zahlen und Namen, die Saetze baut die Seite (frontend/lernen.js).
Liest nur, wirft nie; was es an einem Standort nicht gibt oder nicht gelernt ist, fehlt in der Liste.
  verbrauch  zeitreihe/lastprofil.json      werktag, wochenende (kWh je Tag), je 24 W-Werte, tage [{d, kwh, wochenende, aus, hoch, w}], plan_24h; w: 24 Wh je Ortsstunde (TAG_STUNDEN_V1),
                                            fehlt bei einer Datei von vorher
  geraete    modell/parameter.json haushalt [{name, alle_tage, kwh, letztes, n, zustand laeuft|pause|aus|lernt, plan_kwh}]
  sonne      der juengste Plan, zeitreihe/log.csv   anteil, faelle (7 Tage)
  akku, wp, puffer, haus                    wert und faelle aus modell/parameter.json; akku dazu angabe zu_gross|zu_klein und gemessen (kWh), wenn die angegebene Groesse
                                            nicht zur Messung passt (AKKU_GEGENPROBE_V1); wp ebenso (WP_GEGENPROBE_V1): dann sind wert, gemessen, von (so rechnet der Plan) und
                                            faelle kW Strom im Betrieb, angenommen: es fehlt die Angabe
  zeugnis    modell/zeugnis.csv             wie gut der Plan die Zaehler traf (basis/zeugnis.py): werte [{id, fehler, schief, ist, n, ohne, schlechter, ohne_auto}]
aus: der Mensch hat das Lernen dieses Werts angehalten (werte.<id>.aus oder werte.alles.aus): wert ist dann, was gelernt waere, im_plan, womit der Plan rechnet (wo er es sagt).
folgt: wieder erlaubt, aber der Plan rechnet bis zum naechsten Lauf noch ohne den Wert.
fehlt() (WAS_FEHLT_V1) sammelt daneben, was dem Plan fehlt oder nicht zur Messung passt.
faelle = [{d, w}] in der Einheit des Werts, aelteste zuerst.

Ausnahmen: <heim>/verteiler/lern_ausnahmen.json {fassung, tage: {JJJJ-MM-TT: {um, von}}, geraete: {Name: {um, von}}, werte: {<id> oder alles: {ja, aus, ausgesetzt}}}. Der Motor schreibt sie
(POST /api/v1/lernen), zeitreihe.py und modell.py lesen sie selbst (ihre Stuetze kennt dieses Modul nicht). Der Ordner verteiler/ ist der eine, den
Planer und Kern beide sehen. Eine Ausnahme loescht nie eine Messung: beim Zuruecknehmen zaehlt der Tag wieder."""
import csv
import datetime as dt
import glob
import json
import math
import os
import re
import statistics
import sys

try:
    from basis import heizlerner, lernregel, stromheizung, warmwasser, zeugnis   # HEIZ_LERNER_V1, ZEUGNIS_V1, TAG_STUNDEN_V1
    from basis.geraet_satz import name_klar
except ImportError:
    import heizlerner
    import lernregel
    import stromheizung
    import warmwasser
    import zeugnis
    from geraet_satz import name_klar

FASSUNG = 'LERNKARTE_V7'   # V7: was dem Plan fehlt (WAS_FEHLT_V1). V6: Stunden je Tag und Geraete dazu (TAG_STUNDEN_V1). V5: WP_GEGENPROBE_V1. V4: AKKU_GEGENPROBE_V1. V3: Zeugnis, jedes Lernen laesst sich anhalten (LERN_AUS_V1). V2: Karte Heizbedarf mit Vorschlag, Ja und Aus (HEIZ_LERNER_V1)
AUSNAHME_FASSUNG = 'LERN_AUSNAHME_V1'
AUSNAHME_REL = os.path.join('verteiler', 'lern_ausnahmen.json')
WERTE_JA = ('heizbedarf',)   # HEIZ_LERNER_V1: Lernwerte, zu denen der Mensch Ja oder Nein sagt; anhalten kann er alle aus lernregel.ANHALTEN
AUSNAHME_TAGE = 60        # so lange zurueck kann ein Tag ausgenommen werden; aeltere Eintraege bleiben gueltig, bis sie jemand zuruecknimmt
AUSNAHME_MAX = 200
GROSS = 5 * 1024 * 1024
RAHMEN_ALT_S = 86400       # aelter: der Waermeplan laeuft nicht, keine Karte Heizbedarf
PLAN_ALT_S = 7200         # aelter: keine Aussage, womit der Plan rechnet
HOCH_FAKTOR, HOCH_KWH = 1.5, 3.0   # ein Tag faellt auf, wenn er beides ueber dem Mittel seiner Art (Werktag, Wochenende) liegt
STUNDEN_VOLL = 20
FLAECHE_MIN_KWP = 0.2      # WAS_FEHLT_V1: weniger als ein einziges Modul
GESAMT_AB_KWH = 1000.0     # wie config_flow.GESAMT_AB_KWH
SONNE_TAGE = 3            # weniger volle Tage: basis/pv_faktor.py lernt noch (MIN_TAGE)
# Vorlauf und Quelle fuer "1 kWh Strom macht x kWh Waerme" bei 35 C im Puffer: dieselben Zahlen wie P[...] im Verteiler (Pruefung: selbsttest)
WP_BEI_C, WP_VORLAUF_K, WP_QUELLE_C, WP_MIN, WP_MAX = 35.0, 6.0, 7.5, 2.0, 5.5


def _json(pfad):
    try:
        if os.path.getsize(pfad) > GROSS:
            return None
        with open(pfad, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _zahl(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def _zeit(v):
    try:
        t = dt.datetime.fromisoformat(v)
        return t if t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def tag_gut(v):
    """'JJJJ-MM-TT' -> date oder None (genau diese Form)."""
    try:
        d = dt.date.fromisoformat(v) if isinstance(v, str) and len(v) == 10 else None
        return d if d is not None and d.isoformat() == v else None
    except ValueError:
        return None


def ausnahmen_lesen(heim):
    """-> {'tage': {...}, 'geraete': {...}}; fehlt oder kaputt: leer. Wirft nie."""
    d = _json(os.path.join(heim, AUSNAHME_REL))
    leer = {'tage': {}, 'geraete': {}, 'werte': {}}
    if not isinstance(d, dict) or d.get('fassung') != AUSNAHME_FASSUNG:
        return leer
    t, g, w = d.get('tage'), d.get('geraete'), d.get('werte')
    return {'tage': {k: v for k, v in t.items() if tag_gut(k) and isinstance(v, dict)} if isinstance(t, dict) else {},
            'geraete': {k: v for k, v in g.items() if isinstance(v, dict)} if isinstance(g, dict) else {},
            'werte': {k: v for k, v in w.items() if k in lernregel.ANHALTEN and isinstance(v, dict) and v} if isinstance(w, dict) else {}}


def _wert_setzen(alt, art, name, an, um, von, vorschlag, gesehen=None):
    """HEIZ_LERNER_V1: art wert = den Vorschlag annehmen (an) oder zur Angabe zurueck; art lernen = diesen Wert nicht mehr lernen (an) oder wieder."""
    if name not in (WERTE_JA if art == 'wert' else lernregel.ANHALTEN):
        return None, 'Diesen Wert kennt das Lernen nicht'
    w = dict(alt.get('werte', {}).get(name) or {})
    if art == 'wert' and an:
        v = (vorschlag or {}).get(name)
        if not v:
            return None, 'Es gibt gerade keinen Vorschlag'
        v = dict(v)
        kwh = v.pop('kwh_jahr', None)
        if gesehen is not None and kwh is not None and abs(gesehen - kwh) > 0.02 * kwh:   # die Seite stand lange offen: angenommen wird nur, was auf dem Knopf stand
            return None, 'Der Vorschlag hat sich inzwischen ge\u00e4ndert, bitte sieh ihn Dir noch einmal an'
        w['ja'] = dict(v, um=um, von=von)
    elif art == 'wert':
        w.pop('ja', None)
    elif an:
        w.setdefault('aus', {'um': um, 'von': von})
    else:
        w.pop('aus', None); w.pop('ausgesetzt', None)
    W = dict(alt.get('werte', {}), **{name: w})
    return {'tage': dict(alt['tage']), 'geraete': dict(alt['geraete']), 'werte': {k: x for k, x in W.items() if x}, 'fassung': AUSNAHME_FASSUNG}, None


def ausnahme_setzen(alt, art, name, an, um, von, bekannt, heute, vorschlag=None, gesehen=None):
    """-> (neu, None) oder (None, Grund). alt aus ausnahmen_lesen; bekannt = Namen der gelernten Geraete. Rein."""
    if art in ('wert', 'lernen'):
        return _wert_setzen(alt, art, name, an, um, von, vorschlag, gesehen)
    neu = {'tage': dict(alt['tage']), 'geraete': dict(alt['geraete']), 'werte': dict(alt.get('werte', {}))}
    if art == 'tag':
        d = tag_gut(name)
        if d is None:
            return None, 'Tag fehlt (JJJJ-MM-TT)'
        if an and not dt.timedelta(0) < heute - d <= dt.timedelta(days=AUSNAHME_TAGE):
            return None, 'Nur vergangene Tage bis %d Tage zur\u00fcck' % AUSNAHME_TAGE
        ziel = neu['tage']
    elif art == 'geraet':
        if not isinstance(name, str) or not name or (an and name not in bekannt):
            return None, 'Dieses Ger\u00e4t kennt das Lernen nicht'
        ziel = neu['geraete']
    else:
        return None, 'art ist tag, geraet, wert oder lernen'
    if an:
        if len(ziel) >= AUSNAHME_MAX and name not in ziel:
            return None, 'Zu viele Ausnahmen'
        ziel.setdefault(name, {'um': um, 'von': von})
    else:
        ziel.pop(name, None)
    return dict(neu, fassung=AUSNAHME_FASSUNG), None


def _faelle(p, feld, mal=1.0):
    out = []
    for z in p.get('faelle') or []:
        w = _zahl(z.get(feld)) if isinstance(z, dict) else None
        if w is not None:
            out.append({'d': str(z.get('datum'))[:10], 'w': round(w * mal, 4)})
    return sorted(out, key=lambda x: x['d'])


def _gut(p):
    return isinstance(p, dict) and str(p.get('status') or '').startswith('OK') and _zahl(p.get('wert')) is not None


def _lernwert(p):
    """Parameter aus modell.py -> sein Wert, auch wenn der Mensch das Lernen angehalten hat (dann, was gelernt waere); sonst None."""
    if isinstance(p, dict) and p.get('status') == lernregel.AUS_STATUS:
        return _zahl(p.get('gelernt'))
    return p['wert'] if _gut(p) else None


def cop(guete):
    v = WP_BEI_C + WP_VORLAUF_K
    return max(WP_MIN, min(WP_MAX, guete * (v + 273.15) / (v - WP_QUELLE_C)))


def plan_juengster(heim, jetzt):
    """-> attr des juengsten Plans, hoechstens PLAN_ALT_S alt, sonst {}."""
    for pf in sorted(glob.glob(os.path.join(heim, 'verteiler', 'plan_2*.json')), reverse=True)[:3]:
        d = _json(pf)
        t = _zeit(d.get('stand')) if isinstance(d, dict) else None
        if t is not None and isinstance(d.get('attr'), dict):
            return dict(d['attr'], _stand=d['stand']) if -300 <= (jetzt - t).total_seconds() <= PLAN_ALT_S else {}
    return {}


def _stunden(w):
    return isinstance(w, list) and len(w) == 24 and all(v is None or _zahl(v) is not None for v in w)


def tag_quellen(anlage, heim):
    """TAG_STUNDEN_V1 (27.12.2026, Wunsch aus dem zweiten Haus: sehen, warum ein Tag so war): womit die Seite einen Tag auf die Geraete aufteilt. Den Verlauf holt sie selbst aus HA.
    -> {'geraete': [{name, e}], 'dazu': [{name, e}]}: geraete stecken im Hausverbrauch, dazu zieht grundlast.py vorher ab (dieselbe Regel wie dort standort_lesen und
    geraete_abgezogen). e = Leistungssensoren, ihre Betraege zaehlen zusammen. Ein Sensor steht nur einmal, abgezogen geht vor. Wirft nie."""
    aus, da = {'geraete': [], 'dazu': []}, set()

    def dazu(wo, name, E):
        E = [e for e in E if isinstance(e, str) and e not in da]
        if E:
            da.update(E)
            aus[wo].append({'name': name_klar(name), 'e': E})

    def rolle(k, viele=False):
        try:
            return (anlage.liste(k) or []) if viele else [anlage.ent(k)]
        except Exception:   # noqa: BLE001 -- die Rolle gibt es hier nicht
            return []
    try:
        dazu('dazu', 'W\u00e4rmepumpe', rolle('wp.el_w', True))
        dazu('dazu', 'Heizstab', rolle('heizstab.w'))
        L = [d for d in (_json(os.path.join(heim, *o, 'grundlast', 'ladepunkte.json')) for o in (('kern',), ())) if isinstance(d, dict)] if rolle('auto.w') else []
        d = L[0] if L else None   # WEITERE_LADEPUNKTE_V1: jeder weitere Ladepunkt an evcc; in der App rechnet die Grundlast im Ordner kern, am Rechner direkt im Heim
        w = d.get('weitere') if isinstance(d, dict) else None
        dazu('dazu', 'Auto', rolle('auto.w') + [x.get('entity') for x in w if isinstance(x, dict)] if isinstance(w, list) else rolle('auto.w'))
        for g in stromheizung.geraete(anlage) + warmwasser.geraete(anlage):
            dazu('dazu', g['name'], g['messung'])
        V = [(d['kennwerte'].get('name') or d.get('text') or d['id'], d['rollen'].get('w'), d['kennwerte']) for d in anlage.dinge('verbraucher')]
        for n, e, k in V:
            if k.get('ausser_grundlast') is True or k.get('steuerbar') is True:
                dazu('dazu', n, [e])
        for n, e, _k in V:
            dazu('geraete', n, [e])
    except Exception:   # noqa: BLE001 -- ohne die Liste zeigt die Seite den Tag ohne Geraete
        return {'geraete': [], 'dazu': []}
    return aus


def fehlt(anlage, heim, karten_, jetzt):
    """WAS_FEHLT_V1 (29.12.2026, Nutzer: die App soll benennen, was ihr noch fehlt, um besser zu werden): sammelt, was andere Pruefungen schon gefunden haben, und prueft selbst nur, ob
    eine Angabe da ist. -> {'offen': [{id, ..}] passt nicht zur Messung, 'hilft': [..] fehlt und wuerde den Plan pruefbar machen, 'klein': [..] bringt nur Cent, 'lernt': [{id, n, von}],
    'daneben': {id, fehler, ist, n} | None}. Nur Kennungen, Zahlen und Namen, die Saetze baut die Seite. Pflichtangaben und Schalt-Tests stehen in der Einrichtung, nicht hier.
    None, wenn der Standort nicht zu lesen ist: dann sagt die Seite nichts, auch nicht "es fehlt nichts". Wirft nie."""
    try:
        D = anlage.dinge()
        P = {d.get('platz'): d for d in D if d.get('platz')}

        def hat(k):   # Rolle zugeordnet? Der Katalog kennt ihr Feld (wp.el_w liegt in el_phasen_w)
            for f in (anlage.ent, anlage.liste):
                try:
                    if f(k):
                        return True
                except (KeyError, LookupError):
                    continue
            return False
        offen, hilft, klein, lernt = [], [], [], []
        pv = (P.get('pv') or {}).get('kennwerte') or {}
        akku_ohne = 'hausakku' in P and not (hat('pv.ac_w') or hat('akku.w_evcc') or hat('akku.lade_w') and hat('akku.entlade_w'))   # dieselbe Regel wie grundlast.py akku_fehlt
        pv_ohne = 'pv' in P and not hat('pv.w') and not hat('pv.ac_w')
        if akku_ohne or pv_ohne:   # dann kann die Bilanz nicht aufgehen: genannt wird die Ursache, kein falscher Sensor
            pass
        elif not ('zusatzakku' in P or 'pv_zusatzakku' in P):   # dort prueft grundlast.py die Bilanz nicht (BILANZ_V1), eine alte Datei sagt nichts
            b = next((x for x in (_json(os.path.join(heim, *o, 'grundlast', 'schatten.json')) for o in (('kern',), ())) if isinstance(x, dict)), {})   # der letzte Lauf, nicht das Gedaechtnis bilanz.json: das bleibt stehen, wenn ein Sensor wegfaellt
            t, um = str(b.get('status') or ''), _zeit(b.get('stand'))
            if t.startswith('PASST NICHT') and 'eben noch nicht' not in t and um is not None and abs((jetzt - um).total_seconds()) <= PLAN_ALT_S:
                art = 'minus' if 'zusammen -' in t else 'abzug' if 'abgezogen werden' in t else 'leer'
                offen.append({'id': 'bilanz', 'art': art, 'teile': [x for x in ('netz', 'pv', 'hausakku') if x in P], 'platz': 'pv' if 'pv' in P else 'netz'})
        for n in (range(1, 13) if _eigene_prognose(heim, jetzt) else ()):   # nur sie rechnet mit den kWp
            k = _zahl(pv.get('dach%d_kwp' % n))
            if k is not None and 0 < k < FLAECHE_MIN_KWP and str(pv.get('dach%d_mess' % n) or '').strip():   # ohne Messwert hat sie jemand so stillgelegt
                offen.append({'id': 'flaeche', 'nr': n, 'name': name_klar(str(pv.get('dach%d_name' % n) or '')), 'kwp': k})
        w = P.get('waermepumpe')
        if w and not hat('wp.el_w') and not hat('wp.strom_heizen_kwh') and not anlage_messung(w):
            hilft.append({'id': 'wp_messung'})
        if pv_ohne:
            hilft.append({'id': 'pv_messung'})
        if akku_ohne:
            hilft.append({'id': 'akku_messung', 'art': 'entladen' if hat('akku.lade_w') else 'laden' if hat('akku.entlade_w') else 'beides'})
        if 'pv' in P and hat('pv.w'):
            if not hat('pv.heute_kwh') and not hat('pv.zaehler_tag'):
                if not anlage.fehlt_hier('pv.heute_kwh'):   # sonst: "Gibt es bei mir nicht"
                    klein.append({'id': 'pv_heute'})
            else:
                h = _pv_heute(heim, jetzt)
                if h is not None and h > GESAMT_AB_KWH:   # GESAMT_TAG_V1
                    klein.append({'id': 'pv_gesamt', 'kwh': round(h)})
        for d in D:
            if d.get('art') == 'verbraucher' and not (d.get('rollen') or {}).get('w') and not anlage_messung(d) and not d.get('geraet'):
                klein.append({'id': 'geraet', 'name': name_klar(str((d.get('kennwerte') or {}).get('name') or d.get('text') or d.get('id')))})
        par = (_json(os.path.join(heim, 'modell', 'parameter.json')) or {}).get('parameter') or {}
        aus = ausnahmen_lesen(heim).get('werte')
        for i, k in (('akku', 'entlade_faktor'), ('wp', 'guetegrad'), ('haus', 'raum_tau_h')):
            m = re.match(r'ZU WENIG: (\d+) \D*\(mind\. (\d+)\)', str((par.get(k) or {}).get('status') or ''))
            if m and int(m.group(1)) > 0 and not lernregel.lern_aus(aus, i):   # 0 Messungen: vielleicht kann es hier nie eine geben
                lernt.append({'id': i, 'n': int(m.group(1)), 'von': int(m.group(2))})
        z = next((x for x in karten_ or [] if x.get('id') == 'zeugnis'), None)
        W = [x for x in (z or {}).get('werte') or [] if x.get('id') in ('sonne', 'verbrauch', 'wp') and (_zahl(x.get('ist')) or 0) >= 1.0 and _zahl(x.get('fehler')) is not None]
        x = max(W, key=lambda x: x['fehler'] / x['ist']) if W else None
        return {'offen': offen, 'hilft': hilft, 'klein': klein, 'lernt': lernt, 'daneben': dict({k: x.get(k) for k in ('id', 'fehler', 'ist', 'n')}, lernt=x['id'] == 'verbrauch' or not lernregel.lern_aus(aus, x['id']) and (x['id'] != 'wp' or _lernwert(par.get('guetegrad')) is not None)) if x else None}
    except Exception:   # noqa: BLE001 -- ohne die Liste zeigt die Seite die Zeile nicht
        return None


def anlage_messung(d):
    """misst das Geraet selbst (geraet.leistung.messung)?"""
    g = d.get('geraet') if isinstance(d.get('geraet'), dict) else {}
    return bool((g.get('leistung') or {}).get('messung')) if isinstance(g.get('leistung'), dict) else False


def _eigene_prognose(heim, jetzt):
    return str(_log_heute(heim, jetzt, 'pv_quelle') or '').startswith('eigene Prognose')


def _pv_heute(heim, jetzt):
    """was der Zaehler "Erzeugung heute" zuletzt zeigte, None ohne Zeile von heute"""
    try:
        v = float(_log_heute(heim, jetzt, 'pv_ist_tag_kwh'))
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _log_heute(heim, jetzt, spalte):
    """der letzte Eintrag von heute in zeitreihe/log.csv, None ohne"""
    try:
        with open(os.path.join(heim, 'zeitreihe', 'log.csv'), encoding='utf-8', errors='replace', newline='') as f:
            v = None
            for z in csv.DictReader(f):
                if str(z.get('ts') or '')[:10] == jetzt.date().isoformat() and z.get(spalte):
                    v = z[spalte]
            return v
    except (OSError, csv.Error):
        return None


def _verbrauch(heim, attr, aus):
    d = _json(os.path.join(heim, 'zeitreihe', 'lastprofil.json'))
    if not isinstance(d, dict) or not isinstance(d.get('profil'), dict):
        return None
    reihe = {False: [None] * 24, True: [None] * 24}
    for k, v in d['profil'].items():
        try:
            we, h = json.loads(k)
            reihe[bool(we)][int(h)] = _zahl(v)
        except (ValueError, TypeError, IndexError):
            continue
    if None in reihe[False] and None in reihe[True]:
        return None
    tage = []
    for x in d.get('tage') or []:
        if isinstance(x, dict) and tag_gut(x.get('d')) and _zahl(x.get('kwh')) is not None and (_zahl(x.get('h')) or 0) >= STUNDEN_VOLL:
            tage.append({'d': x['d'], 'kwh': round(float(x['kwh']), 1), 'wochenende': tag_gut(x['d']).weekday() >= 5,
                         'aus': 'hand' if x['d'] in aus['tage'] else ('bekannt' if (_zahl(x.get('ohne_h')) or 0) > 0 else None), 'hoch': False,
                         **({'w': x['w']} if _stunden(x.get('w')) else {})})
    for we in (False, True):
        w = [x['kwh'] for x in tage if x['wochenende'] is we and not x['aus']]
        m = statistics.median(w) if len(w) >= 4 else None
        for x in tage:
            if m is not None and x['wochenende'] is we and not x['aus']:
                x['hoch'] = x['kwh'] >= m * HOCH_FAKTOR and x['kwh'] - m >= HOCH_KWH
    s = lambda r: round(sum(r) / 1000.0, 1) if None not in r else None
    g = attr.get('grundlast_plan')
    return {'id': 'verbrauch', 'werktag': s(reihe[False]), 'wochenende': s(reihe[True]), 'w_werktag': reihe[False], 'w_wochenende': reihe[True],
            'tage': sorted(tage, key=lambda x: x['d']), 'plan_24h': _zahl(g.get('h24_kwh')) if isinstance(g, dict) else None}


def _geraete(par, attr, aus):
    h = par.get('haushalt')
    if not isinstance(h, dict) or not isinstance(h.get('geraete'), dict):
        return None
    res, hp = {}, attr.get('haushalt')
    for x in (hp.get('reserve') if isinstance(hp, dict) else None) or []:
        if isinstance(x, (list, tuple)) and len(x) >= 3 and _zahl(x[2]) is not None:
            res[str(x[0])] = res.get(str(x[0]), 0.0) + float(x[2])
    liste = []
    for name, g in sorted(h['geraete'].items()):
        if not isinstance(g, dict) or not (g.get('letztes') or name in aus['geraete']):   # nie ein Lauf erkannt: kein Geraet dieses Hauses
            continue
        st = str(g.get('status') or '')
        z = 'aus' if name in aus['geraete'] else 'pause' if st.startswith('PAUSE') else 'laeuft' if st.startswith('OK') else 'lernt'
        liste.append({'name': str(name), 'alle_tage': _zahl(g.get('alle_tage')), 'kwh': _zahl(g.get('kwh')), 'letztes': g.get('letztes'),
                      'n': g.get('ereignisse') if isinstance(g.get('ereignisse'), int) else None, 'zustand': z,
                      'plan_kwh': round(res.get(name, 0.0), 1) if hp is not None else None})
    return {'id': 'geraete', 'geraete': liste} if liste else None


def _sonne(heim, attr, jetzt):
    pf = attr.get('pv_faktor')
    if not isinstance(pf, dict):
        return None
    w = _zahl(pf.get('gelernt') if str(pf.get('quelle')) == lernregel.AUS_STATUS else pf.get('wert') if str(pf.get('quelle') or '').startswith('OK: 7-Tage') else None)
    if w is None:
        return None
    tage = {}
    try:
        with open(os.path.join(heim, 'zeitreihe', 'log.csv'), encoding='utf-8', errors='replace', newline='') as f:
            for z in csv.DictReader(f):
                t = str(z.get('ts') or '')
                if t[11:13] >= '20':
                    try:
                        tage[t[:10]] = (float(z['pv_ist_tag_kwh']), float(z['pv_prog_heute_kwh']))
                    except (KeyError, TypeError, ValueError):
                        continue
    except (OSError, csv.Error):
        pass
    ab = (jetzt.date() - dt.timedelta(days=7)).isoformat()
    f = [{'d': k, 'w': round(i / p, 3), 'ist': round(i, 1), 'soll': round(p, 1)} for k, (i, p) in sorted(tage.items()) if ab <= k < jetzt.date().isoformat() and p >= 0.5
         and math.isfinite(i) and math.isfinite(p) and i <= 1000.0]   # GESAMT_TAG_V1: mehr ist ein Gesamtzaehler, kein Tag
    if len(f) < SONNE_TAGE and w >= 0.995:   # der Faktor der App steht in den ersten Tagen auf 1: gelernt ist da noch nichts
        return None
    k = {'id': 'sonne', 'anteil': round(w, 3), 'faelle': f}
    s = [[int(x[0]), _zahl(x[1])] for x in pf.get('schatten') or [] if isinstance(x, list) and len(x) == 2 and _zahl(x[1]) is not None and _zahl(x[0]) is not None and 0 <= x[0] < 24]
    if s:   # PV_SCHATTEN_V1: Ortsstunden, in denen der Plan deutlich weniger einplant, als die Vorhersage sagt; nur, solange er damit rechnet
        k['schatten'] = s
    return k


def _heizbedarf(heim, jetzt):
    """HEIZ_LERNER_V1: dasselbe Ergebnis wie im Waermeplan (heizlerner.auswerten). Ohne frischen Rahmen (kein Waermeplan aus Angaben) oder ohne Messung keine Karte."""
    R = heizlerner.rahmen_lesen(heim)
    t = _zeit(R.get('stand')) if R else None
    if t is None or not -300 <= (jetzt - t).total_seconds() <= RAHMEN_ALT_S:
        return None
    e = heizlerner.auswerten(heim, jetzt.date(), R)
    if e['quelle'] is None:
        return None
    G = heizlerner.GRADSTUNDEN
    return {'id': 'heizbedarf', 'wert': e['kwh_jahr'], 'angabe': int(round(e['angabe'] * G, -2)), 'geschaetzt': e['geschaetzt'], 'angenommen': e['angenommen'], 'zustand': e['zustand'],
            'messwert': e['messwert_kwh_jahr'], 'vorschlag': e['vorschlag_kwh_jahr'], 'fehlen': max(0, lernregel.REGEL['vorschlag_n'] - e['n']), 'sperre_bis': e['sperre_bis'], 'letzter_grund': e['letzter_grund'],
            'tag_0c': round(e['wert'] * 480.0, 0), 'faelle': [{'d': f['d'], 'w': int(round(f['w'] * G, -2))} for f in e['faelle'][-lernregel.REGEL['fenster']:]]}


def vorschlaege(heim, heute):
    """-> {Name: {'wert', 'bei', 'cop', 'geschaetzt', 'kwh_jahr'}}: was der Mensch gerade annehmen kann. Wirft nie."""
    try:
        R = heizlerner.rahmen_lesen(heim)
        if R is None or abs((heute - dt.date.fromisoformat(str(R.get('stand'))[:10])).days) > 1:   # wie die Karte: ein alter Rahmen zeigt nichts und nimmt nichts an
            return {}
        e = heizlerner.auswerten(heim, heute, R)
        return {'heizbedarf': {'wert': round(e['vorschlag'], 5), 'bei': e['angabe'], 'cop': e['cop'], 'geschaetzt': e['geschaetzt'], 'kwh_jahr': e['vorschlag_kwh_jahr']}} if e['vorschlag'] else {}
    except Exception:   # noqa: BLE001
        return {}


def karten(heim, jetzt):
    """-> Liste der Karten (Kopf dieser Datei). Wirft nie."""
    out = []
    d = _json(os.path.join(heim, 'modell', 'parameter.json'))
    par = d.get('parameter') if isinstance(d, dict) else None
    par = par if isinstance(par, dict) else {}
    try:
        attr, aus = plan_juengster(heim, jetzt), ausnahmen_lesen(heim)
    except Exception:   # noqa: BLE001
        attr, aus = {}, {'tage': {}, 'geraete': {}}

    def akku():
        p = par.get('entlade_faktor')
        w, k = _lernwert(p), _zahl(p.get('kap_kwh')) if isinstance(p, dict) else None
        e = _zahl(attr.get('entlade_faktor'))
        if not (w and k):
            return None
        a, g = p.get('angabe'), _zahl(p.get('akku_kwh'))   # AKKU_GEGENPROBE_V1: gemessen passt nicht zur angegebenen Groesse, der Wert im Plan steht dann an seiner Schranke
        return dict({'id': 'akku', 'wert': round(k * w, 1), 'von': round(k, 1), 'im_plan': round(k * e, 1) if e else None, 'faelle': _faelle(p, 'faktor', k)},
                    **({'angabe': a, 'gemessen': round(g, 1)} if a in ('zu_gross', 'zu_klein') and g else {}))

    def wp():
        s = par.get('wp_strom') if isinstance(par.get('wp_strom'), dict) else {}   # WP_GEGENPROBE_V1: die eingetragene Leistung passt nicht zur Messung; sonst keine Zeile, der Plan rechnet mit der Angabe
        g, von = _zahl(s.get('kw')), _zahl(s.get('plan_kw'))
        if s.get('angabe') in ('zu_gross', 'zu_klein') and g and von:
            return {'id': 'wp', 'angabe': s['angabe'], 'wert': round(g, 1), 'gemessen': round(g, 1), 'von': round(von, 1), 'angenommen': bool(s.get('angenommen')), 'faelle': _faelle(s, 'kw')}
        p = par.get('guetegrad')
        w, e = _lernwert(p), _zahl(attr.get('guetegrad'))
        return {'id': 'wp', 'wert': round(cop(w), 1), 'im_plan': round(cop(e), 1) if e else None, 'bei_c': WP_BEI_C, 'quelle_c': WP_QUELLE_C, 'faelle': [dict(x, w=round(cop(x['w']), 2)) for x in _faelle(p, 'guete')]} if w is not None else None

    def puffer():
        p = par.get('satt_puffer_kwh')
        w = _lernwert(p)
        if w is None:
            return None
        e = _zahl(attr.get('decke_kwh'))   # der Plan nimmt das Kleinere aus Gelerntem und Einstellung (DECKE_EINE_V1)
        return {'id': 'puffer', 'wert': round(w, 0), 'im_plan': round(e, 0) if e else None, 'grenze': round(e, 0) if e is not None and e < w - 1.0 else None, 'faelle': _faelle(p, 'puffer_kwh')}

    def haus():
        p = par.get('raum_tau_h')
        w = _lernwert(p)
        fall = lambda tau: round(15.0 * (1.0 - math.exp(-10.0 / tau)), 2)   # 20 C innen, 5 C aussen, 10 h ohne Heizung
        return {'id': 'haus', 'wert': round(fall(w), 1), 'faelle': [dict(x, w=fall(x['w'])) for x in _faelle(p, 'tau_h') if x['w'] > 0]} if w is not None and w > 0 else None

    frei = lambda: set(aus['tage']) | heizlerner.urlaub_tage(heizlerner._csv(os.path.join(heim, heizlerner.URLAUB_REL)))
    for f in (lambda: zeugnis.karte(heim, jetzt.date(), frei()), lambda: _verbrauch(heim, attr, aus), lambda: _geraete(par, attr, aus), lambda: _sonne(heim, attr, jetzt), akku, wp, puffer, lambda: _heizbedarf(heim, jetzt), haus):
        try:
            k = f()
        except Exception:   # noqa: BLE001 -- eine kaputte Quelle kostet ihre Zeile, nie die Seite
            k = None
        if k:
            if k['id'] in lernregel.ANHALTEN:   # LERN_AUS_V1
                k['aus'] = lernregel.lern_aus(aus.get('werte'), k['id'])
                p = {'akku': par.get('entlade_faktor'), 'wp': par.get('guetegrad'), 'puffer': par.get('satt_puffer_kwh'), 'haus': par.get('raum_tau_h'), 'sonne': attr.get('pv_faktor')}.get(k['id'])
                if not k['aus'] and isinstance(p, dict) and lernregel.AUS_STATUS in (p.get('status'), p.get('quelle')):   # wieder erlaubt, der naechste Lauf uebernimmt es erst
                    k['folgt'] = True
            out.append(k)
    return out


def ohne_lernen(heim):
    """-> {'hohe_last': n, 'urlaub': n}: Zeiten, die das Lernen von selbst auslaesst (Zeilen der zwei Dateien)."""
    r = {}
    for k, rel in (('hohe_last', 'buchung.csv'), ('urlaub', 'urlaub.csv')):
        try:
            with open(os.path.join(heim, 'modell', rel), encoding='utf-8', errors='replace', newline='') as f:
                r[k] = sum(1 for _ in csv.DictReader(f))
        except (OSError, csv.Error):
            r[k] = 0
    return r


def zeugnis_probe(heute, tage=20):
    """Zeugnis-Rohwerte zum Pruefen: tage volle Tage ohne PV, der Plan erwartet je Stunde 0,1 kWh zu wenig"""
    L = []
    for i in range(tage, 0, -1):
        d = heute - dt.timedelta(days=i)
        L += [dict(dict.fromkeys(zeugnis.KOPF_ROH, 0), stunde='%sT%02d' % (d, h), plan='x', haus_plan=0.5, bezug_plan=0.5, haus_ist=0.6, bezug_ist=0.6, soc_ist='') for h in range(24)]
    return ','.join(zeugnis.KOPF_ROH) + '\n' + ''.join(','.join(str(z[k]) for k in zeugnis.KOPF_ROH) + '\n' for z in L)


def selbsttest(verteiler=None):
    import shutil
    import tempfile
    f = []

    def ck(ok, text):
        f.append(bool(ok))
        print('  %s %s' % ('ok  ' if ok else 'FEHL', text))
    H = tempfile.mkdtemp(prefix='lernkarte_')
    try:
        jetzt = dt.datetime(2026, 12, 22, 11, 0, tzinfo=dt.timezone(dt.timedelta(hours=1)))
        ck(karten(H, jetzt) == [] and ausnahmen_lesen(H) == {'tage': {}, 'geraete': {}, 'werte': {}} and ohne_lernen(H) == {'hohe_last': 0, 'urlaub': 0}, 'leeres Haus: keine Karten')
        for o in ('modell', 'zeitreihe', 'verteiler'):
            os.makedirs(os.path.join(H, o))

        def w(rel, d):
            with open(os.path.join(H, rel), 'w', encoding='utf-8') as g:
                g.write(d if isinstance(d, str) else json.dumps(d))
        ger = lambda st, l, **k: dict({'status': st, 'letztes': l, 'alle_tage': 2.0, 'kwh': 0.9, 'ereignisse': 4}, **k)
        P = {'entlade_faktor': {'status': 'OK', 'wert': 0.8, 'kap_kwh': 20.0, 'faelle': [{'datum': '2026-12-02', 'faktor': 0.9}, {'datum': '2026-12-01', 'faktor': 0.7}, {'datum': 'x', 'faktor': None}]},
             'guetegrad': {'status': 'OK', 'wert': 0.36, 'faelle': [{'datum': '2026-12-02T10:00:00+01:00', 'guete': 0.35}]},
             'satt_puffer_kwh': {'status': 'ZU WENIG: 3 gueltige Faelle (mind. 5)', 'wert': None}, 'raum_tau_h': {'status': 'OK', 'wert': 200.0, 'faelle': []},
             'haushalt': {'status': 'OK', 'geraete': {'Sauna': ger('PAUSE: seit 88 Tagen kein Lauf', '2026-09-25T16:45+02:00'), 'Trockner': ger('OK', '2026-12-05T14:24+01:00'),
                                                      'Ofen': ger('OK', '2026-12-05T14:24+01:00'), 'Nie': ger('ZU WENIG: 0', None)}}}
        w('modell/parameter.json', {'stand': 'x', 'parameter': P})
        w('verteiler/plan_20261222_1052.json', {'stand': '2026-12-22T10:52+01:00', 'attr': {'haushalt': {'reserve': [['Trockner', 'x', 0.9, 14], ['Trockner', 'y', 0.9, 14]]}, 'pv_faktor': {'wert': 0.85, 'quelle': 'OK: 7-Tage-Faktor 0.85'}, 'decke_kwh': 150.0,
                                                                                           'grundlast_plan': {'h24_kwh': 15.7}}})
        w('verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {'2026-12-12': {'um': 'x', 'von': 'y'}, '12.12.': {}}, 'geraete': {'Ofen': {}}})
        tage = [{'d': '2026-12-%02d' % i, 'kwh': 12.0 + (i % 3) * 0.2, 'h': 24, 'ohne_h': 0} for i in range(1, 22)]
        tage[13]['w'], tage[14]['w'] = [100] * 23 + [None], [100] * 23
        tage[13]['kwh'], tage[11]['kwh'], tage[3]['ohne_h'], tage[20]['h'] = 25.0, 40.0, 5, 9   # 14.12. (Montag) hoch, 12.12. ausgenommen, 04.12. hohe Last, 21.12. halb
        w('zeitreihe/lastprofil.json', {'profil': {json.dumps([we, h]): 1000.0 if we else 500.0 for we in (False, True) for h in range(24)}, 'tage': tage})
        w('zeitreihe/log.csv', 'ts,pv_ist_tag_kwh,pv_prog_heute_kwh\n2026-12-21T10:00:00+01:00,1,9\n2026-12-21T23:00:00+01:00,8,10\n2026-12-20T23:00:00+01:00,x,10\n2026-12-01T23:00:00+01:00,8,10\n')
        w('modell/buchung.csv', 'an,aus\na,b\nc,d\n')
        K = {k['id']: k for k in karten(H, jetzt)}
        ck(list(K) == ['verbrauch', 'geraete', 'sonne', 'akku', 'wp', 'haus'], 'Reihenfolge; was nicht gelernt ist, fehlt (%s)' % list(K))
        so = lambda wert: (_sonne(H, {'pv_faktor': {'wert': wert, 'quelle': 'OK: 7-Tage-Faktor %s' % wert}}, jetzt) or {}).get('anteil')
        eins = so(1.0)
        w('zeitreihe/log.csv', 'ts,pv_ist_tag_kwh,pv_prog_heute_kwh\n' + ''.join('2026-12-%02dT23:00:00+01:00,10,10\n' % i for i in (18, 19, 20)))
        ck((so(0.85), eins, so(1.0)) == (0.85, None, 1.0), 'Sonne: steht der Faktor nur auf 1, weil noch nichts gelernt ist, gibt es keine Karte; ab drei vollen Tagen schon')
        v = K['verbrauch']
        ck({x['d'][8:]: x['w'][22:] for x in v['tage'] if 'w' in x} == {'14': [100, None]}, 'Stunden je Tag: nur ganze Listen, eine aeltere Datei ohne')

        class A_:   # Anlage: Waermepumpe mit drei Phasen, Auto, zwei Geraete, eines davon steuerbar, eines ohne Zaehler, eines am Zaehler der Waermepumpe
            liste = staticmethod(lambda k: {'wp.el_w': ['sensor.a', 'sensor.b']}[k])
            ent = staticmethod(lambda k: {'auto.w': 'sensor.auto'}[k])
            dinge = staticmethod(lambda art=None: [{'id': i, 'text': t, 'rollen': r, 'kennwerte': kw_} for i, t, r, kw_ in (
                ('t', 'Trockner', {'w': 'sensor.t'}, {}), ('b', 'Bad', {'w': 'sensor.bad'}, {'steuerbar': True}), ('s', 'Sauna', {}, {'ausser_grundlast': True}),
                ('x', 'Pumpe', {'w': 'sensor.a'}, {}), ('g', 'x', {'w': 'sensor.g'}, {'name': 'Geschirrsp\u00fcler'}))])
        q0 = tag_quellen(A_, H)
        ck(q0 == {'geraete': [{'name': 'Trockner', 'e': ['sensor.t']}, {'name': 'Geschirrsp\u00fcler', 'e': ['sensor.g']}],
                  'dazu': [{'name': 'W\u00e4rmepumpe', 'e': ['sensor.a', 'sensor.b']}, {'name': 'Auto', 'e': ['sensor.auto']}, {'name': 'Bad', 'e': ['sensor.bad']}]}, 'Geraete eines Tages: was abgezogen ist, zaehlt nie als Hausverbrauch %s' % q0)
        os.makedirs(os.path.join(H, 'grundlast')); os.makedirs(os.path.join(H, 'kern', 'grundlast'))
        w('grundlast/ladepunkte.json', {'weitere': [{'titel': 'alt', 'entity': 'sensor.alt'}]})
        ck([x['e'] for x in tag_quellen(A_, H)['dazu'] if x['name'] == 'Auto'] == [['sensor.auto', 'sensor.alt']], 'Ladepunkte am Rechner: direkt im Heim')
        w('kern/grundlast/ladepunkte.json', {'weitere': [{'titel': 'Hof', 'entity': 'sensor.hof'}, {'titel': 'x', 'entity': None}]})
        ck([x['e'] for x in tag_quellen(A_, H)['dazu'] if x['name'] == 'Auto'] == [['sensor.auto', 'sensor.hof']] and tag_quellen(None, H) == {'geraete': [], 'dazu': []}, 'zweiter Ladepunkt zaehlt zum Auto; ohne Anlage leer')
        T = {x['d']: x for x in v['tage']}
        ck((v['werktag'], v['wochenende'], v['plan_24h'], len(v['w_werktag'])) == (12.0, 24.0, 15.7, 24), 'Verbrauch je Tag und Plan')
        ck([d_ for d_, x in T.items() if x['hoch']] == ['2026-12-14'] and T['2026-12-12']['aus'] == 'hand' and T['2026-12-04']['aus'] == 'bekannt' and '2026-12-21' not in T, 'auff\u00e4lliger Tag, ausgenommener Tag, halber Tag')
        G = {x['name']: x for x in K['geraete']['geraete']}
        ck({n: x['zustand'] for n, x in G.items()} == {'Sauna': 'pause', 'Trockner': 'laeuft', 'Ofen': 'aus'} and G['Trockner']['plan_kwh'] == 1.8 and G['Sauna']['plan_kwh'] == 0.0, 'Ger\u00e4te: Zustand und Menge im Plan')
        sch = _sonne(H, {'pv_faktor': {'wert': 0.85, 'quelle': 'OK: 7-Tage-Faktor 0.85', 'schatten': [[15, 0.4], [16, 0.6], ['x', 1], [30, 0.2], 7]}}, jetzt)
        ck(sch['schatten'] == [[15, 0.4], [16, 0.6]] and 'schatten' not in _sonne(H, {'pv_faktor': {'wert': 0.85, 'quelle': 'OK: 7-Tage-Faktor 0.85', 'schatten': []}}, jetzt), 'Schatten: nur Stunden, mit denen der Plan rechnet (%s)' % sch.get('schatten'))
        ck(K['sonne'] == {'id': 'sonne', 'aus': False, 'anteil': 0.85, 'faelle': [{'d': '2026-12-21', 'w': 0.8, 'ist': 8.0, 'soll': 10.0}]}, 'Sonne: letzter Stand des Tages, 7 Tage')
        ck((K['akku']['wert'], K['akku']['von'], [x['w'] for x in K['akku']['faelle']]) == (16.0, 20.0, [14.0, 18.0]), 'Akku in kWh, \u00e4lteste zuerst')
        def ak(**x):   # AKKU_GEGENPROBE_V1
            w('modell/parameter.json', {'parameter': {'entlade_faktor': dict(P['entlade_faktor'], **x)}})
            k = next(k for k in karten(H, jetzt) if k['id'] == 'akku')
            return k.get('angabe'), k.get('gemessen'), k['wert']
        ck('angabe' not in K['akku'] and [ak(angabe='passt', akku_kwh=16.5), ak(angabe='zu_gross', akku_kwh=9.16, wert=0.7), ak(angabe='zu_klein', akku_kwh=30.0, wert=1.0), ak(angabe='zu_klein', akku_kwh=None), ak(angabe='x', akku_kwh=30.0)]
           == [(None, None, 16.0), ('zu_gross', 9.2, 14.0), ('zu_klein', 30.0, 20.0), (None, None, 16.0), (None, None, 16.0)], 'Akku: die Karte nennt die Messung nur, wenn die Angabe nicht passt')
        ck((K['wp']['wert'], K['haus']['wert'], ohne_lernen(H)['hohe_last']) == (3.4, 0.7, 2), 'W\u00e4rmepumpe, Haus, hohe Last')
        def wk(**x):   # WP_GEGENPROBE_V1
            w('modell/parameter.json', {'parameter': {'wp_strom': dict({'status': 'OK', 'wert': None, 'kw': 2.14, 'plan_kw': 8.0, 'angenommen': False, 'angabe': 'zu_gross', 'faelle': [{'datum': '2026-12-20', 'kw': 2.1}]}, **x)}})
            return next((k for k in karten(H, jetzt) if k['id'] == 'wp'), None)
        ck(wk() == {'id': 'wp', 'aus': False, 'angabe': 'zu_gross', 'wert': 2.1, 'gemessen': 2.1, 'von': 8.0, 'angenommen': False, 'faelle': [{'d': '2026-12-20', 'w': 2.1}]} and wk(angabe='zu_klein', kw=4.1, plan_kw=2.06, angenommen=True)['angenommen']
           and [wk(**x) for x in ({'angabe': 'passt'}, {'angabe': None}, {'kw': None}, {'plan_kw': 'x'})] == [None] * 4, 'W\u00e4rmepumpe: die Zeile kommt nur, wenn die eingetragene Leistung nicht zur Messung passt (%s)' % wk())
        w('modell/parameter.json', {'parameter': dict(P, satt_puffer_kwh={'status': 'OK', 'wert': 161.0, 'faelle': []})})
        ck([(k['wert'], k['grenze']) for k in karten(H, jetzt) if k['id'] == 'puffer'] == [(161.0, 150.0)] and [k['grenze'] for k in karten(H, jetzt + dt.timedelta(hours=3)) if k['id'] == 'puffer'] == [None], 'Puffer: die kleinere Einstellung gilt')
        # LERN_AUS_V1: angehalten bleibt die Zeile stehen (sonst kaeme niemand zurueck) und sagt, was gelernt waere und womit der Plan rechnet
        g_ = lambda **k_: dict({'status': lernregel.AUS_STATUS, 'wert': None}, **k_)
        w('modell/parameter.json', {'parameter': {'entlade_faktor': g_(gelernt=0.8, kap_kwh=20.0), 'guetegrad': g_(gelernt=0.36), 'satt_puffer_kwh': g_(gelernt=161.0), 'raum_tau_h': g_(gelernt=200.0), 'haushalt': P['haushalt']}})
        w('verteiler/plan_20261222_1055.json', {'stand': '2026-12-22T10:55+01:00', 'attr': {'pv_faktor': {'wert': 1.0, 'gelernt': 0.85, 'quelle': lernregel.AUS_STATUS}, 'entlade_faktor': 0.95, 'guetegrad': 0.4, 'decke_kwh': 150.0}})
        w('verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {}, 'geraete': {}, 'werte': {'alles': {'aus': {'um': 'x'}}}})
        ka = {k['id']: k for k in karten(H, jetzt)}
        ck({n: (k.get('wert', k.get('anteil')), k.get('im_plan'), k['aus']) for n, k in ka.items() if n not in ('verbrauch', 'geraete')} == {
            'sonne': (0.85, None, True), 'akku': (16.0, 19.0, True), 'wp': (3.4, 3.8, True), 'puffer': (161.0, 150.0, True), 'haus': (0.7, None, True)}
           and 'aus' not in ka['verbrauch'] and 'aus' not in ka['geraete'], 'Lernen angehalten: jede Zeile bleibt, mit Gelerntem und dem Wert im Plan %s' % {n: (k.get('wert', k.get('anteil')), k.get('im_plan'), k.get('aus')) for n, k in ka.items()})
        w('verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {}, 'geraete': {}, 'werte': {'akku': {'aus': {'um': 'x'}}}})
        ck({n for n, k in ((k['id'], k) for k in karten(H, jetzt)) if k.get('aus')} == {'akku'}, 'Lernen angehalten: nur der Akku')
        ck({k['id'] for k in karten(H, jetzt) if k.get('folgt')} == {'sonne', 'wp', 'puffer', 'haus'} and not any(k.get('folgt') for k in ka.values()), 'wieder erlaubt, der Plan folgt noch: %s' % {k['id']: k.get('folgt') for k in karten(H, jetzt)})
        os.remove(os.path.join(H, 'verteiler/plan_20261222_1055.json'))
        w('verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {'2026-12-12': {'um': 'x', 'von': 'y'}, '12.12.': {}}, 'geraete': {'Ofen': {}}})
        w('modell/parameter.json', {'parameter': P})
        zr = zeugnis_probe(jetzt.date())
        w('modell/zeugnis.csv', zr)
        kz = karten(H, jetzt)[0]
        ck(kz['id'] == 'zeugnis' and {x['id'] for x in kz['werte']} >= {'verbrauch', 'netz'} and 'aus' not in kz, 'Zeugnis steht oben: %s' % kz)
        os.remove(os.path.join(H, 'modell/zeugnis.csv'))
        s0 = [k['id'] for k in karten(H, jetzt + dt.timedelta(hours=3))]
        ck('sonne' not in s0 and 'geraete' in s0 and [x for x in karten(H, jetzt + dt.timedelta(hours=3)) if x['id'] == 'geraete'][0]['geraete'][1]['plan_kwh'] is None, 'alter Plan: keine Aussage zum Plan')
        w('verteiler/plan_20261222_1055.json', {'stand': '2026-12-22T10:55+01:00', 'attr': {'pv_faktor': {'wert': 1.0, 'quelle': 'OK: keine PV (x)'}}})
        ck('sonne' not in [k['id'] for k in karten(H, jetzt)], 'Haus ohne PV: keine Zeile Sonnenstrom')
        os.remove(os.path.join(H, 'verteiler/plan_20261222_1055.json'))
        for x in ('{', '[]', '{"parameter": 5}', '{"parameter": {"haushalt": {"geraete": {"a": 5}}, "guetegrad": 7, "entlade_faktor": {"status": "OK", "wert": NaN}}}'):
            w('modell/parameter.json', x)
            w('zeitreihe/lastprofil.json', x)
            ck([k['id'] for k in karten(H, jetzt)] == ['sonne'], 'kaputte Datei wirft nie: %s' % x[:20])
        A = {'tage': {}, 'geraete': {}}
        h = jetzt.date()
        T0 = {(h - dt.timedelta(days=i)).isoformat(): [2.0 + (i % 7)] * 24 for i in range(1, 31)}
        heizlerner.rahmen_schreiben(H, {'fassung': heizlerner.RAHMEN_FASSUNG, 'stand': jetzt.isoformat(), 'angabe': 0.3, 'geschaetzt': True, 'rechnung': heizlerner.rechnung([{'id': x, 'platz': x} for x in ('haus', 'waermepumpe')]), 'temp': T0})
        hz = lambda: next((k for k in karten(H, jetzt) if k['id'] == 'heizbedarf'), None)
        ck(hz() is None, 'Heizbedarf: ohne Messung keine Karte')
        w('modell/heizbedarf.csv', ','.join(heizlerner.KOPF_ROH) + '\n' + ''.join('%s,waerme,%.2f,24,,,,0,0,\n' % (d_, 0.2 * 24 * (20 - t_[0]) * (1 + .03 * (i % 3 - 1))) for i, (d_, t_) in enumerate(sorted(T0.items()))))
        w('verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {}, 'geraete': {'Ofen': {}}})
        k = hz(); v = vorschlaege(H, h)
        ck(k and (k['wert'], k['angabe'], k['fehlen'], k['geschaetzt'], len(k['faelle'])) == (25200, 25200, 0, True, 21) and 16500 <= k['vorschlag'] <= 17600 and abs(v['heizbedarf']['wert'] - 0.2) < 0.01 and v['heizbedarf']['bei'] == 0.3, 'Heizbedarf: Karte mit Vorschlag %s' % {a: b for a, b in (k or {}).items() if a != 'faelle'})
        ja = [ausnahme_setzen(A, 'wert', 'heizbedarf', True, 'u', 'v', (), h, v, z_) for z_ in (k['vorschlag'], k['vorschlag'] * 1.1, None)]
        ck([bool(x[0]) for x in ja] == [True, False, True] and 'ge\u00e4ndert' in ja[1][1] and 'kwh_jahr' not in ja[0][0]['werte']['heizbedarf']['ja'], 'Heizbedarf: angenommen wird nur die Zahl, die auf dem Knopf stand (%s)' % (ja,))
        for art, an_, soll in (('wert', True, (17000, True, 'lernt')), ('lernen', True, (17000, True, 'aus')), ('wert', False, (25200, False, 'aus')), ('lernen', False, (25200, False, 'lernt'))):
            n, g = ausnahme_setzen(ausnahmen_lesen(H), art, 'heizbedarf', an_, '2026-12-22T11:00:00+01:00', 'v', (), h, vorschlaege(H, h) if art == 'wert' else None)
            ck(g is None and 'Ofen' in n['geraete'], 'Heizbedarf: %s %s %s' % (art, an_, g)); w('verteiler/lern_ausnahmen.json', n); k = hz()
            ck(abs(k['wert'] - soll[0]) <= 600 and k['angenommen'] is soll[1] and (k['zustand'] == 'aus') is (soll[2] == 'aus') and (k['vorschlag'] is not None) is (art == 'lernen' and not an_), 'Heizbedarf: %s %s -> %s' % (art, an_, {a: b for a, b in k.items() if a != 'faelle'}))
        ck(ausnahmen_lesen(H)['werte'] == {} and ausnahme_setzen(A, 'wert', 'heizbedarf', True, 'u', 'v', (), h)[1] == 'Es gibt gerade keinen Vorschlag' and [bool(ausnahme_setzen(A, a_, n_, True, 'u', 'v', (), h)[0]) for a_, n_ in (('lernen', 'x'), ('lernen', 'verbrauch'), ('wert', 'akku'), ('lernen', 'akku'), ('lernen', 'alles'))] == [False, False, False, True, True], 'Heizbedarf: zurueckgenommen, ohne Vorschlag kein Ja; anhalten geht nur bei Lernwerten, Ja nur beim Heizbedarf')
        ck(hz() and not [1 for k in karten(H, jetzt + dt.timedelta(days=3)) if k['id'] == 'heizbedarf'], 'Heizbedarf: alter Rahmen, keine Karte')
        ck(vorschlaege(H, h + dt.timedelta(days=3)) == {}, 'Heizbedarf: alter Rahmen, kein Ja')
        n, g = ausnahme_setzen(A, 'tag', '2026-12-14', True, 'u', 'v', (), h)
        ck(g is None and n['tage'] == {'2026-12-14': {'um': 'u', 'von': 'v'}} and A['tage'] == {} and ausnahme_setzen(n, 'tag', '2026-12-14', False, 'u', 'v', (), h)[0]['tage'] == {}, 'Tag ausnehmen und zur\u00fccknehmen')
        ck(all(ausnahme_setzen(A, a, x, True, 'u', 'v', ('Sauna',), h)[0] is None for a, x in (('tag', '2026-12-22'), ('tag', '2026-12-23'), ('tag', '2026-10-01'), ('tag', '20261214'), ('tag', None), ('geraet', 'X'), ('geraet', None), ('x', 'y'))), 'Heute, Zukunft, zu alt, Unbekanntes: nein')
        ck(ausnahme_setzen(A, 'geraet', 'Sauna', True, 'u', 'v', ('Sauna',), h)[0]['geraete'] == {'Sauna': {'um': 'u', 'von': 'v'}} and ausnahme_setzen(dict(A, geraete={'X': {}}), 'geraet', 'X', False, 'u', 'v', (), h)[0]['geraete'] == {}, 'Ger\u00e4t ausnehmen; zur\u00fccknehmen auch, wenn es keiner mehr kennt')
        # WAS_FEHLT_V1
        def an(*D):
            K_ = {'pv.w': ('pv', 'w'), 'pv.heute_kwh': ('pv', 'heute_kwh'), 'wp.el_w': ('waermepumpe', 'el_phasen_w'), 'akku.lade_w': ('hausakku', 'lade_w'), 'akku.entlade_w': ('hausakku', 'entlade_w'), 'akku.w_evcc': ('auto', 'hausakku_w'), 'pv.ac_w': ('pv', 'ac_w')}   # wie im Katalog

            def ent(k):
                w_ = dict(D).get(K_.get(k, ('', ''))[0], {}).get('rollen', {}).get(K_.get(k, ('', ''))[1])
                if w_ is None:
                    raise LookupError(k)
                return w_
            return type('B_', (), {'ent': staticmethod(ent), 'liste': staticmethod(ent), 'fehlt_hier': staticmethod(lambda k: ('ohne', {}) in D), 'dinge': staticmethod(lambda art=None: [dict({'art': 'quelle', 'platz': i, 'text': i, 'rollen': {}, 'kennwerte': {}, 'id': i}, **d) for i, d in D])})
        H2 = os.path.join(H, 'fehlt')
        for o in ('kern/grundlast', 'modell', 'zeitreihe', 'verteiler'):
            os.makedirs(os.path.join(H2, o))
        kz = lambda f: {k: [x['id'] for x in f[k]] for k in ('offen', 'hilft', 'klein', 'lernt')}
        gut = (('pv', {'rollen': {'w': 'a', 'heute_kwh': 'b'}, 'kennwerte': {'dach1_kwp': 9, 'dach1_mess': 'x', 'dach2_kwp': 0.1}}), ('hausakku', {'rollen': {'lade_w': 'l', 'entlade_w': 'n'}}), ('waermepumpe', {'rollen': {'el_phasen_w': ['e']}}), ('t', {'art': 'verbraucher', 'rollen': {'w': 'w'}}))
        nichts = {'offen': [], 'hilft': [], 'klein': [], 'lernt': []}
        ck(kz(fehlt(an(*gut), H2, [], jetzt)) == nichts and fehlt(an(*gut), H2, [], jetzt)['daneben'] is None, 'was fehlt: vollstaendiges Haus, nichts; eine stillgelegte Flaeche ohne Messwert zaehlt nicht')
        ck(fehlt(None, H2, [], jetzt) is None, 'was fehlt: Standort nicht lesbar heisst nicht "nichts fehlt"')
        bil = lambda t, um='2026-12-22T10:59:00+01:00': w('fehlt/kern/grundlast/schatten.json', {'status': t, 'stand': um})
        bil('PASST NICHT: Netz, PV und Akku ergeben zusammen -300 W')
        w('fehlt/modell/parameter.json', {'parameter': {'entlade_faktor': {'status': 'ZU WENIG: 2 gueltige Faelle (mind. 5)'}, 'guetegrad': {'status': 'AUS: x'}, 'raum_tau_h': {'status': 'ZU WENIG: keine'}}})
        w('fehlt/zeitreihe/log.csv', 'ts,pv_quelle,pv_ist_tag_kwh\n2026-12-21T23:00:00+01:00,x,3\n2026-12-22T09:00:00+01:00,x,22489.5\n2026-12-22T10:00:00+01:00,eigene Prognose (y),\n')
        arm = (('pv', {'rollen': {'w': 'a', 'heute_kwh': 'b'}, 'kennwerte': {'dach4_kwp': 0.01, 'dach4_mess': 'x', 'dach4_name': 'Garage'}}), ('hausakku', {'rollen': {'lade_w': 'l', 'entlade_w': 'n'}}), ('waermepumpe', {}), ('Sauna', {'art': 'verbraucher'}))
        z7 = [{'id': 'zeugnis', 'werte': [{'id': 'verbrauch', 'fehler': 2.6, 'ist': 14.9, 'n': 6}, {'id': 'sonne', 'fehler': 1.7, 'ist': 5.7, 'n': 7}, {'id': 'wp', 'fehler': 0.9, 'ist': 0.9, 'n': 7}]}]
        f7 = fehlt(an(*arm), H2, z7, jetzt)
        ck(kz(f7) == {'offen': ['bilanz', 'flaeche'], 'hilft': ['wp_messung'], 'klein': ['pv_gesamt', 'geraet'], 'lernt': ['akku']}, 'was fehlt: jeder Fund in seiner Gruppe (%s)' % kz(f7))
        ck(f7['offen'][0] == {'id': 'bilanz', 'art': 'minus', 'teile': ['pv', 'hausakku'], 'platz': 'pv'} and f7['offen'][1]['kwp'] == 0.01 and f7['klein'][0]['kwh'] == 22490 and f7['lernt'][0] == {'id': 'akku', 'n': 2, 'von': 5} and f7['daneben'] == {'id': 'sonne', 'fehler': 1.7, 'ist': 5.7, 'n': 7, 'lernt': True}, 'was fehlt: Zahlen; am weitesten daneben im Verhaeltnis zur Menge')
        wz = lambda: fehlt(an(*arm), H2, [{'id': 'zeugnis', 'werte': [{'id': 'wp', 'fehler': 9, 'ist': 12, 'n': 7}]}], jetzt)['daneben']['lernt']
        ck(wz() is False, 'was fehlt: Waermepumpe ohne gelernten Wert heisst nicht "lernt jeden Tag"')
        ck(kz(fehlt(an(*(arm + (('zusatzakku', {}),))), H2, [], jetzt))['offen'] == ['flaeche'] and kz(fehlt(an(*arm), H2, [], jetzt + dt.timedelta(hours=3)))['offen'] == ['flaeche'] and kz(fehlt(an(*arm), H2, [], jetzt + dt.timedelta(days=1)))['klein'] == ['geraet'], 'was fehlt: keine alte Bilanz neben einem Zusatzakku, kein Zaehlerstand von gestern')
        ck(kz(fehlt(an(('pv', {'rollen': {'w': 'a'}}), ('waermepumpe', {'geraet': {'leistung': {'messung': 'sensor.m'}}})), H2, [], jetzt))['klein'] == ['pv_heute'], 'was fehlt: kein Tageszaehler; das Geraet misst selbst')
        ck(kz(fehlt(an(('pv', {'rollen': {'w': 'a'}}), ('ohne', {})), H2, [], jetzt))['klein'] == [], 'was fehlt: "Gibt es bei mir nicht" wird nicht angemahnt')
        bil('PASST NICHT: abgezogen werden 1800 W, da sind aber nur 0 W')
        ck([kz(fehlt(an(*D_), H2, [], jetzt)) for D_ in ((('netz', {}), ('hausakku', {})), (('netz', {}), ('pv', {})))] == [dict(nichts, hilft=['akku_messung'], lernt=['akku']), dict(nichts, hilft=['pv_messung'], lernt=['akku'])], 'was fehlt: ohne Messung an Akku oder PV steht sie da, kein Verdacht auf einen falschen Sensor')
        a7 = lambda *D: [(x['id'], x.get('art')) for x in fehlt(an(*D), H2, [], jetzt)['hilft']]
        ak7 = lambda *f_: ('hausakku', {'rollen': {x: 'e' for x in f_}})
        ck([a7(ak7('lade_w')), a7(ak7('entlade_w')), a7(ak7(), ('auto', {'rollen': {'hausakku_w': 'e'}})), a7(ak7(), ('pv', {'rollen': {'ac_w': ['e']}}))] == [[('akku_messung', 'entladen')], [('akku_messung', 'laden')], [], []], 'was fehlt: Akku nur mit einer Richtung; ueber evcc oder mit den Ausgaengen der Wechselrichter vollstaendig')
        for t_, art_ in (('PASST NICHT: abgezogen werden 3000 W, da sind aber nur 900 W', 'abzug'), ('PASST NICHT: nach allen Abzuegen bleiben 5 W, gemessene Geraete ziehen aber 200 W', 'leer'), ('PASST NICHT: die Messwerte haben eben noch nicht zusammengepasst', None), ('FEHLER: Netz fehlt', None)):
            bil(t_)
            ck([x.get('art') for x in fehlt(an(*arm), H2, [], jetzt)['offen'] if x['id'] == 'bilanz'] == ([art_] if art_ else []), 'was fehlt: Bilanz %s' % art_)
        w('fehlt/zeitreihe/log.csv', 'ts,pv_quelle,pv_ist_tag_kwh\n2026-12-22T10:00:00+01:00,Solcast,3\n')
        ck(kz(fehlt(an(*arm), H2, [], jetzt))['offen'] == [], 'was fehlt: fremde Vorhersage rechnet nicht mit den kWp')
        w('fehlt/verteiler/lern_ausnahmen.json', {'fassung': AUSNAHME_FASSUNG, 'tage': {}, 'geraete': {}, 'werte': {'akku': {'aus': {'um': 'u', 'von': 'v'}}, 'sonne': {'aus': {'um': 'u', 'von': 'v'}}}})
        ck(kz(fehlt(an(*arm), H2, [], jetzt))['lernt'] == [] and fehlt(an(*arm), H2, z7, jetzt)['daneben']['lernt'] is False, 'was fehlt: angehaltenes Lernen steht nicht als "lernt gerade"')
        if verteiler:
            q = open(verteiler, encoding='utf-8').read()
            z = lambda n_: float(re.search(r"'%s': ([0-9.]+)" % n_, q).group(1))
            ck((z('wp_vorlauf_ueber_isg_k'), z('wp_sole_c'), z('wp_cop_min'), z('wp_cop_max')) == (WP_VORLAUF_K, WP_QUELLE_C, WP_MIN, WP_MAX), 'dieselben Zahlen wie im Verteiler')
    finally:
        shutil.rmtree(H, ignore_errors=True)
    n = sum(1 for x in f if not x)
    print('%s SELBSTTEST %d ok / %d FEHL' % (FASSUNG, len(f) - n, n))
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(selbsttest(sys.argv[1] if len(sys.argv) > 1 else None))
