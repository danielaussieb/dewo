"""teile.py -- TEILE_V1 (25.12.2026, Paket 54). Nutzer: das ganze Einrichtungsmenue braucht klarere Strukturen, und es muss klar sein, was erledigt ist und was uebernommen.

Aus dem, was die Uebersicht der Einrichtung kennt, wird je Teil der Anlage EINE Zeile mit genau einem Zustand: fertig, fehlt noch, nicht uebernommen oder von dir aus. Messwerte, Angaben,
Geraete und Einstellungen eines Teils stehen darunter an einer Stelle. Was zu keinem Teil gehoert, bleibt fuers ganze Haus uebrig; verloren geht nichts (test_teile.py). Rein."""
from __future__ import annotations

import re

from .basis import geraet_satz as _satz

FERTIG, FEHLT, NEU, AUS = 'fertig', 'fehlt', 'neu', 'aus'
GERAETE, UMFELD = 'geraete', 'umfeld'
NAMEN = {'netz': 'Strom und Tarif', 'pv': 'PV-Anlage', 'zusatzakku': 'Zusatzakku', 'haus': 'Wohnhaus', 'nebengebaeude': 'Nebengeb\u00e4ude', 'warmwasser': 'Warmwasser',
         GERAETE: 'Ger\u00e4te', UMFELD: 'Weitere Messwerte'}   # kuerzer als im Katalog; ein Teil ohne Eintrag heisst wie dort
WW_WP_MACHT = 'um ihn k\u00fcmmert sich'   # der Grund aus basis/hausbild.py
EINRICHTEN = ('noch einrichten', 'Die App schaltet sie erst, wenn du sie als Ger\u00e4t eingerichtet hast')   # BWWP_DA_V1
WOHIN = {'pv_zusatzakku': 'zusatzakku', 'aussen': UMFELD, 'heizraum': UMFELD}   # ohne eigene Zeile, wenn es das Ziel gibt
GERAET_ZU = {'evcc_rahmen': 'auto', 'heizkurve': 'haus', 'd2': 'zusatzakku', 'ladeziel': 'hausakku'}
MEHR_ZU = {'anlage_prognose': ('pv',), 'anlage_pv': ('pv',), 'anlage_waerme': ('warmwasser', 'puffer'), 'anlage_verbrauch': ('haus',), 'ohmpilot': ('heizstab', 'warmwasser'), 'einst|W\u00e4rmepumpe': ('waermepumpe',),
           'einst|Holz': ('holzkessel',), 'einst|Puffer': ('puffer',), 'einst|Akku': ('hausakku', 'zusatzakku'), 'einst|Netz': ('netz',), 'einst|Haushalt': (GERAETE,)}   # der erste, den es gibt
# BEIM_TEIL_V1 (01.01.2027, Nutzer suchte die Fuehlerhoehen beim Pufferspeicher und fand sie nicht): jede Angabe, jedes Ziel, jede Regel und jede Einstellung, die zu einem Teil gehoert,
# steht dort mit Namen und heutigem Wert. Ein neues Ziel gehoert hier hinein; was hier fehlt, gilt fuers ganze Haus (test_beim_teil.py)
ZIEL_ZU = {'netz_fuer_wp': 'waermepumpe', 'wp_quelle': 'waermepumpe', 'akku_laden': 'hausakku', 'akku_zellart': 'hausakku', 'preis_prognose': 'netz', 'heizkurve_selbst': 'haus'}
EINST_ZU = {'W\u00e4rmepumpe': 'waermepumpe', 'Holz': 'holzkessel', 'Puffer': 'puffer', 'Akku': 'hausakku', 'Netz': 'netz', 'Haushalt': GERAETE}
FRAGE_ZU = {'hb.vertrag': 'netz', 'hb.netzentgelt': 'netz'}   # Teile der Einrichtung, die sonst nur unter "Teil hinzufuegen oder aendern" stehen
HAUS = '*'   # gilt fuers ganze Haus
REIHE = ('netz', 'pv', 'hausakku', 'zusatzakku', 'auto', 'waermepumpe', 'haus', 'nebengebaeude', 'puffer', 'warmwasser', 'bwwp', 'heizstab', 'holzkessel', 'heizkessel', 'solarthermie')
# GRUPPEN_V1 (26.12.2026, vom Nutzer am Bild bestaetigt): die Uebersicht zeigt die Teile in aufklappbaren Gruppen. Was hier fehlt, steht unter GERAETE, nie nirgends
GRUPPE = {**dict.fromkeys(('netz', 'pv', 'pv_zusatzakku', 'hausakku', 'zusatzakku'), 'strom'), 'auto': 'auto', UMFELD: 'ganz', GERAETE: GERAETE,
          **dict.fromkeys(('waermepumpe', 'haus', 'nebengebaeude', 'puffer', 'warmwasser', 'bwwp', 'eboiler', 'heizstab', 'holzkessel', 'heizkessel', 'solarthermie', 'andere'), 'waerme')}
