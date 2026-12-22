# -*- coding: ascii -*-
"""kern.py -- KERN_HA_V24: der Rechenkern der Einrichtung fuer die Integration energiesteuerung. ERZEUGT beim Bau (bau_n1.py) aus
werkzeug/einrichtung.py -- nicht von Hand aendern; das Gate (integration_gate.py) vergleicht jede Funktion und Konstante am Syntaxbaum mit
dem Original. Einzige gezaehlte Abweichung: abschluss() setzt das Wegwerf-ANLAGE_DIR in _UMG statt in os.environ (in Home Assistant wird die
Prozess-Umgebung nie geschrieben), und _A() gibt die mitgelieferte Kopie basis/anlage.py (byte-gleich mit LXC 107), deren ordner() auf
_UMG bzw. den Katalog neben dieser Datei zeigt. SPERRE: ein Lauf zur Zeit (der Modulzustand von anlage.py ist einer)."""
import json, math, os, re, shutil, tempfile, threading

from .basis import anlage as _anlage

KERN_VERSION = 'KERN_HA_V24'
_UMG = {}
_STANDARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anlage')
SPERRE = threading.Lock()


def _ordner_ha():
    return _UMG.get('ANLAGE_DIR') or _STANDARD


_anlage.ordner = _ordner_ha


def _A():
    return _anlage


NORM_WAHL = True   # NORM_WAHL_V1 (EINRICHTUNG_V19): Netz aus Bezug + Einspeisung (paar), PV aus mehreren Wechselrichtern (summe) als normierung im Entwurf, ohne Helfer in HA. Rueckweg: sed -i 's/^NORM_WAHL = True/NORM_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
NORM_SUMME = ('pv.w', 'pv.heute_kwh')   # NORM_WAHL_V1: diese Rollen nehmen in der Einrichtung mehrere Entities (eine = wie bisher, mehrere = summe)
NORM_PAAR = ('netz.w',)   # NORM_WAHL_V1: diese Rolle darf aus zwei positiven Werten entstehen (plus - minus: Bezug - Einspeisung)
NORM_HINWEIS = {'pv.w': 'Mehrere Wechselrichter? W\u00e4hle alle \u2013 die Einrichtung z\u00e4hlt sie zusammen.',
                'pv.heute_kwh': 'Mehrere Wechselrichter? W\u00e4hle alle Tagesz\u00e4hler \u2013 die Einrichtung z\u00e4hlt sie zusammen.',
                'netz.w': 'Bezug und Einspeisung als zwei Werte? Feld leer lassen \u2013 im n\u00e4chsten Schritt fasst die Einrichtung beide zusammen.'}
VERSION = 'EINRICHTUNG_V26'   # V26 (FREMD_NAMEN_V1, 21.12.2026): evcc vor Hersteller-Zaehler vor Name (_rang, GENAU), Unpassendes ist keine Alternative, ein Zusatzakku nimmt dem Hausakku nichts weg. V25 (21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): KONFIG_VOLL_V1 -- konfig_weg/konfig_abgleich (jede Frage hat einen Schritt unter Konfigurieren), KONFIG_ZIELE.   # V24 (Paket 34, Zusammenfuehrung) = V23 WW_WIRKT_V1 + V23 HEIZ_WAHL_V1. V23 WW (WW_WIRKT_V1, 21.12.2026, Nutzer 21.12. 14:47): Warmwasser von der Heizung mit Holzkessel und Puffer -- der Kessel laedt zuerst das Warmwasser (speicher = warmwasser,puffer); Angabe Mindesttemperatur min_c, max_c auch fuer Holz. V23 HEIZ (21.12.2026, Nutzer an der Test-VM): HEIZ_WAHL_V1 -- die Heizung als Mehrfachwahl im Dialog (heiz_wert/heiz_wahl/heiz_gefunden), steuerbare Erzeuger oben, keine Vorwahl ohne Antwort; Warmwasser ohne Vorwahl von 'ohne Speicher'. V22 (21.12.2026, Generalprobe 4a an echtem HA): HK_FRAGE_V1 -- die Heizkurve fragt Werte nur nach Ja auf ihre Frage (Vorgabe ja nur mit gefundener Kurve); ABSCHLUSS_KURZ_V1 -- Abschluss ohne Paketnamen, WP-Ziele nur mit WP. V21 (21.12.2026, Echtfall zweiter Standort): PREIS_WAHL_V1 -- jede Entity mit Preisreihe fuer heute (preis_quelle.kandidaten) oben im Preisfeld, gewaehlt still normierung reihe preis, geprueft an der normierten Reihe (Boersenpreis weich); WAERME_ZUERST_V1 -- Heizung und Warmwasser oben auf Stufe 1. V20 (GRIFFE_EINRICHTUNG_V1, 21.12.2026, nach Paket 29): Hausakku und Waermepumpe ueber die Entities ihrer Integration -- wer stellt "ueber Home Assistant" (ha_profil) fuer hausakku und sg_ready (neue Frage adapter.sg_ready, Vorgabe eigen), je Griff Entity und Wert (griff_angebot/griff_frage/griff_befund), das Geraet am Ding des Platzes im Entwurf (griff_geraet); ohne ha_profil Entwurf gleich V19. V19 (Zusammenfuehrung): V16 PLAUSIBEL/NUR_PFLICHT/TEIL (bau/pflicht) + V18 NORM_EINRICHTUNG; NORM_WAHL_V1 Netz als Paar, PV als Summe in der Einrichtung; V18 (NORM_EINRICHTUNG_V1, 20.12.2026, doku BAU_2026-12-70): eine gewaehlte Entity mit umrechenbarer Einheit (kW fuer eine W-Rolle, Wh fuer kWh) wird nicht abgelehnt -- entwurf_bauen(zustaende=Z) traegt still eine normierung ein und die Rolle zeigt auf die Norm-Entity (normierung_bilden). V17 (WP_WW_V1, 20.12.2026): WP mit Puffer, die auch das Warmwasser macht, wird geplant (speicher = warmwasser,puffer), Angabe Solltemperatur. V16 (WW_SPEICHER_V1, 20.12.2026, Nutzer 20.12. 14:14-14:17): Heizstab im Puffer und Solar ins Warmwasser (nur oder zuerst) werden geplant -- baum_kennwerte setzt speicher, baum_luecken nur noch, was der Plan nicht kann; Angaben am Warmwasser (Liter, Personen, Solar-Hoechsttemperatur) nur, wenn ein Erzeuger es im Plan heizt. V15 (BAUM_V2, 20.12.2026): Stufe 1 fragt Heizung und Warmwasser als Wahl (Nutzer 20.12. 08:35, Pruefung ueber 25 Anlagentypen), Kinder unter mehreren Antworten (eltern_ok), Kennwert speicher=haus aus den Antworten (baum_kennwerte), Luecken im Klartext (baum_luecken), alte Antworten (antworten_neu), WP-Ziele nur mit WP (nur_mit). V14 (Q1, 11.12.2026, STELLEN_FRAGE_V1): ein Stellweg je Geraet fuer eine beliebige Entity (stellbar, stellen_normal, stellweg_bauen, entwurf_bauen stellen=, Abschluss); Referenzstandort: Entwurf gleich V13. V13 (S4 Teil A, 24.11.2026): Netzladen als eigene Frage, Frage nach dem zweiten Schreiber, nicht scharf im Entwurf und im Abschluss (Kopf); V12 (EW10 Teil a, 22.11.2026): wer stellt je Stellweg (steller, steller_angebot, STELLER_TEXT), evcc erkennen (evcc_erkannt, EVCC_HINWEIS), Angaben = die Kennwerte, die die Einrichtung fragt (ANGABEN, angaben), ohne_vorlage im Entwurf, abschluss_text; Referenzstandort: Entwurf gleich V11. V11 (Tag 11 T1, Katalog V19): Stellweg ohne Rolle (hausakku) -- Frage adapter.<name> mit Vorbelegung offen (kein Kandidat sagt etwas), sein Baustein haengt am Platz des Stellwegs und an der Antwort; er ist keine Faehigkeit des Baums. V10 (Nacht 10 N1, Texte fuer Laien): anzeige(), hinweis(), klartext() -- was die Oberflaeche zeigt, ohne Kennungen und Programmgruende; Rechnung und Entwurf gleich V9
ANGABEN_PFLICHT = (('netz', 'bezug_ct_kwh'), ('netz', 'grundlast_w'), ('netz', 'jahresverbrauch_kwh'))   # NUR_PFLICHT_V1 (20.12.2026): die Angaben, die die Einrichtung immer fragt -- ohne Preis plant die Steuerung nicht, ohne Verbrauch an einem neuen Standort erst nach Tagen (Folge in ANGABEN); die uebrigen nur unter Konfigurieren
ANGABEN_HART = (('netz', 'bezug_ct_kwh'),)   # NUR_PFLICHT_V1: leer geht nicht (eine Zahl kennt jeder von der Rechnung); die Verbrauchsangabe darf nach einem zweiten Weiter leer bleiben
FELD_HART = ('fehlt', 'domain', 'einheit', 'keine_zahl')   # PLAUSIBEL_V1: so ist der Wert sicher falsch -- das Feld nimmt ihn nicht
DOMAIN_TEXT = {'sensor': 'ein Messwert (Sensor)', 'binary_sensor': 'ein Ein/Aus-Melder', 'switch': 'ein Schalter', 'number': 'eine Zahl zum Einstellen', 'select': 'eine Auswahl', 'input_number': 'eine Zahl (Helfer)', 'input_select': 'eine Auswahl (Helfer)', 'input_boolean': 'ein Schalter (Helfer)', 'water_heater': 'ein Warmwasserbereiter', 'climate': 'ein Thermostat', 'device_tracker': 'ein Ortungs-Melder'}   # PLAUSIBEL_V1: die Domain fuer Laien
KLASSE_TEXT = {'power': 'Leistung', 'energy': 'Energie (Z\u00e4hler)', 'temperature': 'Temperatur', 'battery': 'Akkustand', 'monetary': 'Geldbetrag', 'duration': 'Dauer', 'voltage': 'Spannung', 'current': 'Strom'}   # PLAUSIBEL_V1: Geraeteklasse fuer Laien (Pruefer Laie 3)
FELD_WEICH = ('kein_wert', 'klasse', 'bereich', 'ohne_einheit', 'boerse')   # bereich weich: ein Augenblickswert (Zweitpruefer K11)   # PLAUSIBEL_V1: verdaechtig -- einmal zeigen, ein zweites Weiter mit demselben Wert nimmt ihn
TEIL_NAMEN = {'pv': 'Solarmodule (PV)', 'hausakku': 'Akku im Haus', 'zusatzakku': 'Balkon- oder Steckdosenakku', 'auto': 'Wallbox', 'heizung': 'Heizung',
              'warmwasser': 'Warmwasser', 'puffer': 'Pufferspeicher', 'heizstab': 'Heizstab im Warmwasser', 'solarthermie': 'Solarthermie',
              'nebengebaeude': 'Zweites Geb\u00e4ude', 'geraete': 'Ger\u00e4te mit eigener Messung'}   # TEIL_V1 (Pruefer Laie 1): kurze Namen fuer das Menue; ohne Namen die Frage
TOL_W = 100.0          # Rauschen um 0 (gemessen 13.11.: Heizstab -30 W, Gen24-Ausgang -147 W als Hybrid erlaubt)
KNOTEN_ANTEIL = 0.25   # Knoten: erst deutlich negativ ist ein Hinweis (der Auszug ist kein gleichzeitiger Augenblick)
ANGEBOT = 10           # so viele Kandidaten bzw. Geraete stehen je Frage im Angebot (rollen_vorschlag: Rang <= 10 traegt 64 von 84)
LESEN = ('sensor', 'binary_sensor')
_TOT = ('unknown', 'unavailable', 'none', '', None)
_ENT = re.compile(r'\b[a-z][a-z0-9_]*\.(?!(?:json|txt|py|tgz|gz|log|csv|md|yaml)\b)[a-z0-9_]{2,}')   # jede Kennung domain.name (Nachpruefung e2211a: nicht nur eine Liste von Domains)
BAUM = (   # EINRICHTUNG_V4 (Nutzer 13.11. 17:44/17:50): vom Haeufigen zum Seltenen, vom Universellen zum Speziellen, nur fragen, was noetig ist. Je Knoten: id, Eltern (Knoten, Antwort) oder None (Stufe 1), Frage, Antworten ((wert, Plaetze, Faehigkeiten), ...); 'nein' ist immer die erste Antwort und traegt nichts. Eine Wahrheit fuer CLI und Integration.
    # BAUM_V2 (EINRICHTUNG_V15, Nutzer 20.12. 08:35, Pruefung ueber 25 Anlagentypen): Stufe 1 fragt, WOMIT geheizt und WIE das Warmwasser warm wird (statt
    # "mit Strom geheizt?" -- das verbarg Gas mit E-Boiler, Holz ohne WP, Solarkollektoren); die Eltern-Antwort darf ein Tupel sein (eltern_ok); ein Platz
    # darf ueber mehrere Knoten kommen (heizstab, puffer). Was das Modell noch nicht plant, wird gefragt und als Luecke gesagt (baum_luecken).
    # WAERME_ZUERST_V1 (EINRICHTUNG_V21, 21.12.2026, Echtfall zweiter Standort: "zuerst klaeren, ob und was mit Strom geheizt wird"): Heizung und Warmwasser stehen
    # oben auf Stufe 1 -- ihre Antwort entscheidet, welche Waerme-Seiten danach kommen; die Rechnung haengt nur an der Reihenfolge heizung vor warmwasser (bleibt).
    ('heizung', None, 'Womit wird das Haus geheizt?', (('wp', ('waermepumpe', 'haus'), ()), ('holz', ('holzkessel', 'puffer', 'haus'), ()),
                                                      ('wp_holz', ('waermepumpe', 'holzkessel', 'puffer', 'haus'), ()), ('strom', ('puffer', 'heizstab', 'haus'), ()))),
    ('warmwasser', None, 'Wie wird das Wasser zum Duschen warm?', (('wp', ('warmwasser',), ()), ('heizung', ('warmwasser',), ()), ('strom', ('warmwasser', 'heizstab'), ()),
                                                                  ('bwwp', ('warmwasser',), ()), ('kombi', (), ()))),   # WW_SPEICHER_V1 (V16): kombi = im Puffer bereitet, kein eigener Speicher
    ('pv', None, 'Gibt es Solarmodule f\u00fcr Strom (PV, auch Balkonkraftwerk)?', (('ja', ('pv',), ()),)),
    ('speicher', None, 'Gibt es einen Stromspeicher (Akku)?', (('ja', (), ()),)),
    ('auto', None, 'L\u00e4dt ein E-Auto zu Hause an einer Wallbox?', (('ja', ('auto',), ()),)),
    ('geraete', None, 'Gibt es Ger\u00e4te mit eigener Leistungsmessung (z. B. Zwischenstecker)?', (('ja', (), ()),)),
    ('hausakku', ('speicher', 'ja'), 'Fest eingebauter Hausakku?', (('ja', ('hausakku',), ()),)),   # V13 NETZLADEN_FRAGE_V1: Netzladen ist die Frage frage.netzladen (FAEHIG_FRAGEN)
    ('zusatzakku', ('speicher', 'ja'), 'Steckdosen- oder Balkonakku (Powerstation)?', (('ja', ('zusatzakku',), ()), ('ja_pv', ('zusatzakku', 'pv_zusatzakku'), ()))),
    ('puffer', ('heizung', 'wp'), 'Gro\u00dfer Heizwasser-Speicher (Puffer) an der W\u00e4rmepumpe?', (('ja', ('puffer',), ()),)),
    ('heizstab', ('warmwasser', ('wp', 'heizung')), 'Steckt im Warmwasserspeicher auch ein Heizstab?', (('ja', ('heizstab',), ()),)),
    ('solarthermie', ('heizung', ('wp', 'holz', 'wp_holz')), 'Solarkollektoren f\u00fcr warmes Wasser (nicht PV)?', (('puffer', ('solarthermie',), ()), ('ww', ('solarthermie',), ()), ('beides', ('solarthermie',), ()))),   # WW_SPEICHER_V1 (V16): ww traegt den Platz, beides neu
    ('nebengebaeude', ('heizung', ('wp', 'holz', 'wp_holz')), 'Heizt dieselbe Anlage ein zweites Geb\u00e4ude?', (('ja', ('nebengebaeude',), ()),)),
)
ANTWORT = {'nein': 'Nein', 'ja': 'Ja', 'ja_pv': 'Ja, mit eigenen Solarmodulen am Akku', 'holz': 'Holzkessel', 'solar': 'Solarthermie',
           'holz_solar': 'Holzkessel und Solarthermie'}   # EINRICHTUNG_V4: Text je Antwort im Dialog
ANTWORT_KNOTEN = {   # BAUM_V2: Text einer Antwort an genau diesem Knoten (vor ANTWORT)
    ('heizung', 'nein'): 'Anders (Gas, \u00d6l, Fernw\u00e4rme, Strom direkt)', ('heizung', 'wp'): 'W\u00e4rmepumpe',
    ('heizung', 'holz'): 'Holz (Kessel mit Puffer)', ('heizung', 'wp_holz'): 'W\u00e4rmepumpe und Holz (mit Puffer)',
    ('heizung', 'strom'): 'Heizstab im Heizwasser-Puffer',
    ('warmwasser', 'nein'): 'Ohne Speicher (Durchlauferhitzer, Kombitherme)', ('warmwasser', 'wp'): 'Von der W\u00e4rmepumpe, mit Speicher',
    ('warmwasser', 'heizung'): 'Von der Heizung (Holz, Gas, \u00d6l, Fernw\u00e4rme), mit Speicher', ('warmwasser', 'strom'): 'Nur mit Strom (Elektro-Boiler, Heizstab)',
    ('warmwasser', 'bwwp'): 'Eigene Warmwasser-W\u00e4rmepumpe (auf der Ger\u00e4te-Seite)',
    ('warmwasser', 'kombi'): 'Im Heizungs-Puffer (Kombispeicher oder Frischwasserstation, kein eigener Boiler)',
    ('solarthermie', 'puffer'): 'Ja, nur in den Puffer', ('solarthermie', 'ww'): 'Ja, nur ins Warmwasser', ('solarthermie', 'beides'): 'Ja, erst ins Warmwasser, dann in den Puffer'}
ZIEL_NUR_MIT = {'netz_fuer_wp': ('waermepumpe',), 'wp_quelle': ('waermepumpe',)}   # BAUM_V2: diese Ziele fragt der Dialog nur mit einem dieser Plaetze (Stufe 2); sonst gilt still die Vorgabe des Katalogs
ZIEL_OHNE_VORBELEGUNG = ('wp_quelle',)   # BAUM_V2: hier waehlt der Mensch (Luft ist haeufiger als Sole; die Vorgabe des Katalogs bleibt nur der Wert ohne Wahl)
BAUM_HINWEIS = {   # BAUM_V2: ein Satz unter der Frage (knapp, ohne Rueckfrage)
    'pv': 'Ohne Solarkollektoren f\u00fcr warmes Wasser; Module direkt am Steckdosen-Akku gibst du beim Akku an.',
    'auto': 'Laden an der Steckdose: auf der Ger\u00e4te-Seite erfassen.',
    'heizung': 'Gas, \u00d6l, Fernw\u00e4rme: \u201eAnders\u201c \u2013 dann kommt keine Frage zum Heizkreis. Warmwasser und Ger\u00e4te steuert die App trotzdem.',   # WAERME_ZUERST_V1
    'warmwasser': 'Speicher hei\u00dft: ein Boiler oder Tank f\u00fcr Duschwasser.',
    'puffer': 'Nicht der Warmwasser-Boiler. Beim Kombispeicher: Ja.',
    'geraete': 'Auch Laden an der Steckdose oder eine Warmwasser-W\u00e4rmepumpe.'}
GERAETE_KNOTEN = 'geraete'   # EINRICHTUNG_V4: unter Ja die Plaetze der Art verbraucher und jedes weitere gemessene Geraet (Mehrfachwahl, nicht einzeln gefragt)
IMMER = ('netz',)            # EINRICHTUNG_V4: ohne Frage, nur Werte (dazu jeder Platz der Art umgebung, sobald er einen Wert hat)
WERTE = (('strom', ('netz', 'pv')), ('speicher', ('hausakku', 'zusatzakku', 'pv_zusatzakku')), ('auto', ('auto',)),
         ('waerme_waermepumpe', ('waermepumpe',)),
         ('waerme_puffer', ('puffer',)),
         ('waerme_warmwasser', ('warmwasser',)),
         ('waerme_heizstab', ('heizstab',)),
         ('waerme_holzkessel', ('holzkessel',)),
         ('waerme_solarthermie', ('solarthermie',)),
         ('waerme_haus', ('haus',)),
         ('waerme_nebengebaeude', ('nebengebaeude',)),
         ('geraete', ()), ('umgebung', ()))   # EINRICHTUNG_V4: eine Seite je Gruppe (feste Schritt-IDs); geraete = Art verbraucher, umgebung = Art umgebung; V7: Waerme je Platz eine Seite waerme_<platz> (Reihenfolge wie Stufe 2, Heizkreise zuletzt)
