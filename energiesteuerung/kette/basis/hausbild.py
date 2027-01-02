# -*- coding: utf-8 -*-
"""hausbild.py -- HAUSBILD_V4 (22.12.2026, STAB_UNKLAR_V1: weiss niemand, wo der Heizstab sitzt, haelt ihn die App nicht fuer den Heizer eines Speichers; V3 22.12.2026; V2 21.12.2026 war der Prototyp in hausbild/): ein Haushalt als kleines Energieschema.

Fragen in Alltagssprache -> Kaesten und Pfeile -> Einstufung (geplant / nur gezeigt, mit Grund) -> Saetze, Bild, Datenmodell. Rein, ohne Home Assistant, ohne Dateien.

Ein Kasten (Ding) traegt hoechstens fuenf Angaben:
  art      quelle | speicher | erzeuger | verbraucher     (was es ist)
  nach     wohin seine Energie geht, in Reihenfolge       (die Pfeile)
  regelt   app | sonne | thermostat | evcc | hand | selbst | offen   (wer es heute schaltet)
  groesse  Liter, kW oder kWh
  misst    eigen | haus | zaehler2                         (eigener Messwert, steckt im Hausverbrauch, haengt an einem anderen Zaehler)
Gleiche Art mit gleichem Ziel ist EIN Kasten (zwei parallele Puffer, zwei Hausakkus, zwei Kessel am selben Speicher): die Groessen zaehlen zusammen.
"""
import html
import itertools

# ---------------------------------------------------------------- was der Plan rechnet (verteiler v154, WAERME_KERN_KETTEN; gemessen mit schema_probe)
KETTEN = {'waermepumpe': (('puffer',), ('warmwasser', 'puffer')), 'heizstab': (('warmwasser',), ('puffer',)),
          'holzkessel': (('puffer',), ('warmwasser', 'puffer')), 'solarthermie': (('puffer',), ('warmwasser', 'puffer'), ('warmwasser',))}
DIREKT = (('haus',), ('warmwasser',), ('warmwasser', 'haus'))   # Waermepumpe ohne Puffer (DIREKT_PAAR_V1)
# Was ein Haus ueber das heutige Modell hinaus braucht: Kennung -> (kurz, Stufe, was zu tun ist).
# plan = der Verteiler braucht eine Ergaenzung (ohne die neue Angabe rechnet er wie heute); zuordnen = das heutige Modell kann es, die Einrichtung sagt es nur nicht;
# zeigen = steht im Bild, geplant wird es nicht; spaeter = erst mit einem Haus, das es hat -- bis dahin gezeigt
ERG = {
    'groesse': ('Gr\u00f6\u00dfe des Speichers', 'plan', 'Puffer: Liter statt fester 4000 (alles, was daran haengt); Hausakku: Lade- und Entlade-kW'),
    'nachgeheizt': ('Speicher, den auch Ungeplantes heizt', 'plan', 'keine Reichweite und keine Luecke melden: der Plan kennt die andere Heizung nicht'),
    'stab_kw': ('Leistung des Heizstabs', 'plan', 'Kennwert p_kw beim Geraet fragen oder aus der Messung nehmen (heute still 3 kW)'),
    'puffer_ww': ('Warmwasser aus dem Pufferspeicher', 'plan', 'Boiler oder Kombispeicher: der Plan haelt den Puffer oben warm genug und heizt auch im Sommer; heute nur im Winter gerechnet (zapf_kwh_tag)'),
    'bwwp': ('Warmwasser-W\u00e4rmepumpe', 'zuordnen', 'Ger\u00e4t mit der Vorlage ww_waermepumpe, im Bild am Boiler; geplant, wenn die App sie schalten kann'),
    'thermostat': ('Heizstab mit eigenem Thermostat', 'zuordnen', 'Ger\u00e4t mit eigener Messung statt Platz heizstab (der Platz hie\u00dfe: nimmt nur \u00dcberschuss)'),
    'andere': ('andere W\u00e4rme', 'zeigen', 'Gas, \u00d6l, Fernw\u00e4rme, Pellets, Strom direkt, Ofen'),
    'neben_anderer': ('zweite Heizung am selben Netz', 'zeigen', 'heizt eine Heizung mit, die sich selbst regelt: kein Rat zum Einheizen; Waermepumpe nur geplant, wenn ein Puffer da ist'),
    'solar_allein': ('Solar ohne Puffer', 'zeigen', 'Kollektoren am Boiler neben Gas'),
    'zweiter_boiler': ('zweiter Boiler', 'zeigen', 'Elektro-Boiler neben einem anderen Boiler oder neben einem Heizstab'),
    'fehlt': ('fehlt im Bild', 'zeigen', 'vom Bewohner unter dem Bild genannt'),
    'kabel': ('Auto am Ladekabel', 'zeigen', 'steckt im Hausverbrauch, mit Zwischenstecker ein Ger\u00e4t'),
    'ventil': ('Heizstab in beiden Beh\u00e4ltern', 'spaeter', 'Kette (warmwasser,puffer) auch am Heizstab bzw. zweiter Heizstab'),
    'zaehler2': ('zweiter Z\u00e4hler', 'spaeter', 'eigener Preis, kein Solarstrom'),
    'kaskade': ('eigener Z\u00e4hler, Solarstrom kommt an', 'spaeter', 'KASKADE_V1: geplant wie ohne ihn; ihr eigener Preis fehlt dem Plan noch'),
    'offen': ('Antwort fehlt', 'zeigen', 'Wei\u00df ich nicht oder Stimmt nicht'),
}
VOL_VORGABE = 500.0   # Liter, wenn niemand sie nennt: eher zu klein, dann raet der Plan eher zu frueh als zu spaet zum Einheizen -- und sagt es
STAB_KW, AKKU_KW = 3.0, 5.0   # Vorgaben, wenn niemand sie nennt (steht unter 'Noch offen')
ZAPF, ZAPF_PERSON = 6.0, 1.66   # Duschwasser je Haus und Tag in kWh; mit Personenzahl je Person (DIN 4708)

# ---------------------------------------------------------------- Fragen: (id, Text, Hinweis, mehrfach, ((wert, Text, wenn(a) oder None), ...), wenn(a))
ZENTRAL = ('wp', 'holz', 'gas', 'pellet', 'fern')   # Heizungen, die einen Boiler heizen koennen
ANDERE = (('gas', 'Gas- oder \u00d6lheizung'), ('pellet', 'Pelletkessel'), ('fern', 'Fernw\u00e4rme'), ('strom', 'Strom direkt'))   # regeln sich selbst
SELBST = ('gas', 'pellet', 'fern')   # davon die, die das ganze Haus heizen koennen: neben ihnen gilt die Regel "zweite Heizung"
ALLEIN = {'heizung': (), 'warmwasser': ('weiss',), 'boiler_wer': ('weiss',), 'stab': ('nein', 'weiss', 'wo'), 'strom': ()}   # diese Antworten schliessen jede andere aus
_h = lambda a: set(a.get('heizung') or ())
_w = lambda a: set(a.get('warmwasser') or ())
_t = lambda a: set(a.get('stab') or ())


def _puffer(a):
    """Gibt es den Heizwasser-Behaelter? 'Weiss nicht' wird Ja, sobald eine spaetere Antwort ihn nennt."""
    return a.get('puffer') == 'ja' or (a.get('puffer') == 'weiss' and ('kombi' in _w(a) or 'puffer' in _t(a)))


def _haupt(a):
    """Gibt es einen Boiler, den etwas anderes als sein eigener Heizstab heizt? Solarplatten allein bringen ihn nur mit, wenn das Duschwasser nicht aus dem Heizwasser-Behaelter kommt."""
    w = _w(a)
    return bool(w & {'heizung', 'bwwp'}) or 'boiler' in _t(a) or ('solar' in w and (a.get('solar') in ('beide', 'boiler') or ('kombi' not in w and a.get('solar') != 'puffer')))


def _zweiter(a):
    """Elektro-Boiler neben einem anderen Boiler oder neben einem Heizstab: ein eigener Kasten, den die App nur zeigt (der Plan kennt je einen)."""
    return 'eboiler' in _w(a) and (_haupt(a) or bool(_t(a) & {'puffer', 'boiler', 'wo'}))


def _boiler(a):
    """Steht im Schema der Boiler (Platz warmwasser)?"""
    return _haupt(a) or ('eboiler' in _w(a) and not _zweiter(a))


def _nie_geht(a):
    """Kann die Waermepumpe ganz ohne Netzstrom auskommen? Nur mit Solarmodulen, einem Heizwasser-Behaelter und einer anderen Heizung, die Raeume UND Duschwasser traegt."""
    h, bw = _h(a), set(a.get('boiler_wer') or ())
    return 'wp' in h and a.get('zaehler') != 'ja' and _puffer(a) and bool(h & {'holz', *SELBST}) and 'pv' in (a.get('strom') or ()) and ('wp' not in bw or bool(bw - {'wp', 'weiss'}))


def _boiler_da(a):
    """Kann es neben dem Pufferspeicher einen Warmwasserspeicher geben? Wer das Warmwasser ohne eigenen Speicher macht (kombi), hat keinen, auch nicht mit Solarthermie."""
    w = _w(a)
    return bool(w & {'heizung', 'weiss', 'bwwp'}) or ('solar' in w and 'kombi' not in w)