GRUPPE_VORLAGE = {**dict.fromkeys(('heizstab_ww', 'heizstab_stufenlos', 'heizstab_freigabe', 'ww_waermepumpe', 'umwaelzpumpe', 'elektroboiler', 'ww_legionellen'), 'waerme'), 'ladeschalter_speicher': 'strom'}
OHNE_GEHT_NICHTS = {'netz': ('netz.w', 'Leistung vom Stromz\u00e4hler'), 'hausakku': ('akku.soc', 'Ladestand')}   # ohne diesen Wert plant die App den Teil nur mit einer Annahme
ABGABE = {'hausakku': 'akku.entlade_w', 'zusatzakku': 'd2.batterie_w'}   # ZUSATZAKKU_FRAGT_V1: ohne diesen Wert schaltet die App kein Geraet nach PV-Ueberschuss ein
WERT_VORN = {'netz': ('preis.jetzt_eur_kwh',), 'pv': ('pv.w',), 'puffer': ('puffer.oben_c',), 'warmwasser': ('ww.oben_c',)}
FEHLT_WORT = {'test': ('Test fehlt', 'Einmal testen, dann einschalten'), 'an': ('noch aus', 'Test bestanden, nur noch einschalten'), 'programm': ('fehlt noch', 'Programm w\u00e4hlen')}
EVCC_WORT = {'adresse': ('fehlt noch', 'Die App kennt die Adresse von evcc nicht. Trag sie unter \u201eZug\u00e4nge der App\u201c ein'),
             'stumm': ('evcc antwortet nicht', 'L\u00e4uft evcc? Sonst pr\u00fcfe seine Adresse unter \u201eZug\u00e4nge der App\u201c')}   # EVCC_WEG_V1
TOT = (None, 'unavailable', 'unknown', '')


# WAS_V1 (27.12.2026): was eine Automatik tut, in Alltagswoertern. Eine neue Vorlage oder ein neuer Stellweg gehoert hier hinein (test_was_automatik)
WAS = {'hausakku': 'Hebt den Strom im Akku f\u00fcr teurere Stunden auf. Aus dem Netz l\u00e4dt die App ihn nur, wenn du das erlaubst und es sich lohnt.',
       'ladeziel': 'Legt fest, bis zu welchem Stand der Hausakku l\u00e4dt. Das schont ihn.',
       'd2': 'Bestimmt, wann der Zusatzakku Strom ans Haus abgibt und wann er ihn f\u00fcr teurere Stunden aufhebt.',
       'auto': 'Startet das Laden zu den Zeiten aus dem Plan. Sonst gilt der Lademodus, den du gew\u00e4hlt hast.',
       'sg_ready': 'L\u00e4sst die W\u00e4rmepumpe m\u00f6glichst dann laufen, wenn Sonnenstrom \u00fcbrig oder Strom g\u00fcnstig ist. Ob sie Netzstrom nehmen darf, legst du fest.',
       'heizkurve': 'Stellt die Heizung etwas w\u00e4rmer, solange g\u00fcnstige W\u00e4rme da ist, und danach wieder zur\u00fcck.',
       'heizkurve_ng': 'Die Heizkurve im Nebengeb\u00e4ude. Der Plan \u00e4ndert sie noch nicht.'}
