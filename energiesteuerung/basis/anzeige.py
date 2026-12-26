# -*- coding: ascii -*-
"""basis/anzeige.py -- ANZEIGE_MODELL_V2 (22.12.2026, DASHBOARD_SCHEMA_V1): das Anzeige-Modell ANZEIGE_V1 aus dem Standort, fuer jeden Standort.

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
"""
import hashlib, os

try:
    from . import norm
except ImportError:   # ohne Paket geladen (Pruefstand)
    import norm

VERSION = 'ANZEIGE_MODELL_V2'
EIGEN_ANZEIGE = ('haus.grundlast_kw', 'aus.verteiler', 'aus.waermeplan_48h')   # eigene Ausgaben, die eine Kachel braucht: Grundlast (grosse Zahl der Kachel Verbrauch), der Plan (Attribut warmwasser), das Wetter (Attribut wetter, KOPF_OBEN_V1)
KLASSE = {'quelle': ('quelle', 'strom'), 'stromspeicher': ('speicher', 'strom'), 'verbraucher': ('verbraucher', 'strom'),
          'umgebung': ('umgebung', 'beide')}
WAERME_PLATZ = {'puffer': ('speicher', 'waerme'), 'warmwasser': ('speicher', 'waerme'), 'haus': ('gebaeude', 'waerme'),
                'nebengebaeude': ('gebaeude', 'waerme'), 'waermepumpe': ('wandler', 'beide'), 'heizstab': ('wandler', 'beide'),
                'holzkessel': ('wandler', 'waerme'), 'solarthermie': ('quelle', 'waerme')}
WAERME_PAAR = (('waermepumpe', 'puffer'), ('heizstab', 'warmwasser'), ('holzkessel', 'puffer'), ('solarthermie', 'puffer'))   # wie WAERME_KERN_PAAR des Verteilers
AB_PUFFER = ('haus', 'nebengebaeude')
BWWP_WORT, BWWP_OFFEN = 'noch einrichten', 'Die App schaltet sie erst, wenn sie in der Einrichtung als Ger\u00e4t angelegt ist'   # BWWP_DA_V1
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
    if je.get('heizstab') and je['heizstab'] in ids:   # WARMWASSER_PLAN_V1: den Elektroboiler schaltet die App als eigenes Geraet; der Kasten aus der Einrichtung stuende sonst doppelt da und hiesse "steuert die App nicht"
        w_ = next((x for x in L if x['id'] == 'heizstab' and x.get('nach') in (['warmwasser'], ('warmwasser',))), None)
        L = [dict(x, von=['heizstab'], grund=None) if w_ and x['id'] == 'warmwasser' else x for x in L if x is not w_]
    alle = set(ids) | {x['id'] for x in L}
    ziel = lambda z: z if z in alle else je.get(z) or (GEZEIGT_ZIEL.get(z) and 'gezeigt_' + z)
    for z in GEZEIGT_ZIEL:
        if z not in alle and z not in je and any(z in x['nach'] for x in L if isinstance(x.get('nach'), (list, tuple))):
            dinge.append({'id': 'gezeigt_' + z, 'art': 'gezeigt', 'platz': None, 'text': GEZEIGT_ZIEL[z], 'name': GEZEIGT_ZIEL[z], 'klasse': 'speicher', 'seite': 'waerme',
                          'rollen': {}, 'grund': None})
    for x in L:
        i = x['id']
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


def normformen(A, E, dinge, ableitungen):
    """NORM_SEITE_V1: -> {norm_eid: Form + soll + text} fuer jede umgerechnete Rolle, die das Modell nennt. Zaehler je Tag und Reihen (Preis, Prognose) rechnet nur die App."""
    f = getattr(A, 'normierung', None)
    try:
        N = f() if callable(f) else {}
    except Exception:   # noqa: BLE001 -- eine kaputte Normierung meldet pruefe(); das Bild bleibt
        N = {}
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


def bilden(A):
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
            kl, seite = KLASSE.get(art, ('verbraucher', 'strom'))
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
    akku = next((x for x in dinge if x['platz'] == 'hausakku'), None)   # AKKU_LEISTUNG_V1
    if akku and 'netto_w' not in akku['rollen'] and not {'lade_w', 'entlade_w'} <= set(akku['rollen']):   # nur eine Richtung gemessen: die andere fehlte
        r = next((r for x in dinge for r in x['rollen'].values() if r.get('schluessel') == AKKU_LEISTUNG and r.get('entity_id')), None)
        if r:
            akku['rollen']['netto_w'] = dict(r, ableitung=True)
    for x, d in zip(dinge, D):   # FESTPREIS_V1
        if x['platz'] == 'netz' and 'preis_jetzt' not in x['rollen']:
            ct = (d.get('kennwerte') or {}).get('bezug_ct_kwh')
            if isinstance(ct, (int, float)) and not isinstance(ct, bool) and ct > 0:
                x['festpreis_ct'] = ct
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
    dinge, kanten = dinge + gd, [k for k in kanten if k['seite'] != 'waerme' or (k['von'], k['nach']) not in um] + gk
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
        if x['platz'] == 'holzkessel' and 'holz.brennt' in ableitungen and 'brennt' not in x['rollen']:
            x['rollen']['brennt'] = dict(ableitungen['holz.brennt'], ableitung=True)
    o = A.ordner()
    nf = normformen(A, E, dinge, ableitungen)
    return {**({'normierung': nf} if nf else {}), 'version': 'ANZEIGE_V1', 'erzeugt': VERSION, 'standort_md5': _md5(os.path.join(o, 'anlage.json')), 'katalog_md5': _md5(os.path.join(o, 'katalog.json')),
            'katalog_version': K.get('version'), 'dinge': dinge, 'kanten': kanten, 'ableitungen': ableitungen}
