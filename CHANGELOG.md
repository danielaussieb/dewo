# Changelog

## 1.74.0 (Integration) und 0.77.0 (App)

- **Holz:** Kachel, Diagramm und Zeitplan nennen dieselbe Zeit zum Anheizen.
- **Warmwasser:** Meldet der F&uuml;hler ein paar Stunden nichts, weil sich die Temperatur nicht &auml;ndert, heizt die App nicht mehr unn&ouml;tig nach.
- **Strompreis:** F&auml;llt die Quelle f&uuml;r den Strompreis aus, rechnet die App mit den echten B&ouml;rsenpreisen aus einer zweiten Quelle weiter und sagt es.
- **Solarprognose:** Die Korrektur nach dem echten Ertrag der letzten Tage passt jetzt immer zu der Vorhersage, mit der die App plant.
- **W&auml;rmebedarf:** F&auml;llt ein Temperaturf&uuml;hler am Puffer eine Weile aus, lernt die App daraus nichts Falsches mehr.
- **Schalt-Test:** K&uuml;hlt ein Klimager&auml;t gerade, sagt der Test das vorher, statt durchzufallen. Meldet ein Ger&auml;t st&auml;ndig &bdquo;heizt&ldquo;, besteht er mit dem Hinweis, selbst nachzusehen. L&auml;uft ein Heizstab oder Entfeuchter nicht an, nennt er den h&auml;ufigsten Grund.
- **Nach einem Absturz:** Die App schaltet einmal den &bdquo;Watchdog&ldquo; von Home Assistant ein, der sie nach einem Absturz neu startet. Schaltest Du ihn danach aus, bleibt er aus.
- **Meldungen:** Gibt es ein eingestelltes Handy nicht mehr, zum Beispiel nach einem Wechsel, steht das als Benachrichtigung in Home Assistant.
- **Anlagenbild:** Auf schmalen Bildschirmen &uuml;berdecken sich Linien seltener.
- **Nur zeigen:** Solange die App nur zeigt, steht bei jedem Ger&auml;t, was sie nach ihrem Plan t&auml;te und warum.
- **Autos:** Hei&szlig;t der Sonnen-Modus in Deinem evcc schon &bdquo;smart&ldquo;, rechnet die App beim sp&auml;ten Laden des Hausakkus richtig mit dem Auto.
- **Einrichtung:** Soll die W&auml;rmepumpe nie Netzstrom nehmen und macht nur sie das Warmwasser, fragt die App vorher nach. Liefert ein Preis-Sensor nur den Preis von jetzt, schl&auml;gt sie zuerst den B&ouml;rsenpreis vor, den sie selbst holt. Beim Stromtarif steht, wann ein dynamischer Tarif wirklich einer ist, und beim Pufferspeicher, womit sie ohne Gr&ouml;&szlig;e rechnet.
- **Handbuch:** Was bei der Ersparnis mitz&auml;hlt, wo die Ziele stehen und wann die W&auml;rmepumpe Netzstrom nehmen darf, stimmt wieder mit der App &uuml;berein.

## 1.73.0 (Integration) und 0.76.0 (App)

- **Plan:** In H&auml;usern mit Holzkessel und vermessenem Pufferspeicher, deren W&auml;rmepumpe keinen Netzstrom nehmen darf, plant die App W&auml;rmepumpe, Heizstab, Hausakku und Holz jetzt drei Tage im Voraus in einer gemeinsamen Rechnung. Absehbare Sonne nutzt sie fr&uuml;her im Haus, &uuml;bers Jahr wird etwas weniger Strom eingespeist. Bei wechselnden Wolken l&auml;uft die W&auml;rmepumpe daf&uuml;r &ouml;fter nur kurz. Auf ein angesagtes Feuer verl&auml;sst sich der Plan nicht.
- **Hausakku:** Darf die W&auml;rmepumpe keinen Netzstrom nehmen, kauft der Haushalt nachts keinen Strom mehr zu, nur um den Akku f&uuml;r sie aufzuheben. L&auml;dt der Akku aus dem Netz, beh&auml;lt er seine Leistung, statt bei fast gleichen Preisen st&auml;ndig zu wechseln.
- **Grenze des Heizstabs:** Meldet das Ger&auml;t seine eigene Temperaturgrenze, rechnet der Plan mit ihr statt mit einem festen Wert.
- **Heizstab am Wechselrichter:** Nimmt er dem Hausakku den Strom weg, sperrt ihn die App, solange das Wasser warm genug ist, und sagt Bescheid, wenn es &ouml;fter vorkommt.
- **Ausgefallene Temperaturf&uuml;hler:** Zeigen alle F&uuml;hler am Puffer nur noch ihre letzte Zahl, merkt die App das nach einigen Stunden und verl&auml;sst sich nicht mehr darauf. Dasselbe gilt f&uuml;r den F&uuml;hler im Warmwasser, wenn eine W&auml;rmepumpe es heizt.
- **Anzeige:** Beim &Ouml;ffnen der Seite steht keine Fehlermeldung mehr hinter dem Anlagenbild. Klappt das Zeichnen einmal nicht, verschwindet der Hinweis von selbst, sobald es wieder geht.
- **Einrichtung:** Jede Angabe steht jetzt direkt bei ihrem Ger&auml;t, mit Namen und heutigem Wert, zum Beispiel die H&ouml;he der F&uuml;hler beim Pufferspeicher. &bdquo;Angaben zum Haus&ldquo; entf&auml;llt daf&uuml;r.

## 1.72.0 (Integration) und 0.75.0 (App)

- **Haushaltsger&auml;te:** Schaltest Du die Steckdose einer Waschmaschine oder eines Trockners von Hand aus, bleibt sie aus, bis Du sie wieder einschaltest. Steht ein Miele-Ger&auml;t auf SmartStart und geht vor dem Start wieder aus, sagt Dir das jetzt eine Nachricht aufs Handy. Steht der Sperrschalter auf Aus, startet eine wartende Maschine erst, wenn er wieder auf An steht.
- **W&auml;rmepumpe &uuml;ber Home Assistant:** Schaltest Du sie von Hand ein, bleibt es vier Stunden dabei. Thermostate mit Tag- und Nachtprogramm behalten ihre eigenen Temperaturen. Nimmt ein Schalter ihr den Strom, sperrt die App sie bei Frost nicht mehr. Mindestlaufzeit und Mindestpause aus Deinen Angaben gelten jetzt auch beim Schalten.
- **Urlaub:** Solange niemand da ist, plant die App kein Warmwasser und kein heimkommendes Auto mehr ein. Eine Warmwasser-W&auml;rmepumpe, die sonst auf &bdquo;off&ldquo; steht, bleibt auch dann aus, wenn ihr Temperaturf&uuml;hler lange nichts meldet.
- **Nachtspeicher:** Nach einem milden Herbst l&auml;dt er in der ersten K&auml;lte genug.
- **Warmwasser ohne Temperaturf&uuml;hler:** Der Schutz gegen Legionellen l&auml;uft einmal je Woche und h&auml;lt das Wasser danach nicht mehr dauernd hei&szlig;. Schafft das Ger&auml;t die Temperatur nicht, sagt es die Seite, wenn sein Strom gemessen wird.
- **Stromz&auml;hler und Wechselrichter:** Z&auml;hler mit getrenntem Bezug und Einspeisung gelten nicht mehr als ausgefallen, wenn eine Seite auf 0 steht. F&auml;llt einer von mehreren Wechselrichtern aus, zeigt die App den Rest und sagt, welcher fehlt.
- **Heizen nach Temperatur:** Ein ruhiger Raum gilt nicht mehr als Ausfall, und nach einem h&auml;ngenden F&uuml;hler wird nicht mehr ohne Ende geheizt.
- **Holz:** Um Holz bittet die App nur noch, wenn wirklich welches n&ouml;tig ist.
- **Einrichtung:** &Ouml;ffnest Du ein Ger&auml;t wieder, steht auf jeder Seite, was Du gew&auml;hlt hast. Die App fragt beim Hausakku, ob Plus oder Minus l&auml;dt, und der Schalt-Test pr&uuml;ft es. Ein Mindest-Ladestand und die Steilheit der Heizkurve lassen sich nicht mehr versehentlich als Schalter w&auml;hlen, und die Temperatur einer Messsteckdose wird nicht mehr als Wassertemperatur vorgeschlagen. Enphase und Huawei kommen fertig eingestellt. Nach Dingen, die sie in Deinem Haus nicht steuern kann, fragt die App nicht mehr.
- **Meldungen:** Am Monatsanfang meldet die App nicht mehr f&auml;lschlich, ein Teil der Steuerung arbeite nicht richtig.
- **Kosten:** Die App rechnet die Tage bei &bdquo;h&auml;tte gespart&ldquo; mit der genaueren Rechnung f&uuml;r Autos noch einmal. Das dauert auf einem Raspberry Pi etwa zwei Tage.
- **Datenbank:** Home Assistant speichert von der App nur noch, was sich wirklich &auml;ndert. Die Datenbank w&auml;chst dadurch deutlich langsamer.

## 1.71.0 (Integration) und 0.74.0 (App)

- **Einrichtung:** Klingt ein Messwert oder Relais nach einem anderen Ger&auml;t, fragt die App einmal nach. W&auml;hlst Du einen Messwert neu, benutzen ihn auch die Regeln der Ger&auml;te aus der Einrichtung. Hinweise und die Liste beim &Uuml;bernehmen nennen Namen statt Kennungen, und fehlt in Home Assistant der Ort, steht das jetzt auch an der PV-Anlage.
- **Pufferspeicher:** Wer andere Pufferf&uuml;hler w&auml;hlt, muss nichts weiter umstellen: Hat der alte kWh-Wert keinen Wert mehr, rechnet der Plan mit den gew&auml;hlten F&uuml;hlern. Fallen zu viele davon aus, h&auml;lt der Plan einen kalten Puffer nicht mehr f&uuml;r voll.
- **Kosten:** Springt die Ladeanzeige des Hausakkus oder steht die Messung still, rechnet die Ersparnis trotzdem mit der richtigen Akkugr&ouml;&szlig;e. &bdquo;H&auml;tte gespart&ldquo; ber&uuml;cksichtigt jetzt, dass evcc die Sonne anders auf Auto und Hausakku verteilt, wenn der Akku anders geladen ist. Steht ein Ger&auml;t im Minus, weil der Vorteil beim Hausakku z&auml;hlt, sagt die Karte das dazu.
- **Meldungen:** Stellt eine Automation oder ein anderes Programm ein Ger&auml;t immer wieder um, sagt die App das jetzt. Ebenso, wenn sie nach dem Ausschalten etwas in evcc nicht zur&uuml;cknehmen kann, weil evcc nicht antwortet.
- **Anzeige:** Solarfl&auml;chen zeigen nachts 0 W statt &bdquo;Messwert fehlt&ldquo;, Ger&auml;te stehen nach einem Neustart der App nicht mehr doppelt da, und ein ausgefallener Z&auml;hler verf&auml;lscht den Verbrauch im Bild nicht mehr.

## 1.70.0 (Integration) und 0.73.0 (App)

- **Pufferspeicher:** Die App sch&auml;tzt jetzt auch mit wenigen Temperaturf&uuml;hlern verl&auml;sslicher, wie viel W&auml;rme im Puffer steckt. Bis zu f&uuml;nf F&uuml;hler und ihre H&ouml;he lassen sich eintragen, alles freiwillig.
- **PV-Fl&auml;chen:** Die App pr&uuml;ft jetzt selbst, ob der Hausakku wirklich in einem Messwert steckt, und zeigt im PV-Fenster, wenn ein Messwert nicht stimmen kann.
- **Was dem Plan fehlt:** Die App nennt jetzt selbst, welche Angaben zu deinem Haus ihr noch fehlen, womit sie bis dahin rechnet und wof&uuml;r sie sie braucht. Der Knopf &bdquo;Eintragen&ldquo; f&uuml;hrt direkt hin.
- **Einrichtung:** Bleibt eine Modulfl&auml;che leer und du sagst, dass es weitere gibt, erkl&auml;rt die Seite jetzt, was fehlt. Vorher blieb sie ohne ein Wort stehen.
- **H&auml;user ohne W&auml;rmepumpe:** Die App fragt nicht mehr nach Sensoren, die es dort nicht gibt.

## 1.69.0 (Integration) und 0.72.0 (App)

- **Holz:** Steht bei K&auml;lte schon bald das n&auml;chste Feuer an, bittet die App gleich um zwei F&uuml;llungen nacheinander. So wird das Haus seltener k&uuml;hl.
- **Brenndauer:** Die App misst selbst, wie lange eine F&uuml;llung im Holzkessel heizt, und plant damit das n&auml;chste Anheizen. Daf&uuml;r muss die W&auml;rme je F&uuml;llung eingetragen sein und ein F&uuml;hler das Feuer sehen. Nach drei Feuern gilt die Messung.
- **Zusatzakku:** Begonnenes Nachladen bricht nicht mehr ab. Kommt rechtzeitig eigene Sonne, wartet er auf sie, statt vorher Netzstrom zu laden.
- **Kalender:** Bei Urlaub, gro&szlig;em Verbrauch und &bdquo;Kein Holz bis&ldquo; &ouml;ffnet sich am Android-Handy jetzt ein Kalender statt des Drehrads.
- **Autos:** Die Kachel &bdquo;Autos&ldquo; nennt den n&auml;chsten Ladeplan aus evcc mit Ziel und Uhrzeit.
- **Kostenkarte:** Sie zeigt weiter, was die App gespart h&auml;tte, bis sie zum ersten Mal wirklich etwas anders steuert.
- **Einrichtung:** Auf der Startseite siehst du jetzt bei jedem Teil, ob die App ihn schaltet (an oder aus) oder ob er nur eingerichtet ist, auch bei zugeklappten Gruppen.
- **Zwei Programme:** Steuert ein zweites Programm wie EOS denselben Akku, sagt die App das jetzt deutlich und nennt, was zu tun ist.

## 1.68.0 (Integration) und 0.71.0 (App)

- **Schalt-Test:** Schaltet beim Test etwas anderes dazwischen, nennt dir die App die Automation oder das Skript, wenn Home Assistant es aufgeschrieben hat. Nach bestandenem Test ist der Weg bis zum letzten Schritt fertig, und Meldungen nennen den wahren Grund.
- **Sicherheit im Zeitstrahl:** Klammern zeigen, welche Stunden des Strom-Plans sicher und welche voraussichtlich so kommen. Dein Haus misst das selbst. Die ersten Klammern erscheinen fr&uuml;hestens drei bis vier Tage nach dem Update.
- **Farben:** Jede Sache hat &uuml;berall dieselbe Farbe, in den Kacheln, im Diagramm und im Zeitplan. Die Sonnenvorhersage ist gelb, Geplantes ist blasser oder gestrichelt.
- **Warmwasser in der Kostenkarte:** Steuert die App dein elektrisches Warmwasser, zeigt die Kostenkarte jetzt auch, was das gebracht hat.
- **Auto mit Ladeplan in evcc:** Der Plan zeigt das Auto mit der Leistung, mit der evcc wirklich l&auml;dt.
- **Ausf&auml;lle:** Fehlen die Werte der Heizung, plant die App Akku, Auto und Ger&auml;te weiter und sagt dir das. Mit unm&ouml;glichen F&uuml;hlerwerten rechnet sie nicht mehr, und nach einem kurzen Fehler macht sie von selbst weiter.
- **Einrichtung:** Hat dein Haus zwei D&auml;cher, w&auml;hlt sie nicht mehr nur eines als ganze Anlage vor. Beim Zusatzakku fragt sie, wie viel er abgibt. Die &Uuml;bersicht nennt mehr, was noch fehlt.
- **Sperren:** Dein Sperrschalter gilt jetzt auch an Klimager&auml;t und Thermostat. Kann ein eingetragener Schalter die W&auml;rmepumpe gar nicht sperren, sagt die Einrichtung das und schaltet sie nicht ein.
- **Preis:** Mit Tag- und Nachtpreis steht der Preis von jetzt auf der Kachel.

## 1.67.0 (Integration) und 0.70.0 (App)

- **Ersteinrichtung am St&uuml;ck:** Fehlt die App oder die Integration, f&uuml;hrt dich der andere Teil hin. Die Integration installiert die App auf Wunsch selbst, danach geht es mit der Einrichtung weiter.
- **Zur&uuml;ck:** Alle Fragen der Ersteinrichtung haben jetzt &bdquo;Zur&uuml;ck&ldquo;. Deine Eingaben bleiben auch nach einer Fehlermeldung stehen.
- **Klarere Fragen** zu W&auml;rmepumpe und Hausakku. Schalter, die sich widersprechen, nimmt die Einrichtung nicht mehr an.
- **Zusatzakku:** Ein Zusatzakku am Ladeschalter l&auml;dt jetzt in den g&uuml;nstigsten Stunden nach und sofort nur noch, kurz bevor er leer ist. Das geht mit jedem Zusatzakku, dessen Ladestand gemessen wird und dessen Ladeschalter die App schalten darf. Ab wann, ab wann sofort und bis wohin er l&auml;dt, stellst du bei der Einrichtung oder unter &bdquo;Konfigurieren&ldquo; ein. H&ouml;rt dein Akku von selbst fr&uuml;her auf zu laden, merkt sich die App das.
- **Waschmaschine und Trockner an der Steckdose:** Nach dem Schalt-Test f&uuml;hrt dich die App Schritt f&uuml;r Schritt durchs Anlernen und zeigt, was sie gemessen hat.

## 1.66.0 (Integration) und 0.69.0 (App)

