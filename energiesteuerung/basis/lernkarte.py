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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/lernkarte_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'lernkarte', name)


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')(sys.argv[1] if len(sys.argv) > 1 else None))
