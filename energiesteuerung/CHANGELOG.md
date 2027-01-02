# Changelog

## 0.77.0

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

## 0.76.0

- **Plan:** In H&auml;usern mit Holzkessel und vermessenem Pufferspeicher, deren W&auml;rmepumpe keinen Netzstrom nehmen darf, plant die App W&auml;rmepumpe, Heizstab, Hausakku und Holz jetzt drei Tage im Voraus in einer gemeinsamen Rechnung. Absehbare Sonne nutzt sie fr&uuml;her im Haus, &uuml;bers Jahr wird etwas weniger Strom eingespeist. Bei wechselnden Wolken l&auml;uft die W&auml;rmepumpe daf&uuml;r &ouml;fter nur kurz. Auf ein angesagtes Feuer verl&auml;sst sich der Plan nicht.
- **Hausakku:** Darf die W&auml;rmepumpe keinen Netzstrom nehmen, kauft der Haushalt nachts keinen Strom mehr zu, nur um den Akku f&uuml;r sie aufzuheben. L&auml;dt der Akku aus dem Netz, beh&auml;lt er seine Leistung, statt bei fast gleichen Preisen st&auml;ndig zu wechseln.
- **Grenze des Heizstabs:** Meldet das Ger&auml;t seine eigene Temperaturgrenze, rechnet der Plan mit ihr statt mit einem festen Wert.
- **Heizstab am Wechselrichter:** Nimmt er dem Hausakku den Strom weg, sperrt ihn die App, solange das Wasser warm genug ist, und sagt Bescheid, wenn es &ouml;fter vorkommt.
- **Ausgefallene Temperaturf&uuml;hler:** Zeigen alle F&uuml;hler am Puffer nur noch ihre letzte Zahl, merkt die App das nach einigen Stunden und verl&auml;sst sich nicht mehr darauf. Dasselbe gilt f&uuml;r den F&uuml;hler im Warmwasser, wenn eine W&auml;rmepumpe es heizt.
- **Anzeige:** Beim &Ouml;ffnen der Seite steht keine Fehlermeldung mehr hinter dem Anlagenbild. Klappt das Zeichnen einmal nicht, verschwindet der Hinweis von selbst, sobald es wieder geht.
- **Einrichtung:** Jede Angabe steht jetzt direkt bei ihrem Ger&auml;t, mit Namen und heutigem Wert, zum Beispiel die H&ouml;he der F&uuml;hler beim Pufferspeicher. &bdquo;Angaben zum Haus&ldquo; entf&auml;llt daf&uuml;r.

## 0.75.0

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

## 0.74.0

- **Einrichtung:** Klingt ein Messwert oder Relais nach einem anderen Ger&auml;t, fragt die App einmal nach. W&auml;hlst Du einen Messwert neu, benutzen ihn auch die Regeln der Ger&auml;te aus der Einrichtung. Hinweise und die Liste beim &Uuml;bernehmen nennen Namen statt Kennungen, und fehlt in Home Assistant der Ort, steht das jetzt auch an der PV-Anlage.
- **Pufferspeicher:** Wer andere Pufferf&uuml;hler w&auml;hlt, muss nichts weiter umstellen: Hat der alte kWh-Wert keinen Wert mehr, rechnet der Plan mit den gew&auml;hlten F&uuml;hlern. Fallen zu viele davon aus, h&auml;lt der Plan einen kalten Puffer nicht mehr f&uuml;r voll.
- **Kosten:** Springt die Ladeanzeige des Hausakkus oder steht die Messung still, rechnet die Ersparnis trotzdem mit der richtigen Akkugr&ouml;&szlig;e. &bdquo;H&auml;tte gespart&ldquo; ber&uuml;cksichtigt jetzt, dass evcc die Sonne anders auf Auto und Hausakku verteilt, wenn der Akku anders geladen ist. Steht ein Ger&auml;t im Minus, weil der Vorteil beim Hausakku z&auml;hlt, sagt die Karte das dazu.
- **Meldungen:** Stellt eine Automation oder ein anderes Programm ein Ger&auml;t immer wieder um, sagt die App das jetzt. Ebenso, wenn sie nach dem Ausschalten etwas in evcc nicht zur&uuml;cknehmen kann, weil evcc nicht antwortet.
- **Anzeige:** Solarfl&auml;chen zeigen nachts 0 W statt &bdquo;Messwert fehlt&ldquo;, Ger&auml;te stehen nach einem Neustart der App nicht mehr doppelt da, und ein ausgefallener Z&auml;hler verf&auml;lscht den Verbrauch im Bild nicht mehr.

## 0.73.0

- **Pufferspeicher:** Die App sch&auml;tzt jetzt auch mit wenigen Temperaturf&uuml;hlern verl&auml;sslicher, wie viel W&auml;rme im Puffer steckt. Bis zu f&uuml;nf F&uuml;hler und ihre H&ouml;he lassen sich eintragen, alles freiwillig.
- **PV-Fl&auml;chen:** Die App pr&uuml;ft jetzt selbst, ob der Hausakku wirklich in einem Messwert steckt, und zeigt im PV-Fenster, wenn ein Messwert nicht stimmen kann.
- **Was dem Plan fehlt:** Die App nennt jetzt selbst, welche Angaben zu deinem Haus ihr noch fehlen, womit sie bis dahin rechnet und wof&uuml;r sie sie braucht. Der Knopf &bdquo;Eintragen&ldquo; f&uuml;hrt direkt hin.
- **Einrichtung:** Bleibt eine Modulfl&auml;che leer und du sagst, dass es weitere gibt, erkl&auml;rt die Seite jetzt, was fehlt. Vorher blieb sie ohne ein Wort stehen.
- **H&auml;user ohne W&auml;rmepumpe:** Die App fragt nicht mehr nach Sensoren, die es dort nicht gibt.

## 0.72.0

- **Holz:** Steht bei K&auml;lte schon bald das n&auml;chste Feuer an, bittet die App gleich um zwei F&uuml;llungen nacheinander. So wird das Haus seltener k&uuml;hl.
- **Brenndauer:** Die App misst selbst, wie lange eine F&uuml;llung im Holzkessel heizt, und plant damit das n&auml;chste Anheizen. Daf&uuml;r muss die W&auml;rme je F&uuml;llung eingetragen sein und ein F&uuml;hler das Feuer sehen. Nach drei Feuern gilt die Messung.
- **Zusatzakku:** Begonnenes Nachladen bricht nicht mehr ab. Kommt rechtzeitig eigene Sonne, wartet er auf sie, statt vorher Netzstrom zu laden.
- **Kalender:** Bei Urlaub, gro&szlig;em Verbrauch und &bdquo;Kein Holz bis&ldquo; &ouml;ffnet sich am Android-Handy jetzt ein Kalender statt des Drehrads.
- **Autos:** Die Kachel &bdquo;Autos&ldquo; nennt den n&auml;chsten Ladeplan aus evcc mit Ziel und Uhrzeit.
- **Kostenkarte:** Sie zeigt weiter, was die App gespart h&auml;tte, bis sie zum ersten Mal wirklich etwas anders steuert.
- **Einrichtung:** Auf der Startseite siehst du jetzt bei jedem Teil, ob die App ihn schaltet (an oder aus) oder ob er nur eingerichtet ist, auch bei zugeklappten Gruppen.
- **Zwei Programme:** Steuert ein zweites Programm wie EOS denselben Akku, sagt die App das jetzt deutlich und nennt, was zu tun ist.

## 0.71.0

- **Schalt-Test:** Schaltet beim Test etwas anderes dazwischen, nennt dir die App die Automation oder das Skript, wenn Home Assistant es aufgeschrieben hat. Nach bestandenem Test ist der Weg bis zum letzten Schritt fertig, und Meldungen nennen den wahren Grund.
- **Sicherheit im Zeitstrahl:** Klammern zeigen, welche Stunden des Strom-Plans sicher und welche voraussichtlich so kommen. Dein Haus misst das selbst. Die ersten Klammern erscheinen fr&uuml;hestens drei bis vier Tage nach dem Update.
- **Farben:** Jede Sache hat &uuml;berall dieselbe Farbe, in den Kacheln, im Diagramm und im Zeitplan. Die Sonnenvorhersage ist gelb, Geplantes ist blasser oder gestrichelt.
- **Warmwasser in der Kostenkarte:** Steuert die App dein elektrisches Warmwasser, zeigt die Kostenkarte jetzt auch, was das gebracht hat.
- **Auto mit Ladeplan in evcc:** Der Plan zeigt das Auto mit der Leistung, mit der evcc wirklich l&auml;dt.
- **Ausf&auml;lle:** Fehlen die Werte der Heizung, plant die App Akku, Auto und Ger&auml;te weiter und sagt dir das. Mit unm&ouml;glichen F&uuml;hlerwerten rechnet sie nicht mehr, und nach einem kurzen Fehler macht sie von selbst weiter.
- **Einrichtung:** Hat dein Haus zwei D&auml;cher, w&auml;hlt sie nicht mehr nur eines als ganze Anlage vor. Beim Zusatzakku fragt sie, wie viel er abgibt. Die &Uuml;bersicht nennt mehr, was noch fehlt.
- **Sperren:** Dein Sperrschalter gilt jetzt auch an Klimager&auml;t und Thermostat. Kann ein eingetragener Schalter die W&auml;rmepumpe gar nicht sperren, sagt die Einrichtung das und schaltet sie nicht ein.
- **Preis:** Mit Tag- und Nachtpreis steht der Preis von jetzt auf der Kachel.

## 0.70.0

- **Ersteinrichtung am St&uuml;ck:** Fehlt die App oder die Integration, f&uuml;hrt dich der andere Teil hin. Die Integration installiert die App auf Wunsch selbst, danach geht es mit der Einrichtung weiter.
- **Zur&uuml;ck:** Alle Fragen der Ersteinrichtung haben jetzt &bdquo;Zur&uuml;ck&ldquo;. Deine Eingaben bleiben auch nach einer Fehlermeldung stehen.
- **Klarere Fragen** zu W&auml;rmepumpe und Hausakku. Schalter, die sich widersprechen, nimmt die Einrichtung nicht mehr an.
- **Zusatzakku:** Ein Zusatzakku am Ladeschalter l&auml;dt jetzt in den g&uuml;nstigsten Stunden nach und sofort nur noch, kurz bevor er leer ist. Das geht mit jedem Zusatzakku, dessen Ladestand gemessen wird und dessen Ladeschalter die App schalten darf. Ab wann, ab wann sofort und bis wohin er l&auml;dt, stellst du bei der Einrichtung oder unter &bdquo;Konfigurieren&ldquo; ein. H&ouml;rt dein Akku von selbst fr&uuml;her auf zu laden, merkt sich die App das.
- **Waschmaschine und Trockner an der Steckdose:** Nach dem Schalt-Test f&uuml;hrt dich die App Schritt f&uuml;r Schritt durchs Anlernen und zeigt, was sie gemessen hat.

## 0.69.0

- **Strompreise der n&auml;chsten Tage:** Hinter den bekannten Preisen rechnet die App jetzt immer mit der Vorhersage. Die Preise des Vortags nimmt sie nur noch, wenn es keine Vorhersage gibt. Im Diagramm steht, was davon gilt.
- **Warmwasser:** Der Plan f&auml;llt nicht mehr aus, wenn sich die Temperatur im Speicher stundenlang nicht &auml;ndert.
- **Ladegrenze des Hausakkus:** L&auml;dt dein Akku nie ganz voll, tr&auml;gst du die Grenze unter &bdquo;Konfigurieren&ldquo; ein. Der Plan rechnet dann damit.
- **Warmwasser aus Strom im Bild:** L&auml;dt eine Warmwasser-W&auml;rmepumpe oder ein Elektroboiler, zeigen Kachel und Anlagenbild das mit Leistung und Linie. Lange Ger&auml;tenamen bleiben in der Kachel.
- **&bdquo;H&auml;tte gespart&ldquo;** rechnet genauer, wenn ein F&uuml;hler kurz ausf&auml;llt oder die Akkuanzeige springt, und wird auch auf kleinen Rechnern fertig.
- **Haushaltsger&auml;te:** Die App warnt nicht mehr, wenn ein Ger&auml;t trotz einer Fehlermeldung von Home Assistant gestartet ist. Kennt sie den Verbrauch deiner Waschmaschine oder deines Trockners im ausgeschalteten Zustand, reichen vor dem n&auml;chsten Start f&uuml;nf Minuten Pause statt einer halben Stunde. Du kannst auch erst Start dr&uuml;cken und das Ger&auml;t dann gleich anmelden.
- **Schneller:** Die App startet ihre Rechenschritte schneller und belastet kleine Rechner weniger.

## 0.68.1

- Das Diagramm &bdquo;Verlauf und Plan&ldquo; zeigt alle Kurven und Farben wieder durchgehend klar. Wie sicher der Strom-Plan ist, steht jetzt nur noch in einem schmalen Streifen unter den Uhrzeiten: kr&auml;ftig hei&szlig;t sicher, zart eher sicher, leer noch offen.
- Links neben dem Diagramm liegen keine Texte mehr &uuml;bereinander, wenn du eine Uhrzeit in der Zukunft abliest.

## 0.68.0

- **R&uuml;ckblick zeigt alles:** An einem vergangenen Tag stehen unter dem Diagramm jetzt auch die Warmwasserkurve, die Ladest&auml;nde, der Stromverbrauch je Ger&auml;t und was die App geschaltet hat. Was nicht aufgezeichnet ist, steht so da.
- **Warmwasser und Elektroheizung als eigene Kategorie:** Ihr Strom stand im Diagramm beim Haushalt oder bei den Ger&auml;ten. Jetzt hat er eigene Farben. Gerechnet war er richtig.
- **Autos vorladen:** Die App rechnet mit den vorhergesagten Strompreisen, wie sie sind, und l&auml;dt auch dann vor, wenn der Vorteil klein ist.
- **W&auml;rmepumpe in der Einrichtung:** Der Satz, bis zu welcher Temperatur sie den Puffer l&auml;dt, nennt jetzt das Ladeziel, das du angegeben hast.

## 0.67.0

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

## 0.66.0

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

## 0.65.0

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

## 0.64.1

- **SmartStart am Geschirrsp&uuml;ler:** Die App startet ihn jetzt wirklich zur g&uuml;nstigsten Zeit. Bisher wies ihre eigene Sicherheitssperre den Startbefehl ab, und er startete erst am Ende der eingestellten Zeit selbst.