- **Strompreise der n&auml;chsten Tage:** Hinter den bekannten Preisen rechnet die App jetzt immer mit der Vorhersage. Die Preise des Vortags nimmt sie nur noch, wenn es keine Vorhersage gibt. Im Diagramm steht, was davon gilt.
- **Warmwasser:** Der Plan f&auml;llt nicht mehr aus, wenn sich die Temperatur im Speicher stundenlang nicht &auml;ndert.
- **Ladegrenze des Hausakkus:** L&auml;dt dein Akku nie ganz voll, tr&auml;gst du die Grenze unter &bdquo;Konfigurieren&ldquo; ein. Der Plan rechnet dann damit.
- **Warmwasser aus Strom im Bild:** L&auml;dt eine Warmwasser-W&auml;rmepumpe oder ein Elektroboiler, zeigen Kachel und Anlagenbild das mit Leistung und Linie. Lange Ger&auml;tenamen bleiben in der Kachel.
- **&bdquo;H&auml;tte gespart&ldquo;** rechnet genauer, wenn ein F&uuml;hler kurz ausf&auml;llt oder die Akkuanzeige springt, und wird auch auf kleinen Rechnern fertig.
- **Haushaltsger&auml;te:** Die App warnt nicht mehr, wenn ein Ger&auml;t trotz einer Fehlermeldung von Home Assistant gestartet ist. Kennt sie den Verbrauch deiner Waschmaschine oder deines Trockners im ausgeschalteten Zustand, reichen vor dem n&auml;chsten Start f&uuml;nf Minuten Pause statt einer halben Stunde. Du kannst auch erst Start dr&uuml;cken und das Ger&auml;t dann gleich anmelden.
- **Schneller:** Die App startet ihre Rechenschritte schneller und belastet kleine Rechner weniger.

## 1.65.1 (Integration) und 0.68.1 (App)

- Das Diagramm &bdquo;Verlauf und Plan&ldquo; zeigt alle Kurven und Farben wieder durchgehend klar. Wie sicher der Strom-Plan ist, steht jetzt nur noch in einem schmalen Streifen unter den Uhrzeiten: kr&auml;ftig hei&szlig;t sicher, zart eher sicher, leer noch offen.
- Links neben dem Diagramm liegen keine Texte mehr &uuml;bereinander, wenn du eine Uhrzeit in der Zukunft abliest.

## 1.65.0 (Integration) und 0.68.0 (App)

- **R&uuml;ckblick zeigt alles:** An einem vergangenen Tag stehen unter dem Diagramm jetzt auch die Warmwasserkurve, die Ladest&auml;nde, der Stromverbrauch je Ger&auml;t und was die App geschaltet hat. Was nicht aufgezeichnet ist, steht so da.
- **Warmwasser und Elektroheizung als eigene Kategorie:** Ihr Strom stand im Diagramm beim Haushalt oder bei den Ger&auml;ten. Jetzt hat er eigene Farben. Gerechnet war er richtig.
- **Autos vorladen:** Die App rechnet mit den vorhergesagten Strompreisen, wie sie sind, und l&auml;dt auch dann vor, wenn der Vorteil klein ist.
- **W&auml;rmepumpe in der Einrichtung:** Der Satz, bis zu welcher Temperatur sie den Puffer l&auml;dt, nennt jetzt das Ladeziel, das du angegeben hast.

## 1.64.0 (Integration) und 0.67.0 (App)

- **Elektrische Heizungen im Plan des ganzen Hauses:** Infrarotheizung, Klimager&auml;t und Nachtspeicher werden jetzt zusammen mit Akku, Sonne, Warmwasser und Haushaltsger&auml;ten geplant statt vorab. Sie laufen dann, wann es f&uuml;r das ganze Haus am g&uuml;nstigsten ist, und es wird dabei nie k&auml;lter als bisher.
- **W&auml;rmepumpe im Plan des ganzen Hauses:** Die Heizungs-W&auml;rmepumpe rechnet jetzt mit Akku, Autos, Warmwasser und Ger&auml;ten in einem Plan. Das spart im Mittel nichts, ist aber ein Rechenweg statt zwei. H&auml;user mit Ruhezeit planen wie bisher.
- **Nachtspeicher:** Wie voll er ist, rechnet die App jetzt aus dem Strom, der wirklich geflossen ist. Vorher konnte sie ihn f&uuml;r gef&uuml;llt halten, obwohl er nur kurz geladen hatte.
- **Wie sicher ist der Plan?** Im Diagramm ist der Plan jetzt dort kr&auml;ftig, wo er sicher ist, und blass, wo noch alles offen ist. Oben steht in einem Satz, bis wann oder ab wann er sicher ist.
- **Was dem Plan fehlt:** Neu in &bdquo;Was die App gelernt hat&ldquo;. Die App sagt, was ihr zu einem besseren Plan noch fehlt, was nicht zu den Messungen passt und was nicht n&ouml;tig ist.
- **Kacheln am Handy anordnen:** Es r&uuml;ckt nach, was unter einer weggenommenen Kachel steht, und neben den Puffer passt eine zweite Kachel. Der neue Knopf &bdquo;L&uuml;cken schlie&szlig;en&ldquo; r&auml;umt auf einmal auf.
- **Warmwasser nennt seine Quelle:** Im Diagramm steht beim Warmwasser, woher die W&auml;rme im Plan kommt, zum Beispiel vom Holzofen oder von der Sonne.
- **Warmwasser klarer:** Ein durchgehender Lauf steht nicht mehr in St&uuml;cken da. Der Verbrauch nennt zuerst den Strom, nach ein paar Tagen den gemessenen, wenn das Ger&auml;t einen Leistungssensor hat. Kurze Aussetzer des Temperaturf&uuml;hlers verf&auml;lschen das Gelernte nicht mehr.
- **&bdquo;H&auml;tte gespart&ldquo; genauer:** L&uuml;cken in der Messung und Strom, den der Akku im Stehen verliert, z&auml;hlen jetzt mit. Zur&uuml;ckliegende Tage werden neu gerechnet, soweit die Daten daf&uuml;r noch da sind.
- **Schalt-Test f&uuml;r den Heizstab am Wechselrichter:** Der Test l&auml;uft jetzt auch, w&auml;hrend der Heizstab heizt.
- **W&auml;rmepumpe mit Pufferspeicher:** Auch beim Ein- und Ausschalten gelten jetzt die Werte, die du in der Einrichtung angegeben hast.
- **Tageswert der Solaranlage:** Er z&auml;hlt jetzt alle Fl&auml;chen, auch die am Zusatzakku. Die Extrazeile darunter entf&auml;llt.

## 1.63.0 (Integration) und 0.66.0 (App)

- **Warmwasser im Plan des ganzen Hauses:** Warmwasser mit eigener W&auml;rmepumpe oder Elektroboiler wird jetzt zusammen mit Akku, Sonne und Haushaltsger&auml;ten geplant statt vorab. Es l&auml;uft dann, wann es f&uuml;r das ganze Haus am g&uuml;nstigsten ist, und wird dabei nie k&auml;lter als ohne App.
- **Verlauf und Plan zum Zur&uuml;ckbl&auml;ttern:** Mit den Pfeilen oder &uuml;ber den Kalender siehst du jeden vergangenen Tag. So weit zur&uuml;ck, wie Home Assistant genaue Werte aufhebt, in Viertelstunden, davor in Stunden. Geladen wird ein Tag erst, wenn du ihn ansiehst.
- **Wie gut war die Vorhersage?** Im selben Bild liegt gestrichelt, was am Tag davor an Sonnenstrom vorhergesagt war, dazu beide Summen des Tages. Mit einem Tipp auf einen Namen in der Legende blendest du die Fl&auml;che oder Linie aus und wieder ein.
- **Ladepunkte ausw&auml;hlen:** Kennt evcc mehrere Ladepunkte, w&auml;hlst du unter &bdquo;Autos und Laden&ldquo;, welche die App zeigt und plant. Geladen wird &uuml;berall weiter wie bisher.
- **Heizstab am Fronius Ohmpilot:** Der Wechselrichter regelt den Heizstab weiter. Die App kann ihn jetzt sperren, solange Auto oder W&auml;rmepumpe den Sonnenstrom brauchen. Lege dazu unter &bdquo;Ger&auml;te&ldquo; einen &bdquo;Heizstab, den der Wechselrichter regelt&ldquo; an.
- **Warmwasser mit Sonne:** Warmwasser mit eigener W&auml;rmepumpe oder Elektroboiler nutzt mittags zuerst die Sonne, statt abends den Akku zu leeren.
- **Pumpe mit Pause:** L&auml;uft die Umw&auml;lzpumpe deiner Heizung zu festen Zeiten nicht, tr&auml;gst du das unter &bdquo;Das gilt in deinem Haus&ldquo; ein. Der W&auml;rmeplan rechnet dann mit dem Bedarf danach. Die App schaltet hier nichts.
- **Hausakku &uuml;ber evcc:** Steuert evcc den Hausakku, kann die App jetzt auch das Laden sperren, wenn der Akku das kann (ab evcc 0.318). In H&auml;usern ohne Auto h&auml;lt sie ihn damit im Sommer schonend auf mittlerem Stand.
- **Einrichtung schneller:** Beim &Ouml;ffnen bereitet sie einmal alles vor und zeigt dabei einen Balken. Danach &ouml;ffnen die Unterpunkte deutlich schneller, auch auf einem Raspberry Pi.
- **Plan schneller gerechnet:** In H&auml;usern mit W&auml;rmepumpe und Pufferspeicher rechnet die App deutlich schneller. Am Plan selbst &auml;ndert sich dadurch nichts.
- **Keine falschen St&ouml;rungen:** &bdquo;Nur zeigen&ldquo; gilt nicht mehr als St&ouml;rung, und ein paar Watt unter null an einer ruhenden Wallbox nicht mehr als Ausfall.

## 1.62.0 (Integration) und 0.65.0 (App)

- **Das ist kein Auto:** Steht in evcc ein M&auml;hroboter oder ein Akku als Fahrzeug, schaltest du das unter &bdquo;Autos&ldquo; ein. Die App plant ihn dann nicht mehr als Auto. evcc l&auml;dt ihn weiter wie bisher.
- **Wann die Autos fahren:** Je Auto kannst du angeben, woran die App erkennt, dass morgen gefahren wird: am Wecker des Android-Handys, an einem Kalender, am Arbeitstag-Sensor oder an einem Schalter. Das ist freiwillig. Die Seite zeigt gleich, was die App gerade daraus liest, und der Plan rechnet damit.
- **Ladepl&auml;ne nach Fahrtagen:** Schaltest du &bdquo;Ladepl&auml;ne in evcc aussetzen und erg&auml;nzen&ldquo; ein, setzt die App an Tagen ohne Fahrt den Ladeplan in evcc aus und legt f&uuml;r eine Fahrt ohne Plan einen an. Ab Werk ist das aus. Ist es unklar, l&auml;dt evcc wie eingestellt, und was du in evcc selbst &auml;nderst, gilt immer.
- **Autos unterwegs z&auml;hlen im Plan:** Die App rechnet mit der Ladung, die ein Auto nach seiner &uuml;blichen R&uuml;ckkehr braucht, und mit der gemessenen Ladeleistung.
- **Schalter auf einer eigenen Kachel:** Eine eigene Kachel kann jetzt einen Schalter tragen, zum Beispiel f&uuml;r die Zirkulationspumpe. Du w&auml;hlst ihn unter &bdquo;Eigene Kacheln&ldquo; und schaltest ihn direkt auf der Seite. Die App schaltet ihn nie von selbst.
- **Eine PV-Kachel f&uuml;r alle Fl&auml;chen:** Alle PV-Fl&auml;chen stehen in einer Kachel, auch die am Zusatzakku. Unter &bdquo;Anordnen&ldquo; bekommt jeder Wechselrichter auf Wunsch seine eigene.
- **Anlagenbild klarer:** Jede Linie hat ihren eigenen Weg, und was gerade flie&szlig;t, liegt immer vorn. In der Kachel Verbrauch steht bei einem Ger&auml;t dieselbe Leistung wie auf seiner eigenen Kachel.
- **Warmwasser und Akku im Verlauf:** Die Warmwasserkurve nennt beim Antippen die Temperatur zu jeder Zeit und zeigt, wann nachgeheizt wird. Im Fenster des Akkus siehst du, wie viel Ladestrom aus dem Netz und wie viel aus der Sonne kam, wenn beides gemessen wird.
- **Einrichtung der PV klarer:** Die Felder sagen, was hinein geh&ouml;rt. Ein Gesamtz&auml;hler geht ausdr&uuml;cklich und bleibt sichtbar. Legt die Einrichtung einen Helfer an, sagt sie es vorher.
- **Gro&szlig;er Verbrauch geplant:** Steht etwas an, das viel Strom braucht und das die App nicht kennt, tr&auml;gst du unter den drei Punkten Beginn, Ende und Leistung ein. Der Plan rechnet damit.
- **Kein Holz bis** (H&auml;user mit Holzkessel): Legt eine Weile niemand Holz nach, tr&auml;gst du ein, bis wann. So lange plant die App kein Holz, und die W&auml;rmepumpe darf einspringen, wenn die Sonne nicht reicht.
- **Heizkurve selbst nachstellen:** Unter &bdquo;Ziele des Hauses&ldquo; kannst du erlauben, dass die App die Heizkurve in kleinen Schritten h&ouml;her stellt, wenn es l&auml;nger zu kalt ist. Wird es zu warm, geht sie zur&uuml;ck, aber nie unter deinen Wert. Ab Werk ist das aus.
- **F&uuml;hler-Aussetzer schalten nichts mehr:** Springt ein Temperaturf&uuml;hler pl&ouml;tzlich auf 0 &deg;C, gilt er als ausgefallen. Bisher konnte die App das f&uuml;r einen eiskalten Raum halten und heizen. Echter Frost z&auml;hlt weiter.
- **Einstellungen an einem Ort:** Einige Werte, zum Beispiel Zeiten und Grenzen f&uuml;r Holz, die Zieltemperatur der W&auml;rmepumpe und die Grenzen des Puffers, standen bisher teils nur als Regler in Home Assistant. Die App &uuml;bernimmt sie beim ersten Lauf einmalig. Danach &auml;nderst du sie in den Einstellungen der App, der alte Regler wirkt nicht mehr.

## 1.61.0 (Integration) und 0.64.1 (App)

- **SmartStart am Geschirrsp&uuml;ler:** Die App startet ihn jetzt wirklich zur g&uuml;nstigsten Zeit. Bisher wies ihre eigene Sicherheitssperre den Startbefehl ab, und er startete erst am Ende der eingestellten Zeit selbst.

## 1.61.0 (Integration) und 0.64.0 (App)

- **Ein Update gen&uuml;gt:** Installierst du die App oder die Integration, holt sich Home Assistant das andere dazu und startet, wenn n&ouml;tig, ohne R&uuml;ckfrage neu. Das gilt, wenn die Integration &uuml;ber den Marketplace installiert ist. Bei diesem Update installierst du noch einmal beide selbst und startest Home Assistant danach neu.
- **Tageswerte auf jeder Kachel:** Die Kacheln im Anlagenbild zeigen, was heute bezogen, eingespeist, erzeugt und verbraucht wurde, wie lange die W&auml;rmepumpe lief und was der Plan noch erwartet. Das gilt in jedem Haus und kommt allein aus den Messwerten, die du eingerichtet hast.
- **Eigene Kacheln:** Unter &bdquo;Eigene Kacheln&ldquo; legst du Kacheln f&uuml;r alles an, was die App nicht kennt, zum Beispiel Zisterne oder Zimmer. Wasser-, Rauch- und Gasmelder darauf melden sich oben auf der Seite.
- **Kacheln umbenennen und zusammenlegen:** Unter &bdquo;Namen der Kacheln&ldquo; gibst du jeder Kachel deinen eigenen Namen, zum Beispiel &bdquo;Balkon&ldquo; statt &bdquo;Zusatz-PV&ldquo;. Zusammengelegte Kacheln zeigen alle Angaben ihrer Teile. Die Autokachel ist auch schmal gut lesbar, und du ziehst sie wieder an der Ecke gr&ouml;&szlig;er.
- **Fenster mit Verlauf:** Tippst du eine Kachel an, siehst du die letzten sieben Tage und den Verlauf &uuml;ber 24 Stunden oder 3 Tage. Beim Hausakku stehen Laden und Entladen darunter.
- **Woher ein Wert kommt:** Im Fenster einer Kachel steht jetzt bei jedem Wert, woher er kommt, zum Beispiel &bdquo;direkt aus evcc&ldquo; oder &bdquo;aus evcc, &uuml;ber Home Assistant&ldquo;.
- **Autos und evcc:** Gibst du eine Wallbox an, sagt dir die Einrichtung jetzt, dass evcc das Laden &uuml;bernimmt, und wie du es verbindest. Ohne evcc plant die App dein Auto nicht mit.
- **Heizung, die auch das Warmwasser heizt:** Meldet deine Gas-, &Ouml;l- oder Pelletheizung, wohin sie gerade heizt, kannst du den Messwert zuordnen. Das Anlagenbild zeigt dann die Linie dorthin. Das ist freiwillig.
- **Einrichtung klarer:** Am Schluss steht alles, was noch fehlt, und womit die App bis dahin rechnet. Zeigt die W&auml;rmepumpe ihren Strom als Minus, fragt die App verst&auml;ndlich und nur einmal nach.
- **Sensoren leichter finden:** Hei&szlig;en zwei Sensoren gleich, steht ihre Kennung dabei. Lange Laufzeiten stehen in Stunden statt in Sekunden da. Eine PV-Fl&auml;che mit mehreren Messwerten zeigt deren Summe.
- **Geschirrsp&uuml;ler:** Kennt das Ger&auml;t SmartStart, nennt die Einrichtung ihn auch so.
- **W&auml;rmepumpe oder Ger&auml;t entfernt:** Nimmst du ein Teil aus deiner Anlage heraus, verschwindet auch seine Automatik.
- **Was die App gelernt hat:** Tippst du beim Hausverbrauch einen Tag an, siehst du seine Stunden und den Strom je Ger&auml;t. Ein Fragezeichen erkl&auml;rt die Farben.
- **Haushaltsger&auml;te im Plan:** Ger&auml;te, die die App selbst startet, blockieren im Plan keine gewohnte Uhrzeit mehr. Sie z&auml;hlen nach Wahrscheinlichkeit und in der g&uuml;nstigsten Zeit bis zur Frist.
- **Hausverbrauch:** Passen Netz, PV und Akku nicht zusammen, sagt die App das, statt 0 W zu zeigen, und rechnet den Hausakku von selbst richtig ein. In &bdquo;PV: Erzeugung heute&ldquo; geht jetzt auch ein Gesamtz&auml;hler. Ein Ger&auml;t, das in evcc und als Verbraucher eingetragen ist, z&auml;hlt nur einmal.
- **Solar-Prognose aus evcc:** Die App versteht auch die kommende Form der Solar-Prognose von evcc und sagt klar Bescheid, wenn sie eine neuere nicht lesen kann.
- **Aufger&auml;umt:** Vier alte Helfer f&uuml;r den Strompreis werden nicht mehr beschrieben.

