# -*- coding: ascii -*-
"""basis/anzeige.py -- ANZEIGE_MODELL_V4 (27.12.2026, LADEWEG_V1): das Anzeige-Modell ANZEIGE_V1 aus dem Standort, fuer jeden Standort.

V2 DASHBOARD_SCHEMA_V1: die Seite zeigt dasselbe Energieschema, das die Einrichtung versteht. Dazu nennt das Modell (1) NUR_GEZEIGT_V1: die Kaesten, die der
Plan nicht rechnet (Schluessel nur_gezeigt des Standorts: Therme, Kaminofen, Auto am Ladekabel ...), mit ihren Kanten; (2) AKKU_LEISTUNG_V1: hat der Hausakku
keine eigene Leistungs-Rolle, die der Wallbox-Steuerung (akku.w_evcc, > 0 entlaedt) als sein netto_w; (3) FESTPREIS_V1: ohne Rolle preis_jetzt den angegebenen
Preis je kWh. Am Referenzstandort aendert sich nichts davon. V1: Schritt 1. NORM_SEITE_V1: rechnet die App eine Rolle aus anderen Entities aus (normierung des
Standorts: Einheit, Vorzeichen, Summe, laeuft-ab-Schwelle), gibt es deren Entity es_norm_* in Home Assistant nicht. Das Modell nennt der Seite darum unter
normierung {norm_eid: Form + soll (Einheit der Rolle) + text}; sie rechnet dieselbe Regel (panel.js). Ohne solche Rollen fehlt der Schluessel.

Bis hier bildete es nur ein(claude)/anzeige_bilden.py am Pruefstand, und die Integration las die gelieferte Datei anzeige.json: ausserhalb des
Referenzstandorts gab es darum kein Anlagenbild, keinen Zeitstrahl und kein "Anlage aendern". Jetzt gibt es die eine Regel hier: der Motor antwortet damit
auf GET /api/v1/anzeige, der Pruefstand schreibt damit die Datei des Referenzstandorts.

Je Ding id, art, platz, text, klasse (quelle | speicher | wandler | gebaeude | verbraucher | umgebung), seite (strom | waerme | beide) und seine Rollen
(feld -> schluessel, entity_id bzw. entity_ids, anzeige, einheit); die Ableitungen des Katalogs (Gruppe ableitung, feste HA-Vorlagen wie Pufferinhalt, ohne
die, die der Standort in ohne_vorlage nennt) unter ableitungen {schluessel: {...}}, dazu die eigenen Ausgaben EIGEN_ANZEIGE; die md5 von anlage.json und
katalog.json (kein Zeitstempel: gleicher Standort = gleiches Modell). Liest nur. Die Entity kommt immer aus dem Standort, nie aus einem Namen.
Kanten: Strom laeuft ueber den Knoten 'hausnetz': quelle -> hausnetz (Rolle w), netz <-> hausnetz (w, > 0 Bezug), stromspeicher <-> hausnetz,
hausnetz -> waermeerzeuger mit Strom (waermepumpe, heizstab), hausnetz -> verbraucher mit Rolle w. Waerme: KETTEN_KANTEN_V1 -- jeder Erzeuger am Platz zeigt
auf seine Speicher in der Reihenfolge des Plans (Kennwert speicher; ohne ihn das Paar des Verteilers: heizstab -> warmwasser, sonst -> puffer; die
Waermepumpe ohne Puffer -> haus und warmwasser), der Puffer auf haus, nebengebaeude und, wenn sein Kennwert speicher sie nennt, auf weitere Speicher.
Eine Kante entsteht nur, wenn beide Enden am Standort ein Ding haben.
LADEWEG_V1: kann ein Erzeuger das Warmwasser und noch etwas anderes waermen, traegt seine Kante zum Warmwasser die Grenze aus der Einrichtung (bis_c). Danach
geht seine Waerme in das andere Ziel -- dieselbe Regel, nach der der Plan rechnet. Vorher leuchteten beide Linien, sobald der Erzeuger lief.
"""
import hashlib, os

try:
    from . import norm
except ImportError:   # ohne Paket geladen (Pruefstand)
    import norm

VERSION = 'ANZEIGE_MODELL_V4'
EIGEN_ANZEIGE = ('haus.grundlast_kw', 'aus.verteiler', 'aus.waermeplan_48h')   # eigene Ausgaben, die eine Kachel braucht: Grundlast (grosse Zahl der Kachel Verbrauch), der Plan (Attribut warmwasser), das Wetter (Attribut wetter, KOPF_OBEN_V1)
KLASSE = {'quelle': ('quelle', 'strom'), 'stromspeicher': ('speicher', 'strom'), 'verbraucher': ('verbraucher', 'strom'),
          'umgebung': ('umgebung', 'beide')}
WAERME_PLATZ = {'puffer': ('speicher', 'waerme'), 'warmwasser': ('speicher', 'waerme'), 'haus': ('gebaeude', 'waerme'),
                'nebengebaeude': ('gebaeude', 'waerme'), 'waermepumpe': ('wandler', 'beide'), 'heizstab': ('wandler', 'beide'),
                'holzkessel': ('wandler', 'waerme'), 'solarthermie': ('quelle', 'waerme')}