## 0.64.0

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

## 0.63.0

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

## 0.62.0

- **Einrichtung in Gruppen:** Die Startseite der Einrichtung ist in aufklappbare Gruppen geordnet. Zugeklappt siehst du, wo etwas fehlt, neu oder aus ist. &bdquo;Rahmen f&uuml;rs Autoladen&ldquo; hei&szlig;t jetzt &bdquo;Autoladen abstimmen&ldquo;.
- **Elektroheizung:** Jede elektrische Heizung l&auml;sst sich einrichten, am Schalter oder Thermostat, nach dem Raum, nur wenn es drau&szlig;en kalt ist, oder beides. Zwei Heizk&ouml;rper an einem Eintrag lassen sich aufteilen. Hat der Plan nichts mehr vor, geht sie jetzt schon bei der Wunschtemperatur aus.
- **Hybrid-Wechselrichter:** H&auml;ngt der Hausakku am Wechselrichter, kannst du das jetzt angeben. Die Seite erkl&auml;rt auch, dass jeder MPPT-Eingang eine eigene Fl&auml;che ist und mehrere Fl&auml;chen an einem Wechselrichter h&auml;ngen d&uuml;rfen.
- **Felder leeren:** Freiwillige Angaben lassen sich wieder entfernen, nicht nur &auml;ndern.
- **Neustart von Home Assistant:** F&auml;llt ein Neustart in die Planrechnung, schaltet die App nicht mehr alles kurz aus und wieder an. Unn&ouml;tige Meldungen bleiben aus. Was danach wirklich fehlt, meldet die App nach einer halben Stunde, bei mehreren Neustarts nach h&ouml;chstens zwei Stunden.
- **Was der Strom gekostet hat:** Haushaltsger&auml;te, die die App gestartet hat, und das Laden der Autos z&auml;hlen mit.
- **Anzeige:** Alle Fenster sind auch im dunklen Design lesbar. W&auml;chter und Planung sagen in Klartext, was los ist.

## 0.61.0

- **Schnee je Modulfl&auml;che:** Die App rechnet jetzt f&uuml;r jede Fl&auml;che einzeln, wie lange der Schnee liegt. Steile Fl&auml;chen sind fr&uuml;her frei als flache.
- **Messwert je Fl&auml;che:** Gibst du bei einer Fl&auml;che an, welcher Sensor die Leistung nur dieser Module misst (zum Beispiel der MPPT-Eingang am Wechselrichter), merkt die App selbst, wann sie wieder frei ist. Das ist freiwillig.
- **Was die App gespart h&auml;tte:** Solange die App Hausakku und W&auml;rmepumpe noch nicht steuert, steht unter &bdquo;Was der Strom gekostet hat&ldquo;, was sie gespart h&auml;tte, auch wenn es teurer geworden w&auml;re. Hausakku, Warmwasser und Autos z&auml;hlen, soweit die App sie steuern kann.
- **Miele SmartStart:** Ist dein Waschger&auml;t in der App zum Starten &uuml;ber Home Assistant eingerichtet, geht jetzt auch SmartStart: SmartGrid am Ger&auml;t einschalten, Programm und SmartStart w&auml;hlen, Start dr&uuml;cken. Die App startet es zur g&uuml;nstigsten Zeit, sp&auml;testens startet es selbst.
- **Einrichtung am Handy:** Sie passt jetzt genau auf den Bildschirm; die Kopfzeile rutscht nicht mehr unter die Statusleiste.

## 0.60.0

- **PV-Fl&auml;chen und Wechselrichter:** Je Fl&auml;che steht jetzt alles auf einer Seite: Name, Leistung, Neigung, Himmelsrichtung und ihr Wechselrichter. Solar-Prognose und Messwerte der ganzen Anlage stehen einmal darunter.
- **Prognose genauer:** Wei&szlig; die App, welche Fl&auml;chen am selben Wechselrichter h&auml;ngen, rechnet sie f&uuml;r diese zusammen h&ouml;chstens mit seiner Leistung. Ordnest du nichts zu, bleibt die Prognose wie bisher.
- **Wetter an jedem Standort:** Liegt Schnee auf den Modulen, plant die App jetzt auch in H&auml;usern ohne Pufferspeicher mit weniger Solarstrom. Die Einrichtung zeigt, f&uuml;r welchen Ort sie Wetter und Sonne rechnet.
- **Hausakku schonen:** Er l&auml;sst sich jetzt in drei Stufen laden: viel Reserve, ausgewogen oder stark schonen. Seine Ladegrenze wird h&ouml;chstens jede halbe Stunde umgestellt, das schont das Ger&auml;t.
- **Haushaltsger&auml;te:** Meldet das Ger&auml;t selbst, wie lange sein Programm dauert, plant die App mit dieser Zeit. In der Nachricht aufs Handy kannst du jetzt w&auml;hlen, bis wann es fertig sein soll, und siehst, was das spart. Bei Ger&auml;ten an der Steckdose fragt sie je Lauf, ob er kurz, normal oder lang ist. Die Nachricht kommt au&szlig;erdem schneller.
- **Warmwasser-W&auml;rmepumpe plant sichtbar voraus:** Fehlt der App die Gr&ouml;&szlig;e des Speichers, sagt sie das jetzt und f&uuml;hrt mit einem Knopf zu dieser Angabe. Ist sie eingetragen, siehst du die geplanten Ladezeiten auch, solange die App nur anzeigt.

## 0.59.0

- **Warmwasser-W&auml;rmepumpe mit &bdquo;off&ldquo;:** Als gewohnte Betriebsart geht jetzt auch &bdquo;off&ldquo;. Das passt, wenn am Ger&auml;t nur eine Temperatur f&uuml;r alle Betriebsarten eingestellt ist. Die App h&auml;lt das Wasser dann selbst warm, auch ohne Sonne. F&auml;llt die App aus, stellt Home Assistant das Ger&auml;t auf die Betriebsart zum Laden, damit das Wasser nicht kalt wird.

## 0.58.0

- **Zahnrad an jeder Kachel:** Es f&uuml;hrt jetzt gleich zu den Einstellungen genau dieses Teils: vom Puffer zum Puffer, von der Solaranlage zur Solaranlage, vom Ger&auml;t zum Ger&auml;t. Gibt es dort nichts einzustellen, steht kein Zahnrad da.
- **Solarmodule am Handy:** Die Himmelsrichtung verstellt sich beim Scrollen nicht mehr, und den Namen einer Fl&auml;che &auml;nderst du direkt in der &Uuml;berschrift.
- **Protokoll schneller:** Es ist fr&uuml;her fertig. Bekommt die Seite keine Antwort, fragt sie nach 20 Sekunden neu statt endlos zu warten. Am Android-Handy zeigt sie, wie viel schon angekommen ist.

## 0.57.0

- **Warmwasser mit Weitblick:** Eine Warmwasser-W&auml;rmepumpe mit eigenem Speicher und ein Elektroboiler werden jetzt mehrere Tage vorausgeplant: zuerst mit deinem Solarstrom, sonst in den billigsten Stunden, und nie k&auml;lter als mit ihrem eigenen Regler. Die App lernt, wann ihr warmes Wasser braucht; feste Zeiten, Netzstrom und die Gr&ouml;&szlig;e des Speichers stellst du bei Bedarf selbst ein. Auf Wunsch macht sie das Wasser gegen Legionellen regelm&auml;&szlig;ig einmal hei&szlig;, sp&auml;testens nach der Frist, die du nennst, und l&auml;sst den Lauf aus, wenn es nachweislich schon hei&szlig; genug war.
- **Hausakku im Sommer:** F&uuml;llt die Sonne ihn morgen und &uuml;bermorgen sicher wieder, l&auml;dt er nur so weit, wie du ihn brauchst, oft bis 50 oder 70 %. So altert er langsamer. Einmal im Monat l&auml;dt er ganz voll. Willst du das nicht, w&auml;hle beim Hausakku &bdquo;M&ouml;glichst fr&uuml;h voll&ldquo;. Mit einem Auto wird er oft trotzdem ganz voll.
- **Zweiter Steuerer:** Steuert schon jemand anderes dasselbe Ger&auml;t, zum Beispiel evcc oder EOS connect, sagt die App es und stellt nicht dagegen. Sie nimmt dann zur&uuml;ck, was sie selbst in evcc gestellt hat, damit zum Beispiel die W&auml;rmepumpe nicht weiterl&auml;uft. Beim reinen Zeigen meldet sie keine St&ouml;rung mehr.
- **Optimizer in evcc:** Er darf an bleiben, solange er nur ber&auml;t. Die App h&auml;lt erst an, wenn seine Automatik wirklich stellt.
- **Holz-Zeit:** K&uuml;hlt der Puffer oben schon ab, richtet sich die App danach, wie schnell das geht. Vorher konnte sie das Holz zu sp&auml;t ansagen.
- **Die App pr&uuml;ft sich selbst:** Sie meldet, wenn der Hausakku oder ein Zusatzakku dem Plan nicht folgt, wenn die Steuerung l&auml;nger als zw&ouml;lf Stunden ausgeschaltet ist und wenn auf dem Ger&auml;t mit Home Assistant der Platz knapp wird.
- **Shelly-Schalter an Heizger&auml;ten:** Geht ein Schalter bei einem Ausfall nicht mehr von selbst aus, sagt die App es und nennt die Zeit, die wieder hineingeh&ouml;rt.
- **Protokoll am Handy:** In der Home-Assistant-App erscheint nach dem Packen der Knopf &bdquo;Datei speichern&ldquo;, dazu ein Link zum Kopieren. Vorher kam die Datei dort manchmal nicht an. Eine Stra&szlig;e mit Hausnummer wird jetzt auch dann geschw&auml;rzt, wenn sie im Namen eines Sensors steckt.

## 0.56.0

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

## 0.55.0

- **Warmwasserspeicher am Puffer:** An Sommertagen bittet die App nicht mehr um Holz, wenn die W&auml;rmepumpe das Duschwasser selbst warm bekommt.
- **Hausakku:** Eine kurze Lastspitze, zum Beispiel am Herd, l&auml;sst ihn nicht mehr so leicht hin und her springen.
- **L&uuml;fter, Umw&auml;lzpumpe, Pool und Entfeuchter,** die nach fester Zeit von selbst ausgehen: Die App lernt diese Zeit und schaltet rechtzeitig nach. Schaltest du das Ger&auml;t von Hand aus, bleibt es aus.
- **Einrichtung:** Nach dem &Uuml;bernehmen startet die App selbst neu, und was vorher eingeschaltet war, l&auml;uft wieder.

## 0.54.0

