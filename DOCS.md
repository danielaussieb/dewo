# DEWO Energiesteuerung &ndash; Anleitung

Energie- und W&auml;rme-Optimierer f&uuml;r Home Assistant. Diese Anleitung gilt f&uuml;r die Fassung 0.77.0 (App) mit der Integration 1.74.0 aus
demselben Repository. Sie ist f&uuml;r jemanden geschrieben, der die Steuerung bei sich einrichtet, ohne dass ein anderer Zugang zu
seinem Home Assistant hat. An einem fremden Standort ist diese Fassung ein **Pilot**.

## Voraussetzungen

- Home Assistant OS (mit Apps, fr&uuml;her &bdquo;Add-ons&ldquo;) auf einem Ger&auml;t mit 64-Bit-ARM oder x86-64.
  Home Assistant Green, Raspberry Pi 4 oder 5 mit mindestens 2 GB Arbeitsspeicher und jeder halbwegs neue PC reichen. Ein Raspberry Pi 3 reicht nicht, er hat zu wenig
  Arbeitsspeicher. Ist Dein Rechner f&uuml;r Deine Anlage zu langsam, sagt es Dir die App im Systemcheck.
- Home Assistant 2026.11 oder neuer; empfohlen 2026.12.2 oder neuer.
- Ein Konto mit Administrator-Rechten f&uuml;r Installation und Einrichtung. Die Seite &bdquo;Strom + W&auml;rme&ldquo;, &bdquo;Anhalten&ldquo; und
  &bdquo;Protokoll herunterladen&ldquo; gehen auch ohne Admin-Rechte.
- F&uuml;r die Integration &uuml;ber den Marketplace: ein GitHub-Konto (kostenlos). Ohne GitHub-Konto geht es von Hand (Schritt 3b).
- evcc brauchst du nur, wenn ein Auto mit deiner Sonne oder billigem Strom laden soll: Das Laden &uuml;bernimmt immer evcc. F&uuml;r alles andere ist es nicht n&ouml;tig. Du kannst es auch sp&auml;ter bekannt machen.
  Die evcc-Integration f&uuml;r Home Assistant brauchst Du daf&uuml;r nicht: Fehlt sie, fragt die Einrichtung nach der Adresse von evcc und liest Auto,
  Hausakku, Netz und PV dort selbst. Ist sie da, gelten ihre Werte.
- Ein MQTT-Broker ist nicht n&ouml;tig. Kennt Home Assistant beim ersten Start schon einen, meldet die App ihre Werte dar&uuml;ber, sonst
  direkt an Home Assistant. Kommt sp&auml;ter ein Broker dazu, bleibt sie beim ersten Weg, damit kein Wert doppelt erscheint.
- Mit evcc gilt: evcc l&auml;dt die Autos nach den Zielen, die Du in evcc einstellst. Auf Wunsch sagt die App evcc, wann Hausakku
  und W&auml;rmepumpe Vorrang haben. Das w&auml;hlst Du bei der Frage &bdquo;Wer soll die Wallbox steuern?&ldquo; (sp&auml;ter: Konfigurieren &rarr; Wer die
  Wallbox steuert); danach kommt der Schalt-Test &bdquo;Autoladen abstimmen&ldquo;. Dann gilt: vor dem Start der W&auml;rmepumpe h&auml;lt evcc so viel Sonne f&uuml;rs Haus frei
  (h&ouml;chstens die Einstellung &bdquo;evcc: h&ouml;chstens so viel Leistung &hellip;&ldquo;), und unter dem Ladestand, den der Plan braucht, hat der Hausakku
  Vorfahrt vor dem Auto. Die Werte, die Du selbst in evcc eingestellt hast, bleiben die Grundlage und kommen zur&uuml;ck, wenn du &bdquo;Autoladen abstimmen&ldquo; ausschaltest.
  Aus- und wieder einschalten kannst Du es unter Konfigurieren &rarr; Ger&auml;te.
- Ist die W&auml;rmepumpe in evcc eingerichtet, kann die App sie auch dar&uuml;ber freigeben (&bdquo;Wie schaltet die App die W&auml;rmepumpe?&ldquo;). evcc kann sie nur
  freigeben, nicht sperren. Deshalb steht dieser Weg nur da, wenn sie Strom aus dem Netz nehmen darf.
  Stehen in evcc mehrere W&auml;rmeerzeuger, zum Beispiel Heizung und Warmwasser, fragt das &Uuml;bernehmen, welcher die W&auml;rmepumpe ist; nur den schaltet die App.

## In drei Schritten

1. **Integration laden:** [Integration im Marketplace &ouml;ffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=danielaussieb&repository=dewo&category=integration) &rarr; Herunterladen &rarr; Home Assistant neu starten.
2. **Hinzuf&uuml;gen:** Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr; Integration hinzuf&uuml;gen &rarr; &bdquo;DEWO Energiesteuerung&ldquo;. Fehlt die App noch, fragt sie dich
   und installiert und startet sie dann selbst. Das dauert je nach Ger&auml;t einige Minuten.
3. **Einrichten:** &bdquo;Einrichtung &ouml;ffnen&ldquo; f&uuml;hrt zu den Fragen zu deinem Haus. Auf jeder Seite geht es mit &bdquo;Zur&uuml;ck&ldquo; wieder einen Schritt zur&uuml;ck.

Du kannst auch mit der App beginnen: [App-Repository hinzuf&uuml;gen](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fdanielaussieb%2Fdewo) &rarr; &bdquo;DEWO Energiesteuerung&ldquo; installieren &rarr; Starten. Dann zeigt dir Home Assistant
als Benachrichtigung den jeweils n&auml;chsten Schritt, bis beides da ist.

Danach steht die Seite **&bdquo;Strom + W&auml;rme&ldquo;** in der Seitenleiste. Die Schritte im Einzelnen:

## App installieren

Das macht die Integration auf Wunsch selbst. Von Hand geht es so:

1. Einstellungen &rarr; Apps &rarr; App-Store &rarr; Men&uuml; (drei Punkte oben rechts) &rarr; **Repositories** &rarr;
   `https://github.com/danielaussieb/dewo` eintragen &rarr; Hinzuf&uuml;gen.
2. Im App-Store &bdquo;DEWO Energiesteuerung&ldquo; &ouml;ffnen &rarr; **Installieren**. Das Ger&auml;t baut die App dabei selbst; das dauert je nach Ger&auml;t
   eine halbe bis einige Minuten.
3. **Starten.** Im Reiter **Protokoll** der App steht nach etwa einer Minute &bdquo;Motor lebt&ldquo;.

## Integration installieren

**3a &Uuml;ber den Marketplace (mit GitHub-Konto):**

1. Einstellungen &rarr; **Marketplace**. Beim ersten Mal den Hinweis best&auml;tigen. F&uuml;r eigene Repositories will der Marketplace ein verbundenes
   GitHub-Konto: er zeigt einen Code, den du auf github.com eingibst (er bekommt keinen Zugriff auf private Repositories).
2. Oben rechts **&bdquo;&Uuml;ber Link hinzuf&uuml;gen&ldquo;** &rarr; `https://github.com/danielaussieb/dewo` &rarr; als Typ **Integration** w&auml;hlen &rarr; Hinzuf&uuml;gen.
3. &bdquo;DEWO Energiesteuerung&ldquo; &ouml;ffnen &rarr; **Herunterladen**. Danach Home Assistant neu starten, wenn er es anbietet.

**3b Von Hand (ohne GitHub-Konto):** den Ordner `custom_components/energiesteuerung` aus diesem Repository nach
`/config/custom_components/energiesteuerung` kopieren (zum Beispiel mit der App &bdquo;Samba share&ldquo; oder &bdquo;Studio Code Server&ldquo;), dann
Home Assistant neu starten. Ein Update geht dann genauso von Hand.

## Best&auml;tigen und ansehen

Unter Einstellungen &rarr; Ger&auml;te &amp; Dienste steht **&bdquo;DEWO Energiesteuerung gefunden&ldquo;** (die App meldet sich selbst). Best&auml;tigen. Danach steht
die Seite **&bdquo;Strom + W&auml;rme&ldquo;** in der Seitenleiste &ndash; bis zur Einrichtung zeigt sie Beispielwerte. Daran siehst du, dass App und Integration
zusammen laufen.

## Einrichtung: was der Dialog fragt

Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; oben auf **&bdquo;Einrichtung&ldquo;** tippen (nur Administratoren), dann **&bdquo;Einrichtung beginnen&ldquo;**. Dieselbe Seite &ouml;ffnet sich unter Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr;
DEWO Energiesteuerung &rarr; **Konfigurieren**. Du gehst mit &bdquo;Weiter&ldquo; und &bdquo;Zur&uuml;ck&ldquo; durch die Seiten:

1. **Dein Haus** &ndash; kurze Fragen, je Seite ein Thema: Heizung, Warmwasser und Speicher, Strom, Strom f&uuml;r die W&auml;rmepumpe. Es kommt nur, was zu deinen Antworten passt.
   Was die Einrichtung in Home Assistant gefunden hat, steht schon da; bei &bdquo;Wei&szlig; ich nicht&ldquo; plant die App diesen Teil nicht.
2. **Stimmt das so?** &ndash; ein Bild deines Hauses, so wie die App es versteht. Durchgezogen hei&szlig;t: damit plant sie. Gestrichelt: das zeigt sie nur.
   Stimmt etwas nicht oder fehlt etwas, sagst du es dort. Danach kommt nur noch, was zu deinem Haus n&ouml;tig ist, auch **wer was schaltet**:
   niemand (die App plant nur), die App selbst oder evcc. L&auml;uft evcc bei dir, steht es an der Wallbox schon da.
3. **Werte zuordnen** &ndash; je Gruppe eine Seite (Strom, Speicher, Auto, W&auml;rme je Teil, Ger&auml;te, Umgebung, Steuerung). Vorbelegt ist der beste
   Vorschlag aus deinem Home Assistant, aber nur, wenn er zum Feld passt; nach den Vorschl&auml;gen bietet jedes Feld alle passenden Entit&auml;ten an.
   Zuerst kommen die Pflichtfelder, das Freiwillige steht eingeklappt darunter. &Uuml;berspringst du etwas, bleibt es am Teil als offen stehen. Jede Auswahl zeigt den Live-Wert mit Einheit. Unter jedem Feld steht, welcher Wert hingeh&ouml;rt, mit Beispiel
   und einem Ausweg, wenn dein Home Assistant ihn so nicht hat. Fehlt ein PV-Tagesz&auml;hler, fragt
   die Einrichtung, ob sie ihn als Helfer anlegen soll (nur nach Ja). Zeigt dein Akku Laden und Entladen in einem Wert, fragt sie, was Plus hei&szlig;t; daf&uuml;r legt sie nichts an.
   Gibt es einen Wert in deinem Haus nicht, w&auml;hlst du **&bdquo;Gibt es bei mir nicht&ldquo;**. F&auml;llt dadurch ein ganzer Teil weg, sagt es der Dialog
   sofort; womit die App sonst stattdessen rechnet, steht in der Zusammenfassung am Ende. Die Antwort bleibt gemerkt und steht unter &bdquo;Alles
   noch einmal durchgehen&ldquo; wieder da. Ohne dynamischen Strompreis gen&uuml;gt der feste Preis
   von deiner Rechnung; liefert dein Preis-Sensor B&ouml;rsenpreise, fragt die Einrichtung nach Aufschlag und Mehrwertsteuer. Mit Akku
   braucht sie seine nutzbare Gr&ouml;&szlig;e in kWh (steht im Datenblatt). Kennst du sie oder den Strompreis nicht, rechnet die App vorerst mit 5 kWh und 37 Cent; der Abschluss sagt es. Soll die App ein Ger&auml;t stellen und fehlt
   ihr daf&uuml;r ein Wert, fragt sie danach; bleibt er leer, plant sie nur, und der Abschluss sagt es.
4. **Solar-Prognose** &ndash; du w&auml;hlst, woher sie kommt: aus deinen Modulfl&auml;chen (kWp, Neigung, Himmelsrichtung; die App rechnet mit dem Wetter),
   aus evcc, aus dem Energie-Dashboard von Home Assistant oder aus eigenen Sensoren (zum Beispiel Solcast). Angeboten wird nur, was f&uuml;r heute und morgen
   Werte je Stunde liefert; was nicht reicht, steht mit Grund darunter. Fehlt in deiner Prognose gerade ein Dach, sagt es die Seite.
5. **Preis und Verbrauch** &ndash; Zahlen, die die Steuerung nicht messen kann; ein leeres Feld hei&szlig;t &bdquo;nicht angegeben&ldquo;.
   Kommt dein dynamischer Preis von Tibber oder einem anderen Sensor, steht das dabei, und ein Preis ist nicht einzutragen. Die Einrichtung zeigt die Preiskurve f&uuml;r heute und morgen. Kennt dein Sensor nur den Preis von jetzt, sagt sie es; bei Tibber holt sie sich die Preise dann selbst aus der Tibber-Integration.
   **Haushaltsstrom im Jahr** ist, was alle Ger&auml;te zusammen verbrauchen, egal ob aus dem Netz oder von der PV, ohne W&auml;rmepumpe, Heizstab und Auto; danach z&auml;hlt, was die App misst.
   Beim Warmwasser fragt sie die **Mindesttemperatur** (30 bis 60 &deg;C, ohne Angabe 45 &deg;C): bis dahin reicht das Warmwasser laut Plan.
   Plant die App deine Heizung mit (W&auml;rmepumpe oder Holz), fragt sie den **Verbrauch der Heizung** im letzten Jahr in der Einheit der Rechnung (Gas, &Ouml;l, Pellets, Holz,
   Fernw&auml;rme, Strom der W&auml;rmepumpe) oder Wohnfl&auml;che und Baujahr. Vor dem Weiter steht da, was die App daraus rechnet. Leer hei&szlig;t: ein &uuml;bliches Haus.
6. **Abschluss** &ndash; drei Zeilen: was die App kennt, was noch fehlt, wie es weitergeht; alles andere steht unter &bdquo;Einzelheiten&ldquo;. &bdquo;Weiter&ldquo; speichert nur den **Entwurf** &ndash; an der Steuerung &auml;ndert sich dadurch
   noch nichts. Danach kommst du gleich zum &Uuml;bernehmen.

**Heizung:** auf der ersten Seite kreuzt du alles an, was heizt (mehrere Haken gehen). Gas, &Ouml;l, Pellets und Fernw&auml;rme plant die
App nicht mit; sie stehen gestrichelt im Bild, und die App rechnet damit, dass sie da sind. Warmwasser und Ger&auml;te plant sie trotzdem.

**Elektrische Heizung (Nachtspeicher, Infrarot, Konvektor, Klimager&auml;t):** nach der Einrichtung legst du jede Heizung mit &bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; an.
Die Nachtspeicherheizung l&auml;dt dann in den g&uuml;nstigsten Stunden f&uuml;r den n&auml;chsten Tag; hat deine Heizung eigene Ladezeiten, l&auml;dt sie nur darin.
Eine Raumheizung h&auml;lt die Wunschtemperatur (am Schalter mit Raumf&uuml;hler die, die du eintr&auml;gst; am Thermostat die, die dort eingestellt ist) und heizt
h&ouml;chstens um die Grad vor, die du erlaubst, wenn die Sonne scheint oder der Strom bald teurer wird.
Wie viel W&auml;rme der Raum braucht, sch&auml;tzt die App aus der Heizleistung. Mit einer Leistungsmessung lernt sie es nach einigen Tagen genau.
Am Schalter stellst du unter &bdquo;Wann soll sie heizen?&ldquo; ein, dass sie nur heizt, wenn es drau&szlig;en kalt ist. Soll sie nur mit PV-&Uuml;berschuss laufen, geht das auch ohne Raumtemperatur.
H&auml;ngen zwei Heizk&ouml;rper an einem Eintrag, machst du daraus unter dem Ger&auml;t mit **&bdquo;In zwei Heizk&ouml;rper aufteilen&ldquo;** zwei Ger&auml;te mit eigenen Werten. Danach sind beide aus, bis du je Heizk&ouml;rper den Schalt-Test gemacht und ihn eingeschaltet hast.
Nimm hier keine Thermostate an Heizk&ouml;rpern der Zentralheizung. Lass die App nur Heizungen schalten, die ohne Aufsicht laufen d&uuml;rfen: kein Heizl&uuml;fter neben Vorh&auml;ngen oder M&ouml;beln.