W = ('weiss', 'Wei\u00df ich nicht', None)
FRAGEN = (   # WORT_V2 (22.12.2026, Nutzer: uebliche Begriffe statt Umschreibungen; je Seite ein Thema): Reihenfolge = THEMEN
    ('heizung', 'Womit heizt du?', 'Alles ankreuzen, was R\u00e4ume heizt. Eine Hybridheizung ist W\u00e4rmepumpe und Gasheizung zusammen. Zwei W\u00e4rmepumpen am selben Speicher z\u00e4hlen als eine. Nach Solarthermie und Warmwasser fragen wir danach, auch nach einer reinen Warmwasser-W\u00e4rmepumpe.', True,
     (('wp', 'W\u00e4rmepumpe', None), ('holz', 'Holzkessel oder wasserf\u00fchrender Kaminofen (Scheitholz)', None), ('gas', 'Gas- oder \u00d6lheizung', None), ('pellet', 'Pellet- oder Hackschnitzelheizung', None),
      ('fern', 'Fernw\u00e4rme', None), ('ofen', 'Kaminofen oder Kachelofen, der nur den Raum heizt', None), ('strom', 'Elektroheizung (Infrarot, Nachtspeicher, Klimager\u00e4t, Elektrokessel)', None)), lambda a: True),
    ('puffer', 'Gibt es einen Pufferspeicher?', 'Ein Wasserspeicher f\u00fcr die Heizung, egal wie gro\u00df. Ein Warmwasserspeicher (Boiler) z\u00e4hlt nicht, ein Kombispeicher f\u00fcr beides schon.', False,
     (('ja', 'Ja', None), ('nein', 'Nein', None), W), lambda a: bool(_h(a) - {'ofen'})),
    ('puffer_l', 'Wie viele Liter hat der Pufferspeicher?', 'Steht auf dem Typenschild. Mehrere Pufferspeicher zusammenz\u00e4hlen, den Warmwasserspeicher nicht. Wei\u00dft du es nicht, lass es leer: Dann rechnet die App mit 500 Litern.', False, 'zahl', lambda a: a.get('puffer') == 'ja'),
    ('neben', 'Heizt diese Heizung auch ein Nebengeb\u00e4ude?', 'Zum Beispiel ein G\u00e4stehaus oder eine Werkstatt am selben Pufferspeicher.', False, (('nein', 'Nein', None), ('ja', 'Ja', None)), lambda a: bool(_h(a) & {'wp', 'holz'}) and _puffer(a)),
    ('warmwasser', 'Wie wird das Warmwasser erzeugt?', 'Das Wasser f\u00fcr Dusche und K\u00fcche. Alles ankreuzen, was im Lauf des Jahres beteiligt ist.', True,
     (('heizung', 'Heizung oder Fernw\u00e4rme, mit eigenem Warmwasserspeicher (Boiler, auch im Ger\u00e4t eingebaut)', lambda a: bool(_h(a) & set(ZENTRAL))), ('kombi', 'Aus dem Pufferspeicher, ohne eigenen Warmwasserspeicher (Kombispeicher oder Frischwasserstation)', lambda a: a.get('puffer') in ('ja', 'weiss')),
      ('eboiler', 'Elektroboiler, der nur mit Strom heizt', None), ('solar', 'Solarthermie (Kollektoren f\u00fcr W\u00e4rme, nicht f\u00fcr Strom)', None), ('bwwp', 'Warmwasser-W\u00e4rmepumpe (eigenes Ger\u00e4t nur f\u00fcr Warmwasser)', None),
      ('ohne', 'Durchlauferhitzer oder Kombitherme, ohne Speicher', None), W), lambda a: True),
    ('boiler_wer', 'Was heizt den Warmwasserspeicher?', 'Alles ankreuzen, was ihn direkt erw\u00e4rmt. Solarthermie und Heizstab z\u00e4hlen hier nicht.', True,
     (('puffer', 'Pufferspeicher (gibt W\u00e4rme an den Warmwasserspeicher ab)', _puffer),) + tuple((k, t, (lambda k_: lambda a: k_ in _h(a))(k)) for k, t in (('wp', 'W\u00e4rmepumpe'), ('holz', 'Holzkessel'), ('gas', 'Gas- oder \u00d6lheizung'), ('pellet', 'Pellet- oder Hackschnitzelheizung'), ('fern', 'Fernw\u00e4rme'))) + (W,),
     lambda a: 'heizung' in _w(a) and (_puffer(a) or len(_h(a) & set(ZENTRAL)) > 1)),
    ('bwwp_regelt', 'Wer schaltet die Warmwasser-W\u00e4rmepumpe?', '', False, (('thermostat', 'Sie selbst', None), ('app', 'Home Assistant kann sie schalten', None), ('offen', 'Wei\u00df ich nicht', None)), lambda a: 'bwwp' in _w(a)),
    ('stab', 'In welchem Speicher steckt der Heizstab?', 'Gibt es zwei, beide ankreuzen.', True,
     (('nein', 'Es gibt keinen Heizstab', None), ('puffer', 'Im Pufferspeicher', lambda a: a.get('puffer') in ('ja', 'weiss')), ('boiler', 'Im Warmwasserspeicher', _boiler_da),
      ('wo', 'Wei\u00df ich nicht', lambda a: a.get('puffer') in ('ja', 'weiss') and _boiler_da(a)), W),
     lambda a: a.get('puffer') in ('ja', 'weiss') or bool(_w(a) & {'heizung', 'solar', 'weiss'})),
    ('solar', 'Was heizt die Solarthermie?', '', False, (('beide', 'Warmwasserspeicher und Pufferspeicher', None), ('boiler', 'Nur den Warmwasserspeicher', None), ('puffer', 'Nur den Pufferspeicher', None), W),
     lambda a: _puffer(a) and 'solar' in _w(a) and bool(_w(a) - {'solar', 'ohne'}) and (bool(_w(a) & {'heizung', 'bwwp', 'eboiler'}) or 'boiler' in _t(a))),
    ('stab_regelt', 'Wann heizt der Heizstab oder Elektroboiler?', '', False,
     (('sonne', 'Von selbst bei \u00fcbersch\u00fcssigem Solarstrom', None), ('thermostat', 'Wenn das Wasser zu k\u00fchl wird (Thermostat)', None), ('app', 'Wenn Home Assistant ihn schaltet (oder es k\u00f6nnte)', None), ('offen', 'Wei\u00df ich nicht', None)),
     lambda a: ('eboiler' in _w(a) and not _zweiter(a)) or bool(_t(a) & {'puffer', 'boiler', 'wo'})),
    ('strom', 'Was davon gibt es bei dir?', 'Alles ankreuzen. Eine PV-Anlage, deren Strom du ganz verkaufst (Volleinspeisung), nicht.', True,
     (('pv', 'Photovoltaik (PV), auch ein Balkonkraftwerk', None), ('akku', 'Hausakku, fest eingebaut', None), ('steck', 'Zusatzakku f\u00fcr die Steckdose (Balkonspeicher, Powerstation)', None), ('wallbox', 'Wallbox', None),
      ('kabel', 'E-Auto am Ladekabel ohne Wallbox (Steckdose, auch Drehstrom)', None), ('geraete', 'Messsteckdosen, die den Verbrauch einzelner Ger\u00e4te messen', None)), lambda a: True),
    ('vertrag', 'Welchen Stromtarif hast du?', 'Ein dynamischer Tarif z\u00e4hlt nur, wenn dein Versorger wirklich nach Stunden abrechnet. Daf\u00fcr braucht es einen intelligenten Z\u00e4hler. Ohne ihn zahlst du einen Durchschnitt, dann nimm \u201eFester Preis\u201c.', False, (('fest', 'Fester Preis (im Zweifel das)', None), ('zeiten', 'Tag- und Nachtpreis', None), ('dynamisch', 'Dynamischer Tarif, der Preis wechselt st\u00fcndlich oder viertelst\u00fcndlich (zum Beispiel Tibber)', None)), lambda a: True),
    ('steck_pv', 'Hat der Zusatzakku eigene Solarmodule?', 'Module, die direkt am Akku angeschlossen sind.', False, (('nein', 'Nein', None), ('ja', 'Ja', None)), lambda a: 'steck' in (a.get('strom') or ())),
    ('kabel_misst', 'Wird der Ladestrom des Autos gemessen?', 'Zum Beispiel von einer Messsteckdose oder einem Zwischenz\u00e4hler, den Home Assistant kennt.', False, (('nein', 'Nein', None), ('ja', 'Ja', None)),
     lambda a: 'kabel' in (a.get('strom') or ()) and 'wallbox' not in (a.get('strom') or ())),   # der Plan kennt einen Platz fuer das Laden (V156 AUTO_GEMESSEN): mit Messung zaehlt es im Plan, gestellt wird nichts
    ('zaehler', 'Hat die W\u00e4rmepumpe einen eigenen Stromz\u00e4hler mit eigener Rechnung?', 'Also einen W\u00e4rmepumpentarif. Nutzt sie trotzdem deinen Solarstrom, nennt der Elektriker das Kaskadenmessung. Wei\u00dft du es nicht, nimm \u201eganz getrennt\u201c: Dann zeigt die App sie vorerst nur und plant sie nicht.', False,
     (('nein', 'Nein', None), ('kaskade', 'Ja, und sie nutzt auch meinen Solarstrom', lambda a: 'pv' in (a.get('strom') or ())), ('ja', 'Ja, ganz getrennt vom Haus', None)), lambda a: 'wp' in _h(a)),   # KASKADE_V1
    ('netz', 'Darf die W\u00e4rmepumpe Strom aus dem Netz nehmen?', 'Das kannst du sp\u00e4ter jederzeit \u00e4ndern.', False,
     (('nach_preis', 'Ja, wenn der eigene Strom nicht reicht', None), ('nie', 'Nein, nur eigenen Strom. Den Rest heizt die andere Heizung (bei Holz heizt du nach)', None)), _nie_geht),   # nur wo "nie" haltbar ist; sonst gilt Ja, ohne Frage
)
STAB_HIER = ('heizstab', 'Heizstab in einem dieser Speicher (auch Heizpatrone; der eingebaute einer W\u00e4rmepumpe z\u00e4hlt nicht)')   # HEIZSTAB_HIER_V1 (22.12.2026, Nutzer: "bei Warmwasser fehlt der Heizstab"): er steht gleich bei der Frage nach dem Warmwasser; wo er steckt, fragt erst die Seite danach
THEMEN = (('Heizung', ('heizung', 'puffer', 'puffer_l', 'neben')), ('Warmwasser und Speicher', ('warmwasser', 'boiler_wer', 'bwwp_regelt', 'stab', 'solar', 'stab_regelt')),
          ('Strom', ('strom', 'vertrag', 'steck_pv', 'kabel_misst')), ('Strom f\u00fcr die W\u00e4rmepumpe', ('zaehler', 'netz')))   # WORT_V2: auf einer Seite stehen nur Fragen eines Themas


def zahl(x):
    return ('%g' % x).replace('.', ',')


def offene(a):
    """Antworten -> die Fragen, die dieses Haus zu sehen bekommt (in Reihenfolge)."""
    return [f for f in FRAGEN if f[5](a)]


def wahl(f, a):
    """Die Antworten, die diese Frage diesem Haus anbietet -> [(wert, Text)]. Nie eine, die nichts bedeuten kann."""
    return [(w, t) for w, t, n in f[4] if n is None or n(a)]


def gezeigt(f, a, stab_da=False):
    """HEIZSTAB_HIER_V1, rein: die Antworten, wie die Seite sie zeigt -- am Warmwasser dazu der Heizstab. stab_da: der Mensch hat ihn eben angekreuzt und zwei Speicher -- dann
    fragt sie nur, wo er steckt; sonst (der Pufferspeicher kam dazu oder fiel weg) gehoert "keiner" dazu, nie nur eine einzige Antwort."""
    L = wahl(f, a)
    if f[0] == 'warmwasser':
        i = next(n for n, x in enumerate(L) if x[0] == 'ohne')
        return L[:i] + [STAB_HIER] + L[i:]
    if f[0] != 'stab':
        return L
    nur_wo = stab_da and len([x for x in L if x[0] in ('puffer', 'boiler')]) > 1
    return [x for x in L if x[0] not in (('nein', 'weiss') if nur_wo else ('wo',))]


def mit_stab(a, v):
    """HEIZSTAB_HIER_V1, rein: Antworten bis hier (samt dem Heizstab von heute) und die Haken am Warmwasser -> ({frage: Antwort}, Fehler am Feld oder None). Fehlt stab im Ergebnis,
    fragt die naechste Seite, wo er steckt; steht nur ein Speicher zur Wahl, ist es der."""
    w, alt = [x for x in v if x != STAB_HIER[0]], a.get('stab')
    if STAB_HIER[0] not in v:
        return {'warmwasser': w, 'stab': ['weiss'] if alt == ['weiss'] else ['nein']}, None
    if not w:   # nichts sonst macht das Wasser warm: ohne Pufferspeicher ist das ein Elektroboiler
        return ({}, 'stab_woher') if a.get('puffer') in ('ja', 'weiss') else ({'warmwasser': ['eboiler']}, None)
    f = next(x for x in FRAGEN if x[0] == 'stab')
    b = bereinigen(dict({k: x for k, x in a.items() if k != 'stab'}, warmwasser=w))
    o = [k for k, _t2 in wahl(f, b) if k in ('puffer', 'boiler')] if f[5](b) else []
    if not o:   # der Heizstab im Elektroboiler oder in der Warmwasser-Waermepumpe gehoert zu ihr
        return ({'warmwasser': w}, None) if set(w) & {'eboiler', 'bwwp'} else ({}, 'stab_woher')
    fort = set(alt or ()) & {'puffer', 'boiler'} and not set(alt) & set(o)   # sein Speicher von heute ist weg: fragen, nie still in den anderen setzen
    return dict({'warmwasser': w}, **({'stab': o} if len(o) == 1 and not fort else {})), None


def bereinigen(a):
    """Wer zurueckblaettert und eine fruehere Antwort aendert, laesst spaetere stehen, die nicht mehr passen: sie fallen weg (und werden neu gefragt, wenn die Frage noch gilt)."""
    a = {k: v for k, v in a.items() if v is not None}
    while True:
        b = dict(a)
        for f in FRAGEN:
            if f[0] not in b or f[4] == 'zahl' and f[5](b):
                continue
            da = [w for w, _t2 in wahl(f, b)] if f[5](b) and f[4] != 'zahl' else []
            v = [x for x in b[f[0]] if x in da] if f[3] else b[f[0]] if b[f[0]] in da else None
            if v or (f[0] == 'strom' and f[5](b)):
                b[f[0]] = v
            else:
                del b[f[0]]
        if b == a:
            return a
        a = b


def fehlende(a):
    """Die Fragen, die dieses Haus noch beantworten muss (Liter duerfen leer bleiben)."""
    a = bereinigen(a)
    return [f[0] for f in offene(a) if a.get(f[0]) is None and f[0] != 'puffer_l']


def antwort_art(f, a, v):
    """AM_FELD_V1: (None, '') oder (Kennung des Fehlers am Feld, die Antwort, um die es geht): offen | liter | passt_nicht | allein."""
    if f[4] == 'zahl':
        return (None if v is None or (isinstance(v, (int, float)) and 30 <= v <= 20000) else 'liter'), ''
    da = dict(wahl(f, a)); vs = list(v) if f[3] else [v]
    if v is None or (f[3] and not vs and f[0] != 'strom'):
        return 'offen', ''
    if any(x not in da for x in vs):
        return 'passt_nicht', ''
    al = [x for x in vs if x in ALLEIN.get(f[0], ())]
    return ('allein', da[al[0]]) if al and len(vs) > 1 else (None, '')


def antwort_pruefen(f, a, v):
    """None oder der Klartext, warum die Antwort so nicht geht (Eingabepruefung im Dialog)."""
    if f[4] == 'zahl':
        return None if v is None or (isinstance(v, (int, float)) and 30 <= v <= 20000) else 'Bitte die Liter als Zahl zwischen 30 und 20 000, oder leer lassen.'
    da = dict(wahl(f, a)); vs = list(v) if f[3] else [v]
    if f[3] and not vs and f[0] != 'strom':
        return 'Bitte mindestens eine Antwort.'
    if any(x not in da for x in vs):
        return 'Diese Antwort passt nicht zu den anderen Angaben.'
    al = [x for x in vs if x in ALLEIN.get(f[0], ())]
    return '\u201e%s\u201c geht nur allein.' % da[al[0]] if al and len(vs) > 1 else None


