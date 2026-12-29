#!/usr/bin/env python3
"""evcc_geraete.py -- KEIN_AUTO_V1 (27.12.2026): in evcc sind auch Geraete als Fahrzeug angelegt, die kein Auto sind (Maehroboter, Akkus). Welche das sind, sagt der Nutzer in der
Einrichtung ("Autos"), nie der Name. Der Motor schreibt die Wahl nach <heim>/verteiler/evcc_geraete.json {fassung, geraete: {Kennung in evcc: {name, um, von}}}; das Lesetor wendet sie auf
/api/state an, die einzige Stelle, durch die Plan, Grundlast und Autoliste der App evcc lesen: Das Fahrzeug faellt aus vehicles, und an dem Ladepunkt, an dem es steckt, steckt fuer
die Leser kein Auto; wer dort wirklich haengt, steht in esGeraet {id, name, laedt, w}. Der Ladepunkt selbst bleibt (Nummer, Titel, Zahl), sonst faende der Plan das echte Auto am zweiten nicht mehr.
Was die Rollen auto.w und auto.laedt aus Home Assistant messen, geht hier vorbei: grundlast.py liest darum esGeraet und zieht den Strom des Geraets nicht als Auto ab, die Seite nennt seinen Namen.
Der Plan rechnet nur die laufende Viertelstunde mit dem gemessenen Strom, danach nichts mehr. Steckt dort ein anderes Fahrzeug, ist es ein Auto.
LADEPUNKT_WAHL_V1 (28.12.2026): Die App uebernahm jeden Ladepunkt aus evcc. In derselben Datei steht unter ladepunkte_aus [Titel], welche sie weder zeigt noch plant. An ihnen steht hier
esAus und das Merkmal eines Dauergeraets (chargerFeatureIntegratedDevice): das ueberspringt der Plan schon immer. grundlast.py liest esAus und zieht ihren Strom weiter als Ladestrom ab, sonst
gaelte ein Auto dort als Verbrauch des Hauses. Nummern bleiben. Ein Titel, den es zweimal gibt, blendet nichts aus. Rueckweg: sed -i 's/^LADEPUNKT_WAHL = True/LADEPUNKT_WAHL = False/' basis/evcc_geraete.py
Ohne Wahl bleibt die Antwort Byte fuer Byte dieselbe. evcc selbst aendert die App nicht. Rueckweg: sed -i 's/^KEIN_AUTO = True/KEIN_AUTO = False/' basis/evcc_geraete.py"""
import json
import os
import sys

FASSUNG = 'EVCC_GERAETE_V1'
KEIN_AUTO = True
LADEPUNKT_WAHL = True
REL = os.path.join('verteiler', 'evcc_geraete.json')
MAX = 24   # so viele Geraete, dann ist Schluss
NAME_MAX = 60


def lesen(pfad):
    """-> {Kennung: {name, um, von}}; {} ohne Datei oder wenn sie kaputt ist (dann gilt wieder: alles in evcc ist ein Auto). Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as f:
            g = json.load(f)['geraete']
        return {k: v for k, v in g.items() if k and isinstance(v, dict)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def gespeichert(pfad):
    """-> [Titel] genau wie der Nutzer sie abgewaehlt hat, auch wenn davon gerade nicht alles wirkt; nur zum Vergleichen und Zurueckschreiben. Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as f:
            L = json.load(f).get('ladepunkte_aus')
        return [x for x in L if isinstance(x, str) and x] if isinstance(L, list) else []
    except (OSError, ValueError, AttributeError):
        return []


def lesen_aus(pfad):
    """LADEPUNKT_WAHL_V1: -> [Titel] der Ladepunkte, die die App nicht zeigt und nicht plant; [] ohne Datei oder wenn sie kaputt ist (dann sind alle da). Wirft nie."""
    L = gespeichert(pfad) if LADEPUNKT_WAHL else []
    eigen = eigene(pfad) if L else ()
    return [x for x in L if x not in eigen]