**Fronius Ohmpilot direkt:** auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Meldungen und Zug&auml;nge&ldquo; &rarr; &bdquo;Ohmpilot direkt verbinden&ldquo; tr&auml;gst du seine Adresse im Heimnetz ein. Danach siehst du
Leistung, Temperatur und Energie. Gestellt wird erst, wenn du am Ger&auml;t &bdquo;Leistung stellen&ldquo; einschaltest **und** den Ohmpilot am Wechselrichter getrennt hast; solange noch jemand anders regelt, liest die App nur.
Danach regelt der Wechselrichter den Heizstab nicht mehr: ohne laufende App bleibt er aus. L&auml;sst sich der letzte Wert nicht auf 0 stellen, meldet Home Assistant das.

**Heizstab, den der Wechselrichter regelt:** soll der Wechselrichter den Heizstab weiter regeln, l&auml;sst du &bdquo;Leistung stellen&ldquo; aus und den Ohmpilot am Wechselrichter verbunden. Unter
&bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; w&auml;hlst du dann &bdquo;Heizstab, den der Wechselrichter regelt &ndash; die App sperrt nur&ldquo;. Die App sperrt ihn, solange Auto oder W&auml;rmepumpe den Sonnenstrom brauchen, und gibt ihn danach
wieder frei. Beim direkt verbundenen Ohmpilot nimmst du daf&uuml;r seinen Schalter **&bdquo;Heizen erlaubt&ldquo;**, bei anderen Reglern einen eigenen Schalter. Bis du das Ger&auml;t anlegst und einschaltest, fasst die App ihn nicht an.

**Heizkurve:** die Einrichtung fragt, ob die App mit der Heizkurve deiner Heizung rechnen soll. Dann wei&szlig; sie genauer, wie warm das Heizwasser
im Pufferspeicher sein muss. Verstellt wird die Heizkurve nicht, das kann die App in einem neuen Haus noch nicht. W&auml;hle &bdquo;Ja&ldquo; nur, wenn der Heizungsregler
seine Heizkurve in Home Assistant zeigt; im Zweifel &bdquo;Nein&ldquo;. Bei &bdquo;Nein&ldquo; entfallen alle Fragen zur Heizkurve. Willst du die W&auml;rmepumpe
&uuml;ber eine Verschiebung der Heizkurve (Shift, Niveau) mehr oder weniger heizen lassen, w&auml;hlst du diese Zahl bei der W&auml;rmepumpe aus.

**Warmwasser und Speicher:** Ein Pufferspeicher h&auml;lt Wasser f&uuml;r die Heizung, ein Warmwasserspeicher (Boiler) das Wasser zum Duschen und Sp&uuml;len. Ein Kombispeicher macht
beides in einem Ger&auml;t. Beim Warmwasser gibt es daf&uuml;r zwei Antworten: &bdquo;Aus dem Pufferspeicher, ohne eigenen Warmwasserspeicher (Kombispeicher oder Frischwasserstation)&ldquo; und &bdquo;Heizung oder Fernw&auml;rme, mit eigenem Warmwasserspeicher&ldquo;; dann fragt die
Einrichtung, was ihn heizt. Einen Heizstab kreuzt du an derselben Stelle an; in welchem Speicher er steckt, fragt sie nur, wenn es zwei gibt. Beim Kombispeicher fragt sie, wie viele Personen im Haus wohnen. L&auml;dt die W&auml;rmepumpe den Pufferspeicher
auf weniger als 50 &deg;C, wird das Warmwasser nicht 45 &deg;C warm; das sagt die Einrichtung.

**Temperaturf&uuml;hler am Pufferspeicher:** Einer reicht, am besten oben. Mit einem zweiten unten rechnet die App genauer, bis zu f&uuml;nf nimmt sie. Zwischen den F&uuml;hlern rechnet sie selbst mit, wie weit das warme Wasser
nach unten reicht: was das Haus holt, was W&auml;rmepumpe, Kessel und Solarthermie bringen. Jeder F&uuml;hler berichtigt die Rechnung. Auf der Kachel steht, wie viel W&auml;rme darin ist und wie genau die App das wei&szlig;, etwa &bdquo;&plusmn;&nbsp;5&nbsp;kWh&ldquo;.
Wei&szlig;t du, wie hoch ein F&uuml;hler sitzt, tr&auml;gst du es unter Konfigurieren in Prozent ein (0 = ganz unten, 100 = ganz oben). Ohne Angabe nimmt sie an, dass die F&uuml;hler gleichm&auml;&szlig;ig verteilt sind.

**Warmwasser-W&auml;rmepumpe:** Das ist ein eigenes Ger&auml;t nur f&uuml;rs Duschwasser, oft mit eingebautem Speicher. Du kreuzt sie beim Warmwasser an, auch wenn Gas oder &Ouml;l das Haus heizt. Danach fragt die Einrichtung,
ob die App sie schalten soll, und f&uuml;hrt dich daf&uuml;r zum Einrichten des Ger&auml;ts. Bis dahin steht im Bild &bdquo;noch einrichten&ldquo;. Wie die App dann l&auml;dt, steht unter &bdquo;Warmwasserspeicher vorausplanen&ldquo;.

**E-Auto ohne steuerbare Wallbox:** ein Ladekabel an der Steckdose kann die App nicht schalten. Misst ein Zwischenz&auml;hler das Laden, tr&auml;gst du ihn
als Ladeleistung ein; dann rechnet der Plan das Laden mit. Ohne ihn fehlt es im Plan. Nach zwei Ladungen sch&auml;tzt die App w&auml;hrend des Ladens, wie lange es noch
dauert, und plant Akku und Haushaltsger&auml;te darum herum; im Text steht dann &bdquo;gesch&auml;tzt&ldquo;. Besser ist eine steuerbare Wallbox: erst damit l&auml;dt das Auto mit
deiner Sonne. Kommt sie sp&auml;ter dazu, richtest du sie in evcc ein und w&auml;hlst unter &bdquo;Alles noch einmal durchgehen&ldquo; statt des Ladekabels die Wallbox.

**Zwei Autos an einer Wallbox:** kennt evcc mehrere Autos, aber nur einen Ladepunkt, sagt die App, wann nach der laufenden Ladung noch Sonne f&uuml;r das andere Auto
&uuml;brig ist und wenn eins bis zu einer Uhrzeit geladen sein soll, aber nicht steckt. Umstecken musst du selbst.

**Schaltet noch etwas anderes deine Ger&auml;te?** Zum Beispiel ein Energiemanager oder eine Steuerbox des Netzbetreibers (&sect; 14a). Die Einrichtung fragt nicht danach und nimmt an, dass es nichts
gibt. Hast du so etwas, tr&auml;gst du es auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Ger&auml;te&ldquo; &rarr; &bdquo;Wer schaltet was&ldquo; ein; die App plant das Ger&auml;t dann nur und schaltet es nicht.

**Z&auml;hler andersherum:** f&uuml;r die App hei&szlig;t Plus beim Netzz&auml;hler &bdquo;Strom kommt aus dem Netz&ldquo; und bei der PV &bdquo;Erzeugung&ldquo;. Manche Z&auml;hler
melden es umgekehrt. Die Einrichtung sieht sich den Verlauf der letzten 14 Tage an; ist er nicht eindeutig, fragt sie und sagt, wie du es selbst
pr&uuml;fst (Wasserkocher einschalten). Hast du Bezug und Einspeisung als zwei Sensoren, w&auml;hlst du beide zusammen. &Auml;ndern kannst du es sp&auml;ter auf der Seite &bdquo;Einrichtung&ldquo;
unter &bdquo;Dein Haus&ldquo; beim jeweiligen Teil.

**Tag- und Nachtpreis:** W&auml;hlst du beim Stromvertrag den Tag- und Nachttarif, fragt die Einrichtung beide Preise und von wann bis wann der Nachtpreis gilt. Gilt er am Wochenende
den ganzen Tag, kreuzt du das an. Die App legt Laden und Haushaltsger&auml;te dann in die billigere Zeit.

**Zeitvariables Netzentgelt (Modul 3):** Wer das bei seinem Netzbetreiber gew&auml;hlt hat, tr&auml;gt es auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Dein Haus&ldquo; &rarr; &bdquo;Teil hinzuf&uuml;gen oder &auml;ndern&ldquo; ein: Standard-, Hoch- und
Niedrigtarif in Cent, die Zeiten und die Monate, in denen sie gelten. Alles steht auf dem Preisblatt des Netzbetreibers. Die erste Einrichtung fragt nicht danach. Zusammen mit einem Tag- und Nachtpreis
rechnet die App es nicht.

**Einspeisung:** Darf deine Anlage nur begrenzt einspeisen oder bekommst du bei negativem B&ouml;rsenpreis nichts, tr&auml;gst du das auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Strom und Tarif&ldquo; beim
Strom ein. Die App legt Ger&auml;te dann in die Mittagssonne und h&auml;lt dem Akku daf&uuml;r Platz frei, wenn sie seine Ladeleistung begrenzen kann. Ein leeres Feld hei&szlig;t: keine Grenze.

**Mehrere Akkus:** Zeigen zwei Akkus ihre Leistung einzeln und gibt es keinen Gesamtwert, steht die Summe zur Wahl. Am Ende rechnet die Einrichtung nach, wie viel dein Haus gerade verbraucht; kommt dabei etwas
Unm&ouml;gliches heraus, sagt sie, was wahrscheinlich andersherum z&auml;hlt.

**Akku am Hybrid-Wechselrichter:** Den Verbrauch deines Hauses kennt die App dort schon aus dem Ausgang des Wechselrichters. Laden und Entladen braucht sie trotzdem, um die Kosten mit und
ohne Steuerung zu vergleichen. Darum fragt die Einrichtung nach dem Wert; die Antwort ist freiwillig und l&auml;sst sich sp&auml;ter unter &bdquo;Dein Haus&ldquo; beim Akku nachtragen.

**Sp&auml;ter etwas &auml;ndern:** Einzelne Dinge &auml;nderst du auf der Seite &bdquo;Einrichtung&ldquo; (siehe &bdquo;Anlage &auml;ndern&ldquo;). Ganz unten steht dort auch
**Alles noch einmal durchgehen**. Das zeigt den Stand von heute, dazu nur Felder, die n&ouml;tig sind; freiwillige Sensoren tr&auml;gst du auf der Seite &bdquo;Einrichtung&ldquo; nach. Zahlen, die du nicht angegeben hast, stehen als angenommen da. &Auml;nderst du nur einen Teil, bleibt alles andere, wie es ist. Kennt Home
Assistant einen eingerichteten Sensor gerade nicht (zum Beispiel nach einem Neustart), steht er weiter in seinem Feld, und der Abschluss nennt
ihn. Gibt es ihn nicht mehr, w&auml;hlst du dort den neuen. F&auml;llt mit deiner &Auml;nderung etwas weg, das heute l&auml;uft, steht es im Abschluss ganz oben. Wartet
noch ein gesendeter Entwurf auf das &Uuml;bernehmen, sagt es die erste Seite.

**Warmwasser:** die Kachel Warmwasser auf der Seite &bdquo;Strom + W&auml;rme&ldquo; sagt, bis wann das Warmwasser laut Plan reicht (&bdquo;reicht bis Mo
19:34&ldquo;), ob es schon zu kalt ist, und &bdquo;Holz n&ouml;tig&ldquo;, wenn nur der Holzkessel es rechtzeitig wieder warm bekommt. Gibt es einen Holzkessel,
der zuerst das Warmwasser l&auml;dt, plant die Steuerung Holz auch f&uuml;r das Warmwasser.

**Tageswerte und Verlauf:** Die Kacheln im Anlagenbild zeigen, was heute bezogen, eingespeist, erzeugt und verbraucht wurde, wie lange die W&auml;rmepumpe lief und was der Plan noch
erwartet. Eine Kachel antippen zeigt die letzten sieben Tage und den Verlauf &uuml;ber 24 Stunden oder 3 Tage. Alles kommt aus den Messwerten, die du eingerichtet hast. Fehlen an einem Tag Werte, steht ein Stern an der Zahl.

**Heizkessel f&uuml;r Heizung und Warmwasser:** Meldet deine Gas-, &Ouml;l- oder Pelletheizung, ob sie gerade das Warmwasser heizt, kannst du diesen Messwert bei ihr zuordnen (freiwillig). Das Anlagenbild zeigt dann, wohin sie heizt. Das Feld gibt es, wenn das Warmwasser einen eigenen Speicher hat; eine Kombitherme ohne Speicher braucht es nicht.

**Beide Akkus in einer Rechnung:** Die App plant Hausakku und Zusatzakku zusammen, bis zu sieben Tage voraus: wann sie Strom f&uuml;r teurere Stunden aufheben,
wann sie g&uuml;nstig laden und wann sie das Haus versorgen. Aufgehoben wird nur, wenn es wenigstens etwa 1 Cent je kWh bringt. Warum ein Akku gerade wartet,
l&auml;dt oder abgibt, steht auf seiner Kachel. Kann die App einmal nicht so rechnen, plant sie die Akkus nach den einfachen Regeln und sagt es &uuml;ber dem Zeitstrahl; gesteuert wird trotzdem.

**Haushaltsger&auml;te im selben Plan:** Angemeldete Haushaltsger&auml;te plant die App zusammen mit den Akkus. Hat sie einen Start angesagt, bleibt er stehen, auch wenn sich Preise oder Wetter noch &auml;ndern.

**Auto an evcc g&uuml;nstig vorladen:** Kennt die App die Fahrten eines Autos seit sieben Tagen und ist &bdquo;Autoladen abstimmen&ldquo; eingeschaltet, setzt sie in evcc eine Preisgrenze, sobald Laden jetzt billiger ist
als sp&auml;ter. evcc f&uuml;hrt weiter Wallbox, Ladeziel und Ladelimit. &Auml;nderst du die Preisgrenze selbst in evcc, l&auml;sst die App sie 6 Stunden in Ruhe. Unter deine eigene Grenze geht sie nie, und f&auml;llt die App aus, kommt dein Wert zur&uuml;ck.

**Gr&ouml;&szlig;e des Zusatzakkus:** Plant die App deinen Zusatzakku mit, rechnet sie ohne Angabe mit 1 kWh. Ist deiner gr&ouml;&szlig;er oder hat er Zusatzbatterien, trag die Gr&ouml;&szlig;e in der Einrichtung beim Zusatzakku ein.

**Hausakku ohne Ladestand:** meldet der Hausakku keinen Ladestand (manche Wechselrichter schlafen nachts), plant die App ohne ihn weiter. Er regelt sich so lange selbst, sein Ladeziel bleibt, und &uuml;ber dem Diagramm steht ein Satz dazu.