def haus(a, ohne=()):
    """Antworten -> {'dinge': {id: Ding}, 'kanten': [Kante], 'offen': [Satz], 'l': Liter}. Rein; raet nie: 'Weiss ich nicht' bleibt als offen stehen.
    ohne = Kaesten, die Home Assistant hier nicht misst (Puffer ohne einen Fuehler, Akku ohne Ladestand): sie stehen im Bild, der Plan rechnet ohne sie. Heizt eine
    Waermepumpe allein ueber so einen Puffer, plant die App sie wie eine ohne Puffer: ihre Waerme kommt im Haus an.
    Dazu, was der Bewohner unter dem Bild gesagt hat: a['falsch'] und a['fehlt'] (stimmt_nicht)."""
    fa, fe = tuple(a.get('falsch') or ()), tuple(a.get('fehlt') or ())
    a = bereinigen(a); h, w, s, t = _h(a), _w(a), set(a.get('strom') or ()), _t(a)
    D, K = {}, []

    def ding(i, name, art, seite, regelt=None, groesse=None, misst=None, mehr=()):
        D[i] = {'id': i, 'name': name, 'art': art, 'seite': seite, 'regelt': regelt, 'groesse': groesse, 'misst': misst, 'erg': [m for m in mehr if m]}

    def kante(von, ziele, seite, erg=None, beide=False):
        for r, z in enumerate(ziele):
            K.append({'von': von, 'nach': z, 'seite': seite, 'rang': r + 1 if len(ziele) > 1 else 0, 'erg': erg, 'beide': beide})
    puffer, boiler, zweiter, p_offen = _puffer(a), _boiler(a), _zweiter(a), a.get('puffer') == 'weiss' and not _puffer(a)
    solar = 'solar' in w; so = a.get('solar') if solar else None
    if solar and so is None:   # nicht gefragt: eindeutig
        so = 'puffer' if puffer and not _haupt(a) else 'boiler'
    if 'heizung' in w:
        z_ = h & set(ZENTRAL); bw = set(a.get('boiler_wer') or (z_ if not puffer and len(z_) == 1 else ('weiss',)))   # nur eine Heizung und kein Puffer: nicht gefragt, eindeutig
    else:
        bw = set()
    ww_puffer = puffer and ('kombi' in w or (solar and so == 'puffer' and not boiler and not zweiter))   # Duschwasser direkt aus dem Heizwasser-Behaelter
    # Abnehmer und Speicher der Waerme
    if h or puffer:
        ding('haus', 'Heizung im Haus', 'verbraucher', 'waerme')
    if a.get('neben') == 'ja':
        ding('nebengebaeude', 'Nebengeb\u00e4ude', 'verbraucher', 'waerme')
    if w:
        ding('dusche', 'Warmwasser', 'verbraucher', 'waerme', mehr=('offen' if w == {'weiss'} else None,))
    if puffer:
        l = a.get('puffer_l')
        ding('puffer', 'Pufferspeicher', 'speicher', 'waerme', groesse=zahl(l) + ' l' if l else None, mehr=('groesse',))
        for x in ['haus'] + (['nebengebaeude'] if 'nebengebaeude' in D else []):
            kante('puffer', (x,), 'waerme')
        if ww_puffer:
            kante('puffer', ('dusche',), 'waerme', 'puffer_ww')
        if boiler and 'puffer' in bw:
            kante('puffer', ('warmwasser',), 'waerme', 'puffer_ww')
    ww_offen = 'weiss' in w or 'weiss' in bw or (bool(bw) and p_offen)
    if boiler:
        ding('warmwasser', 'Warmwasserspeicher', 'speicher', 'waerme', mehr=('offen' if ww_offen else None,)); kante('warmwasser', ('dusche',), 'waerme')
    wer = set() if ww_offen else bw
    # Erzeuger
    gross = [(k, n) for k, n in ANDERE if k in h and not (k == 'strom' and 'puffer' in t and h <= {'strom', 'ofen'})]   # heizt nur Strom und steckt er im Behaelter, ist er der Heizstab (Elektrokessel)
    for i, k, n, reg in (('waermepumpe', 'wp', 'W\u00e4rmepumpe', 'app'), ('holzkessel', 'holz', 'Holzkessel', 'hand')):
        if k in h:
            z = (('warmwasser',) if k in wer else ()) + (('puffer',) if puffer else ('haus',))
            ding(i, n, 'erzeuger', 'waerme', reg, misst='zaehler2' if k == 'wp' and a.get('zaehler') == 'ja' else None,
                 mehr=('offen' if p_offen else None, {'ja': 'zaehler2', 'kaskade': 'kaskade'}.get(a.get('zaehler')) if k == 'wp' else None, 'neben_anderer' if h & set(SELBST) else None))
            kante(i, z, 'waerme', None if (z in KETTEN[i] if puffer else i == 'waermepumpe' and z in DIREKT) else 'andere')
    if gross:   # Heizungen, die sich selbst regeln: ein Kasten, genau benannt
        ding('andere', ' + '.join(n for _k, n in gross), 'erzeuger', 'waerme', 'selbst', mehr=('andere',))
        zentral = bool(h & set(SELBST)); D['andere']['heizung'] = zentral   # Strom direkt (Infrarot, Nachtspeicher) heizt einzelne Raeume, nicht das Heizwasser
        for x in (('warmwasser',) if wer & {'gas', 'pellet', 'fern'} else ()) + (('puffer',) if puffer and zentral else ('haus',)):
            kante('andere', (x,), 'waerme', 'andere')
    if 'ohne' in w:
        ding('durchlauf', 'Therme/Durchlauferhitzer', 'erzeuger', 'waerme', 'selbst', mehr=('andere',)); kante('durchlauf', ('dusche',), 'waerme', 'andere')
    if 'ofen' in h:   # waermt nur den Raum, nie den Speicher
        ding('ofen', 'Ofen im Raum', 'erzeuger', 'waerme', 'hand', mehr=('andere',)); kante('ofen', ('haus',), 'waerme', 'andere')
    if 'eboiler' in w and not zweiter or t & {'puffer', 'boiler', 'wo'}:
        z = (('warmwasser',) if 'eboiler' in w and not zweiter or 'boiler' in t else ()) + (('puffer',) if 'puffer' in t and puffer else ()) or (('puffer',) if puffer else ('warmwasser',) if boiler else ('haus',))
        reg = a.get('stab_regelt') or 'offen'
        if 'eboiler' in w and not zweiter:
            D['warmwasser']['name'] = 'Elektroboiler'
        ding('heizstab', 'Heizstab', 'erzeuger', 'waerme', reg, zahl(a['stab_kw']) + ' kW' if a.get('stab_kw') else None, 'eigen',
             ('thermostat' if reg == 'thermostat' else None, 'offen' if reg == 'offen' or 'wo' in t else None, None if a.get('stab_kw') else 'stab_kw'))
        kante('heizstab', z, 'waerme', None if z in KETTEN['heizstab'] else 'ventil' if len(z) > 1 else 'offen')
    if zweiter:
        ding('eboiler', 'Elektroboiler', 'erzeuger', 'waerme', 'thermostat', misst='haus', mehr=('zweiter_boiler',)); kante('eboiler', ('dusche',), 'waerme', 'zweiter_boiler')
    if solar:
        z = (('warmwasser',) if so in ('beide', 'boiler') or (so == 'weiss' and _haupt(a)) else ()) + (('puffer',) if so in ('beide', 'puffer') and puffer else ()) or ('puffer',)
        ding('solarthermie', 'Solarthermie', 'erzeuger', 'waerme', 'selbst', mehr=('offen' if so == 'weiss' else None,))
        kante('solarthermie', z, 'waerme', None if puffer else 'solar_allein')
    if 'bwwp' in w:
        ding('bwwp', 'Warmwasser-W\u00e4rmepumpe', 'erzeuger', 'waerme', a.get('bwwp_regelt') or 'offen', misst='eigen', mehr=('bwwp',)); kante('bwwp', ('warmwasser',), 'waerme')
    # Strom: alles haengt am Hausnetz
    ding('hausnetz', 'Hausnetz', 'schiene', 'strom')
    ding('netz', 'Stromnetz', 'quelle', 'strom', groesse={'fest': 'fester Preis', 'zeiten': 'Tag/Nacht-Preis', 'dynamisch': 'dynamischer Tarif'}.get(a.get('vertrag')))
    kante('netz', ('hausnetz',), 'strom', beide=True)
    if 'pv' in s:
        ding('pv', 'PV', 'quelle', 'strom'); kante('pv', ('hausnetz',), 'strom')
    for k, i, n in (('akku', 'hausakku', 'Hausakku'), ('steck', 'zusatzakku', 'Zusatzakku')):
        if k in s:
            ding(i, n, 'speicher', 'strom', 'app', mehr=('groesse',) if k == 'akku' else ()); kante(i, ('hausnetz',), 'strom', beide=True)
    if 'steck' in s and a.get('steck_pv') == 'ja':
        ding('pv_zusatzakku', 'Solarmodule am Zusatzakku', 'quelle', 'strom'); kante('pv_zusatzakku', ('zusatzakku',), 'strom')
    if 'wallbox' in s:
        ding('auto', 'Auto an der Wallbox', 'verbraucher', 'strom', 'evcc'); kante('hausnetz', ('auto',), 'strom')
    if 'kabel' in s and 'wallbox' not in s and a.get('kabel_misst') == 'ja':
        ding('auto', 'Auto am Ladekabel', 'verbraucher', 'strom', 'hand', misst='eigen'); kante('hausnetz', ('auto',), 'strom')
    elif 'kabel' in s:
        ding('auto_kabel', 'Auto am Ladekabel', 'verbraucher', 'strom', 'hand', misst='haus', mehr=('kabel',)); kante('hausnetz', ('auto_kabel',), 'strom', 'kabel')
    ding('haushalt', 'Haushalt und Ger\u00e4te', 'verbraucher', 'strom'); kante('hausnetz', ('haushalt',), 'strom')
    for i in ('waermepumpe', 'heizstab', 'bwwp', 'eboiler'):
        if i in D:
            kante('hausnetz', (i,), 'strom', 'zaehler2' if D[i]['misst'] == 'zaehler2' else None)
    if puffer and 'weiss' in t and not any(k['nach'] == 'puffer' for k in K):   # STAB_UNKLAR_V1 (22.12.2026, Zweitpruefer): nur Strom oder Ofen angekreuzt, ein Behaelter, und ob ein Heizstab darin steckt, weiss er nicht --
        D['puffer']['erg'].append('offen')   # das ist eine offene Antwort, kein Widerspruch (der Dialog kam sonst nicht weiter)
    for i in ohne:
        if i in D:
            D[i]['erg'].append('fuehler')
    if 'puffer' in ohne and 'puffer' in D and not h & {'holz', *SELBST}:
        for k in K:
            if k['von'] == 'waermepumpe' and k['nach'] == 'puffer':
                k['gilt'], k['erg'] = 'haus', None   # das Bild zeigt den Weg, den die Rohre nehmen; der Plan rechnet ohne den Behaelter
    fr = [f[0] for f in offene(a)]
    H = {'dinge': D, 'kanten': K, 'offen': [k for k in OFFEN if k in fr and _weiss(a.get(k)) and (k != 'puffer' or p_offen)], 'l': a.get('puffer_l') or (VOL_VORGABE if puffer else None), 'netz': a.get('netz') or 'nach_preis',
            'ohne_groesse': [k for k in ('puffer_l', 'stab_kw', 'akku_kw') if not a.get(k)], 'stab_kw': a.get('stab_kw') or STAB_KW, 'akku_kw': a.get('akku_kw') or AKKU_KW, 'zapf': a['personen'] * ZAPF_PERSON if a.get('personen') else ZAPF}
    return stimmt_nicht(H, fa, fe) if fa or fe else H


def _ziel(k):
    """Wohin der Pfeil k fuer den Plan zeigt."""
    return k.get('gilt') or k['nach']


def _weiss(x):
    return bool({'weiss', 'offen', 'wo'} & (set(x) if isinstance(x, (list, tuple, set)) else {x}))