WAS_VORLAGE = {'luefter_abwaerme': 'Bringt W\u00e4rme aus einem warmen Raum in einen kalten.',
               'heizkoerper_elektrisch': 'Heizt, %s.',
               'heizstab_ww': 'Heizt das Wasser, %s.',
               'heizstab_stufenlos': 'Heizt das Wasser, %s.',
               'heizstab_freigabe': 'Der Wechselrichter regelt den Heizstab. Die App sperrt ihn, solange Auto oder W\u00e4rmepumpe den Sonnenstrom brauchen, und im Urlaub.',
               'pool_entfeuchter': 'L\u00e4uft, %s.',
               'eigener_schalter': 'L\u00e4uft, %s.',
               'ww_waermepumpe': 'Macht warmes Wasser auf Vorrat, %s.',
               'elektroboiler': 'Heizt das Wasser auf Vorrat, %s. Wird es zu kalt, heizt er sofort.',
               'umwaelzpumpe': 'Bringt W\u00e4rme aus dem w\u00e4rmeren Speicher in den k\u00e4lteren, bis es dort warm genug ist.',
               'haushaltsgeraet_stecker': 'Startet das Ger\u00e4t zur g\u00fcnstigsten Zeit, rechtzeitig vor der Uhrzeit, zu der es fertig sein soll.',
               'aufgabe_frist': 'L\u00e4uft alle paar Tage einmal, m\u00f6glichst wenn viel Sonne scheint.',
               'ww_legionellen': 'Macht das Warmwasser alle paar Tage einmal richtig hei\u00df, gegen Legionellen. M\u00f6glichst wenn viel Sonne scheint.',
               'ladeschalter_speicher': 'L\u00e4dt den Zusatzakku aus dem Netz nach, bevor er zu leer wird.',
               'nachtspeicher': 'L\u00e4dt die Heizung in den g\u00fcnstigen Stunden.',
               'stromheizung_raum': 'H\u00e4lt die eingestellte Temperatur und heizt in g\u00fcnstigen Stunden etwas vor.',
               'stromheizung_thermostat': 'H\u00e4lt die eingestellte Temperatur und heizt in g\u00fcnstigen Stunden etwas vor.',
               'heizkurve': WAS['heizkurve'], 'hausakku_ha': WAS['hausakku'], 'waermepumpe_speicher': WAS['sg_ready'], 'waermepumpe_integration': WAS['sg_ready']}
WAS_PLAN = 'wenn die App es f\u00fcr g\u00fcnstig h\u00e4lt'   # wie die Antwort, die dort gewaehlt ist (geraet_flow.py QUELLE)
WAS_SONNE, WAS_GUENSTIG, WAS_BILLIG = 'wenn genug Sonnenstrom \u00fcbrig ist', 'wenn Sonnenstrom \u00fcbrig oder Strom g\u00fcnstig ist', 'wenn der Strom billig genug ist'
WAS_SONST = 'L\u00e4uft zu den Zeiten, die der Plan vorsieht.'


def _wann(g):
    """WAS_V1: womit ein Geraet laufen darf, so wie es eingestellt ist (woraus.gern; beim Warmwasser auf Vorrat wasser.netz)"""
    d = lambda x: x if isinstance(x, dict) else {}
    ge, w = d(d(g.get('woraus')).get('gern')), g.get('wasser')
    if isinstance(w, dict):
        return WAS_GUENSTIG if w.get('netz') is True else WAS_SONNE
    billig = ge.get('absicht') is False and ge.get('netz_bis_ct') is not None and not isinstance(ge.get('ueberschuss'), dict)
    dazu = [t for k, t in (('akku_bis_pct', 'dem Akku'), ('netz_bis_ct', 'dem Netz')) if ge.get(k) is not None and not (billig and k == 'netz_bis_ct')]
    return (WAS_BILLIG if billig else WAS_SONNE if isinstance(ge.get('ueberschuss'), dict) else WAS_PLAN) + (', in deinen Grenzen auch mit Strom aus ' + ' und '.join(dazu) if dazu else '')