**&Uuml;bernehmen:** der Entwurf liegt danach in `/config/energiesteuerung/anlage_entwurf.json`. Du &uuml;bernimmst ihn
auf der Seite &bdquo;Einrichtung&ldquo;: Nach der letzten Frage kommst du direkt dorthin. Gehst du vorher weg, steht dort weiter der Knopf **&bdquo;&Uuml;bernehmen&ldquo;** (nur Administratoren). Du siehst zuerst, was sich &auml;ndert und je Ger&auml;t, ob sein Schalt-Test weiter gilt, ob es einen neuen braucht oder nur geplant wird,
dann tippst du unten auf &bdquo;&Uuml;bernehmen&ldquo;. Die App startet danach selbst neu (etwa eine Minute); geht das nicht, sagt die Seite, wo du sie neu startest.
Von da an plant und lernt sie von selbst und meldet sich, wenn etwas nicht stimmt. Das &Uuml;bernehmen schaltet nie etwas: jedes neue Ger&auml;t pr&uuml;fst du danach einzeln (Schalt-Test) und schaltest es dann ein. Ein neues Haus zeigt erst nur an, siehe &bdquo;Nur zeigen, nichts schalten&ldquo;.
Zur&uuml;ck geht es auf derselben Seite mit &bdquo;Letzte &Uuml;bernahme r&uuml;ckg&auml;ngig machen&ldquo; und &bdquo;Zur&uuml;ckholen&ldquo;. Der Punkt steht auf der ersten Seite unter den vier Bereichen; wartet gerade ein neuer Entwurf, steht er bei &bdquo;&Uuml;bernehmen&ldquo;. Auch Sensoren und Zahlen, die du
davor auf der Seite &bdquo;Einrichtung&ldquo; ge&auml;ndert hattest, kommen wieder; was du seitdem eingetragen hast, bleibt. Wer die Steuerung mit eigenem
Rechner betreibt, &uuml;bernimmt weiter mit dem Werkzeug der Einrichtung &ndash; dort lehnt die App das &Uuml;bernehmen ab, damit nie zwei Stellen
den Standort schreiben. Ein eigener Standort startet im Leselauf: die App liest, zeichnet auf und plant; geschaltet wird nur, was einen
Schalt-Test bestanden hat und eingeschaltet ist.

## Ger&auml;te: hinzuf&uuml;gen, testen, einschalten

Alles hier findest du auf der Seite &bdquo;Einrichtung&ldquo; unter **&bdquo;Ger&auml;te&ldquo;**. Tippe ein Ger&auml;t an, dann stehen dort die Kn&ouml;pfe, die gerade gehen.

- **Hinzuf&uuml;gen:** &bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; &ndash; der Assistent fragt zuerst, was es ist und **welches Ger&auml;t**. Kennt die App es
  schon (zum Beispiel, weil es in der Einrichtung mit seiner Leistung steht), w&auml;hlst du es aus: Name und Messung sind dann eingetragen, und es
  bleibt ein Ger&auml;t. Danach: was soll die App tun, was schaltet es und was soll es erreichen. Was
  am besten passt, ist vorgew&auml;hlt, mit Name und Wert von jetzt; Tippen durchsucht alles. Am Ende steht die Regel als Satz; von dort kommst du zu
  den Feineinstellungen (woraus es laufen darf, Schutz, Reihenfolge). **&Uuml;bernehmen** (nur Admin) legt es in der
  App an &ndash; noch nicht eingeschaltet.
- **Steuerung f&uuml;r ein vorhandenes Ger&auml;t:** das Ger&auml;t antippen. **Steuerung einrichten** f&uuml;hrt in denselben Assistenten.
- **Schalt-Test:** Er schaltet das Ger&auml;t echt. Vorher steht da, was gleich passiert und wie lange es dauert; erst nach deinem Ja geht es los. Die App schaltet ein, sieht nach,
  ob das Ger&auml;t wirklich l&auml;uft, und stellt es zur&uuml;ck. Eine W&auml;rmepumpe l&auml;uft dabei einmal &uuml;ber ihre Mindestlaufzeit. L&auml;uft das Ger&auml;t schon, pr&uuml;ft sie die andere Richtung.
  Geht es gerade nicht, steht da, warum und ab wann. H&auml;lt nur eine Regel deines Hauses den Test auf (zum Beispiel &bdquo;kein Netzstrom f&uuml;r die W&auml;rmepumpe&ldquo;), kannst du **&bdquo;Trotzdem jetzt testen&ldquo;** w&auml;hlen:
  Das gilt f&uuml;r diesen einen Test, danach gilt die Regel wieder. Schutzregeln des Ger&auml;ts gelten immer. Willst du jetzt nicht schalten, pr&uuml;ft die App nur die Verbindung;
  dann steht am Ger&auml;t &bdquo;Erster echter Start steht noch aus&ldquo;.
  F&auml;llt die App mitten im Test aus, stellt sie das Ger&auml;t nach ihrem Neustart zur&uuml;ck.
  Du siehst jeden Schritt: was gerade l&auml;uft, was das Ger&auml;t meldet, was noch kommt. Die Seite darfst du verlassen, der
  Test l&auml;uft weiter. Danach steht dort das Ergebnis mit Uhrzeit, bei einem Fehlschlag der Grund, dazu
  **Einschalten**, **Noch einmal testen** und **Alle Schalt-Tests ansehen**. Ein Test gilt 30 Tage; ab Tag 21 erneuert
  die App ihn bei eingeschaltetem Ger&auml;t selbst (tags&uuml;ber, das Ger&auml;t pausiert dabei kurz). Von Hand geht er jederzeit mit **&bdquo;Noch einmal testen&ldquo;**, auch nach einem bestandenen Test und am eingeschalteten Ger&auml;t; die Automatik bleibt dabei an.
- **Sp&auml;ter nachsehen:** am Ger&auml;t **&bdquo;Letzten Schalt-Test ansehen&ldquo;**, oder f&uuml;r alle: &bdquo;Ger&auml;te&ldquo; &rarr; **&bdquo;Schalt-Tests ansehen&ldquo;**. Das zeigt je Ger&auml;t den laufenden oder letzten Test mit allen Schritten,
  auch die Tests, die die App selbst f&auml;hrt. Auf dem Dashboard sagt der Sensor **Schalt-Test** dasselbe.
- **Werte &auml;ndern:** Das Ger&auml;t bleibt dabei eingeschaltet. &Auml;nderst du etwas am Schalten, zum Beispiel den Schalter oder die Leistung, geht die Automatik aus und braucht einen neuen Schalt-Test. Bei einem Haushaltsger&auml;t stehen dort auch die Zeiten, zu denen die App es starten darf: **Wann es starten darf**.
- **Zur&uuml;cksetzen:** Hast du die Werte eines Ger&auml;ts aus der Einrichtung ge&auml;ndert, gelten danach wieder die aus der Einrichtung. Nur, solange es ausgeschaltet ist.
- **Entfernen:** Die App schaltet das Ger&auml;t dann nicht mehr, das Ger&auml;t selbst bleibt, wie es ist. Nur f&uuml;r Ger&auml;te, die du hinzugef&uuml;gt hast, und nur, solange sie ausgeschaltet sind.
- **Einschalten:** erst nach bestandenem Test, mit eigener Best&auml;tigung (nur Admin). &bdquo;Ausschalten&ldquo; nimmt es zur&uuml;ck.
- Ein Ger&auml;t wird erst nach dem Test geschaltet &ndash; vorher nie.
- **Waschmaschine, Geschirrsp&uuml;ler, Trockner:** Du w&auml;hlst, wie das Ger&auml;t startet:
  &bdquo;Nur empfehlen &ndash; du startest selbst&ldquo; zeigt dir die beste Zeit und schaltet nie.
  &bdquo;Der Stecker schaltet &ndash; du dr&uuml;ckst vorher Start&ldquo;: Programm w&auml;hlen, Start dr&uuml;cken, dann in Home Assistant auf &bdquo;anmelden&ldquo; tippen. Der Stecker muss die Leistung messen; er nimmt
  den Strom weg und gibt ihn zur besten Zeit frei. Probier vorher aus, ob dein Ger&auml;t nach einer Stromunterbrechung von selbst weiterl&auml;uft.
  &bdquo;Home Assistant startet es &ndash; zum Beispiel Miele&ldquo;: Programm w&auml;hlen und am Ger&auml;t den Fernstart einschalten, den Rest macht die App.
  Bei Waschger&auml;ten und Geschirrsp&uuml;lern geht auch SmartStart: SmartGrid einschalten, beim Programm SmartStart mit der sp&auml;testen Zeit w&auml;hlen und Start dr&uuml;cken.
  Die App startet es zur besten Zeit. H&ouml;rt es nicht auf das Signal, startet es am Ende der eingestellten Zeit selbst.
  Die vierte Wahl, &bdquo;Schaltet bei PV-&Uuml;berschuss&ldquo;, ist nichts f&uuml;r diese Ger&auml;te: Sie schaltet auch mitten im Lauf aus.
  Mit &bdquo;abmelden&ldquo; nimmst du ein Ger&auml;t wieder heraus, mit &bdquo;jetzt starten&ldquo; wartet es nicht auf die beste Zeit.
- **Fertig bis, je Tageszeit:** Im Feld &bdquo;Fertig bis&ldquo; steht eine Uhrzeit oder mehrere, zum Beispiel &bdquo;ab 06:00 bis 15:00, ab 15:00 bis 06:00&ldquo;: Morgens bereit hei&szlig;t
  bis 15 Uhr fertig, abends bereit bis 6 Uhr fr&uuml;h. Ist eine Zeit nicht mehr zu schaffen, gilt die n&auml;chste, und am Ger&auml;t steht, warum. Soll es trotzdem sofort laufen,
  nimm &bdquo;jetzt starten&ldquo;. &Auml;nderst du die Zeiten, w&auml;hrend ein Ger&auml;t wartet, gelten gleich die neuen.
- **Nachricht zum Start:** &Uuml;bernimmt die App ein Ger&auml;t, das Home Assistant startet, kommt wenige Sekunden nach dem T&uuml;rschlie&szlig;en eine Nachricht mit dem Knopf &bdquo;Nicht starten&ldquo;. Start und Ende folgen darin, sobald der Plan steht. Verschiebt sich der
  Start um eine halbe Stunde oder mehr, &auml;ndert sich die Nachricht, ohne noch einmal zu klingeln. Wer sie bekommt, w&auml;hlst du unter &bdquo;Wer bekommt Meldungen?&ldquo;.
- **Haushaltsger&auml;t &uuml;ber das Ger&auml;te-Fenster:** wer Sp&uuml;ler oder Waschmaschine schon in einem eigenen Ger&auml;te-Fenster anmeldet (ein Schalter
  &bdquo;angemeldet&ldquo; und ein Datum &bdquo;fertig bis&ldquo; in Home Assistant), tr&auml;gt beide im Assistenten ein (&bdquo;Anmelden auch &uuml;ber einen Schalter&ldquo;,
  &bdquo;Fertig bis aus einem Feld&ldquo;). Die Steuerung startet das Ger&auml;t dann zu der Zeit, die sie dort empfiehlt, einmal je Anmeldung &ndash; auch
  nach einem Neustart nicht zweimal. Ohne empfohlene Zeit wartet es bis zur Frist.
- **Heizstab:** zwei Arten. **Heizstab an einem Schalter** f&uuml;r bis zu drei Stufen, jede &uuml;ber einen eigenen Schalter. **Heizstab mit regelbarer Leistung**, wenn
  Home Assistant seine Leistung als Zahl stellen kann (W, kW oder %); die Leistung folgt dann der &uuml;brigen Sonne. Beide heizen nur mit
  PV-&Uuml;berschuss: Zieht das Haus Strom aus dem Netz oder aus einem Akku, geht der Heizstab zur&uuml;ck oder aus. Hat ein Akku in der
  Einrichtung keine Entladeleistung, bleibt der Heizstab aus und nennt den Grund. Das gilt f&uuml;r jedes Ger&auml;t, das nur mit PV-&Uuml;berschuss
  laufen darf. Nur beim Heizstab an einem Schalter kannst du zus&auml;tzlich Strom
  aus dem Akku oder billigen Netzstrom erlauben; ohne Eintrag passiert das nie. Stellt schon ein anderes Ger&auml;t
  die Leistung (zum Beispiel der Wechselrichter), schalte dort die Regelung ab, bevor du ihn hier einschaltest.
- **Weitere Arten:** elektrischer Heizk&ouml;rper, Entfeuchter und andere Ger&auml;te an einem Schalter laufen mit Solar-&Uuml;berschuss. Eine Ladepumpe bringt W&auml;rme vom Puffer ins Warmwasser, ein L&uuml;fter bl&auml;st
  W&auml;rme aus einem warmen Raum in einen kalten. Ein Ladeschalter l&auml;dt einen Zusatzakku in g&uuml;nstigen Stunden aus dem Netz nach. Ab welchem Ladestand, wann sofort und bis wohin, steht unter Konfigurieren auf der Seite &bdquo;Das gilt in deinem Haus&ldquo;.
- **Aufgabe mit Frist:** **Warmwasser-W&auml;rmepumpe**, **Legionellenschaltung** und **Pflichtlauf** k&ouml;nnen eine Aufgabe tragen, die sp&auml;testens alle
  paar Tage einmal laufen muss. Der Plan legt den Lauf in die g&uuml;nstigste Zeit bis zur Frist, am liebsten mit Sonne. Erreicht der F&uuml;hler die
  Temperatur schon vorher, z&auml;hlt das als erledigt.

## Warmwasserspeicher vorausplanen

Hat dein Haus eine Warmwasser-W&auml;rmepumpe mit eigenem Speicher oder einen Elektroboiler, plant die App mehrere Tage voraus, wann sie ihn l&auml;dt: zuerst mit Sonne, sonst in den billigsten Stunden, und rechtzeitig, bevor ihr
viel warmes Wasser braucht. Du richtest das Ger&auml;t unter &bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; ein. Eine Warmwasser-W&auml;rmepumpe, die schon eingerichtet ist, &auml;nderst du dort mit &bdquo;Ab jetzt vorausplanen (Warmwasserspeicher)&ldquo;.

- **Warmwasser-W&auml;rmepumpe:** Die App braucht den PV- oder SG-Eingang (ein Schalter in Home Assistant) oder die Betriebsart des Ger&auml;ts. Sie kann nur fr&uuml;her und w&auml;rmer laden. Dazwischen regelt sich das Ger&auml;t selbst, darum wird das Wasser nie
  k&auml;lter als ohne die App. Ein Temperatur-F&uuml;hler im Speicher ist gut, muss aber nicht sein. Meldet sich ein eingetragener F&uuml;hler drei Stunden nicht, l&auml;dt die App nicht vor.
  Als gewohnte Betriebsart w&auml;hlst du die, in der es ohne Steuerung laufen w&uuml;rde. Hat das Ger&auml;t nur eine eingestellte Temperatur f&uuml;r alle Betriebsarten, zum Beispiel 70 Grad, ist das &bdquo;off&ldquo;: Die App schaltet es ein, sobald das Wasser
  zu k&uuml;hl wird, auch ohne Sonne. F&auml;llt die App aus oder sperrt sie sich nach mehreren Abst&uuml;rzen selbst, stellt Home Assistant nach 10 bis 20 Minuten auf die Betriebsart zum Laden. Dann heizt das Ger&auml;t bis zu der Temperatur, die an ihm eingestellt ist, auch im Urlaub.
  F&auml;llt Home Assistant oder der ganze Rechner aus, stellt niemand etwas: Das Ger&auml;t bleibt, wie es gerade steht. Schaltest du die Automatik des Ger&auml;ts selbst aus, geht es auf &bdquo;off&ldquo; und macht kein warmes Wasser. Hat sich die App selbst
  gesperrt, geht das genauso: &bdquo;Automatik ausschalten&ldquo; beim Ger&auml;t. L&auml;uft die App gar nicht, stellt Home Assistant es einmal an; schaltest du es danach am Ger&auml;t aus, bleibt es aus.
- **Elektroboiler:** Die App braucht einen Schalter davor, der seinen Strom aush&auml;lt, und einen Temperatur-F&uuml;hler im Speicher. Lass den Schalter bei einem fest angeschlossenen Boiler von einer Elektrofachkraft einbauen. Stell den Regler am
  Boiler etwas h&ouml;her als bisher, zum Beispiel 10 Grad. Die App sperrt den Boiler, solange das Wasser warm genug ist, und gibt ihn frei, sobald es unter die gewohnte Temperatur f&auml;llt. F&auml;llt die App oder der F&uuml;hler aus, bleibt der Boiler an.