## 1.60.0 (Integration) und 0.63.0 (App)

- **Seite kompakter:** Das Warmwasser steht im Bild und gleich unter der Akkukurve. Autos zeigen Name und Ladestand. Was die App nicht steuert und nicht misst, steht in einer Zeile. Urlaub tr&auml;gst du im Men&uuml; mit den drei Punkten ein.
- **Ladestand der Autos:** Meldet Home Assistant ihn auch unterwegs, kannst du den Sensor in der Einrichtung w&auml;hlen. Das ist freiwillig. Erkennt evcc ein angestecktes Auto nicht, behauptet die Seite bei den anderen nicht mehr, sie seien nicht angesteckt.
- **Holzkessel vollst&auml;ndig einrichten:** Du kannst jetzt auch den Zustand, die Kesseltemperatur, die Volllaststunden und die Leistung angeben. Ohne Abgasf&uuml;hler erkennt die App das Feuer am Zustand. Aus Volllaststunden und Leistung schl&auml;gt sie vor, wie viel W&auml;rme eine F&uuml;llung bringt. Sind die Volllaststunden zugeordnet, stehen W&auml;rme heute und im Monat im Fenster des Kessels.
- **Gas, &Ouml;l, Pellets, Fernw&auml;rme:** Dieselben Angaben, dazu Z&auml;hler und Preis. Das Fenster zeigt Verbrauch und Kosten f&uuml;r heute und den Monat. In bestehenden H&auml;usern erscheint das nach &bdquo;Alles noch einmal durchgehen&ldquo; und &bdquo;&Uuml;bernehmen&ldquo;.
- **Laufende Haushaltsger&auml;te:** Dauert ein Lauf l&auml;nger als gedacht, bleibt das Ger&auml;t bis zum Schluss im Zeitplan sichtbar. Meldet es seine Restzeit, gilt die. Startet ein Ger&auml;t, obwohl Home Assistant einen Fehler meldet, z&auml;hlt der Lauf jetzt als Start der App.
- **Seite nach einem Update:** Sie l&auml;dt sich von selbst neu. Du musst die Home-Assistant-App daf&uuml;r nicht mehr schlie&szlig;en. Bricht die Verbindung kurz ab, bleibt der letzte Stand stehen.
- **Messwerte je PV-Fl&auml;che wirken jetzt:** Die App erkennt daran, ob eine Fl&auml;che nach Schnee wieder liefert. Bisher wurden sie gespeichert, aber nicht gelesen.
- **Geschirrsp&uuml;ler &uuml;ber SmartStart:** Stell am Ger&auml;t Programm und SmartStart ein, die App startet ihn zur g&uuml;nstigsten Zeit. H&ouml;rt er nicht auf das Startsignal, versucht die App es einmal auf dem bisherigen Weg. Sonst startet er am Ende der eingestellten Zeit selbst. Die T&uuml;r darfst du zwischendurch &ouml;ffnen und nachlegen.
- **Heiz- und Warmwasserger&auml;te mit eigenem Stromz&auml;hler:** Ihr Strom steckt nicht mehr im Hausverbrauch und steht genau einmal im Plan. Der Preis eines Warmwasserlaufs stimmt, und &bdquo;Auto: Ladeziel&ldquo; meldet keinen Fehler mehr, wenn nichts fehlt.
- **Verbrauch vom ersten Tag an:** Ein neu eingerichtetes Haus rechnet seinen &uuml;blichen Verbrauch aus den letzten drei Wochen, die Home Assistant schon aufgezeichnet hat.
- **PV-Kachel mit deinen Fl&auml;chen:** Die Kachel, ihr Fenster und die Kurve zeigen die Fl&auml;chen, die du eingerichtet hast, mit deinen Namen und Messwerten. Passt ihre Summe nicht zur Leistung der ganzen Anlage, sagt die App das.
- **Anlagenbild:** Solarthermie, Holz, W&auml;rmepumpe und Heizkessel zeigen nur noch den Speicher, den sie gerade laden, nach den eingerichteten Temperaturen.
- **Aufger&auml;umt:** Ungenutzter Code aus der ersten Fassung ist entfernt.

## 1.59.0 (Integration) und 0.62.0 (App)

- **Einrichtung in Gruppen:** Die Startseite der Einrichtung ist in aufklappbare Gruppen geordnet. Zugeklappt siehst du, wo etwas fehlt, neu oder aus ist. &bdquo;Rahmen f&uuml;rs Autoladen&ldquo; hei&szlig;t jetzt &bdquo;Autoladen abstimmen&ldquo;.
- **Elektroheizung:** Jede elektrische Heizung l&auml;sst sich einrichten, am Schalter oder Thermostat, nach dem Raum, nur wenn es drau&szlig;en kalt ist, oder beides. Zwei Heizk&ouml;rper an einem Eintrag lassen sich aufteilen. Hat der Plan nichts mehr vor, geht sie jetzt schon bei der Wunschtemperatur aus.
- **Hybrid-Wechselrichter:** H&auml;ngt der Hausakku am Wechselrichter, kannst du das jetzt angeben. Die Seite erkl&auml;rt auch, dass jeder MPPT-Eingang eine eigene Fl&auml;che ist und mehrere Fl&auml;chen an einem Wechselrichter h&auml;ngen d&uuml;rfen.
- **Felder leeren:** Freiwillige Angaben lassen sich wieder entfernen, nicht nur &auml;ndern.
- **Neustart von Home Assistant:** F&auml;llt ein Neustart in die Planrechnung, schaltet die App nicht mehr alles kurz aus und wieder an. Unn&ouml;tige Meldungen bleiben aus. Was danach wirklich fehlt, meldet die App nach einer halben Stunde, bei mehreren Neustarts nach h&ouml;chstens zwei Stunden.
- **Was der Strom gekostet hat:** Haushaltsger&auml;te, die die App gestartet hat, und das Laden der Autos z&auml;hlen mit.
- **Anzeige:** Alle Fenster sind auch im dunklen Design lesbar. W&auml;chter und Planung sagen in Klartext, was los ist.

## 1.58.0 (Integration) und 0.61.0 (App)

- **Schnee je Modulfl&auml;che:** Die App rechnet jetzt f&uuml;r jede Fl&auml;che einzeln, wie lange der Schnee liegt. Steile Fl&auml;chen sind fr&uuml;her frei als flache.
- **Messwert je Fl&auml;che:** Gibst du bei einer Fl&auml;che an, welcher Sensor die Leistung nur dieser Module misst (zum Beispiel der MPPT-Eingang am Wechselrichter), merkt die App selbst, wann sie wieder frei ist. Das ist freiwillig.
- **Was die App gespart h&auml;tte:** Solange die App Hausakku und W&auml;rmepumpe noch nicht steuert, steht unter &bdquo;Was der Strom gekostet hat&ldquo;, was sie gespart h&auml;tte, auch wenn es teurer geworden w&auml;re. Hausakku, Warmwasser und Autos z&auml;hlen, soweit die App sie steuern kann.
- **Miele SmartStart:** Ist dein Waschger&auml;t in der App zum Starten &uuml;ber Home Assistant eingerichtet, geht jetzt auch SmartStart: SmartGrid am Ger&auml;t einschalten, Programm und SmartStart w&auml;hlen, Start dr&uuml;cken. Die App startet es zur g&uuml;nstigsten Zeit, sp&auml;testens startet es selbst.
- **Einrichtung am Handy:** Sie passt jetzt genau auf den Bildschirm; die Kopfzeile rutscht nicht mehr unter die Statusleiste.

## 1.57.0 (Integration) und 0.60.0 (App)

- **PV-Fl&auml;chen und Wechselrichter:** Je Fl&auml;che steht jetzt alles auf einer Seite: Name, Leistung, Neigung, Himmelsrichtung und ihr Wechselrichter. Solar-Prognose und Messwerte der ganzen Anlage stehen einmal darunter.
- **Prognose genauer:** Wei&szlig; die App, welche Fl&auml;chen am selben Wechselrichter h&auml;ngen, rechnet sie f&uuml;r diese zusammen h&ouml;chstens mit seiner Leistung. Ordnest du nichts zu, bleibt die Prognose wie bisher.
- **Wetter an jedem Standort:** Liegt Schnee auf den Modulen, plant die App jetzt auch in H&auml;usern ohne Pufferspeicher mit weniger Solarstrom. Die Einrichtung zeigt, f&uuml;r welchen Ort sie Wetter und Sonne rechnet.
- **Hausakku schonen:** Er l&auml;sst sich jetzt in drei Stufen laden: viel Reserve, ausgewogen oder stark schonen. Seine Ladegrenze wird h&ouml;chstens jede halbe Stunde umgestellt, das schont das Ger&auml;t.
- **Haushaltsger&auml;te:** Meldet das Ger&auml;t selbst, wie lange sein Programm dauert, plant die App mit dieser Zeit. In der Nachricht aufs Handy kannst du jetzt w&auml;hlen, bis wann es fertig sein soll, und siehst, was das spart. Bei Ger&auml;ten an der Steckdose fragt sie je Lauf, ob er kurz, normal oder lang ist. Die Nachricht kommt au&szlig;erdem schneller.
- **Einrichtung am PC:** Schrift und Abst&auml;nde sind kleiner, so passt deutlich mehr auf den Bildschirm. Am Handy bleibt alles, wie es ist.
- **Einrichtung schneller:** Seiten, die bisher rund drei Sekunden brauchten, sind auf unserem Pr&uuml;frechner nach etwa einer halben Sekunde da.
- **Klarere Hinweise:** Die Einrichtung sagt jetzt, wenn nach einem Update ein Neustart von Home Assistant fehlt und wenn die App alte Angaben behalten hat. &bdquo;Pflicht&ldquo; steht nur noch, wo es ohne Antwort nicht weitergeht.
- **Einrichtung neu beginnen:** Alle Fragen noch einmal, ohne die alten Antworten. Bis du &uuml;bernimmst, l&auml;uft alles weiter, und zur&uuml;ck geht es auch.
- **Startseite aufger&auml;umt:** Das Anlagenbild beginnt jetzt ganz oben. Dar&uuml;ber stehen nur noch Zustand und Wetter. Abwesenheit, W&auml;chter, Anordnen und Einrichtung findest du im Men&uuml; mit den drei Punkten. St&ouml;rungen stehen weiter gleich oben. Selbst verschobene Kacheln behalten ihren Platz.
- **Kennzahlen unter dem Bild, in jedem Haus:** Dort stehen jetzt, soweit es das im Haus gibt: ab wann Holz n&ouml;tig ist, wie lange der Akku reicht und welcher Anteil des Stroms in den letzten 30 Tagen nicht aus dem Netz kam. Antippen zeigt mehr.
- **Warmwasser-W&auml;rmepumpe plant sichtbar voraus:** Fehlt der App die Gr&ouml;&szlig;e des Speichers, sagt sie das jetzt und f&uuml;hrt mit einem Knopf zu dieser Angabe. Ist sie eingetragen, siehst du die geplanten Ladezeiten auch, solange die App nur anzeigt.
- **Laufende Ger&auml;te richtig erkannt:** Geschirrsp&uuml;ler und Waschmaschine stehen jetzt f&uuml;r den ganzen Lauf als ein Balken da, nicht nur, solange sie heizen. Misst ein Z&auml;hler nur wenig Strom, etwa die Pumpe einer Gastherme, steht dort grau &bdquo;zieht Strom&ldquo; statt &bdquo;l&auml;uft&ldquo;.
- **Plan bleibt stehen:** Bricht die Verbindung kurz ab, verschwindet der Plan nicht mehr. Die Seite sagt, von wann er ist, und fragt gleich noch einmal nach. Schaust du dir eine andere Uhrzeit an, steht oben am Akku die Uhrzeit und unten bei den Ger&auml;ten &bdquo;jetzt&ldquo;.

## 1.56.0 (Integration) und 0.59.0 (App)

- **Warmwasser-W&auml;rmepumpe mit &bdquo;off&ldquo;:** Als gewohnte Betriebsart geht jetzt auch &bdquo;off&ldquo;. Das passt, wenn am Ger&auml;t nur eine Temperatur f&uuml;r alle Betriebsarten eingestellt ist. Die App h&auml;lt das Wasser dann selbst warm, auch ohne Sonne. F&auml;llt die App aus, stellt Home Assistant das Ger&auml;t auf die Betriebsart zum Laden, damit das Wasser nicht kalt wird.
- **Warmwasser einrichten:** Die Betriebsart mit Heizstab l&auml;sst sich wieder abw&auml;hlen. Wer ein &auml;lteres Ger&auml;t erstmals vorausplanen l&auml;sst, wird jetzt auch nach den Zeiten und dem Schutz gegen Legionellen gefragt.
- **Protokoll am Handy:** Beim &Uuml;bertragen siehst du, wie viel schon da ist. Kommt 45 Sekunden lang nichts, bricht es ab und sagt es.

## 1.55.0 (Integration) und 0.58.0 (App)

- **Zahnrad an jeder Kachel:** Es f&uuml;hrt jetzt gleich zu den Einstellungen genau dieses Teils: vom Puffer zum Puffer, von der Solaranlage zur Solaranlage, vom Ger&auml;t zum Ger&auml;t. Gibt es dort nichts einzustellen, steht kein Zahnrad da.
- **Solarmodule am Handy:** Die Himmelsrichtung verstellt sich beim Scrollen nicht mehr, und den Namen einer Fl&auml;che &auml;nderst du direkt in der &Uuml;berschrift.
- **Protokoll schneller:** Es ist fr&uuml;her fertig. Bekommt die Seite keine Antwort, fragt sie nach 20 Sekunden neu statt endlos zu warten. Am Android-Handy zeigt sie, wie viel schon angekommen ist.

## 1.54.0 (Integration) und 0.57.0 (App)

- **Warmwasser mit Weitblick:** Eine Warmwasser-W&auml;rmepumpe mit eigenem Speicher und ein Elektroboiler werden jetzt mehrere Tage vorausgeplant: zuerst mit deinem Solarstrom, sonst in den billigsten Stunden, und nie k&auml;lter als mit ihrem eigenen Regler. Die App lernt, wann ihr warmes Wasser braucht; feste Zeiten, Netzstrom und die Gr&ouml;&szlig;e des Speichers stellst du bei Bedarf selbst ein. Auf Wunsch macht sie das Wasser gegen Legionellen regelm&auml;&szlig;ig einmal hei&szlig;, sp&auml;testens nach der Frist, die du nennst, und l&auml;sst den Lauf aus, wenn es nachweislich schon hei&szlig; genug war.
- **Hausakku im Sommer:** F&uuml;llt die Sonne ihn morgen und &uuml;bermorgen sicher wieder, l&auml;dt er nur so weit, wie du ihn brauchst, oft bis 50 oder 70 %. So altert er langsamer. Einmal im Monat l&auml;dt er ganz voll. Willst du das nicht, w&auml;hle beim Hausakku &bdquo;M&ouml;glichst fr&uuml;h voll&ldquo;. Mit einem Auto wird er oft trotzdem ganz voll.
- **Zweiter Steuerer:** Steuert schon jemand anderes dasselbe Ger&auml;t, zum Beispiel evcc oder EOS connect, sagt die App es und stellt nicht dagegen. Sie nimmt dann zur&uuml;ck, was sie selbst in evcc gestellt hat, damit zum Beispiel die W&auml;rmepumpe nicht weiterl&auml;uft. Beim reinen Zeigen meldet sie keine St&ouml;rung mehr.
- **Optimizer in evcc:** Er darf an bleiben, solange er nur ber&auml;t. Die App h&auml;lt erst an, wenn seine Automatik wirklich stellt.
- **Holz-Zeit:** K&uuml;hlt der Puffer oben schon ab, richtet sich die App danach, wie schnell das geht. Vorher konnte sie das Holz zu sp&auml;t ansagen.
- **Die App pr&uuml;ft sich selbst:** Sie meldet, wenn der Hausakku oder ein Zusatzakku dem Plan nicht folgt, wenn die Steuerung l&auml;nger als zw&ouml;lf Stunden ausgeschaltet ist und wenn auf dem Ger&auml;t mit Home Assistant der Platz knapp wird.
- **Shelly-Schalter an Heizger&auml;ten:** Geht ein Schalter bei einem Ausfall nicht mehr von selbst aus, sagt die App es und nennt die Zeit, die wieder hineingeh&ouml;rt.
- **Protokoll am Handy:** In der Home-Assistant-App erscheint nach dem Packen der Knopf &bdquo;Datei speichern&ldquo;, dazu ein Link zum Kopieren. Vorher kam die Datei dort manchmal nicht an. Eine Stra&szlig;e mit Hausnummer wird jetzt auch dann geschw&auml;rzt, wenn sie im Namen eines Sensors steckt.