STROM_DIREKT = 'Strom direkt'   # wie hausbild.ANDERE
KESSEL_PLATZ, KESSEL_KASTEN = 'heizkessel', 'andere'   # KESSEL_V1: der Platz fuer Gas, Oel, Pellets, Fernwaerme und sein Kasten im Hausbild
WAERME_PAAR = (('waermepumpe', 'puffer'), ('heizstab', 'warmwasser'), ('holzkessel', 'puffer'), ('solarthermie', 'puffer'))   # wie WAERME_KERN_PAAR des Verteilers
AB_PUFFER = ('haus', 'nebengebaeude')
WW_VOLL_C, WW_SOLAR_C, WW_HOLZ_C, WW_ABSTAND_K, PUFFER_MAX_C, WW_MIN_C, WW_LUECKE_K, WW_DUSCH_C = 52.0, 60.0, 70.0, 5.0, 80.0, 45.0, 5.0, 40.0   # LADEWEG_V1: die Vorgaben des Plans, wo die Einrichtung nichts sagt; energiewege_gate vergleicht sie mit ihm
BWWP_WORT, BWWP_OFFEN = 'noch einrichten', 'Die App schaltet sie erst, wenn sie in der Einrichtung als Ger\u00e4t angelegt ist'   # BWWP_DA_V1
WW_VORLAGEN = ('ww_waermepumpe', 'elektroboiler')   # WW_KACHEL_V1: Geraete, deren Warmwasser die App plant
GEZEIGT_KLASSE = ('quelle', 'wandler', 'speicher', 'verbraucher')
GEZEIGT_ZIEL = {'haus': 'Wohnhaus', 'warmwasser': 'Warmwasser', 'puffer': 'Pufferspeicher', 'nebengebaeude': 'Nebengeb\u00e4ude'}
AKKU_LEISTUNG = 'akku.w_evcc'   # AKKU_LEISTUNG_V1