- **Verbrauch:** Wie viel ihr wann verbraucht, lernt die App aus dem Strom des Ger&auml;ts und der Temperatur. Bis dahin rechnet sie mit den Personen im Haushalt.
- **Zu wann warm:** Das musst du nicht angeben. Willst du es fest, tr&auml;gst du Zeiten ein und wie warm es dann mindestens sein soll.
- **Netzstrom:** Mit &bdquo;Auch billigen Netzstrom nehmen&ldquo; l&auml;dt die App auch ohne Sonne in billigen Stunden. Ohne den Haken l&auml;dt sie nur mit Sonne vor (zieht eine Wolke auf, kann ein Boiler bis zur n&auml;chsten Viertelstunde noch Netzstrom nehmen); nur der Lauf gegen Legionellen darf zur Frist ans Netz; f&uuml;r das gewohnte warme Wasser darf das Ger&auml;t immer Strom nehmen.

**Schutz gegen Legionellen:** Auf Wunsch macht die App das Wasser regelm&auml;&szlig;ig einmal hei&szlig;. Sie legt den Lauf in die sonnigsten oder billigsten Stunden vor der Frist. Hat die Sonne das Wasser schon lange genug so hei&szlig; gemacht, entf&auml;llt er. Am letzten
Tag l&auml;uft er auf jeden Fall, auch ohne g&uuml;nstige Stunde. Als erledigt gilt er nur, wenn die Temperatur gemessen ist; daf&uuml;r braucht es den F&uuml;hler. Sinnvoll ist er, wenn das Wasser meist unter 55 &deg;C bleibt und das Ger&auml;t keinen eigenen Schutz hat. Bleibt der Lauf aus oder wird das Wasser nicht hei&szlig; genug, meldet die App das. Macht das Ger&auml;t den
Lauf schon selbst, lass die Frage auf &bdquo;Nein&ldquo;, sonst heizt ihr doppelt. Vorgeschlagen sind 60 &deg;C f&uuml;r 60 Minuten einmal in der Woche. Das ist keine medizinische Beratung: Wer im Haus besonders gef&auml;hrdet ist, fragt seinen Arzt oder Installateur.
Hei&szlig;es Wasser kann verbr&uuml;hen; ein Mischventil am Speicher sch&uuml;tzt davor.

**Auf der Seite &bdquo;Strom + W&auml;rme&ldquo;** steht das Warmwasser im Bild und als erste Zeile unter der Akkukurve: wie warm es ist und wie lange es reicht. Tippst du die Zeile an, siehst du die Kurve, wann die App l&auml;dt und womit, den n&auml;chsten Lauf gegen Legionellen und was sie &uuml;ber euren Verbrauch gelernt hat.

## Schalt-Tests von Hausakku, Zusatzakku und Ladeziel

Wo die App selbst den Hausakku, den Zusatzakku oder das Ladeziel des Wechselrichters stellt, braucht jeder dieser Wege einen bestandenen
Schalt-Test, der h&ouml;chstens 30 Tage alt ist. Die App f&auml;hrt ihn selbst: ohne g&uuml;ltigen Test oder ab Tag 21 einmal am Tag im Fenster (Zusatzakku und
Ladeziel 10 bis 16 Uhr, Hausakku 17 bis 22 Uhr, denn die Probe braucht einen entladenden Akku), je Viertelstunde in Minute 11, h&ouml;chstens ein
Versuch je Stunde. Der Test liest den Ist-Stand, schreibt ihn unver&auml;ndert, setzt kurz einen harmlosen Wert, liest zur&uuml;ck und stellt alles
zur&uuml;ck; der Plan pausiert daf&uuml;r einige Minuten. Jeden Schritt und das Ergebnis siehst du auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Ger&auml;te&ldquo; &rarr; &bdquo;Schalt-Tests ansehen&ldquo;. L&auml;uft ein Weg nach Plan, fehlt aber ein g&uuml;ltiger Test, zeigt die Seite das als Hinweis: der Weg l&auml;uft weiter; erst nach &bdquo;nach
Plan aus&ldquo; ginge er bis zu einem bestandenen Test nicht wieder an.

## Was die App gerade tut

Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; steht unter dem Diagramm eine Karte. Ganz oben sagt sie, ob **alles in Ordnung** ist, und wenn nicht, was nicht stimmt und was
du tun kannst. Darunter hat jedes Ger&auml;t eine Zeile mit einem Zeitband: links vom Strich &bdquo;jetzt&ldquo;, was gemessen wurde, rechts davon blass und gestrichelt,
was geplant ist. Der Plan ist eine Vorschau und &auml;ndert sich mit Wetter und Verbrauch.

- **Die Zeichen:** Gr&uuml;n ist in Ordnung (auch wenn das Ger&auml;t gerade aus ist), Gelb hei&szlig;t bitte hinsehen, Rot ist ein Fehler, Grau hei&szlig;t von Hand angehalten, ein
  Fragezeichen: Gerade fehlt der Messwert oder er ist zu alt. Ohne Zeichen: Die App zeigt das Ger&auml;t nur, sie steuert es nicht.
- **Alles Eingeplante:** Was die App einplant, steht von selbst als Balken da, auch bei Ger&auml;ten, die du sp&auml;ter hinzuf&uuml;gst.
- **Zu einer Uhrzeit nachsehen:** Zieh die senkrechte Linie, im Diagramm oder auf den Zeilen der Ger&auml;te. Die Uhrzeit bleibt beim Scrollen oben stehen.
- **Fr&uuml;here Tage im Diagramm:** Mit den Pfeilen oder &uuml;ber den Kalender siehst du jeden vergangenen Tag, so weit Home Assistant Werte aufhebt. Gestrichelt liegt daneben, was am Tag davor an Sonnenstrom vorhergesagt war, dazu beide Summen des Tages.
- **Wie sicher der Strom-Plan ist:** Das zeigen Klammern unter den Uhrzeiten. Eine volle gr&uuml;ne Klammer mit Haken hei&szlig;t sicher, eine gestrichelte voraussichtlich. Ohne Klammer ist es noch offen, weil es noch von Sonne und Verbrauch abh&auml;ngt. Die App vergleicht dazu in deinem Haus laufend, ob ihre fr&uuml;heren Pl&auml;ne so geblieben sind. &bdquo;Sicher&ldquo; steht nur da, wo das in mindestens neun von zehn F&auml;llen so war, die Zahl steht unter dem Diagramm. In den ersten drei Tagen steht dort nur, wie lange die App noch vergleicht. Weiter als zw&ouml;lf Stunden voraus dauert es mindestens sieben Tage. Oben steht dazu ein Satz, zum Beispiel &bdquo;Strom sicher erst ab 15 Uhr&ldquo;. Rechnet dein Ger&auml;t daf&uuml;r zu langsam, fehlen Klammern und Satz. Wann du Holz anheizt, wei&szlig; die App nicht, darum z&auml;hlt es hier nicht mit.
- **Womit das Warmwasser warm wird:** Unter der Warmwasser-Kurve steht im Plan, woher die W&auml;rme kommt, zum Beispiel &bdquo;Holz&ldquo; oder &bdquo;Sonne&ldquo;.
- **Linien ausblenden:** Tippe in der Legende auf einen Namen, dann verschwindet seine Fl&auml;che oder Linie. Noch einmal tippen, und sie ist wieder da.
- **Ger&auml;t antippen:** Dann stehen dort zuletzt, jetzt und geplant, mit dem Grund, und die Kn&ouml;pfe zum Bedienen.
- **Haushaltsger&auml;te:** Wartet eines auf seinen Start, steht in seiner Zeile, von wann bis wann es geplant ist. Bei &bdquo;Nur empfehlen&ldquo; steht dort die beste Startzeit.
- **&bdquo;Automatik aus&ldquo;:** Das Ger&auml;t ist angelegt, aber nicht eingeschaltet. Die App schaltet dort nichts.
- **W&auml;rmepumpe am Ger&auml;t ausgeschaltet:** Nach 30 Minuten plant die App ohne sie und sagt, seit wann. Schaltest du sie wieder ein, plant sie wieder mit ihr.
- **Darunter, zugeklappt:** &bdquo;Fr&uuml;here Tage&ldquo;, &bdquo;Steuerung&ldquo;, &bdquo;Was der Strom gekostet hat&ldquo;, &bdquo;Was die App gelernt hat&ldquo; und &bdquo;F&uuml;r Fachleute&ldquo;. Antippen klappt auf.

**Du greifst selbst ein:** Schaltest du die W&auml;rmepumpe ein oder stellst sie h&ouml;her, w&auml;hrend die App sie sperrt, bleibt es vier Stunden dabei. Danach gilt wieder der Plan; die Seite sagt, bis wann. Ab dem vierten Mal an einem
Tag ist es nur noch die kurze Zeit: Dann schaltet vermutlich ein anderes Programm. Was du sonst an der W&auml;rmepumpe verstellst, l&auml;sst die App eine Viertelstunde stehen (einstellbar). Nimmt ein Schalter der W&auml;rmepumpe beim Sperren den Strom, sperrt die App sie damit nicht, wenn es drau&szlig;en k&auml;lter als 3 &deg;C ist, damit ihr Frostschutz arbeitet.

## Urlaub eintragen

Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; &ouml;ffnest du das Men&uuml; mit den drei Punkten und tr&auml;gst unter &bdquo;Urlaub&ldquo; ein, wann niemand zu Hause ist: &bdquo;Urlaub ab&ldquo; und &bdquo;Urlaub bis&ldquo;. Das gilt f&uuml;r alles, was die App plant oder stellt, auch f&uuml;r Ger&auml;te, die du sp&auml;ter hinzuf&uuml;gst. Zur R&uuml;ckkehr sind Haus und Warmwasser wieder warm, soweit die Anlage das schafft; sonst steht es dort.

- **Heizung**: Die App senkt sie nur ab, wenn sie deine Heizung wirklich stellt und einen Messwert vom Raumf&uuml;hler hat. Sonst sagt dir die Karte, was du vor der Abreise selbst niedriger stellst.
- **Warmwasser und elektrische Raumheizungen**: Sie bleiben aus oder halten nur die Mindesttemperatur und laufen rechtzeitig vor der R&uuml;ckkehr wieder. Einen Elektroboiler, den die App vorausplant, l&auml;sst sie aus und l&auml;dt ihn vor der R&uuml;ckkehr. Eine Warmwasser-W&auml;rmepumpe l&auml;dt sie nicht zus&auml;tzlich; ihre gewohnte Temperatur h&auml;lt sie selbst, daf&uuml;r stell sie am Ger&auml;t auf Urlaub. Ist sie gew&ouml;hnlich aus und heizt nur, wenn die App sie einschaltet, l&auml;sst die App sie im Urlaub aus, sofern sie die Wassertemperatur und die Gr&ouml;&szlig;e des Speichers kennt, und du musst nichts am Ger&auml;t stellen.
- **Nachtspeicherheizung**: Sie l&auml;dt weniger, wenn ein Raumf&uuml;hler misst, sonst wie immer.
- **Laufen weiter**: L&uuml;fter, ein Heizstab im Pufferspeicher (nur mit &Uuml;berschuss), Pool, eigene Schalter, Aufgaben mit Frist (zum Beispiel gegen Legionellen) und angemeldete Haushaltsger&auml;te.
- **Fr&uuml;her zur&uuml;ck?** L&ouml;sch den Urlaub, dann heizt die App normal.

Wie weit und wie fr&uuml;h die App absenkt und wieder aufheizt, stellst du unter Einstellungen, &bdquo;Urlaub&ldquo; ein.

## Gro&szlig;en Verbrauch und Holzpause eintragen

Beides steht auf der Seite &bdquo;Strom + W&auml;rme&ldquo; im Men&uuml; mit den drei Punkten.

- **Gro&szlig;er Verbrauch geplant**: Steht etwas an, das viel Strom braucht und das die App nicht kennt, tr&auml;gst du Beginn, Ende und Leistung in kW ein. Der Plan rechnet in dieser Zeit damit. Ger&auml;te, die in der App eingerichtet sind, und Autos brauchst du hier nicht einzutragen. &bdquo;L&ouml;schen&ldquo; nimmt den Eintrag sofort weg.
- **Kein Holz bis** (nur mit Holzkessel): Kann eine Weile niemand Holz nachlegen, tr&auml;gst du ein, bis wann. So lange plant die App keine Holzf&uuml;llung. Reicht die Sonne nicht, darf die W&auml;rmepumpe Strom aus dem Netz nehmen, auch wenn sie das sonst nicht darf.

## Was die App geregelt hat

Unter &bdquo;Fr&uuml;here Tage&ldquo; steht, was die App geregelt hat: jede &Auml;nderung, die die App an einem Ger&auml;t vornimmt, mit Uhrzeit,
einem Satz und, wenn der Plan ihn nennt, dem Grund, die neueste zuerst. Oben w&auml;hlst du ein Ger&auml;t oder nur die Schalt-Tests.

- **Einzelheiten:** Eine Zeile antippen. Dann siehst du, welche Entit&auml;t (oder welchen Wert am Wechselrichter oder in evcc) die App verstellt hat, den Wert davor,
  den neuen Wert und was das Ger&auml;t danach gemeldet hat.
- **Am Ger&auml;t selbst:** Im Fenster einer Kachel steht unter **Zuletzt gestellt**, was die App dort zuletzt gemacht hat.
- **Schalt-Tests:** L&auml;uft gerade einer, steht es ganz oben auf der Seite. Danach steht dort das Ergebnis: bestanden einen Tag lang, nicht bestanden bis zum n&auml;chsten Test.
- Wiederholt die App nur einen Wert, der schon gilt, ist das keine &Auml;nderung und steht nicht in der Liste. Aufgezeichnet wird ab dieser Fassung;
  die Liste reicht bis zu 7 Tage zur&uuml;ck, bei sehr oft nachgeregelten Ger&auml;ten k&uuml;rzer.
- **Nicht in der Liste:** was Home Assistant selbst abschaltet, weil die App nicht antwortet. Das steht im Logbuch von Home Assistant.
- Steht dort **Ger&auml;t folgt nicht**, hat das Ger&auml;t den Befehl angenommen, zeigt danach aber noch den alten Wert.

## Was der Strom gekostet hat

Dieser Abschnitt auf der Seite zeigt f&uuml;r die letzten 30 Tage, was dein Strom gekostet hat, und vergleicht es mit demselben Haus ohne Steuerung. Er erscheint nach dem
ersten vollen Tag. Tippst du einen Tag im Bild an, steht darunter, was er gekostet hat.

Sobald es Tage aus zwei Monaten gibt, kannst du oben auf **Monate** umschalten: die letzten zw&ouml;lf Monate, der laufende mitgez&auml;hlt, und ihre Summe. Die App hebt jeden
gerechneten Tag auf, auch wenn die Messwerte dazu nach 120 Tagen gel&ouml;scht sind. Ein Monat bekommt ab sieben Tagen mit Vergleich einen Vergleich, aber nicht, wenn
er an mehr als drei gesteuerten Tagen fehlt. Die Summen oben z&auml;hlen nur Tage mit Vergleich; wie viele fehlen, steht darunter.

- **Bezahlt** ist gemessen: gekaufter Strom mal Preis der Viertelstunde, minus die Verg&uuml;tung f&uuml;r eingespeisten Strom. Die Grundgeb&uuml;hr steht nicht darin.
  Hast du eingetragen, dass du bei negativem B&ouml;rsenpreis nichts bekommst, z&auml;hlt eingespeister Strom dort null.
- **Ohne Steuerung** ist gerechnet, messen kann das niemand. Wetter, Verbrauch und Preise bleiben gleich, aber der Hausakku speichert nur &uuml;brigen Sonnenstrom und gibt ihn
  ab, sobald das Haus Strom braucht. Er l&auml;dt nie aus dem Netz. Er leert sich bis zu der Untergrenze, die du f&uuml;r den Hausakku eingetragen hast, ohne Eintrag bis auf 5 %.
  War er schon einmal tiefer, z&auml;hlt das.
  Die W&auml;rmepumpe verbraucht am Tag gleich viel Strom, aber gleichm&auml;&szlig;ig &uuml;ber den Tag verteilt, als g&auml;be es keine Zeitschaltung. L&auml;uft sie bei dir auch ohne die App
  nach einer Zeitschaltung, die zu Sonne oder Preis passt, z&auml;hlt das als gespart mit. Braucht sie mit der App mehr Strom, weil sie einen
  Speicher w&auml;rmer macht, sieht der Vergleich das nicht. Er ist bei ihr ungenauer als beim Akku.