OFFEN = {   # 'Weiss ich nicht' verschwindet nie still: der Satz unter dem Bild sagt, was offen ist und was die App so lange nicht tut
    'puffer': 'Ob es einen Pufferspeicher gibt. Solange plant die App die Heizung nicht.', 'warmwasser': 'Wie das Warmwasser erzeugt wird. Solange plant die App es nicht.',
    'boiler_wer': 'Was den Warmwasserspeicher heizt. Solange plant die App ihn nicht.', 'stab': 'Ob und wo ein Heizstab steckt. Solange plant die App ihn nicht.',
    'stab_regelt': 'Wer den Heizstab schaltet. Solange plant und schaltet die App ihn nicht.', 'solar': 'Was die Solarthermie heizt. Solange plant die App sie nicht.',
    'bwwp_regelt': 'Wer die Warmwasser-W\u00e4rmepumpe schaltet. Solange schaltet die App sie nicht.'}
GROESSE = {   # fehlende Groessen -> (Kasten, Satz); gesagt nur, wo der Kasten geplant ist
    'puffer_l': ('puffer', 'Wie gro\u00df der Pufferspeicher ist. Solange rechnet die App mit %s Litern.' % zahl(VOL_VORGABE)), 'stab_kw': ('heizstab', 'Wie viel kW der Heizstab hat. Solange rechnet die App mit %s.' % zahl(STAB_KW)),
    'akku_kw': ('hausakku', 'Mit wie viel kW der Akku l\u00e4dt. Solange rechnet die App mit %s.' % zahl(AKKU_KW))}


def noch_offen(H):
    """-> {Kennung: Satz}: was der Bewohner noch klaeren sollte."""
    g = einstufen(H); r = {k: OFFEN[k] for k in H['offen']}
    r.update({k: s + (' Bei Holz r\u00e4t sie dann eher zu oft zum Einheizen.' if k == 'puffer_l' and g.get('holzkessel', 1) is None else '') for k, (i, s) in GROESSE.items() if k in H['ohne_groesse'] and i in H['dinge'] and g[i] is None})
    return r


def nur_messen(H, ids=()):
    """EIGEN_HIER_V1: diese Kaesten kann hier niemand schalten: die App rechnet mit ihrer Messung und plant sie nicht. -> H"""
    for i in ids:
        if i in H['dinge']:
            H['dinge'][i]['regelt'] = 'misst'
    return H


def waehlbar(H):
    """Die Kaesten, die der Bewohner unter dem Bild als falsch markieren kann. Raeume, Duschwasser, Netz und Haushalt gibt es immer."""
    return [i for i in H['dinge'] if i not in ('netz', 'hausnetz', 'haushalt', 'haus', 'dusche')]


def stimmt_nicht(H, ids=(), fehlt=()):
    """Die Antwort auf "Etwas stimmt nicht": markierte Kaesten zeigt die App nur -- sie plant und schaltet sie nicht, und nichts, was an ihnen haengt.
    fehlt = [(Name, 'haus' | 'raum' | 'dusche' | 'strom')]: was der Bewohner vermisst. Heizt es das ganze Haus mit, gilt es als zweite Heizung; einen Raum oder Duschwasser zeigt das Bild; sonst steckt es im Hausverbrauch."""
    D, K = H['dinge'], H['kanten']
    for i in ids:
        if i in waehlbar(H):
            D[i]['erg'].append('offen'); D[i]['falsch'] = True
    for n, (name, was) in enumerate(fehlt):
        i = 'fehlt%d' % (n + 1); warm = was != 'strom'
        D[i] = {'id': i, 'name': name, 'art': 'erzeuger' if warm else 'verbraucher', 'seite': 'waerme' if warm else 'strom', 'regelt': 'offen' if warm else None, 'groesse': None, 'misst': 'haus', 'erg': ['fehlt'], 'heizung': was == 'haus'}
        kalt = was == 'haus' and 'puffer' in D and not any(k['nach'] == 'puffer' for k in K)   # STAB_UNKLAR_V1: was fehlt, heizt den Beh\u00e4lter, den sonst nichts warm macht
        von, nach = (i, 'dusche' if was == 'dusche' else 'puffer' if kalt else 'haus') if warm else ('hausnetz', i)
        K.append({'von': von, 'nach': nach, 'seite': 'waerme' if warm else 'strom', 'rang': 0, 'erg': 'fehlt', 'beide': False})
        if warm and nach not in D:
            D[nach] = {'id': nach, 'name': {'haus': 'Heizung im Haus', 'dusche': 'Warmwasser'}[nach], 'art': 'verbraucher', 'seite': 'waerme', 'regelt': None, 'groesse': None, 'misst': None, 'erg': []}
    return H


SPERRE = ('offen', 'fuehler', 'thermostat', 'zaehler2', 'ventil', 'solar_allein', 'andere', 'kabel', 'zweiter_boiler', 'fehlt')   # damit steht ein Kasten im Bild, aber nicht im Plan


def einstufen(H):
    """-> {id: None (geplant) oder der Grund, warum die App den Kasten nur zeigt}. Eine Wahrheit fuer Standort, Saetze und Bild."""
    D, K = H['dinge'], H['kanten']; g = {}
    for i, d in D.items():
        e = [x for x in d['erg'] if x in SPERRE] + [k['erg'] for k in K if k['von'] == i and k['seite'] == d['seite'] == 'waerme' and k['erg'] in SPERRE]
        g[i] = {'offen': 'so nicht best\u00e4tigt' if d.get('falsch') else 'eine Antwort fehlt', 'fuehler': 'Home Assistant hat hier keinen Messwert von ihm', 'thermostat': 'er heizt nach seinem Thermostat', 'zaehler2': 'sie hat eine eigene Stromrechnung', 'ventil': 'zwei Speicher an einem Heizstab plant die App noch nicht',
                'solar_allein': 'ohne Pufferspeicher kann die App sie nicht planen', 'andere': 'regelt sich selbst' if d['regelt'] == 'selbst' else 'von Hand, nur im Raum' if i == 'ofen' else 'kein Pufferspeicher',
                'kabel': 'die App sagt nur, wann es g\u00fcnstig ist', 'zweiter_boiler': 'die App plant nur einen Warmwasserspeicher und einen Heizstab', 'fehlt': 'von dir erg\u00e4nzt'}[e[0]] if e else None
    if 'bwwp' in D and g['bwwp'] is None and (D['bwwp']['regelt'] != 'app' or D['warmwasser'].get('falsch')):   # ein eigenes Geraet: geplant nur, wenn die App es schalten kann; im Waermeplan steht es nie
        g['bwwp'] = 'Warmwasserspeicher: plant die App nicht' if D['bwwp']['regelt'] == 'app' else 'sie regelt sich selbst' if D['bwwp']['regelt'] == 'thermostat' else 'eine Antwort fehlt'
    alt = None
    while alt != g:   # bis nichts mehr kippt (hoechstens so oft, wie es Kaesten gibt: aus geplant wird gezeigt, nie zurueck)
        alt = dict(g)
        # Zweite Heizung: was das Haus warm haelt, ohne im Plan zu stehen, verfaelscht ihn. Der Plan riete falsch zum Einheizen und rechnete einer Waermepumpe ohne Behaelter den ganzen Bedarf zu.
        zweite = [D[i]['name'] for i in D if D[i].get('heizung')]
        if 'waermepumpe' in D and g['waermepumpe'] is None and ('puffer' not in D or 'fuehler' in D['puffer']['erg']) and (zweite or 'holzkessel' in D):
            g['waermepumpe'] = 'wann %s heizt, wei\u00df die App nicht; ohne Pufferspeicher kann sie beide nicht zusammen planen' % ' + '.join(zweite or [D['holzkessel']['name']])
        if g.get('waermepumpe'):
            zweite.append(D['waermepumpe']['name'])
        if 'holzkessel' in D and g['holzkessel'] is None and zweite:
            g['holzkessel'] = '%s heizt mit, ohne dass die App es plant; deshalb r\u00e4t sie nicht zum Einheizen' % ' + '.join(zweite)
        for i in ('waermepumpe', 'holzkessel', 'heizstab', 'solarthermie'):   # was an einem nicht geplanten Speicher haengt, plant die App auch nicht
            weg = [_ziel(k) for k in K if k['von'] == i and k['seite'] == 'waerme' and g.get(_ziel(k))]
            if i in D and g[i] is None and weg:
                g[i] = 'den %s plant die App hier nicht' % D[weg[0]]['name']
        for i in ('puffer', 'warmwasser', 'haus', 'nebengebaeude', 'dusche'):   # ein Speicher oder Abnehmer ohne geplante Quelle steht nur im Bild (und verlangt keine Fuehler)
            quelle = [k['von'] for k in K if _ziel(k) == i and k['seite'] == 'waerme' and g[k['von']] is None]
            if i == 'warmwasser':   # die kleine Waermepumpe ist ein Geraet, kein Erzeuger des Waermeplans
                quelle = [x for x in quelle if x != 'bwwp']
            if i in ('puffer', 'haus', 'nebengebaeude'):   # Heizstab und Solar allein tragen das Haus nicht: der Plan kennte die Hauptheizung nicht und meldete Waerme als fehlend
                quelle = [x for x in quelle if x not in ('heizstab', 'solarthermie')]
            if i in D and g[i] is None and not quelle:
                g[i] = 'was %s warm h\u00e4lt, plant die App nicht' % ('ihn' if D[i]['art'] == 'speicher' else 'es') if i != 'warmwasser' or 'bwwp' not in D or g['bwwp'] else 'um ihn k\u00fcmmert sich die Warmwasser-W\u00e4rmepumpe'
        if 'solarthermie' in D and g['solarthermie'] is None and g.get('puffer', 'fehlt'):
            g['solarthermie'] = 'den Pufferspeicher plant die App hier nicht' if 'puffer' in D else 'ohne Pufferspeicher kann die App sie nicht planen'
    return g


def anzeigen(H):
    """BWWP_SPEICHER_V1 (25.12.2026, zweiter Standort: "er l\u00e4sst den Speicher ungesteuert"): einstufen fuer Bild und Saetze. Schaltet die App die Warmwasser-Waermepumpe, gehoert deren
    Speicher dazu: die App fuellt ihn ueber sie. Im Waermeplan steht er trotzdem nicht, darum bleibt einstufen (Standort, Pflicht-Fuehler), wie es ist."""
    D, g = H['dinge'], dict(einstufen(H))
    if 'bwwp' in D and g.get('warmwasser') and [k['von'] for k in H['kanten'] if k['nach'] == 'warmwasser' and k['seite'] == 'waerme'] == ['bwwp']:
        if g['bwwp'] is None:
            g['warmwasser'] = None
            if g.get('dusche') and {k['von'] for k in H['kanten'] if k['nach'] == 'dusche'} == {'warmwasser'}:
                g['dusche'] = None
        elif D['bwwp']['regelt'] == 'thermostat':
            g['warmwasser'] = 'die Warmwasser-W\u00e4rmepumpe h\u00e4lt ihn selbst warm'
    return g


def netz(H, g):
    """Die Antwort zum Netzstrom, wie sie gilt: "nie" nur, solange unter dem Bild weder die andere Heizung noch die Solarmodule wegfielen."""
    D = H['dinge']; andere = any((D[i].get('heizung') or i == 'holzkessel') and not D[i].get('falsch') for i in D)
    return 'nie' if H['netz'] == 'nie' and andere and 'pv' in D and g['pv'] is None else 'nach_preis'


ZAEHLER_FRAGE = ('Also einen W\u00e4rmepumpentarif. Bei Ja zeigt die App sie vorerst nur und plant sie nicht.', (('nein', 'Nein', None), ('ja', 'Ja', None)))   # passend(): ohne Photovoltaik gibt es keine Kaskade (KASKADE_V1)
STAB_FRAGE = ('Wann heizt der Heizstab?', 'Wann heizt der Elektroboiler?')   # passend(): nur einer von beiden
PLAETZE = ('netz', 'pv', 'hausakku', 'zusatzakku', 'pv_zusatzakku', 'auto', 'puffer', 'warmwasser', 'haus', 'nebengebaeude', 'waermepumpe', 'holzkessel', 'heizstab', 'solarthermie')   # diese Kaesten sind im Datenmodell Plaetze