def eigene(pfad):
    """die Ladepunkte, die gerade zur Rolle auto.w gehoeren (autos.json der Grundlast im selben Heim): wechselt die Wallbox der App spaeter auf einen abgewaehlten, gilt die Wahl fuer ihn nicht. Wirft nie."""
    h = os.path.dirname(os.path.dirname(os.path.abspath(pfad)))
    for o in (os.path.join(h, 'kern', 'grundlast'), os.path.join(h, 'grundlast')):
        try:
            with open(os.path.join(o, 'autos.json'), encoding='ascii') as f:
                return {x['titel'] for x in json.load(f)['ladepunkte'] if x.get('rolle') is True}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass
    return set()


def setzen_aus(aus, da):
    """aus = [Titel], da = [{titel, rolle}] die Ladepunkte, die evcc gerade nennt -> (neu, None) oder (None, Grund). Der Ladepunkt der Rolle auto.w bleibt immer und einer mindestens. Rein."""
    if not isinstance(aus, list) or not all(isinstance(x, str) and x for x in aus):
        return None, 'Diese Ladepunkte kennt evcc nicht'
    neu, T = sorted(set(aus)), [x.get('titel') for x in da]
    if not T:
        return None, 'Die App hat evcc gerade nicht gelesen, bitte sp\u00e4ter noch einmal'
    if any(T.count(x) != 1 for x in neu):
        return None, 'Diese Ladepunkte kennt evcc gerade nicht, bitte noch einmal \u00f6ffnen'
    fest = next((x['titel'] for x in da if x.get('rolle') is True and x.get('titel') in neu), None)
    if fest is not None:
        return None, '\u201e%s\u201c geh\u00f6rt zu deiner Wallbox und bleibt' % fest
    if len(neu) >= len(T):
        return None, 'Ein Ladepunkt muss bleiben'
    return neu, None


def setzen(alt, kennung, name, an, um, von):
    """an True: kein Auto; an False: wieder ein Auto -> (neu, None) oder (None, Grund). Rein."""
    if not isinstance(kennung, str) or not kennung.strip() or len(kennung) > NAME_MAX:
        return None, 'Dieses Ger\u00e4t kennt evcc nicht'
    neu = dict(alt)
    if not an:
        neu.pop(kennung, None)
        return neu, None
    if kennung not in neu and len(neu) >= MAX:
        return None, 'H\u00f6chstens %d Ger\u00e4te' % MAX
    neu[kennung] = {'name': ' '.join(str(name or kennung).split())[:NAME_MAX], 'um': um, 'von': von}
    return neu, None


def anwenden(roh, geraete, aus=()):
    """Antwort von /api/state (bytes) + lesen() [+ lesen_aus()] -> bytes. Betrifft die Wahl nichts darin oder ist die Antwort unlesbar, dieselben bytes. Wirft nie."""
    geraete = geraete if KEIN_AUTO else {}
    if not geraete and not aus:
        return roh
    try:
        d = json.loads(roh)
        st = d['result'] if isinstance(d.get('result'), dict) else d
        n = 0
        P = [lp for lp in st.get('loadpoints') or [] if isinstance(lp, dict) and not lp.get('chargerFeatureHeating') and not lp.get('chargerFeatureIntegratedDevice')] if aus else []   # LADEPUNKT_WAHL_V1
        T = [lp.get('title') for lp in st.get('loadpoints') or [] if isinstance(lp, dict)] if aus else []
        weg = [lp for lp in P if lp.get('title') in aus and T.count(lp['title']) == 1]
        if len(weg) == len(P):   # der letzte sichtbare ist aus evcc verschwunden: lieber alle zeigen als keinen
            weg = []
        for lp in st.get('loadpoints') or []:
            if any(lp is x for x in weg):
                lp.update(esAus=True, chargerFeatureIntegratedDevice=True)
                n += 1
            if isinstance(lp, dict) and lp.get('vehicleName') in geraete:
                w = lp.get('chargePower')
                if lp.get('connected') is True:   # ein fest zugeordnetes Fahrzeug kann evcc auch nach dem Abstecken nennen
                    lp['esGeraet'] = {'id': lp['vehicleName'], 'name': geraete[lp['vehicleName']].get('name') or lp['vehicleName'], 'laedt': lp.get('charging') is True,
                                      'w': w if isinstance(w, (int, float)) and not isinstance(w, bool) else None}
                lp.update(connected=False, charging=False, chargePower=0, vehicleName='', vehicleSoc=0, chargeRemainingEnergy=0)
                n += 1
        vs = st.get('vehicles')
        if isinstance(vs, dict) and set(vs) & set(geraete):
            st['vehicles'] = {k: v for k, v in vs.items() if k not in geraete}
            n += 1
        elif isinstance(vs, list) and any(isinstance(v, dict) and v.get('name') in geraete for v in vs):   # aelteres evcc
            st['vehicles'] = [v for v in vs if not (isinstance(v, dict) and v.get('name') in geraete)]
            n += 1
        return json.dumps(d).encode('ascii') if n else roh
    except (ValueError, TypeError, AttributeError, KeyError):
        return roh