- Autos, Haushaltsger&auml;te und elektrisches Warmwasser z&auml;hlen mit, sobald die App dort etwas verschoben hat. Heizstab und ein zweiter Akku bleiben im Vergleich, wie sie wirklich gelaufen sind.
  Ist der zweite Akku gro&szlig; und l&auml;dt die App den Hausakku nachts aus dem Netz, kann der Vergleich zu gut aussehen.
- Was abends mehr oder weniger im Hausakku ist, rechnet die App zum mittleren Preis des Tages ein.
- Den Vergleich gibt es ab sieben Tagen, an denen die App den Hausakku oder die W&auml;rmepumpe gestellt hat. Einzelne Tage k&ouml;nnen danebenliegen; wie genau die Summe ist,
  steht dabei. Ist der Unterschied kleiner, steht dort &bdquo;Kaum ein Unterschied&ldquo;. War es mit Steuerung teurer, steht auch das da.
- Ein Tag, an dem Messwerte oder Preise l&auml;nger als eine Stunde fehlten, z&auml;hlt nicht mit; k&uuml;rzere L&uuml;cken fehlen auch im Betrag. Hat die W&auml;rmepumpe keinen Stromz&auml;hler, fehlt sie im Vergleich. Kennt die App den Ladestand des Hausakkus
  nicht, gibt es gar keinen Vergleich. Beides steht dann da. Ist keine Gr&ouml;&szlig;e des Hausakkus eingetragen, misst die App sie erst; das braucht drei Tage, an denen er sich deutlich bewegt.
- Darf deine Anlage nicht oder kaum einspeisen und regelt Sonnenstrom ab, gibt es ebenfalls keinen Vergleich: Wie viel ein Haus ohne Steuerung davon genutzt h&auml;tte, zeigt kein
  Z&auml;hler. Bei einer Grenze von 60 % der Anlage f&auml;llt das kaum ins Gewicht. Liegt sie bei einem Drittel oder darunter, kann der Vergleich zu gut aussehen.
- Stellt die App ein Ger&auml;t nicht mehr, z&auml;hlen noch zwei Tage danach als gesteuert.
- Steht hinter der Verg&uuml;tung **angenommen**, ist f&uuml;r dein Haus keine eingetragen.

**Solange die App Hausakku und W&auml;rmepumpe noch nicht steuert**, steht dort stattdessen, was sie gespart h&auml;tte. Links steht, was du bezahlt hast (gemessen), daneben, was es mit der App gekostet h&auml;tte (gerechnet).
Tippst du einen Tag an, siehst du, was sie wann anders gemacht h&auml;tte und was das ausmacht. War es ohne die App g&uuml;nstiger, steht auch das da.

- Mitgerechnet wird nur, was die App in deinem Haus auch wirklich schalten k&ouml;nnte: Hausakku, Warmwasser mit Strom und das Laden der Autos an evcc. Was fehlt, steht mit Grund darunter,
  zum Beispiel die Gr&ouml;&szlig;e des Warmwasserspeichers.
- Bei den Autos z&auml;hlt nur die Preisgrenze, die die App in evcc setzen w&uuml;rde. Ladeziele, Ladepl&auml;ne und das Laden mit Sonnenstrom macht evcc selbst.
- L&auml;dt die App Warmwasser oder Auto fr&uuml;her als sonst, gilt das erst als gespart, wenn es sp&auml;ter teureren Strom ersetzt hat.
- Autos und Warmwasser z&auml;hlen erst ab dem Tag mit, ab dem die App sie aufzeichnet. Eine Summe gibt es ab sieben Tagen. &Uuml;bernimmt die App das Schalten, gilt wieder der Vergleich ohne Steuerung;
  Tage beider Arten z&auml;hlt sie nie zusammen.

## Was die App gelernt hat

Dieser Abschnitt auf der Seite zeigt, was die App &uuml;ber dein Haus gelernt hat: Verbrauch, Haushaltsger&auml;te, Sonnenstrom, Akku, W&auml;rmepumpe, Puffer
und Haus. Tippst du eine Zeile an, siehst du den gelernten Wert, die Messungen dahinter und was der Plan daraus macht.

**Was dem Plan fehlt** steht ganz oben: Angaben, die nicht zu den Messungen passen, und Messwerte, die noch helfen w&uuml;rden. Zugeklappt darunter steht, was nicht n&ouml;tig ist, weil es h&ouml;chstens ein paar Cent bringt.

- **Warum war ein Tag so hoch?** Beim Hausverbrauch einen Balken antippen: Oben stehen dann die Stunden dieses Tages, gestrichelt der &uuml;bliche Verlauf, und unter
  den Balken der Strom je Ger&auml;t. Einzeln erscheint jedes Ger&auml;t mit eigenem Leistungsmesser, alles andere steht unter &bdquo;nicht einzeln gemessen&ldquo;. Auto an der
  Wallbox, W&auml;rmepumpe und Heizstab z&auml;hlen nicht zum Hausverbrauch und stehen darum extra. Das Fragezeichen erkl&auml;rt die Farben.
- **Ein Tag passt nicht?** Antippen, dann &bdquo;Diesen Tag nicht mitlernen&ldquo;. Die Messung bleibt erhalten, sie z&auml;hlt nur nicht mehr mit.
  Beim Sonnenstrom gibt es den Knopf nicht: Dort z&auml;hlen immer die letzten sieben Tage.
- **Ein Ger&auml;t gibt es nicht mehr?** Antippen, dann &bdquo;Nicht mehr einplanen&ldquo;.
- **Zur&uuml;cknehmen** geht jederzeit unten im selben Abschnitt.
- **Soll die App mit einem gelernten Wert nicht rechnen?** Zeile antippen, dann &bdquo;Nicht lernen&ldquo;. Der Plan nimmt daf&uuml;r wieder einen festen Wert, die App
  misst weiter, und die Zeile zeigt beides. Zur&uuml;ck geht es in derselben Zeile mit &bdquo;Wieder lernen&ldquo;. Beim Hausverbrauch und bei den
  Haushaltsger&auml;ten gibt es das nicht: Dort nimmst du einzelne Tage oder Ger&auml;te aus.
- **Alles Lernen anhalten** steht ganz unten und gilt f&uuml;r alle Zeilen auf einmal, dazu f&uuml;r die &uuml;bliche Menge einer Autoladung, den Verlust deiner
  Speicher im Stillstand und wie lange ein hoher Verbrauch anh&auml;lt. Gemessen wird weiter, und nach &bdquo;Wieder lernen&ldquo; gilt das Gelernte wieder. Nur Hausverbrauch,
  Haushaltsger&auml;te und Strompreise lernt die App weiter und plant damit.
- **Lange nicht gelaufen:** Bleibt ein Ger&auml;t viel l&auml;nger aus als sonst, plant die App es von selbst nicht mehr ein. Nach dem n&auml;chsten Lauf ist es wieder dabei.
- **Passt eine Angabe nicht zur Messung?** Weicht die eingetragene Gr&ouml;&szlig;e des Hausakkus oder die Leistung der W&auml;rmepumpe deutlich von der Messung ab, sagt es die Zeile und wo du sie &auml;nderst.

Die erste Zeile, **Plan und Messung**, zeigt, wie weit der Plan zuletzt neben den Z&auml;hlern lag: Sonnenstrom, Hausverbrauch, W&auml;rmepumpe und Netzbezug, im Mittel
der letzten 14 Tage. Beim Netzbezug sind die Autos abgezogen: Wann sie laden, bestimmt nicht der Plan. Verglichen wird, was der Plan um Mitternacht f&uuml;r den Tag erwartet hat. Sie erscheint nach f&uuml;nf gemessenen Tagen. Traf die reine Vorhersage beim
Sonnenstrom zuletzt besser als der gelernte Wert, steht dort ein Hinweis; entscheiden musst du.

&Auml;ndern darf nur ein Administrator. Der Plan rechnet meist binnen einer Stunde damit, sp&auml;testens am n&auml;chsten Tag.

<!-- EINSTELLUNGEN_AUTO an: dieser Abschnitt entsteht aus dem Katalog (doku_abdeckung.py --schreiben), nie von Hand -->

## Einstellungen

Konfigurieren &rarr; **Einstellungen** &rarr; Gruppe. Jede Einstellung hat eine Vorgabe; &bdquo;fortgeschritten&ldquo; steht auf der zweiten Seite der Gruppe.

### W&auml;rmepumpe

- **Was ein Start der W&auml;rmepumpe kostet** (fortgeschritten): 0 bis 1 EUR, Vorgabe 0,1 EUR. Zu hoch verschenkt kurze Sonnenfenster, zu niedrig l&auml;sst die W&auml;rmepumpe takten.
- **Haus h&ouml;chstens beim Aufheizen (Estrich)** (fortgeschritten): 21 bis 26 &deg;C, Vorgabe 23 &deg;C. Zu hoch heizt das Haus &uuml;ber, zu niedrig bleibt Sonnenw&auml;rme im Puffer statt im Estrich.
- **evcc: h&ouml;chstens so viel Leistung h&auml;lt evcc f&uuml;r eine startende W&auml;rmepumpe frei** (fortgeschritten): 0 bis 12000 W, Vorgabe 5000 W. Die App sagt evcc vor dem Start der W&auml;rmepumpe, wie viel Sonne es dem Auto nicht geben soll. Mehr als dieser Wert wird nie reserviert; f&auml;llt die App aus, bleibt h&ouml;chstens so viel stehen (dann l&auml;dt das Auto etwas weniger Sonne, nie mehr Netz).

### Holz

- **Holz erst, wenn das Wohnhaus darunter f&auml;llt**: 18 bis 24 &deg;C, Vorgabe 20,5 &deg;C. Zu hoch kommt Holz fr&uuml;her als n&ouml;tig, zu niedrig wird es kalt, bevor Holz kommt. Die &Uuml;berbr&uuml;ckung ohne Holz gilt zus&auml;tzlich.
- **&Uuml;berbr&uuml;ckung ohne Holz h&ouml;chstens**: 0 bis 24 h, Vorgabe 6 h. Zu lang l&auml;sst das Haus ausk&uuml;hlen, zu kurz plant Holz, obwohl die Sonne bald reicht.
- **Nachlegen fr&uuml;hestens ab**: 0 bis 23 Uhr, Vorgabe 6 Uhr. Ein falsches Fenster plant Holz zu Zeiten, in denen niemand nachlegt. Liegt der Beginn nicht vor dem Ende, gilt die Vorgabe.
- **Nachlegen sp&auml;testens bis**: 0 bis 23 Uhr, Vorgabe 21 Uhr. Ein falsches Fenster plant Holz zu Zeiten, in denen niemand nachlegt. Liegt der Beginn nicht vor dem Ende, gilt die Vorgabe.
- **Was eine Kilowattstunde W&auml;rme aus Holz kostet** (fortgeschritten): 10 bis 50 ct/kWh, Vorgabe 15 ct/kWh. Danach w&auml;hlt die App zwischen Holz und g&uuml;nstigem Netzstrom f&uuml;r die W&auml;rmepumpe (Ziel &bdquo;nach Preis&ldquo;) und bewertet ihren Plan. Zu hoch holt mehr Netzstrom, zu niedrig plant &ouml;fter Holz. Unter 10 ct gilt die Vorgabe, damit Sonnenw&auml;rme der W&auml;rmepumpe immer vor Holz kommt.

### Puffer

- **Vorrat oben im Puffer &uuml;ber dem Vorlauf** (fortgeschritten): 2 bis 10 K, Vorgabe 4 K. Zu klein versorgt den Heizkreis nicht mehr sicher, zu gro&szlig; plant fr&uuml;her Holz.

### Urlaub

- **Im Urlaub: Haus nie k&auml;lter als**: 10 bis 18 &deg;C, Vorgabe 14 &deg;C. Zu hoch holt im Urlaub Netzstrom f&uuml;r die W&auml;rmepumpe, zu niedrig l&auml;sst das Haus zu weit ausk&uuml;hlen. H&ouml;her als die Wunschtemperatur wirkt nicht.
- **Vor der R&uuml;ckkehr mindestens vorheizen**: 0 bis 48 h, Vorgabe 12 h. Zu kurz kommt man in ein kaltes Haus, zu lang heizt das leere Haus.
- **Absenken schon vor dem Urlaubsbeginn** (fortgeschritten): 0 bis 24 h, Vorgabe 6 h. Zu lang wird es vor der Abreise kalt, zu kurz bleibt der Vorrat beim Abreisen voll.

### Akku

- **Akku, der immer dem Haus bleibt (die W&auml;rmepumpe nimmt ihn nie)**: 5 bis 50 %, Vorgabe 15 %. Zu klein holt das Haus nachts Strom aus dem Netz, zu gro&szlig; bekommt die W&auml;rmepumpe weniger Solarstrom aus dem Akku.
- **Zusatzakku: Untergrenze, unter die er nur mit eigener Sonne liefert** (fortgeschritten): 10 bis 60 %, Vorgabe 30 %. Zu hoch nutzt den Zusatzakku kaum, zu niedrig steht er oft leer.
- **Zusatzakku: Schutzgrenze, unter die er nie geliefert wird** (fortgeschritten): 0 bis 60 %, Vorgabe 20 %. Zu hoch nutzt den Zusatzakku weniger, zu niedrig l&auml;uft er im Winter leer und geht offline; mit Ladeschalter wird er darunter aus dem Netz nachgeladen.
- **Zusatzakku: Nachladen aus dem Netz h&ouml;chstens bis zu diesem Preis** (fortgeschritten): 0 bis 100 ct/kWh, Vorgabe 100 ct/kWh. 100 hei&szlig;t ohne Grenze (Vorgabe: der Schutz geht vor den Preis, geladen wird ohnehin in den g&uuml;nstigsten Viertelstunden); zu niedrig l&auml;dt im Winter nicht nach.

### Netz

- **Hausanschluss: So viel darf das Haus h&ouml;chstens aus dem Netz ziehen** (fortgeschritten): 0 bis 100 kW, Vorgabe 0 kW. 0 hei&szlig;t ohne Grenze. Zieht das Haus mehr, l&auml;dt zuerst der Hausakku nicht mehr aus dem Netz. Reicht das nicht, schaltet die App nacheinander f&uuml;r mindestens 15 Minuten aus, was sie stellt und dessen Leistung sie kennt: Heizstab und andere Ger&auml;te, zuletzt die W&auml;rmepumpe. Ist nicht f&uuml;r alles Platz, geht die W&auml;rmepumpe vor. Nicht gebremst werden: eine W&auml;rmepumpe &uuml;ber SG-Ready, laufende Haushaltsger&auml;te, Herd, Licht und die Wallbox. Bleibt es zu viel, bekommst du eine Meldung.

### Haushalt

- **Ger&auml;te von Hand einschalten: fr&uuml;hestens ab** (fortgeschritten): 0 bis 11 Uhr, Vorgabe 6 Uhr. F&uuml;r Ger&auml;te, die du selbst startest, und f&uuml;r die Sauna: Fr&uuml;her am Tag nennt dir die App keine beste Startzeit. Was die App von selbst startet, betrifft das nicht. Hat dein Ger&auml;t eine Zeitvorwahl, trag 0 und bei &bdquo;sp&auml;testens bis&ldquo; 24 ein, dann nennt sie jede Zeit.
- **Ger&auml;te von Hand einschalten: sp&auml;testens bis** (fortgeschritten): 17 bis 24 Uhr, Vorgabe 22 Uhr. F&uuml;r Ger&auml;te, die du selbst startest, und f&uuml;r die Sauna: Ab dieser Stunde nennt dir die App keine beste Startzeit mehr. Laufen darf das Ger&auml;t danach noch.

<!-- EINSTELLUNGEN_AUTO aus -->

## Das gilt in deinem Haus