def standort(H):
    """Schema -> {'plaetze', 'kennwerte' (je Platz), 'ziele', 'geraete' {Kasten: Vorlage im Katalog}, 'nachgeheizt' [Speicher] (folgt aus nur_gezeigt: haelt), 'nur_gezeigt'}: das Datenmodell nach den Plan-Ergaenzungen (volumen_l, puffer.speicher = Boiler). ids = Platz-Namen."""
    D, K, g = H['dinge'], H['kanten'], einstufen(H)
    pl = {i for i in D if i in PLAETZE and g[i] is None}
    kw, zi = {}, {}
    wege = [k['von'] for k in K if k['nach'] == 'dusche' and k['von'] in pl]; je = round(H['zapf'] / max(1, len(wege)), 1)   # der Bedarf an Duschwasser zaehlt je Haus einmal: Kombispeicher und Boiler teilen ihn sich; was nur gezeigt wird, mindert ihn nicht
    if 'hausakku' in pl:
        kw['hausakku'] = {'lade_kw': H['akku_kw'], 'entlade_kw': H['akku_kw']}
    if 'warmwasser' in pl and je != ZAPF:
        kw['warmwasser'] = {'zapf_kwh_tag': je}
    if 'puffer' in pl:
        kw['puffer'] = {'volumen_l': H['l']}
        if any(k['von'] == 'puffer' and k['nach'] == 'warmwasser' for k in K) and 'warmwasser' in pl:
            kw['puffer']['speicher'] = 'warmwasser'
        if 'puffer' in wege:
            kw['puffer']['zapf_kwh_tag'] = je
    for i in ('waermepumpe', 'heizstab', 'holzkessel', 'solarthermie'):
        if i in pl:
            z = tuple(_ziel(k) for k in K if k['von'] == i and k['seite'] == 'waerme')
            kw[i] = {} if z == ('warmwasser', 'haus') else {'speicher': ','.join(z)}   # WP ohne Puffer: ohne Kennwert heizt sie Haus und Boiler (DIREKT_PAAR_V1)
    if 'heizstab' in pl:
        kw['heizstab']['p_kw'] = H['stab_kw']
    if 'waermepumpe' in pl:   # nie still die Vorgabe des Katalogs (nie): eine Waermepumpe, die allein heizt, braucht das Netz
        zi['netz_fuer_wp'] = netz(H, g) if 'puffer' in pl else 'grundbedarf'
    KL = {'erzeuger': 'wandler'}   # im Bild der App heissen die Erzeuger Wandler
    strom = {k['nach'] for k in K if k['von'] == 'hausnetz'} | {'heizstab', 'bwwp', 'eboiler'}

    def haelt(i):   # haelt dieser ungeplante Kasten einen Speicher von selbst warm? Holz von Hand, Solarplatten und ein Heizstab nach Sonne tun es nicht
        if i == 'puffer':   # er gibt weiter, was ihn heizt
            return any(haelt(k['von']) for k in K if _ziel(k) == 'puffer')
        return i not in pl and (i in ('andere', 'waermepumpe', 'bwwp') or i == 'heizstab' and D[i]['regelt'] == 'thermostat')

    def zeige(i):   # von: was die App plant oder schaltet und doch in diesen nur gezeigten Kasten heizt -- sonst zeichnete das Dashboard den Weg des Plans statt des Hauses
        return {'id': i, 'name': D[i]['name'], 'nach': [k['nach'] for k in K if k['von'] == i and k['nach'] != 'hausnetz'], 'von': [k['von'] for k in K if k['nach'] == i and k['seite'] == 'waerme' and g[k['von']] is None],
                'grund': g[i], 'haelt': haelt(i), 'klasse': KL.get(D[i]['art'], D[i]['art']), 'strom': i in strom}
    nach = sorted({_ziel(k) for k in K if _ziel(k) in pl & {'puffer', 'warmwasser'} and k['seite'] == 'waerme' and haelt(k['von'])})   # dort meldet der Plan weder Reichweite noch Luecke
    return {'plaetze': pl, 'kennwerte': kw, 'ziele': zi, 'nachgeheizt': nach, 'geraete': {'bwwp': 'ww_waermepumpe'} if 'bwwp' in D and g['bwwp'] is None else {}, 'nur_gezeigt': [zeige(i) for i in D if g[i] and i != 'dusche']}   # Duschwasser hat keinen Platz im Datenmodell


# ---------------------------------------------------------------- in der Einrichtung (EINRICHTUNG_V28): Fragen in Runden, Antworten als Text, Rueckweg vom Standort
BRAUCHT = {   # Frage -> die Fragen, von denen abhaengt, ob und mit welchen Antworten sie kommt (der Selbsttest rechnet es nach)
    'heizung': (), 'strom': (), 'vertrag': (), 'puffer': ('heizung',), 'puffer_l': ('puffer',), 'warmwasser': ('heizung', 'puffer'), 'boiler_wer': ('heizung', 'puffer', 'warmwasser', 'stab'),
    'solar': ('puffer', 'warmwasser', 'stab'), 'stab': ('puffer', 'warmwasser'), 'stab_regelt': ('warmwasser', 'solar', 'stab'), 'bwwp_regelt': ('warmwasser',), 'neben': ('heizung', 'puffer', 'warmwasser', 'stab'),
    'steck_pv': ('strom',), 'kabel_misst': ('strom',), 'zaehler': ('heizung', 'strom'), 'netz': ('heizung', 'zaehler', 'puffer', 'warmwasser', 'stab', 'boiler_wer', 'strom')}
WARTET = {'neben': ('puffer',), 'boiler_wer': ('warmwasser', 'puffer'), 'solar': ('warmwasser', 'stab')}   # kuerzer als BRAUCHT: hier haengt nur an einem "Weiss ich nicht" beim Puffer noch mehr; loest das spaeter die Frage aus, kommt sie in der naechsten Runde
SEITE_MAX = 4   # so viele Fragen stehen hoechstens zusammen
OHNE_RUNDE = ('puffer_l',)   # die Liter fragt die Seite des Puffers, neben seinen Fuehlern
FEHLT_WAS = ('haus', 'raum', 'dusche', 'strom')
VOR = 'hb.'   # so stehen die Antworten am Standort (Schluessel antworten): hb.<frage> = 'a,b'


def passend(f, a):
    """Eine Frage aus FRAGEN so, wie sie zu den Antworten passt (22.12.2026, Leser: "Heizstab oder Elektroboiler?", obwohl nur eins angekreuzt war). Rein."""
    if f[0] == 'zaehler' and 'pv' not in (a.get('strom') or ()):
        return f[:2] + (ZAEHLER_FRAGE[0], f[3], ZAEHLER_FRAGE[1]) + tuple(f[5:])
    stab, eb = bool(_t(a) & {'puffer', 'boiler', 'wo'}), 'eboiler' in _w(a) and not _zweiter(a)
    return (f[0], STAB_FRAGE[eb]) + tuple(f[2:]) if f[0] == 'stab_regelt' and stab != eb else f


def runde(a):
    """-> die Fragen der naechsten Seite: gestellt, unbeantwortet, und alles, wovon sie abhaengen, ist beantwortet. Leer = fertig."""
    b = bereinigen(a); L = [f for f in offene(b) if b.get(f[0]) is None and f[0] not in OHNE_RUNDE]; auf = {f[0] for f in L}
    L = [f for f in L if not auf & (set(WARTET.get(f[0], BRAUCHT[f[0]])) - {f[0]})]
    th = thema(L)   # WORT_V2: je Seite ein Thema, das vordere zuerst
    return [passend(f, b) for f in L if thema([f]) == th][:SEITE_MAX]


def thema(L):
    """WORT_V2, rein: [Frage] -> das Thema der ersten (Ueberschrift der Seite), '' ohne Frage."""
    return next((n for n, F_ in THEMEN if L and L[0][0] in F_), '')


def zu_text(a):
    """Antworten -> {hb.<frage>: Text} (Mehrfachwahl mit Komma); dazu hb.falsch und hb.fehlt. Eine leere Mehrfachwahl (nichts davon) ist '-'."""
    r = {}
    for f in FRAGEN:
        v = a.get(f[0])
        if v is None:
            continue
        r[VOR + f[0]] = ','.join(v) or '-' if f[3] else zahl(v) if f[4] == 'zahl' else str(v)
    if a.get('falsch'):
        r[VOR + 'falsch'] = ','.join(a['falsch'])
    if a.get('fehlt'):
        r[VOR + 'fehlt'] = ';'.join('%s|%s' % (str(n).replace('|', '/').replace(';', ','), w) for n, w in a['fehlt'])
    return r


def aus_text(q):
    """{hb.<frage>: Text} (und beliebiges andere) -> Antworten; was keine Antwort dieser Frage ist, faellt weg."""
    a = {}
    for f in FRAGEN:
        v = (q or {}).get(VOR + f[0])
        if not isinstance(v, str) or not v:
            continue
        if f[4] == 'zahl':
            try:
                a[f[0]] = float(v.replace(',', '.'))
            except ValueError:
                pass
            continue
        da = {w for w, _t2, _n in f[4]}
        if f[3]:
            x = [y for y in v.split(',') if y in da]
            if x or (v == '-' and f[0] == 'strom'):
                a[f[0]] = x
        elif v in da:
            a[f[0]] = v
    fa = [x for x in str((q or {}).get(VOR + 'falsch') or '').split(',') if x]
    fe = [tuple(x.rsplit('|', 1)) for x in str((q or {}).get(VOR + 'fehlt') or '').split(';') if '|' in x and x.rsplit('|', 1)[1] in FEHLT_WAS]
    if fa:
        a['falsch'] = fa
    if fe:
        a['fehlt'] = fe
    return a


def kette_ohne(i, pl):
    """Wohin ein Erzeuger ohne Kennwert speicher heizt (so liest es der Plan) -> Tupel. pl = die Plaetze des Standorts."""
    if i == 'waermepumpe' and 'puffer' not in pl:
        return ('warmwasser', 'haus') if 'warmwasser' in pl else ('haus',)
    return ('warmwasser',) if i == 'heizstab' else ('puffer',)


def knapp(S):
    """standort() -> die Kennwerte, die am Standort stehen: ohne das, was der Plan ohne Kennwert genauso liest (kette_ohne), und ohne geschaetzte Groessen (die nennt der Mensch oder die Vorgabe des Plans)."""
    r = {}
    for i, d in S['kennwerte'].items():
        x = {k: v for k, v in d.items() if k not in ('volumen_l', 'lade_kw', 'entlade_kw', 'p_kw')}
        if i != 'puffer' and x.get('speicher') == ','.join(kette_ohne(i, S['plaetze'])):
            del x['speicher']
        if x:
            r[i] = x
    return r


def _wege(pl, kw):
    """Plaetze + Kennwerte -> {platz: Ziele seiner Waerme} und ob der Puffer selbst Duschwasser liefert: was zwei Standorte im Plan gleich macht."""
    W = {i: tuple(sorted([x for x in str((kw.get(i) or {}).get('speicher') or '').split(',') if x] or kette_ohne(i, pl))) for i in pl}
    return W, (kw.get('puffer') or {}).get('zapf_kwh_tag') is not None


def ergibt(a, pl, kw=None, ng=(), ohne=()):
    """Ergeben diese Antworten genau diesen Standort -- dieselben Plaetze, dieselben Wege der Waerme, dasselbe nur Gezeigte? (Das Netz gibt es immer.)"""
    S = standort(haus(a, ohne)); z = lambda L: sorted((str(x.get('id')), sorted(x.get('nach') or ()), heutig(x.get('grund')).replace('ohne Pufferspeicher kann die App sie nicht planen', 'den Pufferspeicher plant die App hier nicht')) for x in L or () if isinstance(x, dict))
    P, Q = set(S['plaetze']) - {'netz'}, set(pl or ()) - {'netz'}
    return P == Q and _wege(P, knapp(S)) == _wege(Q, kw or {}) and z(S['nur_gezeigt']) == z(ng)


EINZELN = ('boiler_wer', 'solar')   # VERKNUEPFT_V1 (22.12.2026): diese Fragen lassen sich unter Konfigurieren einzeln beantworten, ohne Entwurf und Uebernehmen
MEHR = 'Das \u00e4ndert mehr als nur, was den Warmwasserspeicher heizt.'
NUR_WP = 'Dann bliebe das Warmwasser ohne Sonne kalt: Den Warmwasserspeicher heizte nur noch die W\u00e4rmepumpe, und die darf keinen Strom aus dem Netz nehmen.'


def einzeln(a):
    """VERKNUEPFT_V1: Antworten -> die Fragen aus EINZELN, die dieses Haus zu sehen bekommt."""
    a = bereinigen(a)
    return [f for f in offene(a) if f[0] in EINZELN]


def umstellen(a, neu, ohne=(), nie=False):
    """VERKNUEPFT_V1, rein: heutige Antworten a, geaenderte neu ({frage: Antwort}) -> ({platz: Kennwert speicher, '' = es braucht keinen}, [Grund], [Satz]). Nur der Weg der
    Waerme darf sich aendern: kaeme ein Platz dazu, fiele einer weg oder zeigte die App etwas anderes nur an, steht ein Grund da und nichts gilt. nie = die Waermepumpe
    darf hier keinen Netzstrom nehmen. [Satz]: was sich im Bild des Hauses aendert."""
    alt, b = bereinigen(a), bereinigen(dict(a, **neu))
    H0, H1 = haus(alt, ohne), haus(b, ohne)
    S0, S1 = standort(H0), standort(H1)
    G = pruefe(H1)
    if not G and nie and _nie_geht(alt) and not _nie_geht(b):
        G = [NUR_WP]
    rest = lambda S: (S['plaetze'], S['nur_gezeigt'], S['nachgeheizt'], S['geraete'], {i: {k: w for k, w in d.items() if k != 'speicher'} for i, d in S['kennwerte'].items()})
    if not G and (rest(S0) != rest(S1) or H0['offen'] != H1['offen']):
        G = [MEHR]
    if G:
        return {}, G, []
    v0, v1 = knapp(S0), knapp(S1); sp = lambda v, i: (v.get(i) or {}).get('speicher') or ''
    T0 = saetze(H0)
    return {i: sp(v1, i) for i in sorted(S1['plaetze']) if sp(v0, i) != sp(v1, i)}, [], [x for x in saetze(H1) if x not in T0]