def _md5(p):
    with open(p, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def _kette(kw):
    """Der Kennwert speicher -> [id, ...] in Reihenfolge oder None (keiner)."""
    s = kw.get('speicher')
    return [x.strip() for x in s.split(',') if x.strip()] if isinstance(s, str) and s.strip() else None


def waerme_kanten(D):
    """KETTEN_KANTEN_V1: die Dinge des Standorts -> [(von, nach)] der Waerme, je Paar einmal, in fester Reihenfolge. Rein."""
    da = {d['platz']: d for d in D if isinstance(d.get('platz'), str) and d.get('id')}
    ids = {d.get('id') for d in D}
    out = []

    def kante(a, b):
        if b in ids and (a, b) not in out:
            out.append((a, b))
    for p, paar in WAERME_PAAR:
        if p not in da:
            continue
        ziele = _kette(da[p].get('kennwerte') or {})
        if ziele is None:
            ziele = [da[x]['id'] for x in (('haus', 'warmwasser') if p == 'waermepumpe' and 'puffer' not in da else (paar,)) if x in da]
        for z in ziele:
            kante(da[p]['id'], z)
    if 'puffer' in da:
        for x in AB_PUFFER:
            if x in da:
                kante(da['puffer']['id'], da[x]['id'])
        for z in _kette(da['puffer'].get('kennwerte') or {}) or ():
            kante(da['puffer']['id'], z)
    return out


def ladewege(D, dinge, kanten):
    """LADEWEG_V1: jede Kante zum Warmwasser, deren Erzeuger noch ein zweites Ziel hat, bekommt bis_c (so warm macht er es hoechstens). Holz und Sonne: dazu ohne_ww: ob
    es nach der Annahme des Plans auch ohne Messwert ins Warmwasser geht. Wer nach Solltemperatur laedt: dazu ab_c (erst darunter laedt er nach). Die Werte stehen nur in der Einrichtung; ohne Angabe
    gilt die Vorgabe des Plans (ww_kern und ww_direkt_an des Verteilers). Aendert kanten."""
    zahl = lambda x: float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    kw = {d.get('id'): d.get('kennwerte') or {} for d in D}
    ist = {x['id']: x['platz'] or x['id'].replace('gezeigt_', '') for x in dinge}   # ein nur gezeigter Kasten hat keinen Platz, seine id nennt ihn
    W = [k for k in kanten if k['seite'] == 'waerme' and ist.get(k['nach']) == 'warmwasser' and ist.get(k['von']) != 'puffer']
    for k in W:
        if not any(x['von'] == k['von'] and x['seite'] == 'waerme' and x['nach'] != k['nach'] for x in kanten):
            continue
        p, w = ist.get(k['von']), kw.get(k['nach'], {})
        if p in ('solarthermie', 'holzkessel'):
            eigen, bis = zahl(w.get('max_c')), zahl(kw.get(k['von'], {}).get('ww_bis_c')) if p == 'solarthermie' else None
            pu = next((zahl(x.get('max_c')) for i, x in kw.items() if ist.get(i) == 'puffer'), None)
            holz = max(WW_VOLL_C, min(WW_HOLZ_C, (PUFFER_MAX_C if pu is None else pu) - WW_ABSTAND_K)) if any(ist.get(x['von']) == 'holzkessel' for x in W) else WW_VOLL_C
            ohne = holz if eigen is None else eigen   # solange niemand misst
            mit = max(ohne, WW_SOLAR_C) if p == 'solarthermie' and eigen is None else ohne
            ohne, mit = (x if bis is None else min(x, bis) for x in (ohne, mit))
            k.update(bis_c=mit, ohne_ww=WW_VOLL_C < ohne)
        else:
            soll, mi = zahl(w.get('soll_c')), zahl(w.get('min_c'))
            soll = WW_VOLL_C if soll is None else soll
            k.update(bis_c=soll, ab_c=min(WW_MIN_C if mi is None else mi, max(soll - WW_LUECKE_K, min(WW_DUSCH_C + 1.0, soll - 4.0))))


def gezeigt(A, ids, je_platz=None):
    """NUR_GEZEIGT_V1: die Kaesten ohne Plan -> (dinge, kanten). Jeder Eintrag {id, name, nach, grund, haelt, klasse, strom}; ohne klasse und strom gilt: wer
    etwas heizt, ist ein Wandler, wer nichts heizt, ein Verbraucher am Hausnetz. Heizt etwas ein Ziel, das der Standort nicht plant (die Therme das Haus),
    steht das Ziel als eigener Kasten gezeigt_<platz> da -- sonst hinge die Therme ohne Linie in der Luft. Ein unbrauchbarer Eintrag faellt weg, nie das
    ganze Modell. Eintrag mit von = [Kasten im Plan]: diese heizen in Wirklichkeit ihn (ein Heizwasser-Behaelter ohne Fuehler; der Plan rechnet die Waermepumpe
    dann direkt ins Haus) -> dritte Rueckgabe umweg = {(von, ziel)}: die gerade Linie im Plan, die das Bild durch den Weg ueber den Kasten ersetzt. je_platz:
    Platz -> id des Dings (von und nach nennen den Platz, das Ding darf anders heissen)."""
    f = getattr(A, 'nur_gezeigt', None)
    try:
        L = f() if callable(f) else None
    except Exception:   # noqa: BLE001 -- ohne die Liste zeigt die Seite, was der Plan rechnet
        L = None
    L = [x for x in L if isinstance(x, dict) and isinstance(x.get('id'), str) and x['id']] if isinstance(L, (list, tuple)) else []
    dinge, kanten, umweg, je = [], [], set(), je_platz or {}
    if 'bwwp' not in je and not any(x['id'] == 'bwwp' for x in L) and any(isinstance(x.get('von'), (list, tuple)) and 'bwwp' in x['von'] for x in L):   # BWWP_DA_V1: die App soll sie schalten, das Geraet fehlt noch
        ziele = [x['id'] for x in L if isinstance(x.get('von'), (list, tuple)) and 'bwwp' in x['von']]
        L.append({'id': 'bwwp', 'name': 'Warmwasser-W\u00e4rmepumpe', 'nach': ziele, 'grund': BWWP_OFFEN, 'klasse': 'wandler', 'strom': True, 'wort': BWWP_WORT})
    for p in ('heizstab', 'bwwp'):   # WARMWASSER_PLAN_V1: den Elektroboiler und die Warmwasser-Waermepumpe (WW_STROM_V1) schaltet die App als eigenes Geraet; der Kasten aus der Einrichtung stuende sonst doppelt da und hiesse "steuert die App nicht"
        w_ = next((x for x in L if x['id'] == p and x.get('nach') in (['warmwasser'], ('warmwasser',))), None) if je.get(p) in ids and (p == 'heizstab' or 'warmwasser' in je or any(x['id'] == 'warmwasser' for x in L)) else None
        L = [dict(x, von=[*(x.get('von') or ()), p], grund=None) if w_ and x['id'] == 'warmwasser' else x for x in L if x is not w_]
    kessel = je.get(KESSEL_PLATZ)   # KESSEL_V1: der Heizkessel steht als Teil des Hauses da -- der Kasten aus der Einrichtung gibt ihm nur Namen und Linien
    alle = set(ids) | {x['id'] for x in L}
    ziel = lambda z: z if z in alle else je.get(z) or (GEZEIGT_ZIEL.get(z) and 'gezeigt_' + z)
    for z in GEZEIGT_ZIEL:
        if z not in alle and z not in je and any(z in x['nach'] for x in L if isinstance(x.get('nach'), (list, tuple))):
            dinge.append({'id': 'gezeigt_' + z, 'art': 'gezeigt', 'platz': None, 'text': GEZEIGT_ZIEL[z], 'name': GEZEIGT_ZIEL[z], 'klasse': 'speicher', 'seite': 'waerme',
                          'rollen': {}, 'grund': None})
    for x in L:
        i = x['id']
        if i == KESSEL_KASTEN and kessel:
            kanten += [{'von': kessel, 'nach': z, 'seite': 'waerme', 'feld': None, 'beide_richtungen': False} for z in (ziel(z) for z in x.get('nach') or () if isinstance(z, str)) if z]
            if STROM_DIREKT not in str(x.get('name')).split(' + '):
                continue
            x = dict(x, name=STROM_DIREKT, nach=['haus'])   # Infrarot, Nachtspeicher: kein Teil des Kessels
        if i in ids or any(d['id'] == i for d in dinge):
            continue
        nach = [ziel(z) for z in (x.get('nach') or []) if isinstance(z, str) and z != i and ziel(z)] if isinstance(x.get('nach'), (list, tuple)) else []
        kl = x['klasse'] if isinstance(x.get('klasse'), str) and x['klasse'] in GEZEIGT_KLASSE else 'wandler' if nach else 'verbraucher'
        strom = x['strom'] if isinstance(x.get('strom'), bool) else not nach
        name = x.get('name') if isinstance(x.get('name'), str) and x['name'].strip() else i
        dinge.append({'id': i, 'art': 'gezeigt', 'platz': None, 'text': name, 'name': name, 'klasse': kl,
                      'seite': 'strom' if kl == 'verbraucher' or (strom and not nach and kl in ('quelle', 'speicher')) else 'beide' if strom else 'waerme',
                      'rollen': {}, 'grund': x.get('grund') if isinstance(x.get('grund'), str) else None, **({'wort': x['wort']} if x.get('wort') == BWWP_WORT else {})})
        if strom:
            a, b = (i, 'hausnetz') if kl == 'quelle' else ('hausnetz', i)
            kanten.append({'von': a, 'nach': b, 'seite': 'strom', 'feld': None, 'beide_richtungen': False})
        kanten += [{'von': i, 'nach': z, 'seite': 'waerme', 'feld': None, 'beide_richtungen': False} for z in nach]
        for v in (x['von'] if isinstance(x.get('von'), (list, tuple)) else ()):
            v = v if v in ids else je.get(v) if isinstance(v, str) else None
            if v and v != i:
                kanten.append({'von': v, 'nach': i, 'seite': 'waerme', 'feld': None, 'beide_richtungen': False}); umweg |= {(v, z) for z in nach}
    return dinge, kanten, umweg


def ww_eigen(D, dinge, kanten):
    """WW_KACHEL_V1 (27.12.2026): das Warmwasser, das ein Geraet der App waermt (Warmwasser-Waermepumpe, Elektroboiler), stand als "steuert die App nicht" da. Sein Kasten
    bekommt den Fuehler des Geraets als Rolle c und unter geraet dessen id (die Seite holt sich daran den Plan). Er traegt die Leistung des Geraets und seine Linie
    zum Hausnetz. Waermt ihn sonst niemand, steht er beim Strom, sonst bleibt er bei der Waerme (WW_STROM_V1). Aendert dinge und kanten."""
    x = next((x for x in dinge if x['art'] == 'gezeigt' and x['id'] in ('warmwasser', 'gezeigt_warmwasser')), None)
    G = {d.get('id'): d for d in D if isinstance(d.get('geraet'), dict) and d['geraet'].get('vorlage') in WW_VORLAGEN}
    zu = [k['von'] for k in kanten if x and k['seite'] == 'waerme' and k['nach'] == x['id']]
    L = [G[v] for v in zu if v in G]
    if not L:   # WW_STROM_V1: den Speicher plant die App als Teil der Heizung (Waermepumpe oder Holz laedt ihn auch); er bekommt nur Leistung und Linie dazu
        x = next((x for x in dinge if x['platz'] == 'warmwasser'), None) if x is None else None
        return ww_strom(G.values(), x, dinge, kanten) if x else None

    def fuehler(d):
        zi, wa = (d['geraet'].get(k) if isinstance(d['geraet'].get(k), dict) else {} for k in ('ziel', 'wasser'))
        fu = [e for f in (zi.get('fuehler') if isinstance(zi.get('fuehler'), list) else ()) if isinstance(f, dict) for e in (f.get('entities') if isinstance(f.get('entities'), list) else ())]
        fu = [e.get('entity') if isinstance(e, dict) else e for e in fu + [wa.get('fuehler')]]
        return next((e for e in fu if isinstance(e, str) and e), None)
    d = next((d for d in L if fuehler(d)), L[0])   # zwei Geraete an einem Speicher: die Temperatur nennt das mit Fuehler, die Leistung ist ihre Summe
    c = fuehler(d)
    x['geraet'] = d['id']
    if c:
        x['rollen'] = dict(x['rollen'], c={'schluessel': None, 'anzeige': 'Temperatur', 'einheit': '\u00b0C', 'entity_id': c})
    if all(v in G and not G[v].get('platz') for v in zu):   # sonst waermt ihn auch ein Kasten des Bilds
        x.update(klasse='verbraucher', seite='strom')
    ww_strom(G.values(), x, dinge, kanten)


def ww_strom(G, x, dinge, kanten):
    """WW_STROM_V1 (30.12.2026, zweites Haus: die Waermepumpe zog 566 W, die Kachel Warmwasser wusste nichts davon): der Kasten x bekommt als Rolle w den Strom der Warmwassergeraete G
    (derselbe Zaehler wie im Verlauf) und die Linie zum Hausnetz. Wer am Bild eine eigene Kachel hat (Platz heizstab) oder dessen Zaehler schon eine andere fuehrt (beide Waermepumpen
    an einem), bleibt weg, sonst zaehlte er doppelt. Misst eins der uebrigen nicht, steht keine Leistung da: nie eine halbe Summe. Aendert x und kanten."""
    M = {y['id']: (y.get('strom') or {}).get('entity_ids') for y in dinge}
    W = [M.get(d['id']) or (d.get('rollen') or {}).get('w') for d in G if not d.get('platz')]
    da = {e for y in dinge if y.get('platz') for f, r in y['rollen'].items() if f in ('w', 'el_w', 'el_phasen_w') for e in r.get('entity_ids') or [r.get('entity_id')]}
    W = [w for w in ([w] if isinstance(w, str) and w else w or [] for w in W) if not da & set(w)]
    E = sorted({e for w in W for e in w}) if all(W) else []   # zwei Geraete an einem Zaehler: nur einmal
    if E:
        x['rollen'] = dict(x['rollen'], w=dict({'schluessel': None, 'anzeige': 'Leistung', 'einheit': 'W'}, **({'entity_id': E[0]} if len(E) == 1 else {'entity_ids': E, 'betrag': True})))   # betrag: Phasen, eine vielleicht verkehrt herum
    if E or x['seite'] == 'strom':
        kanten.append({'von': 'hausnetz', 'nach': x['id'], 'seite': 'strom', 'feld': 'w' if E else None, 'beide_richtungen': False})


def kasten_name(A):
    """KESSEL_V1: wie die Einrichtung den Heizkessel nennt, oder None."""
    try:
        L = A.nur_gezeigt()
    except Exception:   # noqa: BLE001 -- wie gezeigt(): ohne die Liste gilt der Name aus dem Katalog
        return None
    n = next((x.get('name') for x in L or () if isinstance(x, dict) and x.get('id') == KESSEL_KASTEN), None)
    return ' + '.join(t for t in n.split(' + ') if t != STROM_DIREKT) or None if isinstance(n, str) and n.strip() else None


def _formen(A):
    f = getattr(A, 'normierung', None)
    try:
        return f() if callable(f) else {}
    except Exception:   # noqa: BLE001 -- eine kaputte Normierung meldet pruefe(); das Bild bleibt
        return {}


def normformen(A, E, dinge, ableitungen):
    """NORM_SEITE_V1: -> {norm_eid: Form + soll + text} fuer jede umgerechnete Rolle, die das Modell nennt. Zaehler je Tag und Reihen (Preis, Prognose) rechnet nur die App."""
    N = _formen(A)
    wo = {r['entity_id']: r for x in dinge for r in x['rollen'].values() if r.get('entity_id')}
    wo.update({x: r for d in dinge for r in d['rollen'].values() for x in r.get('entity_ids') or ()})   # LISTE_NORM_V1: Stromaufnahme der Waermepumpe in kW
    wo.update({r['entity_id']: r for r in ableitungen.values()})
    out = {}
    for k, form in sorted(N.items()):
        e = E.get(k) or {}
        eid = norm.norm_eid(k, e)
        if eid in wo and not form.get('zaehler') and not form.get('reihe'):
            out[eid] = dict(form, soll=norm.einheit(e.get('einheit')), text=e.get('anzeige') or e.get('text') or k)
    return out


PV_AKKU_UNKLAR = 'Wechselrichter in einem Haus mit Akku'   # wie basis/pv_schnee.gruppen: die Frage nach dem Hausakku ist noch offen
PV_GRUND = {'in diesem Messwert steckt der Hausakku': 'Im Messwert steckt der Hausakku. Trag f\u00fcr diese Fl\u00e4che die Leistung der Moduleing\u00e4nge ein.',
            'der Hausakku haengt nur an einem Wechselrichter': 'Der Hausakku ist bei mehreren Wechselrichtern angegeben. Er h\u00e4ngt nur an einem.',
            'Laden und Entladen des Hausakkus misst niemand': 'Im Messwert steckt der Hausakku, und f\u00fcr Laden und Entladen des Akkus fehlt der Messwert.'}


PV_AKKU_NICHT = 'In der Einrichtung steht, dass der Hausakku in diesem Messwert steckt. Die Messung zeigt das Gegenteil, darum rechnet die App ihn nicht hinein. W\u00e4hle dort am Wechselrichter \u201eNein\u201c.'   # AKKU_PRUEF_V1
PV_FALSCH = {'akku': 'Dieser Messwert und der Hausakku passen nicht zusammen. Pr\u00fcf in der Einrichtung am Wechselrichter die Frage, ob der Hausakku in diesem Messwert steckt. Stimmt die Antwort, pr\u00fcf die Gr\u00f6\u00dfe in kWp.',
             'nachts': 'Dieser Messwert zeigt auch nachts Leistung. Von den Modulen kommt sie nicht, vielleicht steckt ein Akku darin. Pr\u00fcf in der Einrichtung, ob es der richtige ist.',
             'zuviel': 'Dieser Messwert zeigt mehr, als Module dieser Gr\u00f6\u00dfe liefern k\u00f6nnen. Pr\u00fcf in der Einrichtung den Messwert und die Gr\u00f6\u00dfe in kWp.'}   # MESS_SAGEN_V1


def pv_flaechen(D, kw, befund=None):
    """PV_FLAECHEN_ZEIGEN_V1 (27.12.2026): die eingerichteten Modulflaechen fuer Kachel und Fenster, in der Reihenfolge der Einrichtung. Was zusammen gemessen wird, steht als
    eine Zeile da (dieselbe Regel wie beim Schnee: basis/pv_schnee.gruppen). -> [{'nr': [1], 'namen': {'dach1_name': ...}, 'kwp', 'ids': [Entity], dazu 'akku': [Laden, Entladen]
    = aus dem Ausgang eines Hybrid-Wechselrichters herauszurechnen, 'grund' = warum der Messwert hier nichts sagt, 'offen': True = ob der Hausakku mitgemessen wird, ist nicht
    angegeben, 'wr' = {'nr', 'wrN_name'} ihr Wechselrichter}]. Die Namen heissen wie die Kennwerte: so macht sie auch hier das Protokoll unkenntlich (basis/weitergabe.py). Ohne Flaechen: [].
    befund (AKKU_PRUEF_V1, motor._pv_befund): wo die Messung den Hausakku am Ausgang widerlegt, wird er nicht hineingerechnet; 'hinweis' = was an diesem Messwert nicht stimmt."""
    try:
        from . import pv_ersatz, pv_schnee
    except ImportError:
        import pv_ersatz, pv_schnee
    kw = kw if isinstance(kw, dict) else {}
    kwp = {n: pv_ersatz._zahl(kw.get('dach%d_kwp' % n)) for n in range(1, pv_ersatz.DAECHER + 1)}
    kwp = {n: v for n, v in kwp.items() if v and 0 < v <= 1000}   # auch ohne Neigung oder Richtung: gemessen wird sie trotzdem
    F = [{'nr': n} for n in kwp]
    ak = next((d for d in D if d.get('platz') == 'hausakku'), None)
    zwei = [(ak.get('rollen') or {}).get(f) for f in ('lade_w', 'entlade_w')] if ak else []
    akku = False if ak is None else tuple(zwei) if all(isinstance(x, str) and x for x in zwei) else True
    b = befund if isinstance(befund, dict) else {}
    kw0, kw = kw, pv_schnee.wirksam(kw, b.get('akku_nicht') or [])
    G = pv_schnee.gruppen(kw, F, akku)
    da = {n for g in G for n in g['flaechen']}
    G = G + [{'flaechen': [n], 'sensoren': [], 'art': 'flaeche'} for n in kwp if n not in da]
    out = []
    for g in sorted(G, key=lambda g: min(g['flaechen'])):
        nr = sorted(g['flaechen'])
        namen = {'dach%d_name' % n: kw.get('dach%d_name' % n) for n in nr}
        if g['art'] == 'wr':
            w = kw.get('dach%d_wr' % nr[0])
            namen['wr%d_name' % int(w)] = kw.get('wr%d_name' % int(w))
        z = {'nr': nr, 'namen': {k: ' '.join(v.split()) for k, v in namen.items() if isinstance(v, str) and v.strip()}, 'kwp': round(sum(kwp[n] for n in nr), 3), 'ids': list(g['sensoren'])}
        wr = {int(pv_ersatz._zahl(kw.get('dach%d_wr' % n)) or 0) for n in nr}
        if len(wr) == 1 and min(wr) > 0:   # PV_EINE_KACHEL_V1: welcher Wechselrichter, damit er im Anordnen seine eigene Kachel bekommen kann
            w, name = min(wr), kw.get('wr%d_name' % min(wr))
            z['wr'] = {'nr': w, **({'wr%d_name' % w: ' '.join(name.split())} if isinstance(name, str) and name.strip() else {})}
        if g.get('grund') == PV_AKKU_UNKLAR:
            z['offen'] = True
        elif g.get('grund'):
            z['grund'] = PV_GRUND.get(g['grund'], 'Der Messwert passt nicht zu dieser Fl\u00e4che.')
        elif g.get('akku'):
            z['akku'] = list(g['akku'])
        art = next((x.get('art') for x in b.get('falsch') or [] if isinstance(x, dict) and sorted(x.get('flaechen') or []) == nr), None)
        if any(kw0.get('wr%d_akku' % w) != kw.get('wr%d_akku' % w) and set(g['sensoren']) & {e.strip() for e in str(kw.get('wr%d_mess' % w) or '').split(',')} for w in range(1, 7)):
            z['hinweis'] = PV_AKKU_NICHT
        elif art in PV_FALSCH and g['sensoren'] and not z.get('grund'):
            z['hinweis'] = PV_FALSCH[art]
        out.append(z)
    return out


STROM_EIGEN = ('waermepumpe', 'auto', 'hausakku', 'zusatzakku')   # haben im Verlauf ihre eigene Lage oder sind kein Verbrauch
STROM_VORLAGE = {'ww_waermepumpe': 'wwstrom', 'elektroboiler': 'wwstrom', 'ww_legionellen': 'wwstrom', 'heizkoerper_elektrisch': 'heizstrom', 'nachtspeicher': 'heizstrom', 'stromheizung_raum': 'heizstrom',
                 'stromheizung_thermostat': 'heizstrom', 'heizstab_ww': 'heizstab', 'heizstab_stufenlos': 'heizstab', 'heizstab_freigabe': 'heizstab'}   # was die Vorlage schon sagt; heizstab_ww sitzt auch im Puffer


def sache_von(g, d):
    """FARBEN_V1: was ein Geraet der App ist -> 'wwstrom' | 'heizstrom' | 'heizstab' | 'geraete'; danach richtet sich seine Farbe auf der Seite, auch ohne Zaehler."""
    return 'wwstrom' if isinstance(g.get('wasser'), dict) else 'heizstrom' if isinstance(g.get('waerme'), dict) else 'heizstab' if d.get('platz') == 'heizstab' else STROM_VORLAGE.get(g.get('vorlage'), 'geraete')


def strom_von(A, d):
    """STROM_WAERME_V1 (29.12.2026, Echtfall zweites Haus): ein Geraet, das die App plant (Block geraet), nennt seinen Zaehler in leistung.messung, nicht als Rolle w -- im Verlauf blieb sein Strom darum im
    Haushalt. -> {'in': 'wwstrom' | 'heizstrom' | 'heizstab' | 'geraete', 'entity_ids': [...], 'einheit': None, 'name'} oder None ohne Zaehler. Eingeteilt nach Block wasser oder waerme (wie die Reihen ww_strom
    und heiz_strom des Verteilers), sonst nach der Vorlage. Ein Boiler am Platz heizstab ist Warmwasser, wie im Plan."""
    g = d.get('geraet')
    if not isinstance(g, dict) or d.get('platz') in STROM_EIGEN:
        return None
    try:
        g = A.geraet(d.get('id')) or g
    except Exception:   # noqa: BLE001 -- ein Geraet mit Befund: was der Standort sagt
        pass
    R = d.get('rollen') or {}
    m = R.get('w') or R.get('el_w') or (g.get('leistung') or {}).get('messung')   # die Rolle zuerst: zeigt die Messung des Geraets auf einen anderen Sensor derselben Leistung, zaehlte es sonst doppelt
    L = [x for x in (m if isinstance(m, list) else [m]) if isinstance(x, str) and '.' in x]
    if not L:
        return None
    return {'in': sache_von(g, d), 'entity_ids': L, 'einheit': None, 'name': g.get('name') or str(d.get('id'))}   # name: so nennt es der Grundlast-Rechner in abzug_je (basis/warmwasser.py, stromheizung.py)


def preis_zeiten(A):
    """PREIS_JETZT_V1: wechselt der Preis nach der Uhr (Tag- und Nachtpreis, Netzentgelt nach Zeiten)? Dann ist der eingetragene Preis nicht "der" Preis, die Seite nimmt den von jetzt aus dem Plan."""
    return any(x.get('reihe') == 'preis' and x.get('zonen') for x in _formen(A).values())


def bilden(A, pv_befund=None):
    """basis.anlage (der heutige Standort) -> das Modell ANZEIGE_V1."""
    K = A.katalog()
    E = K.get('eintraege') or {}
    je_feld = {}
    for k, e in E.items():
        if e.get('gruppe') == 'rolle' and isinstance(e.get('platz'), str) and isinstance(e.get('feld'), str):
            je_feld.setdefault((e.get('art'), e['platz'], e['feld']), k)
    D = list(A.dinge())
    dinge = []
    for d in D:
        art, platz = d.get('art'), d.get('platz')
        if art in ('waermeerzeuger', 'waermespeicher'):
            kl, seite = WAERME_PLATZ.get(platz, ('speicher' if art == 'waermespeicher' else 'wandler', 'waerme'))
        else:
            kl, seite = ('wandler', 'waerme') if platz == KESSEL_PLATZ else KLASSE.get(art, ('verbraucher', 'strom'))
        rollen = {}
        for feld, wert in sorted((d.get('rollen') or {}).items()):
            k = je_feld.get((art, platz, feld))
            e = E.get(k) or {}
            r = {'schluessel': k, 'anzeige': e.get('anzeige') or e.get('text'), 'einheit': e.get('einheit') or ('W' if art == 'verbraucher' and feld == 'w' else None)}   # MESSUNG_KW_V1: auch ohne Platz -- danach rechnet das Bild einen Zaehler in kW um
            if isinstance(wert, list):
                r['entity_ids'] = [w for w in wert if isinstance(w, str)]
            elif isinstance(wert, str):
                r['entity_id'] = wert
            else:
                continue
            rollen[feld] = r
        kw = d.get('kennwerte') or {}
        dinge.append({'id': d.get('id'), 'art': art, 'platz': platz, 'text': (K.get('plaetze') or {}).get(platz, {}).get('text') or kw.get('name') or d.get('text') or d.get('id'),   # NAME_TEXT_V1
                      'name': kw.get('name'), 'klasse': kl, 'seite': seite, 'rollen': rollen})
    for x, d in zip(dinge, D):   # STROM_WAERME_V1
        try:
            s = strom_von(A, d)
        except Exception:   # noqa: BLE001 -- ein Geraet mit kaputten Angaben nimmt nicht die ganze Anzeige mit
            s = None
        if s:
            x['strom'] = s
        else:   # FARBEN_V1: ohne Zaehler, nur fuer die Farbe
            try:
                if isinstance(d.get('geraet'), dict) and d.get('platz') not in STROM_EIGEN:
                    x['sache'] = sache_von(d['geraet'], d)
            except (TypeError, AttributeError):
                pass
    for x, d in zip(dinge, D):   # KESSEL_V1: mit den Volllaststunden rechnet das Fenster daraus die Waerme
        kw = (d.get('kennwerte') or {}).get('leistung_kw')
        if isinstance(kw, (int, float)) and not isinstance(kw, bool) and kw > 0:
            x['leistung_kw'] = kw
        if x['platz'] == KESSEL_PLATZ:
            x.update({k: w for k, w in (d.get('kennwerte') or {}).items() if k in ('kwh_je_m3', 'preis_ct_kwh') and isinstance(w, (int, float)) and not isinstance(w, bool) and w > 0})
    akku = next((x for x in dinge if x['platz'] == 'hausakku'), None)   # AKKU_LEISTUNG_V1
    if akku and 'netto_w' not in akku['rollen'] and not {'lade_w', 'entlade_w'} <= set(akku['rollen']):   # nur eine Richtung gemessen: die andere fehlte
        r = next((r for x in dinge for r in x['rollen'].values() if r.get('schluessel') == AKKU_LEISTUNG and r.get('entity_id')), None)
        if r:
            akku['rollen']['netto_w'] = dict(r, ableitung=True)
    for x, d in zip(dinge, D):   # FESTPREIS_V1
        if x['platz'] == 'netz' and 'preis_jetzt' not in x['rollen']:
            ct = (d.get('kennwerte') or {}).get('bezug_ct_kwh')
            if isinstance(ct, (int, float)) and not isinstance(ct, bool) and ct > 0 and not preis_zeiten(A):
                x['festpreis_ct'] = ct
    for x, d in zip(dinge, D):   # PV_FLAECHEN_ZEIGEN_V1
        if x['platz'] == 'pv':
            try:
                fl = pv_flaechen(D, d.get('kennwerte'), pv_befund)
            except Exception:   # noqa: BLE001 -- eine unbrauchbare Angabe nimmt die Flaechen weg, nie das Bild
                fl = []
            if fl:
                x['flaechen'] = fl
    kanten = []
    for x in dinge:
        if not x['platz']:
            continue
        if x['art'] == 'quelle' and 'w' in x['rollen']:
            kanten.append({'von': x['id'], 'nach': 'hausnetz', 'seite': 'strom', 'feld': 'w', 'beide_richtungen': x['platz'] == 'netz'})
        elif x['art'] == 'stromspeicher':
            kanten.append({'von': x['id'], 'nach': 'hausnetz', 'seite': 'strom', 'feld': None, 'beide_richtungen': True})
        elif x['art'] == 'verbraucher' and 'w' in x['rollen']:
            kanten.append({'von': 'hausnetz', 'nach': x['id'], 'seite': 'strom', 'feld': 'w', 'beide_richtungen': False})
        elif x['platz'] in ('waermepumpe', 'heizstab'):
            kanten.append({'von': 'hausnetz', 'nach': x['id'], 'seite': 'strom', 'feld': None, 'beide_richtungen': False})
    for a, b in waerme_kanten(D):
        kanten.append({'von': a, 'nach': b, 'seite': 'waerme', 'feld': None, 'beide_richtungen': False})
    je = {x['platz']: x['id'] for x in dinge if x['platz']}
    je.update({'bwwp': d.get('id') for d in D if 'bwwp' not in je and isinstance(d.get('geraet'), dict) and d['geraet'].get('vorlage') == 'ww_waermepumpe'})   # sie ist ein Geraet und traegt den Namen, den der Mensch ihr gab
    je.update({'heizstab': d.get('id') for d in D if 'heizstab' not in je and isinstance(d.get('geraet'), dict) and d['geraet'].get('vorlage') == 'elektroboiler'})
    gd, gk, um = gezeigt(A, {x['id'] for x in dinge}, je)   # NUR_GEZEIGT_V1
    for x in dinge:   # KESSEL_V1: 'Gas- oder Oelheizung' statt 'Heizkessel oder Fernwaerme', wie die Einrichtung ihn nennt
        if x['platz'] == KESSEL_PLATZ and not x['name']:
            x['text'] = kasten_name(A) or x['text']
    dinge, kanten = dinge + gd, [k for k in kanten if k['seite'] != 'waerme' or (k['von'], k['nach']) not in um] + gk
    ww_eigen(D, dinge, kanten)   # WW_KACHEL_V1
    ladewege(D, dinge, kanten)   # LADEWEG_V1
    try:
        ohne = set(A.ohne_vorlage() or ())
    except Exception:   # noqa: BLE001 -- ohne die Angabe gelten alle Vorlagen
        ohne = set()
    ableitungen = {k: {'schluessel': k, 'entity_id': e['eid'], 'anzeige': e.get('anzeige') or e.get('text'), 'einheit': e.get('einheit')}
                   for k, e in sorted(E.items()) if e.get('gruppe') == 'ableitung' and isinstance(e.get('eid'), str) and k not in ohne}
    for k in EIGEN_ANZEIGE:
        e = E.get(k)
        if isinstance(e, dict) and isinstance(e.get('eid'), str):
            ableitungen[k] = {'schluessel': k, 'entity_id': e['eid'], 'anzeige': e.get('anzeige') or e.get('text'), 'einheit': e.get('einheit'), 'eigen': True}
    for x in dinge:   # eine Ableitung, die einem Ding seinen Zustand gibt, haengt zusaetzlich am Ding (Holz brennt: HA-Vorlage statt Schwelle)
        if x['platz'] == 'holzkessel' and 'holz.brennt' in ableitungen:   # die Vorlage geht auch vor einem Zustand, den der Kessel meldet (KESSEL_V1): eine Wahrheit
            r_ = x['rollen'].get('brennt') or {}
            x['rollen']['brennt'] = dict(ableitungen['holz.brennt'], ableitung=True, **({'zugeordnet': r_} if r_ else {}))   # zugeordnet: was der Mensch gewaehlt hat, sonst verloere es "Neu konfigurieren"
    o = A.ordner()
    nf = normformen(A, E, dinge, ableitungen)
    return {**({'normierung': nf} if nf else {}), 'version': 'ANZEIGE_V1', 'erzeugt': VERSION, 'standort_md5': _md5(os.path.join(o, 'anlage.json')), 'katalog_md5': _md5(os.path.join(o, 'katalog.json')),
            'katalog_version': K.get('version'), 'dinge': dinge, 'kanten': kanten, 'ableitungen': ableitungen}