- **Zeitumstellung:** Pl&auml;ne und Fristen stimmen auch in den N&auml;chten, in denen die Uhr umgestellt wird. Vorher waren sie eine Stunde daneben.
- **Solarthermie:** Die App rechnet die Sonne im Boiler auch dann mit, wenn die Angabe dazu fehlt.
- **Solarthermie und Puffer:** Das Warmwasser wird im Plan nicht mehr doppelt abgezogen.
- **Gro&szlig;e Solaranlagen:** Die Prognose passt sich auch an sehr guten Tagen an die gemessene Leistung an.
- **L&uuml;cken in Messwerten:** Fehlt eine Stunde, sch&auml;tzt die App sie nur noch aus Stunden, die wirklich gemessen sind.
- **Negative Strompreise:** Bringt ein Start Geld, schl&auml;gt die App ihn vor, auch wenn ein anderer ganz ohne Netz ausk&auml;me.
- **Haushaltsger&auml;te:** &bdquo;jetzt starten&ldquo; und das Anmelden wirken sofort statt erst zur n&auml;chsten Minute.
- **Haushaltsger&auml;te:** Mehrere Fristen am Tag stehen kurz in einem Satz.
- **Heizk&ouml;rper mit zwei Heizst&auml;ben:** Der kleinere l&auml;uft ab dem &Uuml;berschuss, den er selbst braucht.
- **Schalt-Test:** Solange er noch aussteht, bietet das Men&uuml; des Ger&auml;ts kein Einschalten an.
- **Hausakku:** Stellt die App nur das Ladeziel, sagt sie genau das.
- **Protokoll weitergeben:** Die &Uuml;bersicht sagt, wenn darin steht, wann Autos angesteckt waren.
- **Aussetzer von Home Assistant:** Antwortet es kurz nicht, rechnet die App mit dem letzten Wert und seinem echten Alter weiter. Ein eingetragener Urlaub bleibt dabei bestehen.
- **Neustart der App:** Kurz vor der Viertelstunde plant sie sofort und nimmt laufende Ger&auml;te nicht mehr zur&uuml;ck.
- **W&auml;rmepumpe, die im Sommer k&uuml;hlt:** Die App h&auml;lt das nicht mehr f&uuml;r Warmwasser oder Heizen, plant in dieser Zeit keinen Heizlauf und sagt &bdquo;k&uuml;hlt gerade&ldquo;.
- **W&auml;rmepumpe mit eigenem Stromz&auml;hler,** die trotzdem Solarstrom nutzt: Die App plant sie jetzt mit. Bisher zeigte sie sie nur.
- **Was der Strom gekostet hat:** Dort steht jetzt auch, was ein t&auml;gliches Ladeziel in evcc gekostet hat.
- **Autos im Plan:** Die App rechnet mit ein, dass ein Auto bei K&auml;lte mehr braucht.
- **Langsame Rechner:** Reicht die Zeit f&uuml;r den Plan der Autos nicht, beh&auml;lt evcc seine Werte.
- **Elektrische Heizungen an der Grenze des Hausanschlusses:** Reicht er nicht f&uuml;r alle zugleich, kommt die mit Nachtstrom zuerst dran, solange keine andere dadurch k&auml;lter wird. Der Grund steht dabei.
- **Sofar-Akkus am WLAN-Stick:** Sie gehorchen auch dann, wenn der Stick f&auml;lschlich einen Fehler meldet.
- **Sungrow-Akkus:** L&auml;dt die App den Akku aus dem Netz und f&auml;llt dein Rechner aus, h&ouml;rt das Laden nach h&ouml;chstens 15 Minuten von selbst auf. Das braucht eine Sungrow-Integration mit der Einstellung &bdquo;External EMS heartbeat&ldquo;. Ein schon eingerichteter Akku bleibt, wie er ist; umstellen l&auml;sst er sich unter &bdquo;Konfigurieren&ldquo;.
- **Haus mit Holzkessel und Puffer:** Der angegebene Vorlauf gilt auch, wenn die Gr&ouml;&szlig;e des Puffers fehlt.
- **Grundlast:** Meldet ein F&uuml;hler unm&ouml;glich viel, z&auml;hlt der Wert nicht mehr.
- **Jeder Plan** wird jetzt zus&auml;tzlich auf Mindestlauf, Pause und Ruhezeit der W&auml;rmepumpe und auf die Leistung des Akkus gepr&uuml;ft.
- **Warmwasserspeicher am Puffer:** Die App plant so, dass das Duschwasser in aller Regel nicht k&uuml;hler wird als ohne sie. Daf&uuml;r l&auml;uft die W&auml;rmepumpe etwas mehr; das macht w&auml;rmer, nicht billiger.
- **Haushaltsger&auml;te:** F&uuml;r jedes l&auml;sst sich einstellen, zu welchen Zeiten die App es starten darf. Der Lauf darf dar&uuml;ber hinausgehen. Passt die Frist nicht, gilt die n&auml;chste.
- **Ger&auml;te, die du selbst startest:** Die App nennt nur noch Startzeiten am Tag, ab Werk von 6 bis 22 Uhr. &Auml;ndern l&auml;sst sich das unter &bdquo;Konfigurieren&ldquo;, &bdquo;Haushalt&ldquo;.
- **Sauna:** Wer vormittags sauniert, bekommt seine &uuml;bliche Zeit gelernt.
- **Fehler im Programm:** Scheitert ein Teil des Plans, kommt der Plan trotzdem, und der Systemcheck sagt, was gerade fehlt.
- **Wenn etwas ausf&auml;llt:** F&auml;llt ein F&uuml;hler oder das Internet aus, kommt eine einzige Meldung in klaren Worten.
- **Autos:** Steht ein Auto an der Wallbox, rechnet der Plan f&uuml;rs Haus jetzt mit, wann es wieder losf&auml;hrt und wann es zur&uuml;ckkommt. Der Hausakku hebt keinen Strom mehr f&uuml;r ein Auto auf, das dann gar nicht da ist.
- **Fahrten des Autos:** Die App lernt sie jetzt je Wochentag, wenn sich ein Tag deutlich unterscheidet, zum Beispiel ein fester Tag zu Hause.
- **Autos bei sehr billigem Strom:** L&auml;dt ein Auto aus dem Netz, rechnet die App in dieser Zeit nicht mehr mit Sonne f&uuml;r den Hausakku und wartet nicht auf eine Stunde, die es so nicht gibt.
- **Protokoll:** Das weitergegebene Protokoll enth&auml;lt auch dann keine Zug&auml;nge, wenn sie in der App eingetragen wurden.
- **Einrichtung:** Jeder Schritt zeigt, die wievielte seiner Seiten du gerade siehst und was danach kommt.
- **W&auml;rmepumpe &uuml;ber evcc:** Stellt evcc die W&auml;rmepumpe, gibt es in Home Assistant jetzt auch daf&uuml;r ein Fenster mit Zustand und Grund.
- **Neustart:** Die Fenster der Ger&auml;te zeigen beim ersten Start nicht mehr kurz &bdquo;Fehler&ldquo;.
- **Haushaltsger&auml;te:** Fehlt f&uuml;r ein angemeldetes Ger&auml;t das Messprofil, plant die App die anderen trotzdem weiter.
- **Neustart von Home Assistant:** W&auml;hrenddessen h&auml;lt die App das Haus nicht mehr kurz f&uuml;r ein anderes.
- **Autos &uuml;ber evcc:** L&auml;dt die App ein Auto bei billigem Strom vor, nimmt sie ihre Preisgrenze in evcc danach sofort wieder zur&uuml;ck.
- **Puffer mit nur einem F&uuml;hler oben:** Der Plan h&auml;lt ihn nicht mehr f&uuml;r voller, als er ist. Raum und Duschwasser bleiben in aller Regel so warm wie ohne App.
- **W&auml;rmepumpe mit Netzstrom:** Steht sie, weil die W&auml;rme noch reicht, sagt die App &bdquo;Puffer reicht noch&ldquo; statt &bdquo;kein PV-&Uuml;berschuss&ldquo;.
- **Haushaltsger&auml;te:** Kosten zwei Startzeiten gleich viel, w&auml;hlt die App die Stunde mit dem niedrigeren Strompreis.
- **Hausakku:** Aus der Sonne l&auml;dt er jetzt gleichm&auml;&szlig;ig und so sp&auml;t wie m&ouml;glich, oben langsam. Bei tr&uuml;bem Wetter l&auml;dt er sofort. Das schont Akkus, die bisher sofort voll wurden. Wer das nicht will, w&auml;hlt unter &bdquo;Ziele des Hauses&ldquo; &bdquo;M&ouml;glichst fr&uuml;h voll&ldquo;. Dort l&auml;sst sich auch die Zellart angeben.

## 0.53.0

- **Haushaltsger&auml;te:** Die App plant ihren Start zusammen mit den Akkus. Ein angesagter Start wandert nicht mehr.
- **Haushaltsger&auml;te:** Die empfohlene Startzeit nennt, was der Lauf wirklich kostet. Strom aus dem Akku, der sp&auml;ter aus dem Netz nachgekauft wird, z&auml;hlt mit dessen Preis.
- **Haushaltsger&auml;te:** &bdquo;Nur zu diesen Zeiten&ldquo; gilt jetzt &uuml;berall, auch bei der Anmeldung am Handy und in der Empfehlung.
- **Zusatzakku:** Er schaltet rund ein F&uuml;nftel seltener, bei gleichen Kosten. Bekommt man f&uuml;r Netzstrom Geld, gibt er nichts ab.
- **Autos an evcc:** Kennt die App die Fahrten eines Autos seit sieben Tagen, gibt sie evcc eine Preisgrenze vor, wenn Laden jetzt billiger ist als sp&auml;ter. evcc f&uuml;hrt weiter Wallbox, Ladeziel und Ladelimit. Wer selbst an der Grenze dreht, hat 6 Stunden Ruhe vor der App.
- **Ladeplan aus evcc:** Ein Ladeplan in evcc (Prozent oder kWh) steht mit genau den Vierteln und der Menge im Plan, die evcc selbst w&auml;hlt.
- **Autos im Plan:** &bdquo;Mit min. laden&ldquo;, Reserve, Puffer und Mindeststand aus evcc z&auml;hlen jetzt mit.
- **Grenze am Hausanschluss** (nur wenn eingetragen): Haushaltsger&auml;te, Stromheizungen, W&auml;rmepumpe und das Vorladen der Autos weichen gro&szlig;en Lasten aus, und der Hausakku hilft dort mit, wo das Haus sonst zu viel z&ouml;ge.
- **Urlaub:** Die App rechnet mit der Temperatur, die du dir f&uuml;rs Haus w&uuml;nschst, statt immer mit 20 &deg;C. Die Grenze gegen Ausk&uuml;hlen liegt nie &uuml;ber deiner Wunschtemperatur.
- **T&auml;glicher Pflichtlauf:** Soll er fr&uuml;h am Tag fertig sein, beginnt er rechtzeitig am Vorabend.
- **Hausakku:** Steht er &uuml;ber seinem Ladeziel, l&auml;uft die Steuerung weiter. Bisher galt der Plan dann als fehlerhaft.
- **Laden aus dem Netz:** Stellt Home Assistant oder evcc den Hausakku, l&auml;dt er mit seiner eingetragenen Leistung statt mit h&ouml;chstens 5 kW.
- **Ruhezeit der W&auml;rmepumpe:** Die App f&uuml;llt den Puffer vorher, damit das Haus die Ruhezeit warm &uuml;bersteht.
- **Zusatzakku:** Seine Gr&ouml;&szlig;e l&auml;sst sich angeben, zum Beispiel mit einer Zusatzbatterie. Ohne Angabe rechnet die App wie bisher mit 1 kWh.
- **Zusatzakku mit eigenen Modulen:** Die App plant ihn jetzt auch in einem Haus ohne Anlage auf dem Dach mit seiner eigenen Sonne.
- **W&auml;rmepumpe:** F&auml;llt nur die Meldung aus, ob sie l&auml;uft, gilt 20 Minuten lang der letzte Zustand. Bisher hielt der Plan den Puffer dann f&uuml;r voll und sperrte sie.
- **W&auml;rmepumpe ohne Puffer neben einer Wallbox:** F&uuml;r ihren geplanten Lauf bleibt Sonne frei, das Auto nimmt nicht alles.
- **Neustart der App,** w&auml;hrend der Hausakku &uuml;ber evcc billigen Strom l&auml;dt: Sie plant das Laden gleich weiter. Bisher konnte der erste Plan danach es vergessen und den Akku bis zum n&auml;chsten Plan nur halten.
- **Ladeplan aus einem evcc bis 0.206:** Es nennt nur Anfang und Ende. Die App plant dazwischen die billigsten Viertel bis zum Ziel, so wie evcc selbst l&auml;dt.
- **W&auml;rmepumpe an einem kleinen Puffer:** Hat er sein Ladeziel erreicht, endet der Lauf. Bisher verl&auml;ngerte ihn jeder neue Plan.
- **&Auml;lteres evcc (bis 0.206):** Was die App dort einstellt, gilt jetzt auch als eingestellt. Bisher meldete sie einen Fehler, obwohl es stand.
- **Haus ohne Puffer:** L&auml;uft die W&auml;rmepumpe schon mit Sonne, bricht der Plan nicht mehr ab, nur weil der Rest der Sonne k&uuml;rzer ist als ihre Mindestlaufzeit.
- **Raumf&uuml;hler:** Meldet er einen Tag lang nichts, rechnet der Plan ohne ihn statt mit dem alten Wert.
- **T&auml;glicher Pflichtlauf:** Antwortet Home Assistant gerade nicht, gilt er nicht mehr als erledigt. Die App liest sp&auml;ter nach.
- **Kleine Akkus:** Auch Akkus mit weniger als 1 kW Ladeleistung laden jetzt aus dem Netz, wenn der Strom billig ist.
- **Haus mit Puffer ohne Holzkessel:** Fehlt W&auml;rme, sagt die App, ab wann.
- **Kachel Hausakku:** Der Satz nennt dieselbe Uhrzeit wie der Zeitplan. Schafft der Rechner den gemeinsamen Plan einen Tag lang nicht rechtzeitig, steht es im Systemcheck.

## 0.52.0

- **Zeitplan:** Jedes Ger&auml;t steht nur noch einmal da, auch eine Wallbox, die zus&auml;tzlich als Messpunkt eingetragen ist. Eine Nachtspeicherheizung steht nur noch so lange als ladend da, bis sie voll ist.
- **Umw&auml;lzpumpe:** Der Zeitplan sagt jetzt, bei welchen Temperaturen sie l&auml;uft, statt nur &bdquo;nach Bedarf&ldquo;. Soll sie nur mit PV-&Uuml;berschuss laufen, zieht sie auch bei kaltem Boiler keinen Netzstrom mehr, wenn &bdquo;Wenn n&ouml;tig, auch ohne Plan laufen&ldquo; ausgeschaltet ist.
- **Zusammen mit evcc:** Die App zeigt jetzt, was in evcc ausgeschaltet sein muss, damit nicht beide denselben Akku steuern, und meldet sich, wenn sich das sp&auml;ter &auml;ndert. Sie vergleicht auch, ob evcc mit denselben Strompreisen und derselben PV-Prognose rechnet.
- **Hausakku &uuml;ber evcc:** Das geht jetzt auch ohne Wallbox, und die Einrichtung kreuzt dort keine mehr an. F&auml;llt die Wallbox sp&auml;ter weg, bleibt die Steuerung des Akkus erhalten.
- **Haushaltsger&auml;te:** War die App l&auml;nger aus und hat dabei den sp&auml;testen Start eines wartenden Ger&auml;ts verpasst, startet es danach nicht mehr sofort. Es nimmt die n&auml;chste Zeit, die noch zu schaffen ist, und die Nachricht auf dem Handy nennt sie.
- **Neues Haus:** Der erste Plan kommt etwa eine Minute nach dem Einrichten, nicht erst nach bis zu einer Viertelstunde.
- **Nach einem Neustart** sagt die App &bdquo;startet gerade&ldquo; statt eines Fehlers, und wartet ein Ger&auml;t auf den ersten Plan, steht es dort.
- **Schalt-Test:** Eine laufende W&auml;rmepumpe l&auml;sst sich noch einmal testen. Nach dem Test l&auml;uft sie mindestens ihre Mindestzeit, statt gleich wieder gesperrt zu werden. Das Fenster nennt Beginn und Ende.
- **Systemcheck:** Fehlt die Verbindung zur W&auml;rmepumpe, steht dort jetzt in einem Satz, was los ist, statt eines Fachworts.
- **Sicherheit:** Bevor die App an einem laufenden Ger&auml;t einen anderen Wert einstellt, sagt sie ihn der Integration an. F&auml;llt die App gleich danach aus, geht das Ger&auml;t trotzdem in seinen Normalzustand zur&uuml;ck.
- **Reiter &bdquo;Konfiguration&ldquo; der App:** Dort steht nur noch, was vom &Uuml;blichen abweicht, und der Weg zur Einrichtung.
- **Protokoll:** Die Dateien im Export lassen sich jetzt auch dann lesen, wenn darin etwas unkenntlich gemacht ist.
- **Grenze am Hausanschluss:** Die W&auml;rmepumpe wartet nicht mehr unn&ouml;tig, wenn gerade ein anderes Ger&auml;t ausgegangen ist.

## 0.51.0