def selbsttest():
    import tempfile
    ok, fehl = [0], []

    def ck(b, t):
        ok[0] += bool(b)
        if not b:
            fehl.append(t); print('FEHL', t)
    lp = lambda t, v: {'title': t, 'vehicleName': v, 'connected': True, 'chargePower': 150}
    st = {'loadpoints': [lp('Carport', 'db:1'), lp('Garten', 'db:2'), lp('Leer', '')], 'vehicles': {'db:1': {'title': 'Kombi'}, 'db:2': {'title': 'Roboter'}, 'db:3': {'title': 'Speicher'}}, 'pvPower': 1.5}
    G = {k: {'name': k} for k in ('db:2', 'db:3')}
    for huelle in (lambda x: x, lambda x: {'result': x}):
        roh = json.dumps(huelle(st), indent=1).encode()
        d = json.loads(anwenden(roh, G)); d = d.get('result', d)
        ck([(x['connected'], x['chargePower'], x['vehicleName'], x.get('esGeraet')) for x in d['loadpoints']] == [(True, 150, 'db:1', None), (False, 0, '', {'id': 'db:2', 'name': 'db:2', 'laedt': False, 'w': 150}), (True, 150, '', None)] and list(d['vehicles']) == ['db:1'] and d['pvPower'] == 1.5, 'nur die gewaehlten sind kein Auto, die Nummern der Ladepunkte bleiben')
        ck(anwenden(roh, {}) is roh and anwenden(roh, {'db:9': {}}) is roh, 'ohne Wahl und ohne Treffer dieselben Bytes')
    ck(all(anwenden(x, G) is x for x in (b'', b'x', b'[]', b'{"loadpoints": 3}', b'null', b'{"loadpoints": [{"vehicleName": [1]}]}')), 'eine kaputte Antwort geht unveraendert durch')
    x = json.loads(anwenden(json.dumps({'loadpoints': [dict(lp('Garten', 'db:2'), connected=False)], 'vehicles': [{'name': 'db:1'}, {'name': 'db:2'}]}).encode(), G))
    ck('esGeraet' not in x['loadpoints'][0] and x['loadpoints'][0]['vehicleName'] == '' and x['vehicles'] == [{'name': 'db:1'}], 'abgesteckt haengt dort nichts; Fahrzeuge als Liste')
    ck(json.loads(anwenden(b'{"loadpoints": null, "vehicles": {"db:3": {}}}', G))['vehicles'] == {}, 'ohne Ladepunkte')
    A = {'db:2': {'name': 'Roboter', 'um': 'u', 'von': 'v'}}
    ck(setzen({}, 'db:2', ' Robo\n ter ', True, 'u', 'v')[0]['db:2']['name'] == 'Robo ter' and setzen(A, 'db:2', None, False, 'u', 'v') == ({}, None) and A and setzen(A, 'db:3', '', True, 'u', 'v')[0]['db:3']['name'] == 'db:3', 'setzen und zuruecknehmen, die alte Wahl bleibt unberuehrt')
    ck([setzen({}, x, 'n', True, 'u', 'v')[0] for x in (None, '', ' ', 3, 'x' * 61)] == [None] * 5 and setzen({str(i): {} for i in range(MAX)}, 'neu', 'n', True, 'u', 'v')[0] is None, 'unbrauchbare Kennung, zu viele')
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'g.json'); L = [lesen(p)]
        for x in ('{', '[]', '{"geraete": []}', '{"geraete": {"a": 1, "b": {"name": "B"}}}'):
            with open(p, 'w') as f:
                f.write(x)
            L.append(lesen(p))
        ck(L == [{}, {}, {}, {}, {'b': {'name': 'B'}}], 'Datei fehlt, kaputt, teils brauchbar')
    # LADEPUNKT_WAHL_V1
    roh = json.dumps({'loadpoints': [lp('Hof', 'db:1'), lp('Garten', 'db:2'), dict(lp('WP', ''), chargerFeatureHeating=True), lp('X', ''), lp('X', '')]}).encode()
    aus = lambda *a: [x.get('esAus') is True and x.get('chargerFeatureIntegratedDevice') is True for x in json.loads(anwenden(roh, {}, a))['loadpoints']]
    ck(aus('Garten') == [False, True, False, False, False] and anwenden(roh, {}, ['WP', 'X', 'Neu']) is roh, 'nur der gewaehlte Ladepunkt; nie ein Waermeerzeuger, nie einer von zweien mit gleichem Titel')
    x = json.loads(anwenden(roh, G, ['Garten']))['loadpoints'][1]
    ck(x['esAus'] and x['esGeraet']['w'] == 150 and x['title'] == 'Garten', 'beides zugleich')
    da = [{'titel': 'Hof', 'rolle': True}, {'titel': 'Garten', 'rolle': False}, {'titel': 'X', 'rolle': False}, {'titel': 'X', 'rolle': False}]
    ck(aus('Hof', 'Garten') == [True, True, False, False, False] and anwenden(b'{"loadpoints": [{"title": "Garten"}]}', {}, ['Garten']) == b'{"loadpoints": [{"title": "Garten"}]}', 'verschwindet der letzte andere aus evcc, sind alle wieder da')
    dg = json.dumps({'loadpoints': [lp('Hof', ''), dict(lp('Stab', ''), chargerFeatureIntegratedDevice=True)]}).encode()
    ck(anwenden(dg, {}, ['Stab']) is dg, 'ein echtes Dauergeraet bleibt eines')
    ck('nicht gelesen' in setzen_aus(['A'], [])[1], 'ohne Liste ein ehrlicher Grund')
    ck([setzen_aus(a, da)[0] for a in (['Garten', 'Garten'], [], ['Hof'], ['X'], ['Neu'], None, [3], [''])] == [['Garten'], [], None, None, None, None, None, None], 'was sich abwaehlen laesst')
    ck(setzen_aus(['A', 'B'], [{'titel': 'A', 'rolle': None}, {'titel': 'B', 'rolle': None}])[0] is None and setzen_aus(['A'], [{'titel': 'A', 'rolle': None}, {'titel': 'B', 'rolle': None}])[0] == ['A'], 'einer bleibt')
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'g.json'); L = [lesen_aus(p)]
        for x in ('{', '[]', '{"ladepunkte_aus": 3}', '{"geraete": {}, "ladepunkte_aus": ["A", 3, ""]}'):
            with open(p, 'w') as f:
                f.write(x)
            L.append(lesen_aus(p))
        ck(L == [[], [], [], [], ['A']], 'Ladepunkte: Datei fehlt, kaputt, teils brauchbar')
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, REL); L = []
        for o in ('verteiler', os.path.join('kern', 'grundlast')):
            os.makedirs(os.path.join(t, o))
        with open(p, 'w') as f:
            f.write('{"ladepunkte_aus": ["A", "B"]}')
        for x in ('{', '{"ladepunkte": [{"titel": "A", "rolle": null}]}', '{"ladepunkte": [{"titel": "A", "rolle": true}, {"titel": "B", "rolle": false}]}'):
            with open(os.path.join(t, 'kern', 'grundlast', 'autos.json'), 'w') as f:
                f.write(x)
            L.append(lesen_aus(p))
        ck(L == [['A', 'B'], ['A', 'B'], ['B']], 'der eigene Ladepunkt gilt nie als abgewaehlt, auch wenn die Rolle spaeter wechselt')
        global LADEPUNKT_WAHL
        LADEPUNKT_WAHL = False
        ck(lesen_aus(p) == [], 'Rueckweg Ladepunkte')
        LADEPUNKT_WAHL = True
    global KEIN_AUTO
    KEIN_AUTO = False
    ck(anwenden(b'{"vehicles": {"db:3": {}}}', G) == b'{"vehicles": {"db:3": {}}}', 'Rueckweg')
    KEIN_AUTO = True
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
