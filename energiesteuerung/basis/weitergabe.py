# -*- coding: ascii -*-
"""basis.weitergabe -- WEITERGABE_V1 (23.12.2026, Paket 46, Fund P7-B2 der Gesamtpruefung): das heruntergeladene Protokoll laesst sich weitergeben, ohne
dass darin steht, wer im Haus wohnt und wo das Haus steht. EINE Schwaerzung fuer die App (basis/protokoll.py) und die Integration (protokoll.py);
die Kopie in der Integration ist byte-gleich (integration_gate (a), dewo_baum). Geheimnisse (Token, Passwort) schwaerzen beide weiter selbst.

  Koordinaten  auf eine Nachkommastelle (rund 10 km): an ihrem Schluessel (latitude, longitude, lat, lon, ...), hinter 'Koordinaten' und
               'Standort aus HA', und die bekannten Werte des Hauses nah beieinander oder mit fuenf und mehr Nachkommastellen. Eine einzelne Zahl
               mit weniger Stellen bleibt: sie steht auch in Leistungsreihen.
  Namen        jede Person bekommt im ganzen Paket dieselbe Nummer: 'Nutzer 1', in Entity-Namen nutzer_1 (sensor.nutzer_1_handy). Ebenso der Name des
               Standorts und der Bereiche ('Ort 1') und der Tibber-Wohnung ('Adresse 1', dort steht oft die Strasse).
               Ein Name, der auch ein Wort der App ist (WORT: Max, Lauf, Kern), wird allein nur dort ersetzt, wo sicher eine Person steht; Vor- und
               Nachname zusammen immer.
  Personen     Entities der Bereiche person und device_tracker und die Handys (mobile_app) als name_1, auch wenn niemand den Namen genannt hat.
  dazu         E-Mail und die ueblichen Adressen fuer den Zugriff von aussen (DuckDNS, Nabu Casa, MyFRITZ, ...).
Woher die Namen: die Integration kennt sie aus Home Assistant und gibt sie der App im Kopf X-Protokoll-Namen mit; die App findet dazu selbst, wer in
ihren Dateien steht (sammeln: wer bedient hat). Ohne den Kopf (aeltere Integration) schwaerzt die App, was sie selbst findet.
Rein: liest und schreibt keine Datei. Nur Standardbibliothek. Zweimal angewandt aendert nichts mehr."""
import json
import math
import pickletools
import re
import struct
import unicodedata
from urllib.parse import quote

VERSION = 'WEITERGABE_V3'   # V3 (25.12.2026, Paket 57): Strasse mit Hausnummer auch ohne bekannten Namen, technische Woerter bleiben (ein Konto kann so heissen). V2 (25.12.2026, Paket 54): zusammengeschriebene Namen in EINEM Lauf ganz weg (V1 brauchte den zweiten der Integration)
KOPF = 'X-Protokoll-Namen'
KOPF_MAX = 16000           # Zeichen im Kopf der Anfrage
NAMEN_MAX = 200
ORTE_MAX = 20
LAENGE_MAX = 80
MERK_MAX = 200000          # Zeichenketten, die binaer() sich ueber die Mitschnitte hinweg merkt
STELLEN = 1                # Nachkommastellen, die bleiben
LABEL = {'nutzer': 'Nutzer', 'ort': 'Ort', 'adresse': 'Adresse'}
# wer nie eine Person ist, obwohl er hinter 'von' steht
KEIN_NAME = {'app', 'motor', 'knopf', 'erkannt', 'werkzeug', 'admin', 'nutzer', 'selbst-erneuerung', 'integration', 'automation', 'rechner', 'probe',
             'waechter', 'cron', '-', 'none', 'null'}