Am Ende der Einrichtung und sp&auml;ter unter Konfigurieren &rarr; **&bdquo;&#128203; Das gilt in deinem Haus&ldquo;** stehen die Regeln, nach denen die App plant, auf einer Seite. Alles ist mit
&uuml;blichen Werten vorausgef&uuml;llt. Passt etwas nicht, &auml;nderst du es dort, sonst tippst du auf &bdquo;Weiter&ldquo;. Gezeigt wird nur, was in deinem Haus etwas bewirkt.

- **Wohnr&auml;ume:** die Wunschtemperatur (&uuml;blich 22 &deg;C) und nie k&auml;lter als (&uuml;blich 20,5 &deg;C). Mit der Wunschtemperatur sch&auml;tzt die App, wie viel W&auml;rme das Haus braucht.
  Kennt sie deinen Verbrauch im Jahr, steckt deine Raumtemperatur schon darin, und die Seite fragt nicht danach. Heizt ihr auch mit Holz, darf das Haus bis zur unteren Grenze abk&uuml;hlen,
  w&auml;hrend der Plan auf Sonne wartet. Darf die W&auml;rmepumpe Netzstrom nehmen, muss es nicht warten, und die Seite fragt nicht nach der Grenze. Den Heizk&ouml;rper oder den Raumregler stellst du wie bisher selbst.
- **Warmwasser, Pufferspeicher und Hausakku:** ab wann das Warmwasser zu kalt ist, wie warm der Pufferspeicher h&ouml;chstens wird und welcher Rest im Akku dem Haus bleibt. Macht die
  W&auml;rmepumpe das Warmwasser, verlangt der Plan nie mehr, als sie im Speicher schafft. L&auml;dt sie den Pufferspeicher daf&uuml;r nicht warm genug, fragt die Seite nicht danach.
- **W&auml;rmepumpe ohne Pufferspeicher:** Sie heizt nach ihrer eigenen Regelung, die App l&auml;sst sie bei Sonne nur mehr heizen. Daf&uuml;r braucht sie ihre Stromaufnahme und die h&ouml;chste
  Temperatur f&uuml;r Haus oder Warmwasser. Erst dann stehen auch Laufzeit, Pause und Ruhezeiten auf der Seite.
- **W&auml;rmepumpe:** wie lange sie mindestens am St&uuml;ck l&auml;uft und wie lange sie danach aus bleibt (&uuml;blich je 30 Minuten). Sch&uuml;tzt der Hersteller oder die App sie strenger, gilt der strengere Wert.
- **Ruhezeiten der W&auml;rmepumpe:** etwa &bdquo;22:00-06:00&ldquo;, wenn man sie nachts h&ouml;rt. Mehrere Zeiten trennst du mit Komma. In dieser Zeit plant die App keinen Lauf, und ein laufender endet; sie heizt
  vorher so weit wie m&ouml;glich vor und beginnt gleich danach wieder. Am Tag m&uuml;ssen mindestens 4 Stunden am St&uuml;ck frei bleiben. Ganz abschalten kann die App deine W&auml;rmepumpe nicht in jedem Haus:
  nicht &uuml;ber evcc, nicht ohne Pufferspeicher, nicht ohne eigenen Schalter oder Kontakt zum Sperren und nicht, wenn sie Netzstrom f&uuml;r den Grundbedarf nehmen darf. Dann sagt es die Seite, und du stellst die Ruhezeit auch an der W&auml;rmepumpe selbst ein.
- **Heizpause im Haus:** Schaltet deine Heizungsregelung die Heizung im Haus zu festen Zeiten ganz ab, tr&auml;gst du die Zeit ein, etwa &bdquo;22:00-05:00&ldquo;. Der Plan wei&szlig; dann, wann das Haus W&auml;rme aus dem Pufferspeicher holt.
  Die App schaltet hier nichts. Lass das Feld leer, wenn die Heizung nachts nur weniger heizt oder bei Frost durchl&auml;uft.

Unter Konfigurieren nennt die Seite dazu, was bei den Zielen und Einstellungen gilt. Leerst du dort ein Feld, gilt wieder der &uuml;bliche Wert. Gibt es
keinen, f&auml;llt die Angabe weg. Hast du sie schon bei der Einrichtung gemacht, sagt die Seite, wo du sie wegnimmst.

## Ziele des Hauses

Worauf die Steuerung f&uuml;r das ganze Haus optimiert, steht auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Regeln und Ziele&ldquo; &rarr; **&bdquo;Ziele des Hauses&ldquo;**. Alles andere steht bei dem Teil, zu dem es geh&ouml;rt:
ob die W&auml;rmepumpe Strom aus dem Netz nehmen darf und woher sie ihre W&auml;rme holt bei der W&auml;rmepumpe, wie viel Akku immer dem Haus bleibt beim Hausakku, und womit die App rechnet, wenn ein dynamischer Strompreis noch nicht bekannt ist, unter &bdquo;Strom und Tarif&ldquo;.
Beim Netzstrom f&uuml;r die W&auml;rmepumpe ist die Vorgabe &bdquo;Nein &ndash; nur eigener Strom aus PV und Akku&ldquo;: die W&auml;rmepumpe l&auml;uft nur mit eigenem Strom aus PV und
Akku. Heizt bei dir nur die W&auml;rmepumpe oder macht nur sie das Warmwasser, darf sie Netzstrom nehmen, sonst bliebe es an tr&uuml;ben Tagen kalt. Wer das &auml;ndert, best&auml;tigt es auf einer eigenen Seite; zur&uuml;ck geht es jederzeit an derselben Stelle mit &bdquo;Nein&ldquo;.
&bdquo;Ja, f&uuml;r den Grundbedarf&ldquo; hei&szlig;t: Die W&auml;rmepumpe heizt nach ihrer eigenen Regelung und darf daf&uuml;r Netzstrom nehmen; mehr gibt die App nur frei, wenn eigener Strom &uuml;brig ist.
Bei &bdquo;Ja, wenn der eigene Strom nicht reicht&ldquo; nimmt die W&auml;rmepumpe Netzstrom nur, wenn die Kilowattstunde W&auml;rme daraus billiger ist als aus Holz (Einstellung
&bdquo;Was eine Kilowattstunde W&auml;rme aus Holz kostet&ldquo;); sonst plant die Steuerung Holz. Fragen nach Ger&auml;ten, die das Haus nicht hat, erscheinen nicht.

Beim Hausakku stehen dazu zwei Fragen:

- **&bdquo;Wie soll der Hausakku aus der Sonne laden?&ldquo;** Drei Stufen, von viel Reserve bis zu wenig Alterung. &bdquo;Ausgewogen &ndash; so sp&auml;t wie m&ouml;glich voll&ldquo; ist die Vorgabe: Er l&auml;dt so sp&auml;t, wie die Sonne noch sicher reicht, und oben langsam. F&uuml;llt die Sonne ihn morgen und &uuml;bermorgen sicher wieder, h&ouml;rt er oft schon bei 50 bis 70 % auf, und einmal im Monat l&auml;dt er ganz. Mit einem Auto wird er oft trotzdem ganz voll. Bei tr&uuml;bem Wetter l&auml;dt er sofort. &bdquo;Viel Reserve &ndash; m&ouml;glichst fr&uuml;h voll&ldquo; l&auml;dt, sobald die Sonne reicht. &bdquo;Stark schonen &ndash; nur so voll wie n&ouml;tig&ldquo; wartet noch l&auml;nger und h&ouml;rt schon bei 40 bis 60 % auf, wenn die Sonne ihn am n&auml;chsten Tag wieder f&uuml;llt; daf&uuml;r ist abends und bei Stromausfall weniger Vorrat da. Die Frage kommt nur, wo die App die Ladeleistung begrenzen oder das Laden sperren kann. Damit das Ger&auml;t nicht st&auml;ndig umgestellt wird, bleibt eine Ladegrenze mindestens eine halbe Stunde stehen; nur am Ladeziel sperrt die App sofort.
- **&bdquo;Aus welchen Zellen besteht der Hausakku?&ldquo;** Die Angabe ist freiwillig. Bei NMC oder NCA rechnet die App mit mehr Abnutzung je Kilowattstunde, sonst wie bei Eisenphosphat (LFP).

## Zug&auml;nge der App (evcc, Tibber)

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;Meldungen und Zug&auml;nge&ldquo; &rarr; **&bdquo;Zug&auml;nge der App&ldquo;** &ndash; hier tr&auml;gst du die Adresse von evcc und den Tibber-Schl&uuml;ssel ein. Die App
legt sie nur bei sich ab, der Schl&uuml;ssel wird nie wieder angezeigt. Ein leeres Feld l&auml;sst den Eintrag, wie er ist; l&ouml;schen geht &uuml;ber das H&auml;kchen
daneben. Liegt im Konfigurationsordner der App schon eine Zugangsdatei (`evcc.json`, `tibber.json`), gilt diese. Darunter steht, was die App selbst macht:
planen, lernen, aufpassen, Ger&auml;te schalten. Nach dem &Uuml;bernehmen ist alles an; aus geh&ouml;rt es nur, wo ein eigener Rechner das &uuml;bernimmt.

## Anlage &auml;ndern

Auf der Seite **&bdquo;Einrichtung&ldquo;** passt du die Anlage sp&auml;ter an, ohne alles neu einzurichten. Die Seite &ouml;ffnet der Knopf &bdquo;Einrichtung&ldquo; auf &bdquo;Strom + W&auml;rme&ldquo; oder &bdquo;Konfigurieren&ldquo; an der Integration (nur Administratoren).
Vorn stehen vier Bereiche: **&bdquo;Ger&auml;te&ldquo;** (siehe oben), **&bdquo;Regeln und Ziele&ldquo;** mit allem, was in deinem Haus gilt, **&bdquo;Dein Haus&ldquo;** mit jedem Teil, seinen Messwerten und den Angaben dazu, und **&bdquo;Meldungen und Zug&auml;nge&ldquo;**. Ist etwas angefangen und nicht fertig, steht es dar&uuml;ber. Gezeigt wird nur, was es in deinem Haus gibt.

**Wenn die Seite nicht aufgeht:** Dann &ouml;ffnet &bdquo;Konfigurieren&ldquo; einen Dialog mit denselben Punkten, das meiste davon unter &bdquo;Anlage &auml;ndern&ldquo;. Zahlen wie Strompreis, Stromverbrauch und Warmwasser stehen dort zusammen unter **&bdquo;Angaben zum Haus&ldquo;**. &Uuml;bernommen wird dort mit **&bdquo;Entwurf der Einrichtung &uuml;bernehmen&ldquo;** (nur Administratoren)
und &bdquo;Ja, &uuml;bernehmen&ldquo;, zur&uuml;ck geht es mit &bdquo;Zur&uuml;ck zum Stand vor der letzten &Uuml;bernahme&ldquo;. &bdquo;Zum Anfang&ldquo; f&uuml;hrt zur&uuml;ck ins Men&uuml;.

Das findest du auf der Seite &bdquo;Einrichtung&ldquo;:

- **Sensor austauschen**: unter &bdquo;Dein Haus&ldquo; den Teil antippen. Dort siehst du je Messwert den Sensor von heute und was er gerade misst; &bdquo;Verlauf ansehen&ldquo; zeigt die letzten Stunden. W&auml;hle einen neuen Sensor. Er darf auch in einer anderen Einheit messen (zum Beispiel kW statt W), die App rechnet ihn um. W&auml;hlst du f&uuml;r die Netzleistung nur den Bezug, stellt die Seite die Einspeisung desselben Z&auml;hlers dazu. Zeigt dein Akku Laden und Entladen in einem Wert, fragt sie, was Plus hei&szlig;t, und liest beides daraus. Ob die W&auml;rmepumpe l&auml;uft, darf ein Ein/Aus-Melder sagen, ein Text (&bdquo;heating&ldquo;, &bdquo;standby&ldquo;) oder ein Wert in Hz, U/min, %, W oder A. Einen Schaltweg, den es bisher nicht gab, richtest du unter &bdquo;Wer schaltet was&ldquo; ein. Schalten gerade Ger&auml;te, fragt die Integration mit ihren Namen, ob sie kurz aus sollen, und bietet danach an, sie wieder einzuschalten.
- **Sensor in Home Assistant umbenannt?** Bei Messwerten &uuml;bernimmt die App den neuen Namen nach etwa einer halben Minute von selbst und sagt es in einer Benachrichtigung. Schalter und Regler, die sie stellt, w&auml;hlst du selbst neu aus. Tr&auml;gt inzwischen ein anderer Messwert den alten Namen (ein neues Ger&auml;t, oder du hast zwei Namen getauscht), bleibt sie bei diesem Namen und sagt auch das: W&auml;hle dann selbst aus, was sie lesen soll. Ein neu angelegtes Ger&auml;t mit einem anderen Namen erkennt sie nicht wieder: Tausche dann den Sensor.
- **Angaben, Vorgaben und Feineinstellungen**: unter &bdquo;Dein Haus&ldquo; den Teil antippen, zum Beispiel &bdquo;Pufferspeicher&ldquo; oder &bdquo;W&auml;rmepumpe&ldquo;. Dort steht alles, was zu ihm geh&ouml;rt, mit dem heutigen Wert, oder womit die App ohne Angabe rechnet. Strompreis, Einspeisung und Stromverbrauch stehen unter &bdquo;Strom und Tarif&ldquo;. Hat die App eine Zahl nur angenommen, steht es dabei, bis du sie best&auml;tigst oder &auml;nderst. &Auml;ndere einzelne Werte; die App nimmt sie ohne Neustart.
- **Holzkessel, Gas, &Ouml;l, Pellets, Fernw&auml;rme**: Unter &bdquo;Dein Haus&ldquo; kannst du dem Kessel zuordnen, was er misst: ob er gerade l&auml;uft, seine Temperatur, seine Betriebs- oder Volllaststunden und bei Gas und Co. den Verbrauch (Z&auml;hler in kWh oder Gasz&auml;hler in m&sup3;). Alles ist freiwillig. Mit den Angaben Leistung, Energie je Kubikmeter Gas und Preis zeigt sein Fenster auf &bdquo;Strom + W&auml;rme&ldquo; W&auml;rme oder Verbrauch und die Kosten, je heute und diesen Monat. Hat dein Holzkessel keinen Abgasf&uuml;hler, erkennt die App das Feuer an seinem Zustand. Aus den Volllaststunden schl&auml;gt sie auch vor, wie viel W&auml;rme eine F&uuml;llung bringt; eintragen musst du es selbst. Gas, &Ouml;l, Pellets und Fernw&auml;rme zeigt die App nur, sie schaltet sie nicht. Ist dein Haus schon eingerichtet und siehst du den Kessel dort noch nicht, geh einmal durch &bdquo;Neu konfigurieren&ldquo; und &uuml;bernimm es.
- **&bdquo;Verbrauch der Heizung&ldquo;**: was die Heizung bisher im Jahr verbraucht hat, in der Einheit der Rechnung, oder Wohnfl&auml;che und Baujahr. Zu sehen, wenn die App deine Heizung mitplant. Machte die alte Heizung auch das Warmwasser und heute etwas anderes, fragt die Seite, ob es in der Rechnung steckt.
- **&bdquo;Was den Warmwasserspeicher heizt&ldquo;**: W&auml;rmepumpe, Holzkessel oder Pufferspeicher, und was die Solarthermie heizt. Zu sehen, wenn dein Haus hier etwas zu w&auml;hlen hat; was mehr &auml;ndert, geht unter &bdquo;Teil hinzuf&uuml;gen oder &auml;ndern&ldquo;. Gilt ohne Neustart, Ger&auml;te d&uuml;rfen dabei weiter schalten.
- **&bdquo;Solarfl&auml;chen und Wechselrichter&ldquo;** (auf der Seite unter &bdquo;PV-Anlage&ldquo;): je Modulfl&auml;che alles an einer Stelle: Name, Leistung (kWp), Neigung, Himmelsrichtung und an welchem Wechselrichter sie h&auml;ngt. **Lege f&uuml;r jede Dachrichtung eine eigene Fl&auml;che an**, meist ist das je Eingang (MPPT) des Wechselrichters eine. Mehrere Fl&auml;chen d&uuml;rfen am selben Wechselrichter h&auml;ngen: W&auml;hle ihn dann bei jeder von ihnen. Beim Wechselrichter tr&auml;gst du die h&ouml;chste Leistung in kW ein. Fl&auml;chen am selben Ger&auml;t bringen zusammen h&ouml;chstens so viel, damit rechnet die App die Prognose. Wei&szlig;t du es nicht, l&auml;sst du es weg, dann bleibt alles wie bisher. Freiwillig ist der **Messwert nur dieser Fl&auml;che**: die Leistung nur dieser Module, zum Beispiel vom Eingang (MPPT) am Wechselrichter, in W oder kW. Daran merkt die App nach Schnee, wann die Fl&auml;che wieder frei ist. Hat eine Fl&auml;che zwei Eing&auml;nge, w&auml;hlst du beide; h&auml;ngen zwei Fl&auml;chen an einem Eingang, w&auml;hlst du ihn bei beiden. Zur Leistung der Anlage z&auml;hlt er nie dazu. Es gehen h&ouml;chstens sechs Fl&auml;chen.
- **Messwert am Wechselrichter, auch mit Hausakku (Hybrid):** Am besten w&auml;hlst du dort die Eing&auml;nge der Module (MPPT, DC), auch mehrere. Die App z&auml;hlt sie zusammen. Zeigt dein Wechselrichter nur seinen Ausgang (AC) und h&auml;ngt der Hausakku an ihm, w&auml;hlst du den Ausgang und beantwortest **&bdquo;Steckt der Hausakku in diesem Messwert?&ldquo;** mit Ja. Dann rechnet die App heraus, was der Akku gerade l&auml;dt oder abgibt. Dazu muss sie Laden und Entladen des Hausakkus messen. Die Seite zeigt gleich, was dabei herauskommt.
- **Etwas wieder leeren:** Jede freiwillige Angabe und jeder freiwillige Messwert l&auml;sst sich mit &bdquo;Entfernen&ldquo; leeren und bleibt danach leer. Was die App unbedingt braucht, tr&auml;gt &bdquo;Pflicht&ldquo;, dort w&auml;hlst du nur etwas anderes. Bei den Regeln deines Hauses gilt geleert wieder die Vorgabe.
- **&bdquo;Solar-Prognose&ldquo;**: woher die Prognose kommt: aus deinen Modulfl&auml;chen, aus evcc, aus dem Energie-Dashboard von Home Assistant oder aus eigenen Sensoren. Angeboten wird nur, was Werte je Stunde f&uuml;r heute und morgen liefert. Hier tr&auml;gst du auch die **Solarmodule** ein: Leistung (kWp), Neigung und Himmelsrichtung je Fl&auml;che. Daraus rechnet die App die Prognose selbst, wenn du das gew&auml;hlt hast oder deine Quelle keine Stundenwerte f&uuml;r heute und morgen hat. Eine Fl&auml;che ganz leeren hei&szlig;t: Es gibt sie nicht.
- **&bdquo;Teil hinzuf&uuml;gen oder &auml;ndern&ldquo;**: W&auml;hle den Teil, zum Beispiel W&auml;rmepumpe, Akku, Wallbox oder wie das Warmwasser warm wird. Danach kommen gleich nur die Fragen dazu, mit dem heutigen Stand vorgew&auml;hlt.
- **&bdquo;Ohmpilot direkt verbinden&ldquo;**: den Fronius Ohmpilot &uuml;ber seine Adresse im Heimnetz lesen und auf Wunsch stellen; Einzelheiten stehen oben bei der Einrichtung.
- **&bdquo;evcc direkt verbinden&ldquo;**: Auto, Hausakku, Netz und PV direkt aus evcc lesen, ohne die evcc-Integration. Zu sehen, solange Home Assistant evcc noch nicht kennt. Danach gehst du unter &bdquo;Teil hinzuf&uuml;gen oder &auml;ndern&ldquo; einmal durch den Strom-Teil, dann steht das Auto im Plan. Gelesen wird nur; in evcc verstellt die App dar&uuml;ber nichts.
- **&bdquo;Wer schaltet was&ldquo;**: je Ger&auml;t niemand, die App oder evcc, dazu Heizkurve, Netzladen und ob etwas anderes mitsteuert (zum Beispiel ein Energiemanager oder eine Steuerbox des Netzbetreibers). Gefragt wird nur, was du ausw&auml;hlst. Ein neuer Schaltweg plant zuerst nur; schalten darf er nach bestandenem Schalt-Test.