def auswahl(a, ohne=(), nie=False):
    """VERKNUEPFT_V1, rein: was sich an diesem Haus einzeln aendern laesst -> [(Frage, [(Wert, Text)])]. Durchgerechnet mit umstellen(): eine Frage steht nur da, wenn eine
    andere Antwort hier wirklich geht, und an ihr nur Antworten, mit denen das vorkommt, dazu immer die von heute (auch "Weiss ich nicht"). Leer: hier gibt es nichts zu waehlen."""
    from itertools import combinations, product
    a = bereinigen(a); F = einzeln(a)
    heute = {f[0]: tuple(a.get(f[0]) or ()) if f[3] else (a.get(f[0]),) for f in F}
    W = {f[0]: [w for w, _t2 in wahl(f, a) if w != 'weiss'] for f in F}
    arten = [[heute[f[0]]] + [x for n in range(1, len(W[f[0]]) + 1 if f[3] else 2) for x in combinations(W[f[0]], n) if set(x) != set(heute[f[0]])] for f in F]
    da = {f[0]: set() for f in F}
    for x in product(*arten):
        neu = {f[0]: v for f, v in zip(F, x) if v != heute[f[0]]}
        if any(set(v) - da[k] for k, v in neu.items()):   # sagt nichts Neues: nicht rechnen
            KN, G, _s = umstellen(a, {f[0]: list(neu[f[0]]) if f[3] else neu[f[0]][0] for f in F if f[0] in neu}, ohne, nie)
            if KN and not G:
                for k, v in neu.items():
                    da[k] |= set(v)
    return [(f, [(w, t) for w, t in wahl(f, a) if w in da[f[0]] or w in heute[f[0]]]) for f in F if da[f[0]]]


def weg_geht(i, kette, pl):
    """VERKNUEPFT_V1, rein: rechnet der Plan diesen Kennwert speicher am Platz i ('' = keiner) bei diesen Plaetzen? -> None oder der Grund."""
    if i not in KETTEN and i != 'puffer':
        return 'an diesem Platz gibt es keinen Weg der W\u00e4rme'
    if kette == '':
        return None
    z = tuple(kette.split(',')); da = (('warmwasser',),) if i == 'puffer' else KETTEN[i] if 'puffer' in pl else DIREKT if i == 'waermepumpe' else (('warmwasser',),)
    return None if z in da and set(z) <= set(pl) else 'diesen Weg rechnet der Plan nicht'


def aus_standort(pl, kw=None, ng=(), ziele=None, mehr=None, ohne=()):
    """Der Rueckweg (_lesen), geprueft: ergibt das Gelesene den Standort nicht genau, werden die wenigen Antworten durchprobiert, die der Standort nicht eindeutig zeigt
    (Behaelter unbekannt, wer den Boiler heizt, die kleine Waermepumpe als Geraet). Findet sich nichts, bleibt das Gelesene."""
    r = _lesen(pl, kw, ng, ziele, mehr)
    rein = lambda x: dict(bereinigen({k: v for k, v in x.items() if k not in ('falsch', 'fehlt')}), **{k: x[k] for k in ('falsch', 'fehlt') if k in x})
    a = rein(r)
    if r.get('warmwasser') is None or ergibt(a, pl, kw, ng, ohne):
        return a
    w = r['warmwasser']; plus = lambda *x: [k for k, _t2, _n in next(f for f in FRAGEN if f[0] == 'warmwasser')[4] if k in (set(w) | set(x)) - {'weiss'}]
    hs = next((x.get('nach') or () for x in ng or () if isinstance(x, dict) and x.get('id') == 'heizstab'), ())
    hs = [k for k, i in (('puffer', 'puffer'), ('boiler', 'warmwasser')) if i in hs]   # ein Heizstab im Boiler liest sich auch als Elektro-Boiler
    for st in [r.get('stab')] + ([['wo']] if r.get('stab') != ['nein'] else []) + ([hs] if hs and hs != r.get('stab') else []):
        for pu in [r.get('puffer')] + [x for x in ('weiss', 'nein') if r.get('puffer') not in (x, 'ja', None)]:
            for ww in (w, plus('heizung'), ['weiss'], plus('bwwp'), plus('heizung', 'bwwp'), [x for x in w if x != 'bwwp'], [x for x in w if x != 'eboiler'], [x for x in plus('bwwp') if x != 'eboiler']):
                for wer in (r.get('boiler_wer'), ['weiss']):
                    b = rein(dict(r, puffer=pu, warmwasser=ww, boiler_wer=wer, stab=st, bwwp_regelt=r.get('bwwp_regelt') or 'app'))
                    if ww and ergibt(b, pl, kw, ng, ohne):
                        return b
    return a


ALTE_WORTE = (('Heizwasser-Beh\u00e4lter', 'Pufferspeicher'), ('Elektro-Boiler', 'Elektroboiler'), ('Boiler', 'Warmwasserspeicher'), ('zwei Beh\u00e4lter', 'zwei Speicher'), ('kleine W\u00e4rmepumpe', 'Warmwasser-W\u00e4rmepumpe'), ('Solarplatten (Wasser)', 'Solarthermie'),
              ('Solarmodule am Steckdosenakku', 'Solarmodule am Zusatzakku'), ('Steckdosenakku', 'Zusatzakku'), ('Zweites Geb\u00e4ude', 'Nebengeb\u00e4ude'), ('Duschwasser', 'Warmwasser'),
              ('Pufferspeicher: plant die App nicht', 'den Pufferspeicher plant die App hier nicht'), ('Warmwasserspeicher: plant die App nicht', 'den Warmwasserspeicher plant die App hier nicht'), ('Elektroboiler: plant die App nicht', 'den Elektroboiler plant die App hier nicht'),
              ('die App plant sie nur mit geplantem Pufferspeicher', 'ohne Pufferspeicher kann die App sie nicht planen'))   # der letzte Satz ist neu, nicht nur umbenannt: nach den W\u00f6rtern


def heutig(t):
    """WORT_V2, rein: Name oder Grund aus einem Standort, der noch mit den Woertern bis Paket 43 gespeichert ist -> mit den heutigen. Sonst unveraendert."""
    t = str(t or '')
    for a, b in ALTE_WORTE:
        t = t.replace(a, b)
    return t


def _lesen(pl, kw=None, ng=(), ziele=None, mehr=None):
    """Der Rueckweg: Plaetze, Kennwerte (speicher, zapf_kwh_tag) und nur_gezeigt eines Standorts -> die Antworten, die ihn ergeben. Was der Standort nicht sagt, bleibt ungefragt
    (dann stellt die Einrichtung die Frage). mehr = {'geraete': bool, 'vertrag': wert, 'stab_app': bool, 'kabel': bool}: was nur die Rollen und Stellwege zeigen. Rein."""
    pl, kw, mehr = set(pl or ()), kw or {}, mehr or {}
    N = {x['id']: x for x in ng or () if isinstance(x, dict) and isinstance(x.get('id'), str)}
    grund = lambda i: heutig((N.get(i) or {}).get('grund'))
    da = lambda i: i in pl or i in N
    offen = einstufen({'dinge': {'x': {'id': 'x', 'erg': ['offen'], 'seite': 'strom', 'regelt': None}}, 'kanten': []})['x']

    def nach(i):
        if i in N:
            return tuple(x for x in N[i].get('nach') or () if isinstance(x, str))
        if i not in pl:
            return ()
        s = str((kw.get(i) or {}).get('speicher') or '')
        if i == 'puffer':
            return tuple(x for x in s.split(',') if x) + (('dusche',) if (kw.get(i) or {}).get('zapf_kwh_tag') is not None else ())
        return tuple(x for x in s.split(',') if x) or kette_ohne(i, pl)
    a = {}
    andere = [k for k, n in ANDERE if n in str((N.get('andere') or {}).get('name') or '').split(' + ')]
    h = [k for k, i in (('wp', 'waermepumpe'), ('holz', 'holzkessel')) if da(i)] + andere + (['ofen'] if 'ofen' in N else [])
    if not set(h) - {'ofen'} and da('puffer') and 'puffer' in nach('heizstab'):
        h = ['strom'] + h
    if h:
        a['heizung'] = [k for k, _t2, _n in FRAGEN[0][4] if k in h]
    if da('puffer'):
        a['puffer'] = 'ja'
    elif h:
        a['puffer'] = 'weiss' if offen in (grund('waermepumpe'), grund('holzkessel')) else 'nein'
    w, wer = set(), set()
    if da('warmwasser'):
        wer = {k for k, i in (('puffer', 'puffer'), ('wp', 'waermepumpe'), ('holz', 'holzkessel')) if 'warmwasser' in nach(i)} | ({k for k in andere if k in SELBST} if 'warmwasser' in nach('andere') else set())
        if wer:
            w.add('heizung')
        elif grund('warmwasser') == offen and 'warmwasser' not in nach('solarthermie'):
            w.add('heizung' if set(h) & set(ZENTRAL) and next(f for f in FRAGEN if f[0] == 'boiler_wer')[5](dict(a, warmwasser=['heizung'])) else 'weiss')   # offen ist, wer ihn heizt; steht nur einer zur Wahl, war es die Frage davor
        elif 'bwwp' not in N and 'warmwasser' not in nach('solarthermie') and 'warmwasser' in nach('heizstab'):
            w |= {'eboiler'} if heutig((N.get('warmwasser') or {}).get('name')) != 'Warmwasserspeicher' else set()   # Boiler mit Heizstab, von dem nichts anderes bekannt ist
        elif 'bwwp' not in N and 'warmwasser' not in nach('heizstab') + (() if 'dusche' in nach('puffer') else nach('solarthermie')):   # neben Duschwasser aus dem Puffer gibt es den Boiler nur mit einem zweiten Erzeuger
            w.add('heizung' if grund('warmwasser') == offen else 'bwwp')   # ein Boiler, den niemand Bekanntes heizt: offen gelassen, oder die kleine Waermepumpe als Geraet
    if 'dusche' in nach('puffer'):
        w.add('kombi')
    w |= {k for k, i in (('eboiler', 'eboiler'), ('bwwp', 'bwwp'), ('ohne', 'durchlauf')) if i in N} | ({'solar'} if da('solarthermie') else set())
    kl = 'bwwp' in ((N.get('warmwasser') or {}).get('von') or ())   # die kleine W\u00e4rmepumpe schaltet die App (ein Ger\u00e4t, kein Kasten), am offenen Boiler steht sie als Quelle
    w |= {'bwwp'} if kl else set()
    if mehr.get('neu') and 'bwwp' in w and 'bwwp' not in N and not kl:
        a['warmwasser'] = None   # wer diesen Boiler heizt, sagt ein Standort ohne gespeicherte Antworten nicht: fragen, nicht raten
    elif w:
        a['warmwasser'] = [k for k, _t2, _n in next(f for f in FRAGEN if f[0] == 'warmwasser')[4] if k in w]
    elif h or pl:
        a['warmwasser'] = ['weiss'] if not mehr.get('neu') else None   # ohne Behaelter stuende der Durchlauferhitzer im Bild
    if 'heizung' in w:
        a['boiler_wer'] = sorted(wer) or (None if mehr.get('neu') else ['weiss'])   # ein Standort ohne gespeicherte Antworten: das fragt die Einrichtung
    if 'solar' in w:
        z = nach('solarthermie'); a['solar'] = 'weiss' if grund('solarthermie') == offen else 'beide' if {'warmwasser', 'puffer'} <= set(z) else 'boiler' if 'warmwasser' in z else 'puffer'
    z = nach('heizstab')
    if da('heizstab') and 'eboiler' not in w - ({'eboiler'} if 'eboiler' in N else set()):
        a['stab'] = [k for k, i in (('puffer', 'puffer'), ('boiler', 'warmwasser')) if i in z]
    else:
        a['stab'] = ['weiss'] if grund('puffer') == offen else ['nein']   # STAB_UNKLAR_V1
    if da('heizstab'):
        a['stab_regelt'] = 'offen' if grund('heizstab') == offen else 'thermostat' if (N.get('heizstab') or {}).get('haelt') else 'app' if mehr.get('stab_app') else 'sonne'
    if 'bwwp' in w:
        a['bwwp_regelt'] = 'app' if 'bwwp' not in N or grund('bwwp').startswith('Warmwasserspeicher') else 'offen' if grund('bwwp') == offen else 'thermostat'
    a['neben'] = 'ja' if da('nebengebaeude') else 'nein'
    auto = 'auto' in pl
    s = {'pv': da('pv'), 'akku': da('hausakku'), 'steck': da('zusatzakku'), 'wallbox': auto and not mehr.get('kabel'), 'kabel': 'auto_kabel' in N or (auto and bool(mehr.get('kabel'))), 'geraete': bool(mehr.get('geraete'))}
    a['strom'] = [k for k, _t2, _n in next(f for f in FRAGEN if f[0] == 'strom')[4] if s[k]]
    a['steck_pv'] = 'ja' if da('pv_zusatzakku') else 'nein'
    a['kabel_misst'] = 'ja' if auto and mehr.get('kabel') else 'nein'
    a['zaehler'] = 'ja' if 'eigene Stromrechnung' in grund('waermepumpe') else 'nein'
    if 'waermepumpe' in pl and (ziele or {}).get('netz_fuer_wp'):
        a['netz'] = 'nie' if ziele['netz_fuer_wp'] == 'nie' else 'nach_preis'
    if mehr.get('vertrag'):
        a['vertrag'] = mehr['vertrag']
    fe = [i for i in N if i.startswith('fehlt')]
    if fe:
        a['fehlt'] = [(N[i].get('name') or 'Ger\u00e4t', 'dusche' if 'dusche' in nach(i) else 'strom' if N[i].get('klasse') == 'verbraucher' else 'haus' if 'puffer' in nach(i) or any(grund(x).startswith(str(N[i].get('name'))) or str(N[i].get('name')) in grund(x) for x in N if x != i) else 'raum') for i in sorted(fe)]
    fa = [i for i in N if grund(i) == 'so nicht best\u00e4tigt']
    if fa:
        a['falsch'] = fa
    return a


