#!/usr/bin/env python3
"""evcc_geraete.py -- KEIN_AUTO_V1 (27.12.2026): in evcc sind auch Geraete als Fahrzeug angelegt, die kein Auto sind (Maehroboter, Akkus). Welche das sind, sagt der Nutzer in der
Einrichtung ("Autos"), nie der Name. Der Motor schreibt die Wahl nach <heim>/verteiler/evcc_geraete.json {fassung, geraete: {Kennung in evcc: {name, um, von}}}; das Lesetor wendet sie auf
/api/state an, die einzige Stelle, durch die Plan, Grundlast und Autoliste der App evcc lesen: Das Fahrzeug faellt aus vehicles, und an dem Ladepunkt, an dem es steckt, steckt fuer
die Leser kein Auto; wer dort wirklich haengt, steht in esGeraet {id, name, laedt, w}. Der Ladepunkt selbst bleibt (Nummer, Titel, Zahl), sonst faende der Plan das echte Auto am zweiten nicht mehr.
Was die Rollen auto.w und auto.laedt aus Home Assistant messen, geht hier vorbei: grundlast.py liest darum esGeraet und zieht den Strom des Geraets nicht als Auto ab, die Seite nennt seinen Namen.
Der Plan rechnet nur die laufende Viertelstunde mit dem gemessenen Strom, danach nichts mehr. Steckt dort ein anderes Fahrzeug, ist es ein Auto.
Ohne Wahl bleibt die Antwort Byte fuer Byte dieselbe. evcc selbst aendert die App nicht. Rueckweg: sed -i 's/^KEIN_AUTO = True/KEIN_AUTO = False/' basis/evcc_geraete.py"""
import json
import os
import sys

FASSUNG = 'EVCC_GERAETE_V1'
KEIN_AUTO = True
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


def anwenden(roh, geraete):
    """Antwort von /api/state (bytes) + lesen() -> bytes. Betrifft die Wahl nichts darin oder ist die Antwort unlesbar, dieselben bytes. Wirft nie."""
    if not KEIN_AUTO or not geraete:
        return roh
    try:
        d = json.loads(roh)
        st = d['result'] if isinstance(d.get('result'), dict) else d
        n = 0
        for lp in st.get('loadpoints') or []:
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
    global KEIN_AUTO
    KEIN_AUTO = False
    ck(anwenden(b'{"vehicles": {"db:3": {}}}', G) == b'{"vehicles": {"db:3": {}}}', 'Rueckweg')
    KEIN_AUTO = True
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