- Im Reiter Konfiguration musst du nichts mehr einstellen; die Schalter dort sind nur f&uuml;r Fachleute und jetzt erkl&auml;rt.
- **Akkus:** Hausakku und Zusatzakku plant die App jetzt in einer gemeinsamen Rechnung, bis zu sieben Tage voraus. Bisher kam ein Akku nach dem anderen dran.
- Warum ein Akku gerade wartet, l&auml;dt oder abgibt, steht in einem Satz auf seiner Kachel.
- Kann die App einmal nicht gemeinsam rechnen, plant sie nach den bisherigen Regeln weiter und sagt es im Zeitstrahl oder im Systemcheck.
- Bei einem kleinen Pufferspeicher startet die W&auml;rmepumpe jetzt fr&uuml;h genug, damit das Haus vor der Ruhezeit und in kalten N&auml;chten warm bleibt.
- Hast du f&uuml;r die W&auml;rmepumpe eine Ruhezeit eingetragen, l&auml;dt sie den Pufferspeicher vorher noch einmal, statt mit halb leerem Speicher in die Ruhezeit zu gehen.
- **Holz:** Reicht die W&auml;rmepumpe an kalten Tagen allein nicht f&uuml;r die n&ouml;tige Vorlauftemperatur, ruft der Plan rechtzeitig nach Holz, bevor das Haus ausk&uuml;hlt.
- **Regel im Ger&auml;tefenster:** Sie nennt jetzt die Werte, die du eingestellt hast (Temperatur, Mindestlaufzeit, Untergrenze des Akkus), statt der Vorgaben oder &bdquo;einstellbar&ldquo;.
- **Holz:** Die Zeit, ab der Holz n&ouml;tig ist, springt nicht mehr um viele Stunden, wenn die Sonne einen gro&szlig;en Pufferspeicher nur in der Mitte anw&auml;rmt.

## 0.50.0

- Wunschtemperatur je Haus: Der Plan richtet sich danach, auch nach dem Urlaub. Bisher galten &uuml;berall dieselben Zahlen.
- &bdquo;Kein Netzstrom f&uuml;r die W&auml;rmepumpe&ldquo; gilt jetzt jede Minute, auch wenn die App sie &uuml;ber Home Assistant stellt: Reicht die Sonne nicht mehr, l&auml;uft sie ihre Mindestzeit zu Ende und bleibt dann aus. Bisher heizte sie danach nach ihrem eigenen Regler weiter.
- Hausanschluss: Die eingetragene Grenze gilt jetzt f&uuml;r alles, was die App stellt und dessen Leistung sie kennt, nicht nur f&uuml;r den Hausakku. Wird es zu viel, gehen Heizstab, Stromheizung und W&auml;rmepumpe nacheinander f&uuml;r mindestens 15 Minuten aus; neue Starts warten, bis Platz ist.
- Updates und Neustarts gehen jetzt jederzeit, auch wenn ein Haushaltsger&auml;t auf seinen Start wartet. Ein Start, der in den Neustart f&auml;llt, wird nachgeholt, und &bdquo;Nicht starten&ldquo; gilt auch danach.
- Ruhezeiten der W&auml;rmepumpe: Der Plan kennt jetzt die Zeiten, in denen sie nicht laufen soll, und heizt vorher vor. Mindestlauf und Pause ihres eigenen Reglers h&auml;lt er ein.
- Holz und W&auml;rmepumpe: Bleibt das geplante Feuer aus, wartet die W&auml;rmepumpe nicht l&auml;nger darauf.
- Steht die W&auml;rmepumpe von selbst und das Haus k&uuml;hlt aus, meldet es der W&auml;chter.
- St&uuml;rzt die App an einem Tag dreimal ab, steht es im Systemcheck, auch wenn sie wieder l&auml;uft.
- Haushaltsger&auml;te: Wie lange ein Programm wirklich l&auml;uft, misst die App jetzt je Programm mit und plant damit. Bisher galt die Angabe aus der Einrichtung.
- Ist die gespeicherte Einrichtung nach einem Stromausfall besch&auml;digt, holt sich die App den letzten guten Stand. Bisher blieb sie stehen.
- Ist der Speicher von Home Assistant voll, wartet die App und arbeitet von selbst weiter, sobald wieder Platz ist.
- Wird die Integration gel&ouml;scht, gibt die App vorher alles frei, was sie gerade sperrt oder h&auml;lt.
- Gilt eine sp&auml;tere &Auml;nderung an der Einrichtung nicht, sagt es der Systemcheck mit dem Grund.
- F&auml;llt die App kurz nach dem Einschalten eines Ger&auml;ts aus, schaltet Home Assistant es wieder ab. Das galt bisher nur f&uuml;r die W&auml;rmepumpe.
- L&auml;uft der Schalt-Test eines Ger&auml;ts ab, das &uuml;ber evcc gestellt wird, meldet es der Systemcheck jetzt auch dort.
- Liefert der F&uuml;hler eines Ger&auml;ts keine Werte mehr, h&auml;lt es den anderen keinen Solarstrom mehr frei.
- Wird das Haus deutlich k&uuml;hler als sonst um diese Zeit, w&auml;hrend die App die W&auml;rmepumpe anh&auml;lt, meldet es der W&auml;chter.
- F&auml;llt evcc l&auml;nger aus, kommt eine Meldung statt vieler.
- Kleiner Holzofen in einem gro&szlig;en Haus: Die W&auml;rmepumpe l&auml;uft neben dem Feuer weiter, wenn das Holz allein nicht reicht.
- Der Plan rechnet mit, was der Warmwasserspeicher von selbst verliert. Die angesagte Zeit f&uuml;rs Nachladen stimmt dadurch besser.
- Elektrische Heizung nach dem Urlaub: Die App misst, wie schnell ein Raum ausk&uuml;hlt, und f&auml;ngt rechtzeitig wieder an zu heizen. Schwere R&auml;ume waren bisher bei der R&uuml;ckkehr k&uuml;hl.
- Ein Heizstab oder anderes Dauerger&auml;t an evcc gilt nicht mehr als Auto.
- Kommt dein Duschwasser aus dem Pufferspeicher und macht die W&auml;rmepumpe es nicht warm genug, sagt der Plan das Holz jetzt rechtzeitig an.

## 0.49.0

- Warmwasser ohne F&uuml;hler: L&auml;dt die W&auml;rmepumpe den Speicher, rechnet der Plan jetzt mit, wie er zwischen den Ladungen abk&uuml;hlt. Bisher galt er immer als voll.
- Haushaltsger&auml;te mit Zeiten je Tageszeit: Ist &bdquo;fertig bis&ldquo; nicht mehr zu schaffen, gilt die n&auml;chste Zeit. Bisher startete das Ger&auml;t sofort und wurde trotzdem zu sp&auml;t fertig. Sofort starten kannst du weiterhin mit einem Tipp.
- &Uuml;bernimmt die App ein Ger&auml;t mit Fernstart selbst, startet es fr&uuml;hestens eine Minute nach deiner letzten Wahl. So bleibt Zeit zum Umw&auml;hlen und f&uuml;r &bdquo;Nicht starten&ldquo;.
- Nach einem Stromausfall steuert die App von selbst weiter. Bisher blieb danach alles ausgeschaltet, bis es jemand wieder eingeschaltet hat. St&uuml;rzt sie zweimal in einer Stunde ab, h&ouml;rt sie wie bisher auf zu stellen, und der Systemcheck sagt es.
- Weckt die App ein Haushaltsger&auml;t und best&auml;tigt Home Assistant das nicht, steht dort kein Fehler mehr. Ob es wach ist, sieht sie beim n&auml;chsten Takt.
- Haushaltsger&auml;te auf &bdquo;Nur empfehlen&ldquo; nennen jetzt die beste Startzeit. Bisher standen sie als Fehler da.
- Die Zeile eines Haushaltsger&auml;ts zeigt, von wann bis wann es geplant ist, auch wenn die App das Programm selbst am Ger&auml;t erkannt hat.
- &Auml;nderst du die Zeiten je Tageszeit, w&auml;hrend ein Ger&auml;t wartet, gelten sofort die neuen. Die Kachel sagt, wenn eine Zeit nicht mehr zu schaffen war.
- Ger&auml;te, die bei Solar&uuml;berschuss laufen sollen (eigener Schalter, Entfeuchter, Haushaltsger&auml;t), laufen jetzt wirklich und stehen im Zeitstrahl. Mehrere teilen sich, was &uuml;brig ist, und die eingestellte Tagesmenge wird eingehalten.
- Eine Warmwasser-W&auml;rmepumpe mit Eingang f&uuml;r Solarstrom l&auml;dt jetzt auch, wenn die Sonne st&auml;rker scheint als vorhergesagt. Bisher z&auml;hlte nur der Plan.
- Nachtspeicher und Elektroheizungen werden jetzt geschaltet, auch wenn ihr Schalter beim Einschalten der Automatik aus stand. Bisher galt das als von Hand ausgeschaltet. Steht der Schalter gerade aus, &uuml;bernimmt ihn die App beim ersten Lauf nach dem Update.
- Viele Ger&auml;te: Der Plan erreicht jetzt auch H&auml;user mit mehr als etwa vierzehn Ger&auml;ten. Bisher bekam dort kein Ger&auml;t mehr eine Vorgabe. Wird es irgendwann doch zu viel, meldet es der W&auml;chter vorher.
- Legionellenschaltung und Pflichtlauf (zum Beispiel eine Pumpe, die alle paar Tage laufen muss) werden jetzt wirklich geschaltet. Versteht ein Ger&auml;t seinen Plan nicht, meldet es der W&auml;chter.
- &bdquo;Nur zu diesen Zeiten&ldquo; bei Ger&auml;ten gilt jetzt nach deiner Uhr. Bisher lag das Fenster im Winter eine und im Sommer zwei Stunden daneben, und der Plan wusste nichts davon.
- Soll die App ein Ger&auml;t stellen und bekommt es seit 20 Minuten keinen g&uuml;ltigen Auftrag aus dem Plan, meldet der W&auml;chter das mit Ger&auml;t und Grund. Bisher stand dort &bdquo;OK&ldquo;.
- W&auml;rmepumpe &uuml;ber evcc: Wird sie dort umbenannt, w&auml;hrend sie l&auml;uft, schaltet die App sie zuerst aus und sagt dann, was zu tun ist.
- W&auml;rmepumpe mit &bdquo;Ja, f&uuml;r den Grundbedarf&ldquo;: Der Plan rechnet ihre eigenen L&auml;ufe jetzt mit, auch f&uuml;r den Akku. Holz kommt nur noch in den Plan, wo sie es allein nicht schafft.
- Schaltet jemand die W&auml;rmepumpe am Ger&auml;t aus, plant die App nach 30 Minuten ohne sie, bis sie wieder an ist.
- Auf kleinen Rechnern (Raspberry Pi, Home Assistant Green) findet der Plan jetzt fast so g&uuml;nstige Zeiten wie auf schnellen.
- Braucht das Haus bei Frost mehr als 45 &deg;C Vorlauf, rechnet der Plan mit einem w&auml;rmeren Pufferspeicher statt fest mit 50 &deg;C. Eine eigene Angabe geht vor.
- Sind Haus und Duschwasser beide zu kalt, l&auml;uft die W&auml;rmepumpe weiter, bis auch das Wasser warm ist. Heizt sie nur den Pufferspeicher und das Holz zuerst den Boiler, h&auml;lt sie das Haus in dieser Zeit weiter warm.
- Hausakku: Passt der gehaltene Strom mittags nicht neben die Sonne, gibt der Akku vorher nur ab, was wirklich fehlt, und zwar in den teuersten Stunden. Bisher gab er dann auch in der billigsten ab und war in teureren gesperrt.
- W&auml;rmepumpe mit knappem Ladeziel oder eigener Heizkurve: Die App h&auml;lt sie nicht mehr zu fr&uuml;h an. Bisher konnte das Haus dadurch ausk&uuml;hlen.
- Urlaub an jedem Haus: Die App senkt ab, was sie stellt, und hat Haus und Warmwasser zur R&uuml;ckkehr wieder warm, soweit die Anlage das schafft.
- Die eingetragene Leistung der W&auml;rmepumpe wird an kalten Tagen gegen die Messung gepr&uuml;ft; gemeldet wird nur eine grobe Abweichung.
- Holt die App den B&ouml;rsenpreis selbst, meldet sie nicht mehr f&auml;lschlich &bdquo;Keine Werte: Strompreis&ldquo;.
- Ein abends eingerichtetes Haus meldet den Solarz&auml;hler nicht mehr als Fehler, bevor die Sonne das erste Mal scheint.

## 0.48.0

- Hat der Pufferspeicher nur einen F&uuml;hler oben, rechnet der Plan mit dem echten Inhalt statt mit einem vollen Speicher.
- L&auml;dt die W&auml;rmepumpe Warmwasser und Pufferspeicher, startet sie nicht mehr zu fr&uuml;h. Das spart Starts und meist etwas Geld.
- L&auml;dt der Hausakku &uuml;ber evcc langsamer aus dem Netz als eingetragen, rechnet der Plan nach zwei gleichen Messungen mit der gemessenen Leistung.
- Nach einer g&uuml;nstigen Netzladung gibt der Hausakku seinen Strom wieder ab, wann der Plan es vorsieht. Er konnte dort bisher gesperrt bleiben.
- Meldet die W&auml;rmepumpe ihren Verdichter als Zahl oder Text, z&auml;hlt jetzt auch ein kurzes Aus zwischen zwei Pl&auml;nen. Der Mindestlauf beginnt danach neu.
- Verliert die App mitten in einer Sperre der W&auml;rmepumpe ihre Merkdateien, erkennt sie die eigene Sperre wieder und gibt frei. Eine fremde Sperre bleibt unangetastet.
- W&auml;rmepumpe &uuml;ber evcc: F&auml;llt die App kurz nach dem Einschalten aus, schaltet Home Assistant sie wieder ab. Der Start kommt daf&uuml;r ein bis zwei Minuten sp&auml;ter.
- Folgt ein Ger&auml;t in evcc dem Plan nicht, bleibt die Meldung stehen, bis es wirklich wieder folgt. Sie kommt auch, wenn etwas anderes dieselben Werte in evcc verstellt.
- L&auml;sst sich der Stromverbrauch des Hauses gerade nicht messen, plant die App weiter, mit dem zuletzt gelernten Verbrauch oder deiner Angabe. Vorher gab es so lange keinen Plan.
- Mehrere Wallboxen an evcc: Das Laden am zweiten Auto z&auml;hlt nicht mehr zus&auml;tzlich als Verbrauch des Hauses.
- Passt die eingetragene Gr&ouml;&szlig;e des Hausakkus nicht zur Messung, sagt es die Karte &bdquo;Was die App gelernt hat&ldquo;.
- Braucht dein Haus in manchen Stunden regelm&auml;&szlig;ig mehr als 2,5 kW, rechnet der Plan jetzt damit.
- Bricht der Strom ab, w&auml;hrend die App den gelernten Verbrauch speichert, rechnet sie ihn beim n&auml;chsten Plan neu. Bisher gab es dann bis zu einen Tag lang keinen Plan.
- Der gelernte Verbrauch eines Ger&auml;ts hat jetzt eine feste Grenze. Ein Ausrei&szlig;er beim Lernen kann den Plan nicht mehr verf&auml;lschen.