KEIN_NAME_FORM = re.compile(r'(?:geraet_\w+|(?:Nutzer|Ort|Adresse) \d+|[\d:T. +-]+)\Z')
# Woerter, die in Protokoll und Daten auch ohne Person vorkommen (Lauf, Kern, Frei, Lang sind auch Nachnamen): nur an sicherer Stelle ersetzen. Gebildet am
# 23.12.2026: Woerter des Codes und eines echten Exports, die es in Europa als Vor- oder Nachnamen gibt, dazu Raeume, Zeiten, Hersteller.
WORT = set('''deckel phase phasen kurve reihe tief glatt schwelle tarif ring kraft schwarz karte homeassistant
 aag abbe abend abends abi abis abl abn abr abs acht active add addon addons adea admin administrator adr adz afef age agg aid aix ajp akku akkus akt
 aktor ali alias all alle allein allen aller alles alm alpha als alt alte alten alter altes alx amo amp amt and andere anderes anders android anfang
 ang anh anker anlauf ans ant any anz apache api app apps april aqara aqn arbeit arbeiter arch are area arg aria arm arn arr art arten aso assistant
 ast att auch august aus auth auto aux baca bace back backup bad bahn bak bald balken band bar base bash basic basis bat batt batter batterie bau baue
 bauen bauer baum baust beat bed been beg beh bei beim bek below benutzer benzin ber berg berlin besen besser best beste besten bester beta bez bias
 bidi big bil bild bilde bilden billig billige bin bind bis bish biss bit bits bitte blass ble blick blind blk block blue bng bnj boden body boiler bom
 boom boost border bosch bote both bound box brach branch breit breite brenn brine brink bru bruch brutto bsd bst btz buderus buero bug buro bus
 but button byd byr cab cache caj call calling can cap car card cards carnot carport case cases cast cat catch cell cent cents chain change channel
 char charge chart che cher chip chk chosen chp chr chunk clamp class claude clause clear cli click close cloud cls code codes cok col color comfort
 common complete conn constant cont content convert cookie cookies cool cooling cop core cors counter counts cover crn cron crs cur curl daba daca dach
 dade daemon daheim daikin daily dal damit dann daran darin darum das dash dashboard dass dat data date dauer davon davor day days dec deck decken def
 del delay delta dem demo den denn der deren des detail deutsch dev dewo deye dft dick did die dienst diese diesel diesen dieser dif din ding dingen
 dings dir direction direkt display div dlg doc doch does dok doku dom domain don done dorf dort dose dot double down doz drei drin drop druck dry
 dryer dss dst dts dunkel dunkler dup dur during dyn easee eau eben echo echt echte eco ecoflow edaa edde edge egal ehrlich eid eigen eigene eimer ein
 eine einen einer eines einfach eingang eins eja eka ekb elb electrolux element elf elif else eltern elu emin empty end ende endlich energie
 energiesteuerung energy eng enger engn ent enter erben erdgeschoss error ers erste esa esc est esz eta etc etz euro europe evcc even every evu
 extension extensions extra faca fach factor faden fahre fail faint fak faktor fall falle falls false familie family fan fang fast faul fee feed fehlen
 fein feld felder fen fern fertig fest festen fester feuer fiel field fields file fileno files fill filter fin find finden first fit fix flach flex
 flock floor floss flow flur flux flz font foo force fork fort found fragment frame free freezer frei freier freitag fri frisch frische frischer from
 fronius front frost frueh fuel fuer full fuss gab gaeste galt gang ganz ganzer gar garage garo garten gas gast gasz gate gates gdz ged geg geh gel
 gelb gem gen genau geo ger geraets gern ges gest get gez ghi ghr ging ginge git given gleich glob go golden goodwe got grad grafana grau greedy green
 grenz grid griff gro grob grobe gross grosse grossen grosser growatt grt gruen grund gruppen gti guard guess gui gut gute guter hab haben hacs had hae
 haeuser haken hal halb halbe halt halten ham hand handle handler handy hap haq hardware hart harte harten harter has hash hass hast hat haupt haus
 hause have hazard hdr head heap heating hebel hei heidelberg heil heiles heim heiss heiz heizen heizraum heizung helfer hell her herbst here herum
 herunter herz hes hex hier hiess high hilfe hin hind hint hinten hlt hoch hoeher hof hoff hol hold hole holen holt holte holz home homematic hook
 hooks host hot hours house how huawei hub huelle hut ibn ich idle ids ihm ihnen ihr ihre ils ilu immer inaktiv inclusive infinity influx influxdb inn
 ins into ipad iphone irge iso ist item jahr jap jar jeden jej jemand jhm jjd job jobs journal jph json juenger jul juli jun jung juni junkers just
 kabel kachel kae kak kalt kalter kam kamen kan kanal kann kante kap kappe kappen kasten kat kbk kck kde keba kee keep kei kein keine keinen keiner kek
 keller kelvin kenn kern kerns kessel kette key keys kid kill kind kinder kiosk kipp klammer klar klare klarer klasse klassen klein kleine kleinen
 kleiner kleines klemme kli klick klima knapp knappe knapper knopf knx koerper kombi kombo komfort kon kontakt konto kopf korv kost kostal kosten
 kostet kreis krumme kuche kueche kuehl kuehler kurz kurze kurzen kww lab label labor lad lade laden lades lag lage lam lambda lan land landet lang
 lange langen langer large las lassen last lat latin lau lauf laufs laut law leben leck leer left legacy lege legen leise leist len ler lerner les
 leser less let level lib licht lieber liebherr lief lies liess liesse light like lim line lines linie link links list liste live lix loader local
 locale location loch lock log logger login lok lokal lon long loop los loss lovelace low lower loxone lps lsg lst lte lts lud luecke luft lvl mac mach
 machen macht mae maerz mai main major make mal mama man manual many map margin marge mark marke marken marker markers mask maske mass masse master math
 matter max may mean means mechanik med meh mehr mein meine meins meint mel melde melder menge mengen mensch menu merk merken merker merkt mess meta
 meter meth mgr mich micro middle miele mikro mild min mind mini minimal minor minus mir mit mitsubishi mitt mittag mitte mitten mix mixer miz mjp mock
 mod mode modell modes modi moeglich mon mond mono mons monta montag more morg morgen most motor motors mpv mqtt msp mtr much muf multi muss must
 muster mut mya nab nach nachbar nacht nag nah name namen names nan nav ndef nebel neben necho need needs neff nein nen net netto netz neu neuen neuer
 neun never new nibe nice nicht nie niemand noch node nodered noetig nol non none nord norm normal note nov null nummer nun nur nut nutzer nya oben
 obendrauf obergeschoss oder ofen off offen ohh ohm ohme ohne ojc okay okn old oma once opa open opl orange ord original orr ort orte ost osz oud our
 out outline over ovum paar pack packet pad padding page pana panasonic panel pap papa par param parent pass passwort pat patch path pause pct peak
 peer pel pellet pend pep per person pes pfeil phone photovoltaik pickle piek pin ping pins pipe plan plane planer plans plant plante platte platz pln
 plug plus pod point pointer pol poll pollers polling pong pool pop port pos post power pre preis present press prevent price print pro proc profil
 programme promise property prot proto prr pruefer prv prx prz pst pts puffer puls pump punkt put putz python pyy qko quer rab ran rand rang range rank
 rao raum raus raw read reader reading ready real reason rec rechner rechts red reg regel regen register regler reichen reicht reif reifen rein reine
 rek rel render repo res rest reste ret revert rgn rgo rief riegel right rin rinse rio rise rnd rod roh rohe rohr role rolle room rooms root roots rot
 roter round row rsn rst ruck rueck ruf ruhe ruht rule rumpf run rund runde rung runner running saat sab sag sagen sah saison saj samba samsung sat
 satz sauber save say sch schaetz schalter scharf scharfe schatten schicht schieber schl schlaf schlecht schlechter schlie schloss schluessel schmal
 schnee schnell schneller schnitt schoen schon school schr schreiber schule schutz schweigen scp sed see seg sehr sein seine seinen seiner seit seite
 sek sel self sell selten sen sendall senden sending senke sens sense sensor sent sentinel sep seq ser serve server service session sessions set setz
 sha shelly short show shows sicher sicht sid side sie sieben siemens sig sigen signal sim simple sin sinn sio skala skip skoda sleep slice slot slots
 sma small smart sml snap snow soc sof sofar soh sol solange solar solare solaredge sole soll sommer sonne sonntag sonoff sort span speicher sperr
 sperre spiegel spiel spin split sprang sprung src ssh stack stadt stage stand standen stapel stark start state states stb ste steck stecker steig
 steil stein stell stelle steller stempel step stepper stern sternen stich stiebel stieg stil still stille stiller stl stm sto stopp store stoss str
 strang strasse streng strom stub stueck stumm styles stz success such sudo sued sum sun sungrow sup super supervisor supply sur sure svg switch sym
 symo sys system tab tablet tag tage take tank tap tar target tasmota taste tat tau tausch technik tee teil tell ter terme terminal tesla test text
 than the then there they thing this thor thr thread thu tib tibber tier tig time times tipp tir tire titel tls tok tol ton too tool top topic tor tors
 tot tote tou tpl trace transport transports treffer treiber trenner trick trigger trim true trueb try tsv tue tuer tun tut tuya typ tze udd ude ufe
 ugr uhr ujj ujo ume unavailable und ung union unique unknown uns unser unten unter uri url urlaub ursache use user users uss usw utd utz vaillant val
 valve var ventil ver verkauf verlangen vert vertical via victron vid viel vier viertel viessmann violet vje vln vol voll volle vollen voller vom von
 vor vsc wach wache waechter waere waerme wagen wahl wait wald walk wall wallbe wallbox wan wand wann want war waren warm warme warning warum was wash
 washer wasser water watt watts way weather web wecker weder weg wege wei weich weight weil weishaupt weiss weisse weit weiter wel welcher welt wen
 wenig wenige weniger wenn wer werk wert werts west wetter while white width wie wieder wiederkehr will wind window winter wir wirf wirken with woerter
 wohl wohnung wolf wolke word work works wort wuensche wunsch wurzel yax yet you zahl zahlen zap zapf zaptec zeile zeit zelle zendure zero ziel zigbee
 zin zip zok zoom zug zuhause zukunft zum zur zus zuschlag zwei zweifel zweig zweite zyg'''.split())