def einst_platz(x):
    """BEIM_TEIL_V1, rein: zu welchem Teil eine Einstellung des Katalogs gehoert -- der eine Teil, ohne den sie nichts bewirkt, sonst der ihrer Gruppe."""
    n = x.get('nur_mit')
    return n[0] if isinstance(n, list) and len(n) == 1 else EINST_ZU.get(x.get('gruppe'), HAUS)


def was_automatik(sw, block, da):
    """WAS_V1: der Satz zu einer Automatik. sw: Stellweg, block: der Block GERAET oder None, da: die Teile im Haus, die Waermepumpe nur, wenn die App sie schaltet."""
    if sw != 'evcc_rahmen':
        b = block if isinstance(block, dict) else {}
        v, z = b.get('vorlage') if isinstance(b.get('vorlage'), str) else None, b.get('ziel') if isinstance(b.get('ziel'), dict) else {}
        if v == 'haushaltsgeraet_stecker' and isinstance(b.get('schalten'), dict) and b['schalten'].get('art') == 'empfehlung':
            return 'Nennt dir die beste Zeit zum Starten.'
        if v == 'haushaltsgeraet_stecker' and z.get('modus') not in ('start_planen', 'fernstart'):
            return 'Schaltet das Ger\u00e4t ein, %s, und sonst aus.' % _wann(b)
        t = WAS_VORLAGE.get(v) or WAS.get(sw, WAS_SONST)
        t = t % _wann(b) if '%s' in t else t
        dr = (b.get('woraus') if isinstance(b.get('woraus'), dict) else {}).get('draussen_unter_c')
        if dr is not None:   # DRAUSSEN_V1: an warmen Tagen haelt sie die Temperatur nicht
            t += ' Nur, wenn es drau\u00dfen kalt genug ist.'
        return t + ' Wird es zu kalt, heizt sie sofort.' if v == 'ww_waermepumpe' and _satz.ruhe_aus(b) else t
    L = (['h\u00e4lt Sonnenstrom f\u00fcr den Start der W\u00e4rmepumpe frei'] if 'waermepumpe' in da else []) + (['l\u00e4dt den Hausakku bis zu einem Mindeststand zuerst'] if 'hausakku' in da else [])
    return 'evcc l\u00e4dt deine Autos wie eingestellt oder nach deinen Fahrtagen. Die App ' + ', '.join(L) + (' und ' if L else '') + 'l\u00e4sst evcc g\u00fcnstigen Netzstrom vorladen, wenn sich das lohnt.'


# HEBT_NICHT_V1 (30.12.2026): ohne Pufferspeicher gibt die App der Waermepumpe erst zusaetzlichen Strom frei, wenn sie weiss, wie viel sie zieht und bis wohin sie heizen darf
#   (vt_01_basis.py direkt_anhebung, _DIREKT_IST). (Platz, Kennwert, Rollen des Ist, Wort)
HEBT_BIS = (('haus', 'raum_max_c', ('haus.eg_c',), 'H\u00f6chste Raumtemperatur'), ('warmwasser', 'ww_max_c', ('ww.unten_c', 'ww.oben_c'), 'H\u00f6chste Warmwassertemperatur'))


def hebt_nicht(KW, wahl, plaetze):
    """HEBT_NICHT_V1, rein: was fehlt, damit die App eine Waermepumpe ohne Pufferspeicher mit eigenem Strom staerker heizen laesst -> Text oder None."""
    if 'waermepumpe' not in plaetze or 'puffer' in plaetze or 'pv' not in plaetze:   # ohne PV gibt es keinen eigenen Strom (kern.wp_hebt)
        return None
    L = [x for x in HEBT_BIS if x[0] in plaetze]
    if not L:
        return None
    if (KW.get('waermepumpe') or {}).get('aufnahme_kw') is None:
        return 'Stromaufnahme der W\u00e4rmepumpe'
    if any((KW.get(p) or {}).get(n) is not None and any(wahl.get(r) for r in R) for p, n, R, _w in L):
        return None
    return ' oder '.join(w for p, n, _R, w in L if (KW.get(p) or {}).get(n) is None) or 'Temperaturf\u00fchler dazu'


