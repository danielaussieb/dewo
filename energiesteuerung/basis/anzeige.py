# -*- coding: ascii -*-
"""basis/anzeige.py -- ANZEIGE_MODELL_V1 (22.12.2026, HAUSBILD Schritt 1): das Anzeige-Modell ANZEIGE_V1 aus dem Standort, fuer jeden Standort.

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

VERSION = 'ANZEIGE_MODELL_V1'
EIGEN_ANZEIGE = ('haus.grundlast_kw', 'aus.verteiler')   # eigene Ausgaben, die eine Kachel braucht: Grundlast (grosse Zahl der Kachel Verbrauch), der Plan (Attribut warmwasser)
KLASSE = {'quelle': ('quelle', 'strom'), 'stromspeicher': ('speicher', 'strom'), 'verbraucher': ('verbraucher', 'strom'),
          'umgebung': ('umgebung', 'beide')}
WAERME_PLATZ = {'puffer': ('speicher', 'waerme'), 'warmwasser': ('speicher', 'waerme'), 'haus': ('gebaeude', 'waerme'),
                'nebengebaeude': ('gebaeude', 'waerme'), 'waermepumpe': ('wandler', 'beide'), 'heizstab': ('wandler', 'beide'),
                'holzkessel': ('wandler', 'waerme'), 'solarthermie': ('quelle', 'waerme')}
WAERME_PAAR = (('waermepumpe', 'puffer'), ('heizstab', 'warmwasser'), ('holzkessel', 'puffer'), ('solarthermie', 'puffer'))   # wie WAERME_KERN_PAAR des Verteilers
AB_PUFFER = ('haus', 'nebengebaeude')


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
            r = {'schluessel': k, 'anzeige': e.get('anzeige') or e.get('text'), 'einheit': e.get('einheit')}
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
    return {'version': 'ANZEIGE_V1', 'erzeugt': VERSION, 'standort_md5': _md5(os.path.join(o, 'anlage.json')), 'katalog_md5': _md5(os.path.join(o, 'katalog.json')),
            'katalog_version': K.get('version'), 'dinge': dinge, 'kanten': kanten, 'ableitungen': ableitungen}