## 1.53.0 (Integration) und 0.56.0 (App)

- **W&auml;rmepumpe:** Scheint bald die Sonne, wartet sie darauf. Bisher begann sie manchmal kurz davor mit Strom aus dem Netz und h&ouml;rte nach einer halben Stunde wieder auf.
- **Schatten auf dem Dach:** Die App lernt von selbst, zu welcher Stunde Schatten auf den Modulen liegt. Sie rechnet erst damit, wenn die Vorhersage dadurch an mindestens sieben Tagen besser war, fr&uuml;hestens nach rund zw&ouml;lf Tagen.
- **Home Assistant Green und Raspberry Pi 4:** Die App rechnet den Plan schneller und nimmt sich mehr Zeit, Autos und Haushaltsger&auml;te mitzurechnen. Ist dein Rechner zu langsam, sagt sie es im Systemcheck.
- **Warmwasser und Holz:** Schafft es die W&auml;rmepumpe nicht allein, bittet die App rechtzeitig um Holz, bevor das Duschwasser zu kalt wird.
- **Holz-Zeit:** Hat dein Puffer eigene Regler in Home Assistant und du gibst seine Gr&ouml;&szlig;e an, gelten die Regler jetzt weiter. Vorher kam die Holz-Zeit dann zu sp&auml;t.
- **Einrichtung:** Zuerst kommen nur die Pflichtfelder. Alles Weitere ist eingeklappt; was du &uuml;berspringst, bleibt als offen sichtbar.
- **Strompreis:** Die Einrichtung zeigt die Preiskurve f&uuml;r heute und morgen und sagt, ob sie zum Planen reicht. Zeigt ein Sensor nur den Preis von jetzt, holt sie die Preise von Tibber selbst.
- **Warmwasser-W&auml;rmepumpe:** Die Einrichtung fragt klar danach, auch neben Gas oder &Ouml;l, und f&uuml;hrt gleich zum Einrichten. Im Bild steht sie samt ihrem Speicher.
- **Fehlt eine Zahl,** zum Beispiel die Akkugr&ouml;&szlig;e, steht das am Teil und am Feld, auch wenn die App vorerst mit einer Annahme rechnet.
- **Messwerte antippen** zeigt ihren Verlauf. Ist ein Wert schon woanders gew&auml;hlt, f&uuml;hrt ein Knopf dorthin.
- **evcc:** Antwortet evcc nicht oder fehlt die Adresse, steht das am betroffenen Teil.
- **Meldungen:** Auch seltene sagen jetzt in ganzen S&auml;tzen, was los ist und was zu tun ist. Weitere Hinweise klappst du auf &bdquo;Strom + W&auml;rme&ldquo; gleich oben auf.
- **Nach mehreren Abst&uuml;rzen** schaltet die App nach dem &Uuml;bernehmen nichts von selbst ein, bis du die gesperrten Automatiken wieder eingeschaltet hast.

## 1.52.0 (Integration) und 0.55.0 (App)

- **Einrichtung:** Sie hat jetzt eine Startseite &bdquo;Dein Haus&ldquo;. Jeder Teil zeigt, ob er fertig ist, ob noch etwas fehlt oder ob er noch nicht &uuml;bernommen ist, und dahinter liegt alles zu diesem Teil. Alle Automatiken stehen mit Schalter an einer Stelle.
- **&Uuml;bernehmen:** Vorher steht jede &Auml;nderung mit vorher und jetzt da.
- **Nach dem &Uuml;bernehmen** startet die App selbst neu und schaltet wieder ein, was vorher lief. Nur ein neuer Schaltweg wartet auf seinen Schalt-Test. Das gilt auch beim R&uuml;ckg&auml;ngigmachen.
- **App neu starten:** Klappt der Neustart nicht von selbst, steht ein Knopf da, der es tut.
- **Nur nachsehen:** Wer in der Einrichtung nichts &auml;ndert, muss auch nichts &uuml;bernehmen.
- **Modulfl&auml;chen:** Jede Fl&auml;che kann einen eigenen Namen bekommen.
- **Meldungen:** Jede Warnung sagt, was los ist und was du tun kannst, auf der Seite und am Handy. Nach dem Ausschalten eines Ger&auml;ts kommt kein Fehlalarm mehr.
- **Schalt-Test:** Einen bestandenen Test klickst du mit &bdquo;Gesehen&ldquo; weg, dann ist er auf allen Bildschirmen weg.
- **Protokoll herunterladen:** Die Seite zeigt, dass gepackt wird, und die Datei kommt erst, wenn sie fertig ist.

## 1.51.0 (Integration) und 0.54.0 (App)

- **Einrichtung:** Jeder Schritt zeigt, die wievielte seiner Seiten du gerade siehst und was danach kommt.
- **W&auml;rmepumpe &uuml;ber evcc:** Stellt evcc die W&auml;rmepumpe, gibt es in Home Assistant jetzt auch daf&uuml;r ein Fenster mit Zustand und Grund.
- **Zeitplan:** Das Diagramm nennt das Ende der Akku-Sperre auf die Viertelstunde genau, wie der Satz am Akku.
- **Einrichtung:** Die Frage, wer den Hausakku sonst noch steuert, nennt jetzt auch die App des Stromanbieters.
- **Karte und Kachel der Haushaltsger&auml;te:** Beide zeigen denselben Vorschlag f&uuml;r den Start wie die App.
- **Einrichtung, zur&uuml;ckbl&auml;ttern:** Wer einen Sensor oder die Solar-Prognose selbst gew&auml;hlt hat, beh&auml;lt seine Wahl, auch wenn danach evcc dazukommt.
- **Einrichtung mit zwei W&auml;rmepumpen oder einer zweiten Heizung:** Ein Hinweis sagt, womit die App rechnet und was sie nicht tut.
- **Konfigurieren, W&auml;rmequelle:** Wurde sie nie angegeben, steht dort nicht mehr &bdquo;Erdreich&ldquo;, und die Auswahl l&auml;sst sich speichern.
- **Einrichtung mit evcc:** Wer die Adresse von evcc am Ende selbst eingetippt hat, bekommt keine falsche Fehlermeldung mehr.
- **Schalt-Test:** Wartet er noch auf etwas, erscheint &bdquo;Jetzt testen&ldquo; von selbst, sobald es geht.
- **Ladepumpe (bisher Umw&auml;lzpumpe):** Beim Hinzuf&uuml;gen gibt es nur noch vier Fragen, die passende Temperatur ist vorgeschlagen, und der Plan rechnet mit derselben.
- **Umbenannte Sensoren:** Benennst du einen Sensor in Home Assistant um, &uuml;bernimmt die App den neuen Namen nach etwa einer halben Minute von selbst und sagt es dir. Schalter und Regler, die sie stellt, w&auml;hlst du weiterhin selbst neu aus.

## 1.50.0 (Integration) und 0.53.0 (App)

- **F&auml;llt die App aus,** nimmt die Integration auch die Preisgrenze zur&uuml;ck, die die App in evcc gesetzt hat.
- **Einrichtungsseite:** Wer die Adresse von evcc speichert, bleibt auf der Seite und sieht &bdquo;Gespeichert&ldquo;.
- **evcc ohne die evcc-Integration:** Wer evcc hat, aber nicht die evcc-Integration in Home Assistant, tr&auml;gt in der Einrichtung nur die Adresse von evcc ein. Das Auto steht dann im Plan.

## 1.49.0 (Integration) und 0.52.0 (App)

- **Einrichtung:** Wer zur&uuml;ckgeht, w&auml;hrend die App noch rechnet, kommt jetzt genau einen Schritt zur&uuml;ck. Was auf einer Seite schon ge&auml;ndert war, bleibt unter &bdquo;Angefangen&ldquo; liegen, auch nach dem Neuladen.
- **Ger&auml;t einrichten:** Die Leistung l&auml;sst sich in W oder kW eintragen. Wechselt die Art des Ger&auml;ts, bleiben Name und Leistung stehen. Misst der gew&auml;hlte Sensor schon das Netz oder den Akku, fragt die Einrichtung einmal nach.
- **Einrichtung:** Die letzte Seite zeigt gleich, was sich &auml;ndert, und z&auml;hlt nur, was wirklich anders wird.
- **Ziele:** Ein Ziel, das unter &bdquo;Neu einrichten&ldquo; ge&auml;ndert wird, gilt jetzt auch, wenn es fr&uuml;her unter &bdquo;Konfigurieren&ldquo; anders gew&auml;hlt war. Die Regel zum Netzstrom der W&auml;rmepumpe &auml;ndert sich nie ungefragt.
- **Zeitplan:** Lange Ger&auml;tenamen bleiben auch am kleinen Handy unterscheidbar.
- **Wallbox:** Fehlen ihre Werte in Home Assistant, sagt die Einrichtung jetzt auch, dass das Auto im Plan fehlt.
- **Ger&auml;te:** Der Leistungssensor eines Ger&auml;ts darf jetzt auch in kW messen. Die App rechnet &uuml;berall um: beim Schalten, beim Lernen und in der Anzeige.

## 1.48.0 (Integration) und 0.51.0 (App)

- **Name und Bild:** Die Integration hei&szlig;t in Home Assistant jetzt &bdquo;DEWO Energiesteuerung&ldquo; wie die App und hat ein eigenes Bild. Hast du ihr selbst einen Namen gegeben, bleibt er.
- **Konfigurieren:** Vier Bereiche statt einer langen Liste: Ger&auml;te, Ziele und Grenzen, Dein Haus, Meldungen und Zug&auml;nge. Was noch fehlt, steht vorn.
- **Ger&auml;t einrichten:** Angaben, Schalt-Test und Automatik gehen in einem Zug, mit einem &bdquo;Fertig&ldquo; am Ende. Der Test startet weiter erst, wenn du ihn anklickst.
- **Schalt-Test:** &bdquo;Noch einmal testen&ldquo; steht jetzt am Ger&auml;t und an jedem Ergebnis, auch wenn der Test schon bestanden ist. &bdquo;Ansehen&ldquo; zeigt auch einen Test, der gerade fertig wurde.
- **Akkus:** Auf der Kachel und im Zeitstrahl steht jetzt der wirkliche Grund, warum ein Akku wartet, l&auml;dt oder abgibt. Bisher hie&szlig; es bei jedem Halten &bdquo;spart f&uuml;r teurere Stunden&ldquo;, auch wenn er nur leer war.
- **W&auml;rmepumpe:** L&auml;uft sie nur noch ihre Mindestzeit, steht im Zeitband, bis wann. Bisher stand dort, warum sie gerade nicht starten w&uuml;rde.

## 1.47.0 (Integration) und 0.50.0 (App)

- **Nur zeigen, nichts schalten:** Ein Schalter f&uuml;r das ganze Haus samt W&auml;rmepumpe. Die App rechnet und zeigt weiter, was sie tun w&uuml;rde, schaltet aber nichts. Er ersetzt &bdquo;Steuerung anhalten&ldquo; und &bdquo;W&auml;rmepumpe anhalten&ldquo;.
- **Neues Haus:** Es startet mit &bdquo;Nur zeigen&ldquo;. Oben auf der Seite steht &bdquo;Ab jetzt stellen&ldquo;. Bei bestehenden H&auml;usern &auml;ndert sich nichts.
- **Schalt-Test:** Er schaltet jetzt jedes Ger&auml;t echt und sieht nach, ob es wirklich l&auml;uft. Vorher steht da, was passiert und wie lange es dauert. H&auml;lt ihn eine Regel deines Hauses auf, gibt es &bdquo;Trotzdem jetzt testen&ldquo;, einmalig.
- **Integration entfernt:** Die App geht dann von selbst auf &bdquo;Nur zeigen&ldquo;.
- **Das gilt in deinem Haus:** Alle Regeln, nach denen die App plant, stehen auf einer Seite: Wunschtemperatur, untere Grenze, Laufzeiten und Ruhezeiten der W&auml;rmepumpe. Das meiste l&auml;sst sich dort gleich &auml;ndern.
- **Einrichtung:** Sie hat nur noch einen Weg, unsere Seite &uuml;ber das Zahnrad. Zur&uuml;ck geht darin Schritt f&uuml;r Schritt. &bdquo;Neu konfigurieren&ldquo; hei&szlig;t dort &bdquo;Alles noch einmal durchgehen&ldquo;.
- **Einrichtung:** Steht der Wert, mit dem die App etwas ausschalten soll, gerade schon so da, fragt sie einmal nach. So fallen vertauschte Schalter auf.
- **Einrichtung:** Dieselbe Zahl oder dasselbe Relais l&auml;sst sich nicht mehr f&uuml;r zwei Aufgaben eintragen.
- **Zwei Marken im Haus:** Wechselrichter und Akkus verschiedener Hersteller erkennt die Einrichtung jetzt als zwei Anlagen. Bisher schlug sie manchmal nur eine davon vor.
- **Ladeziel der W&auml;rmepumpe:** Passt die Angabe nicht zu dem, was im Pufferspeicher gemessen wurde, fragt die Einrichtung einmal nach.
- **Anlagenbild:** Mehrere Z&auml;hler mit gemischten Einheiten (W und kW) werden richtig zusammengez&auml;hlt.
- **Zeitstrahl am Rechner:** Die Zeitlinie folgt der Maus wieder, auch wenn sie schon feststeht. Seit der letzten Fassung sprang sie erst beim Loslassen.
- **Uhrzeiten:** In der Karte Urlaub l&auml;sst sich jede Uhrzeit mit der Tastatur eingeben. Bisher wurde aus 18 die Stunde 08.

## 1.46.0 (Integration) und 0.49.0 (App)

- **Zeitstrahl:** Alles, was die App einplant, steht jetzt von selbst als Balken im Zeitstrahl, auch was sp&auml;ter dazukommt.
- **Zeitstrahl:** Die Zeitlinie l&auml;sst sich &uuml;berall ziehen, auch auf den Zeilen der Ger&auml;te. Die Uhrzeit bleibt beim Scrollen sichtbar.
- **Zeitstrahl am Handy:** Aufgeklappt nennt eine Zeile auch, was morgen eingeplant ist. Bisher endete sie am Rand des Bildes.
- **Zeitstrahl:** Sagt ein Haushaltsger&auml;t selbst, dass es l&auml;uft, steht das auch dort. Bisher stand ein Geschirrsp&uuml;ler mitten im Lauf als &bdquo;aus&ldquo; da, weil er beim Sp&uuml;len lange wenig Strom braucht.
- **Fr&uuml;here Tage:** Zu mehr &Auml;nderungen steht jetzt der Grund in verst&auml;ndlichen Worten. Ein gelungener Start steht nicht mehr als &bdquo;nicht angenommen&ldquo; da.
- **Haushaltsger&auml;te:** &Uuml;bernimmt die App ein Ger&auml;t mit Fernstart, kommt die Nachricht wenige Sekunden nach dem T&uuml;rschlie&szlig;en. Kurz danach steht in derselben Nachricht auch die Startzeit, ohne noch einmal zu klingeln.
- **Anhalten:** Nach einer eingespielten Sicherung oder einer neu installierten App wirken die Kn&ouml;pfe zum Anhalten sofort. Bisher kam &bdquo;Schl&uuml;ssel falsch&ldquo;.
- **Neu installiert:** Vor der Einrichtung sagt die Seite &bdquo;Strom + W&auml;rme&ldquo; jetzt, was zu tun ist, und f&uuml;hrt mit einem Knopf dorthin. Bisher stand dort eine Fehlermeldung.
- **Einrichtung am Handy:** Die Zur&uuml;ck-Geste geht genau einen Schritt zur&uuml;ck, deine Eingaben bleiben liegen.
- **Nur empfehlen:** F&uuml;r solche Ger&auml;te verlangt die Einrichtung keinen Schalt-Test mehr.
- **evcc mit zwei W&auml;rmeerzeugern:** Beim &Uuml;bernehmen fragt die App, welcher davon die W&auml;rmepumpe ist, und schaltet nur diesen.
- **Zwei Wechselrichter:** Die Einrichtung h&auml;lt keinen mehr f&uuml;r die ganze Anlage. Sie schl&auml;gt beide vor oder l&auml;sst dich w&auml;hlen. Das gilt auch f&uuml;r ein Dach mit Balkonkraftwerk daneben.
- **Urlaub:** Auf der Seite &bdquo;Strom + W&auml;rme&ldquo; tr&auml;gst du ein, wann niemand zu Hause ist. Es gilt f&uuml;r alles, was die App plant oder stellt.
- **Automatik aus:** Ist die Automatik eines Ger&auml;ts aus oder noch nie eingeschaltet, steht das jetzt so auf der Kachel und im Zeitstrahl. Bisher stand dort &bdquo;Nicht angemeldet&ldquo; oder ein Satz, der nicht stimmte.
- **Haushaltsger&auml;te:** Verschiebt sich der geplante Start um mehr als eine halbe Stunde, nennt die Nachricht auf dem Handy die neue Zeit, ohne noch einmal zu klingeln.
- **Leistung der W&auml;rmepumpe:** Liegt die eingetragene Leistung an kalten Tagen weit neben der Messung, steht es auf der Karte &bdquo;Was die App gelernt hat&ldquo;.
- **Schalt-Test:** Nach dem Test bietet die Seite &bdquo;Einschalten&ldquo; nur noch an, wenn die App es auch annimmt. Sonst steht dort, warum nicht.
- **Heizkurve:** Ein Nein in der Einrichtung kommt jetzt auch in der App an, ein sp&auml;teres Ja ebenso.
- **evcc:** Antwortet unter der eingetragenen Adresse nichts, sagt es das Feld vor dem &Uuml;bernehmen.
- **Speicher:** Vertauschte F&uuml;hler (oben k&auml;lter als unten) fallen beim Eintragen auf.
- **Zeitstrahl am Handy:** Soll das Holz erst sp&auml;ter angeheizt werden, steht dort die Uhrzeit. &bdquo;Holz anheizen&ldquo; ohne Uhrzeit hei&szlig;t: jetzt gleich.