def nach_sonne(block):
    """ZUSATZAKKU_FRAGT_V1: braucht das Geraet PV-Ueberschuss (woraus.gern.ueberschuss)?"""
    d = lambda x: x if isinstance(x, dict) else {}   # noqa: E731
    return isinstance(d(d(d(block).get('woraus')).get('gern')).get('ueberschuss'), dict)


def geraet_gruppe(block):
    """GRUPPEN_V1: in welcher Gruppe ein Geraet steht -- aus seiner Vorlage, nie aus dem Namen."""
    b = block if isinstance(block, dict) else {}
    return 'elektro' if _satz.ist_elektroheizung(b) else GRUPPE_VORLAGE.get(str(b.get('vorlage')), GERAETE)


def _platz_von(KAT, g):
    sw = g['id']
    if sw.startswith('ding_'):
        return GERAETE
    return GERAET_ZU.get(sw) or ((KAT.get('stellwege') or {}).get(sw) or {}).get('platz') or GERAETE


def _geraet(g, pause, nur_zeigen):
    """ein Geraet -> (Zustand, Wort, Satz)"""
    p = pause.get(g['id'])
    if p and not p.get('grund'):
        return FEHLT, 'kurz aus', 'Geht gleich von selbst wieder an'
    if g.get('voraus_fehlt') and not any((p, g.get('angehalten'), g.get('steht'), g.get('hand'), g.get('test') == 'laeuft')):   # VORAUS_FEHLT_V1: vor dem Schalt-Test, der prueft sonst ein Geraet, das gleich noch geaendert wird; Dringenderes und Gewolltes geht vor
        return FEHLT, 'Angabe fehlt', 'Gr\u00f6\u00dfe des Speichers eintragen'
    if g.get('fehlt') in FEHLT_WORT:
        return (FEHLT, *FEHLT_WORT[g['fehlt']])
    if p:
        return FEHLT, 'noch aus', p['grund']
    if g.get('angehalten'):
        return FEHLT, 'Grundzustand', 'Von Hand in den Grundzustand gesetzt, auf \u201eStrom + W\u00e4rme\u201c'
    if g.get('test') == 'laeuft':
        return FEHLT, 'Test l\u00e4uft', 'Danach geht es weiter'
    if g.get('steht'):
        return FEHLT, 'schaltet nicht', g.get('stand') or ''
    if g['art'] == 'an' and g.get('test') == 'fehl' and not nur_zeigen:   # TEST_FEHL_SICHTBAR_V1, auch hier: vorher sah es fertig aus
        return FEHLT, 'Test nicht bestanden', 'Schaltet weiter nach Plan. Bitte ansehen'
    if g['art'] == 'an':
        return (FERTIG, 'an', 'Schaltet nach Plan') if not nur_zeigen else (AUS, 'zeigt nur an', 'Geplant, schaltet noch nicht')   # AN_AUS_V1
    if g['art'] == 'aus' and nur_zeigen:
        return AUS, 'zeigt nur an', 'Schaltet erst nach \u201eAb jetzt stellen\u201c'
    if g['art'] == 'aus':
        return AUS, 'aus', 'Von dir ausgeschaltet' if g.get('hand') else 'Die App plant hier nur'
    return FERTIG, 'eingerichtet', 'Gibt nur Tipps' if g['art'] == 'rat' else 'Wird nur gemessen'