# WORT_TECHNIK_V1: Ordner, Dateien und Felder des Pakets und was in Namen technischer Konten steht ('... Integration', '... Einrichtung'): hiesse ein Konto so,
# wuerden sonst Ordner und Schluessel umbenannt
WORT |= set('''ablage absicht absturz abw abweichung anlage anmeldung anzeige auftrag ausgabe ausnahmen automation benutzerkonto bericht config csv daten dienstkonto
 einrichten einrichtung einstellung einstellungen entwurf ereignisse erkannt erledigt fassungen fehler fehlt gelernt geloescht geraet geraete grundlast gruppe
 guetegrad hausakku heizkreis heizkurve index integration integrationen jetzt jsonl kaelte katalog kennlinie konfiguration ladegrenze ladepunkte ladeziel laeufe
 lastprofil leistung lern lernen lesetor letzt letzte loeschen luecken luefter manager meldeweg mitschnitt nachsehen not overlay paket parameter pkl politik probe
 profile prognose protokoll rahmen rueckblick ruheverlust schnittstelle schreibfehler schreibtor sicherung standort starts status stellt stellweg stellwege stopps
 stuetze stunde sums takt takte tests txt uebernahme uebernommen uebersicht umzug verbindung verbraucher version verteiler voraus waermefelder werkzeug zeitreihe
 aktuell heute morgen gestern today tomorrow yesterday monthly daily cost strompreis electricity durchschnitt batterie modul dach solar
 zeitstrahl zeuge zeugnis zugang zugriff zulieferer zustand'''.split())
