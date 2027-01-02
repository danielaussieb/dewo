# DEWO Energiesteuerung &ndash; App

Diese Seite geh&ouml;rt zur App. Installation, Einrichtung und Bedienung stehen Schritt f&uuml;r Schritt in der
[Anleitung des Repositorys](https://github.com/danielaussieb/dewo/blob/main/DOCS.md).

**[Zur Einrichtung](/energiesteuerung-einrichtung)** (die Seite gibt es, sobald die [Integration](/config/integrations/integration/energiesteuerung) hinzugef&uuml;gt ist). Der Reiter Konfiguration der App ist daf&uuml;r nicht da.

## Was die App tut

- Sie liest die Werte aus Home Assistant, zeichnet sie auf und rechnet jede Viertelstunde einen Plan f&uuml;r Strom und W&auml;rme.
- Sie lernt aus deinen Werten, zum Beispiel wie viel dein Haus verbraucht und wie viel Strom das Dach bringt.
- Sie schaltet nur Ger&auml;te, die ihren Schalt-Test bestanden haben und die du eingeschaltet hast.
- Bedient wird sie in Home Assistant auf der Seite &bdquo;Strom + W&auml;rme&ldquo;. Dazu geh&ouml;rt die Integration &bdquo;DEWO Energiesteuerung&ldquo; aus demselben Repository.

## Erster Start

1. **Starten.** Im Reiter Konfiguration musst du nichts einstellen. Nach etwa einer Minute steht im Reiter **Protokoll** &bdquo;Motor lebt&ldquo;.
2. Solange du noch nichts eingerichtet hast, l&auml;uft die App mit Beispielwerten und schaltet nichts.
3. **[Zur Einrichtung](/energiesteuerung-einrichtung)**. Nach dem &Uuml;bernehmen geht dein Haus vor.

## Wenn die App einmal ausf&auml;llt

St&uuml;rzt die App ab, startet Home Assistant sie von selbst wieder. Daf&uuml;r schaltet sie beim ersten Start im Reiter **Info** den Schalter **Watchdog** ein.
Schaltest du ihn aus, bleibt er aus, und die App bleibt nach einem Absturz stehen, bis jemand sie startet.

## Daten aus dem Internet

Die App holt Wetter und Strompreise, und nur, wenn dein Zuhause sie braucht. Dein Name und die Messwerte aus deinem Haus gehen dabei nicht hinaus:

- **Solar-Prognose** von [Open-Meteo](https://open-meteo.com/) (CC BY 4.0): nur wenn du in der Einrichtung deine Solarmodule eintr&auml;gst. Du kannst stattdessen eine eigene Prognose-Entit&auml;t w&auml;hlen; deine Wahl geht immer vor. Gesendet werden der
  Ort aus Home Assistant, gerundet auf etwa einen Kilometer, und Neigung und Richtung der Module; je Dach eine Abfrage pro Stunde.
- **Wetter f&uuml;r den W&auml;rmeplan** von [Open-Meteo](https://open-meteo.com/): nur wenn die App Heizung oder Speicher mitplant. Gesendet werden der Ort, gerundet auf etwa einen Kilometer, die Zeitzone
  und Neigung und Richtung einer Fl&auml;che.
- **Tibber-Preise** von [Tibber](https://tibber.com/): nur wenn du unter &bdquo;Zug&auml;nge der App&ldquo; einen Tibber-Schl&uuml;ssel eingetragen hast. Der Schl&uuml;ssel geht nur an Tibber.
- **B&ouml;rsenstrompreis** von [Energy-Charts](https://www.energy-charts.info/) des Fraunhofer ISE (Daten: Bundesnetzagentur | SMARD.de, CC BY 4.0): nur bei einem
  dynamischen Tarif, dessen Preis die App selbst holen soll, oder wenn du eingetragen hast, dass du bei negativem B&ouml;rsenpreis nichts f&uuml;r eingespeisten Strom bekommst. In der Einrichtung zeigt sie ihn dir dazu schon vorher. Nur f&uuml;r Deutschland und Luxemburg. Gesendet werden nur das Datum und die Preiszone.
  F&auml;llt Energy-Charts aus, holt die App dieselben Preise beim EPEX Predictor (n&auml;chster Punkt), nur die schon feststehenden. Bei einem dynamischen Tarif steht das dann im Status des Plans.
- **Preisvorhersage** von [EPEX Predictor](https://github.com/b3nn0/epexpredictor): nur bei einem dynamischen Tarif. Die B&ouml;rse nennt die Preise nur bis morgen; f&uuml;r die Tage
  danach sch&auml;tzt der Dienst sie aus dem Wetter. Echte Preise gehen immer vor. Gesendet werden nur die Preiszone, der Tag und die Zahl der Stunden, alle drei Stunden, nach einem Fehlschlag
  fr&uuml;hestens nach einer halben Stunde.
  Nur wenn es keine Vorhersage gibt, zum Beispiel weil der Dienst l&auml;nger als 26 Stunden ausf&auml;llt, plant die App mit den Preisen des letzten bekannten Tages. Im Diagramm steht am Strompreis, was gerade gilt:
  &bdquo;Vorhersage&ldquo; oder &bdquo;wie am Vortag&ldquo;. Abschalten kannst du sie auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Strom und Tarif&ldquo;.
  Bei einem festen Tarif holt die App keine Vorhersage. Folgt dein Preis nicht genau der B&ouml;rse, etwa mit g&uuml;nstigem Nachttarif, verwirft sie die Vorhersage und fragt nur zweimal am Tag
  nach. Es gibt sie f&uuml;r Deutschland, Luxemburg, &Ouml;sterreich, Belgien, die Niederlande, Frankreich und Spanien.
  F&auml;llt die Preisquelle deines Hauses aus, zum Beispiel Tibber, rechnet die App bis zu sieben Tage lang mit dem B&ouml;rsenpreis von dort, umgerechnet auf deinen Tarif. In dieser Zeit l&auml;dt sie
  den Hausakku nicht aus dem Netz.

F&auml;llt ein Dienst aus, gelten die schon geladenen Strompreise weiter, solange sie reichen (h&ouml;chstens bis zum Ende des letzten bekannten Tages), die Solar-Prognose
noch vier Stunden. Danach plant die App mit dem letzten brauchbaren Stand oder dem Mittel der letzten Tage statt ganz ohne Sonne.

Dazu kommt in der Einrichtung die **Karte** f&uuml;r die Himmelsrichtung deiner Module. Die Bilder holt Home Assistant bei [OpenStreetMap](https://www.openstreetmap.org/), nur wenn du dort auf &bdquo;Karte zeigen&ldquo; tippst. Dabei
geht der Kartenausschnitt um dein Haus hinaus, also dein genauer Standort. Ohne Karte stellst du die Richtung am Kompass ein.

## Schnee auf den Modulen

Hast du deine Fl&auml;chen eingetragen, f&uuml;hrt die App f&uuml;r jede einen eigenen Schneestand: aus Neuschnee, W&auml;rme, Sonne und Neigung. Daf&uuml;r holt sie mit der Solar-Prognose auch Schneefall und Schneeh&ouml;he,
kein zus&auml;tzlicher Dienst. Gibst du einer Fl&auml;che ihren Messwert (Eingang am Wechselrichter), entscheidet die Messung, ob sie frei ist. Die App glaubt ihm erst nach einer Nacht ohne Leistung:
liefert er auch im Dunkeln, steckt ein Akku darin, und er sagt nichts &uuml;ber die Module. Fehlt der Messwert oder das Wetter, rechnet sie wie vorher.

## Wenn die Solar-Prognose dauerhaft zu hoch liegt

Schatten, Schnee oder falsch eingetragene Module: Die App vergleicht jeden Tag die Prognose vom Vorabend mit dem, was deine Anlage wirklich erzeugt hat. Aus den
letzten sieben vollen Tagen bildet sie einen Faktor und plant mit entsprechend weniger Sonne. Das beginnt nach drei vollen Tagen. Nach oben korrigiert sie nie.
Wechselst du die Prognose oder &auml;nderst du die Module, lernt sie neu. Stunden, in denen dein
Wechselrichter die Anlage herunterregelt (Einspeisegrenze, Nulleinspeisung), z&auml;hlen nicht mit; die App erkennt sie an der Leistung am Hausanschluss.

## Update und R&uuml;ckweg

Kein Auto-Update. Vor jedem Update ein Teil-Backup der App; es ist der einzige R&uuml;ckweg, weil die Daten mit jeder
Fassung vorw&auml;rts wandern. Einzelheiten in der Anleitung des Repositorys.

## Stoppen

Beim Stoppen bekommt der Motor das Signal und beendet sich sauber (h&ouml;chstens 50 Sekunden; die App hat 60 Sekunden).

## F&uuml;r Fachleute

Ab hier geht es um Dateien, Schnittstellen und den Betrieb mit einem eigenen Rechner. F&uuml;r den normalen Betrieb brauchst du davon nichts.

### Betrieb mit und ohne eigenen Rechner

- Die App **liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt**: Der Motor selbst l&auml;uft im **Leselauf** und schreibt an kein Ger&auml;t; gestellt wird nur &uuml;ber das
  Schreibtor, und nur, was seinen Schalt-Test bestanden hat und eingeschaltet ist.
- **Schatten** (nur mit der Option `stuetze_von`, nur am eigenen Standort): der Planer rechnet alle 15 Minuten den Plan noch einmal,
  zum Vergleich mit dem Plan des eigenen Rechners. Seit 0.5.0 rechnet die App dabei auch die **48-Stunden-Reihe** (PV, Hausverbrauch,
  Preise je Stunde) und den **W&auml;rmeplan** selbst, eine Minute nach dem Rechner und in derselben Reihenfolge (48-h-Reihe,
  W&auml;rmeplan, Plan, Anzeige); der Planer der App rechnet mit diesen eigenen Ergebnissen. Weiter **vom Rechner** kommen: Prognosemodell
  und Lerner, Strompreise, Grundlast, K&auml;lte-Vorschau und die Ger&auml;te-Angaben (die App liest sie wie bisher aus Home Assistant).
  Liefert der Rechner die zwei neuen Teile noch nicht, rechnet die App wie 0.4.0 und sagt es im Status (`kette_status.json`, Feld
  `zulieferer`). Scheitert ein Teil oder braucht er zu lange, laufen die n&auml;chsten trotzdem (mit dem letzten Stand); der Status
  nennt je Teil Ergebnis, Dauer und Grund. Seinen Code und seine Eingangsdateien holt die App vom Motor dieses Rechners (nur
  lesend, nur im Heimnetz) und pr&uuml;ft jede Datei selbst (Pfad, Gr&ouml;&szlig;e, Pr&uuml;fsumme); fehlt eine oder stimmt eine nicht,
  rechnet der Planer nicht. Home Assistant erreicht er nur &uuml;ber das **Lesetor**, einen eigenen Prozess der App: lesen ja, jeder
  Schreibversuch wird in den Daten der App abgelegt und nicht weitergegeben (auch die Ergebnisse der 48-h-Reihe und des W&auml;rmeplans
  landen nur dort); der Zugang der App wird dem Planer auf keinem &uuml;blichen
  Weg gegeben. Der Schatten schreibt nichts an Home Assistant und stellt kein Ger&auml;t.
  Seit 0.6.0 l&auml;uft der Planer-Code unter einem **eigenen Nutzer ohne Rechte** (`kette`): er kann den Zugang der App nicht lesen
  (die App pr&uuml;ft das bei jedem Start des Lesetors selbst &ndash; gelingt die Probe nicht, rechnet der Schatten nicht) und schreibt
  nur in seinen eigenen Ordner; das Lesetor bekommt den Zugang &uuml;ber eine Pipe, nicht &uuml;ber die Umgebung.
  Die Grenze dieser Zusage: der Planer-Code kommt von deinem eigenen Rechner und kann ins Heimnetz verbinden. Darum `stuetze_von` nur auf den eigenen Rechner im eigenen Netz zeigen lassen.
  **evcc** (Ladepunkt des Autos): liegt im Konfigurationsordner der App eine Datei `evcc.json` (Rechte 0600) mit `{"url": "http://<evcc>:7070"}`,
  liest der Planer evcc &uuml;ber das Lesetor (nur `GET /api/state`, alles andere gesperrt) &ndash; wie auf dem eigenen Rechner. Fehlt
  sie oder ist sie ung&uuml;ltig, l&auml;uft alles andere, und der Status nennt den Grund (`kette_status.json`, Feld `lesetor.evcc`).
  Was in evcc ausgeschaltet sein muss, damit nicht zwei dasselbe steuern, und ob evcc mit denselben Strompreisen und derselben PV-Prognose rechnet, steht unter
  *Konfigurieren* &rarr; *Zug&auml;nge der App*; steuert dort im Betrieb doch etwas den Hausakku mit, meldet es die App.
- Meldet sich bei der Integration &bdquo;DEWO Energiesteuerung&ldquo; (Option `discovery`, Standard an). Home Assistant zeigt dann &bdquo;DEWO Energiesteuerung gefunden&ldquo;;
  nach der Best&auml;tigung legt die Integration ihren Eintrag mit der Adresse der App an. Ist die Integration schon
  eingerichtet, passiert nichts (nur ein Eintrag je Home Assistant).
- L&auml;uft die Integration nicht, legt die App in Home Assistant eine Benachrichtigung mit dem n&auml;chsten Schritt ab: erst der Link zum Marketplace,
  nach dem Herunterladen und Neustart der Link zum Hinzuf&uuml;gen. L&auml;uft die Integration, nimmt sie die Meldung von selbst weg (nur mit `discovery` an).
- Umgekehrt holt die Integration eine fehlende App selbst, nachdem du es best&auml;tigt hast.
- Was es in der App nicht gibt &ndash; den Zeitplan des Rechners und das Systemprotokoll &ndash;
  meldet der Motor als &bdquo;nicht da&ldquo;, nicht als Fehler.

- **Zusatzakku stellen** (neu in 0.7.0): ist der Zusatzakku in der App eingerichtet, stellt sie ihn selbst &ndash; vor jedem Lauf
  pr&uuml;ft sie frisch: eingerichtet, Steller &bdquo;eigen&ldquo;, Schl&uuml;ssel des Motors da, &bdquo;nach Plan&ldquo; auf der Seite und der eigene
  Rechner (`stuetze_von`) stellt ihn nicht (keine Antwort z&auml;hlt wie &bdquo;stellt&ldquo;). Geschrieben wird nur &uuml;ber das Schreibtor.
  Den Stand je Stellweg liefert die App unter `:8772/lesetor/datei/stellwege`.
- **Lerner im Schatten** (neu in 0.9.0; ohne eigenen Rechner die Grundlast seit 0.13.0, Modell und Lernen seit 0.44.0): Modell, Lernen und Grundlast rechnen in der App
  mit &ndash; in einem eigenen Ordner, ohne zu stellen und ohne etwas an Home Assistant zu melden. Das Modell l&auml;uft t&auml;glich 09:41, das
  Lernen 02:56, die Grundlast jede Minute &ndash; immer erst nach den Stellern und mit begrenzter Zeit: ein Tageslauf endet vor dem n&auml;chsten
  Viertel, die Grundlast vor dem Ende ihrer Minute, sonst f&auml;llt sie in dieser Minute aus. Dauert ein Tageslauf
  l&auml;nger als eine Minute, setzen die Minutenl&auml;ufe (Zusatzakku, Wecker, Probe der Anmeldung) so lange aus, h&ouml;chstens drei Minuten;
  die Takte alle 5 und 15 Minuten fallen dadurch nicht aus. In den Minuten des Planers l&auml;uft die Grundlast nicht. Der Ordner der Lerner hat eine eigene
  Gr&ouml;&szlig;engrenze (400 MB); wird sie &uuml;berschritten, ruhen nur die Lerner. Ohne eigenen Rechner beginnen Modell und Lernen am ersten Tag von selbst und von null. Mit eigenem
  Rechner brauchen sie einmal das Paket `kern_paket.tar` im Konfigurationsordner der App, damit das dort Gelernte mitkommt
  (das Werkzeug des Rechners baut und legt es ab; &auml;lter als 36 Stunden wird es abgelehnt). Stand und Ergebnis:
  `:8772/lesetor/datei/kern_status`, `kern_parameter`, `kern_lernen`, `kern_grundlast`.
- **Zur&uuml;cksetzen** (neu in 0.9.0): eine Datei `ruecksetzen.json` im Konfigurationsordner der App mit
  `{"fassung": "RUECKSETZEN_V1", "kennung": "<frei, je Auftrag neu>", "was": ["kern_paket"]}` (oder `"gruppe_uebernahme"`, oder beide)
  wird beim n&auml;chsten Start der App einmal ausgef&uuml;hrt; dieselbe Kennung wirkt kein zweites Mal. `kern_paket` entfernt den Ordner der
  Lerner samt eingelesenem Paket (ein neues Paket wird beim selben Start eingelesen; ohne eigenen Rechner und ohne Paket lernt die App danach von null). `gruppe_uebernahme` erlaubt eine neue einmalige
  &Uuml;bernahme der Zust&auml;nde von Hausakku und Ladeziel &ndash; nur, wenn der eigene Rechner beide gerade selbst stellt; sonst lehnt die
  App ab und sagt warum. Das Ergebnis steht in der Auskunft (`kern_status`, `stellwege`).
- **Laufende Hilfsprogramme schreiben** (neu in 0.10.0, nur mit `stuetze_von`): K&auml;lte-Vorschau, Tibber-Preise, Poll-W&auml;chter,
  Deckel-Zeuge, WP-L&auml;ufe und der Zeitstrahl k&ouml;nnen ihre Werte aus der App nach Home Assistant schreiben &ndash; je Programm nur, wenn es
  in der Datei `schreiber.json` im Konfigurationsordner der App eingeschaltet ist (`{"fassung": "SCHREIBER_V1", "an": ["kaelte_voraus", "tibber"]}`;
  fehlt die Datei oder ist sie falsch geformt, ist nichts an) und der eigene Rechner dieses Programm nicht mehr selbst startet. Nie schreiben
  zwei: solange der Rechner einen Takt daf&uuml;r f&uuml;hrt oder seine Takte nicht lesbar sind, l&auml;uft es in der App nicht. Die Tibber-Preise
  brauchen dazu `tibber.json` im Konfigurationsordner (`{"token": "..."}`, Rechte 0600); der Zugang geht nur an diesen einen Lauf. Den Stand
  je Programm (an, schreibt, Hindernisse, letzter Lauf) nennt `:8772/lesetor/datei/schreiber`. **Ausschalten:** das Programm aus `schreiber.json`
  nehmen (oder die Datei l&ouml;schen) und die App neu starten.
- **Planer und Lerner melden** (neu in 0.11.0, nur mit `stuetze_von`): zwei weitere Namen in `schreiber.json` &ndash; `verteiler` (der Planer:
  48-Stunden-Reihe, W&auml;rmeplan, Plan und Absicht) und `modell` (die Lerner: Modell, Lernen, Grundlast). Wie bei den Hilfsprogrammen
  meldet die App erst, wenn der eigene Rechner keinen dieser Programme mehr startet; die Reihen und die Grundlast gehen &uuml;ber den Broker
  der Mosquitto-App (ohne ihn meldet keiner der beiden), Plan und Modell &uuml;ber denselben Schreibweg wie die Hilfsprogramme. Die App
  f&uuml;hrt dann auch den Ereignis-Lauf des Planers (Last oder W&auml;rmepumpe weichen vom Plan ab: neuer Plan sofort) und holt Plan und Modell
  nach einem Neustart von Home Assistant nach. Dateien, die die App dann selbst fortschreibt, holt sie nicht mehr vom Rechner. Stand in der
  Auskunft `schreiber` (Feld `melden`).
- **W&auml;chter meldet** (neu in 0.12.0, nur mit `stuetze_von`): der Name `waechter` in `schreiber.json` &ndash; der W&auml;chter des Motors
  schreibt den Systemcheck aus der App (&uuml;ber denselben Schreibweg), sobald der eigene Rechner ihn nicht mehr startet; sonst rechnet er nur.
- **Ohne eigenen Rechner** (neu in 0.13.0): der Code des Planers liegt in der App selbst (Ordner `kette` im Paket). Ist `stuetze_von` leer,
  rechnet der Planer am eigenen Standort mit diesem Code &ndash; dieselben Pr&uuml;fungen wie f&uuml;r den Code vom Rechner (Pfad, Gr&ouml;&szlig;e,
  Pr&uuml;fsumme), dieselben Schalter in `schreiber.json`; die Bedingung &bdquo;der eigene Rechner stellt es nicht&ldquo; entf&auml;llt, weil es keinen
  Rechner gibt. Was sonst vom Rechner k&auml;me, liegt dann im Konfigurationsordner der App: `eta.json` mit `{"url": "http://<kessel>:8080"}`
  (der W&auml;rmeplan liest damit die Heizzeiten des Holzkessels; ohne sie rechnet er ohne Fenster; gilt auch mit `stuetze_von`),
  `verbraucher_profile.json` (die gemessenen Profile der Ger&auml;te; ohne sie bleibt der letzte Stand) und `marken.json` mit
  `{"fassung": "MARKEN_V1", "an": ["ecoflow_ost_manager/LEISTUNG_OK"]}` (die Freigabe der Abgabeleistung des Zusatzakkus &ndash; dein Akt;
  ohne Datei ist sie aus; ab der &Uuml;bergabe ohne Rechner nimmst du die Freigabe zur&uuml;ck, indem du `marken.json` mit leerer Liste `an` ablegst). `rechner.json` mit `{"adresse": "<rechner>:8770"}` (legt die &Uuml;bergabe an): solange sie liegt, fragt die App diesen Rechner vor jedem Stellen, ob er selbst stellt &ndash; antwortet er nicht, stellt sie nicht. Erst wenn der Rechner ganz abgegeben ist (sein Motor aus), wird die Datei entfernt. Mit und ohne `stuetze_von` gilt `startwerte.json`: die Startwerte des Haushalts (typische Abst&auml;nde und Zeiten
  der Ger&auml;te, erste Sauna- und Urlaubsdaten; sie stehen nie im Paket) &ndash; ohne sie lernt der Haushalt von null. &bdquo;W&auml;rmepumpe anhalten&ldquo; gilt dann nur noch vom Motor der App. Eine erste &Uuml;bernahme der Zust&auml;nde
  von Hausakku und Ladeziel gibt es ohne Rechner nicht (eine erledigte gilt weiter). Fehlt der Ordner `kette` im Paket, l&auml;uft ohne
  `stuetze_von` kein Planer (wie 0.12.0). Stand in `kette_status.json` (Felder `stuetze.quelle` = `paket` und `eta`).
- **Ger&auml;te stellen** (neu in 0.15.0, nur ohne eigenen Rechner): der Name `geraete` in `schreiber.json` &ndash; die App f&uuml;hrt jede
  Minute den Ger&auml;te-Treiber f&uuml;r jedes Ger&auml;t, das der Standort mit Steller `ha_profil` beschreibt (Block `geraet` an einem Ding).
  Er liest F&uuml;hler und Regler &uuml;ber das Lesetor und schreibt nur &uuml;ber das Schreibtor, und das l&auml;sst nur die Schalter
  (ein/aus) und Zahlen (im Bereich des Ger&auml;ts) der Ger&auml;te durch. Ein Ger&auml;t stellt er erst, wenn (1) sein Stellweg-Test bestanden ist
  (der Knopf &bdquo;Schalt-Test&ldquo; am Ger&auml;t), (2) du es in der Seite &bdquo;nach Plan&ldquo; schaltest und (3) seine alte Regel in Home
  Assistant (Automation) aus ist &ndash; vorher rechnet er nur mit und schreibt in seinen Kanal, was er t&auml;te. &bdquo;Nicht nach Plan&ldquo; oder der
  Not-Aus: er stellt seine eigenen Werte zur&uuml;ck und schweigt. Stand in der Auskunft `stellwege` (Feld `geraete`) und im Motor (Feld
  `geraete`). **Ausschalten:** `geraete` aus `schreiber.json` nehmen (alle Ger&auml;te-Marker gehen weg) oder je Ger&auml;t
  der Knopf &bdquo;Ausschalten&ldquo;.
- **Anmeldung am Wechselrichter** (neu in 0.9.0): ist `gen24.json` eingerichtet, meldet sich die App alle 15 Minuten lesend am
  Wechselrichter an und nennt das Ergebnis in der Auskunft `stellwege` (`gruppe.anmeldeprobe`). Nach einer Ablehnung versucht sie es erst
  nach einem Neustart wieder. Laden des Hausakkus aus dem Netz gibt die App nur frei, wenn der Standort `"bausteine": {"netzladen": true}` erkl&auml;rt.
- **Auskunft im Heimnetz** (neu in 0.8.1): Port 8772 (nur lesen) ist nach der Installation nur im internen Netz von Home Assistant
  erreichbar. Liest ein eigener Rechner der Steuerung die App (Schatten, &Uuml;bergabe eines Stellwegs), in den Einstellungen der App
  unter Netzwerk bei 8772/tcp den Port 8772 eintragen; leer = wieder nur intern. Durch diesen Port geht nichts an Home Assistant und
  kein Zugang &ndash; er liefert nur die Auskunft: Plan, Stand je Stellweg, Zustand des Lesetors und die Zust&auml;nde, die der Planer im
  Schatten abgelegt hat. Docker bindet ihn auf allen Netzen von Home Assistant OS (auch VPN).
- **Hausakku und Ladeziel stellen** (neu in 0.8.0): dieselben Pr&uuml;fungen je Stellweg; dazu stellt der eigene Rechner keinen von beiden
  (kein Marker, kein Stellweg-Test, keiner seiner Takte startet ein Skript dieser Gruppe). Den Wechselrichter erreicht nur das Schreibtor:
  es allein kennt dessen Passwort &ndash; aus einer Datei `gen24.json` im Konfigurationsordner der App (Rechte 0600) mit
  `{"host": "<Adresse im Heimnetz>", "user": "customer", "passwort": "..."}`, die App reicht es ihm &uuml;ber eine Pipe; fehlt die Datei, ist
  sie f&uuml;r andere lesbar oder ung&uuml;ltig, ist die Gruppe nicht stellbar (Grund in der Auskunft). Das Tor l&auml;sst nur die Felder und
  Zeitfenster durch, die die Werkzeuge schreiben, und nur, solange der Stellweg scharf ist. Beim ersten scharfen Lauf &uuml;bernimmt die App
  einmal die Zust&auml;nde dieser Gruppe vom eigenen Rechner; ohne die Sicherung des Ger&auml;testands stellt sie den Hausakku nie.

### Ger&auml;te aus der Oberfl&auml;che (neu in 0.18.0)

- **Ger&auml;t &uuml;bernehmen:** der Assistent der Integration beschreibt das Ger&auml;t; &bdquo;&Uuml;bernehmen&ldquo; (nur Admin) legt es in der App an
  &ndash; ausgeschaltet, die App schaltet es noch nicht.
- **Testen:** &bdquo;Schalt-Test&ldquo; schaltet jeden Kontakt einmal &uuml;ber den echten Weg und stellt zur&uuml;ck (l&auml;uft in der App, auch am eingeschalteten
  Ger&auml;t; es pausiert dabei kurz). Der Stand steht am Ger&auml;t (l&auml;uft, bestanden, fehlgeschlagen mit Grund).
- **Einschalten:** erst nach bestandenem Test, mit eigener Best&auml;tigung. &bdquo;Ausschalten&ldquo; nimmt es zur&uuml;ck; &bdquo;Entfernen&ldquo; nur, wenn es ausgeschaltet
  ist (nur Ger&auml;te aus der Oberfl&auml;che; die Ger&auml;te des Standorts bleiben).
- **Anmeldung:** bei einem Haushaltsger&auml;t mit &bdquo;Start planen&ldquo; meldet jeder Nutzer einen Lauf an; die App h&auml;lt den Stecker aus bis zum
  g&uuml;nstigen Start und schaltet dann an. Ist der Lauf fertig, verschwindet die Anmeldung von selbst.
- **Einstellungen und Ziele:** je Feld Text, Hinweis, Bereich und die Quelle des Werts (Oberfl&auml;che, Rolle, Vorgabe).
- **Overlay:** alles davon steht in `anlage_app.json` im Standort-Ordner der App (mit der Sicherung der App; die letzten zehn St&auml;nde
  unter `sicherung_app/`). Bei jedem Start bildet die App daraus und aus dem Standort die Datei, die alle lesen; ohne die Datei ist alles wie
  vorher. Nimmt die Pr&uuml;fung des Standorts das Ergebnis nicht an, startet die App ohne das Overlay und sagt es im Protokoll. Ein
  App-Neustart ist nach einer &Auml;nderung nicht n&ouml;tig.

### Optionen

- `pruefstandort` (Standard: aus): die App nutzt ihren Pr&uuml;fstandort aus Attrappen und h&auml;lt ihn bei jedem Start
  aktuell. Aus: der eigene Standort aus dem Konfigurationsordner der App (`anlage.json`, dazu optional `waechter_namen.json`, die
  Tabelle des W&auml;chters); die App kopiert beide bei jedem Start in ihre Daten.
- `discovery` (Standard: an): aus = die App meldet sich nicht bei der Integration; in Home Assistant &auml;ndert sich nichts.
- `lan_probe` (frei lassen): `host:port` (mehrere mit Komma) f&uuml;r eine Messung beim Start &ndash; je Ziel ein
  Verbindungsaufbau ins Heimnetz, es wird nichts gesendet. Ergebnis im Protokoll.
- `stuetze_von` (frei lassen = seit 0.13.0 der Planer mit dem Code aus der App, nicht mehr &bdquo;aus&ldquo;; ganz aus nur am Pr&uuml;fstandort): `<rechner>:8770`, der Motor auf deinem eigenen Rechner im Heimnetz &ndash; eine private
  IPv4-Adresse (10.x, 172.16-31.x, 192.168.x) oder ein Name, Port 1-65535, ohne `http://`, ohne Pfad, ohne Zugangsdaten. Eine andere
  Angabe nimmt die App nicht an: sie l&auml;uft dann ohne Schatten und nennt den Grund im Protokoll (&bdquo;SCHATTEN VERWEIGERT&ldquo;).
  Am Pr&uuml;fstandort l&auml;uft der Schatten nie. Vor jedem Abgleich pr&uuml;ft die App die Adresse noch einmal (ein Name muss auf eine
  private Adresse zeigen, nie auf die App selbst oder Home Assistant) und folgt keiner Umleitung. **Ausschalten:** das Feld leeren und die
  App neu starten &ndash; dann holt die App nichts mehr vom Rechner; ab 0.13.0 rechnet der Planer mit dem Code aus der App weiter (siehe
  &bdquo;Ohne eigenen Rechner&ldquo;). Die Ordner `kette` und `lesetor` in den Daten der App bleiben liegen (sie gehen mit in die Sicherung).

- **Schl&uuml;ssel (ab 0.18.1):** an einem Standort ohne eigenen Rechner (im Konfigurationsordner der App weder `.motor_schluessel` noch
  `rechner.json`) legt die App den Schl&uuml;ssel des Schreibwegs beim ersten Start selbst an (`eigen.schluessel` in ihren Daten, nicht in der
  Sicherung) und gibt ihn mit ihrer Meldung an Home Assistant; die Integration (ab 1.15.1) legt daraus `/config/energiesteuerung/.motor_schluessel`
  an. Nach einer Neuinstallation der App entsteht ein neuer Schl&uuml;ssel; die Integration holt ihn beim n&auml;chsten Befehl von selbst.
  Ausnahme Not-Aus: er fragt die Meldung der App nur, wenn die Datei fehlt. Liegt nach einer Neuinstallation noch der alte Schl&uuml;ssel,
  lehnt die App einen Not-Aus ab, bis ein anderer Befehl (etwa &bdquo;Konfigurieren&ldquo; &rarr; Ger&auml;te) den Schl&uuml;ssel erneuert hat &ndash;
  nach einer Neuinstallation also einmal einen anderen Befehl geben.

- **Plan nach einer &Auml;nderung (ab 0.18.2):** nach &bdquo;&Uuml;bernehmen&ldquo;, &bdquo;Entfernen&ldquo;, &bdquo;Einschalten&ldquo; oder
  &bdquo;Ausschalten&ldquo; eines Ger&auml;ts und nach &Auml;nderungen an Zielen oder Einstellungen rechnet die App sofort einen neuen Plan (nicht in
  den Minuten 7 bis 9 jedes Viertels &ndash; dort rechnet sie ohnehin). Ein neues Ger&auml;t wirkt damit nach etwa einer Minute. Ab 0.19.0 gilt
  das auch nach dem Anmelden oder Abmelden eines Haushaltsger&auml;ts. Ab 0.20.0 gilt die &Auml;nderung erst als eingeplant, wenn ein Lauf des
  Planers einen g&uuml;ltigen Plan bringt; sonst rechnet die App noch einmal (h&ouml;chstens zwei L&auml;ufe je &Auml;nderung, danach gilt der
  Plan des n&auml;chsten Viertels und das Protokoll nennt &bdquo;PLAN NACH GERAET: Lauf ohne guten Plan&ldquo;).
- **Selbsttest (ab 0.19.0):** liegt ein Ger&auml;t gerade in seiner Mindestpause und endet sie in h&ouml;chstens 10 Minuten, wartet der Test
  und schaltet danach (die Testdauer verschiebt sich um die Wartezeit); eine l&auml;ngere Pause lehnt ihn mit Grund ab. Am Ger&auml;t steht je
  Schritt ein Klartext: wartet, l&auml;uft, vorbei, fertig oder abgelehnt mit Grund.
- **Speicher-Schutz (ab 0.19.0):** ein Zusatzakku liefert nie unter seine Schutzgrenze (Einstellung, Vorgabe 20 %). Mit eingeschaltetem
  Ladeschalter (ein Zwischenstecker vor dem Netzeingang des Speichers, als Ger&auml;t &bdquo;Ladeschalter&ldquo; im Assistenten angelegt, getestet,
  eingeschaltet) l&auml;dt die Steuerung ihn in g&uuml;nstigen Stunden nach, sofort nur kurz vor dem Leerlaufen. Die drei Grenzen dazu
  stehen auf der Seite &bdquo;Das gilt in deinem Haus&ldquo;. Ohne Ladeschalter sagt der Status &bdquo;Nachladen nicht m&ouml;glich: kein Ladeschalter&ldquo;.

### Startpr&uuml;fung

Vor dem Start pr&uuml;ft die App den Standort. Sie verweigert den Start (Protokoll &bdquo;VERWEIGERT&ldquo;, die App endet mit
Fehler), wenn ein Stellweg nicht als &bdquo;nicht scharf&ldquo; eingetragen ist (mit Grund), oder in den Daten der App eine
Freigabe-Markierung, ein Stellweg-Test oder ein Schl&uuml;ssel des Schreibwegs liegt (ab 0.18.1 erlaubt: der eigene Schl&uuml;ssel der App an
einem Standort ohne eigenen Rechner, siehe unten). Dazu je Art des Standorts:

- Pr&uuml;fstandort aus Attrappen: jede Entity eine Attrappe, jede Adresse eine Beispieladresse.
- Eigener Standort: nur im Leselauf (`betrieb` leselauf, `selbsttest_geraete` false in den Einstellungen des Motors), keine
  Ger&auml;teadresse (`adressen` leer, keine IP und keine URL in `anlage.json`), Mitschnitt h&ouml;chstens 300 MB. Der Motor fragt
  dann kein Ger&auml;t direkt, nur Home Assistant &ndash; und nur lesend.

### Daten

- Der Datenordner der App ist die Wahrheit und kommt mit in die Sicherung der App: Standort, Einstellungen des Motors,
  Laufprotokoll, Mitschnitt der Messwerte (h&ouml;chstens 300 MB, h&ouml;chstens 60 Tage; &auml;ltere Tage gehen zuerst).
- Der Konfigurationsordner der App (`/addon_configs/<Kennung der App>/`) h&auml;lt den eigenen Standort (dazu optional `evcc.json` und `gen24.json`);
  die App liest ihn nur.
- Der Katalog (welche Ger&auml;te und Rollen es gibt) geh&ouml;rt zur App und wird bei jedem Start aktuell gehalten.
- Der Zugang zu Home Assistant (&uuml;ber den Supervisor) wird bei jedem Start neu geschrieben, ist nur f&uuml;r die App
  lesbar und nicht Teil der Sicherung.
- Der Schl&uuml;ssel des Motors der App (seit 0.7.2) ebenso: nicht Teil der Sicherung, bei jedem Start aus dem Konfigurationsordner neu.
- Den Konfigurationsordner von Home Assistant sieht die App seit 0.6.0 nicht mehr (vorher nur lesend f&uuml;r eine Messung).
- Der Motor antwortet nur im internen Netz. Lesen darf dort jeder, nur das Protokoll braucht den Schl&uuml;ssel der App; &auml;ndern (&uuml;bernehmen, testen, ein- und ausschalten) nur, wer diesen Schl&uuml;ssel hat. Die Integration hat ihn.
- Schatten: der Planer arbeitet in einem eigenen Ordner der App-Daten (`kette`), getrennt vom Motor; sein Stand steht in
  `kette_status.json`. Die Auskunft des Lesetors (Plan, Stand, abgelegte Schreibversuche) ist wie der Motor nur im internen Netz
  erreichbar und nur lesend.

### Protokoll (neu in 0.22.0)

- Ordner `protokoll/` in den Daten der App: je Quelle (`app`, `motor`, `lesetor`, `schreibtor`, `waechter` und je Skript der Kette, des Kerns, der
  Leser und der Ger&auml;te) eine Datei pro Tag; jede Zeile `Zeit Lauf-Kennung Text`, je Lauf die Marken `=== LAUF <Kennung> start` und
  `=== LAUF <Kennung> ende rc=.. dauer=..`, dazu `=== START`/`=== STOPP` der App. Abgeschlossene Tage gepackt (`.log.gz`).
- H&ouml;chstens 100 MB und 30 Tage; das &Auml;lteste geht zuerst, jede K&uuml;rzung steht als Zeile `=== GEKUERZT` in der Quelle `protokoll`. Eine
  Quelle, die an einem Tag mehr als 16 MB schreibt, wird bis Mitternacht gedrosselt (eine Zeile `GEDROSSELT`, am n&auml;chsten Tag die Zahl).
- Die Logs der Skripte bleiben wie bisher; wird eines zu gro&szlig;, steht oben eine Zeile `GEKUERZT` (vorher still).
- Herunterladen &uuml;ber die Integration (ab 1.19.0, &bdquo;Protokoll herunterladen&ldquo;): der Motor packt auf Anfrage mit dem Schl&uuml;ssel
  (`GET /api/v1/protokoll`) die Tage, Zust&auml;nde, Pl&auml;ne, was sie verstellt hat (`stellt/`), Standort, Lauf-Logs, Mitschnitte der j&uuml;ngsten Tage und die Fassungen aller
  Code-Dateien mit Pr&uuml;fsumme; Zugangsdateien nie, bekannte Geheimnisse geschw&auml;rzt, Namen und
  genauer Standort weggelassen. Schalter `PROTOKOLL` in `start.py` und `motor/motor.py`.