## 0.47.0

- Darf der Hausakku aus dem Netz laden, kauft er in der g&uuml;nstigsten Stunde nach und versorgt davor das Haus, statt teuren Strom zu kaufen und seinen eigenen aufzuheben. Der Plan &uuml;bernimmt das nur, wenn der ganze Plan dadurch g&uuml;nstiger wird.
- Die App meldet, wenn sie die W&auml;rmepumpe zu lange angehalten hat und dem Haus W&auml;rme fehlt. Das gilt f&uuml;r W&auml;rmepumpen, die direkt &uuml;ber Home Assistant gesteuert werden und den Pufferspeicher heizen.
- Der Hausakku l&auml;dt jetzt, sobald die Sonne reicht, statt sich das Laden bis zum Abend einzuteilen. Bei einer Einspeisegrenze oder negativen Preisen h&auml;lt er weiter Platz f&uuml;r die Mittagssonne.
- Hausakku &uuml;ber evcc: Die App h&auml;lt ihn dort jetzt wirklich vor dem Entladen zur&uuml;ck und kann ihn aus dem Netz laden, sofern evcc das bei deinem Akku kann.
- Holz: Eine angesagte Zeit springt nicht mehr hin und her. Braucht es das Holz fr&uuml;her, sagt es die App sofort. Braucht es das Holz sp&auml;ter, bleibt die Zeit, bis das sicher ist.
- Auto und Hausakku: L&auml;dt das Auto, rechnet der Plan den Strom mit, den es dabei aus dem Hausakku zieht. H&auml;lt evcc den Akku beim Laden selbst zur&uuml;ck, wei&szlig; der Plan das noch nicht.
- Laden aus dem Netz plant die App nur noch, wenn sie es an diesem Haus auch ausl&ouml;sen kann.
- Elektrische Heizk&ouml;rper mit einem gew&ouml;hnlichen Temperaturf&uuml;hler schaltet die App jetzt ein. Melden sich alle F&uuml;hler l&auml;nger als drei Stunden nicht, sagt sie es.
- Ist ein Haushaltsger&auml;t startbereit, l&auml;sst sich aber nicht aus der Ferne starten, steht das jetzt dort, auch im Schalt-Test. Bisher hie&szlig; es nur &bdquo;Nicht angemeldet&ldquo;.
- &Auml;nderst du an einem Ger&auml;t nur die Zeiten &bdquo;fertig bis&ldquo;, gilt der bestandene Schalt-Test weiter, auch bei mehreren Zeiten am Tag.
- Maschinenpflege und Salz nachf&uuml;llen startet die App bei Geschirrsp&uuml;lern grunds&auml;tzlich nicht.
- Nachtspeicher rechnen beim Vorheizen genauer.
- Ein Ger&auml;t, das schon ein anderer Teil der App stellt, f&auml;llt beim Einrichten auf statt erst beim Schalten.
- Kein MQTT-Broker n&ouml;tig: Die App plant jetzt auch ohne ihn.
- Solange kein Plan da ist, sagt die Seite meist in einem Satz, warum und was zu tun ist.
- Seite Strom + W&auml;rme: Bestandene Schalt-Tests stehen mit ihrem Datum da, auch &auml;ltere. Die geplanten Zeiten des Zusatzakkus stimmen. Doppelte Zahlen sind weg, und mehrere S&auml;tze sind klarer.
- Einfacher Start: Der Schalter pruefstandort ist vor der Einrichtung nicht mehr n&ouml;tig.
- Meldet der Hausakku keinen Ladestand, plant die App ohne ihn weiter und sagt es auf der Seite. Vorher gab es so lange keinen Plan.
- &bdquo;W&auml;rmepumpe anhalten&ldquo; h&auml;lt sie jetzt wirklich an, wo die App das kann. Sonst steht dort statt des Knopfs, warum es nicht geht.
- Will der Plan den Hausakku g&uuml;nstig aus dem Netz laden und er l&auml;dt nicht, meldet die App es und sagt, woran es liegt.
- Der Systemcheck bleibt gr&uuml;n, wenn an deiner Anlage nichts fehlt. Bisher stand er an vielen H&auml;usern ohne Grund auf Gelb.
- Steht ein Messwert still, obwohl er sich l&auml;ngst h&auml;tte &auml;ndern m&uuml;ssen, sagt es der Systemcheck. Auch ein unm&ouml;glicher Ladestand des Hausakkus wird gemeldet.
- Folgt die W&auml;rmepumpe oder der Hausakku &uuml;ber evcc dem Plan nicht, sagt es der Systemcheck nach wenigen Minuten.
- Die Liste &bdquo;Was die App geregelt hat&ldquo; nennt das Ger&auml;t, das wirklich gestellt hat.
- Benutzer hei&szlig;en im heruntergeladenen Protokoll &bdquo;Nutzer 1&ldquo;, und der Standort steht nur noch auf rund 10 km genau.
- Die Stromkosten je Monat rechnet die App selbst zusammen (Integration 1.44.0).

## 0.46.0

- Nach dem ersten Einrichten startet die App wieder. Bisher ging sie nach dem Neustart sofort aus, wenn sie im Haus nicht jedes Ger&auml;t stellt.
- Fehlt der Strompreis, rechnet der Plan mit gesch&auml;tzten Preisen weiter und sagt es. Aus dem Netz l&auml;dt der Akku dann nicht.
- Was die App neu stellen kann (Akku und W&auml;rmepumpe &uuml;ber Home Assistant, elektrische Heizungen, Ohmpilot), muss erst seinen Test bestehen. Es steht im Verlauf und l&auml;sst sich anhalten wie alles andere.
- F&auml;llt die App aus, endet ein Laden aus dem Netz von selbst.
- Hebt der Plan die Heizkurve an, bleibt sie bis zum n&auml;chsten Plan oben. Bisher sprang sie jede Viertelstunde f&uuml;r einige Minuten zur&uuml;ck.
- Lernen l&auml;sst sich je Wert anhalten; der Plan rechnet dann mit festen Werten statt mit dem Gelernten. Gemessen wird weiter.
- Mehrere Akkus und eine W&auml;rmepumpe, die in kW misst, rechnet die App selbst um (Integration 1.43.0).
- Darf die W&auml;rmepumpe Strom aus dem Netz nehmen, l&auml;sst der Plan das Haus nicht mehr bis zur Untergrenze ausk&uuml;hlen und h&auml;lt das Duschwasser &uuml;ber 40 Grad, soweit sie es schafft.
- Darf die W&auml;rmepumpe nach Preis heizen, tr&auml;gt der Hausakku sie in den teuren Stunden mit.

## 0.45.0

- Ein Ger&auml;t mit Fernstart l&auml;uft durch die ganze App: gew&auml;hltes Programm merken, wecken, einmal starten, Lauf best&auml;tigen. Startet es nicht, bleibt der Fehler sichtbar (Integration 1.42.0).
- Je Ausfall kommt eine Meldung und eine Entwarnung. Vorher konnten es an manchen Tagen viele werden.
- Heizt eine W&auml;rmepumpe mit Z&auml;hler, lernt die App den W&auml;rmebedarf deines Hauses aus den eigenen Tagen und schl&auml;gt ihn unter &bdquo;Was die App gelernt hat&ldquo; vor. Er gilt erst, wenn du zustimmst.
- Bringt deine Anlage weniger als vorhergesagt, z&auml;hlt ein Tag mit Abregelung nicht mehr mit.
- Bei &bdquo;Strompreis jetzt&ldquo; steht kein Anbieter mehr, und ohne F&uuml;hler f&uuml;r die Abluft nennt die App den Grund statt einer Fehlernummer.
- F&auml;llt ein Sensor aus, nennt die Meldung aufs Handy den Messwert, der fehlt, und was die App so lange nicht kann: Stromz&auml;hler, Ladestand, Pufferspeicher, Au&szlig;entemperatur, Solar-Prognose und W&auml;rmepumpe.
- Kommt der Netzwert aus zwei Z&auml;hlern (Bezug und Einspeisung), meldet die App nachts keinen stehenden Z&auml;hler mehr, nur weil nichts eingespeist wird.
- Was das Warmwasser heizt, l&auml;sst sich &auml;ndern, w&auml;hrend Ger&auml;te schalten (Integration 1.42.0).
- Teile deines Hauses, die die App nur anzeigt, tragen jetzt die &uuml;blichen Namen: Pufferspeicher, Warmwasserspeicher, Nebengeb&auml;ude.
- &bdquo;Zur&uuml;ck zum Stand vor der letzten &Uuml;bernahme&ldquo; holt auch wieder, was du davor unter &bdquo;Konfigurieren&ldquo; ge&auml;ndert hattest. Stellt die App an der W&auml;rmepumpe gerade noch etwas zur&uuml;ck, wartet sie damit. Ist das bisherige Ger&auml;t gerade nicht erreichbar, sagt sie dir, was dort noch einzustellen ist.
- Richtest du die Steuerung von Hausakku oder W&auml;rmepumpe sp&auml;ter &uuml;ber Home Assistant ein oder &auml;nderst sie, &uuml;bernimmt die App das jetzt (Integration 1.42.0).
- Ein bestandener Schalt-Test gilt weiter, wenn du nur Name, Reihenfolge oder Uhrzeit eines Ger&auml;ts &auml;nderst.
- Laden und Entladen des Akkus liest die App auch ohne evcc aus einem Wert mit Plus und Minus (Integration 1.42.0). Misst niemand seine Leistung, sagt sie es.
- Meldet dein Wechselrichter nachts nichts, rechnet die App den Verbrauch deines Hauses trotzdem weiter.
- F&auml;llt ein F&uuml;hler am Puffer, der Au&szlig;enf&uuml;hler oder die Meldung &bdquo;W&auml;rmepumpe l&auml;uft&ldquo; aus, plant die App weiter und sagt, was fehlt. Vorher gab es so lange keinen Plan oder die W&auml;rmepumpe blieb aus.
- Der Hausakku wird seltener hin und her geschaltet, auch beim Laden aus dem Netz.
- L&auml;uft die W&auml;rmepumpe schon f&uuml;rs Warmwasser, macht sie es in einem Zug warm, statt kurz darauf noch einmal zu starten.
- F&auml;llt die Solar-Prognose aus, rechnet die App mit dem letzten Stand weiter und sagt es.
- Hast du die Adresse von evcc entfernt, tr&auml;gt die App sie beim n&auml;chsten &Uuml;bernehmen nicht wieder ein.

## 0.44.0

- Den W&auml;rmebedarf rechnet die App aus deinem bisherigen Verbrauch (Integration 1.41.0). Ohne Angabe nimmt sie ein &uuml;bliches Haus, auch wenn es keinen Heizwasser-Beh&auml;lter gibt.
- Heizstab mit mehreren Stufen: Reicht die Sonne nicht f&uuml;r alle, l&auml;uft nie eine gr&ouml;&szlig;ere Stufe allein mit Strom aus dem Netz weiter, weil die erste gerade nicht darf.
- Die App merkt sich, was sie an deinen Ger&auml;ten &auml;ndert, und zeigt je Ger&auml;t zuletzt, jetzt und geplant (Integration 1.41.0).
- Ein neues Haus lernt vom ersten Tag an von selbst, auch ohne eigenen Rechner.
- Tage, die nicht passen, und Ger&auml;te, die es nicht mehr gibt, lassen sich vom Lernen ausnehmen. L&auml;uft ein Ger&auml;t viel l&auml;nger nicht als sonst, plant die App es von selbst nicht mehr ein.
- Bei einem dynamischen Tarif holt die App eine Preisvorhersage f&uuml;r die Tage, deren Preise noch nicht feststehen. Echte Preise gehen immer vor.
- Bringt deine Anlage &uuml;ber mehrere Tage weniger als vorhergesagt (Schatten, Schnee), plant die App mit weniger Sonne.
- L&auml;dt ein Auto am Ladekabel mit Z&auml;hler, sch&auml;tzt die App nach zwei Ladungen, wie lange es noch dauert. Teilen sich zwei Autos eine Wallbox, sagt sie, wann nach der laufenden Ladung noch Sonne f&uuml;r das andere &uuml;brig ist.
- &bdquo;Holz ab&ldquo; springt nicht mehr zu fr&uuml;h auf &bdquo;jetzt&ldquo;, wenn im Puffer nur noch oben hei&szlig;es Wasser steht. Die Zeit richtet sich danach, wie lange es oben noch reicht.
- Ist der Boiler schon warm, rechnet der Plan mit weniger W&auml;rme vom Kollektor.
- Heizt nur die W&auml;rmepumpe das Duschwasser, l&auml;sst der Plan es nicht mehr so weit abk&uuml;hlen.
- Ohne Z&auml;hler an der W&auml;rmepumpe z&auml;hlt ihr Strom nicht mehr doppelt.

## 0.43.0

- Die Solar-Prognose kommt aus deinen Modulfl&auml;chen, aus evcc oder aus eigenen Sensoren, wie du es in der Integration w&auml;hlst (Integration 1.40.0).
- Den B&ouml;rsenpreis holt die App bei st&uuml;ndlich wechselndem Tarif selbst (Deutschland und Luxemburg).
- Laden und Entladen des Akkus liest sie auch aus der einen Akku-Leistung von evcc.
- Was dein Haus hat, die App aber nicht plant, zeigt sie gestrichelt und rechnet damit, dass es da ist.
- Nach dem &Uuml;bernehmen plant, lernt und &uuml;berwacht die App von selbst; vorher musste man das einzeln einschalten.
- Sie meldet keinen fehlenden W&auml;rmeplan mehr, wo es keinen geben kann.
- Elektrische Heizk&ouml;rper mit PV-&Uuml;berschuss laufen erst, wenn er ihre Leistung deckt; ihr eigener Verbrauch z&auml;hlt nicht als &Uuml;berschuss.

## 0.42.0