# STRASSE_V1: eine Strasse mit Hausnummer, in Texten und Kennungen (sensor.electricity_price_lange_strasse_5), auch wenn niemand sie genannt hat: der Name der
# Wohnung in Tibber kann geaendert sein, die Kennung traegt noch den alten
# PROTOKOLL_FLINK_V1 (26.12.2026): was in den kleingeschriebenen Text schnell gesucht wird, damit die langen Ausdruecke nur laufen, wo etwas stehen kann.
# Sie muessen alles zulassen, was der lange Ausdruck findet.
_STRASSE_WO = tuple(a + b for a in ('sse', 'ssee', '\u00dfe', '\\u00dfe', 'allee', 'str') for b in ('_', ' ', '%20')) + ('str.',)
_SCHL_WO = re.compile(r'l(?:at(?:itude)?|on(?:gitude)?|ng)\\?["\']?\s*(?:[:=]|%3d)')   # und '...engrad'
def _klein(t):
    """klein geschrieben, auch die Sonderformen von s und i, die re.I gleichsetzt, lower() aber nicht"""
    k = t.lower()
    return k if k.isascii() else k.replace('\u017f', 's').replace('\u0131', 'i').replace('i\u0307', 'i')


# Anfang eines Wortes: davor kein Buchstabe und keine Ziffer -- oder ein Escape aus JSON bzw. einer Adresse (\n, \u201e, %20), das wie einer aussieht
_ESC = r'(?<=\\[nrtbf])|(?<=\\u[0-9a-fA-F]{4})|(?<=\\x[0-9a-fA-F]{2})|(?<=%[0-9a-fA-F]{2})'
_VORN = r'(?:(?<![^\W_])|' + _ESC + r')'
_BU = r'(?:[a-z\u00e4\u00f6\u00fc\u00df]|\\u00[a-f0-9]{2})'
_STR = r'(?:stra(?:ss|\u00df|\\u00df)e|allee|gasse|chaussee|(?<=[a-z\u00e4\u00f6\u00fc\u00df]{3})str|str\.)'
_STRASSE = re.compile(r'(?:(?<![^\W_])(?<!\\)|' + _ESC + r')((?:' + _BU + r'{2,}(?:[_ -]|%20)){0,3})(' + _BU + r'*?)' + _STR
                      + r'(?:[_ ]{1,2}|%20|(?<=\.))\d{1,4}(?:[_ ]?[a-h](?![^\W_]))?(?:-\d{1,4}[a-h]?)?(?![^\W_]|[-.:]\d|,\d{1,2}(?!\d)| ?(?:[kM]?Wh?|ct|%(?!20)|\u00b0C?|Grad|Euro?)(?![^\W_]))(?:, ?\d{5}(?![^\W_]|[.:]\d|, ?\d| ?(?:[kM]?Wh?|ct|%)(?![^\W_]))(?: ' + _BU + r'{3,})?)?', re.I)
_STRASSE_KURZ = re.compile(r'(?:sse|\u00dfe|\\u00dfe|allee|gasse|chaussee|str\.?)(?:[_ ]{1,2}|%20)?\d', re.I)
_ZAHL = r'[-+]?\d{1,3}\.\d+'
_SCHL = re.compile(r'((?<![A-Za-z])(?:latitude|longitude|lat|lon|lng|breitengrad|laengengrad)\\?["\']?\s*(?:[:=]|%3D)\s*\\?["\']?)(' + _ZAHL + r')', re.I)
_WORTE = re.compile(r'((?:Koordinaten|Standort aus HA:)\s*\(?)(' + _ZAHL + r')(\s*[,/; ]\s*)(' + _ZAHL + r')')
_GENAU = re.compile(r'(?<![\d.])[-+]?\d{1,3}(?:\.\d{2,}|,\d{3,})(?!\d|\.\d)')   # eine Zahl, die eine Koordinate sein kann (auch mit Komma)
PAAR_ABSTAND = 40          # Zeichen zwischen Breite und Laenge
_MAIL = re.compile(r'(?:(?<![\w.+\\-])|' + _ESC + r')[A-Za-z0-9][\w.+-]{0,63}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})*\.[A-Za-z]{2,}\b')
_AUSSEN = re.compile(r'(?:(?<![\w.\\-])|' + _ESC + r')[\w-]{1,63}(?:\.[\w-]{1,63}){0,5}\.(?:duckdns\.org|nabu\.casa|myfritz\.net|dyndns\.org|ddns\.net|no-ip\.(?:org|com|biz)|'
                     r'spdns\.de|selfhost\.(?:de|eu)|dynv6\.net|goip\.de|ts\.net)\b', re.I)