def pruefe(H):
    """Regeln des Schemas -> [Klartext]. Leer = vollstaendig. Der Dialog geht mit einer Meldung nicht weiter."""
    D, K, L = H['dinge'], H['kanten'], []
    for k in K:
        if k['von'] not in D or k['nach'] not in D:
            L.append('Pfeil ohne Ende: %s -> %s' % (k['von'], k['nach']))
    if L:
        return L
    for i, d in D.items():
        rein = [k for k in K if k['nach'] == i and k['seite'] == d['seite']]; raus = [k for k in K if k['von'] == i and k['seite'] == d['seite']]
        if d['seite'] == 'waerme' and d['art'] in ('speicher', 'verbraucher') and not rein and 'offen' not in d['erg']:
            L.append('%s: Den heizt noch nichts. %s' % (d['name'], 'H\u00e4ngt ein Heizstab oder Elektrokessel daran, kreuze ihn beim Warmwasser an. Gibt es gar keinen Pufferspeicher, antworte dort mit Nein.'
                                                       if i == 'puffer' else 'W\u00e4hle bei den Fragen, was ihn heizt.'))   # WAS_TUN_V1: der Weg heraus steht dabei
        if d['seite'] == 'waerme' and d['art'] in ('erzeuger', 'speicher') and not raus:
            L.append('%s: die W\u00e4rme geht nirgendwohin.' % d['name'])
        if d['art'] == 'erzeuger' and d['regelt'] is None:
            L.append('%s: wer schaltet ihn?' % d['name'])
    return L


def luecken(H):
    """-> {Kennung der Ergaenzung: [Namen]} -- was dieses Haus ueber das heutige Modell hinaus braucht."""
    r = {}
    for d in H['dinge'].values():
        for e in d['erg']:
            r.setdefault(e, []).append(d['name'])
    for k in H['kanten']:
        if k['erg']:
            r.setdefault(k['erg'], []).append('%s \u2192 %s' % (H['dinge'][k['von']]['name'], H['dinge'][k['nach']]['name']))
    return {k: sorted(set(v)) for k, v in r.items()}


def saetze(H, gleich=()):
    """Das Haus in Saetzen, zum Gegenlesen: erst Waerme, dann Strom, dann was offen ist. Was die App nicht plant, sagt es mit Grund.
    gleich = Kennungen aus GROESSE, nach denen der Dialog danach noch fragt (GLEICH_V1): die sind nicht offen, sie kommen noch."""
    D, L, g = H['dinge'], [], anzeigen(H)
    wohin = {'haus': 'die R\u00e4ume', 'nebengebaeude': 'das Nebengeb\u00e4ude', 'dusche': 'das Warmwasser', 'warmwasser': 'den Warmwasserspeicher', 'puffer': 'den Pufferspeicher'}
    eb = D.get('warmwasser', {}).get('name') == 'Elektroboiler'
    for i in ['waermepumpe', 'holzkessel', 'andere', 'ofen', 'solarthermie', 'heizstab', 'bwwp', 'eboiler', 'durchlauf'] + [x for x in D if x.startswith('fehlt') and D[x]['seite'] == 'waerme'] + ['puffer', 'warmwasser']:
        if i not in D:
            continue
        d = D[i]; ks = [k for k in H['kanten'] if k['von'] == i and k['seite'] == 'waerme']; z = [wohin[k['nach']] for k in ks]
        if i == 'heizstab' and eb and [k['nach'] for k in ks] == ['warmwasser']:
            continue   # der Stab eines Elektro-Boilers ist fuer den Bewohner kein eigenes Geraet: der Satz des Boilers sagt, wer schaltet
        zt = z[0] if len(z) == 1 else ', '.join(z[:-1]) + ' und ' + z[-1]
        if any(k['rang'] for k in ks):
            zt = 'zuerst %s, dann %s' % (z[0], z[-1]) if len(z) == 2 else zt
        t = '%s%s %s %s' % (d['name'], ' (%s)' % d['groesse'] if d['groesse'] else '', 'liefert' if i == 'warmwasser' and z == [wohin['dusche']] else 'heizen' if ' + ' in d['name'] else 'heizt', zt)
        if i == 'heizstab' and 'stab' in H['offen']:
            t = 'Heizstab: in welchem Speicher er steckt, ist offen'
        reg = D['heizstab']['regelt'] if i == 'warmwasser' and eb else d['regelt']; grund = g['heizstab'] if i == 'warmwasser' and eb else g[i]
        t += {'app': '' if i == 'waermepumpe' else '; die App plant %s' % ('sie als eigenes Ger\u00e4t' if i == 'bwwp' else 'ihn'), 'sonne': ' und richtet sich nach dem Solarstrom'}.get(reg, '') if not grund else ''
        if i == 'waermepumpe' and not grund:
            t += ', nur mit eigenem Strom' if netz(H, g) == 'nie' else ', mit Netzstrom nur, wenn der eigene Strom nicht reicht' if 'puffer' in D else ''
            t += '. %sNimm als Netz-Messwert den Z\u00e4hler, der Haus und W\u00e4rmepumpe zusammen misst' % ('' if netz(H, g) == 'nie' else 'F\u00fcr ihren Netzstrom rechnet die App mit dem Strompreis des Hauses. ') if 'kaskade' in d['erg'] else ''   # KASKADE_V1
        if i == 'warmwasser' and not grund and einstufen(H).get(i):   # BWWP_SPEICHER_V1
            t += '; bei \u00fcbrigem Solarstrom l\u00e4dt die App ihn \u00fcber die Warmwasser-W\u00e4rmepumpe'
        L.append(t + ('. Nur gezeigt: %s' % grund if grund else '') + '.')
        if d.get('heizung') and 'fehlt' in d['erg'] and 'waermepumpe' in D and not g['waermepumpe']:   # ZWEITE_HEIZUNG_V1 (24.12.2026, Entwurf E9 F3): sie misst niemand; den Anteil lernt der Heizlerner erst aus der Waerme der Waermepumpe
            L.append('Wie viel davon \u201e%s\u201c \u00fcbernimmt, wei\u00df die App nicht. Am Anfang plant sie die W\u00e4rmepumpe deshalb eher zu viel ein.' % d['name'])
    n = {'pv': 'PV', 'hausakku': 'Hausakku' + (' (die App misst ihn nur, in Home Assistant l\u00e4sst er sich nicht steuern)' if D.get('hausakku', {}).get('regelt') == 'misst' else ''), 'zusatzakku': 'Zusatzakku' + (' mit eigenen Solarmodulen' if 'pv_zusatzakku' in D else '') + (' (die App zeigt ihn an, steuern kann sie ihn nicht)' if D.get('zusatzakku', {}).get('regelt') == 'misst' else ''), 'auto': 'Wallbox' if D.get('auto', {}).get('regelt') != 'hand' else 'E-Auto am Ladekabel (gemessen)', 'auto_kabel': 'E-Auto am Ladekabel (die App sagt nur, wann es g\u00fcnstig ist)'}
    n.update({i: D[i]['name'] for i in D if i.startswith('fehlt') and D[i]['seite'] == 'strom'})
    da = [n[i] + (' (nur gezeigt)' if g[i] and i != 'auto_kabel' else '') for i in n if i in D]; v = D['netz']['groesse'] or 'Vertrag offen'
    L.append('Strom: %s%s.' % (v[:1].upper() + v[1:], '; ' + ', '.join(da) if da else ''))
    N = noch_offen(H)
    G = [x[:1].lower() + x[1:].split('. ', 1)[0] for k, x in N.items() if k in gleich and k in GROESSE]
    return L + ['Noch offen: ' + x for k, x in N.items() if k not in gleich or k not in GROESSE] + (
        ['Danach fragen wir noch, %s.' % (G[0] if len(G) == 1 else ', '.join(G[:-1]) + ' und ' + G[-1])] if G else [])


# ---------------------------------------------------------------- Bild (SVG, ohne Schrift von aussen, ohne Skript)
# BILD_HANDY_V1 (22.12.2026, eigene Klickprobe im Handy-Format): 400 Einheiten breit, damit die Schrift auch im schmalen Dialog lesbar bleibt (vorher 860: 6 Pixel hoch).
F = {'strom': '#2f6db9', 'waerme': '#9469f1', 'grau': '#868e96', 'app': '#2b8a3e'}
BR, X0 = 400, 18
ZE, NZ = 13, 1.15   # Zeilenhoehe; eine Zeile des Namens ist hoeher
SPALTEN = ((X0, 104), (146, 108), (292, 104))   # Erzeuger, Speicher, Ziele: (x, Breite)
TRENNEN = {'Pufferspeicher': 'Puffer-|speicher', 'Warmwasserspeicher': 'Warmwasser-|speicher', 'Durchlauferhitzer': 'Durchlauf-|erhitzer', 'Therme/Durchlauferhitzer': 'Therme/|Durchlauf-|erhitzer', 'Nebengeb\u00e4ude': 'Neben-|geb\u00e4ude',
           'Warmwasser-W\u00e4rmepumpe': 'Warmwasser-|W\u00e4rmepumpe'}   # nur, wo das Wort sonst zu klein w\u00fcrde