- Der Plan rechnet an jedem Haus ohne eigene Hilfswerte in Home Assistant; mit Akku braucht er dessen nutzbare Gr&ouml;&szlig;e.
- Ohne Solar-Prognose rechnet die App sie aus bis zu sechs Modulfl&auml;chen.
- Neu im Plan: Heizstab im Heizungs-Puffer, Duschwasser aus dem Puffer, Laden an einem Ladekabel mit Zwischenz&auml;hler.
- Die W&auml;rmepumpe wird nur &uuml;ber Werte gesperrt oder angehoben, die an diesem Ger&auml;t wirklich sperren oder anheben.
- Z&auml;hlt ein Z&auml;hler andersherum, rechnet die App ihn richtig herum (Integration 1.39.0).

## 0.41.0

- Heizstab: Die App stellt einen Heizstab &uuml;ber Schalter (bis drei Stufen) oder stufenlos &uuml;ber eine Zahl (W, kW oder %), mit PV-&Uuml;berschuss. Netzstrom und die Entladung jedes Akkus z&auml;hlen nicht als &Uuml;berschuss.
- Ger&auml;te aus dem Assistenten nutzen die Netzmessung des Hauses und sehen damit den &Uuml;berschuss.
- Fehlt an einem Haus ein Messwert (au&szlig;er der PV-Prognose), l&auml;sst die App den Teil weg oder rechnet mit Ersatz, statt das &Uuml;bernehmen abzulehnen.
- &Uuml;bernehmen und Sensor austauschen tragen Umrechnungen (kW, Summen, Bezug und Einspeisung getrennt) in den Standort.
- Die App liefert das Bild der Anlage selbst (Integration 1.38.0).

## 0.40.0

- Schalt-Test zum Zusehen: Die App meldet jeden Schritt mit Wert und Uhrzeit, auch bei den Tests, die sie selbst f&auml;hrt. Zu sehen unter Konfigurieren &rarr; Schalt-Tests ansehen (Integration 1.37.0).
- Ist Home Assistant beim Schalt-Test nicht erreichbar, steht dort &bdquo;kein Test&ldquo; mit Grund statt eines Fehlschlags.
- Nach einem Neustart der App stellt die Steuerung schneller wieder.
- Fehlerbehebung: Lief der Rahmen f&uuml;rs Autoladen, konnte das Lernen von W&auml;rmebedarf und Grundlast bis zum n&auml;chsten Neustart stehen bleiben. Plan und Stellen liefen weiter.

## 0.39.0

- Alles, was die Ersteinrichtung fragt, l&auml;sst sich danach unter Konfigurieren &auml;ndern: Angaben zum Haus einzeln, ohne Neustart der App. Sensor tauschen und Entwurf &uuml;bernehmen fragen, ob schaltende Ger&auml;te kurz aus sollen, statt abzubrechen.
- Nach einem Neustart rechnet die App sofort einen Plan und stellt schneller wieder.
- Schalt-Test f&uuml;r Ger&auml;te mit Start-Knopf (Fernstart): er pr&uuml;ft nur lesend, ob Knopf und Status da sind, und dr&uuml;ckt nie.
- Der Rahmen f&uuml;rs Autoladen zeigt richtig an, ob er l&auml;uft; seinen Test erneuert die App selbst.

## 0.38.3

- Wartungsfassung ohne &Auml;nderung am Programm: Beim Update wird der Standort neu eingerichtet.

## 0.38.2

- Fehlerbehebung: Der Berichtsordner der App-eigenen Stellweg-Tests sperrt den Planlauf nicht mehr (seit dem ersten Test gab es keinen Plan).

## 0.38.1

- Wartungsfassung ohne &Auml;nderung am Programm: Beim Update wird der Standort neu eingerichtet, damit die App den Rahmen f&uuml;r evcc f&uuml;hren kann (scharf erst nach dem Stellweg-Test).

## 0.38.0

- Die Einrichtung fragt die Heizung als Mehrfachwahl; Gefundenes ist vorgew&auml;hlt.
- Stellt die App Hausakku, Zusatzakku oder Ladeziel selbst, f&auml;hrt sie deren Stellweg-Test selbst und erneuert ihn ab Tag 21 (Zusatzakku und Ladeziel 10 bis 16 Uhr, Hausakku 17 bis 22 Uhr). Ein fehlender Test steht als Hinweis da, der Weg l&auml;uft weiter.
- Die Warmwasser-Kachel sagt, bis wann das Warmwasser reicht; Holz wird auch f&uuml;r das Warmwasser geplant, wo der Holzkessel es zuerst l&auml;dt.
- Haushaltsger&auml;te, die in einem eigenen Ger&auml;te-Fenster angemeldet werden, startet die Steuerung zur empfohlenen Zeit.

## 0.37.0

- Die Einrichtung fragt jetzt, ob die Steuerung die Heizkurve der Heizung verschieben darf. Das geht nur, wenn der Heizungsregler seine Kurve in Home Assistant zeigt. Bei &bdquo;Nein&ldquo; entfallen alle Fragen zur Heizkurve; im Zweifel w&auml;hlst du &bdquo;Nein&ldquo;.
- Die Zusammenfassung am Ende der Einrichtung ist k&uuml;rzer: Hilfswerte stehen dort nur noch als Anzahl, Ziele der W&auml;rmepumpe nur, wenn es eine gibt.

## 0.36.0

- Im Preisfeld der Einrichtung stehen jetzt auch Entities oben, die die Preise f&uuml;r mehrere Stunden auf einmal liefern. Die App rechnet diese Preise selbst um. Sieht ein Preis nach reinem B&ouml;rsenpreis aus (im Mittel unter 10 ct), w&auml;hlt die Einrichtung ihn nicht von selbst vor und weist einmal darauf hin, denn Netzentgelt und Steuern fehlen dann in der Planung.
- Die Einrichtung fragt zuerst nach Heizung und Warmwasser. Wer bei der Heizung &bdquo;Anders&ldquo; w&auml;hlt, bekommt keine Fragen zum Heizkreis.

## 0.35.0

- Die Einrichtung fragt jetzt, ob Hausakku und W&auml;rmepumpe &uuml;ber ihre Hersteller-Integration in Home Assistant gestellt werden. Dann w&auml;hlst du je Aufgabe die passende Entity und ihren Wert aus, die wahrscheinlichsten stehen oben. Das Ergebnis steht im Entwurf, den du &uuml;bernimmst; die Standort-Datei musst du daf&uuml;r nicht von Hand anpassen.

## 0.34.0

- Hausakku und W&auml;rmepumpe lassen sich jetzt auch &uuml;ber die Entities ihrer Hersteller-Integration in Home Assistant stellen, ohne eigenen Treiber. Wenn die App schweigt, stellt die Integration jeden Wert auf seinen Grundwert zur&uuml;ck. Die W&auml;rmepumpe startet nicht bei Netzbezug.
- Preise, die in ct angegeben sind, werden zwischen &minus;3 und 3 ct nicht mehr mit 100 malgenommen; bisher waren solche niedrigen oder negativen Preise falsch.
- Die Zuordnung l&auml;uft noch &uuml;ber die Standort-Datei, der Einrichtungs-Assistent fragt sie noch nicht ab.

## 0.33.0

- Eing&auml;nge in jeder Einheit: Werte wie W oder kW rechnet die App selbst um. Mehrere Wechselrichter z&auml;hlt sie zusammen, und getrennte Z&auml;hler f&uuml;r Bezug und Einspeisung fasst sie zum Netz zusammen. In Home Assistant muss daf&uuml;r kein Helfer angelegt werden.
- Preis und PV-Prognose kommen aus mehr Quellen. Gibt es keine PV-Prognose, rechnet die App aus den Angaben zur Dachfl&auml;che (kWp, Neigung, Richtung) eine eigene.
- Haushaltsger&auml;te mit Start-Knopf in Home Assistant (zum Beispiel Fernstart) startet die App zur g&uuml;nstigen Zeit selbst. Auf Wunsch erkennt sie den Start am Ger&auml;t und meldet ihn an.

## 0.32.0

- Die W&auml;rmepumpe l&auml;dt das Warmwasser jetzt mit Vorrang und den Puffer bis zur eingestellten Soll-Temperatur. Im Sommer heizt sie nur das Warmwasser. Sind Zapfzeiten angegeben, zeigt der Weitblick je Tag den Warmwasser-Bedarf; der Zeitstrahl zeigt eine eigene Reihe &bdquo;Warmwasser&ldquo;. Ohne Warmwasser-Angaben rechnet der Plan wie bisher.

## 0.31.0

- Warmwasser ist im Plan jetzt ein eigener Speicher wie der Puffer: mit Gr&ouml;&szlig;e, H&ouml;chsttemperatur und Tagesverbrauch plant die App, welcher W&auml;rmeerzeuger zuerst das Warmwasser l&auml;dt und welcher den Puffer. Ohne diese Angaben rechnet der Plan wie bisher.

## 0.30.0

- Die App kann Restleistung und Vorrang-Ladestand in evcc jetzt selbst f&uuml;hren, wenn du das in der Einrichtung so w&auml;hlst. Danach einmal den Test-Knopf dr&uuml;cken; den Test erneuert die App danach selbst. Ohne diese Wahl &auml;ndert sich nichts.

## 0.29.0

- Restleistung und Vorrang-Ladestand in evcc stellt die App nur, solange der W&auml;chter der Integration l&auml;uft. Schweigt die App 5 Minuten, setzt die Integration beide auf die zuletzt von Hand gestellten Werte zur&uuml;ck.

## 0.28.0

- Ger&auml;te mit Betriebsarten (zum Beispiel Warmwasser-W&auml;rmepumpe: W&auml;rmepumpe, Heizstab, Aus) f&uuml;hrt die App jetzt stufenweise. Stellt jemand von Hand eine andere Betriebsart, h&auml;lt sie sich heraus.
- W&auml;rme &uuml;ber evcc schaltet die App nur ein, wenn der W&auml;chter in Home Assistant l&auml;uft; der nimmt es zur&uuml;ck, sobald die App schweigt.
- Der Selbsttest des evcc-W&auml;rme-Ladepunkts erneuert sich selbst.
- PV-Prognose und Preis kommen auch aus evcc.
- Das W&auml;rmepumpen-Modell lernt mit derselben Quellentemperatur, mit der der Plan rechnet.
- Fehlt die Integration, zeigt Home Assistant eine Meldung mit dem Weg dorthin; die Reihenfolge App oder Integration zuerst ist egal.

## 0.27.0

- Verteiler V148: Quellentemperatur im COP je Standort (Ziel wp_quelle, Rolle wp.quelle_c); ohne F&uuml;hler und mit Sole wie V147.
- Motor V23: Schalt-Test und Zustand f&uuml;r einen Stellweg, den evcc allein stellt; der Minutenlauf f&uuml;hrt den Treiber evcc daf&uuml;r mit.
- Katalog V42: Ziel wp_quelle, Steller evcc an der W&auml;rmepumpe.

## 0.26.1

- W&auml;rmeplan: die Wetter-Abfrage wird wieder richtig gebaut. Mit dem Weitblick (0.25.0) brach sie bei jedem Lauf ab, dann fehlte der Plan.

## 0.26.0

- Verteiler V147: Aufgabe mit Frist (FRIST_V1, FRIST_TEMP_V1) mit den Vorlagen Warmwasser-W&auml;rmepumpe und Legionellen-Schaltung.
- Katalog V41: Hilfe je Rolle, kurze Feldnamen, Regeln f&uuml;r passende Vorschl&auml;ge (evcc, PV-Prognose-Quellen) in der Einrichtung.
- Lernen V8: PV ohne die Abgabe des Zusatzakkus.
- Treiber evcc: W&auml;rme-Ladepunkt als Schalter vorbereitet (noch nicht w&auml;hlbar); zweimal von au&szlig;en ge&auml;ndert in 6 Stunden hei&szlig;t zweiter Schreiber, dann Halt;
  die Vorfahrt des Hausakkus liegt nie &uuml;ber der Grenze f&uuml;rs Auto.

## 0.25.0

- Verteiler V146: Ladepunkte einzeln ab zwei Autos (evcc-Treiber V5 mit Rahmen, nur mit Steller eigen), Ziel &bdquo;nach Preis&ldquo; gegen den
  Holzpreis, Weitblick &uuml;ber sieben Tage (Sonne, K&auml;lte, Schnee).
- Zug&auml;nge ohne Datei: die Integration tr&auml;gt evcc-Adresse und Tibber-Zugang &uuml;ber den Motor ein (POST /api/v1/zugang); eine Datei im
  Konfigurationsordner hat Vorrang.
- W&auml;chter V13: an einem Standort ohne Rechner meldet er nur, was die App selbst pr&uuml;fen kann; neuer Befund, wenn der Schalt-Test eines
  eingeschalteten Ger&auml;ts bis Tag 28 nicht erneuert ist.
- Modell V40: ein Teil, dem nur Daten fehlen, gilt als &bdquo;lernt noch&ldquo;, nicht als Befund.

## 0.24.0

- **Der Schalt-Test erneuert sich selbst:** ab Tag 21 nach dem letzten bestandenen Test testet die App ein eingeschaltetes Ger&auml;t neu
  (10 bis 16 Uhr, h&ouml;chstens einmal je Stunde, nie bei Not-Aus); der Treiber pausiert dabei &uuml;ber die Test-Sperre. Mit der Integration 1.21.0
  auch von Hand am eingeschalteten Ger&auml;t.

## 0.23.0

- **Entwurf &uuml;bernehmen ohne Rechner:** die App nimmt den Entwurf der Einrichtung als Standort an (Vorschau, &Uuml;bernehmen, Verwerfen
  &uuml;ber die Integration 1.20.0). Jedes Ger&auml;t mit Steller bleibt bis zu seinem Schalt-Test ausgeschaltet; die alte Fassung kommt in die Sicherung.
- Ein &uuml;bernommener Standort hat Vorrang vor der Option `pruefstandort`. Mit eigenem Rechner lehnt die App das &Uuml;bernehmen ab.

## 0.22.1

- Ein Ger&auml;t braucht keine Automation in Home Assistant mehr: ein anderes Ger&auml;t kann es direkt nennen (&bdquo;darf beim Start
  abschalten&ldquo;), und ein Ger&auml;t ohne Automation gilt als einziger Steller seines Stellwegs.