## Autos

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;F&uuml;rs ganze Haus&ldquo; &rarr; **&bdquo;Autos&ldquo;** &ndash; freiwillig, und nur zu sehen, wenn evcc deine Autos kennt. Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; steht je Auto der Name und wie voll es ist. evcc nennt den Ladestand nur, solange das Auto angesteckt ist. Danach zeigt die Seite den letzten bekannten Stand mit Uhrzeit.
Meldet Home Assistant den Ladestand auch unterwegs, zum Beispiel &uuml;ber die Integration des Herstellers, w&auml;hlst du hier je Auto den Sensor in Prozent. L&auml;sst du das Feld leer, bleibt es beim letzten bekannten Stand. Am Planen und Laden &auml;ndert sich dadurch nichts.

Steht in evcc etwas als Fahrzeug, das kein Auto ist, zum Beispiel ein M&auml;hroboter oder ein Akku, schaltest du dort **&bdquo;Das ist kein Auto&ldquo;** ein. Die App plant es dann nicht mehr als Auto und zeigt es bei den Autos nur, solange es angesteckt ist. evcc l&auml;dt es weiter wie bisher. Die Wahl kannst du jederzeit zur&uuml;cknehmen.

## Ladepunkte

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;Autos und Laden&ldquo; &rarr; **&bdquo;Ladepunkte&ldquo;** &ndash; freiwillig, und nur zu sehen, wenn evcc mehrere Ladepunkte kennt. Angehakt sind die, die die App zeigt und plant. Nimm den Haken bei denen weg, die du hier nicht brauchst, zum Beispiel bei einer zweiten Wallbox f&uuml;r G&auml;ste. Du kannst sie jederzeit wieder dazunehmen. Geladen wird &uuml;berall weiter wie bisher.

## Wann die Autos fahren

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;F&uuml;rs ganze Haus&ldquo; &rarr; **&bdquo;Wann die Autos fahren&ldquo;** &ndash; freiwillig, und nur zu sehen, wenn evcc deine Autos kennt. Hier gibst du je Auto an, woran die App erkennt, dass morgen gefahren wird:

- **Wecker am Android-Handy** (der Sensor f&uuml;r den n&auml;chsten Wecker aus der Home-Assistant-App): Ein Wecker am Morgen hei&szlig;t Fahrt, kein Wecker hei&szlig;t keine Fahrt. Auf dem iPhone gibt es diesen Sensor nicht.
- **Kalender:** Ein Termin hei&szlig;t Fahrt, kein Termin hei&szlig;t keine Fahrt. Nimm nur einen Kalender, in dem wirklich jede Fahrt steht.
- **Arbeitstag-Sensor** (Integration &bdquo;Arbeitstag&ldquo;): Er kennt Wochenenden und Feiertage, deinen Urlaub nicht.
- **Schalter:** &bdquo;An&ldquo; hei&szlig;t Fahrt, bis du ihn ausschaltest. &bdquo;Aus&ldquo; gilt nur f&uuml;r den n&auml;chsten Tag.

Bei mehreren gen&uuml;gt es, wenn einer eine Fahrt meldet. Keine Fahrt gilt nur, wenn alle das sagen. Danach zeigt dir die Seite, was die App gerade daraus liest. L&auml;sst du das Feld leer, gilt, was die App aus den bisherigen Fahrten gelernt hat.

Der Plan f&uuml;rs Haus rechnet mit diesen Angaben. Am Laden &auml;ndert sich erst etwas, wenn du **&bdquo;Ladepl&auml;ne in evcc aussetzen und erg&auml;nzen&ldquo;** einschaltest; ab Werk ist das aus. Daf&uuml;r muss &bdquo;Autoladen abstimmen&ldquo; eingeschaltet sein. Dann gilt:

- Ohne Fahrt setzt die App den Ladeplan in evcc f&uuml;r diesen Tag aus. Das Auto l&auml;dt dann nur bis zur Mindestladung und mit Sonne. Danach schaltet sie den Plan wieder ein.
- F&uuml;r eine Fahrt ohne Plan legt sie in evcc einen einmaligen Ladeplan an.
- Ist es unklar, l&auml;dt evcc, wie du es dort eingestellt hast.
- &Auml;nderst du einen Plan in evcc selbst, gilt deiner. Mindestladung, Lademodus und Ladelimit verstellt die App nie.
- F&auml;llt die App aus, w&auml;hrend ein Plan ausgesetzt ist, schaltet Home Assistant ihn wieder ein.

Wann gefahren wird, bleibt in deinem Haus und steht nicht im Protokoll, das du herunterladen kannst.

## Eigene Kacheln

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;F&uuml;rs ganze Haus&ldquo; &rarr; **&bdquo;Eigene Kacheln&ldquo;** &ndash; freiwillig. Hier zeigst du auf der Seite &bdquo;Strom + W&auml;rme&ldquo;, was dein Haus sonst noch hat, zum Beispiel eine Zisterne, eine Gartenpumpe oder die R&auml;ume. Du w&auml;hlst einen Namen, einen gro&szlig;en Wert, weitere Werte f&uuml;rs Fenster, dazu auf Wunsch einen F&uuml;llstand in Prozent und ein Bild. Statt einer eigenen Kachel k&ouml;nnen die Werte auch im Fenster einer anderen Kachel stehen. Auf Wunsch tr&auml;gt die Kachel einen Schalter, zum Beispiel f&uuml;r die Zirkulationspumpe: Du schaltest ihn mit einem Knopf auf der Seite, die App tut es nie von selbst. Was die App schon selbst stellt, l&auml;sst sich hier nicht w&auml;hlen. Geplant wird mit einer eigenen Kachel nichts.

Liegt auf einer eigenen Kachel ein Wasser-, Rauch- oder Gasmelder, steht sein Alarm ganz oben auf der Seite, ebenso eine St&ouml;rung, eine leere Batterie oder ein Melder, der ausf&auml;llt. Ist es nur ein Regensensor, schaltest du das an der Kachel ab. Entfernst du eine Kachel, bleibt in Home Assistant alles, wie es ist.

## Namen der Kacheln

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;F&uuml;rs ganze Haus&ldquo; &rarr; **&bdquo;Namen der Kacheln&ldquo;** &ndash; freiwillig. Hier gibst du den Kacheln der Seite &bdquo;Strom + W&auml;rme&ldquo; eigene Namen, zum Beispiel &bdquo;Solardach&ldquo; statt &bdquo;PV&ldquo;. Schneller geht es &uuml;ber den Stift im Fenster einer Kachel. Der Name gilt auf der Kachel und in ihrem Fenster, geplant und geschaltet wird wie vorher. Ein leeres Feld bringt den Namen der App zur&uuml;ck.

Alle Solarfl&auml;chen stehen in einer Kachel, auch die Module am Zusatzakku, jede Fl&auml;che einmal. Willst du f&uuml;r einen Wechselrichter eine eigene Kachel: Men&uuml; &rarr; &bdquo;Kacheln anordnen&ldquo;, dann &bdquo;trennen&ldquo; neben der Fl&auml;che und speichern. Die PV-Kachel zeigt weiter die Leistung von allen zusammen. &bdquo;zur PV&ldquo; oder das Ziehen auf die PV-Kachel nimmt ihn wieder auf. Einzeln gibt es nur, was einen eigenen Messwert hat. Misst dein Zusatzakku seine Module &uuml;ber einen anderen Sensor als die Fl&auml;che, stehen sie zweimal da: W&auml;hle dann an beiden Stellen denselben.

Zwei Kacheln gleicher Art, zum Beispiel beide Akkus, kannst du zusammenlegen: Men&uuml; &rarr; &bdquo;Kacheln anordnen&ldquo;, dann die eine mitten auf die andere ziehen und speichern. Oben steht die Leistung zusammen, darunter je Teil alles, was vorher auf seiner eigenen Kachel stand. &bdquo;trennen&ldquo; l&ouml;st sie wieder. Auch die gemeinsame Kachel kann einen eigenen Namen haben.

Am Handy r&uuml;ckt beim Anordnen nach, was unter einer weggenommenen Kachel steht, und neben den Puffer passt eine zweite Kachel. &bdquo;L&uuml;cken schlie&szlig;en&ldquo; r&auml;umt alle L&uuml;cken auf einmal auf.

## Wer bekommt Meldungen?

Seite &bdquo;Einrichtung&ldquo; &rarr; &bdquo;Meldungen und Zug&auml;nge&ldquo; &rarr; **&bdquo;Wer bekommt Meldungen?&ldquo;** &ndash; die Handys (Home-Assistant-App), die eine Meldung bekommen, wenn etwas faul ist.
Ohne eigenen Rechner meldet die Integration selbst: eine Benachrichtigung in Home Assistant, ein Push an die gew&auml;hlten Handys, eine
Entwarnung, wenn es wieder gut ist, und &bdquo;Steuerung meldet sich nicht&ldquo;, wenn die App schweigt. Den Stand zeigen die Sensoren
**Systemcheck** (Klartext) und **Systemcheck Problem** (an/aus). Gemeldet wird auch, wenn der Schalt-Test eines eingeschalteten Ger&auml;ts
bis Tag 28 nicht erneuert ist.

**Grenze am Hausanschluss:** Tr&auml;gst du sie ein, schaut die App jede Minute auf den Stromz&auml;hler. Zieht das Haus zu viel, pausiert erst das Unwichtigere. Der Plan rechnet die Grenze schon vorher ein: Haushaltsger&auml;te, elektrische Heizungen, L&auml;ufe der W&auml;rmepumpe aus dem Netz und das Vorladen der Autos weichen gro&szlig;en Lasten aus, und der Hausakku hilft dort mit.
Passt die W&auml;rmepumpe nicht mehr hinein, macht zum Beispiel ein Heizstab ihr Platz. Bekommt sie zwei Stunden lang keinen, versucht sie es einmal trotzdem; klappt das nicht, bekommst du eine Meldung.
Eine W&auml;rmepumpe &uuml;ber SG-Ready bremst die App damit nicht, ein Schalt-Test achtet nicht auf die Grenze: teste nicht, w&auml;hrend Herd und Wallbox laufen.
Meldet der Stromz&auml;hler nichts, h&auml;lt die Grenze nichts an. Gilt bei dir &bdquo;kein Netzstrom f&uuml;r die W&auml;rmepumpe&ldquo;, bleibt sie dann nach etwa einer halben Stunde aus, bis er wieder z&auml;hlt.

## Mehrere Tage voraus

Die Steuerung plant nicht nur heute und morgen, sondern sieben Tage voraus: Sonne, K&auml;lte und Schnee der n&auml;chsten Tage flie&szlig;en in den
Plan f&uuml;r Akku, Puffer und Ger&auml;te ein (zum Beispiel heute mehr W&auml;rme in den Puffer, wenn morgen tr&uuml;b und kalt wird). Schnee auf den
Modulen rechnet sie als weniger Sonne, f&uuml;r jede eingetragene Fl&auml;che einzeln: auf einem flachen Dach bleibt er lange liegen, von einem steilen rutscht
er oft nach ein, zwei sonnigen Tagen knapp unter null ab, an einer Fassade h&auml;lt er sich nicht. Hat eine Fl&auml;che einen eigenen Messwert, entscheidet die Messung: Liefert sie
wieder, gilt sie als frei, die anderen bleiben bedeckt. Der Stand steht in der Einrichtung unter &bdquo;PV-Anlage&ldquo; bei jeder Fl&auml;che. Ohne eingetragene Fl&auml;chen gilt eine
Schneedecke f&uuml;r die ganze Anlage. Ab zwei Autos an evcc plant die App jeden Ladepunkt einzeln und zeigt je Ladepunkt eine Linie im Zeitstrahl.

## Nur zeigen, nichts schalten