def _zeilen(t, b, gr):
    """Text -> (Zeilen, Schriftgroesse) fuer die Breite b: umbrechen, wo es geht, sonst kleiner; ein sehr langes Wort trennt es in gleich lange Teile."""
    je, L = 0.58 * gr, []
    for x in str(t).split():
        n = -(-len(x) // max(1, -int(-len(x) * je * 0.7 // b)))   # Buchstaben je Teil
        T_ = TRENNEN[x].split('|') if x in TRENNEN and len(x) * je * 0.88 > b else [x[k:k + n] + ('-' if k + n < len(x) else '') for k in range(0, len(x), n)]
        for k, w in enumerate(T_):
            if L and not k and (len(L[-1]) + 1 + len(w)) * je <= b:
                L[-1] += ' ' + w
            else:
                L.append(w)
    return L, min(gr, b / (0.58 * max(len(x) for x in L)))


def _reihen(links, mitte, rechts, K):
    """KREUZ_V1 (23.12.2026): die Reihenfolge der Kaesten je Spalte mit den wenigsten gekreuzten Waermelinien; kreuzt sich nichts oder gewinnt keine, bleibt sie, wie sie war."""
    W = [(k['von'], k['nach']) for k in K if k['seite'] == 'waerme']

    def bild(l, m, r):   # -> (Kreuzungen, je Kasten links die Hoehen seiner Ziele)
        p = {i: float(n) for L in (l, m, r) for n, i in enumerate(L)}
        G = sorted(((v, z) for v, z in W if v in l and z in r), key=lambda q: (p[q[1]], p[q[0]])) if m else []
        g = {q: p['_frei'] + n / 100.0 for n, q in enumerate(G)}   # die Spuren der Gasse
        A = [(p[v], g.get((v, z), p[z]), v) for v, z in W if v in l]
        B = [(p[v], p[z], v) for v, z in W if v in m and z in r] + [(g[q], p[q[1]], '') for q in G]
        n = sum((x[0] - y[0]) * (x[1] - y[1]) < 0 for S in (A, B) for x, y in itertools.combinations(S, 2))
        n += sum(len(G) for v, z in W if v in m and z in m and (p[v] - p['_frei']) * (p[z] - p['_frei']) < 0) if G else 0   # der Bogen zwischen den Speichern
        return n, {i: [x[1] for x in A if x[2] == i] for i in l}
    best = (bild(links, mitte, rechts)[0], links, mitte, rechts)
    if best[0]:
        for m in itertools.permutations(mitte):
            for r in itertools.permutations(rechts):
                h = bild(links, m, r)[1]
                for l in (links, sorted(links, key=lambda i: sum(h[i]) / max(1, len(h[i])))):   # jeder Erzeuger auf der Hoehe seiner Ziele
                    n = bild(l, m, r)[0]
                    if n < best[0]:
                        best = (n, l, m, r)
    return [list(x) for x in best[1:]]


def svg(H, titel=''):
    """Haus -> SVG. Oben Strom (Quellen und Akkus, darunter die Leitung, darunter Verbraucher), unten Waerme (Erzeuger, Speicher, Ziele). Durchgezogen = damit plant
    die App; gestrichelt = sie zeigt es nur (einstufen)."""
    D, K, g = H['dinge'], H['kanten'], anzeigen(H)
    aus = einstufen(H)
    e = lambda t: html.escape(str(t), quote=True)
    speist = {k['von'] for k in K if k['seite'] == 'strom' and k['nach'] == 'hausnetz'}
    fs = [i for i in D if i.startswith('fehlt') and D[i]['seite'] == 'strom']
    oben = [i for i in ['netz', 'pv', 'hausakku', 'zusatzakku'] + [i for i in fs if i in speist] if i in D]
    unten = [i for i in ['auto', 'auto_kabel', 'haushalt'] + [i for i in fs if i not in speist] if i in D]
    links = [i for i in ('waermepumpe', 'heizstab', 'bwwp', 'eboiler', 'holzkessel', 'solarthermie', 'andere', 'ofen', 'durchlauf') if i in D] + [i for i in D if i.startswith('fehlt') and D[i]['seite'] == 'waerme']
    mitte = [i for i in ('warmwasser', 'puffer') if i in D]
    rechts = [i for i in ('dusche', 'haus', 'nebengebaeude') if i in D]
    TX = {}

    def text(i, b):   # -> Hoehe des Kastens
        d, fehlt = D[i], bool(g[i])
        reg = {'app': '' if fehlt else 'plant die App', 'sonne': 'regelt sich nach Sonne', 'thermostat': 'eigenes Thermostat', 'evcc': '' if fehlt else 'plant die App', 'hand': 'von Hand', 'selbst': 'regelt sich selbst', 'misst': 'die App misst ihn', 'offen': 'wer schaltet? offen'}.get(d['regelt'], '')
        reg = '\u00fcber die W\u00e4rmepumpe' if i == 'warmwasser' and not reg and not fehlt and aus.get(i) else reg   # BWWP_SPEICHER_V1
        TX[i] = [(z, gr, ZE * d_, f, ' font-weight="600"' if d_ > 1 else '') for x, s, d_, f in ((d['name'], 13.0, NZ, '#212529'), (d['groesse'], 11.0, 1, '#495057'), (reg, 11.0, 1, F['app'] if reg == 'plant die App' else '#495057'))
                 if x for L, gr in [_zeilen(x, b - 7, s)] for z in L]
        return max(38, ZE + sum(x[2] for x in TX[i]))

    P, y = {}, 40 if titel else 10

    def reihe(L, y):   # Kaesten nebeneinander -> untere Kante
        b = (BR - 4 - X0 - (len(L) - 1) * 8) / len(L); h = max(text(i, b) for i in L)
        for k, i in enumerate(L):
            P[i] = (X0 + k * (b + 8), y, b, h)
        return y + h
    if 'pv_zusatzakku' in D and 'zusatzakku' in oben:   # seine Module stehen ueber dem Akku, in den sie laden
        b = (BR - 4 - X0 - (len(oben) - 1) * 8) / len(oben); x = X0 + oben.index('zusatzakku') * (b + 8); h = text('pv_zusatzakku', b); P['pv_zusatzakku'] = (x, y, b, h); y += h + 22
    yr = reihe(oben, y) + 24
    y = reihe(unten, yr + 8 + 24) if unten else yr + 8
    yw = y + 26
    gasse = [k for k in K if k['seite'] == 'waerme' and k['von'] in links and k['nach'] in rechts] if mitte else []
    hf = 12 + 10 * len(gasse) if gasse else 0   # eine freie Gasse fuer Waerme, die an den Speichern vorbeigeht -- nie hinter einem Kasten durch
    links, mitte, rechts = _reihen(links, mitte + (['_frei'] if gasse else []), rechts, K)
    HH = [[hf if i == '_frei' else text(i, b) for i in L] for L, (_x, b) in zip((links, mitte, rechts), SPALTEN)]
    hoch = max(sum(h) + 16 * max(0, len(h) - 1) for h in HH) if any(HH) else 0
    for L, h, (x, b) in zip((links, mitte, rechts), HH, SPALTEN):
        luft = (hoch - sum(h)) / (len(L) + 1); yy = yw
        if len(L) > 1 and luft * (len(L) + 1) / (len(L) - 1) < 24:   # eng: von Rand zu Rand
            luft = (hoch - sum(h)) / (len(L) - 1); yy -= luft
        for i, hi in zip(L, h):
            yy += luft; P[i] = (x, yy, b, hi); yy += hi
    ende = yw + hoch + 14; strich = any(g.values()); hoehe = ende + (38 if strich else 22)
    T = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-5 0 %d %d" width="%d" height="%d" font-family="system-ui,Segoe UI,Roboto,sans-serif">' % (BR + 14, hoehe, BR + 14, hoehe),
         '<rect x="-5" width="100%" height="100%" rx="10" fill="#ffffff"/>',
         '<defs>' + ''.join('<marker id="p%s" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="%s"/></marker>' % (k, F[k]) for k in ('strom', 'waerme', 'grau')) + '</defs>']
    if titel:
        T.append('<text x="%d" y="24" font-size="%.1f" font-weight="600" fill="#212529">%s</text>' % (X0, min(14, (BR - 26) / (0.56 * max(1, len(titel)))), e(titel)))
    T.append('<rect x="5" y="%.0f" width="%d" height="6" rx="3" fill="%s"/>' % (yr, BR - 9, F['strom']))
    el = [P[i][1] + P[i][3] / 2 for i in links if any(k['seite'] == 'strom' and i in (k['von'], k['nach']) for k in K)]
    if el:
        T.append('<path d="M8 %.0f V%.0f" stroke="%s" stroke-width="2" fill="none"/>' % (yr + 5, max(el), F['strom']))

    def linie(d, seite, i, k, beide=False):   # i = der Kasten, dessen Einstufung den Pfeil faerbt; k = die Kante (Kennung fuer Pruefung und Antippen)
        fehlt = bool(g[i] or (seite == 'waerme' and g[k['nach']]))
        f = 'grau' if fehlt else seite
        T.append('<path data-v="%s" data-n="%s" data-g="%d" d="%s" stroke="%s" stroke-width="1.8" fill="none"%s marker-end="url(#p%s)"%s/>' % (k['von'], k['nach'], not fehlt, d, F[f], ' stroke-dasharray="5 4"' if fehlt else '', f, ' marker-start="url(#p%s)"' % f if beide else ''))
    for k in K:
        if k['seite'] != 'strom':
            continue
        i = k['nach'] if k['von'] == 'hausnetz' else k['von']
        if i not in P:
            continue
        x, y, w, h = P[i]; m = x + w / 2
        if k['nach'] != 'hausnetz' and k['von'] != 'hausnetz':   # Module am Akku zum Einstecken
            linie('M%.0f %.0f V%.0f' % (m, y + h + 1, P[k['nach']][1] - 2), 'strom', i, k)
        elif i in links:
            linie('M8 %.0f H%.0f' % (y + h / 2, x - 2), 'strom', i, k)
        elif i in unten:
            linie('M%.0f %.0f V%.0f' % (m, yr + 7, y - 2), 'strom', i, k, k['beide'])
        else:
            linie('M%.0f %.0f V%.0f' % (m, y + h + 2, yr - 1), 'strom', i, k, k['beide'])
    zu, ab = {}, {}
    for k in K:
        if k['seite'] == 'waerme':
            zu.setdefault(k['nach'], []).append(k); ab.setdefault(k['von'], []).append(k)
    gasse.sort(key=lambda q: (P[q['nach']][1], P[q['von']][1]))   # jeder Pfeil hat in der Gasse seine eigene Spur
    for k in K:
        if k['seite'] != 'waerme':
            continue
        a, b = P[k['von']], P[k['nach']]
        L1 = sorted(ab[k['von']], key=lambda q: P[q['nach']][1]); L2 = sorted(zu[k['nach']], key=lambda q: P[q['von']][1])
        y1 = a[1] + a[3] * (L1.index(k) + 1) / (len(L1) + 1); y2 = b[1] + b[3] * (L2.index(k) + 1) / (len(L2) + 1)
        if a[0] == b[0]:   # Speicher -> Speicher (gleiche Spalte)
            x = a[0] + a[2]; ho = a[1] > b[1]; ya, yb = (a[1] + 7, b[1] + b[3] - 7) if ho else (a[1] + a[3] - 7, b[1] + 7)
            linie('M%.0f %.0f C%.0f %.0f %.0f %.0f %.0f %.0f' % (x, ya, x + 24, ya, x + 24, yb, x + 2, yb), 'waerme', k['von'], k)
            continue
        x1, x2 = a[0] + a[2], b[0] - 2; m = (x1 + x2) / 2
        if k in gasse:
            fr = P['_frei']; xa, xb, yg = fr[0], fr[0] + fr[2], fr[1] + fr[3] * (gasse.index(k) + 1) / (len(gasse) + 1); ma, mb = (x1 + xa) / 2, (xb + x2) / 2
            linie('M%.0f %.1f C%.0f %.1f %.0f %.1f %.0f %.1f H%.0f C%.0f %.1f %.0f %.1f %.0f %.1f' % (x1, y1, ma, y1, ma, yg, xa, yg, xb, mb, yg, mb, y2, x2, y2), 'waerme', k['von'], k)
        else:
            linie('M%.0f %.1f C%.0f %.1f %.0f %.1f %.0f %.1f' % (x1, y1, m, y1, m, y2, x2, y2), 'waerme', k['von'], k)
        if k['rang']:
            T.append('<circle cx="%.0f" cy="%.1f" r="6" fill="#fff" stroke="%s"/><text x="%.0f" y="%.1f" font-size="9" font-weight="600" text-anchor="middle" fill="#212529">%d</text>' % (x1 + 8, y1, F['waerme'], x1 + 8, y1 + 3.2, k['rang']))
    for i, (x, y, w, h) in P.items():
        if i == '_frei':
            continue
        d = D[i]; fehlt = bool(g[i])
        f = F['grau'] if fehlt else F[d['seite']]
        T.append('<rect data-i="%s" data-g="%d" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7" fill="#fff" stroke="%s" stroke-width="1.6"%s/>' % (i, not fehlt, x, y, w, h, f, ' stroke-dasharray="5 4"' if fehlt else ''))
        yy = y + (h - sum(q[2] for q in TX[i])) / 2
        for z, gr, hz, fz, fett in TX[i]:
            yy += hz
            T.append('<text x="%.1f" y="%.1f" font-size="%.1f"%s text-anchor="middle" fill="%s">%s</text>' % (x + w / 2, yy - 3.5, gr, fett, fz, e(z)))
    T.append('<text x="%d" y="%.0f" font-size="11" fill="#495057"><tspan fill="%s">\u25a0</tspan> Strom\u2003<tspan fill="%s">\u25a0</tspan> W\u00e4rme%s</text>' % (X0, ende + 10, F['strom'], F['waerme'], '\u2003<tspan fill="%s">\u25a0</tspan> plant die App' % F['app'] if any(z[3] == F['app'] for L_ in TX.values() for z in L_) else ''))
    if strich:
        T.append('<text x="%d" y="%.0f" font-size="11" fill="#495057">- - gestrichelt: gezeigt, nicht mitgeplant</text>' % (X0, ende + 26))
    return '\n'.join(T + ['</svg>'])