- Die &Uuml;berwachung pr&uuml;ft die abgel&ouml;ste Logik in Home Assistant (alte Automationen und Sensoren) nicht mehr; ob die App ihre
  Ger&auml;te stellt, pr&uuml;ft sie weiter am Ger&auml;t selbst.

## 0.22.0

- Neu: ein vollst&auml;ndiges Protokoll. Jede Zeile der App und jedes Laufs tr&auml;gt Uhrzeit, Quelle und eine Lauf-Kennung; je Quelle eine
  Datei pro Tag, &auml;ltere Tage gepackt. Zusammen h&ouml;chstens 100 MB und 30 Tage &ndash; das &Auml;lteste geht zuerst, und jede K&uuml;rzung
  steht als Zeile im Protokoll. Ein Log, das zu gro&szlig; wird, wird nicht mehr still gek&uuml;rzt, sondern mit einer Zeile &bdquo;GEKUERZT&ldquo;.
- &bdquo;Protokoll herunterladen&ldquo; auf der Seite &bdquo;Strom + W&auml;rme&ldquo; (ab Integration 1.19.0, f&uuml;r jeden angemeldeten Nutzer): eine
  Datei mit Protokoll, Zust&auml;nden, Pl&auml;nen und Fassungen von App und Integration &ndash; oben eine &Uuml;bersicht in Klartext (Zeitraum,
  Fassungen, L&uuml;cken, Fehler je Quelle), ohne Zugangsdaten.

## 0.21.0

- Aufger&auml;umt: der Planer tr&auml;gt neun Schalter nicht mehr, die seit Oktober fest an sind, und rechnet etwa ein F&uuml;nftel schneller.
  Die Pl&auml;ne bleiben gleich (gepr&uuml;ft an 260 echten Eingaben).
- Die &Uuml;berwachung meldet es auch bei kurzen Nachlade-Zeilen, wenn der Ladeschalter eines Zusatzakkus aus bleibt.

## 0.20.0

- Nach einer &Auml;nderung an einem Ger&auml;t (&Uuml;bernehmen, Einschalten, Anmelden &hellip;) gilt der neue Plan erst als gerechnet, wenn ein
  Lauf des Planers ihn wirklich bringt. Ein Lauf ohne g&uuml;ltigen Plan (etwa kurz nach einem Neustart von Home Assistant) l&auml;sst die
  &Auml;nderung liegen, und die App rechnet noch einmal &ndash; h&ouml;chstens zweimal, danach gilt der Plan des n&auml;chsten Viertels, mit
  Meldung im Protokoll (&bdquo;PLAN NACH GERAET&ldquo;). Vorher wirkte ein neues Ger&auml;t in diesem Fall erst eine Viertelstunde sp&auml;ter.
- Nachladen eines Zusatzakkus &uuml;ber den Ladeschalter ist frei: zuerst aus PV, sonst zur g&uuml;nstigsten Viertelstunde bis zur Schutzgrenze;
  ein Fehler beim Nachladen steht im Status.
- Die gelernte Decke des Puffers sinkt nicht mehr durch Stopps an der Decke selbst.

## 0.19.0

- Der Selbsttest eines Ger&auml;ts wartet das Ende einer kurzen Pause (bis 10 Minuten) ab, statt abgelehnt zu werden; am Ger&auml;t steht je
  Schritt in Klartext, was der Test tut (&bdquo;Test wartet: Pause bis 20:30 Uhr&ldquo;, &bdquo;Test l&auml;uft&ldquo;, &bdquo;Test abgelehnt: &hellip;&ldquo;).
- Nach dem Anmelden oder Abmelden eines Haushaltsger&auml;ts rechnet die App sofort einen neuen Plan.
- Die Decke des Puffers ist eine Zahl: der Plan und der Stopp der W&auml;rmepumpe nehmen die gelernte Decke, h&ouml;chstens die Einstellung.
- Speicher-Schutz: ein Zusatzakku liefert nie unter seine Schutzgrenze (Vorgabe 20 %); sein Ruheverlust wird gelernt statt fest gerechnet.
  Mit einem eingeschalteten Ladeschalter (Ger&auml;t &bdquo;Ladeschalter&ldquo;) l&auml;dt die Steuerung ihn zur g&uuml;nstigsten Viertelstunde bis zur
  Grenze aus dem Netz nach; ohne Ladeschalter sagt die Steuerung im Klartext, dass Nachladen nicht m&ouml;glich ist.
- Ger&auml;te bekommen ihre Absicht bis zum Ende des n&auml;chsten Viertels &ndash; vorher stand am Anfang jedes Viertels kurz &bdquo;keine frische Absicht&ldquo;.

## 0.18.2

- Neu: nach &bdquo;&Uuml;bernehmen&ldquo;, &bdquo;Entfernen&ldquo;, &bdquo;Einschalten&ldquo; oder &bdquo;Ausschalten&ldquo; eines Ger&auml;ts (und nach
  &Auml;nderungen an Zielen oder Einstellungen) rechnet die App sofort einen neuen Plan. Vorher wirkte ein neues Ger&auml;t erst mit dem
  n&auml;chsten Plan, also bis zu 15 Minuten sp&auml;ter, und der Selbsttest wurde in dieser Zeit abgelehnt.

## 0.18.1

- Korrektur: an einem Standort ohne eigenen Rechner fehlte der Schl&uuml;ssel des Schreibwegs &ndash; &bdquo;&Uuml;bernehmen&ldquo;, Test, &bdquo;Scharf&ldquo;
  und Anmelden lehnte die Integration mit &bdquo;Schl&uuml;ssel fehlt&ldquo; ab. Jetzt legt die App ihn beim ersten Start selbst an und gibt ihn mit
  ihrer Meldung an Home Assistant (Discovery); die Integration ab 1.15.1 &uuml;bernimmt ihn von dort. Mit eigenem Rechner bleibt alles wie 0.18.0.

## 0.18.0

- Neu: Ger&auml;te aus der Oberfl&auml;che. Ein Ger&auml;t, das der Assistent beschreibt, &uuml;bernimmt die App mit &bdquo;&Uuml;bernehmen&ldquo;
  (nicht scharf); danach Stellweg-Test, &bdquo;Scharf&ldquo;, &bdquo;Aus&ldquo; und &bdquo;Entfernen&ldquo; &ndash; alles in den Optionen der Integration, nur
  f&uuml;r Admins. Die &Auml;nderungen liegen als eigene Datei neben dem Standort (`anlage_app.json`); der Standort selbst bleibt unver&auml;ndert.
- Neu: der Stellweg-Test l&auml;uft in der App (kein eigener Rechner n&ouml;tig); der Bericht z&auml;hlt sofort.
- Neu: Haushaltsger&auml;t mit &bdquo;Start planen&ldquo; &ndash; Anmelden/Abmelden f&uuml;r alle Nutzer; nach dem Lauf meldet sich das Ger&auml;t selbst ab.
- Neu: je Ger&auml;t der Grund in Klartext, dazu Test, Anmeldung und Herkunft (Standort oder Oberfl&auml;che).
- Ziele des Standorts und Einstellungen sind in der Oberfl&auml;che &auml;nderbar; ein Wert, den die Pr&uuml;fung des Standorts nicht annimmt,
  wird nicht geschrieben.
- Ohne diese neuen Teile rechnet und stellt die App wie 0.17.0.

## 0.17.0

- Neu: Ger&auml;te-Selbsttest. Auf Auftrag schaltet der Ger&auml;te-Treiber ein Ger&auml;t &uuml;ber seinen normalen Weg f&uuml;r
  wenige Minuten ein (die W&auml;rmepumpe f&uuml;r einen ganzen Lauf bis zur Mindestlaufzeit) und stellt es danach von selbst zur&uuml;ck;
  der Schutz (Schalter, Mindestlauf, Pause) gilt dabei immer.
- Der Motor zeigt je Ger&auml;t die Formel der W&auml;rmepumpe und den Satz, der die Regel des Ger&auml;ts beschreibt.

## 0.16.3

- W&auml;rmepumpe: l&auml;uft sie, pr&uuml;ft die App jede Minute Steigung und Komfort und schreibt nur nach, was abweicht (h&ouml;chstens
  einmal je Minute); der Heartbeat alle 5 Minuten bleibt.
- Der Systemcheck meldet eine abgeschaltete Regel in Home Assistant nicht mehr, wenn das Ger&auml;t in der App scharf ist &ndash; dann
  pr&uuml;ft er den Kanal der App.
- Der Kanal eines Ger&auml;ts beh&auml;lt Formel, Folge und Meldung, wenn ein Lauf aus Zeitmangel &uuml;bersprungen wird.
- Die Grundlast nennt je Teil, was nicht in ihr steckt (W&auml;rmepumpe, Heizstab, Auto).

## 0.16.2

- Korrektur: die Regel der W&auml;rmepumpe fehlte im Paket 0.16.0/0.16.1 &ndash; der Ger&auml;te-Treiber rechnete die W&auml;rmepumpe
  deshalb nie (sie blieb sicher bei Home Assistant). Steht die alte Regel an, nennt der Status jetzt einen Fehler der Rechnung statt
  &bdquo;w&uuml;rde nichts&ldquo;.

## 0.16.1

- Korrektur: die Startpr&uuml;fung erkennt ein Ger&auml;t mit Schrittfolge (die W&auml;rmepumpe) als Ger&auml;t der App; 0.16.0 verweigerte
  deshalb den Standort mit der W&auml;rmepumpe.

## 0.16.0

- Neu: die W&auml;rmepumpe als Ger&auml;t. Start, Stopp und die Pr&uuml;fung alle 5 Minuten (bisher die Automationen &bdquo;WP Manager&ldquo; in Home
  Assistant) rechnet der Ger&auml;te-Treiber der App; die Schrittfolge am W&auml;rmepumpen-Manager (SG-Ready, Heizkurve, Warmwasser) l&auml;uft
  w&ouml;rtlich wie bisher. Gestellt wird erst nach bestandenem Stellweg-Test und wenn die alten Automationen aus sind.
- Das Schreibtor l&auml;sst f&uuml;r ein Ger&auml;t mit Schrittfolge genau deren Werte durch (nie einen anderen); der Motor zeigt die laufende
  Folge und die letzte Meldung je Ger&auml;t, der W&auml;chter meldet sie und vergleicht die Formel mit den alten Vorlagen.

## 0.15.1

- Behoben: der Ger&auml;te-Treiber lehnte die Absicht des Planers ab, weil sie den Rang des Ger&auml;ts mitnennt (&bdquo;Zusatz rang kann der
  Treiber nicht&ldquo;). Der Rang ist jetzt reine Auskunft; L&uuml;fter, Bad-Heizk&ouml;rper und Heizkurve k&ouml;nnen in der App gestellt werden.
- Scheitert ein Lauf des Planers, steht das Ende seines Protokolls (h&ouml;chstens 12 Zeilen, ohne Zeilen mit Zugangsdaten) im Log der App.

## 0.15.0

- Neu: die App f&uuml;hrt den Ger&auml;te-Treiber (Bad-Heizk&ouml;rper, L&uuml;fter, Heizkurve &hellip; &ndash; jedes Ger&auml;t, das der Standort mit
  Steller `ha_profil` beschreibt). Er l&auml;uft jede Minute, nur mit dem Namen `geraete` in `schreiber.json`, nur ohne eigenen Rechner. Ein
  Ger&auml;t stellt er erst nach einem bestandenen Stellweg-Test, wenn du es in der Seite &bdquo;nach Plan&ldquo; schaltest und seine alte Regel in
  Home Assistant aus ist; sonst rechnet er nur mit und meldet, was er t&auml;te. Das Schreibtor l&auml;sst nur die Schalter und Zahlen der
  Ger&auml;te durch (Zahl nur im Bereich des Ger&auml;ts).
- Der Motor zeigt je Ger&auml;t ein Wort (l&auml;uft &middot; wartet auf Sonne &middot; gesperrt &middot; aus &middot; Fehler) mit Grund und Alter; der
  W&auml;chter meldet, wenn der Treiber nicht l&auml;uft, einen Fehler meldet oder App und alte Regel l&auml;nger als 15 Minuten uneinig sind.
- Darf die App ein Ger&auml;t nicht mehr stellen (Test &auml;lter als 30 Tage, `geraete` aus, &hellip;), stellt sie ihre eigenen Werte einmal
  zur&uuml;ck (Schalter aus, Zahl auf die Basis) &ndash; das Schreibtor l&auml;sst ohne Freigabe nur diesen R&uuml;ckzug durch. Der W&auml;chter meldet
  &bdquo;Niemand stellt &hellip;&ldquo;, wenn alte Regel und App ein Ger&auml;t l&auml;nger als 30 Minuten beide nicht stellen.

## 0.14.0

- Vorbereitet: Selbsttest f&uuml;r einen Hausakku, den evcc stellt (Fassung von evcc, steuerbare Batterie-Modi und gebrauchte Felder gegen
  gepr&uuml;fte St&auml;nde 0.319.0 und 0.320.0 bzw. den Stand nach dem letzten bestandenen Stellweg-Test; Unbekanntes: Stellweg auf
  &bdquo;nur Empfehlung&ldquo;). Er wirkt, sobald der Ger&auml;te-Selbsttest in der App freigegeben ist &ndash; dazu fehlt noch der Weg zur&uuml;ck nach
  einem Abschalten (Stellweg-Test in der App). In dieser Fassung bleibt er aus, wie in 0.13.0.
- Die Einrichtung kennt einen Stellweg f&uuml;r ein einzelnes Ger&auml;t (Schalter, Zahl oder Auswahl). Sie bietet ihn nur f&uuml;r
  Entities an, die kein anderer Stellweg stellt; er bleibt &bdquo;nicht scharf&ldquo;, bis ein Stellweg-Test besteht. In dieser Fassung
  stellt er noch nichts (kein Takt) &ndash; Grundlage f&uuml;r fremde Standorte.

## 0.13.0

- Neu: der Code des Planers liegt in der App selbst (Ordner `kette` im Paket). **Ohne** `stuetze_von` rechnet der Planer am eigenen
  Standort mit diesem Code &ndash; Lesetor, Planer, Lerner, Hilfsprogramme, W&auml;chter und Steller laufen wie mit dem Rechner, ohne ihn.
  Mit `stuetze_von` verh&auml;lt sich die App wie 0.12.0 (der Code kommt vom eigenen Rechner). Am Pr&uuml;fstandort rechnet der Planer nie.