Ein Schalter gilt f&uuml;r das ganze Haus samt W&auml;rmepumpe. Die App liest, rechnet und zeigt dann alles weiter, auch die geplanten Balken im Zeitplan, schaltet aber nichts.
Oben auf der Seite &bdquo;Strom + W&auml;rme&ldquo; steht das deutlich, dazu, was ohne die App weiterl&auml;uft (evcc, der Wechselrichter, deine eigenen Automationen): Das kann die App nicht abschalten.

- **Neues Haus:** Es startet immer so. Sieh dir ein paar Tage an, was die App tun w&uuml;rde, und tippe dann oben auf **&bdquo;Ab jetzt stellen&ldquo;**. Danach pr&uuml;fst du unter &bdquo;Einrichtung&ldquo;
  jedes Ger&auml;t einmal mit dem Schalt-Test und schaltest es ein. Ohne bestandenen Test schaltet die App ein Ger&auml;t nie.
- **Sp&auml;ter wieder nur zeigen:** auf der Seite &bdquo;Strom + W&auml;rme&ldquo; unten **&bdquo;Steuerung&ldquo;** aufklappen, dort **&bdquo;Nur zeigen, nichts schalten&ldquo;**. Das kann jeder im Haus; wieder stellen lassen nur ein Admin.
  Die Ger&auml;te gehen in ihren Grundzustand, eine laufende W&auml;rmepumpe erst nach ihrer Mindestlaufzeit. Nach &bdquo;Ab jetzt stellen&ldquo; geht alles ohne neuen Schalt-Test weiter.
- **Ein einzelnes Ger&auml;t** schaltest du unter &bdquo;Einrichtung&ldquo; &rarr; &bdquo;Ger&auml;te&ldquo; aus.
- **Ganz aus:** Einstellungen &rarr; Apps &rarr; DEWO Energiesteuerung &rarr; **Stoppen**. Der Motor beendet sich in h&ouml;chstens 50 Sekunden.
  Schweigt der Motor 18 Minuten, stellt die Integration die Ger&auml;te, die sie &uuml;ber Home Assistant erreicht, einmal in ihren Grundzustand.
- **Entfernst du die Integration,** geht die App von selbst auf &bdquo;Nur zeigen&ldquo;. Entferne deshalb zuerst die Integration und dann die App.

## Protokoll herunterladen

Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; ganz unten **&bdquo;F&uuml;r Fachleute&ldquo;** aufklappen, dort im Abschnitt **&bdquo;Protokoll&ldquo;**: **&bdquo;Protokoll herunterladen (7 Tage)&ldquo;** oder **&bdquo;alles&ldquo;**. Das
geht f&uuml;r jeden angemeldeten Nutzer, auch ohne Admin-Rechte; ohne Anmeldung nie. Es entsteht eine Datei
`dewo_protokoll_<Datum>_<Uhrzeit>.tgz` (einige MB), die du per Mail oder Messenger weiterschicken kannst:

- oben `UEBERSICHT.txt` in Klartext: Zeitraum, Fassungen, ob die App erreicht wurde, Uhrvergleich App/Home Assistant, Starts,
  L&uuml;cken und Fehler je Quelle;
- darunter das Protokoll der App (jede Zeile mit Uhrzeit, Quelle und Lauf-Kennung), Zust&auml;nde, Pl&auml;ne, was die App
  verstellt hat (je Ger&auml;t: wann, vorher, nachher, warum), Standort und Einrichtungs-Entwurf,
  das eigene Protokoll der Integration, die Fassungen aller Dateien mit Pr&uuml;fsumme, `INDEX.tsv`, `MD5SUMS` und `FEHLT.txt` (was fehlt
  und warum).
- **Ohne Zugangsdaten:** Dateien mit Zug&auml;ngen kommen nie hinein; Schl&uuml;ssel, Tokens und Passw&ouml;rter werden geschw&auml;rzt; findet die letzte
  Pr&uuml;fung trotzdem einen, f&auml;llt die Datei heraus (steht in `FEHLT.txt`).
- **Ohne Namen und genauen Standort:** Aus Personen wird &bdquo;Nutzer 1&ldquo;, &bdquo;Nutzer 2&ldquo; und so weiter, der Standort steht nur auf rund 10 km genau
  darin. Auch der Name deiner Wohnung bei Tibber (oft die Stra&szlig;e) und deine Internet-Adresse f&uuml;r den Zugriff von au&szlig;en fehlen. Die App
  kennt die Namen aus den Benutzern und Personen in Home Assistant. Was sonst im Namen eines Ger&auml;ts oder Raums steht, zum Beispiel der Name eines
  Kindes ohne Benutzerkonto oder ein Ort, bleibt stehen, ebenso ein Vor- oder Nachname, der auch ein Wort ist
  (Max, Mark, Lauf, Kern) oder nur zwei Buchstaben hat, wenn er allein steht; dann sagt es die `UEBERSICHT.txt`. Sieh die
  Datei vor dem Weitergeben kurz durch, wenn dir das wichtig ist.
- Ist die App nicht erreichbar, kommt trotzdem eine Datei &ndash; mit dem Teil der Integration und dem Grund.
- Es l&auml;uft immer nur ein Download zugleich. Wird der Teil der App gr&ouml;&szlig;er als 100 MB (bei &bdquo;alles&ldquo; nach langer Zeit; das Packen dauert dann mehrere Minuten), fehlt er mit diesem
  Grund in `FEHLT.txt` &ndash; dann &bdquo;7 Tage&ldquo; w&auml;hlen.

Die App h&auml;lt ihr Protokoll h&ouml;chstens 30 Tage und 100 MB (das &Auml;lteste geht zuerst, jede K&uuml;rzung steht als Zeile im Protokoll), die
Integration ihres in h&ouml;chstens 10 Dateien zu 1 MB unter `/config/energiesteuerung/protokoll/`.

## Hilfe holen

- Am schnellsten: **&bdquo;Protokoll herunterladen&ldquo;** (siehe oben) und die Datei mit einer kurzen Beschreibung schicken &ndash; was du erwartet
  hast, was passiert ist, ungef&auml;hre Uhrzeit.
- Kurzfassung ohne Haushaltsdaten: Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr; &bdquo;DEWO Energiesteuerung&ldquo; &rarr; Men&uuml; am Eintrag &rarr;
  **Diagnose herunterladen** (Fassungen, Zustand von Motor und Integration, je Rolle nur &bdquo;liefert&ldquo;, &bdquo;tot&ldquo; oder &bdquo;fehlt&ldquo;).
- Zeigt die Seite unter &bdquo;Steuerung&ldquo; eine rote oder orange Zeile, ihren Text mitschicken.

## Update

- **Kein Auto-Update.** Schalte das automatische Aktualisieren der App nicht ein. Ein Update ist immer ein bewusster Schritt.
  Sonst kommt auch die Integration von selbst mit, und Home Assistant startet neu, ohne dass du etwas getan hast.
- **Vor jedem Update ein Teil-Backup der App** anlegen (Einstellungen &rarr; System &rarr; Sicherungen &rarr; Sicherung erstellen &rarr; Teilsicherung &rarr;
  nur &bdquo;DEWO Energiesteuerung&ldquo;). Home Assistant bietet das beim Update auch selbst an &ndash; Haken setzen.
- **App und Integration kommen zusammen.** Unter Einstellungen &rarr; Updates stehen zwei Eintr&auml;ge. Installiere einen davon, das andere holt sich Home
  Assistant dazu. Ist danach ein Neustart n&ouml;tig, **startet Home Assistant ohne R&uuml;ckfrage neu**. Passt schon alles zusammen, gibt es keinen Neustart.
  Eine Benachrichtigung sagt, wann es fertig ist oder was nicht geklappt hat.
- Wird die App dabei mit aktualisiert, legt Home Assistant vorher eine Sicherung von ihr an.
- Das gilt, wenn die Integration &uuml;ber den Marketplace installiert ist. Hast du sie von Hand kopiert, bring beide selbst auf denselben Stand und starte Home
  Assistant danach neu.

## R&uuml;ckweg und Deinstallation

- **Zur&uuml;ck auf die vorige Fassung:** die Daten der App wandern mit jeder Fassung vorw&auml;rts; der einzige R&uuml;ckweg ist das **Teil-Backup vor
  dem Update** (Einstellungen &rarr; System &rarr; Sicherungen &rarr; die Sicherung w&auml;hlen &rarr; wiederherstellen). Die Integration danach auf den
  passenden Stand zur&uuml;ck (den Ordner aus dem Stand des Repositorys der vorigen Fassung, von Hand) und Home Assistant neu starten.
  Spielst du Home Assistant selbst aus einer Sicherung zur&uuml;ck, stell auch die App aus derselben Sicherung wieder her. Sonst holt sich Home Assistant die
  Integration, die zur neueren App geh&ouml;rt, noch einmal.
  Eine Fassung, von der du zur&uuml;ckgegangen bist, kommt nicht von selbst wieder. Willst du sie sp&auml;ter doch, installiere App und Integration beide selbst.
- **Ganz entfernen:** Zuerst auf der Seite &bdquo;Einrichtung&ldquo; unter &bdquo;Ger&auml;te&ldquo; jedes Ger&auml;t antippen, das auf &bdquo;an&ldquo; steht, und
  &bdquo;Ausschalten&ldquo; w&auml;hlen. Danach zwei Minuten warten. Dann l&auml;uft alles wieder von selbst, so wie ohne die App. Sonst bleibt stehen,
  was die App zuletzt gestellt hat, zum Beispiel ein gesperrter Akku oder eine ausgeschaltete W&auml;rmepumpe. Vergisst du es, holt das L&ouml;schen der
  Integration es nach, solange die App noch l&auml;uft; danach schaltet die App nichts mehr. Entferne sie
  auch dann erst nach zwei Minuten. Dann Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr; &bdquo;DEWO Energiesteuerung&ldquo; &rarr; Men&uuml; &rarr; L&ouml;schen; danach die Integration im
  Marketplace entfernen (bzw. den Ordner `/config/custom_components/energiesteuerung` l&ouml;schen) und Home Assistant neu starten; dann
  die App deinstallieren (ihre Daten gehen mit) und das Repository unter Apps &rarr; Repositories entfernen. Der Ordner
  `/config/energiesteuerung/` (Entwurf, Protokoll der Integration) bleibt liegen, bis du ihn l&ouml;schst.

## Grenzen dieser Fassung

- Pilot: an einem fremden Standort zum ersten Mal im Einsatz.
- Ohne MQTT-Broker fehlen in Home Assistant die Zustands-Sensoren der eingebauten Steuerung f&uuml;r Fronius- und EcoFlow-Akkus. Der Plan,
  das Schalten und die Seite brauchen sie nicht.
- Netzladen des Hausakkus ist eine Einstellung mit Vorgabe aus. Kein Fernzugang, kein Ersatz f&uuml;r eine Steuerbox nach &sect;14a.

## Datenschutz: welche Daten wo bleiben

- **Alles bleibt in deinem Home Assistant.** Die App speichert in ihrem eigenen Datenordner: den Standort, ihre Einstellungen, ihr
  Protokoll (h&ouml;chstens 100 MB) und den Mitschnitt der Messwerte (h&ouml;chstens 300 MB, &auml;lteres wird gel&ouml;scht). Dieser Ordner kommt mit in
  die Sicherung der App.
- Der Zugang der App zu Home Assistant wird bei jedem Start neu geschrieben, ist nur f&uuml;r die App lesbar und **nicht** Teil der Sicherung.
- Der Motor antwortet nur im eigenen Netz; die Integration fragt ihn dort.
- **Nichts geht ins Internet** au&szlig;er diesen Abrufen f&uuml;r Wetter, Strompreise und eine Karte in der Einrichtung, und auch die nur, wenn dein Haus sie braucht:

  | Dienst | Wof&uuml;r | Was hinausgeht |
  |---|---|---|
  | Open-Meteo | Solar-Prognose, wenn du deine Solarmodule eingetragen hast | gerundeter Standort (etwa ein Kilometer), Neigung und Richtung der Module |
  | Open-Meteo | Wetter f&uuml;r den W&auml;rmeplan, wenn die App Heizung oder Speicher mitplant | gerundeter Standort (etwa ein Kilometer), Zeitzone, Neigung und Richtung einer Fl&auml;che |
  | Energy-Charts | B&ouml;rsenstrompreis, wenn die App ihn selbst holen soll oder du bei negativem B&ouml;rsenpreis nichts f&uuml;r eingespeisten Strom bekommst | Datum und Preiszone |
  | EPEX Predictor | Sch&auml;tzung der Strompreise f&uuml;r die Tage danach, nur bei dynamischem Tarif; dazu der B&ouml;rsenstrompreis, wenn Energy-Charts ausf&auml;llt | Preiszone, Tag und Zahl der Stunden |
  | Tibber | deine Strompreise, nur wenn du einen Tibber-Schl&uuml;ssel eingetragen hast | dein Tibber-Schl&uuml;ssel, nur an Tibber |
  | OpenStreetMap | die Karte, auf der du die Himmelsrichtung deiner Module einstellst; nur, wenn du dort auf &bdquo;Karte zeigen&ldquo; tippst. Home Assistant holt sie | der Kartenausschnitt um dein Haus, also dein **genauer** Standort |

  Dein Name und die Messwerte aus deinem Haus gehen an keinen dieser Dienste. Wie bei jedem Abruf sieht der Dienst die Internet-Adresse deines Anschlusses.
- Meldungen aufs Handy laufen &uuml;ber den Benachrichtigungsdienst der Home-Assistant-App.
- Beim Installieren und bei jedem Update l&auml;dt dein Ger&auml;t die Grundlage der App und eine Bibliothek aus den &uuml;blichen Quellen.
- Was andere Integrationen in Home Assistant abrufen, zum Beispiel Wetter oder Preise, richtest du dort ein. Darauf hat die App keinen Einfluss.
- Das Protokoll verl&auml;sst dein Haus nur, wenn du die Datei selbst weiterschickst.

## Optionen der App

- `pruefstandort` (Standard: aus): musst du nicht einschalten. Solange du noch nichts eingerichtet hast, l&auml;uft die App von selbst mit
  Beispielwerten und schaltet nichts. Danach gilt dein Haus.
- `discovery` (Standard: an): die App meldet sich bei der Integration (&bdquo;DEWO Energiesteuerung gefunden&ldquo;). Aus, wenn die Integration schon mit
  einem anderen Motor verbunden ist und so bleiben soll.
- `lan_probe` (frei lassen): `host:port` (mehrere mit Komma) f&uuml;r eine Messung beim Start &ndash; je Ziel ein Verbindungsaufbau ins Heimnetz,
  es wird nichts gesendet.
- `stuetze_von` (frei lassen): nur f&uuml;r den Betrieb mit einem eigenen Rechner der Steuerung im Heimnetz (`<rechner>:8770`). Frei gelassen
  rechnet der Planer mit dem Code aus der App.

## Wenn die App einmal ausf&auml;llt

St&uuml;rzt die App ab, startet Home Assistant sie von selbst wieder. Daf&uuml;r schaltet sie beim ersten Start auf ihrer Seite im Reiter **Info** den Schalter **Watchdog** ein.
Schaltest du ihn aus, bleibt er aus, und die App bleibt nach einem Absturz stehen, bis jemand sie startet.

So oder so bekommst du nach rund 25 Minuten die Meldung &bdquo;Steuerung meldet sich nicht&ldquo;, wenn sie nicht l&auml;uft, und eine zweite, wenn sie wieder rechnet.

**Was mit der W&auml;rmepumpe passiert:** F&auml;llt nur die App aus, stellt Home Assistant sie nach 10 bis 20 Minuten zur&uuml;ck, und sie regelt sich selbst. F&auml;llt der ganze Rechner mit Home Assistant aus, stellt niemand etwas:
War sie gerade gesperrt, bleibt sie gesperrt, bis der Rechner wieder l&auml;uft. Wird es zu kalt, schalte sie am Ger&auml;t selbst wieder ein. Sperrt die App sie &uuml;ber ein Relais, stellst du das Relais von Hand zur&uuml;ck.