## 1.45.0 (Integration) und 0.48.0 (App)

- **Schalt-Test:** Bei W&auml;rmepumpe, Betriebsart und Thermostat steht jetzt dabei, dass nur der Befehl gepr&uuml;ft ist. Sieh beim ersten Einschalten einmal nach, ob das Ger&auml;t wirklich folgt.
- **W&auml;rmepumpe &uuml;ber evcc:** F&auml;llt die App kurz nach dem Einschalten aus, schaltet Home Assistant die W&auml;rmepumpe wieder ab. Der Start kommt daf&uuml;r ein bis zwei Minuten sp&auml;ter.
- **evcc folgt nicht:** Die Meldung kommt jetzt auch, wenn etwas anderes dieselben Werte in evcc verstellt.
- **W&auml;rmepumpe mit einem Relais:** Hast du nur ein SG-Ready-Relais und willst keinen Netzstrom f&uuml;r die W&auml;rmepumpe, gen&uuml;gt jetzt &bdquo;Trotzdem weiter&ldquo;. Die App plant sie dann nur und schaltet sie nicht.
- **Gr&ouml;&szlig;e des Hausakkus:** Passt die eingetragene Gr&ouml;&szlig;e nicht zur Messung, sagt es die Karte &bdquo;Was die App gelernt hat&ldquo;.
- **&Auml;nderst du etwas an der Einrichtung,** steht auf der letzten Seite &bdquo;Wer schaltet, bleibt wie heute&ldquo;. Einen Schalt-Test verlangt sie nur noch f&uuml;r das, was sich wirklich &auml;ndert. Und sie nennt die Teile, die niemand schaltet.
- **&bdquo;Eingaben verwerfen?&ldquo;** fragt die Einrichtung nach dem Neuladen nur noch, wenn du wirklich etwas eingegeben hast.

## 1.44.0 (Integration) und 0.47.0 (App)

- **Stromkosten je Monat:** Was der Strom gekostet hat, siehst du jetzt auch je Monat, bis zu zw&ouml;lf Monate zur&uuml;ck. Umschalten kannst du, sobald es Tage aus zwei Monaten gibt.
- **Zur&uuml;ckstellen von Hand:** Der Knopf &bdquo;&Uuml;bernehmen&ldquo; wartet, bis deine Zahl gespeichert ist. Lehnt ein Ger&auml;t einen Wert immer wieder ab, versucht die App es nur noch st&uuml;ndlich.
- **Sensoren doppelt gew&auml;hlt:** Steckt derselbe Sensor schon in der Summe eines anderen Teils, sagt es die Einrichtung sofort.
- **Hausakku &uuml;ber evcc:** Die App h&auml;lt ihn jetzt auch &uuml;ber evcc zur&uuml;ck und l&auml;dt ihn nachts g&uuml;nstig, wenn du das willst und evcc deinen Akku steuern kann. Der Schalt-Test pr&uuml;ft es.
- **W&auml;rmepumpe &uuml;ber ein Relais:** H&auml;ngt ein Relais am SG-Ready-Eingang, kann die App die W&auml;rmepumpe jetzt dar&uuml;ber schalten.
- **evcc und Vorrang:** Auf Wunsch sagt die App evcc, wann Hausakku und W&auml;rmepumpe Vorrang vor dem Auto haben. Ein- und ausschalten kannst du das unter Konfigurieren &rarr; Ger&auml;te.
- **W&auml;rmepumpe &uuml;ber evcc:** Ist die W&auml;rmepumpe in evcc eingerichtet und darf sie Strom aus dem Netz nehmen, kann die App sie dort freigeben.
- **Akku am Hybrid-Wechselrichter:** Die Einrichtung merkt, wenn ein Wert den Akku schon enth&auml;lt, und z&auml;hlt ihn nicht doppelt.
- **Sensor austauschen:** Die Liste zeigt Name und Wert statt technischer Kennungen.
- **Teil wieder dazunehmen:** Was du weggenommen hast und sp&auml;ter wieder eintr&auml;gst, ist wieder richtig vorgew&auml;hlt.
- **Holz und Raumtemperatur:** Die Raumgrenze f&uuml;r Holz steht nur noch dort, wo sie etwas bewirkt.
- **Bild vom Haus:** Die Linien kreuzen sich nur noch, wo es nicht anders geht.
- **Zeitplan am Handy:** Namen, Werte und Linien liegen nicht mehr &uuml;bereinander. Beim Verbrauch steht, wie viel davon aus dem Netz kommt.
- **Netz:** Kommt fast alles aus Sonne und Akkus, steht am Netz &bdquo;wenig Bezug&ldquo; statt eines roten &bdquo;Bezug&ldquo;.
- **Ohne Angabe zum Verbrauch:** L&auml;sst du den Haushaltsstrom leer, plant die App trotzdem sofort, vorerst mit 3.500 kWh im Jahr.
- **Neu konfigurieren:** Was es bei dir nicht gibt, bleibt angekreuzt.
- **Hausakku steuern:** Zur Wahl steht nur noch, was zum Akku geh&ouml;rt. Bei der W&auml;rmepumpe steht das Passende oben.
- **Automatik einschalten:** Es steht dabei, was passiert, wenn du ein Ger&auml;t von Hand ausschaltest.
- **Protokoll zum Weitergeben:** Benutzer hei&szlig;en im heruntergeladenen Protokoll &bdquo;Nutzer 1&ldquo;, und der Standort steht nur noch auf rund 10 km genau. Neu darin: was die App wann verstellt hat und warum.
- **Kein MQTT-Broker n&ouml;tig:** Die App plant jetzt auch ohne ihn.
- **W&auml;rmepumpe:** H&auml;lt die App sie an, steht dort &bdquo;gesperrt&ldquo; statt &bdquo;l&auml;uft&ldquo;. Greift die App nicht ein, steht &bdquo;regelt selbst&ldquo; statt &bdquo;aus&ldquo;, auch beim Hausakku.
- **W&auml;rmepumpe steht auf aus, und das war nicht die App:** Wo die App sie sperren kann, steht das jetzt auf der Seite, mit einem Hinweis im Systemcheck. Die App schaltet sie nicht wieder ein.
- **Warum gerade so:** Im Fenster von W&auml;rmepumpe und Hausakku steht jetzt, warum der Plan das gerade will.
- **Sensoren &bdquo;nach Plan&ldquo;:** Sie stehen nur noch auf &bdquo;an&ldquo;, wenn die App das Ger&auml;t wirklich stellt. Wo niemand den Hausakku stellt, gibt es daf&uuml;r keinen Sensor mehr.
- **Geschirrsp&uuml;ler von selbst starten:** War er schon l&auml;nger eingerichtet, fragt &bdquo;Werte &auml;ndern&ldquo; jetzt nach dem Programm. Ohne diese Angabe konnte die App ihn nicht starten.
- **Was noch fehlt:** Die Einrichtung zeigt bei jedem Ger&auml;t den n&auml;chsten Schritt, bis es nach Plan schaltet: Programm, Schalt-Test, Einschalten. Ist der Schalt-Test bestanden und du gehst, ohne einzuschalten, fragt sie einmal nach. Hat noch niemand ein Handy f&uuml;r Meldungen gew&auml;hlt, steht das oben.
- **Schalter und Sensoren w&auml;hlen:** Die Einrichtung bietet Kn&ouml;pfe und Werte, die der App selbst geh&ouml;ren, nicht mehr als Start-Knopf oder Messung an.
- **Betriebsarten mit Umlaut:** Hei&szlig;t eine Einstellung zum Beispiel &bdquo;K&uuml;hlen&ldquo;, kann die App sie jetzt stellen und zur&uuml;ckstellen.

## 1.43.0 (Integration) und 0.46.0 (App)

- **Akku und W&auml;rmepumpe ohne evcc:** F&uuml;r verbreitete Ger&auml;te gibt es fertige Einstellungen (Sungrow, Sofar, SolarEdge, Tesla). Alles andere stellst du &uuml;ber seine Schalter und Zahlen in Home Assistant ein. Was heute gilt, bleibt beim Durchklicken stehen.
- **W&auml;rmepumpe mit einstellbarer Leistung:** Ihre Leistung folgt der Sonne, statt nur an oder aus zu gehen.
- **Elektrische Heizungen:** Nachtspeicher, Infrarot- und Elektroheizungen und Klimager&auml;te lassen sich als Ger&auml;t anlegen. Die App plant sie mit Wetter, Sonne und Strompreis und heizt in g&uuml;nstigen Stunden vor.
- **Fronius Ohmpilot direkt:** Du kannst ihn ohne Umweg verbinden. Zuerst liest die App nur mit; stellen darf sie ihn erst, wenn du es einschaltest.
- **Grenze am Hausanschluss:** L&auml;dt der Hausakku aus dem Netz, bleibt das ganze Haus unter der Leistung, die du eintr&auml;gst. Ohne Angabe &auml;ndert sich nichts.
- **Strompreis nach Uhrzeit und Einspeisung:** Tag- und Nachttarif, zeitabh&auml;ngiges Netzentgelt, eine Grenze f&uuml;r die Einspeisung und &bdquo;nichts bei negativem B&ouml;rsenpreis&ldquo; lassen sich eintragen.
- **Was der Strom gekostet hat:** Je Tag, was du bezahlt hast (gemessen), und was es ohne Steuerung gekostet h&auml;tte (gerechnet). Der Vergleich erscheint nach sieben Tagen.
- **Plan und Messung:** Nach f&uuml;nf Tagen siehst du, wie gut der Plan zuletzt gestimmt hat. Du kannst das Lernen je Wert oder ganz anhalten.
- **Haushaltsger&auml;te anderer Marken:** Home Connect, Samsung, LG und Electrolux/AEG erkennt die Einrichtung von selbst. Bei Waschmaschine und Trockner startet die App genau das, was du am Ger&auml;t gew&auml;hlt hast.
- **Mehrere Akkus:** Zeigen zwei Akkus ihre Leistung einzeln, steht ihre Summe zur Wahl.
- **Gegenprobe am Ende:** Die Einrichtung rechnet nach, wie viel dein Haus gerade braucht, und sagt, wenn ein Wert andersherum z&auml;hlt.
- **W&auml;rmepumpe in kW:** Ihr Stromverbrauch darf jetzt auch in kW gemessen sein.
- **Hausakku am Hybrid-Wechselrichter:** Die Einrichtung fragt auch hier nach Laden und Entladen, damit die App die Kosten vergleichen kann.
- **Gefundene Ger&auml;te:** Meldungen der App selbst z&auml;hlen nicht mehr als Ger&auml;t. Bisher stand &bdquo;W&auml;rmepumpe angehalten&ldquo; auch in H&auml;usern ohne W&auml;rmepumpe als gefunden.
- **R&uuml;ckfragen:** Heizt nur die W&auml;rmepumpe, fragt die App nach, bevor sie nie Strom aus dem Netz nimmt. Bei auff&auml;lligen Zahlen, zum Beispiel 100 kWh f&uuml;r den Hausakku, fragt sie einmal nach.

## 1.42.0 (Integration) und 0.45.0 (App)

- **Geschirrsp&uuml;ler startet von selbst mit deinem Programm:** Einr&auml;umen, am Ger&auml;t das Programm w&auml;hlen, T&uuml;r zu. Die App merkt sich das Programm, weckt das Ger&auml;t zur g&uuml;nstigsten Zeit und startet es genau einmal. &bdquo;Fertig bis&ldquo; kann von der Tageszeit abh&auml;ngen, zum Beispiel abends bis 6 Uhr. Gebaut f&uuml;r Ger&auml;te mit Fernstart; das Programm setzt sie bei Miele.
- **Nachricht vor dem Start:** &Uuml;bernimmt die App ein Ger&auml;t von selbst, sagt sie es aufs Handy, mit Startzeit und dem Knopf &bdquo;Nicht starten&ldquo;.
- **&bdquo;Motor stellt Ger&auml;te&ldquo; stimmt:** Die Anzeige stand immer auf &bdquo;aus&ldquo;. Jetzt nennt sie, was die App gerade in der Hand hat.
- **Zusatzakku:** Der zweite, kleine Akku hei&szlig;t &uuml;berall so statt &bdquo;Balkonakku&ldquo;.
- **&Uuml;bliche Begriffe:** Die Einrichtung sagt jetzt Warmwasser, Pufferspeicher, Warmwasserspeicher (Boiler), Solarthermie, Nebengeb&auml;ude und Zusatzakku. Auf jeder Seite steht nur noch ein Thema: Heizung, Warmwasser und Speicher, Strom oder Strom f&uuml;r die W&auml;rmepumpe.
- **Heizstab beim Warmwasser:** Ob es einen Heizstab gibt, kreuzt du gleich dort an. In welchem Speicher er steckt, fragt die Einrichtung nur, wenn es zwei gibt.
- **Weniger Fragen:** Ob noch etwas anderes deine Ger&auml;te schaltet (zum Beispiel eine Steuerbox nach &sect; 14a), fragt die Einrichtung nicht mehr. Wer es braucht, tr&auml;gt es unter &bdquo;Konfigurieren&ldquo; &rarr; &bdquo;Wer schaltet was&ldquo; ein.
- **Dynamischer Tarif:** Kommt dein Preis von Tibber, steht dabei, dass du keinen Preis eintragen musst.
- **Haushaltsstrom im Jahr:** Gemeint ist, was alle Ger&auml;te im Haus zusammen verbrauchen, egal ob aus dem Netz oder von der eigenen PV. Abziehen musst du nichts.
- **Himmelsrichtung in Grad:** F&uuml;r deine Module geht jetzt jeder Winkel, nicht nur die acht Himmelsrichtungen.
- **Kurzer Abschluss:** Oben stehen drei Zeilen: was die App kennt, was noch fehlt und wie es weitergeht. Alles andere steht unter &bdquo;Einzelheiten&ldquo;.
- **Fragen, auf die du keine Antwort hast:** Kennst du deinen Strompreis oder die Gr&ouml;&szlig;e des Hausakkus nicht, dr&uuml;ckst du noch einmal auf den Knopf. Die App rechnet dann vorerst mit 37 Cent oder 5 kWh und sagt es am Ende.
- **Fehler stehen an der Frage:** Passt eine Antwort nicht, steht der Grund direkt daran. Tr&auml;gst du einen Preis in Euro statt in Cent ein, fragt die Einrichtung nach.
- **Stromvertrag &auml;ndern:** Gefragt werden nur noch Vertrag und Preis. Wer deine W&auml;rmepumpe und den Hausakku schaltet, bleibt, wie es war.
- **Nur, was du &auml;ndern willst:** &bdquo;Wer schaltet was&ldquo; stellt nur noch die Frage, die du ausgew&auml;hlt hast. &bdquo;Neu konfigurieren&ldquo; zeigt nur Felder, die n&ouml;tig sind oder schon einen Wert haben. Freiwillige Sensoren tr&auml;gst du unter &bdquo;Konfigurieren&ldquo; &rarr; &bdquo;Anlage &auml;ndern&ldquo; nach.
- **Angenommene Zahlen:** Rechnet die App mit einer Zahl, die du nicht angegeben hast, steht sie auch sp&auml;ter als angenommen da und nicht als deine Angabe.
- **Steuerung sp&auml;ter &auml;ndern:** W&auml;hlst du f&uuml;r Hausakku oder W&auml;rmepumpe sp&auml;ter andere Schalter in Home Assistant oder &bdquo;Gar nicht&ldquo;, gilt das nach dem &Uuml;bernehmen (App 0.45.0). L&auml;sst du die Felder leer, bleibt es, wie es ist.
- **evcc:** Soll evcc bei dir schalten, fragt &bdquo;Entwurf der Einrichtung &uuml;bernehmen&ldquo; gleich nach seiner Adresse.
- **Was das Warmwasser heizt:** Ob W&auml;rmepumpe, Holzkessel, Solarthermie oder der Pufferspeicher dein Warmwasser heizt, &auml;nderst du jetzt unter &bdquo;Konfigurieren&ldquo; &rarr; &bdquo;Anlage &auml;ndern&ldquo; einzeln. Der Plan rechnet nach wenigen Minuten damit, ohne Neustart.
- **Zur&uuml;ck hei&szlig;t ganz zur&uuml;ck:** &bdquo;Zur&uuml;ck zum Stand vor der letzten &Uuml;bernahme&ldquo; holt auch Sensoren und Zahlen wieder, die du vorher unter &bdquo;Konfigurieren&ldquo; ge&auml;ndert hattest. Was du seitdem eingetragen hast, bleibt.
- **Uhrzeit &auml;ndern ohne neuen Schalt-Test:** &Auml;nderst du bei einem Ger&auml;t nur den Namen, die Reihenfolge oder bis wann es fertig sein soll, gilt der bestandene Test weiter.
- **Akku mit einem Wert f&uuml;r Laden und Entladen:** Zeigt dein Akku beides in einem Wert mit Plus und Minus, fragt die Einrichtung, was Plus hei&szlig;t, auch ohne evcc und auch in kW. Vorher z&auml;hlte die App das Laden als Verbrauch im Haus. Nachtragen oder umdrehen: &bdquo;Konfigurieren&ldquo; &rarr; &bdquo;Anlage &auml;ndern&ldquo; &rarr; &bdquo;Sensor austauschen&ldquo;.
- **W&auml;rmepumpe, die ihren Betrieb nur als Text meldet:** Ein Wert wie &bdquo;heating&ldquo; und &bdquo;standby&ldquo; gen&uuml;gt jetzt, damit die App wei&szlig;, ob sie l&auml;uft.
- **Die Ladestation ist kein Akku:** Die Ladeleistung einer Wallbox steht nicht mehr beim Hausakku zur Wahl.
- **&bdquo;Werte &auml;ndern&ldquo; ohne &Auml;nderung:** Best&auml;tigst du ein Ger&auml;t, ohne etwas zu &auml;ndern, bleibt alles, wie es ist.
- **Akku sperren, wenn der kleinste Wert nicht 0 ist:** Manche Wechselrichter lassen als Entladegrenze zum Beispiel nur 10 W zu. Die Einrichtung nimmt dann diesen Wert und sagt es.
- **Kein &bdquo;Wert fehlt&ldquo; mehr im Anlagenbild:** Rechnet die App einen Wert um, weil dein Sensor zum Beispiel in kW misst, andersherum z&auml;hlt oder aus zwei Wechselrichtern kommt, stand auf der Seite &bdquo;Wert fehlt&ldquo;. Jetzt stehen Wert und Verlauf da.
- **Balkonkraftwerk neben der Dachanlage:** Den Z&auml;hler des einen schl&auml;gt die Einrichtung nicht mehr f&uuml;r beide vor. H&auml;ngt ein Z&auml;hler an einem anderen Ger&auml;t als die PV-Leistung, fragt sie.
- **Fester Strompreis:** Wechselst du von einem st&uuml;ndlich wechselnden zu einem festen Strompreis, fragt niemand mehr nach dem Aufschlag auf den B&ouml;rsenpreis.
- **Strom der W&auml;rmepumpe:** Erkennt die Einrichtung den Stromsensor der W&auml;rmepumpe nicht sicher, fragt sie danach. Ohne ihn z&auml;hlt ihr Strom zum Haushalt.
- **SG-Ready-Kontakt bleibt:** Schaltet die App deine W&auml;rmepumpe &uuml;ber Home Assistant und liest am SG-Ready-Kontakt nur, ob sie l&auml;uft, ging der Kontakt beim Neu konfigurieren verloren. Jetzt bleibt er.
- **Ger&auml;t gerade nicht erreichbar:** Antwortet dein Akku oder deine W&auml;rmepumpe gerade nicht, kommst du beim Neu konfigurieren trotzdem weiter, und die Einstellungen bleiben. Wechselst du in dem Moment auf ein anderes Ger&auml;t, sagt dir das &Uuml;bernehmen, was am alten noch einzustellen ist (App 0.45.0).
- **Gr&ouml;&szlig;e des Hausakkus:** Tr&auml;gst du sie nach, rechnet die App eine nur angenommene Lade- und Entladeleistung neu.