_AUSSEN_KURZ = re.compile(r'\.(?:org|casa|net|com|biz|de|eu)\b', re.I)
_ENT = re.compile(_VORN + r'((?:person|device_tracker)\.|mobile_app_)(?!(?:see|reload|turn_on|turn_off)\b)([a-z0-9_]+)')
_ENT_FERTIG = re.compile(rb'(?:(?:person|device_tracker)\.|mobile_app_)(?:name|nutzer|ort|adresse)_(\d{1,6})')
_ENT_NAME = re.compile(r'(?:name|nutzer|ort|adresse)_(\d+)(?:_.*)?\Z')
_VON_JSON = re.compile(r'("von"\s*:\s*")((?:[^"\\\n]|\\.){2,%d})(")' % (6 * LAENGE_MAX))
# Zeilen, in denen hinter 'von' bzw. 'fuer' eine Person steht: ereignisse.log (SCHUTZ: ...), Grund eines Not-Aus, Protokoll der Integration, Uebersicht
_VON_TEXT = re.compile(r'((?:SCHUTZ: [^\n]{0,400}?(?:\(von |; von )|SCHUTZ: zugang \S+ \S+ von |\bseit [^\s()]{1,30} \(von ))([^(),;:"\\\n]{2,%d}?)(?=[,;:)]| \(gilt)' % LAENGE_MAX)
_FUER = re.compile(r'(\bEXPORT \S+ Tage fuer )([^\n]{2,%d}?)(?=: \d+ B\b)' % LAENGE_MAX)
_ANGEFORDERT = re.compile(r'(\bAngefordert von: )([^\n]{2,%d}?)(?= \. Zeitraum)' % LAENGE_MAX)
_DACH = re.compile(r'("(dach|wr)(\d+)_name"\s*:\s*")(?:[^"\\\n]|\\.)*(")')   # DACH_NAME_V1, PV_WR_V1: ein frei getippter Name kann Stra\u00dfe oder Nachbarn nennen
_NUTZER_JSON = re.compile(r'("nutzer"\s*:\s*")((?:[^"\\\n]|\\.){2,%d})(")' % (6 * LAENGE_MAX))
# Buchstaben, die sich nicht in Grundbuchstabe und Zeichen zerlegen lassen
_BUCHSTABE = {'\u0142': 'l', '\u00f8': 'o', '\u0111': 'd', '\u0131': 'i', '\u00e6': 'ae', '\u0153': 'oe', '\u00f0': 'd', '\u00fe': 'th', '\u00df': 'ss'}


def _flach(s):
    """ohne Akzente (Rene -> rene, Lukasz)."""
    return ''.join(_BUCHSTABE.get(c, c) for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def _slug(s):
    """wie Home Assistant aus einem Namen eine Entity macht (lateinische Schrift; andere nennt die Integration dazu)."""
    return re.sub(r'[^a-z0-9]+', '_', _flach(s.lower())).strip('_')


def _formen(n):
    """Schreibweisen eines Namens (klein): wie er ist, mit ae/oe/ue, ohne Akzente, als Teil einer Entity, zusammengeschrieben, in JSON mit \\uXXXX."""
    k = unicodedata.normalize('NFC', n).lower()
    um = k
    for a, b in (('\u00e4', 'ae'), ('\u00f6', 'oe'), ('\u00fc', 'ue'), ('\u00df', 'ss')):
        um = um.replace(a, b)
    f = {k, unicodedata.normalize('NFD', k), um, _flach(k), _slug(k), _slug(um), _slug(k).replace('_', ''), _slug(um).replace('_', '')}
    f |= {json.dumps(x)[1:-1].lower() for x in (k, n, n.upper(), n.title())}
    f |= {quote(x).lower() for x in (k, n)}
    return {x for x in f if len(x) >= 3}


def _roh(s):
    """ein Name aus einer JSON-Zeichenkette (\\u00fc) in Klartext."""
    if '\\' in s:
        try:
            return json.loads('"' + s + '"')
        except ValueError:
            pass
    return s


def kopf_bauen(namen, orte=()):
    """fuer den Kopf der Anfrage an die App: namen [(art, Name) | (art, Name, Name in Entities)]; ascii, hoechstens KOPF_MAX, NAMEN_MAX Namen und
    ORTE_MAX Orte -- die hinteren fallen zuerst weg."""
    n, o = [list(x) for x in list(namen)[:NAMEN_MAX]], [list(x) for x in list(orte)[:ORTE_MAX]]
    while True:
        s = json.dumps({'namen': n, 'orte': o}, ensure_ascii=True, separators=(',', ':'))
        if len(s) <= KOPF_MAX or not n:
            return s
        n.pop()


def kopf_lesen(s):
    """-> (namen, orte) aus dem Kopf, None ohne lesbaren Kopf. Wirft nie."""
    try:
        d = json.loads(s) if isinstance(s, str) and 0 < len(s) <= KOPF_MAX else None
        namen = [tuple(x) for x in d['namen'][:NAMEN_MAX] if len(x) in (2, 3) and x[0] in LABEL and all(isinstance(y, str) and len(y) <= LAENGE_MAX for y in x)]
        return namen, [(float(a), float(b)) for a, b in d['orte'][:ORTE_MAX]]
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, RecursionError):
        return None


def allein_satz(n):
    """Zusatz fuer die UEBERSICHT, wenn ein Name auch ein Wort ist (Max, Kern) oder nur zwei Buchstaben hat."""
    return ' -- %d davon: der Name ist auch ein Wort oder sehr kurz und kann allein noch darin stehen, bitte durchsehen' % n if n else ''