STEUERUNG = 'steuerung'      # EINRICHTUNG_V6: die Seite der Stellwege (Rollen mit adapter), nach den Messwerten
HINWEIS = (   # EINRICHTUNG_V10 (Nacht 10 N1, Texte fuer Laien; Nutzer 14.11. 12:07): je Grund einer Frage (sicher(), Entdoppeln) der Klartext fuer die Oberflaeche; Muster ganz, in dieser Reihenfolge
    (r'Pflicht', 'wird gebraucht'),
    (r'Liste(?: \(Mehrfachwahl\))?', 'mehrere m\u00f6glich'),
    (r'Stellglied', 'damit wird ein Ger\u00e4t eingestellt'),
    (r'kein Kandidat(?: gefunden)?', 'nichts Passendes gefunden'),
    (r'Gleichstand', 'mehrere passen gleich gut'),
    (r'Abstand klein', 'knapp vor dem n\u00e4chsten Vorschlag'),
    (r'Geraet nicht eindeutig', 'Ger\u00e4t nicht sicher erkannt'),
    (r'kein Kandidat im Geraet', 'am vorgeschlagenen Ger\u00e4t nichts Passendes'),
    (r'Gleichstand im Geraet', 'auch am Ger\u00e4t nicht eindeutig'),
    (r'Geraet und Gesamtliste uneins', 'Ger\u00e4t und bester Vorschlag weichen ab'),
    (r'erster Kandidat auch bei .*', 'passt auch zu einem anderen Wert'),
    (r'(\d+) schon an einer Einzel-Rolle', '{0} schon bei einem anderen Wert gew\u00e4hlt'),
    (r'(\d+) an einer anderen Liste mit mehr Gruenden', '{0} passt besser zu einer anderen Liste'),
    (r'erster Kandidat schon vergeben', 'der beste Vorschlag ist schon bei einem anderen Wert gew\u00e4hlt'),
    (r'keine Vorbelegung', 'nichts vorgew\u00e4hlt'),
    (r'kein passender Name', 'kein Vorschlag passt sicher \u2013 bitte w\u00e4hlen'),   # RANKING_V1
    (r'Angabe: ohne Rolle fuer den Preis', 'wird gebraucht, weil kein dynamischer Strompreis zugeordnet ist'),   # EINRICHTUNG_V12: die Gruende der Angaben
    (r'Angabe: kein eigener Wert in Home Assistant', 'gilt, weil es daf\u00fcr in Home Assistant keinen eigenen Wert gibt'),
    (r'Angabe: neuer Standort', 'Startwert, bis genug gemessen ist \u2013 eine der beiden Angaben zum Verbrauch gen\u00fcgt'),
    (r'Angabe: ohne Puffer', 'wird gebraucht, weil die W\u00e4rmepumpe ohne Pufferspeicher heizt'),
    (r'Angabe: Warmwasser im Plan', 'damit der Plan wei\u00df, wie viel W\u00e4rme ins Warmwasser passt und wie viel ihr braucht'),   # WW_SPEICHER_V1 (V16)
    (r'Angabe: Solar oder Holz ins Warmwasser', 'damit der Plan wei\u00df, wie hei\u00df Solar oder Holz das Warmwasser machen d\u00fcrfen'),
    (r'Stellen: nie vorgewaehlt', 'nichts vorgew\u00e4hlt \u2013 du entscheidest, ob die Steuerung hier etwas stellt'),   # EINRICHTUNG_V14 STELLEN_FRAGE_V1
)
HINWEIS_SONST = 'bitte pr\u00fcfen'   # EINRICHTUNG_V10: ein Grund ohne Muster wird nie roh gezeigt (das Gate verlangt 0 davon am Referenzstandort und den 17 Standorten) [BEREINIGT_V1]
STELLER_TEXT = {'eigen': 'Diese Steuerung', 'evcc': 'evcc', 'niemand': 'Niemand, nur messen'}   # EINRICHTUNG_V12: der Text je Steller im Dialog -- die eine Stelle; ein Steller des Katalogs ohne Text hier wird nie angeboten (nie roh gezeigt): ha_profil bekommt seine Zeile, sobald es fuer den Stellweg ein Geraeteteil gibt
EVCC_HINWEIS = 'An diesem Standort arbeitet evcc. evcc nimmt Einstellungen ohne Anmeldung an: jeder im Heimnetz kann dort schreiben \u2013 in evcc ein Passwort setzen.'   # EINRICHTUNG_V12: Abschluss und Bericht, wenn evcc erkannt ist -- kein Befund
ANGABEN_SEITE = 'tarif'   # EINRICHTUNG_V12: die Seite der Angaben am Platz netz (feste Schritt-ID, nach den Werten und der Steuerung: erst dort steht fest, ob eine Preis-Rolle zugeordnet ist)
ANGABEN = (   # EINRICHTUNG_V12 (EW10 Teil a): die Kennwerte, die die Einrichtung fragt, je mit der Bedingung, unter der ihr Leser sie liest (sonst keine Frage) -- (Platz, Kennwert, Art, Argument, Grund der Frage, was ohne den Wert gilt, Gruppe). Art ohne_rolle: keine Rolle des Platzes mit ersatz_kennwert = dieser Kennwert ist zugeordnet (Verteiler PREIS_FEST_V1, zeitreihe PREIS_FEST_ZR_V1); fehlt: die feste Entity des Katalog-Schluessels kennt Home Assistant nicht (Einspeisung: Helfer fehlt, PREIS_FEST_V1; Verbrauch: die 48-h-Reihe der Steuerung gab es hier noch nie = neuer Standort, KALTSTART_ZR_V1; Untergrenze: die Floor-Vorlage fehlt, FLOOR_KENNWERT_V1); direkt: Ding am ersten Platz, keins am zweiten, eins an einem der dritten (Paar Waermepumpe ohne Puffer, DIREKT_PAAR_V1 und WF_OHNE_PUFFER_V1). Gruppe: von den Angaben einer Gruppe gilt eine (zeitreihe: grundlast_w vor jahresverbrauch_kwh). Bereich, Einheit und Text kommen aus plaetze.<platz>.kennwerte des Katalogs; ein Kennwert, den der Katalog dort nicht kennt, wird nicht gefragt. Nicht gefragt: min_lauf_min/min_pause_min (der Verteiler verlangt ein Vielfaches von 15, das der Katalog-Bereich nicht sagt)
    ('netz', 'bezug_ct_kwh', 'ohne_rolle', None, 'Angabe: ohne Rolle fuer den Preis', 'ohne dynamischen Strompreis und ohne diesen Preis kann die Steuerung nicht planen', None),
    ('netz', 'einspeisung_ct_kwh', 'fehlt', 'regler.einspeiseverguetung', 'Angabe: kein eigener Wert in Home Assistant', 'ohne Angabe rechnet die Steuerung mit ihrem Standardwert', None),
    ('netz', 'grundlast_w', 'fehlt', 'aus.zeitreihe_plan_48h', 'Angabe: neuer Standort', 'ohne eine der beiden Angaben zum Verbrauch plant die Steuerung an einem neuen Standort erst, wenn Home Assistant einige Tage Verbrauch aufgezeichnet hat', 'verbrauch'),
    ('netz', 'jahresverbrauch_kwh', 'fehlt', 'aus.zeitreihe_plan_48h', 'Angabe: neuer Standort', 'ohne eine der beiden Angaben zum Verbrauch plant die Steuerung an einem neuen Standort erst, wenn Home Assistant einige Tage Verbrauch aufgezeichnet hat', 'verbrauch'),
    ('hausakku', 'floor_pct', 'fehlt', 'akku.floor_effektiv', 'Angabe: kein eigener Wert in Home Assistant', 'ohne Angabe bleiben {floor} Prozent im Hausakku', None),
    ('waermepumpe', 'cop', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe fehlt der Grundbedarf der W\u00e4rmepumpe im Plan', None),
    ('waermepumpe', 'aufnahme_kw', 'direkt', ('waermepumpe', 'puffer', ('haus', 'warmwasser')), 'Angabe: ohne Puffer', 'ohne Angabe gibt die Steuerung der W\u00e4rmepumpe keinen zus\u00e4tzlichen eigenen Strom frei', None),
    ('haus', 'verlust_kw_k', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe gibt es keinen W\u00e4rmeplan f\u00fcr das Haus, und der Grundbedarf der W\u00e4rmepumpe fehlt im Plan', None),
    ('haus', 'raum_max_c', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe wird das Haus nicht mit eigenem Strom w\u00e4rmer geheizt', None),
    ('warmwasser', 'ww_max_c', 'direkt', ('waermepumpe', 'puffer', ('warmwasser',)), 'Angabe: ohne Puffer', 'ohne Angabe wird das Warmwasser nicht mit eigenem Strom w\u00e4rmer geheizt', None),
    ('warmwasser', 'volumen_l', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe rechnet die Steuerung mit etwa 500 Litern', None),   # WW_SPEICHER_V1 (V16): nur wenn ein Erzeuger das Warmwasser im Plan heizt
    ('warmwasser', 'personen', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe rechnet die Steuerung mit 6 kWh Warmwasser am Tag (etwa 3 bis 4 Personen)', None),
    ('puffer', 'zapf_kwh_tag', 'kombi', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe fehlt das Warmwasser im Plan des Puffers', None),
    ('warmwasser', 'soll_c', 'ww_wp', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe nimmt der Plan 52 \u00b0C an', None),   # WP_WW_V1 (V17)
    ('warmwasser', 'max_c', 'ww_solar', None, 'Angabe: Solar oder Holz ins Warmwasser', 'ohne Angabe nimmt der Plan an, dass Solar und Holz das Warmwasser nur so warm machen wie der Heizstab (vorsichtig)', None),
    ('warmwasser', 'min_c', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe gilt Warmwasser unter 45 \u00b0C als zu kalt', None),   # WW_WIRKT_V1 (V18)
)
FAEHIG_FRAGEN = (   # EINRICHTUNG_V13 NETZLADEN_FRAGE_V1: Faehigkeiten ohne Rollen als eigene Frage auf Stufe 2 -- (Faehigkeit, Frage-id, Knoten = Platz, Text, Hinweis); Vorgabe nein
    ('netzladen', 'frage.netzladen', 'hausakku', 'Darf der Hausakku aus dem Netz laden (zum billigen Viertel)?',
     'Vorgabe Nein: mit EEG-gef\u00f6rderter PV-Anlage ist Netzstrom im Akku erst seit 1.10.2026 erlaubt (MiSpeL) und bis 30.9.2027 nur mit Einschr\u00e4nkungen.'),
)
ALT_NETZLADEN = 'ja_netzladen'   # V13: eine Antwort bis V12 am Knoten hausakku = ja + frage.netzladen ja
ALT_KNOTEN = ('heizen', 'haus', 'waermequelle')   # BAUM_V2: Knoten des Baums bis V14 (antworten_neu)
BAUM_TRAEGER = {('heizung', 'wp'): ('waermepumpe',), ('heizung', 'holz'): ('holzkessel',), ('heizung', 'wp_holz'): ('waermepumpe', 'holzkessel'), ('heizung', 'strom'): ('puffer', 'heizstab')}   # BAUM_V2: die beste Annahme nimmt diese Antwort nur, wenn jeder dieser Plaetze einen Kandidaten mit allen Woertern hat
ZWEITER_STELLGLIEDER = ('hausakku', 'auto', 'sg_ready')   # V13 ZWEITER_SCHREIBER_V1: die Stellglieder (adapter), an denen eine Steuerbox nach 14a EnWG stellen kann (Speicher, Wallbox, Waermepumpe) -- widerlegt, wenn eine Box an einem anderen stellt
ZWEITER_FRAGE = 'frage.zweiter.'
ZWEITER_TEXT = 'Stellt an \u201e%s\u201c noch etwas anderes, z. B. eine Steuerbox des Netzbetreibers nach \u00a714a?'
ZWEITER_HINWEIS = 'Bei Ja stellt diese Steuerung dort nichts \u2013 nie zwei, die stellen; planen und anzeigen tut sie weiter.'
ZWEITER_GRUND = 'ein zweiter Schreiber am selben Stellglied (z. B. Steuerbox nach \u00a714a) \u2013 nie zwei Schreiber'
STELLEN = True   # STELLEN_FRAGE_V1 (EINRICHTUNG_V14): die Frage 'stellen' auf der Geraete-Seite und der Stellweg je Geraet im Entwurf; False = beides aus (Rueckweg ohne Neubau)
STELLEN_FRAGE = 'stellen'
STELLEN_ART = 'entity'       # V14: die Art aus stellweg_arten des Katalogs, die die Einrichtung anbietet
STELLEN_VOR = 'ding_'        # V14: der Vorsatz im Namen des Stellwegs (basis.anlage DING_VOR -- der Selbsttest vergleicht)
STELLEN_STELLER = 'ha_profil'
STELLEN_TEXT = 'davon stellen (Einstellung am selben Ger\u00e4t)'
STELLEN_HINWEIS = 'Die Steuerung stellt hier erst nach einer bestandenen Probe am Ger\u00e4t. Ohne Plan gilt der Normalzustand.'
STELLEN_STELLER_TEXT = 'Diese Steuerung, \u00fcber Home Assistant'
STELLEN_ABLAUF_S = 300       # V14: Vorbelegung des Ablaufs (wie die Vorgabe des generischen Entity-Treibers; stellen_gate vergleicht)
STELLEN_SCHALTER = (('aus', 'off', 'aus'), ('an', 'on', 'an'))   # V14: (Wort, Ziel, Text) eines Schalters; Vorbelegung des Normalzustands = das erste (aus)
STELLEN_GRUND = 'Stellen: nie vorgewaehlt'
NORM_EINRICHTUNG = True   # NORM_EINRICHTUNG_V1 (EINRICHTUNG_V18): eine gewaehlte Entity mit umrechenbarer Einheit bekommt still eine normierung im Entwurf. Rueckweg: sed -i 's/^NORM_EINRICHTUNG = True/NORM_EINRICHTUNG = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
GRIFFE_EINRICHTUNG = True   # GRIFFE_EINRICHTUNG_V1 (EINRICHTUNG_V20, 21.12.2026): Hausakku (Vorlage hausakku_ha) und Waermepumpe (waermepumpe_integration) ueber die Entities ihrer Integration -- wer stellt: "ueber Home Assistant", dann je Griff eine Entity und ihr Wert; das Geraet steht am Ding des Platzes im Entwurf. Rueckweg: sed -i 's/^GRIFFE_EINRICHTUNG = True/GRIFFE_EINRICHTUNG = False/'
GRIFF_VORLAGE = {'hausakku': 'hausakku_ha', 'sg_ready': 'waermepumpe_integration'}   # GRIFFE_EINRICHTUNG_V1: Stellweg (adapter) -> Vorlage des Katalogs (schalten art akku bzw. wp)
GRIFF_PLATZ = {'hausakku': 'hausakku', 'sg_ready': 'waermepumpe'}
GRIFF_STELLER_TEXT = {'hausakku': 'Diese Steuerung, \u00fcber die Einstellungen des Akkus in Home Assistant', 'sg_ready': 'Diese Steuerung, \u00fcber die Integration der W\u00e4rmepumpe in Home Assistant'}
GRIFF_WP_FRAGE = ('Wie schaltet die Steuerung die W\u00e4rmepumpe?', ['eigen', 'ha_profil', 'niemand'], ['\u00dcber den SG-Ready-Kontakt', '\u00dcber ihre Integration in Home Assistant (zum Beispiel Soll-Temperatur anheben)', 'Gar nicht, nur planen und anzeigen'])   # FEHLT_HIER_V1: niemand
GRIFF_FELDER = {   # GRIFFE_EINRICHTUNG_V1: je Stellweg die Felder (Griff, Platz in der Liste, Text, Domains, Pflicht) -- Pflicht 'sperren' haengt am Ziel (griff_pflicht)
    'hausakku': (('halten', 0, 'Entladen stoppen', ('number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False),
                 ('entladen_grenze', 0, 'Entladen begrenzen (Zahl)', ('number', 'input_number'), False),
                 ('nicht_laden', 0, 'Laden stoppen', ('number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False),
                 ('laden_grenze', 0, 'Laden begrenzen (Zahl)', ('number', 'input_number'), False),
                 ('netzladen', 0, 'Aus dem Netz laden: Ladeleistung (Zahl)', ('number', 'input_number'), False),
                 ('netzladen', 1, 'Aus dem Netz laden: Betriebsart dazu (nur wenn n\u00f6tig)', ('select', 'input_select', 'switch', 'input_boolean'), False)),
    'sg_ready': (('anheben', 0, 'Bei Sonnenstrom anheben', ('climate', 'water_heater', 'number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), True),
                 ('sperren', 0, 'Sperren, wenn kein Netzstrom', ('climate', 'water_heater', 'number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False))}
GRIFF_W = ('entladen_grenze', 'laden_grenze', 'netzladen')   # GRIFFE_EINRICHTUNG_V1: an einer Zahl dieser Griffe steht die Leistung der Zeile ($w); gleich basis.anlage AKKU_GRIFF_W
GRIFF_EINHEIT_W = {'W': 'W', 'kW': 'kW', 'MW': 'MW', '%': '%', 'A': 'A'}   # GRIFFE_EINRICHTUNG_V1: die Einheiten einer Leistungs-Zahl ($w); % braucht nenn_w, A braucht spannung_v
GRIFF_PLUS = {'anheben': 3, 'sperren': -5}   # GRIFFE_EINRICHTUNG_V1: Vorschlag in K (Soll-Temperatur bzw. Zahl der Waermepumpe)
GRIFF_SCHALTER = {'anheben': 'on', 'sperren': 'off'}   # Akku-Griffe: Schalter an (z. B. "Entladen sperren")
GRIFF_WORTE = {   # GRIFFE_EINRICHTUNG_V1: Woerter fuer die Reihenfolge der Vorschlaege (entity_id und Name, klein); gegen = nach hinten
    ('halten', 0): ('entlad|discharg', 'grenz|limit|reserve|min_soc|minimum|hold|halten|modus|mode'),
    ('entladen_grenze', 0): ('entlad|discharg', 'grenz|limit|max|leistung|power|strom|current'),
    ('nicht_laden', 0): ('lad|charg', 'grenz|limit|sperr|disable|stop|modus|mode'),
    ('laden_grenze', 0): ('lad|charg', 'grenz|limit|max|leistung|power|strom|current'),
    ('netzladen', 0): ('netz|grid|force|zwang', 'lad|charg|leistung|power'),
    ('netzladen', 1): ('modus|mode|betrieb|ems|work', 'netz|grid|force|zwang|lad|charg'),
    ('anheben', 0): ('soll|target|temperatur|temperature|heiz|heat|komfort|comfort|warmwasser|dhw|sg', 'wp|waermepumpe|w\u00e4rmepumpe|heatpump|heat_pump'),
    ('sperren', 0): ('soll|target|temperatur|temperature|sperr|block|eco|absenk|aus|off', 'wp|waermepumpe|w\u00e4rmepumpe|heatpump|heat_pump')}
GRIFF_GEGEN = {'hausakku': 'auto|car|ev_|wallbox|evcc|ladepunkt|loadpoint|fahrzeug|vehicle', 'sg_ready': 'pool|sauna|auto|car|wallbox|bwwp|brauchwasser'}
GRIFF_HART = ('fehlt', 'domain', 'option', 'bereich_hart', 'kein_griff', 'pflicht', 'einheit', 'angabe')   # GRIFFE_EINRICHTUNG_V1: so geht der Griff nie
GRIFF_WEICH = ('kein_wert', 'plus_gross', 'plus_einheit', 'doppelt')
GRIFF_TEMP = ('\u00b0C', '\u00b0F', 'K', None)   # plus an einer Zahl in diesen Einheiten ist eine Temperatur (ohne Einheit: kein Hinweis)   # einmal zeigen, ein zweites Weiter mit derselben Wahl nimmt es
PREIS_WAHL = True   # PREIS_WAHL_V1 (EINRICHTUNG_V21, 21.12.2026, Echtfall zweiter Standort: das Preisfeld bot nur einen Sensor mit "price" im Namen): jede Entity mit einer Preisreihe fuer heute (evcc, Tibber, Nord Pool, EPEX, ENTSO-E, Preis-Spiegel; basis/preis_quelle.kandidaten) steht im Preisfeld oben, gewaehlt bekommt sie still die normierung reihe preis. Rueckweg: sed -i 's/^PREIS_WAHL = True/PREIS_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
PREIS_ROLLE = 'preis.tibber'   # PREIS_WAHL_V1: die Rolle der Preisreihe (Tibber-Form)
PREIS_TZ = None   # PREIS_WAHL_V1: Zeitzone fuer "heute" (die Integration setzt die von Home Assistant; sonst die des Prozesses)
PREIS_GRUND = 'tr\u00e4gt eine Reihe von Strompreisen'   # PREIS_WAHL_V1: Grund im Angebot
HK_FRAGE = True   # HK_FRAGE_V1 (EINRICHTUNG_V22, 21.12.2026, Generalprobe: eine Waermepumpe ohne Heizkurven-Werte in HA musste fuenf Heizkreis-Pflichten wegklicken): die Rollen der Heizkurve (Stellweg ohne Baustein) fallen nach einem Nein auf "Darf die Steuerung die Heizkurve verschieben?" weg (ohne Antwort wie bis V21; Vorbelegung ja nur mit gefundener Kurve). Rueckweg: sed -i 's/^HK_FRAGE = True/HK_FRAGE = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
HK_FRAGEN = (('heizkurve', 'frage.heizkurve', 'heizung', 'Darf die Steuerung die Heizkurve der Heizung verschieben?'),)   # HK_FRAGE_V1: (Stellweg, Frage-id, Knoten, Text); das Nebengebaeude hat keine Pflicht-Rolle der Kurve (leer lassen genuegt) -- ohne Frage
HK_HINWEIS = 'Nur, wenn der Heizungsregler seine Heizkurve in Home Assistant zeigt (Kurvenpunkte, Vorlauf-Soll). Nein: keine Fragen zum Heizkreis.'   # HK_FRAGE_V1
ABSCHLUSS_KURZ = True   # ABSCHLUSS_KURZ_V1 (EINRICHTUNG_V22, 21.12.2026, Generalprobe: der Abschluss nannte interne Paketnamen und WP-Ziele ohne WP): Hilfswerte ohne Vorlage nur als Zahl; Ziele nur, wenn der Dialog sie fragt (ZIEL_NUR_MIT). Rueckweg: sed -i 's/^ABSCHLUSS_KURZ = True/ABSCHLUSS_KURZ = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
ERSATZ_TEXT = 'Hilfswerte ohne eigenen Sensor (%d): die Steuerung rechnet sie selbst \u2013 kein Zutun n\u00f6tig.'
HEIZ_WAHL = True   # HEIZ_WAHL_V1 (EINRICHTUNG_V23, 21.12.2026, Nutzer an der Test-VM: "wieso oder-Auswahl, ich muss doch mehreres waehlen koennen; was sucht Strom direkt unter Anderes und warum als erstes"): die Heizung im Dialog als Mehrfachwahl, steuerbare Erzeuger oben, nie etwas vorgewaehlt, was nicht beantwortet ist; intern bleibt der eine Wert am Knoten heizung (heiz_wert). Rueckweg: sed -i 's/^HEIZ_WAHL = True/HEIZ_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
HEIZ_WAHL_ID = 'frage.heizung_wahl'   # HEIZ_WAHL_V1: die Haken als Text 'wp,heizstab' (ueberlebt wie jede frage.*-Antwort); ohne sie gilt heiz_wahl aus dem Wert
HEIZ_OPTIONEN = (('wp', 'W\u00e4rmepumpe'), ('holz', 'Holzkessel (mit Puffer)'), ('heizstab', 'Heizstab im Heizwasser-Puffer'),
                 ('fossil', 'Gas, \u00d6l oder Fernw\u00e4rme'), ('direkt', 'Strom direkt (Infrarot, Nachtspeicher)'))   # HEIZ_WAHL_V1: was die App plant zuerst
HEIZ_HINWEIS = 'Alles ankreuzen, was heizt. Gas, \u00d6l, Fernw\u00e4rme und Strom direkt plant die App nicht mit \u2013 Warmwasser und Ger\u00e4te trotzdem.'
HEIZ_GEFUNDEN = ' \u2013 in Home Assistant gefunden'   # HEIZ_WAHL_V1: an der Option, deren Erzeuger die Suche traegt (Hinweis, kein Haken)
HEIZ_LUECKE = 'Heizstab im Heizwasser-Speicher neben W\u00e4rmepumpe oder Holz: die App plant noch ohne ihn.'
HEIZ_DIREKT = 'Strom direkt (Infrarot, Nachtspeicher) plant die App noch nicht als Heizung. Haben die Ger\u00e4te eine eigene Leistungsmessung, kannst du sie bei \u201eGer\u00e4te mit eigener Leistungsmessung\u201c (Ja) erfassen.'
HEIZ_OHNE_PLAN = ('fossil', 'direkt')   # HEIZ_WAHL_V1 / ABGLEICH_V1: diese Haken plant die App nicht (der Hinweis sagt es; Strom direkt: HEIZ_DIREKT)
HEIZ_FUND = {'wp': 'waermepumpe', 'holz': 'holzkessel'}   # VORWAHL_GEFUNDEN_V1: Option der Heizung -> der Platz, der sie eindeutig traegt (Heizstab, Puffer und Haus teilen sich Warmwasser und Holz: kein Fund)
KONFIG_ZIELE = ('optimierung', 'netz_fuer_wp', 'wp_quelle')   # KONFIG_VOLL_V1: die Ziele, die Konfigurieren -> Ziele zeigt (optionen.py, Schritt ziele)
GRIFF_STARK = {   # GRIFF_RANG_V1 (21.12.2026, vier Haushalte: vor der Verschiebung der Heizung standen die Bivalenz-Temperaturen): genau dafuer gemacht
    ('sg_ready', 'anheben'): 'request|anforder|shift|verschieb|offset|anheb|boost|sg_?ready|smart_?grid|ueberschuss|\u00fcberschuss',
    ('sg_ready', 'sperren'): 'sperr|block|absenk|request|anforder|shift|verschieb|offset|sg_?ready|smart_?grid'}
GRIFF_GEGEN_JE = {   # GRIFF_RANG_V1: ein Einstellwert der Maschine, kein Griff -- hinten, waehlbar bleibt er
    ('sg_ready', 'anheben'): 'bivalen|delta|hyster|start|stop|outdoor|aussen|au\u00dfen|duty|quiet|leise|steril|legion|defrost|abtau|cool|kuehl|k\u00fchl|schedule|zeitplan|holiday|urlaub|heater|heizstab|zuheiz|sensor|installed|max|min',
    ('sg_ready', 'sperren'): 'bivalen|delta|hyster|start|stop|outdoor|aussen|au\u00dfen|duty|quiet|leise|steril|legion|defrost|abtau|cool|kuehl|k\u00fchl|schedule|zeitplan|heater|heizstab|zuheiz|sensor|installed|max|min'}
ANTWORTEN = True   # ANTWORTEN_V1 (EINRICHTUNG_V26, 21.12.2026, vier Haushalte: Neu konfigurieren machte aus der eigenen Warmwasser-Waermepumpe 'von der Heizung' und verlor den Haken Gas): die Antworten des Baums stehen am Standort (Schluessel antworten), die Integration zeigt sie wieder. Rueckweg: sed -i 's/^ANTWORTEN = True/ANTWORTEN = False/' werkzeug/einrichtung.py (und kern.py neu bauen)


def norm_wahl(KAT, k, art, quellen):
    """NORM_WAHL_V1: die Wahl mehrerer Entities fuer eine Rolle (art 'summe': NORM_SUMME, 'paar': NORM_PAAR [plus, minus]) -> (Norm-Entity, Form, [Fehler]);
    leer = gut. Rein; ohne norm.py oder NORM_WAHL False ein Fehler (dann bleibt die Einzel-Wahl)."""
    A = _A()
    e = (KAT.get('eintraege') or {}).get(k)
    if not NORM_WAHL or getattr(A, '_norm', None) is None or not isinstance(e, dict) or k not in (NORM_SUMME if art == 'summe' else NORM_PAAR if art == 'paar' else ()):
        return None, None, ['Zusammenfassen geht hier nicht']
    q = [x for x in (quellen or [])]
    if len(set(q)) != len(q):
        return None, None, ['derselbe Wert ist zweimal gew\u00e4hlt']
    form = {art: q}
    return A._norm.norm_eid(k, e), form, list(A._norm.pruefe_form(k, form, e))


def norm_zustand(KAT, k, form, Z):
    """NORM_WAHL_V1: der Zustand der Norm-Entity einer Rolle aus den Zustaenden Z ihrer Quellen (wie Lesetor und App ihn bilden) -- fuer Pruefung und
    Live-Wert in der Einrichtung. Rein."""
    return _A()._norm.zustand(k, form, KAT['eintraege'][k], Z or {}, anzeige=anzeige(KAT, k))


def norm_wahl_eintragen(KAT, S, NF):
    """NORM_WAHL_V1: Entwurf S + NF {rolle: Form summe|paar} -> Entwurf mit normierung[rolle] fuer jede Rolle, deren Ding auf ihre Norm-Entity zeigt
    (eine gueltige Form); ein umkehren dieser Rolle faellt weg (es galt der einzelnen Entity). Rein; S bleibt unveraendert."""
    A = _A()
    if not NF or getattr(A, '_norm', None) is None:
        return S
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    S2 = json.loads(json.dumps(S))
    NM = dict(S2.get('normierung') or {})
    U = [x for x in (S2.get('umkehren') or [])]
    for d in S2.get('dinge') or []:
        for k in (RJ.get(d.get('platz'), []) if d.get('platz') else []):
            if k not in NF or not isinstance(NF[k], dict):
                continue
            if (d.get('rollen') or {}).get(K[k].get('feld')) != A._norm.norm_eid(k, K[k]) or A._norm.pruefe_form(k, NF[k], K[k]):
                continue
            NM[k] = json.loads(json.dumps(NF[k]))
            while k in U:
                U.remove(k)
    if NM:
        S2['normierung'] = NM
        if U:
            S2['umkehren'] = sorted(set(U))
        else:
            S2.pop('umkehren', None)
    return S2


def norm_wahl_aus(KAT, S):
    """NORM_WAHL_V1, fuer Neu konfigurieren: die Formen summe/paar der Rollen aus NORM_SUMME/NORM_PAAR im Entwurf oder Standort S -> {rolle: Form}. Rein."""
    NM = S.get('normierung') if isinstance(S, dict) and isinstance(S.get('normierung'), dict) else {}
    K = KAT.get('eintraege') or {}
    return {k: json.loads(json.dumps(f)) for k, f in sorted(NM.items()) if isinstance(f, dict) and k in K
            and ((k in NORM_SUMME and isinstance(f.get('summe'), list)) or (k in NORM_PAAR and isinstance(f.get('paar'), list)))}


def norm_wahl_text(KAT, NF):
    """NORM_WAHL_V1: im Abschluss, was zusammengefasst wird -> [Satz]."""
    L = []
    for k, f in sorted((NF or {}).items()):
        if isinstance(f.get('summe'), list):
            L.append('%s: zusammengez\u00e4hlt aus %s.' % (anzeige(KAT, k), ' + '.join(f['summe'])))
        elif isinstance(f.get('paar'), list) and len(f['paar']) == 2:
            L.append('%s: %s minus %s (Plus hei\u00dft Bezug).' % (anzeige(KAT, k), f['paar'][0], f['paar'][1]))
    return L


def hilfe_wahl(KAT, k):
    """NORM_WAHL_V1: der Hilfetext einer Rolle in der Einrichtung -- wie hilfe(), bei NORM_SUMME statt des Auswegs (Helfer anlegen) der Hinweis, dass mehrere
    gewaehlt werden duerfen; bei NORM_PAAR der Hinweis dazu."""
    if not NORM_WAHL or k not in NORM_HINWEIS:
        return hilfe(KAT, k)
    e = (KAT.get('eintraege') or {}).get(k)
    if not isinstance(e, dict) or not isinstance(e.get('hilfe'), dict):
        return NORM_HINWEIS[k]
    h = dict(e['hilfe'])
    h['ausweg'] = (NORM_HINWEIS[k] if k in NORM_SUMME else (h.get('ausweg', '').strip() + ' ' + NORM_HINWEIS[k]).strip())
    K2 = dict(KAT)
    K2['eintraege'] = dict(KAT['eintraege'])
    K2['eintraege'][k] = dict(e, hilfe=h)
    return hilfe(K2, k)


def _maske(t):
    """Fehlertext ohne Entity-Kennung (die Ausgabe geht in den Chat; Zweitpruefer e2211a)."""
    return _ENT.sub('<entity>', str(t))


def feld_befund(KAT, k, wert, Z):
    """PLAUSIBEL_V1 (20.12.2026, Nutzer 18:51: jeder Eintrag vor dem naechsten Schritt auf Plausibilitaet geprueft): die Befunde eines gewaehlten Werts fuer
    die Rolle k -> [(art, entity, text)], leer = passt. wert: Entity oder Liste (Listen-Rolle). Gleiche Massstaebe wie der Vorschlag (basis.anlage._kandidaten)
    und die Live-Pruefung (pruefe_live_voll): Domain, Einheit (eine Schreibweise), Zahl, Bereich, Klasse; ohne_wert duldet keinen Wert. art aus FELD_HART
    (nimmt das Feld nie) oder FELD_WEICH (nach Bestaetigung). Die Richtung (Vorzeichen) braucht alle Werte zugleich: sie prueft der Abschluss. Rein."""
    e = (KAT.get('eintraege') or {}).get(k)
    if not isinstance(e, dict):
        return []
    B = []
    for x in (wert if isinstance(wert, list) else [wert]):
        if x in (None, ''):
            continue
        z = Z.get(x) if isinstance(x, str) else None
        if not isinstance(z, dict):
            B.append(('fehlt', x, '%s gibt es in Home Assistant nicht' % x)); continue
        dom = e.get('domain') if isinstance(e.get('domain'), list) else []
        if 'zustand_aus' in e and x.startswith('sensor.') and hasattr(_A(), 'zustand_aus'):   # ZUSTAND_WAHL_V1: eine Zahl des Verdichters geht auch
            at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
            if _A().zustand_aus(at.get('unit_of_measurement'), e) is None:
                B.append(('einheit', x, '%s passt nicht: hier geht ein Ein/Aus-Melder oder ein Wert in %s' % (x, ', '.join('U/min' if u_ == 'rpm' else u_ for u_ in e['zustand_aus'])))); continue
            st = str(z.get('state')).lower()
            if st in ('unknown', 'unavailable', 'none', ''):
                B.append(('kein_wert', x, '%s liefert gerade keinen Wert' % x)); continue
            try:
                ok = math.isfinite(float(st))
            except ValueError:
                ok = False
            if not ok:
                B.append(('keine_zahl', x, '%s liefert keine Zahl (%s)' % (x, st[:30])))
            continue
        if dom and x.split('.', 1)[0] not in dom:
            B.append(('domain', x, '%s passt nicht: hier geht nur %s' % (x, ' oder '.join(DOMAIN_TEXT.get(d_, d_) for d_ in dom)))); continue
        pb_ = preis_befund(Z, x) if k == PREIS_ROLLE else None   # PREIS_WAHL_V1: eine Preisreihe in fremder Form wird an der normierten Reihe geprueft
        if pb_ is not None:
            B += pb_; continue
        at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
        st = z.get('state')
        tot = st is None or str(st).lower() in ('unknown', 'unavailable', 'none', '')
        soll = e.get('einheit')
        ist = at.get('unit_of_measurement')
        if soll is not None and ist is None and tot:
            pass   # nach einem Neustart meldet HA eine tote Entity oft ohne Einheit -- das sagt nichts ueber die Einheit (Pruefer Fachmann 1)
        elif soll is not None and ist is None:
            B.append(('ohne_einheit', x, '%s meldet keine Einheit, gebraucht wird %s \u2013 bitte pr\u00fcfen, ob der Wert in %s ist' % (x, soll, soll))); continue
        elif soll is not None and _A()._einheit(ist) != _A()._einheit(soll) and not (NORM_EINRICHTUNG and hasattr(_A(), 'norm_umrechenbar') and _A().norm_umrechenbar(k, ist, e) is not None):
            B.append(('einheit', x, '%s misst in %s, gebraucht wird %s. Tipp: ein Template-Helfer kann umrechnen (Einstellungen \u2192 Ger\u00e4te & Dienste \u2192 Helfer)' % (x, ist, soll))); continue
        if tot:
            if e.get('ohne_wert') is not True:
                B.append(('kein_wert', x, '%s liefert gerade keinen Wert' % x))
            continue
        if soll is not None:
            try:
                w = float(str(st)); ok = math.isfinite(w)
            except (TypeError, ValueError):
                ok = False
            if not ok:
                B.append(('keine_zahl', x, '%s liefert keine Zahl (%s)' % (x, str(st)[:30]))); continue
            f_ = _A().norm_umrechenbar(k, ist, e) if NORM_EINRICHTUNG and hasattr(_A(), 'norm_umrechenbar') and _A()._einheit(ist) != _A()._einheit(soll) else None
            if f_ is not None:   # NORM_WAHL_V1: der Bereich gilt in der Katalog-Einheit (kW -> W)
                w = f_(w)
            b = e.get('bereich')
            zl = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool)
            if isinstance(b, list) and len(b) == 2 and all(y is None or zl(y) for y in b) and ((b[0] is not None and w < b[0]) or (b[1] is not None and w > b[1])):
                B.append(('bereich', x, '%s zeigt %s %s, plausibel ist %s' % (x, _zahl_text(w), soll, ('bis %s' % _zahl_text(b[1])) if b[0] is None else (('ab %s' % _zahl_text(b[0])) if b[1] is None else '%s bis %s' % (_zahl_text(b[0]), _zahl_text(b[1])))))); continue
        kl = e.get('klasse') if isinstance(e.get('klasse'), dict) else {}
        if isinstance(kl.get('device_class'), str) and at.get('device_class') not in (None, kl['device_class']):
            B.append(('klasse', x, '%s ist als %s gemeldet, erwartet %s' % (x, KLASSE_TEXT.get(at.get('device_class'), at.get('device_class')), KLASSE_TEXT.get(kl['device_class'], kl['device_class']))))
    return B


def teil_auswahl(KAT=None):
    """TEIL_V1 (20.12.2026, Nutzer 18:50: nach der Ersteinrichtung einzeln erweitern): die Knoten des Baums, die einen Teil der Anlage bringen (eine Antwort mit
    Platz) oder die Geraete -> [(knoten, Frage)] in der Reihenfolge von BAUM. 'speicher' selbst bringt keinen Platz (das tun hausakku/zusatzakku). Rein."""
    return [(k, TEIL_NAMEN.get(k, t)) for k, _el, t, A in BAUM if k == GERAETE_KNOTEN or any(pl for _w, pl, _f in A)]


def _zahl(Z, eid):
    z = Z.get(eid) if isinstance(eid, str) else None
    if not isinstance(z, dict) or z.get('state') in _TOT:
        return None
    try:
        x = float(str(z.get('state')))
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _nw(c):
    return sum(1 for g in c.get('gruende') or [] if ' nennt ' in g)


def _rang(c):
    """ZWEIT_V1: Reihenfolge wie basis.anlage._kandidaten (Unpassendes hinten, evcc vorn, Zahl der Gruende, ohne Wert bei Gleichstand hinten) --
    jede Umsortierung hier haengt nur Feineres an diesen Schluessel an, nie an seiner Stelle."""
    g_ = c.get('gruende') or []
    return (bool(c.get('passt_nicht')), 0 if 'von evcc' in g_ else 1 if getattr(_A(), 'GENAU', '-') in g_ else 2, not c.get('vorbelegbar', True), -len(c.get('gruende') or []), bool(c.get('vermerk')))


def _naechster(kand):
    """ZWEIT_V1: die meisten Gruende unter den uebrigen passenden Kandidaten (-1 ohne) -- der erste steht nicht immer wegen der Zahl vorn (evcc)."""
    return max([len(c['gruende']) for c in kand[1:] if not c.get('passt_nicht')] or [-1])


def sicher(e, kand, kand_g=None, geraet_eindeutig=False, mit_geraeten=False):
    """-> (True, []) wenn die Rolle ohne Frage zugeordnet werden darf, sonst (False, [Gruende der Frage]). kand = Kandidaten ueber alle
    (sortiert wie basis.anlage.vorschlag), kand_g = Kandidaten im vorbelegten Geraet. Regel: Kopf der Datei (Stufe 3)."""
    g = []
    if e.get('pflicht', True):
        g.append('Pflicht')
    if e.get('liste'):
        g.append('Liste')
    if set(e.get('domain') or []) - set(LESEN):
        g.append('Stellglied')
    if not kand:
        return False, g + ['kein Kandidat']
    if not kand[0].get('vorbelegbar', True):   # RANKING_V1: der erste traegt die Rolle nicht im Namen oder etwas Gegenteiliges
        g.append('kein passender Name')
    n0 = len(kand[0]['gruende']); n1 = _naechster(kand)
    if n0 <= n1:   # ZWEIT_V1: gegen den besten der uebrigen, nicht nur den zweiten
        g.append('Gleichstand')
    elif _nw(kand[0]) < 1:   # sortiert nach der Zahl der Gruende: ohne Gleichstand steht der erste mindestens einen Grund vorn
        g.append('Abstand klein')
    if mit_geraeten:
        if not geraet_eindeutig:
            g.append('Geraet nicht eindeutig')
        elif not kand_g:
            g.append('kein Kandidat im Geraet')
        else:
            m0 = len(kand_g[0]['gruende']); m1 = _naechster(kand_g)
            if m0 <= m1:
                g.append('Gleichstand im Geraet')
            elif kand_g[0]['entity'] != kand[0]['entity']:
                g.append('Geraet und Gesamtliste uneins')
    return not g, g


def _schluessel_geraet(x):
    return (x['art'] == 'fach', -x['fuellt'], -x['klasse'], -x['hinweise'])


def rollen_je_platz(KAT):
    """je Platz seine Rollen (Gruppe rolle, nicht entfallend), sortiert nach Schluessel. (EINRICHTUNG_V4: aus einrichten() und entwurf.py der Integration)"""
    R = {}
    for k, e in sorted(KAT['eintraege'].items()):
        if e.get('gruppe') == 'rolle' and not (isinstance(e.get('entfaellt'), str) and e['entfaellt'].strip()) and isinstance(e.get('platz'), str):
            R.setdefault(e['platz'], []).append(k)
    return R


def baum_pruefen(KAT):
    """EINRICHTUNG_V4: Katalog gegen BAUM, WERTE, IMMER -- jeder Platz hat genau einen Weg in den Dialog und genau eine Werte-Seite, jede Faehigkeit ohne
    Rollen steht im Baum, der Baum hat zwei Stufen. -> [Fehler]; leer = passt."""
    PL = KAT.get('plaetze') or {}
    f = []
    ids = [b[0] for b in BAUM]
    weg = {}
    for i, (kid, el, _t, aw) in enumerate(BAUM):
        if el is not None:
            if el[0] not in ids[:i]:
                f.append('Baum: %s vor seinem Eltern-Knoten %s' % (kid, el[0]))
            elif BAUM[ids.index(el[0])][1] is not None:
                f.append('Baum: %s haengt an %s (mehr als zwei Stufen)' % (kid, el[0]))
            elif not el[1] or any(x not in [w for w, _p, _f in BAUM[ids.index(el[0])][3]] for x in (el[1] if isinstance(el[1], tuple) else (el[1],))):   # BAUM_V2: auch ein Tupel
                f.append('Baum: %s haengt an einer Antwort %s, die %s nicht kennt' % (kid, el[1], el[0]))
        if [w for w, _p, _f in aw].count('nein') or len({w for w, _p, _f in aw}) != len(aw):
            f.append('Baum: %s hat nein oder eine Antwort doppelt' % kid)
        for _w, pl, _fa in aw:
            for p in pl:
                weg.setdefault(p, set()).add(kid)
    for p in PL:
        a = PL[p].get('art')
        n = (1 if weg.get(p) else 0) + (p in IMMER) + (a in ('umgebung', 'verbraucher'))   # BAUM_V2: im Baum darf ein Platz an mehreren Knoten haengen
        if n != 1:
            f.append('Platz %s: %d Wege in den Dialog (SOLL 1: Baum, IMMER, Art umgebung oder verbraucher)' % (p, n))
        s = sum(1 for _g, gp in WERTE if p in gp) + (a in ('umgebung', 'verbraucher'))
        if s != 1:
            f.append('Platz %s: auf %d Werte-Seiten (SOLL 1)' % (p, s))
    for (k_, w_) in sorted(ANTWORT_KNOTEN):   # BAUM_V2: jeder Text gehoert zu einem Knoten und einer Antwort, die es gibt
        if k_ not in ids or (w_ != 'nein' and w_ not in [w for w, _p, _f in BAUM[ids.index(k_)][3]]):
            f.append('ANTWORT_KNOTEN: %s=%s gibt es im Baum nicht' % (k_, w_))
    for z_, pl_ in sorted(ZIEL_NUR_MIT.items()):   # BAUM_V2: Ziel und Plaetze gibt es im Katalog
        if z_ in (KAT.get('ziele') or {}) and any(p_ not in PL for p_ in pl_):
            f.append('ZIEL_NUR_MIT: Plaetze %s des Ziels %s nicht im Katalog' % (list(pl_), z_))
    for k_ in sorted(set(BAUM_HINWEIS) - set(ids)):
        f.append('BAUM_HINWEIS: Knoten %s gibt es nicht' % k_)
    fa_baum = {x for _k, _e, _t, aw in BAUM for _w, _p, fa in aw for x in fa} | {q[0] for q in FAEHIG_FRAGEN}   # V13: Faehigkeiten als eigene Frage
    for b, d in sorted((KAT.get('bausteine') or {}).items()):
        if not (d or {}).get('rollen') and b not in fa_baum and b not in {x.get('baustein') for x in (KAT.get('adapter') or {}).values() if isinstance(x, dict)}:   # V11: der Baustein eines Stellwegs ohne Rolle traegt die Frage adapter.<name>
            f.append('Faehigkeit %s ohne Rollen steht nicht im Baum' % b)
    AD = KAT.get('adapter') or {}   # V6: Stellwege
    KB = KAT.get('bausteine') or {}
    if not isinstance(AD, dict):
        return f + ['adapter: kein Abschnitt {name: {text, platz[, baustein]}}']
    for a, x in sorted(AD.items()):
        if not isinstance(x, dict) or x.get('platz') not in PL or not isinstance(x.get('text'), str) or not x['text'].strip():
            f.append('Stellweg %s: ohne Platz des Katalogs oder ohne Text' % a); continue
        b = x.get('baustein')
        if b is not None:
            r_a = sorted(k for k, e in KAT['eintraege'].items() if e.get('adapter') == a)
            if b not in KB:
                f.append('Stellweg %s: Baustein %s steht nicht im Katalog' % (a, b))
            elif not set(r_a) <= set(KB[b].get('rollen') or []) or (not r_a and KB[b].get('rollen')):   # V11: ein Stellweg ohne Rolle hat einen Baustein ohne Rolle
                f.append('Stellweg %s: seine Rollen stehen nicht alle im Baustein %s' % (a, b))
    for k, e in sorted(KAT['eintraege'].items()):
        a = e.get('adapter')
        if a is None:
            continue
        if e.get('gruppe') != 'rolle' or a not in AD or not isinstance(AD.get(a), dict) or e.get('platz') != AD[a].get('platz'):
            f.append('Rolle %s: Stellweg %r unbekannt oder an einem anderen Platz' % (k, a))
    return f


def stellweg_aus(KAT, antworten):
    """EINRICHTUNG_V6: die Rollen der Stellwege mit Baustein, deren Frage adapter.<name> nicht 'ja' hat -> set. Ein Stellweg ohne Baustein ist nie aus
    (er wird nicht gefragt). V12: 'ja' = der Steller der Vorgabe (stellt_selbst)."""
    AD = KAT.get('adapter') or {}
    an = {a for a, x in AD.items() if isinstance(x, dict) and x.get('baustein') is not None and stellt_selbst(KAT, a, antworten.get('adapter.' + a))}
    aus = {k for k, e in KAT['eintraege'].items() if e.get('adapter') in AD and (AD[e['adapter']] or {}).get('baustein') is not None and e['adapter'] not in an}
    if HK_FRAGE:   # HK_FRAGE_V1: die Heizkurve nur nach einem Ja auf ihre Frage
        for a_, fid_, _kn, _t in HK_FRAGEN:
            if a_ in AD and (antworten or {}).get(fid_) == 'nein':   # ohne Antwort (alte Antworten, CLI-Raten) bleibt die Kurve wie bis V21
                aus |= {k for k, e in KAT['eintraege'].items() if e.get('adapter') == a_}
    if GRIFFE_EINRICHTUNG and (antworten or {}).get('adapter.sg_ready') in ('ha_profil', 'niemand') and 'sg_ready' in griff_wege(KAT):   # GRIFFE_EINRICHTUNG_V1: die WP ueber ihre Integration -- der Kontakt ist aus (Werte-Seiten und Entwurf)
        aus |= {k for k, e in KAT['eintraege'].items() if e.get('adapter') == 'sg_ready' and set(e.get('domain') or []) - set(LESEN)}
    return aus


def baum(antworten):
    """EINRICHTUNG_V4: Antworten {knoten: wert} -> (Plaetze, Faehigkeiten, gestellte Knoten in Reihenfolge). Ein Knoten der Stufe 2 ist nur gestellt,
    wenn sein Eltern-Knoten gestellt ist und die passende Antwort hat; Antworten an nicht gestellten Knoten zaehlen nie."""
    antworten = antworten_neu(antworten)   # V13
    gestellt, pl, fa = [], set(), set()
    for kid, el, _t, aw in BAUM:
        if el is not None and (el[0] not in gestellt or not eltern_ok(el, antworten)):
            continue
        gestellt.append(kid)
        for w, p_, f_ in aw:
            if antworten.get(kid) == w:
                pl.update(p_); fa.update(f_)
    return pl, fa, gestellt


def eltern_ok(el, antworten):
    """BAUM_V2: traegt die Antwort am Eltern-Knoten das Kind? el = (knoten, antwort | (antwort, ...))."""
    return (antworten or {}).get(el[0]) in (el[1] if isinstance(el[1], tuple) else (el[1],))


def antwort_text(kid, w):
    """BAUM_V2: der Text der Antwort w am Knoten kid -- ANTWORT_KNOTEN, sonst ANTWORT, sonst w."""
    return ANTWORT_KNOTEN.get((kid, w)) or ANTWORT.get(w, w)


def ww_annahme(antworten):
    """BAUM_V2: die Annahme fuer warmwasser, wenn Speicher und Heizstab da sind (Vorschlag, Neu konfigurieren): mit eigener Heizung kommt das Warmwasser
    von ihr (WP ohne Puffer: von der WP, sonst von der Heizung) und der Heizstab steckt zusaetzlich im Speicher; ohne Heizung nur mit Strom. Gleiche
    Plaetze, aber kein Kennwert speicher=haus aus einer Vermutung."""
    a = antworten or {}
    if a.get('warmwasser') != 'strom' or a.get('heizung') not in ('wp', 'holz', 'wp_holz'):
        return a.get('warmwasser')
    return 'wp' if a.get('heizung') == 'wp' and a.get('puffer') != 'ja' else 'heizung'


def baum_kennwerte(antworten, pl):
    """BAUM_V2: Kennwerte, die aus den Antworten folgen -> {platz: {kennwert: wert}}. Heute einer: eine Waermepumpe ohne Puffer, die das Warmwasser
    NICHT macht (Warmwasser von einer anderen Heizung, nur mit Strom oder eigener Warmwasser-WP), heizt nur das Haus (Kennwert speicher = haus; ohne ihn heizt das Paar ohne
    Puffer Haus und Warmwasser, DIREKT_PAAR_V1)."""
    a = antworten_neu(antworten) or {}
    K = {}
    if {'waermepumpe', 'haus', 'warmwasser'} <= set(pl) and 'puffer' not in pl and a.get('warmwasser') in ('heizung', 'strom', 'bwwp'):
        K['waermepumpe'] = {'speicher': 'haus'}
    if {'heizstab', 'puffer'} <= set(pl) and a.get('heizung') == 'strom' and not (a.get('warmwasser') == 'strom' or a.get('heizstab') == 'ja'):   # WW_SPEICHER_V1 (V16): der Heizstab heizt den Puffer (ohne Kennwert hiesse es: im Warmwasser)
        K['heizstab'] = {'speicher': 'puffer'}
    if {'waermepumpe', 'puffer', 'warmwasser'} <= set(pl) and a.get('warmwasser') == 'wp':   # WP_WW_V1 (V17): die WP laedt Warmwasser mit Vorrang und den Puffer
        K['waermepumpe'] = {'speicher': 'warmwasser,puffer'}
    if {'holzkessel', 'puffer', 'warmwasser'} <= set(pl) and a.get('warmwasser') == 'heizung':   # WW_WIRKT_V1 (V18): Warmwasser von der Heizung mit Holzkessel -- der Kessel laedt zuerst das Warmwasser (Ventil/Thermostat), dann den Puffer
        K['holzkessel'] = {'speicher': 'warmwasser,puffer'}
    if 'solarthermie' in pl and 'warmwasser' in pl and a.get('solarthermie') in ('ww', 'beides'):   # WW_SPEICHER_V1 (V16): Solar zuerst ins Warmwasser
        K['solarthermie'] = {'speicher': 'warmwasser' if a.get('solarthermie') == 'ww' or 'puffer' not in pl else 'warmwasser,puffer'}
    return K


def baum_luecken(antworten):
    """BAUM_V2: was gefragt ist, aber die Steuerung noch nicht plant -> [Klartext] (leer = alles geplant). Eine Wahrheit fuer CLI und Abschluss."""
    a = antworten_neu(antworten) or {}
    pl, _f, g = baum(a)
    L = []
    if a.get('warmwasser') == 'wp' and 'waermepumpe' not in pl:
        L.append('Warmwasser von der W\u00e4rmepumpe, aber keine W\u00e4rmepumpe als Heizung gew\u00e4hlt: das Warmwasser wird nicht geplant.')
    if a.get('warmwasser') == 'bwwp':
        L.append('Die Warmwasser-W\u00e4rmepumpe plant die App als Ger\u00e4t: auf der Ger\u00e4te-Seite w\u00e4hlen.')
    if a.get('heizung') == 'strom' and (a.get('warmwasser') == 'strom' or a.get('heizstab') == 'ja'):   # WW_SPEICHER_V1 (V16): ein Heizstab im Puffer allein wird geplant
        L.append('Heizstab im Puffer und im Warmwasser: geplant wird nur der Heizstab im Warmwasser, der im Puffer nicht.')
    if 'solarthermie' in pl and 'puffer' not in pl:
        L.append('Solarkollektoren werden nur mit Heizungs-Puffer geplant; hier noch nicht.')
    elif 'solarthermie' in pl and a.get('solarthermie') in ('ww', 'beides') and 'warmwasser' not in pl and a.get('warmwasser') != 'kombi':   # WW_SPEICHER_V1: der Plan rechnet sie dann in den Puffer (Paar)
        L.append('Solarkollektoren ins Warmwasser, aber kein Warmwasserspeicher gew\u00e4hlt: sie werden f\u00fcr den Puffer geplant.')
    if a.get('warmwasser') == 'kombi' and 'puffer' not in pl:   # WW_SPEICHER_V1 (V16)
        L.append('Warmwasser im Heizungs-Puffer, aber kein Puffer gew\u00e4hlt: das Warmwasser wird nicht geplant.')
    if HEIZ_WAHL and 'heizstab' in str(a.get(HEIZ_WAHL_ID) or '').split(',') and a.get('heizung') in ('wp', 'holz', 'wp_holz'):   # HEIZ_WAHL_V1
        L.append(HEIZ_LUECKE)
    if HEIZ_WAHL and 'direkt' in str(a.get(HEIZ_WAHL_ID) or '').split(','):   # HEIZ_WAHL_V1 (Nutzer 21.12. 14:40: Strom direkt waere leicht zu steuern)
        L.append(HEIZ_DIREKT)
    return L


def entwurf_bauen(KAT, antworten, ziele, wahl, umkehren=(), verbraucher=(), schaltbar=(), text=None, angabe=None, vorlage_ohne=(), stellen=(), geraete=None, zustaende=None, griffe=None, geraet_alt=None, fehlt=()):
    """EINRICHTUNG_V4: Antworten -> Standort in der Form von anlage.json (ANLAGE_V9), ohne die Marke 'entwurf' (die setzen --aus und die Integration).
    Eine Wahrheit fuer CLI (einrichten: alle Vorbelegungen) und Integration (die Antworten im Dialog). antworten = {knoten: wert}, wahl = {rolle: entity |
    [entity]}, verbraucher = [{'entity', 'platz' (ein Platz der Art verbraucher oder None), 'text'}] in Reihenfolge, schaltbar = Entities mit Schalter am
    Geraet (Kennwert schaltbar: nur ein Vermerk fuer das Uebernehmen, kein Leser). Ding je Platz: Netz immer, Baum-Plaetze mit Ja, umgebung mit einem Wert,
    verbraucher am Platz; jedes weitere gewaehlte Geraet ein Ding ohne Platz (nie mit name, nie ausser_grundlast/steuerbar).
    V12: antworten adapter.<name> = der Steller (steller()); ein Steller, der weder die Vorgabe noch niemand ist, wird der Eintrag stellwege {name:
    steller} bei Baustein aus. angabe = {'<platz>.<kennwert>': Zahl} -- die Antworten auf angaben() als Kennwert am Ding des Platzes (None/'' = nicht
    gesetzt; ohne Ding am Platz nichts; keine Zahl des Katalog-Bereichs -> ValueError, nie gekappt). vorlage_ohne = ohne_vorlage() -> der Eintrag
    ohne_vorlage. Ohne eines davon traegt der Entwurf den Schluessel nicht (Referenzstandort: wie V11).
    V14 STELLEN_FRAGE_V1: stellen = [{'geraet': Entity der Leistung eines gewaehlten Geraets, 'stellweg': Eintrag aus stellweg_bauen()}] -- der Stellweg
    steht am Ding dieses Geraets (je Ding einer), dazu der Eintrag stellwege {ding_<id>: ha_profil}; ein Geraet, das nicht gewaehlt ist, oder ein
    zweiter Stellweg am selben Ding -> ValueError (nie still weggelassen). Ohne stellen wie V13. STELLEN_SPERRE_V1: mit geraete (Geraete-Auszug) traegt ein
    Entwurf mit Stellweg je Geraet dazu stellen_sperre (basis.anlage.stellen_sperre an den Dingen dieses Entwurfs); ohne geraete fehlt sie und pruefe() meldet
    'nicht gegen zwei Schreiber geprueft'.
    FEHLT_HIER_V1: fehlt = die Pflicht-Rollen, die es hier ausdruecklich nicht gibt -- rechnet der Plan ohne sie, stehen sie als fehlt_hier im Entwurf (dazu die
    Pflicht-Rollen eines Stellwegs mit nein); rechnet er nicht, faellt ihr Platz weg (platz_ohne)."""
    PL = KAT.get('plaetze') or {}
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    antworten = antworten_neu(antworten)   # V13
    pl_baum, faehig, _g = baum(antworten)
    weg_ = {p: k for p, k in platz_ohne(KAT, wahl, fehlt).items() if p in pl_baum}   # FEHLT_HIER_V1
    pl_baum = set(pl_baum) - set(weg_)
    faehig = set(faehig) | faehig_fragen(antworten, pl_baum)   # V13 NETZLADEN_FRAGE_V1
    sw_aus = stellweg_aus(KAT, antworten)   # V6
    if GRIFFE_EINRICHTUNG and antworten.get('adapter.sg_ready') in ('ha_profil', 'niemand') and 'sg_ready' in griff_wege(KAT):   # GRIFFE_EINRICHTUNG_V1: ueber die Integration -- der Kontakt entfaellt
        sw_aus = set(sw_aus) | {k for k, e in K.items() if e.get('adapter') == 'sg_ready' and set(e.get('domain') or []) - set(LESEN)}
    kw_baum = baum_kennwerte(antworten, pl_baum)   # BAUM_V2
    sb = set(schaltbar)
    vp, rest = {}, []
    for v in (verbraucher if antworten.get(GERAETE_KNOTEN) == 'ja' else ()):
        if v.get('platz') in PL and PL[v['platz']].get('art') == 'verbraucher' and v['platz'] not in vp:
            vp[v['platz']] = v
        else:
            rest.append(v)
    D = []
    for p in PL:
        a = PL[p].get('art')
        R = {}
        if a == 'verbraucher':
            if p not in vp:
                continue
            for k in RJ.get(p, []):
                if K[k].get('feld') == 'w':
                    R['w'] = vp[p]['entity']
            D.append({'id': p, 'art': a, 'platz': p, 'text': str(PL[p].get('text') or ''), 'rollen': R,
                      'kennwerte': {'schaltbar': True} if vp[p]['entity'] in sb else {}})
            continue
        for k in RJ.get(p, []):
            w = wahl.get(k)
            if w and k not in sw_aus:   # V6: ein Stellweg mit nein bekommt keine Rolle
                R[K[k]['feld']] = w
        if p in IMMER or p in pl_baum or (a == 'umgebung' and R):
            D.append({'id': p, 'art': a, 'platz': p, 'text': str(PL[p].get('text') or ''), 'rollen': R, 'kennwerte': dict(kw_baum.get(p) or {})})   # BAUM_V2
    ids = {d['id'] for d in D}
    for v in rest:
        i = re.sub(r'[^a-z0-9_]', '_', str(v['entity']).split('.', 1)[-1].lower())[:40] or 'geraet'
        j, n = i, 2
        while j in ids:
            j = '%s_%d' % (i, n); n += 1
        ids.add(j)
        D.append({'id': j, 'art': 'verbraucher', 'platz': None, 'text': str(v.get('text') or ''), 'rollen': {'w': v['entity']},
                  'kennwerte': {'schaltbar': True} if v['entity'] in sb else {}})
    SWD = {}   # V14 STELLEN_FRAGE_V1: die Stellwege je Geraet
    for q in ((stellen or ()) if STELLEN else ()):
        d = next((d_ for d_ in D if d_['art'] == 'verbraucher' and d_['rollen'].get('w') == q.get('geraet')), None) if isinstance(q, dict) else None
        if d is None or 'stellweg' in d or not isinstance(q.get('stellweg'), dict):
            raise ValueError('Stellen: das Ger\u00e4t dazu ist nicht gew\u00e4hlt, tr\u00e4gt schon eine Einstellung oder die Angabe ist unvollst\u00e4ndig')
        d['stellweg'] = json.loads(json.dumps(q['stellweg'])); SWD[STELLEN_VOR + d['id']] = STELLEN_STELLER
    da = {d['platz'] for d in D if d['platz']}
    KB = KAT.get('bausteine') or {}
    B = {}
    AD = KAT.get('adapter') or {}
    ad_b = {x.get('baustein'): a for a, x in AD.items() if isinstance(x, dict) and x.get('baustein') is not None}
    for b in sorted(KB):
        pl = sorted({K[r].get('platz') for r in KB[b].get('rollen') or [] if isinstance(K.get(r, {}).get('platz'), str)})
        if not pl and b in ad_b and isinstance(AD[ad_b[b]].get('platz'), str):   # V11: Stellweg ohne Rolle -- sein Baustein haengt am Platz des Stellwegs
            pl = [AD[ad_b[b]]['platz']]
        B[b] = any(p in da for p in pl) if pl else b in faehig
        if b in ad_b:   # V6: der Baustein eines Stellwegs ist an, wenn sein Platz da ist UND die Frage ja hat
            B[b] = B[b] and stellt_selbst(KAT, ad_b[b], antworten.get('adapter.' + ad_b[b]))   # V12: ja = der Steller der Vorgabe
    
    S = {'version': 'ANLAGE_V9', 'standort': text or 'ENTWURF %s -- nicht uebernommen' % VERSION, 'dinge': D, 'bausteine': B, 'ziele': dict(ziele)}
    if umkehren:
        S['umkehren'] = sorted(set(umkehren))
    SW = {}   # V12: wer stellt -- nur was weder die Vorgabe (Baustein an) noch niemand (Baustein aus) ist, braucht den Eintrag
    for b in sorted(ad_b):
        a = ad_b[b]; s = steller(KAT, a, antworten.get('adapter.' + a))
        if s not in ('ja', 'nein', 'niemand') and not stellt_selbst(KAT, a, s) and AD[a].get('platz') in da:
            SW[a] = s
    SW.update(SWD)   # V14
    if GRIFFE_EINRICHTUNG and antworten.get('adapter.sg_ready') == 'ha_profil' and 'sg_ready' in griff_wege(KAT) and GRIFF_PLATZ['sg_ready'] in da:   # GRIFFE_EINRICHTUNG_V1
        SW['sg_ready'] = 'ha_profil'
    for a_, G_ in sorted((griffe or {}).items()) if GRIFFE_EINRICHTUNG else ():   # GRIFFE_EINRICHTUNG_V1: das Geraet am Ding seines Platzes (nur mit Steller ha_profil)
        d_ = next((d for d in D if d['platz'] == GRIFF_PLATZ.get(a_)), None)
        if d_ is not None and a_ in griff_wege(KAT) and SW.get(a_) == 'ha_profil' and isinstance(G_, dict):
            d_['geraet'] = griff_geraet(a_, G_, (geraet_alt or {}).get(a_))
    if SWD and geraete is not None:   # STELLEN_SPERRE_V1
        S['stellen_sperre'] = _A().stellen_sperre(D, geraete, KAT)
    if SW:
        S['stellwege'] = SW
    for kk in sorted(angabe or {}):   # V12: die Angaben als Kennwerte
        w = angabe[kk]; p, _s, n = str(kk).partition('.')
        if w is None or w == '':
            continue
        fe = angabe_fehler(KAT, p, n, w)
        if fe:
            raise ValueError('Angabe: ' + fe)
        for d in D:
            if d['platz'] == p:
                d['kennwerte'][n] = int(w) if float(w).is_integer() else float(w); break
    if vorlage_ohne:
        S['ohne_vorlage'] = sorted(set(vorlage_ohne))
    aw_ = {k_: w_ for k_, w_ in sorted((antworten or {}).items()) if isinstance(w_, str) and (k_ in _g or k_.startswith('frage.'))}   # ANTWORTEN_V1: was der Mensch gesagt hat, steht am Standort
    aw_.update({'weg.' + p_: ','.join(sorted(k_ for k_ in set(fehlt or ()) if (K.get(k_) or {}).get('platz') == p_ and isinstance(K[k_].get('fehlt'), dict) and K[k_]['fehlt'].get('ohne_platz') and not (wahl or {}).get(k_))) for p_ in weg_})   # welcher Teil wegfiel und an welchem Wert es lag: Neu konfigurieren zeigt es wieder an
    if ANTWORTEN and aw_:
        S['antworten'] = aw_
    fh_ = fehlt_liste(KAT, D, set(fehlt or ()) | set(sw_aus))   # FEHLT_HIER_V1
    if fh_:
        S['fehlt_hier'] = fh_
    ns_ = zweiter_ns(KAT, S, antworten)   # V13 ZWEITER_SCHREIBER_V1: ohne Ja kein Schluessel (Referenzstandort: wie V12)
    if ns_:
        S['nicht_scharf'] = ns_
    if zustaende is not None:   # NORM_EINRICHTUNG_V1 (EINRICHTUNG_V18): mit den Zustaenden die stille Umrechnung
        S = normierung_bilden(KAT, zustaende, S)
    return S


def werte_seiten(E, KAT, antworten):
    """EINRICHTUNG_V4: die Werte-Seiten fuer diese Antworten -> [(gruppe, [rollen als Felder], sicher)] in der Reihenfolge von WERTE, nur Seiten mit
    einem Feld (geraete: Seite, sobald der Knoten geraete Ja hat; ihre Felder sind die Fragen verbraucher / verbraucher_schaltbar). Feld = Rolle mit Frage
    ('bitte pruefen') oder Pflicht ohne Frage; die sicher erkannten (ohne Frage) zaehlen nur (sie stehen im Entwurf)."""
    PL = KAT.get('plaetze') or {}
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    pl_baum, _fa, _g = baum(antworten)
    F = {f['rolle'] for f in E['fragen'] if f.get('rolle')}
    O = {o['rolle'] for o in E['ohne_frage']}
    AD = KAT.get('adapter') or {}
    sw_aus = stellweg_aus(KAT, antworten)
    S = []
    AG = {q['seite'] for q in angaben(KAT, antworten, {}, E.get('fehlt') or ())}   # V12: eine Werte-Seite auch nur mit einer Angabe (ANGABEN_SEITE ist keine Werte-Seite)
    st_R, st_n = [], 0   # V6: die Seite steuerung
    for gid, gpl in WERTE:
        if gid == GERAETE_KNOTEN:
            if antworten.get(GERAETE_KNOTEN) == 'ja':
                S.append((gid, [f['id'] for f in E['fragen'] if f['art'] in ('verbraucher', 'schaltbar', 'stellen')], 0))   # V14: dazu stellen
            continue
        if gid == 'umgebung':
            gpl = tuple(p for p in PL if PL[p].get('art') == 'umgebung')
        R, n = [], 0
        for p in gpl:
            if p not in PL or not (p in IMMER or p in pl_baum or PL[p].get('art') == 'umgebung'):
                continue
            for k in RJ.get(p, []):
                a = K[k].get('adapter')
                if k in sw_aus:
                    continue   # V6: Stellweg mit Baustein ohne ja -- nicht gefragt, nicht im Entwurf
                if a in AD:
                    if k in O:
                        st_n += 1
                    elif k in F or K[k].get('pflicht', True):
                        st_R.append(k)
                    continue
                if k in O:
                    n += 1
                elif k in F or (K[k].get('pflicht', True) and PL[p].get('art') != 'umgebung'):
                    R.append(k)
        if R or gid in AG:   # V12
            S.append((gid, R, n))
    if st_R:
        S.append((STEUERUNG, st_R, st_n))
    return S


def stufe2(E, antworten):
    """EINRICHTUNG_V6: die Fragen der Seite Stufe 2 fuer diese Antworten -- die gestellten Knoten der Stufe 2 (Reihenfolge von BAUM) und dahinter die
    Stellweg-Fragen, deren Knoten gestellt ist und deren Platz entweder auf dieser Seite gefragt wird (Knoten der Stufe 2) oder schon getragen ist
    (Knoten der Stufe 1 mit Ja). Eine Wahrheit fuer CLI (seiten), Integration (_knoten) und Tests."""
    pl, _f, g = baum(antworten)
    st2 = [b[0] for b in BAUM if b[1] is not None]
    Q = {f['knoten']: f for f in E['fragen'] if f['stufe'] == 'baum'}
    L = [Q[k] for k in g if k in st2 and k in Q]
    L += [f for f in E['fragen'] if f.get('art') in ('adapter', 'frage') and f.get('knoten') in g and (f['knoten'] in st2 or f['platz'] in pl)]   # V13: dazu die Fragen (Netzladen, zweiter Schreiber)
    return L


def seiten(E, KAT, antworten):
    """EINRICHTUNG_V4: Zahl der Dialog-Seiten fuer diese Antworten: Stufe 1 + Stufe 2 (nur wenn ein Knoten der Stufe 2 gestellt ist) + Werte-Seiten + Abschluss.
    V6: Stufe 2 auch, wenn dort nur eine Stellweg-Frage steht (stufe2())."""
    tarif = 1 if [q for q in angaben(KAT, antworten, _wahl_vor(E), E.get('fehlt') or ()) if q['seite'] == ANGABEN_SEITE] else 0   # V12: die Seite der Angaben am Netz
    return 1 + (1 if stufe2(E, antworten) else 0) + len(werte_seiten(E, KAT, antworten)) + tarif + 1


def _w_sensoren(Z, G):
    """EINRICHTUNG_V4: die gemessenen Leistungen fuer die Geraete-Wahl -> [(entity, text, schalter|None)]: sensor in W, mit Geraet aus der Registry (ohne
    Registry: jeder sensor in W), nicht versteckt, Geraet nicht deaktiviert und kein Dienst; Reihenfolge nach Text. schalter = ein switch am selben Geraet."""
    L = []
    GE = (G or {}).get('entities') or {}
    GG = (G or {}).get('geraete') or {}
    sw = {}
    for e, v in GE.items():
        if e.startswith('switch.') and (v or {}).get('geraet'):
            sw.setdefault(v['geraet'], []).append(e)
    for e, z in Z.items():
        if not e.startswith('sensor.') or not isinstance(z, dict) or ((z.get('attributes') or {}).get('unit_of_measurement')) != 'W':
            continue
        n = (z.get('attributes') or {}).get('friendly_name')
        t, s = (n if isinstance(n, str) and n else e), None
        if G is not None:
            v = GE.get(e) or {}
            g = v.get('geraet')
            d = GG.get(g) or {}
            if not g or v.get('versteckt') or d.get('deaktiviert') or d.get('dienst'):
                continue
            t = str(d.get('name') or t)
            s = sorted(sw.get(g, []))[0] if sw.get(g) else None
        L.append((e, t, s))
    return sorted(L, key=lambda x: (x[1].lower(), x[0]))


def einrichten(Z, G=None, antworten=None, _raten=False):
    """Zustaende (wie basis.ha.HA.zustaende()) und optional der Geraete-Auszug -> {'fragen': [...], 'ohne_frage': [...], 'gruppen': {platz:
    nein|offen|ja}, 'antworten': {knoten: wert} (die Antworten, die der Entwurf annimmt), 'entwurf': anlage.json-Form, 'version'}. Rein, ohne I/O, liest
    den Standort nicht. EINRICHTUNG_V4: Fragen als Baum (BAUM), Werte je Gruppe, Geraete als eine Mehrfachwahl, entdoppelt. V5: antworten {knoten: wert}
    (die des Dialogs nach Stufe 2) -- Werte, Listen, Geraete und Entdoppeln nur fuer die Plaetze, die der Baum daraus traegt; ohne wie V4.
    V12: das Angebot je Stellweg-Frage rechnet steller_angebot() (pruefe() in einem Wegwerf-Ordner: ab hier nicht mehr ohne I/O); eine Antwort, die nicht
    im Angebot steht, gilt als niemand. Dazu 'fehlt' (fehlt_fest), die Fragen der Angaben (art angabe) und im Entwurf ohne_vorlage."""
    A = _A()
    KAT = A.katalog(); K = KAT['eintraege']; PL = KAT.get('plaetze') or {}
    fb = baum_pruefen(KAT)
    if fb:
        raise ValueError('Katalog passt nicht zum Baum der Einrichtung: %s' % '; '.join(fb[:3]))
    V = A.vorschlag(Z, G)
    PK = preis_kandidaten(Z) if PREIS_ROLLE in V else []   # PREIS_WAHL_V1: Preisreihen jeder Form zuerst
    if PK:
        V[PREIS_ROLLE] = preis_vorn(V[PREIS_ROLLE], PK)
    VG = A.vorschlag_geraete(Z, G) if G is not None else None
    fragen, ohne = [], []
    rollen_je = rollen_je_platz(KAT)
    mit = {p: sum(1 for k in rollen_je.get(p, []) if V.get(k)) for p in PL}
    mit_baum = dict(mit)   # V5: der Baum fragt mit allen Plaetzen
    # JA_BELEGT_V1 (21.12.2026, fremde Haeuser: "Ja, Wallbox" und "Ja, Akku" vorgewaehlt, wo es keine gibt): gefunden ist, was auch als Wert vorbelegt wuerde
    voll = {p: sum(1 for k in rollen_je.get(p, []) if V.get(k) and V[k][0].get('vorbelegbar')) for p in PL}
    VB = [p for p in PL if PL[p].get('art') == 'verbraucher']
    WS = _w_sensoren(Z, G)
    # 1 Baum: je Knoten eine Frage; Vorbelegung 'nein' nur, wenn kein Platz darunter einen Kandidaten hat (nie 'ja' raten); ein Knoten ohne Platz im Katalog
    #   und ohne Faehigkeit des Katalogs wird nicht gestellt
    unter = {}
    for kid, _el, _t, aw in reversed(BAUM):
        s = {p for _w, pl, _f in aw for p in pl if p in PL}
        for k2, el2, _t2, _a2 in BAUM:
            if el2 is not None and el2[0] == kid:
                s |= unter.get(k2, set())
        if kid == GERAETE_KNOTEN:
            s |= set(VB)
        unter[kid] = s
    KB = KAT.get('bausteine') or {}
    antworten_ein = dict(antworten_neu(antworten)) if isinstance(antworten, dict) else None   # V13: Antworten bis V12 (ja_netzladen)
    vb_baum, antworten = {}, {}
    ww_geraten = erzw = False   # BAUM_V2 (ww_annahme; erzw: ein nein trotz Kandidaten -> wie mit diesen Antworten rechnen)
    for kid, el, txt, aw in BAUM:
        fa = {x for _w, _p, f_ in aw for x in f_ if x in KB}
        if not unter[kid] and not fa:
            continue
        m = sum(mit_baum[p] for p in unter[kid]); n = sum(len(rollen_je.get(p, [])) for p in unter[kid]); v_ = sum(voll[p] for p in unter[kid])
        extra = len(WS) if kid == GERAETE_KNOTEN else 0
        vb = 'nein' if m == 0 and extra == 0 else 'offen'
        vb_baum[kid] = vb
        if kid == 'heizung':   # VORWAHL_GEFUNDEN_V1 (21.12.2026): was die Suche wirklich traegt (JA_BELEGT_V1: ein vorbelegbarer Wert am eindeutigen Platz)
            gef = [k for k, p in HEIZ_FUND.items() if voll.get(p)]
        elif [w for w, _p, _f in aw] == ['ja']:   # Zweitpruefer: gemessene Leistungen allein (auch WR, Netz) sind kein Fund
            gef = ['ja'] if v_ > 0 else []
        else:
            gef = []
        fragen.append({'id': 'baum.' + kid, 'stufe': 'baum', 'art': 'ja_nein' if [w for w, _p, _f in aw] == ['ja'] else 'wahl', 'knoten': kid, 'eltern': [el[0], list(el[1]) if isinstance(el[1], tuple) else el[1]] if el else None,
                       'text': txt, 'werte': ['nein'] + [w for w, _p, _f in aw], 'werte_text': [antwort_text(kid, w) for w in ['nein'] + [w for w, _p, _f in aw]],
                       'hinweis': BAUM_HINWEIS.get(kid, ''),
                       'vorbelegung': vb, 'gefunden': gef, 'grund': '%d von %d Rollen mit Kandidaten, %d passend%s' % (m, n, v_, (', %d gemessene Leistungen' % extra) if extra else '')})
        if el is not None and not eltern_ok(el, antworten):
            continue
        if vb == 'nein':
            antworten[kid] = 'nein'; continue
        mitk = {p for p in unter[kid] if mit_baum[p]}
        aw_ = [a for a in aw if all(voll.get(p_) for p_ in BAUM_TRAEGER.get((kid, a[0]), ()))]   # BAUM_V2: ohne vorbelegbaren Wert am Erzeuger nie diese Heizung raten (ein Raumfuehler ist keine WP)
        if not aw_:
            antworten[kid] = 'nein'; erzw = erzw or bool(mitk); continue
        best = max(aw_, key=lambda a: (len(set(a[1]) & mitk) + (1 if kid == GERAETE_KNOTEN or (not a[1] and len(aw) == 1) else 0), -len(set(a[1]) - mitk), -len(a[2])))   # BAUM_V2: der Bonus nur fuer ein Ja ohne Platz, nicht fuer bwwp
        antworten[kid] = best[0]
        if kid == 'warmwasser':   # BAUM_V2: Heizstab im Speicher einer Heizung ist wahrscheinlicher als ein reiner Elektro-Boiler (dieselben Plaetze)
            w_ = ww_annahme(antworten)
            if w_ != antworten[kid]:
                antworten[kid] = w_; ww_geraten = True
    if ww_geraten and antworten.get('warmwasser') == 'wp' and antworten.get('puffer') == 'ja':   # BAUM_V2: die Puffer-Frage kommt nach dem Warmwasser
        antworten['warmwasser'] = 'heizung'
    if antworten_ein is None and erzw:   # BAUM_V2: die Annahme verneint einen Knoten mit Kandidaten -> genau so rechnen, wie der Dialog mit diesen Antworten rechnet (V5 gleich)
        return einrichten(Z, G, dict(antworten), True)   # HK_FRAGE_V1: auch hier gilt die geratene Vorbelegung der Fragen (Zweitpruefer E10 S3)
    if antworten_ein is not None:   # V5: die Antworten des Dialogs (gueltige Werte an gestellten Knoten) statt der besten Annahme
        _p0, _f0, gest = baum(antworten_ein)
        for kid, _el, _t, aw in BAUM:
            if kid in vb_baum:
                w = antworten_ein.get(kid)
                antworten[kid] = w if (kid in gest and w in ['nein'] + [x for x, _p, _f in aw]) else 'nein'
        antworten = {k: v for k, v in antworten.items() if k in baum(antworten)[2] or k.startswith('adapter.') or k.startswith('frage.')}
    AD = KAT.get('adapter') or {}   # V6: je Stellweg mit Baustein eine Frage, sobald sein Platz einen Kandidaten hat
    for a, x in sorted(AD.items()):
        if not isinstance(x, dict) or x.get('baustein') is None or not mit_baum.get(x.get('platz')):
            continue
        ra = [k for k, e in K.items() if e.get('adapter') == a]
        rs_ = [k for k in ra if set(K[k].get('domain') or []) - set(LESEN)] or ra   # die Stellglieder des Stellwegs (select, number, switch): ohne ihren Kandidaten gibt es ihn nicht
        m_a = sum(1 for k in rs_ if V.get(k))
        vb_a = 'nein' if m_a == 0 else 'offen'
        if not ra:   # V11: Stellweg ohne Rolle in HA (hausakku) -- kein Kandidat sagt etwas: nie nein, nie ja
            vb_a = 'offen'
        kn = next((kid for kid, _el, _t, aw in BAUM for _w, pl_, _f in aw if x['platz'] in pl_), None)
        w_a, t_a = steller_werte(KAT, a)   # V12: wer stellt -- niemand (bis V11: nein) zuerst; das Angebot rechnet steller_angebot() am Ende
        fragen.append({'id': 'adapter.' + a, 'stufe': 'steuerung', 'art': 'adapter', 'adapter': a, 'platz': x['platz'], 'knoten': kn, 'text': str(x.get('text') or a),
                       'werte': w_a, 'werte_text': t_a, 'vorbelegung': w_a[0] if vb_a == 'nein' else vb_a,
                       'grund': ('%d von %d Stellgliedern mit Kandidaten' % (m_a, len(rs_))) if ra else 'ohne Einstellung in Home Assistant'})   # V11
        if antworten_ein is not None:
            antworten['adapter.' + a] = steller(KAT, a, antworten_ein.get('adapter.' + a))
        else:
            antworten['adapter.' + a] = w_a[0] if vb_a == 'nein' else steller(KAT, a, 'ja')
    if 'sg_ready' in griff_wege(KAT) and mit_baum.get(GRIFF_PLATZ['sg_ready']) and GRIFF_PLATZ['sg_ready'] in baum(antworten)[0]:   # GRIFFE_EINRICHTUNG_V1: die Waermepumpe ueber den Kontakt oder ueber ihre Integration -- nur, wenn der Baum sie traegt
        kn = next((kid for kid, _el, _t, aw in BAUM for _w, pl_, _f in aw if GRIFF_PLATZ['sg_ready'] in pl_), None)
        fragen.append({'id': 'adapter.sg_ready', 'stufe': 'steuerung', 'art': 'adapter', 'adapter': 'sg_ready', 'platz': GRIFF_PLATZ['sg_ready'], 'knoten': kn,
                       'text': GRIFF_WP_FRAGE[0], 'werte': list(GRIFF_WP_FRAGE[1]), 'werte_text': list(GRIFF_WP_FRAGE[2]), 'vorbelegung': wp_weg_vor(KAT, Z, V),
                       'grund': 'nach dem, was gefunden wurde', 'fest': True})
        w_ = (antworten_ein or {}).get('adapter.sg_ready')
        antworten['adapter.sg_ready'] = w_ if w_ in GRIFF_WP_FRAGE[1] else fragen[-1]['vorbelegung']
    if HK_FRAGE:   # HK_FRAGE_V1: je Heizkurve eine Frage neben ihrem Knoten; Vorgabe ja nur, wenn mindestens die Haelfte der Pflicht-Rollen der Kurve einen Kandidaten mit zwei Woertern hat
        for a_, fid_, kn_, txt_ in HK_FRAGEN:
            x = AD.get(a_)
            if not isinstance(x, dict) or kn_ not in vb_baum or not mit_baum.get(x.get('platz')):
                continue
            hr_ = [k for k, e in K.items() if e.get('adapter') == a_ and e.get('pflicht', True)]
            vb_ = 'ja' if hr_ and 2 * sum(1 for k in hr_ if V.get(k) and _nw(V[k][0]) >= min(2, max(1, len(A._begriffe(K[k]))))) >= len(hr_) else 'nein'   # mindestens die Haelfte mit zwei Woertern (ein Wort trifft jeder Temperaturfuehler)
            fragen.append({'id': fid_, 'stufe': 'steuerung', 'art': 'frage', 'platz': x['platz'], 'knoten': kn_, 'text': txt_, 'hinweis': HK_HINWEIS,
                           'werte': ['nein', 'ja'], 'werte_text': [ANTWORT['nein'], ANTWORT['ja']], 'vorbelegung': vb_, 'grund': 'Kurve %s' % ('gefunden' if vb_ == 'ja' else 'nicht gefunden')})
            w_ = (antworten_ein or {}).get(fid_)
            if kn_ in baum(antworten)[2] and (w_ in ('nein', 'ja') or antworten_ein is None or _raten):   # eine gegebene Antwort; das CLI-Raten nimmt die Vorbelegung; ohne Antwort im Dialog keine (= wie bis V21)
                antworten[fid_] = w_ if w_ in ('nein', 'ja') else vb_
    # V13: die Fragen ohne Rolle auf Stufe 2 -- Netzladen (FAEHIG_FRAGEN) und der zweite Schreiber je Stellglied (ZWEITER_STELLGLIEDER); Vorgabe nein, nie ja
    kn_von = lambda p_: next((kid for kid, _el, _t, aw in BAUM for _w, pl_, _f in aw if p_ in pl_), None)
    nur_ja = lambda fid_: (antworten_ein or {}).get(fid_) if (antworten_ein or {}).get(fid_) in ('nein', 'ja') else 'nein'
    gest_ = baum(antworten)[2]   # V13: eine Antwort nur an einem gestellten Knoten (wie die Stellweg-Fragen; ihr Knoten ist auf derselben Seite)
    for fa_, fid_, kp_, txt_, hw_ in FAEHIG_FRAGEN:
        kn_ = kn_von(kp_)
        if fa_ not in KB or kn_ is None or kn_ not in vb_baum:
            continue
        fragen.append({'id': fid_, 'stufe': 'steuerung', 'art': 'frage', 'platz': kp_, 'knoten': kn_, 'text': txt_, 'hinweis': hw_,
                       'werte': ['nein', 'ja'], 'werte_text': [ANTWORT['nein'], ANTWORT['ja']], 'vorbelegung': 'nein', 'grund': 'Vorgabe nein'})
        if kn_ in gest_:
            antworten[fid_] = nur_ja(fid_)
    for a in ZWEITER_STELLGLIEDER:
        x = AD.get(a)
        kn_ = kn_von(x.get('platz')) if isinstance(x, dict) else None
        if kn_ is None or kn_ not in vb_baum or not mit_baum.get(x.get('platz')):
            continue
        fid_ = ZWEITER_FRAGE + a
        fragen.append({'id': fid_, 'stufe': 'steuerung', 'art': 'frage', 'platz': x['platz'], 'knoten': kn_, 'stellglied': a, 'text': ZWEITER_TEXT % str((PL.get(x['platz']) or {}).get('text') or anzeige(KAT, a)),
                       'hinweis': ZWEITER_HINWEIS, 'werte': ['nein', 'ja'], 'werte_text': [ANTWORT['nein'], ANTWORT['ja']], 'vorbelegung': 'nein', 'grund': 'Vorgabe nein'})
        if kn_ in gest_:
            antworten[fid_] = nur_ja(fid_)
    pl_baum, _fa, _g = baum(antworten)
    sw_aus = stellweg_aus(KAT, antworten)   # V6: Rollen eines Stellwegs mit nein nehmen nichts (wie ein verneinter Platz)
    if antworten_ein is not None:   # V5: nur die Plaetze, die der Baum traegt, nehmen Kandidaten (Werte, Listen, Geraete, Entdoppeln)
        traegt = set(pl_baum) | set(IMMER) | {p for p in PL if PL[p].get('art') == 'umgebung'} | (set(VB) if antworten.get(GERAETE_KNOTEN) == 'ja' else set())
        mit = {p: (n_ if p in traegt else 0) for p, n_ in mit.items()}
    # 2 Ziele
    ziele = {}
    for z, d in sorted((KAT.get('ziele') or {}).items()):
        d = d or {}
        ziele[z] = d.get('vorgabe')
        nm_ = list(ZIEL_NUR_MIT[z]) if z in ZIEL_NUR_MIT else None   # BAUM_V2: nur mit einem dieser Plaetze (sonst gilt die Vorgabe still)
        fragen.append({'id': 'ziel.' + z, 'stufe': 'ziele', 'art': 'wahl', 'text': str(d.get('text') or z), 'werte': list(d.get('werte') or []), 'nur_mit': nm_,
                       'vorbelegung': d.get('vorgabe') if z not in ZIEL_OHNE_VORBELEGUNG else None, 'grund': 'nur bestaetigen (einziger Wert, den der Rechner umsetzt)' if len(d.get('werte') or []) == 1 else 'Wahl'})
    # 3 Werte: je Teil (Geraet der Registry) die Rollen der Plaetze mit Kandidaten
    rollen_wahl = {}
    eigner = {}   # V8 (Nacht 9 N3): Geraet -> der Teil, fuer den es eindeutig vorn ist
    if VG is not None:
        for t, _T in sorted(A.teile().items()):
            L = (VG.get(t) or {}).get('geraete') or []
            if L and L[0]['art'] == 'geraet' and (len(L) == 1 or _schluessel_geraet(L[0]) < _schluessel_geraet(L[1])):
                eigner.setdefault(L[0]['geraet'], t)
    for t, T in sorted(A.teile().items()):
        rs = [k for k in T['rollen'] if mit.get(K[k].get('platz')) and k not in sw_aus]
        if not rs:
            continue
        g0 = None; geind = False
        if VG is not None:
            L = (VG.get(t) or {}).get('geraete') or []
            geind = bool(L) and L[0]['art'] == 'geraet' and (len(L) == 1 or _schluessel_geraet(L[0]) < _schluessel_geraet(L[1]))
            g0 = L[0] if geind else None
            fragen.append({'id': 'geraet.' + t, 'stufe': 'werte', 'art': 'geraet', 'teil': t, 'text': 'Welches Geraet ist: %s?' % T['text'],
                           'angebot': [{'geraet': x['geraet'], 'name': x['name'], 'fuellt': x['fuellt'], 'klasse': x['klasse'], 'hinweise': x['hinweise']} for x in L[:ANGEBOT]],
                           'vorbelegung': g0['geraet'] if g0 else None, 'grund': 'erstes Geraet eindeutig vorn' if g0 else ('kein Geraet' if not L else 'Gleichstand oder Fach vorn')})
        for k in rs:
            e = K[k]
            kand = V.get(k) or []
            kand_g = (g0['rollen'].get(k) or []) if g0 else []
            liste = kand_g if (g0 and kand_g) else kand
            if g0 and kand_g and not e.get('liste'):   # V5: das vorbelegte Geraet ordnet nur innerhalb gleich vieler Gruende (V4: seine Kandidaten vor allen, auch vor mehr Gruenden)
                im_g = {c['entity'] for c in kand_g}
                liste = sorted(kand, key=lambda c: _rang(c) + (c['entity'] not in im_g,))   # ZWEIT_V1: Unpassendes bleibt hinten
            elif VG is not None and not g0 and not e.get('liste'):   # V8 (Nacht 9 N3): ohne eindeutiges Geraet ruecken Kandidaten an einem Geraet, das fuer einen anderen Teil vorn ist, innerhalb gleich vieler Gruende nach hinten
                liste = sorted(kand, key=lambda c: _rang(c) + (eigner.get(c.get('geraet'), t) != t,))
                kand = liste
            if PK and k == PREIS_ROLLE:   # PREIS_WAHL_V1: die Preisreihen bleiben vorn (stabil, sonst wie sortiert)
                liste = kand = sorted(liste, key=lambda c: not c.get('preisreihe'))
            gesehen = {c['entity'] for c in liste[:ANGEBOT // 2]}
            angebot = list(liste[:ANGEBOT // 2]) + [c for c in kand if c['entity'] not in gesehen][:ANGEBOT - min(len(liste), ANGEBOT // 2)] if (g0 and kand_g) else list(kand[:ANGEBOT])
            if e.get('liste'):
                top = len(liste[0]['gruende']) if liste else 0
                vb = [c['entity'] for c in liste if len(c['gruende']) == top and c.get('vorbelegbar', True)][:6] if liste else []   # RANKING_V1: nur Passendes
                if len(vb) == 6 and len([c for c in liste if len(c['gruende']) == top]) > 6:
                    vb = []
                rollen_wahl[k] = vb
                fragen.append({'id': 'rolle.' + k, 'stufe': 'werte', 'art': 'liste', 'rolle': k, 'platz': e.get('platz'), 'text': str(e.get('text') or k),
                               'angebot': [{'entity': c['entity'], 'gruende': c['gruende'], 'vermerk': c.get('vermerk')} for c in (angebot + [c for c in liste if c not in angebot])[:max(ANGEBOT, 2 * len(vb))]],
                               'vorbelegung': vb, 'grund': 'Liste (Mehrfachwahl)' + ('' if vb else ', keine Vorbelegung')})
                continue
            ok, gr = sicher(e, kand, kand_g, geind, VG is not None)
            if ok:
                rollen_wahl[k] = kand[0]['entity']
                ohne.append({'rolle': k, 'platz': e.get('platz'), 'entity': kand[0]['entity'], 'gruende': kand[0]['gruende']})
                continue
            vb = liste[0]['entity'] if liste and liste[0].get('vorbelegbar', True) else None   # RANKING_V1: nie etwas ohne passenden Namen vorbelegen
            rollen_wahl[k] = vb
            fragen.append({'id': 'rolle.' + k, 'stufe': 'werte', 'art': 'rolle', 'rolle': k, 'platz': e.get('platz'), 'text': str(e.get('text') or k),
                           'angebot': [{'entity': c['entity'], 'gruende': c['gruende'], 'vermerk': c.get('vermerk'), 'vorbelegbar': c.get('vorbelegbar', True)} for c in angebot],
                           'vorbelegung': vb, 'grund': ', '.join(gr)})
    # 3b eine Entity traegt im Entwurf nur eine Einzel-Rolle: die ohne Frage zugeordneten zuerst, dann die Fragen nach der Zahl der Gruende ihrer
    #    Vorbelegung; eine Frage, deren Vorbelegung schon vergeben ist, nimmt den naechsten freien Kandidaten aus ihrem Angebot (Grund dazu)
    je = {}
    for o in ohne:
        je.setdefault(o['entity'], []).append(o)
    vorn = {}   # Entity -> die Rollen (nicht nein), bei denen sie erster Kandidat ist
    for k in sorted(V):
        if V[k] and mit.get(K[k].get('platz')) and k not in sw_aus:
            for c in V[k]:   # die ganze Spitzengruppe (gleich viele Gruende wie der erste)
                if len(c['gruende']) < len(V[k][0]['gruende']):
                    break
                vorn.setdefault(c['entity'], []).append(k)
    for e_, L in je.items():   # Zweitpruefer e2211a: eine Entity vorn bei einer zweiten Rolle (sicher oder gefragt) -> keine Rolle bekommt sie ohne Frage
        andere = [k for k in vorn.get(e_, []) if k not in [x['rolle'] for x in L]]
        if len(L) < 2 and not andere:
            continue
        for o in L:
            ohne.remove(o)
            kand = V.get(o['rolle']) or []
            fragen.append({'id': 'rolle.' + o['rolle'], 'stufe': 'werte', 'art': 'rolle', 'rolle': o['rolle'], 'platz': o['platz'], 'text': str(K[o['rolle']].get('text') or o['rolle']),
                           'angebot': [{'entity': c['entity'], 'gruende': c['gruende'], 'vermerk': c.get('vermerk'), 'vorbelegbar': c.get('vorbelegbar', True)} for c in kand[:ANGEBOT]],
                           'vorbelegung': o['entity'], 'grund': 'erster Kandidat auch bei %s' % ', '.join([x['rolle'] for x in L if x is not o] + andere)})
            rollen_wahl[o['rolle']] = o['entity']   # 3b unten gibt die Entity der Frage mit den meisten Gruenden, die anderen nehmen den naechsten freien
    benutzt = {o['entity'] for o in ohne}
    einzel = [f for f in fragen if f['art'] == 'rolle' and f['vorbelegung']]
    ng = lambda f, x: max([len(c['gruende']) for c in f['angebot'] if c['entity'] == x] or [0])
    # 3c EINRICHTUNG_V4 (offen aus Nacht 5, gemessen G2311: 6 Befunde "dieselbe Entity"): eine Entity steht nie zugleich an einer Einzel-Rolle und in einer
    #    Liste -- ohne Frage zugeordnet behaelt sie immer; sonst die Seite mit mehr Gruenden; bei Gleichstand gibt nach, wer gleich gute Alternativen hat:
    #    die Einzel-Rolle, wenn die Entity bei ihr nicht allein vorn steht (sie nimmt in 3b ihren naechsten freien Kandidaten), sonst die Liste. Gemessen am
    #    Auszug 13.11. 17:57 (je ohne/mit Geraeten): 2 von 2 Einzel-Rollen mit mehr Gruenden echt; Gleichstand allein vorn: Einzel-Rolle echt; Gleichstand
    #    mit Alternativen: Liste echt
    allein = lambda g, x: ng(g, x) > max([len(c['gruende']) for c in g['angebot'] if c['entity'] != x and c.get('vorbelegbar', True)] or [-1])   # FREMD_NAMEN_V1: was nie vorbelegt wuerde, ist keine Alternative
    for f in [f for f in fragen if f['art'] == 'liste' and f['vorbelegung']]:
        weg = []
        for x in f['vorbelegung']:
            s = [g for g in einzel if g['vorbelegung'] == x]
            m_ = max([ng(g, x) for g in s] or [-1])
            if x in benutzt or any(K[g['rolle']].get('ersatz_eintrag') == f['rolle'] or K[g['rolle']].get('summe_von') == f['rolle'] for g in s) \
                    or (s and (m_ > ng(f, x) or (m_ == ng(f, x) and any(allein(g, x) for g in s if ng(g, x) == m_)))):   # RANKING_V1: die Summen-Rolle schlaegt ihre Liste je Dach
                weg.append(x)
        if weg:
            f['vorbelegung'] = [x for x in f['vorbelegung'] if x not in weg]
            f['grund'] += ', %d schon an einer Einzel-Rolle' % len(weg)
            rollen_wahl[f['rolle']] = f['vorbelegung']
    LF = [f for f in fragen if f['art'] == 'liste' and f['vorbelegung']]   # V5: zwischen zwei Listen behaelt, wer mehr Gruende hat; Gleichstand bleibt in beiden
    for i, f in enumerate(LF):
        for g_ in LF[i + 1:]:
            for x in [x for x in f['vorbelegung'] if x in g_['vorbelegung']]:
                a_, b_ = ng(f, x), ng(g_, x)
                if a_ != b_:
                    v_ = g_ if a_ > b_ else f
                    v_['vorbelegung'] = [y for y in v_['vorbelegung'] if y != x]
                    v_['grund'] += ', 1 an einer anderen Liste mit mehr Gruenden'
                    rollen_wahl[v_['rolle']] = v_['vorbelegung']
    for f in fragen:
        if f['art'] == 'liste':
            benutzt.update(f['vorbelegung'])
    # 3b Zuteilung: je Runde die Rolle, deren erster freier Kandidat die meisten Gruende hat. V4: eine verschobene Rolle reiht sich mit ihrem neuen
    #    Kandidaten neu ein (V3 nahm ihn sofort und nahm so einer spaeteren Rolle ihren ersten Kandidaten -- gemessen 13.11. 17:57); ohne Konflikt wie V3
    rest = list(einzel)
    while rest:
        frei = [next((c for c in f['angebot'] if c['entity'] not in benutzt and c.get('vorbelegbar', True)), None) for f in rest]   # RANKING_V1
        i = min(range(len(rest)), key=lambda j: (-(len(frei[j]['gruende']) if frei[j] else -1), 'zusatz' in str(K[rest[j]['rolle']].get('platz')), rest[j]['rolle']))   # FREMD_NAMEN_V1: bei Gleichstand die Anlage vor dem Zusatzakku
        f = rest.pop(i)
        if f['vorbelegung'] in benutzt:
            f['grund'] += ', erster Kandidat schon vergeben'
            f['vorbelegung'] = frei[i]['entity'] if frei[i] else None
            rollen_wahl[f['rolle']] = f['vorbelegung']
        if f['vorbelegung']:
            benutzt.add(f['vorbelegung'])
    # 3d EINRICHTUNG_V4: die Geraete (Plaetze der Art verbraucher) sind keine Einzelfragen, sondern eine Mehrfachwahl aus den gemessenen Leistungen --
    #    vorgeschlagen (nie geraten: die Frage geraete steht davor) ist je Platz, was 3b fuer seine Rolle uebrig liess; dazu jede weitere W-Messung mit Geraet
    ang, vbv = [], []
    for p in VB:
        for k in rollen_je.get(p, []):
            x = rollen_wahl.pop(k, None)
            q = next((f for f in fragen if f.get('rolle') == k), None)
            o = next((o_ for o_ in ohne if o_['rolle'] == k), None)
            if q is not None:
                fragen.remove(q)
            if o is not None:
                ohne.remove(o)
            if isinstance(x, str) and x and x not in [a['entity'] for a in ang]:
                gr = list(o['gruende']) if o is not None else next((list(c['gruende']) for c in (q or {}).get('angebot') or [] if c['entity'] == x), [])
                ang.append({'entity': x, 'platz': p, 'text': str(PL[p].get('text') or p), 'gruende': gr, 'schalter': None})
                vbv.append(x)
    besetzt = {x for v in rollen_wahl.values() for x in (v if isinstance(v, list) else [v]) if x}
    sw = {e: s for e, _t, s in WS}
    for a in ang:
        a['schalter'] = sw.get(a['entity'])
    for e, t, s in WS:
        if e not in besetzt and e not in vbv:
            ang.append({'entity': e, 'platz': None, 'text': t, 'gruende': [], 'schalter': s})
    if vb_baum.get(GERAETE_KNOTEN) is not None:
        fragen.append({'id': 'verbraucher', 'stufe': 'werte', 'art': 'verbraucher', 'eltern': [GERAETE_KNOTEN, 'ja'], 'text': 'Ger\u00e4te mit Leistungsmessung',
                       'angebot': ang, 'vorbelegung': list(vbv), 'grund': '%d gemessene Leistungen, %d als Vorschlag (je Platz der Art verbraucher der beste Kandidat)' % (len(ang), len(vbv))})
        if any(a['schalter'] for a in ang):
            fragen.append({'id': 'verbraucher_schaltbar', 'stufe': 'werte', 'art': 'schaltbar', 'eltern': [GERAETE_KNOTEN, 'ja'], 'text': 'davon schaltbar (Schalter am selben Ger\u00e4t)',
                           'angebot': [a for a in ang if a['schalter']], 'vorbelegung': [], 'grund': 'nie geraten; nur ein Vermerk fuer das Uebernehmen'})
        wahl_st = dict(rollen_wahl)   # STELLEN_SPERRE_V1: vor den Antworten des Menschen zaehlt an einem Platz mit Stellweg auch jeder angebotene Kandidat (was dort stehen KOENNTE, wird nie angeboten)
        pl_st = A.stellweg_plaetze(KAT)
        for f in fragen:
            if f.get('rolle') and K[f['rolle']].get('platz') in pl_st and f.get('angebot'):
                v0 = wahl_st.get(f['rolle'])
                wahl_st[f['rolle']] = sorted(set(v0 if isinstance(v0, list) else ([v0] if v0 else [])) | {c['entity'] for c in f['angebot']})
        ang_st, weg_st = stellen_angebot(KAT, Z, G, ang, wahl_st)   # V14 STELLEN_FRAGE_V1 + STELLEN_SPERRE_V1: je Einstellung ein Eintrag, nie vorbelegt, nichts hinter einem Stellweg des Katalogs
        if ang_st:
            fragen.append({'id': STELLEN_FRAGE, 'stufe': 'werte', 'art': 'stellen', 'eltern': [GERAETE_KNOTEN, 'ja'], 'text': STELLEN_TEXT, 'hinweis': STELLEN_HINWEIS, 'gesperrt': weg_st,
                           'angebot': ang_st, 'vorbelegung': [], 'grund': STELLEN_GRUND})
    if antworten.get(GERAETE_KNOTEN) != 'ja':
        vbv = []
    # V12 wer stellt: das Angebot je Stellweg-Frage, gerechnet am Entwurf mit dieser Antwort (zuerst die Stellwege, die nur evcc stellen kann: an ihnen haengt,
    #   ob evcc anderswo angeboten wird); eine Antwort ausserhalb des Angebots gilt als der erste Wert (niemand) -- nie still ein anderer Steller
    nur_evcc = evcc_wege(KAT)
    for f in sorted([f for f in fragen if f.get('art') == 'adapter' and not f.get('fest')], key=lambda f: (f['adapter'] not in nur_evcc, f['adapter'])):
        f['werte'], f['werte_text'] = steller_angebot(Z, KAT, antworten, ziele, rollen_wahl, f['adapter'])
        if antworten.get(f['id']) not in f['werte']:
            antworten[f['id']] = f['werte'][0]
    # V12 Angaben: die Kennwerte, die fuer diese Antworten und diese Vorbelegungen gefragt werden (nie vorbelegt: leer = nicht gesetzt)
    fehlt = fehlt_fest(KAT, Z)
    for q in angaben(KAT, antworten, rollen_wahl, fehlt):
        fragen.append({'id': q['id'], 'stufe': 'werte', 'art': 'angabe', 'platz': q['platz'], 'kennwert': q['kennwert'], 'seite': q['seite'], 'text': q['text'],
                       'einheit': q['einheit'], 'bereich': q['bereich'], 'vorbelegung': None, 'grund': q['grund']})
    # 4 Abschluss: der Entwurf (alle Vorbelegungen angenommen, offene Knoten mit der Antwort, die genau die Plaetze mit Kandidaten traegt, Faehigkeiten aus)
    offen = len(fragen)
    entwurf = entwurf_bauen(KAT, antworten, ziele, rollen_wahl, (), [a for a in ang if a['entity'] in vbv], (),
                            'VORSCHLAG %s -- %d Fragen offen, nicht bestaetigt (nie als ~/anlage/anlage.json)' % (VERSION, offen), None, ohne_vorlage(KAT, fehlt))
    da = {d['platz'] for d in entwurf['dinge'] if d['platz']}
    gruppen = {p: ('nein' if p not in da else ('ja' if p in IMMER else 'offen')) for p in PL}
    for p in VB:   # ein Geraet waehlt der Mensch in der Mehrfachwahl: 'offen', sobald sein Platz einen Kandidaten hat (wie V3), auch ohne freien Vorschlag
        if gruppen[p] == 'nein' and mit[p] and antworten.get(GERAETE_KNOTEN) == 'ja':
            gruppen[p] = 'offen'
    R = {'version': VERSION, 'fragen': fragen, 'ohne_frage': ohne, 'gruppen': gruppen, 'antworten': antworten, 'entwurf': entwurf, 'fehlt': fehlt}
    R['seiten'] = seiten(R, KAT, antworten)
    return R


def vorzeichen(Z, dinge, katalog):
    """-> [{'ding', 'feld', 'wert_w', 'text'}] -- Vorzeichen-Hinweise an den Dingen (Form anlage.json). Rein, ohne I/O. Regel: Kopf der Datei."""
    AR = katalog.get('arten') or {}
    tag = {'above_horizon': True, 'below_horizon': False}.get((Z.get('sun.sun') or {}).get('state'))
    H = []

    def werte(d, feld):
        w = (d.get('rollen') or {}).get(feld)
        if w is None:
            return None, 0
        el = w if isinstance(w, list) else [w]
        x = [_zahl(Z, e) for e in el]
        x = [y for y in x if y is not None]
        if not x:
            return None, 0
        f = 1000.0 if ((AR.get(d.get('art')) or {}).get('felder') or {}).get(feld, {}).get('einheit') == 'kW' else 1.0
        return sum(x) * f, len(x)

    def an(d, feld):
        w = (d.get('rollen') or {}).get(feld)
        z = Z.get(w) if isinstance(w, str) else None
        return (z or {}).get('state') == 'on' if isinstance(z, dict) else None

    netz = ac = None; ac_betrag = 0.0; speicher = 0.0; ac_hinweis = []
    for d in dinge:
        art = d.get('art'); R = d.get('rollen') or {}
        if art == 'verbraucher':
            x, _n = werte(d, 'w')
            if x is not None and x < -TOL_W:
                H.append({'ding': d['id'], 'feld': 'w', 'wert_w': round(x), 'text': 'Verbraucher misst negativ'})
        if art == 'waermeerzeuger':
            for feld in ('el_w', 'el_phasen_w'):
                x, n = werte(d, feld)
                lauf = an(d, 'laeuft') if 'laeuft' in R else True
                if x is not None and x < -TOL_W and lauf:
                    H.append({'ding': d['id'], 'feld': feld, 'wert_w': round(x), 'text': 'elektrische Leistung negativ%s' % (', waehrend laeuft an' if 'laeuft' in R else '')})
        if art == 'stromspeicher':
            if d.get('platz') != 'auto':   # Zweitpruefer e2211a: ein AC-gekoppelter Speicher speist am Knoten ein -- seine Betraege als Spielraum
                for feld in ('lade_w', 'entlade_w', 'abgabe_w', 'hausakku_w', 'netto_w'):   # NETTO_V1 (e3012a): der Zusatzakku mit Vorzeichen
                    x, _n = werte(d, feld)
                    speicher += abs(x) if x is not None else 0.0
            for feld in ('lade_w', 'entlade_w', 'lade_kw'):
                x, _n = werte(d, feld)
                if x is not None and x < -TOL_W:
                    H.append({'ding': d['id'], 'feld': feld, 'wert_w': round(x), 'text': 'Lade-/Entladeleistung negativ (Betrag erwartet)'})
        if art == 'quelle':
            if 'w' in R and d.get('platz') == 'netz':
                netz, _n = werte(d, 'w')
            elif 'w' in R and tag is True:
                x, _n = werte(d, 'w')
                if x is not None and x < -TOL_W:
                    H.append({'ding': d['id'], 'feld': 'w', 'wert_w': round(x), 'text': 'PV negativ bei Tag'})
            if 'ac_w' in R:
                x, n = werte(d, 'ac_w')
                if x is not None:
                    ac = (ac or 0.0) + x
                    el = R['ac_w'] if isinstance(R['ac_w'], list) else [R['ac_w']]
                    ac_betrag += sum(abs(y) for y in (_zahl(Z, e) for e in el) if y is not None)
                    if tag is True and x < -TOL_W:
                        ac_hinweis.append({'ding': d['id'], 'feld': 'ac_w', 'wert_w': round(x), 'text': 'Summe der Wechselrichter-Ausgaenge negativ bei Tag'})
    if netz is not None and ac is not None:
        bus = netz + ac
        if bus < -TOL_W:   # Netzladen ueber einen Hybrid macht die Summe negativ, der Knoten bleibt plausibel: der ac_w-Hinweis nur mit Knoten
            H += ac_hinweis
        if bus + speicher < -TOL_W and bus < -KNOTEN_ANTEIL * (abs(netz) + ac_betrag + speicher):
            H.append({'ding': 'netz', 'feld': 'w', 'wert_w': round(bus), 'text': 'Knoten Netz + Wechselrichter deutlich negativ (Haus waere negativ): Netz oder Wechselrichter verdreht?'})
    return H


def abschluss(Z, E, domains=None):
    """Entwurf -> {'pruefe': [...], 'live': pruefe_live_voll, 'hinweise': [...], 'vorzeichen': [...], 'evcc': [...]}; rechnet in einem Wegwerf-Ordner
    (eigenes ANLAGE_DIR), der Katalog ist derselbe. Stellt ANLAGE_DIR danach zurueck. V12: evcc = evcc_erkannt() an diesem Entwurf (kein Befund)."""
    A = _A()
    td = tempfile.mkdtemp(prefix='einrichtung_')
    alt = _UMG.get('ANLAGE_DIR')
    try:
        kat = os.path.join(A.ordner(), 'katalog.json')
        shutil.copy(kat, os.path.join(td, 'katalog.json'))
        json.dump(E['entwurf'], open(os.path.join(td, 'anlage.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        _UMG['ANLAGE_DIR'] = td; A.neu_laden()
        p = A.pruefe(); lv = A.pruefe_live_voll(Z, domains); hw = A.pruefe_hinweise()
        if E.get('geraete') is not None:   # STELLEN_SPERRE_V1: die Stellwege je Geraet frisch gegen den Geraete-Auszug (zwei Schreiber)
            try:
                p = p + [x_ for x_ in A.pruefe_stellen(E['geraete']) if x_ not in p]
            except ValueError:   # fehlerhafte dinge: steht schon in p
                pass
        vz = vorzeichen(A.umkehren_zustaende(Z), A.dinge(), A.katalog()) if not [x for x in p if x.startswith('Ding') or x.startswith('dinge') or x.startswith('umkehren') or x.startswith('Entwurf')] else []   # V3: nach dem Umkehren kein Hinweis mehr
        ev = evcc_erkannt(A.katalog(), Z, E['entwurf'])   # V12
    finally:
        if alt is None:
            _UMG.pop('ANLAGE_DIR', None)
        else:
            _UMG['ANLAGE_DIR'] = alt
        A.neu_laden()
        shutil.rmtree(td, ignore_errors=True)
    return {'pruefe': p, 'live': lv, 'hinweise': hw, 'vorzeichen': vz, 'evcc': ev}


def bericht(E, AB, KAT=None, S=None, offen=None):
    """Pruefbericht als Text (nennt Entities: nur fuer den Menschen vor Ort). V4: Baum . Ziele . Werte (je Gruppe) . ohne Frage . Abschluss.
    V12: mit dem Katalog KAT dazu die Hinweise in Laiensprache (abschluss_text) am Entwurf S (Vorgabe: der Entwurf von einrichten); offen = die
    gefragten Angaben (Vorgabe: angaben() fuer die Antworten und Vorbelegungen von E)."""
    L = ['%s -- Vorschlag fuer einen Standort (nichts ist entschieden, solange eine Frage offen ist)' % VERSION, '']
    for st, titel in (('baum', '1 BAUM (Stufe 1, darunter Stufe 2 nur unter der Antwort ihres Eltern-Knotens)'), ('ziele', '2 ZIELE'), ('steuerung', '2b STEUERUNG (Stellwege)'), ('werte', '3 WERTE')):
        L.append(titel)
        for f in E['fragen']:
            if f['stufe'] != st:
                continue
            el = (' unter %s=%s' % tuple(f['eltern'])) if f.get('eltern') else ''
            L.append('  [%s]%s %s -- Vorbelegung: %s (%s)%s' % (f['id'], el, f['text'], json.dumps(f['vorbelegung'], ensure_ascii=True), f['grund'],
                                                               (' . Angebot: %s' % ', '.join(f['werte'])) if f.get('art') == 'adapter' else ''))   # V12: wer stellen kann
            for c in f.get('angebot') or []:
                L.append('       %s  %s' % (c.get('entity') or c.get('geraet'), ' . '.join(c.get('gruende') or []) or ('%s fuellt %s' % (c.get('name'), c.get('fuellt')) if 'fuellt' in c else
                                                                                                      '%s%s%s' % (c.get('text') or '', (' . Platz %s' % c['platz']) if c.get('platz') else '', ' . Schalter' if c.get('schalter') else ''))))
        L.append('')
    L.append('ANTWORTEN, die der Entwurf annimmt: %s' % ', '.join('%s=%s' % (k, v) for k, v in E.get('antworten', {}).items()))
    L.append('OHNE FRAGE ZUGEORDNET (sicher(), Kopf der Datei): %d' % len(E['ohne_frage']))
    for o in E['ohne_frage']:
        L.append('  %s = %s  (%s)' % (o['rolle'], o['entity'], ' . '.join(o['gruende'])))
    L += ['', '4 ABSCHLUSS (Entwurf: alle Vorbelegungen angenommen, offene Knoten mit den Plaetzen, die Kandidaten haben, Faehigkeiten aus)']
    L.append('  pruefe(): %d Befunde' % len(AB['pruefe']))
    L += ['    ' + x for x in AB['pruefe']]
    L.append('  pruefe_live_voll(): %d Befunde, %d geprueft' % (len(AB['live']['befunde']), AB['live']['geprueft']))
    L += ['    ' + x for x in AB['live']['befunde']]
    L.append('  pruefe_hinweise() (Katalog): %d' % len(AB['hinweise']))
    L.append('  Vorzeichen: %d Hinweise' % len(AB['vorzeichen']))
    L += ['    %s.%s %+d W: %s -- Vorzeichen pruefen/umkehren' % (h['ding'], h['feld'], h['wert_w'], h['text']) for h in AB['vorzeichen']]
    if KAT is not None:   # V12
        S = E['entwurf'] if S is None else S
        offen = angaben(KAT, E.get('antworten') or {}, _wahl_vor(E), E.get('fehlt') or ()) if offen is None else offen
        H = abschluss_text(KAT, S, AB.get('evcc') or (), offen)
        L.append('  Hinweise (wie im Abschluss des Dialogs): %d' % len(H))
        L += ['    ' + x for x in H]
    return '\n'.join(L) + '\n'


def zusammenfassung(E, AB):
    n = {}
    for f in E['fragen']:
        n[f['stufe']] = n.get(f['stufe'], 0) + 1
    gr = E['gruppen']
    return ('%s Fragen %d (baum %d . ziele %d . werte %d . steuerung %d) . ohne Frage %d . Plaetze nein %d / offen %d / ja %d . Seiten %d . Entwurf: pruefe %d . live %d von %d . Vorzeichen %d'
            % (VERSION, len(E['fragen']), n.get('baum', 0), n.get('ziele', 0), n.get('werte', 0), n.get('steuerung', 0), len(E['ohne_frage']),
               sum(1 for v in gr.values() if v == 'nein'), sum(1 for v in gr.values() if v == 'offen'), sum(1 for v in gr.values() if v == 'ja'),
               E.get('seiten', 0), len(AB['pruefe']), len(AB['live']['befunde']), AB['live']['geprueft'], len(AB['vorzeichen'])))


def anzeige(KAT, k):
    """EINRICHTUNG_V10: der Text eines Katalog-Eintrags (Rolle, eigene Ausgabe, Ziel, Stellweg) fuer die Oberflaeche -- anzeige, sonst text, sonst der Schluessel."""
    e = (KAT.get('eintraege') or {}).get(k) or (KAT.get('ziele') or {}).get(k) or (KAT.get('adapter') or {}).get(k) or {}
    return str(e.get('frage') or e.get('anzeige') or e.get('text') or k)   # KURZ_V1 (19.12.2026): der kurze Feldname zuerst -- ueberall dasselbe Wort


def hinweis(grund):
    """EINRICHTUNG_V10: die Gruende einer Frage (Komma-getrennt, wie sicher() und das Entdoppeln sie schreiben) -> Klartext nach HINWEIS; eine
    Rollen-Kennung allein faellt weg (Liste hinter 'erster Kandidat auch bei'), ein Grund ohne Muster wird HINWEIS_SONST, nie roh."""
    aus = []
    for t in re.split(r',\s*', str(grund or '')):
        t = t.strip()
        if not t or re.match(r'^[a-z0-9_]+\.[a-z0-9_]+$', t):
            continue
        x = HINWEIS_SONST
        for mu, tx in HINWEIS:
            m = re.match('(?:%s)$' % mu, t)
            if m:
                x = tx.format(*m.groups())
                break
        if x not in aus:
            aus.append(x)
    return ', '.join(aus)


def hilfe(KAT, k):
    """HILFE_V1 (19.12.2026, Fund beim ersten Echtlauf eines zweiten Standorts: Feldtexte fuer Laien unklar): der Hilfetext einer Rolle aus dem Katalog
    (hilfe, hilfe_arten; eine Wahrheit: basis.anlage.hilfe_text) -- '' ohne Hilfe."""
    return _A().hilfe_text(KAT, k)


def klartext(KAT, t):
    """EINRICHTUNG_V10: in einem Befund-Text jede Katalog-Kennung (Rolle, eigene Ausgabe, Regler) durch ihren Text in Anfuehrungszeichen ersetzen;
    Entity-Kennungen von Home Assistant bleiben."""
    E = KAT.get('eintraege') or {}
    return re.sub(r'(?<![\w.])([a-z][a-z0-9_]*\.[a-z0-9_]+)(?![\w.])',
                  lambda m: '\u201e%s\u201c' % anzeige(KAT, m.group(1)) if m.group(1) in E else m.group(1), str(t))


def steller(KAT, a, w):
    """EINRICHTUNG_V12: die Antwort w der Frage adapter.<a> als Steller -- einer aus stellwege.<a>.steller des Katalogs, sonst 'niemand'; 'ja' (die
    Antwort bis V11) gilt als die Vorgabe, 'nein' als niemand. Ein Katalog ohne stellwege.<a> fragt wie bis V11: -> 'ja' oder 'nein'."""
    x = KAT.get('stellwege').get(a) if isinstance(KAT.get('stellwege'), dict) else None
    if not isinstance(x, dict) or not isinstance(x.get('steller'), list) or x.get('vorgabe') not in x['steller']:
        return 'ja' if w == 'ja' else 'nein'
    if w == 'ja':
        return x['vorgabe']
    return w if isinstance(w, str) and w in x['steller'] else 'niemand'


def stellt_selbst(KAT, a, w):
    """EINRICHTUNG_V12: laeuft der Stellweg a mit der Antwort w ueber seinen Baustein (und seine Stellglieder in Home Assistant)? Nur mit dem Steller
    der Vorgabe ('ja' bis V11) -- niemand ist Baustein aus, jeder andere Steller ein Eintrag stellwege bei Baustein aus (LIESMICH 66: sonst zwei Steller)."""
    s = steller(KAT, a, w)
    if s in ('ja', 'nein'):
        return s == 'ja'
    return s != 'niemand' and s == KAT['stellwege'][a].get('vorgabe')


def steller_werte(KAT, a):
    """EINRICHTUNG_V12: -> (Werte, Texte) der Frage adapter.<a>, wie der Katalog sie hergibt: niemand zuerst, dann stellwege.<a>.steller in ihrer
    Reihenfolge, jeder nur mit einem Text in STELLER_TEXT. Ohne stellwege.<a>: (nein, ja) wie bis V11. Was davon angeboten wird, rechnet steller_angebot()."""
    if steller(KAT, a, None) == 'nein':
        return ['nein', 'ja'], ['Nein, nur messen', 'Ja']
    GW = griff_wege(KAT)   # GRIFFE_EINRICHTUNG_V1: ha_profil nur, wo die Einrichtung die Griffe fragt
    W = ['niemand'] + [s for s in KAT['stellwege'][a]['steller'] if s != 'niemand' and (s in STELLER_TEXT or (s == 'ha_profil' and a in GW))]
    return W, [STELLER_TEXT[s] if s in STELLER_TEXT else GRIFF_STELLER_TEXT[a] for s in W]


def evcc_wege(KAT):
    """EINRICHTUNG_V12: die Stellwege des Katalogs, die nur evcc stellen kann (steller ohne niemand = [evcc]) -> sortierte Namen."""
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    return sorted(a for a, x in KS.items() if isinstance(x, dict) and isinstance(x.get('steller'), list) and [s for s in x['steller'] if s != 'niemand'] == ['evcc'])


def evcc_erkannt(KAT, Z, S):
    """EINRICHTUNG_V12: arbeitet evcc an diesem Standort? Aus den Rollen, nie aus einem Namen (Geraet, Entity, Hersteller, Modell): ein Stellweg, den nur
    evcc stellen kann (evcc_wege), laeuft im Entwurf S (Ding an seinem Platz, sein Baustein an, kein anderer Steller eingetragen) UND eine seiner
    Stellglied-Rollen (Rolle mit seinem adapter, Domain nicht nur sensor/binary_sensor) ist einer Entity zugeordnet, die in den Zustaenden Z einen
    brauchbaren Wert hat (da und nicht unknown/unavailable). -> die Stellwege, an denen das gilt ([] = nicht erkannt). Rein."""
    K = KAT['eintraege']
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    D = {d['platz']: d for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    B = S.get('bausteine') or {}
    SW = S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}
    L = []
    for a in evcc_wege(KAT):
        x = KS[a]; p = x.get('platz'); b = x.get('baustein')
        if p not in D or (b is not None and B.get(b) is not True) or SW.get(a, 'evcc') != 'evcc':
            continue
        for k, e in sorted(K.items()):
            if e.get('gruppe') != 'rolle' or e.get('adapter') != x.get('adapter', a) or e.get('platz') != p or not (set(e.get('domain') or []) - set(LESEN)):
                continue
            w = (D[p].get('rollen') or {}).get(e.get('feld'))
            if isinstance(w, str) and isinstance(Z.get(w), dict) and Z[w].get('state') not in _TOT:
                L.append(a); break
    return L


def steller_angebot(Z, KAT, antworten, ziele, wahl, a):
    """EINRICHTUNG_V12: wer den Stellweg a an diesem Standort stellen kann -> (Werte, Texte), gerechnet: je Steller aus steller_werte() der Entwurf mit
    dieser Antwort (die uebrigen Antworten wie gegeben) und pruefe() daran (abschluss(), Wegwerf-Ordner) -- angeboten wird er nur, wenn er keinen
    Stellweg-Befund dazubringt (gemessen gegen den ersten Wert niemand: ein Befund, der mit jeder Antwort steht, nimmt keinem Steller das Angebot);
    'evcc' an einem Stellweg, den auch andere stellen koennen, nur wenn evcc an diesem Entwurf erkannt ist (evcc_erkannt). Bleibt nichts, der erste Wert."""
    W0, T0 = steller_werte(KAT, a)
    if W0[0] == 'nein':
        return W0, T0
    nur_evcc = evcc_wege(KAT)
    W, T = [], []
    sw_bef = lambda AB_: {x for x in AB_['pruefe'] if x.startswith('Stellweg ') or x.startswith('stellwege')}
    grund = None
    for s, t in zip(W0, T0):
        if s == 'ha_profil' and a in griff_wege(KAT) and grund is not None:   # GRIFFE_EINRICHTUNG_V1: ohne Griffe immer ein Befund -- die Griffe fragt die naechste Seite, gepr\u00fcft wird im Abschluss
            W.append(s); T.append(t); continue
        S = entwurf_bauen(KAT, dict(antworten, **{'adapter.' + a: s}), ziele, wahl)
        AB = abschluss(Z, {'entwurf': S})
        if grund is None:   # der erste Wert (niemand): der Stand, gegen den gemessen wird
            grund = sw_bef(AB)
        if sw_bef(AB) - grund:
            continue
        if s == 'evcc' and a not in nur_evcc and not AB['evcc']:
            continue
        W.append(s); T.append(t)
    return (W, T) if W else (W0[:1], T0[:1])


def fehlt_fest(KAT, Z):
    """EINRICHTUNG_V12: die Katalog-Schluessel mit festem Namen (Gruppe eigen oder ableitung), deren Entity Home Assistant nicht kennt (nicht in den
    Zustaenden Z -- eine tote Entity ist da, also nicht fehlend) -> sortierte Schluessel. Rein."""
    return sorted(k for k, e in KAT['eintraege'].items() if e.get('gruppe') in ('eigen', 'ableitung') and isinstance(e.get('eid'), str) and e['eid'] not in Z)


def ohne_vorlage(KAT, fehlt):
    """EINRICHTUNG_V12: die Vorlagen (Gruppe ableitung) unter den fehlenden festen Namen -> sortierte Schluessel: der Eintrag ohne_vorlage des Entwurfs
    (basis.anlage.ohne_vorlage erlaubt genau diese Gruppe; 'erklaert fehlend' heisst dort: genannt UND Home Assistant kennt sie nicht)."""
    K = KAT['eintraege']
    return sorted(k for k in set(fehlt or ()) if (K.get(k) or {}).get('gruppe') == 'ableitung')


def kennwert_katalog(KAT, p, n):
    """EINRICHTUNG_V12: -> der Kennwert n am Platz p laut Katalog (plaetze.<p>.kennwerte.<n>) als dict, wenn er eine Zahl mit Bereich [min, max] ist; sonst None."""
    kw = ((KAT.get('plaetze') or {}).get(p) or {}).get('kennwerte')
    e = kw.get(n) if isinstance(kw, dict) else None
    b = e.get('bereich') if isinstance(e, dict) else None
    if e is None or e.get('wort') is True or not (isinstance(b, list) and len(b) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in b)):
        return None
    return e


def angabe_fehler(KAT, p, n, w):
    """EINRICHTUNG_V12: -> None oder warum w als Kennwert n am Platz p nicht gilt (kein Kennwert des Katalogs, keine Zahl, ausserhalb des Bereichs) -- nie kappen."""
    e = kennwert_katalog(KAT, p, n)
    if e is None:
        return 'Kennwert %s kennt der Katalog am Platz %s nicht als Zahl mit Bereich' % (n, p)
    if isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or not (e['bereich'][0] <= w <= e['bereich'][1]):
        return 'Kennwert %s am Platz %s: %s ist keine Zahl von %s bis %s' % (n, p, repr(w)[:20], e['bereich'][0], e['bereich'][1])
    return None


def angaben(KAT, antworten, wahl, fehlt=()):
    """EINRICHTUNG_V12: die Kennwerte, die die Einrichtung fuer diese Antworten des Baums und diese Wahl der Rollen fragt (Tabelle ANGABEN) -> [{id
    'angabe.<platz>.<kennwert>', platz, kennwert, seite, text, einheit, bereich, grund, folge, gruppe}] in der Reihenfolge der Tabelle. seite = die
    Werte-Seite des Platzes, am Platz netz ANGABEN_SEITE. fehlt = fehlt_fest(). Nur an einem Platz mit Ding, nur Kennwerte mit Bereich im Katalog. Rein."""
    K = KAT['eintraege']
    pl_baum, _f, _g = baum(antworten)
    da = set(pl_baum) | set(IMMER)
    fehlt = set(fehlt or ())
    L = []
    for p, n, art, arg, grund, folge, gruppe in ANGABEN:
        e = kennwert_katalog(KAT, p, n)
        if e is None or p not in da:
            continue
        if art == 'ohne_rolle':
            rs = [k for k, x in K.items() if x.get('gruppe') == 'rolle' and x.get('platz') == p and x.get('ersatz_kennwert') == n]
            ok = bool(rs) and not any(wahl.get(k) for k in rs)
        elif art == 'fehlt':
            ok = arg in fehlt
        elif art == 'direkt':
            ok = arg[0] in da and arg[1] not in da and any(x in da for x in arg[2])
        elif art == 'kombi':   # WW_SPEICHER_V1 (V16): Warmwasser im Puffer bereitet
            ok = (antworten_neu(antworten) or {}).get('warmwasser') == 'kombi'
        elif art in ('ww', 'ww_solar', 'ww_wp'):   # WW_SPEICHER_V1 (V16): ein Erzeuger heizt das Warmwasser im Plan -- Solar dorthin (mit Puffer) oder ein Heizstab dort (eine Wahrheit mit baum_kennwerte)
            a_ = antworten_neu(antworten) or {}
            so_ = 'solarthermie' in da and 'puffer' in da and a_.get('solarthermie') in ('ww', 'beides')
            hs_ = 'heizstab' in da and (baum_kennwerte(antworten, pl_baum).get('heizstab') or {}).get('speicher') != 'puffer'
            wp_ = (baum_kennwerte(antworten, pl_baum).get('waermepumpe') or {}).get('speicher') == 'warmwasser,puffer'   # WP_WW_V1 (V17)
            ho_ = (baum_kennwerte(antworten, pl_baum).get('holzkessel') or {}).get('speicher') == 'warmwasser,puffer'   # WW_WIRKT_V1 (V18)
            ok = 'warmwasser' in da and ((so_ or ho_) if art == 'ww_solar' else (wp_ if art == 'ww_wp' else (so_ or hs_ or wp_ or ho_)))
        else:
            ok = False
        if not ok:
            continue
        L.append({'id': 'angabe.%s.%s' % (p, n), 'platz': p, 'kennwert': n, 'seite': ANGABEN_SEITE if p in IMMER else next((g for g, gp in WERTE if p in gp), ANGABEN_SEITE),
                  'text': str(e.get('anzeige') or e.get('text') or n), 'einheit': str(e.get('einheit') or ''), 'bereich': list(e['bereich']), 'grund': grund,
                  'folge': folge.format(floor='%g' % getattr(_A(), 'FLOOR_VORGABE_PCT', 15.0)), 'gruppe': gruppe})
    return L


def _wahl_vor(E):
    """EINRICHTUNG_V12: die Wahl der Rollen, die der Entwurf von einrichten() annimmt (ohne Frage zugeordnet + jede Vorbelegung) -> {rolle: entity | [entity]}."""
    W = {o['rolle']: o['entity'] for o in E.get('ohne_frage') or []}
    W.update({f['rolle']: f['vorbelegung'] for f in E.get('fragen') or [] if f.get('rolle')})
    return W


def _zahl_text(w):
    return ('%g' % w).replace('.', ',')


def abschluss_text(KAT, S, evcc=(), offen=()):
    """EINRICHTUNG_V12: was der Abschluss ueber den Entwurf S in Laiensprache sagt -> [Zeilen]: wer stellt (Eintraege stellwege), die Angaben im Entwurf,
    die Angaben ohne Antwort mit dem, was dann gilt (offen = Fragen aus angaben(); von einer Gruppe genuegt eine), die Vorlagen, die es hier nicht gibt,
    der Hinweis zu evcc (evcc = evcc_erkannt()). Kein Befund, aendert den Entwurf nicht. Rein."""
    L = []
    DS = stellen_im_entwurf(S)   # V14 STELLEN_FRAGE_V1
    for a, s in sorted((S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}).items()):
        if a in DS:   # V14: ein Stellweg am Geraet -- sein Name ist keine Kennung des Katalogs
            L.append('\u201e%s\u201c \u2013 %s; ohne Plan: %s' % (DS[a][0], STELLEN_STELLER_TEXT if s == STELLEN_STELLER else STELLER_TEXT.get(s, HINWEIS_SONST), str((DS[a][1].get('normal') or {}).get('text') or HINWEIS_SONST)))
            continue
        L.append('%s \u2013 %s' % (anzeige(KAT, a), STELLER_TEXT.get(s, HINWEIS_SONST)))
    L += nicht_scharf_text(KAT, S)   # V13 NICHT_SCHARF_V1
    KW = {d['platz']: (d.get('kennwerte') or {}) for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    gegeben = set()
    for p, n, _art, _arg, _g, _f, gruppe in ANGABEN:
        e = kennwert_katalog(KAT, p, n)
        if e is not None and n in KW.get(p, {}) and isinstance(KW[p][n], (int, float)) and not isinstance(KW[p][n], bool):
            L.append('Deine Angabe: %s: %s' % (str(e.get('anzeige') or e.get('text') or n), _zahl_text(KW[p][n])))
            gegeben.add(gruppe)
    genannt = set()
    for q in offen or ():
        if q['kennwert'] in KW.get(q['platz'], {}) or (q.get('gruppe') and (q['gruppe'] in gegeben or q['gruppe'] in genannt)):
            continue
        genannt.add(q.get('gruppe'))
        L.append('Nicht angegeben: %s \u2013 %s.' % (q['text'], q['folge']))
    ov = [k for k in (S.get('ohne_vorlage') if isinstance(S.get('ohne_vorlage'), list) else []) if isinstance(k, str)]
    if ov:
        L.append(ERSATZ_TEXT % len(ov) if ABSCHLUSS_KURZ else 'Gibt es an deinem Standort nicht; die Steuerung rechnet mit einem Ersatz: %s.' % ', '.join('\u201e%s\u201c' % anzeige(KAT, k) for k in ov))   # ABSCHLUSS_KURZ_V1: interne Hilfswerte nur als Zahl
    if evcc:
        L.append(EVCC_HINWEIS)
    return L


def antworten_neu(antworten):
    """EINRICHTUNG_V13 NETZLADEN_FRAGE_V1: Antworten bis V12 -> V13 (hausakku ja_netzladen = hausakku ja + frage.netzladen ja); sonst dasselbe Objekt.
    BAUM_V2 (V15): Antworten des Baums bis V14 (heizen, haus, waermepumpe, warmwasser ja, waermequelle) -> heizung/warmwasser; dieselben Plaetze, wo
    der neue Baum sie ausdruecken kann (Heizkreis Haus kommt mit jeder Heizung, Holz bringt den Puffer mit), nie ein Kennwert."""
    if isinstance(antworten, dict) and antworten.get('hausakku') == ALT_NETZLADEN:
        antworten = dict(antworten, hausakku='ja')
        antworten.setdefault('frage.netzladen', 'ja')
    if isinstance(antworten, dict) and ('heizen' in antworten or 'waermequelle' in antworten):   # 'haus' allein ist kein Merkmal (wird nur entfernt)
        a = {k: v for k, v in antworten.items() if k not in ALT_KNOTEN and k not in ('waermepumpe', 'puffer', 'warmwasser', 'heizstab', 'nebengebaeude')}
        an = antworten.get('heizen') == 'ja'
        wp = an and antworten.get('waermepumpe') == 'ja'
        holz = an and antworten.get('waermequelle') in ('holz', 'holz_solar')
        solar = an and antworten.get('waermequelle') in ('solar', 'holz_solar')
        hs = an and antworten.get('heizstab') == 'ja'
        a['heizung'] = 'wp_holz' if wp and holz else 'wp' if wp else 'holz' if holz else 'nein'
        if an and (antworten.get('warmwasser') == 'ja' or hs):
            a['warmwasser'] = 'wp' if wp and antworten.get('puffer') != 'ja' else ('strom' if hs and not (wp or holz) else 'heizung')   # mit Puffer plante V14 die WP nie ins Warmwasser
        else:
            a['warmwasser'] = 'nein'
        if a['warmwasser'] in ('wp', 'heizung'):
            a['heizstab'] = 'ja' if hs else 'nein'
        if a['heizung'] == 'wp':
            a['puffer'] = 'ja' if antworten.get('puffer') == 'ja' else 'nein'
        if a['heizung'] != 'nein':
            a['solarthermie'] = 'puffer' if solar else 'nein'
            a['nebengebaeude'] = 'ja' if antworten.get('nebengebaeude') == 'ja' else 'nein'
        return a
    return antworten


def faehig_fragen(antworten, pl_baum):
    """EINRICHTUNG_V13: die Faehigkeiten aus FAEHIG_FRAGEN, deren Frage ja hat und deren Knoten den Platz traegt -> set."""
    return {q[0] for q in FAEHIG_FRAGEN if (antworten or {}).get(q[1]) == 'ja' and q[2] in pl_baum}


def stellweg_anzeige(KAT, a):
    """EINRICHTUNG_V13: der Text eines Stellwegs fuer die Oberflaeche -- wie anzeige() fuer ein Stellglied (adapter), sonst der Text aus stellwege."""
    if a in (KAT.get('adapter') or {}):
        return anzeige(KAT, a)
    x = (KAT.get('stellwege') or {}).get(a) if isinstance(KAT.get('stellwege'), dict) else None
    return str((x or {}).get('anzeige') or (x or {}).get('text') or a)


def steller_im_entwurf(KAT, S):
    """EINRICHTUNG_V13 NICHT_SCHARF_V1: wer stellt je Stellweg des Katalogs im Standort/Entwurf S -> {stellweg: steller}. Rein; dieselbe Regel wie
    basis.anlage.stellweg() (Eintrag stellwege, sonst die Vorgabe, wenn der Stellweg laeuft: Baustein ausdruecklich an bzw. ohne Baustein ein Ding am
    Platz; sonst niemand). Ein Eintrag mit fremdem Wert zaehlt als er selbst (pruefe() meldet ihn)."""
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    SW = S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}
    B = S.get('bausteine') if isinstance(S.get('bausteine'), dict) else {}
    da = {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    R = {}
    for a, x in sorted(KS.items()):
        if not isinstance(x, dict):
            continue
        if a in SW:
            R[a] = SW[a]; continue
        b = x.get('baustein')
        laeuft = (B.get(b) is True) if b is not None else (x.get('platz') in da)
        if b is None and x.get('adapter') is not None and any(((KAT.get('eintraege') or {}).get(k) or {}).get('adapter') == x['adapter'] for k in S.get('fehlt_hier') or [] if isinstance(k, str)):
            laeuft = False   # FEHLT_HIER_V1, wie basis.anlage._stellweg_laeuft
        R[a] = x.get('vorgabe') if laeuft else 'niemand'
    return R


def zweiter_ns(KAT, S, antworten):
    """EINRICHTUNG_V13 ZWEITER_SCHREIBER_V1: -> {stellweg: ZWEITER_GRUND} fuer jeden Stellweg, den im Entwurf S jemand stellt (nicht niemand) und dessen
    Stellglied (adapter, sonst der eigene Name) die Frage frage.zweiter.<stellglied> mit ja hat. Rein."""
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    st = steller_im_entwurf(KAT, S)
    return {a: ZWEITER_GRUND for a, x in sorted(KS.items()) if isinstance(x, dict) and st.get(a, 'niemand') != 'niemand'
            and (antworten or {}).get(ZWEITER_FRAGE + str(x.get('adapter') or a)) == 'ja'}


def stellglied_leer(KAT, S, a):
    """ABSCHLUSS_LEER_V1 (21.12.2026): hat der Stellweg a Stellglieder im Katalog (Rollen, die nicht nur gelesen werden), und der Entwurf S belegt keines davon?
    Dann stellt dort niemand etwas ("Gar nicht, nur planen", Heizkurve nein) -- davon spricht der Abschluss nicht wie von einem Schaltweg. Rein."""
    x = (KAT.get('stellwege') or {}).get(a) or {}
    G = [e for e in (KAT.get('eintraege') or {}).values() if e.get('gruppe') == 'rolle' and e.get('adapter') == x.get('adapter', a) and set(e.get('domain') or []) - set(LESEN)]
    D = {d.get('platz'): d.get('rollen') or {} for d in S.get('dinge') or [] if isinstance(d, dict)}
    return bool(G) and not any(D.get(e.get('platz'), {}).get(e.get('feld')) for e in G)


def nicht_scharf_text(KAT, S):
    """EINRICHTUNG_V13 NICHT_SCHARF_V1: was der Abschluss ueber 'scharf' sagt -> [Zeilen] in Laiensprache: die Stellwege, die der Entwurf nicht scharf
    nennt (zweiter Schreiber), und je Stellweg, den eine Steuerung stellt, ob es einen Stellweg-Test gibt. Ob ein Stellweg heute schon stellt, weiss nur
    das Uebernehmen (es laeuft auf dem Rechner der Steuerung) -- deshalb 'neu'. Rein."""
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    if not KS:
        return []
    NS = S.get('nicht_scharf') if isinstance(S.get('nicht_scharf'), dict) else {}
    st = {a: w for a, w in steller_im_entwurf(KAT, S).items() if w == 'ha_profil' or not stellglied_leer(KAT, S, a)}   # ABSCHLUSS_LEER_V1
    L = []
    zw = [a for a in sorted(NS) if a in KS]
    if zw:
        L.append('Nicht scharf (die Steuerung plant und zeigt, stellt dort aber nichts): %s \u2013 dort stellt noch etwas anderes.' % ', '.join(
            '\u201e%s\u201c' % stellweg_anzeige(KAT, a) for a in zw))
    mit = [a for a in sorted(KS) if st.get(a, 'niemand') != 'niemand' and a not in NS and st[a] in (KS[a].get('test') or [])]
    ohne = [a for a in sorted(KS) if st.get(a, 'niemand') != 'niemand' and a not in NS and st[a] not in (KS[a].get('test') or [])]
    if mit:
        L.append('Mit Probe am Ger\u00e4t: %s \u2013 was neu dazukommt, stellt erst nach einer bestandenen Probe.' % ', '.join('\u201e%s\u201c' % stellweg_anzeige(KAT, a) for a in mit))
    if ohne:
        L.append('Noch ohne Probe am Ger\u00e4t: %s \u2013 das wird erst geplant und angezeigt; stellen darf die Steuerung dort nach einer bestandenen Probe.'
                 % ', '.join('\u201e%s\u201c' % stellweg_anzeige(KAT, a) for a in ohne))
    dn = sorted('\u201e%s\u201c' % t_ for a, (t_, _b, s_) in stellen_im_entwurf(S).items() if s_ != 'niemand' and a not in NS)   # V14 STELLEN_FRAGE_V1
    if dn:
        L.append('Einstellung am Ger\u00e4t: %s \u2013 die Steuerung stellt dort erst nach einer bestandenen Probe am Ger\u00e4t; bis dahin plant und zeigt sie nur.' % ', '.join(dn))
    return L


def stellen_art(KAT, eid):
    """EINRICHTUNG_V14 STELLEN_FRAGE_V1: die Art einer stellbaren Entity nach ihrer Domain (Katalog stellweg_arten.<STELLEN_ART>.domains) ->
    'schalter' | 'zahl' | 'auswahl' | None. Rein."""
    SA = KAT.get('stellweg_arten') if isinstance(KAT.get('stellweg_arten'), dict) else {}
    dm = (SA.get(STELLEN_ART) or {}).get('domains') if isinstance(SA.get(STELLEN_ART), dict) else None
    d = str(eid).split('.', 1)[0]
    return next((a for a, L in sorted(dm.items()) if isinstance(L, list) and d in L), None) if isinstance(dm, dict) else None


def stellbar(KAT, Z, G):
    """EINRICHTUNG_V14 STELLEN_FRAGE_V1: -> {entity der Leistung: [{'entity', 'art', 'text'}]} -- je gemessener Leistung (_w_sensoren) die stellbaren
    Entities am selben Geraet (Registry), die Home Assistant kennt und die nicht versteckt sind. Ohne Geraete-Auszug nichts (nie aus einem Namen). Rein."""
    if not STELLEN or G is None:
        return {}
    GE = G.get('entities') or {}
    je = {}
    for e, v in sorted(GE.items()):
        g = (v or {}).get('geraet')
        if g and not (v or {}).get('versteckt') and stellen_art(KAT, e) and isinstance(Z.get(e), dict):
            n = ((Z[e].get('attributes') or {}).get('friendly_name'))
            je.setdefault(g, []).append({'entity': e, 'art': stellen_art(KAT, e), 'text': n if isinstance(n, str) and n else e})
    R = {}
    for e, _t, _s in _w_sensoren(Z, G):
        g = (GE.get(e) or {}).get('geraet')
        if je.get(g):
            R[e] = [dict(x) for x in je[g]]
    return R


def stellen_angebot(KAT, Z, G, ang, wahl):
    """EINRICHTUNG_V14 STELLEN_SPERRE_V1 (Zweitpruefer e5912c SOLL 1, KANN 5): das Angebot der Frage 'stellen' -> ([{'entity', 'art', 'text', 'geraet',
    'geraete', 'geraet_text', 'integration'[, 'geraet_id']}], {'rolle': n, 'integration': n, 'geraet': n}). Je stellbarer Entity EIN Eintrag
    (geraete = alle Leistungen am selben Geraet, geraet = die erste). Nie im Angebot (gezaehlt im zweiten Wert): eine Entity, die schon einen Wert
    traegt (rolle), und alles hinter einem Stellweg des Katalogs -- dieselbe Integration oder dasselbe Geraet wie eine Rolle an einem Platz mit
    Stellweg (basis.anlage.stellen_sperre: Tatsachen aus dem Geraete-Auszug, nie ein Name); eine Entity ohne bekannte Integration zaehlt als
    gesperrt. wahl = {rolle: entity | [entity]} (Vorbelegungen bzw. die Wahl im Dialog). Rein."""
    weg = {'rolle': 0, 'integration': 0, 'geraet': 0}
    st_ = stellbar(KAT, Z, G)
    if not st_:
        return [], weg
    A = _A(); K = KAT['eintraege']
    bes = {x for v in (wahl or {}).values() for x in (v if isinstance(v, list) else [v]) if x}
    D = {}
    for k, v in (wahl or {}).items():
        p = (K.get(k) or {}).get('platz')
        if isinstance(p, str) and v:
            D.setdefault(p, {'platz': p, 'rollen': {}})['rollen'][k] = v
    sp = A.stellen_sperre(list(D.values()), G, KAT)
    R, raus = {}, {}
    for a in ang:
        for x in st_.get(a['entity'], []):
            e = x['entity']
            if e in R:
                R[e]['geraete'].append(a['entity']); continue
            if e in raus:
                continue
            fk = A.stellen_fakten(e, G)
            g = 'rolle' if e in bes else A.stellen_gesperrt(sp, fk)
            if g:
                raus[e] = g; weg[g] += 1; continue
            R[e] = dict(x, geraet=a['entity'], geraete=[a['entity']], geraet_text=a['text'], integration=fk['integration'])
            if fk.get('geraet'):
                R[e]['geraet_id'] = fk['geraet']
    return list(R.values()), weg


def stellen_normal(KAT, Z, eid):
    """EINRICHTUNG_V14: was der Dialog als Normalzustand der Entity anbietet -> {'art', 'werte': [(wert, text)] | None, 'bereich': (min, max) | None,
    'einheit', 'vor'} oder None (keine stellbare Entity). Schalter: aus/an, vorbelegt aus; Auswahl: die Optionen der Entity; Zahl: ihr Bereich. Rein."""
    art = stellen_art(KAT, eid)
    if art is None or not isinstance(Z.get(eid), dict):
        return None
    a = Z[eid].get('attributes') or {}
    if art == 'schalter':
        return {'art': art, 'werte': [(w, t) for w, _z, t in STELLEN_SCHALTER], 'bereich': None, 'einheit': None, 'vor': STELLEN_SCHALTER[0][0]}
    if art == 'auswahl':
        return {'art': art, 'werte': [(x, x) for x in a.get('options') or [] if isinstance(x, str) and x], 'bereich': None, 'einheit': None, 'vor': None}
    z = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
    return {'art': art, 'werte': None, 'bereich': (z(a.get('min')), z(a.get('max'))), 'einheit': a.get('unit_of_measurement') if isinstance(a.get('unit_of_measurement'), str) else None, 'vor': None}


def stellweg_bauen(KAT, Z, eid, normal, ablauf_s=None, fakten=None):
    """EINRICHTUNG_V14 STELLEN_FRAGE_V1: der Eintrag stellweg des Dings (_stellweg_roh); STELLEN_SPERRE_V1: mit fakten (der Eintrag des Angebots
    aus stellen_angebot) traegt er integration und geraet der Entity -- daran prueft basis.anlage.pruefe() 'zwei Schreiber'."""
    r = _stellweg_roh(KAT, Z, eid, normal, ablauf_s)
    if isinstance(fakten, dict):
        r.update({z_: fakten[q_] for q_, z_ in (('integration', 'integration'), ('geraet_id', 'geraet')) if isinstance(fakten.get(q_), str) and fakten[q_]})
    return r


def _stellweg_roh(KAT, Z, eid, normal, ablauf_s=None):
    """EINRICHTUNG_V14 STELLEN_FRAGE_V1: Entity + Normalzustand + Ablauf -> der Eintrag stellweg des Dings (Form ANLAGE_V20: art, entity, woerter, normal
    {wort, text}, ablauf_s). ValueError mit Klartext ohne Kennung, wenn etwas nicht passt (nie gekappt, nie geraten). Rein.
    Schalter: woerter aus/an, normal = aus oder an. Auswahl: je Option ein Wort, normal = eine Option. Zahl: woerter normal = die Zahl und wert = '$wert'
    (das Ziel nennt spaeter eine Absicht), normal im Bereich der Entity."""
    SA = KAT.get('stellweg_arten') if isinstance(KAT.get('stellweg_arten'), dict) else {}
    x = SA.get(STELLEN_ART)
    N = stellen_normal(KAT, Z, eid)
    if not isinstance(x, dict) or N is None:
        raise ValueError('Stellen: das ist keine Einstellung, die die Steuerung stellen kann')
    b = x.get('ablauf_s') if isinstance(x.get('ablauf_s'), list) and len(x['ablauf_s']) == 2 else [30, 3600]
    ab = STELLEN_ABLAUF_S if ablauf_s in (None, '') else ablauf_s
    if isinstance(ab, bool) or not isinstance(ab, (int, float)) or not math.isfinite(ab) or not b[0] <= ab <= b[1]:
        raise ValueError('Stellen: Ablauf nur von %s bis %s Sekunden' % (_zahl_text(b[0]), _zahl_text(b[1])))
    ab = int(ab) if float(ab).is_integer() else float(ab)
    if N['art'] == 'zahl':
        if isinstance(normal, bool) or not isinstance(normal, (int, float)) or not math.isfinite(normal):
            raise ValueError('Stellen: der Normalzustand braucht eine Zahl')
        lo, hi = N['bereich']
        if (lo is not None and normal < lo) or (hi is not None and normal > hi):
            raise ValueError('Stellen: Normalzustand nur von %s bis %s' % ('-' if lo is None else _zahl_text(lo), '-' if hi is None else _zahl_text(hi)))
        n = int(normal) if float(normal).is_integer() else float(normal)
        return {'art': STELLEN_ART, 'entity': eid, 'woerter': {'normal': n, 'wert': '$wert'},
                'normal': {'wort': 'normal', 'text': ('%s %s' % (_zahl_text(n), N['einheit'] or '')).strip()}, 'ablauf_s': ab}
    T = dict(N['werte'])
    if not isinstance(normal, str) or normal not in T:
        raise ValueError('Stellen: der Normalzustand ist keine der Auswahlen dieser Einstellung')
    W = {w: z for w, z, _t in STELLEN_SCHALTER} if N['art'] == 'schalter' else {w: w for w, _t in N['werte']}
    return {'art': STELLEN_ART, 'entity': eid, 'woerter': W, 'normal': {'wort': normal, 'text': T[normal]}, 'ablauf_s': ab}


def stellen_im_entwurf(S):
    """EINRICHTUNG_V14: die Stellwege je Geraet im Standort/Entwurf S -> {name ding_<id>: (Text des Dings, Eintrag stellweg, Steller)} fuer jedes Ding
    mit einem Eintrag stellweg (Steller = Eintrag stellwege, sonst niemand). Rein."""
    SW = S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}
    R = {}
    for d in S.get('dinge') or []:
        if isinstance(d, dict) and isinstance(d.get('stellweg'), dict) and isinstance(d.get('id'), str):
            n = STELLEN_VOR + d['id']
            R[n] = (str(d.get('text') or '').strip() or 'Ger\u00e4t', d['stellweg'], SW.get(n, 'niemand'))
    return R


def normierung_bilden(KAT, Z, S):
    """NORM_EINRICHTUNG_V1: Entwurf S + Zustaende Z -> Entwurf mit normierung: jede Rolle eines Dings, deren gewaehlte Entity eine andere, aber
    umrechenbare Einheit traegt (basis.anlage.norm_umrechenbar: kW fuer W, Wh fuer kWh ...), zeigt auf ihre Norm-Entity, die Quelle steht in
    normierung (die Einheit liest die Normierung zur Laufzeit aus HA, nie geraten); ein umkehren dieser Rolle wandert in die Form. Ohne Einheit
    oder mit anderer Groesse bleibt die Wahl, wie sie ist (der Abschluss nennt den Befund). Rein; S bleibt unveraendert."""
    A = _A()
    if not NORM_EINRICHTUNG or not hasattr(A, 'norm_umrechenbar') or getattr(A, '_norm', None) is None or not isinstance(Z, dict):
        return S
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    S2 = json.loads(json.dumps(S))
    NM = dict(S2.get('normierung') or {})
    U = [x for x in (S2.get('umkehren') or [])]
    for d in S2.get('dinge') or []:
        for k in (RJ.get(d.get('platz'), []) if d.get('platz') else []):
            f = K[k].get('feld')
            w = (d.get('rollen') or {}).get(f)
            if not isinstance(w, str) or k in NM or not w.startswith('sensor.') or A._ist_norm(w):
                continue
            if k == PREIS_ROLLE:   # PREIS_WAHL_V1: eine Preisreihe in fremder Form -> reihe preis (die Einheit rechnet preis_quelle um)
                pf_ = preis_form(Z, w)
                if pf_ is not None and not A._norm.pruefe_form(k, pf_, K[k]):
                    NM[k] = pf_
                    while k in U:
                        U.remove(k)
                    d['rollen'][f] = A._norm.norm_eid(k, K[k])
                    continue
            z = Z.get(w)
            u = ((z.get('attributes') or {}).get('unit_of_measurement')) if isinstance(z, dict) and isinstance(z.get('attributes'), dict) else None
            za_ = A.zustand_aus(u, K[k]) if 'zustand_aus' in K[k] and hasattr(A, 'zustand_aus') else None   # ZUSTAND_WAHL_V1
            if za_ is None and A.norm_umrechenbar(k, u, K[k]) is None:
                continue
            form = dict({'quelle': w}, **(json.loads(json.dumps(za_[0])) if za_ is not None else {}))
            if k in U:
                form['umkehren'] = True
            if A._norm.pruefe_form(k, form, K[k]):
                continue
            if k in U:   # erst nach der Pruefung: scheitert die Form, bleibt das umkehren der Rolle
                U.remove(k)
            NM[k] = form
            d['rollen'][f] = A._norm.norm_eid(k, K[k])
    if NM:
        S2['normierung'] = NM
        if U:
            S2['umkehren'] = sorted(set(U))
        else:
            S2.pop('umkehren', None)
    return S2


def griff_wege(KAT):
    """GRIFFE_EINRICHTUNG_V1: die Stellwege, deren Vorlage (GRIFF_VORLAGE) der Katalog traegt -> sortierte Namen. Rein."""
    if not GRIFFE_EINRICHTUNG:
        return []
    GV = KAT.get('geraete_vorlagen') if isinstance(KAT.get('geraete_vorlagen'), dict) else {}
    SW = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    return sorted(a for a, v in GRIFF_VORLAGE.items() if v in GV and 'ha_profil' in ((SW.get(a) or {}).get('steller') or []))


def griff_offen(KAT, antworten):
    """GRIFFE_EINRICHTUNG_V1: die Stellwege, deren Griffe die Einrichtung fragt -> [Name]: Steller ha_profil gewaehlt und ihr Platz im Baum. Rein."""
    pl = set(baum(antworten_neu(antworten) or {})[0]) | set(IMMER)
    return [a for a in griff_wege(KAT) if antworten.get('adapter.' + a) == 'ha_profil' and GRIFF_PLATZ[a] in pl]


def griff_pflicht(a, griff, ziele):
    """GRIFFE_EINRICHTUNG_V1: ist der Griff Pflicht? anheben immer; sperren, wenn die Waermepumpe nie Netzstrom nehmen darf (basis.anlage
    WP_SPERREN_PFLICHT_V1). Rein."""
    if a == 'sg_ready' and griff == 'sperren':
        return (ziele or {}).get('netz_fuer_wp') == 'nie'
    return any(g == griff and p for g, _i, _t, _d, p in GRIFF_FELDER.get(a, ()))


def _griff_text(Z, x):
    z = Z.get(x) if isinstance(x, str) else None
    at = (z or {}).get('attributes') if isinstance((z or {}).get('attributes'), dict) else {}
    return ('%s %s' % (x, at.get('friendly_name') or '')).lower()


def griff_angebot(Z, a, griff, i, bezug=()):
    """GRIFFE_EINRICHTUNG_V1: die Entities fuer Griff/Platz i des Stellwegs a -> [entity] (hoechstens ANGEBOT), die passendsten zuerst: erlaubte Domain;
    Rang nach den Woertern (GRIFF_WORTE, beide Gruppen > eine > keine), gleicher Anfang wie eine Entity des Geraets (bezug: z. B. der Ladezustand), Gegenwort
    hinten, ohne Wert hinten. Suche ueber alle bleibt im Feld. Rein."""
    dom = next((d for g, j, _t, d, _p in GRIFF_FELDER.get(a, ()) if g == griff and j == i), ())
    w1, w2 = GRIFF_WORTE.get((griff, i), ('', ''))
    gg = GRIFF_GEGEN.get(a, '')
    pre = [str(b).split('.', 1)[-1] for b in bezug or () if isinstance(b, str)]
    def rang(x):
        t = _griff_text(Z, x)
        h1 = bool(w1) and re.search(w1, t) is not None
        h2 = bool(w2) and re.search(w2, t) is not None
        n = x.split('.', 1)[-1]
        gem = max([len(os.path.commonprefix([n, p_])) for p_ in pre] or [0])
        tot = (Z.get(x) or {}).get('state') in _TOT
        if griff in ('entladen_grenze', 'laden_grenze', 'nicht_laden') and re.search('entlad|discharg', t) and griff != 'entladen_grenze':
            h1 = False   # Laden: ein Entladen-Wort ist kein Laden-Wort
        st_, gj_ = GRIFF_STARK.get((a, griff)), GRIFF_GEGEN_JE.get((a, griff))   # GRIFF_RANG_V1
        return ((bool(gg) and re.search(gg, t) is not None) + (bool(gj_) and re.search(gj_, t) is not None), -(bool(st_) and h2 and re.search(st_, t) is not None), -(2 * h1 + h2), -(gem >= 6), tot, dom.index(x.split('.', 1)[0]) if x.split('.', 1)[0] in dom else 99, x)
    L = [x for x in Z if isinstance(x, str) and x.split('.', 1)[0] in dom]
    return sorted(L, key=rang)[:ANGEBOT]


def griff_frage(Z, a, griff, i, x):
    """GRIFFE_EINRICHTUNG_V1: welcher Wert zur Entity x am Griff -> {typ, ...}: fest (wert 0 an einer Zahl zum Stoppen), w (die Leistung der Zeile; einheit
    aus unit_of_measurement, sonst Frage; % -> nenn_w, A -> spannung_v), plus (Soll-Temperatur bzw. Zahl der Waermepumpe, Vorschlag GRIFF_PLUS), option
    (eine der Optionen der Entity), schalter (on/off). Rein."""
    d = x.split('.', 1)[0] if isinstance(x, str) else None
    z = Z.get(x) if isinstance(x, str) else None
    at = (z or {}).get('attributes') if isinstance((z or {}).get('attributes'), dict) else {}
    if d in ('select', 'input_select'):
        O = [o for o in (at.get('options') or []) if isinstance(o, str)] if isinstance(at.get('options'), list) else []
        return {'typ': 'option', 'optionen': O[:30], 'vor': None}
    if d in ('switch', 'input_boolean'):
        return {'typ': 'schalter', 'vor': GRIFF_SCHALTER.get(griff, 'on')}
    if a == 'sg_ready':
        return {'typ': 'plus', 'vor': GRIFF_PLUS.get(griff, 3), 'einheit': at.get('unit_of_measurement') if d in ('number', 'input_number') else '\u00b0C'}
    if griff in GRIFF_W:
        ei = GRIFF_EINHEIT_W.get(at.get('unit_of_measurement'))
        return {'typ': 'w', 'einheit': ei, 'braucht': None if ei in ('W', 'kW', 'MW') else ({'%': 'nenn_w', 'A': 'spannung_v'}.get(ei) or 'einheit')}
    return {'typ': 'fest', 'wert': 0}


def griff_waehlbar(Z, a, griff, i, x):
    """GRIFFE_EINRICHTUNG_V1 (Zweitpruefer M1/M2): taugt die Entity x fuer den Griff, bevor ein Wert gefragt wird? -> None oder (art, Text). Eine Zahl, die
    die Steuerung zum Stoppen auf 0 stellt, muss 0 zulassen; eine Auswahl braucht ihre Optionen (sonst gaebe es auf der naechsten Seite nichts zu waehlen). Rein."""
    f = griff_frage(Z, a, griff, i, x)
    at = ((Z.get(x) or {}).get('attributes') or {}) if isinstance(x, str) else {}
    if f['typ'] == 'fest' and isinstance(at.get('min'), (int, float)) and not isinstance(at.get('min'), bool) and at['min'] > 0:
        return ('griff_null', '%s l\u00e4sst 0 nicht zu (kleinster Wert %s) \u2013 zum Stoppen eine andere Einstellung w\u00e4hlen' % (x, _zahl_text(at['min'])))
    if f['typ'] == 'option' and not f['optionen']:
        return ('griff_ohne_wahl', '%s zeigt gerade keine Auswahl \u2013 eine andere w\u00e4hlen oder sp\u00e4ter unter \u201eKonfigurieren\u201c' % x)
    return None


def griff_setzung(f, x, wert=None, einheit=None, angabe=None):
    """GRIFFE_EINRICHTUNG_V1: Frage (griff_frage) + Eingaben -> die Setzung des Geraets ({entity, wert[, einheit, nenn_w, spannung_v]} bzw. {entity, plus});
    ein fehlender Wert bleibt None (griff_befund nennt ihn). Rein."""
    t = f.get('typ')
    if t == 'plus':
        return {'entity': x, 'plus': wert}
    if t in ('option', 'schalter'):
        return {'entity': x, 'wert': wert}
    if t == 'w':
        ei = f.get('einheit') or einheit
        S = {'entity': x, 'wert': '$w', 'einheit': ei}
        if ei == '%':
            S['nenn_w'] = angabe
        elif ei == 'A':
            S['spannung_v'] = angabe
        return S
    return {'entity': x, 'wert': f.get('wert', 0)}


def griff_befund(Z, a, G, ziele=None):
    """GRIFFE_EINRICHTUNG_V1 (Nutzer 20.12. 18:51: jede Eingabe vor dem naechsten Schritt geprueft): die Griffe G {griff: [Setzung]} des Stellwegs a ->
    [(art, griff, text)] fuer Laien, leer = passt. art aus GRIFF_HART (nie) oder GRIFF_WEICH (einmal zeigen). Rein."""
    B = []
    T = {(g, i): t for g, i, t, _d, _p in GRIFF_FELDER.get(a, ())}
    dom = {(g, i): d for g, i, _t, d, _p in GRIFF_FELDER.get(a, ())}
    if a == 'hausakku' and not any(G.get(g) for g in G):
        B.append(('kein_griff', None, 'Mindestens eine Aufgabe braucht eine Einstellung \u2013 sonst kann die Steuerung den Akku nicht stellen. Ohne: bei \u201eWer stellt\u201c \u201eNiemand\u201c w\u00e4hlen.'))
    for g in sorted({g for g, _i, _t, _d, _p in GRIFF_FELDER.get(a, ())}):
        if griff_pflicht(a, g, ziele) and not G.get(g):
            B.append(('pflicht', g, '\u201e%s\u201c fehlt%s' % (T.get((g, 0), g), ' \u2013 die W\u00e4rmepumpe darf nie Netzstrom nehmen, dann muss die Steuerung sie sperren k\u00f6nnen' if g == 'sperren' else '')))
    for g, L in sorted(G.items()):
        for i, S in enumerate(L or []):
            x = S.get('entity'); t = T.get((g, i), g)
            z = Z.get(x) if isinstance(x, str) else None
            if not isinstance(z, dict):
                B.append(('fehlt', g, '%s: %s gibt es in Home Assistant nicht' % (t, x))); continue
            d = x.split('.', 1)[0]
            if d not in dom.get((g, i), ()):
                B.append(('domain', g, '%s: %s passt nicht \u2013 hier geht nur %s' % (t, x, ' oder '.join(sorted({DOMAIN_TEXT.get(y, y) for y in dom.get((g, i), ())}))))); continue
            at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
            if z.get('state') in _TOT:
                B.append(('kein_wert', g, '%s: %s liefert gerade keinen Wert' % (t, x)))
            if 'plus' in S:
                p = S['plus']
                if not isinstance(p, (int, float)) or isinstance(p, bool) or p == 0:
                    B.append(('bereich_hart', g, '%s: um wie viel? Eine Zahl ungleich 0' % t))
                elif (g == 'anheben' and p < 0) or (g == 'sperren' and p > 0):
                    B.append(('bereich_hart', g, '%s: %s ist die falsche Richtung (anheben = mehr, sperren = weniger)' % (t, _zahl_text(p))))
                elif abs(p) > 10:
                    B.append(('plus_gross', g, '%s: %s ist viel \u2013 \u00fcblich sind 2 bis 5' % (t, _zahl_text(p))))
                elif d in ('number', 'input_number') and at.get('unit_of_measurement') not in GRIFF_TEMP:
                    B.append(('plus_einheit', g, '%s: %s misst in %s, nicht als Temperatur \u2013 passt das Anheben um %s?' % (t, x, at.get('unit_of_measurement') or 'ohne Einheit', _zahl_text(p))))
                continue
            w = S.get('wert')
            if d in ('select', 'input_select'):
                O = at.get('options') if isinstance(at.get('options'), list) else []
                if w not in O:
                    B.append(('option', g, '%s: bitte eine Einstellung von %s w\u00e4hlen' % (t, x)))
            elif d in ('switch', 'input_boolean'):
                if w not in ('on', 'off'):
                    B.append(('option', g, '%s: an oder aus?' % t))
            elif w == '$w':
                ei = S.get('einheit')
                if ei not in GRIFF_EINHEIT_W:
                    B.append(('einheit', g, '%s: in welcher Einheit stellt %s die Leistung ein?' % (t, x)))
                elif ei == '%' and not (isinstance(S.get('nenn_w'), (int, float)) and 100 <= S['nenn_w'] <= 100000):
                    B.append(('angabe', g, '%s: %s stellt in %% \u2013 bitte die Nennleistung des Akkus in W angeben (100 bis 100000)' % (t, x)))
                elif ei == 'A' and not (isinstance(S.get('spannung_v'), (int, float)) and 12 <= S['spannung_v'] <= 1000):
                    B.append(('angabe', g, '%s: %s stellt in A \u2013 bitte die Spannung des Akkus in V angeben (12 bis 1000)' % (t, x)))
            else:
                lo, hi = at.get('min'), at.get('max')
                if isinstance(w, (int, float)) and not isinstance(w, bool) and ((isinstance(lo, (int, float)) and w < lo) or (isinstance(hi, (int, float)) and w > hi)):
                    B.append(('bereich_hart', g, '%s: %s l\u00e4sst nur %s bis %s zu, gebraucht wird %s' % (t, x, _zahl_text(lo), _zahl_text(hi), _zahl_text(w))))
    if a == 'hausakku':   # Zweitpruefer S5: dieselbe Einstellung zum Entladen und zum Laden -- einmal zeigen
        ent_ = {S.get('entity') for g in ('halten', 'entladen_grenze') for S in G.get(g) or [] if isinstance(S, dict)}
        lad_ = {S.get('entity') for g in ('nicht_laden', 'laden_grenze', 'netzladen') for S in G.get(g) or [] if isinstance(S, dict)}
        for x in sorted(x_ for x_ in ent_ & lad_ if x_):
            B.append(('doppelt', None, '%s steht beim Entladen und beim Laden \u2013 meist sind das zwei Einstellungen' % x))
    return B


def griff_geraet(a, G, alt=None):
    """GRIFFE_EINRICHTUNG_V1: Griffe -> der Block geraet am Ding des Platzes (die Vorlage ergaenzt den Rest; basis.anlage mischt). alt = das Geraet aus dem
    vorigen Entwurf (Neu konfigurieren, Zweitpruefer S9): seine uebrigen Felder bleiben, Vorlage und Griffe kommen neu. Rein."""
    g = json.loads(json.dumps(alt)) if isinstance(alt, dict) and alt.get('vorlage') == GRIFF_VORLAGE[a] else {}
    g.update(fassung='GERAET_V1', vorlage=GRIFF_VORLAGE[a])
    g['schalten'] = dict(g['schalten'] if isinstance(g.get('schalten'), dict) else {}, griffe=json.loads(json.dumps({k: L for k, L in G.items() if L})))
    return g


def _preis_modul():
    """PREIS_WAHL_V1: basis/preis_quelle (ueber die Normierung geladen) oder None."""
    n = getattr(_A(), '_norm', None)
    m = n._reihe_modul('preis') if n is not None and hasattr(n, '_reihe_modul') else None
    return m if m is not None and hasattr(m, 'kandidaten') else None


def _preis_jetzt():
    import datetime as _dt
    j = _dt.datetime.now(_dt.timezone.utc)
    return j, (PREIS_TZ or j.astimezone().tzinfo)


def preis_kandidaten(Z):
    """PREIS_WAHL_V1: die Entities, deren Attribute eine Preisreihe in einer bekannten Form tragen (preis_quelle.intervalle: Tibber-Form, Listen von EPEX,
    Tibber Prices, ENTSO-E, Nord Pool, Preis-Spiegel, evcc-Raten, Zeitpunkte) und deren Einheit sich in ct/kWh rechnen laesst -> [{entity, form, frage}],
    Tibber-Form zuerst, sonst nach Kennung. Haengt nicht an der Uhr (Zweitpruefer: dieselbe Antwort fuer CLI und Integration); ob die Reihe heute deckt,
    sagt erst die Pruefung des Felds (preis_befund). frage: Mittel der Reihe unter NETTO_VERDACHT_CT (Boersenpreis) -> Text, sonst None."""
    m = _preis_modul()
    if not PREIS_WAHL or m is None or not isinstance(Z, dict):
        return []
    tz = _preis_jetzt()[1]
    out = []
    for eid in sorted(e for e in Z if isinstance(e, str) and e.startswith('sensor.') and '.es_norm_' not in e):
        try:
            r = m.intervalle(Z[eid], tz)
            if r.get('form') is None:
                continue
            fr = None
            if r['form'] != 'tibber':
                W = [m._umrechnen(w, r['einheit'], m.ZIEL) for _s, _e, w in r['iv'] if isinstance(w, (int, float))]
                if not W:
                    continue
                if sum(W) / len(W) < getattr(m, 'NETTO_VERDACHT_CT', 10.0):
                    fr = 'boerse'
            out.append({'entity': eid, 'form': r['form'], 'frage': fr})
        except Exception:   # noqa: BLE001 -- nicht umrechenbar oder kaputt: kein Kandidat
            continue
    out.sort(key=lambda c: (c['form'] != 'tibber', c['entity']))
    return out


def preis_vorn(kand, PK):
    """PREIS_WAHL_V1: Kandidaten der Preis-Rolle (wie basis.anlage.vorschlag) + PK (preis_kandidaten) -> die Preisreihen zuerst, in der Reihenfolge von PK
    (ein schon vorhandener Kandidat behaelt seine Gruende), dann der Rest wie vorher. Rein."""
    if not PK:
        return list(kand)
    da = {c['entity']: c for c in kand}
    vorn = []
    for p in PK:
        c = da.get(p['entity']) or {'entity': p['entity'], 'gruende': [], 'vermerk': None}
        c = dict(c, gruende=list(c.get('gruende') or []) + [PREIS_GRUND], preisreihe=True)
        c.pop('passt_nicht', None)
        c['vorbelegbar'] = not p.get('frage')   # Zweitpruefer M2: ein Boersenpreis (Gegenprobe) wird nie still vorbelegt -- der Mensch waehlt ihn
        vorn.append(c)
    pe = {c['entity'] for c in vorn}
    return vorn + [c for c in kand if c['entity'] not in pe]


def preis_form(Z, eid):
    """PREIS_WAHL_V1: die normierung fuer eine gewaehlte Preis-Entity -> {'reihe': 'preis', 'quelle': eid}, wenn ihre Attribute eine Preisreihe in einer
    anderen als der Tibber-Form tragen (die Tibber-Form liest die App direkt); sonst None. Nur die Form der Attribute zaehlt (nicht die Uhrzeit)."""
    m = _preis_modul()
    if not PREIS_WAHL or m is None or not isinstance(Z, dict) or not isinstance(eid, str) or not eid.startswith('sensor.') or '.es_norm_' in eid:
        return None
    z = Z.get(eid)
    if not isinstance(z, dict):
        return None
    try:
        r = m.intervalle(z, _preis_jetzt()[1])
    except Exception:   # noqa: BLE001
        return None
    return {'reihe': 'preis', 'quelle': eid} if r.get('form') not in (None, 'tibber') else None


def preis_befund(Z, eid):
    """PREIS_WAHL_V1, fuer feld_befund: eine Preis-Entity mit Reihe -> [] (gut) oder [(art, eid, text)] aus der normierten Reihe (heute nicht gedeckt: kein_wert;
    Mittel unter NETTO_VERDACHT_CT: boerse, weich); None, wenn sie keine Reihe in anderer Form traegt (dann die alte Pruefung)."""
    if preis_form(Z, eid) is None:
        return None
    m = _preis_modul()
    j, tz = _preis_jetzt()
    n = m.aus_zustand(Z.get(eid), j, tz)
    if n.get('state') == 'unavailable':
        return [('kein_wert', eid, '%s: %s' % (eid, (n.get('attributes') or {}).get('grund') or 'keine Preise f\u00fcr heute'))]
    fr = m.gegenprobe(n)
    if fr:
        return [('boerse', eid, '%s: der Preis liegt heute im Mittel unter %d ct/kWh \u2013 das sieht nach dem reinen B\u00f6rsenpreis aus. Netzentgelt und Steuern fehlen dann, '
                 'die Planung wird ungenauer. Passt das trotzdem, noch einmal auf den Knopf unten' % (eid, int(getattr(m, 'NETTO_VERDACHT_CT', 10))))]
    return []


def ziele_sichtbar(S):
    """ABSCHLUSS_KURZ_V1: die Ziele des Entwurfs S, die der Dialog hier fragt (ein Ziel aus ZIEL_NUR_MIT nur mit einem seiner Plaetze) -> {ziel: wert}. Rein."""
    Z = S.get('ziele') if isinstance(S.get('ziele'), dict) else {}
    if not ABSCHLUSS_KURZ:
        return dict(Z)
    pl = {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict)}
    return {z: w for z, w in Z.items() if z not in ZIEL_NUR_MIT or any(p in pl for p in ZIEL_NUR_MIT[z])}


def heiz_wert(wahl):
    """HEIZ_WAHL_V1, rein: Haken (Liste der Schluessel aus HEIZ_OPTIONEN) -> (Wert am Knoten heizung, Zusatz-Antworten). Der Wert ist einer aus BAUM;
    Heizstab neben WP bringt den Puffer (puffer ja), neben WP oder Holz plant das Modell ihn noch nicht (baum_luecken). Unbekannte Schluessel zaehlen nie."""
    w = set(wahl or ()) & {k for k, _t in HEIZ_OPTIONEN}
    wp, holz, hs = 'wp' in w, 'holz' in w, 'heizstab' in w
    wert = 'wp_holz' if wp and holz else 'wp' if wp else 'holz' if holz else 'strom' if hs else 'nein'
    zusatz = {'puffer': 'ja'} if wert == 'wp' and hs else {}
    return wert, zusatz


def heiz_wahl(antworten):
    """HEIZ_WAHL_V1, rein: Antworten -> die Haken fuer das Formular. Gespeicherte Haken (HEIZ_WAHL_ID) gelten, wenn sie zum Wert passen; sonst aus dem
    Wert -- 'nein' ergibt keinen Haken (Gas/Oel/Fernwaerme oder Strom direkt sind daraus nicht zu unterscheiden; nie raten)."""
    a = antworten or {}
    gespeichert = [k for k in str(a.get(HEIZ_WAHL_ID) or '').split(',') if k in {x for x, _t in HEIZ_OPTIONEN}]
    if gespeichert and heiz_wert(gespeichert)[0] == a.get('heizung'):
        return gespeichert
    return {'wp': ['wp'], 'holz': ['holz'], 'wp_holz': ['wp', 'holz'], 'strom': ['heizstab']}.get(a.get('heizung'), [])


def heiz_gefunden(f):
    """HEIZ_WAHL_V1, rein: die Frage des Knotens heizung -> Schluessel (in Reihenfolge von HEIZ_OPTIONEN), deren Erzeuger die Suche traegt."""
    g = set((f or {}).get('gefunden') or []) if isinstance(f, dict) else set()
    return [k for k, _t in HEIZ_OPTIONEN if k in g]


def heiz_aus_plaetzen(plaetze):
    """HEIZ_WAHL_V1 (Zweitpruefer 21.12.2026: Neu konfigurieren las WP + Puffer + Heizstab als 'nur Heizstab' -- die WP fiele still weg), rein:
    Plaetze eines gespeicherten Standorts -> Haken. WP und Holz an ihrem eigenen Platz; der Heizstab nur ohne beide (sonst kann er auch im
    Warmwasser stecken -- er aendert dann nichts am Wert, nur am Puffer, und der steht als eigener Platz da)."""
    P = set(plaetze or ())
    h = [k for k, p in HEIZ_FUND.items() if p in P]
    if not h and {'heizstab', 'puffer'} <= P:
        h = ['heizstab']
    return [k for k, _t in HEIZ_OPTIONEN if k in h]


def faehig_abgleich(KAT):
    """ABGLEICH_V1 (Nutzer 21.12.2026 14:44, Dauerregel: die Abfrage passt immer zu dem, was die App kann, und wird bei jeder Aenderung mitgezogen),
    rein: Katalog -> [Befund]. (a) jeder Platz des Katalogs ist erreichbar: ueber eine Antwort des Baums, IMMER, als umgebung oder als Geraet (verbraucher);
    (b) jeder Platz, den eine Antwort traegt, steht im Katalog; (c) jeder Stellweg und jedes Ziel mit nur_mit haengt an einem erreichbaren Platz;
    (d) jeder Haken der Heizung ergibt einen Wert des Baums mit Plaetzen oder steht in HEIZ_OHNE_PLAN -- und deren Text sagt im Hinweis, dass die App
    ihn nicht plant. Leer = die Abfrage deckt die Faehigkeiten des Katalogs."""
    P = KAT.get('plaetze') or {}
    B = []
    baum_pl = {p for _k, _e, _t, aw in BAUM for _w, ps, _f in aw for p in ps}
    da = baum_pl | set(IMMER) | {p for p, d in P.items() if (d or {}).get('art') in ('umgebung', 'verbraucher')}
    for p in sorted(set(P) - da):
        B.append('Platz %s ist in keiner Frage erreichbar' % p)
    for p in sorted(baum_pl - set(P)):
        B.append('Baum traegt den Platz %s, den der Katalog nicht kennt' % p)
    for n, d in sorted((KAT.get('stellwege') or {}).items()):
        if (d or {}).get('platz') not in da:
            B.append('Stellweg %s haengt an %s, das keine Frage erreicht' % (n, (d or {}).get('platz')))
    for z, nm in sorted(ZIEL_NUR_MIT.items()):
        if not set(nm) & da:
            B.append('Ziel %s nur mit %s, das keine Frage erreicht' % (z, '/'.join(nm)))
    trae = {w: ps for k, _e, _t, aw in BAUM if k == 'heizung' for w, ps, _f in aw}
    for k, t in HEIZ_OPTIONEN:
        w = heiz_wert([k])[0]
        if k in HEIZ_OHNE_PLAN:
            if w != 'nein' or t.split(' (')[0].split(' oder ')[0] not in HEIZ_HINWEIS:
                B.append('Heizung %s steht ohne Plan, ergibt aber %s oder fehlt im Hinweis' % (k, w))
        elif not trae.get(w):
            B.append('Heizung %s ergibt %s ohne Platz -- weder geplant noch als ohne Plan gesagt' % (k, w))
    return B


def konfig_weg(KAT, f):
    """KONFIG_VOLL_V1 (Nutzer 21.12.2026: alles, was die Ersteinrichtung fragt, ist danach unter Konfigurieren findbar), rein: eine Frage der Einrichtung ->
    der Schritt unter Konfigurieren, der sie aendert, oder None. Baum: Teil hinzufuegen oder aendern (der Knoten oder eines seiner Kinder);
    Messwert: Sensor austauschen; Angabe: Angaben zum Haus; Ziel: Ziele; Steller- und Faehigkeits-Fragen: Neu konfigurieren (Stufe 2, heutiger Stand vorgewaehlt)."""
    teile = {k for k, _t in teil_auswahl(KAT)}
    art, st = f.get('art'), f.get('stufe')
    if st == 'baum':
        kinder = {k for k, el, _t, _a in BAUM if el is not None and el[0] == f.get('knoten')}
        return 'anlage_teil' if f.get('knoten') in teile or (kinder & teile) else None
    if st == 'ziele':
        return 'ziele' if str(f.get('id') or '').split('.', 1)[-1] in KONFIG_ZIELE else None
    if art in ('rolle', 'liste'):
        e = (KAT.get('eintraege') or {}).get(f.get('rolle'))
        return 'anlage_wert' if isinstance(e, dict) and e.get('gruppe') == 'rolle' and e.get('platz') else None
    if art == 'verbraucher':
        return 'anlage_teil' if GERAETE_KNOTEN in teile else None
    if art == 'angabe':
        return 'anlage_angaben' if (f.get('platz'), f.get('kennwert')) in {(a[0], a[1]) for a in ANGABEN} else None
    if art in ('adapter', 'frage'):
        return 'neu_konfigurieren'
    return None


def konfig_abgleich(KAT, E=None):
    """KONFIG_VOLL_V1, rein: -> [Befund] je Frage ohne Weg unter Konfigurieren. Ohne E alle Fragen, die die Einrichtung stellen kann (Baum, Rollen des
    Katalogs mit Platz, ANGABEN, Ziele des Katalogs, Steller je Stellglied, FAEHIG_FRAGEN); mit E die Fragen dieses Standorts."""
    if E is not None:
        F = list(E.get('fragen') or [])
    else:
        F = [{'id': 'baum.' + k, 'stufe': 'baum', 'knoten': k} for k, _e, _t, _a in BAUM]
        F += [{'id': 'rolle.' + k, 'stufe': 'werte', 'art': 'rolle', 'rolle': k} for k, e in sorted((KAT.get('eintraege') or {}).items()) if isinstance(e, dict) and e.get('gruppe') == 'rolle' and not e.get('entfaellt')]
        F += [{'id': 'angabe.%s.%s' % (a[0], a[1]), 'stufe': 'werte', 'art': 'angabe', 'platz': a[0], 'kennwert': a[1]} for a in ANGABEN]
        F += [{'id': 'ziel.' + z, 'stufe': 'ziele', 'art': 'wahl'} for z in sorted(KAT.get('ziele') or {})]
        F += [{'id': 'adapter.' + a, 'stufe': 'steuerung', 'art': 'adapter'} for a in sorted(KAT.get('adapter') or {})]
        F += [{'id': q[1], 'stufe': 'steuerung', 'art': 'frage'} for q in FAEHIG_FRAGEN]
    return ['%s: kein Weg unter Konfigurieren' % f.get('id') for f in F if konfig_weg(KAT, f) is None]


def fehlt_ersatz(KAT, k, belegt):
    """FEHLT_HIER_V1: steht unter belegt (Rollen mit einem Wert) eine Ersatz-Rolle fuer k (Katalog fehlt.ersatz)? -> ihr Schluessel oder None."""
    x = (KAT['eintraege'].get(k) or {}).get('fehlt')
    return next((y for y in (x.get('ersatz') or []) if y in belegt), None) if isinstance(x, dict) else None


def platz_ohne(KAT, wahl, fehlt):
    """FEHLT_HIER_V1: -> {platz: rolle}: Plaetze, die der Plan nicht rechnen kann, weil es die Rolle hier nicht gibt (Akku ohne Ladezustand, Puffer ohne einen
    einzigen Fuehler). Der Platz faellt aus dem Entwurf, der Dialog sagt es vorher (fehlt_folge).
    Eine Pflicht mit dem Platz eines anderen (WP-Fuehler am Puffer) nimmt nie ihren eigenen Platz mit: ohne einen Fuehler faellt der Puffer."""
    belegt = {k for k, w in (wahl or {}).items() if w}
    R = {}
    for k in sorted(set(fehlt or ())):
        e = KAT['eintraege'].get(k) or {}
        x = e.get('fehlt') if isinstance(e.get('fehlt'), dict) else {}
        if e.get('platz') and not e.get('pflicht_mit_platz') and k not in belegt and (x.get('ohne_platz') == 'immer' or (x.get('ohne_platz') == 'ohne_ersatz' and fehlt_ersatz(KAT, k, belegt) is None)):
            R.setdefault(e['platz'], k)
    return R


def fehlt_folge(KAT, k, wahl=None, fehlt=()):
    """FEHLT_HIER_V1: der Satz fuer den Menschen, was die App ohne die Rolle k tut ('' ohne Angabe im Katalog)."""
    x = (KAT['eintraege'].get(k) or {}).get('fehlt')
    return str(x.get('folge') or '') if isinstance(x, dict) else ''


def fehlt_liste(KAT, D, fehlt):
    """FEHLT_HIER_V1: -> der Eintrag fehlt_hier fuer die Dinge D: Pflicht-Rollen aus fehlt an einem Platz mit Ding, ohne Wert, ohne die der Plan rechnet."""
    K = KAT['eintraege']
    dp = {d['platz']: d for d in D if d.get('platz')}
    belegt = {k for k, e in K.items() if e.get('gruppe') == 'rolle' and e.get('platz') in dp and (dp[e['platz']].get('rollen') or {}).get(e.get('feld'))}
    return sorted(k for k in set(fehlt or ()) if (K.get(k) or {}).get('gruppe') == 'rolle' and K[k].get('pflicht', True) and isinstance(K[k].get('fehlt'), dict)
                  and K[k].get('platz') in dp and k not in belegt and (K[k].get('pflicht_mit_platz') is None or K[k]['pflicht_mit_platz'] in dp)
                  and (K[k]['fehlt'].get('ohne_platz') is None or (K[k]['fehlt']['ohne_platz'] == 'ohne_ersatz' and fehlt_ersatz(KAT, k, belegt) is not None)))


def wp_weg_vor(KAT, Z, V):
    """FEHLT_HIER_V1: die Vorwahl fuer "Wie schaltet die Steuerung die Waermepumpe?": der Kontakt, wenn einer gefunden ist; sonst ihre Integration, wenn sie einen
    Griff zum Anheben bietet (Wort dafuer und Wort der Waermepumpe); sonst gar nicht -- nie ein Kontakt, den es nicht gibt (er waere danach Pflicht)."""
    if any(c.get('vorbelegbar') for k, e in KAT['eintraege'].items() if e.get('adapter') == 'sg_ready' and set(e.get('domain') or []) - set(LESEN) for c in (V.get(k) or [])[:1]):
        return 'eigen'
    w1, w2 = GRIFF_WORTE[('anheben', 0)]
    gg = '%s|%s' % (GRIFF_GEGEN['sg_ready'], GRIFF_GEGEN_JE[('sg_ready', 'anheben')])
    for x in griff_angebot(Z, 'sg_ready', 'anheben', 0)[:1]:
        t = _griff_text(Z, x)
        if re.search(w1, t) and re.search(w2, t) and not re.search(gg, t):
            return 'ha_profil'
    return 'niemand'


def rollen_form(KAT, Z, k, w, minus=None):
    """ROLLEN_NORM_V1 (21.12.2026): eine einzeln getauschte Rolle wie in der Einrichtung lesen -> (Entity fuer den Motor, Form der Normierung oder None,
    [Fehler]). w: Entity oder mehrere (Summe, nur NORM_SUMME); minus: der Abzug (Einspeisung, nur NORM_PAAR). Gleiche Einheit -> keine Form. Rein."""
    e = (KAT.get('eintraege') or {}).get(k) or {}
    L = [x for x in (w if isinstance(w, list) else [w]) if x]
    if e.get('liste') or not L:
        return w, None, []
    if minus or len(L) > 1:
        _eid, form, f = norm_wahl(KAT, k, 'paar' if minus else 'summe', [L[0], minus] if minus else L)
        return L[0], form, f
    S = normierung_bilden(KAT, Z, {'dinge': [{'platz': e.get('platz'), 'rollen': {e.get('feld'): L[0]}}]})
    return L[0], (S.get('normierung') or {}).get(k), []