## 1.41.0 (Integration) und 0.44.0 (App)

- **Verbrauch der Heizung:** Plant die App deine Heizung mit, fragt die Einrichtung, wie viel die Heizung bisher im Jahr verbraucht hat, in der Einheit deiner Rechnung: Gas, &Ouml;l, Pellets, Holz, Fernw&auml;rme oder Strom der W&auml;rmepumpe. Wohnfl&auml;che und Baujahr gehen auch. Die App rechnet daraus, wie viel W&auml;rme das Haus bei K&auml;lte braucht, und fragt vorher, ob das stimmt. Kennt Home Assistant deinen Gasz&auml;hler, schl&auml;gt sie die Zahl selbst vor. Sp&auml;ter &auml;nderbar unter &bdquo;Konfigurieren &rarr; Anlage &auml;ndern &rarr; Verbrauch der Heizung&ldquo;.
- **Nichts Falsches vorgew&auml;hlt:** Als Erzeugung deiner Module steht nur noch ein Z&auml;hler da, der sie beim Namen nennt, nie die Einspeisung aus dem Stromz&auml;hler.
- **&bdquo;Nein, nichts anlegen&ldquo; gilt:** Lehnst du einen Helfer ab, geht die Einrichtung weiter und l&auml;sst sich &uuml;bernehmen.
- **Panasonic-W&auml;rmepumpen:** Ob der Verdichter l&auml;uft, liest die Einrichtung jetzt aus dem richtigen Wert.
- **Zeitstrahl klarer:** Links steht je Zeile der Wert und was gerade passiert, zum Beispiel ob der Akku l&auml;dt oder gesperrt ist. Gemessenes ist durchgezogen, Geplantes gestrichelt und blasser. Preise, die noch nicht feststehen, sind als &bdquo;gesch&auml;tzt&ldquo; erkennbar.
- **Je Ger&auml;t zuletzt, jetzt und geplant:** Unter dem Diagramm hat jedes Ger&auml;t eine Zeile mit einem Zeitband. Ganz oben steht, ob alles in Ordnung ist, und wenn nicht, was du tun kannst.
- **Was die App geregelt hat:** Unter &bdquo;Fr&uuml;here Tage&ldquo; steht jede &Auml;nderung mit Uhrzeit, altem und neuem Wert und der Antwort des Ger&auml;ts. Dasselbe steht im Fenster einer Kachel unter &bdquo;Zuletzt gestellt&ldquo;.
- **Was die App gelernt hat:** Du siehst die gelernten Werte, die Messungen dahinter und was der Plan daraus macht. Einen Tag, der nicht passt, oder ein Ger&auml;t, das es nicht mehr gibt, nimmst du dort heraus und jederzeit wieder hinein.
- **Preise hinter den bekannten Tagen:** Bei einem dynamischen Tarif rechnet die App mit einer Preisvorhersage aus Wetter und Verbrauch, statt den letzten bekannten Tag zu wiederholen. Trifft die Vorhersage schlechter, nimmt sie wieder die Wiederholung. Abschalten geht unter &bdquo;Konfigurieren&ldquo; bei den Zielen.
- **Autos am Ladekabel:** Nach zwei Ladungen sch&auml;tzt die App, wie lange das Laden noch dauert, und plant darum herum. Teilen sich zwei Autos eine Wallbox, sagt sie, wann Umstecken lohnt.
- **Vom Ladekabel zur Wallbox:** Kommt sp&auml;ter eine Wallbox dazu, fragt &bdquo;Neu konfigurieren&ldquo; die Werte des Autos neu ab.

## 1.40.0 (Integration) und 0.43.0 (App)

- **Neue Fragen zum Haus:** Die Einrichtung fragt in Alltagssprache, was bei dir heizt und Strom macht, und zeigt danach ein Bild deines Hauses, so wie die App es versteht. Was nicht stimmt oder fehlt, sagst du dort.
- **Solar-Prognose nach Wahl:** aus deinen Modulfl&auml;chen, aus evcc, aus dem Energie-Dashboard von Home Assistant oder aus eigenen Sensoren. Die Einrichtung pr&uuml;ft, ob die Quelle f&uuml;r heute und morgen Werte je Stunde liefert. Sp&auml;ter &auml;nderbar unter &bdquo;Konfigurieren &rarr; Anlage &auml;ndern &rarr; Solar-Prognose&ldquo;.
- **Ger&auml;t hinzuf&uuml;gen:** Der Assistent zeigt zuerst die Ger&auml;te, die die App schon kennt. Ein vorhandenes Ger&auml;t bekommt eine Steuerung dazu, statt doppelt dazustehen. Der passende Leistungssensor steht oben, mit dem Wert von jetzt. Drei kurze Seiten gen&uuml;gen meist; was du selten brauchst, steht in der Zusammenfassung zum Nachschlagen und &Auml;ndern.
- **B&ouml;rsenpreis ohne eigenen Sensor:** Bei einem Vertrag mit st&uuml;ndlich wechselndem Preis holt die App den B&ouml;rsenpreis selbst (Deutschland und Luxemburg).
- **Akku mit evcc:** Laden und Entladen liest die App aus der einen Akku-Leistung, die evcc meldet.
- **Entwurf &uuml;bernehmen:** Danach plant und lernt die App von selbst und meldet sich, wenn etwas nicht stimmt. Die Seite sagt je Ger&auml;t, ob sein Schalt-Test weiter gilt, ob es einen neuen braucht oder nur geplant wird. Die Adresse von evcc tr&auml;gt sie ein, wenn Home Assistant sie kennt.
- **Sensor austauschen:** W&auml;hlst du f&uuml;r die Netzleistung nur den Bezug, stellt die Seite die Einspeisung desselben Z&auml;hlers dazu.
- **Einstellungen:** Unter &bdquo;Konfigurieren&ldquo; steht nur noch, was an deinem Haus etwas bewirkt.
- **K&uuml;rzere Seiten:** Ein Vorschlag zeigt Name und Wert von jetzt, Zahlenfelder nennen Einheit und Bereich. Offene Fragen stehen leer da, statt eine Antwort vorwegzunehmen.
- **Keine falschen Meldungen aufs Handy:** An H&auml;usern ohne Puffer oder ohne steuerbare Heizung meldete die App einen fehlenden W&auml;rmeplan, obwohl es dort keinen gibt.

## 1.39.0 (Integration) und 0.42.0 (App)

- **Wer schaltet was:** Die Einrichtung fragt je Ger&auml;t, wer es schaltet: niemand, die App oder evcc. Sp&auml;ter einzeln &auml;nderbar unter &bdquo;Konfigurieren &rarr; Wer schaltet was&ldquo;.
- **Ohne Solar-Prognose:** Die App rechnet sie aus deinen Modulfl&auml;chen (kWp, Neigung, Himmelsrichtung). Bei B&ouml;rsenpreisen fragt sie nach Aufschlag und Mehrwertsteuer.
- **Neu planbar:** Heizstab im Heizungs-Puffer, Duschwasser aus dem Puffer, Laden an einem Ladekabel mit Zwischenz&auml;hler.
- **Der Plan rechnet auch ohne eigene Hilfswerte:** Bisher brauchte er sie an manchen H&auml;usern mit Akku oder W&auml;rmepumpe und brach sonst ab. Mit Akku fragt die Einrichtung jetzt nach dessen nutzbarer Gr&ouml;&szlig;e.
- **Z&auml;hler andersherum:** Z&auml;hlt dein Netzz&auml;hler oder Wechselrichter andersherum, erkennt die Einrichtung es am Verlauf oder fragt nach. Bezug und Einspeisung d&uuml;rfen zwei Sensoren sein.
- **Bessere Vorschl&auml;ge:** Die Vorschl&auml;ge passen zu viel mehr Ger&auml;ten. Ist etwas nicht eindeutig, fragt die Einrichtung, statt zu raten.
- **Neu konfigurieren &auml;ndert nur, was du &auml;nderst:** Alles andere bleibt, wie es ist. F&auml;llt etwas weg, das heute l&auml;uft, steht es im Abschluss ganz oben.

## 1.38.0 (Integration) und 0.41.0 (App)

- **Heizstab:** neue Vorlagen &bdquo;Heizstab mit Schalter&ldquo; (bis drei Stufen) und &bdquo;Heizstab stufenlos&ldquo; (Leistung als Zahl in W, kW oder %). Er heizt nur mit PV-&Uuml;berschuss; Strom aus dem Netz oder aus einem Akku z&auml;hlt nicht als &Uuml;berschuss. Beim Heizstab mit Schalter kannst du Akku oder billigen Netzstrom ausdr&uuml;cklich erlauben.
- **Ger&auml;te aus dem Assistenten sehen den &Uuml;berschuss:** Sie nutzen jetzt die Netzmessung des Hauses. Bisher sahen sie nie &Uuml;berschuss.
- **Bessere Vorschl&auml;ge in der Einrichtung:** Die Einrichtung erkennt mehr Sensoren anderer Hersteller richtig und schl&auml;gt keine mehr vor, die etwas anderes messen.
- **&bdquo;Gibt es bei mir nicht&ldquo; wirkt:** Der Dialog sagt, was dadurch wegf&auml;llt oder womit die App stattdessen rechnet, und die Antwort bleibt unter &bdquo;Neu konfigurieren&ldquo; stehen. Nur die PV-Prognose braucht die App in dieser Fassung noch; beim Strompreis gen&uuml;gt der feste Preis von der Rechnung. Nach einem Fehler bleiben alle Eingaben stehen.
- **Umgerechnete Werte kommen an:** Sensoren in kW und Summen aus mehreren Sensoren gingen beim &Uuml;bernehmen seit Integration 1.30.0 verloren. Auch &bdquo;Sensor austauschen&ldquo; nimmt jetzt Sensoren in anderen Einheiten.
- **Neue Schaltwege nur mit Pr&uuml;fung:** Ein Schalter, den es bisher nicht gab, kommt &uuml;ber &bdquo;Neu konfigurieren&ldquo; dazu, nicht mehr &uuml;ber &bdquo;Sensor austauschen&ldquo;.
- **Bild deiner Anlage an jedem Standort:** Die App liefert jetzt selbst, was auf der Seite &bdquo;Strom + W&auml;rme&ldquo; zu zeichnen ist. Bild und Zeitstrahl erscheinen damit auch ohne eigenen Rechner.

## 1.37.0 (Integration) und 0.40.0 (App)

- **Beim Schalt-Test zusehen:** Startest du ihn, siehst du jeden Schritt, sobald er passiert: was gerade l&auml;uft, was das Ger&auml;t meldet, was noch kommt und seit wann der Test l&auml;uft. Danach steht dort das Ergebnis mit Uhrzeit, bei einem Fehlschlag der Grund. Das Fenster darfst du schlie&szlig;en, der Test l&auml;uft weiter.
- **Alle Schalt-Tests auf einen Blick:** Konfigurieren &rarr; &bdquo;Schalt-Tests ansehen&ldquo; zeigt je Ger&auml;t den letzten Test, auch die, die die App selbst f&auml;hrt (Hausakku, Balkonakku, Ladeziel). Der neue Sensor &bdquo;Schalt-Test&ldquo; sagt dasselbe auf dem Dashboard.
- **K&uuml;rzere Pause nach einem Update:** Die Steuerung stellt nach dem Neustart der App schneller wieder.
- **Das Lernen bleibt nicht mehr stehen:** Mit eingeschaltetem Rahmen f&uuml;rs Autoladen konnte die App das Lernen von W&auml;rmebedarf und Grundlast bis zum n&auml;chsten Neustart anhalten. Geplant und geschaltet hat sie weiter.
- **Fehlerbehebung:** Die &Uuml;berschrift im Ger&auml;te-Men&uuml; zeigte einen technischen Fehlertext statt &bdquo;Ger&auml;t&ldquo;. Die Men&uuml;zeilen dort sind k&uuml;rzer und passen aufs Handy.

## 1.36.0 (Integration) und 0.39.0 (App)

- **Alles aus der Ersteinrichtung auch unter Konfigurieren:** Unter Anlage &auml;ndern &rarr; &bdquo;Angaben zum Haus&ldquo; stehen alle Zahlen der Einrichtung (Strompreis, Einspeiseverg&uuml;tung, Verbrauch, Warmwasser, Akku-Reserve, W&auml;rmepumpe) mit dem heutigen Wert und lassen sich einzeln &auml;ndern.
- **Kein Abbruch mehr, wenn Ger&auml;te gerade schalten:** Sensor austauschen und Entwurf &uuml;bernehmen fragen mit den Ger&auml;tenamen, ob sie kurz aus sollen, und bieten danach an, sie wieder einzuschalten.
- **W&auml;rmequelle der W&auml;rmepumpe** ist unter Ziele &auml;nderbar. &bdquo;Neu konfigurieren&ldquo; zeigt den heutigen Stand vorgew&auml;hlt. &bdquo;Teil hinzuf&uuml;gen oder &auml;ndern&ldquo; fragt nur den gew&auml;hlten Teil neu.
- **Fernstart-Ger&auml;te testen:** Der Schalt-Test pr&uuml;ft nur lesend, ob Start-Knopf und Status da sind. Er dr&uuml;ckt den Knopf nie.
- **Schneller nach einem Neustart:** Die App rechnet meist gleich nach dem Start einen Plan. Die Pause von mehreren Minuten entf&auml;llt.
- **Rahmen f&uuml;rs Autoladen:** Die Anzeige sagt richtig, ob er l&auml;uft; seinen Test erneuert die App selbst.

## 1.35.1 (Integration) und 0.38.3 (App)

- **Rahmen f&uuml;rs Autoladen testen:** Unter Konfigurieren &rarr; Ger&auml;te steht jetzt &bdquo;Rahmen f&uuml;rs Autoladen&ldquo; (der Rahmen, den die App evcc gibt), sobald die App ihn selbst f&uuml;hrt. Dort startest du seinen Schalt-Test; ist er bestanden, stellt die App den Rahmen.
- **Wartungsfassung der App:** Am Programm &auml;ndert sich nichts. Beim Update wird der Standort neu eingerichtet.

## 1.35.0 (Integration) und 0.38.2 (App)

- **Fehlerbehebung:** Der erste Stellweg-Test, den die App selbst f&auml;hrt, legte einen Ordner f&uuml;r seine Berichte an. Die Schutzpr&uuml;fung vor jedem Planlauf hielt ihn f&uuml;r einen fremden Test-Rest, und es entstand kein Plan mehr. Dieser Ordner gilt jetzt als eigener; alles andere pr&uuml;ft sie wie bisher.

## 1.35.0 (Integration) und 0.38.1 (App)

- **Wartungsfassung:** Am Programm der App &auml;ndert sich nichts. Die neue Fassung richtet beim Update den Standort neu ein, damit der Rahmen f&uuml;r evcc dort von der App gef&uuml;hrt werden kann. Scharf wird er erst nach seinem Stellweg-Test.

## 1.35.0 (Integration) und 0.38.0 (App)