def zeilen(KAT, haus, geraete, mehr, plan=None, pause=None, nur_zeigen=False, lebt=lambda e: True, angaben=None, schalten=None, evcc=None, ort=True, werte=None):
    """-> ([Teil], [mehr-ids fuers ganze Haus], Zahl der Aenderungen ausserhalb der Teile). Teil: {id, name, zustand, wort, satz, haus [Stelle in haus], geraete [id], mehr [id], angaben [{name, wert, ...}], werte [{art, name, wert, teil}], schalten [{id, text}], neu [Satz]}."""
    da, T = {h['platz'] for h in haus}, {}
    nach = lambda p: WOHIN[p] if p in WOHIN and (WOHIN[p] == UMFELD or WOHIN[p] in da) else p

    def teil(p, name=None):
        return T.setdefault(p, {'id': p, 'name': name or NAMEN.get(p) or p, 'haus': [], 'geraete': [], 'mehr': [], 'angaben': [], 'werte': [], 'schalten': [], 'neu': []})
    for i, h in enumerate(haus):
        p = nach(h['platz'])
        teil(p, NAMEN.get(p) or h['name'])['haus'].append(i)
    pause = pause or {}
    ohne = next((h['abgabe_fehlt'] for h in haus if h.get('abgabe_fehlt')), None)
    Z = {}
    for g in geraete:
        p = _platz_von(KAT, g)
        teil(p if p in T or p == GERAETE else GERAETE)['geraete'].append(g['id'])
        g_ = _geraet(g, pause, nur_zeigen)
        if ohne and g.get('sonne') and g['art'] == 'an' and g_[0] == FERTIG:   # ZUSATZAKKU_FRAGT_V1
            g_ = (FEHLT, 'Messwert fehlt', 'L\u00e4uft nicht mit PV-\u00dcberschuss, solange \u201e%s\u201c fehlt' % ohne)
        Z[g['id']] = (g, *g_)
    rest = []
    mehr = beim_teil(mehr, {nach(p) for p in angaben or ()}, [dict(x, da=nach(x['teil']) in T) for x in werte or ()], set(T))
    for m in mehr:
        p = next((x for x in MEHR_ZU.get(m['id'], ()) if x in T), None)
        (T[p]['mehr'] if p else rest).append(m['id'])
    for p, L in (angaben or {}).items():
        if nach(p) in T:
            T[nach(p)]['angaben'] += L
    for x in werte or ():
        if nach(x['teil']) in T:
            T[nach(x['teil'])]['werte'].append(x)
    for x in schalten or ():
        p = next((nach(q) for q in x['plaetze'] if nach(q) in T), None)
        if p:
            T[p]['schalten'].append({'id': x['id'], 'text': x['text']})
    if 'haus' in T and 'heizkurve' in T['haus']['geraete']:
        T['haus']['name'] = 'Wohnhaus und Heizkurve'
    for p in (evcc or {}).get('plaetze') or ():   # EVCC_WEG_V1: der Weg zum Eintragen steht auch hier
        if p in T:
            T[p]['evcc'] = evcc['art']
            T[p]['mehr'] += [m['id'] for m in mehr if m['id'] == 'zugaenge']
    fremd = []   # was sich an einem Teil aendert, den es noch nicht gibt, oder an den Zielen
    for x in (plan or {}).get('anders') or ():
        p = nach(x['platz']) if x['platz'] else None
        p = p if p in T else GERAETE if p and p.startswith('ding_') and GERAETE in T else None
        (T[p]['neu'] if p else fremd).append(x)
    sonne = any(g.get('sonne') and not g.get('hand') for g in geraete)
    for p, t in T.items():
        t['angabe_fehlt'] = next((x for x in ('leer', 'offen') if any(haus[i].get(x) for i in t['haus'])), None)   # ANGABE_FEHLT_V1: dieselbe Lage in der Zeile "Angaben"
        t.update(zip(('zustand', 'wort', 'satz'), _zustand(t, [Z[i] for i in t['geraete']], [haus[i] for i in t['haus']], lebt, sonne, ort)))
        t['neu'], t['gruppe'] = len(t['neu']), GRUPPE.get(p, GERAETE)
        t.pop('evcc', None)
    L = sorted(T.values(), key=lambda t: (t['id'] in (GERAETE, UMFELD), t['id'] == UMFELD, REIHE.index(t['id']) if t['id'] in REIHE else len(REIHE), t['name'].lower()))
    return L, rest, sum(1 for x in fremd if not x['platz'])   # ein neuer Teil hat noch keine Zeile; dass er wartet, steht oben auf der Karte