class Weitergabe:
    """namen: [(art, Name[, Name in Entities])] in fester Reihenfolge (art: nutzer | ort | adresse), orte: [(Breite, Laenge)]."""

    def __init__(self, namen=(), orte=()):
        self.n = 0                  # ersetzte Stellen
        self.liste = []             # [(art, Name, Name in Entities)] wie genannt und gefunden
        self.nummer = {}            # Name klein -> 'Nutzer 1'
        self.zahl = {}              # art -> wie viele
        self.nur_stelle = set()     # gefunden, aber vielleicht kein Name: nur dort ersetzen, wo er gefunden wurde
        self.entity = {}            # Entity einer Person, eines Geraets mit Ort oder eines Handys -> name_1
        self.strassen = {}
        self.entity_n = 0
        self.orte = []
        self.ohne = []              # Quellen, die der Aufrufer nicht lesen konnte
        self.allein = 0             # Namen, von denen ein Teil auch ein Wort ist oder zu kurz: allein koennen sie stehen bleiben
        self._rx = None
        self._merk = {}             # binaer(): Zeichenkette -> geprueft (gilt, bis ein Name dazukommt)
        for x in namen:
            self.name_dazu(x[1], x[0], *x[2:])
        for o in orte:
            self.ort_dazu(*o)

    # -- was bekannt ist
    def name_dazu(self, name, art='nutzer', entity=None):
        """-> 'Nutzer 1' | None (kein Name einer Person)."""
        n = ' '.join(str(name or '').split())[:LAENGE_MAX]
        k = n.lower()
        if k in self.nummer:
            return self.nummer[k]
        if len(n) < 2 or k in KEIN_NAME or KEIN_NAME_FORM.match(n) or (art != 'nutzer' and k in WORT):
            return None
        self.zahl[art] = self.zahl.get(art, 0) + 1
        self.nummer[k] = '%s %d' % (LABEL[art], self.zahl[art])
        self.liste.append((art, n, str(entity or '')[:LAENGE_MAX]))
        self._rx = None
        return self.nummer[k]

    def _gefunden(self, name):
        """ein Name aus einer Zeile: klein, ein Wort und kurz kann auch der Name eines Werkzeugs sein -- der gilt nur an solchen Stellen."""
        n = ' '.join(str(name).split())
        neu = n.lower() not in self.nummer
        lab = self.name_dazu(n)
        if lab and neu and n == n.lower() and ' ' not in n and len(n) < 8:
            self.nur_stelle.add(n)
        return lab

    def ort_dazu(self, breite, laenge):
        try:
            o = (float(breite), float(laenge))
        except (TypeError, ValueError):
            return
        if math.isfinite(o[0]) and math.isfinite(o[1]) and abs(o[0]) <= 90 and abs(o[1]) <= 180 and o not in self.orte and (o[0] or o[1]) and len(self.orte) < 4 * ORTE_MAX:
            self.orte.append(o)
            self._merk.clear()

    def sammeln(self, text, von=False):
        """Namen und Koordinaten, die der Text selbst nennt (vor dem Schwaerzen ueber alles, was Personen nennt). von: auch "von": "..." der Dateien des Motors."""
        for rx in (_VON_TEXT, _FUER, _ANGEFORDERT):
            for m in rx.finditer(text):
                self._gefunden(m.group(2))
        for z in ((text,) if von else [x for x in text.splitlines() if 'MOTOR POST' in x]):
            for m in _VON_JSON.finditer(z):
                self._gefunden(_roh(m.group(2)))
        z = {}
        for m in _SCHL.finditer(text):
            a = 'b' if re.search(r'lat|breite', m.group(1), re.I) else 'l'
            z[a] = m.group(2)
            if len(z) == 2:
                self.ort_dazu(z['b'], z['l'])
                z = {}
        for m in _WORTE.finditer(text):
            self.ort_dazu(m.group(2), m.group(4))

    # -- schwaerzen
    def _bauen(self):
        """ein Ausdruck fuer alle Namen: ganze Namen zuerst, dann ihre Woerter. Immer nur als ganzes Wort (auch mit s: Annas), nie als Wortanfang."""
        self._merk.clear()          # neue Namen: nichts gilt mehr als geprueft
        je = {}
        gilt = [(a, n, e, self.nummer[n.lower()]) for a, n, e in self.liste if n not in self.nur_stelle]
        for _a, n, e, lab in gilt:
            for f in _formen(n) | (_formen(e) if e else set()):
                if f not in WORT:
                    je.setdefault(f, lab)
        self.allein = 0
        for a, n, e, lab in gilt:
            offen = False
            if a == 'adresse':
                continue   # nur als Ganzes: 'Am Ring 5' hat keine Woerter, die allein etwas verraten
            for w in re.split(r'[\s/,;()_.@-]+', n) + e.split('_'):
                if w and not w.isdigit():
                    fo = _formen(w)
                    if fo and not any(f in WORT for f in fo):
                        for f in fo:
                            je.setdefault(f, lab)
                    else:
                        offen = True
            self.allein += offen and a == 'nutzer'
        self._je = je
        teile = '|'.join(re.escape(f) for f in sorted(je, key=len, reverse=True))
        # danach: Ende des Wortes, hoechstens zwei Ziffern (anna2) oder ein grosser Buchstabe hinter einem kleinen (AnnasIphone)
        self._rx = re.compile(_VORN + '(' + teile + r')(s?)(?=\d{0,2}(?![^\W_])|(?-i:(?<=[a-z\u00df-\u00ff])[A-Z]))', re.I) if teile else False

    def _name(self, m):
        lab = self._je.get(m.group(1).lower())
        if lab is None or (m.group(2) and m.group(0).lower() in WORT):   # Basi + s = basis
            return m.group(0)
        t, a, b = m.string, m.start(), m.end()
        if t[max(0, a - 7):a] == 'Europe/' or (t[a - 1:a] == '\\' and (a - len(t[max(0, a - 50):a].rstrip('\\')) - max(0, a - 50)) % 2):
            return m.group(0)       # eine Zeitzone -- oder der Anfang gehoert zu einem Escape (\\tim ist ein Tabulator und 'im')
        if m.group(1).lower() == 'born' and re.search(r'cupra[ _-]\Z', t[max(0, a - 6):a], re.I):
            return m.group(0)       # das Auto, nicht der Ort
        self.n += 1
        eng = lambda c: c == '_' or c.isalnum()
        esc = a and re.search(r'(?:\\[nrtbf]|\\u[0-9a-fA-F]{4}|\\x[0-9a-fA-F]{2}|%[0-9a-fA-F]{2})\Z', t[max(0, a - 6):a])
        if (a and not esc and (eng(t[a - 1]) or (t[a - 1] == '.' and a > 1 and eng(t[a - 2])))) or (b < len(t) and eng(t[b])):   # Teil einer Entity
            return lab.lower().replace(' ', '_') + ('_' if b < len(t) and t[b].isalnum() else '')
        return lab + m.group(2)

    def _person(self, m):
        lab = self._gefunden(_roh(m.group(2)))
        if lab is None:
            return m.group(0)
        self.n += 1
        return m.group(1) + lab + (m.group(3) if m.re.groups > 2 else '')

    def _bekannt(self, m):
        lab = self.nummer.get(' '.join(_roh(m.group(2)).split()).lower())
        if lab is None:
            return m.group(0)
        self.n += 1
        return m.group(1) + lab + m.group(3)

    def _rund(self, s):
        komma = ',' in s
        z = s.replace(',', '.')
        if len(z.split('.')[1]) <= STELLEN:
            return s
        self.n += 1
        z = ('+' if s[:1] == '+' else '') + '%.*f' % (STELLEN, float(z))
        return z.replace('.', ',') if komma else z

    @staticmethod
    def _nah(s, wert):
        """steht in s dieser Wert, gerundet oder abgeschnitten? (ab zwei Nachkommastellen)"""
        k = len(s.split('.')[1])
        return k >= 2 and abs(float(s) - wert) < 1.01 * 10 ** -min(k, 4)

    def _standort(self, t):
        """die bekannten Koordinaten im Text: Breite und Laenge nah beieinander (egal, was dazwischen steht), eine allein erst ab fuenf Stellen."""
        fund = []                   # (von, bis, {(Ort, 0 Breite | 1 Laenge)}, Stellen)
        for m in _GENAU.finditer(t):
            s = m.group(0)
            if s.lstrip('+-').replace(',', '.').split('.')[0] not in self._ganz:
                continue
            z = s.replace(',', '.')
            w = {(i, j) for i, o in enumerate(self.orte) for j in (0, 1) if self._nah(z, o[j])}
            if w:
                fund.append((m.start(), m.end(), w, len(z.split('.')[1])))
        weg = {i for i, f in enumerate(fund) if f[3] >= 5}
        for i in range(len(fund) - 1):
            a, b = fund[i], fund[i + 1]
            if b[0] - a[1] <= PAAR_ABSTAND and any((o, 1 - j) in b[2] for o, j in a[2]):
                weg |= {i, i + 1}
        if not weg:
            return t
        aus, p = [], 0
        for i in sorted(weg):
            a, b = fund[i][:2]
            aus += [t[p:a], self._rund(t[a:b])]
            p = b
        return ''.join(aus) + t[p:]

    def text(self, t, von=False):
        """der Text ohne Namen und ohne genauen Standort. von: Datei des Motors ("von" nennt dort eine Person)."""
        t = self._ort_mail(t)
        for rx in (_VON_TEXT, _FUER, _ANGEFORDERT, _NUTZER_JSON):
            t = rx.sub(self._person, t)
        t = _DACH.sub(lambda m: '%s%s %s%s' % (m[1], 'Flaeche' if m[2] == 'dach' else 'Wechselrichter', m[3], m[4]), t)
        t = _VON_JSON.sub(self._person if von else self._bekannt, t)
        if 'person.' in t or 'device_tracker.' in t or 'mobile_app_' in t:   # PROTOKOLL_ZUEGIG_V1: der Ausdruck nur, wo eins der Woerter steht
            t = _ENT.sub(self._ent, t)
        if self._rx is None:
            self._bauen()
        if self._rx:
            k = t.lower()
            if any(f in k for f in self._je):
                for _i in range(12):   # zusammengeschrieben (NamevonZweien) gibt erst das ersetzte vordere Wort das hintere frei
                    vorher, t = t, self._rx.sub(self._name, t)
                    if t == vorher:
                        break
                t = self._ort_mail(t)    # ein Name kann eine Zahl oder Adresse verdeckt haben (Name-52.12, -Name@web.de)
        k = _klein(t)
        if any(x in k for x in _STRASSE_WO) and _STRASSE_KURZ.search(t):   # erst nach den Namen: eine bekannte Adresse geht als Ganzes weg
            t = _STRASSE.sub(self._strasse, t)
        return t

    def _ort_mail(self, t):
        k = _klein(t)
        if 'engrad' in k or _SCHL_WO.search(k):
            t = _SCHL.sub(lambda m: m.group(1) + self._rund(m.group(2)), t)
        t = _WORTE.sub(lambda m: m.group(1) + self._rund(m.group(2)) + m.group(3) + self._rund(m.group(4)), t)
        if self.orte:
            self._ganz = {str(abs(int(w)) + d) for o in self.orte for w in o for d in (0, 1)}
            t = self._standort(t)
        if '@' in t:
            t = _MAIL.sub(self._zaehl('<mail>'), t)
        if _AUSSEN_KURZ.search(t):   # der lange Ausdruck nur, wo eine Endung steht
            t = _AUSSEN.sub(self._zaehl('<adresse>'), t)
        return t

    def _strasse(self, m):
        """'electricity_price_lange_strasse_5' -> 'electricity_price_adresse_x1'. Woerter davor bleiben bis zum letzten gewoehnlichen Wort stehen; steht die
        Strasse allein ('strasse', 'allee'), gehoert das Wort davor immer dazu. Je Fundstelle eine eigene Nummer, sonst fielen zwei Kennungen zusammen."""
        davor = re.findall(r'.+?(?:[_ -]|%20)', m.group(1))
        nah = 0 if m.group(2) else 1
        if nah > len(davor):
            return m.group(0)       # nur 'Strasse 5'
        if nah and re.match(r'(?:pv|mppt|dc|modul|solar|dach|batterie)\b|(?:pv|mppt|dc|modul|solar|dach|batterie)_', davor[-1], re.I):
            return m.group(0)       # 'PV-Str. 1' ist ein Strang
        k = len(davor) - nah
        while k and re.sub(r'(?:[_ -]|%20)\Z', '', davor[k - 1]).lower() not in WORT:
            k -= 1
        vorn = ''.join(davor[:k])
        rest = m.group(0)[len(vorn):]
        self.n += 1
        nr = self.strassen.setdefault(rest.lower(), len(self.strassen) + 1)
        return vorn + ('adresse_x%d' if '_' in rest or vorn.endswith('_') else 'Adresse X%d') % nr

    def _zaehl(self, neu):
        def f(_m):
            self.n += 1
            return neu
        return f

    def _ent(self, m):
        m2 = _ENT_NAME.match(m.group(2))
        if m2:                      # schon ersetzt (vom anderen Teil): seine Nummern nicht noch einmal vergeben
            self.entity_n = max(self.entity_n, int(m2.group(1)))
            return m.group(0)
        self.n += 1
        if m.group(0) not in self.entity:
            self.entity_n += 1
            self.entity[m.group(0)] = 'name_%d' % self.entity_n
        return m.group(1) + self.entity[m.group(0)]

    def nummern(self, b):
        """PROTOKOLL_ZUEGIG_V1: die Nummern (name_7), die im fertigen Teil der App schon stehen, vergibt der andere Teil nicht noch einmal."""
        if b'person.' not in b and b'device_tracker.' not in b and b'mobile_app_' not in b:   # PROTOKOLL_FLINK_V1
            return
        for m in _ENT_FERTIG.finditer(b):
            self.entity_n = max(self.entity_n, int(m.group(1)))

    def binaer(self, b):
        """Bytes eines Mitschnitts (pickle, ausgepackt): jede Zeichenkette wie ein Text, Koordinaten als Zahl gerundet; ohne Fund dieselben Bytes.
        ValueError, wenn es kein lesbares pickle ist -- dann gehoert es nicht ins Paket."""
        fest = {struct.pack('>d', w): struct.pack('>d', round(w, STELLEN)) for o in self.orte for w in o}
        aus, wo, neu = [], 0, False
        try:
            schritte = list(pickletools.genops(b))
        except Exception as x:   # noqa: BLE001 -- je nach Schaden wirft pickletools Verschiedenes
            raise ValueError('kein lesbares pickle (%s)' % type(x).__name__) from None
        if not schritte or schritte[-1][2] + 1 != len(b):
            raise ValueError('nach dem pickle steht noch etwas')
        ende = [p for _o, _a, p in schritte[1:]] + [len(b)]
        if self._rx is None:
            self._bauen()
        merk = self._merk   # PROTOKOLL_ZUEGIG_V1: dieselben Namen und Texte stehen in jedem Mitschnitt, einmal pruefen genuegt
        if len(merk) > MERK_MAX:
            merk.clear()
        for (op, arg, p), q in zip(schritte, ende):
            if op.name == 'FRAME':   # nur eine Lesehilfe; ihre Laenge stimmte nach dem Ersetzen nicht mehr
                aus.append(b[wo:p])
                wo = q
            elif op.name in ('SHORT_BINUNICODE', 'BINUNICODE', 'BINUNICODE8') and len(arg) >= 2:
                t = merk.get(arg)
                if t is None:
                    t = merk[arg] = self.text(arg)
                if t != arg:
                    r = t.encode('utf-8', 'surrogatepass')
                    aus += [b[wo:p], b'X' + struct.pack('<I', len(r)) + r]
                    wo, neu = q, True
            elif op.name == 'BINFLOAT' and b[p + 1:q] in fest:
                self.n += 1
                aus += [b[wo:p + 1], fest[b[p + 1:q]]]
                wo, neu = q, True
        return b''.join(aus) + b[wo:] if neu else b