- **Heizung als Mehrfachwahl:** In der Einrichtung kreuzt du alles an, was heizt. Was die Einrichtung in Home Assistant gefunden hat, ist vorgew&auml;hlt und markiert. Gas, &Ouml;l, Fernw&auml;rme und Strom direkt stehen als eigene Haken da und hei&szlig;en ehrlich &bdquo;plant die App nicht mit&ldquo;. Beim Warmwasser ist nichts mehr still vorgew&auml;hlt. Die Zusammenfassung am Ende kommt ohne Fachw&ouml;rter aus.
- **Stellweg-Tests erneuern sich selbst:** Stellt die App Hausakku, Zusatzakku oder Ladeziel selbst, f&auml;hrt sie deren Stellweg-Test selbst, bevor er nach 30 Tagen abl&auml;uft (ab Tag 21, im Tagesfenster). Die Anzeige &bdquo;erst Test laufen lassen&ldquo; erscheint nicht mehr, solange der Weg l&auml;uft; ein fehlender Test steht dort als Hinweis.
- **Warmwasser reicht bis:** Die Kachel Warmwasser sagt, bis wann das Warmwasser laut Plan reicht, und ob Holz daf&uuml;r n&ouml;tig ist. Neue Angabe Mindesttemperatur (Vorgabe 45 &deg;C). Ein Holzkessel, der zuerst das Warmwasser l&auml;dt, wird auch f&uuml;r das Warmwasser geplant.
- **Haushaltsger&auml;te &uuml;ber das Ger&auml;te-Fenster:** Ein Ger&auml;t, das du in einem eigenen Fenster mit Schalter und &bdquo;fertig bis&ldquo; anmeldest, startet die Steuerung zur empfohlenen Zeit, einmal je Anmeldung.
- **Preisanzeige (1.34.2):** Liefert die Preis-Integration nach einem Neustart kurz keine Preise, versucht es die Integration nach 60 s erneut und zeigt bis dahin die letzten g&uuml;ltigen Preise.

## 1.34.0 (Integration) und 0.37.0 (App)

- **Heizkurve als Frage:** Die Einrichtung fragt, ob die Steuerung die Heizkurve der Heizung verschieben darf. Das geht nur, wenn der Heizungsregler seine Kurve in Home Assistant zeigt. Bei &bdquo;Nein&ldquo; entfallen alle Fragen zur Heizkurve. Im Zweifel w&auml;hlst du &bdquo;Nein&ldquo;. Findet die Einrichtung keine Heizkurve, steht &bdquo;Nein&ldquo; schon da, sonst w&auml;hlst du selbst. Unter &bdquo;Neu konfigurieren&ldquo; steht &bdquo;Ja&ldquo;, wenn die Heizkurve schon eingerichtet ist.
- **K&uuml;rzere Zusammenfassung:** Am Ende der Einrichtung stehen Hilfswerte nur noch als Anzahl, Ziele der W&auml;rmepumpe nur, wenn es eine W&auml;rmepumpe gibt.

## 1.33.0 (Integration) und 0.36.0 (App)

- **Nach einem Update:** Wurde die Integration aktualisiert, Home Assistant aber nicht neu gestartet, l&auml;uft noch der alte Stand. Die Einrichtung (auch &bdquo;Neu konfigurieren&ldquo;) bricht dann ab und bittet, Home Assistant neu zu starten. Bisher erschienen dann leere oder falsche Texte. Das gilt f&uuml;r k&uuml;nftige Updates ab dieser Fassung; im Men&uuml; &bdquo;Konfigurieren&ldquo; gibt es den Hinweis noch nicht.
- **Preis als Reihe:** Im Preisfeld der Einrichtung stehen jetzt auch Entities oben, die die Preise f&uuml;r mehrere Stunden auf einmal liefern. Die App rechnet diese Preise selbst um. Sieht ein Preis nach reinem B&ouml;rsenpreis aus (im Mittel unter 10 ct), w&auml;hlt die Einrichtung ihn nicht von selbst vor und weist einmal darauf hin, denn Netzentgelt und Steuern fehlen dann in der Planung. Unter &bdquo;Konfigurieren&ldquo; l&auml;sst sich so ein Preis nicht w&auml;hlen; dort steht ein Verweis auf &bdquo;Neu konfigurieren&ldquo;.
- **Reihenfolge:** Die Einrichtung fragt zuerst nach Heizung und Warmwasser. Wer bei der Heizung &bdquo;Anders&ldquo; w&auml;hlt, bekommt keine Fragen zum Heizkreis.

## 1.32.0 (Integration) und 0.35.0 (App)

- **Einrichtung mit Hausakku und W&auml;rmepumpe &uuml;ber Home Assistant:** Am Hausakku und an der W&auml;rmepumpe fragt die Einrichtung jetzt, ob sie &uuml;ber die Hersteller-Integration gestellt werden. Danach w&auml;hlst du je Aufgabe eine Entity und ihren Wert, die passendsten stehen oben. L&auml;sst du die Auswahl ganz leer und gehst zweimal auf Weiter, bleibt es beim bisherigen Weg (den Akku stellt dann niemand, die W&auml;rmepumpe l&auml;uft &uuml;ber ihren Kontakt).
- **Unter &bdquo;Neu konfigurieren&ldquo;** sind Antwort und gew&auml;hlte Entities vorbelegt, wenn du den Entwurf der Einrichtung schon gesendet hast; sonst nur die Antwort.
- **Detailansicht (seit 1.31.1):** Ein &bdquo;&amp;&ldquo; in einer Grafik l&auml;sst die Zeichnung nicht mehr wei&szlig; bleiben.

## 1.31.0 (Integration) und 0.34.0 (App)

- **Hausakku &uuml;ber Home Assistant:** Halten, Entladegrenze, Laden sperren, Ladegrenze und Netzladen kann die App jetzt &uuml;ber die Entities der Akku-Integration stellen (Zahl, Auswahl, Schalter). Schweigt die App, setzt die Integration jede dieser Entities auf ihren Grundwert zur&uuml;ck.
- **W&auml;rmepumpe &uuml;ber die Hersteller-Integration:** Statt eines SG-Ready-Kontakts kann die App die W&auml;rmepumpe &uuml;ber deren Entities anheben oder sperren, auch &uuml;ber die Soll-Temperatur. Bei Netzbezug startet sie nicht, und ein fehlender Messwert z&auml;hlt als Stopp.
- **Preise unter 3 ct:** Preise, die in ct angegeben sind, werden zwischen &minus;3 und 3 ct nicht mehr mit 100 malgenommen.
- Die Zuordnung l&auml;uft noch &uuml;ber die Standort-Datei, die Einrichtung fragt sie noch nicht ab. Wer beides nicht eingerichtet hat, bei dem bleibt alles wie in 0.33.0 (au&szlig;er der Preis-Korrektur).

## 1.30.0 (Integration) und 0.33.0 (App)

- **Einrichtung neu:** Zuerst fragt die Einrichtung nur die Pflichtfelder ab. Jedes Feld wird gleich gepr&uuml;ft, ob Einheit und Wertebereich passen. Jeder Schritt hat ein Symbol und zeigt oben, wo du gerade bist. Unter "Anlage &auml;ndern" tauschst du einen Sensor sp&auml;ter einzeln aus; das geht nur, solange die App gerade nichts stellt.
- **Mehrere Wechselrichter, getrennte Netzz&auml;hler:** F&uuml;r PV w&auml;hlst du einfach alle Wechselrichter aus. F&uuml;r das Netz gibst du Bezug und Einspeisung getrennt an. Die App rechnet daraus Summe bzw. Differenz und rechnet W und kW selbst um, ohne Helfer in Home Assistant.
- **Preis und PV-Prognose:** Preis und PV-Prognose kommen aus mehr Quellen. Ohne PV-Prognose rechnet die App aus den Dachangaben (kWp, Neigung, Richtung) eine eigene.
- **Haushaltsger&auml;te starten:** Ger&auml;te mit Start-Knopf in Home Assistant startet die App zur g&uuml;nstigen Zeit selbst. Der neue Knopf "&lt;Name&gt; jetzt starten" startet sofort. Auf Wunsch erkennt die App einen Start am Ger&auml;t und meldet ihn an.
- Ohne die neuen Angaben und mit h&ouml;chstens einem angemeldeten Haushaltsger&auml;t rechnet der Plan wie in 0.32.0.

## 1.29.0 (Integration) und 0.32.0 (App)

- **Warmwasser von der W&auml;rmepumpe:** l&auml;dt die W&auml;rmepumpe Warmwasser und Puffer, plant die App das Warmwasser mit Vorrang und h&auml;lt den Puffer bei der neuen Angabe &bdquo;Soll-Temperatur&ldquo; (35 bis 65 &deg;C, nur auf der Warmwasser-Seite, wenn die W&auml;rmepumpe auch das Warmwasser heizt). Im Sommer heizt sie nur das Warmwasser. Sind Zapfzeiten angegeben, zeigt der Weitblick je Tag den Warmwasser-Bedarf; der Zeitstrahl zeigt eine Reihe &bdquo;Warmwasser&ldquo;. Ohne diese Angaben bleibt der Plan wie in 0.31.0.

## 1.28.0 (Integration) und 0.31.0 (App)

- **Warmwasser als eigener Speicher:** in der Einrichtung lassen sich f&uuml;r das Warmwasser Gr&ouml;&szlig;e, H&ouml;chsttemperatur, Tagesverbrauch (oder Personen) und Zapfzeiten angeben, beim Kombispeicher am Puffer der Warmwasser-Anteil. Je W&auml;rmeerzeuger legst du fest, welchen Speicher er zuerst l&auml;dt (zum Beispiel Solar oder Holz zuerst ins Warmwasser). Die App plant damit je Viertelstunde die Warmwasser-Temperatur mit. Ohne diese Angaben bleibt der Plan wie in 0.30.0.

## 0.30.0 (App)

- **Rahmen f&uuml;r evcc aus der App:** Wer in der Einrichtung w&auml;hlt, dass die App den Rahmen stellt, bekommt Restleistung und Vorrang-Ladestand in evcc im Takt der App; einmal den Test-Knopf dr&uuml;cken, danach erneuert die App den Test selbst. Ohne diese Wahl bleibt alles wie in 0.29.0.

## 1.27.0 (Integration) und 0.29.0 (App)

- **W&auml;chter f&uuml;r den evcc-Rahmen:** schweigt die App 5 Minuten, setzt die Integration Restleistung und Vorrang-Ladestand in evcc auf die Werte zur&uuml;ck, die zuletzt von Hand galten.
- **evcc-Adresse vorgeschlagen:** ist noch keine evcc-Adresse eingetragen und in Home Assistant genau eine evcc-Integration mit http-Adresse eingerichtet, steht deren Adresse schon im Feld; speichern musst du sie selbst.
- Einrichtung: Klartext &bdquo;Schalter&ldquo; statt Fachwort im Ger&auml;tedialog.

## 1.26.0 (Integration) und 0.28.0 (App)

- **Ger&auml;te mit Betriebsarten:** in der Einrichtung lassen sich Ger&auml;te mit mehreren Betriebsarten anlegen (zum Beispiel Warmwasser-W&auml;rmepumpe:
  W&auml;rmepumpe, Heizstab, Aus). Die App f&uuml;hrt sie stufenweise; stellt jemand von Hand eine andere Betriebsart, h&auml;lt sie sich heraus.
- **W&auml;chter f&uuml;r W&auml;rme &uuml;ber evcc:** schweigt die App 5 Minuten oder steht ihr Stand, stellt die Integration den W&auml;rme-Ladepunkt in evcc auf Aus,
  nur wenn dort noch das Einschalten der App steht; geht es nicht durch, jede Minute wieder. Ohne laufenden W&auml;chter schaltet die App dort nie ein.
- **Reihenfolge egal:** ist die Integration vor der App da, sucht sie alle 5 Minuten nach ihr und l&auml;dt sich neu, sobald sie sie findet;
  fehlt die Integration, zeigt die App in Home Assistant eine Meldung mit dem Weg dorthin.
- **Hausakku mit nur einem Wert:** das Vorzeichen wird aus dem Verlauf erkannt und vorgew&auml;hlt, &auml;nderbar.
- PV-Prognose und Preis kommen auch aus evcc; das W&auml;rmepumpen-Modell lernt mit derselben Quellentemperatur, mit der der Plan rechnet;
  der Selbsttest des evcc-W&auml;rme-Ladepunkts erneuert sich selbst.

## 1.24.0 (Integration) und 0.27.0 (App)

- **Quelle der W&auml;rmepumpe:** neue Einstellung Sole, Luft oder Ansaugluft und auf Wunsch ein F&uuml;hler f&uuml;r die Quellentemperatur. Mit F&uuml;hler
  rechnet der Plan den Wirkungsgrad der W&auml;rmepumpe mit der gemessenen Temperatur, solange sie l&auml;uft; ohne F&uuml;hler wie bisher.
- **W&auml;rme &uuml;ber evcc (vorbereitet):** evcc kann als Steller der W&auml;rmepumpe gew&auml;hlt werden, wenn sie Netzstrom nehmen darf, mit eigenem
  Schalt-Test (er schaltet sie auf Anforderung kurz ein und wieder aus). Einschalten im Betrieb kommt erst mit dem W&auml;chter in Home Assistant.
- **Einrichtung:** ein Tagesz&auml;hler in Wh wird als kWh-Helfer angelegt, und aus Bezug und Einspeisung entsteht auf Wunsch ein Helfer &bdquo;Netz netto&ldquo;
  (nur nach Ja).

## 0.26.1 (App)

- **W&auml;rmeplan wieder da:** seit 0.25.0 brach der W&auml;rmeplan bei jedem Lauf beim Bau der Wetter-Abfrage ab, und ohne ihn rechnete der Verteiler keinen Plan. Behoben; der Selbsttest baut die Abfrage jetzt mit.

## 1.23.0 (Integration) und 0.26.0 (App)

- **Aufgabe mit Frist:** ein Ger&auml;t kann eine Aufgabe tragen, die bis zu einem Termin erledigt sein muss (zum Beispiel die Legionellen-Schaltung
  einer Warmwasser-W&auml;rmepumpe alle 7 Tage). Der Plan legt sie in die g&uuml;nstigste Zeit davor; erreicht der F&uuml;hler die Temperatur schon
  vorher, zum Beispiel durch Sonne, gilt sie als erledigt. Dazu zwei neue Vorlagen: **Warmwasser-W&auml;rmepumpe** und **Legionellen-Schaltung**.
- **Hilfe beim Einrichten:** jedes Feld der Einrichtung sagt, welcher Wert hingeh&ouml;rt, mit Beispiel und einem Ausweg, wenn es ihn so nicht gibt.
  Nach den Vorschl&auml;gen bietet jedes Feld alle passenden Entit&auml;ten an.
- **Einrichtung f&uuml;r Laien:** Pflichtfelder sind markiert, jedes Feld hat einen kurzen eindeutigen Namen und zeigt den Live-Wert mit Einheit.
  Vorbelegt wird nur, was zum Feld passt; Unpassendes (Prognose statt Messung, Gesamt- statt Tageswert) und Tote stehen hinten.
  Werte aus evcc und aus Forecast.Solar, Open-Meteo Solar Forecast und Solcast werden erkannt und stehen vorn.
  Eine Messung geh&ouml;rt h&ouml;chstens zu einem Feld.
- **Fehlende Hilfswerte:** fehlt ein PV-Tagesz&auml;hler oder getrenntes Laden/Entladen des Akkus, fragt die Einrichtung &bdquo;Soll ich ihn anlegen?&ldquo;
  und legt ihn nur nach Ja als Helfer in Home Assistant an.
- **Neu konfigurieren** belegt aus dem zuletzt gesendeten Entwurf vor, wenn er neuer ist als der laufende Stand.
- **Integration vor der App eingerichtet:** die Integration holt die Adresse der App selbst nach.
- **PV ohne Zusatzakku:** auch das Lernen z&auml;hlt die Abgabe des Zusatzakkus nicht mehr als Sonne (die Anzeige seit 1.22.1).

## 1.22.1 (Integration)

- Die PV-Kachel zeigt die Sonne ohne die Abgabe des Zusatzakkus.

## 1.22.0 (Integration) und 0.25.0 (App)

- **evcc voll im Plan:** ab zwei Autos plant die App jeden Ladepunkt einzeln und zeigt je Ladepunkt eine Linie im Zeitstrahl. Auf Wunsch
  gibt die App evcc einen Rahmen (Sonne f&uuml;r die startende W&auml;rmepumpe freihalten, Hausakku vor dem Auto, wenn der Plan es braucht).
- **Ziel &bdquo;nach Preis&ldquo;:** die W&auml;rmepumpe nimmt Netzstrom nur, wenn W&auml;rme daraus billiger ist als aus Holz (neue Einstellung Holzpreis).
- **Einstellungen nur, wo sie wirken:** Fragen zu Ger&auml;ten, die das Haus nicht hat, erscheinen nicht.
- **Zug&auml;nge der App** (evcc, Tibber) und **Wer bekommt Meldungen?** als eigene Seiten unter &bdquo;Konfigurieren&ldquo;.
- **Meldungen ohne Rechner:** Systemcheck als Sensor und Problem-Sensor; die Integration meldet selbst (Benachrichtigung, Push, Entwarnung,
  &bdquo;Steuerung meldet sich nicht&ldquo;), auch einen Schalt-Test, der bis Tag 28 nicht erneuert ist. Diagnose mit Teil Melder.
- **Sieben Tage voraus:** der Plan f&uuml;r Akku, Puffer und Ger&auml;te sieht Sonne, K&auml;lte und Schnee der n&auml;chsten Tage.
- Die Anleitung f&uuml;hrt jede Einstellung, aus dem Katalog erzeugt.

## 1.21.0 (Integration) und 0.24.0 (App)