- Ohne Rechner kommen aus dem Konfigurationsordner der App: `eta.json` (Adresse des Holzkessels f&uuml;r den W&auml;rmeplan),
  `verbraucher_profile.json` (gemessene Ger&auml;te-Profile) und `marken.json` (die Freigabe der Abgabeleistung des Zusatzakkus).
  `eta.json` gilt auch mit `stuetze_von`.
- Neu: `startwerte.json` im Konfigurationsordner (mit und ohne `stuetze_von`) tr&auml;gt die Startwerte des Haushalts (typische Abst&auml;nde
  und Zeiten der Ger&auml;te, erste Sauna- und Urlaubsdaten). Ohne Datei lernt der Haushalt von null; die Auskunft der App nennt es.
- Ohne Rechner gibt es keine erste &Uuml;bernahme der Gruppen-Zust&auml;nde vom Rechner; eine schon erledigte gilt weiter.

## 0.12.0

- Neu, nur mit `stuetze_von` (eigener Rechner): der **W&auml;chter** des Motors (Systemcheck) kann aus der App melden &ndash; der Name
  `waechter` in `schreiber.json`. Die App meldet erst, wenn der eigene Rechner den W&auml;chter nicht mehr startet; der Sensor geht &uuml;ber den
  Schreibweg der App. Sonst rechnet der W&auml;chter in der App weiter nur mit.
- Der W&auml;chter der App schreibt nur mit der Freigabe der App und nur &uuml;ber deren Schreibweg; beim Stoppen der App ist diese
  Freigabe zuerst weg (eine &auml;ltere App-Fassung nach einem R&uuml;ckweg ehrt sie nie).
- Ohne den neuen Namen in `schreiber.json` verh&auml;lt sich die App wie 0.11.0.

## 0.11.0

- Neu, nur mit `stuetze_von` (eigener Rechner): der **Planer** und die **Lerner** k&ouml;nnen aus der App melden &ndash; die Namen `verteiler`
  und `modell` in `schreiber.json`. Die App meldet erst, wenn der eigene Rechner diese Programme nicht mehr startet; die 48-Stunden-Reihe,
  der W&auml;rmeplan und die Grundlast gehen &uuml;ber den Broker der Mosquitto-App, Plan, Absicht und Modell &uuml;ber den Schreibweg der App.
- Die App f&uuml;hrt dann auch den **Ereignis-Lauf** des Planers (neuer Plan, wenn Last oder W&auml;rmepumpe vom Plan abweichen) und holt Plan
  und Modell nach einem Neustart von Home Assistant nach.
- Der Motor der App liefert Plan und Lernzustand aus dem Ordner des Planers (f&uuml;r die Anzeige in Home Assistant).
- &bdquo;W&auml;rmepumpe anhalten&ldquo; am Motor der App gilt auch f&uuml;r den Planer der App (wie das Anhalten am eigenen Rechner).
- In der Minute der Lerner enden die Hilfsprogramme zwei Sekunden fr&uuml;her.
- Ohne die neuen Namen in `schreiber.json` verh&auml;lt sich die App wie 0.10.0.

## 0.10.0

- Neu, nur mit `stuetze_von` (eigener Rechner): die **Hilfsprogramme**, die heute der Rechner startet &ndash; K&auml;lte-Vorschau, Tibber-Preise,
  Poll-W&auml;chter, Deckel-Zeuge, WP-L&auml;ufe, Zeitstrahl &ndash; k&ouml;nnen aus der App nach Home Assistant schreiben. Je Programm schaltet
  `schreiber.json` im Konfigurationsordner es ein (Vorgabe: nichts an); es l&auml;uft nur, wenn der eigene Rechner es nicht mehr startet, und
  nur mit begrenzter Zeit nach den Stellern. Die Tibber-Preise brauchen `tibber.json` (Rechte 0600). Stand in der Auskunft `schreiber`.
- Ohne `schreiber.json`, ohne `stuetze_von` und am Pr&uuml;fstandort verh&auml;lt sich die App wie 0.9.0.

## 0.9.0

- Neu, nur mit `stuetze_von` (eigener Rechner): die **Lerner** der Steuerung &ndash; Modell, Lernen, Grundlast &ndash; rechnen in der App
  **im Schatten** mit. Sie stellen und ver&ouml;ffentlichen nichts; ihr Ergebnis liegt in einem eigenen Ordner der App und ist &uuml;ber die
  Auskunft lesbar (`kern_status`, `kern_parameter`, `kern_lernen`, `kern_grundlast`). Der Planer der App rechnet weiter mit den Werten des Rechners.
  Die Lerner laufen nach den Stellern und mit begrenzter Zeit. Dauert ein Tageslauf l&auml;nger als eine Minute, setzen die Minutenl&auml;ufe
  (Zusatzakku, Wecker, Probe der Anmeldung) so lange aus &ndash; h&ouml;chstens drei Minuten, zweimal am Tag; die Takte alle 5 und 15 Minuten
  fallen dadurch nicht aus.
- Die Lerner lesen den Mitschnitt der App. Damit sie nicht bei null anfangen, liest die App **einmal** ein Paket des eigenen Rechners aus
  ihrem Konfigurationsordner (`kern_paket.tar`: dessen Mitschnitt der letzten Wochen und der Stand der Lerner). Der Mitschnitt der App
  selbst wird dabei nicht ver&auml;ndert.
- Neu: **Zur&uuml;cksetzen** einmaliger &Uuml;bernahmen &uuml;ber eine Datei `ruecksetzen.json` im Konfigurationsordner (siehe Dokumentation) &ndash;
  f&uuml;r das Paket der Lerner und f&uuml;r die &Uuml;bernahme der Zust&auml;nde von Hausakku und Ladeziel.
- Die Auskunft nennt jetzt: ob die Anmeldung am Wechselrichter gelingt (lesende Probe alle 15 Minuten), welcher Lauf f&uuml;r Hausakku
  und Ladeziel gerade l&auml;uft, und ob das Laden aus dem Netz freigegeben ist.
- Laden des Hausakkus aus dem Netz gibt die App nur noch frei, wenn der Standort es erkl&auml;rt (`"bausteine": {"netzladen": true}`).
- Ohne `stuetze_von` und am Pr&uuml;fstandort verh&auml;lt sich die App wie 0.8.1.

## 0.8.1

- Die Auskunft der App (Port 8772, nur lesen: Plan, Stand je Stellweg, Zustand des Lesetors) kann ins Heimnetz freigegeben werden
  &ndash; Einstellungen der App, Abschnitt Netzwerk. Vorgabe: aus (nur im internen Netz von Home Assistant). Einschalten nur, wenn ein
  eigener Rechner der Steuerung sie lesen muss. Sonst wie 0.8.0.

## 0.8.0

- Neu: **Hausakku und Ladeziel** (am Wechselrichter) kann die App selbst stellen &ndash; nur wenn sie hier eingerichtet sind (nicht mehr
  &bdquo;nicht scharf&ldquo;, Steller &bdquo;eigen&ldquo;), der Motor der App seinen Schl&uuml;ssel hat, die Seite sie &bdquo;nach Plan&ldquo; l&auml;sst
  und &ndash; mit `stuetze_von` &ndash; der eigene Rechner keinen von beiden stellt (kein Marker, kein Stellweg-Test, keiner seiner Takte
  startet ein Skript dieser Gruppe). Das wird vor jedem Lauf frisch gepr&uuml;ft; fehlt etwas, stellt die App nichts.
- Den Wechselrichter erreicht nur das Schreibtor: es allein kennt dessen Passwort (aus `gen24.json` im Konfigurationsordner, Rechte 0600,
  &uuml;ber eine Pipe) und l&auml;sst nur die Felder und Zeitfenster durch, die die Werkzeuge schreiben. Ohne `gen24.json` ist die Gruppe nicht stellbar.
- Beim ersten scharfen Lauf &uuml;bernimmt die App einmal die Zust&auml;nde dieser Gruppe vom eigenen Rechner (Sicherung des Ger&auml;testands,
  Politik, letzte Schritte); ohne die Sicherung stellt sie den Hausakku nie.
- Das Abbild bringt `flock` mit (das Ladeziel braucht `flock -w`).
- Ohne Einrichtung verh&auml;lt sich die App wie 0.7.2.

## 0.7.2

- Der Schl&uuml;ssel des Motors der App geht nicht mehr mit in die Sicherung der App &ndash; die App legt ihn bei jedem Start aus ihrem
  Konfigurationsordner neu an (wie 0.7.1). Sonst wie 0.7.1.

## 0.7.1

- Der Schl&uuml;ssel des Motors der App kommt aus dem Konfigurationsordner der App (`.motor_schluessel`, dorthin legt ihn das Werkzeug des
  eigenen Rechners) &ndash; die App gibt ihn ihrem Motor nur, wenn der Zusatzakku in ihr eingerichtet ist, sonst nicht. Ohne Einrichtung wie 0.7.0.

## 0.7.0

- Neu: den Zusatzakku kann die App selbst stellen &ndash; nur wenn er hier eingerichtet ist (Einrichtung: nicht mehr &bdquo;nicht scharf&ldquo;,
  Steller &bdquo;eigen&ldquo;), der Motor der App seinen Schl&uuml;ssel hat (damit &bdquo;Akku-Steuerung anhalten&ldquo; auf der Seite wirkt), die
  Seite ihn &bdquo;nach Plan&ldquo; l&auml;sst und &ndash; mit `stuetze_von` &ndash; der eigene Rechner sagt, dass er ihn nicht stellt. Das wird vor
  jedem Lauf frisch gepr&uuml;ft; fehlt etwas, stellt die App nichts. Geschrieben wird nur &uuml;ber das Schreibtor (eigener Prozess, nur die
  Stellglieder des Zusatzakkus). Den Zustand meldet der Manager &uuml;ber den Broker der Mosquitto-App (`services: mqtt`).
- Optionen unver&auml;ndert. Ohne Einrichtung verh&auml;lt sich die App wie 0.6.0.

## 0.6.0

- Liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Neu: der Planer-Code l&auml;uft unter einem
  eigenen Nutzer ohne Rechte (`kette`) &ndash; er kann den Zugang der App nicht lesen (Probe bei jedem Start des Lesetors; scheitert sie,
  rechnet der Schatten nicht) und schreibt nur in seinen eigenen Ordner. Das Lesetor bekommt den Zugang &uuml;ber eine Pipe.
- Den Konfigurationsordner von Home Assistant sieht die App nicht mehr (er war nur f&uuml;r eine Messung von Stufe 1 gemappt).
- Neu: evcc &uuml;ber das Lesetor (nur lesend), wenn `evcc.json` im Konfigurationsordner der App liegt; sonst wie 0.5.0 mit Grund im Status.
- Optionen unver&auml;ndert.

## 0.5.0

- Liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Neu im Schatten: auch die 48-Stunden-Reihe
  (PV, Hausverbrauch, Preise je Stunde) und der W&auml;rmeplan werden in der App gerechnet, in derselben Reihenfolge wie auf dem
  eigenen Rechner (48-h-Reihe, W&auml;rmeplan, Plan, Anzeige) &ndash; der Planer der App rechnet dann mit diesen eigenen Ergebnissen. Sie
  gehen nur in die Ablage des Lesetors, nie an Home Assistant. Weiter vom eigenen Rechner kommen: der Code, Prognosemodell und Lerner,
  Strompreise, Grundlast, K&auml;lte-Vorschau und die Ger&auml;te-Angaben.
- Liefert der eigene Rechner die zwei neuen Teile noch nicht, rechnet die App wie 0.4.0 und sagt es im Status. Ein Teil, der
  scheitert oder zu lange braucht, h&auml;lt die n&auml;chsten nicht auf (der Plan rechnet dann mit dem letzten Stand).
- Optionen unver&auml;ndert.

## 0.4.0

- Liest und zeichnet auf, der Planer rechnet im Schatten mit, die App stellt nichts. Neue Option `stuetze_von` (Standard leer = aus):
  am eigenen Standort rechnet der Planer im Schatten mit &ndash; Code und Eingangsdateien vom Motor des eigenen Rechners (nur lesend, jede Datei mit Pr&uuml;fsumme gepr&uuml;ft), Home
  Assistant nur &uuml;ber das Lesetor (Schreibversuche werden abgelegt, nie weitergegeben). Am Pr&uuml;fstandort nie. Der Code kommt vom
  eigenen Rechner und l&auml;uft mit den Rechten der App (Grenzen: Dokumentation); Adresse vor jedem Abgleich gepr&uuml;ft, keine Umleitung.
- Eine ung&uuml;ltige Angabe in `stuetze_von` schaltet nur den Schatten ab (Grund im Protokoll); die App l&auml;uft wie 0.3.0.
- `requests` fest gepinnt; das Lesetor kommt mit der App.

## 0.3.0

- Liest und zeichnet auf, stellt nichts. Neben dem Pr&uuml;fstandort aus Attrappen startet die App mit einem eigenen Standort
  aus ihrem Konfigurationsordner (`anlage.json`) &ndash; nur im Leselauf, ohne Ger&auml;teadresse, ohne Ger&auml;te-Selbsttest, jeder
  Stellweg &bdquo;nicht scharf&ldquo;, ohne Schl&uuml;ssel des Schreibwegs.
- Option `discovery` (Standard an): aus = die App meldet sich nicht bei der Integration.
- Der W&auml;chter des Motors l&auml;uft lesend mit (Minuten 1-59/5), wenn der Standort seine Tabelle `waechter_namen.json`
  mitbringt.

## 0.2.0

- Der heutige Motor (Leselauf, Plan-Anzeige, Schutz mit &bdquo;nicht scharf&ldquo; je Stellweg) &ndash; dieselben Dateien wie in
  der Referenzanlage.
- Was es in der App nicht gibt (Zeitplan des Rechners, Systemprotokoll, Ger&auml;te-Selbsttest), meldet der Motor als
  &bdquo;nicht da&ldquo; statt als Fehler.
- Der Katalog kommt mit der App und wird bei jedem Start aktuell gehalten; mit dem Schalter &bdquo;pruefstandort&ldquo; auch der
  Pr&uuml;fstandort.
- Der Zugang zu Home Assistant ist nicht mehr Teil der Sicherung der App.

## 0.1.0

- Stufe 1: der Motor im Leselauf als App, Discovery an die Integration, Start nur mit einem Pr&uuml;fstandort aus Attrappen.
