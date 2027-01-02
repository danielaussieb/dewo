# -*- coding: ascii -*-
"""kern.py -- KERN_HA_V37: der Rechenkern der Einrichtung fuer die Integration energiesteuerung. ERZEUGT beim Bau (bau_kern.py) aus
werkzeug/einrichtung.py -- nicht von Hand aendern; das Gate (integration_gate.py) vergleicht jede Funktion und Konstante am Syntaxbaum mit
dem Original. Einzige gezaehlte Abweichung: abschluss() setzt das Wegwerf-ANLAGE_DIR in _UMG statt in os.environ (in Home Assistant wird die
Prozess-Umgebung nie geschrieben), und _A() gibt die mitgelieferte Kopie basis/anlage.py (byte-gleich mit LXC 107), deren ordner() auf
_UMG bzw. den Katalog neben dieser Datei zeigt. SPERRE: ein Lauf zur Zeit (der Modulzustand von anlage.py ist einer)."""
import json, math, os, re, shutil, tempfile, threading

from .basis import anlage as _anlage

KERN_VERSION = 'KERN_HA_V37'
_UMG = {}
_STANDARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anlage')
SPERRE = threading.Lock()


def _ordner_ha():
    return _UMG.get('ANLAGE_DIR') or _STANDARD


_anlage.ordner = _ordner_ha


def _A():
    return _anlage


ANGABEN_HEBEL = {
    'lohnt': ('netz.bezug_ct_kwh', 'netz.einspeisung_ct_kwh', 'hausakku.kap_kwh', 'waermepumpe.aufnahme_kw', 'waermepumpe.ziel_c', 'warmwasser.volumen_l', 'warmwasser.personen', 'puffer.zapf_kwh_tag',
              'puffer.volumen_l', 'haus.heizwaerme_kwh_jahr', 'haus.vorlauf_frost_c', 'holzkessel.ladung_kwh', 'heizstab.p_kw', 'solarthermie.flaeche_m2', 'hausakku.lade_kw'),
    'klein': ('hausakku.entlade_kw', 'waermepumpe.cop', 'warmwasser.soll_c', 'solarthermie.neigung_grad', 'solarthermie.richtung_grad', 'zusatzakku.kap_kwh'),
    'selbst': ('netz.grundlast_w', 'netz.jahresverbrauch_kwh', 'holzkessel.brenn_h', 'hausakku.wirkungsgrad_pct'),
    'wunsch': ('puffer.hoehe_oben_pct', 'puffer.hoehe_oben_mitte_pct', 'puffer.hoehe_mitte_pct', 'puffer.hoehe_mitte_unten_pct', 'puffer.hoehe_unten_pct', 'hausakku.floor_pct', 'haus.verlust_kw_k', 'haus.raum_max_c', 'warmwasser.ww_max_c', 'warmwasser.max_c', 'warmwasser.min_c', 'puffer.max_c', 'pv.pv_wr_kw', 'holzkessel.ladung_max',
               'solarthermie.ww_bis_c', 'haus.heizgrenze_c', 'haus.raum_soll_c', 'haus.raum_min_c', 'waermepumpe.min_lauf_min', 'waermepumpe.min_pause_min', 'waermepumpe.aufnahme_min_kw',
               'zusatzakku.schutz_pct', 'zusatzakku.nachladen_sofort_pct', 'zusatzakku.nachladen_bis_pct', 'hausakku.ladegrenze_pct', 'netz.einspeise_grenze_kw', 'netz.einspeisung_null_negativ'),
    'zeigt': ('holzkessel.leistung_kw', 'heizkessel.leistung_kw', 'heizkessel.kwh_je_m3', 'heizkessel.preis_ct_kwh')}
ANGABEN_GEMESSEN = {'waermepumpe.aufnahme_kw': ('wp.el_w', 'wp.strom_heizen_kwh'), 'waermepumpe.cop': ('wp.waerme_heizen_kwh',)}   # WOZU_V1: gibt es einen dieser Messwerte, sieht die App selbst nach und meldet sich, wenn ihre Annahme nicht passt (WP_GEGENPROBE_V1, Guetegrad)
HEBT_KENNWERTE = 'haus.raum_max_c', 'warmwasser.ww_max_c'   # HEBT_NICHT_V1: ohne eine dieser Grenzen heizt die Waermepumpe ohne Pufferspeicher nie mit eigenem Strom staerker
ANGABEN_VORLAGE = 'puffer.volumen_l', 'solarthermie.flaeche_m2', 'solarthermie.neigung_grad', 'solarthermie.richtung_grad'   # ohne sie rechnet ein Haus mit eigener Vorlage in Home Assistant nicht mit der Vorgabe, sondern mit dieser
ANGABEN_STATT = {'hausakku.entlade_kw': 'hausakku.lade_kw', 'warmwasser.personen': 'warmwasser.zapf_kwh_tag', 'haus.heizwaerme_kwh_jahr': 'haus.verlust_kw_k'}   # WOZU_V1: steht die zweite da, fehlt die erste nicht
ANGABEN_FEHLT_TEXT = {   # WOZU_V1: wofuer der Plan die Angabe braucht, wo der Hinweis am Feld nur sagt, wo sie steht; t, x gehen vor
    'haus.heizwaerme_kwh_jahr': {'t': 'Was deine Heizung im Jahr verbraucht', 'w': 'Damit der Plan wei\u00df, wie viel W\u00e4rme dein Haus braucht. Es gen\u00fcgt eine alte Rechnung oder Wohnfl\u00e4che und Baujahr.'},   # diese Angabe hat eine eigene Seite (VERBRAUCH_FRAGE_V1)
    'netz.bezug_ct_kwh': {'w': 'Damit der Plan wei\u00df, was Strom aus dem Netz kostet. Steht auf deiner Stromrechnung.'},
    'netz.einspeisung_ct_kwh': {'w': 'Damit der Plan wei\u00df, ob du deinen Strom besser selbst nutzt oder einspeist. Steht auf der Abrechnung deines Netzbetreibers.'},
    'hausakku.kap_kwh': {'w': 'Damit der Plan wei\u00df, wie lange der Akku reicht. Steht im Datenblatt oder in der App des Herstellers.'},
    'hausakku.lade_kw': {'w': 'Damit der Plan wei\u00df, wie schnell der Akku voll wird. Steht im Datenblatt.'},
    'hausakku.entlade_kw': {'w': 'Damit der Plan wei\u00df, wie viel der Akku auf einmal liefert. Steht im Datenblatt.'},
    'zusatzakku.kap_kwh': {'w': 'Damit der Plan wei\u00df, wie lange er reicht. Steht im Datenblatt.'},
    'puffer.volumen_l': {'w': 'Damit der Plan wei\u00df, wie viel W\u00e4rme hineinpasst. Steht auf dem Typenschild.'},
    'heizstab.p_kw': {'w': 'Damit der Plan wei\u00df, wie viel Strom er braucht. Steht auf dem Typenschild.'},
    'waermepumpe.aufnahme_kw': {'w': 'Damit der Plan wei\u00df, wie viel Strom sie im normalen Betrieb braucht. Das ist nicht die Zahl vom Typenschild.'},
    'waermepumpe.cop': {'w': 'Damit der Plan wei\u00df, wie viel W\u00e4rme sie aus dem Strom macht. Steht im Datenblatt.'},
    'waermepumpe.ziel_c': {'x': 'Ohne Angabe rechnet die App mit 50 bis 60 \u00b0C, je nachdem, wie warmes Wasser deine Heizung bei Frost braucht.', 'w': 'Damit der Plan wei\u00df, wie viel W\u00e4rme die W\u00e4rmepumpe auf Vorrat machen kann. Steht am Regler der W\u00e4rmepumpe.'}}
KEIN_FUND = ('wp.komfort_hk_c', 'wp.komfort_ww_c', 'wp.eco_ww_c', 'wp.heizkurve_steigung', 'akku.w_evcc', 'auto.puffer_soc')   # FUND_BEWEIST_V1 (23.12.2026, ein Gaskessel an BSB-LAN stand als Waermepumpe da): das kann jede Heizung einstellen, es zeigt keine Waermepumpe. Die zwei letzten (EVCC_AKKU_ALLEIN_V1): evcc hat sie auch ohne Ladepunkt, sie zeigen keine Wallbox
VERBRAUCHSZAEHLER = ('wp.strom_heizen_kwh',)   # VERKEHRT_HERUM_V1 (25.12.2026, Referenzhaus: die Messklemmen der Waermepumpe sitzen verkehrt herum, ihr Verbrauch steht im Zaehler der Einspeisung): nachfragen, nie verbieten
EINSPEISE_WORT = re.compile(r'einspeis|returned|feed.?in|export', re.I)
PUFFER_HOEHEN = {'hoehe_oben_pct': 'oben', 'hoehe_oben_mitte_pct': 'zwischen oben und Mitte', 'hoehe_mitte_pct': 'in der Mitte', 'hoehe_mitte_unten_pct': 'zwischen Mitte und unten', 'hoehe_unten_pct': 'unten'}   # PUFFER_BILD_V1, von oben nach unten
MESS_WATT = ('W', 'kW', 'MW')   # MESSUNG_KW_V1 (24.12.2026): so darf der Zaehler eines Geraets messen; Plan, Lernen und Anzeige rechnen um
HAUS_REGELN = True
REGELN = (('haus', 'raum_soll_c', 22), ('haus', 'raum_min_c', 20.5), ('waermepumpe', 'aufnahme_kw', None), ('haus', 'raum_max_c', None), ('warmwasser', 'min_c', 45), ('warmwasser', 'ww_max_c', None), ('puffer', 'max_c', 80), ('hausakku', 'floor_pct', 15),
          ('waermepumpe', 'min_lauf_min', 30), ('waermepumpe', 'min_pause_min', 30),
          ('zusatzakku', 'schutz_pct', 20), ('zusatzakku', 'nachladen_sofort_pct', 10), ('zusatzakku', 'nachladen_bis_pct', None))   # NACHLADEN_GRENZEN_V1: die zweite folgt der ersten
REGELN_NUR = (('haus', 'raum_soll_c'), ('haus', 'raum_min_c'), ('waermepumpe', 'min_lauf_min'), ('waermepumpe', 'min_pause_min'), ('zusatzakku', 'schutz_pct'), ('zusatzakku', 'nachladen_sofort_pct'), ('zusatzakku', 'nachladen_bis_pct'))
RUHE = ('waermepumpe', 'ruhe')   # Kennwert [["22:00", "06:00"], ...], Ortszeit, ueber Mitternacht erlaubt; [] heisst keine
RUHE_FELD = 'Wann soll die App die W\u00e4rmepumpe nie laufen lassen? (z. B. 22:00-06:00)'
RUHE_HILFE = 'Etwa nachts, wenn man sie h\u00f6rt. Der Plan heizt vorher. Leer hei\u00dft: jederzeit'
RUHE_SELBST = 'Die App kann deine W\u00e4rmepumpe dann nicht ganz abschalten, sie kann trotzdem anspringen. Stell die Ruhezeit deshalb auch an ihr selbst ein'
PAUSE = ('haus', 'heizpause')   # HEIZPAUSE_V1: in diesen Zeiten steht die Pumpe des Heizkreises; dieselbe Form wie RUHE
PAUSE_FELD = 'Wann schaltet deine Heizungsregelung die Heizung im Haus ganz ab? (z. B. 22:00-05:00)'
PAUSE_HILFE = 'Manche Regelungen stellen nachts die Pumpe zu den Heizk\u00f6rpern oder zum Fu\u00dfboden ab. Der Plan wei\u00df dann, wann das Haus W\u00e4rme aus dem Pufferspeicher holt. Die App schaltet hier nichts. Leer lassen, wenn sie nachts nur weniger heizt oder bei Frost durchl\u00e4uft'
REGELN_GRUND = {'schaetzung': 'Angabe: Wunschtemperatur als Sch\u00e4tzung', 'kaum_wunsch': 'Angabe: Wunschtemperatur neben dem Verbrauch', 'kaum_grenze': 'Angabe: untere Grenze ohne Warten', 'warmwasser_wp': 'Angabe: Warmwasser der W\u00e4rmepumpe'}   # regel_wirkt()
REGEL_WW_ZIEL_C = 55   # regel_wirkt(): ab diesem Ladeziel gelten die ueblichen 45 C auch im Speicher am Pufferspeicher (gemessen: Ladeziel 50 -> 41,5, 55 -> 46,5)
RUHE_VIEL_H = 12   # mehr Ruhe am Tag: einmal nachfragen
RUHE_FENSTER = 12   # so viele Zeiten nimmt der Motor
WERTE_ANGEBOT = ('wp.el_w', 'd2.batterie_w')   # WP_STROM_V1 (22.12.2026, Nachmessung an fremden Haeusern): freiwillig, aber ohne ihn zaehlt der Strom der Waermepumpe zum Haushalt, solange sie laeuft (2200 statt 700 W) -- die Einrichtung fragt, sobald es irgendeine Leistung zur Wahl gibt und keine sicher passt. ZUSATZAKKU_FRAGT_V1 (30.12.2026): ohne die Batterieleistung des Zusatzakkus bleibt jedes Geraet aus, das nach PV-Ueberschuss laeuft (AKKUS_ALLE_V1), und niemand fragte danach
WERTE_GRUND = {'wp.el_w': 'Strom zaehlt', 'd2.batterie_w': 'Ueberschuss zaehlt'}   # warum die Seite danach fragt; sonst 'Laden zaehlt'
ANGABEN_ANNAHME = {('netz', 'bezug_ct_kwh'): 37, ('hausakku', 'kap_kwh'): 5, ('netz', 'jahresverbrauch_kwh'): 3500}   # VERBRAUCH_VORERST_V1 (23.12.2026, Gesamtpruefung P1-B25: ohne Zahl gab es gut vier Tage keinen Plan): 3500 kWh, ein uebliches Haus mit drei bis vier Personen; ab 100 Stunden Messung gilt das Gemessene (zeitreihe.py KALTSTART_ZR_V1). ANNAHME_V1 (22.12.2026, Pruefer: ohne "Wei\u00df ich nicht" kam man nicht weiter): damit rechnet die App, wenn der Mensch das Feld zweimal leer l\u00e4sst, und der Abschluss nennt es oben. 37 ct: Haushalte in Deutschland, BDEW Oktober 2026 (37,3); 5 kWh: eher klein, dann verplant die App zu wenig statt zu viel
ZAHL_UEBLICH = {   # ZAHL_UEBLICH_V1 (23.12.2026, Pruefplan R3, 73 Haeuser: eine Null zu viel oder zu wenig ging ohne ein Wort durch): einmal gefragt wird unter und ueber (eigene
    # Einschaetzung, weit genug fuer jedes echte Haus), dazu, was ueblich ist
    ('hausakku', 'kap_kwh'): (2, 40, '5 bis 20 kWh'), ('zusatzakku', 'kap_kwh'): (0.4, 12, '1 bis 5 kWh'), ('hausakku', 'lade_kw'): (0.5, 40, '3 bis 10 kW'), ('hausakku', 'entlade_kw'): (0.5, 40, '3 bis 10 kW'),
    ('netz', 'jahresverbrauch_kwh'): (800, 15000, '1500 bis 6000 kWh'), ('netz', 'grundlast_w'): (80, 2000, '200 bis 700 W'), ('puffer', 'volumen_l'): (100, 5000, '300 bis 2000 Liter'),
    ('warmwasser', 'volumen_l'): (50, 1000, '150 bis 500 Liter'), ('heizstab', 'p_kw'): (0.5, 12, '2 bis 9 kW'), ('pv', 'pv_wr_kw'): (0.3, 60, '3 bis 20 kW'),
    ('solarthermie', 'flaeche_m2'): (2, 60, '4 bis 20 Quadratmeter'), ('holzkessel', 'ladung_kwh'): (15, 400, '30 bis 150 kWh'), ('holzkessel', 'leistung_kw'): (8, 100, '15 bis 60 kW'),
    ('heizkessel', 'leistung_kw'): (4, 200, '10 bis 40 kW'), ('heizkessel', 'kwh_je_m3'): (7.5, 13, '8 bis 12 kWh'), ('heizkessel', 'preis_ct_kwh'): (3, 40, '5 bis 25 Cent'),
    ('waermepumpe', 'aufnahme_kw'): (0.35, 4.5, '0,5 bis 4 kW. Gemeint ist der Strom, den sie im Betrieb zieht, nicht ihre Heizleistung')}   # WP_GEGENPROBE_V1: 8 kW Heizleistung statt 2 kW Strom
GEMESSEN_VOR = 'gemessen.'   # LADEZIEL_GEMESSEN_V1: was Home Assistant gemessen hat, neben den Angaben (Integration: vergangenheit.py puffer_hoechst)
FUELLUNG_PASST = 0.7, 1.4   # KESSEL_V1: in diesem Verhaeltnis zur Messung bleibt die Angabe unwidersprochen (Restglut, Holzart, halbe Fuellung)
KESSEL_PLATZ = 'heizkessel'   # KESSEL_V1: ein Kessel, der sich selbst regelt
LADEZIEL_DARUEBER_K = 5   # LADEZIEL_GEMESSEN_V1 (24.12.2026, am Verteiler gemessen: ein um 7 K zu hohes Ladeziel kostet 0,60 bis 0,99 Euro in zwei Tagen, mehr als jede andere falsche Angabe): so weit ueber der waermsten Messung wird einmal gefragt
LADEZIEL_DARUNTER_K = 5   # ebenso darunter (24.12.2026, gemessen: 6 K zu niedrig fehlen dem Haus bei -8 C in zwei Tagen 25 kWh, der Raum faellt auf 19,2 C): nur, wo allein die Waermepumpe den Pufferspeicher heizt
EURO_FRAGE = 'das ist weniger als 1 Cent. Meinst du Euro? %s Euro sind %s Cent'   # EURO_CENT_V1 (22.12.2026, Pruefer: 0,18 ging als Cent durch)
STELLER_FRAGE_TEXT = {'niemand': 'Niemand (im Zweifel das): Das Ger\u00e4t regelt sich selbst, die App plant und zeigt nur', 'evcc': 'evcc (ein Programm, das E-Autos l\u00e4dt)', 'eigen': 'Die App'}   # STELLER_FRAGE_V1 (22.12.2026, Pruefer): so stehen diese beiden in der Frage; im Abschluss der kurze Text
EIN_FUEHLER = ('ww.unten_c',)   # NAEHER_VORN_V1: nur, wenn oben noch nichts gewaehlt ist und der Name nichts anderes sagt (EIN_FUEHLER_NIE)
EIN_FUEHLER_NIE = ('oben', 'top', 'upper', 'soll', 'target', 'set', 'calculated', 'berechnet')
NAEHER = {'netz.w': ['z\u00e4hler', 'zaehler', 'meter']}   # sagt fast sicher den Netzanschluss, reicht aber nicht, um ihn vorzubelegen
HAUS_FRAGEN = True   # HAUSBILD_V1 (EINRICHTUNG_V28, 22.12.2026, vom Nutzer am Bild bestaetigt): die Einrichtung fragt nach dem Hausbild (basis/hausbild.py: was heizt, welche Behaelter, wohin gehen die Rohre) statt nach BAUM; was die App nicht plant, steht als nur_gezeigt am Standort. BAUM bleibt fuer die Annahme der Suche, alte Antworten und das CLI. Rueckweg: sed -i 's/^HAUS_FRAGEN = True/HAUS_FRAGEN = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
LEISTUNG_WORTE = ('leistung', 'wirkleistung', 'momentanleistung', 'leistungsaufnahme', 'stromverbrauch', 'verbrauch', 'power', 'watt', 'w', 'consumption', 'active', 'current', 'aktuell', 'aktuelle', 'momentane')
PROGNOSE_WAHL = True   # PROGNOSE_WAHL_V1 (EINRICHTUNG_V29, 22.12.2026, Nutzer 06:58: die Solar-Prognose der App oder eigene Entities frei w\u00e4hlen, gepr\u00fcft): mit PV fragt eine eigene Seite, woher die Prognose kommt -- statt der sechs Felder. Rueckweg: sed -i 's/^PROGNOSE_WAHL = True/PROGNOSE_WAHL = False/' einrichtung.py
ZEITEN_FRAGE = True   # PREIS_ZEITEN_V1 (EINRICHTUNG_V33, 23.12.2026): Tag- und Nachtpreis und zeitvariables Netzentgelt (Par. 14a EnWG, Modul 3) als Fenster in der Form der Preis-Reihe (basis/preis_quelle.py, ZONEN_V1) -- Rueckweg False
PREIS_FEST = ('netz', 'bezug_ct_kwh')   # der feste Preis als Angabe
PREIS_TAG_AB = 5   # wie der Bereich von netz.bezug_ct_kwh im Katalog
NETZENTGELT_ID = 'frage.netzentgelt'   # was der Mensch zum zeitvariablen Netzentgelt eingetragen hat (JSON): die Form traegt nur Zu- und Abschlaege, das Preisblatt nennt Preise
NETZENTGELT_ARTEN = (('nein', 'Nein'), ('drin', 'Ja, es steckt schon im Preis meines Anbieters'), ('ja', 'Ja, die App soll es dazurechnen'))
QUARTALE = ((1, 'Januar bis M\u00e4rz'), (2, 'April bis Juni'), (3, 'Juli bis September'), (4, 'Oktober bis Dezember'))
ZEITEN_WEICH = ('nacht_teurer', 'gleich')   # das zweite Weiter mit derselben Eingabe nimmt es
WASSER_AB_C = 8   # WASSER_WARM_V1: darunter fragt die Einrichtung einmal nach
ANGABEN_NUR_DE = (('netz', 'einspeisung_null_negativ'),)   # EINSPEISE_FRAGE_V1: Par. 51 EEG; den Boersenpreis dafuer holt die App nur fuer Deutschland und Luxemburg
ANGABEN_OHNE = {('netz', 'einspeise_grenze_kw'): 1000}   # EINSPEISE_FRAGE_V1: diese Zahl heisst "keine Grenze" und steht als leeres Feld da (loeschen laesst sich ein Wert in der laufenden App nicht)
GRENZE_WORTE = '. In Deutschland d\u00fcrfen PV-Anlagen, die seit dem 25.02.2025 dazukamen, meist nur 60 Prozent ihrer Modulleistung einspeisen, bis eine Steuerbox eingebaut ist'   # EINSPEISE_FRAGE_V1
PROGNOSE_APP = 'sensor.es_pv_ersatz'   # wie basis/pv_ersatz.py: die Prognose, die die App aus den Modulflaechen rechnet; in Home Assistant gibt es sie nicht
PROGNOSE_EVCC = 'sensor.es_pv_evcc'    # die Prognose, die in evcc eingerichtet ist: die App holt sie dort selbst, in Home Assistant steht sie selten
PROGNOSE_EIGEN = (PROGNOSE_APP, PROGNOSE_EVCC)
PROGNOSE_APP_NAME = 'Solar-Prognose der App'
PROGNOSE_NAMEN = {'open_meteo_solar_forecast': 'Open-Meteo Solar Forecast', 'solcast_solar': 'Solcast', 'forecast_solar': 'Forecast.Solar', 'evcc_intg': 'evcc', 'evcc': 'evcc'}
PROGNOSE_ALLGEMEIN = ('template', 'mqtt', 'rest', 'command_line', 'pyscript', 'python_script', 'sql', 'group', 'statistics', 'scrape', 'file', 'filter', 'min_max', 'nodered', 'appdaemon',
                      'homeassistant', 'webhook', 'influxdb', 'rest_command', 'modbus', 'hassio_addon')   # hier steht jede Entity fuer sich: dieselbe Integration heisst nicht dieselbe Quelle
PROGNOSE_VIEL_KWH = 500   # mehr am Tag erntet kein Wohnhaus (rund 80 kWp im Sommer): einmal fragen
PROGNOSE_TAGWORTE = {'today', 'tomorrow', 'heute', 'morgen', 'uebermorgen', 'ubermorgen', 'd', 'day', 'tag'}   # PROGNOSE_GANZ_V1: so heissen die Tage einer Prognose
BOERSE_EID = 'sensor.es_boersenpreis'   # BOERSE_APP_V1 (EINRICHTUNG_V28, 22.12.2026): den B\u00f6rsenpreis holt die App selbst (basis/boersenpreis.py), wenn der Standort diese Entity als Quelle nennt; in Home Assistant gibt es sie nicht
BOERSE_LAENDER = ('DE', 'LU')   # wie basis/boersenpreis.py: nur diese Zone ist frei verwendbar
BOERSE_NAME = 'B\u00f6rsenpreis, holt die App selbst'
HB_VOR = 'hb.'       # HAUSBILD_V1: so stehen die Antworten der neuen Fragen neben den alten Knoten (hb.<frage> = 'a,b')
HB_TEILE = (   # HAUSBILD_V1: Konfigurieren -> Teil hinzufuegen oder aendern: (id, Name, Fragen, Plaetze)
    ('hb.heizung', 'Heizung und Pufferspeicher', ('heizung', 'puffer', 'neben', 'zaehler', 'netz'), ('waermepumpe', 'holzkessel', 'puffer', 'haus', 'nebengebaeude')),
    ('hb.warmwasser', 'Warmwasser, Heizstab, Solarthermie', ('warmwasser', 'boiler_wer', 'solar', 'stab', 'stab_regelt', 'bwwp_regelt'), ('warmwasser', 'heizstab', 'solarthermie')),
    ('hb.strom', 'Photovoltaik (PV), Akku, Wallbox, Ger\u00e4te', ('strom', 'steck_pv', 'kabel_misst'), ('pv', 'hausakku', 'zusatzakku', 'pv_zusatzakku', 'auto')),
    ('hb.vertrag', 'Stromvertrag', ('vertrag',), ('netz',)),
    ('hb.netzentgelt', 'Zeitvariables Netzentgelt (Modul 3)', (), ('netz',)))   # PREIS_ZEITEN_V1: nur hier und nur auf Wunsch, nie in der ersten Einrichtung; Konfigurieren zeigt ihn nur, wenn die App es rechnen kann
ZIEL_BLEIBT = True   # ZIEL_BLEIBT_V1 (24.12.2026): eine Wahl unter Konfigurieren weicht keinem Ziel, nach dem die Einrichtung nicht gefragt hat. Rueckweg: sed -i 's/^ZIEL_BLEIBT = True/ZIEL_BLEIBT = False/' werkzeug/einrichtung.py, Integration neu bauen
HB_FUND = (('strom', (('pv', 'pv'), ('akku', 'hausakku'), ('steck', 'zusatzakku'), ('wallbox', 'auto'))), ('puffer', (('ja', 'puffer'),)), ('steck_pv', (('ja', 'pv_zusatzakku'),)))   # HAUSBILD_V1: diese Antwort steht vorgewaehlt da, wenn die Suche diesen Platz wirklich traegt
HB_HINWEIS_FUND = (('warmwasser', 'solar', 'solarthermie'),)   # HAUSBILD_V1: nur der Hinweis an der Option, kein Haken (es kann noch mehr das Wasser waermen)
_HB_C = {}
WW_NUR_HOLZ_HB = ('Du heizt mit W\u00e4rmepumpe und Holz. Heizt nur der Holzkessel den Warmwasserspeicher, macht die W\u00e4rmepumpe das Warmwasser nie warm: auch im Sommer brauchst du daf\u00fcr Holz. '
                  'Ist der Warmwasserspeicher an den Pufferspeicher angeschlossen? Dann w\u00e4hle den bei \u201eWas heizt den Warmwasserspeicher?\u201c. Stimmt es so, dr\u00fccke noch einmal auf den Knopf unten.')
HB_ANGABE = {('waermepumpe', 'aufnahme_kw'): 'waermepumpe', ('waermepumpe', 'cop'): 'waermepumpe', ('haus', 'verlust_kw_k'): 'haus'}
HB_GRUND = {('waermepumpe', 'aufnahme_kw'): ('Angabe: W\u00e4rmepumpe im Betrieb', 'ohne Angabe rechnet die App mit rund 2 kW'),
            ('waermepumpe', 'cop'): ('Angabe: W\u00e4rmepumpe Leistungszahl', 'ohne Angabe rechnet die App mit 3,4 (Erdreich: 4,3), mit Pufferspeicher mit \u00fcblichen Werten je nach Temperatur'),
            ('haus', 'verlust_kw_k'): ('Angabe: Heizen f\u00fcr Fachleute', 'ohne Angabe rechnet ihn der Plan aus der W\u00e4rme im Jahr')}   # HAUSBILD_V1: diese Angaben gelten auch mit Pufferspeicher (Verteiler V156)
HB_PUFFER_L = 500          # HAUSBILD_V1: so gro\u00df nimmt die Einrichtung einen neuen Pufferspeicher ohne Angabe an (der Verteiler n\u00e4hme die Gr\u00f6\u00dfe des Referenzstandorts)
WW_LITER = (500, 300)   # WW_LITER_V1: so gro\u00df nimmt der Verteiler einen Warmwasserspeicher ohne Angabe an, mit 300 vorsichtiger, wenn ihn der Pufferspeicher heizt (vt_01_basis.py WW_FREMD_L)
HB_AKKU_C = (0.5, 1, 8)    # HAUSBILD_V1: neuer Hausakku ohne Angabe: halbe Gr\u00f6\u00dfe je Stunde, mindestens, h\u00f6chstens (kW)
ANGABEN_MEHR = (('heizkessel', 'leistung_kw'), ('heizkessel', 'kwh_je_m3'), ('heizkessel', 'preis_ct_kwh'), ('holzkessel', 'leistung_kw'), ('holzkessel', 'ladung_max'), ('solarthermie', 'ww_bis_c'), ('haus', 'heizgrenze_c'), ('haus', 'verlust_kw_k'), ('hausakku', 'wirkungsgrad_pct'), ('hausakku', 'ladegrenze_pct'), ('waermepumpe', 'aufnahme_min_kw'),
                ('puffer', 'hoehe_oben_pct'), ('puffer', 'hoehe_oben_mitte_pct'), ('puffer', 'hoehe_mitte_pct'), ('puffer', 'hoehe_mitte_unten_pct'), ('puffer', 'hoehe_unten_pct'),
                ('netz', 'einspeise_grenze_kw'), ('netz', 'einspeisung_null_negativ'))   # HAUSBILD_V1: f\u00fcr Fachleute; nur unter Konfigurieren, Angaben zum Haus (und wo schon ein Wert steht)
ANGABEN_WAHL = {('haus', 'vorlauf_frost_c'): ('Fu\u00dfbodenheizung oder Heizk\u00f6rper?', 'Bei beidem die Heizk\u00f6rper w\u00e4hlen.', ((35, 'Fu\u00dfbodenheizung'), (45, 'Gro\u00dfe oder neue Heizk\u00f6rper'), (55, 'Normale oder \u00e4ltere Heizk\u00f6rper'))),
                ('puffer', 'zapf_kwh_tag'): ('Wie viele Personen wohnen im Haus?', 'Dein Warmwasser kommt aus dem Pufferspeicher. Daraus rechnet die App, wie viel W\u00e4rme es am Tag braucht.', ((1.7, '1'), (3.4, '2'), (5.1, '3'), (6.8, '4'), (8.5, '5'), (10.2, '6 oder mehr'))),
                ('waermepumpe', 'min_lauf_min'): ('Wie lange l\u00e4uft die W\u00e4rmepumpe mindestens am St\u00fcck?', 'Viele kurze L\u00e4ufe verschlei\u00dfen sie.', ((30, '30 Minuten'), (45, '45 Minuten'), (60, '1 Stunde'), (90, '1,5 Stunden'), (120, '2 Stunden'))),   # HAUS_REGELN_V1: der Plan rechnet in Viertelstunden
                ('waermepumpe', 'min_pause_min'): ('Wie lange bleibt sie danach mindestens aus?', 'Steht oft in ihrer Anleitung.', ((30, '30 Minuten'), (45, '45 Minuten'), (60, '1 Stunde'), (90, '1,5 Stunden'))),
                ('netz', 'einspeisung_null_negativ'): ('Bekommst du auch bei negativem B\u00f6rsenpreis Einspeiseverg\u00fctung?', '\u00c4ltere PV-Anlagen: ja.', ((0, 'Ja, immer'), (1, 'Nein, dann gibt es nichts')))}   # EINSPEISE_FRAGE_V1. PERSONEN_V1: kWh am Tag kennt niemand;   # VORLAUF_V1: die Einrichtung fragt in Worten, Konfigurieren die Zahl
WP_ZIEL_C = 50, 60   # so warm l\u00e4dt die W\u00e4rmepumpe den Pufferspeicher im Plan ohne Angabe ziel_c mindestens und h\u00f6chstens (LADEZIEL_VORLAUF_V1 im Verteiler: dazwischen Vorlauf bei Frost + 5 K, nie mehr als puffer.max_c)
DUSCHE_AB_C = 45   # HAUSBILD_V1 (Vorgabe V156): l\u00e4dt die W\u00e4rmepumpe den Pufferspeicher weniger warm, wird das Duschwasser daraus zu kalt
VERBRAUCH_FRAGE = True   # VERBRAUCH_FRAGE_V1 (EINRICHTUNG_V31, 22.12.2026, Nutzer 12:44: Bestandsdaten abfragen): eine eigene Seite fragt den Jahresverbrauch in der Einheit der Rechnung statt der Heizwaerme in kWh -- Rueckweg False
VERBRAUCH = ('haus', 'heizwaerme_kwh_jahr')   # diese Angabe traegt die Seite ein
VERBRAUCH_ID = 'frage.heizverbrauch'   # was der Mensch dort eingetragen hat (Text), neben den Antworten der Einrichtung
ANGABEN_PFLICHT_BOILER = (('warmwasser', 'volumen_l'), ('warmwasser', 'personen'), ('warmwasser', 'max_c'))   # HAUSBILD_V1: bei einem Boiler am Pufferspeicher ohne Temperaturf\u00fchler (dann rechnet der Plan ihn nur aus diesen Zahlen)
RICHTUNG_FRAGE = True   # RICHTUNG_V1 (EINRICHTUNG_V27, 22.12.2026, nachgemessen an fremden Haeusern): ein Zaehler, der andersherum zaehlt (Einspeisung als Plus, Erzeugung als Minus), wird gedreht -- erkannt aus dem Verlauf, sonst gefragt; steht als normierung {quelle, umkehren} am Standort. Rueckweg: sed -i 's/^RICHTUNG_FRAGE = True/RICHTUNG_FRAGE = False/'
RICHTUNG = ('netz.w', 'pv.w')   # RICHTUNG_V1: diese Rollen
RICHTUNG_AN_W = 50.0            # darunter sagt ein Wert nichts ueber seine Richtung
RICHTUNG_DUNKEL_W = 20.0        # so wenig PV heisst dunkel
RICHTUNG_NACHT = (23, 0, 1, 2, 3)   # Ortszeit: hier ist es immer dunkel (viele Wechselrichter liefern nachts gar keinen Wert)
RICHTUNG_TAG = (10, 11, 12, 13, 14, 15)   # Ortszeit: nur hier zaehlt, was die PV selbst zeigt (nachts und in der Daemmerung ziehen viele Wechselrichter selbst Strom)
RICHTUNG_NAECHTE = 2            # die Nacht allein zaehlt erst ab so vielen Naechten
RICHTUNG_AKKU = (5, 0.9, 200.0)   # mit Akku: so viele Naechte, so viele dunkle Stunden davon gleich, so viel W im Mittel -- dann steht es vorgewaehlt da, gefragt wird trotzdem
RICHTUNG_STUNDEN = 5            # so viele Stunden muessen etwas sagen
RICHTUNG_MEHR = (1.2, 100.0, 0.1)   # so viel mehr als die PV (Faktor, W) in so vielen Stunden: das kann keine Einspeisung sein
RICHTUNG_ANTEIL = 0.8           # und so viele davon dasselbe
RICHTUNG_ARTEN = {'netz.w': (('bezug', 'Strom kommt aus dem Netz (Bezug)'), ('einsp', 'Strom geht ins Netz (Einspeisung)'), ('unklar', 'Wei\u00df ich noch nicht')),
                  'pv.w': (('plus', 'Als Plus: so lassen'), ('minus', 'Als Minus: umdrehen'))}
NORM_WAHL = True   # NORM_WAHL_V1 (EINRICHTUNG_V19): Netz aus Bezug + Einspeisung (paar), PV aus mehreren Wechselrichtern (summe) als normierung im Entwurf, ohne Helfer in HA. Rueckweg: sed -i 's/^NORM_WAHL = True/NORM_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
NORM_SUMME = ('pv.w', 'pv.heute_kwh', 'wp.strom_heizen_kwh')   # NORM_WAHL_V1: diese Rollen nehmen in der Einrichtung mehrere Entities (eine = wie bisher, mehrere = summe)
NORM_PAAR = ('netz.w',)   # NORM_WAHL_V1: diese Rolle darf aus zwei positiven Werten entstehen (plus - minus: Bezug - Einspeisung)
NORM_HINWEIS = {'pv.w': 'Mehrere Wechselrichter? W\u00e4hle alle, die Einrichtung z\u00e4hlt sie zusammen.',
                'pv.heute_kwh': 'Ein Gesamtz\u00e4hler geht auch, die Einrichtung macht daraus den Wert von heute. Mehrere Wechselrichter? W\u00e4hle alle, die Einrichtung z\u00e4hlt sie zusammen.',   # PV_KLAR_V1
                'wp.strom_heizen_kwh': 'Misst ein eigener Z\u00e4hler mit drei Phasen? W\u00e4hle alle drei, die Einrichtung z\u00e4hlt sie zusammen.',   # PHASEN_ZAEHLER_V1 (25.12.2026)
                'pv.prognose_heute_kwh': 'Keine Solar-Prognose in Home Assistant? Leer lassen \u2013 dann fragt die Einrichtung nach deinen Solarmodulen und die App rechnet sie selbst.',   # DACH_FRAGE_V1
                'netz.w': 'Hast du daf\u00fcr zwei getrennte Werte (Bezug und Einspeisung), lass das Feld leer: Danach fragen wir nach beiden.'}
AKKU_HALB = ('akku.lade_w', 'akku.entlade_w')   # AKKU_RICHTUNG_V1: beide aus einem Wert mit Vorzeichen
AKKU_DOPPELT = ('\u201e%s\u201c enth\u00e4lt schon, was der Hausakku abgibt. Zusammen mit Laden und Entladen z\u00e4hlt er doppelt, und der Verbrauch deines Hauses stimmt nicht. '
                'Nimm als PV-Leistung den Wert der Module (oft \u201ePV-Leistung\u201c oder \u201eDC\u201c)')
VERSION = 'EINRICHTUNG_V56'   # V56 (Paket 79, 02.01.2027): NIE_WASSER_V1, PREIS_BOERSE_RAT_V1. V55 (Paket 77, 01.01.2027): GRIFF_MINUS_V1, GRIFF_LADESTAND_V1, GRIFF_STEIL_V1, HK_EHRLICH_V1, WP_VORWAHL_V1, FROST_STROM_V1. V54 (Paket 76, 31.12.2026): FREMD_WORT_V1, NAME_STATT_KENNUNG_V1, ORT_STATUS_V1. V53 (Paket 75, 31.12.2026): PUFFER_BILD_V1, WOZU_V1, AKKU_PRUEF_V1. V52 (Paket 73, 31.12.2026): Hilfetext zum Nachladen (AUF_SONNE_WARTEN_V1). V51 (Paket 72, 31.12.2026): GRIFF_BESTAND_V1, HEBT_NICHT_V1, ZUSATZAKKU_FRAGT_V1. V50 (Paket 71, 30.12.2026): GRIFF_EINDEUTIG_V1, NACHLADEN_GRENZEN_V1. V49 (Paket 70, 30.12.2026): AKKU_LADEGRENZE_V1. V48 (Paket 67, 29.12.2026): HEIZPAUSE_V1. V47 (Paket 66, 28.12.2026): Heizkurve nachstellen. V46 (Paket 65, 27.12.2026): LADEWEG_V2, ein Heizkessel meldet, wohin er heizt. V45 (Paket 64, 27.12.2026): KESSEL_V1 (Holz-, Gas-, Oel-, Pelletkessel vollstaendig), Ladestand der Autos. V44 (Paket 63, 27.12.2026): Hybrid-Wechselrichter, Hinweise zu Flaechen, Felder leeren. V43 (Paket 62, 26.12.2026): Messwert je Modulflaeche. V42 (26.12.2026): PV_WR_V1 (Wechselrichter je Modulflaeche). V41 (Paket 55, 25.12.2026): BWWP_DA_V1 (Warmwasser-Waermepumpe klar abfragen), ANGABE_FEHLT_V1 (angenommene Zahlen bleiben offen). V40 (Paket 54, 25.12.2026): DACH_NAME_V1, verstaendlichere Fragen zur Waermepumpe. V39 (Paket 53, 25.12.2026): ANBIETER_HINWEIS_V1 (App des Stromanbieters als zweiter Schreiber), GRIFF_NIMMT_WW_V1, GRIFF_OHNE_SOLL_V1, GERAET_RUECKFALL_V1, DRUCK_LESEN_V1. V38 (Paket 52, 24.12.2026): ZUSATZ_GROESSE_V1 (die Groesse des Zusatzakkus ist eine Angabe). V37 (Paket 51, 24.12.2026): EVCC_AKKU_ALLEIN_V1 (Hausakku ueber evcc auch ohne Wallbox), ZIEL_BLEIBT_V1 (die Netzstrom-Regel aendert sich nie ungefragt). V36 (Paket 49, 24.12.2026): ZWEI_MARKEN_V1, HAUS_REGELN_V1 (alle Regeln auf einer Seite), NUR_ZEIGEN_V1 (ein neues Haus startet darin). V35 (Paket 48, 24.12.2026): WP_GEGENPROBE_V1 (die eingetragene Leistung der Waermepumpe wird gegen die Messung geprueft), LADEZIEL_VORLAUF_V1, ZWEI_WR_V1. V34 (Paket 46, 24.12.2026): griff_evcc erkennt evcc mitten im Namen; NETZLADEN_KANN_V1 (Laden aus dem Netz nur, wo der Stellweg es kann; ueber evcc seit EVCC_NETZLADEN_V1), Batteriespeicher am Hybrid-Wechselrichter, nie die eigenen Entities der App, SG_RELAIS_V1, EVCC_VORRANG_V1, WP_EVCC_V1. V33 (Paket 45, 23.12.2026): PREIS_ZEITEN_V1 (Tag- und Nachtpreis, zeitvariables Netzentgelt), EINSPEISE_FRAGE_V1, AKKU_MEHRERE_V1, HAUS_PROBE_V1, LISTE_NORM_V1, WP_LEISTUNG_V1. V32 (Paket 44, 23.12.2026): eigene Seite mit Zurueck und Weiter (BLAETTERN_V1), je Seite ein Thema. V31 (Paket 43, 22.12.2026): VERBRAUCH_FRAGE_V1 (der Jahresverbrauch der Heizung auf einer eigenen Seite), PREIS_PROGNOSE_V1 (Ziel nur unter Konfigurieren), Folgesaetze zum Heizstrom ohne Zaehler (WP_SCHAETZ_V1). V30 (22.12.2026, Funde zweier Zweitpruefer): PROGNOSE_GANZ_V1 (fehlt ein Dach gerade, wird es gesagt und nichts vorgewaehlt), PROGNOSE_DASH_V1 (die Prognose des Energie-Dashboards mit ihren Werten), PREIS_OFFEN_V1 (Endpreis und Mehrwertsteuer nur, wo sie sicher sind), GERAET_NAME_V1 (Name und Kennung eines Geraets ohne Platz). V29 (22.12.2026): PROGNOSE_WAHL_V1 -- woher die Solar-Prognose kommt (App, evcc oder ein eigener Sensor, gepr\u00fcft), statt sechs Feldern. V28 (22.12.2026): HAUSBILD_V1 -- die Fragen zum Haus aus basis/hausbild.py statt des Baums, Bild zur Best\u00e4tigung, nur Gezeigtes im Entwurf, mehr Angaben (ANGABEN_MEHR f\u00fcr Fachleute nur unter Konfigurieren), angabe_weich; AKKU_EVCC_V1 -- Laden und Entladen aus der einen Akku-Leistung von evcc; BOERSE_APP_V1 -- den B\u00f6rsenpreis holt die App. V27 (SCHALT_TEILE_V1, 22.12.2026): wer was schaltet einzeln unter Konfigurieren. V26 (FREMD_NAMEN_V1, 21.12.2026): evcc vor Hersteller-Zaehler vor Name (_rang, GENAU), Unpassendes ist keine Alternative, ein Zusatzakku nimmt dem Hausakku nichts weg. V25 (21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): KONFIG_VOLL_V1 -- konfig_weg/konfig_abgleich (jede Frage hat einen Schritt unter Konfigurieren), KONFIG_ZIELE.   # V24 (Paket 34, Zusammenfuehrung) = V23 WW_WIRKT_V1 + V23 HEIZ_WAHL_V1. V23 WW (WW_WIRKT_V1, 21.12.2026, Nutzer 21.12. 14:47): Warmwasser von der Heizung mit Holzkessel und Puffer -- der Kessel laedt zuerst das Warmwasser (speicher = warmwasser,puffer); Angabe Mindesttemperatur min_c, max_c auch fuer Holz. V23 HEIZ (21.12.2026, Nutzer an der Test-VM): HEIZ_WAHL_V1 -- die Heizung als Mehrfachwahl im Dialog (heiz_wert/heiz_wahl/heiz_gefunden), steuerbare Erzeuger oben, keine Vorwahl ohne Antwort; Warmwasser ohne Vorwahl von 'ohne Speicher'. V22 (21.12.2026, Generalprobe 4a an echtem HA): HK_FRAGE_V1 -- die Heizkurve fragt Werte nur nach Ja auf ihre Frage (Vorgabe ja nur mit gefundener Kurve); ABSCHLUSS_KURZ_V1 -- Abschluss ohne Paketnamen, WP-Ziele nur mit WP. V21 (21.12.2026, Echtfall zweiter Standort): PREIS_WAHL_V1 -- jede Entity mit Preisreihe fuer heute (preis_quelle.kandidaten) oben im Preisfeld, gewaehlt still normierung reihe preis, geprueft an der normierten Reihe (Boersenpreis weich); WAERME_ZUERST_V1 -- Heizung und Warmwasser oben auf Stufe 1. V20 (GRIFFE_EINRICHTUNG_V1, 21.12.2026, nach Paket 29): Hausakku und Waermepumpe ueber die Entities ihrer Integration -- wer stellt "ueber Home Assistant" (ha_profil) fuer hausakku und sg_ready (neue Frage adapter.sg_ready, Vorgabe eigen), je Griff Entity und Wert (griff_angebot/griff_frage/griff_befund), das Geraet am Ding des Platzes im Entwurf (griff_geraet); ohne ha_profil Entwurf gleich V19. V19 (Zusammenfuehrung): V16 PLAUSIBEL/NUR_PFLICHT/TEIL (bau/pflicht) + V18 NORM_EINRICHTUNG; NORM_WAHL_V1 Netz als Paar, PV als Summe in der Einrichtung; V18 (NORM_EINRICHTUNG_V1, 20.12.2026, doku BAU_2026-12-70): eine gewaehlte Entity mit umrechenbarer Einheit (kW fuer eine W-Rolle, Wh fuer kWh) wird nicht abgelehnt -- entwurf_bauen(zustaende=Z) traegt still eine normierung ein und die Rolle zeigt auf die Norm-Entity (normierung_bilden). V17 (WP_WW_V1, 20.12.2026): WP mit Puffer, die auch das Warmwasser macht, wird geplant (speicher = warmwasser,puffer), Angabe Solltemperatur. V16 (WW_SPEICHER_V1, 20.12.2026, Nutzer 20.12. 14:14-14:17): Heizstab im Puffer und Solar ins Warmwasser (nur oder zuerst) werden geplant -- baum_kennwerte setzt speicher, baum_luecken nur noch, was der Plan nicht kann; Angaben am Warmwasser (Liter, Personen, Solar-Hoechsttemperatur) nur, wenn ein Erzeuger es im Plan heizt. V15 (BAUM_V2, 20.12.2026): Stufe 1 fragt Heizung und Warmwasser als Wahl (Nutzer 20.12. 08:35, Pruefung ueber 25 Anlagentypen), Kinder unter mehreren Antworten (eltern_ok), Kennwert speicher=haus aus den Antworten (baum_kennwerte), Luecken im Klartext (baum_luecken), alte Antworten (antworten_neu), WP-Ziele nur mit WP (nur_mit). V14 (Q1, 11.12.2026, STELLEN_FRAGE_V1): ein Stellweg je Geraet fuer eine beliebige Entity (stellbar, stellen_normal, stellweg_bauen, entwurf_bauen stellen=, Abschluss); Referenzstandort: Entwurf gleich V13. V13 (S4 Teil A, 24.11.2026): Netzladen als eigene Frage, Frage nach dem zweiten Schreiber, nicht scharf im Entwurf und im Abschluss (Kopf); V12 (EW10 Teil a, 22.11.2026): wer stellt je Stellweg (steller, steller_angebot, STELLER_TEXT), evcc erkennen (evcc_erkannt, EVCC_HINWEIS), Angaben = die Kennwerte, die die Einrichtung fragt (ANGABEN, angaben), ohne_vorlage im Entwurf, abschluss_text; Referenzstandort: Entwurf gleich V11. V11 (Tag 11 T1, Katalog V19): Stellweg ohne Rolle (hausakku) -- Frage adapter.<name> mit Vorbelegung offen (kein Kandidat sagt etwas), sein Baustein haengt am Platz des Stellwegs und an der Antwort; er ist keine Faehigkeit des Baums. V10 (Nacht 10 N1, Texte fuer Laien): anzeige(), hinweis(), klartext() -- was die Oberflaeche zeigt, ohne Kennungen und Programmgruende; Rechnung und Entwurf gleich V9
ANGABEN_PFLICHT = (('netz', 'bezug_ct_kwh'), ('netz', 'einspeisung_ct_kwh'), ('netz', 'jahresverbrauch_kwh'), ('heizstab', 'p_kw'), ('hausakku', 'kap_kwh'), ('puffer', 'zapf_kwh_tag'),
                   ('puffer', 'volumen_l'), ('haus', 'heizwaerme_kwh_jahr'), ('haus', 'vorlauf_frost_c'), ('hausakku', 'lade_kw'))   # HAUSBILD_V1: die drei bewegen den Plan am meisten
ANGABEN_HART = (('netz', 'bezug_ct_kwh'), ('hausakku', 'kap_kwh'))   # NUR_PFLICHT_V1: leer geht nicht (den Preis kennt jeder von der Rechnung, die Groesse des Akkus steht im Datenblatt; ohne sie gibt es keinen Plan); die Verbrauchsangabe darf nach einem zweiten Weiter leer bleiben
ANGABE_EINHEIT = ('kWh', 'kW', 'Watt', 'Liter', 'Cent', 'Grad', '\u00b0C', 'Prozent', 'Stunden', 'Tage', 'm\u00b2', 'kW pro Grad')   # ANGABE_NAME_V1: so stehen Einheiten in den Texten des Katalogs
ANGABE_OHNE_ZUSATZ = (('haus', 'heizwaerme_kwh_jahr'),)   # der Grund der Frage sagt dasselbe schon
WERTE_EMPFOHLEN = ('auto.w',)   # LADEKABEL_V1 (V27, Verteiler V156): freiwillig, aber ohne ihn fehlt das Laden im Plan -- die Einrichtung fragt, wenn es keinen Vorschlag gibt (Zwischenzaehler am Ladekabel)
WW_SPEICHER_AN = ('wp', 'heizung', 'puffer')   # WW_VOM_PUFFER_V1 (EINRICHTUNG_V27, 22.12.2026): ein eigener Warmwasserspeicher an der Heizung -- darin kann zusaetzlich ein Heizstab stecken
WW_PUFFER_WARM = 'Warmwasser aus dem Pufferspeicher: l\u00e4dt die W\u00e4rmepumpe ihn auf weniger als 50 \u00b0C, wird das Warmwasser nicht 45 \u00b0C warm.'
WW_NUR_HOLZ = ('Du heizt mit W\u00e4rmepumpe und Holz. Kommt das Warmwasser direkt vom Kessel, erw\u00e4rmt die W\u00e4rmepumpe es nie: ohne Solarthermie oder Heizstab im Speicher brauchst du daf\u00fcr auch im Sommer Holz. '
               'Heizt der Pufferspeicher den Warmwasserspeicher? Dann w\u00e4hle \u201eVom Pufferspeicher\u201c. Stimmt es so, dr\u00fccke noch einmal auf den Knopf unten.')
DACH_PROGNOSE = ('pv.prognose_kurve', 'pv.prognose_heute_kwh', 'pv.prognose_heute_daecher_kwh', 'pv.prognose_rest_kwh', 'pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh')   # DACH_FRAGE_V1 (EINRICHTUNG_V27, 22.12.2026): traegt der Standort eine davon, gibt es eine Solar-Prognose -- sonst fragt die Einrichtung die Modulflaechen (Kennwerte dach<n>_* am Platz pv), aus denen die App sie rechnet (basis.pv_ersatz)
DACH_TEILE = ('kwp', 'neigung_grad', 'richtung_grad')   # je Flaeche; ohne kwp (oder 0) gibt es sie nicht
DACH_RICHTUNG = ((180, 'S\u00fcd'), (135, 'S\u00fcdost'), (90, 'Ost'), (225, 'S\u00fcdwest'), (270, 'West'), (45, 'Nordost'), (315, 'Nordwest'), (0, 'Nord'))   # Kompass, das Haeufige zuerst
DACH_VIEL_KWP = 60   # darueber einmal fragen: meist sind es Watt statt Kilowatt
DACH_NAME_MAX = 30   # DACH_NAME_V1 (25.12.2026, Nutzer 10:19): Zeichen im Namen einer Flaeche (Kennwert dach<n>_name, freiwillig, nur fuer die Anzeige)
DACH_LUECKE = 'Ohne Solar-Prognose und ohne Angaben zu deinen Modulen plant die App ohne Solarstrom. Nachtragen kannst du sie unter \u201eSolar-Prognose\u201c.'
BOERSE_FRAGE = True   # BOERSE_V1 (EINRICHTUNG_V27, 22.12.2026): traegt die Preis-Rolle eine Reihe in fremder Form (EPEX, Nord Pool, ENTSO-E, evcc ...), fragt die Einrichtung, ob das der Endpreis ist oder nur der Boersenpreis, und den Aufschlag dazu. Rueckweg: False (dann warnt wieder nur das Feld)
PREIS_ARTEN = (('ende', 'Den Endpreis: alles, was ich je kWh zahle'), ('boerse', 'Nur den B\u00f6rsenpreis: Netzentgelt, Steuern und Abgaben kommen dazu'))
PREIS_ENDE_AB_CT = 20.0   # PREIS_OFFEN_V1 (22.12.2026, Zweitpruefer): ab diesem Mittel bleibt es beim Endpreis, wenn die App heute so rechnet -- beim ersten Mal waehlt der Mensch (an dunklen Wintertagen liegt auch der Boersenpreis dar\u00fcber)
PREIS_GLAUBHAFT_CT = (10.0, 100.0)   # ausserhalb einmal nachfragen
MWST_VORGABE = 19   # nur in Deutschland (mwst_vor), sonst tr\u00e4gt der Mensch sie ein
PREIS_LUECKE = 'Zum B\u00f6rsenpreis fehlt der Aufschlag: Netzentgelt und Steuern fehlen im Plan. Nachtragen kannst du ihn unter \u201eSensor austauschen\u201c beim Strompreis.'
FELD_HART = ('fehlt', 'domain', 'einheit', 'keine_zahl', 'keine_reihe')   # PLAUSIBEL_V1: so ist der Wert sicher falsch -- das Feld nimmt ihn nicht
DOMAIN_TEXT = {'sensor': 'ein Messwert (Sensor)', 'binary_sensor': 'ein Ein/Aus-Melder', 'switch': 'ein Schalter', 'number': 'eine Zahl zum Einstellen', 'select': 'eine Auswahl', 'input_number': 'eine Zahl (Helfer)', 'input_select': 'eine Auswahl (Helfer)', 'input_boolean': 'ein Schalter (Helfer)', 'water_heater': 'ein Warmwasserbereiter', 'climate': 'ein Thermostat', 'device_tracker': 'ein Ortungs-Melder'}   # PLAUSIBEL_V1: die Domain fuer Laien
KLASSE_TEXT = {'power': 'Leistung', 'energy': 'Energie (Z\u00e4hler)', 'temperature': 'Temperatur', 'battery': 'Akkustand', 'monetary': 'Geldbetrag', 'duration': 'Dauer', 'voltage': 'Spannung', 'current': 'Strom'}   # PLAUSIBEL_V1: Geraeteklasse fuer Laien (Pruefer Laie 3)
_MODUL_WORT = re.compile(r'(?<![a-z])(?:dc|gleichstrom|mppt)(?![a-z])|(?<![a-z])strings?(?![a-z])(?![ _-]*(?:inverter|wechselrichter|wr(?![a-z])))')
_FREMD_WORT = (('nach der W\u00e4rmepumpe', r'w(?:\u00e4|ae)rmepumpe|heat ?pump|heizlast|verdichter|compressor|wp\b', ('wp.el_w',)),
               ('nach dem Auto', r'wallbox|ladepunkt|ladestation|ev ?charger|go ?echarger|easee', ('auto.w',)),
               ('nach der Solaranlage', r'pv\b|photovoltaik|solar\b|solaranlage|balkonkraftwerk', ('pv.w', 'pv.ac_w', 'akku.lade_w', 'akku.entlade_w')),
               ('nach dem Hausakku', r'hausakku|akku|batterie|battery', ('akku.lade_w', 'akku.entlade_w', 'pv.w', 'pv.ac_w')),
               ('nach einem Haushaltsger\u00e4t', r'waschmaschine|washing ?machine|washer|w(?:\u00e4|ae)schetrockner|trockner(?!raum)|dryer|geschirrsp(?:\u00fc|ue)ler|sp(?:\u00fc|ue)lmaschine|dishwasher|k(?:\u00fc|ue)hlschrank|fridge|'
                r'gefrier(?:schrank|truhe)|freezer|backofen|oven|fernseher|tv\b|sauna|lampen?\b', ()),
               ('nach dem Netz', r'netzbezug|netzleistung|netzeinspeis|hausanschluss|smart ?meter|grid ?(?:import|export|consumption)', ('netz.w',)))
_EIGEN_WORT = {'netz.w': r'netz|grid|bezug|einspeis|hausanschluss|haupt|import|export|main|saldo|utility|smart ?meter|power ?meter|zweirichtung|hausverbrauch|haus und|und haus|\bohne\b|inkl|\bmit\b',
               'pv.w': r'pv|photovoltaik|solar|wechselrichter|inverter|dach|modul|balkon|erzeug|produ|ertrag|hoymiles|string', 'pv.ac_w': r'pv|photovoltaik|solar|wechselrichter|inverter|\bac\b|balkon|erzeug|produ|ertrag|hoymiles',
               'wp.el_w': r'w(?:\u00e4|ae)rmepumpe|heat ?pump|\bwp|heiz|verdichter|compressor', 'akku.lade_w': r'akku|batter|speicher|powerwall|zendure|marstek|solix', 'akku.entlade_w': r'akku|batter|speicher|powerwall|zendure|marstek|solix'}
_STRING_WORT = re.compile(_MODUL_WORT.pattern.replace('dc|gleichstrom|', ''))
_AUSGANG_WORT = re.compile(r'(?<![a-z])(?:ac|ausgang|output|wirkleistung|active|grid|export)(?![a-z])|netz|einspeis|ausgangsleistung|batter|akku|speicher|storage')
FELD_WEICH = ('einspeisung', 'text_offen', 'kein_wert', 'klasse', 'bereich', 'ohne_einheit', 'boerse', 'keine_kurve', 'module', 'anders')   # bereich weich: ein Augenblickswert (Zweitpruefer K11)   # PLAUSIBEL_V1: verdaechtig -- einmal zeigen, ein zweites Weiter mit demselben Wert nimmt ihn
TEIL_NAMEN = {'pv': 'Photovoltaik (PV)', 'hausakku': 'Hausakku', 'zusatzakku': 'Zusatzakku', 'auto': 'Wallbox', 'heizung': 'Heizung',
              'warmwasser': 'Warmwasser', 'puffer': 'Pufferspeicher', 'heizstab': 'Heizstab im Warmwasser', 'solarthermie': 'Solarthermie',
              'nebengebaeude': 'Nebengeb\u00e4ude', 'geraete': 'Ger\u00e4te mit eigener Messung'}   # TEIL_V1 (Pruefer Laie 1): kurze Namen fuer das Menue; ohne Namen die Frage
SCHALT_NAMEN = {'sg_ready': 'Wie die W\u00e4rmepumpe geschaltet wird', 'heizkurve': 'Heizkurve der Heizung', 'hausakku': 'Wer den Hausakku steuert', 'auto': 'Wer die Wallbox steuert',
                'd2': 'Wer den Zusatzakku steuert', 'netzladen': 'Hausakku aus dem Netz laden', 'zweiter': 'Etwas anderes steuert mit (zum Beispiel ein Energiemanager)'}   # SCHALT_TEILE_V1: kurze Namen fuer das Menue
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
    ('warmwasser', None, 'Wie wird das Warmwasser erzeugt?', (('wp', ('warmwasser',), ()), ('heizung', ('warmwasser',), ()), ('strom', ('warmwasser', 'heizstab'), ()),
                                                                  ('bwwp', ('warmwasser',), ()), ('puffer', ('warmwasser',), ()), ('kombi', (), ()))),   # WW_SPEICHER_V1 (V16): kombi = im Puffer bereitet, kein eigener Speicher; WW_VOM_PUFFER_V1 (V27): puffer = eigener Boiler, den der Puffer laedt
    ('pv', None, 'Gibt es Photovoltaik (PV, auch Balkonkraftwerk)?', (('ja', ('pv',), ()),)),
    ('speicher', None, 'Gibt es einen Stromspeicher (Akku)?', (('ja', (), ()),)),
    ('auto', None, 'L\u00e4dt ein E-Auto zu Hause (Wallbox oder Ladekabel)?', (('ja', ('auto',), ()),)),
    ('geraete', None, 'Gibt es Ger\u00e4te mit eigener Leistungsmessung (z. B. Zwischenstecker)?', (('ja', (), ()),)),
    ('hausakku', ('speicher', 'ja'), 'Fest eingebauter Hausakku?', (('ja', ('hausakku',), ()),)),   # V13 NETZLADEN_FRAGE_V1: Netzladen ist die Frage frage.netzladen (FAEHIG_FRAGEN)
    ('zusatzakku', ('speicher', 'ja'), 'Zusatzakku f\u00fcr die Steckdose (Balkonspeicher, Powerstation)?', (('ja', ('zusatzakku',), ()), ('ja_pv', ('zusatzakku', 'pv_zusatzakku'), ()))),
    ('puffer', ('heizung', 'wp'), 'Pufferspeicher an der W\u00e4rmepumpe?', (('ja', ('puffer',), ()),)),
    ('heizstab', ('warmwasser', WW_SPEICHER_AN), 'Steckt im Warmwasserspeicher auch ein Heizstab?', (('ja', ('heizstab',), ()),)),
    ('solarthermie', ('heizung', ('wp', 'holz', 'wp_holz')), 'Solarthermie (Kollektoren f\u00fcr W\u00e4rme, nicht f\u00fcr Strom)?', (('puffer', ('solarthermie',), ()), ('ww', ('solarthermie',), ()), ('beides', ('solarthermie',), ()))),   # WW_SPEICHER_V1 (V16): ww traegt den Platz, beides neu
    ('nebengebaeude', ('heizung', ('wp', 'holz', 'wp_holz')), 'Heizt diese Heizung auch ein Nebengeb\u00e4ude?', (('ja', ('nebengebaeude',), ()),)),
)
ANTWORT = {'nein': 'Nein', 'ja': 'Ja', 'ja_pv': 'Ja, mit eigenen Solarmodulen am Akku', 'holz': 'Holzkessel', 'solar': 'Solarthermie',
           'holz_solar': 'Holzkessel und Solarthermie'}   # EINRICHTUNG_V4: Text je Antwort im Dialog
ANTWORT_KNOTEN = {   # BAUM_V2: Text einer Antwort an genau diesem Knoten (vor ANTWORT)
    ('heizung', 'nein'): 'Anders (Gas, \u00d6l, Fernw\u00e4rme, Strom direkt)', ('heizung', 'wp'): 'W\u00e4rmepumpe',
    ('heizung', 'holz'): 'Holz (Kessel mit Puffer)', ('heizung', 'wp_holz'): 'W\u00e4rmepumpe und Holz (mit Puffer)',
    ('heizung', 'strom'): 'Heizstab im Pufferspeicher',
    ('warmwasser', 'nein'): 'Ohne Speicher (Durchlauferhitzer, Kombitherme)', ('warmwasser', 'wp'): 'Von der W\u00e4rmepumpe, mit Speicher',
    ('warmwasser', 'heizung'): 'Direkt vom Kessel (Holz, Gas, \u00d6l) oder von der Fernw\u00e4rme, mit Speicher', ('warmwasser', 'strom'): 'Nur mit Strom (Elektroboiler, Heizstab)',
    ('warmwasser', 'bwwp'): 'Eigene Warmwasser-W\u00e4rmepumpe (auf der Ger\u00e4te-Seite)',
    ('warmwasser', 'puffer'): 'Vom Pufferspeicher, mit eigenem Warmwasserspeicher (Boiler)',
    ('warmwasser', 'kombi'): 'Im Pufferspeicher (Kombispeicher oder Frischwasserstation, kein eigener Warmwasserspeicher)',
    ('solarthermie', 'puffer'): 'Ja, nur in den Pufferspeicher', ('solarthermie', 'ww'): 'Ja, nur ins Warmwasser', ('solarthermie', 'beides'): 'Ja, erst ins Warmwasser, dann in den Pufferspeicher'}
ZIEL_NUR_MIT = {'netz_fuer_wp': ('waermepumpe',), 'wp_quelle': ('waermepumpe',), 'optimierung': ('pv', 'pv_zusatzakku', 'hausakku', 'zusatzakku'), 'akku_laden': ('hausakku',), 'akku_zellart': ('hausakku',)}   # BAUM_V2: diese Ziele fragt der Dialog nur mit einem dieser Plaetze (Stufe 2); sonst gilt still die Vorgabe des Katalogs
ZIEL_NUR_KONFIG = ('preis_prognose', 'akku_laden', 'akku_zellart', 'heizkurve_selbst')   # PREIS_PROGNOSE_V1 (22.12.2026): dieses Ziel steht nur unter Konfigurieren; die Einrichtung fragt nicht danach, der Entwurf nennt es nur, wenn es von der Vorgabe abweicht
ZIEL_OHNE_VORBELEGUNG = ('wp_quelle',)   # BAUM_V2: hier waehlt der Mensch (Luft ist haeufiger als Sole; die Vorgabe des Katalogs bleibt nur der Wert ohne Wahl)
BAUM_HINWEIS = {   # BAUM_V2: ein Satz unter der Frage (knapp, ohne Rueckfrage)
    'pv': 'Ohne Solarthermie; Module direkt am Zusatzakku gibst du beim Akku an.',
    'auto': 'Auch an der Steckdose, wenn ein Zwischenz\u00e4hler das Laden misst.',
    'heizung': 'Gas, \u00d6l, Fernw\u00e4rme: \u201eAnders\u201c \u2013 dann kommt keine Frage zum Heizkreis. Warmwasser und Ger\u00e4te steuert die App trotzdem.',   # WAERME_ZUERST_V1
    'warmwasser': 'Speicher hei\u00dft: ein Warmwasserspeicher (Boiler).',
    'puffer': 'Nicht der Warmwasserspeicher (Boiler). Beim Kombispeicher: Ja.',
    'geraete': 'Auch eine Warmwasser-W\u00e4rmepumpe.'}
GERAETE_KNOTEN = 'geraete'   # EINRICHTUNG_V4: unter Ja die Plaetze der Art verbraucher und jedes weitere gemessene Geraet (Mehrfachwahl, nicht einzeln gefragt)
IMMER = ('netz',)            # EINRICHTUNG_V4: ohne Frage, nur Werte (dazu jeder Platz der Art umgebung, sobald er einen Wert hat)
WERTE = (('strom', ('netz', 'pv')), ('speicher', ('hausakku', 'zusatzakku', 'pv_zusatzakku')), ('auto', ('auto',)),
         ('waerme_waermepumpe', ('waermepumpe',)),
         ('waerme_puffer', ('puffer',)),
         ('waerme_warmwasser', ('warmwasser',)),
         ('waerme_heizstab', ('heizstab',)),
         ('waerme_holzkessel', ('holzkessel',)),
         ('waerme_heizkessel', ('heizkessel',)),   # KESSEL_V1: Gas, \u00d6l, Pellets, Fernw\u00e4rme -- Art umgebung (der Plan rechnet sie nicht), aber mit eigener Seite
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
    (r'mehrere Geraete kommen in Frage', 'mehrere Ger\u00e4te kommen in Frage \u2013 bitte w\u00e4hlen, welches gemeint ist'),   # NUR_EIN_GERAET_V1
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
    (r'Angabe: ohne Rolle fuer den Preis', 'der Arbeitspreis von deiner Stromrechnung, mit Steuern'),   # EINRICHTUNG_V12: die Gruende der Angaben
    (r'Angabe: Preis im Mittel', 'mit Steuern, wie auf der Stromrechnung. G\u00fcnstige Nachtstunden kann die App bei diesem Vertrag noch nicht einplanen'),   # ZWEI_PREISE_V1
    (r'Angabe: Einspeisung', 'steht auf der Abrechnung deines Netzbetreibers. Bekommst du nichts, trage 0 ein'),   # EINSPEISUNG_V1
    (r'Angabe: kein eigener Wert in Home Assistant', 'gilt, weil es daf\u00fcr in Home Assistant keinen eigenen Wert gibt'),
    (r'Angabe: mittlere Last', 'nur f\u00fcr den Anfang, statt des Verbrauchs im Jahr \u2013 eine der beiden Angaben gen\u00fcgt'),
    (r'Angabe: Verbrauch im Jahr', 'was Licht, K\u00fcche und die \u00fcbrigen Ger\u00e4te brauchen, egal ob der Strom aus dem Netz oder von der eigenen PV kommt. Strom f\u00fcr Heizung und Auto rechnet die App selbst dazu. Ungef\u00e4hr reicht: zwei Personen 2500, vier Personen 4000 kWh. Danach z\u00e4hlt, was die App misst'),
    (r'Angabe: ohne Puffer', 'wird gebraucht, weil die W\u00e4rmepumpe ohne Pufferspeicher heizt'),
    (r'Angabe: Warmwasser im Plan', 'damit der Plan wei\u00df, wie viel W\u00e4rme ins Warmwasser passt und wie viel ihr braucht'),   # WW_SPEICHER_V1 (V16)
    (r'Angabe: Akku im Plan', 'steht im Datenblatt oder in der App des Herstellers: der nutzbare Inhalt, mehrere Batterien zusammengez\u00e4hlt'),   # AKKU_GROESSE_V1 (V27)
    (r'Angabe: Pufferspeicher im Plan', 'steht auf dem Typenschild; bei mehreren zusammenz\u00e4hlen'),   # HAUSBILD_V1
    (r'Angabe: Pufferspeicher am hei\u00dfesten', 'so hei\u00df darf das Wasser darin h\u00f6chstens werden'),
    (r'Angabe: Heizen im Plan', 'ohne Warmwasser. Grob: 1 m\u00b3 Gas oder 1 Liter Heiz\u00f6l sind 10 kWh, 1 Raummeter Holz 1500 kWh, 1 kWh Strom der W\u00e4rmepumpe 3 bis 4 kWh W\u00e4rme'),
    (r'Angabe: Heizen f\u00fcr Fachleute', 'nur, wenn du ihn kennst; er geht vor der W\u00e4rme im Jahr'),
    (r'Angabe: W\u00e4rmepumpe im Betrieb', 'so viel Strom zieht sie im normalen Betrieb, nicht die Zahl vom Typenschild'),
    (r'Angabe: W\u00e4rmepumpe l\u00e4dt den Pufferspeicher', 'bis zu dieser Temperatur l\u00e4dt sie ihn im Alltag'),
    (r'Angabe: Leistung des Akkus', 'steht im Datenblatt des Akkus oder des Wechselrichters; der kleinere Wert z\u00e4hlt'),
    (r'Angabe: W\u00e4rmepumpe Leistungszahl', 'steht als Leistungszahl, COP oder Jahresarbeitszahl in den Unterlagen'),
    (r'Angabe: Solarw\u00e4rme erst in den Warmwasserspeicher', 'weil die Solarthermie bei dir Warmwasserspeicher und Pufferspeicher heizt'),
    (r'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'damit sch\u00e4tzt die App genauer, wie viel W\u00e4rme darin ist'),   # PUFFER_BILD_V1
    (r'Angabe: Holz nachlegen', 'so oft legt ihr h\u00f6chstens nach'),
    (r'Angabe: Zusatzakku im Plan', 'steht im Datenblatt; hat er Zusatzbatterien, alle zusammen'),
    (r'Angabe: Wunschtemperatur', 'darauf richtet sich der Plan f\u00fcrs Heizen'),   # HAUS_REGELN_V1
    (r'Angabe: Wunschtemperatur als Sch\u00e4tzung', 'damit sch\u00e4tzt die App, wie viel W\u00e4rme dein Haus braucht, bis sie es gemessen hat'),
    (r'Angabe: Wunschtemperatur neben dem Verbrauch', 'das bewegt bei dir kaum noch etwas: In deinem Verbrauch im Jahr steckt die Raumtemperatur schon'),
    (r'Angabe: untere Grenze ohne Warten', 'das bewegt bei dir kaum etwas: Auf Sonne wartet das Haus nur mit Holz und ohne Netzstrom f\u00fcr die W\u00e4rmepumpe'),
    (r'Angabe: Warmwasser der W\u00e4rmepumpe', 'danach richtet sich, wann die App nachheizt. Der Plan verlangt nie mehr, als die W\u00e4rmepumpe im Speicher schafft'),
    (r'Angabe: untere Grenze', 'so weit darf es abk\u00fchlen, w\u00e4hrend der Plan auf Sonne wartet'),
    (r'Angabe: W\u00e4rmepumpe am St\u00fcck', 'viele kurze L\u00e4ufe verschlei\u00dfen sie'),
    (r'Angabe: Pause der W\u00e4rmepumpe', 'steht oft in ihrer Anleitung'),
    (r'Angabe: Heizgrenze', 'an w\u00e4rmeren Tagen bleibt die Heizung aus'),
    (r'Angabe: kleinste Leistung der W\u00e4rmepumpe', 'z\u00e4hlt nur, wenn die App ihre Leistung vorgibt'),
    (r'Angabe: Einspeisung begrenzt', 'nur n\u00f6tig, wenn deine Anlage nicht alles einspeisen darf'),   # EINSPEISE_FRAGE_V1
    (r'Angabe: Einspeisung ohne Verg\u00fctung', 'dann l\u00e4dt der Akku lieber in diesen Stunden'),
    (r'Angabe: Zusatzakku nachladen$', 'daf\u00fcr braucht es einen Zwischenstecker vor seinem Netzeingang (Ger\u00e4t Ladeschalter). Nachgeladen wird in g\u00fcnstigen Stunden oder mit \u00fcbriger Sonne, auch etwas fr\u00fcher, wenn der Strom da billiger ist. L\u00e4dt ihn vorher die eigene Sonne, wartet die App darauf, solange er \u00fcber der Grenze f\u00fcr sofort bleibt. Steuert die App die Abgabe des Akkus, gibt er darunter nichts mehr ab. 0 hei\u00dft: nie nachladen. Eine Preisgrenze f\u00fcrs Nachladen geht vor'),   # NACHLADEN_GRENZEN_V1
    (r'Angabe: Zusatzakku sofort nachladen', 'dar\u00fcber wartet die App auf g\u00fcnstige Stunden. Verliert er im Stillstand viel oder ist seine Entladegrenze am Ger\u00e4t h\u00f6her eingestellt, l\u00e4dt sie von selbst schon fr\u00fcher sofort'),
    (r'Angabe: Zusatzakku nachladen bis', 'dann h\u00f6rt sie auf und wartet, bis er wieder leerer ist. Daf\u00fcr nimmt sie die g\u00fcnstigsten der n\u00e4chsten 24 Stunden. Ist die Ladegrenze am Ger\u00e4t niedriger, gilt die. Je h\u00f6her, desto mehr Netzstrom flie\u00dft durch ihn; nach der n\u00e4chsten Sonne gibt er auch davon ab'),
    (r'Angabe: Verluste des Akkus', 'was vom Geladenen wieder herauskommt'),
    (r'Angabe: Ladegrenze des Akkus', 'so voll l\u00e4dt er h\u00f6chstens, wenn das am Akku oder am Wechselrichter so eingestellt ist'),   # AKKU_LADEGRENZE_V1
    (r'Angabe: Vorlauf bei Frost', 'damit der Plan wei\u00df, ab wann der Pufferspeicher zu k\u00fchl zum Heizen ist'),
    (r'Angabe: Solarw\u00e4rme im Plan', 'damit der Plan wei\u00df, wie viel W\u00e4rme vom Dach kommt'),
    (r'Angabe: Leistung des Holzkessels', 'mit den Volllaststunden rechnet die App daraus die W\u00e4rme'),
    (r'Angabe: Leistung des Heizkessels', 'ohne Z\u00e4hler rechnet die App aus Betriebsstunden und Leistung den Verbrauch'),
    (r'Angabe: Energie im Gas', 'damit rechnet die App deinen Gasz\u00e4hler in kWh um'),
    (r'Angabe: Preis f\u00fcrs Heizen', 'damit zeigt die App, was das Heizen kostet'),
    (r'Angabe: Holz im Plan', 'damit der Plan wei\u00df, was ein voller Ofen bringt'),
    (r'Angabe: Solar-Prognose', 'damit die Prognose nie mehr verspricht, als der Wechselrichter abgeben kann'),   # DACH_FRAGE_V1
    (r'Stellweg: gebraucht', 'ohne diesen Wert stellt die App hier nichts'),   # STELLER_BRAUCHT_V1
    (r'Bisher: (\S+)', 'bisher \u201e{0}\u201c, den gibt es in Home Assistant gerade nicht'),   # TEIL_STAND_V1
    (r'Laden zaehlt', 'ohne diesen Wert fehlt das Laden im Plan'),   # LADEKABEL_V1
    (r'Strom zaehlt', 'ohne diesen Wert z\u00e4hlt ihr Strom zum Haushalt'),   # WP_STROM_V1
    (r'Ueberschuss zaehlt', 'ohne diesen Wert bleibt aus, was nur mit PV-\u00dcberschuss laufen soll'),   # ZUSATZAKKU_FRAGT_V1
    (r'Wert: heute ohne', 'heute nicht eingetragen'),   # FELD_LEER_V1
    (r'Ausgang: heute ohne', 'heute nicht eingetragen. Leer lassen, wenn der Hausakku einen eigenen Wechselrichter hat'),   # AKKU_RICHTUNG_V1
    (r'Angabe: Heizstab im Plan', 'steht auf dem Typenschild'),   # HEIZSTAB_PUFFER_V1 (V27)
    (r'Angabe: Solar oder Holz ins Warmwasser', 'damit der Plan wei\u00df, wie hei\u00df Solar oder Holz das Warmwasser machen d\u00fcrfen'),
    (r'Stellen: nie vorgewaehlt', 'nichts vorgew\u00e4hlt \u2013 du entscheidest, ob die App hier etwas stellt'),   # EINRICHTUNG_V14 STELLEN_FRAGE_V1
)
HINWEIS_SONST = 'bitte pr\u00fcfen'   # EINRICHTUNG_V10: ein Grund ohne Muster wird nie roh gezeigt (das Gate verlangt 0 davon am Referenzstandort und den 17 Standorten) [BEREINIGT_V1]
ERSATZ_STILL = ('haus.mittel_c', 'wp.puffer_c')   # ERSATZ_DA_V1 (22.12.2026, Klickprobe): fuer diese Pflicht-Werte rechnet der Plan ganz mit dem Ersatz -- ist er da, fragt die Einrichtung nicht
FELD_NUR_MIT = {'wp.puffer_c': 'puffer', 'wp.puffer_soll_c': 'puffer', 'heizraum.c': 'holzkessel'}   # FELDER_KNAPP_V1: Wert -> Teil des Hauses, ohne das er hier nichts misst
ANNAHME_VOR = 'annahme.'   # ANNAHME_MERKEN_V1: Antwort annahme.<platz>.<kennwert> = Zahl, die niemand angegeben hat
ANNAHME_WERTE = tuple(sorted(ANGABEN_ANNAHME)) + (('hausakku', 'lade_kw'), ('hausakku', 'entlade_kw'), ('puffer', 'volumen_l'), ('puffer', 'zapf_kwh_tag'), ('heizstab', 'p_kw'))   # was die Einrichtung ohne Angabe einsetzt
HEIZ_EINHEITEN = (('wp', ('wp_strom_kwh',)), ('holz', ('hartholz_rm', 'weichholz_rm')), ('pellet', ('pellets_kg',)), ('gas', ('gas_kwh', 'gas_m3', 'oel_l', 'fluessiggas_l')), ('fern', ('fernwaerme_kwh',)))   # verbrauch_lage: Heizung -> Einheiten ihrer Rechnung (basis.heizverbrauch)
STELLWEG_KURZ = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel des Hausakkus', 'd2': 'Zusatzakku', 'auto': 'Wallbox', 'sg_ready': 'W\u00e4rmepumpe', 'heizkurve': 'Heizkurve', 'heizkurve_ng': 'Heizkurve im Nebengeb\u00e4ude',
                 'evcc_rahmen': 'Autoladen abstimmen'}   # ABSCHLUSS_KNAPP_V1: so heisst ein Stellweg im Abschluss des Dialogs
EIGEN_BRAUCHT = {'hausakku': 'regler.gen24_soc_min_ziel', 'd2': 'regler.d2_reserve_pct'}   # EIGEN_HIER_V1 (22.12.2026, Klickprobe Haus 1): der eigene Weg dieser Stellwege haengt am Programm des ersten Standorts; ohne dessen Helfer in Home Assistant stellt er nichts -- dann steht er nicht zur Wahl
EIGEN_TEXT = {'hausakku': 'Die App, direkt am Wechselrichter'}
HINWEIS_OFFEN = 'kein Vorschlag passt sicher \u2013 bitte w\u00e4hlen'
HINWEIS_KNAPP = 'ein anderer Wert passt fast genauso gut \u2013 bitte vergleichen'
HINWEIS_STUMM = ('Pflicht', r'Liste(?: \(Mehrfachwahl\))?', 'Stellglied')   # HILFE_KURZ_V1: steht schon am Feld -- "(Pflicht)", das Pluszeichen, der Name
HINWEIS_LEER = ('Stellweg: gebraucht', 'Laden zaehlt', 'Strom zaehlt', 'Ueberschuss zaehlt', 'keine Vorbelegung', 'Ausgang: heute ohne', 'Wert: heute ohne')   # nur an einem leeren Feld wahr
HINWEIS_SUCHE = ('Gleichstand', 'Abstand klein', 'Geraet nicht eindeutig', 'kein Kandidat im Geraet', 'Gleichstand im Geraet', 'Geraet und Gesamtliste uneins', 'kein passender Name')   # wie die Suche ausging: ein Satz statt vier
STELLER_TEXT = {'eigen': 'Die App', 'evcc': 'evcc', 'niemand': 'Niemand, nur messen'}   # EINRICHTUNG_V12: der Text je Steller im Dialog -- die eine Stelle; ein Steller des Katalogs ohne Text hier wird nie angeboten (nie roh gezeigt): ha_profil bekommt seine Zeile, sobald es fuer den Stellweg ein Geraeteteil gibt
EVCC_HINWEIS = 'An diesem Standort arbeitet evcc. evcc nimmt Einstellungen ohne Anmeldung an: jeder im Heimnetz kann dort schreiben \u2013 in evcc ein Passwort setzen.'   # EINRICHTUNG_V12: Abschluss und Bericht, wenn evcc erkannt ist -- kein Befund
ANBIETER_HINWEIS = 'Steuert die App deines Stromanbieters den Hausakku oder das Auto mit, stell das dort ab, damit nie zwei gleichzeitig schalten.'   # ANBIETER_HINWEIS_V1: nur bei dynamischem Tarif und Hausakku
ANGABEN_SEITE = 'tarif'   # EINRICHTUNG_V12: die Seite der Angaben am Platz netz (feste Schritt-ID, nach den Werten und der Steuerung: erst dort steht fest, ob eine Preis-Rolle zugeordnet ist)
ANGABEN = (   # EINRICHTUNG_V12 (EW10 Teil a): die Kennwerte, die die Einrichtung fragt, je mit der Bedingung, unter der ihr Leser sie liest (sonst keine Frage) -- (Platz, Kennwert, Art, Argument, Grund der Frage, was ohne den Wert gilt, Gruppe). Art ohne_rolle: keine Rolle des Platzes mit ersatz_kennwert = dieser Kennwert ist zugeordnet (Verteiler PREIS_FEST_V1, zeitreihe PREIS_FEST_ZR_V1); fehlt: die feste Entity des Katalog-Schluessels kennt Home Assistant nicht (Einspeisung: Helfer fehlt, PREIS_FEST_V1; Verbrauch: die 48-h-Reihe der Steuerung gab es hier noch nie = neuer Standort, KALTSTART_ZR_V1; Untergrenze: die Floor-Vorlage fehlt, FLOOR_KENNWERT_V1); direkt: Ding am ersten Platz, keins am zweiten, eins an einem der dritten (Paar Waermepumpe ohne Puffer, DIREKT_PAAR_V1 und WF_OHNE_PUFFER_V1). Gruppe: von den Angaben einer Gruppe gilt eine (zeitreihe: grundlast_w vor jahresverbrauch_kwh). Bereich, Einheit und Text kommen aus plaetze.<platz>.kennwerte des Katalogs; ein Kennwert, den der Katalog dort nicht kennt, wird nicht gefragt. Nicht gefragt: min_lauf_min/min_pause_min (der Verteiler verlangt ein Vielfaches von 15, das der Katalog-Bereich nicht sagt)
    ('netz', 'bezug_ct_kwh', 'ohne_rolle', None, 'Angabe: ohne Rolle fuer den Preis', 'ohne dynamischen Strompreis und ohne diesen Preis kann die App nicht planen', None),
    ('netz', 'einspeisung_ct_kwh', 'fehlt', 'regler.einspeiseverguetung', 'Angabe: Einspeisung', 'ohne Angabe rechnet die App mit 10,5 Cent', None),
    ('netz', 'grundlast_w', 'fehlt', 'aus.zeitreihe_plan_48h', 'Angabe: mittlere Last', 'ohne Angaben zum Verbrauch plant die App erst, wenn Home Assistant einige Tage aufgezeichnet hat', 'verbrauch'),
    ('netz', 'jahresverbrauch_kwh', 'fehlt', 'aus.zeitreihe_plan_48h', 'Angabe: Verbrauch im Jahr', 'ohne Angaben zum Verbrauch plant die App erst, wenn Home Assistant einige Tage aufgezeichnet hat', 'verbrauch'),
    ('hausakku', 'kap_kwh', 'fehlt', 'regler.byd_kapazitaet_nutzbar', 'Angabe: Akku im Plan', 'ohne diese Gr\u00f6\u00dfe kann die App nicht planen', None),   # AKKU_GROESSE_V1 (V27, Verteiler V156): eine Vorgabe gibt es nicht, der Plan bliebe leer
    ('hausakku', 'floor_pct', 'fehlt', 'akku.floor_effektiv', 'Angabe: kein eigener Wert in Home Assistant', 'ohne Angabe bleiben {floor} Prozent im Hausakku', None),
    ('waermepumpe', 'cop', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe rechnet die App mit 3,4 (Erdreich: 4,3)', None),   # Verteiler V156
    ('waermepumpe', 'aufnahme_kw', 'direkt', ('waermepumpe', 'puffer', ('haus', 'warmwasser')), 'Angabe: ohne Puffer', 'ohne Angabe gibt die App der W\u00e4rmepumpe keinen zus\u00e4tzlichen eigenen Strom frei', None),
    ('haus', 'verlust_kw_k', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe rechnet die App mit einem \u00fcblichen Haus (rund 21 000 kWh Heizw\u00e4rme im Jahr)', None),
    ('haus', 'raum_max_c', 'direkt', ('waermepumpe', 'puffer', ('haus',)), 'Angabe: ohne Puffer', 'ohne Angabe wird das Haus nicht mit eigenem Strom w\u00e4rmer geheizt', None),
    ('warmwasser', 'ww_max_c', 'direkt', ('waermepumpe', 'puffer', ('warmwasser',)), 'Angabe: ohne Puffer', 'ohne Angabe wird das Warmwasser nicht mit eigenem Strom w\u00e4rmer geheizt', None),
    ('warmwasser', 'volumen_l', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe rechnet die App mit etwa 500 Litern, am Pufferspeicher mit 300', None),   # WW_SPEICHER_V1 (V16): nur wenn ein Erzeuger das Warmwasser im Plan heizt
    ('warmwasser', 'personen', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe rechnet die App mit 6 kWh Warmwasser am Tag (etwa 3 bis 4 Personen)', None),
    ('puffer', 'zapf_kwh_tag', 'kombi', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe rechnet die App mit 6 kWh Warmwasser am Tag (etwa 3 bis 4 Personen)', None),
    ('warmwasser', 'soll_c', 'ww_wp', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe nimmt der Plan 52 \u00b0C an', None),   # WP_WW_V1 (V17)
    ('warmwasser', 'max_c', 'ww_solar', None, 'Angabe: Solar oder Holz ins Warmwasser', 'ohne Angabe rechnet der Plan mit h\u00f6chstens 60 \u00b0C durch die Sonne und 70 \u00b0C durch Holz', None),
    ('warmwasser', 'min_c', 'ww', None, 'Angabe: Warmwasser im Plan', 'ohne Angabe gilt Warmwasser unter 45 \u00b0C als zu kalt', None),   # WW_WIRKT_V1 (V18)
    ('pv', 'pv_wr_kw', 'dach', None, 'Angabe: Solar-Prognose', 'ohne Angabe rechnet die Prognose ohne eine Grenze durch den Wechselrichter', None),   # DACH_FRAGE_V1
    ('puffer', 'volumen_l', 'hb', 'puffer', 'Angabe: Pufferspeicher im Plan', 'ohne Angabe rechnet die App mit 500 Litern', None),   # HAUSBILD_V1, bis zum Heizstab: nur mit den Fragen des Hausbilds
    ('puffer', 'max_c', 'hb', 'puffer', 'Angabe: Pufferspeicher am hei\u00dfesten', 'ohne Angabe wird er h\u00f6chstens 80 \u00b0C warm geplant', None),
    ('puffer', 'hoehe_oben_pct', 'zusatz', 'puffer.oben_c', 'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'ohne Angabe rechnet die App mit 83 Prozent, von unten gez\u00e4hlt', None),   # PUFFER_BILD_V1, bis unten: ANGABEN_MEHR; nur zu einem F\u00fchler, den es gibt
    ('puffer', 'hoehe_oben_mitte_pct', 'zusatz', 'puffer.oben_mitte_c', 'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'ohne Angabe rechnet die App mit 67 Prozent, von unten gez\u00e4hlt', None),
    ('puffer', 'hoehe_mitte_pct', 'zusatz', 'puffer.mitte_c', 'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'ohne Angabe rechnet die App mit 50 Prozent, von unten gez\u00e4hlt', None),
    ('puffer', 'hoehe_mitte_unten_pct', 'zusatz', 'puffer.mitte_unten_c', 'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'ohne Angabe rechnet die App mit 33 Prozent, von unten gez\u00e4hlt', None),
    ('puffer', 'hoehe_unten_pct', 'zusatz', 'puffer.unten_c', 'Angabe: H\u00f6he des F\u00fchlers am Pufferspeicher', 'ohne Angabe rechnet die App mit 17 Prozent, von unten gez\u00e4hlt', None),
    ('haus', 'heizwaerme_kwh_jahr', 'hb', 'haus', 'Angabe: Heizen im Plan', 'ohne Angabe rechnet die App mit rund 21 000 kWh im Jahr', None),
    ('haus', 'vorlauf_frost_c', 'hb', 'puffer_haus', 'Angabe: Vorlauf bei Frost', 'ohne Angabe rechnet die App mit 45 \u00b0C bei Frost', None),   # VORLAUF_V1 (Verteiler V157): gibt es erst, wenn der Katalog den Kennwert kennt
    ('waermepumpe', 'ziel_c', 'hb', 'wp_puffer', 'Angabe: W\u00e4rmepumpe l\u00e4dt den Pufferspeicher', 'ohne Angabe rechnet der Plan mit 50 \u00b0C, braucht das Haus bei Frost Heizungswasser \u00fcber 45 \u00b0C, mit mehr, h\u00f6chstens mit 60 \u00b0C', None),
    ('hausakku', 'lade_kw', 'hb', 'hausakku', 'Angabe: Leistung des Akkus', 'ohne Angabe rechnet die App mit der halben Gr\u00f6\u00dfe (bei 10 kWh also 5 kW)', None),
    ('hausakku', 'entlade_kw', 'hb', 'hausakku', 'Angabe: Leistung des Akkus', 'ohne Angabe gilt dieselbe Leistung wie beim Laden', None),
    ('zusatzakku', 'kap_kwh', 'zusatz', 'd2.soc', 'Angabe: Zusatzakku im Plan', 'ohne Angabe rechnet die App mit 1 kWh', None),   # ZUSATZ_GROESSE_V1 (Katalog V63)
    ('solarthermie', 'flaeche_m2', 'hb', 'solarthermie', 'Angabe: Solarw\u00e4rme im Plan', 'ohne Angabe rechnet die App mit 10 Quadratmetern', None),
    ('solarthermie', 'neigung_grad', 'hb', 'solarthermie', 'Angabe: Solarw\u00e4rme im Plan', 'ohne Angabe rechnet die App mit 45 Grad', None),
    ('solarthermie', 'richtung_grad', 'hb', 'solarthermie', 'Angabe: Solarw\u00e4rme im Plan', 'ohne Angabe rechnet die App mit S\u00fcden', None),
    ('holzkessel', 'leistung_kw', 'hb', 'holzkessel', 'Angabe: Leistung des Holzkessels', 'ohne Angabe zeigt die App nicht, wie viel W\u00e4rme das Holz bringt', None),   # KESSEL_V1: der Plan liest sie nicht
    ('heizkessel', 'leistung_kw', 'kessel', None, 'Angabe: Leistung des Heizkessels', 'ohne Angabe zeigt die App nur die Stunden', None),   # KESSEL_V1: nur f\u00fcr das Fenster, der Plan liest sie nicht
    ('heizkessel', 'kwh_je_m3', 'kessel', 'heizkessel.verbrauch_m3', 'Angabe: Energie im Gas', 'ohne Angabe rechnet die App mit 10 kWh', None),
    ('heizkessel', 'preis_ct_kwh', 'kessel', None, 'Angabe: Preis f\u00fcrs Heizen', 'ohne Angabe zeigt die App den Verbrauch ohne Kosten', None),
    ('holzkessel', 'ladung_kwh', 'hb', 'holzkessel', 'Angabe: Holz im Plan', 'ohne Angabe bringt eine F\u00fcllung im Plan 76 kWh', None),
    ('holzkessel', 'brenn_h', 'hb', 'holzkessel', 'Angabe: Holz im Plan', 'ohne Angabe brennt eine F\u00fcllung im Plan 6 Stunden, bis die App es an drei Feuern gemessen hat (daf\u00fcr die W\u00e4rme je F\u00fcllung angeben)', None),
    ('holzkessel', 'ladung_max', 'hb', 'holzkessel', 'Angabe: Holz nachlegen', 'ohne Angabe plant die App h\u00f6chstens 3 F\u00fcllungen in 48 Stunden (Pufferspeicher unter 1500 Litern: 6)', None),   # HAUSBILD_V1, bis wirkungsgrad_pct: ANGABEN_MEHR
    ('solarthermie', 'ww_bis_c', 'hb', 'solar_beide', 'Angabe: Solarw\u00e4rme erst in den Warmwasserspeicher', 'ohne Angabe bis zur H\u00f6chsttemperatur des Warmwassers', None),
    ('haus', 'heizgrenze_c', 'hb', 'haus', 'Angabe: Heizgrenze', 'ohne Angabe heizt es im Plan, solange es drau\u00dfen im Tagesmittel unter 15 \u00b0C ist', None),
    ('haus', 'raum_soll_c', 'hb', 'haus', 'Angabe: Wunschtemperatur', 'ohne Angabe rechnet die App mit 22 \u00b0C', None),   # HAUS_REGELN_V1, bis min_pause_min: REGELN_NUR
    ('haus', 'raum_min_c', 'hb', 'puffer_haus', 'Angabe: untere Grenze', 'ohne Angabe 1,5 \u00b0C unter der Wunschtemperatur', None),
    ('waermepumpe', 'min_lauf_min', 'hb', 'waermepumpe', 'Angabe: W\u00e4rmepumpe am St\u00fcck', 'ohne Angabe plant die App L\u00e4ufe ab 30 Minuten', None),
    ('waermepumpe', 'min_pause_min', 'hb', 'waermepumpe', 'Angabe: Pause der W\u00e4rmepumpe', 'ohne Angabe sind es 30 Minuten', None),
    ('waermepumpe', 'aufnahme_min_kw', 'griffe', 'sg_ready', 'Angabe: kleinste Leistung der W\u00e4rmepumpe', 'ohne Angabe rechnet der Plan mit 30 Prozent ihrer vollen Leistung', None),   # WP_LEISTUNG_V1 (V32)
    ('zusatzakku', 'schutz_pct', 'zusatz', 'd2.soc', 'Angabe: Zusatzakku nachladen', 'ohne Angabe 20 Prozent', None),   # NACHLADEN_GRENZEN_V1, bis nachladen_bis_pct: REGELN_NUR
    ('zusatzakku', 'nachladen_sofort_pct', 'zusatz', 'd2.soc', 'Angabe: Zusatzakku sofort nachladen', 'ohne Angabe die H\u00e4lfte davon', None),
    ('zusatzakku', 'nachladen_bis_pct', 'zusatz', 'd2.soc', 'Angabe: Zusatzakku nachladen bis', 'ohne Angabe l\u00e4dt sie so viel, wie er bis zur n\u00e4chsten eigenen Sonne braucht (h\u00f6chstens f\u00fcr zwei Tage)', None),
    ('hausakku', 'wirkungsgrad_pct', 'hb', 'hausakku', 'Angabe: Verluste des Akkus', 'ohne Angabe rechnet die App mit 86 Prozent und lernt den Wert aus den N\u00e4chten', None),
    ('hausakku', 'ladegrenze_pct', 'platz', None, 'Angabe: Ladegrenze des Akkus', 'ohne Angabe rechnet die App damit, dass er ganz voll werden darf. Die App rechnet nur mit dieser Grenze, am Akku stellt sie sie nicht ein{ladegrenze}', None),   # AKKU_LADEGRENZE_V1
    ('netz', 'einspeise_grenze_kw', 'pv', None, 'Angabe: Einspeisung begrenzt', 'ohne Angabe plant die App ohne Grenze{grenze}', None),   # EINSPEISE_FRAGE_V1 (Verteiler V163), bis einspeisung_null_negativ: ANGABEN_MEHR
    ('netz', 'einspeisung_null_negativ', 'pv', None, 'Angabe: Einspeisung ohne Verg\u00fctung', 'ohne Angabe rechnet die App immer mit Verg\u00fctung', None),
    ('heizstab', 'p_kw', 'platz', None, 'Angabe: Heizstab im Plan', 'ohne Angabe rechnet die App mit 3 kW', None),   # HEIZSTAB_PUFFER_V1 (V27): 3 kW Boiler oder 11 kW im Puffer aendern den Plan
)
FAEHIG_FRAGEN = (   # EINRICHTUNG_V13 NETZLADEN_FRAGE_V1: Faehigkeiten ohne Rollen als eigene Frage auf Stufe 2 -- (Faehigkeit, Frage-id, Knoten = Platz, Text, Hinweis); Vorgabe nein
    ('netzladen', 'frage.netzladen', 'hausakku', 'Darf der Hausakku aus dem Netz laden, wenn der Strom billig ist?',
     'Im Zweifel Nein: Nimmt der Akku auch Netzstrom auf, gibt es f\u00fcr Strom aus dem Akku, der ins Netz geht, meist keine Einspeiseverg\u00fctung mehr.'),
)
ALT_NETZLADEN = 'ja_netzladen'   # V13: eine Antwort bis V12 am Knoten hausakku = ja + frage.netzladen ja
ALT_KNOTEN = ('heizen', 'haus', 'waermequelle')   # BAUM_V2: Knoten des Baums bis V14 (antworten_neu)
BAUM_TRAEGER = {('heizung', 'wp'): ('waermepumpe',), ('heizung', 'holz'): ('holzkessel',), ('heizung', 'wp_holz'): ('waermepumpe', 'holzkessel'), ('heizung', 'strom'): ('puffer', 'heizstab')}   # BAUM_V2: die beste Annahme nimmt diese Antwort nur, wenn jeder dieser Plaetze einen Kandidaten mit allen Woertern hat
ZWEITER_STELLGLIEDER = ('hausakku', 'auto', 'sg_ready')   # V13 ZWEITER_SCHREIBER_V1: die Stellglieder (adapter), an denen eine Steuerbox nach 14a EnWG stellen kann (Speicher, Wallbox, Waermepumpe) -- widerlegt, wenn eine Box an einem anderen stellt
ZWEITER_FRAGE = 'frage.zweiter.'
ZWEITER_TEXT = 'Schaltet noch etwas anderes %s, zum Beispiel eine Steuerbox des Netzbetreibers?'
ZWEITER_WAHL = ('Was wird schon von etwas anderem geschaltet? \u2013 Zum Beispiel von einem Energiemanager, von der App deines Stromanbieters oder einer Steuerbox des Netzbetreibers. Was du sonst unter \u201eWer schaltet was\u201c gew\u00e4hlt hast und die eigene Regelung eines Ger\u00e4ts z\u00e4hlen nicht. Im Zweifel ankreuzen.', ('nichts', 'Nichts davon'), {'hausakku': 'Hausakku', 'auto': 'Wallbox', 'sg_ready': 'W\u00e4rmepumpe'})   # ZWEITER_EINMAL_V1 (22.12.2026, Leser: dreimal dieselbe Frage, mit Nein vorgew\u00e4hlt): die Einrichtung fragt einmal, nur nach dem, was hier jemand schaltet
ANGABEN_NACHFRAGEN = (('netz', 'jahresverbrauch_kwh'), ('puffer', 'zapf_kwh_tag'))   # EINE_RUNDE_V1 (22.12.2026, Leser: jede freiwillige Zahl kostete eine zweite Runde): nur hier fragt die Einrichtung noch einmal nach, wenn das Feld leer bleibt; sonst steht am Feld schon, womit die App dann rechnet
ZWEITER_NAMEN = {'hausakku': 'den Hausakku', 'auto': 'die Wallbox', 'sg_ready': 'die W\u00e4rmepumpe'}
ZWEITER_HINWEIS = 'Bei Ja plant und zeigt die App hier nur, damit nie zwei gleichzeitig schalten.'
ZWEITER_GRUND = 'ein zweiter Schreiber am selben Stellglied (z. B. Steuerbox nach \u00a714a) \u2013 nie zwei Schreiber'
STELLEN = True   # STELLEN_FRAGE_V1 (EINRICHTUNG_V14): die Frage 'stellen' auf der Geraete-Seite und der Stellweg je Geraet im Entwurf; False = beides aus (Rueckweg ohne Neubau)
STELLEN_FRAGE = 'stellen'
STELLEN_ART = 'entity'       # V14: die Art aus stellweg_arten des Katalogs, die die Einrichtung anbietet
STELLEN_VOR = 'ding_'        # V14: der Vorsatz im Namen des Stellwegs (basis.anlage DING_VOR -- der Selbsttest vergleicht)
STELLEN_STELLER = 'ha_profil'
STELLER_FRAGE = {'auto': 'Wer soll die Wallbox steuern? \u2013 Wann und womit das Auto l\u00e4dt', 'd2': 'Wer soll den Zusatzakku steuern? \u2013 Betriebsart, Grenzen und Abgabe',
                 'hausakku': 'Wer soll den Hausakku steuern? \u2013 Laden, Entladen und Grenzen'}   # STELLER_FRAGE_V1 (22.12.2026, eigene Klickprobe): die Frage zum Stellweg; die Antworten nennen, wer
STELLEN_TEXT = 'davon stellen (Einstellung am selben Ger\u00e4t)'
STELLEN_HINWEIS = 'Die App stellt hier erst nach einer bestandenen Probe am Ger\u00e4t. Ohne Plan gilt der Normalzustand.'
STELLEN_STELLER_TEXT = 'Die App, \u00fcber Home Assistant'
STELLEN_ABLAUF_S = 300       # V14: Vorbelegung des Ablaufs (wie die Vorgabe des generischen Entity-Treibers; stellen_gate vergleicht)
STELLEN_SCHALTER = (('aus', 'off', 'aus'), ('an', 'on', 'an'))   # V14: (Wort, Ziel, Text) eines Schalters; Vorbelegung des Normalzustands = das erste (aus)
STELLEN_GRUND = 'Stellen: nie vorgewaehlt'
NORM_EINRICHTUNG = True   # NORM_EINRICHTUNG_V1 (EINRICHTUNG_V18): eine gewaehlte Entity mit umrechenbarer Einheit bekommt still eine normierung im Entwurf. Rueckweg: sed -i 's/^NORM_EINRICHTUNG = True/NORM_EINRICHTUNG = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
GRIFFE_EINRICHTUNG = True   # GRIFFE_EINRICHTUNG_V1 (EINRICHTUNG_V20, 21.12.2026): Hausakku (Vorlage hausakku_ha) und Waermepumpe (waermepumpe_integration) ueber die Entities ihrer Integration -- wer stellt: "ueber Home Assistant", dann je Griff eine Entity und ihr Wert; das Geraet steht am Ding des Platzes im Entwurf. Rueckweg: sed -i 's/^GRIFFE_EINRICHTUNG = True/GRIFFE_EINRICHTUNG = False/'
GRIFF_VORLAGE = {'hausakku': 'hausakku_ha', 'sg_ready': 'waermepumpe_integration'}   # GRIFFE_EINRICHTUNG_V1: Stellweg (adapter) -> Vorlage des Katalogs (schalten art akku bzw. wp)
GRIFF_PLATZ = {'hausakku': 'hausakku', 'sg_ready': 'waermepumpe'}
GRIFF_STELLER_TEXT = {'hausakku': 'Die App, \u00fcber die Einstellungen des Akkus in Home Assistant', 'sg_ready': 'Die App, \u00fcber die Integration der W\u00e4rmepumpe in Home Assistant', 'heizkurve': 'Die App, \u00fcber das Ger\u00e4t, das du daf\u00fcr eingerichtet hast'}
WP_RELAIS_ID = 'frage.wp_relais'   # SG_RELAIS_V1 (23.12.2026, Gesamtpruefung P1-B28: der erste Punkt von GRIFF_WP_FRAGE ergab eine Waermepumpe, fuer die die App keinen Antrieb hat -- sie liess sich nie einschalten): das Relais am SG-Ready-Eingang ist ein Griff "anheben" wie jeder andere, Steller ha_profil. 'ja' = so gewaehlt (die Seite fragt nach Relais statt nach Einstellungen und zeigt es beim naechsten Mal wieder so)
EVCC_VORRANG = 'evcc_vorrang'   # EVCC_VORRANG_V1 (23.12.2026, Gesamtpruefung P1-B29: evcc den Vorrang von Hausakku und Waermepumpe zu sagen, war gebaut und geprueft, aber keine Seite bot es an): eine Antwort mehr auf "Wer steuert die Wallbox?", keine neue Frage. Der Steller bleibt evcc; was der Mensch gewaehlt hat, steht in EVCC_VORRANG_ID
EVCC_VORRANG_ID = 'frage.evcc_vorrang'
RAHMEN_SW = 'evcc_rahmen'
EVCC_VORRANG_TEXT = 'evcc, und die App sagt ihm, wann %s'
EVCC_ALLEIN_PLATZ = 'hausakku'   # EVCC_AKKU_ALLEIN_V1: diesen Platz stellt evcc auch ohne Wallbox (dieselbe Regel in basis/anlage.py, pruefe)
EVCC_VORRANG_WER = {('hausakku', 'waermepumpe'): 'Hausakku und W\u00e4rmepumpe Vorrang haben', ('hausakku',): 'der Hausakku Vorrang hat', ('waermepumpe',): 'die W\u00e4rmepumpe Vorrang hat'}
EVCC_ALLEIN_TEXT = 'evcc allein (ein Programm, das E-Autos l\u00e4dt)'
WP_EVCC_TEXT = '\u00dcber evcc (dort ist sie als W\u00e4rmepumpe eingerichtet)'   # WP_EVCC_V1 (P1-B29): evcc kann sie nur freigeben, nicht sperren -- angeboten nur, wo sie Netzstrom nehmen darf (Katalog allein.evcc)
WP_OHNE_KONTAKT = ('ha_profil', 'evcc', 'niemand')   # WP_EVCC_V1: so schaltet die App die Waermepumpe ohne eigenen Kontakt -- er wird weder gefragt noch eingetragen
RELAIS_DOM = ('switch', 'input_boolean')
RELAIS_FELDER = (('anheben', 'Relais am SG-Ready-Eingang'), ('sperren', 'Zweites Relais, das sie sperrt'))   # SG_RELAIS_V1: der Eingang kann nur anheben, zum Sperren braucht es das zweite
RELAIS_TEXT = 'Die App, \u00fcber ein Relais am SG-Ready-Eingang'
RELAIS_WORT = 'relais|relay|kontakt|contact|shelly|sonoff|schaltaktor'
GRIFF_WP_FRAGE = ('Wie schaltet die App die W\u00e4rmepumpe? \u2013 Du w\u00e4hlst nur den Weg: Auch \u00fcber die Integration schaltet die App. Ist schon etwas ausgew\u00e4hlt, lass es im Zweifel so. Das l\u00e4sst sich sp\u00e4ter \u00e4ndern.', ['eigen', 'ha_profil', 'niemand'], ['Nur \u00fcber ein Relais am SG-Ready-Eingang', '\u00dcber ihre Integration in Home Assistant, mit oder ohne Relais am SG-Ready-Eingang', 'Gar nicht, nur planen und anzeigen'])   # FEHLT_HIER_V1: niemand
GRIFF_FELDER = {   # GRIFFE_EINRICHTUNG_V1: je Stellweg die Felder (Griff, Platz in der Liste, Text, Domains, Pflicht) -- Pflicht 'sperren' haengt am Ziel (griff_pflicht)
    'hausakku': (('halten', 0, 'Entladen stoppen', ('number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False),
                 ('entladen_grenze', 0, 'Entladen begrenzen (Zahl)', ('number', 'input_number'), False),
                 ('nicht_laden', 0, 'Laden stoppen', ('number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False),
                 ('laden_grenze', 0, 'Laden begrenzen (Zahl)', ('number', 'input_number'), False),
                 ('netzladen', 0, 'Aus dem Netz laden: Ladeleistung (Zahl)', ('number', 'input_number'), False),
                 ('netzladen', 1, 'Aus dem Netz laden: Betriebsart dazu', ('select', 'input_select', 'switch', 'input_boolean'), False),
                 ('dazu', 0, 'Betriebsart, die f\u00fcr all das an sein muss', ('select', 'input_select', 'switch', 'input_boolean'), False)),   # GRIFF_DAZU_V1: steht am Ende in jedem Griff (griff_dazu_einrechnen)
    'sg_ready': (('anheben', 0, 'Bei Solarstrom anheben', ('climate', 'water_heater', 'number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), True),
                 ('sperren', 0, 'Sperren, damit sie keinen Netzstrom nimmt', ('climate', 'water_heater', 'number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean'), False),
                 ('leistung', 0, 'Leistung vorgeben (Zahl)', ('number', 'input_number'), False))}   # WP_LEISTUNG_V1 (V32): eine stufenlose Waermepumpe folgt der Sonne (basis/wp_ha.py)
GRIFF_W = ('entladen_grenze', 'laden_grenze', 'netzladen')   # GRIFFE_EINRICHTUNG_V1: an einer Zahl dieser Griffe steht die Leistung der Zeile ($w); gleich basis.anlage AKKU_GRIFF_W
GRIFF_KLEIN = {'W': 50, 'kW': 0.05, '%': 1, 'A': 0.1}   # GRIFF_KLEIN_V1 (Sungrow: 10 W; 1 A waeren an einem Hochvolt-Akku 400 W): laesst ein Akku 0 nicht zu, stoppt auch ein kleinster Wert bis hierher
GRIFF_EINHEIT_W = {'W': 'W', 'kW': 'kW', 'MW': 'MW', '%': '%', 'A': 'A'}   # GRIFFE_EINRICHTUNG_V1: die Einheiten einer Leistungs-Zahl ($w); % braucht nenn_w, A braucht spannung_v
GRIFF_EINHEIT_WP = ('W', 'kW', '%')   # WP_LEISTUNG_V1: so gibt man einer Waermepumpe ihre Stromaufnahme vor; gleich basis.wp_ha
GRIFF_PLUS = {'anheben': 3, 'sperren': -5}   # GRIFFE_EINRICHTUNG_V1: Vorschlag in K (Soll-Temperatur bzw. Zahl der Waermepumpe)
GRIFF_SCHALTER = {'anheben': 'on', 'sperren': 'off'}   # Akku-Griffe: Schalter an (z. B. "Entladen sperren")
GRIFF_WORTE = {   # GRIFFE_EINRICHTUNG_V1: Woerter fuer die Reihenfolge der Vorschlaege (entity_id und Name, klein); gegen = nach hinten
    ('halten', 0): ('entlad|discharg', 'grenz|limit|reserve|min_soc|minimum|hold|halten|modus|mode'),
    ('entladen_grenze', 0): ('entlad|discharg', 'grenz|limit|max|leistung|power|strom|current'),
    ('nicht_laden', 0): ('lad|charg', 'grenz|limit|sperr|disable|stop|modus|mode'),
    ('laden_grenze', 0): ('lad|charg', 'grenz|limit|max|leistung|power|strom|current'),
    ('netzladen', 0): ('netz|grid|force|zwang', 'lad|charg|leistung|power'),
    ('netzladen', 1): ('modus|mode|betrieb|ems|work', 'netz|grid|force|zwang|lad|charg'),
    ('dazu', 0): ('modus|mode|betrieb|ems|work|control|steuer', 'remote|fern|lokal|local|passiv|extern|storage|speicher|batter|akku|ems'),
    ('anheben', 0): ('soll|target|temperatur|temperature|heiz|heat|komfort|comfort|warmwasser|dhw|sg', 'wp|waermepumpe|w\u00e4rmepumpe|heatpump|heat_pump'),
    ('sperren', 0): ('soll|target|temperatur|temperature|sperr|block|eco|absenk|aus|off', 'wp|waermepumpe|w\u00e4rmepumpe|heatpump|heat_pump'),
    ('leistung', 0): ('leistung|power|limit|begrenz|aufnahme|consumption|demand|capacity|ueberschuss|\u00fcberschuss|surplus', 'wp|waermepumpe|w\u00e4rmepumpe|heatpump|heat_pump|verdichter|compressor|kompressor')}
GRIFF_AKKU_DA = 'entlad|discharg|charg|lade|laden|akku|accu|batter|speicher|storage|zwang|forced|netz|grid|(?<![a-z])ems(?![a-z])|work.?mode|betriebsart|arbeitsmodus'   # GRIFF_HIER_V1 (22.12.2026, Klickprobe Haus 3): mindestens eine Einstellung mit so einem Namen, sonst ist der Weg ueber Home Assistant eine leere Seite
GRIFF_AKKU_WORT = r'akku|accu|batter|speicher|storage|entlad|discharg|(?<![a-z])ems(?![a-z])|zwang|forced'   # GRIFF_FREMD_V1 (23.12.2026, Gesamtpruefung P5-B8): das nennt einen Akku; Laden, Netz und Betriebsart gibt es auch anderswo
GRIFF_AKKU_NIE = (r'\be.?auto\b|elektroauto|\bcar\b|\bev\b|\bevse|wallbox|ladepunkt|lades(ae|\u00e4)ule|ladestation|loadpoint|fahrzeug|vehicle|w(\u00e4|ae|a)rmepumpe|heat.?pump|smart.?grid|sg.?ready|warmwasser|'
                  r'hot.?water|\bdhw\b|boiler|pufferspeicher|heizung|heizk|heating|heater|thermostat|\block\b|schloss|\bled\b|\blicht|\blight\b|\blamp|freezer|gefrier|fridge|refriger|k\u00fchlschrank|kuehlschrank|'
                  r'washing|waschmasch|trockner|dryer|dishwash|geschirr')   # GRIFF_FREMD_V1: steht das an einem anderen Geraet, ist es nie der Akku
GRIFF_STROM_PLATZ = ('auto', 'hausakku', 'zusatzakku', 'pv', 'netz')   # GRIFF_VERGEBEN_V1
GRIFF_TEIL = {'waermepumpe': 'W\u00e4rmepumpe', 'haus': 'Heizung', 'netz': 'Stromnetz'}   # GRIFF_VERGEBEN_V1: Namen, die TEIL_NAMEN nicht hat
GERAET_VOR = 'geraet:'   # GERAET_SCHREIBT_V1
NICHTS_SCHALTET = 'Die App schaltet hier nichts: Sie misst, rechnet und zeigt dir ihren Plan. Soll sie sp\u00e4ter etwas steuern, stell es unter \u201eWer schaltet was\u201c ein.'   # NICHTS_SCHALTET_V1 (22.12.2026, Klickprobe Haus 3): ehrlich, bevor jemand auf ein Schalten wartet
GRIFF_GEGEN = {'hausakku': 'auto|car|ev_|wallbox|evcc|ladepunkt|loadpoint|fahrzeug|vehicle', 'sg_ready': r'pool|sauna|\bauto\b(?! ?(mode|modus|heat|cool|betrieb))|e.?auto\b|elektroauto|\bcar\b|fahrzeug|vehicle|wallbox|bwwp|brauchwasser'}   # Zweitpruefer 22.12.2026: "car" traf ViCare und Carrier
GRIFF_EVCC_INT = ('evcc', 'evcc_intg')   # GRIFF_EVCC_V1
GRIFF_EVCC_RAHMEN = 'priority_?soc|residual_?power'   # GRIFF_EVCC_V1: die Felder, die der Rahmen selbst stellt
GRIFF_HART = ('fehlt', 'domain', 'option', 'bereich_hart', 'kein_griff', 'pflicht', 'einheit', 'angabe', 'gleich', 'evcc', 'vergeben')   # GRIFFE_EINRICHTUNG_V1: so geht der Griff nie
GRIFF_WEICH = ('kein_wert', 'plus_gross', 'plus_einheit', 'doppelt', 'senkt_nur', 'grenze', 'steht_schon', 'nimmt_ww', 'nur_raum', 'ohne_soll', 'strom_weg', 'programm')   # FROST_STROM_V1; GRIFF_NIMMT_WW_V1, GRIFF_OHNE_SOLL_V1, GRIFF_SPERRT_V1, GRIFF_GRENZE_V1, GRIFF_STEHT_V1
GRIFF_STEHT = {   # GRIFF_STEHT_V1: Griffe mit festem Wert, bei denen der Mensch die Stellung nennt -> (woran er merkt, dass sie gerade wirklich gilt, was sonst zu tun ist)
    'hausakku': {g_: (t_, 'Nur zum Schalt-Test muss er wieder normal laufen. L\u00e4uft er schon jetzt normal, brauchst du %s, sonst bewirkt es nichts') for g_, t_ in (
        ('halten', 'Darf der Akku gerade wirklich nicht entladen'), ('nicht_laden', 'Darf der Akku gerade wirklich nicht laden'), ('netzladen', 'L\u00e4dt der Akku gerade wirklich aus dem Netz'))},
    'sg_ready': {'anheben': ('Heizt die W\u00e4rmepumpe gerade wirklich mehr als sonst', 'Nur zum Schalt-Test muss sie wieder normal laufen. L\u00e4uft sie schon jetzt normal, brauchst du %s, sonst bewirkt es nichts'),
                 'sperren': ('Ist die W\u00e4rmepumpe gerade wirklich aus oder gesperrt, etwa im Sommer', 'L\u00e4uft sie gerade normal, brauchst du %s, sonst h\u00e4lt die App sie f\u00fcr ausgeschaltet'),
                 'schalter': ('Sperrt genau dieser Schalter die W\u00e4rmepumpe gerade', 'Wenn nicht, brauchst du %s, sonst h\u00e4lt die App sie f\u00fcr ausgeschaltet')}}   # schalter: Relais, EVU, Sperre, Freigabe
GRIFF_TEMP = ('\u00b0C', '\u00b0F', 'K', None)   # plus an einer Zahl in diesen Einheiten ist eine Temperatur (ohne Einheit: kein Hinweis)   # einmal zeigen, ein zweites Weiter mit derselben Wahl nimmt es
HK_GERAET_FRAGE = ('Darf die App die Heizkurve der Heizung verschieben?', 'Nur, wenn der Heizungsregler seine Heizkurve in Home Assistant zeigt (Kurvenpunkte, Vorlauf-Soll). Im Zweifel Nein.')   # HK_EHRLICH_V1: so nur, wo ein eingerichtetes Ger\u00e4t die Heizkurve wirklich stellt
HK_STELLEN = 'hk.schieber_stellwert'   # HK_EHRLICH_V1: ohne ein solches Ger\u00e4t nie gefragt -- die Zahl bleibt frei f\u00fcr die W\u00e4rmepumpe
GRIFF_SOC = r'(?<![a-z])soc(?![a-z])|lad(e|ungs)(zu)?stand|state.?of.?charge|batter(y|ie).?(level|stand)|akku.?stand|charge.?level|(mindest|rest)ladung|f(ue|u|\u00fc)llstand|capacity|kapazit|backup.?buffer'   # GRIFF_LADESTAND_V1 (01.01.2027): eine Zahl in %, die einen Ladestand nennt, keine Leistung
GRIFF_SOC_UNTEN = r'reserve|backup|notstrom|end.?of.?discharge|entladeschluss|discharg\w*.{0,4}cut.?off|cut.?off.{0,4}discharg|(?<![a-z])min(?![a-z])|minim|mindest|unter(e|grenze)|lower|cutoff.?batter|floor|low.?capacity|shut.?down'
GRIFF_SOC_OBEN = r'end.?of.?charge|ladeschluss|charg\w*.{0,4}cut.?off|cut.?off.{0,4}charg|ladeabschalt|ziel|target|(?<![a-z])max(?![a-z])|maxim|obere|upper'
GRIFF_SOC_NIE = r'(?<![a-z])dod(?![a-z])|depth.?of.?disch|entladetiefe'   # 0 % Entladetiefe heisst: nicht entladen
GRIFF_SOC_EIGEN = r'reserve|cut.?off|end.?of.?(dis)?charge|(ent)?ladeschluss|ladeabschalt|entlade.?grenze|untergrenze'   # sagt es auch ohne das Wort Ladestand
GRIFF_SOC_NAME = r'power.?wall|power.?station|power.?bank|power.?ocean|notstrom|stromausfall|(emergency|backup).?power'   # "power" und "strom" darin heissen nicht Leistung
GRIFF_STEIL = r'steilheit|slope|steigung|neigung|gradient'   # GRIFF_STEIL_V1 (01.01.2027): "+3" daran waeren ueber 20 K mehr im Heizwasser
GRIFF_KURVE = r'kurve|curve|kennlinie'
GRIFF_SHIFT = r'shift|versch|offset|parallel|niveau|level|anheb|absenk|korrekt|anpass|boost|adjust|correct'
GRIFF_ZUSATZ_DOM = ('number', 'input_number', 'select', 'input_select', 'switch', 'input_boolean', 'button', 'input_button')   # GRIFF_REZEPT_V1: weitere Setzungen eines Griffs
GRIFF_VOLL_W = 10000   # GRIFF_REZEPT_V1: "volle Leistung", wo die Zahl bis weit darueber geht (Sofar: 2147483647)
GRIFF_MODUS = {'climate': 'hvac_modes', 'water_heater': 'operation_list'}   # GRIFF_AUS_V1: die Betriebsarten je Domain; 'off' haelt die Waermepumpe an
GRIFF_AUS_WAHL = (('off', 'ausschalten'), ('absenken', 'nur um %s Grad absenken (kann weiterlaufen)'))   # GRIFF_AUS_V1
GRIFF_AUS_WAHL_WW = (('off', 'ausschalten (auch das Warmwasser)'), GRIFF_AUS_WAHL[1])
GRIFF_NIMMT_WW = ('melcloud', 'melcloud_home')   # GRIFF_NIMMT_WW_V1 (Mitsubishi Ecodan): "aus" am Thermostat schaltet die ganze Anlage ab, samt Warmwasser (Quelltext beider Integrationen). Rueckweg: = ()
GRIFF_OHNE_SOLL = True   # GRIFF_OHNE_SOLL_V1 (Samsung im Automatikbetrieb): ein Thermostat ohne Soll-Temperatur laesst sich weder anheben noch absenken. Rueckweg: sed -i 's/^GRIFF_OHNE_SOLL = True/GRIFF_OHNE_SOLL = False/'
GRIFF_ART_TEXT = {'auto': 'Automatik', 'heat_cool': 'Heizen/K\u00fchlen', 'heat': 'Heizen', 'cool': 'K\u00fchlen', 'dry': 'Trocknen', 'fan_only': 'Nur L\u00fcfter'}
GRIFF_REZEPT = (   # GRIFF_REZEPT_V1 (22.12.2026): bekannte Akkus, die mehr als eine Einstellung je Aufgabe brauchen, fertig eingestellt -- nur ein Vorschlag.
    # (Kennung, Name, {Rolle: (Domain, Ende der entity_id englisch|deutsch)}, {Griff: ((Rolle, Wert), ...) in Schreibfolge}); Wert: '$w', 'null' (0 bzw. kleinster), 'voll', 'leer'
    # (volle Leistung, negativ), 'press', Zahl, 'on', 'off', '~Muster' (die Option); 'voll' und 'leer' geben nach, wenn ein zweiter Griff
    # dieselbe Zahl begrenzt (weich); dritte Angabe einer Setzung: so oft neu senden (s), am Knopf: meldet er einen Fehler, nach dieser Zeit nachlesen (DRUCK_LESEN_V1); Rolle mit 'wenn_da': fehlt sie, entfallen ihre Setzungen. Quellen: die Integrationen selbst (BAU GERAETELUECKEN)
    ('sungrow_lokal', 'Sungrow', {'ENT': ('number', 'battery_max_discharg(?:e|ing)_power'), 'LAD': ('number', 'battery_max_charg(?:e|ing)_power'), 'LEI': ('number', 'battery_forced_charge_discharge_power'),
                                  'CMD': ('select', 'battery_forced_charge_discharge'), 'EMS': ('select', 'ems_mode')},
     {'halten': (('ENT', 'null'),), 'entladen_grenze': (('ENT', '$w'),), 'nicht_laden': (('LAD', 'null'),), 'laden_grenze': (('LAD', '$w'),),
      'netzladen': (('LEI', '$w'), ('CMD', '~^(forced.)?charge$'), ('EMS', '~^(forced|compulsory)'))}),
    ('sungrow_ablauf', 'Sungrow', {'ENT': ('number', 'battery_max_discharg(?:e|ing)_power'), 'LAD': ('number', 'battery_max_charg(?:e|ing)_power'), 'LEI': ('number', 'battery_forced_charge_discharge_power'),
                                   'CMD': ('select', 'battery_forced_charge_discharge'), 'EMS': ('select', 'ems_mode'), 'HB': ('number', 'external_ems_heartbeat|heartbeat_externes_ems')},
     {'halten': (('ENT', 'null'),), 'entladen_grenze': (('ENT', '$w'),), 'nicht_laden': (('LAD', 'null'),), 'laden_grenze': (('LAD', '$w'),),
      'netzladen': (('LEI', '$w'), ('CMD', '~^(forced.)?charge$'), ('EMS', '~^external'), ('HB', 900, 300, 'ablauf'))}),   # GERAET_RUECKFALL_V1: gibt es die Laufzeit als Zahl, endet das Netzladen im Geraet, wenn alles ausfaellt; sonst sungrow_lokal
    ('sungrow_cloud', 'Sungrow (iSolarCloud)', {'ENT': ('number', 'max_discharging_power'), 'LAD': ('number', 'max_charging_power'), 'LEI': ('number', 'charging_discharging_power'),
                                                'CMD': ('select', 'charging_discharging_command'), 'EMS': ('select', 'energy_management_mode')},
     {'halten': (('ENT', 'null'),), 'entladen_grenze': (('ENT', '$w'),), 'nicht_laden': (('LAD', 'null'),), 'laden_grenze': (('LAD', '$w'),),
      'netzladen': (('LEI', '$w'), ('CMD', '~^charge$'), ('EMS', '~^(forced|compulsory)'))}),
    ('sofar_solax', 'Sofar', {'NTZ': ('number', 'passive_desired_grid_power', 'wenn_da'), 'MIN': ('number', 'passive_minimum_battery_power'), 'MAX': ('number', 'passive_maximum_battery_power'), 'KN': ('button', 'passive_update_battery_charge_discharge'),
                              'ART': ('select', 'energy_storage_mode')},
     {'halten': (('NTZ', 0), ('MIN', 0), ('MAX', 'voll'), ('KN', 'press', 300), ('ART', '~^passive')), 'nicht_laden': (('NTZ', 0), ('MIN', 'leer'), ('MAX', 0), ('KN', 'press', 300), ('ART', '~^passive')),
      'laden_grenze': (('NTZ', 0), ('MIN', 'leer'), ('MAX', '$w'), ('KN', 'press', 300), ('ART', '~^passive')), 'netzladen': (('NTZ', 0), ('MIN', '$w'), ('MAX', 'voll'), ('KN', 'press', 300), ('ART', '~^passive'))}),
    ('sofar_solarman', 'Sofar', {'NTZ': ('number', 'passive_grid_power', 'wenn_da'), 'MIN': ('number', 'passive_minimum_battery_power'), 'MAX': ('number', 'passive_maximum_battery_power'), 'ART': ('select', 'storage_control_mode')},
     {'halten': (('NTZ', 0), ('MIN', 0), ('MAX', 'voll'), ('ART', '~^passive')), 'nicht_laden': (('NTZ', 0), ('MIN', 'leer'), ('MAX', 0), ('ART', '~^passive')),
      'laden_grenze': (('NTZ', 0), ('MIN', 'leer'), ('MAX', '$w'), ('ART', '~^passive')), 'netzladen': (('NTZ', 0), ('MIN', '$w'), ('MAX', 'voll'), ('ART', '~^passive'))}),
    ('solaredge', 'SolarEdge', {'LAD': ('number', 'storage_charge_limit|grenzwert_fur_speicherladung'), 'ENT': ('number', 'storage_discharge_limit|grenzwert_fur_speicherentladung'),
                                'AC': ('select', 'storage_ac_charge_policy|speicher_ac_laderichtlinie'), 'ART': ('select', 'storage_control_mode|speichersteuerungsmodus'),
                                'CMD': ('select', 'storage_command_mode|speicherbefehlsmodus'), 'DEF': ('select', 'storage_default_mode|speicher_standardmodus')},
     {'halten': (('ENT', 0), ('ART', '~^remote'), ('CMD', '~^maximi[sz]e.self'), ('DEF', '~^maximi[sz]e.self')), 'entladen_grenze': (('ENT', '$w'), ('ART', '~^remote'), ('CMD', '~^maximi[sz]e.self'), ('DEF', '~^maximi[sz]e.self')),
      'nicht_laden': (('LAD', 0), ('ART', '~^remote'), ('CMD', '~^maximi[sz]e.self'), ('DEF', '~^maximi[sz]e.self')), 'laden_grenze': (('LAD', '$w'), ('ART', '~^remote'), ('CMD', '~^maximi[sz]e.self'), ('DEF', '~^maximi[sz]e.self')),
      'netzladen': (('LAD', '$w'), ('AC', '~^always'), ('ART', '~^remote'), ('CMD', '~solar.and.grid', 900), ('DEF', '~^maximi[sz]e.self'))}),   # der Rueckfall des Wechselrichters bleibt Eigenverbrauch: faellt alles aus, endet das Netzladen von selbst -- solange es laeuft, wird der Befehl erneuert
    ('homevolt', 'Homevolt', {'LOK': ('switch', 'local_mode|lokaler_modus'), 'ART': ('select', 'battery_mode|akkumodus'), 'LEI': ('number', 'power_setpoint|leistungssollwert')},
     {'halten': (('LOK', 'on'), ('ART', '~^solar.charge$')), 'netzladen': (('LOK', 'on'), ('ART', '~^inverter.charge$'), ('LEI', '$w'))}),
    ('fronius', 'Fronius', {'ENS': ('switch', 'battery_discharge_power_limiting|begrenzung_der_entladeleistung_der_batterie'), 'ENT': ('number', 'battery_discharge_power_limit|grenzwert_fur_die_entladeleistung_der_batterie'),
                            'LAS': ('switch', 'battery_charge_power_limiting|begrenzung_der_batterieladeleistung'), 'LAD': ('number', 'battery_charge_power_limit|grenzwert_fur_die_ladeleistung_der_batterie')},
     {'halten': (('ENS', 'on'), ('ENT', 0)), 'entladen_grenze': (('ENS', 'on'), ('ENT', '$w')), 'nicht_laden': (('LAS', 'on'), ('LAD', 0)), 'laden_grenze': (('LAS', 'on'), ('LAD', '$w'))}),   # der Schalter zuerst, zurueck geht er so als Letzter
    ('tesla', 'Tesla Powerwall', {'RES': ('number', 'backup_reserve'), 'ART': ('select', 'operation_mode|betriebsmodus'), 'NET': ('switch', 'allow_charging_from_grid|laden_aus_dem_netz_zulassen')}, {'halten': (('NET', 'off'), ('RES', 100))}),   # 100 % Reserve mit erlaubtem Netzladen laedt aus dem Netz: erst verbieten
    # GRIFF_LADESTAND_V1 (01.01.2027): zwei Akkus, bei denen sonst nur der Mindest-Ladestand uebrig bliebe. Quellen: enphase_envoy (HA 2026.12), wlcrs/huawei_solar
    ('enphase', 'Enphase', {'RES': ('number', 'reserve_battery_level|reservebatteriestand'), 'NET': ('switch', 'charge_from_grid|aufladen_vom_stromnetz')}, {'halten': (('NET', 'off'), ('RES', 100))}),
    ('huawei', 'Huawei', {'ENT': ('number', 'maximum_discharging_power|maximale_entladeleistung'), 'LAD': ('number', 'maximum_charging_power|maximale_ladeleistung'),
                          'SOC': ('number', 'end_of_discharge_soc|minimaler_ladestand')},   # SOC nur zum Erkennen: die beiden anderen Namen allein hiessen auch anderswo so
     {'halten': (('ENT', 'null'),), 'entladen_grenze': (('ENT', '$w'),), 'nicht_laden': (('LAD', 'null'),), 'laden_grenze': (('LAD', '$w'),)}))
GRIFF_ABLAUF = True   # GERAET_RUECKFALL_V1: Rezepte mit Laufzeit anbieten. Rueckweg: False, dann gilt fuer neue Einrichtungen wieder das Rezept ohne
GRIFF_ABLAUF_STATT = {'sungrow_ablauf': 'sungrow_lokal'}   # Rezept mit Laufzeit -> das ohne; je Akku gilt genau eins
PREIS_WAHL = True   # PREIS_WAHL_V1 (EINRICHTUNG_V21, 21.12.2026, Echtfall zweiter Standort: das Preisfeld bot nur einen Sensor mit "price" im Namen): jede Entity mit einer Preisreihe fuer heute (evcc, Tibber, Nord Pool, EPEX, ENTSO-E, Preis-Spiegel; basis/preis_quelle.kandidaten) steht im Preisfeld oben, gewaehlt bekommt sie still die normierung reihe preis. Rueckweg: sed -i 's/^PREIS_WAHL = True/PREIS_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
PREIS_ROLLE = 'preis.tibber'   # PREIS_WAHL_V1: die Rolle der Preisreihe (Tibber-Form)
EIGENER_PREIS = 'sensor.energiesteuerung_preis_aktion'   # EIGENE_NIE_V2
PREIS_TZ = None   # PREIS_WAHL_V1: Zeitzone fuer "heute" (die Integration setzt die von Home Assistant; sonst die des Prozesses)
PREIS_GRUND = 'tr\u00e4gt eine Reihe von Strompreisen'   # PREIS_WAHL_V1: Grund im Angebot
HK_FRAGE = True   # HK_FRAGE_V1 (EINRICHTUNG_V22, 21.12.2026, Generalprobe: eine Waermepumpe ohne Heizkurven-Werte in HA musste fuenf Heizkreis-Pflichten wegklicken): die Rollen der Heizkurve (Stellweg ohne Baustein) fallen nach einem Nein auf "Darf die Steuerung die Heizkurve verschieben?" weg (ohne Antwort wie bis V21; Vorbelegung ja nur mit gefundener Kurve). Rueckweg: sed -i 's/^HK_FRAGE = True/HK_FRAGE = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
HK_FRAGEN = (('heizkurve', 'frage.heizkurve', 'heizung', 'Soll die App mit der Heizkurve deiner Heizung rechnen?'),)   # HK_EHRLICH_V1 (01.01.2027, frischer Blick 31): verstellen kann sie sie in einem neuen Haus nicht, dafuer gibt es noch keinen Schaltweg; gerechnet wird mit ihr wirklich. HK_FRAGE_V1: (Stellweg, Frage-id, Knoten, Text); das Nebengebaeude hat keine Pflicht-Rolle der Kurve (leer lassen genuegt) -- ohne Frage
HK_HINWEIS = 'Dann wei\u00df sie genauer, wie warm das Heizwasser sein muss. Verstellt wird die Heizkurve nicht. Ja nur, wenn der Heizungsregler seine Heizkurve in Home Assistant zeigt (Kurvenpunkte, Vorlauf-Soll). Im Zweifel Nein.'   # HK_FRAGE_V1
ABSCHLUSS_KURZ = True   # ABSCHLUSS_KURZ_V1 (EINRICHTUNG_V22, 21.12.2026, Generalprobe: der Abschluss nannte interne Paketnamen und WP-Ziele ohne WP): Hilfswerte ohne Vorlage nur als Zahl; Ziele nur, wenn der Dialog sie fragt (ZIEL_NUR_MIT). Rueckweg: sed -i 's/^ABSCHLUSS_KURZ = True/ABSCHLUSS_KURZ = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
ERSATZ_TEXT = 'Hilfswerte ohne eigenen Sensor (%d): die App rechnet sie selbst \u2013 kein Zutun n\u00f6tig.'
HEIZ_WAHL = True   # HEIZ_WAHL_V1 (EINRICHTUNG_V23, 21.12.2026, Nutzer an der Test-VM: "wieso oder-Auswahl, ich muss doch mehreres waehlen koennen; was sucht Strom direkt unter Anderes und warum als erstes"): die Heizung im Dialog als Mehrfachwahl, steuerbare Erzeuger oben, nie etwas vorgewaehlt, was nicht beantwortet ist; intern bleibt der eine Wert am Knoten heizung (heiz_wert). Rueckweg: sed -i 's/^HEIZ_WAHL = True/HEIZ_WAHL = False/' werkzeug/einrichtung.py (und kern.py neu bauen)
HEIZ_WAHL_ID = 'frage.heizung_wahl'   # HEIZ_WAHL_V1: die Haken als Text 'wp,heizstab' (ueberlebt wie jede frage.*-Antwort); ohne sie gilt heiz_wahl aus dem Wert
HEIZ_OPTIONEN = (('wp', 'W\u00e4rmepumpe'), ('holz', 'Holzkessel (mit Pufferspeicher)'), ('heizstab', 'Heizstab im Pufferspeicher'),
                 ('fossil', 'Gas, \u00d6l oder Fernw\u00e4rme'), ('direkt', 'Strom direkt (Infrarot, Nachtspeicher)'))   # HEIZ_WAHL_V1: was die App plant zuerst
HEIZ_HINWEIS = 'Alles ankreuzen, was heizt. Gas, \u00d6l und Fernw\u00e4rme plant die App nicht mit, Warmwasser und Ger\u00e4te trotzdem. Strom direkt legst du nach der Einrichtung als Ger\u00e4t an.'
HEIZ_GEFUNDEN = ' \u2013 in Home Assistant gefunden'   # HEIZ_WAHL_V1: an der Option, deren Erzeuger die Suche traegt (Hinweis, kein Haken)
HEIZ_LUECKE = 'Heizstab im Pufferspeicher, aber kein Puffer gew\u00e4hlt: der Heizstab wird nicht geplant.'
HEIZ_ZWEI = 'Heizstab im Puffer und im Warmwasser: geplant wird nur der Heizstab im Warmwasser, der im Puffer nicht.'
HEIZ_DIREKT = 'Strom direkt (Infrarot, Nachtspeicher, Klimager\u00e4t): Leg jede Heizung nach der Einrichtung mit \u201eGer\u00e4t hinzuf\u00fcgen\u201c an. Dann heizt die App mit Sonne und g\u00fcnstigem Strom vor.'
HEIZ_OHNE_PLAN = ('fossil', 'direkt')   # HEIZ_WAHL_V1 / ABGLEICH_V1: diese Haken ergeben keinen Platz im Fragebaum (der Hinweis sagt, was daraus wird; Strom direkt wird als Geraet geplant: HEIZ_DIREKT, STROMHEIZUNG_FRAGEN_V1)
HEIZ_FUND = {'wp': 'waermepumpe', 'holz': 'holzkessel'}   # VORWAHL_GEFUNDEN_V1: Option der Heizung -> der Platz, der sie eindeutig traegt (Heizstab, Puffer und Haus teilen sich Warmwasser und Holz: kein Fund)
KONFIG_ZIELE = ('optimierung', 'netz_fuer_wp', 'wp_quelle', 'preis_prognose', 'akku_laden', 'akku_zellart', 'heizkurve_selbst')   # KONFIG_VOLL_V1: die Ziele, die Konfigurieren -> Ziele zeigt (optionen.py, Schritt ziele)
GRIFF_STARK = {   # GRIFF_RANG_V1 (21.12.2026, vier Haushalte: vor der Verschiebung der Heizung standen die Bivalenz-Temperaturen): genau dafuer gemacht
    ('sg_ready', 'anheben'): 'request|anforder|shift|verschieb|offset|anheb|boost|sg_?ready|smart_?grid|ueberschuss|\u00fcberschuss',
    ('sg_ready', 'sperren'): 'sperr|block|absenk|request|anforder|shift|verschieb|offset|sg_?ready|smart_?grid',
    ('sg_ready', 'leistung'): 'power.?limit|leistungs?.?(grenze|begrenz|vorgabe|limit)|demand|max.{0,12}(power|leistung)|(power|leistung).{0,12}max|ueberschuss|\u00fcberschuss|surplus'}
GRIFF_WP_WORT = 'w(\u00e4|ae|a)rmepumpe|heat.?pump|\\bwp\\b'   # GRIFF_GERAET_V1: so heisst eine Waermepumpe
GRIFF_ANDERE = 'freezer|gefrier|fridge|refriger|k\u00fchlschrank|kuehlschrank|washing|waschmasch|trockner|dryer|dishwash|geschirr|cabin|innenraum|charg|ladestrom|wallbox|inverter|wechselrichter|battery|batterie'   # GRIFF_GERAET_V1 (22.12.2026, Samsung: zum Sperren stand die Gefriertruhe vorn): nie die Waermepumpe
GRIFF_AUS_OPTION = r'^(aus|standby\w*|stand.by\w*|ready|bereitschaft\w*|block\w*|gesperrt|sperr\w*|evu\b.*|ab.?geschaltet|ausgeschaltet|stopp\w*|frostschutz\w*|frost protection|(.*\W)?off)$'   # GRIFF_SPERRT_V1: diese Stellung haelt die Waermepumpe an
GRIFF_MEHR_OPTION = r'max|boost|plus|party|comfort|komfort|forced|recommend|empfehl|anheb|hoch|high|verst\u00e4rkt|intensiv|capacity|einschalt|\b[1-4]\b'   # GRIFF_SPERRT_V1: eine Stellung, die mehr Waerme macht
GRIFF_WW = 'warmwasser|dhw|hot.?water|brauchwasser|domestic|tank'
GRIFF_SPERRE_WORT = r'sperr|\bblock(ed|ing|iert|ierung)?\b'   # GRIFF_SPERRT_V1: ein Schalter, der AN sperrt
GRIFF_STROM_WORT = 'sch(\u00fc|ue)tz|contactor|steckdose|\\bplug\\b|outlet|socket|netzsperre|hauptschalter|\\b(netz|last|strom|haupt)?trenn|strom(zufuhr|versorgung)|last(sch|rel)'   # FROST_STROM_V1: das trennt den Strom, auch wenn es Sperre heisst
GRIFF_FREI_WORT = 'freigabe|freigeben|entsperr|release|unblock|permit|erlaub|allow'   # GRIFF_SPERRT_V1: ein Schalter, der AUS sperrt
GRIFF_STEUER_WORT = r'sg.?ready|smart.?grid|\bevu\b'   # GRIFF_GERAET_V1: ein Relais davor (Shelly "SG Ready", "EVU-Sperre") gehoert zu ihr, auch an einem fremden Geraet
GRIFF_HEIZ = 'heating|heizung|heizen|heizbetrieb|heizmodus|heizkreis|space.?heat'
GRIFF_EINAUS = r'state|\bpower\b|(?<![a-z\u00e4\u00f6\u00fc])(n|wp|anlagen|system|gesamt)?betrieb|heizbetrieb|on.?off|ein.?aus|heating|heizung|heizen|heizmodus|hauptschalter|verdichter|compressor|kompressor|\bhk ?1\b'
GRIFF_NUR_SCHALTER = r'\b(haupt|main)?[ -]?(schalter|switch|steckdose|outlet|socket|plug)\b|\bmain\b'   # GRIFF_SPERRT_V1: sagt nur, dass es ein Schalter ist
GRIFF_RELAIS_WORT = r'\b(relais|relay|kanal|channel)\b|\b(schalter|switch) ?\d'   # GRIFF_SPERRT_V1: ein Relaisausgang -- er kann den Strom trennen oder am EVU-Eingang haengen, das weiss nur der Mensch
GRIFF_AUS_WORT = r'\b(aus|off|(aus|ab)schalten|ausschalter|turn)\b'   # GRIFF_SPERRT_V1
GRIFF_AN_WORT = r'\b(an|ein|on|(ein|an)schalten|einschalter)\b'
GRIFF_KEIN_EINAUS = (r'\bspar|absenk|reduziert|\bstill|silent|noise|ger(\u00e4|ae)usch|heater|heizstab|zuheiz|zusatz|additional|auxiliary|\baux\b|defrost|abtau|schedule|zeitplan|zeitprogramm|legion|steril|quiet|leise|\bfan\b|l\u00fcft|lueft|ventil|abluft|zuluft|'
                     r'circul|zirkul|pump|freq|tasten|kinder|child|\bkey|blockierschutz|anti.?block|holiday|urlaub|party|boost|powerful|force|curve|kurve|power.?on.?behav|start.?up|display|\bled\b|affects|'
                     r'\beco\b|intensiv|comfort|komfort|\blux(us|ury)?\b|sommer|summer|sg.?ready|smart.?grid|\btime\b|dauer|external|extern|bivalen|optional|error|fehler|alarm|st\u00f6rung')   # GRIFF_SPERRT_V1 (Zweitpruefer 22.12.2026): stellt etwas an der Maschine, haelt sie aber nicht an
GRIFF_DOSE_NAME = r'^\W*(switch|schalter|relay|relais|steckdose|outlet|socket|plug|kanal|channel|\d|\W)*$'   # GRIFF_GERAET_V1: der Hauptschalter eines Geraets traegt nur dessen Namen
_AKKU_FERN = 'export|feed.?in|einspeis|active.?power|wirkleistung|heat.?pump|w(\u00e4|ae|a)rmepumpe|sg.?ready|smart.?grid|ecodan|(?<![a-z])zone|timed|timer|target.?soc|ziel.?soc'   # GRIFF_RANG_V2 (22.12.2026, sieben fremde Akkus): gehoert zum Netz, zur Waermepumpe oder zu einem Zeitplan
GRIFF_GEGEN_JE = {   # GRIFF_RANG_V1: ein Einstellwert der Maschine, kein Griff -- hinten, waehlbar bleibt er
    ('sg_ready', 'anheben'): '\\beco\\b|ventilat|l\u00fcft|lueft|bivalen|delta|hyster|start|stop|outdoor|aussen|au\u00dfen|duty|quiet|leise|steril|legion|defrost|abtau|cool|kuehl|k\u00fchl|schedule|zeitplan|holiday|urlaub|heater|heizstab|zuheiz|sensor|installed|max|min|affects|additional|zusatz|permit|freq|zirkul|circ|ready.{0,3}(aktiv|activ|enab|eingang|input)|sperr|block|\\bevu\\b|slope|steigung|(curve|kurve)(?!.*(shift|versch|offset|parallel))',   # Zweitpruefer 22.12.2026: "SG Ready aktiv" schaltet nur die Funktion frei, welcher Eingang anhebt, weiss nur der Mensch
    ('sg_ready', 'sperren'): '\\beco\\b|intensiv|bivalen|delta|hyster|start|stop|outdoor|aussen|au\u00dfen|duty|quiet|leise|steril|legion|defrost|abtau|cool|kuehl|k\u00fchl|schedule|zeitplan|heater|heizstab|zuheiz|sensor|installed|max|min|slope|steigung|(curve|kurve)(?!.*(shift|versch|offset|parallel))',
    ('sg_ready', 'leistung'): 'heater|heizstab|zuheiz|additional|zusatz|\\bmin|pump.?(speed|duty|mod)|circ|zirkul|\\bfan\\b|l\u00fcft|lueft|burner|brenner|warmwasser|dhw|boiler.?heat|delta|hyster|quiet|leise|valve|ventil|feucht|humid|thermi|heizleistung|w(\u00e4|ae)rmeleistung|heat(ing)?.?(power|capacity|output|demand)|speed|drehzahl|schwelle|threshold|(ab|unter|from|below).?(leistung|power)|einspeis|export|feed|nennleistung|rated|k\u00fchl|kuehl|cool|bivalen|einschalt|\\bstart',   # WP_LEISTUNG_V1: Leistung von etwas anderem als dem Verdichter; gemeint ist, was sie an Strom nimmt, nicht was sie an Waerme gibt
    **{('hausakku', g_): _AKKU_FERN + ('|forced|zwang' if g_ in ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze') else '') for g_ in ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen', 'dazu')}}
ANTWORTEN = True   # ANTWORTEN_V1 (EINRICHTUNG_V26, 21.12.2026, vier Haushalte: Neu konfigurieren machte aus der eigenen Warmwasser-Waermepumpe 'von der Heizung' und verlor den Haken Gas): die Antworten des Baums stehen am Standort (Schluessel antworten), die Integration zeigt sie wieder. Rueckweg: sed -i 's/^ANTWORTEN = True/ANTWORTEN = False/' werkzeug/einrichtung.py (und kern.py neu bauen)


def angabe_hebel(p, n):
    """WOZU_V1, rein: was diese Angabe ausmacht -> ein Schluessel aus ANGABEN_HEBEL oder None."""
    return next((h for h, L in ANGABEN_HEBEL.items() if '%s.%s' % (p, n) in L), None)


def angaben_fehlen(KAT, Q, KW, angenommen, wahl=None, plaetze=None, vorlage=False):
    """WOZU_V1, rein: welche der Fragen Q (angaben()) dem Plan heute fehlen -> [{platz, kennwert, hebel 'lohnt'|'klein', t Titel, x womit die App rechnet, w wofuer}], was sich lohnt zuerst.
    KW: Kennwerte je Platz; angenommen: {platz.kennwert: Zahl}, die niemand eingetragen oder bestaetigt hat; wahl: die zugeordneten Messwerte; plaetze: die Teile des Hauses;
    vorlage: das Haus rechnet seinen Pufferspeicher mit einer eigenen Vorlage in Home Assistant.
    Was die App misst oder lernt, steht nicht da."""
    satz, L = lambda x: x[:1].upper() + x[1:].rstrip('.') + '.' if x else '', []   # noqa: E731
    hat = lambda k: (KW.get(k.split('.')[0]) or {}).get(k.split('.')[1]) is not None   # noqa: E731
    P = set(plaetze) if plaetze is not None else set(KW)
    direkt = 'waermepumpe' in P and 'puffer' not in P; hebt = direkt and 'pv' in P   # ohne Pufferspeicher heizt die App nur mit eigenem Strom staerker, und dafuer braucht sie diese Angaben auch neben einer Messung
    for q in Q:
        p, n = q['platz'], q['kennwert']; k, h = '%s.%s' % (p, n), angabe_hebel(p, n)
        if hebt and k in HEBT_KENNWERTE and not any(hat(x) for x in HEBT_KENNWERTE):
            h = 'lohnt'
        if (h not in ('lohnt', 'klein') or k == 'waermepumpe.aufnahme_kw' and direkt and not hebt or not (hebt and k == 'waermepumpe.aufnahme_kw') and any((wahl or {}).get(r) for r in ANGABEN_GEMESSEN.get(k, ()))
                or vorlage and k in ANGABEN_VORLAGE or hat(k) and k not in angenommen or hat(ANGABEN_STATT.get(k, k)) and k in ANGABEN_STATT and not hat(k)):
            continue
        T = ANGABEN_FEHLT_TEXT.get(k, {}); x = T.get('x') or ('Ohne Angabe rechnet die App mit %d Litern.' % ww_liter(KW) if k == 'warmwasser.volumen_l' else satz(q['folge']))
        if hat(k):
            w, W = angenommen[k], q.get('wahl')
            t = next((t_ for x_, t_ in W[2] if x_ == w), None) if W else ('%s %s' % (_zahl_text(w), _angabe_teile(q)[1])).strip().replace('Liter', 'Litern')
            if W and t and not t[:1].isalpha():
                t = '%s %s' % (t, 'Person' if t == '1' else 'Personen')
            x = 'Eingetragen hat das niemand. ' + ('Die App rechnet vorerst mit %s.' % t if t else x)   # eine angenommene Zahl ohne passende Antwort (6 kWh, gefragt sind Personen): dann der Satz am Feld
        L.append(dict({'platz': p, 'kennwert': n, 'hebel': h, 't': q['wahl'][0] if q.get('wahl') else _angabe_teile(q)[0], 'w': satz(hinweis(q['grund']))}, **dict(T, x=x)))
    return sorted(L, key=lambda x: x['hebel'] != 'lohnt')


def _naehe(Z, k, e, x):
    """NAEHER_VORN_V1, rein: 2 = der Name traegt den Teil (erste Wortgruppe), 1 = nur die Stelle (oben, unten), 0 = nichts; ein Gegenwort zaehlt wie nichts."""
    A = _A()
    t = A._falte('%s %s' % (((Z.get(x) or {}).get('attributes') or {}).get('friendly_name') or '', str(x).split('.', 1)[-1].replace('_', ' ')))
    G = A._gruppen(e.get('woerter'))
    if not G or any(A._nennt(w, t) for g in A._gruppen(e.get('gegen_woerter')) for w in g):
        return 0
    return 2 if any(A._nennt(w, t) for w in G[0] + NAEHER.get(k, [])) else 1 if any(A._nennt(w, t) for g in G[1:] for w in g) else 0


def haus_regeln(KAT, antworten, wahl, kennwerte, fehlt=(), Z=None, netz=None, regler=False, weg=(), alle=False):
    """HAUS_REGELN_V1, rein: die Regeln, die in diesem Haus wirken -> [wie angaben(), dazu 'heute' (die Zahl, die jemand angegeben hat, sonst None) und 'gilt' (heute, sonst die
    Vorgabe; None: ohne Angabe gilt q['folge'])]. kennwerte: {platz.kennwert: Zahl} des Hauses. netz: Ziel netz_fuer_wp.
    regler: das Haus hat den eigenen Regler regler.haus_mittel_normal_c in Home Assistant. weg: plaetze_weg. Was hier nichts bewegt, steht nicht da (regel_wirkt); alle: doch, fuer die Vorgaben beim Leeren."""
    if not HAUS_REGELN or hausbild() is None:
        return []
    Q, KW, L = {(q['platz'], q['kennwert']): q for q in angaben(KAT, antworten, wahl, fehlt, Z, regeln=True)}, kennwerte or {}, []
    for p, n, vor in REGELN:
        q = Q.get((p, n)); wirkt = q is not None and p not in weg and (alle or regel_wirkt(p, n, antworten, KW, netz, regler, weg))
        if not wirkt:
            continue
        if wirkt in REGELN_GRUND:
            q = dict(q, grund=REGELN_GRUND[wirkt])
        w = KW.get('%s.%s' % (p, n))
        w = w if isinstance(w, (int, float)) and not isinstance(w, bool) else None
        soll, tief = KW.get('haus.raum_soll_c'), KW.get('haus.raum_min_c')
        if n == 'raum_min_c' and isinstance(soll, (int, float)):   # wie basis.anlage.haus_wunsch()
            vor = soll - (REGELN[0][2] - vor)
        ab = KW.get('zusatzakku.schutz_pct')
        if p == 'zusatzakku' and n != 'schutz_pct' and isinstance(ab, (int, float)):   # NACHLADEN_GRENZEN_V1: wie Verteiler ss_notgrenze und ss_kennwerte
            vor = None if n == 'nachladen_bis_pct' else int(ab / 2) if float(ab / 2).is_integer() else ab / 2
        if n == 'raum_soll_c' and isinstance(tief, (int, float)):
            vor = max(vor, tief)
        L.append(dict(q, heute=w, gilt=vor if w is None else w, vorgabe=vor))
    return L


def regel_wirkt(p, n, antworten, KW, netz=None, regler=False, weg=()):
    """HAUS_REGELN_V1 (dritter und vierter Gegenleser 24.12.2026, am Verteiler gemessen), rein: bewegt der Kennwert n am Platz p in diesem Haus etwas? -> True | False | ein Wort aus REGELN_GRUND
    (er bewegt etwas, aber nicht so, wie der uebliche Satz sagt). Was der Plan nicht liest, steht nicht auf der Seite:
    - Wunschtemperatur: verschiebt den geschaetzten Bedarf; der Verbrauch im Jahr enthaelt die Raumtemperatur schon (waermefelder normal_wunsch). Daneben zaehlt sie nur noch fuer die untere Grenze,
      wenn die niemand genannt hat, und nach einem Urlaub.
    - Untere Grenze: Mit Holz wartet das Haus auf Sonne, bis es so kalt ist, solange die Waermepumpe kein Netz nehmen darf (Verteiler RAUM_NETZ_V1). Hat das Haus einen eigenen Regler, zaehlt nur der.
    - Warmwasser zu kalt: danach rufen Waermepumpe und Holz; am Thermostat und mit Heizstab aendert die Zahl nur eine Anzeige. Der Plan kappt sie 2 K unter dem, was die Waermepumpe im Speicher schafft.
      Haengt der Speicher am Pufferspeicher, sind das 8,5 K unter ihrem Ladeziel: unter REGEL_WW_ZIEL_C bewegt keine uebliche Zahl etwas.
    - Pufferspeicher hoechstens: Die Waermepumpe laedt nur bis zu ihrem Ladeziel. Ohne Pufferspeicher zaehlen ihre Zeiten nur, wenn die App sie anheben kann (wp_hebt)."""
    da = set(baum(antworten)[0]) - set(weg)
    kette = lambda i: set(hb_kette(antworten, i)) & da if i in da else set()   # noqa: E731
    steht, hebt = KW.get('%s.%s' % (p, n)) is not None, wp_hebt(antworten, KW, weg)
    if n in ('raum_soll_c', 'raum_min_c'):
        wartet = 'holzkessel' in da and (netz in (None, 'nie') or 'waermepumpe' not in da)
        if regler:
            return False
        if n == 'raum_min_c':
            return True if wartet else 'kaum_grenze' if steht else False
        if KW.get('haus.heizwaerme_kwh_jahr') is None or KW.get('haus.verlust_kw_k') is not None:
            return 'schaetzung'
        return False if not steht else True if wartet and KW.get('haus.raum_min_c') is None else 'kaum_wunsch'
    if (p, n) == ('warmwasser', 'min_c'):
        puffer = 'speicher' in (baum_kennwerte(antworten, da).get('puffer') or {})
        macht = {i for i in ('waermepumpe', 'holzkessel') if 'warmwasser' in kette(i) or puffer and 'puffer' in kette(i)}
        if 'waermepumpe' in macht and 'warmwasser' not in kette('waermepumpe'):
            z = KW.get('waermepumpe.ziel_c')
            return 'warmwasser_wp' if (ladeziel_ohne(KW.get('haus.vorlauf_frost_c'), KW.get('puffer.max_c')) if z is None else z) >= REGEL_WW_ZIEL_C else False
        return 'warmwasser_wp' if 'waermepumpe' in macht else bool(macht)
    if (p, n) == ('puffer', 'max_c'):
        return any('puffer' in kette(i) for i in ('holzkessel', 'heizstab', 'solarthermie'))
    if (p, n) == ('waermepumpe', 'aufnahme_kw'):
        return hebt == 'strom' and 'puffer' not in weg   # mit einem Pufferspeicher ohne Fuehler fragen die Angaben nicht nach den Hoechsttemperaturen, sie allein bewegt dann nichts
    if n in ('raum_max_c', 'ww_max_c'):
        return hebt not in (None, 'nie')
    return hebt in (None, 'ja') if p == 'waermepumpe' else True


def wp_hebt(antworten, KW, weg=()):
    """HAUS_REGELN_V1, rein: eine Waermepumpe ohne Pufferspeicher heizt nach ihrer eigenen Regelung, die App hebt sie nur an (Verteiler direkt_anhebung). -> None: sie hat einen Pufferspeicher
    (oder es gibt sie nicht); sonst, was dafuer schon da ist: 'nie' (ohne PV), 'strom' (Stromaufnahme unbekannt), 'grenze' (keine Hoechsttemperatur), 'ja'. Ihre Zeiten zaehlen nur bei 'ja'.
    weg: Plaetze, die ohne Messwert aus dem Plan fallen (plaetze_weg)."""
    da = set(baum(antworten)[0]) - set(weg)
    if 'waermepumpe' not in da or 'puffer' in da and 'puffer' in hb_kette(antworten, 'waermepumpe'):
        return None
    if 'pv' not in da:
        return 'nie'
    if KW.get('waermepumpe.aufnahme_kw') is None:
        return 'strom'
    return 'grenze' if KW.get('haus.raum_max_c') is None and KW.get('warmwasser.ww_max_c') is None else 'ja'


def ruhe_da(KAT, antworten, kennwerte=None, weg=()):
    """HAUS_REGELN_V1, rein: fragt die Seite nach den Ruhezeiten der Waermepumpe? Nur, wo es eine gibt, diese Fassung sie einplanen kann und sie etwas bewegen (regel_wirkt)."""
    return HAUS_REGELN and hausbild() is not None and RUHE[0] not in weg and regel_wirkt(RUHE[0], RUHE[1], antworten, kennwerte or {}, weg=weg) and RUHE[1] in ((((KAT.get('plaetze') or {}).get(RUHE[0]) or {}).get('kennwerte')) or {}) and bool(hb_angabe(antworten, RUHE[0], RUHE[1], RUHE[0]))


def pause_da(KAT, antworten, regler=False, weg=()):
    """HEIZPAUSE_V1, rein: fragt die Seite nach der Heizpause? Nur mit Haus und Pufferspeicher im Plan. regler: das Haus rechnet mit den eigenen Reglern in Home Assistant (wie haus_regeln)."""
    return HAUS_REGELN and hausbild() is not None and not regler and {PAUSE[0], 'puffer'} <= set(baum(antworten)[0]) - set(weg) and PAUSE[1] in ((((KAT.get('plaetze') or {}).get(PAUSE[0]) or {}).get('kennwerte')) or {})


def ruhe_lesen(t):
    """HAUS_REGELN_V1, rein: '22:00-06:00, 13 bis 15 Uhr' -> [['22:00', '06:00'], ['13:00', '15:00']]; '' -> []; None: nicht lesbar (Beginn gleich Ende auch)."""
    L = []
    for x in [x for x in re.split(r'\s*(?:[,;]|\bund\b)\s*', str(t or '').strip()) if x]:
        m = re.match(r'^(\d{1,2})(?:[:.](\d{2}))?\s*(?:Uhr)?\s*(?:-|\u2013|bis)\s*(\d{1,2})(?:[:.](\d{2}))?\s*(?:Uhr)?$', x, re.I)
        if not m:
            return None
        a, b = ((int(m.group(i)), int(m.group(i + 1) or 0)) for i in (1, 3))
        if b == (24, 0):
            b = (0, 0)
        if a[0] > 23 or b[0] > 23 or a[1] > 59 or b[1] > 59 or a == b:
            return None
        L.append(['%02d:%02d' % a, '%02d:%02d' % b])
    return L if len(L) <= RUHE_FENSTER else None


def ruhe_text(F):
    """HAUS_REGELN_V1, rein: Fenster -> '22:00-06:00, 13:00-15:00' (so steht es im Feld)."""
    return ', '.join('%s-%s' % (x[0], x[1]) for x in F or () if isinstance(x, (list, tuple)) and len(x) == 2)


def ruhe_stunden(F):
    """HAUS_REGELN_V1, rein: so viele Stunden am Tag decken die Fenster ab (Ueberlappung zaehlt einmal)."""
    m = lambda s: int(s[:2]) * 60 + int(s[3:])   # noqa: E731
    return sum(any((m(a) <= i < m(b)) if m(a) < m(b) else (i >= m(a) or i < m(b)) for a, b in F or ()) for i in range(0, 1440, 5)) / 12.0


def ruhe_weich(F, wo=RUHE):
    """HAUS_REGELN_V1, rein: bleibt der Waermepumpe wenig Zeit? -> der Satz, den die Seite einmal zeigt, sonst None."""
    h = ruhe_stunden(F)
    return None if h <= RUHE_VIEL_H else 'dann bleiben der Heizung im Haus am Tag nur %s Stunden' % _zahl_text(round(24 - h, 1)) if wo == PAUSE else 'dann bleiben der W\u00e4rmepumpe am Tag nur %s Stunden. An kalten Tagen reicht das meist nicht' % _zahl_text(round(24 - h, 1))


def ruhe_zu_viel(F):
    """HAUS_REGELN_V1, rein: liessen die Zeiten der Waermepumpe zu wenig am Stueck frei (basis.anlage ZEITEN_FREI_MIN, dieselbe Pruefung wie in der App)?"""
    return bool(F) and _A()._kennwert_fehler(RUHE[1], F, {RUHE[1]: {'zeiten': True}}) is not None


def ruhe_selbst(antworten, netz, steller=None, sperrt=False, weg=()):
    """HAUS_REGELN_V1, rein: kann die Waermepumpe in der Ruhezeit trotzdem anspringen? Nur, wer sie sperren kann, haelt sie an: der eigene Treiber des Standorts und ihre
    Griffe in Home Assistant, wenn einer davon sie anhaelt (sperrt: ruhe_sperrt). evcc gibt nur frei. Ohne Pufferspeicher und mit dem Ziel "Grundbedarf" regelt sie sich selbst, die App hebt nur nicht an."""
    return netz == 'grundbedarf' or 'puffer' in weg or 'puffer' not in hb_kette(antworten, RUHE[0]) or not (steller == 'eigen' or steller == 'ha_profil' and sperrt)


def ruhe_sperrt(Z, L):
    """HAUS_REGELN_V1, rein: haelt einer der Sperr-Griffe L ([Setzung]) die Waermepumpe wirklich an? Wer nur die Heizkurve senkt, sperrt sie nicht (griff_sperrt)."""
    return any(isinstance(S, dict) and isinstance(S.get('entity'), str) and griff_sperrt(Z, S['entity'], S) <= 1 for S in L or ())


def ruhe_eintragen(S, F, wo=RUHE):
    """HAUS_REGELN_V1, rein: Entwurf S -> Entwurf mit den Zeiten F am Platz und Kennwert wo (RUHE, PAUSE); None: nichts dazu gesagt, S bleibt."""
    if F is None or not any(d.get('platz') == wo[0] for d in S.get('dinge') or []):
        return S
    S2 = json.loads(json.dumps(S))
    for d in S2['dinge']:
        if d.get('platz') == wo[0]:
            d.setdefault('kennwerte', {})[wo[1]] = [list(x) for x in F]
    return S2


def zeiten_da():
    """PREIS_ZEITEN_V1: kann diese Fassung einen Preis nach Uhrzeit rechnen?"""
    return ZEITEN_FRAGE and hasattr(_preis_modul(), 'zonen_fehler')


def preis_fest_eid():
    """PREIS_ZEITEN_V1: die Quelle, unter der die App einen festen Preis mit Fenstern selbst bildet (in Home Assistant gibt es sie nicht), oder None."""
    return getattr(_preis_modul(), 'FEST_EID', None) if zeiten_da() else None


def _preis_da(w, lo=1):
    """Eine Zahl in ct/kWh pruefen -> None (gut) | 'leer' | 'bereich' | 'euro' (0,32 heisst 32 Cent)."""
    if isinstance(w, bool) or not isinstance(w, (int, float)):
        return 'leer'
    return 'euro' if 0 < w < 1 else None if lo <= w <= 200 else 'bereich'


def zeiten_form(tag, nacht, fenster, wochenende=False):
    """PREIS_ZEITEN_V1, rein: Tag- und Nachtpreis (ct/kWh), die Zeiten des Nachtpreises als Text und ob er am Wochenende den ganzen Tag gilt -> (Form der Preis-Rolle oder None,
    {feld: art}). Weiches (ZEITEN_WEICH) steht neben der Form. Text, der sich nicht lesen laesst: art 'fenster'."""
    m = _preis_modul()
    F = {k: a for k, a in (('tag', _preis_da(tag, PREIS_TAG_AB)), ('nacht', _preis_da(nacht, 0))) if a}
    tag, nacht = (round(w, 4) if isinstance(w, float) else w for w in (tag, nacht))   # genauer rechnet kein Tarif, und nur so findet zeiten_aus die Eingabe wieder
    if not F and abs(nacht - tag) > 100:   # weiter geht kein Fenster
        F['nacht'] = 'bereich'
    elif not F and tag == nacht:
        F['nacht'] = 'gleich'
    elif not F and nacht > tag:
        F['nacht'] = 'nacht_teurer'
    W = []
    try:
        W = m.fenster_text(fenster)
    except ValueError:
        F['fenster'] = 'fenster'
    if not W and not wochenende:
        F.setdefault('fenster', 'leer')
    if any(a not in ZEITEN_WEICH for a in F.values()):
        return None, F
    ct = round(nacht - tag, 4)
    Z = [dict({'von': a, 'bis': b, 'ct': ct}, **({'tage': [0, 1, 2, 3, 4]} if wochenende else {})) for a, b in W] + ([{'von': '00:00', 'bis': '24:00', 'ct': ct, 'tage': [5, 6]}] if wochenende else [])
    if m.zonen_fehler(Z):
        return None, dict(F, fenster='ueberschneiden' if 'ueberschneiden' in m.zonen_fehler(Z)[0] else 'fenster')
    return preis_fest_form(tag, Z), F


def preis_fest_form(ct, zonen):
    """PREIS_ZEITEN_V1, rein: fester Preis mit Fenstern -> Form der Preis-Rolle."""
    return {'reihe': 'preis', 'quelle': preis_fest_eid(), 'fest_ct': ct, 'zonen': zonen}


def zeiten_aus(form):
    """PREIS_ZEITEN_V1, rein: Umkehrung von zeiten_form -> {'tag', 'nacht', 'fenster', 'wochenende'}; None, wenn die Form kein Tag- und Nachtpreis ist (die Fenster eines zeitvariablen
    Netzentgelts nennen ihre Quartale, auch wenn es alle sind: netzentgelt_zonen)."""
    Z = (form or {}).get('zonen') if isinstance(form, dict) else None
    if not Z or form.get('fest_ct') is None or len({z['ct'] for z in Z}) != 1 or any('quartale' in z for z in Z):
        return None
    we = [z for z in Z if z.get('tage') == [5, 6]]
    r = {'tag': form['fest_ct'], 'nacht': round(form['fest_ct'] + Z[0]['ct'], 4), 'fenster': ', '.join('%s-%s' % (z['von'], z['bis']) for z in Z if z not in we), 'wochenende': bool(we)}
    return r if (zeiten_form(r['tag'], r['nacht'], r['fenster'], r['wochenende'])[0] or {}).get('zonen') == Z else None


def netzentgelt_zonen(E):
    """PREIS_ZEITEN_V1, rein: die Angaben zum zeitvariablen Netzentgelt E {'art', 'std', 'hoch', 'nied', 'fh', 'fn', 'q'} -> (Fenster, [Hinweis], {feld: art | Satz}). Nur die Art 'ja'
    hat Fenster. Der Satz kommt aus preis_quelle.modul3 und gehoert neben das Feld 'base'."""
    if E.get('art') != 'ja':
        return [], [], {}
    F = {k: a for k in ('std', 'hoch', 'nied') for a in [_preis_da(E.get(k), 0)] if a and (a != 'euro' or k == 'std')}   # ein Niedrigtarif darf unter 1 ct liegen
    m = _preis_modul()
    for k in ('fh', 'fn'):
        try:
            m.fenster_text(E.get(k))
        except ValueError:
            F[k] = 'fenster'
    if F:
        return [], [], F
    try:
        Z, H = m.modul3(E['std'], E['hoch'], E['nied'], E.get('fh'), E.get('fn'), tuple(E.get('q') or ()) or (1, 2, 3, 4))
    except ValueError as x:
        return [], [], {'satz': str(x)}
    return [dict(z, quartale=z.get('quartale') or [i for i, _t in QUARTALE]) for z in Z], H, {}   # die Quartale stehen immer da: daran erkennt zeiten_aus, dass es kein Nachtpreis ist


def netzentgelt_lesen(text):
    """PREIS_ZEITEN_V1, rein: die gespeicherte Antwort NETZENTGELT_ID -> dict (leer, wenn unlesbar)."""
    try:
        E = json.loads(text) if isinstance(text, str) and text else {}
    except ValueError:
        E = {}
    return E if isinstance(E, dict) and E.get('art') in [w for w, _t in NETZENTGELT_ARTEN] else {}


def netzentgelt_schreiben(E):
    """Umkehrung von netzentgelt_lesen: nur, was die Art braucht."""
    return json.dumps({k: E[k] for k in (('art', 'std', 'hoch', 'nied', 'fh', 'fn', 'q') if E.get('art') == 'ja' else ('art',)) if E.get(k) not in (None, '', [])}, ensure_ascii=True, separators=(',', ':'))


def preis_zonen_heute(NM):
    """PREIS_ZEITEN_V1, rein: Umrechnungen des Standorts -> (Form des festen Preises mit Fenstern oder None, Fenster der Preis-Rolle)."""
    f = (NM or {}).get(PREIS_ROLLE)
    f = f if isinstance(f, dict) else {}
    Z = f.get('zonen') if isinstance(f.get('zonen'), list) else []
    return (json.loads(json.dumps(f)) if f.get('fest_ct') is not None else None), json.loads(json.dumps(Z))


def preis_zeiten_eintragen(KAT, S, fest=None, zonen=()):
    """PREIS_ZEITEN_V1, rein: Entwurf S -> Entwurf, dessen Preis-Rolle nach Uhrzeit rechnet. fest = Form eines festen Preises mit Fenstern (Tag- und Nachtpreis, fester Preis mit
    zeitvariablem Netzentgelt): die Rolle liest sie, einen Sensor braucht sie nicht. Sonst zonen: die Fenster zur Preisreihe, die der Entwurf schon hat; ohne sie faellt ein altes
    Fenster weg. Passt die Form nicht, bleibt S."""
    N, e = _A()._norm, KAT['eintraege'].get(PREIS_ROLLE) or {}
    S2 = json.loads(json.dumps(S))
    d = next((x for x in S2.get('dinge') or [] if x.get('platz') == e.get('platz')), None)
    if d is None or not zeiten_da():
        return S
    NM, R, fe = S2.setdefault('normierung', {}), d.setdefault('rollen', {}), e.get('feld')
    f = dict(fest) if fest else dict(NM.get(PREIS_ROLLE) or ({'reihe': 'preis', 'quelle': R[fe]} if isinstance(R.get(fe), str) else {}))
    if not fest:
        if not f.get('quelle') or not (zonen or f.get('zonen')):
            return S
        f.pop('zonen', None)
        if zonen:
            f['zonen'] = [dict(z) for z in zonen]
    if N.pruefe_form(PREIS_ROLLE, f, e):
        return S
    NM[PREIS_ROLLE], R[fe] = f, N.norm_eid(PREIS_ROLLE, e)
    if fest and e.get('ersatz_kennwert'):   # dieselbe Zahl steht als fester Preis da: eine zweite von frueher (der Durchschnitt) waere eine zweite Wahrheit
        d.setdefault('kennwerte', {})[e['ersatz_kennwert']] = f['fest_ct']
    if PREIS_ROLLE in (S2.get('umkehren') or []):
        S2['umkehren'] = [x for x in S2['umkehren'] if x != PREIS_ROLLE]
    return S2


def zonen_text(Z):
    """PREIS_ZEITEN_V1, rein: Fenster in Worten -> '16:45 bis 20:15 Uhr 3,6 ct mehr, 23:45 bis 04:45 Uhr 6,2 ct weniger (Januar bis M\u00e4rz, Oktober bis Dezember)'."""
    J = {}
    for z in Z or ():
        J.setdefault((tuple(z.get('quartale') or ()), tuple(z.get('tage') or ())), []).append(z)
    def wann(z):
        return 'ganztags' if (z['von'], z['bis']) == ('00:00', '24:00') else '%s bis %s Uhr' % (z['von'], z['bis'])
    T = []
    for (q, t), L in J.items():
        x = ', '.join('%s %s ct %s' % (wann(z), _zahl_text(round(abs(z['ct']), 2)), 'mehr' if z['ct'] > 0 else 'weniger') for z in L)
        w = [n for i, n in QUARTALE if i in q and len(q) < len(QUARTALE)] + ([] if not t else ['Montag bis Freitag'] if t == (0, 1, 2, 3, 4) else ['am Wochenende'] if t == (5, 6) else ['an %d Tagen der Woche' % len(t)])
        T.append(x + (' (%s)' % ', '.join(w) if w else ''))
    return ', '.join(T)


def zeiten_text(S):
    """PREIS_ZEITEN_V1, rein: Entwurf oder Standort -> [Satz] fuer den Abschluss."""
    fest, Z = preis_zonen_heute((S or {}).get('normierung'))
    if not Z:
        return []
    if fest and zeiten_aus(fest):
        x = zeiten_aus(fest)
        return ['Strompreis: %s ct je kWh am Tag, %s ct in der Nacht (%s).' % (_zahl_text(x['tag']), _zahl_text(x['nacht']), ', '.join([w + ' Uhr' for w in [x['fenster'].replace('-', ' bis ')] if x['fenster']] + (['am Wochenende ganztags'] if x['wochenende'] else [])))]
    return (['Strompreis: %s ct je kWh.' % _zahl_text(fest['fest_ct'])] if fest else []) + ['Zeitvariables Netzentgelt: %s.' % zonen_text(Z)]


def dach_kwp(andere):
    """EINSPEISE_FRAGE_V1, rein: Leistung aller Modulflaechen aus {platz.kennwert: Zahl} -> kWp oder None (die Prognose kommt dann von woanders)."""
    w = [x for k, x in (andere or {}).items() if re.match(r'^pv\.dach\d+_kwp$', str(k)) and isinstance(x, (int, float)) and not isinstance(x, bool)]
    return round(sum(w), 2) or None


def angabe_heute(p, n, w):
    """EINSPEISE_FRAGE_V1, rein: was im Feld steht -- "keine Grenze" ist ein leeres Feld."""
    return None if (p, n) in ANGABEN_OHNE and isinstance(w, (int, float)) and w >= ANGABEN_OHNE[(p, n)] else w


def einspeise_akku(st, plaetze, neu, griffe=()):
    """EINSPEISE_FRAGE_V1, rein: steht jetzt eine Grenze (oder Zeit ohne Verguetung) da, fuer die die App den Akku nicht zurueckhalten kann? -> Satz oder ''. Dazu muss sie seine
    Ladeleistung begrenzen koennen (Verteiler einsp_drossel, griffe = was am Geraet eingerichtet ist); ein eigener Treiber kann es. st = wer den Hausakku heute stellt; unbekannt: kein Satz."""
    N = (neu or {}).get('netz') or {}
    an = (angabe_heute('netz', 'einspeise_grenze_kw', N.get('einspeise_grenze_kw')) is not None) or N.get('einspeisung_null_negativ') == 1
    if not an or 'hausakku' not in (plaetze or ()) or st in (None, 'eigen') or (st == 'ha_profil' and 'laden_grenze' in (griffe or ())):
        return ''
    return '\nF\u00fcr die Mittagssonne Platz im Hausakku lassen kann die App hier nicht: Dazu m\u00fcsste sie seine Ladeleistung begrenzen k\u00f6nnen. Ger\u00e4te legt sie trotzdem in diese Stunden.'


def akku_quelle(f):
    """AKKU_MEHRERE_V1 (23.12.2026, Pruefbericht B11: zwei Akkus an einem Wechselrichter, nur einer war waehlbar, der andere zaehlte als Verbrauch des Hauses), rein: die Quelle einer
    Haelfte -> entity, mehrere mit + verbunden, '' ohne."""
    f = f if isinstance(f, dict) else {}
    return f['quelle'] if isinstance(f.get('quelle'), str) else '+'.join(f['summe']) if isinstance(f.get('summe'), list) and all(isinstance(x, str) for x in f['summe']) else ''


def werte_jetzt(KAT, S, Z, rollen):
    """HAUS_PROBE_V1, rein: {Rolle: Leistung jetzt in W} fuer die Rollen, die Entwurf S hat; None, wenn eine davon gerade keinen Wert liefert."""
    K, NM, P = KAT['eintraege'], S.get('normierung') or {}, {d.get('platz'): d for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    W = {}
    for k in rollen:
        w = ((P.get(K[k]['platz']) or {}).get('rollen') or {}).get(K[k]['feld']) if k in K else None
        if not w:
            continue
        L = [_wert_in_w({'x': norm_zustand(KAT, k, NM[k], Z)}, 'x')] if isinstance(NM.get(k), dict) else [_wert_in_w(Z, x) for x in (w if isinstance(w, list) else [w])]
        if None in L:
            return None
        W[k] = sum(L)
    return W


def akku_probe(KAT, S, Z):
    """AKKU_KOSTEN_V1 (23.12.2026), rein: meldet der Wechselrichter seinen Ausgang (pv.ac_w), steckt ein Akku am selben Geraet darin: Ausgang = PV + Entladen - Laden. Passt das nur
    andersherum, heisst Plus wohl das andere -> (Satz, False), sonst (None, True). Haengt der Akku nicht daran, passt beides gleich schlecht: kein Satz."""
    W = werte_jetzt(KAT, S, Z, ('pv.w', 'pv.ac_w') + AKKU_HALB)
    if W is None or len(W) < 4:
        return None, True
    a, d = W['akku.entlade_w'] - W['akku.lade_w'], W['pv.ac_w'] - W['pv.w']
    if abs(a) < max(300.0, 0.2 * abs(W['pv.w'])) or abs(d + a) > 0.35 * abs(a) or abs(d - a) < 1.5 * abs(a):   # die Verluste des Wechselrichters (rund 4 % der PV) duerfen keinen Akku vortaeuschen
        return None, True
    w = lambda x: _zahl_text(int(round(abs(x), -1)))   # noqa: E731
    return 'Der Hausakku %s gerade mit %s W, der Wechselrichter gibt aber %s W ab, bei %s W aus der PV. Wahrscheinlich ist es andersherum: %s.' % (
        'entl\u00e4dt' if a > 0 else 'l\u00e4dt', w(a), w(W['pv.ac_w']), w(W['pv.w']), 'Beim Hausakku hei\u00dft Plus dann das andere' if akku_halb_plus(akku_formen(S)) is not None
        else 'Laden und Entladen sind dann vertauscht'), False


def wp_allein(antworten):
    """NIE_ALLEIN_V1 (23.12.2026, Messung an Zufallshaeusern: der Raum faellt im Winter auf 10 bis 15 Grad), rein: heizt nach den Antworten ausser der Waermepumpe nichts das ganze Haus?
    Ein Ofen im Raum zaehlt nicht. Ohne Antworten zum Haus False: dann weiss es niemand."""
    if not hb_da(antworten):
        return False
    h = set(hausbild().aus_text(antworten).get('heizung') or ())
    return 'wp' in h and not h - {'wp', 'ofen'}


def ww_nur_wp(antworten):
    """NIE_WASSER_V1, rein: macht nach den Antworten nur die Waermepumpe das Duschwasser, obwohl die Raeume noch eine andere Heizung haben? Dann bleibt es mit "Nie" an Tagen ohne Sonne kalt."""
    if not hb_da(antworten):
        return False
    a = hausbild().aus_text(antworten)
    h, w = set(a.get('heizung') or ()), set(a.get('warmwasser') or ())
    z = h & set(hausbild().ZENTRAL)
    bw = set(a.get('boiler_wer') or (z if 'heizung' in w and a.get('puffer') != 'ja' and len(z) == 1 else ()))   # nicht gefragt, weil eindeutig (wie hausbild.haus)
    return 'wp' in h and not w - {'heizung', 'kombi'} and bw == {'wp'} and not {'boiler', 'wo'} & set(a.get('stab') or ())   # ein Heizstab im Boiler macht es auch


def zahl_ueblich(p, n, w, andere=None):
    """ZAHL_UEBLICH_V1, rein: erlaubt, aber weit weg vom Ueblichen -> der Satz dazu, sonst None. Am Akku zaehlt die Leistung gegen seine Groesse, am Wechselrichter gegen die Module."""
    if (p, n) not in ZAHL_UEBLICH or not isinstance(w, (int, float)) or isinstance(w, bool):
        return None
    u, o, text = ZAHL_UEBLICH[(p, n)]
    kap, kwp = (andere or {}).get('hausakku.kap_kwh'), dach_kwp(andere)
    if n in ('lade_kw', 'entlade_kw') and isinstance(kap, (int, float)) and zahl_ueblich('hausakku', 'kap_kwh', kap) is None:
        u, o, text = kap * 0.101, kap * 1.5, '%s bis %s kW bei einem Akku mit %s kWh' % (_zahl_text(round(kap * 0.3, 1)), _zahl_text(kap), _zahl_text(kap))
    elif n == 'pv_wr_kw' and kwp:
        u, o, text = kwp * 0.3, kwp * 2, '%s bis %s kW bei Modulen mit %s kWp' % (_zahl_text(round(kwp * 0.6, 1)), _zahl_text(round(kwp * 1.2, 1)), _zahl_text(kwp))
    return None if u <= w <= o else '%s %s, das ist sehr %s. \u00dcblich sind %s' % (_zahl_text(w), 'Liter' if n == 'volumen_l' else 'Quadratmeter' if n == 'flaeche_m2' else 'W' if n == 'grundlast_w' else 'kWh' if '_kwh' in n else 'kW',
                                                                                   'wenig' if w < u else 'viel', text)


def hk_nein(antworten):
    """HK_FRAGE_V1 -> {Stellweg}: die Heizkurven, zu denen der Mensch Nein gesagt hat. Ohne Antwort (alte Antworten, CLI-Raten) keine. Rein."""
    return {a_ for a_, fid_, _kn, _t in HK_FRAGEN if HK_FRAGE and (antworten or {}).get(fid_) == 'nein'}


def ladeziel_ohne(vorlauf, max_c=None):
    """LADEZIEL_VORLAUF_V1, rein: das Ladeziel, mit dem der Verteiler ohne Angabe rechnet (vt_01 ladeziel_vorgabe)."""
    return WP_ZIEL_C[0] if vorlauf is None else max(WP_ZIEL_C[0], min(WP_ZIEL_C[1], vorlauf + 5, max_c or WP_ZIEL_C[1]))


def nur_wp_am_puffer(antworten):
    """LADEZIEL_GEMESSEN_V1, rein: heizt allein die Waermepumpe den Pufferspeicher? Nur dann ist seine Temperatur ihre. Ein Heizstab am Thermostat und "Weiss ich nicht" zaehlen als fremde Waerme."""
    if not (antworten and hb_da(antworten)):
        return False
    H = hb_standort(antworten)[1]
    return {k['von'] for k in H['kanten'] if k['nach'] == 'puffer'} == {'waermepumpe'} and not {'stab', 'solar'} & set(H['offen'])


def ladeziel_gemessen(ziel, andere, antworten=None):
    """LADEZIEL_GEMESSEN_V1, rein: Ladeziel ziel (None = keine Angabe) gegen das, was Home Assistant mit laufender Waermepumpe im Pufferspeicher oben gemessen hat (andere: gemessen.puffer_hoch_c
    = so warm wurde er, gemessen.puffer_meist_c = so warm wurde er an den meisten Tagen) -> der Satz, wenn das Ladeziel weit darueber liegt oder, wo nur sie ihn heizt, weit darunter, sonst None.
    Nur eine Frage: bei mildem Wetter war mehr vielleicht nicht noetig. Reicht das Ladeziel fuer den angegebenen Vorlauf bei Frost, ist zu wenig kein Schaden."""
    A = andere or {}
    zahl = lambda w: isinstance(w, (int, float))
    hoch, meist, v = (A.get(k) for k in (GEMESSEN_VOR + 'puffer_hoch_c', GEMESSEN_VOR + 'puffer_meist_c', 'haus.vorlauf_frost_c'))
    if not zahl(hoch) and not zahl(meist):
        return None
    z = ladeziel_ohne(v, A.get('puffer.max_c')) if ziel is None else ziel
    if not zahl(z):
        return None
    if zahl(meist) and z <= meist - LADEZIEL_DARUNTER_K and not (zahl(v) and z >= v + LADEZIEL_DARUNTER_K) and nur_wp_am_puffer(antworten):
        return 'mit der W\u00e4rmepumpe wurde dein Pufferspeicher in den letzten zwei Wochen oben an den meisten Tagen %s \u00b0C warm. %s' % (_zahl_text(meist), (
            'Der Plan nimmt nur %s \u00b0C an, bei Frost bleibt das Haus dann vielleicht zu k\u00fchl. Trag ein, was am Regler der W\u00e4rmepumpe eingestellt ist' if ziel is None else
            'Im Plan l\u00e4dt sie ihn nur bis %s \u00b0C, bei Frost bleibt das Haus dann vielleicht zu k\u00fchl. Sieh am Regler der W\u00e4rmepumpe nach. Ist dort wirklich so wenig eingestellt, lass es so') % _zahl_text(z))
    if not zahl(hoch) or z < hoch + LADEZIEL_DARUEBER_K:
        return None
    return 'mit der W\u00e4rmepumpe kam dein Pufferspeicher in den letzten zwei Wochen oben nur auf %s \u00b0C. %s' % (_zahl_text(hoch), (
        'Der Plan nimmt %s \u00b0C an. Trag ein, was am Regler der W\u00e4rmepumpe eingestellt ist' if ziel is None else 'Sieh am Regler der W\u00e4rmepumpe nach, ob dort wirklich %s \u00b0C eingestellt sind. War mehr nur nicht n\u00f6tig, lass es so') % _zahl_text(z))


def fuellung_gemessen(ladung, andere):
    """KESSEL_V1, rein: die Waerme aus einer Kesselfuellung (ladung = Angabe oder None) gegen die letzten Abbraende (andere: gemessen.fuellung_h = Volllaststunden je Abbrand, Mitte der
    letzten; gemessen.fuellung_n = wie viele; holzkessel.leistung_kw) -> der Satz, wenn nichts oder etwas weit anderes eingetragen ist, sonst None. Nur ein Vorschlag: nachgelegt zaehlt als ein Abbrand."""
    A = andere or {}
    h, n, kw = (A.get(k) for k in (GEMESSEN_VOR + 'fuellung_h', GEMESSEN_VOR + 'fuellung_n', 'holzkessel.leistung_kw'))
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 for x in (h, n, kw)):
        return None
    kwh = int(round(h * kw))
    if kwh < 5 or isinstance(ladung, (int, float)) and FUELLUNG_PASST[0] <= ladung / kwh <= FUELLUNG_PASST[1]:
        return None
    return 'deine letzten %d Abbr\u00e4nde brachten meist rund %d kWh. %s' % (n, kwh, 'Hast du dabei nicht nachgelegt, trag das ein' if ladung is None else 'Hast du dabei nachgelegt, lass es bei %s kWh' % _zahl_text(ladung))


def kessel_da(antworten):
    """KESSEL_V1, rein: heizt hier (auch) ein Kessel, der sich selbst regelt -- Gas, \u00d6l, Pellets oder Fernw\u00e4rme? Nur dann gibt es den Platz heizkessel. Wer noch nach dem alten Fragebaum
    eingerichtet ist, bekommt ihn mit dem n\u00e4chsten "Neu konfigurieren"."""
    if not hb_da(antworten):
        return False
    HB = hausbild()
    return bool(set(HB.aus_text(antworten).get('heizung') or ()) & set(HB.SELBST))


def umgebung_plaetze(PL):
    """KESSEL_V1, rein: die Pl\u00e4tze der Seite umgebung -- die Art umgebung, soweit sie keine eigene Seite hat."""
    eigen = {p for _g, gp in WERTE for p in gp}
    return tuple(p for p in PL if (PL[p] or {}).get('art') == 'umgebung' and p not in eigen)


def haus_jetzt(KAT, S, Z):
    """HAUS_PROBE_V1 (23.12.2026, Pruefbericht B12: eine falsche Antwort auf "Was heisst Plus?" fiel nicht auf), rein: was das Haus nach Entwurf S jetzt braucht, aus den Zustaenden Z ->
    {'haus', 'pv', 'netz', 'akku' (Plus = gibt ab), 'anders' (so viel, zaehlte der Akku andersherum)} in W oder None, wenn ein Wert fehlt oder ein zweiter Speicher mitredet."""
    P = {d.get('platz'): d for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    if not {'netz', 'pv'} <= set(P) or {'zusatzakku', 'pv_zusatzakku'} & set(P) or (P['pv'].get('rollen') or {}).get('ac_w'):
        return None
    W = werte_jetzt(KAT, S, Z, ('netz.w', 'pv.w') + AKKU_HALB)
    if W is None or not {'netz.w', 'pv.w'} <= set(W) or ('hausakku' in P and len(W) < 4):
        return None
    a = W.get('akku.entlade_w', 0.0) - W.get('akku.lade_w', 0.0)
    return {'haus': W['pv.w'] + W['netz.w'] + a, 'pv': W['pv.w'], 'netz': W['netz.w'], 'akku': a, 'anders': W['pv.w'] + W['netz.w'] - a}


def haus_probe(KAT, S, Z):
    """HAUS_PROBE_V1, rein: -> (Satz, geht es auf?) oder (None, True) ohne Werte. Die Werte sind nicht vom selben Moment, darum erst ab einem klaren Minus."""
    H = haus_jetzt(KAT, S, Z)
    if H is None:
        return akku_probe(KAT, S, Z)
    w = lambda x: _zahl_text(int(round(abs(x), -1)))   # noqa: E731
    teile = ['PV %s W' % w(H['pv']), ('Netzbezug %s W' if H['netz'] >= 0 else 'Einspeisung %s W') % w(H['netz'])] + (['Akku %s mit %s W' % ('entl\u00e4dt' if H['akku'] > 0 else 'l\u00e4dt', w(H['akku']))] if abs(H['akku']) >= 5 else [])
    if H['haus'] >= -max(300.0, 0.2 * (abs(H['pv']) + abs(H['netz']))):
        return 'Gegenprobe: Dein Haus braucht gerade rund %s W (%s). Kommt das nicht hin, stimmt meist nicht, was bei einem der Werte Plus hei\u00dft.' % (w(max(H['haus'], 0.0)), ', '.join(teile)), True
    dreh = akku_halb_plus(akku_formen(S)) is not None and H['anders'] >= 0
    return 'Dein Haus br\u00e4uchte gerade %s W weniger als nichts (%s). Das kann nicht sein: %s' % (w(H['haus']), ', '.join(teile), 'Wahrscheinlich hei\u00dft Plus beim Hausakku das andere, andersherum w\u00e4ren es %s W.' % w(H['anders']) if dreh
                                                                                                                   else 'Bei einem der Werte hei\u00dft Plus wohl das andere, oder er misst etwas anderes.'), False


def akku_formen(S):
    """HAUS_PROBE_V1, rein: die Formen von Laden und Entladen im Entwurf."""
    return {k: f for k, f in (S.get('normierung') or {}).items() if k in AKKU_HALB}


def annahme_text(p, n):
    """ANNAHME_V1, rein: womit die App rechnet, wenn der Mensch diese Zahl nicht kennt ('' ohne Annahme)."""
    w = ANGABEN_ANNAHME.get((p, n))
    return '' if w is None else 'wei\u00dft du es nicht, lass das Feld leer: Dann rechnet die App vorerst mit %s %s%s' % (
        _zahl_text(w), 'Cent' if n.endswith('_ct_kwh') else 'kWh', ' und nach ein paar Tagen mit deinem gemessenen Verbrauch' if n == 'jahresverbrauch_kwh' else '')


def hausbild():
    """HAUSBILD_V1: das Modul basis/hausbild.py (Fragen, Schema, Zuordnung) oder None (Schalter aus, Datei fehlt)."""
    return getattr(_A(), '_hausbild', None) if HAUS_FRAGEN else None


def _pv_modul():
    n = getattr(_A(), '_norm', None)
    return n._reihe_modul('pv') if n is not None and hasattr(n, '_reihe_modul') else None


def _kurven_gleich(a, b):
    """PROGNOSE_WAHL_V1, rein: sagen zwei Kurven {Stunde: Wh} in den Stunden, in denen beide etwas sagen, dasselbe (mindestens drei Stunden Sonne)?"""
    L = [(a[t], b[t]) for t in set(a) & set(b) if a[t] > 0 or b[t] > 0]
    return len(L) >= 3 and all(abs(x - y) <= 0.02 * max(x, y) + 1 for x, y in L)


def _ohne_doppelte(K, ger=None):
    """PROGNOSE_WAHL_V1, rein: {entity: Kurve} einer Integration -> die Entities, die zusammen die ganze Prognose sind. Tage und D\u00e4cher z\u00e4hlen zusammen; dieselbe
    Kurve zweimal und eine Entity, die schon die Summe der anderen ist, z\u00e4hlen nie doppelt. PROGNOSE_GANZ_V1: ger {entity: Ger\u00e4t} -- gleiche Werte an zwei Ger\u00e4ten
    sind zwei D\u00e4cher mit gleicher Lage oder ein doppelt angelegtes (_gleiche): beide bleiben, das wei\u00df nur der Mensch."""
    ger, q = ger or {}, []
    for e in K:
        if not any(_kurven_gleich(K[e], K[x]) and (not ger.get(e) or not ger.get(x) or ger[e] == ger[x]) for x in q):
            q.append(e)
    for e in list(q):
        O = [x for x in q if x != e and set(t for t, w in K[x].items() if w > 0) & set(t for t, w in K[e].items() if w > 0)] if e in q else []
        if len(O) > 1:
            S = {}
            for x in O:
                for t, w in K[x].items():
                    S[t] = S.get(t, 0) + w
            if _kurven_gleich(K[e], S):
                q = [x for x in q if x not in O]
    return q


def _gleiche(K, q):
    """PROGNOSE_GANZ_V1, rein: die Entities aus q, deren Werte eine fr\u00fchere aus q schon genauso nennt."""
    return [e for i, e in enumerate(q) if any(_kurven_gleich(K[e], K[x]) for x in q[:i])]


def _prognose_name(e):
    """PROGNOSE_GANZ_V1, rein: die letzten zwei Worte einer Kennung ohne Nummern, jeder Tag als '*': '..._energy_production_today_2' und '..._production_d3' heissen gleich."""
    return tuple([('*' if w in PROGNOSE_TAGWORTE else w) for w in re.sub(r'\d+', '', e.split('.', 1)[-1]).split('_') if w][-2:])


def _sonnenzeiten(T):
    """PROGNOSE_REICHT_V1, rein: Zeiten mit Sonne (s) -> an wie vielen Tagen; dazwischen liegt eine Nacht."""
    T = sorted(T)
    return max(1 + sum(1 for a, b in zip(T, T[1:]) if b - a > 4 * 3600), 1 + int((T[-1] - T[0]) // 86400)) if T else 0   # im hohen Norden ohne Nacht zaehlt die Laenge


def prognose_fehlt(Z, G, i, es):
    """PROGNOSE_GANZ_V1, rein: die Sensoren der Integration i, die so hei\u00dfen wie die Prognose es (ein anderer Tag, ein anderes Dach) und gerade nichts liefern -> [Name].
    W\u00e4hlt man die Prognose jetzt, fehlten sie darin auf Dauer."""
    ent = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    ein = lambda e: ((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement')
    N, U = {_prognose_name(e) for e in es}, {ein(e) for e in es}
    L = [e for e in Z if i and e not in es and e.startswith('sensor.') and (ent.get(e) or {}).get('integration') == i and _prognose_name(e) in N
         and str(Z[e].get('state')).lower() in ('unavailable', 'unknown', 'none', '') and (ein(e) is None or ein(e) in U)]
    return sorted(str((Z[e].get('attributes') or {}).get('friendly_name') or e) for e in L)


def prognose_zweifel(x):
    """PROGNOSE_GANZ_V1, rein: was der Mensch wissen muss, bevor er die Quelle x nimmt -> [Satz]."""
    f = x.get('fehlt') or []
    n = '\u201e%s\u201c' % f[0] + ('' if len(f) < 2 else ' und \u201e%s\u201c' % f[1] if len(f) == 2 else ' und %d weitere' % (len(f) - 1)) if f else ''
    return (['%s %s gerade nichts und %s in dieser Prognose dann auf Dauer. Besser warten, bis alle Sensoren wieder da sind.' % (n, *(('liefert', 'fehlt') if len(f) < 2 else ('liefern', 'fehlen')))] if f else []) \
        + (['Zwei Teile dieser Prognose nennen genau dieselben Werte. Hast du zwei gleiche D\u00e4cher, z\u00e4hlen beide. Ist ein Dach doppelt angelegt, darf nur eines z\u00e4hlen.'] if x.get('gleiche') else [])


def prognose_werte(Z, q):
    """PROGNOSE_WAHL_V1: die Entities q (eine Quelle) -> {'heute', 'rest', 'morgen': kWh oder None, 'tage': so viele ganze Tage ab heute, 'grund'}. Wirft nie."""
    leer = lambda g: {'heute': None, 'rest': None, 'morgen': None, 'tage': 0, 'grund': g}
    m = _pv_modul()
    if m is None:
        return leer('nicht lesbar')
    j, tz = _preis_jetzt()
    try:
        r = m.summe(Z, q, tz)
        if 'grund' in r:
            return leer(r['grund'])
        w = {t: m.tag_kwh(r['wh'], t, j, tz, r['deckung'])[0] for t in ('heute', 'rest', 'morgen')}
        gt = m.ganze_tage(r, j, tz)
        n = len(m.tage(gt, tz)) if gt else 0
        T = sorted(m.tage({t: x for t, x in r['wh'].items() if x > 0}, tz))
        return dict(w, tage=n, grund=None if n else 'die Werte sind von gestern oder \u00e4lter' if T and T[-1] < j.astimezone(tz).date().isoformat() else 'er nennt heute nicht alle Stunden mit Sonne')
    except Exception as x:   # noqa: BLE001
        return leer(type(x).__name__)


def prognose_quellen(Z, G=None):
    """PROGNOSE_WAHL_V1: die Solar-Prognosen mit Stundenwerten in Home Assistant, je Integration eine (ihre Tage und D\u00e4cher zusammengez\u00e4hlt) ->
    [{'name', 'integration', 'q': [entity], 'heute', 'rest', 'morgen', 'tage', 'grund', 'fehlt', 'gleiche'}], evcc zuerst, dann die mit den meisten Tagen. Preise und eigene
    Entities dieser Steuerung z\u00e4hlen nie. PROGNOSE_GANZ_V1: fehlt die Namen der Teile, die gerade nichts liefern; nennen zwei Ger\u00e4te dieselben Werte (gleiche), steht die
    Quelle zweimal da: beide zusammen und nur eines. Wirft nie."""
    m = _pv_modul()
    if m is None or not isinstance(Z, dict):
        return []
    j, tz = _preis_jetzt()
    ent = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    gr = {}
    for c in m.kandidaten(Z, j, tz):
        e = c['entity']
        i = (ent.get(e) or {}).get('integration')
        u = ((Z[e].get('attributes') or {}).get('unit_of_measurement'))
        if i == 'energiesteuerung' or e.startswith(('sensor.energiesteuerung_', 'sensor.es_')) or (u not in ('W', 'kW', 'Wh', 'kWh', 'MWh') and (u or c['form'] in ('reihe', 'watts'))):
            continue
        gr.setdefault((i, None) if i and i not in PROGNOSE_ALLGEMEIN else (None, e), []).append(e)
    L = []
    for (i, _e), es in gr.items():
        K = {e: m.kurve(Z[e], tz)['wh'] for e in es}
        q = _ohne_doppelte(K, {e: (ent.get(e) or {}).get('geraet') for e in es})
        dop = _gleiche(K, q)
        name = PROGNOSE_NAMEN.get(i) or (i.replace('_', ' ').title() if i else (Z[q[0]].get('attributes') or {}).get('friendly_name') or q[0])
        fehlt = prognose_fehlt(Z, G, i, es)
        for n_, q_ in ((name + ', alle D\u00e4cher', q), (name + ', gleiche D\u00e4cher nur einmal', [e for e in q if e not in dop])) if dop else ((name, q),):
            L.append(dict({'name': n_, 'integration': i, 'q': q_, 'fehlt': fehlt, 'gleiche': bool(dop)}, **prognose_werte(Z, q_)))
    return sorted(L, key=lambda x: ('evcc' not in (x['integration'] or ''), -x['tage'], x['name']))


def _kwh_wert(Z, w):
    """PROGNOSE_WAHL_V1: die Summe der Zust\u00e4nde einer Entity oder Liste in kWh oder None."""
    s = 0.0
    for e in (w if isinstance(w, list) else [w]):
        z = (Z or {}).get(e) or {}
        f = {'Wh': 0.001, 'kWh': 1.0, 'MWh': 1000.0}.get((z.get('attributes') or {}).get('unit_of_measurement'))
        try:
            s += float(z.get('state')) * f
        except (TypeError, ValueError):
            return None
    return s if w and math.isfinite(s) else None


def prognose_tagwerte(Z, V, heute, morgen):
    """PROGNOSE_GANZ_V1, rein: die Tageswerte V {rolle: Entity | Liste} neben einer Prognose, die heute und morgen (kWh) nennt -- nur, wenn sie dasselbe sagen.
    Ein Tageswert, der nur eines von zwei D\u00e4chern z\u00e4hlt, lie\u00dfe die App den falschen Faktor lernen: dann lieber keiner."""
    SU = DACH_PROGNOSE[1:]
    for s, e, p in ((SU[0], SU[1], heute), (SU[3], SU[4], morgen)):
        w = _kwh_wert(Z, V.get(s) or V.get(e)) if V.get(s) or V.get(e) else None
        if w is not None and p is not None and abs(w - p) > max(1.0, 0.2 * p):
            return {}
    return dict(V)


def prognose_angebot(KAT, Z, G, wahl, dash=(), heute=None, form=None, evcc=None, dach=False, dash_tage=None):
    """PROGNOSE_WAHL_V1: was auf die Frage 'Woher kommt die Solar-Prognose?' zur Wahl steht. wahl: die Vorschl\u00e4ge der Prognose-Rollen; dash: die Integrationen, deren
    Prognose das Energie-Dashboard von Home Assistant zeigt (ihre Stundenwerte nimmt der Plan von dort), dash_tage: {'heute', 'morgen': kWh} daraus; heute/form: die Rollen des Standorts und die Umrechnung der
    Kurve (Neu konfigurieren); evcc: die Vorschau der App {'tage', 'heute_rest'}, wenn evcc eine Prognose hat; dach: es stehen schon Modulfl\u00e4chen da. ->
    ([{'id', 'art': kurve | evcc | dash | tage | heute | app, 'name', 'rollen': {rolle: Entity}, 'form', 'heute', 'rest', 'morgen', 'tage', 'stunden'}],
    id der Vorwahl oder None, [S\u00e4tze zu dem, was nicht reicht]). Vorgew\u00e4hlt ist, was heute gilt, sonst evcc, sonst die einzige Quelle mit Stundenwerten; zwei gleich
    gute w\u00e4hlt der Mensch. jetzt: so ist es heute eingerichtet; stunden: der Plan hat Stundenwerte, nicht nur eine Zahl je Tag. Rein bis auf die Uhr."""
    ent = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    von = lambda w: {(ent.get(e) or {}).get('integration') for e in (w if isinstance(w, list) else [w]) if e}
    lst = lambda w: list(w) if isinstance(w, list) else [w] if w else []
    KU, SU = DACH_PROGNOSE[0], DACH_PROGNOSE[1:]
    V = {k: w for k, w in (wahl or {}).items() if k in SU and w and all(e in (Z or {}) for e in lst(w))}
    L, nein = [], []
    for i, x in enumerate(prognose_quellen(Z, G)):
        if x['tage'] < 2:
            nein.append('%s: %s' % (x['name'], prognose_zweifel(dict(x, gleiche=False))[0] if x['fehlt'] else 'reicht nur f\u00fcr heute' if x['tage'] else x['grund']))
            continue
        ein = x['q'][0] if len(x['q']) == 1 else None
        su = {k: w for k, w in V.items() if x['integration'] and von(w) == {x['integration']} and w != ein}   # die Tageswerte nur aus derselben Quelle, sonst nimmt die App die Kurve
        su = prognose_tagwerte(Z, su, x['heute'], x['morgen'])
        L.append(dict(x, id='q%d' % i, art='kurve', stunden=True, rollen=dict({KU: ein or _A()._norm.norm_eid(KU, KAT['eintraege'][KU])}, **su), form=None if ein else {'summe': list(x['q']), 'reihe': 'pv'}))
    if prognose_reicht(Z or {}, V) and not any(x['integration'] and von([e for w in V.values() for e in lst(w)]) == {x['integration']} for x in L):
        n = sorted(PROGNOSE_NAMEN.get(i) or i.replace('_', ' ').title() for i in von([e for w in V.values() for e in lst(w)]) if i and i not in PROGNOSE_ALLGEMEIN)
        i_ = von([e for w in V.values() for e in lst(w)])
        L.append({'id': 'tage', 'art': 'tage', 'name': ' und '.join(n) or 'Home Assistant', 'rollen': V, 'form': None, 'stunden': bool(dash), 'gleich': bool(i_) and i_ <= set(dash),
                  'fehlt': sorted({f for i in i_ for f in prognose_fehlt(Z or {}, G, i, [e for w in V.values() for e in lst(w)])}),
                  'heute': _kwh_wert(Z, V.get(SU[0]) or V.get(SU[1])), 'rest': _kwh_wert(Z, V[SU[2]]), 'morgen': _kwh_wert(Z, V.get(SU[3]) or V.get(SU[4])), 'tage': 2})
    nm = lambda I: ' und '.join(sorted(PROGNOSE_NAMEN.get(i) or i.replace('_', ' ').title() for i in I))
    if dash and not any(x.get('gleich') or {x['integration']} == set(dash) for x in L if x['art'] != 'tage' or x['gleich']):   # PROGNOSE_DASH_V1: der Plan nimmt sie von dort, eine Rolle braucht es nicht
        d = dash_tage or {}
        if d.get('heute') is None or d.get('morgen') is None:
            nein.append('%s im Energie-Dashboard: liefert gerade keine Stundenwerte f\u00fcr heute und morgen' % nm(dash))
        else:
            L.append({'id': 'dash', 'art': 'dash', 'name': '%s aus dem Energie-Dashboard' % nm(dash), 'rollen': prognose_tagwerte(Z, {k: w for k, w in V.items() if von(w) <= set(dash)}, d['heute'], d['morgen']), 'form': None, 'stunden': True, 'gleich': True,
                      'heute': d['heute'], 'rest': None, 'morgen': d['morgen'], 'tage': 2})
    for i in sorted({(ent.get(e) or {}).get('integration') for e in (Z or {}) if e.startswith('sensor.') and (Z[e].get('attributes') or {}).get('unit_of_measurement') in ('Wh', 'kWh', 'MWh')} & set(PROGNOSE_NAMEN)):
        if 'evcc' not in i and i not in dash and not any(x.get('integration') == i or x['art'] == 'tage' and i in von([e for w in V.values() for e in lst(w)]) for x in L) and not any(s.startswith(PROGNOSE_NAMEN[i]) for s in nein):
            nein.append('%s: nennt in Home Assistant nur Tageswerte. Trag die Prognose im Energie-Dashboard bei deinen Solarmodulen ein, dann nimmt die App die Stundenwerte von dort' % PROGNOSE_NAMEN[i])
    H = {k: w for k, w in (heute or {}).items() if k in DACH_PROGNOSE and w}
    T = [w for _d, w in sorted(((evcc or {}).get('tage') or {}).items())]
    if len(T) > 1 or H.get(KU) == PROGNOSE_EVCC:
        qs = set(lst(H.get(KU))) | set((form or {}).get('summe') or ())
        L = [x for x in L if 'evcc' not in (x.get('integration') or '') or qs & set(x.get('q') or ())]   # dieselbe Prognose, von Hand in Home Assistant eingeschaltet
        rest = bool((evcc or {}).get('heute_rest'))
        L.insert(0, {'id': 'evcc', 'art': 'evcc', 'name': 'evcc', 'integration': 'evcc', 'rollen': {KU: PROGNOSE_EVCC}, 'form': None, 'stunden': True, 'tage': len(T),
                     'heute': T[0] if T and not rest else None, 'rest': T[0] if T and rest else None, 'morgen': T[1] if len(T) > 1 else None})
    app = {'id': 'app', 'art': 'app', 'name': PROGNOSE_APP_NAME, 'rollen': {KU: PROGNOSE_APP}, 'form': None, 'stunden': True, 'heute': None, 'rest': None, 'morgen': None, 'tage': 8}
    vor = None
    if H.get(KU) in PROGNOSE_EIGEN:
        vor = 'app' if H[KU] == PROGNOSE_APP else 'evcc'
    elif H:
        q = set((form or {}).get('summe') or lst((form or {}).get('quelle'))) or set(lst(H.get(KU)))
        g = next((x for x in L if (x['art'] == 'kurve' and q and set(x['q']) == q or x['art'] in ('tage', 'dash') and not q) and {k: lst(w) for k, w in H.items() if k != KU} == {k: lst(w) for k, w in x['rollen'].items() if k != KU}), None)
        if g is None:
            w = prognose_werte(Z, sorted(q)) if q else None
            g = {'id': 'heute', 'art': 'heute', 'name': 'Wie bisher', 'rollen': H, 'form': form, 'stunden': bool(q or dash), 'tage': w['tage'] if w else 2,
                 'heute': w['heute'] if w else _kwh_wert(Z, H.get(SU[0]) or H.get(SU[1])), 'rest': w['rest'] if w else _kwh_wert(Z, H.get(SU[2])), 'morgen': w['morgen'] if w else _kwh_wert(Z, H.get(SU[3]) or H.get(SU[4]))}
            L = [x for x in L if x['art'] != 'tage' or x['heute'] is None or (x['heute'], x['morgen']) != (g['heute'], g['morgen'])]   # dieselben Zahlen zweimal sind keine Wahl
            L.insert(0, g)
        vor = g['id']
    elif heute is not None and any(x['id'] == 'dash' for x in L):   # ohne eine Rolle gilt heute die aus dem Energie-Dashboard
        vor = 'dash'
    elif dach and not dash:   # die App rechnet heute schon selbst, nur ohne dass es jemand gewaehlt hat (mit einer Prognose im Energie-Dashboard gilt ohne Wahl die)
        vor = 'app'
    elif L:
        g = [x for x in L if x['stunden'] and x.get('gleich', True)]
        g = [x for x in g if 'evcc' in (x.get('integration') or '')][:1] or g
        vor = g[0]['id'] if len(g) == 1 and not prognose_zweifel(g[0]) else None
    return [dict(x, jetzt=bool(H or (dach and not dash) or (heute is not None and vor == 'dash')) and x['id'] == vor) for x in L + [app]], vor, nein


def prognose_pruefen(KAT, Z, G, eid):
    """PROGNOSE_WAHL_V1: eine vom Menschen genannte Entity als Quelle -> (Quelle wie prognose_angebot oder None, [Satz], hart). Geh\u00f6rt sie zu einer Integration mit
    mehreren Tagen oder D\u00e4chern, gilt die ganze Quelle -- ein Dach oder ein Tag allein w\u00e4re zu wenig."""
    KU = DACH_PROGNOSE[0]
    z = (Z or {}).get(eid)
    if z is None:
        return None, ['Diesen Sensor kennt Home Assistant nicht.'], True
    if str(z.get('state')).lower() in ('unknown', 'unavailable', 'none', ''):
        return None, ['Dieser Sensor liefert gerade keinen Wert.'], True
    x = next((x for x in prognose_quellen(Z, G) if eid in x['q']), None)
    if x is None and prognose_tage(Z, eid):   # eine zweite mit denselben Werten, oder ein Dach neben der Summe
        x = dict({'name': (z.get('attributes') or {}).get('friendly_name') or eid, 'integration': None, 'q': [eid]}, **prognose_werte(Z, [eid]))
    if x is None:
        return None, ['Das ist eine einzelne Zahl. Die App braucht Stundenwerte f\u00fcr heute und morgen in den Attributen, so wie sie Solcast, Open-Meteo Solar Forecast oder evcc liefern.'], True
    if x['tage'] < 2:
        return None, ['Er reicht nur f\u00fcr heute. Die App braucht mindestens heute und morgen.' if x['tage'] else 'Er passt gerade nicht: %s.' % x['grund']], True
    ein = x['q'][0] if len(x['q']) == 1 else None
    s = prognose_zweifel(x)
    if max(x['rest'] or 0, x['morgen'] or 0) > PROGNOSE_VIEL_KWH:
        s.append('Morgen k\u00e4men damit %s kWh, das ist f\u00fcr ein Haus sehr viel. Stimmt die Einheit?' % _zahl_text(round(x['morgen'] or x['rest'])))
    elif not (x['morgen'] or 0) + (x['rest'] or 0):
        s.append('Er sagt f\u00fcr heute und morgen gar keine Sonne voraus.')
    return dict(x, id='andere', art='kurve', stunden=True, rollen={KU: ein or _A()._norm.norm_eid(KU, KAT['eintraege'][KU])}, form=None if ein else {'summe': list(x['q']), 'reihe': 'pv'}), s, False


def prognose_app_zustand(tage, eid=PROGNOSE_APP):
    """PROGNOSE_WAHL_V1, rein: {datum: kWh} der Vorschau -> der Zustand, der f\u00fcr die Prognose der App in den Zust\u00e4nden steht (ohne Vorschau ohne Zahl)."""
    T = [w for _d, w in sorted((tage or {}).items())]
    return {'entity_id': eid, 'state': '%.1f' % T[0] if T else 'unknown', 'last_updated': None, 'attributes': {'unit_of_measurement': 'kWh', 'friendly_name': PROGNOSE_APP_NAME if eid == PROGNOSE_APP else 'Solar-Prognose aus evcc', 'tage': dict(tage or {})}}


def prognose_zeile(x, tage=None):
    """PROGNOSE_WAHL_V1, rein: eine Quelle in einer Zeile (Klartext) mit dem, was sie f\u00fcr heute und morgen sagt. tage: die Vorschau der App {datum: kWh}."""
    z = lambda w: _zahl_text(round(w, 1) if w < 10 else round(w))
    h = ' \u2013 so ist es heute' if x.get('jetzt') and x['id'] != 'heute' else ''
    if x['art'] == 'app':
        T = [w for _d, w in sorted((tage or {}).items())]
        return 'Die App rechnet selbst: ' + ('heute %s kWh, morgen %s kWh' % (z(T[0]), z(T[1])) if len(T) > 1 else 'Wetter von Open-Meteo, du nennst deine Modulfl\u00e4chen') + h
    W = [t % z(w) for t, w in (('heute %s kWh', x['heute']) if x['heute'] is not None else ('heute noch %s kWh', x['rest']), ('morgen %s kWh', x['morgen'])) if w is not None]
    return '%s: %s%s' % (x['name'], ', '.join(W) or 'gerade kein Wert', '' if x['stunden'] else ', nur Tageswerte') + h


def hb_da(antworten):
    """HAUSBILD_V1: stehen Antworten der neuen Fragen in antworten?"""
    return isinstance(antworten, dict) and any(isinstance(k, str) and k.startswith(HB_VOR) for k in antworten) and hausbild() is not None


def hb_standort(antworten, ohne=()):
    """HAUSBILD_V1: Antworten -> (Antworten der Fragen, Schema, Standort) aus basis/hausbild.py. ohne = Plaetze, die Home Assistant hier nicht misst. Nur lesen (gemerkt)."""
    HB = hausbild()
    k = (tuple(sorted((x, str(w)) for x, w in antworten.items() if isinstance(x, str) and x.startswith(HB_VOR))), tuple(sorted(ohne)))
    if k not in _HB_C:
        if len(_HB_C) > 300:
            _HB_C.clear()
        a = HB.aus_text(antworten); H = HB.haus(a, ohne)
        _HB_C[k] = (a, H, HB.standort(H))
    return _HB_C[k]


def hb_kette(antworten, i):
    """HAUSBILD_V1: wohin der Erzeuger i seine W\u00e4rme gibt -> ('warmwasser', 'puffer', 'haus' ...), () ohne ihn. Ein Weg ohne Angabe ist der einzige, den es gibt."""
    HB = hausbild(); S = hb_standort(antworten)[2]
    return tuple(x for x in str((HB.knapp(S).get(i) or {}).get('speicher') or '').split(',') if x) or tuple(HB.kette_ohne(i, S['plaetze'])) if i in S['plaetze'] else ()


def hb_alt(antworten):
    """HAUSBILD_V1: was die neuen Antworten am alten Baum hiessen -> {knoten: wert}. Nur, was die App plant (die Fragen der Steller und die Seiten haengen an diesen
    Knoten); was sie nur zeigt, heisst dort nein. Was ein Ladekabel mit Messung ist, stellt niemand."""
    HB = hausbild(); a, _H, S = hb_standort(antworten); pl, KW = S['plaetze'], HB.knapp(S)
    kette = lambda i: hb_kette(antworten, i)
    ja = lambda *p: 'ja' if set(p) <= pl else 'nein'
    hs, hp, ku = 'warmwasser' in kette('heizstab'), 'puffer' in kette('heizstab'), KW.get('puffer') or {}
    if 'warmwasser' in pl:
        ww = 'puffer' if ku.get('speicher') else 'wp' if 'warmwasser' in kette('waermepumpe') else 'strom' if hs and not {'warmwasser'} & set(kette('holzkessel') + kette('solarthermie')) else 'heizung'
    else:
        ww = 'kombi' if ku.get('zapf_kwh_tag') is not None else 'bwwp' if 'bwwp' in (a.get('warmwasser') or ()) else 'nein'
    so, h = kette('solarthermie'), set(a.get('heizung') or ())
    haken = [k for k, an in (('wp', 'waermepumpe' in pl), ('holz', 'holzkessel' in pl), ('heizstab', hp), ('fossil', bool(h & {'gas', 'pellet', 'fern'})), ('direkt', 'strom' in h and not hp)) if an]
    R = {'heizung': heiz_wert(haken)[0], 'warmwasser': ww, 'pv': ja('pv'), 'speicher': 'ja' if pl & {'hausakku', 'zusatzakku'} else 'nein', 'auto': ja('auto'),
         'geraete': 'ja' if 'geraete' in (a.get('strom') or ()) or S['geraete'] else 'nein', 'hausakku': ja('hausakku'), 'zusatzakku': 'ja_pv' if {'zusatzakku', 'pv_zusatzakku'} <= pl else ja('zusatzakku'),
         'puffer': ja('puffer'), 'heizstab': 'ja' if hs else 'nein', 'nebengebaeude': ja('nebengebaeude'),
         'solarthermie': 'beides' if len(so) > 1 else 'ww' if so == ('warmwasser',) else 'puffer' if so else 'nein', HEIZ_WAHL_ID: ','.join(haken)}
    if 'auto' in pl and 'wallbox' not in (a.get('strom') or ()):
        R['adapter.auto'] = 'niemand'
    return R


def hb_ohne(KAT, antworten, wahl, fehlt):
    """HAUSBILD_V1: die Plaetze, die hier ausfallen, weil Home Assistant sie nicht misst (platz_ohne) -> {platz: rolle}, nur geplante."""
    pl = hb_standort(antworten)[2]['plaetze']
    return {p: r for p, r in platz_ohne(KAT, wahl, fehlt).items() if p in pl}


def hb_gefunden(voll, V, PK=()):
    """HAUSBILD_V1: was die Suche traegt -> {frage: [antworten]} (vorgewaehlt) und unter 'hinweis' [(frage, antwort)]. voll {platz: Zahl der Rollen mit einem Wert, der auch als
    Vorbelegung gaelte}. Der Preis nur, wenn eine Preisreihe da ist, deren Preise sich unterscheiden (PK, preis_kandidaten): ein fester Tarif in evcc ist auch eine Reihe."""
    R = {}
    w = [k for k, p in HEIZ_FUND.items() if voll.get(p)]
    if w:
        R['heizung'] = w
    for f, L in HB_FUND:
        w = [k for k, p in L if voll.get(p)]
        if w:
            R[f] = w
    if PK:
        R['vertrag'] = ['dynamisch']
    R['hinweis'] = [(f, k) for f, k, p in HB_HINWEIS_FUND if voll.get(p)]
    return R


def hb_ziel(antworten, stand=None):
    """HAUSBILD_V1: netz_fuer_wp aus den Antworten -> Wert des Ziels oder None (keine geplante Waermepumpe: die Vorgabe). Eine WP, die allein heizt, braucht das Netz -- nie still 'nie'.
    stand = {'plaetze', 'ziel'} (Neu konfigurieren): war die Frage hier nicht zu stellen und heizt dieselbe Anlage, bleibt der Wert von heute.
    ZIEL_BLEIBT_V1: auch, wenn nur etwas dazukommt (Solarmodule, zweite Heizung); und ein Ja zum Netzstrom macht aus dem heutigen 'grundbedarf' nicht still 'nach_preis' -- die Frage unterscheidet beide nicht."""
    a, _H, S = hb_standort(antworten); pl = S['plaetze']
    if 'waermepumpe' not in pl:
        return None
    gefragt = any(f[0] == 'netz' for f in hausbild().offene(hausbild().bereinigen(a)))
    w = set(HB_TEILE[0][3]) | {'pv', 'warmwasser'}
    alt, z = set((stand or {}).get('plaetze') or ()) & w, S['ziele'].get('netz_fuer_wp')
    if not gefragt and stand and stand.get('ziel') and (alt == pl & w or ZIEL_BLEIBT and 'waermepumpe' in alt and alt <= pl):
        return stand['ziel']
    if ZIEL_BLEIBT and gefragt and 'waermepumpe' in alt and (stand.get('ziel'), z) == ('grundbedarf', 'nach_preis'):
        return 'grundbedarf'
    return z


def hb_angabe(antworten, p, n, art):
    """HAUSBILD_V1, rein: fragt die Einrichtung den Kennwert n am Platz p nach den Antworten der neuen Fragen? -> True | False, None ohne sie. Der Weg der W\u00e4rme sagt es."""
    if not hb_da(antworten):
        return None
    pl = hb_standort(antworten)[2]['plaetze']
    art = HB_ANGABE.get((p, n), art)
    if art == 'kombi':
        return 'zapf_kwh_tag' in (hb_standort(antworten)[2]['kennwerte'].get('puffer') or {})
    if art == 'wp_puffer':
        return 'puffer' in hb_kette(antworten, 'waermepumpe')
    if art == 'puffer_haus':
        return {'puffer', 'haus'} <= set(pl)
    if art == 'solar_beide':
        return {'warmwasser', 'puffer'} <= set(hb_kette(antworten, 'solarthermie'))
    if art in ('ww', 'ww_solar', 'ww_wp'):
        an = {i for i in ('holzkessel', 'puffer', 'solarthermie', 'waermepumpe') if 'puffer' in pl and 'warmwasser' in hb_kette(antworten, i)} | {'heizstab'} & {i for i in pl if 'warmwasser' in hb_kette(antworten, 'heizstab')}
        return bool(an & {'ww': an, 'ww_solar': {'holzkessel', 'puffer', 'solarthermie'}, 'ww_wp': {'waermepumpe'}}[art])
    return art in pl


def verbrauch_lage(antworten):
    """VERBRAUCH_FRAGE_V1, rein: was die Seite zum Jahresverbrauch aus den Fragen zum Haus weiss. warmwasser: dieselbe Heizung macht auch das Duschwasser, es steckt also in der Rechnung;
    gas_allein: neben Gas traegt keine andere Heizung das Haus, die der Gaszaehler nicht sieht (ein Ofen im Raum heizt weiter mit und zaehlt nicht); gas_heute: Gas oder Oel ist angekreuzt.
    einheiten: womit dieses Haus heizt, steht in der Auswahl vorn (die letzte Rechnung kann noch von der alten Heizung sein, also bleibt der Rest darunter)."""
    a = hausbild().aus_text(antworten) if hb_da(antworten) else {}
    h, w = set(a.get('heizung') or ()), set(a.get('warmwasser') or ()) - {'weiss'}
    return {'einheiten': [x for k, L in HEIZ_EINHEITEN if k in h for x in L], 'warmwasser': not w or bool(w & {'heizung', 'kombi'}) or ('ohne' in w and 'gas' in h), 'gas_allein': bool(h) and not h & {'holz', 'pellet', 'fern'}, 'gas_heute': 'gas' in h}


def angabe_weich(antworten, p, n, w, andere=None, heute=None):
    """HAUSBILD_V1, rein: eine Zahl, die der Katalog erlaubt, die in diesem Haus aber kaum stimmt -> None oder der Satz, den die Seite einmal zeigt. andere: {platz.kennwert: Zahl},
    was sonst eingetragen ist. heute: dasselbe vom laufenden Standort; was dort schon steht, ist bestaetigt."""
    if (heute or {}).get('%s.%s' % (p, n)) != w and zahl_ueblich(p, n, w, andere):
        return zahl_ueblich(p, n, w, andere)
    if (p, n) == ('holzkessel', 'ladung_kwh'):   # KESSEL_V1
        return fuellung_gemessen(w, andere)
    if isinstance(w, (int, float)) and n.endswith('_ct_kwh') and 0 < w < 1:   # EURO_CENT_V1
        return EURO_FRAGE % (_zahl_text(w), _zahl_text(round(w * 100, 1)))
    if (p, n) == ('netz', 'einspeise_grenze_kw') and isinstance(w, (int, float)) and w < ANGABEN_OHNE[(p, n)]:   # EINSPEISE_FRAGE_V1
        k = dach_kwp(andere)
        if k is not None and w >= k:
            return 'deine Module leisten zusammen %s kWp. Gemeint sind Kilowatt, nicht Prozent: 60 Prozent davon w\u00e4ren %s kW. Gibt es keine Grenze, lass das Feld leer' % (_zahl_text(k), _zahl_text(round(k * 0.6, 1)))
        if k is None and w >= 50:
            return 'gemeint sind Kilowatt, nicht Prozent. 60 Prozent von 10 kWp w\u00e4ren 6 kW'
    if p == 'haus' and n in ('raum_soll_c', 'raum_min_c', 'raum_max_c') and isinstance(w, (int, float)):   # HAUS_REGELN_V1
        u_, s_, o_ = (w if n == x_ else (andere or {}).get('haus.' + x_) for x_ in ('raum_min_c', 'raum_soll_c', 'raum_max_c'))
        s_ = REGELN[0][2] if s_ is None else s_
        if u_ is not None and u_ >= s_ and n != 'raum_max_c':
            return 'normal soll es %s \u00b0C warm sein, nie k\u00e4lter als %s \u00b0C. Ohne Abstand dazwischen kann die App nicht auf Sonne warten' % (_zahl_text(s_), _zahl_text(u_))
        if o_ is not None and o_ <= s_ and n != 'raum_min_c':
            return 'mit eigenem Strom soll es h\u00f6chstens %s \u00b0C warm werden, normal sind aber %s \u00b0C. Dann heizt die App nie mehr als sonst' % (_zahl_text(o_), _zahl_text(s_))
    if p == 'zusatzakku' and n in ('schutz_pct', 'nachladen_sofort_pct', 'nachladen_bis_pct') and isinstance(w, (int, float)):   # NACHLADEN_GRENZEN_V1: der Verteiler kappt auf dieselbe Folge
        so_, ab_, bi_ = (w if n == x_ else (andere or {}).get('zusatzakku.' + x_) for x_ in ('nachladen_sofort_pct', 'schutz_pct', 'nachladen_bis_pct'))
        ab_ = 20 if ab_ is None else ab_
        if so_ is not None and so_ >= ab_ > 0 and n != 'nachladen_bis_pct':
            return 'nachgeladen wird unter %s Prozent, sofort aber schon unter %s Prozent. Die Grenze f\u00fcr sofort muss kleiner sein, sonst wartet die App nie auf g\u00fcnstige Stunden' % (_zahl_text(ab_), _zahl_text(so_))
        if bi_ is not None and bi_ < ab_ + 5 and n != 'nachladen_sofort_pct':
            return 'nachgeladen wird unter %s Prozent, aufh\u00f6ren soll es aber schon bei %s Prozent. Damit der Stecker nicht dauernd schaltet, l\u00e4dt die App mindestens 5 Prozent mehr' % (_zahl_text(ab_), _zahl_text(bi_))
    if p == 'puffer' and n in PUFFER_HOEHEN and isinstance(w, (int, float)):   # PUFFER_BILD_V1: verkehrt herum rechnet die App mit den Vorgaben
        i = list(PUFFER_HOEHEN).index(n); da_ = [(j, (andere or {}).get('puffer.' + k)) for j, k in enumerate(PUFFER_HOEHEN)]
        x_ = next((j for j, v in da_ if v is not None and j != i and (v <= w if j < i else v >= w)), None)
        if x_ is not None:
            return 'der F\u00fchler %s s\u00e4\u00dfe dann nicht \u00fcber dem F\u00fchler %s. Gez\u00e4hlt wird von unten: 0 Prozent ist ganz unten am Pufferspeicher, 100 Prozent ganz oben' % tuple(list(PUFFER_HOEHEN.values())[j] for j in sorted((i, x_)))
        U_ = {0: 83, 2: 50, 4: 17}   # ohne Angabe sitzen sie dort: wer von oben zaehlt, liegt daneben
        x_ = next((j for j, v in da_ if v is None and j in U_ and j != i and (U_[j] <= w if j < i else U_[j] >= w)), None)
        if x_ is not None and (heute or {}).get('%s.%s' % (p, n)) != w:
            return 'ein F\u00fchler %s sitzt meist bei %s Prozent, dieser s\u00e4\u00dfe dann %s. Gez\u00e4hlt wird von unten: 0 Prozent ist ganz unten am Pufferspeicher, 100 Prozent ganz oben' % (
                list(PUFFER_HOEHEN.values())[x_], U_[x_], 'nicht darunter' if x_ < i else 'nicht dar\u00fcber')
    if p == 'warmwasser' and n in ('min_c', 'max_c') and isinstance(w, (int, float)):   # GRENZEN_V1
        u_, o_ = (w if n == x_ else (andere or {}).get('warmwasser.' + x_) for x_ in ('min_c', 'max_c'))
        if u_ is not None and o_ is not None and u_ >= o_:
            return 'unter %s \u00b0C gilt das Warmwasser als zu kalt, w\u00e4rmer als %s \u00b0C soll es aber nie werden. Die erste Zahl muss kleiner sein' % (_zahl_text(u_), _zahl_text(o_))
    if not isinstance(w, (int, float)) or not hb_da(antworten) or 'puffer' not in hb_kette(antworten, 'waermepumpe'):
        return None
    holz = 'puffer' in hb_kette(antworten, 'holzkessel')   # mit Holz am selben Beh\u00e4lter wird er hei\u00df genug
    if not holz and (p, n) == ('waermepumpe', 'ziel_c') and w < DUSCHE_AB_C and ('warmwasser' in hb_kette(antworten, 'puffer') or hb_angabe(antworten, 'puffer', 'zapf_kwh_tag', 'kombi')):
        return 'das Warmwasser kommt bei dir aus dem Pufferspeicher und wird damit h\u00f6chstens rund %s \u00b0C warm, zum Duschen zu kalt. Heizt die W\u00e4rmepumpe den Warmwasserspeicher direkt, \u00e4ndere das beim Bild deines Hauses' % _zahl_text(w - 5)
    A = andere or {}
    if (p, n) in (('waermepumpe', 'ziel_c'), ('haus', 'vorlauf_frost_c')):   # VORLAUF_V1
        z = w if n == 'ziel_c' else A.get('waermepumpe.ziel_c')
        v = w if n == 'vorlauf_frost_c' else A.get('haus.vorlauf_frost_c')
        ohne = z is None
        if v is not None and ohne:   # LADEZIEL_VORLAUF_V1: die Vorgabe des Verteilers
            z = ladeziel_ohne(v, A.get('puffer.max_c'))
            if v > WP_ZIEL_C[0] - 2 and z > WP_ZIEL_C[0] and (holz or v <= z - 2):
                return 'das Haus braucht bei Frost einen Vorlauf mit %s \u00b0C. Der Plan nimmt deshalb an, dass die W\u00e4rmepumpe den Pufferspeicher bis %s \u00b0C l\u00e4dt. Trag danach unter \u201eAngaben zum Haus\u201c ein, was an ihrem Regler eingestellt ist, auch wenn es dieselbe Zahl ist' % (
                    _zahl_text(v), _zahl_text(z))
        if v is not None and v > z - 2 and not holz:
            return ('das Haus braucht bei Frost einen Vorlauf mit %s \u00b0C, die W\u00e4rmepumpe l\u00e4dt den Pufferspeicher im Plan aber nur bis %s \u00b0C%s' % (
                _zahl_text(v), _zahl_text(z), '. L\u00e4dt sie ihn w\u00e4rmer, trag die Zahl danach unter \u201eAngaben zum Haus\u201c ein' if ohne else ''))
    return ladeziel_gemessen(w, A, antworten) if (p, n) == ('waermepumpe', 'ziel_c') else None


def hb_annahmen(S, heute=()):
    """HAUSBILD_V1, rein: Entwurf S -> Entwurf mit den Annahmen der Einrichtung f\u00fcr Pl\u00e4tze, die es heute noch nicht gibt (heute = Pl\u00e4tze des Standorts): Gr\u00f6\u00dfe des
    Pufferspeichers, Leistung des Hausakkus. Was dasteht, bleibt; ein laufender Standort beh\u00e4lt, womit er rechnet."""
    S2 = None
    for i, d in enumerate(S.get('dinge') or []):
        p, kw = d.get('platz'), dict(d.get('kennwerte') or {})
        if p in heute:
            continue
        if p == 'puffer' and kw.get('volumen_l') is None:
            kw['volumen_l'] = HB_PUFFER_L
        elif p == 'hausakku' and (kw.get('lade_kw') is None or kw.get('entlade_kw') is None):
            c, lo, hi = HB_AKKU_C
            w = next((kw[x] for x in ('lade_kw', 'entlade_kw') if kw.get(x) is not None), None)
            if w is None and isinstance(kw.get('kap_kwh'), (int, float)):
                w = round(min(hi, max(lo, c * kw['kap_kwh'])), 1)
            if w is None:
                continue
            kw.update({x: w for x in ('lade_kw', 'entlade_kw') if kw.get(x) is None})
        else:
            continue
        S2 = S2 or json.loads(json.dumps(S))
        S2['dinge'][i]['kennwerte'] = kw
    return S2 or S


def kontakt_rollen(KAT):
    """KONTAKT_BLEIBT_V1, rein: die Rollen, ueber die die App die Waermepumpe selbst schaltet (SG-Ready-Kontakt) -> set."""
    return {k for k, e in KAT['eintraege'].items() if e.get('adapter') == 'sg_ready' and set(e.get('domain') or []) - set(LESEN)}


def kontakt_behalten(KAT, S, heute, antworten):
    """KONTAKT_BLEIBT_V1 (23.12.2026, Zweitpruefer am Haus des Nutzers), rein: Entwurf S -> Entwurf. Stellt die App die Waermepumpe heute ueber ihre Integration und bleibt das so,
    dann bleibt auch der Kontakt, den der Standort nennt: die App schaltet ihn nicht selbst, aber der Akku liest an ihm, ob die Waermepumpe laeuft (sonst laedt er dabei aus dem Netz).
    heute = {'steller', 'kontakt': {Rolle: Entity}}. Wer den Weg wechselt, gibt ihn auf (niemand: die App nimmt den Kontakt dann nicht an)."""
    kt = (heute or {}).get('kontakt') or {}
    if not kt or not ((heute or {}).get('steller') or {}).get('sg_ready') == (antworten or {}).get('adapter.sg_ready') == 'ha_profil':
        return S
    S2 = json.loads(json.dumps(S))
    d = next((d_ for d_ in S2.get('dinge') or [] if d_.get('platz') == 'waermepumpe'), None)
    if d is None:
        return S
    for k, w in kt.items():
        d['rollen'].setdefault(KAT['eintraege'][k]['feld'], w)
    if 'fehlt_hier' in S2:
        S2['fehlt_hier'] = [k for k in S2['fehlt_hier'] if k not in kt]
        if not S2['fehlt_hier']:
            del S2['fehlt_hier']
    return S2


def annahme_neu(S, heute, angenommen):
    """ANNAHME_FOLGT_V1 (23.12.2026, Zweitpruefer), rein: Entwurf S -> Entwurf. Nennt der Mensch eine andere Groesse des Hausakkus und ist seine Leistung nur angenommen, gilt sie
    fuer die alte Groesse -- sie wird aus der neuen gerechnet. Eine Leistung, die er selbst genannt hat, bleibt."""
    KW = ((heute or {}).get('kennwerte') or {}).get('hausakku') or {}
    d = next((d_ for d_ in S.get('dinge') or [] if d_.get('platz') == 'hausakku'), None)
    kw = (d or {}).get('kennwerte') or {}
    P = ('lade_kw', 'entlade_kw')
    if KW.get('kap_kwh') is None or kw.get('kap_kwh') in (None, KW['kap_kwh']) or not all((angenommen or {}).get('hausakku.' + x) is not None and kw.get(x) in (None, KW.get(x)) for x in P):
        return S
    S2 = json.loads(json.dumps(S))
    d2 = next(d_ for d_ in S2['dinge'] if d_.get('platz') == 'hausakku')
    d2['kennwerte'] = {k: w for k, w in d2['kennwerte'].items() if k not in P}
    neu = hb_annahmen({'dinge': [d2]})['dinge'][0]['kennwerte']
    d2['kennwerte'] = neu
    return S2


def griffe_tot(Z, G):
    """GRIFF_TOT_V1 (23.12.2026, Zweitpruefer: faellt die Integration des Akkus gerade aus, kam "Neu konfigurieren" an seiner Seite nicht vorbei), rein: die Griffe G {griff: [Setzung]} von
    heute -> {(griff, i): Setzung}, deren Entity Home Assistant kennt, aber gerade nicht lesen kann. Waehlt der Mensch dieselbe, bleibt ihre Setzung, wie sie ist."""
    return {(g, i): S for g, L in (G or {}).items() for i, S in enumerate(L or []) if isinstance(S, dict) and isinstance(Z.get(S.get('entity')), dict) and Z[S['entity']].get('state') in _TOT}


def angabe_pflicht(q, antworten, wahl):
    """NUR_PFLICHT_V1, rein: fragt die Ersteinrichtung diese Angabe? HAUSBILD_V1: ein Boiler am Pufferspeicher ohne Temperaturf\u00fchler steht nur aus seinen Zahlen im Plan."""
    k = (q['platz'], q['kennwert'])
    if k == ('netz', 'einspeisung_ct_kwh'):   # EINSPEISUNG_V1: neben dem Strompreis, aber nur mit PV
        return 'pv' in baum(antworten)[0]
    return k in ANGABEN_PFLICHT or (k in ANGABEN_PFLICHT_BOILER and hb_da(antworten) and 'warmwasser' in hb_kette(antworten, 'puffer')
                                    and not (wahl or {}).get('ww.unten_c') and not (wahl or {}).get('ww.oben_c'))


def feld_passt(k, antworten):
    """FELDER_KNAPP_V1 (22.12.2026), rein: hat dieses Haus \u00fcberhaupt, was der Wert k misst? Die Puffertemperatur der W\u00e4rmepumpe braucht einen Pufferspeicher, der Heizraum einen Holzkessel, der
    Strompreis von jetzt einen, der wechselt."""
    if k == KESSEL_PLATZ + '.ww_laedt':   # LADEWEG_V2: nur, wo der Kessel selbst einen Warmwasserspeicher l\u00e4dt
        return kessel_da(antworten) and any(x['von'] == 'andere' and x['nach'] == 'warmwasser' for x in hausbild().haus(hausbild().aus_text(antworten))['kanten'])
    if k.startswith(KESSEL_PLATZ + '.'):
        return kessel_da(antworten)
    p = FELD_NUR_MIT.get(k)
    return (p is None or p in baum(antworten)[0]) and not (k == 'preis.jetzt_eur_kwh' and (antworten or {}).get(HB_VOR + 'vertrag') in ('fest', 'zeiten'))


def annahmen_merken(S, eigene):
    """ANNAHME_MERKEN_V1 (22.12.2026, Leser: 500 Liter und 37 Cent, nie eingetippt, standen sp\u00e4ter als eigene Angaben da), rein: Entwurf S -> Entwurf, dessen Antworten nennen, welche Zahlen
    die Einrichtung eingesetzt hat. eigene = {platz.kennwert}, die der Mensch angegeben hat."""
    if not isinstance(S.get('antworten'), dict):
        return S
    KW = {d.get('platz'): d.get('kennwerte') or {} for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    da = {'%s.%s' % (p, n): KW[p][n] for p, n in ANNAHME_WERTE if isinstance((KW.get(p) or {}).get(n), (int, float)) and not isinstance(KW[p][n], bool)}
    return dict(S, antworten=dict({k: w for k, w in S['antworten'].items() if not k.startswith(ANNAHME_VOR)}, **{ANNAHME_VOR + k: _zahl_text(w) for k, w in da.items() if k not in eigene}))


def annahmen_heute(S, KW):
    """ANNAHME_MERKEN_V1, rein: Antworten eines Standorts (S.antworten) und seine Kennwerte -> {platz.kennwert: Zahl}, die noch so gelten, wie sie angenommen wurden."""
    A, L = S.get('antworten') if isinstance(S, dict) else None, {}
    for p, n in ANNAHME_WERTE if isinstance(A, dict) else ():
        w = ((KW or {}).get(p) or {}).get(n)
        if isinstance(w, (int, float)) and not isinstance(w, bool) and A.get('%s%s.%s' % (ANNAHME_VOR, p, n)) == _zahl_text(w):
            L['%s.%s' % (p, n)] = w
    return L


def ww_liter(KW):
    """WW_LITER_V1, rein: Kennwerte je Platz -> die Liter, mit denen der Plan einen Warmwasserspeicher ohne Angabe rechnet; gesagt wird, was gerechnet wird."""
    return WW_LITER['warmwasser' in [x.strip() for x in str(((KW or {}).get('puffer') or {}).get('speicher') or '').split(',')]]


def angabe_wert(KAT, p, n, w):
    """ANNAHME_MERKEN_V1, rein: eine Angabe als kurzer Text: Name, Zahl, Einheit -- eine Wahl in Worten mit ihrer Antwort, eine andere Zahl nie unter der Frage ("Wie viele Personen? 6" waren 6 kWh)."""
    W = ANGABEN_WAHL.get((p, n)); t = next((t_ for x, t_ in W[2] if x == w), None) if W else None
    if t is not None:
        return '%s %s' % (W[0], t)
    if angabe_heute(p, n, w) is None:   # EINSPEISE_FRAGE_V1: 1000 kW
        return '%s: keine Grenze' % angabe_text(KAT, p, n)
    q = {'text': str((kennwert_katalog(KAT, p, n) or {}).get('anzeige') or '')}
    return ('%s: %s %s' % (angabe_text(KAT, p, n), _zahl_text(w), _angabe_teile(q)[1] or str((kennwert_katalog(KAT, p, n) or {}).get('einheit') or ''))).strip()


def preis_wechselt(Z, eid):
    """HAUSBILD_V1: hat die Preisreihe dieser Entity mehr als einen Preis? Ein fester Tarif steht in evcc auch als Reihe da, das ist kein dynamischer Vertrag. Wirft nie."""
    m = _preis_modul()
    try:
        return len({round(float(w), 4) for _s, _e, w in m.intervalle(Z[eid], _preis_jetzt()[1])['iv'] if isinstance(w, (int, float))}) > 1
    except Exception:   # noqa: BLE001
        return False


def boerse_zustand(d):
    """BOERSE_APP_V1, rein: Antwort von GET /api/v1/boersenpreis ({ok, boerse, grund, alt}) -> der Zustand, der f\u00fcr den eigenen B\u00f6rsenpreis in den Zust\u00e4nden steht, oder None
    (die App kennt ihn nicht). Ohne App oder ohne Preis gerade: w\u00e4hlbar, nur ohne Zahl."""
    d = d if isinstance(d, dict) else {}
    if d.get('alt'):
        return None
    b = d.get('boerse') if isinstance(d.get('boerse'), dict) else {}
    zl = lambda k: b.get(k) if isinstance(b.get(k), (int, float)) and not isinstance(b.get(k), bool) else None
    h = {k: zl(k) for k in ('mittel', 'von', 'bis')} if all(zl(k) is not None for k in ('mittel', 'von', 'bis')) else None
    return {'entity_id': BOERSE_EID, 'state': 'unknown' if zl('jetzt') is None else str(zl('jetzt')), 'last_updated': None,
            'attributes': {'unit_of_measurement': 'ct/kWh', 'friendly_name': BOERSE_NAME, 'heute': h, 'quelle': b.get('quelle')}}


def akku_evcc(KAT, Z, wahl):
    """AKKU_EVCC_V1 (EINRICHTUNG_V28, 22.12.2026, Messung Haus 3): die Leistung des Hausakkus, wie evcc sie nennt (Plus = Entladen) -> entity oder None: die gew\u00e4hlte
    (akku.w_evcc), sonst genau evccs eigener Wert (Katalog evcc: battery_power), wenn Home Assistant ihn als Leistung kennt. Rein."""
    e = (KAT.get('eintraege') or {}).get('akku.w_evcc') or {}
    w = (wahl or {}).get('akku.w_evcc')
    if isinstance(w, str) and w:
        return w
    for x in e.get('evcc') or ():
        z = (Z or {}).get('sensor.evcc_%s' % x)
        if isinstance(z, dict) and _A()._einheit((z.get('attributes') or {}).get('unit_of_measurement')) in ('W', 'kW'):
            return 'sensor.evcc_%s' % x
    return None


def akku_halb(KAT, q, plus):
    """AKKU_RICHTUNG_V1 (22.12.2026, Gesamtpruefung: 11 von 18 Akku-Haeusern ohne evcc melden Laden und Entladen als einen Wert, und niemand fragte): q mit Vorzeichen, plus sagt,
    was Plus heisst ('laden' | 'entladen') -> {rolle: Form} fuer beide Richtungen, {} wenn es nicht geht. In Home Assistant wird dafuer nichts angelegt. Rein."""
    A, K = _A(), KAT.get('eintraege') or {}
    if getattr(A, '_norm', None) is None or plus not in ('laden', 'entladen') or not isinstance(q, str) or any(k not in K for k in AKKU_HALB):
        return {}
    f = {'summe': q.split('+')} if '+' in q else {'quelle': q}   # AKKU_MEHRERE_V1: mehrere Akkus, Quellen mit + verbunden
    F = {k: dict(f, nur='plus' if plus == wort else 'minus') for k, wort in zip(AKKU_HALB, ('laden', 'entladen'))}
    return {} if any(A._norm.pruefe_form(k, f, K[k]) for k, f in F.items()) else F


def akku_halb_heute(KAT, NM):
    """AKKU_RICHTUNG_V1, rein: normierung NM -> die Haelften {rolle: Form}, die ein Mensch eingerichtet hat. Die aus evccs eigenem Wert (akku_teilen) nicht: die setzt der Entwurf
    jedes Mal selbst."""
    NM = NM if isinstance(NM, dict) else {}
    ev = {'sensor.evcc_%s' % x for x in ((KAT.get('eintraege') or {}).get('akku.w_evcc') or {}).get('evcc') or ()}
    return {k: json.loads(json.dumps(NM[k])) for k in AKKU_HALB if isinstance(NM.get(k), dict) and NM[k].get('nur') and akku_quelle(NM[k]) and not set(akku_quelle(NM[k]).split('+')) & ev}


def akku_halb_plus(F):
    """AKKU_RICHTUNG_V1, rein: {rolle: Form} -> (Quelle, 'laden' | 'entladen'), wenn beide Richtungen aus einem Wert kommen, sonst None."""
    a, b = ((F or {}).get(k) for k in AKKU_HALB)
    if not all(isinstance(f, dict) and f.get('nur') in ('plus', 'minus') and akku_quelle(f) for f in (a, b)) or akku_quelle(a) != akku_quelle(b) or a['nur'] == b['nur']:
        return None
    return akku_quelle(a), 'laden' if (a['nur'] == 'plus') != (a.get('umkehren') is True) else 'entladen'


def akku_leistung_fehlt(KAT, Z, platz, wahl):
    """AKKU_RICHTUNG_V1, rein: der Hausakku steht im Haus, aber Laden oder Entladen misst niemand (auch evcc nicht): sein Laden zaehlt dann als Verbrauch des Hauses. Rechnet die App
    ueber den Ausgang des Wechselrichters (pv.ac_w), steckt der Akku schon darin."""
    w = wahl or {}
    n = sum(1 for k in AKKU_HALB if w.get(k))   # evcc fuellt nur, wo beides fehlt (akku_teilen)
    return 'hausakku' in (platz or ()) and not w.get('pv.ac_w') and n < 2 and (n == 1 or akku_evcc(KAT, Z, w) is None)


def ac_weg(KAT, S):
    """AKKU_RICHTUNG_V1, rein: haengt der Hausakku an einem eigenen Wechselrichter, zaehlen die Ausgaenge der anderen (pv.ac_w) ihn nicht mit. Sind PV-Leistung, Laden und Entladen da,
    rechnet die App damit -- dann fallen die Ausgaenge aus dem Entwurf S."""
    K = KAT['eintraege']
    R = {d.get('platz'): d.get('rollen') or {} for d in S.get('dinge') or [] if isinstance(d, dict)}
    if not all(R.get(K[k]['platz'], {}).get(K[k]['feld']) for k in ('pv.w',) + AKKU_HALB):
        return S
    S = json.loads(json.dumps(S))
    for d in S['dinge']:
        if d.get('platz') == K['pv.ac_w']['platz']:
            (d.get('rollen') or {}).pop(K['pv.ac_w']['feld'], None)
    return S


def ausgang_mit_akku(V, G=None, soc=None):
    """AKKU_RICHTUNG_V1, rein: Vorschlaege V -> {Entity}, die der Ausgang (AC) eines Hybrid-Wechselrichters sind: was der Akku gerade abgibt, steckt schon darin. An einer Integration
    fuer Geraete aller Art (MQTT, Modbus, ESPHome) sagt der Nachbar nichts: dort nur, wenn der Ladestand soc am selben Geraet haengt oder eins das andere traegt (G: Geraete-Auszug)."""
    E, D = (G or {}).get('entities') or {}, (G or {}).get('geraete') or {}
    g, ueber = (lambda x: (E.get(x) or {}).get('geraet')), (lambda x: (D.get(x) or {}).get('ueber'))

    def fremd(x):
        a, b = g(x), g(soc)
        return (E.get(x) or {}).get('integration') in _A()._ALLERLEI and not (a is not None and b is not None and (a == b or ueber(a) == b or ueber(b) == a))
    return {c.get('entity') for c in (V or {}).get('pv.w') or () if 'misst den Akku mit' in (c.get('passt_nicht') or ()) and not fremd(c.get('entity'))}


def ohne_eigene(Z, G=None):
    """EIGENE_NIE_V2 (23.12.2026, echtes Home Assistant ohne Waermepumpe: "Waermepumpe angehalten", eine Meldung der App, stand dort als gefundene Waermepumpe angekreuzt): Zustaende ohne
    das, was die Integration selbst meldet -- das ist nie ein Geraet des Hauses. Nur ihre Preisreihe (Strompreise aus Tibber, Nord Pool ...) bleibt eine Quelle. Rein."""
    E = (G or {}).get('entities') or {}
    return {x: z for x, z in (Z or {}).items() if x == EIGENER_PREIS or not (isinstance(x, str) and x.split('.', 1)[-1].startswith('energiesteuerung_') or (E.get(x) or {}).get('integration') == 'energiesteuerung')}


def akku_doppelt(KAT, Z, V, G, wahl, form=None):
    """AKKU_DOPPELT_V1 (23.12.2026, Zweitpruefer 22.12.), rein: die PV-Leistung ist der Ausgang eines Hybrid-Wechselrichters (ausgang_mit_akku), und Laden oder Entladen kommt noch
    einmal eigens dazu (gewaehlt oder aus evcc): im Verbrauch des Hauses zaehlt der Akku dann doppelt -> Entity der PV-Leistung oder None. form: normierung der Wahl pv.w."""
    w = wahl or {}
    if not w.get('akku.soc') or not (any(w.get(k) for k in AKKU_HALB) or akku_evcc(KAT, Z, w)):
        return None
    return akku_im_ausgang(Z, V, G, w, form)


def akku_im_ausgang(Z, V, G, wahl, form=None):
    """AKKU_DOPPELT_V1, rein: die Entity der PV-Leistung, wenn sie sicher der Ausgang eines Hybrid-Wechselrichters ist, sonst None. Nennt ihr Name die PV selbst ("PV active power"), sind es
    wohl die Module -- dann sagt hier niemand etwas; "PV AC power" bleibt der Ausgang."""
    w = wahl or {}
    A = ausgang_mit_akku(V, G, w.get('akku.soc'))
    n = lambda x: str((((Z or {}).get(x) or {}).get('attributes') or {}).get('friendly_name') or str(x).split('.', 1)[-1].replace('_', ' ')).lower()
    return next((x for x in richtung_quellen(w.get('pv.w'), form) if x in A and (not re.search(r'(?<![a-z])(pv|solar|photovoltaik)(?![a-z])', n(x)) or re.search(r'(?<![a-z])(ac|ausgang|output)(?![a-z])', n(x)))), None)


def akku_teilen(KAT, S, Z, wahl):
    """AKKU_EVCC_V1: hat der Hausakku im Entwurf S weder Lade- noch Entladeleistung, nennt evcc sie aber als einen Wert mit Vorzeichen, bekommt er beide: Plus ist Entladen,
    Minus ist Laden (basis.norm, nur). Ohne sie z\u00e4hlt der Plan den Akku zum Verbrauch des Hauses. Was der Mensch ausdr\u00fccklich verneint hat, bleibt leer. Rein."""
    A, K = _A(), KAT['eintraege']
    k2 = (('akku.entlade_w', 'plus'), ('akku.lade_w', 'minus'))
    i = next((i for i, d in enumerate(S.get('dinge') or []) if d.get('platz') == 'hausakku'), None)
    q = akku_evcc(KAT, Z, wahl) if i is not None and getattr(A, '_norm', None) is not None and all(k in K for k, _n in k2) else None
    if q is None or A._ist_norm(q) or any((S['dinge'][i].get('rollen') or {}).get(K[k]['feld']) or k in (S.get('fehlt_hier') or ()) for k, _n in k2):
        return S
    F = {k: dict({'quelle': q, 'nur': n}, **({'umkehren': True} if 'akku.w_evcc' in (S.get('umkehren') or ()) else {})) for k, n in k2}
    if any(A._norm.pruefe_form(k, f, K[k]) for k, f in F.items()):
        return S
    S2 = json.loads(json.dumps(S))
    S2['dinge'][i].setdefault('rollen', {}).update({K[k]['feld']: A._norm.norm_eid(k, K[k]) for k in F})
    S2['normierung'] = dict(S2.get('normierung') or {}, **F)
    return S2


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
    j, tz = _preis_jetzt() if isinstance(form, dict) and 'reihe' in form else (None, None)   # eine Reihe (Strompreis, Solar-Prognose) haengt an der Uhr
    return _A()._norm.zustand(k, form, KAT['eintraege'][k], Z or {}, anzeige=anzeige(KAT, k), jetzt=j, tz=tz)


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
    K, halb = KAT.get('eintraege') or {}, akku_halb_heute(KAT, NM)
    return {k: json.loads(json.dumps(f)) for k, f in sorted(NM.items()) if isinstance(f, dict) and k in K
            and (((k in NORM_SUMME or (k == DACH_PROGNOSE[0] and f.get('reihe') == 'pv')) and isinstance(f.get('summe'), list)) or (k in NORM_PAAR and isinstance(f.get('paar'), list)) or k in halb)}   # PROGNOSE_WAHL_V1: die Kurve aus mehreren Tagen und Daechern


def norm_wahl_text(KAT, NF):
    """NORM_WAHL_V1: im Abschluss, was zusammengefasst wird -> [Satz]."""
    L = []
    for k, f in sorted((NF or {}).items()):
        if k == DACH_PROGNOSE[0]:   # PROGNOSE_WAHL_V1: dazu steht ein eigener Satz da, nicht vierzig Entities
            continue
        if isinstance(f.get('summe'), list) and not (k in AKKU_HALB and f.get('nur')):   # AKKU_MEHRERE_V1: dazu steht unten ein Satz
            L.append('%s: zusammengez\u00e4hlt aus %s.' % (anzeige(KAT, k), ' + '.join(f['summe'])))
        elif isinstance(f.get('paar'), list) and len(f['paar']) == 2:
            L.append('%s: %s minus %s (Plus hei\u00dft Bezug).' % (anzeige(KAT, k), f['paar'][0], f['paar'][1]))
    h = akku_halb_plus(NF)   # AKKU_RICHTUNG_V1
    if h:
        L.append('Hausakku: Laden und Entladen aus %s (Plus hei\u00dft, der Akku %s).' % (h[0].replace('+', ' + '), 'l\u00e4dt' if h[1] == 'laden' else 'gibt ab'))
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


def hilfe_kurz(KAT, k):
    """HILFE_KURZ_V1 (22.12.2026, Klickprobe am Handy): der Hilfetext an einem Feld, in dem schon ein Vorschlag steht -- nur was es ist und ein Beispiel zum
    Vergleichen; bei NORM_SUMME dazu der Satz, dass mehrere gewaehlt werden duerfen. '' ohne Hilfe."""
    e = (KAT.get('eintraege') or {}).get(k)
    h = e.get('hilfe') if isinstance(e, dict) else None
    if not isinstance(h, dict):
        return hilfe_wahl(KAT, k)
    K2 = dict(KAT)
    K2['eintraege'] = dict(KAT['eintraege'])
    K2['eintraege'][k] = dict(e, hilfe={x: w for x, w in h.items() if x not in ('nicht', 'ausweg')})
    return ' '.join(x for x in (hilfe(K2, k), NORM_HINWEIS.get(k, '') if NORM_WAHL and k in NORM_SUMME else '') if x)


def hilfe_dazu(KAT, k):
    """PV_KLAR_V1 (28.12.2026, fremdes Haus: dass auch ein Gesamtzaehler geht, stand erst nach der Wahl da), rein: was nicht passt und was auch geht, fuer "Sensor austauschen" ->
    Saetze oder ''. Nur an der PV: dort gibt es zu einer Groesse mehrere Messstellen."""
    if k in ('puffer.oben_mitte_c', 'puffer.mitte_unten_c'):   # PUFFER_BILD_V1: wozu es diesen Fuehler braucht
        return 'Ein zus\u00e4tzlicher F\u00fchler, freiwillig: Damit wei\u00df die App genauer, wie viel W\u00e4rme im Pufferspeicher steckt.'
    if not str(k).startswith('pv.') or k in DACH_PROGNOSE:
        return ''
    h = ((KAT.get('eintraege') or {}).get(k) or {}).get('hilfe') or {}
    return ' '.join(x for x in ('Nicht: %s.' % h['nicht'].rstrip('.') if h.get('nicht') else '', NORM_HINWEIS[k] if NORM_WAHL and k in NORM_SUMME and k in NORM_HINWEIS else h.get('ausweg') or '') if x)


def hinweis_feld(grund, gewaehlt):
    """HILFE_KURZ_V1 (22.12.2026, Klickprobe am Handy), rein: der Hinweis an einem Feld der Einrichtung. Die Gruende der Suche werden ein Satz: ohne Wert, dass
    nichts sicher passt; mit Vorschlag nur, wenn ein anderer fast so gut passt. Was das Feld selbst zeigt (HINWEIS_STUMM), entfaellt; der Rest wie hinweis()."""
    T = [x.strip() for x in re.split(r',\s*', str(grund or '')) if x.strip()]
    ist = lambda x, M: any(re.match('(?:%s)$' % m, x) for m in M)   # noqa: E731
    aus = []
    if gewaehlt:
        if any(ist(x, ('Gleichstand', 'Abstand klein', 'Gleichstand im Geraet', 'Geraet und Gesamtliste uneins')) for x in T):
            aus.append(HINWEIS_KNAPP)
    elif any(re.match('kein Kandidat(?: gefunden)?$', x) for x in T):
        aus.append(hinweis('kein Kandidat'))
    elif any(ist(x, HINWEIS_SUCHE) for x in T):
        aus.append(HINWEIS_OFFEN)
    rest = hinweis(', '.join(x for x in T if not ist(x, HINWEIS_STUMM + HINWEIS_SUCHE + ('kein Kandidat(?: gefunden)?',) + (HINWEIS_LEER if gewaehlt else ()))))
    return ', '.join(aus + ([rest] if rest else []))


def _maske(t):
    """Fehlertext ohne Entity-Kennung (die Ausgabe geht in den Chat; Zweitpruefer e2211a)."""
    return _ENT.sub('<entity>', str(t))


def am_akku(G, eid, soc):
    """PV_KLAR_V1, rein: haengt diese Leistung sicher am selben Geraet wie der Hausakku (oder eins traegt das andere)?"""
    E, D = (G or {}).get('entities') or {}, (G or {}).get('geraete') or {}
    a, b = ((E.get(x) or {}).get('geraet') for x in (eid, soc))
    return a is not None and b is not None and (a == b or (D.get(a) or {}).get('ueber') == b or (D.get(b) or {}).get('ueber') == a)


def ausgang_sicher(H, G, soc):
    """PV_KLAR_V1, rein: aus ausgang_mit_akku nur, was sicher den Hausakku traegt: am selben Geraet, oder es kommt ueberhaupt nur ein Wechselrichter in Frage. Von zwei Geraeten derselben Marke
    traegt ihn oft nur eins -> {Entity}"""
    E = (G or {}).get('entities') or {}
    return {x for x in H if am_akku(G, x, soc)} or (set(H) if len({(E.get(x) or {}).get('geraet') for x in H}) < 2 else set())


def nennt_module(Z, eid, eng=False):
    """PV_KLAR_V1 (28.12.2026, fremdes Haus: die ganze DC-Leistung stand am Ausgang des Wechselrichters), rein: sagt der Name dieser Leistung deutlich, dass sie an den Modulen
    gemessen wird (DC, MPPT, String), und nichts von Ausgang oder Akku?
    eng: nur MPPT und String. Bei blossem "DC" kann ein Akku auf der Gleichstromseite mit darin stecken, da entscheidet der Mensch."""
    t = ('%s %s' % (str(eid).split('.', 1)[-1], (((Z or {}).get(eid) or {}).get('attributes') or {}).get('friendly_name') or '')).lower()
    return bool((_STRING_WORT if eng else _MODUL_WORT).search(t)) and not _AUSGANG_WORT.search(t)


def klingt_anders(Z, eid, k):
    """FREMD_WORT_V1, rein: nennt der Name dieser Leistung deutlich etwas anderes als das Feld k? -> 'nach der W\u00e4rmepumpe' oder None. Nur ein Verdacht: einmal gefragt, dann gilt die Wahl."""
    if k not in _EIGEN_WORT:
        return None
    t = re.sub(r'[^a-z\u00e4\u00f6\u00fc\u00df]+', ' ', ('%s %s' % (str(eid).split('.', 1)[-1], (((Z or {}).get(eid) or {}).get('attributes') or {}).get('friendly_name') or '')).lower())
    if re.search(_EIGEN_WORT[k], t):
        return None
    return next((n for n, w, eigen in _FREMD_WORT if k not in eigen and re.search(r'\b(?:%s)' % w, t)), None)


def mehrere_wr(KAT, wahl, KW=None):
    """PV_KLAR_V1, rein: hat das Haus mehr als einen Wechselrichter? Aus dem, was schon zugeordnet (wahl: Rollen, Summen als Liste) oder angegeben ist (KW: Kennwerte der PV)."""
    return any(isinstance((wahl or {}).get(k), list) and len(set(wahl[k])) > 1 for k in ('pv.ac_w', 'pv.w', 'pv.heute_kwh', 'pv.zaehler_tag')) or wr_kann(KAT) and len(wr_lesen(KAT, KW or {})) > 1


def einzeln_zeigen(KAT, k, wahl, KW=None):
    """PV_KLAR_V1, rein: die Erzeugung jedes Wechselrichters einzeln fragt die App nur, wo es mehrere gibt oder schon etwas eingetragen ist; sonst steht dort dasselbe wie bei "Erzeugung heute"."""
    return k != 'pv.zaehler_tag' or bool((wahl or {}).get(k)) or mehrere_wr(KAT, wahl, KW)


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
        if x in (None, '') or (k == DACH_PROGNOSE[0] and x in PROGNOSE_EIGEN):   # PROGNOSE_WAHL_V1: Home Assistant kennt sie nicht, die App holt sie
            continue
        z = Z.get(x) if isinstance(x, str) else None
        if not isinstance(z, dict):
            B.append(('fehlt', x, '%s gibt es in Home Assistant nicht' % x)); continue
        dom = e.get('domain') if isinstance(e.get('domain'), list) else []
        fa_ = _A().attribut_form(k, x, Z, e) if NORM_EINRICHTUNG and hasattr(_A(), 'attribut_form') else None   # ATTRIBUT_V1: gelesen wie ein Sensor
        if fa_ is not None:
            z = attribut_lesen(Z, x)
            if z.get('state') is None:
                B.append(('keine_zahl', x, '%s nennt keine Temperatur' % x)); continue
        dom = [x.split('.', 1)[0]] if fa_ is not None else dom
        if ('zustand_aus' in e or 'zustand_text' in e) and x.startswith('sensor.') and hasattr(_A(), 'zustand_aus'):   # ZUSTAND_WAHL_V1: eine Zahl des Verdichters geht auch
            at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
            zt_ = _A().zustand_text(z, e) if 'zustand_text' in e and hasattr(_A(), 'zustand_text') else None   # ZUSTAND_TEXT_V1
            wort_, bsp_ = {KESSEL_PLATZ + '.ww_laedt': ('heizt das Warmwasser', ('Warmwasser', 'Heizen')), 'wp.kuehlt': ('k\u00fchlt', ('cooling', 'heating'))}.get(k, ('l\u00e4uft', ('heating', 'standby')))   # LADEWEG_V2
            heute_ = k in (z.get('heute') or ())   # so laeuft es heute schon: das bestaetigt niemand noch einmal
            if zt_ is not None:
                if not heute_ and zt_[2]:
                    B.append(('text_offen', x, '%s meldet Text. Als \u201e%s\u201c z\u00e4hlt: %s. Alles andere z\u00e4hlt als aus, auch was die App nicht kennt: %s' % (x, wort_, ', '.join(zt_[0]['an_wenn_text']), ', '.join(zt_[2]))))
                elif not heute_ and not isinstance(at.get('options'), list) and not (k == 'kessel.brennt' and str(z.get('state')).strip().lower() in [w_.lower() for w_ in zt_[0]['an_wenn_text']]):   # KESSEL_V1: ein Holzkessel, der gerade "Heizen" zeigt, ist erkannt; eine Therme und eine W\u00e4rmepumpe k\u00f6nnen f\u00fcr Warmwasser etwas anderes melden
                    B.append(('text_offen', x, '%s meldet Text, und Home Assistant nennt nicht, welche es gibt. Als \u201e%s\u201c z\u00e4hlt: %s. Alles andere z\u00e4hlt als aus. Zeigt er %s etwas anderes, nimm einen anderen Wert' % (x, wort_, ', '.join(zt_[0]['an_wenn_text']), 'beim Heizen' if wort_ == 'l\u00e4uft' else 'dann')))
                continue
            if heute_ and 'zustand_text' in e and not at.get('unit_of_measurement') and str(z.get('state')).lower() not in ('unknown', 'unavailable', 'none', ''):
                B.append(('text_offen', x, '%s zeigt gerade \u201e%s\u201c. Diesen Text kennt die App nicht, er z\u00e4hlt als aus' % (x, str(z.get('state'))[:30]))); continue
            if 'zustand_text' in e and not at.get('unit_of_measurement') and str(z.get('state')).lower() in ('unknown', 'unavailable', 'none', ''):
                B.append(('kein_wert', x, '%s liefert gerade keinen Wert' % x) if heute_ else ('einheit', x, '%s liefert gerade keinen Wert. Meldet er Text, muss die App ihn einmal sehen. Versuch es noch einmal, sobald er etwas anzeigt' % x)); continue
            if _A().zustand_aus(at.get('unit_of_measurement'), e) is None:
                if 'zustand_aus' not in e:
                    B.append(('kein_wert', x, '%s liefert gerade keinen Wert' % x) if z.get('heute_fehlt') else ('einheit', x, '%s passt nicht: hier geht ein Ein/Aus-Melder oder ein Text wie \u201e%s\u201c und \u201e%s\u201c' % ((x,) + bsp_))); continue
                B.append(('einheit', x, '%s passt nicht: hier geht ein Ein/Aus-Melder, ein Text wie \u201eheating\u201c und \u201estandby\u201c oder ein Wert in %s' % (x, ', '.join('U/min' if u_ == 'rpm' else u_ for u_ in e['zustand_aus'])))); continue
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
        if k == PREIS_ROLLE and k not in (z.get('heute') or ()) and preis_nur_jetzt(Z, x):   # PREIS_GLEICH_V1
            eig_ = EIGENER_PREIS if preis_form(Z, EIGENER_PREIS) else None
            pr_ = str((z.get('attributes') or {}).get('unit_of_measurement')).lower().replace(' ', '').endswith(('/kwh', '/mwh'))   # Euro/kWh: ein Fenstersensor und ein Zaehler in kWh sind kein Preis
            boe_ = BOERSE_EID in Z and not eig_   # PREIS_BOERSE_RAT_V1: die App holt den Boersenpreis selbst; der feste Preis ist der letzte Ausweg
            B.append(('keine_reihe', x, ('%s zeigt nur den Preis von jetzt. Die App braucht die Preise f\u00fcr heute und morgen. %s' if pr_ else '%s ist kein Strompreis f\u00fcr heute und morgen. %s') % (
                x, 'Nimm \u201e%s\u201c, das steht oben in der Liste' % ((Z[eig_].get('attributes') or {}).get('friendly_name') or eig_) if eig_ else
                'Nimm \u201e%s\u201c aus der Liste' % BOERSE_NAME if boe_ else
                'Hast du keinen Sensor, der die Preise f\u00fcr heute und morgen enth\u00e4lt, w\u00e4hle in der Einrichtung \u201eGibt es bei mir nicht\u201c. Dann rechnet die App mit einem festen Preis'))); continue
        if k == DACH_PROGNOSE[0] and str(z.get('state')).lower() not in ('unknown', 'unavailable', 'none', '') and prognose_tage(Z, x) == 0:   # PROGNOSE_REICHT_V1
            B.append(('keine_kurve', x, '%s ist nur eine einzelne Zahl. Gebraucht werden Stundenwerte f\u00fcr heute und morgen, sonst plant die App ohne Solarstrom. '
                      'Besser leer lassen, dann fragt die Einrichtung nach deinen Modulen' % x)); continue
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
            B.append(('einheit', x, '%s misst in %s, gebraucht wird %s. Tipp: ein Template-Helfer kann umrechnen (Einstellungen \u2192 Ger\u00e4te & Dienste \u2192 Helfer)%s' % (x, ist, soll, '' if e.get('pflicht', True) else '. Hast du keinen anderen Wert, lass das Feld leer'))); continue
        if k == 'pv.ac_w' and nennt_module(Z, x):   # PV_KLAR_V1: auch nachts, wenn er nichts meldet
            B.append(('module', x, '%s klingt nach der Leistung der Module (DC). Hier geh\u00f6rt hinein, was der Wechselrichter ins Haus liefert (AC), auch aus dem Hausakku. Gibt es daf\u00fcr keinen Wert, lass das Feld leer' % x))
        an_ = klingt_anders(Z, x, k) if k not in (z.get('heute') or ()) else None   # FREMD_WORT_V1
        if an_ is not None:
            B.append(('anders', x, '%s klingt %s. Pr\u00fcf bitte, ob das wirklich \u201e%s\u201c ist' % (x, an_, anzeige(KAT, k))))
        if tot:
            if z.get('heute_fehlt'):   # HEUTE_BLEIBT_V1
                B.append(('kein_wert', x, '%s ist hier eingerichtet, Home Assistant kennt es aber gerade nicht. Kommt es wieder (zum Beispiel nach einem Neustart), lass es stehen. Gibt es das nicht mehr, w\u00e4hle den neuen Wert oder leere das Feld' % x))
            elif e.get('ohne_wert') is not True:
                B.append(('kein_wert', x, '%s liefert gerade keinen Wert' % x))
            continue
        if k in VERBRAUCHSZAEHLER and k not in (z.get('heute') or ()) and EINSPEISE_WORT.search('%s %s' % (x, at.get('friendly_name') or '')):   # VERKEHRT_HERUM_V1
            B.append(('einspeisung', x, '%s hei\u00dft Einspeisung. Das stimmt hier nur, wenn der Z\u00e4hler verkehrt herum eingebaut ist und so den Verbrauch z\u00e4hlt. Dann steigt er, w\u00e4hrend das Ger\u00e4t l\u00e4uft, und du kannst ihn so lassen' % x))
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
            if RICHTUNG_FRAGE and k in RICHTUNG and w < 0:   # RICHTUNG_V1: ein Minus ist hier kein Fehler, danach kommt die eigene Frage
                w = -w
            if isinstance(b, list) and len(b) == 2 and all(y is None or zl(y) for y in b) and ((b[0] is not None and w < b[0]) or (b[1] is not None and w > b[1])):
                B.append(('bereich', x, '%s zeigt %s %s, plausibel ist %s' % (x, _zahl_text(w), soll, ('bis %s' % _zahl_text(b[1])) if b[0] is None else (('ab %s' % _zahl_text(b[0])) if b[1] is None else '%s bis %s' % (_zahl_text(b[0]), _zahl_text(b[1])))))); continue
            elif soll == '\u00b0C' and w < WASSER_AB_C and e.get('platz') in ('warmwasser', 'puffer') and not z.get('heute'):   # WASSER_WARM_V1 (23.12.2026, Pr\u00fcfer: das Tagesmittel der Au\u00dfentemperatur ging als Warmwasser oben durch)
                B.append(('bereich', x, '%s zeigt gerade %s \u00b0C. So kalt ist ein Speicher selten. Misst er etwas anderes, zum Beispiel drau\u00dfen?' % (x, _zahl_text(w))))
        kl = e.get('klasse') if isinstance(e.get('klasse'), dict) else {}
        if isinstance(kl.get('device_class'), str) and at.get('device_class') not in (None, kl['device_class']):
            B.append(('klasse', x, '%s ist als %s gemeldet, erwartet %s' % (x, KLASSE_TEXT.get(at.get('device_class'), at.get('device_class')), KLASSE_TEXT.get(kl['device_class'], kl['device_class']))))
    return B


def attribut_lesen(Z, eid):
    """ATTRIBUT_V1, rein: der Zustand einer Entity, wie die App ihn als Messwert liest: an water_heater und climate die gemessene Temperatur statt "eco" oder "heat"."""
    A, z = _A(), (Z or {}).get(eid)
    n = getattr(A, '_norm', None)
    a = n.attribut_von(eid) if hasattr(A, 'attribut_form') and n is not None else None
    if a is None or not isinstance(z, dict) or z.get('heute_fehlt'):
        return z
    return n.attribut_sicht(z, a, A.temperatur_einheit(Z))


def teil_auswahl(KAT=None):
    """TEIL_V1 (20.12.2026, Nutzer 18:50: nach der Ersteinrichtung einzeln erweitern): die Knoten des Baums, die einen Teil der Anlage bringen (eine Antwort mit
    Platz) oder die Geraete -> [(knoten, Frage)] in der Reihenfolge von BAUM. 'speicher' selbst bringt keinen Platz (das tun hausakku/zusatzakku). Rein.
    HAUSBILD_V1: die Gruppen der neuen Fragen (HB_TEILE)."""
    if hausbild() is not None:
        return [(i, t) for i, t, _f, _p in HB_TEILE]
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
    return (c.get('vorn', 99), bool(c.get('passt_nicht')), 0 if 'von evcc' in g_ else 1 if getattr(_A(), 'GENAU', '-') in g_ else 2, not c.get('vorbelegbar', True), -len(c.get('gruende') or []), bool(c.get('vermerk')))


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
        s = sum(1 for _g, gp in WERTE if p in gp) + (a == 'verbraucher' or p in umgebung_plaetze(PL))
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
    if hb_da(antworten) and antworten.get(HB_VOR + 'vertrag') in ('fest', 'zeiten') and PREIS_ROLLE in KAT['eintraege']:   # HAUSBILD_V1: mit festem Vertrag keine Preisreihe, dafuer der Preis als Angabe
        aus.add(PREIS_ROLLE)
    aus |= {k for k, e in KAT['eintraege'].items() if e.get('adapter') in hk_nein(antworten) & set(AD)}   # HK_FRAGE_V1: die Heizkurve nur nach einem Ja auf ihre Frage
    if GRIFFE_EINRICHTUNG and (antworten or {}).get('adapter.sg_ready') in WP_OHNE_KONTAKT and 'sg_ready' in griff_wege(KAT):   # GRIFFE_EINRICHTUNG_V1: die WP ueber ihre Integration -- der Kontakt ist aus (Werte-Seiten und Entwurf)
        aus |= kontakt_rollen(KAT)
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
    if hb_da(antworten):   # HAUSBILD_V1: die Plaetze kommen aus dem Hausbild; die gestellten Knoten nur noch fuer die Fragen der Steller
        return set(hb_standort(antworten)[2]['plaetze']) - set(IMMER), fa, gestellt
    if heizstab_puffer(antworten):
        pl.add('heizstab')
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


def baum_rueckfrage(antworten):
    """WW_NUR_HOLZ_V1 (22.12.2026, Messung fremde Haeuser): Antworten, die zusammen gehen, aber selten gemeint sind -> [(kennung, Text)], einmal gezeigt. Heute eine:
    Waermepumpe und Holz, Duschwasser direkt vom Kessel -- auch, wenn die Waermepumpe erst spaeter dazukommt und die alte Antwort noch dasteht. Rein."""
    a = antworten_neu(antworten) or {}
    if hb_da(a):   # HAUSBILD_V1: dieselbe Rueckfrage, sie nennt die neue Frage
        q = hb_standort(a)[0]
        return [('ww_nur_holz', WW_NUR_HOLZ_HB)] if {'wp', 'holz'} <= set(q.get('heizung') or ()) and set(q.get('boiler_wer') or ()) == {'holz'} and 'solar' not in q.get('warmwasser') and 'boiler' not in (q.get('stab') or ()) and not set(q['heizung']) & {'gas', 'pellet', 'fern'} else []
    return [('ww_nur_holz', WW_NUR_HOLZ)] if a.get('heizung') == 'wp_holz' and a.get('warmwasser') == 'heizung' and 'fossil' not in heiz_wahl(a) else []   # mit Gas, Oel oder Fernwaerme macht der Kessel es auch im Sommer


def steller_fragbar(KAT, a):
    """HEUTE_BLEIBT_V1 (22.12.2026): alle Werte, die die Frage adapter.<a> nach dem Katalog haben kann -- [] = die Einrichtung stellt diese Frage nie. Rein."""
    x = (KAT.get('adapter') or {}).get(a)
    if a == 'sg_ready':
        return list(GRIFF_WP_FRAGE[1]) + (['evcc'] if wp_evcc_weg(KAT) else []) if a in griff_wege(KAT) else []
    return steller_werte(KAT, a)[0] if isinstance(x, dict) and x.get('baustein') is not None else []


def heute_wahl(Z, K):
    """HEUTE_BLEIBT_V1: was heute eingerichtet ist (Marke heute in den Zustaenden, rekonf.heute_marken) -> {rolle: entity} der Einzel-Rollen. Rein."""
    return {k: e for e, z in sorted(Z.items()) if isinstance(z, dict) for k in z.get('heute') or () if k in K and not K[k].get('liste')}


def baum_kennwerte(antworten, pl):
    """BAUM_V2: Kennwerte, die aus den Antworten folgen -> {platz: {kennwert: wert}}. Heute einer: eine Waermepumpe ohne Puffer, die das Warmwasser
    NICHT macht (Warmwasser von einer anderen Heizung, nur mit Strom oder eigener Warmwasser-WP), heizt nur das Haus (Kennwert speicher = haus; ohne ihn heizt das Paar ohne
    Puffer Haus und Warmwasser, DIREKT_PAAR_V1)."""
    a = antworten_neu(antworten) or {}
    K = {}
    if hb_da(a):   # HAUSBILD_V1: fehlt hier ein Platz, den die Antworten tragen, misst Home Assistant ihn nicht (plaetze_weg)
        ohne = set(hb_standort(a)[2]['plaetze']) - set(pl) - set(IMMER)
        return {p: dict(k) for p, k in hausbild().knapp(hb_standort(a, ohne)[2]).items() if p in pl}
    if {'waermepumpe', 'haus', 'warmwasser'} <= set(pl) and 'puffer' not in pl and a.get('warmwasser') in ('heizung', 'strom', 'bwwp', 'puffer'):   # puffer: der Puffer ohne Fuehler traegt keinen Platz -- der Boiler haengt trotzdem nicht an der Waermepumpe
        K['waermepumpe'] = {'speicher': 'haus'}
    if {'heizstab', 'puffer'} <= set(pl) and heizstab_puffer(a):   # WW_SPEICHER_V1 (V16), HEIZSTAB_PUFFER_V1: der Heizstab heizt den Puffer (ohne Kennwert hiesse es: im Warmwasser)
        K['heizstab'] = {'speicher': 'puffer'}
    if {'waermepumpe', 'puffer', 'warmwasser'} <= set(pl) and a.get('warmwasser') == 'wp':   # WP_WW_V1 (V17): die WP laedt Warmwasser mit Vorrang und den Puffer
        K['waermepumpe'] = {'speicher': 'warmwasser,puffer'}
    if {'holzkessel', 'puffer', 'warmwasser'} <= set(pl) and a.get('warmwasser') == 'heizung':   # WW_WIRKT_V1 (V18): Warmwasser von der Heizung mit Holzkessel -- der Kessel laedt zuerst das Warmwasser (Ventil/Thermostat), dann den Puffer
        K['holzkessel'] = {'speicher': 'warmwasser,puffer'}
    if {'puffer', 'warmwasser'} <= set(pl) and a.get('warmwasser') == 'puffer':   # WW_VOM_PUFFER_V1 (V27, Verteiler V156 WW_AUS_PUFFER_V1): der Verbrauch des Boilers zaehlt zum Puffer
        K['puffer'] = {'speicher': 'warmwasser'}
    if 'solarthermie' in pl and 'warmwasser' in pl and a.get('solarthermie') in ('ww', 'beides'):   # WW_SPEICHER_V1 (V16): Solar zuerst ins Warmwasser
        K['solarthermie'] = {'speicher': 'warmwasser' if a.get('solarthermie') == 'ww' or 'puffer' not in pl else 'warmwasser,puffer'}
    return K


def baum_luecken(antworten):
    """BAUM_V2: was gefragt ist, aber die Steuerung noch nicht plant -> [Klartext] (leer = alles geplant). Eine Wahrheit fuer CLI und Abschluss."""
    a = antworten_neu(antworten) or {}
    pl, _f, g = baum(a)
    L = []
    if hb_da(a):   # HAUSBILD_V1: was nur gezeigt wird, sagt die Seite "Stimmt das so?" -- hier nur, was der Mensch noch tun kann
        S, KW = hb_standort(a)[2], hausbild().knapp(hb_standort(a)[2])
        if S['geraete']:
            L.append('Die Warmwasser-W\u00e4rmepumpe plant die App als Ger\u00e4t: auf der Ger\u00e4te-Seite w\u00e4hlen.')
        if 'waermepumpe' in pl and set(KW.get('puffer') or ()) & {'speicher', 'zapf_kwh_tag'} and 'warmwasser' not in str((KW.get('waermepumpe') or {}).get('speicher') or ''):
            L.append(WW_PUFFER_WARM)
        return L
    if a.get('warmwasser') == 'wp' and 'waermepumpe' not in pl:
        L.append('Warmwasser von der W\u00e4rmepumpe, aber keine W\u00e4rmepumpe als Heizung gew\u00e4hlt: das Warmwasser wird nicht geplant.')
    if a.get('warmwasser') == 'bwwp':
        L.append('Die Warmwasser-W\u00e4rmepumpe plant die App als Ger\u00e4t: auf der Ger\u00e4te-Seite w\u00e4hlen.')
    if 'heizstab' in heiz_wahl(a) and not heizstab_puffer(a):   # HEIZSTAB_PUFFER_V1: ein Heizstab im Puffer allein wird geplant
        L.append(HEIZ_ZWEI if 'heizstab' in pl else HEIZ_LUECKE)
    if 'solarthermie' in pl and 'puffer' not in pl:
        L.append('Solarthermie wird nur mit Pufferspeicher geplant; hier noch nicht.')
    elif 'solarthermie' in pl and a.get('solarthermie') in ('ww', 'beides') and 'warmwasser' not in pl and a.get('warmwasser') != 'kombi':   # WW_SPEICHER_V1: der Plan rechnet sie dann in den Puffer (Paar)
        L.append('Solarthermie ins Warmwasser, aber kein Warmwasserspeicher gew\u00e4hlt: sie werden f\u00fcr den Puffer geplant.')
    if a.get('warmwasser') in ('kombi', 'puffer') and 'puffer' not in pl:   # WW_SPEICHER_V1 (V16), WW_VOM_PUFFER_V1
        L.append('Warmwasser %s Pufferspeicher, aber kein Puffer gew\u00e4hlt: das Warmwasser wird nicht geplant.' % ('im' if a['warmwasser'] == 'kombi' else 'vom'))
    elif a.get('warmwasser') in ('kombi', 'puffer') and 'waermepumpe' in pl:   # WW_AUS_PUFFER_V1 (Verteiler V156): der Boiler bleibt bis zu 5 K kuehler als das, worauf die Waermepumpe den Puffer laedt
        L.append(WW_PUFFER_WARM)
    if HEIZ_WAHL and 'direkt' in str(a.get(HEIZ_WAHL_ID) or '').split(','):   # HEIZ_WAHL_V1 (Nutzer 21.12. 14:40: Strom direkt waere leicht zu steuern)
        L.append(HEIZ_DIREKT)
    return L


def listen_frei(KAT, S):
    """LISTE_WEICHT_V1 (22.12.2026, Messung fremde Haeuser: der Mensch waehlte fuer die PV-Leistung den Wert, der still schon als Wechselrichter-Ausgang stand,
    und das Uebernehmen lehnte ab): traegt eine Einzel-Rolle eine Entity, die auch in einer freiwilligen Liste steht, faellt die Liste weg -- ganz, denn
    eine Summe mit einem Teil weniger waere falsch, und ohne sie rechnet der Plan mit der Einzel-Rolle. Aendert S."""
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    name = {(e.get('platz'), e.get('feld')): k for k, e in K.items() if e.get('gruppe') == 'rolle' and e.get('platz')}
    einzeln = [(name.get((d.get('platz'), f)), w) for d in S['dinge'] for f, w in (d.get('rollen') or {}).items() if isinstance(w, str)]
    for d in S['dinge']:
        for k in (RJ.get(d.get('platz')) or []) if d.get('platz') else []:
            f = K[k].get('feld')
            w = d['rollen'].get(f)
            if isinstance(w, list) and not K[k].get('pflicht', True) and any(x in w and (K.get(n) or {}).get('sonst_aus') != k for n, x in einzeln):   # "laeuft" aus der Leistung wird umgerechnet und nimmt ihr nichts (die Umrechnung kommt nach, wenn die Einheit gerade fehlt)
                del d['rollen'][f]
                if k in (S.get('umkehren') or []):
                    S['umkehren'] = [x for x in S['umkehren'] if x != k]
                    if not S['umkehren']:
                        del S['umkehren']
    return S


def geraet_text(Z, eid):
    """GERAET_NAME_V1 (22.12.2026, Zweitpruefer), rein: wie ein Geraet ohne Platz heisst -- sein Name in Home Assistant ohne das Wort fuer die Leistung am Ende
    ('Aquarium Leistung' -> 'Aquarium'). Ohne Namen, oder bleibt nichts uebrig: '' (dann nennt die App die Kennung)."""
    w = str((((Z or {}).get(eid) or {}).get('attributes') or {}).get('friendly_name') or '').split()
    while w and (re.sub(r'[^a-z]', '', w[-1].lower()) in LEISTUNG_WORTE or not re.search(r'\w', w[-1])):
        w.pop()
    return ' '.join(w)[:60].strip()


def entwurf_bauen(KAT, antworten, ziele, wahl, umkehren=(), verbraucher=(), schaltbar=(), text=None, angabe=None, vorlage_ohne=(), stellen=(), geraete=None, zustaende=None, griffe=None, geraet_alt=None, fehlt=(), wie_gewaehlt=False, app_geraete=()):
    """EINRICHTUNG_V4: Antworten -> Standort in der Form von anlage.json (ANLAGE_V9), ohne die Marke 'entwurf' (die setzen --aus und die Integration).
    Eine Wahrheit fuer CLI (einrichten: alle Vorbelegungen) und Integration (die Antworten im Dialog). antworten = {knoten: wert}, wahl = {rolle: entity |
    [entity]}, verbraucher = [{'entity', 'platz' (ein Platz der Art verbraucher oder None), 'text'}] in Reihenfolge, schaltbar = Entities mit Schalter am
    Geraet (Kennwert schaltbar: nur ein Vermerk fuer das Uebernehmen, kein Leser). Ding je Platz: Netz immer, Baum-Plaetze mit Ja, umgebung mit einem Wert,
    verbraucher am Platz; jedes weitere gewaehlte Geraet ein Ding ohne Platz (nie ausser_grundlast/steuerbar), mit seinem Namen aus Home Assistant (geraet_text).
    app_geraete = [{'id', 'messung'}] -- die Geraete, die die App schaltet (Overlay): was am selben Sensor misst, bekommt deren Kennung (ein Geraet, nicht zwei), jedes
    andere nie (sonst lehnt die App den Standort ab).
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
    Pflicht-Rollen eines Stellwegs mit nein); rechnet er nicht, faellt ihr Platz weg (platz_ohne).
    STELLER_BRAUCHT_V1: fehlt einem Steller ein Wert (baustein_offen), stellt im Entwurf niemand; mit wie_gewaehlt bleibt die Antwort (steller_angebot: was ginge,
    solange die Werte-Seiten noch kommen)."""
    PL = KAT.get('plaetze') or {}
    K = KAT['eintraege']
    RJ = rollen_je_platz(KAT)
    antworten = antworten_neu(antworten)   # V13
    antworten = dict(antworten, **{'adapter.' + a_: 'niemand' for a_ in (() if wie_gewaehlt else baustein_offen(KAT, antworten, wahl, fehlt))})   # STELLER_BRAUCHT_V1: fehlt ihm ein Wert, stellt hier niemand (sonst lehnt das Uebernehmen den Entwurf ab)
    pl_baum, faehig, _g = baum(antworten)
    weg_ = {p: k for p, k in plaetze_weg(KAT, antworten, wahl, fehlt).items() if p in pl_baum}   # FEHLT_HIER_V1
    pl_baum = set(pl_baum) - set(weg_)
    faehig = set(faehig) | faehig_fragen(antworten, pl_baum)   # V13 NETZLADEN_FRAGE_V1
    sw_aus = stellweg_aus(KAT, antworten)   # V6
    if GRIFFE_EINRICHTUNG and antworten.get('adapter.sg_ready') in WP_OHNE_KONTAKT and 'sg_ready' in griff_wege(KAT):   # GRIFFE_EINRICHTUNG_V1: ueber die Integration -- der Kontakt entfaellt
        sw_aus = set(sw_aus) | kontakt_rollen(KAT)
    kw_baum = baum_kennwerte(antworten, pl_baum)   # BAUM_V2
    sb = set(schaltbar)
    vp, rest = {}, []
    app = {x['id']: x.get('messung') for x in app_geraete or ()}
    app_von = {m: i for i, m in app.items() if m}
    for v in (verbraucher if antworten.get(GERAETE_KNOTEN) == 'ja' else ()):
        if (v.get('platz') in PL and PL[v['platz']].get('art') == 'verbraucher' and v['platz'] not in vp and app.get(v['platz'], v['entity']) == v['entity']
                and app_von.get(v['entity'], v['platz']) == v['platz']):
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
            if w and k not in sw_aus and (p != KESSEL_PLATZ or feld_passt(k, antworten)):   # V6: ein Stellweg mit nein bekommt keine Rolle
                R[K[k]['feld']] = w
        if p in IMMER or p in pl_baum or (kessel_da(antworten) if p == KESSEL_PLATZ else a == 'umgebung' and R):   # KESSEL_V1: auch ohne Wert, sonst lie\u00dfe sich sp\u00e4ter keiner zuordnen
            D.append({'id': p, 'art': a, 'platz': p, 'text': str(PL[p].get('text') or ''), 'rollen': R, 'kennwerte': dict(kw_baum.get(p) or {})})   # BAUM_V2
    ids = {d['id'] for d in D}
    for v in rest:
        i = re.sub(r'[^a-z0-9_]', '_', str(v['entity']).split('.', 1)[-1].lower())[:40] or 'geraet'
        j, n = i, 2
        if app_von.get(v['entity']) and app_von[v['entity']] not in ids:
            j = app_von[v['entity']]
        else:
            while j in ids or j in app:
                j = '%s_%d' % (i, n); n += 1
        ids.add(j)
        D.append({'id': j, 'art': 'verbraucher', 'platz': None, 'text': str(v.get('text') or geraet_text(zustaende, v['entity'])), 'rollen': {'w': v['entity']},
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
    
    S = {'version': 'ANLAGE_V9', 'standort': text or 'ENTWURF %s -- nicht uebernommen' % VERSION, 'dinge': D, 'bausteine': B,
         'ziele': {z: w for z, w in dict(ziele).items() if z not in ZIEL_OHNE_VORBELEGUNG or set(ZIEL_NUR_MIT.get(z) or da) & da}}   # ZIEL_OHNE_VORBELEGUNG: ohne Waermepumpe hat niemand ihre Quelle genannt -- steht sie da, rechnet der Plan damit (V156)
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
    if antworten.get('adapter.sg_ready') == 'evcc' and wp_evcc_weg(KAT) is not None and GRIFF_PLATZ['sg_ready'] in da:   # WP_EVCC_V1
        SW['sg_ready'] = 'evcc'
    if antworten.get(EVCC_VORRANG_ID) == 'ja' and antworten.get('adapter.auto') == 'evcc' and evcc_vorrang_wer(KAT, da, 'sg_ready' in SW or antworten.get('adapter.sg_ready') == 'eigen'):   # EVCC_VORRANG_V1
        SW[RAHMEN_SW] = 'eigen'
    for a_, G_ in sorted((griffe or {}).items()) if GRIFFE_EINRICHTUNG else ():   # GRIFFE_EINRICHTUNG_V1: das Geraet am Ding seines Platzes (nur mit Steller ha_profil)
        d_ = next((d for d in D if d['platz'] == GRIFF_PLATZ.get(a_)), None)
        if d_ is not None and a_ in griff_wege(KAT) and SW.get(a_) == 'ha_profil' and isinstance(G_, dict):
            d_['geraet'] = griff_geraet(a_, G_, (geraet_alt or {}).get(a_))
    if griffe is not None and griffe.get('hausakku', 0) is not None and B.get('netzladen') and SW.get('hausakku') == 'ha_profil':   # None = GRIFFE_UNBEKANNT_V1: die App beh\u00e4lt ihr Ger\u00e4t und nennt es nur nicht. NETZLADEN_OHNE_GRIFF_V1: ohne das, womit die App es ausl\u00f6st, plante sie ein Laden, das niemand tut
        ak_ = next((d.get('geraet') for d in D if d['platz'] == 'hausakku'), None) or {}
        B['netzladen'] = bool(((ak_.get('schalten') or {}).get('griffe') or {}).get('netzladen'))
    if B.get('netzladen') and antworten.get('adapter.hausakku') == 'niemand':   # NETZLADEN_NIEMAND_V1: sonst stuende jede billige Nacht eine Ladung im Plan, die niemand ausloest
        B['netzladen'] = False
    if SWD and geraete is not None:   # STELLEN_SPERRE_V1
        S['stellen_sperre'] = _A().stellen_sperre(D, geraete, KAT)
    if SW:
        S['stellwege'] = SW
    for kk in sorted(angabe or {}):   # V12: die Angaben als Kennwerte
        w = angabe[kk]; p, _s, n = str(kk).partition('.')
        if w is None or w == '' or (n == 'zapf_kwh_tag' and hb_angabe(antworten, p, n, 'kombi') is False):   # HAUSBILD_V1: dieser Wert sagt zugleich, dass das Duschwasser aus dem Pufferspeicher kommt -- tut es das nicht mehr, faellt er
            continue
        wort_ = p == 'pv' and (re.match(r'(dach|wr)\d+_name\Z', n) and dach_name(w) == w or re.match(r'(dach|wr)\d+_mess\Z', n) and isinstance(w, str) and len(w) <= 255 and re.match(r'sensor\.[a-z0-9_]+(,sensor\.[a-z0-9_]+)*\Z', w))   # DACH_NAME_V1, PV_WR_V1
        fe = None if wort_ else angabe_fehler(KAT, p, n, w)
        if fe:
            raise ValueError('Angabe: ' + fe)
        for d in D:
            if d['platz'] == p:
                d['kennwerte'][n] = w if wort_ else int(w) if float(w).is_integer() else float(w); break
    if vorlage_ohne:
        S['ohne_vorlage'] = sorted(set(vorlage_ohne))
    if hb_da(antworten):   # HAUSBILD_V1: was die App nur zeigt, steht am Standort (Bild, Neu konfigurieren, Plan: keine Luecke fuer einen Speicher, den es warm haelt)
        ng_ = hb_standort(antworten, tuple(hb_ohne(KAT, antworten, wahl, fehlt)))[2]['nur_gezeigt']
        if ng_:
            S['nur_gezeigt'] = json.loads(json.dumps(ng_))
    aw_ = {k_: w_ for k_, w_ in sorted((antworten or {}).items()) if isinstance(w_, str) and (k_.startswith(HB_VOR) or (k_.startswith('frage.') and k_ != HEIZ_WAHL_ID) if hb_da(antworten) else k_ in _g or k_.startswith('frage.'))}   # ANTWORTEN_V1: was der Mensch gesagt hat, steht am Standort
    if SW.get('sg_ready') != 'ha_profil':
        aw_.pop(WP_RELAIS_ID, None)   # SG_RELAIS_V1: ohne Waermepumpe im Entwurf schaltet auch kein Relais
    if antworten.get('adapter.auto') != 'evcc' or not evcc_vorrang_wer(KAT, da):   # EVCC_VORRANG_V1: ohne Wallbox an evcc keine Antwort dazu
        aw_.pop(EVCC_VORRANG_ID, None)
    aw_.update({'weg.' + p_: ','.join(sorted(k_ for k_ in set(fehlt or ()) if (K.get(k_) or {}).get('platz') == K[weg_[p_]]['platz'] and isinstance(K[k_].get('fehlt'), dict) and K[k_]['fehlt'].get('ohne_platz') and not (wahl or {}).get(k_))) for p_ in weg_})   # welcher Teil wegfiel und an welchem Wert es lag: Neu konfigurieren zeigt es wieder an
    sonst_ = {k_ for k_ in set(fehlt or ()) if (K.get(k_) or {}).get('platz') in weg_ and not (wahl or {}).get(k_)} - {x_ for p_ in weg_ for x_ in aw_['weg.' + p_].split(',')}
    if sonst_:   # WEG_SONST_V1 (23.12.2026, Gesamtpruefung: beim zweiten Mal hing man am Fuehler des Boilers): fiel ein Teil nur mit einem anderen weg, bleibt auch gemerkt, was es an ihm nicht gibt
        aw_['weg.sonst'] = ','.join(sorted(sonst_))
    hk_aus = hk_nein(antworten)   # HK_BLEIBT_V1 (24.12.2026): "Nein" und spaeter wieder "Ja" zur Heizkurve -- ihre Werte stehen wieder da (die zwei Punkte der Kurve sind einander zu aehnlich, um sie sicher vorzuschlagen)
    for k_, w_ in sorted((wahl or {}).items()):   # und was der Mensch an so einem Teil doch gewaehlt hat (Fuehler am Puffer): beim naechsten Mal steht es wieder da
        if w_ and (K.get(k_) or {}).get('gruppe') == 'rolle' and (K[k_].get('platz') in weg_ and not K[k_].get('adapter') or K[k_].get('adapter') in hk_aus) and '.es_norm_' not in str(w_):
            aw_['weg.wert.' + k_] = ','.join(w_) if isinstance(w_, (list, tuple)) else str(w_)
    if ANTWORTEN and aw_:
        S['antworten'] = aw_
    fh_ = fehlt_liste(KAT, D, set(fehlt or ()) | set(sw_aus))   # FEHLT_HIER_V1
    if fh_:
        S['fehlt_hier'] = fh_
    ns_ = zweiter_ns(KAT, S, antworten)   # V13 ZWEITER_SCHREIBER_V1: ohne Ja kein Schluessel (Referenzstandort: wie V12)
    if ns_:
        S['nicht_scharf'] = ns_
    if zustaende is not None:   # NORM_EINRICHTUNG_V1 (EINRICHTUNG_V18): mit den Zustaenden die stille Umrechnung
        S = akku_teilen(KAT, S, zustaende, wahl)   # AKKU_EVCC_V1
        S = normierung_bilden(KAT, zustaende, S)
    return listen_frei(KAT, S)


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
    bo_ = {k for L in baustein_offen(KAT, antworten, {f['rolle']: f.get('vorbelegung') for f in E['fragen'] if f.get('rolle')} | {o['rolle']: o['entity'] for o in E['ohne_frage']}).values() for k in L}   # STELLER_BRAUCHT_V1: danach fragt die Seite
    S = []
    AG = {q['seite'] for q in angaben(KAT, antworten, {}, E.get('fehlt') or ())}   # V12: eine Werte-Seite auch nur mit einer Angabe (ANGABEN_SEITE ist keine Werte-Seite)
    st_R, st_n = [], 0   # V6: die Seite steuerung
    for gid, gpl in WERTE:
        if gid == GERAETE_KNOTEN:
            if antworten.get(GERAETE_KNOTEN) == 'ja':
                S.append((gid, [f['id'] for f in E['fragen'] if f['art'] in ('verbraucher', 'schaltbar', 'stellen')], 0))   # V14: dazu stellen
            continue
        if gid == 'umgebung':
            gpl = umgebung_plaetze(PL)
        R, n = [], 0
        for p in gpl:
            if p not in PL or not (p in IMMER or p in pl_baum or PL[p].get('art') == 'umgebung'):
                continue
            if p == KESSEL_PLATZ and not kessel_da(antworten):   # KESSEL_V1
                continue
            for k in RJ.get(p, []):
                a = K[k].get('adapter')
                if k in sw_aus:
                    continue   # V6: Stellweg mit Baustein ohne ja -- nicht gefragt, nicht im Entwurf
                if a in AD:
                    if k in O:
                        st_n += 1
                    elif k in F or k in bo_ or K[k].get('pflicht', True):
                        st_R.append(k)
                    continue
                if k in O:
                    n += 1
                elif k in F or k in bo_ or (K[k].get('pflicht', True) and PL[p].get('art') != 'umgebung'):
                    R.append(k)
        ob_ = [i for i, k in enumerate(R) if re.search(r'\.(oben|mitte|unten)_', k)]   # Klickprobe: ein Behaelter liest sich von oben nach unten
        for i, k in zip(ob_, sorted((R[i] for i in ob_), key=lambda k: (k.split('.')[0], ('oben', 'mitte', 'unten').index(re.search(r'\.(oben|mitte|unten)_', k).group(1)), k))):
            R[i] = k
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
    if hb_da(antworten):   # HAUSBILD_V1: die Knoten hat das Hausbild schon beantwortet, hier stehen nur noch die Steller; am Ladekabel mit Messung stellt niemand
        nie = 'auto' in pl and 'wallbox' not in (hb_standort(antworten)[0].get('strom') or ())
        L = [f for f in L if f.get('art') in ('adapter', 'frage') and not (nie and f.get('platz') == 'auto') and (f.get('platz') is None or f['platz'] in set(pl) | set(IMMER))]
    return L


def seiten(E, KAT, antworten, Z=None):
    """EINRICHTUNG_V4: Zahl der Dialog-Seiten fuer diese Antworten: Stufe 1 + Stufe 2 (nur wenn ein Knoten der Stufe 2 gestellt ist) + Werte-Seiten + Abschluss.
    V6: Stufe 2 auch, wenn dort nur eine Stellweg-Frage steht (stufe2())."""
    tarif = 1 if [q for q in angaben(KAT, antworten, _wahl_vor(E), E.get('fehlt') or ()) if q['seite'] == ANGABEN_SEITE] else 0   # V12: die Seite der Angaben am Netz
    dach = 1 if dach_gefragt(KAT, antworten, _wahl_vor(E), Z) else 0   # DACH_FRAGE_V1: die Seite der Solarmodule
    return 1 + (1 if stufe2(E, antworten) else 0) + len(werte_seiten(E, KAT, antworten)) + dach + tarif + 1


def _w_sensoren(Z, G):
    """EINRICHTUNG_V4: die gemessenen Leistungen fuer die Geraete-Wahl -> [(entity, text, schalter|None)]: sensor in W, kW oder MW, mit Geraet aus der Registry (ohne
    Registry: jeder solche sensor), nicht versteckt, Geraet nicht deaktiviert und kein Dienst; Reihenfolge nach Text. schalter = ein switch am selben Geraet."""
    L = []
    GE = (G or {}).get('entities') or {}
    GG = (G or {}).get('geraete') or {}
    sw = {}
    for e, v in GE.items():
        if e.startswith('switch.') and (v or {}).get('geraet'):
            sw.setdefault(v['geraet'], []).append(e)
    for e, z in Z.items():
        if not e.startswith('sensor.') or not isinstance(z, dict) or ((z.get('attributes') or {}).get('unit_of_measurement')) not in MESS_WATT:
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
    ZF = ohne_eigene(Z, G)   # EIGENE_NIE_V2: gesucht wird nur im Haus, nie in dem, was die App selbst meldet
    V = A.vorschlag(ZF, G)
    PK = preis_kandidaten(Z) if PREIS_ROLLE in V else []   # PREIS_WAHL_V1: Preisreihen jeder Form zuerst
    if PK:
        V[PREIS_ROLLE] = preis_vorn(V[PREIS_ROLLE], PK)
    if V.get(DACH_PROGNOSE[0]):   # PROGNOSE_REICHT_V1
        V[DACH_PROGNOSE[0]] = kurve_vorn(V[DACH_PROGNOSE[0]], Z)
    VG = A.vorschlag_geraete(ZF, G) if G is not None else None
    fragen, ohne = [], []
    rollen_je = rollen_je_platz(KAT)
    mit = {p: sum(1 for k in rollen_je.get(p, []) if V.get(k)) for p in PL}
    HE = heute_wahl(Z, KAT['eintraege'])   # HEUTE_BLEIBT_V1
    mit_baum = {p: n or int(any(KAT['eintraege'][k].get('platz') == p for k in HE)) for p, n in mit.items()}   # V5: der Baum fragt mit allen Plaetzen; was heute eingerichtet ist, zaehlt auch mit fremdem Namen
    # JA_BELEGT_V1 (21.12.2026, fremde Haeuser: "Ja, Wallbox" und "Ja, Akku" vorgewaehlt, wo es keine gibt): gefunden ist, was auch als Wert vorbelegt wuerde
    voll = {p: sum(1 for k in rollen_je.get(p, []) if k not in KEIN_FUND and V.get(k) and (V[k][0].get('vorbelegbar') or any(c.get('da') for c in V[k]))) for p in PL}   # auch, wo der Mensch unter mehreren waehlt: den Teil gibt es
    for p in (A.platz_erkannt(ZF, G) if hasattr(A, 'platz_erkannt') else ()):   # PLATZ_ERKANNT_V1
        voll[p] = max(1, voll.get(p, 0))
    VB = [p for p in PL if PL[p].get('art') == 'verbraucher']
    WS = _w_sensoren(ZF, G)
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
        if isinstance(antworten_ein.get(HEIZ_WAHL_ID), str):   # HEIZSTAB_PUFFER_V1: die Haken tragen den Platz des Heizstabs im Puffer
            antworten[HEIZ_WAHL_ID] = antworten_ein[HEIZ_WAHL_ID]
        if hb_da(antworten_ein):   # HAUSBILD_V1
            antworten.update({k: v for k, v in antworten_ein.items() if k.startswith(HB_VOR)})
        antworten = {k: v for k, v in antworten.items() if k in baum(antworten)[2] or k.startswith('adapter.') or k.startswith('frage.') or k.startswith(HB_VOR)}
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
        if a == 'auto' and vb_a == 'offen' and 'evcc' in w_a and any(V.get(k) and V[k][0].get('vorbelegbar') and 'von evcc' in (V[k][0].get('gruende') or []) for k in ra):
            fragen[-1]['gefunden_steller'] = 'evcc'   # EVCC_VORWAHL_V1 (22.12.2026, Messung fremde Haeuser): evcc fuehrt die Wallbox schon -- so steht es da; scharf wird davon nichts
        if antworten_ein is not None and not _raten:   # geraten wird immer gleich, ob die Annahme etwas verneint oder nicht
            antworten['adapter.' + a] = steller(KAT, a, antworten_ein.get('adapter.' + a))
        else:
            antworten['adapter.' + a] = w_a[0] if vb_a == 'nein' else steller(KAT, a, 'ja')
    if 'sg_ready' in griff_wege(KAT) and mit_baum.get(GRIFF_PLATZ['sg_ready']) and GRIFF_PLATZ['sg_ready'] in baum(antworten)[0]:   # GRIFFE_EINRICHTUNG_V1: die Waermepumpe ueber den Kontakt oder ueber ihre Integration -- nur, wenn der Baum sie traegt
        kn = next((kid for kid, _el, _t, aw in BAUM for _w, pl_, _f in aw if GRIFF_PLATZ['sg_ready'] in pl_), None)
        fragen.append({'id': 'adapter.sg_ready', 'stufe': 'steuerung', 'art': 'adapter', 'adapter': 'sg_ready', 'platz': GRIFF_PLATZ['sg_ready'], 'knoten': kn,
                       'text': GRIFF_WP_FRAGE[0], 'werte': list(GRIFF_WP_FRAGE[1]), 'werte_text': list(GRIFF_WP_FRAGE[2]), 'vorbelegung': wp_weg_vor(KAT, Z, V, G),
                       'grund': 'nach dem, was gefunden wurde', 'fest': True})
        w_ = (antworten_ein or {}).get('adapter.sg_ready')
        antworten['adapter.sg_ready'] = w_ if w_ in GRIFF_WP_FRAGE[1] or (w_ == 'evcc' and wp_evcc_weg(KAT) is not None) else fragen[-1]['vorbelegung']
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
            if vb_ == 'nein' and w_ != 'ja':   # HK_STILL_V1 (22.12.2026, Klickprobe Haus 4): keine Kurve in Home Assistant gefunden -- keine Frage, unter Konfigurieren bleibt sie
                fragen[-1]['still'] = True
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
        if hb_da(antworten) and antworten.get(HB_VOR + 'vertrag') in (('fest',) if zeiten_da() else ('fest', 'zeiten')) and nur_ja(fid_) != 'ja':   # PREIS_ZEITEN_V1: nachts billiger lohnt sich; NETZLADEN_NUR_WECHSEL_V1 (22.12.2026, Klickprobe Haus 3): mit einem festen Preis ist der Strom nie billiger -- keine Frage, unter Konfigurieren bleibt sie
            fragen[-1]['still'] = True
        if kn_ in gest_:
            antworten[fid_] = nur_ja(fid_)
    for a in ZWEITER_STELLGLIEDER:
        x = AD.get(a)
        kn_ = kn_von(x.get('platz')) if isinstance(x, dict) else None
        if kn_ is None or kn_ not in vb_baum or not mit_baum.get(x.get('platz')):
            continue
        fid_ = ZWEITER_FRAGE + a
        fragen.append({'id': fid_, 'stufe': 'steuerung', 'art': 'frage', 'platz': x['platz'], 'knoten': kn_, 'stellglied': a, 'text': ZWEITER_TEXT % ZWEITER_NAMEN[a],
                       'hinweis': ZWEITER_HINWEIS, 'werte': ['nein', 'ja'], 'werte_text': [ANTWORT['nein'], ANTWORT['ja']], 'vorbelegung': 'nein', 'grund': 'Vorgabe nein'})
        if kn_ in gest_:
            antworten[fid_] = nur_ja(fid_)
    pl_baum, _fa, _g = baum(antworten)
    sw_aus = stellweg_aus(KAT, antworten)   # V6: Rollen eines Stellwegs mit nein nehmen nichts (wie ein verneinter Platz)
    if antworten_ein is not None:   # V5: nur die Plaetze, die der Baum traegt, nehmen Kandidaten (Werte, Listen, Geraete, Entdoppeln)
        traegt = set(pl_baum) | set(IMMER) | {p for p in PL if PL[p].get('art') == 'umgebung' and (p != KESSEL_PLATZ or kessel_da(antworten))} | (set(VB) if antworten.get(GERAETE_KNOTEN) == 'ja' else set())
        mit = {p: (n_ if p in traegt else 0) for p, n_ in mit.items()}
    # 2 Ziele
    ziele = {}
    for z, d in sorted((KAT.get('ziele') or {}).items()):
        d = d or {}
        if z in ZIEL_NUR_KONFIG:   # PREIS_PROGNOSE_V1: keine Frage, ohne Eintrag gilt die Vorgabe
            continue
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
            if e.get('liste') and kand_g and any(c.get('gleich') for c in kand_g):   # ZWEI_WR_V1 (23.12.2026): eine Liste je Wechselrichter nennt auch die gleichartigen, nicht nur den mit dem Akku -- der andere fehlte im Verbrauch des Hauses
                zu_g = {h for c in kand_g for h in [c.get('geraet')] + (c.get('gleich') or [])}
                kand_g = [c for c in kand if c.get('geraet') in zu_g]
            if e.get('liste') and not any(c.get('vorbelegbar', True) for c in kand_g):   # WP_STROM_V1: am vorgeschlagenen Geraet passt keiner (evcc fuer die Waermepumpe) -- dann zaehlt, wer sonst den Namen traegt
                kand_g = []
            liste = kand_g if (g0 and kand_g) else kand
            if g0 and kand_g and not e.get('liste'):   # V5: das vorbelegte Geraet ordnet nur innerhalb gleich vieler Gruende (V4: seine Kandidaten vor allen, auch vor mehr Gruenden)
                im_g = {c['entity'] for c in kand_g}
                liste = sorted(kand, key=lambda c: _rang(c) + (c['entity'] not in im_g,))   # ZWEIT_V1: Unpassendes bleibt hinten
            elif VG is not None and not g0 and not e.get('liste'):   # V8 (Nacht 9 N3): ohne eindeutiges Geraet ruecken Kandidaten an einem Geraet, das fuer einen anderen Teil vorn ist, innerhalb gleich vieler Gruende nach hinten
                liste = sorted(kand, key=lambda c: _rang(c) + (eigner.get(c.get('geraet'), t) != t,))
                kand = liste
            if PK and k == PREIS_ROLLE:   # PREIS_WAHL_V1: die Preisreihen bleiben vorn (stabil, sonst wie sortiert)
                liste = kand = sorted(liste, key=lambda c: not c.get('preisreihe'))
            if k == DACH_PROGNOSE[0]:   # PROGNOSE_REICHT_V1
                liste = kand = kurve_vorn(liste, Z)
            gesehen = {c['entity'] for c in liste[:ANGEBOT // 2]}
            angebot = list(liste[:ANGEBOT // 2]) + [c for c in kand if c['entity'] not in gesehen][:ANGEBOT - min(len(liste), ANGEBOT // 2)] if (g0 and kand_g) else list(kand[:ANGEBOT])
            if e.get('liste'):
                top = len(liste[0]['gruende']) if liste else 0
                vb = [c['entity'] for c in liste if len(c['gruende']) == top and c.get('vorbelegbar', True)][:6] if liste else []   # RANKING_V1: nur Passendes
                zu_g = {h for c in liste if c['entity'] in vb for h in c.get('gleich') or ()} - {c.get('geraet') for c in liste if c['entity'] in vb}
                for h in sorted(zu_g):   # ZWEI_WR_V1: der gleichartige passt auch, nur nennt sein Name ein Wort weniger ("SH10RT Daily yield" neben "Inverter Daily yield")
                    h_ = [c for c in liste if c.get('geraet') == h and c.get('vorbelegbar', True)]
                    vb += [c['entity'] for c in h_ if len(c['gruende']) == len(h_[0]['gruende'])]
                vb += [c['entity'] for c in liste if c['entity'] not in vb and c.get('vorbelegbar', True) and set(c.get('zwilling') or ()) & set(vb)]   # OHNE_GERAET_V1: so auch der zweite ohne Geraet, dem ein Grund fehlt
                if len(vb) > 6 or len(vb) == 6 and len([c for c in liste if len(c['gruende']) == top]) > 6:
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
            if vb is None and any(c.get('mehrere') for c in kand):   # NUR_EIN_GERAET_V1: zwei Geraete kommen gleich in Frage -- schon die Ersteinrichtung fragt, welches gilt
                fragen[-1].update(mehrere=True, grund='mehrere Geraete kommen in Frage')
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
    fest = set(benutzt); in_liste = {}
    for f in fragen:
        if f['art'] == 'liste':
            benutzt.update(f['vorbelegung'])
            for x in f['vorbelegung']:
                in_liste.setdefault(x, set()).add(f['rolle'])
    zu = lambda f, x: x in benutzt and (x in fest or in_liste.get(x) != {K[f['rolle']].get('sonst_aus')})   # vergeben? LAEUFT_AUS_LEISTUNG_V1: "laeuft" aus der Stromaufnahme ist eine umgerechnete Entity -- die Leistung selbst bleibt in ihrer Liste
    # 3b Zuteilung: je Runde die Rolle, deren erster freier Kandidat die meisten Gruende hat. V4: eine verschobene Rolle reiht sich mit ihrem neuen
    #    Kandidaten neu ein (V3 nahm ihn sofort und nahm so einer spaeteren Rolle ihren ersten Kandidaten -- gemessen 13.11. 17:57); ohne Konflikt wie V3
    rest = list(einzel)
    while rest:
        frei = [next((c for c in f['angebot'] if not zu(f, c['entity']) and c.get('vorbelegbar', True)), None) for f in rest]   # RANKING_V1
        i = min(range(len(rest)), key=lambda j: (-(len(frei[j]['gruende']) if frei[j] else -1), 'zusatz' in str(K[rest[j]['rolle']].get('platz')), rest[j]['rolle']))   # FREMD_NAMEN_V1: bei Gleichstand die Anlage vor dem Zusatzakku
        f = rest.pop(i)
        if zu(f, f['vorbelegung']):
            f['grund'] += ', erster Kandidat schon vergeben'
            f['vorbelegung'] = frei[i]['entity'] if frei[i] else None
            rollen_wahl[f['rolle']] = f['vorbelegung']
        if f['vorbelegung']:
            benutzt.add(f['vorbelegung']); fest.add(f['vorbelegung'])
    # NAEHER_VORN_V1 (23.12.2026, Leser: beim Netzzaehler stand das Aquarium vor dem Zaehler, beim Warmwasser der Puffer vor dem Warmwasserspeicher): ist nichts
    #    vorbelegt, steht vorn, was den Teil im Namen traegt; der einzige freie Fuehler am Warmwasserspeicher ist der Vorschlag ("Hast du nur einen, nimm ihn hier")
    for f in fragen:
        if f['art'] in ('rolle', 'liste') and f['rolle'] not in (PREIS_ROLLE, DACH_PROGNOSE[0]) and not f['vorbelegung'] and f['angebot']:   # Preis und Prognose haben ihre eigene Reihenfolge
            nah_ = {c['entity']: _naehe(Z, f['rolle'], K[f['rolle']], c['entity']) for c in f['angebot']}
            f['angebot'] = sorted(f['angebot'], key=lambda c: -nah_[c['entity']])
            if f['rolle'] in EIN_FUEHLER and not rollen_wahl.get('ww.oben_c') and not any(q.get('rolle') == 'ww.oben_c' and q.get('vorbelegung') for q in fragen):
                frei = [c['entity'] for c in f['angebot'] if nah_[c['entity']] >= 2 and c['entity'] not in benutzt and not any(w in re.split(r'[^a-z0-9]+', ('%s %s' % (((Z.get(c['entity']) or {}).get('attributes') or {}).get('friendly_name') or '', c['entity'])).lower()) for w in EIN_FUEHLER_NIE)]
                if len(frei) == 1:
                    f['vorbelegung'] = rollen_wahl[f['rolle']] = frei[0]
                    f['grund'] = 'der einzige freie Fuehler am Warmwasserspeicher'
                    benutzt.add(frei[0]); fest.add(frei[0])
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
        f['werte'], f['werte_text'] = steller_angebot(Z, KAT, antworten, ziele, dict(rollen_wahl, **{k: e for k, e in HE.items() if K[k].get('adapter')}), f['adapter'], G)   # HEUTE_BLEIBT_V1
        if antworten.get(f['id']) not in f['werte']:
            antworten[f['id']] = f['werte'][0]
    evcc_dazu(KAT, Z, fragen, antworten, antworten_ein, ziele, dict(rollen_wahl, **{k: e for k, e in HE.items() if K[k].get('adapter')}), V)   # EVCC_VORRANG_V1, WP_EVCC_V1
    # V12 Angaben: die Kennwerte, die fuer diese Antworten und diese Vorbelegungen gefragt werden (nie vorbelegt: leer = nicht gesetzt)
    fehlt = fehlt_fest(KAT, Z)
    for q in angaben(KAT, antworten, rollen_wahl, fehlt, Z):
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
    if hausbild() is not None:
        R['hausbild'] = hb_gefunden(voll, V, [c for c in PK if preis_wechselt(Z, c['entity'])])   # HAUSBILD_V1: was die Fragen vorgewaehlt zeigen
    R['seiten'] = seiten(R, KAT, antworten, Z)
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
        f = 1000.0 if ((AR.get(d.get('art')) or {}).get('felder') or {}).get(feld, {}).get('einheit') == 'kW' else 1.0
        x = [y for y in (watt(e, f) for e in el) if y is not None]
        return (sum(x), len(x)) if x else (None, 0)

    def watt(e, f=1.0):   # ZWEI_WR_V1: die Einheit der Entity geht vor (ein Wechselrichter in kW neben einem Netz in W galt als "verdreht")
        y = _zahl(Z, e)
        return None if y is None else y * {'W': 1.0, 'kW': 1000.0, 'MW': 1000000.0}.get(((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement'), f)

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
                    ac_betrag += sum(abs(y) for y in (watt(e) for e in el) if y is not None)
                    if tag is True and x < -TOL_W:
                        ac_hinweis.append({'ding': d['id'], 'feld': 'ac_w', 'wert_w': round(x), 'text': 'Summe der Wechselrichter-Ausgaenge negativ bei Tag'})
    if netz is not None and ac is not None:
        bus = netz + ac
        if bus < -TOL_W:   # Netzladen ueber einen Hybrid macht die Summe negativ, der Knoten bleibt plausibel: der ac_w-Hinweis nur mit Knoten
            H += ac_hinweis
        if bus + speicher < -TOL_W and bus < -KNOTEN_ANTEIL * (abs(netz) + ac_betrag + speicher):
            H.append({'ding': 'netz', 'feld': 'w', 'wert_w': round(bus), 'text': 'Knoten Netz + Wechselrichter deutlich negativ (Haus waere negativ): Netz oder Wechselrichter verdreht?'})
    return H


def abschluss(Z, E, domains=None, nur_stellwege=False):
    """Entwurf -> {'pruefe': [...], 'live': pruefe_live_voll, 'hinweise': [...], 'vorzeichen': [...], 'evcc': [...]}; rechnet in einem Wegwerf-Ordner
    (eigenes ANLAGE_DIR), der Katalog ist derselbe. Stellt ANLAGE_DIR danach zurueck. V12: evcc = evcc_erkannt() an diesem Entwurf (kein Befund).
    nur_stellwege (28.12.2026): nur pruefe und evcc, mehr liest steller_angebot nicht; der Rest kostete dort die halbe Zeit und bleibt leer."""
    A = _A()
    td = tempfile.mkdtemp(prefix='einrichtung_')
    alt = _UMG.get('ANLAGE_DIR')
    try:
        kat = os.path.join(A.ordner(), 'katalog.json')
        shutil.copy(kat, os.path.join(td, 'katalog.json'))
        json.dump(E['entwurf'], open(os.path.join(td, 'anlage.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        _UMG['ANLAGE_DIR'] = td; A.neu_laden()
        p = A.pruefe()
        lv, hw = ({}, []) if nur_stellwege else (A.pruefe_live_voll(Z, domains), A.pruefe_hinweise())
        if E.get('geraete') is not None:   # STELLEN_SPERRE_V1: die Stellwege je Geraet frisch gegen den Geraete-Auszug (zwei Schreiber)
            try:
                p = p + [x_ for x_ in A.pruefe_stellen(E['geraete']) if x_ not in p]
            except ValueError:   # fehlerhafte dinge: steht schon in p
                pass
        vz = vorzeichen(A.umkehren_zustaende(Z), A.dinge(), A.katalog()) if not nur_stellwege and not [x for x in p if x.startswith('Ding') or x.startswith('dinge') or x.startswith('umkehren') or x.startswith('Entwurf')] else []   # V3: nach dem Umkehren kein Hinweis mehr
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


def steller_frage(KAT, a):
    """STELLER_FRAGE_V1: der Feldname der Frage, wer diesen Stellweg stellt -- ohne eigenen Satz der Text des Stellwegs."""
    return STELLER_FRAGE.get(a) or anzeige(KAT, a)


def klartext(KAT, t):
    """EINRICHTUNG_V10: in einem Befund-Text jede Katalog-Kennung (Rolle, eigene Ausgabe, Regler) durch ihren Text in Anfuehrungszeichen ersetzen;
    Entity-Kennungen von Home Assistant bleiben."""
    E = KAT.get('eintraege') or {}
    t = re.sub(r'kein Kennwert \w+ am Platz \w+ -- weder dynamischer Preis noch fester Tarif', 'kein fester Preis angegeben', str(t))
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


def eigen_hier(KAT, Z, a):
    """EIGEN_HIER_V1: kann der eigene Weg den Stellweg a an diesem Standort stellen? Ohne Eintrag in EIGEN_BRAUCHT (oder ohne ihn im Katalog) ja. Rein."""
    e = (KAT.get('eintraege') or {}).get(EIGEN_BRAUCHT.get(a))
    return not isinstance(e, dict) or e.get('eid') in (Z or {})


def griff_hier(Z, a, bezug=(), geraete=None, vergeben=None):
    """GRIFF_HIER_V1: gibt es an diesem Standort ueberhaupt etwas, womit der Stellweg a ueber Home Assistant zu stellen waere? Hausakku: eine Zahl, eine Auswahl
    oder ein Schalter, der zum Akku gehoert oder ihn nennt (griff_akku_art); andere: ja. Rein."""
    if a != 'hausakku':
        return True
    dom = {d for _g, _i, _t, D, _p in GRIFF_FELDER[a] for d in D}
    art = griff_akku_art(Z, geraete, bezug, vergeben)
    return any(x.split('.', 1)[0] in dom and not griff_evcc(x, a, geraete, True) and art(x) < 2 for x in ohne_eigene(Z, geraete) if isinstance(x, str))


def griff_vergeben(KAT, a, wahl, griffe=None):
    """GRIFF_VERGEBEN_V1 (23.12.2026, Gesamtpruefung P5-B2: der Lademodus der Wallbox stand auch bei der Waermepumpe vorn) -> {entity: Platz}: was an diesem Haus schon ein
    anderer Teil hat als der von a, als Wert (wahl {Rolle: Entity}) oder als Griff (griffe {Stellweg: {Griff: [Setzung]}}). Was er selbst auch hat, zaehlt nicht. Rein."""
    R, selbst = {}, set()
    for k, w in (wahl or {}).items():
        p = (KAT['eintraege'].get(k) or {}).get('platz')
        for x in (w if isinstance(w, list) else [w]):
            if p and isinstance(x, str):
                (selbst.add(x) if p == GRIFF_PLATZ.get(a) else R.setdefault(x, p))
    for b, G in (griffe or {}).items():
        for S in (S for L in (G or {}).values() for S in L or [] if isinstance(S, dict) and isinstance(S.get('entity'), str)) if b != a else ():
            R[S['entity']] = GRIFF_PLATZ.get(b, b); selbst.discard(S['entity'])
    return {x: p for x, p in R.items() if x not in selbst}


def griff_belegt(KAT, k, griffe, geraete=None):
    """ZWEI_SCHREIBER_V1 (Gegenleser 24.12.2026) -> {entity: Platz}: was schon ein anderer Teil als Griff stellt (griffe {Platz: {Griff: [Setzung]}}) oder die App an einem ihrer
    Geraete (geraete, geraet_schreibt) -- leer fuer Rollen, die nur lesen. Gegenrichtung zu griff_vergeben. Rein."""
    e = KAT['eintraege'].get(k) or {}
    if (e.get('hilfe') or {}).get('art') != 'stellen':   # den Lademodus der Wallbox und die Entladegrenze des Zusatzakkus liest die App nur
        return {}
    return dict(geraete or {}, **{S['entity']: p for p, G in (griffe or {}).items() if p != e.get('platz') for L in (G or {}).values() for S in L or [] if isinstance(S, dict) and isinstance(S.get('entity'), str)})


def geraet_schreibt(standort):
    """GERAET_SCHREIBT_V1 (Gegenleser 24.12.2026): GET standort der App -> {entity: 'geraet:Name'}: was sie an einem ihrer Geraete schaltet (Relais des Heizstabs). Dieselbe Entity
    kann nie zugleich die Waermepumpe sperren; bisher sagte das erst das Uebernehmen. Ohne die Geraete eines Stellwegs, die zeigt schon griff_vergeben. Rein."""
    d = lambda x: x if isinstance(x, dict) else {}
    l = lambda x: x if isinstance(x, list) else []
    aus = {}
    for x, b in [(d(x), d(d(x).get('block'))) for x in l(d(standort).get('geraete_da'))] + [(d(x), d(d(x).get('geraet'))) for x in l(d(d(standort).get('overlay')).get('dinge_dazu'))]:
        if b and not b.get('stellweg') and x.get('platz') not in GRIFF_PLATZ.values():
            for e, _woher, _dienst in _A()._schreib_entities(b, {}):
                aus.setdefault(e, GERAET_VOR + str(b.get('name') or x.get('name') or x.get('text') or 'Ger\u00e4te')[:60])
    return aus


def griff_teil(p):
    """der Name zu einem Platz oder Geraet aus griff_vergeben, griff_belegt, geraet_schreibt. Rein."""
    return p[len(GERAET_VOR):] if str(p).startswith(GERAET_VOR) else GRIFF_TEIL.get(p) or TEIL_NAMEN.get(p, 'Ger\u00e4te')


def griff_doppelt(x, p):
    """ZWEI_SCHREIBER_V1: der Satz dazu, warum die Entity x hier nicht geht. Rein."""
    return '%s geh\u00f6rt schon zu \u201e%s\u201c \u2013 zwei Aufgaben an derselben Einstellung st\u00f6ren sich. Bitte eine andere w\u00e4hlen' % (x, griff_teil(p))


def griff_gehoert(a, x, geraete=None, vergeben=None):
    """GRIFF_EVCC_V1, GRIFF_VERGEBEN_V1: gehoert die Entity x jemand anderem -> (Art, Satz), sonst None. Schon die Seite mit der Wahl sagt es: auf der naechsten gibt es kein
    Feld, um es zu aendern. Rein."""
    if griff_evcc(x, a, geraete):
        return 'evcc', '%s geh\u00f6rt zu evcc \u2013 %s' % (x, 'den Akku stellt die App dort direkt: bei \u201eWer soll den Hausakku steuern?\u201c evcc w\u00e4hlen, oder hier eine Einstellung des Akkus selbst'
                                                    if a == 'hausakku' else 'das stellt die App dort schon selbst, hier bitte eine Einstellung der W\u00e4rmepumpe w\u00e4hlen')
    if x in (vergeben or {}):
        return 'vergeben', '%s geh\u00f6rt schon zu \u201e%s\u201c \u2013 zwei Aufgaben an derselben Einstellung st\u00f6ren sich. Bitte eine Einstellung %s w\u00e4hlen' % (
            x, griff_teil(vergeben[x]), 'des Akkus selbst' if a == 'hausakku' else 'der W\u00e4rmepumpe selbst')
    return None


def griff_akku_art(Z, G=None, bezug=(), vergeben=None):
    """GRIFF_FREMD_V1 (23.12.2026, Gesamtpruefung P5-B8: vor den Einstellungen des Akkus standen Auto, Kuehlschrank und ein Tuerschloss) -> Funktion Entity -> 0 am Geraet des
    Akkus oder nennt ihn, 1 vielleicht (Laden, Netz, Betriebsart an einem anderen Geraet), 2 nie: es gehoert einem anderen Teil, heisst nach etwas anderem oder sagt
    nichts von einem Akku. Rein."""
    E = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    D = (G or {}).get('geraete') if isinstance((G or {}).get('geraete'), dict) else {}
    K = _A().katalog(); IN = K.get('integrationen') if isinstance(K.get('integrationen'), dict) else {}; PN = K.get('produkte') if isinstance(K.get('produkte'), dict) else {}
    von = lambda x: E.get(x) if isinstance(E.get(x), dict) else {}
    naehe = griff_naehe(Z, 'hausakku', G, bezug)
    pre = [str(b).split('.', 1)[-1] for b in bezug or () if isinstance(b, str)]
    V = vergeben or {}
    strom = {von(x).get('geraet') for x in bezug or () if isinstance(x, str)} | {von(x).get('geraet') for x, p in V.items() if p in ('pv', 'netz')}   # ein Hybrid-Wechselrichter misst alles
    weg = {von(x).get('geraet') for x, p in V.items() if p not in ('pv', 'netz') and von(x).get('integration') not in GRIFF_EVCC_INT + tuple(getattr(_A(), '_ALLERLEI', ()))} - strom - {None}
    haus = {v.get('geraet') for x, v in E.items() if isinstance(v, dict) and x.split('.', 1)[0] in ('climate', 'water_heater', 'fan', 'light')} - {None}

    def art(x):
        g = von(x).get('geraet')
        if x in V or (g in weg and naehe(x) > 0):
            return 2
        if naehe(x) == 0:
            return 0
        d = D.get(g) if isinstance(D.get(g), dict) else {}
        n = ' '.join(str(d.get(k) or '') for k in ('name', 'modell', 'hersteller')).lower().replace('_', ' ')
        n += ' ' + ' '.join([str(IN.get(von(x).get('integration')) or '')] + [str(w) for p, w in PN.items() if p in n])
        t = _griff_wort(Z, x) + ' ' + n
        if re.search(GRIFF_AKKU_NIE, t) or 'holzkessel' in n:
            return 2
        if re.search(GRIFF_AKKU_WORT, t) or (not g and any(len(os.path.commonprefix([x.split('.', 1)[-1], p])) >= 6 for p in pre)):
            return 0
        return 1 if g not in haus and re.search(GRIFF_AKKU_DA, t) else 2
    return art


def weg_hier(KAT, Z, a, geraete=None):
    """GRIFF_HIER_V1: kann den Stellweg a hier ueberhaupt jemand stellen? Nur fuer Stellwege, deren eigener Weg am ersten Standort haengt (EIGEN_BRAUCHT):
    der eigene Weg, evcc (wenn Home Assistant es kennt) oder eine Einstellung in Home Assistant (griff_hier). Ohne Zustaende (None) ja. Rein."""
    if Z is None or eigen_hier(KAT, Z, a):
        return True
    W = steller_werte(KAT, a)[0]
    Z = ohne_eigene(Z, geraete)   # auch die App selbst meldet etwas mit evcc im Namen
    return ('evcc' in W and any('evcc' in x for x in Z if isinstance(x, str))) or ('ha_profil' in W and griff_hier(Z, a, (), geraete))


def steller_werte(KAT, a):
    """EINRICHTUNG_V12: -> (Werte, Texte) der Frage adapter.<a>, wie der Katalog sie hergibt: niemand zuerst, dann stellwege.<a>.steller in ihrer
    Reihenfolge, jeder nur mit einem Text in STELLER_TEXT. Ohne stellwege.<a>: (nein, ja) wie bis V11. Was davon angeboten wird, rechnet steller_angebot()."""
    if steller(KAT, a, None) == 'nein':
        return ['nein', 'ja'], ['Nein, nur messen', 'Ja']
    GW = griff_wege(KAT)   # GRIFFE_EINRICHTUNG_V1: ha_profil nur, wo die Einrichtung die Griffe fragt
    W = ['niemand'] + [s for s in KAT['stellwege'][a]['steller'] if s != 'niemand' and (s in STELLER_TEXT or (s == 'ha_profil' and a in GW))]
    return W, [EIGEN_TEXT.get(a, STELLER_FRAGE_TEXT[s]) if s == 'eigen' else STELLER_FRAGE_TEXT.get(s, STELLER_TEXT[s]) if s in STELLER_TEXT else GRIFF_STELLER_TEXT[a] for s in W]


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
            if isinstance(w, str) and isinstance(Z.get(w), dict) and (Z[w].get('state') not in _TOT or k in (Z[w].get('heute') or ())):   # HEUTE_BLEIBT_V1: evcc macht Pause, es stellt aber heute
                L.append(a); break
    return L


def evcc_kennt(KAT, Z, platz):
    """EVCC_AKKU_ALLEIN_V1 (24.12.2026), rein: evcc arbeitet hier und kennt das Geraet am Platz -- einer seiner eigenen Werte dazu (Katalog evcc: battery_soc, battery_power) steht
    mit einem brauchbaren Wert in Home Assistant. Fuer den Hausakku genuegt das: evcc stellt ihn auch, wo es keine Wallbox fuehrt."""
    X = {'sensor.evcc_%s' % x for k, e in KAT['eintraege'].items() if (e.get('platz') == platz or e.get('pflicht_mit_platz') == platz) for x in e.get('evcc') or ()}
    return any(isinstance(Z.get(x), dict) and (Z[x].get('state') not in _TOT or bool(Z[x].get('heute'))) for x in X)   # HEUTE_BLEIBT_V1: Pause ist kein Weggang


def steller_angebot(Z, KAT, antworten, ziele, wahl, a, geraete=None):
    """EINRICHTUNG_V12: wer den Stellweg a an diesem Standort stellen kann -> (Werte, Texte), gerechnet: je Steller aus steller_werte() der Entwurf mit
    dieser Antwort (die uebrigen Antworten wie gegeben) und pruefe() daran (abschluss(), Wegwerf-Ordner) -- angeboten wird er nur, wenn er keinen
    Stellweg-Befund dazubringt (gemessen gegen den ersten Wert niemand: ein Befund, der mit jeder Antwort steht, nimmt keinem Steller das Angebot);
    'evcc' an einem Stellweg, den auch andere stellen koennen, nur wenn evcc an diesem Entwurf erkannt ist (evcc_erkannt), am Hausakku
    auch ohne Wallbox, wenn evcc ihn kennt (evcc_kennt). Bleibt nichts, der erste Wert."""
    W0, T0 = steller_werte(KAT, a)
    if W0[0] == 'nein':
        return W0, T0
    nur_evcc = evcc_wege(KAT)
    W, T = [], []
    sw_bef = lambda AB_: {x for x in AB_['pruefe'] if x.startswith('Stellweg ') or x.startswith('stellwege')}
    grund = None
    for s, t in zip(W0, T0):
        if s == 'eigen' and not eigen_hier(KAT, Z, a):
            continue
        if s == 'ha_profil' and a in griff_wege(KAT) and antworten.get('adapter.' + a) != s and not griff_hier(
                Z, a, [x for k, w in (wahl or {}).items() if (KAT['eintraege'].get(k) or {}).get('platz') == GRIFF_PLATZ.get(a) for x in (w if isinstance(w, list) else [w])], geraete, griff_vergeben(KAT, a, wahl)):
            continue   # GRIFF_HIER_V1: nichts da, womit er zu stellen waere
        if s == 'ha_profil' and a in griff_wege(KAT) and grund is not None:   # GRIFFE_EINRICHTUNG_V1: ohne Griffe immer ein Befund -- die Griffe fragt die naechste Seite, gepr\u00fcft wird im Abschluss
            W.append(s); T.append(t); continue
        S = entwurf_bauen(KAT, dict(antworten, **{'adapter.' + a: s}), ziele, wahl, wie_gewaehlt=True)
        AB = abschluss(Z, {'entwurf': S}, nur_stellwege=True)
        if grund is None:   # der erste Wert (niemand): der Stand, gegen den gemessen wird
            grund = sw_bef(AB)
        if sw_bef(AB) - grund:
            continue
        if s == 'evcc' and a not in nur_evcc and not AB['evcc'] and not (EVCC_ALLEIN_PLATZ == ((KAT.get('adapter') or {}).get(a) or {}).get('platz') and evcc_kennt(KAT, Z, EVCC_ALLEIN_PLATZ)):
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


def _angabe_teile(q):
    """ANGABE_NAME_V1, rein: der Text des Katalogs einer Angabe -> (Frage, Einheit, Zusatz): 'Speicher (kWh, je Person 1,7)' -> ('Speicher', 'kWh', 'je Person 1,7')."""
    m = re.match(r'^(.*\S)\s*\(([^()]*)\)$', str(q['text']).strip())
    if not m:
        return str(q['text']).strip(), '', ''
    T = [x.strip() for x in re.split(r'[,;]\s+', m.group(2)) if x.strip()]
    e = next((x for x in T if re.sub(r'^in ', '', x) in ANGABE_EINHEIT), None)
    return m.group(1), re.sub(r'^in ', '', e or ''), ', '.join(x for x in T if x != e)


def angabe_text(KAT, p, n):
    """ANGABE_NAME_V1: die Frage der Angabe n am Platz p, ohne Klammer -- so beginnt ihr Feld ('' ohne Eintrag im Katalog)."""
    e = kennwert_katalog(KAT, p, n) or {}
    return _angabe_teile({'text': str(e.get('anzeige') or e.get('text') or n)})[0] if e else ''


def angabe_name(q):
    """ANGABE_NAME_V1 (22.12.2026, Klickprobe am Handy): der Feldname einer Angabe -- die Frage und in einer Klammer, was erlaubt ist, mit Einheit; eine Wahl in Worten
    mit ihrem Hinweis (VORLAUF_V1)."""
    if q.get('wahl'):
        return '%s \u2013 %s' % tuple(q['wahl'][:2])
    t, e, _z = _angabe_teile(q)
    return '%s (%s bis %s%s)' % (t, _zahl_text(q['bereich'][0]), _zahl_text(q['bereich'][1]), ' ' + e if e else '')


def angabe_hilfe(q, folge=True):
    """ANGABE_NAME_V1: was unter dem Feldnamen steht -- der Zusatz aus dem Katalog, warum gefragt wird und (folge) was ohne die Angabe gilt."""
    z = '' if q.get('wahl') or (q['platz'], q['kennwert']) in ANGABE_OHNE_ZUSATZ else _angabe_teile(q)[2]
    satz = lambda x: x[:1].upper() + x[1:] + '.' if x else ''   # noqa: E731
    return ' '.join(x for x in (satz(z), satz(hinweis(q['grund'])), satz(annahme_text(q['platz'], q['kennwert']) or q['folge']) if folge else '') if x)


def ladegrenze_gelesen(wahl, Z):
    """AKKU_LADEGRENZE_V1, rein: steht in Home Assistant neben dem Ladestand des Hausakkus eine Zahl, die nach seiner Ladegrenze aussieht, nennt die Frage sie als Vorschlag -> Satzteil oder ''. Eingetragen
    wird sie nie von selbst: der Name beweist nichts. Nur eine Einstellung (kein Messwert: der Hoechststand von heute sieht genauso aus) derselben Integration (erstes Wort der Kennung wie beim Ladestand)."""
    s = (wahl or {}).get('akku.soc')
    if not isinstance(s, str) or '.' not in s:
        return ''
    vorn = s.split('.', 1)[1].split('_')[0]
    for eid in sorted(Z or {}):
        art, _p, n = str(eid).partition('.'); W = n.split('_'); z = Z[eid] if isinstance(Z[eid], dict) else {}; a = z.get('attributes') or {}
        if art not in ('number', 'input_number') or W[0] != vorn or 'min' in W or not {'max', 'maximum', 'maximal', 'maximaler', 'maximale'} & set(W) or not ({'soc', 'ladestand', 'ladezustand'} & set(W) or 'state_of_charge' in n):
            continue
        try:
            w = float(z.get('state'))
        except (TypeError, ValueError):
            continue
        if a.get('unit_of_measurement') == '%' and 55.0 <= w < 100.0:
            return '. In Home Assistant steht \u201e%s\u201c auf %s Prozent' % (a.get('friendly_name') or eid, _zahl_text(w))
    return ''


def verbrauch_vorerst(e, Z):
    """VERBRAUCH_GILT_V1, rein: rechnet der Plan noch mit der Angabe zum Verbrauch? Sein Sensor (Katalog-Eintrag e) sagt, woraus die Last stammt; bis genug gemessen ist, l\u00e4sst sich die Angabe \u00e4ndern."""
    z = (Z or {}).get((e or {}).get('eid'))
    return isinstance(z, dict) and 'Angabe des Standorts' in str((z.get('attributes') or {}).get('last_quelle') or '')


def angaben(KAT, antworten, wahl, fehlt=(), Z=None, regeln=False, werte=None):
    """EINRICHTUNG_V12: die Kennwerte, die die Einrichtung fuer diese Antworten des Baums und diese Wahl der Rollen fragt (Tabelle ANGABEN) -> [{id
    'angabe.<platz>.<kennwert>', platz, kennwert, seite, text, einheit, bereich, grund, folge, gruppe}] in der Reihenfolge der Tabelle. seite = die
    Werte-Seite des Platzes, am Platz netz ANGABEN_SEITE. fehlt = fehlt_fest(). Nur an einem Platz mit Ding, nur Kennwerte mit Bereich im Katalog. regeln: auch, was nur auf
    der Seite "Das gilt in deinem Haus" steht (REGELN_NUR). Z beurteilt die Solar-Prognose (dach_gefragt) und ist dafuer auch True oder None; werte = die Zustaende selbst, ohne sie Z, wenn es welche sind. Rein."""
    werte = werte if isinstance(werte, dict) else Z if isinstance(Z, dict) else {}
    K = KAT['eintraege']
    pl_baum, _f, _g = baum(antworten)
    da = set(pl_baum) | set(IMMER) | ({KESSEL_PLATZ} if kessel_da(antworten) else set())
    fehlt = set(fehlt or ())
    if (wahl or {}).get(PREIS_ROLLE) and not (wahl[PREIS_ROLLE] == preis_fest_eid() and (antworten or {}).get(HB_VOR + 'vertrag') == 'zeiten') and PREIS_ROLLE in stellweg_aus(KAT, antworten):   # PREIS_ZEITEN_V1: nur der Tag- und Nachtpreis hat seine eigene Seite; HAUSBILD_V1: mit festem Vertrag gilt die Preisreihe von heute nicht mehr -- dann braucht es den Preis
        wahl = {k: w for k, w in wahl.items() if k != PREIS_ROLLE}
    L = []
    for p, n, art, arg, grund, folge, gruppe in ANGABEN:
        e = kennwert_katalog(KAT, p, n)
        if e is None or p not in da or (p, n) in REGELN_NUR and not regeln or (p, n) == ('netz', 'einspeisung_ct_kwh') and not da & {'pv', 'pv_zusatzakku'}:   # ohne PV speist niemand ein
            continue
        hb_ = hb_angabe(antworten, p, n, arg if art == 'hb' else art) if art in ('hb', 'ww', 'ww_solar', 'ww_wp', 'kombi') or (p, n) in HB_ANGABE else None   # HAUSBILD_V1
        if hb_ is not None or art == 'hb':
            ok = bool(hb_)
        elif art == 'ohne_rolle':
            rs = [k for k, x in K.items() if x.get('gruppe') == 'rolle' and x.get('platz') == p and x.get('ersatz_kennwert') == n]
            ok = bool(rs) and not any(wahl.get(k) for k in rs)
        elif art == 'fehlt':
            ok = arg in fehlt or gruppe == 'verbrauch' and verbrauch_vorerst(K.get(arg), werte)
        elif art == 'direkt':
            ok = arg[0] in da and arg[1] not in da and any(x in da for x in arg[2])
        elif art == 'griffe':   # WP_LEISTUNG_V1: nur, wo die App das Geraet ueber seine Einstellungen in Home Assistant stellt
            ok = GRIFFE_EINRICHTUNG and arg in griff_wege(KAT) and antworten.get('adapter.' + arg) == 'ha_profil'
        elif art == 'zusatz':   # NACHLADEN_GEMESSEN_V1: jeder Zusatzakku, dessen Ladestand gemessen wird, nicht nur der Baustein d2
            ok = bool((wahl or {}).get(arg))
        elif art == 'pv':   # EINSPEISE_FRAGE_V1
            ok = 'pv' in da
        elif art == 'dach':   # DACH_FRAGE_V1: nur, wenn die App die Prognose selbst rechnet
            ok = dach_gefragt(KAT, antworten, wahl, Z)
        elif art == 'kessel':   # KESSEL_V1: mit einem Wert des Kessels, sonst zeigt das Fenster nichts daraus
            ok = any(w and (arg is None or k == arg) for k, w in (wahl or {}).items() if k.startswith(KESSEL_PLATZ + '.'))
        elif art == 'platz':   # HEIZSTAB_PUFFER_V1: immer, wenn es den Platz gibt
            ok = True
        elif art == 'baustein':   # ZUSATZ_GROESSE_V1: nur, wo der Plan mit diesem Baustein rechnet; fehlt ihm ein Wert, bliebe die Angabe ohne Wirkung
            ok = all((wahl or {}).get(k) or (K.get(k) or {}).get('baustein_ohne') for k in ((KAT.get('bausteine') or {}).get(arg) or {}).get('rollen') or [''])
        elif art == 'kombi':   # WW_SPEICHER_V1 (V16): Warmwasser im Puffer bereitet
            ok = (antworten_neu(antworten) or {}).get('warmwasser') == 'kombi'
        elif art in ('ww', 'ww_solar', 'ww_wp'):   # WW_SPEICHER_V1 (V16): ein Erzeuger heizt das Warmwasser im Plan -- Solar dorthin (mit Puffer) oder ein Heizstab dort (eine Wahrheit mit baum_kennwerte)
            a_ = antworten_neu(antworten) or {}
            so_ = 'solarthermie' in da and 'puffer' in da and a_.get('solarthermie') in ('ww', 'beides')
            hs_ = 'heizstab' in da and (baum_kennwerte(antworten, pl_baum).get('heizstab') or {}).get('speicher') != 'puffer'
            wp_ = (baum_kennwerte(antworten, pl_baum).get('waermepumpe') or {}).get('speicher') == 'warmwasser,puffer'   # WP_WW_V1 (V17)
            ho_ = (baum_kennwerte(antworten, pl_baum).get('holzkessel') or {}).get('speicher') == 'warmwasser,puffer'   # WW_WIRKT_V1 (V18)
            pu_ = 'puffer' in baum_kennwerte(antworten, pl_baum)   # WW_VOM_PUFFER_V1 (V27)
            ok = 'warmwasser' in da and ((so_ or ho_) if art == 'ww_solar' else (wp_ if art == 'ww_wp' else (so_ or hs_ or wp_ or ho_ or pu_)))
        else:
            ok = False
        if not ok:
            continue
        if hb_ and (p, n) in HB_GRUND and not ((p, n) == ('waermepumpe', 'aufnahme_kw') and 'puffer' not in da):   # ohne Pufferspeicher hebt die App sie ohne diese Zahl gar nicht an
            grund, folge = HB_GRUND[(p, n)]
        if (p, n) == ('netz', 'bezug_ct_kwh') and hb_da(antworten) and antworten.get(HB_VOR + 'vertrag') == 'zeiten':   # ZWEI_PREISE_V1 (22.12.2026, Klickprobe Haus 1): die App kennt nur einen festen Preis -- das sagt die Seite, statt still nur einen zu fragen
            e, grund = dict(e, anzeige='Strompreis je kWh (Durchschnitt aus Tag- und Nachtpreis, in Cent)'), 'Angabe: Preis im Mittel'
        L.append({'id': 'angabe.%s.%s' % (p, n), 'platz': p, 'kennwert': n, 'seite': ANGABEN_SEITE if p in IMMER else next((g for g, gp in WERTE if p in gp), ANGABEN_SEITE),
                  'text': str(e.get('anzeige') or e.get('text') or n), 'einheit': str(e.get('einheit') or ''), 'bereich': list(e['bereich']), 'grund': grund,
                  'folge': folge.format(floor='%g' % getattr(_A(), 'FLOOR_VORGABE_PCT', 15.0), grenze=GRENZE_WORTE, ladegrenze=ladegrenze_gelesen(wahl, werte)), 'gruppe': gruppe, 'wahl': ANGABEN_WAHL.get((p, n))})
    return L


def _wahl_vor(E):
    """EINRICHTUNG_V12: die Wahl der Rollen, die der Entwurf von einrichten() annimmt (ohne Frage zugeordnet + jede Vorbelegung) -> {rolle: entity | [entity]}."""
    W = {o['rolle']: o['entity'] for o in E.get('ohne_frage') or []}
    W.update({f['rolle']: f['vorbelegung'] for f in E.get('fragen') or [] if f.get('rolle')})
    return W


def _zahl_text(w):
    return ('%g' % w).replace('.', ',')


def abschluss_text(KAT, S, evcc=(), offen=(), kurz=False, heute=()):
    """EINRICHTUNG_V12: was der Abschluss ueber den Entwurf S in Laiensprache sagt -> [Zeilen]: wer stellt (Eintraege stellwege), die Angaben im Entwurf,
    die Angaben ohne Antwort mit dem, was dann gilt (offen = Fragen aus angaben(); von einer Gruppe genuegt eine), die Vorlagen, die es hier nicht gibt,
    der Hinweis zu evcc (evcc = evcc_erkannt()). Kein Befund, aendert den Entwurf nicht. kurz (ABSCHLUSS_KNAPP_V1, 22.12.2026, Klickprobe am Handy: die Seite war sechs
    Bildschirme lang): fuer den Dialog alle Angaben in einer Zeile, offen nur, was die Einrichtung gefragt hat; das Ganze steht im Bericht. Rein."""
    L = []
    DS = stellen_im_entwurf(S)   # V14 STELLEN_FRAGE_V1
    for a, s in sorted((S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}).items()):
        if a in DS:   # V14: ein Stellweg am Geraet -- sein Name ist keine Kennung des Katalogs
            L.append('\u201e%s\u201c \u2013 %s; ohne Plan: %s' % (DS[a][0], STELLEN_STELLER_TEXT if s == STELLEN_STELLER else STELLER_TEXT.get(s, HINWEIS_SONST), str((DS[a][1].get('normal') or {}).get('text') or HINWEIS_SONST)))
            continue
        if a in heute or a == RAHMEN_SW and s != 'eigen':   # EVCC_VORRANG_V1: ohne den Vorrang ist davon keine Rede; faellt er weg, sagt es steller_weg_text; WIE_HEUTE_V1: steht zusammen in einer Zeile
            continue
        if a == RAHMEN_SW:
            wer = EVCC_VORRANG_WER.get(evcc_vorrang_wer(KAT, {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict)}, (S.get('stellwege') or {}).get('sg_ready') not in (None, 'niemand')))
            L.append('Wer steuert: Wallbox \u2013 %s (\u201e%s\u201c).' % (EVCC_VORRANG_TEXT % (wer or 'das Haus Vorrang hat'), STELLWEG_KURZ[a]))
            continue
        wer = STELLER_TEXT.get(s) or ((RELAIS_TEXT if a == 'sg_ready' and (S.get('antworten') or {}).get(WP_RELAIS_ID) == 'ja' else GRIFF_STELLER_TEXT.get(a)) if s == 'ha_profil' else None) or HINWEIS_SONST   # SG_RELAIS_V1
        L.append('Wer steuert: %s \u2013 %s.' % (STELLWEG_KURZ.get(a) or anzeige(KAT, a), STELLER_FRAGE_TEXT[s] if s == 'eigen' else wer) if kurz else '%s \u2013 %s' % (anzeige(KAT, a), wer))
    L += nicht_scharf_text(KAT, S, kurz, heute)   # V13 NICHT_SCHARF_V1
    KW = {d['platz']: (d.get('kennwerte') or {}) for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    gegeben, meine, ang_, an_ = set(), [], [], annahmen_heute(S, KW)
    for p, n, _art, _arg, _g, _f, gruppe in ANGABEN:
        e = kennwert_katalog(KAT, p, n)
        if (p, n) == ('netz', 'bezug_ct_kwh') and preis_zonen_heute(S.get('normierung'))[0]:   # PREIS_ZEITEN_V1: zeiten_text nennt ihn mit seinen Uhrzeiten
            continue
        if e is not None and n in KW.get(p, {}) and isinstance(KW[p][n], (int, float)) and not isinstance(KW[p][n], bool):
            if kurz:
                (ang_ if '%s.%s' % (p, n) in an_ else meine).append(angabe_wert(KAT, p, n, KW[p][n]))
            else:
                L.append('Deine Angabe: %s: %s' % (str(e.get('anzeige') or e.get('text') or n), _zahl_text(KW[p][n])))
            gegeben.add(gruppe)
    if meine:
        L.append('Deine Angaben: %s.' % ' \u00b7 '.join(meine))
    if ang_:   # ANNAHME_MERKEN_V1
        L.append('Angenommen, weil nicht angegeben: %s.' % ' \u00b7 '.join(ang_))
    genannt = set()
    for q in offen or ():
        if kurz and ((q['platz'], q['kennwert']) not in ANGABEN_PFLICHT or (q['kennwert'] == 'einspeisung_ct_kwh' and not any(isinstance(x, dict) and x.get('platz') == 'pv' for x in S.get('dinge') or []))):
            continue   # nicht gefragt: Konfigurieren nennt sie
        if q['kennwert'] in KW.get(q['platz'], {}) or (q.get('gruppe') and (q['gruppe'] in gegeben or q['gruppe'] in genannt)):
            continue
        genannt.add(q.get('gruppe'))
        L.append(('Angenommen, weil nicht angegeben: %s \u2013 %s.' if kurz and q['folge'].startswith('ohne Angabe ') and 'fehlt' not in q['folge'] else 'Nicht angegeben: %s \u2013 %s.') % ((q['wahl'][0] if q.get('wahl') else _angabe_teile(q)[0]) if kurz else q['text'], q['folge']))
    ov = [k for k in (S.get('ohne_vorlage') if isinstance(S.get('ohne_vorlage'), list) else []) if isinstance(k, str)]
    if ov and not kurz:   # verlangt nichts vom Menschen
        L.append(ERSATZ_TEXT % len(ov) if ABSCHLUSS_KURZ else 'Gibt es an deinem Standort nicht; die App rechnet mit einem Ersatz: %s.' % ', '.join('\u201e%s\u201c' % anzeige(KAT, k) for k in ov))   # ABSCHLUSS_KURZ_V1: interne Hilfswerte nur als Zahl
    st_ = steller_im_entwurf(KAT, S)   # nur wo die App selbst schalten soll: sonst hiesse 'dort abstellen', dass niemand mehr schaltet
    if (S.get('antworten') or {}).get(HB_VOR + 'vertrag') == 'dynamisch' and any(isinstance(d, dict) and d.get('platz') == 'hausakku' for d in S.get('dinge') or []) \
            and any(st_.get(x, 'niemand') != 'niemand' and x not in (S.get('nicht_scharf') or {}) for x in ('hausakku', 'auto')):
        L.append(ANBIETER_HINWEIS)
    if evcc:
        L.append(EVCC_HINWEIS)
    return L


def antworten_neu(antworten):
    """EINRICHTUNG_V13 NETZLADEN_FRAGE_V1: Antworten bis V12 -> V13 (hausakku ja_netzladen = hausakku ja + frage.netzladen ja); sonst dasselbe Objekt.
    BAUM_V2 (V15): Antworten des Baums bis V14 (heizen, haus, waermepumpe, warmwasser ja, waermequelle) -> heizung/warmwasser; dieselben Plaetze, wo
    der neue Baum sie ausdruecken kann (Heizkreis Haus kommt mit jeder Heizung, Holz bringt den Puffer mit), nie ein Kennwert."""
    if hb_da(antworten):   # HAUSBILD_V1: die neuen Antworten gelten, die alten Knoten folgen aus ihnen
        kn_ = {b[0] for b in BAUM} | set(ALT_KNOTEN) | {HEIZ_WAHL_ID}
        return dict({k: w for k, w in antworten.items() if k not in kn_}, **hb_alt(antworten))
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
        if a['warmwasser'] in WW_SPEICHER_AN:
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


def wie_heute(KAT, S, heute, geraet_alt=None):
    """WIE_HEUTE_V1 (23.12.2026, das Haus des Nutzers mit der echten Auskunft der App nachgestellt: der Abschluss verlangte einen Schalt-Test fuer alles, was laengst schaltet, und meldete zwei Steller, wo
    die App ihr Geraet beim Uebernehmen behaelt), rein: die Stellwege, an denen nach dem Uebernehmen des Entwurfs S dasselbe stellt wie heute (heute = {stellweg: steller} der App) -> {stellweg}.
    Wie uebernehmen(): wonach die Einrichtung nicht fragt (Stellweg ohne Baustein) und was S nicht nennt, bleibt. Ein anderer Griff (geraet_alt = {stellweg: Geraet von heute}) ist neu."""
    st, SW, KS = steller_im_entwurf(KAT, S), S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}, KAT.get('stellwege') or {}
    G = {d['platz']: d['geraet'] for d in S.get('dinge') or [] if isinstance(d, dict) and d.get('platz') and isinstance(d.get('geraet'), dict)}
    griffe = lambda g: (g.get('schalten') or {}).get('griffe') if isinstance(g, dict) else None   # noqa: E731
    R = set()
    for a, w in (heute or {}).items():
        x = KS.get(a)
        if w in (None, 'niemand') or not isinstance(x, dict) or st.get(a, 'niemand') == 'niemand' or (a == RAHMEN_SW and w != 'eigen'):
            continue
        g = G.get(x.get('platz')) if a in GRIFF_PLATZ else None
        if (st[a] == w or (a not in SW and x.get('baustein') is None)) and (g is None or griffe(g) == griffe((geraet_alt or {}).get(a))):
            R.add(a)
    return R


def nicht_scharf_text(KAT, S, kurz=False, heute=()):
    """EINRICHTUNG_V13 NICHT_SCHARF_V1: was der Abschluss ueber 'scharf' sagt -> [Zeilen] in Laiensprache: die Stellwege, die der Entwurf nicht scharf
    nennt (zweiter Schreiber), und je Stellweg, den eine Steuerung stellt, ob es einen Stellweg-Test gibt. Ob ein Stellweg heute schon stellt, weiss nur
    das Uebernehmen (es laeuft auf dem Rechner der Steuerung) -- deshalb 'neu'. kurz (ABSCHLUSS_KNAPP_V1): kurze Namen und Saetze fuer den Dialog. Rein."""
    name = (lambda a: STELLWEG_KURZ.get(a) or stellweg_anzeige(KAT, a)) if kurz else (lambda a: '\u201e%s\u201c' % stellweg_anzeige(KAT, a))
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    if not KS:
        return []
    NS = S.get('nicht_scharf') if isinstance(S.get('nicht_scharf'), dict) else {}
    st = {a: w for a, w in steller_im_entwurf(KAT, S).items() if (w == 'eigen' if a == RAHMEN_SW else w != (KS.get(a) or {}).get('vorgabe') or not stellglied_leer(KAT, S, a))}   # ABSCHLUSS_LEER_V1; EVCC_VORRANG_V1: ohne den Vorrang gibt die App evcc nichts vor
    L = []
    zw = [a for a in sorted(NS) if a in KS]
    if zw:
        L.append(('Nur planen und anzeigen, weil dort noch etwas anderes schaltet: %s.' if kurz else 'Nicht scharf (die App plant und zeigt, stellt dort aber nichts): %s \u2013 dort stellt noch etwas anderes.')
                 % ', '.join(name(a) for a in zw))
    mit = [a for a in sorted(KS) if st.get(a, 'niemand') != 'niemand' and a not in NS and a not in heute and st[a] in (KS[a].get('test') or [])]
    ohne = [a for a in sorted(KS) if st.get(a, 'niemand') != 'niemand' and a not in NS and a not in heute and st[a] not in (KS[a].get('test') or [])]
    wh = [a for a in sorted(heute) if a not in NS and a in st]
    if wh:   # WIE_HEUTE_V1
        L.append('Wer schaltet, bleibt wie heute: %s.' % ', '.join(name(a) for a in wh))
    if mit:
        L.append(('Schaltet erst nach einem bestandenen Schalt-Test: %s. Bis dahin plant und zeigt die App nur.' if kurz else 'Mit Probe am Ger\u00e4t: %s \u2013 was neu dazukommt, stellt erst nach einer bestandenen Probe.')
                 % ', '.join(name(a) for a in mit))
    if ohne:
        L.append(('Hier plant und zeigt die App vorerst nur: %s.' if kurz else 'Noch ohne Probe am Ger\u00e4t: %s \u2013 das wird erst geplant und angezeigt; stellen darf die App dort nach einer bestandenen Probe.')
                 % ', '.join(name(a) for a in ohne))
    dn = sorted('\u201e%s\u201c' % t_ for a, (t_, _b, s_) in stellen_im_entwurf(S).items() if s_ != 'niemand' and a not in NS)   # V14 STELLEN_FRAGE_V1
    if dn:
        L.append('Einstellung am Ger\u00e4t: %s \u2013 die App stellt dort erst nach einer bestandenen Probe am Ger\u00e4t; bis dahin plant und zeigt sie nur.' % ', '.join(dn))
    if kurz and not (zw or mit or ohne or dn or wh):
        L.append(NICHTS_SCHALTET)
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
        raise ValueError('Stellen: das ist keine Einstellung, die die App stellen kann')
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


def richtung_aus_verlauf(k, N, P, stunde, akku=False):
    """RICHTUNG_V1, rein: zaehlt der Wert von k andersherum? N, P {t: Stundenmittel in W} von k und der PV (Betrag; bei pv.w ist P egal), stunde(t) -> Stunde in Ortszeit,
    akku: ein Akku kann mitreden. -> True (andersherum) | False | None (unklar) | 'nur_einsp' (nachts immer null, tags mit der Sonne, nie ein Minus: kein Zaehler, sondern
    Einspeisung oder Wechselrichter) | 'nur_bezug' (richtig herum, aber nie ein Minus, auch wenn die Sonne mehr liefert, als das Haus braucht).
    Netz: im Dunkeln kommt der Strom aus dem Netz, und der Bezug laeuft gegen die PV. Mit Akku entscheidet nur die Sonne (nachts kann er einspeisen oder das Haus tragen);
    sagen viele Naechte klar dasselbe, ist es 'wohl_richtig' oder 'wohl_anders' (im Winter der Normalfall).
    Der Gegenlauf zur PV zaehlt nicht, wenn das Haus so gelesen oefter mehr einspeiste, als die PV liefert: dann laedt mittags etwas mit billigem Strom aus dem Netz.
    PV: nur am Tag, und ohne das, was der Wechselrichter nachts selbst zieht. Es zaehlen nur Stunden, in denen der Wert selbst und der
    Abstand zur Nacht dasselbe sagen: ein Hybrid-Wechselrichter gibt nachts den Akku ab und liefert im Winter tags weniger als nachts."""
    def mehrheit(plus, minus):
        n = plus + minus
        return None if n < RICHTUNG_STUNDEN else False if plus >= RICHTUNG_ANTEIL * n else True if minus >= RICHTUNG_ANTEIL * n else None
    if k == 'pv.w':
        nacht = sorted(w for t, w in N.items() if stunde(t) in RICHTUNG_NACHT)
        null = nacht[len(nacht) // 2] if nacht else 0.0
        T = [w for t, w in N.items() if stunde(t) in RICHTUNG_TAG]
        return mehrheit(sum(1 for w in T if min(w, w - null) >= RICHTUNG_AN_W), sum(1 for w in T if max(w, w - null) <= -RICHTUNG_AN_W))
    finster = {t: w for t, w in N.items() if (abs(P[t]) < RICHTUNG_DUNKEL_W if t in P else stunde(t) in RICHTUNG_NACHT)}
    an = {t: w for t, w in finster.items() if abs(w) >= RICHTUNG_AN_W}
    nachts = mehrheit(sum(1 for w in an.values() if w > 0), sum(1 for w in an.values() if w < 0))
    if len({(t + 12) // 24 for t in an}) < RICHTUNG_NAECHTE:
        nachts = None
    T = [t for t in N if t in P and abs(P[t]) >= RICHTUNG_AN_W]
    tags = None
    if len(T) >= 3 * RICHTUNG_STUNDEN:
        mn, mp = sum(N[t] for t in T) / len(T), sum(abs(P[t]) for t in T) / len(T)
        sn, sp = sum((N[t] - mn) ** 2 for t in T), sum((abs(P[t]) - mp) ** 2 for t in T)
        r = sum((N[t] - mn) * (abs(P[t]) - mp) for t in T) / (sn * sp) ** 0.5 if sn > 0 and sp > 0 else 0.0
        tags = False if r <= -0.6 else True if r >= 0.6 else None
        ein = [(N[t] if tags else -N[t], abs(P[t])) for t in T]   # die Einspeisung, wenn das stimmte
        if sum(1 for e, p in ein if e > RICHTUNG_MEHR[0] * p + RICHTUNG_MEHR[1]) >= RICHTUNG_MEHR[2] * len(T):
            tags = None
    nie_minus = bool(N) and min(N.values()) > -RICHTUNG_DUNKEL_W
    if tags is True and nie_minus and len(finster) >= RICHTUNG_STUNDEN and len(an) <= 0.05 * len(finster):
        return 'nur_einsp'
    um = None if nachts is not None and tags is not None and nachts != tags else tags if akku or nachts is None else nachts
    if akku and tags is None and an:
        gleich = max(sum(1 for w in an.values() if w > 0), sum(1 for w in an.values() if w < 0)) >= RICHTUNG_AKKU[1] * len(an)
        if gleich and len({(t + 12) // 24 for t in an}) >= RICHTUNG_AKKU[0] and len(an) >= RICHTUNG_AKKU[1] * len(finster) and abs(sum(an.values())) >= RICHTUNG_AKKU[2] * len(an):
            return 'wohl_richtig' if sum(an.values()) > 0 else 'wohl_anders'
    if um is False and nie_minus and not akku:
        viel = [N[t] for t in T if abs(P[t]) >= 1000]
        if len(viel) >= RICHTUNG_STUNDEN and sum(1 for w in viel if w < RICHTUNG_AN_W) >= 0.6 * len(viel):
            return 'nur_bezug'
    return um


def richtung_quellen(w, form=None):
    """RICHTUNG_V1: die Entities hinter der Wahl w einer Rolle -> [entity]; Bezug minus Einspeisung (paar) hat seine Richtung schon -> []."""
    if isinstance(form, dict) and isinstance(w, str) and '.es_norm_' in w:
        return list(form.get('summe') or [])
    return [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]


def richtung_lage(Z, k, q, pvq, verlauf, einspeisen, akku, heute=None):
    """RICHTUNG_V1, rein: was die Einrichtung ueber die Richtung der Quelle q von k weiss -> {'vor': True (umdrehen) | False | None, 'grund', 'sicher', 'w', 'haus', 'heute', 'verlauf'}.
    sicher = keine Frage. verlauf: richtung_aus_verlauf; einspeisen: es gibt PV oder einen Akku; akku: ein Akku kann mitreden; heute: so gilt es am Standort (True/False),
    das steht vorgewaehlt da, auch wenn der Verlauf widerspricht. evcc nennt Bezug und Erzeugung immer als Plus."""
    n, L = _wert_in_w(Z, q), {'vor': None, 'grund': None, 'sicher': False, 'haus': None, 'heute': heute, 'verlauf': verlauf, 'akku': akku}
    L['w'] = n
    sonne = (Z.get('sun.sun') or {}).get('state')
    if q.startswith('sensor.evcc_'):
        L.update(vor=False, grund='evcc', sicher=True)
    elif verlauf in (True, False, 'nur_bezug'):
        L.update(vor=verlauf is True, grund=verlauf if verlauf == 'nur_bezug' else 'verlauf', sicher=verlauf is not True)
    elif verlauf == 'nur_einsp':
        L.update(grund='nur_einsp')
    elif verlauf in ('wohl_richtig', 'wohl_anders'):
        L.update(vor=verlauf == 'wohl_anders', grund='wohl')
    elif k == 'pv.w':
        if n is not None and n <= -2 * TOL_W and sonne == 'below_horizon':   # so viel zieht kein Wechselrichter selbst: da gibt ein Akku Strom ab, oder die Messung ist eine andere
            L.update(grund='nachts')
        elif n is None or abs(n) < RICHTUNG_AN_W or (n < 0 and sonne == 'below_horizon'):   # nachts zieht mancher Wechselrichter selbst Strom
            L.update(vor=False, grund='dunkel', sicher=True)
        elif n > 0:
            L.update(vor=False, grund='jetzt', sicher=True)
        else:
            L.update(vor=True if n <= -2 * TOL_W else None, grund='jetzt')
    else:
        da = n is not None and abs(n) >= RICHTUNG_AN_W
        W = [_wert_in_w(Z, x) for x in pvq or ()]
        p = sum(abs(w) for w in W) if W and None not in W else None
        if not einspeisen:
            L.update(vor=da and n < 0, grund='ohne_pv', sicher=not (da and n < 0))
        elif da and not akku and ((p is not None and p < RICHTUNG_DUNKEL_W) or (p is None and sonne == 'below_horizon')):
            L.update(vor=n < 0, grund='nacht')
        elif da and p is not None and p >= RICHTUNG_DUNKEL_W:
            haus = (p + n, p - n)   # so viel braeuchte das Haus, heisst Plus Bezug bzw. Einspeisung
            if not akku and min(haus) < -max(3 * TOL_W, 0.3 * p):   # eines von beiden geht nicht auf, auch wenn die Werte nicht vom selben Moment sind
                L.update(vor=haus[0] < haus[1], grund='haus')
            elif min(haus) >= 0:
                L.update(haus=haus)
    if heute is not None:
        L['vor'] = heute
    return L


def _wert_in_w(Z, eid):
    """RICHTUNG_V1: der Wert jetzt in W (W, kW, MW) oder None."""
    z = Z.get(eid) or {}
    f = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get((z.get('attributes') or {}).get('unit_of_measurement'))
    x = _zahl(Z, eid)
    return x * f if f and x is not None else None


def richtung_form(f, q, um, war=()):
    """RICHTUNG_V1, rein: Form f der Quellen q, um = die Quellen davon, die andersherum zaehlen, war = die heute gedrehten -> Form mit umkehren bzw. gedreht (nur ein Teil der
    Summe). Ein Nein steht ausdruecklich da, wo heute gedreht ist -- sonst hielte das Uebernehmen es fest."""
    f = {x: w for x, w in (f or {}).items() if x not in ('umkehren', 'gedreht')}
    d = [x for x in q if x in um]
    if d and len(d) == len(q):
        return dict(f, umkehren=True)
    if d:
        return dict(f, gedreht=d)
    return dict(f, umkehren=False) if [x for x in q if x in war] else f


def richtung_eintragen(KAT, S, D, heute=None):
    """RICHTUNG_V1: Entwurf S + D {rolle: {'q': [entity], 'um': [entity]}} -> Entwurf, dessen Umrechnung der Rolle die Richtung traegt (richtung_form), wenn sie noch dieselben
    Quellen hat. heute {rolle: [entity]}: was heute gedreht ist. Rein."""
    A = _A()
    if not RICHTUNG_FRAGE or not D or getattr(A, '_norm', None) is None:
        return S
    K, S2 = KAT['eintraege'], json.loads(json.dumps(S))
    NM = dict(S2.get('normierung') or {})
    for k, d in D.items():
        e, q, um, war = K.get(k) or {}, list(d.get('q') or ()), list(d.get('um') or ()), (heute or {}).get(k) or ()
        if not q or not [x for x in q if x in um or x in war]:
            continue
        ding = next((x for x in S2.get('dinge') or [] if isinstance(x, dict) and x.get('platz') and x.get('platz') == e.get('platz')), None)
        w = ((ding or {}).get('rollen') or {}).get(e.get('feld'))
        f = NM.get(k) if w == A._norm.norm_eid(k, e) else {'quelle': w} if isinstance(w, str) else None
        if not isinstance(f, dict) or 'paar' in f or list(A._norm.quellen(f)) != q:
            continue
        n = richtung_form(f, q, um, war)
        if A._norm.pruefe_form(k, n, e):
            continue
        NM[k] = n
        ding['rollen'][e['feld']] = A._norm.norm_eid(k, e)
        S2['umkehren'] = [x for x in S2.get('umkehren') or [] if x != k]
    if not S2.get('umkehren'):
        S2.pop('umkehren', None)
    if NM:
        S2['normierung'] = NM
    return S2


def richtung_heute(NM):
    """RICHTUNG_V1: was der Standort heute dreht -> {rolle: [entity]}. Rein."""
    H = {}
    for k, f in (NM or {}).items():
        if k in RICHTUNG and isinstance(f, dict) and 'paar' not in f and getattr(_A(), '_norm', None):
            q = list(_A()._norm.quellen(f))
            g = [x for x in q if (f.get('umkehren') is True) != (x in (f.get('gedreht') or ()))]
            if g:
                H[k] = g
    return H


def richtung_text(D):
    """RICHTUNG_V1: im Abschluss, was die Einrichtung ueber die Richtung weiss -> ([Satz], alles geklaert?). D {rolle: [{'um', 'grund', 'name'}, ...]} je Quelle. Rein."""
    L, klar = [], True
    weg = '\u201eSensor austauschen\u201c'
    for x in (D or {}).get('netz.w') or []:
        g = x.get('grund')
        if x.get('um'):
            L.append('Der Netzz\u00e4hler z\u00e4hlt andersherum. Die App dreht ihn um, Plus hei\u00dft f\u00fcr sie Bezug.')
        if g == 'unklar':
            klar = False
            L.append(('Noch offen ist, was beim Netzz\u00e4hler Plus hei\u00dft. Probe: Schalte einen Wasserkocher ein (etwa 2000 W). Sinkt der Wert in Home Assistant, stimmt es. Steigt er, dreh ihn wieder zur\u00fcck unter %s.' if x.get('um')
                      else 'Noch offen ist, was beim Netzz\u00e4hler Plus hei\u00dft. Die App nimmt an: Plus ist Bezug. Probe: Schalte einen Wasserkocher ein (etwa 2000 W). Steigt der Wert in Home Assistant, stimmt es. Sinkt er, dreh ihn um unter %s.') % weg)
        elif x.get('um'):
            pass
        elif g == 'falscher':
            klar = False
            L.append('Als Netzleistung steht jetzt wahrscheinlich nur die Einspeisung oder der Wechselrichter da. Nimm den richtigen Wert unter %s.' % weg)
        elif g == 'nur_bezug':
            klar = False
            L.append('Der Netzz\u00e4hler zeigt nie ein Minus, auch wenn die Sonne viel liefert. Speist dein Haus manchmal Strom ein, zeigt er nur den Bezug. Dann nimm unter %s '
                     'die Einspeisung dazu.' % weg)
        elif g == 'verlauf':
            L.append('Beim Netzz\u00e4hler hei\u00dft Plus Bezug, das zeigt der Verlauf der letzten Tage.')
        elif g == 'bleibt':
            L.append('Beim Netzz\u00e4hler bleibt es, wie es heute eingestellt ist: Plus hei\u00dft Bezug.')
    P = (D or {}).get('pv.w') or []
    um = [x for x in P if x.get('um')]
    if um and len(um) == len(P):
        L.append('Die PV steht als Minus da. Die App dreht sie um.')
    elif um:
        L.append('Bei der PV %s %s als Minus da. Die App dreht %s um.' % ('steht' if len(um) == 1 else 'stehen', ' und '.join(str(x.get('name')) for x in um), 'nur diesen Wert' if len(um) == 1 else 'nur diese Werte'))
    if [x for x in P if x.get('grund') == 'dunkel' and not x.get('um')]:
        klar = False
        L.append('Die PV liefert gerade nichts. Steht dort mittags ein Minus, dreh den Wert %s.' % ('dort auch um' if any(weg in x for x in L) else 'um unter ' + weg))
    return L, klar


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
            if isinstance(w, list) and w and k not in NM and hasattr(A._norm, 'liste_geht') and A._norm.liste_geht(K[k]) and not any(A._ist_norm(x) for x in w):   # LISTE_NORM_V1 (Pruefbericht B13)
                ein_ = lambda x: ((Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement')   # noqa: E731
                if any(A.norm_umrechenbar(k, ein_(x), K[k]) is not None for x in w):
                    fl_ = dict({'quelle': w[0]} if len(w) == 1 else {'summe': list(w)}, **({'umkehren': True} if k in U else {}))
                    if not A._norm.pruefe_form(k, fl_, K[k]):
                        while k in U:
                            U.remove(k)
                        NM[k] = fl_
                        d['rollen'][f] = A._norm.rolle_wert(k, K[k])
                continue
            if isinstance(w, str) and k not in NM and hasattr(A, 'attribut_form'):   # ATTRIBUT_V1: die Temperatur steht nur als Zusatzangabe an Boiler oder Thermostat
                fa_ = A.attribut_form(k, w, Z, K[k])
                if fa_ is not None:
                    NM[k] = fa_
                    d['rollen'][f] = A._norm.norm_eid(k, K[k])
                    continue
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
            zt_ = A.zustand_text(z, K[k]) if za_ is None and 'zustand_text' in K[k] and hasattr(A, 'zustand_text') else None   # ZUSTAND_TEXT_V1
            za_ = za_ or zt_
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


def relais_angebot(Z, geraete=None, vergeben=None):
    """SG_RELAIS_V1 -> die Schalter, unter denen das Relais am SG-Ready-Eingang sein kann, alle (ein Relais heisst oft nur wie seine Dose): vorn, wer SG Ready oder EVU im
    Namen traegt, dann wer sich Relais nennt, hinten, was nach etwas anderem heisst oder gerade keinen Wert hat. Ohne die eigenen, evcc und was schon ein anderer Teil hat. Rein."""
    def rang(x):
        t = _griff_wort(Z, x)
        return (re.search(GRIFF_STEUER_WORT, t) is None, re.search('%s|%s|%s' % (GRIFF_GEGEN['sg_ready'], GRIFF_ANDERE, GRIFF_WW), t) is not None, re.search(RELAIS_WORT, t) is None, (Z.get(x) or {}).get('state') in _TOT, x)
    return sorted((x for x in ohne_eigene(Z, geraete) if isinstance(x, str) and x.split('.', 1)[0] in RELAIS_DOM and not griff_evcc(x, 'sg_ready', geraete, True) and x not in (vergeben or {})), key=rang)


def relais_vor(Z, L):
    """SG_RELAIS_V1 -> das Relais aus L (relais_angebot), das vorgewaehlt dasteht: genau eines nennt SG Ready und keine Sperre, sonst None. Rein."""
    K = [x for x in L if re.search(r'sg.?ready|smart.?grid', _griff_wort(Z, x)) and not re.search(GRIFF_SPERRE_WORT, _griff_wort(Z, x))]
    return K[0] if len(K) == 1 else None


def relais_anders(Z, x):
    """FREMD_WORT_V1, rein: heisst dieses Relais nach etwas anderem als der Waermepumpe (Lampe, Waschmaschine) und nennt weder SG Ready noch EVU noch Waermepumpe?"""
    t = _griff_wort(Z, x)
    return bool(re.search(r'%s|%s|\blamp|\blicht|\blight|\btv\b|fernseh|\bgarten|\bpool' % (GRIFF_GEGEN['sg_ready'], GRIFF_ANDERE), t)) and not re.search(r'%s|\bsg ?\d|%s' % (GRIFF_STEUER_WORT, _EIGEN_WORT['wp.el_w']), t)


def relais_sperrt(Z, x):
    """SG_RELAIS_V1 -> die Stellung, in der das zweite Relais sperrt, wenn sein Name es sagt: 'on' (Sperre), 'off' (Freigabe), sonst None -- dann waehlt der Mensch. Rein."""
    t = _griff_wort(Z, x)
    return 'off' if re.search(GRIFF_FREI_WORT, t) else 'on' if re.search(GRIFF_SPERRE_WORT, t) else None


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
    at = z.get('attributes') if isinstance(z, dict) and isinstance(z.get('attributes'), dict) else {}
    return ('%s %s' % (x, at.get('friendly_name') or '')).lower()


def _griff_wort(Z, x):
    """GRIFF_GERAET_V1: entity_id und Name, klein, einmal mit und einmal ohne Unterstriche (Wortgrenzen)."""
    t = _griff_text(Z, x)
    return t + ' ' + t.replace('_', ' ')


def _griff_eigen(Z, x, d=None):
    """GRIFF_SPERRT_V1: was der Name von x ueber den Namen seines Geraets (d: Eintrag im Auszug) und "Waermepumpe" hinaus sagt, klein. Rein."""
    dn = str((d or {}).get('name') or '').lower().replace('_', ' ').strip()
    z = Z.get(x) if isinstance(Z.get(x), dict) else {}
    at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    n = str(at.get('friendly_name') or str(x).split('.', 1)[-1]).lower().replace('_', ' ')
    return re.sub(r'%s|\bset\b' % GRIFF_WP_WORT, ' ', n.replace(dn, ' ', 1) if dn else n).strip()   # "Set Heatpump" (HeishaMon ueber ESPHome) nennt nur sie


def griff_dosen(Z, G):
    """GRIFF_GERAET_V1 -> die Geraete, die Messsteckdosen (Relais mit Leistungsmessung) sind: ein Hauptschalter neben einer Leistung in W, sonst nichts zum Heizen,
    und keine Integration einer Waermepumpe. Vor der Waermepumpe trennen sie den Strom, das ist kein Sperren. Rein."""
    E = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    D = (G or {}).get('geraete') if isinstance((G or {}).get('geraete'), dict) else {}
    IN = _A().katalog().get('integrationen'); IN = IN if isinstance(IN, dict) else {}
    ei = lambda x: (((Z or {}).get(x) or {}).get('attributes') or {}).get('unit_of_measurement')
    F = {}
    for x, v in E.items():
        if not isinstance(v, dict) or not v.get('geraet') or 'rmepumpe' in str(IN.get(v.get('integration'))):
            continue
        f = F.setdefault(v['geraet'], set())
        if x.startswith('switch.') and re.search(GRIFF_DOSE_NAME, _griff_eigen(Z or {}, x, D.get(v['geraet']))):
            f.add('schalter')
        elif x.startswith('sensor.') and ei(x) in ('W', 'kW'):
            f.add('leistung')
        elif x.startswith(('climate.', 'water_heater.')) or (x.startswith('number.') and ei(x) in ('\u00b0C', '\u00b0F', 'K')):
            f.add('waerme')
    return {g for g, f in F.items() if f == {'schalter', 'leistung'}}


def griff_geraete(a, G, bezug=(), Z=None):
    """GRIFF_GERAET_V1 (Nachmessung 22.12.2026: fremde Geraete standen vor der Waermepumpe) -> die Geraete am Platz des Stellwegs a (leer: unbekannt). Waermepumpe:
    was sich so nennt oder dessen Integration bzw. Produkt der Katalog so nennt, dazu die Geraete der schon gewaehlten Werte (bezug); Hausakku: nur die der
    gewaehlten Werte. evcc und eine Messsteckdose (Hauptschalter neben einer Leistung in W, sonst nichts zum Heizen) sind es nie. Rein."""
    E = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    D = (G or {}).get('geraete') if isinstance((G or {}).get('geraete'), dict) else {}
    ger = lambda x: (E.get(x) or {}).get('geraet') if isinstance(E.get(x), dict) else None
    K = _A().katalog(); IN = K.get('integrationen') if isinstance(K.get('integrationen'), dict) else {}; PN = K.get('produkte') if isinstance(K.get('produkte'), dict) else {}
    je = {}
    for x, v in E.items():
        if isinstance(v, dict) and v.get('geraet'):
            je.setdefault(v['geraet'], []).append(x)
    int_ = {g: {str(E[x].get('integration')) for x in L} for g, L in je.items()}
    R = {ger(x) for x in bezug or () if isinstance(x, str) and ger(x) and 'evcc' not in ' '.join(int_.get(ger(x), ()))}
    if a == 'sg_ready':
        for g in int_:
            d = D.get(g) if isinstance(D.get(g), dict) else {}
            n = ' '.join(str(d.get(k) or '') for k in ('name', 'modell', 'hersteller')).lower().replace('_', ' ')
            n += ' ' + ' '.join([str(IN.get(i) or '') for i in sorted(int_[g])] + [str(w) for p_, w in PN.items() if p_ in n])
            if re.search(GRIFF_WP_WORT, n) and not re.search('%s|%s' % (GRIFF_GEGEN['sg_ready'], GRIFF_ANDERE), n):
                R.add(g)
    return {g for g in R if g in je} - griff_dosen(Z, G)


def griff_naehe(Z, a, G, bezug=()):
    """GRIFF_GERAET_V1 -> Funktion Entity -> 0 am Geraet selbst, 1 an einem, das dazugehoert (haengt daran, am selben oder ist von derselben Integration: Heizkreis,
    Zone, Regler), 2 nennt sich danach (Waermepumpe, SG Ready, EVU), 3 sonst, 4 eine Messsteckdose davor. Ohne Auszug nur 2 und 3. Rein."""
    E = (G or {}).get('entities') if isinstance((G or {}).get('entities'), dict) else {}
    D = (G or {}).get('geraete') if isinstance((G or {}).get('geraete'), dict) else {}
    own = griff_geraete(a, G, bezug, Z) if E else set()
    dose = griff_dosen(Z, G) if E and a == 'sg_ready' else set()
    ue = lambda g: (D.get(g) or {}).get('ueber') if isinstance(D.get(g), dict) else None
    ig = {v.get('integration') for v in E.values() if isinstance(v, dict) and v.get('geraet') in own} - set(getattr(_A(), '_ALLERLEI', ())) - {None}   # an einer Sammel-Integration haengt Verschiedenes
    def nah(x):
        v = E.get(x) if isinstance(E.get(x), dict) else {}
        g = v.get('geraet')
        if g and g in own:
            return 0
        if g in dose and not re.search('%s|%s|%s' % (GRIFF_STEUER_WORT, GRIFF_FREI_WORT, GRIFF_SPERRE_WORT), _griff_wort(Z, x)):
            return 4
        if own and g and (v.get('integration') in ig or ue(g) in own or any(g == ue(o) or (ue(o) and ue(o) == ue(g)) for o in own)):
            t_ = _griff_wort(Z, x) + ' ' + str((D.get(g) or {}).get('name') or '').lower()
            if a == 'hausakku' or not re.search(GRIFF_ANDERE, t_):   # am Akku sagen Batterie, Wechselrichter und Laden nichts gegen ihn
                return 1
        return 2 if re.search(GRIFF_WP_WORT if a == 'sg_ready' else '$^', _griff_wort(Z, x)) or (a == 'sg_ready' and re.search(GRIFF_STEUER_WORT, _griff_wort(Z, x))) else 3
    return nah


def griff_sperr_wert(Z, x, d=None):
    """GRIFF_SPERRT_V1: die Stellung, in der der Schalter x die Waermepumpe anhaelt -> 'on', 'off', 'egal' (ein EVU-Kontakt: je nach Verdrahtung) oder None (er haelt
    sie nicht an). d = sein Geraet im Auszug. Rein."""
    t = re.sub(GRIFF_WP_WORT, ' ', _griff_wort(Z, x))
    if re.search(GRIFF_KEIN_EINAUS, t) or (re.search('cool|k\u00fchl|kuehl', t) and not re.search(GRIFF_HEIZ, t)) or (re.search(GRIFF_WW, t) and not re.search(GRIFF_HEIZ, t)):
        return None
    if re.search(GRIFF_FREI_WORT, t):
        return 'off'
    if re.search(GRIFF_SPERRE_WORT, t):
        return 'on'
    if re.search(r'\bevu\b', t):
        return 'egal'
    n = _griff_eigen(Z, x)   # der ganze Name: heisst das Geraet genauso ("WP ausschalten"), bliebe sonst nichts uebrig
    if re.search(GRIFF_AUS_WORT, n) and not re.search(GRIFF_AN_WORT, n):   # "Heizung ausschalten": dieser Schalter haelt sie mit AN an; sagt er noch mehr ("nachts aus"), bleibt es offen
        return None if re.search('[a-z\u00e4\u00f6\u00fc]', re.sub('%s|%s|%s' % (GRIFF_AUS_WORT, GRIFF_NUR_SCHALTER, GRIFF_EINAUS), ' ', _griff_eigen(Z, x, d))) else 'on'
    if re.search(GRIFF_RELAIS_WORT, n):   # vor GRIFF_EINAUS: "Heizung Relais" sagt nicht, in welcher Stellung sie steht
        return None
    if re.search(GRIFF_EINAUS, t):
        return 'off'
    return None if re.search('[a-z\u00e4\u00f6\u00fc]', re.sub('%s|%s|%s' % (GRIFF_AUS_WORT, GRIFF_AN_WORT, GRIFF_NUR_SCHALTER), ' ', _griff_eigen(Z, x, d))) else 'off'


def griff_sperrt(Z, x, S=None, nah=2, d=None):
    """GRIFF_SPERRT_V1 (Nachmessung 22.12.2026: "Sperren" schlug eine Heizkurve minus 5 vor, die Waermepumpe laeuft damit weiter): haelt die Entity x die Waermepumpe
    an? -> 0 ja (Schalter aus, Betriebsart aus/Standby, Sperre), 1 fast immer (Raumthermostat der Waermepumpe; nur noch Warmwasser), 2 nein, sie senkt nur ab
    (Heizkurve, Vorlauf, Sparprogramm), 3 nur das Warmwasser. S = die gewaehlte Setzung (dann zaehlt ihr Wert, sonst was moeglich ist), nah = griff_naehe, d = ihr
    Geraet. Rein."""
    dom = x.split('.', 1)[0] if isinstance(x, str) else ''
    at = (Z.get(x) or {}).get('attributes') if isinstance((Z.get(x) or {}).get('attributes'), dict) else {}
    t = re.sub(GRIFF_WP_WORT, ' ', _griff_wort(Z, x))
    w = (S or {}).get('wert')
    nur_ww = re.search(GRIFF_WW, t) is not None and re.search(GRIFF_HEIZ, t) is None
    kuehlt = re.search('cool|k\u00fchl|kuehl', t) is not None and re.search(GRIFF_HEIZ, t) is None
    if dom in ('switch', 'input_boolean'):
        s = griff_sperr_wert(Z, x, d)
        return 3 if nur_ww else 2 if s is None or (S is not None and s != 'egal' and w != s) else 0
    if nur_ww or dom == 'water_heater':
        return 3
    if dom == 'climate' and nah < 3 and not kuehlt and (w == 'off' if S is not None else 'off' in (at.get('hvac_modes') or ()) and not {'dry', 'fan_only'} & set(at['hvac_modes'])):   # GRIFF_AUS_V1: hinter dem Hauptschalter der Anlage, ein Thermostat kann zu einem von mehreren Heizkreisen gehoeren
        return 0.5
    if dom in ('select', 'input_select'):
        O = [w] if S is not None else (at.get('options') if isinstance(at.get('options'), list) else [])
        O = [str(o).lower() for o in O if isinstance(o, str)]
        sg = re.search('sg.?ready|smart.?grid', t) is not None
        if sg:   # dort ist "aus" der Normalbetrieb, nicht die Sperre
            O = [o for o in O if o not in ('off', 'aus', 'ready')]
        elif kuehlt or re.search(GRIFF_KEIN_EINAUS, t):
            return 2
        if any(re.search(GRIFF_AUS_OPTION, o) for o in O):
            return 0
        return 1 if any(re.search(GRIFF_WW, o) and not re.search('heat|heiz', o) for o in O) else 2
    zahl = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool)
    lo, hi, jetzt = at.get('min_temp'), at.get('max_temp'), at.get('temperature')
    if dom == 'climate' and nah < 3 and not kuehlt and zahl(lo) and zahl(hi) and 3 <= lo <= 16 and hi >= 20 and not (zahl(jetzt) and jetzt > 30):   # eine Raumtemperatur, kein Vorlauf (ab 20 oder 25) und keine Verschiebung (ab -5)
        return 1
    return 2


def griff_evcc(x, a, geraete=None, angebot=False):
    """GRIFF_EVCC_V1 (23.12.2026, Zweitpruefer Paket 45 B2): gehoert die Entity x zu evcc, so dass die App sie nie als Griff nimmt? Den Vorrang des Akkus und die Reserve
    (Residualleistung) stellt sie selbst direkt in evcc -- ueber Home Assistant waere sie ein zweiter Schreiber; beim Hausakku gilt das fuer alles aus evcc (dafuer gibt es
    "ueber evcc"). Woher x kommt, sagt der Geraete-Auszug, ohne ihn (oder bei einer Sammel-Integration wie MQTT) ihr Name; dann
    faellt ausser den beiden Feldern nur das Angebot weg (angebot), denn ein eigener Helfer darf evcc_... heissen. Die beiden Felder erkennt sie auch mit evcc mitten im
    Namen (Zweitpruefer 6 C4: number.sensor_evcc_residualpower ueber MQTT). Rein."""
    n = str(x).split('.', 1)[-1].lower()
    v = ((geraete or {}).get('entities') or {}).get(x) if isinstance((geraete or {}).get('entities'), dict) else None
    ig = v.get('integration') if isinstance(v, dict) else None
    sicher = ig in GRIFF_EVCC_INT
    if not sicher and ig and ig not in getattr(_A(), '_ALLERLEI', ()):
        return False
    ev = sicher or (angebot and re.match(r'evcc(_|$)', n) is not None)
    if ev and angebot and a == 'sg_ready' and not re.search('%s|%s' % (GRIFF_WP_WORT, GRIFF_STEUER_WORT), n.replace('_', ' ')):   # GRIFF_VERGEBEN_V1: ein Ladepunkt; nur wer in evcc nach der Waermepumpe heisst, ist einer fuer sie
        return True
    return (a == 'hausakku' and ev) or ((sicher or 'evcc' in n) and re.search(GRIFF_EVCC_RAHMEN, n) is not None)


def griff_angebot(Z, a, griff, i, bezug=(), geraete=None, vergeben=None):
    """GRIFFE_EINRICHTUNG_V1: die Entities fuer Griff/Platz i des Stellwegs a -> [entity] (hoechstens ANGEBOT), die passendsten zuerst: erlaubte Domain;
    Rang nach den Woertern (GRIFF_WORTE, beide Gruppen > eine > keine), gleicher Anfang wie eine Entity des Geraets (bezug: z. B. der Ladezustand), Gegenwort
    hinten, ohne Wert hinten. GRIFF_GERAET_V1: mit dem Geraete-Auszug (geraete) steht vorn, was an der Waermepumpe haengt oder zu ihr gehoert, hinten der Rest,
    Haushaltsgeraete fehlen; GRIFF_SPERRT_V1: zum Sperren zuerst, was sie wirklich anhaelt. GRIFF_FREMD_V1: beim Hausakku fehlt, was sicher nicht zu ihm gehoert;
    GRIFF_VERGEBEN_V1: was schon ein anderer Teil hat (vergeben, griff_vergeben), fehlt ueberall. Eine andere Entity laesst sich im Feld eintippen. Rein."""
    dom = next((d for g, j, _t, d, _p in GRIFF_FELDER.get(a, ()) if g == griff and j == i), ())
    w1, w2 = GRIFF_WORTE.get((griff, i), ('', ''))
    gg = GRIFF_GEGEN.get(a, '')
    pre = [str(b).split('.', 1)[-1] for b in bezug or () if isinstance(b, str)]
    wp = a == 'sg_ready'
    naehe = griff_naehe(Z, a, geraete, bezug)
    L = [x for x in ohne_eigene(Z, geraete) if isinstance(x, str) and x.split('.', 1)[0] in dom and not griff_evcc(x, a, geraete, True) and x not in (vergeben or {})]
    if wp and griff == 'sperren':   # GRIFF_EINDEUTIG_V1: nicht anbieten, was dort nicht geht
        L = [x for x in L if not griff_sg_allein(Z, x)]
    A1 = {}
    if a == 'hausakku':   # GRIFF_FREMD_V1
        art = griff_akku_art(Z, geraete, bezug, vergeben)
        A1 = {x: art(x) for x in L}; L = [x for x in L if A1[x] < 2]
    N = {x: naehe(x) for x in L}
    eigene = any(n < 2 for n in N.values())
    D = (geraete or {}).get('geraete') if isinstance((geraete or {}).get('geraete'), dict) else {}
    E = (geraete or {}).get('entities') if isinstance((geraete or {}).get('entities'), dict) else {}
    if wp:   # GRIFF_VERGEBEN_V1: das Auto, der Akku und die PV sind keine Waermepumpe, auch nicht mit ihren uebrigen Schaltern
        weg = {(E.get(x) or {}).get('geraet') for x, p in (vergeben or {}).items() if p in GRIFF_STROM_PLATZ and (E.get(x) or {}).get('integration') not in getattr(_A(), '_ALLERLEI', ())} - {None}
        L = [x for x in L if N[x] < 3 or (E.get(x) or {}).get('geraet') not in weg]
    def rang(x):
        t = _griff_wort(Z, x) if wp else _griff_text(Z, x)
        h1 = bool(w1) and re.search(w1, t) is not None
        h2 = bool(w2) and re.search(w2, t) is not None
        n = x.split('.', 1)[-1]
        gem = max([len(os.path.commonprefix([n, p_])) for p_ in pre] or [0])
        z = Z.get(x) or {}
        tot = z.get('state') in _TOT or (wp and x.startswith('climate.') and z.get('state') == 'off')   # eine Zone, die aus ist, hinter der laufenden
        if griff in ('entladen_grenze', 'laden_grenze', 'nicht_laden') and re.search('entlad|discharg', t) and griff != 'entladen_grenze':
            h1 = False   # Laden: ein Entladen-Wort ist kein Laden-Wort
        st_, gj_ = GRIFF_STARK.get((a, griff)), GRIFF_GEGEN_JE.get((a, griff))   # GRIFF_RANG_V1
        nahe = wp and N[x] < 3
        haelt = (griff_sperrt(Z, x, None, N[x], D.get((E.get(x) or {}).get('geraet'))) if nahe else 2) if wp and griff == 'sperren' else 1 if wp and re.search(GRIFF_WW, t) and not re.search(GRIFF_HEIZ, t) else 1 if wp and x.split('.', 1)[0] in ('select', 'input_select') and not any(re.search(GRIFF_MEHR_OPTION, str(o).lower()) for o in (z.get('attributes') or {}).get('options') or ()) else 0   # anheben: erst das Heizen, dann nur das Warmwasser
        return (wp and eigene and N[x] == 3, A1.get(x, 0), (bool(gg) and re.search(gg, t) is not None) + (bool(gj_) and not (griff == 'sperren' and haelt < 2) and re.search(gj_, t) is not None), haelt,
                -(bool(st_) and (h2 or nahe) and re.search(st_, t) is not None), -(2 * h1 + (h2 or nahe)), N[x] if wp else 0, -(gem >= 6 or N[x] == 0), tot, dom.index(x.split('.', 1)[0]) if x.split('.', 1)[0] in dom else 99, x)
    IN = _A().katalog().get('integrationen') if wp else None
    def nie(x):   # ein fremdes Geraet, das sicher etwas anderes ist
        an = str((IN if isinstance(IN, dict) else {}).get((E.get(x) or {}).get('integration')) or '')
        ei = ((Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement')
        return N[x] == 4 or (N[x] == 3 and (re.search(GRIFF_ANDERE, _griff_wort(Z, x)) is not None or (an and 'rmepumpe' not in an) or (x.startswith('number.') and ei not in GRIFF_TEMP and (griff != 'leistung' or re.search(GRIFF_AKKU_DA, _griff_wort(Z, x)) is not None))))
    geht = lambda x: (griff_waehlbar(Z, a, griff, i, x) or ('',))[0] not in ('griff_null', 'griff_einheit', 'griff_ladestand', 'griff_sollwert', 'griff_steil')   # GRIFF_KLEIN_V1: was sich nicht auf (fast) 0 stellen laesst, steht nicht zur Wahl
    if wp and griff == 'leistung':   # WP_LEISTUNG_V1: nur, was in W oder kW misst oder sich Leistung nennt, nie Heizstab oder Pumpe -- sonst fragt die Einrichtung nach etwas, das es hier nicht gibt
        L = [x for x in L if N[x] < 3 and not re.search(GRIFF_GEGEN_JE[(a, griff)], _griff_wort(Z, x)) and (((Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement') in ('W', 'kW') or re.search(w1, _griff_wort(Z, x)))]
    return sorted([x for x in L if not (wp and nie(x)) and geht(x)], key=rang)[:ANGEBOT]


def griff_nimmt_ww(Z, x, geraete=None):
    """GRIFF_NIMMT_WW_V1: schaltet "aus" am Thermostat x auch das Warmwasser ab? Nur, was am Quelltext der Integration gesehen ist; ein Klimageraet (trocknet, lueftet) macht keins. Rein."""
    at = (Z.get(x) or {}).get('attributes') if isinstance((Z.get(x) or {}).get('attributes'), dict) else {}
    v = ((geraete or {}).get('entities') or {}).get(x) if isinstance((geraete or {}).get('entities'), dict) else None
    return str(x).split('.', 1)[0] == 'climate' and isinstance(v, dict) and v.get('integration') in GRIFF_NIMMT_WW and not {'dry', 'fan_only'} & set(at.get('hvac_modes') or ())


def griff_regelart(Z, x, geraete=None):
    """GRIFF_NIMMT_WW_V1: wonach die MELCloud-Anlage hinter dem Thermostat x heizt -> 'room', 'flow', 'curve' (die Auswahl der Integration am selben Geraet) oder None (MELCloud Home zeigt es nicht). Rein."""
    E = (geraete or {}).get('entities') if isinstance((geraete or {}).get('entities'), dict) else {}
    g = (E.get(x) or {}).get('geraet')
    A = {str((Z.get(y) or {}).get('state')) for y, v in E.items() if g and y.startswith('select.') and isinstance(v, dict) and v.get('geraet') == g and v.get('integration') in GRIFF_NIMMT_WW}
    A &= {'room', 'flow', 'curve'}
    return A.pop() if len(A) == 1 else None


def griff_ohne_soll(z, x):
    """GRIFF_OHNE_SOLL_V1: der Satz, warum am Thermostat x gerade keine Soll-Temperatur zu verstellen ist, sonst None. Ausgeschaltet oder ohne Wert sagt er nichts darueber. Rein."""
    at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    t, st = at.get('temperature'), z.get('state')
    if not GRIFF_OHNE_SOLL or str(x).split('.', 1)[0] not in GRIFF_MODUS or st in _TOT or st == 'off' or (isinstance(t, (int, float)) and not isinstance(t, bool)):
        return None
    st = GRIFF_ART_TEXT.get(st, st)
    return '%s hat in der Betriebsart \u201e%s\u201c keine Soll-Temperatur, die die App verstellen kann \u2013 %s eine andere Einstellung w\u00e4hlen' % (
        x, st, 'an der W\u00e4rmepumpe \u201eHeizen\u201c einstellen und so lassen oder hier' if st != 'Heizen' else 'hier')


def griff_frage(Z, a, griff, i, x, geraete=None, pflicht=False):
    """GRIFFE_EINRICHTUNG_V1: welcher Wert zur Entity x am Griff -> {typ, ...}: aus (GRIFF_AUS_V1: ein Thermostat, der sich ausschalten laesst), fest (wert 0 an einer Zahl zum Stoppen), w (die Leistung der Zeile; einheit
    aus unit_of_measurement, sonst Frage; % -> nenn_w, A -> spannung_v), plus (Soll-Temperatur bzw. Zahl der Waermepumpe, Vorschlag GRIFF_PLUS), option
    (eine der Optionen der Entity), schalter (on/off). Rein."""
    d = x.split('.', 1)[0] if isinstance(x, str) else None
    z = Z.get(x) if isinstance(x, str) else None
    at = (z or {}).get('attributes') if isinstance((z or {}).get('attributes'), dict) else {}
    if d in ('select', 'input_select'):
        O = [o for o in (at.get('options') or []) if isinstance(o, str)] if isinstance(at.get('options'), list) else []
        return {'typ': 'option', 'optionen': O[:30], 'vor': None}
    if d in ('switch', 'input_boolean'):
        if a == 'sg_ready' and griff == 'sperren':   # GRIFF_SPERRT_V1: eine Sperre sperrt mit AN, eine Freigabe mit AUS, beim EVU-Kontakt weiss es nur der Mensch
            s_ = griff_sperr_wert(Z, x, ((geraete or {}).get('geraete') or {}).get((((geraete or {}).get('entities') or {}).get(x) or {}).get('geraet')))
            return {'typ': 'schalter', 'vor': None if s_ == 'egal' else s_}   # GRIFF_STEHT_V1: haelt er sie nach seinem Namen nicht an (Eco, Zuheizer), bleibt auch die Stellung offen
        return {'typ': 'schalter', 'vor': GRIFF_SCHALTER.get(griff, 'on')}
    if a == 'sg_ready' and griff == 'leistung':   # WP_LEISTUNG_V1: ohne Einheit zaehlt, was der Mensch sagt (W oder kW)
        ei = at.get('unit_of_measurement') if at.get('unit_of_measurement') in GRIFF_EINHEIT_WP else None
        return {'typ': 'w', 'einheit': ei, 'braucht': {'%': 'nenn_w', None: 'einheit'}.get(ei), 'einheiten': ('W', 'kW')}
    if a == 'sg_ready' and griff == 'sperren' and d in GRIFF_MODUS and 'off' in (at.get(GRIFF_MODUS[d]) or ()):   # GRIFF_AUS_V1 (Panasonic, Samsung: die Anlage laesst sich nur hier anhalten)
        ww = griff_nimmt_ww(Z, x, geraete)   # GRIFF_NIMMT_WW_V1: dann ist Absenken die Vorgabe; darf die Waermepumpe nie Netzstrom nehmen, muss sie wirklich stehen
        return {'typ': 'aus', 'vor': 'absenken' if ww and not pflicht and griff_regelart(Z, x, geraete) in ('room', None) else 'off', 'plus': GRIFF_PLUS[griff], 'wahl': GRIFF_AUS_WAHL_WW if ww else GRIFF_AUS_WAHL}
    if a == 'sg_ready':
        ei = at.get('unit_of_measurement') if d in ('number', 'input_number') else '\u00b0C'
        return {'typ': 'plus', 'vor': GRIFF_PLUS.get(griff, 3) if ei in ('\u00b0C', '\u00b0F', 'K') else None, 'einheit': ei}   # GRIFF_STEIL_V1: ein Vorschlag in Grad nur, wo die Zahl in Grad misst
    if griff in GRIFF_W:
        ei = GRIFF_EINHEIT_W.get(at.get('unit_of_measurement'))
        lo = at.get('min')
        return dict({'typ': 'w', 'einheit': ei, 'braucht': None if ei in ('W', 'kW', 'MW') else ({'%': 'nenn_w', 'A': 'spannung_v'}.get(ei) or 'einheit')},
                    **({'richtung': True} if griff == 'netzladen' and isinstance(lo, (int, float)) and not isinstance(lo, bool) and lo < 0 else {}))   # GRIFF_MINUS_V1: bei manchen Akkus laedt Minus
    return {'typ': 'fest', 'wert': griff_null(at) or 0}


def griff_soc_art(Z, x):
    """GRIFF_LADESTAND_V1 (01.01.2027, frischer Blick 25): nennt die Zahl x einen Ladestand? -> 'unten' (Mindest-Ladestand, Reserve), 'oben' (hoechster), 'soc' oder None.
    Bisher bekam ein Mindest-Ladestand zum "nicht entladen" eine 0: der Akku durfte sich dann ganz leeren. Rein."""
    at = ((Z.get(x) or {}).get('attributes') or {}) if isinstance(x, str) else {}
    if str(x).split('.', 1)[0] not in ('number', 'input_number') or at.get('unit_of_measurement') not in ('%', None, ''):
        return None
    if at.get('unit_of_measurement') != '%' and isinstance(at.get('max'), (int, float)) and at['max'] > 100:   # ein Helfer in Watt ohne Einheit
        return None
    t = _griff_wort(Z, x)
    if re.search(GRIFF_SOC_NIE, t):
        return None
    soc = re.search(GRIFF_SOC, t) is not None
    if not soc and re.search('leistung|power|strom(?!netz)|current|watt', re.sub(GRIFF_SOC_NAME, ' ', t)):
        return None
    if not soc and not re.search(GRIFF_SOC_EIGEN, t):
        return None
    return 'unten' if re.search(GRIFF_SOC_UNTEN, t) or re.search('entlade.?grenze', t) else 'oben' if re.search(GRIFF_SOC_OBEN, t) else 'soc'


def griff_steil(Z, x):
    """GRIFF_STEIL_V1 (01.01.2027, frischer Blick 27): ist die Zahl x die Steilheit einer Heizkurve (ViCare "Heating curve slope" 0,2 bis 3,5; Vaillant "Heating curve" 0,4 bis 4)?
    Ein fester Betrag darauf verstellt das Heizwasser um ein Vielfaches. Rein."""
    at = ((Z.get(x) or {}).get('attributes') or {}) if isinstance(x, str) else {}
    if str(x).split('.', 1)[0] not in ('number', 'input_number') or at.get('unit_of_measurement') in ('\u00b0C', '\u00b0F', 'K', '%'):
        return False
    t = _griff_wort(Z, x)
    if re.search(GRIFF_STEIL, t):
        return True
    lo, hi = at.get('min'), at.get('max')
    z = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool)
    return re.search(GRIFF_KURVE, t) is not None and re.search(GRIFF_SHIFT, t) is None and z(lo) and z(hi) and lo >= 0 and hi <= 15


def griff_sollwert(Z, griff, x):
    """GRIFF_MINUS_V1 (01.01.2027, frischer Blick 24): eine Zahl, die auch unter 0 geht und sich keine Grenze nennt, gibt die Leistung in beide Richtungen vor -- als Grenze taugt sie nicht. Rein."""
    at = ((Z.get(x) or {}).get('attributes') or {}) if isinstance(x, str) else {}
    lo = at.get('min')
    return griff in ('entladen_grenze', 'laden_grenze') and isinstance(lo, (int, float)) and not isinstance(lo, bool) and lo < 0 and re.search('grenz|limit|max', _griff_wort(Z, x)) is None


def griff_null(at):
    """GRIFF_KLEIN_V1: womit stoppt eine Zahl (Attribute at)? 0, wo sie es zulaesst; sonst ihr kleinster Wert, wenn der praktisch nichts ist (GRIFF_KLEIN je Einheit); sonst None. Rein."""
    lo = at.get('min')
    if not isinstance(lo, (int, float)) or isinstance(lo, bool) or lo <= 0:
        return 0
    return lo if lo <= GRIFF_KLEIN.get(at.get('unit_of_measurement'), 0) else None


def griff_rueckfall_text(G):
    """GERAET_RUECKFALL_V1: ein Satz dazu, was mit dem Netzladen geschieht, wenn der ganze Rechner ausfaellt; '' ohne Netzladen und wo der Befehl im Geraet eine eigene Frist hat. Rein."""
    L = [S for S in (G or {}).get('netzladen') or [] if isinstance(S, dict)]
    ab = next((S for S in L if S.get('ablauf')), None)
    if ab:
        return 'F\u00e4llt dein Rechner aus, h\u00f6rt das Laden aus dem Netz nach %d Minuten von selbst auf.' % round(ab['wert'] / 60)
    return 'F\u00e4llt dein Rechner ganz aus, bleibt die letzte Einstellung stehen, bis er wieder l\u00e4uft.' if L and not any(S.get('erneuern_s') for S in L) else ''


def griff_strom_offen(Z, x, geraete=None):
    """FROST_STROM_V1 (1.1.2027, Nr. 29: ein Sch\u00fctz vor der W\u00e4rmepumpe war ein normaler Vorschlag zum Sperren): nimmt der Schalter x der W\u00e4rmepumpe den Strom? -> True, wenn nur der Mensch das
    wei\u00df. Fest steht es beim Sperrkontakt (EVU, SG Ready, Sperre, Freigabe) und am eigenen Schalter der W\u00e4rmepumpe; eine Messsteckdose trennt immer, egal wie sie hei\u00dft. Rein."""
    if not isinstance(x, str) or x.split('.', 1)[0] not in RELAIS_DOM:
        return False
    v = ((geraete or {}).get('entities') or {}).get(x) or {}
    IN = _A().katalog().get('integrationen')
    if 'rmepumpe' in str((IN if isinstance(IN, dict) else {}).get(v.get('integration'))):
        return False
    E = (geraete or {}).get('entities') if isinstance((geraete or {}).get('entities'), dict) else {}
    if v.get('geraet') and any(isinstance(w, dict) and w.get('geraet') == v['geraet'] and str(y).startswith(('climate.', 'water_heater.')) for y, w in E.items()):
        return False   # am selben Ger\u00e4t h\u00e4ngt ein Thermostat: das ist die Regelung, kein Sch\u00fctz davor
    return v.get('geraet') in griff_dosen(Z, geraete) - {None} or re.search(GRIFF_STROM_WORT, _griff_wort(Z, x)) is not None or re.search('%s|%s|%s' % (GRIFF_STEUER_WORT, GRIFF_SPERRE_WORT, GRIFF_FREI_WORT), _griff_wort(Z, x)) is None


def griff_programm(Z, x, geraete=None):
    """EIGEN_MERK_V1 (Nr. 17): hat das Thermostat x ein eigenes Zeitprogramm mit mehreren Temperaturen (ViCare: normal, reduziert, Komfort)? Die Soll-Temperatur geh\u00f6rt dort immer nur
    zum gerade laufenden Programm. Rein."""
    at = (Z.get(x) or {}).get('attributes') if isinstance(x, str) and x.startswith('climate.') else None
    return isinstance(at, dict) and ((((geraete or {}).get('entities') or {}).get(x) or {}).get('integration') == 'vicare' or any(isinstance(k, str) and 'program' in k.lower() for k in at))


def griff_rezepte(Z, netzladen=True, nenn_w=None, ablauf=True):
    """GRIFF_REZEPT_V1: die bekannten Akkus, deren Einstellungen ganz da sind -> [{id, name, griffe {griff: [Setzung]}, nenn (es fehlt die Nennleistung fuer %)}].
    Alle Rollen eines Rezepts tragen denselben Anfang der entity_id; zweimal derselbe Akku (zwei Wechselrichter): keins, das entscheidet der Mensch. Rein."""
    zahl = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool)
    out = []
    for id_, name, R, GG in GRIFF_REZEPT:
        F = {}
        for ro, (dom, ende, *_o) in R.items():
            for x in Z:
                m = re.match(r'%s\.((?:.*_)?)(?:%s)$' % (dom, ende), x) if isinstance(x, str) else None
                if m and isinstance(Z.get(x), dict):
                    F.setdefault(m.group(1), {})[ro] = x
        F = [f for f in F.values() if all(ro in f or 'wenn_da' in q_ for ro, q_ in R.items())]
        if len(F) != 1:
            continue
        at = lambda ro: (Z[F[0][ro]].get('attributes') or {}) if isinstance(Z[F[0][ro]].get('attributes'), dict) else {}
        G, nenn = {}, False
        for g, L in GG.items():
            if g == 'netzladen' and not netzladen:
                continue
            S = []
            for ro, w, *neu in L:   # neu: [Sekunden[, 'ablauf']]
                if ro not in F[0]:
                    continue
                weich = w in ('voll', 'leer')
                a_, x = at(ro), F[0][ro]
                if w == '$w':
                    ei = GRIFF_EINHEIT_W.get(a_.get('unit_of_measurement'))
                    if ei == '%' and nenn_w is None:
                        nenn = True
                    s_ = None if ei is None or ei == 'A' or (ei == '%' and nenn_w is None) else dict({'entity': x, 'wert': '$w', 'einheit': ei}, **({'nenn_w': nenn_w} if ei == '%' else {}))
                else:
                    if w == 'null':
                        w = griff_null(a_)
                    elif w in ('voll', 'leer'):
                        k = -1 if w == 'leer' else 1
                        f_ = {'W': 1.0, 'kW': 0.001}.get(a_.get('unit_of_measurement'))
                        g_ = a_.get('max' if k > 0 else 'min')
                        w = None if f_ is None else k * (min(GRIFF_VOLL_W * f_, k * g_) if zahl(g_) else GRIFF_VOLL_W * f_)
                    elif isinstance(w, str) and w.startswith('~'):
                        O = [o for o in (a_.get('options') if isinstance(a_.get('options'), list) else []) if isinstance(o, str) and re.search(w[1:], o.lower())]
                        w = O[0] if len(O) == 1 else None
                    if zahl(w) and any(zahl(a_.get(k_)) and (w - a_[k_]) * v_ < 0 for k_, v_ in (('min', 1), ('max', -1))):
                        w = None
                    if isinstance(w, float) and w.is_integer():
                        w = int(w)
                    s_ = None if w is None else dict({'entity': x, 'wert': w}, **({'weich': True} if weich else {}), **({'nachlesen_s' if w == 'press' else 'erneuern_s': neu[0]} if neu else {}), **({'ablauf': True} if len(neu) > 1 else {}))
                S.append(s_)
            if None not in S:
                G[g] = S
        if 'halten' in G or 'nicht_laden' in G:
            out.append({'id': id_, 'name': name, 'griffe': G, 'nenn': nenn})
    da = {r['id']: r for r in out}   # GERAET_RUECKFALL_V1: das Rezept mit Laufzeit nur, wo auch das ohne eindeutig ist und das Netzladen damit ganz zu stellen geht
    mit = {i for i, o in GRIFF_ABLAUF_STATT.items() if GRIFF_ABLAUF and ablauf and i in da and o in da and 'netzladen' in da[i]['griffe']}
    return [r for r in out if (r['id'] in mit if r['id'] in GRIFF_ABLAUF_STATT else r['id'] not in {GRIFF_ABLAUF_STATT[i] for i in mit})]


def griff_rezept_passt(G, R):
    """GRIFF_REZEPT_V1: stehen die Griffe G so da, wie das Rezept R sie stellt (Neu konfigurieren)? Eine eigene Auswahl mit weniger
    Aufgaben ist nicht das Rezept; nur Netzladen darf dazugekommen oder weggefallen sein. Rein."""
    ohne = lambda L: [{k: v for k, v in S.items() if k not in ('nenn_w', 'nachlesen_s')} for S in L or []]
    G, S = ({g: ohne(L) for g, L in x.items() if L} for x in (G or {}, R['griffe']))
    return bool(set(G) - {'netzladen'}) and set(G) ^ set(S) <= {'netzladen'} and all(G[g] == S[g] for g in set(G) & set(S))


def griff_dazu_einrechnen(Z, G):
    """GRIFF_DAZU_V1: die gemeinsame Betriebsart (G['dazu']) in jeden Griff -> neue Griffe ohne 'dazu'. Sie kommt zuletzt, damit die Zahlen schon stehen; ist die
    Zahl daneben gerade nicht da (sie erscheint erst mit der Betriebsart), zuerst. Traegt ein Griff die Entity schon, bleibt sein eigener Wert. Rein."""
    D = (G.get('dazu') or [None])[0]
    out = {}
    for g, L in G.items():
        if g == 'dazu' or not L:
            continue
        L = list(L)
        if D and not any(S.get('entity') == D.get('entity') for S in L):
            spaet = any((Z.get(S.get('entity')) or {}).get('state') in _TOT for S in L)
            L = [dict(D)] + L if spaet else L + [dict(D)]
        out[g] = L
    return out


def griff_sg(Z, x):
    """GRIFF_EINDEUTIG_V1 (30.12.2026, Nutzer an der Ersteinrichtung: "solche Fragen \u00fcberfordern selbst mich"): ist x der Schalter am SG-Ready-Eingang? Was er tut, steht dann fest: an = die
    W\u00e4rmepumpe heizt mehr, aus = sie regelt sich selbst. Sperren kann er sie nicht. Sagt sein Name noch etwas anderes (EVU, Freigabe, aus, normal), steht es nicht fest. Rein."""
    t = re.sub(r'\b(ein|an)[ /_-]*aus\b|\bon[ /_-]*off\b', ' ', _griff_wort(Z, x)) if isinstance(x, str) and x.split('.', 1)[0] in RELAIS_DOM else ''   # "Ein/Aus" sagt nur, dass es ein Schalter ist
    return re.search(r'sg.?ready|smart.?grid', t) is not None and re.search(r'%s|%s|\bevu|lock|abschalt|ausschalt|\b(aus|off|normal\w*)\b|invert' % (GRIFF_SPERRE_WORT, GRIFF_FREI_WORT), t) is None


def griff_sg_allein(Z, x):
    """GRIFF_EINDEUTIG_V1: x ist der SG-Ready-Schalter, und es gibt nur den einen: Sperren kann er in keiner Stellung (bei zweien kann einer der Sperrkontakt sein). Rein."""
    return griff_sg(Z, x) and not any(y != x and y.startswith('switch.') and griff_sg(Z, y) for y in Z)   # ein Helfer (input_boolean) ist kein zweiter Kontakt


def griff_widerspruch(Z, a, G, relais=False):
    """GRIFF_EINDEUTIG_V1: dieselbe Einstellung f\u00fcr zwei Aufgaben, die sich ausschlie\u00dfen -> [(griff, Satz)]. Ein Ein/Aus-Schalter der W\u00e4rmepumpe darf beides tragen (an = l\u00e4uft, aus = steht),
    ein Schalter des Akkus nicht Laden stoppen UND Entladen stoppen mit an und aus: eins von beiden g\u00e4lte dann immer. Rein."""
    W = lambda g: {S['entity']: S.get('wert') for S in G.get(g) or [] if isinstance(S, dict) and isinstance(S.get('entity'), str) and isinstance(S.get('wert'), str) and S.get('wert') != '$w'}
    paar = lambda g, h, gleich, nur=None: [x for x, w in sorted(W(g).items()) if x in W(h) and (w == W(h)[x]) is gleich and (nur is None or x.split('.', 1)[0] in nur)]
    allein = lambda g: len(G.get(g) or []) == 1   # mehrere Setzungen: der Schalter ist dann oft nur die Fernsteuerung, die alle brauchen
    if a == 'sg_ready':
        L = [('sperren', '%s sagt der W\u00e4rmepumpe nur, dass sie mehr heizen soll. Sperren kann dieser Schalter sie nicht' % x) for x in paar('anheben', 'sperren', False) if griff_sg(Z, x)]
        if not relais:   # sonst hielte die App die Waermepumpe fuer gesperrt, waehrend sie mit Netzstrom heizt
            L += [('sperren', '%s kann die W\u00e4rmepumpe nicht sperren: Ist er aus, regelt sie sich selbst und kann mit Netzstrom heizen' % x) for x, w in sorted(W('sperren').items()) if x not in W('anheben') and (griff_sg_allein(Z, x) or w == 'off' and griff_sg(Z, x))]
        return L + [('sperren', '%s steht beim Anheben und beim Sperren auf derselben Stellung. Eins von beidem stimmt nicht' % x) for x in paar('anheben', 'sperren', True)]
    L = [('nicht_laden', '%s kann nicht in der einen Stellung das Entladen und in der anderen das Laden stoppen, sonst st\u00fcnde der Akku immer halb still. F\u00fcr eine der beiden Aufgaben das Feld leer lassen' % x) for x in paar('halten', 'nicht_laden', False, RELAIS_DOM) if allein('halten') and allein('nicht_laden')]
    L += [('netzladen', '%s soll in derselben Stellung das Laden stoppen und aus dem Netz laden. Das geht nicht beides' % x) for x in paar('nicht_laden', 'netzladen', True, RELAIS_DOM) if allein('nicht_laden') and allein('netzladen')]
    return L + [(g, '%s steht oben auf der einen Stellung und soll hier auf der anderen stehen. Beides geht nicht' % x) for g in ('halten', 'nicht_laden', 'netzladen') for x in paar('dazu', g, False, RELAIS_DOM)]


def griff_steht_schon(Z, a, G, heute=None):
    """GRIFF_STEHT_V1 (24.12.2026, Gesamtpruefung P1-C30): bei welchen Griffen steht alles, was die App fest einstellt, gerade schon so? -> {griff: [Setzung]}. Dann ist es entweder
    der Normalbetrieb (der Griff bewirkt nie etwas) oder das Geraet wird gerade festgehalten: die App merkt sich beim ersten Stellen, was vorher stand, und stellt es zum Freigeben
    wieder her. Eine Verschiebung (plus) und Knoepfe zaehlen nicht; steht die Leistung der Zeile ($w) auf (fast) 0, wirkt der Griff; die gemeinsame Betriebsart (dazu) darf fuer sich
    allein stehen. heute = die Griffe, mit denen die App schon stellt: was darin vorkommt, haelt sie vielleicht gerade selbst. Rein."""
    D = [S.get('entity') for S in (G.get('dazu') or []) if isinstance(S, dict)]
    GE = griff_dazu_einrechnen(Z, G) if a == 'hausakku' else G
    out = {}

    def steht(S):
        z = Z.get(S['entity']) if isinstance(S.get('entity'), str) else None
        st, w = (z or {}).get('state') if isinstance(z, dict) else None, S.get('wert')
        if isinstance(w, (int, float)) and not isinstance(w, bool):
            try:
                return abs(float(st) - w) < 1e-6
            except (TypeError, ValueError):
                return False
        return isinstance(w, str) and st not in _TOT and st == w

    def ruht(S):   # die Zahl der Zeile steht auf (fast) nichts: die App bewegt sie
        z = Z.get(S.get('entity'))
        try:
            return abs(float(z['state'])) <= GRIFF_KLEIN.get((z.get('attributes') or {}).get('unit_of_measurement'), 0)
        except (TypeError, ValueError, KeyError, AttributeError):
            return True
    alt = [(S.get('entity'), S.get('wert')) for L in (heute.values() if isinstance(heute, dict) else ()) if isinstance(L, list) for S in L if isinstance(S, dict)]
    for g in GRIFF_STEHT.get(a, ()):   # 'schalter' ist kein Griff, G hat ihn nie
        L = [S for S in GE.get(g) or [] if isinstance(S, dict)]
        F = [S for S in L if S.get('wert') != '$w' and str(S.get('entity')).split('.', 1)[0] not in ('button', 'input_button')]
        eigen = [S for S in F if S.get('entity') not in D]
        if eigen and all(steht(S) for S in F) and not any(S.get('wert') == '$w' and ruht(S) for S in L) and not all((S.get('entity'), S.get('wert')) in alt for S in eigen):
            out[g] = eigen + [S for S in F if S not in eigen]
    return out


def griff_dazu_trennen(G):
    """GRIFF_DAZU_V1: die Umkehrung fuers Neu konfigurieren: steht an jedem Griff dieselbe zusaetzliche Betriebsart, wird sie wieder 'dazu'. Rein."""
    grund = lambda g: 2 if g == 'netzladen' else 1
    L = [(g, x) for g, x in G.items() if x]
    A = [g for g, x in L if g != 'netzladen']
    if not A or any(len(x) != 2 for g, x in L if g != 'netzladen'):
        return G
    D = next((S for S in (G[A[0]][-1], G[A[0]][0]) if S.get('entity', '').split('.', 1)[0] in ('select', 'input_select', 'switch', 'input_boolean') and all(S in G[g] for g in A)
              and all(S == G[g][-1] or S == G[g][0] for g in A)), None)
    if D is None:
        return G
    out = {}
    for g, x in L:
        out[g] = [S for S in x if S != D] if D in x and len(x) > (grund(g) if g != 'netzladen' else 1) else x
    out['dazu'] = [D]
    return out


def griff_felder_passt(G):
    """GRIFF_REZEPT_V1 (Zweitpruefer B3): lassen sich die Griffe G des Hausakkus auf den einzelnen Seiten ganz zeigen? Sonst ginge beim Neu konfigurieren etwas verloren. Rein."""
    dom = {(g, i): d for g, i, _t, d, _p in GRIFF_FELDER['hausakku']}
    return all(isinstance(S, dict) and isinstance(S.get('entity'), str) and S['entity'].split('.', 1)[0] in dom.get((g, i), ()) and not {'weich', 'erneuern_s', 'nachlesen_s', 'ablauf'} & set(S)
               for g, L in griff_dazu_trennen(G or {}).items() for i, S in enumerate(L or []))


def griff_waehlbar(Z, a, griff, i, x):
    """GRIFFE_EINRICHTUNG_V1 (Zweitpruefer M1/M2): taugt die Entity x fuer den Griff, bevor ein Wert gefragt wird? -> None oder (art, Text). Eine Zahl, die
    die Steuerung zum Stoppen auf 0 stellt, muss 0 zulassen; eine Auswahl braucht ihre Optionen (sonst gaebe es auf der naechsten Seite nichts zu waehlen). Rein."""
    f = griff_frage(Z, a, griff, i, x)
    at = ((Z.get(x) or {}).get('attributes') or {}) if isinstance(x, str) else {}
    if a == 'hausakku' and griff in ('halten',) + GRIFF_W + ('nicht_laden',):   # GRIFF_LADESTAND_V1
        so = griff_soc_art(Z, x)
        if so is not None and not (griff == 'nicht_laden' and so == 'oben'):
            return ('griff_ladestand', '%s ist ein Ladestand, keine Leistung \u2013 hier passt eine Einstellung f\u00fcr die %s, ein Schalter oder eine Betriebsart. Den Mindest-Ladestand fragt die Einrichtung an anderer Stelle' % (
                x, 'Lade-Leistung' if griff in ('nicht_laden', 'laden_grenze', 'netzladen') else 'Entlade-Leistung'))
        if griff_sollwert(Z, griff, x):
            return ('griff_sollwert', '%s geht auch unter 0 und gibt damit die Leistung in beide Richtungen vor. Als Grenze taugt das nicht: Der Akku k\u00f6nnte dann aus dem Netz laden. Bitte eine andere w\u00e4hlen oder das Feld leer lassen' % x)
    if a == 'sg_ready' and griff in ('anheben', 'sperren') and griff_steil(Z, x):   # GRIFF_STEIL_V1
        return ('griff_steil', '%s ist die Steilheit der Heizkurve. Schon eine kleine \u00c4nderung macht das Heizwasser viel w\u00e4rmer oder k\u00e4lter \u2013 besser die Verschiebung der Heizkurve (auch \u201eNiveau\u201c) oder eine Soll-Temperatur w\u00e4hlen' % x)
    if f['typ'] == 'fest' and griff_null(at) is None:
        return ('griff_null', '%s l\u00e4sst 0 nicht zu (kleinster Wert %s) \u2013 zum Stoppen eine andere Einstellung w\u00e4hlen' % (x, _zahl_text(at['min'])))
    if a == 'sg_ready' and griff == 'leistung' and at.get('unit_of_measurement') not in GRIFF_EINHEIT_WP + (None, ''):   # WP_LEISTUNG_V1
        return ('griff_einheit', '%s misst in %s, das ist keine Leistung \u2013 hier passt nur eine Zahl in W, kW oder %%' % (x, at['unit_of_measurement']))
    if f['typ'] == 'option' and not f['optionen']:
        return ('griff_ohne_wahl', '%s zeigt gerade keine Auswahl \u2013 eine andere w\u00e4hlen oder sp\u00e4ter unter \u201eWer schaltet was\u201c' % x)
    return None


def griff_setzung(f, x, wert=None, einheit=None, angabe=None, richtung=None):
    """GRIFFE_EINRICHTUNG_V1: Frage (griff_frage) + Eingaben -> die Setzung des Geraets ({entity, wert[, einheit, nenn_w, spannung_v]} bzw. {entity, plus});
    ein fehlender Wert bleibt None (griff_befund nennt ihn). Rein."""
    t = f.get('typ')
    if t == 'plus':
        return {'entity': x, 'plus': wert}
    if t == 'aus':   # GRIFF_AUS_V1
        return {'entity': x, 'plus': f['plus']} if wert == 'absenken' else {'entity': x, 'wert': wert}
    if t in ('option', 'schalter'):
        return {'entity': x, 'wert': wert}
    if t == 'w':
        ei = f.get('einheit') or einheit
        S = {'entity': x, 'wert': '$w', 'einheit': ei}
        if ei == '%':
            S['nenn_w'] = angabe
        elif ei == 'A':
            S['spannung_v'] = angabe
        if f.get('richtung'):   # GRIFF_MINUS_V1
            if richtung == 'minus':
                S['minus'] = True
            elif richtung != 'plus':
                S['minus'] = None   # griff_befund nennt es
        return S
    return {'entity': x, 'wert': f.get('wert', 0)}


def griff_luft(at, d, stand, p):
    """GRIFF_GRENZE_V1 (Nachmessung 22.12.2026: Heizkurve -5 bis 5 steht auf 5, "+3" geht nie): ist zwischen dem Wert jetzt und der Grenze des Geraets noch
    Platz in Richtung p? -> True, False, None (nicht zu sagen). Reicht er nicht fuer p, stellt basis.wp_ha bis an die Grenze. stand None: -> der Schritt des
    Geraets, wenn p kleiner ist (dann stellt es nie), sonst None. Rein."""
    kl = d in ('climate', 'water_heater')
    try:
        st = float(at.get('target_temp_step' if kl else 'step') or (0.5 if kl else 1.0))
        if stand is None:
            return st if abs(p) < st - 1e-6 else None
        v = float(at.get('temperature') if kl else stand)
        g = float(at.get(('max_temp' if p > 0 else 'min_temp') if kl else ('max' if p > 0 else 'min')))
    except (TypeError, ValueError):
        return None
    return (g - v if p > 0 else v - g) >= st - 1e-6


def griff_befund(Z, a, G, ziele=None, geraete=None, bezug=(), vergeben=None, heute=None, relais=False, strom=None):
    """GRIFFE_EINRICHTUNG_V1 (Nutzer 20.12. 18:51: jede Eingabe vor dem naechsten Schritt geprueft): die Griffe G {griff: [Setzung]} des Stellwegs a ->
    [(art, griff, text)] fuer Laien, leer = passt. art aus GRIFF_HART (nie) oder GRIFF_WEICH (einmal zeigen). heute = die Griffe, mit denen die App schon stellt; relais = die Seite fragt nach
    den Relais am SG-Ready-Eingang (SG_RELAIS_V1); strom = {Schalter: 'ja' | 'nein' | 'unklar'}: hat die W\u00e4rmepumpe gesperrt noch Strom (FROST_STROM_V1). Rein."""
    B = []
    T = {(g, i): t for g, i, t, _d, _p in GRIFF_FELDER.get(a, ())}
    T.update({(g, 0): t for g, t in RELAIS_FELDER} if relais else {})
    dom = {(g, i): d for g, i, _t, d, _p in GRIFF_FELDER.get(a, ())}
    if a == 'hausakku' and not any(G.get(g) for g in G if g != 'dazu'):
        B.append(('kein_griff', None, 'Mindestens eine Aufgabe braucht eine Einstellung \u2013 sonst kann die App den Akku nicht stellen. Ohne: bei \u201eWer stellt\u201c \u201eNiemand\u201c w\u00e4hlen.'))
    for g in sorted({g for g, _i, _t, _d, _p in GRIFF_FELDER.get(a, ())}):
        if griff_pflicht(a, g, ziele) and not G.get(g):
            B.append(('pflicht', g, '\u201e%s\u201c fehlt%s' % (T.get((g, 0), g), ' \u2013 die W\u00e4rmepumpe darf nie Netzstrom nehmen, dann muss die App sie sperren k\u00f6nnen' if g == 'sperren' else '')))
    for g, L in sorted(G.items()):
        for i, S in enumerate(L or []):
            x = S.get('entity'); t = T.get((g, i), T.get((g, 0), g))
            z = Z.get(x) if isinstance(x, str) else None
            if not isinstance(z, dict):
                B.append(('fehlt', g, '%s: %s gibt es in Home Assistant nicht' % (t, x))); continue
            fr = griff_gehoert(a, x, geraete, vergeben)
            if fr is not None:
                B.append((fr[0], g, '%s: %s' % (t, fr[1]))); continue
            d = x.split('.', 1)[0]
            if d not in (GRIFF_ZUSATZ_DOM if a == 'hausakku' and len(L) > (2 if g == 'netzladen' else 1) else dom.get((g, i), ())):   # GRIFF_REZEPT_V1, GRIFF_DAZU_V1: mehrere Setzungen je Griff
                B.append(('domain', g, '%s: %s passt nicht \u2013 hier geht nur %s' % (t, x, ' oder '.join(sorted({DOMAIN_TEXT.get(y, y) for y in dom.get((g, i), ())}))))); continue
            at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
            if z.get('state') in _TOT and d not in ('button', 'input_button') and not any(str(y.get('entity')).split('.', 1)[0] in ('select', 'input_select', 'switch', 'input_boolean') for y in L[:i]):   # SPAET_V1: erst mit der Betriebsart davor da
                B.append(('kein_wert', g, '%s: %s liefert gerade keinen Wert' % (t, x)))
            if 'plus' in S:
                p = S['plus']
                if not isinstance(p, (int, float)) or isinstance(p, bool) or p == 0:
                    B.append(('bereich_hart', g, '%s: um wie viel? Eine Zahl ungleich 0' % t))
                elif (g == 'anheben' and p < 0) or (g == 'sperren' and p > 0):
                    B.append(('bereich_hart', g, '%s: %s ist die falsche Richtung (anheben = mehr, sperren = weniger)' % (t, _zahl_text(p))))
                elif griff_luft(at, d, None, p) is not None:   # GRIFF_GRENZE_V1
                    B.append(('bereich_hart', g, '%s: %s ist kleiner als der kleinste Schritt von %s (%s)' % (t, _zahl_text(p), x, _zahl_text(griff_luft(at, d, None, p)))))
                elif abs(p) > 10:
                    B.append(('plus_gross', g, '%s: %s ist viel \u2013 \u00fcblich sind 2 bis 5' % (t, _zahl_text(p))))
                elif d in ('number', 'input_number') and at.get('unit_of_measurement') not in GRIFF_TEMP:
                    B.append(('plus_einheit', g, '%s: %s misst in %s, nicht als Temperatur \u2013 passt das Anheben um %s?' % (t, x, at.get('unit_of_measurement') or 'ohne Einheit', _zahl_text(p))))
                ohne_ = griff_ohne_soll(z, x)
                if ohne_:
                    B.append(('ohne_soll', g, '%s: %s' % (t, ohne_)))
                elif g in ('anheben', 'sperren') and griff_nimmt_ww(Z, x, geraete) and griff_regelart(Z, x, geraete) != 'room':
                    B.append(('nur_raum', g, '%s: %s stellt nur die Raumtemperatur. %s. %s' % (
                        t, x, {'curve': 'Deine W\u00e4rmepumpe heizt aber nach der Heizkurve, das bewirkt also nichts', 'flow': 'Deine W\u00e4rmepumpe heizt aber mit fester Vorlauftemperatur, das bewirkt also nichts'}.get(
                            griff_regelart(Z, x, geraete), 'Das wirkt nur, wenn die W\u00e4rmepumpe danach regelt; heizt sie nach der Heizkurve, \u00e4ndert sich nichts'),
                        'Dann \u201eausschalten\u201c w\u00e4hlen' if g == 'sperren' else 'Dann an der W\u00e4rmepumpe auf Raumtemperatur umstellen oder eine andere Einstellung w\u00e4hlen')))
                if g == 'sperren' and griff_programm(Z, x, geraete):   # EIGEN_MERK_V1
                    B.append(('programm', g, '%s: %s hat ein eigenes Zeitprogramm mit mehreren Temperaturen. Die App senkt immer nur die ab, die gerade gilt, und stellt jede erst zur\u00fcck, wenn sie wieder dran ist%s' % (
                        t, x, '. Einfacher und sicherer ist \u201eausschalten\u201c' if 'off' in (at.get('hvac_modes') or ()) else '')))
                if not any(b[0] == 'bereich_hart' and b[1] == g for b in B) and griff_luft(at, d, z.get('state'), p) is False:   # GRIFF_GRENZE_V1
                    B.append(('grenze', g, '%s: %s steht gerade am %s Wert, den das Ger\u00e4t zul\u00e4sst \u2013 %s geht dort nichts mehr. Hebt die App sie nicht gerade selbst an, den Wert dort etwas %s stellen oder eine andere Einstellung w\u00e4hlen' % (
                        (t, x) + (('h\u00f6chsten', 'nach oben', 'niedriger') if p > 0 else ('niedrigsten', 'nach unten', 'h\u00f6her')))))
                continue
            w = S.get('wert')
            if d in ('select', 'input_select'):
                O = at.get('options') if isinstance(at.get('options'), list) else []
                if w not in O:
                    B.append(('option', g, '%s: bitte eine Einstellung von %s w\u00e4hlen' % (t, x)))
            elif d in GRIFF_MODUS:   # GRIFF_AUS_V1
                if w not in (at.get(GRIFF_MODUS[d]) or ()):
                    B.append(('option', g, '%s: %s kennt die Betriebsart \u201e%s\u201c nicht' % (t, x, w)))
                elif w == 'off' and g == 'sperren' and griff_nimmt_ww(Z, x, geraete):   # GRIFF_NIMMT_WW_V1
                    B.append(('nimmt_ww', g, '%s: %s schaltet die ganze Anlage aus. Macht sie auch das Warmwasser, wird es in dieser Zeit nicht nachgeheizt' % (t, x)))
            elif d in ('button', 'input_button'):   # KNOPF_V1
                if w != 'press':
                    B.append(('option', g, '%s: %s ist ein Knopf' % (t, x)))
            elif d in ('switch', 'input_boolean'):
                if w not in ('on', 'off'):
                    B.append(('option', g, '%s: an oder aus?' % t))
            elif w == '$w':
                ei = S.get('einheit')
                if 'minus' in S and S['minus'] is not True:   # GRIFF_MINUS_V1
                    B.append(('angabe', g, '%s: l\u00e4dt %s den Akku mit Plus oder mit Minus?' % (t, x)))
                hi_ = ((Z.get(x) or {}).get('attributes') or {}).get('max')
                if g == 'netzladen' and S.get('wert') == '$w' and S.get('minus') is not True and isinstance(hi_, (int, float)) and not isinstance(hi_, bool) and hi_ <= 0:
                    B.append(('angabe', g, '%s: %s geht nur unter 0, also l\u00e4dt den Akku hier Minus, nicht Plus' % (t, x)))
                if ei not in (GRIFF_EINHEIT_WP if a == 'sg_ready' else GRIFF_EINHEIT_W):
                    B.append(('einheit', g, '%s: in welcher Einheit stellt %s die Leistung ein?' % (t, x)))
                elif ei == '%' and not (isinstance(S.get('nenn_w'), (int, float)) and 100 <= S['nenn_w'] <= 100000):
                    B.append(('angabe', g, '%s: %s stellt in %% \u2013 bitte %s in W angeben (100 bis 100000)' % (t, x, 'die Stromaufnahme der W\u00e4rmepumpe bei 100 %' if a == 'sg_ready' else 'die Nennleistung des Akkus')))
                elif ei == 'A' and not (isinstance(S.get('spannung_v'), (int, float)) and 12 <= S['spannung_v'] <= 1000):
                    B.append(('angabe', g, '%s: %s stellt in A \u2013 bitte die Spannung des Akkus in V angeben (12 bis 1000)' % (t, x)))
            else:
                lo, hi = at.get('min'), at.get('max')
                if isinstance(w, (int, float)) and not isinstance(w, bool) and ((isinstance(lo, (int, float)) and w < lo) or (isinstance(hi, (int, float)) and w > hi)):
                    B.append(('bereich_hart', g, '%s: %s l\u00e4sst nur %s bis %s zu, gebraucht wird %s' % (t, x, _zahl_text(lo), _zahl_text(hi), _zahl_text(w))))
    SP = [S for S in G.get('sperren') or [] if isinstance(S, dict) and isinstance(Z.get(S.get('entity')), dict)] if a == 'sg_ready' else []
    E_ = (geraete or {}).get('entities') if isinstance((geraete or {}).get('entities'), dict) else {}
    ger_ = lambda x: ((geraete or {}).get('geraete') or {}).get((E_.get(x) or {}).get('geraet'))
    naehe_ = griff_naehe(Z, a, geraete, bezug)
    if SP and griff_pflicht(a, 'sperren', ziele) and not any(b[0] in GRIFF_HART for b in B) and min(griff_sperrt(Z, S['entity'], S, naehe_(S['entity']), ger_(S['entity'])) for S in SP) > 1:   # GRIFF_SPERRT_V1
        B.append(('senkt_nur', 'sperren', '%s: %s h\u00e4lt die W\u00e4rmepumpe nicht an \u2013 sie kann weiterlaufen und Strom aus dem Netz nehmen. Besser ihr Ein/Aus-Schalter oder, falls es sie gibt, eine Betriebsart wie \u201eAus\u201c oder \u201eStandby\u201c oder das Raumthermostat, wenn es das gibt' % (
            T.get(('sperren', 0), 'Sperren'), ' und '.join(S['entity'] for S in SP))))
    for x in sorted(x_ for x_ in {S['entity'] for S in SP} if (strom or {}).get(x_) in ('nein', 'unklar')):   # FROST_STROM_V1
        B.append(('strom_weg', 'sperren', '%s: %s nimmt der W\u00e4rmepumpe %sden Strom. Dann arbeitet auch ihr Frostschutz nicht, und Wasser in den Leitungen kann einfrieren. Darum sperrt die App sie damit nie, wenn es drau\u00dfen '
                  'k\u00e4lter als 3 \u00b0C ist%s. Besser ist ihr Sperrkontakt (EVU oder SG Ready) oder ihre eigene Integration' % (
                      T.get(('sperren', 0), 'Sperren'), x, 'vielleicht ' if strom[x] == 'unklar' else '', '; bei solcher K\u00e4lte kann sie also Netzstrom nehmen' if griff_pflicht(a, 'sperren', ziele) else '')))
    for S in (G.get('leistung') or []) if a == 'sg_ready' else []:   # WP_LEISTUNG_V1: nie zwei Aufgaben an derselben Zahl (basis/wp_ha.py lehnt es ab)
        if S.get('entity') and any(S['entity'] == S_.get('entity') for g in ('anheben', 'sperren') for S_ in G.get(g) or []):
            B.append(('gleich', 'leistung', '%s: %s steht schon in einem anderen Feld \u2013 hier eine andere Einstellung w\u00e4hlen oder das Feld leer lassen' % (T.get(('leistung', 0), 'leistung'), S['entity'])))
    if a == 'hausakku':   # Zweitpruefer S5: dieselbe Einstellung zum Entladen und zum Laden -- einmal zeigen
        ent_ = {S.get('entity') for g in ('halten', 'entladen_grenze') for S in G.get(g) or [] if isinstance(S, dict)}
        lad_ = {S.get('entity') for g in ('nicht_laden', 'laden_grenze', 'netzladen') for S in G.get(g) or [] if isinstance(S, dict)}
        for x in sorted(x_ for x_ in ent_ & lad_ if x_):
            B.append(('doppelt', None, '%s steht beim Entladen und beim Laden \u2013 meist sind das zwei Einstellungen' % x))
    for g_, t_ in griff_widerspruch(Z, a, G, relais):   # GRIFF_EINDEUTIG_V1
        B.append(('gleich', g_, t_))
    nur_ = {S.get('entity') for S in G.get('sperren') or [] if isinstance(S, dict)} if a == 'sg_ready' else set()   # ein Ein/Aus-Schalter fuer beides: "an" ist der Normalbetrieb, das ist gewollt
    for g, F in griff_steht_schon(Z, a, G, heute).items():   # GRIFF_STEHT_V1
        if g == 'anheben' and nur_ and all(S['entity'] in nur_ for S in F):
            continue
        if not any(b[0] in GRIFF_HART and b[1] == g for b in B):
            wt = lambda S: ({'on': 'an', 'off': 'aus'}.get(S['wert'], S['wert']) if isinstance(S['wert'], str) else _zahl_text(S['wert']))
            i_ = next((n_ for n_, S in enumerate(G.get(g) or []) if S == F[0]), 0)
            x_ = F[0]['entity']; zu_ = g == 'sperren' and x_.split('.', 1)[0] in RELAIS_DOM and (relais or griff_sperr_wert(Z, x_, ger_(x_)) != 'off' or re.search(GRIFF_FREI_WORT, _griff_wort(Z, x_)) is not None)
            fr_, so_ = GRIFF_STEHT[a]['schalter' if zu_ else g]
            B.append(('steht_schon', g, '%s: %s. %s, passt das. %s' % (T.get((g, i_), T.get((g, 0), g)), ' und '.join('%s steht gerade schon auf \u201e%s\u201c' % (S['entity'], wt(S)) for S in F), fr_,
                                                                      so_ % ('einen anderen Wert' if any(isinstance(S['wert'], str) for S in F) else 'eine andere Einstellung'))))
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
    if BOERSE_EID in Z:   # BOERSE_APP_V1: zuletzt, und vorbelegt nur, wenn es keine andere Preisreihe gibt
        out.append({'entity': BOERSE_EID, 'form': 'app', 'frage': 'boerse' if out else None})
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
    if eid == BOERSE_EID:   # BOERSE_APP_V1
        return {'reihe': 'preis', 'quelle': eid}
    z = Z.get(eid)
    if not isinstance(z, dict):
        return None
    try:
        r = m.intervalle(z, _preis_jetzt()[1])
    except Exception:   # noqa: BLE001
        return None
    return {'reihe': 'preis', 'quelle': eid} if r.get('form') not in (None, 'tibber') else None


def preis_nur_jetzt(Z, eid):
    """PREIS_GLEICH_V1 (25.12.2026, Echtfall zweiter Standort), rein: zeigt die Entity einen Preis, aber keine Reihe in einer bekannten Form? Nur, wenn sie gerade lebt."""
    m, z = _preis_modul(), (Z or {}).get(eid)
    if not PREIS_WAHL or m is None or not isinstance(z, dict) or eid == BOERSE_EID or '.es_norm_' in str(eid) or str(z.get('state')).lower() in ('unknown', 'unavailable', 'none', ''):
        return False
    try:
        return m.intervalle(z, _preis_jetzt()[1]).get('form') is None
    except Exception:   # noqa: BLE001 -- dann sagt die Einheit oder die Zahl, was nicht passt
        return False


def preis_befund(Z, eid):
    """PREIS_WAHL_V1, fuer feld_befund: eine Preis-Entity mit Reihe -> [] (gut) oder [(art, eid, text)] aus der normierten Reihe (heute nicht gedeckt: kein_wert;
    Mittel unter NETTO_VERDACHT_CT: boerse, weich); None, wenn sie keine Reihe in anderer Form traegt (dann die alte Pruefung)."""
    if preis_form(Z, eid) is None:
        return None
    if eid == BOERSE_EID:   # BOERSE_APP_V1: Home Assistant kennt ihn nicht, die App holt ihn
        return []
    m = _preis_modul()
    j, tz = _preis_jetzt()
    n = m.aus_zustand(Z.get(eid), j, tz)
    if n.get('state') == 'unavailable':
        return [('kein_wert', eid, '%s: %s' % (eid, (n.get('attributes') or {}).get('grund') or 'keine Preise f\u00fcr heute'))]
    fr = None if BOERSE_FRAGE else m.gegenprobe(n)   # BOERSE_V1: danach kommt die eigene Frage (Endpreis oder nur Boerse, Aufschlag)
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
    return {z: w for z, w in Z.items() if z not in ZIEL_NUR_KONFIG and (z not in ZIEL_NUR_MIT or any(p in pl for p in ZIEL_NUR_MIT[z]) or (z, w) == ('optimierung', 'netz'))}   # 'netz' sperrt Geraete nach dem Preis, auch ohne PV: das wird gesagt


def heiz_wert(wahl):
    """HEIZ_WAHL_V1, rein: Haken (Liste der Schluessel aus HEIZ_OPTIONEN) -> (Wert am Knoten heizung, Zusatz-Antworten). Der Wert ist einer aus BAUM;
    Heizstab neben WP bringt den Puffer (puffer ja); neben WP oder Holz traegt der Haken selbst seinen Platz (heizstab_puffer). Unbekannte Schluessel zaehlen nie."""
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


def heizstab_puffer(antworten):
    """HEIZSTAB_PUFFER_V1 (EINRICHTUNG_V27, 22.12.2026, vier Haushalte: Scheitholz mit Puffer und 11-kW-Heizstab darin), rein: steckt laut Antworten ein
    Heizstab im Pufferspeicher, den der Plan rechnet (Verteiler: speicher = puffer)? Der Plan kennt EINEN Heizstab: ein zweiter im Warmwasser geht vor
    (HEIZ_ZWEI), und ohne Puffer gibt es keinen Ort dafuer (HEIZ_LUECKE)."""
    a = antworten_neu(antworten) or {}
    if 'heizstab' not in heiz_wahl(a) or a.get('warmwasser') == 'strom' or (a.get('warmwasser') in WW_SPEICHER_AN and a.get('heizstab') == 'ja'):
        return False
    return a.get('heizung') != 'wp' or a.get('puffer') == 'ja'


def heiz_aus_plaetzen(plaetze, im_puffer=False):
    """HEIZ_WAHL_V1 (Zweitpruefer 21.12.2026: Neu konfigurieren las WP + Puffer + Heizstab als 'nur Heizstab' -- die WP fiele still weg), rein:
    Plaetze eines gespeicherten Standorts -> Haken. WP und Holz an ihrem eigenen Platz; der Heizstab nur ohne beide (sonst kann er auch im
    Warmwasser stecken) oder mit im_puffer: der Standort nennt den Puffer als seinen Speicher (Kennwert speicher, HEIZSTAB_PUFFER_V1)."""
    P = set(plaetze or ())
    h = [k for k, p in HEIZ_FUND.items() if p in P]
    if {'heizstab', 'puffer'} <= P and (im_puffer or not h):
        h.append('heizstab')
    return [k for k, _t in HEIZ_OPTIONEN if k in h]


def dach_max(KAT):
    """DACH_FRAGE_V1, rein: wie viele Modulflaechen der Katalog kennt (0 = keine Frage)."""
    n = 0
    while all(kennwert_katalog(KAT, 'pv', 'dach%d_%s' % (n + 1, t)) for t in DACH_TEILE):
        n += 1
    return n


def dach_gefragt(KAT, antworten, wahl, Z=None):
    """DACH_FRAGE_V1, rein: fragt die Einrichtung die Modulflaechen? Nur mit PV und nur, wenn die Solar-Prognose in Home Assistant fehlt oder nicht reicht."""
    return 'pv' in baum(antworten)[0] and dach_max(KAT) > 0 and not prognose_reicht(Z, wahl)


def prognose_tage(Z, eid):
    """PROGNOSE_REICHT_V1 (Zweitpruefer 22.12.2026), rein: an wie vielen Tagen traegt die Prognose-Kurve dieser Entity Sonnenstrom (basis/pv_quelle liest die
    Attribute)? 0 = keine Kurve oder gerade nicht lesbar. Gezaehlt werden die Sonnenzeiten (dazwischen liegt eine Nacht): haengt weder an der Uhr noch an der Zeitzone.
    Mehrere Entities (eid Liste): nur die Tage, die sie zusammen ganz tragen -- zwei Daecher mit je einem Tag sind ein Tag (PROGNOSE_GANZ_V1)."""
    n = getattr(_A(), '_norm', None)
    m = n._reihe_modul('pv') if n is not None and hasattr(n, '_reihe_modul') else None
    if m is not None and isinstance(Z, dict) and (isinstance(eid, list) or isinstance(eid, str) and '.es_norm_' in eid):
        r = m.summe(Z, eid if isinstance(eid, list) else [eid], _preis_jetzt()[1])
        return _sonnenzeiten(t for t, w in (r.get('wh') or {}).items() if w > 0 and any(a <= t < b for a, b in r['deckung']))
    z = Z.get(eid) if isinstance(Z, dict) and isinstance(eid, str) else None
    if m is None or z is None:
        return 0
    return _sonnenzeiten(t for t, w in (m.kurve(z, _preis_jetzt()[1]).get('wh') or {}).items() if w > 0)


def prognose_reicht(Z, wahl):
    """PROGNOSE_REICHT_V1, rein: traegt die Wahl eine Solar-Prognose, mit der der Plan heute UND morgen Sonne sieht? Die Kurve geht im Plan vor den Summen: sie
    muss zwei Tage tragen. Ohne sie braucht es den Rest von heute und morgen. Ohne Zustaende (Z None) zaehlt die Wahl;
    Z True: sie kommt aus dem Energie-Dashboard von Home Assistant und steht deshalb in keiner Rolle (PROGNOSE_DASH_V1)."""
    if Z is True:
        return True
    w = wahl or {}
    k = w.get(DACH_PROGNOSE[0])
    if k in PROGNOSE_EIGEN:   # PROGNOSE_WAHL_V1: fuer ihre eigene braucht die App die Modulflaechen
        return k != PROGNOSE_APP
    if Z is None or (isinstance(k, str) and '.es_norm_' in k and k not in Z):
        return any(w.get(x) for x in DACH_PROGNOSE)
    if k:
        return prognose_tage(Z, k) >= 2
    return bool(w.get('pv.prognose_rest_kwh')) and any(w.get(x) for x in ('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh'))


def kurve_vorn(kand, Z):
    """PROGNOSE_REICHT_V1: Kandidaten der Kurve -> die mit den meisten Tagen lesbarer Stundenwerte zuerst; vorbelegt wird nur eine ueber mindestens zwei Tage. Eine
    einzelne Zahl ist keine Kurve, und eine nur fuer einen Tag (Open-Meteo: je Tag ein Sensor) verdeckte im Plan die Summen fuer heute und morgen. Rein."""
    L = [(min(prognose_tage(Z, c['entity']), 2), c) for c in kand]
    return [c if n == 2 else dict(c, vorbelegbar=False) for n, c in sorted(L, key=lambda x: -x[0])]


def baustein_offen(KAT, antworten, wahl, fehlt=()):
    """STELLER_BRAUCHT_V1 (22.12.2026, vier Haushalte: Uebernehmen lehnte ein Haus mit evcc ab, weil ein Wert der Wallbox fehlte), rein: je Stellweg mit Baustein, der laut
    Antworten selbst stellt, die Rollen seines Bausteins ohne Wert in wahl -> {stellweg: [rollen]}. Ohne sie stellt er nicht. Es zaehlt nicht, womit er auch ohne rechnet
    (Katalog baustein_ohne) oder was hier keinen Platz hat (pflicht_mit_platz: Werte des Hausakkus an der Wallbox nur mit Hausakku)."""
    K, KB, R = KAT['eintraege'], KAT.get('bausteine') or {}, {}
    antworten = antworten_neu(antworten) or {}
    pl = set(baum(antworten)[0]) - set(plaetze_weg(KAT, antworten, wahl, fehlt))
    for a, x in sorted((KAT.get('adapter') or {}).items()):
        if isinstance(x, dict) and x.get('baustein') in KB and x.get('platz') in pl and stellt_selbst(KAT, a, antworten.get('adapter.' + a)):
            L = [k for k in KB[x['baustein']].get('rollen') or [] if not (wahl or {}).get(k) and not K[k].get('baustein_ohne') and all(K[k].get(f_) is None or K[k][f_] in pl for f_ in ('platz', 'pflicht_mit_platz'))]
            if L:
                R[a] = L
    ev = next((R[a] for a in evcc_wege(KAT) if a in R), None)
    for a in sorted(KAT.get('adapter') or {}) if ev else ():   # evcc gilt an jedem anderen Stellweg nur, solange es an der Wallbox stellt (basis.anlage: "Steller evcc, aber Baustein auto aus"), ausser am Hausakku
        if a not in R and antworten.get('adapter.' + a) == 'evcc' and (KAT['adapter'][a] or {}).get('platz') != EVCC_ALLEIN_PLATZ:
            R[a] = ev
    return R


def baustein_offen_text(KAT, antworten, wahl, fehlt=(), heute=None):
    """STELLER_BRAUCHT_V1: je Stellweg aus baustein_offen ein Satz fuer den Abschluss. heute = {stellweg: steller} am laufenden Haus (Neu konfigurieren): stellt dort
    schon jemand, faellt es mit diesem Entwurf weg -- das steht vorn und sagt es so."""
    BO, ev, L = baustein_offen(KAT, antworten, wahl, fehlt), set(evcc_wege(KAT)), []
    for a, R in BO.items():
        n = ', '.join('\u201e%s\u201c' % anzeige(KAT, k) for k in R)
        an_ev = a not in ev and bool(ev & set(BO)) and (antworten_neu(antworten) or {}).get('adapter.' + a) == 'evcc'   # evcc stellt hier nur, solange es an der Wallbox stellt
        wo = '\u201eWer schaltet was\u201c' + (' \u2013 zuerst \u201e%s\u201c und \u00fcbernehmen, danach dies' % anzeige(KAT, sorted(ev & set(BO))[0]) if an_ev else '')
        war = (heute or {}).get(a) not in (None, 'niemand')
        folge = 'Das Auto fehlt dann auch im Plan' if a == 'auto' and not (wahl or {}).get('auto.w') else 'Die App plant damit, stellt aber nichts'   # AUTO_OHNE_PLAN_TEXT_V1: ohne Wert ist der Baustein auto aus; ohne Ladeleistung kennt der Plan dann kein Auto
        L.append((not war, '%s \u2013 %s: es fehlt %s. %s. Nachholen kannst du es unter %s.' % (
            STELLWEG_KURZ[a] + ' \u00fcber evcc' if a == 'sg_ready' and an_ev else anzeige(KAT, a), 'war eingerichtet und f\u00e4llt mit diesem Entwurf weg' if war else 'noch nicht', n, folge, wo)))
    return [x for _w, x in sorted(L, key=lambda y: y[0])]


def steller_weg_text(KAT, S, heute, gesagt=()):
    """STELLT_WEG_V1 (22.12.2026: die Wallbox fiel weg, und die Steuerung des Hausakkus \u00fcber evcc verschwand ohne ein Wort), rein: was die App heute stellt (heute =
    {stellweg: steller}) und im Entwurf S niemand mehr, obwohl es den Teil weiter gibt -> [Satz]. gesagt: Stellwege, \u00fcber die der Abschluss schon einen Satz hat."""
    KS, da = KAT.get('stellwege') or {}, {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict)}
    st = steller_im_entwurf(KAT, S)
    L = [STELLWEG_KURZ.get(a) or stellweg_anzeige(KAT, a) for a, w in sorted((heute or {}).items())
         if w not in (None, 'niemand') and isinstance(KS.get(a), dict) and KS[a].get('platz') in da and (w == 'eigen' and st.get(a) != 'eigen' if a == RAHMEN_SW else st.get(a, 'niemand') == 'niemand') and a not in gesagt]
    return ['Wird heute von der App gesteuert und mit diesem Entwurf nicht mehr: %s. Die App plant dort dann nur noch.' % ', '.join(L)] if L else []


def netzladen_text(S, antworten):
    """NETZLADEN_OHNE_GRIFF_V1 (Zweitpruefer 22.12.2026), rein: der Mensch will den Hausakku aus dem Netz laden, der Entwurf S hat aber nichts, womit -> [Satz], sonst []."""
    wer = (antworten or {}).get('adapter.hausakku')
    if (antworten or {}).get('frage.netzladen') != 'ja' or wer not in ('ha_profil', 'niemand') or (S.get('bausteine') or {}).get('netzladen') is not False \
            or not any(isinstance(d, dict) and d.get('platz') == 'hausakku' for d in S.get('dinge') or ()):
        return []
    if wer == 'niemand':   # NETZLADEN_NIEMAND_V1
        return ['Der Hausakku l\u00e4dt nicht aus dem Netz: Niemand steuert ihn. \u00c4ndern kannst du das unter \u201eWer schaltet was\u201c.']
    return ['Der Hausakku l\u00e4dt nicht aus dem Netz: Es fehlt die Einstellung, mit der die App das ausl\u00f6st. Nachholen kannst du es unter \u201eWer schaltet was\u201c.']


def netzladen_evcc_text(S, antworten):
    """EVCC_NETZLADEN_V1 (V164), rein: der Hausakku soll \u00fcber evcc aus dem Netz laden -> [Satz], sonst []. Ob der Akku es kann, meldet erst evcc; der Schalt-Test pr\u00fcft es."""
    if (antworten or {}).get('adapter.hausakku') != 'evcc' or (S.get('bausteine') or {}).get('netzladen') is not True or (S.get('stellwege') or {}).get('hausakku') != 'evcc':
        return []
    return ['Ob dein Akku \u00fcber evcc aus dem Netz laden kann, pr\u00fcft der Schalt-Test. Kann er es nicht, sch\u00fctzt die App ihn nur vor dem Entladen.']


def evcc_vorrang_wer(KAT, plaetze, wp=True):
    """EVCC_VORRANG_V1, rein: wem evcc beim Laden Vorrang geben kann -> Schluessel aus EVCC_VORRANG_WER, () = niemandem. Es geht um die Sonne, die das Auto nicht bekommen soll: ohne PV
    oder ohne Wallbox gibt es nichts zu verteilen. wp=False: die App schaltet die Waermepumpe nicht -- wann sie startet, weiss dann niemand."""
    x = (KAT.get('stellwege') or {}).get(RAHMEN_SW) if isinstance(KAT.get('stellwege'), dict) else None
    if not isinstance(x, dict) or 'eigen' not in (x.get('steller') or []) or not {'auto', 'pv'} <= set(plaetze):
        return ()
    return tuple(p for p in ('hausakku', 'waermepumpe') if p in plaetze and (wp or p != 'waermepumpe'))


def evcc_vorrang_text(KAT, S, antworten):
    """EVCC_VORRANG_V1, rein: der Mensch wollte den Vorrang, der Entwurf S kann ihn aber nur der Waermepumpe geben, und die schaltet die App nicht -> [Satz], sonst []."""
    pl = {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict)}
    if (antworten or {}).get(EVCC_VORRANG_ID) != 'ja' or (antworten or {}).get('adapter.auto') != 'evcc' or (S.get('stellwege') or {}).get(RAHMEN_SW) == 'eigen' or evcc_vorrang_wer(KAT, pl) != ('waermepumpe',):
        return []
    return ['Die W\u00e4rmepumpe bekommt beim Autoladen noch keinen Vorrang: Daf\u00fcr muss die App sie auch schalten. Das stellst du unter \u201eWer schaltet was\u201c ein.']


def wp_evcc_weg(KAT):
    """WP_EVCC_V1, rein: kann evcc nach dem Katalog die Waermepumpe allein stellen (Bedingung an die Ziele, Schalt-Test vorhanden)? -> {ziel: [Werte]} oder None."""
    x = (KAT.get('stellwege') or {}).get('sg_ready') if isinstance(KAT.get('stellwege'), dict) else None
    al = ((x or {}).get('allein') or {}).get('evcc') if isinstance(x, dict) else None
    return dict(al.get('ziel') or {}) if isinstance(al, dict) and 'evcc' in (x.get('steller') or []) and 'evcc' in (x.get('test') or []) else None


def wp_evcc_geht(KAT, ziele):
    """WP_EVCC_V1, rein: passt dieser Weg zu den Zielen? Ohne Netzstrom nicht: evcc kann die Waermepumpe nicht sperren."""
    W = wp_evcc_weg(KAT)
    return W is not None and all((ziele or {}).get(z, ((KAT.get('ziele') or {}).get(z) or {}).get('vorgabe')) in w for z, w in W.items())


def evcc_dazu(KAT, Z, fragen, antworten, antworten_ein, ziele, wahl, V):
    """EVCC_VORRANG_V1 + WP_EVCC_V1 (23.12.2026): arbeitet evcc hier an der Wallbox, bekommen zwei Fragen eine Antwort mehr: "Wer steuert die Wallbox?" den Vorrang fuer Hausakku und
    Waermepumpe, "Wie schaltet die App die Waermepumpe?" den Weg ueber evcc (was davon zu den Zielen passt, weiss der Dialog: wp_evcc_geht). Aendert fragen und antworten.
    Mit "niemand" an der Wallbox nimmt der Entwurf ihre Stellglieder nicht (stellweg_aus); damit die Frage danach dieselben Antworten hat, zaehlen hier die Funde aus V."""
    wahl = dict({k: V[k][0]['entity'] for k, e in KAT['eintraege'].items() if e.get('adapter') == 'auto' and V.get(k) and V[k][0].get('vorbelegbar', True)}, **wahl)
    F = {f['id']: f for f in fragen if f.get('art') == 'adapter'}
    fa, fw, ein = F.get('adapter.auto'), F.get('adapter.sg_ready'), antworten_ein or {}
    da = fa is not None and 'evcc' in fa['werte'] and bool(evcc_erkannt(KAT, Z, entwurf_bauen(KAT, dict(antworten, **{'adapter.auto': 'evcc'}), ziele, wahl, wie_gewaehlt=True)))
    wer = evcc_vorrang_wer(KAT, baum(antworten)[0]) if da else ()
    if wer:
        i = fa['werte'].index('evcc')
        fa['werte'] = fa['werte'][:i + 1] + [EVCC_VORRANG] + fa['werte'][i + 1:]
        fa['werte_text'] = fa['werte_text'][:i] + [EVCC_ALLEIN_TEXT, EVCC_VORRANG_TEXT % EVCC_VORRANG_WER[wer]] + fa['werte_text'][i + 1:]
        if antworten.get('adapter.auto') == 'evcc' and ein.get(EVCC_VORRANG_ID) in ('ja', 'nein'):
            antworten[EVCC_VORRANG_ID] = ein[EVCC_VORRANG_ID]
    mit = antworten.get('adapter.auto') == 'evcc' and 'auto' in baum(antworten)[0]   # basis.anlage: "Steller evcc, aber Baustein auto aus" -- ohne die Wallbox an evcc fuehrt es auch die Waermepumpe nicht
    if antworten.get('adapter.sg_ready') == 'evcc' and not mit:
        antworten['adapter.sg_ready'] = 'niemand'
    if fw is not None and wp_evcc_weg(KAT) is not None and (da or (mit and ein.get('adapter.sg_ready') == 'evcc')):
        fw['werte'], fw['werte_text'] = fw['werte'][:-1] + ['evcc'] + fw['werte'][-1:], fw['werte_text'][:-1] + [WP_EVCC_TEXT] + fw['werte_text'][-1:]


def dach_zahl(KAT, KW):
    """DACH_FRAGE_V1, rein: die Nummer der letzten Flaeche, zu der Kennwerte stehen (auch hinter einer Luecke) -- so viele Plaetze schreibt dach_kennwerte neu."""
    return max([i + 1 for i in range(dach_max(KAT)) if any((KW or {}).get('dach%d_%s' % (i + 1, t)) is not None for t in DACH_TEILE)] or [0])


def dach_lesen(KAT, KW):
    """DACH_FRAGE_V1, rein: Kennwerte des Platzes pv -> [{kwp, neigung_grad, richtung_grad[, name][, wr][, mess]}] der Flaechen, die es gibt."""
    L = [dict({t: (KW or {}).get('dach%d_%s' % (i + 1, t)) for t in DACH_TEILE}, **({'name': n} if n else {}), **({'wr': int(w)} if w else {}), **({'mess': m} if m else {})) for i, n, w, m in ((i, dach_name((KW or {}).get('dach%d_name' % (i + 1))), (KW or {}).get('dach%d_wr' % (i + 1)), ','.join(dach_mess((KW or {}).get('dach%d_mess' % (i + 1))))) for i in range(dach_max(KAT)))]
    return [d for d in L if d['kwp']]


def dach_name(w):
    """DACH_NAME_V1, rein: was im Feld steht -> der Name in einer Zeile, ohne Zeichen, die der Text einer Seite als Auszeichnung liest; '' = keiner."""
    return ' '.join(re.sub(r'[\x00-\x1f<>\[\]{}*`|\\]', ' ', w).split()) if isinstance(w, str) else ''


def dach_heisst(d, nr):
    """DACH_NAME_V1, rein: so heisst die Flaeche nr (ab 1) ueberall: ihr Name, sonst die Nummer."""
    return (d or {}).get('name') or 'Fl\u00e4che %d' % nr


def wr_lesen(KAT, KW):
    """PV_WR_V1, rein: Kennwerte des Platzes pv -> {nr: {name, kw, mess[, akku]}} der Wechselrichter, an denen eine Flaeche haengt (was davon fehlt, ist '' bzw. None).
    akku (HYBRID_PV_V1): 1 = im Messwert steckt der Hausakku, 2 = er zeigt nur die Module; fehlt = nicht angegeben."""
    KW = KW or {}
    N = sorted({d['wr'] for d in dach_lesen(KAT, KW) if d.get('wr')})
    return {n: {'name': dach_name(KW.get('wr%d_name' % n)), 'kw': KW.get('wr%d_kw' % n) or None, 'mess': KW.get('wr%d_mess' % n) or '', **({'akku': int(KW['wr%d_akku' % n])} if KW.get('wr%d_akku' % n) else {})} for n in N}


def wr_heisst(W, nr):
    """PV_WR_V1, rein: so heisst der Wechselrichter nr: Wechselrichter und sein Name, sonst die Nummer (gibt es nur den einen, ohne)."""
    n = (W.get(nr) or {}).get('name')
    return ('Wechselrichter ' + n if 'wechselrichter' not in n.lower() else n) if n else 'Wechselrichter' if set(W) <= {nr} else 'Wechselrichter %d' % nr


def wr_text(W, D, nr, ohne=None):
    """PV_WR_V1, rein: ein Wechselrichter in einer Zeile: seine Grenze und die Flaechen daran (ohne: die Flaeche, auf deren Seite es steht, ab 0)."""
    L = [dach_heisst(d, i + 1) for i, d in enumerate(D) if d.get('wr') == nr and i != ohne]
    k = (W.get(nr) or {}).get('kw')
    return ('H\u00f6chstens %s kW' % _zahl_text(k) if k else 'H\u00f6chstleistung nicht angegeben') + (', %s%s' % ('' if ohne is None else 'auch ', ' und '.join([', '.join(L[:-1]), L[-1]] if len(L) > 1 else L)) if L else '')


def wr_frei(W, KAT):
    """PV_WR_V1, rein: die Nummer fuer einen neuen Wechselrichter oder None (mehr kennt die App nicht)."""
    return next((n for n in range(1, dach_max(KAT) + 1) if n not in W), None)


def wr_kann(KAT):
    """PV_WR_V1, rein: kennt der Katalog Wechselrichter je Flaeche?"""
    return dach_max(KAT) > 0 and all(kennwert_katalog(KAT, 'pv', n) for n in ('dach1_wr', 'wr1_kw'))


def wr_genau(KAT, KW):
    """PV_WR_V1, rein: kennt jede Flaeche die Grenze ihres Wechselrichters? Dann gilt "alle zusammen" (pv_wr_kw) nicht mehr und wird nicht gefragt (basis/pv_ersatz.kappen)."""
    D, W = dach_lesen(KAT, KW), wr_lesen(KAT, KW)
    return bool(D) and all((W.get(d.get('wr')) or {}).get('kw') for d in D)


def wr_kennwerte(KAT, D, W):
    """PV_WR_V1, rein: die Wechselrichter, an denen eine Flaeche haengt -> {kennwert: Zahl oder Text}; nur, was angegeben ist."""
    da, K = {d.get('wr') for d in D}, {}
    for n, w in sorted((W or {}).items()):
        if n in da:
            K.update({'wr%d_%s' % (n, t): w[t] for t in ('name', 'kw', 'mess', 'akku') if w.get(t) and (t != 'akku' or w.get('mess'))})
    return K


def wr_mess_angebot(Z, G, wahl):
    """HYBRID_PV_V1, rein: alle Leistungssensoren als Auswahl fuer den Messwert eines Wechselrichters -> [Entity]: zuerst die Ausgaenge, die die App schon liest, dann wie fuer eine Flaeche."""
    w = (wahl or {}).get('pv.ac_w')
    return list(dict.fromkeys([e for e in (w if isinstance(w, list) else [w]) if e and e in (Z or {})] + dach_mess_angebot(Z or {}, G, wahl)))


def wr_leistung(KAT, Z, w, wahl, formen):
    """HYBRID_PV_V1, rein: was ein Wechselrichter w = {mess, akku} gerade zeigt -> {'aus': W am Messwert (mehrere zusammen), 'laden', 'entladen', 'module': W der Module oder None}, None ohne Wert.
    Steckt der Hausakku darin, rechnet norm.module_w ihn heraus (dieselbe Rechnung wie in der App). wahl, formen: Rollen und Normierung des Standorts."""
    L = [_wert_in_w(Z, e) for e in dach_mess(w.get('mess'))]
    if not L or None in L:
        return None
    A = [_wert_in_w({'x': norm_zustand(KAT, k, (formen or {})[k], Z)}, 'x') if isinstance((formen or {}).get(k), dict) else _wert_in_w(Z, (wahl or {}).get(k)) for k in ('akku.lade_w', 'akku.entlade_w')] if w.get('akku') == 1 else [None, None]
    return {'aus': sum(L), 'laden': A[0], 'entladen': A[1], 'module': _A()._norm.module_w(sum(L), *A) if w.get('akku') == 1 else sum(L) if w.get('akku') == 2 else None}


def akku_fehlt(KAT, Z, mess, wahl, formen):
    """AKKU_PRUEF_V1, rein: der Hausakku gibt gerade kraeftig ab, und an diesem Messwert kommt nichts davon an -> W, die er abgibt, sonst None. Dieselben Grenzen wie in der App
    (basis/pv_schnee.akku_pruefen); ein Augenblick, darum fragt die Seite damit nur nach."""
    j = wr_leistung(KAT, Z, {'mess': mess, 'akku': 1}, wahl, formen) or {}
    e, l = j.get('entladen'), j.get('laden')
    grob = any((z := Z.get(x) or {}).get('attributes', {}).get('unit_of_measurement') == 'kW' and '.' not in str(z.get('state')) for x in dach_mess(mess))   # nur ganze kW
    return e if e is not None and l is not None and e >= (1500.0 if grob else 150.0) and l <= 50.0 and abs(j['aus']) < 0.1 * e else None


def annahme_statt_leer(KW, weg, angenommen=(), puffer=True):
    """FELD_LEER_V1 (26.12.2026, Zweitpruefer: geleert plante der Verteiler den 500-Liter-Speicher mit dem des Referenzstandorts), rein: Kennwerte KW und die geleerten Angaben
    weg = {(platz, kennwert)} -> {(platz, kennwert): Zahl}: womit die App dort rechnet, wie die Einrichtung ohne Angabe. Alles andere hat im Plan seine eigene Vorgabe.
    angenommen = {'platz.kennwert'}: was schon nur angenommen ist, traegt keine andere Annahme. puffer: False = der Plan kennt die Groesse des Speichers hier auch ohne Angabe."""
    if {('hausakku', 'lade_kw'), ('hausakku', 'entlade_kw')} & set(weg) and ((KW or {}).get('hausakku') or {}).get('kap_kwh') is not None:
        weg = set(weg) | {('hausakku', n) for n in ('lade_kw', 'entlade_kw') if 'hausakku.' + n in angenommen}
    R = {}
    for p in ('puffer', 'hausakku') if puffer else ('hausakku',):
        rest = {n: w for n, w in ((KW or {}).get(p) or {}).items() if (p, n) not in weg}
        neu = hb_annahmen({'dinge': [{'platz': p, 'kennwerte': rest}]})['dinge'][0]['kennwerte']
        R.update({(p, n): neu[n] for n in ('volumen_l', 'lade_kw', 'entlade_kw') if (p, n) in weg and neu.get(n) is not None})
    if ('puffer', 'zapf_kwh_tag') in weg:   # dieser Wert sagt zugleich, dass das Duschwasser aus dem Pufferspeicher kommt
        R[('puffer', 'zapf_kwh_tag')] = getattr(hausbild(), 'ZAPF', 6.0)
    vb = [('netz', 'grundlast_w'), ('netz', 'jahresverbrauch_kwh')]
    if set(vb) & set(weg) and not any(((KW or {}).get('netz') or {}).get(n) is not None and (p, n) not in weg for p, n in vb):   # VERBRAUCH_VORERST_V1: ohne Zahl kein Plan, bis genug gemessen ist
        R[('netz', 'jahresverbrauch_kwh')] = ANGABEN_ANNAHME[('netz', 'jahresverbrauch_kwh')]
    return R


def pv_reste(KW, neu):
    """PV_WR_V1, rein: was in KW steht und in den Kennwerten neu fehlt -> {kennwert: '' oder 0}: Namen, Messwerte (PV_SCHNEE_V1: auch je Flaeche) und Wechselrichter entfernter oder geaenderter Flaechen."""
    R = {n: '' for n in dach_namen_weg(KW, neu)}
    for k, w in sorted((KW or {}).items()):
        m = re.match(r'(?:dach\d+_(wr|mess)|wr\d+_(name|kw|mess|akku))\Z', str(k))
        if m and w and not neu.get(k):
            R[k] = 0 if m[1] == 'wr' or m[2] in ('kw', 'akku') else ''
    return R


def dach_mess(w):
    """PV_SCHNEE_V1, rein: die Messwerte einer Flaeche: Text mit Komma oder Liste -> [Entity] ohne Doppelte."""
    return list(dict.fromkeys(e.strip() for e in (w if isinstance(w, list) else str(w or '').split(',')) if isinstance(e, str) and e.strip()))


def dach_mess_fehler(Z, L):
    """PV_SCHNEE_V1, rein: taugt die Auswahl als Messwert einer Flaeche? -> 'dach_mess' (kein Leistungswert in W oder kW), 'dach_mess_viel' oder None. Was gerade keinen Zustand hat, geht (nachts)."""
    ein = lambda e: ((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement')
    return 'dach_mess' if any(not re.match(r'sensor\.[a-z0-9_]+\Z', e) or ein(e) not in (None, 'W', 'kW') for e in L) else 'dach_mess_viel' if len(','.join(L)) > 255 else None


def dach_mess_angebot(Z, G, wahl):
    """PV_SCHNEE_V1, rein: alle Leistungssensoren als Auswahl fuer den Messwert einer Flaeche -> [Entity]; zuerst, was an den Geraeten der PV haengt und nach einem Eingang der Module klingt, dann
    die Wechselrichter, die die App schon liest, dann der Rest ihrer Geraete, dann alles andere. Der Name ordnet nur, gewaehlt wird immer von Hand."""
    pv = [e for w in ((wahl or {}).get('pv.ac_w'), (wahl or {}).get('pv.w')) for e in (w if isinstance(w, list) else [w]) if isinstance(e, str)]
    ger = lambda e: (((G or {}).get('entities') or {}).get(e) or {}).get('geraet')
    P = {ger(e) for e in pv} - {None}

    def rang(e):
        t = (e + ' ' + str((Z[e].get('attributes') or {}).get('friendly_name') or '')).lower()
        n = re.search(r'mppt|string|(?:^|[^a-z])dc(?:[^a-z]|$)|solar[ _]?\d|pv[ _]?\d', t) is not None and not re.search(r'batter|akku|speicher', t)
        return 0 if n and ger(e) in P else 1 if n else 2 if e in pv else 3 if ger(e) in P else 4
    L = [e for e, z in Z.items() if e.startswith('sensor.') and not e.startswith(('sensor.es_', 'sensor.energiesteuerung_')) and ((z or {}).get('attributes') or {}).get('unit_of_measurement') in ('W', 'kW')]
    return sorted(L, key=lambda e: (rang(e), e))


def schnee_flaechen(sicht, KW, KAT):
    """PV_SCHNEE_V1, rein: was die App zum Schnee je Modulflaeche weiss (GET standort, pv_schnee) -> {Index der Flaeche in dach_lesen (ab 0): Satz}; nur Flaechen unter Schnee und solche, die sie
    in den letzten zwei Tagen am Messwert als frei erkannt hat. Kaputtes sagt nichts."""
    import datetime as dt_
    T = {}
    try:
        N = [i + 1 for i in range(dach_max(KAT)) if (KW or {}).get('dach%d_kwp' % (i + 1))]   # dach_lesen laesst entfernte aus
        um = dt_.datetime.fromisoformat(sicht['stand'])
        wt = lambda t: 'heute' if t.date() == um.date() else 'morgen' if t.date() == um.date() + dt_.timedelta(days=1) else 'am ' + ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag')[t.weekday()]
        for f in sicht['flaechen']:
            i = N.index(f['nr'])
            if f['zustand'] == 'bedeckt':
                t = dt_.datetime.fromisoformat(f['frei_ab']) if f.get('frei_ab') else None
                T[i] = 'Unter Schnee%s, %s.' % (' (gemessen)' if f['woher'] == 'gemessen' else '', 'voraussichtlich frei %s gegen %d Uhr' % (wt(t), t.hour) if t is not None and t - um < dt_.timedelta(days=5) else 'in den n\u00e4chsten Tagen taut er wohl nicht')
            elif f['woher'] == 'gemessen' and f.get('seit') and um - dt_.datetime.fromisoformat(f['seit']) < dt_.timedelta(days=2):
                T[i] = 'Wieder frei von Schnee, sie liefert wieder.'
    except (TypeError, KeyError, ValueError, AttributeError):
        return {}
    return T


def dach_zeilen(D, W=None):
    """DACH_NAME_V1, rein: die Flaechen als Liste, eine Zeile je Flaeche; W (PV_WR_V1): dazu ihr Wechselrichter."""
    return ['- %s: %s%s' % (dach_heisst(d, i + 1), dach_text(d), ', ' + wr_heisst(W, d['wr']) if d.get('wr') and W else '') for i, d in enumerate(D)]


def dach_namen_weg(KW, neu):
    """DACH_NAME_V1, rein: die Namen in KW, die es in den Kennwerten neu nicht mehr gibt (geleert oder die Flaeche entfernt)."""
    return sorted(k for k, w in (KW or {}).items() if re.match(r'dach\d+_name\Z', str(k)) and w and not neu.get(k))


def dach_befund(KAT, d):
    """DACH_FRAGE_V1, rein: eine eingegebene Flaeche -> {teil: art}: leer (alles leer, haengt am kwp), fehlt, bereich, viel (weich). Leer = passt."""
    if all(d.get(t) is None for t in DACH_TEILE):
        return {'kwp': 'leer'}
    B = {t: 'fehlt' if d.get(t) is None else 'bereich' for t in DACH_TEILE if d.get(t) is None or angabe_fehler(KAT, 'pv', 'dach1_' + t, d[t]) or (t == 'kwp' and d[t] <= 0)}
    if d.get('neigung_grad') == 0 and B.get('richtung_grad') == 'fehlt':
        del B['richtung_grad']   # flach: die Richtung aendert nichts (dach_kennwerte schreibt Sued)
    return B or ({'kwp': 'viel'} if d['kwp'] > DACH_VIEL_KWP else {})


def dach_kennwerte(KAT, D, alt=0):
    """DACH_FRAGE_V1, rein: Flaechen -> {kennwert: Zahl (dach<n>_name: Text, nur wo es einen gibt)} am Platz pv; alt = so viele waren es vorher (die ueberzaehligen bekommen kwp 0 = gibt es nicht mehr)."""
    W = {}
    for i, d in enumerate(D[:dach_max(KAT)]):
        r = d.get('richtung_grad')
        W.update({'dach%d_kwp' % (i + 1): d['kwp'], 'dach%d_neigung_grad' % (i + 1): d['neigung_grad'], 'dach%d_richtung_grad' % (i + 1): 180 if r is None else r})
        if d.get('name'):
            W['dach%d_name' % (i + 1)] = d['name']
        if d.get('wr'):   # PV_WR_V1
            W['dach%d_wr' % (i + 1)] = d['wr']
        if d.get('mess'):   # PV_SCHNEE_V1
            W['dach%d_mess' % (i + 1)] = d['mess']
    W.update({'dach%d_kwp' % (i + 1): 0 for i in range(len(D), min(alt, dach_max(KAT)))})
    return W


def dach_text(d):
    """DACH_FRAGE_V1, rein: eine Flaeche in einer Zeile (Klartext)."""
    r = next((t for g, t in DACH_RICHTUNG if g == d.get('richtung_grad')), None)
    return '%s kWp, %s' % (_zahl_text(d['kwp']), 'flach' if d.get('neigung_grad') == 0 else '%s Grad geneigt, %s' % (_zahl_text(d['neigung_grad']), r or 'Richtung %s Grad' % _zahl_text(d['richtung_grad'])))


def preis_lage(Z, eid):
    """BOERSE_V1 (EINRICHTUNG_V27, 22.12.2026), rein: Mittel, kleinster und groesster Preis der Reihe einer Preis-Entity in ct/kWh, wie sie ihn liefert ->
    {mittel, von, bis}; None ohne Reihe in fremder Form (Tibber-Form und fester Preis fragen nichts). Haengt nicht an der Uhr."""
    if preis_form(Z, eid) is None:
        return None
    if eid == BOERSE_EID:   # BOERSE_APP_V1: immer der B\u00f6rsenpreis; ohne Antwort der App ohne Zahlen
        return dict((((Z.get(eid) or {}).get('attributes') or {}).get('heute')) or {'mittel': None, 'von': None, 'bis': None}, app=True)
    if str((Z[eid].get('attributes') or {}).get('quelle')).startswith('tibber.'):   # PREIS_GLEICH_V1: Tibber nennt immer den Endpreis
        return None
    m = _preis_modul()
    try:
        q = m.intervalle(Z[eid], _preis_jetzt()[1])
        W = [(e - a, m._umrechnen(w, q['einheit'], m.ZIEL)) for a, e, w in q['iv']]
        d = sum(x for x, _w in W)
        return {'mittel': sum(x * w for x, w in W) / d, 'von': min(w for _x, w in W), 'bis': max(w for _x, w in W)}
    except Exception:   # noqa: BLE001 -- nicht umrechenbar: das Feld selbst sagt es schon (preis_befund)
        return None


def preis_art_vor(lage, form=None):
    """BOERSE_V1, rein: was die Frage vorwaehlt -- der Aufschlag von frueher sagt Boerse, unter NETTO_VERDACHT_CT ist es sicher der Boersenpreis; eine Reihe, die
    heute schon ohne Aufschlag gilt (form) und ab PREIS_ENDE_AB_CT liegt, bleibt der Endpreis. Sonst None = der Mensch waehlt."""
    if (form or {}).get('aufschlag_ct_kwh') is not None or (lage or {}).get('app'):
        return 'boerse'
    mi = (lage or {}).get('mittel')
    return None if mi is None else 'boerse' if mi < getattr(_preis_modul(), 'NETTO_VERDACHT_CT', 10.0) else 'ende' if form and mi >= PREIS_ENDE_AB_CT else None


def mwst_vor(land, tz=None):
    """PREIS_OFFEN_V1, rein: die Mehrwertsteuer, die vorgewaehlt dasteht -- nur, wo sie sicher ist (Land in Home Assistant, ohne Land seine Zeitzone); sonst None."""
    return MWST_VORGABE if land == 'DE' or (land is None and str(tz) == 'Europe/Berlin') else None


def preis_teile(form, vor=None):
    """BOERSE_V1, rein: Form der Normierung -> (Aufschlag mit Mehrwertsteuer oder None, Mehrwertsteuer in Prozent), wie der Mensch sie eingibt; vor = die
    Mehrwertsteuer ohne eine von frueher (mwst_vor)."""
    a, m = (form or {}).get('aufschlag_ct_kwh'), (form or {}).get('mwst_pct')
    m = (vor if a is None else 0) if m is None else m
    return None if a is None else round(a * (1 + m / 100.0), 2), m


def preis_zusatz(aufschlag, mwst):
    """BOERSE_V1, rein: die Eingabe (Aufschlag mit Mehrwertsteuer, wie er auf der Rechnung steht) -> der Zusatz der Form: preis_quelle rechnet
    (Boerse + aufschlag_ct_kwh) x (1 + mwst_pct/100), dort steht der Aufschlag also ohne Mehrwertsteuer."""
    return {} if aufschlag is None else {'aufschlag_ct_kwh': round(aufschlag / (1 + mwst / 100.0), 4), 'mwst_pct': mwst}


def preis_ergebnis(lage, zusatz):
    """BOERSE_V1, rein: der Preis im Mittel, den die App damit rechnet (ct/kWh)."""
    if lage['mittel'] is None:
        return None
    f = _preis_modul().brutto_regel(zusatz)[0]
    return lage['mittel'] if f is None else f(lage['mittel'])


def preis_eingabe(lage, art, aufschlag, mwst):
    """BOERSE_V1, rein: die Eingabe pruefen -> {feld: art}: art 'ende_aufschlag', aufschlag 'leer' (weich) | 'euro' (weich) | 'bereich', mwst 'bereich' | 'mwst_leer', art 'komisch' (weich,
    das Ergebnis liegt im Mittel ausserhalb PREIS_GLAUBHAFT_CT). Leer = passt."""
    if art == 'ende':
        if aufschlag is not None:
            return {'aufschlag': 'ende_aufschlag'}
        mi = lage['mittel']
    else:
        B = {k: 'bereich' for k, w, b in (('aufschlag', aufschlag, (0, 80)), ('mwst', mwst, (0, 30))) if w is not None and not b[0] <= w <= b[1]}
        if B:
            return B
        if aufschlag is None:
            return {'aufschlag': 'leer'}
        if mwst is None:
            return {'mwst': 'mwst_leer'}
        if 0 < aufschlag < 1:   # EURO_CENT_V1
            return {'aufschlag': 'euro'}
        mi = preis_ergebnis(lage, preis_zusatz(aufschlag, mwst))
        if lage.get('app'):
            return {'aufschlag': 'komisch'} if mi is not None and not PREIS_GLAUBHAFT_CT[0] <= mi <= PREIS_GLAUBHAFT_CT[1] else {}
    return {} if PREIS_GLAUBHAFT_CT[0] <= mi <= PREIS_GLAUBHAFT_CT[1] else {'art': 'komisch'}


def preis_zusatz_eintragen(KAT, S, eid, zusatz):
    """BOERSE_V1: Entwurf S -> Entwurf, dessen Form der Preis-Reihe den Zusatz traegt, wenn sie von eid kommt; sonst S. Rein; S bleibt unveraendert."""
    f = (S.get('normierung') or {}).get(PREIS_ROLLE)
    if not zusatz or not isinstance(f, dict) or f.get('reihe') != 'preis' or f.get('quelle') != eid:
        return S
    n = dict(f, **zusatz)
    return S if _A()._norm.pruefe_form(PREIS_ROLLE, n, KAT['eintraege'][PREIS_ROLLE]) else dict(S, normierung=dict(S['normierung'], **{PREIS_ROLLE: n}))


def preis_text(lage, art, zusatz):
    """BOERSE_V1, rein: eine Zeile fuer den Abschluss, None beim Endpreis."""
    if art != 'boerse':
        return None
    a, m = preis_teile(zusatz)
    if a is None:
        return PREIS_LUECKE
    e = preis_ergebnis(lage, zusatz)
    return 'Strompreis: %s%s plus %s ct je kWh%s.' % (
        BOERSE_NAME if lage.get('app') else 'B\u00f6rsenpreis', ' mit %s Prozent Mehrwertsteuer' % _zahl_text(m) if m else '', _zahl_text(a),
        '' if e is None else ', zusammen gerade im Mittel %s ct' % _zahl_text(round(e, 1)))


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


def schalt_teile(KAT, plaetze=None, Z=None, heute=None):
    """SCHALT_TEILE_V1 (EINRICHTUNG_V27, 22.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren), rein: die Fragen der Stufe 2, wer was schaltet,
    als einzeln waehlbare Punkte -> [{'id': 'sw.<name>', 'text', 'fragen': (Frage-ids), 'adapter': Stellweg | None, 'plaetze': set}]; mit plaetze nur, was es dort gibt, mit Z (die Zustaende) nur, was dort jemand stellen kann (EIGEN_HIER_V1).
    Neu konfigurieren fragt dann nur diese Fragen und die Werte dieses Stellwegs. Was heute jemand stellt (heute {Stellweg: Steller}), steht immer da -- auch wenn evcc
    gerade fehlt, laesst es sich abschalten; ob der Akku aus dem Netz laedt, fragt nur, wo ihn jemand stellen kann."""
    AD, L = KAT.get('adapter') or {}, []
    geht = lambda a: weg_hier(KAT, Z, a) or (heute or {}).get(a) not in (None, 'niemand')
    platz = lambda a: (AD.get(a) or {}).get('platz')
    for a, x in sorted(AD.items()):
        if isinstance(x, dict) and x.get('baustein') is not None and geht(a):
            L.append(('sw.' + a, SCHALT_NAMEN.get(a) or anzeige(KAT, a), ('adapter.' + a,), a, {x.get('platz')}))
    if 'sg_ready' in griff_wege(KAT):
        L.append(('sw.sg_ready', SCHALT_NAMEN['sg_ready'], ('adapter.sg_ready',), 'sg_ready', {GRIFF_PLATZ['sg_ready']}))
    if HK_FRAGE:
        L += [('sw.' + a_, SCHALT_NAMEN.get(a_) or t_, (fid_,), a_, {platz(a_)}) for a_, fid_, _kn, t_ in HK_FRAGEN if a_ in AD]
    L += [('sw.' + fa_, SCHALT_NAMEN.get(fa_) or t_, (fid_,), None, {kp_}) for fa_, fid_, kp_, t_, _h in FAEHIG_FRAGEN if fa_ != 'netzladen' or geht('hausakku')]
    zw = [a for a in ZWEITER_STELLGLIEDER if a in AD and geht(a)]
    if zw:
        L.append(('sw.zweiter', SCHALT_NAMEN['zweiter'], tuple(ZWEITER_FRAGE + a for a in zw), None, {platz(a) for a in zw}))
    return [{'id': i, 'text': t, 'fragen': f, 'adapter': a, 'plaetze': p} for i, t, f, a, p in L if plaetze is None or p & set(plaetze)]


def konfig_weg(KAT, f):
    """KONFIG_VOLL_V1 (Nutzer 21.12.2026: alles, was die Ersteinrichtung fragt, ist danach unter Konfigurieren findbar), rein: eine Frage der Einrichtung ->
    der Schritt unter Konfigurieren, der sie aendert, oder None. Baum: Teil hinzufuegen oder aendern (der Knoten oder eines seiner Kinder);
    Messwert: Sensor austauschen; Angabe: Angaben zum Haus; Ziel: Ziele; wer was schaltet: Wer schaltet was (SCHALT_TEILE_V1)."""
    teile = {k for k, _t in teil_auswahl(KAT)}
    art, st = f.get('art'), f.get('stufe')
    if st == 'baum' and hausbild() is not None:   # HAUSBILD_V1: jede Frage steht in einer Gruppe von HB_TEILE
        fr = {x for _i, _t, L, _p in HB_TEILE for x in L}
        return 'anlage_teil' if f.get('knoten') in {b[0] for b in BAUM} | fr else None
    if st == 'baum':
        kinder = {k for k, el, _t, _a in BAUM if el is not None and el[0] == f.get('knoten')}
        return 'anlage_teil' if f.get('knoten') in teile or (kinder & teile) else None
    if st == 'ziele':
        return 'ziele' if str(f.get('id') or '').split('.', 1)[-1] in KONFIG_ZIELE else None
    if art in ('rolle', 'liste'):
        e = (KAT.get('eintraege') or {}).get(f.get('rolle'))
        if PROGNOSE_WAHL and f.get('rolle') in DACH_PROGNOSE:   # PROGNOSE_WAHL_V1: die Quelle wechselt als Ganzes
            return 'anlage_prognose'
        return 'anlage_wert' if isinstance(e, dict) and e.get('gruppe') == 'rolle' and e.get('platz') else None
    if art == 'verbraucher':
        return 'anlage_teil' if GERAETE_KNOTEN in teile else None
    if art == 'dach':   # DACH_FRAGE_V1
        return 'anlage_prognose' if PROGNOSE_WAHL else 'anlage_dach'
    if art == 'preis':   # BOERSE_V1: nach dem Sensor der Preis-Rolle
        return 'anlage_wert'
    if art == 'angabe':
        return 'anlage_angaben' if (f.get('platz'), f.get('kennwert')) in {(a[0], a[1]) for a in ANGABEN} else None
    if art in ('adapter', 'frage'):   # SCHALT_TEILE_V1: jede Frage, wer was schaltet, hat ihren eigenen Punkt
        return 'anlage_schalten' if any(f.get('id') in x['fragen'] for x in schalt_teile(KAT)) else None
    return None


def konfig_abgleich(KAT, E=None):
    """KONFIG_VOLL_V1, rein: -> [Befund] je Frage ohne Weg unter Konfigurieren. Ohne E alle Fragen, die die Einrichtung stellen kann (Baum, Rollen des
    Katalogs mit Platz, ANGABEN, Ziele des Katalogs, Steller je Stellglied, FAEHIG_FRAGEN); mit E die Fragen dieses Standorts."""
    if E is not None:
        F = list(E.get('fragen') or [])
    else:
        F = [{'id': 'baum.' + k, 'stufe': 'baum', 'knoten': k} for k, _e, _t, _a in BAUM]
        F += [{'id': HB_VOR + f_[0], 'stufe': 'baum', 'knoten': f_[0]} for f_ in (hausbild().FRAGEN if hausbild() is not None else ()) if f_[0] not in hausbild().OHNE_RUNDE]   # HAUSBILD_V1
        F += [{'id': 'rolle.' + k, 'stufe': 'werte', 'art': 'rolle', 'rolle': k} for k, e in sorted((KAT.get('eintraege') or {}).items()) if isinstance(e, dict) and e.get('gruppe') == 'rolle' and not e.get('entfaellt')]
        F += [{'id': 'angabe.%s.%s' % (a[0], a[1]), 'stufe': 'werte', 'art': 'angabe', 'platz': a[0], 'kennwert': a[1]} for a in ANGABEN]
        F += [{'id': 'dach', 'stufe': 'werte', 'art': 'dach'}, {'id': 'preis', 'stufe': 'werte', 'art': 'preis'}]
        F += [{'id': 'ziel.' + z, 'stufe': 'ziele', 'art': 'wahl'} for z in sorted(KAT.get('ziele') or {})]
        F += [{'id': 'adapter.' + a, 'stufe': 'steuerung', 'art': 'adapter'} for a, x in sorted((KAT.get('adapter') or {}).items()) if isinstance(x, dict) and x.get('baustein') is not None or a == 'sg_ready']
        F += [{'id': i, 'stufe': 'steuerung', 'art': 'frage'} for i in [q[1] for q in FAEHIG_FRAGEN] + [q[1] for q in HK_FRAGEN] + [ZWEITER_FRAGE + a for a in ZWEITER_STELLGLIEDER]]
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


def plaetze_weg(KAT, antworten, wahl, fehlt):
    """HEIZSTAB_PUFFER_V1 (Zweitpruefer 22.12.2026), rein: platz_ohne und dazu der Heizstab, der laut Antworten im Puffer steckt, wenn der Puffer faellt -- allein
    hiesse er "im Warmwasser", und genau das hat der Mensch verneint."""
    R = platz_ohne(KAT, wahl, fehlt)
    if hb_da(antworten):   # HAUSBILD_V1: was daran haengt, faellt mit
        o = hb_ohne(KAT, antworten, wahl, fehlt)
        weg = set(hb_standort(antworten)[2]['plaetze']) - set(hb_standort(antworten, tuple(o))[2]['plaetze']) if o else ()
        return dict({p: o.get('puffer') or sorted(o.values())[0] for p in sorted(weg)}, **R)
    if 'puffer' in R and heizstab_puffer(antworten) and 'puffer' in baum(antworten)[0]:
        R['heizstab'] = R['puffer']
    return R


def _plaetze_weg_hb(KAT, antworten, wahl, fehlt):
    """HAUSBILD_V1, rein: -> (die Plaetze ohne Messwert, die Namen der Kaesten, die nur deswegen aus dem Plan fallen)."""
    o = hb_ohne(KAT, antworten, wahl, fehlt)
    vor = {x['id'] for x in hb_standort(antworten)[2]['nur_gezeigt']}
    return o, [x['name'] for x in hb_standort(antworten, tuple(o))[2]['nur_gezeigt'] if x['id'] not in vor and x['id'] not in set(o) | {'haus', 'nebengebaeude'}] if o else []


def plaetze_weg_namen(KAT, antworten, wahl, fehlt):
    """KURZ_EHRLICH_V1 (22.12.2026), rein: -> [Name] fuer die kurze Zeile des Abschlusses: der Hausakku oder Pufferspeicher, den ohne Messwert niemand plant, und was mit ihm
    wegfaellt. Ein Teil, der nichts mitnimmt und den die App ohnehin nur zeigt, steht in den Einzelheiten."""
    if not hb_da(antworten):
        return []
    o, W = _plaetze_weg_hb(KAT, antworten, wahl, fehlt)
    return [str((KAT['plaetze'].get(p) or {}).get('text') or p) for p in sorted(o) if W or p in ('hausakku', 'puffer')] + W


def plaetze_weg_text(KAT, antworten, wahl, fehlt):
    """HEIZSTAB_PUFFER_V1, WW_AUS_PUFFER_V1, rein: was mit einem Puffer ohne jeden Fuehler sonst noch aus dem Plan faellt -> [Satz] fuer den Abschluss."""
    if hb_da(antworten):   # HAUSBILD_V1: die Kaesten, die nur wegen des fehlenden Messwerts aus dem Plan fallen
        o, W = _plaetze_weg_hb(KAT, antworten, wahl, fehlt)
        return ['Ohne einen Messwert davon plant die App %s nicht \u2013 und damit auch nicht: %s.' % (' und '.join('\u201e%s\u201c' % str((KAT['plaetze'].get(p) or {}).get('text') or p) for p in sorted(o)), ', '.join(W))] if W else []
    R, a = plaetze_weg(KAT, antworten, wahl, fehlt), antworten_neu(antworten) or {}
    if 'puffer' not in R or 'puffer' not in baum(antworten)[0]:
        return []
    W = (['der Heizstab im Pufferspeicher'] if 'heizstab' in R else []) + (['das Warmwasser aus dem Pufferspeicher'] if a.get('warmwasser') in ('kombi', 'puffer') else [])
    return ['Ohne einen F\u00fchler am Puffer plant die App ihn nicht \u2013 und damit auch nicht: %s.' % ', '.join(W)] if W else []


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


def wp_weg_vor(KAT, Z, V, geraete=None):
    """FEHLT_HIER_V1: die Vorwahl fuer "Wie schaltet die Steuerung die Waermepumpe?": der Kontakt, wenn einer gefunden ist; sonst ihre Integration, wenn sie einen
    Griff zum Anheben bietet (Wort dafuer und Wort der Waermepumpe); sonst gar nicht -- nie ein Kontakt, den es nicht gibt (er waere danach Pflicht)."""
    if any(c.get('vorbelegbar') for k, e in KAT['eintraege'].items() if e.get('adapter') == 'sg_ready' and set(e.get('domain') or []) - set(LESEN) for c in (V.get(k) or [])[:1]):
        return 'eigen'
    w1, w2 = GRIFF_WORTE[('anheben', 0)]
    gg = '%s|%s' % (GRIFF_GEGEN['sg_ready'], GRIFF_GEGEN_JE[('sg_ready', 'anheben')])
    naehe = griff_naehe(Z, 'sg_ready', geraete)
    for x in griff_angebot(Z, 'sg_ready', 'anheben', 0, (), geraete)[:1]:
        t = _griff_wort(Z, x)
        selbst = naehe(x) < 2   # GRIFF_GERAET_V1: am Geraet der Waermepumpe, auch wenn der Name es nicht sagt
        if (re.search(w1, t) or (selbst and x.startswith('climate.'))) and (re.search(w2, t) or selbst) and not re.search(gg, t):
            return 'ha_profil'
    return 'niemand'


def rollen_form(KAT, Z, k, w, minus=None):
    """ROLLEN_NORM_V1 (21.12.2026): eine einzeln getauschte Rolle wie in der Einrichtung lesen -> (Entity fuer den Motor, Form der Normierung oder None,
    [Fehler]). w: Entity oder mehrere (Summe, nur NORM_SUMME); minus: der Abzug (Einspeisung, nur NORM_PAAR). Gleiche Einheit -> keine Form. Rein."""
    e = (KAT.get('eintraege') or {}).get(k) or {}
    L = [x for x in (w if isinstance(w, list) else [w]) if x]
    if not L:
        return w, None, []
    if e.get('liste'):   # LISTE_NORM_V1
        S = normierung_bilden(KAT, Z, {'dinge': [{'platz': e.get('platz'), 'rollen': {e.get('feld'): list(L)}}]})
        return w, (S.get('normierung') or {}).get(k), []
    if minus or len(L) > 1:
        _eid, form, f = norm_wahl(KAT, k, 'paar' if minus else 'summe', [L[0], minus] if minus else L)
        return L[0], form, f
    S = normierung_bilden(KAT, Z, {'dinge': [{'platz': e.get('platz'), 'rollen': {e.get('feld'): L[0]}}]})
    return L[0], (S.get('normierung') or {}).get(k), []