- **Der Schalt-Test erneuert sich selbst:** ein eingeschaltetes Ger&auml;t testet die App ab Tag 21 nach dem letzten Test selbst neu
  (tags&uuml;ber, h&ouml;chstens einmal je Stunde, nie bei Not-Aus; das Ger&auml;t pausiert dabei kurz). Vorher lief der Test nach 30 Tagen ab und das Ger&auml;t schaltete nicht mehr.
- Unter &bdquo;Konfigurieren &rarr; Ger&auml;te&ldquo; geht der **Schalt-Test** jetzt auch an einem eingeschalteten Ger&auml;t.

## 1.20.0 (Integration) und 0.23.0 (App)

- **Entwurf &uuml;bernehmen ohne Rechner:** unter &bdquo;Konfigurieren&ldquo; wird der Entwurf der Einrichtung zum Standort der App &ndash; mit Vorschau
  (was sich &auml;ndert, welche Ger&auml;te erst nach ihrer Pr&uuml;fung schalten) und Zur&uuml;ck (&bdquo;verwerfen&ldquo;). &Uuml;bernehmen schaltet nie etwas.
- Ein &uuml;bernommener Standort bleibt auch bei eingeschalteter Option `pruefstandort`. Mit eigenem Rechner lehnt die App das &Uuml;bernehmen ab.

## 1.19.1 (Integration) und 0.22.1 (App)

- Ein Ger&auml;t braucht keine Automation in Home Assistant mehr: ein anderes Ger&auml;t kann es direkt nennen (&bdquo;darf beim Start
  abschalten&ldquo;), und ein Ger&auml;t ohne Automation gilt als einziger Steller seines Stellwegs. Die Integration tr&auml;gt dieselbe Pr&uuml;fung.
- Die &Uuml;berwachung pr&uuml;ft die abgel&ouml;ste Logik in Home Assistant (alte Automationen und Sensoren) nicht mehr.

## 1.19.0 (Integration) und 0.22.0 (App)

- **Protokoll herunterladen:** auf der Seite &bdquo;Strom + W&auml;rme&ldquo; ganz unten, f&uuml;r jeden angemeldeten Nutzer (ohne Anmeldung nie).
  Eine Datei mit dem Protokoll von App und Integration, Zust&auml;nden, Pl&auml;nen, Entwurf der Einrichtung und den Fassungen aller Dateien;
  oben eine &Uuml;bersicht in Klartext (Zeitraum, L&uuml;cken, Fehler je Quelle, Uhrvergleich); ohne Zugangsdaten.
- App: jede Zeile des Protokolls tr&auml;gt Uhrzeit, Quelle und Lauf-Kennung; h&ouml;chstens 100 MB und 30 Tage, jede K&uuml;rzung steht als Zeile da.
- Integration: eigenes Protokoll unter `/config/energiesteuerung/protokoll/` (&uuml;bersteht Neustarts von Home Assistant).
- Anleitung neu: der Weg an einem fremden Standort Schritt f&uuml;r Schritt, die Integration &uuml;ber den Marketplace (seit Home Assistant
  2026.11) statt HACS, Anhalten, Protokoll, Update, R&uuml;ckweg und die Grenzen dieser Fassung.
- Fassungen: das Repository nannte die Integration 1.18.0 bei demselben Code wie 1.17.0; ab 1.19.0 tragen Repository und eigene Anlage
  dieselbe Nummer.

## 0.21.0 (App)

- App: der Planer ist aufger&auml;umt und rechnet schneller; die Pl&auml;ne bleiben gleich. Die &Uuml;berwachung sieht auch kurze Nachlade-Zeilen
  eines Ladeschalters. Die Integration bleibt 1.17.0.

## 1.17.0 (Integration) und 0.20.0 (App)

- Integration: Sensor und Kn&ouml;pfe eines entfernten Ger&auml;ts verschwinden aus Home Assistant &ndash; gleich nach &bdquo;Entfernen&ldquo;, sonst
  sobald ein Ger&auml;t 10 Minuten nicht mehr in der App steht; einmalig auch die Reste fr&uuml;herer Ger&auml;te. Andere Eintr&auml;ge bleiben unber&uuml;hrt.
- App: eine &Auml;nderung an einem Ger&auml;t gilt erst mit einem g&uuml;ltigen Plan als eingeplant; sonst rechnet die App noch einmal.
- App: Nachladen eines Zusatzakkus mit Ladeschalter frei (zuerst PV, sonst g&uuml;nstigste Viertelstunde); die Decke des Puffers sinkt nicht
  mehr durch Stopps an der Decke.

## 1.16.0 (Integration) und 0.19.0 (App)

- Selbsttest: wartet eine kurze Pause ab und zeigt je Schritt Klartext; die Ger&auml;teliste unter &bdquo;Konfigurieren&ldquo; nennt ihn.
- Der Assistent bietet als Schalter nur noch echte Schalter (switch) an &ndash; ein Hilfsschalter (input_boolean) w&auml;re nie stellbar gewesen.
- Anmelden/Abmelden rechnet sofort einen Plan; eine Decke f&uuml;r den Puffer.
- Assistent: neue Vorlage Ladeschalter &ndash; fragt, welchen Zusatzakku er aus dem Netz nachl&auml;dt; l&auml;uft nur nach Plan.
- Speicher-Schutz: ein Zusatzakku liefert nie unter seine Schutzgrenze (Vorgabe 20 %) und wird mit Ladeschalter bis dorthin nachgeladen.

## 0.18.2 (App)

- Nach einer &Auml;nderung an einem Ger&auml;t (&Uuml;bernehmen, Entfernen, Ein- oder Ausschalten) rechnet die App sofort einen neuen Plan &ndash;
  ein neues Ger&auml;t wirkt gleich. Die Integration bleibt 1.15.1.

## 1.15.1 (Integration) und 0.18.1 (App)

- Am Standort ohne eigenen Rechner legt die App den Schl&uuml;ssel des Schreibwegs selbst an; die Integration &uuml;bernimmt ihn aus der Meldung der
  App, sobald er ihr fehlt (oder der Motor ihn ablehnt). Mit eigenem Rechner unver&auml;ndert.

## 1.15.0 (Integration)

- Integration: der Assistent &bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; kann das Ger&auml;t &uuml;bernehmen (es kommt in die App, noch nicht
  eingeschaltet); Konfigurieren am Eintrag mit Ger&auml;ten (Selbsttest, Schalt-Test, Ein- und Ausschalten, Werte &auml;ndern), Zielen und
  Einstellungen; Kn&ouml;pfe Anmelden und Abmelden je Haushaltsger&auml;t; der Sensor je Ger&auml;t nennt den Grund im Klartext.

## 1.14.0 (Integration)

- Integration: Assistent &bdquo;Ger&auml;t hinzuf&uuml;gen&ldquo; &ndash; f&uuml;nf Fragen, die Regel als ein Satz, gespeichert nur als Entwurf
  (stellt nichts).

## 1.13.0 (Integration)

- Integration: der Sensor je Ger&auml;t tr&auml;gt den Satz der Regel, die Formel und einen laufenden Selbsttest; das Fenster des
  Ger&auml;ts zeigt den Satz.

## 0.18.0 (App)

- App: Ger&auml;te aus der Oberfl&auml;che (Overlay `anlage_app.json`), Stellweg-Test in der App, Anmeldung je Haushaltsger&auml;t, Klartext-Gr&uuml;nde
  im Motor; ohne diese Teile wie 0.17.0.

## 0.17.0 (App)

- App: Ger&auml;te-Selbsttest auf Auftrag (schalten, zur&uuml;cklesen, von selbst zur&uuml;ckstellen); der Motor zeigt Formel und Satz je Ger&auml;t.

## 0.16.3 (App)

- App: W&auml;rmepumpe mit ISG-Pr&uuml;fung je Minute im Lauf; Systemcheck folgt dem Umschaltstand; Kanal beh&auml;lt Formel und Folge
  &uuml;ber einen &uuml;bersprungenen Lauf; Grundlast je Teil.

## 1.12.0 (Integration)

- Integration: die Kachel Verbrauch zeigt gro&szlig; die Grundlast, darunter das Haus gesamt; W&auml;rmepumpe, Heizstab und Auto z&auml;hlen
  bei &bdquo;Ger&auml;t l&auml;uft&ldquo; mit.

## 0.16.2 (App)

- App: die Regel der W&auml;rmepumpe (basis/wp_regel.py) im Paket; im Schatten nennt der Status einen Fehler der Rechnung.

## 1.11.0 (Integration)

- Integration: der Schutz ohne App merkt sich die Ger&auml;te mit Schrittfolge &uuml;ber einen Neustart von Home Assistant und h&auml;lt
  ihre Ruhe-Werte auch dann, wenn der Motor seit dem Neustart nie geantwortet hat.

## 0.16.1 (App)

- App: die Startpr&uuml;fung erkennt die W&auml;rmepumpe (Ger&auml;t mit Schrittfolge) als Ger&auml;t der App.

## 0.16.0 (App)

- App: die W&auml;rmepumpe als Ger&auml;t des Ger&auml;te-Treibers (Regel und Schrittfolge wie die Automation &bdquo;WP Manager&ldquo;), Schreibtor
  mit den Werten der Schrittfolge, Motor und W&auml;chter mit Folge und Meldung je Ger&auml;t.

## 1.10.0 (Integration)

- Integration: Schutz ohne App f&uuml;r ein Ger&auml;t mit Schrittfolge (W&auml;rmepumpe): schweigt der Motor 18 Minuten oder ist der Stand des
  Ger&auml;ts &auml;lter als 10 Minuten, h&auml;lt die Integration alle 5 Minuten die Ruhe-Werte der W&auml;rmepumpe (nur wenn sie abweichen; den
  Kontakt aus nur, wenn die W&auml;rmepumpe noch &bdquo;4&ldquo; meldet) &ndash; nie ein, nie bei eingeschalteter alter Regel.

## 0.15.1 (App)

- App: der Ger&auml;te-Treiber nimmt die Absicht des Planers mit dem Rang des Ger&auml;ts an (vorher abgelehnt); das Ende des Protokolls eines
  gescheiterten Planer-Laufs steht im Log der App.

## 0.15.0 (App)

- App: f&uuml;hrt den Ger&auml;te-Treiber (jedes Ger&auml;t mit Steller `ha_profil`, Name `geraete` in `schreiber.json`, nur ohne eigenen Rechner);
  ein Ger&auml;t stellt sie erst nach bestandenem Test, &bdquo;nach Plan&ldquo; von Hand und mit ausgeschalteter alter Regel. Motor: Feld `geraete`
  im Zustand; W&auml;chter: Regel f&uuml;r den Kanal und den stillen Zeugen je Ger&auml;t.

## 0.14.0 (App) . 1.8.0 (Integration)

- App: vorbereitet ist der Selbsttest f&uuml;r einen Hausakku, den evcc stellt (gepr&uuml;fte Fassungen 0.319.0, 0.320.0); er bleibt aus, bis der
  Ger&auml;te-Selbsttest in der App einen Weg zur&uuml;ck nach einem Abschalten hat.
- Integration: die Einrichtung kennt einen Stellweg f&uuml;r ein einzelnes Ger&auml;t (Schalter, Zahl, Auswahl) &ndash; nur f&uuml;r Entities, die kein
  anderer Stellweg stellt; er bleibt &bdquo;nicht scharf&ldquo; bis zum bestandenen Test und stellt in dieser Fassung noch nichts.

## 0.13.0 (App)

- App: der Code des Planers liegt im Paket; ohne `stuetze_von` rechnet der Planer am eigenen Standort mit ihm (ohne Rechner).
  `eta.json`, `startwerte.json`, `verbraucher_profile.json` und `marken.json` im Konfigurationsordner ersetzen dann, was sonst vom Rechner k&auml;me.

## 0.9.0 (App) . 1.7.2 (Integration)

- App: die Lerner der Steuerung (Modell, Lernen, Grundlast) rechnen mit `stuetze_von` im Schatten mit; ihr Stand steht in der Auskunft.
  Einmalige &Uuml;bernahmen lassen sich &uuml;ber `ruecksetzen.json` im Konfigurationsordner zur&uuml;cksetzen. Die Auskunft nennt die
  Anmeldung am Wechselrichter und den laufenden Lauf.
- Integration: unver&auml;ndert.

## 0.8.1 (App) . 1.7.2 (Integration)

- App: ihre Auskunft (Port 8772, nur lesen) l&auml;sst sich ins Heimnetz freigeben (Netzwerk-Einstellung der App, Vorgabe aus).
- Integration: der Zeitstrahl auf der Seite neu &ndash; feste Ablese-Leiste &uuml;ber dem Bild, Verbrauch gestapelt, Netzbezug unten,
  der Anteil, der den Akku l&auml;dt, schraffiert, Puffer in Prozent.

## 0.8.0 (App) . 1.7.1 (Integration)

- App: Hausakku und Ladeziel (am Wechselrichter) kann sie selbst stellen, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht
  stellt; den Wechselrichter erreicht nur ihr Schreibtor (Zugang `gen24.json` im Konfigurationsordner, Rechte 0600).

## 0.7.2 (App) . 1.7.1 (Integration)

- App: der Schl&uuml;ssel ihres Motors geht nicht mehr mit in ihre Sicherung (sie legt ihn bei jedem Start neu an).
- Integration: die Seite zeigt im Block &bdquo;Steuerung&ldquo; den Stand jedes Motors, der einen Akku stellt (angehalten, nach Plan oder
  Grundzustand, mit dem Alter des Stands) &ndash; solange er gilt; weicht er vom Hauptmotor ab, sagt es die Zeile dar&uuml;ber.

## 0.7.1 (App)

- App: der Schl&uuml;ssel ihres Motors kommt aus ihrem Konfigurationsordner und gilt nur, wenn der Zusatzakku in ihr eingerichtet ist.

## 0.7.0 (App)

- App: den Zusatzakku kann sie selbst stellen &ndash; nur wenn er in ihr eingerichtet ist (Steller &bdquo;eigen&ldquo;), der Motor der App
  seinen Schl&uuml;ssel hat, die Seite ihn &bdquo;nach Plan&ldquo; l&auml;sst und der eigene Rechner sagt, dass er ihn nicht stellt (vor jedem Lauf
  frisch gepr&uuml;ft). Geschrieben wird nur &uuml;ber das Schreibtor; den Zustand meldet der Manager &uuml;ber den Broker der Mosquitto-App.

## 0.6.0 (App)

- App: liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Der Planer-Code l&auml;uft unter einem eigenen
  Nutzer ohne Rechte (er kann den Zugang der App nicht lesen; die App pr&uuml;ft es selbst, sonst kein Schatten); das Lesetor bekommt den
  Zugang &uuml;ber eine Pipe; evcc liest der Planer &uuml;ber das Lesetor, wenn `evcc.json` im Konfigurationsordner der App liegt.

## 0.5.0 (App)

- App: liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Neu im Schatten: auch die 48-Stunden-Reihe
  und der W&auml;rmeplan werden in der App gerechnet (Reihenfolge wie auf dem eigenen Rechner); die Ergebnisse gehen nur in die Ablage
  des Lesetors, nie an Home Assistant. Prognosemodell, Lerner, Strompreise, Grundlast, K&auml;lte-Vorschau und Ger&auml;te-Angaben kommen
  weiter vom eigenen Rechner. Liefert er die zwei neuen Teile noch nicht, rechnet die App wie 0.4.0 und sagt es im Status.

## 0.4.0 (App)

- App: liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Neue Option `stuetze_von` (Standard leer =
  aus): am eigenen Standort rechnet der Planer im Schatten mit &ndash; Code und Eingangsdateien kommen zur Laufzeit vom Motor des eigenen Rechners im Heimnetz, Home Assistant
  erreicht er nur &uuml;ber das Lesetor (lesen ja, Schreibversuche werden abgelegt). Am Pr&uuml;fstandort nie. Der Code kommt vom eigenen
  Rechner und l&auml;uft mit den Rechten der App; Adresse vor jedem Abgleich gepr&uuml;ft, keine Umleitung.
- App: das Lesetor (`basis/lesetor.py`) ist neu Teil der App; die Bibliothek `requests` ist fest auf eine Fassung gepinnt.

## 0.3.0 (App)

- App: liest und zeichnet auf, stellt nichts. Neben dem Pr&uuml;fstandort aus Attrappen startet sie mit einem eigenen Standort
  aus ihrem Konfigurationsordner &ndash; nur im Leselauf, ohne Ger&auml;teadresse und ohne Ger&auml;te-Selbsttest.
- App: Option `discovery` (Standard an); aus = die App meldet sich nicht bei der Integration.
- App: der W&auml;chter des Motors l&auml;uft lesend mit, wenn der Standort seine Tabelle mitbringt.

## 0.2.0 (App) . 1.4.0 (Integration)

- Erste Fassung im &ouml;ffentlichen Repository: App und Integration an einem Ort, Name &bdquo;DEWO Energiesteuerung&ldquo;.
- App: der heutige Motor (Leselauf, Plan-Anzeige, Schutz mit &bdquo;nicht scharf&ldquo; je Stellweg), dieselben Dateien wie
  in der Referenzanlage. Was es in der App nicht gibt (Zeitplan des Rechners, Systemprotokoll, Ger&auml;te-Selbsttest), meldet
  der Motor als &bdquo;nicht da&ldquo; statt als Fehler.
- App: der Katalog kommt mit der App und wird bei jedem Start aktuell gehalten; der Zugang zu Home Assistant ist nicht
  mehr Teil der Sicherung.
- Integration: Name, Dokumentation und Fehlermeldungen zeigen auf dieses Repository.

## 0.1.0 (App)

- Stufe 1 an einer Testinstanz: der Motor im Leselauf als App, Discovery an die Integration, Start nur mit einem
  Pr&uuml;fstandort aus Attrappen.