def beim_teil(mehr, angaben, werte, da):
    """BEIM_TEIL_V1, rein: was vollstaendig bei seinen Teilen steht, steht nicht noch einmal fuers ganze Haus -> mehr ohne diese Punkte."""
    L = []
    for m in mehr:
        W = [x for x in werte if x['art'] == 'ziel'] if m['id'] == 'ziele' else [x for x in werte if x['art'] == 'einst' and x.get('gruppe') == m['id']]
        if m['id'] == 'anlage_angaben' and angaben and angaben <= da or W and all(x['da'] for x in W):
            continue
        L.append(m)
    return L


def _zustand(t, Z, H, lebt, sonne=False, ort=True):
    W = [w for h in H for w in h['werte'] if w['da']]
    schlimm = [z for z in Z if z[1] == FEHLT]
    if t['neu']:
        x = t['neu'][0]
        was = (x['was'] or 'neu').split(': ')[-1]
        return NEU, 'nicht \u00fcbernommen', '%d \u00c4nderungen' % len(t['neu']) if len(t['neu']) > 1 else was if x['was'] is None else was + ' ge\u00e4ndert'
    falsch = next((h['passt_nicht'] for h in H if h.get('passt_nicht')), None)   # GRIFF_BESTAND_V1: vor 'Test fehlt', denn der Test hilft hier nicht
    if falsch:
        return FEHLT, 'Schalter passt nicht', falsch
    if any(h.get('einrichten') for h in H):
        return (FEHLT, *EINRICHTEN)
    if t.get('evcc'):
        return (FEHLT, *EVCC_WORT[t['evcc']])
    if schlimm:
        g, _z, wort, satz = schlimm[0]
        viele = len(schlimm) > 1
        if viele and all(z[2:] == (wort, satz) for z in schlimm):   # zum Beispiel beide kurz aus
            return FEHLT, wort, satz
        return FEHLT, wort if not viele else 'fehlt noch', '%s: %s' % (g['name'], satz) if t['id'] == GERAETE and not viele else satz if not viele else ', '.join(z[0]['name'] for z in schlimm)
    if W and not any(lebt(e) for w in W for e in w['ids']):   # ein einzelner Wert darf fehlen (kein Auto am Kabel); erst wenn gar nichts kommt, ist etwas faul
        return FEHLT, 'Messwert fehlt', 'Home Assistant liefert hier gerade nichts'
    r, was = OHNE_GEHT_NICHTS.get(t['id'], (None, None))
    if any(not h['werte'] and h.get('grund') == 'eine Antwort fehlt' for h in H):   # Leser 25.12.: "fertig" und daneben "eine Antwort fehlt"
        return FEHLT, 'Antwort fehlt', 'Eine Frage dazu ist noch offen'
    if any(w['rolle'] == r and not w['da'] for h in H for w in h['werte']):
        return FEHLT, 'Messwert fehlt', was + ' ist noch nicht gew\u00e4hlt'
    x = next((h['abgabe_fehlt'] for h in H if h.get('abgabe_fehlt')), None) if sonne else None
    if x:   # ZUSATZAKKU_FRAGT_V1
        return FEHLT, 'Messwert fehlt', '\u201e%s\u201c ist noch nicht gew\u00e4hlt. Bis dahin bleibt aus, was nur mit PV-\u00dcberschuss laufen soll' % x
    if not any(w.get('kurve') or 'sensor.es_festpreis' in w['ids'] for w in W) and any(w['rolle'] == 'preis.jetzt_eur_kwh' and w['da'] and not any(lebt(e) for e in w['ids']) for h in H for w in h['werte']):
        return FEHLT, 'Messwert fehlt', 'Der Strompreis kommt gerade nicht'
    p = next((h['pv'] for h in H if h.get('pv')), None)
    if p and p['quelle'] is None:   # PV_OHNE_SONNE_V1 (30.12.2026): die PV hiess "fertig", im Plan kam kein Solarstrom vor
        return FEHLT, 'Angabe fehlt', ('Solar-Prognose ist nicht gew\u00e4hlt' if p['flaechen'] else 'Module oder Solar-Prognose fehlen') + '. Bis dahin plant die App ohne Solarstrom'
    if p and p['quelle'] == 'app' and not ort:   # ORT_STATUS_V1 (31.12.2026): nur die Startseite nannte den fehlenden Ort, die PV hiess weiter eingerichtet
        return FEHLT, 'Ort fehlt', 'In Home Assistant ist kein Ort eingetragen. Bis dahin plant die App ohne Solarstrom'
    for feld, vorn in (('leer', 'Noch nicht eingetragen: '), ('offen', 'Nur angenommen: ')):   # ANGABE_FEHLT_V1
        x_ = [x for h in H for x in h.get(feld) or ()]
        if x_:
            return FEHLT, 'Angabe fehlt', vorn + (', '.join(x_) if len(x_) == 1 else '%d Zahlen' % len(x_))
    x = next((h['hebt_nicht'] for h in H if h.get('hebt_nicht')), None)
    if x and any(not z[0].get('hand') for z in Z):   # HEBT_NICHT_V1: nur, wo die App sie ueberhaupt stellen soll
        return FEHLT, 'Angabe fehlt', 'Noch nicht eingetragen: %s. Bis dahin l\u00e4sst die App sie mit eigenem Strom nicht st\u00e4rker heizen' % x
    if t['id'] == GERAETE:
        an = sum(1 for z in Z if z[0]['art'] == 'an' and z[1] != AUS)
        return FERTIG, 'eingerichtet', ('1 Ger\u00e4t' if len(Z) == 1 else '%d Ger\u00e4te' % len(Z)) + (', %d nach Plan' % an if an else ', nur gemessen' if all(z[0]['art'] == 'messen' for z in Z) else '')
    aus = [z for z in Z if z[1] == AUS]
    if aus:
        an = [z for z in Z if z[0]['art'] == 'an' and z[1] == FERTIG]
        return (FERTIG, '%d von %d an' % (len(an), len(an) + len(aus)), 'Aus: ' + ', '.join(z[0]['name'] for z in aus)) if an else (AUS, *aus[0][2:])   # AN_AUS_V1: der Satz nennt, was aus ist
    if Z:
        x = next((z for z in Z if z[0]['art'] == 'an'), Z[0])
        return FERTIG, x[2], x[3]
    if H and all(not h['werte'] and str(h.get('grund') or '').startswith(WW_WP_MACHT) for h in H):   # WARMWASSER_PLAN_V1
        return FERTIG, 'eingerichtet', 'Macht die Warmwasser-W\u00e4rmepumpe'
    if any(h.get('als_geraet') for h in H):
        return FERTIG, 'eingerichtet', 'Als Ger\u00e4t eingerichtet'
    if not W:
        return FERTIG, 'eingerichtet', 'Steht nur im Bild' if not any(h['werte'] for h in H) else 'Kein Messwert angegeben'
    vorn = next((w for r in WERT_VORN.get(t['id'], ()) for w in W if w['rolle'] == r and w.get('wert')), None)
    return FERTIG, 'eingerichtet', ('Jetzt ' if t['id'] == 'netz' else 'Wird gemessen, ') + _rund(vorn['wert'].split(', ')[0]) if vorn else 'Wird gemessen'


def _rund(t):
    """'0,3063 EUR/kWh' -> '30,6 ct/kWh', '589,8 W' -> '590 W'; alles andere bleibt."""
    m = re.fullmatch(r'(-?\d+(?:,\d+)?) (EUR/kWh|\u20ac/kWh|W)', t)
    if not m:
        return t
    x = float(m[1].replace(',', '.'))
    return '%d W' % round(x) if m[2] == 'W' else ('%.1f' % (x * 100)).replace('.', ',') + ' ct/kWh'
