# DEWO Energiesteuerung &ndash; Anleitung

Daniels Energie- und W&auml;rme-Optimierer f&uuml;r Home Assistant. Diese Anleitung gilt f&uuml;r die Fassung 0.13.0
(App) mit der Integration aus demselben Repository.

## Installation

Voraussetzung: Home Assistant OS mit Home Assistant 2026.11 oder neuer, ein Ger&auml;t mit 64-Bit-ARM oder x86-64.

1. **Repository eintragen:** Einstellungen &rarr; Apps &rarr; App-Store &rarr; Men&uuml; (drei Punkte) &rarr; Repositories &rarr;
   `https://github.com/danielaussieb/dewo` eintragen und hinzuf&uuml;gen.
2. **App installieren:** im App-Store &bdquo;DEWO Energiesteuerung&ldquo; &ouml;ffnen und installieren. Das Ger&auml;t baut die App
   dabei selbst; das dauert je nach Ger&auml;t eine halbe bis einige Minuten.
3. **Integration installieren:** den Ordner `custom_components/energiesteuerung` aus dem Repository nach
   `/config/custom_components/` kopieren &ndash; oder in HACS das Repository mit derselben Adresse als &bdquo;Integration&ldquo;
   eintragen und installieren. Danach Home Assistant neu starten.
4. **App starten:** in den Einstellungen der App entweder den Schalter &bdquo;pruefstandort&ldquo; einschalten (Attrappen zum
   Ausprobieren) oder deinen Standort als `anlage.json` in den Konfigurationsordner der App legen (siehe unten), dann starten.
5. **Best&auml;tigen:** Home Assistant meldet unter Einstellungen &rarr; Ger&auml;te &amp; Dienste &bdquo;Energiesteuerung
   gefunden&ldquo;. Best&auml;tigen &ndash; danach steht die Seite &bdquo;Strom + W&auml;rme&ldquo; in der Seitenleiste.

## Was diese Fassung tut und was nicht

- Die App **liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt**: der Motor l&auml;uft als **Leselauf**, er schreibt an kein Ger&auml;t und
  nicht an Home Assistant. &bdquo;Scharf&ldquo; ist immer aus.
- **Der Schatten** (Option `stuetze_von`; leer hei&szlig;t seit App 0.13.0 &bdquo;Planer mit dem Code aus der App&ldquo;, ganz aus nur am Pr&uuml;fstandort): wer die Steuerung schon auf einem eigenen Rechner im Heimnetz betreibt,
  kann den Planer in der App mitrechnen lassen. Die App holt dann den Planer-Code und seine Eingangsdateien vom Motor dieses Rechners
  (nur lesend, nur im Heimnetz), rechnet alle 15 Minuten denselben Plan noch einmal und legt ihn in ihren eigenen Daten ab &ndash; zum
  Vergleich mit dem Plan des Rechners. Seit App 0.5.0 rechnet sie dabei auch die 48-Stunden-Reihe (PV, Hausverbrauch, Preise je
  Stunde) und den W&auml;rmeplan selbst; Prognosemodell und Lerner, Strompreise, Grundlast, K&auml;lte-Vorschau und Ger&auml;te-Angaben
  kommen weiter vom Rechner (die App liest sie aus Home Assistant). Liefert der Rechner die zwei neuen Teile noch nicht, rechnet die
  App wie 0.4.0 und sagt es im Status. Der Planer erreicht Home Assistant nur &uuml;ber ein **Lesetor**: lesen ja, jeder Schreibversuch
  wird abgelegt statt weitergegeben; der Zugang der App wird ihm auf keinem &uuml;blichen Weg gegeben. Der Schatten schreibt nichts an
  Home Assistant und stellt kein Ger&auml;t. Am Pr&uuml;fstandort l&auml;uft er nie.
  Seit 0.6.0 l&auml;uft der Planer-Code unter einem **eigenen Nutzer ohne Rechte** (`kette`): er kann den Zugang der App nicht lesen
  (die App pr&uuml;ft das bei jedem Start des Lesetors selbst &ndash; gelingt die Probe nicht, rechnet der Schatten nicht) und schreibt
  nur in seinen eigenen Ordner; das Lesetor bekommt den Zugang &uuml;ber eine Pipe, nicht &uuml;ber die Umgebung.
  Die Grenze dieser Zusage: der Planer-Code kommt von deinem eigenen Rechner und kann ins Heimnetz verbinden. Darum `stuetze_von` nur auf den eigenen Rechner im eigenen Netz zeigen lassen.
  Seit App 0.13.0 liegt der Planer-Code in der App selbst: ohne `stuetze_von` rechnet der Planer am eigenen Standort mit ihm, ganz ohne
  Rechner; was sonst vom Rechner k&auml;me (`eta.json`, `startwerte.json`, `verbraucher_profile.json`, `marken.json`), liegt dann im Konfigurationsordner der App
  (Einzelheiten in der Anleitung der App).
  Seit App 0.6.0 liest der Planer auch **evcc** &uuml;ber das Lesetor (nur lesend), wenn im Konfigurationsordner der App eine
  Datei `evcc.json` (Rechte 0600) mit `{"url": "http://<evcc>:7070"}` liegt; ohne sie l&auml;uft alles andere, der Status nennt den Grund.
- Standort: entweder der **Pr&uuml;fstandort aus Attrappen** (Schalter &bdquo;pruefstandort&ldquo;) oder **dein eigener Standort**
  als Datei `anlage.json` im Konfigurationsordner der App (unter Home Assistant OS `/addon_configs/<Kennung der App>/`). Ein
  eigener Standort startet nur im Leselauf, ohne Ger&auml;teadresse (der Eintrag `adressen` leer, keine IP und keine URL in der
  Datei) und ohne Ger&auml;te-Selbsttest &ndash; der Motor fragt dann kein Ger&auml;t direkt, nur Home Assistant.
- Die App verweigert den Start (Protokoll &bdquo;VERWEIGERT&ldquo;), wenn das nicht gilt, wenn ein Stellweg nicht als &bdquo;nicht
  scharf&ldquo; eingetragen ist, oder wenn eine Freigabe-Markierung, ein Stellweg-Test oder ein Schl&uuml;ssel des Schreibwegs in den
  Daten der App liegt.
- Was es in der App nicht gibt (Zeitplan des Rechners, Systemprotokoll, Ger&auml;te-Selbsttest), meldet der Motor als
  &bdquo;nicht da&ldquo; &ndash; nicht als Fehler.

## Update

- **Kein Auto-Update.** Schalte das automatische Aktualisieren der App nicht ein. Ein Update ist immer ein bewusster Schritt.
- **Vor jedem Update ein Teil-Backup der App** anlegen (Einstellungen &rarr; System &rarr; Sicherungen &rarr; Sicherung
  erstellen &rarr; Teilsicherung &rarr; nur &bdquo;DEWO Energiesteuerung&ldquo;). Home Assistant bietet das beim Update
  auch selbst an &ndash; Haken setzen.
- App und Integration geh&ouml;ren zusammen: aktualisiere beide auf denselben Stand dieses Repositorys und starte Home
  Assistant danach neu.

## R&uuml;ckweg

Die Daten der App wandern mit jeder Fassung **vorw&auml;rts**: eine neue Fassung kann sie umstellen, eine alte versteht
sie dann nicht mehr. Der einzige R&uuml;ckweg auf eine fr&uuml;here Fassung ist deshalb das **Teil-Backup vor dem
Update**: Einstellungen &rarr; System &rarr; Sicherungen &rarr; die Sicherung w&auml;hlen &rarr; wiederherstellen. Das stellt
App-Fassung und Daten gemeinsam zur&uuml;ck. Die Integration danach auf den passenden Stand zur&uuml;ckkopieren und
Home Assistant neu starten.

## Hilfe holen

- L&auml;uft etwas nicht wie erwartet: Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr; &bdquo;DEWO Energiesteuerung&ldquo; &rarr;
  das Men&uuml; am Eintrag (drei Punkte) &rarr; **Diagnose herunterladen**. Die Datei enth&auml;lt die Fassungen, den Zustand von
  Motor und Integration und je Rolle nur &bdquo;liefert&ldquo;, &bdquo;tot&ldquo; oder &bdquo;fehlt&ldquo; &ndash; keine Ger&auml;tenamen, keine
  Adressen, keine Messwerte deines Haushalts.
- Diese Datei mit einer kurzen Beschreibung (was du erwartet hast, was passiert ist, ungef&auml;hre Uhrzeit) als Issue in diesem
  Repository einstellen oder dem schicken, der dir die Energiesteuerung eingerichtet hat.
- Zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; im Block &bdquo;Steuerung&ldquo; eine rote oder orange Zeile, ihren Text mitschicken.

## Datenschutz: welche Daten wo bleiben

- **Alles bleibt in deinem Home Assistant.** Die App speichert in ihrem eigenen Datenordner: den Standort (welche
  Ger&auml;te zu welcher Rolle geh&ouml;ren), ihre Einstellungen, ihr Laufprotokoll und den Mitschnitt der Messwerte
  (h&ouml;chstens 300 MB, &auml;lteres wird gel&ouml;scht). Dieser Ordner kommt mit in die Sicherung der App.
- Der Zugang der App zu Home Assistant wird bei jedem Start neu geschrieben, ist nur f&uuml;r die App lesbar und
  **nicht** Teil der Sicherung.
- Der Motor antwortet nur im eigenen Netz und nur auf lesende Anfragen; die Integration fragt ihn dort.
- **Nichts geht ins Internet** au&szlig;er dem, was du selbst einrichtest (zum Beispiel eine Wetter- oder
  Preis-Integration in Home Assistant). Die App selbst ruft keinen Dienst im Internet auf; nur beim Bauen l&auml;dt das
  Ger&auml;t die Grundlage der App und eine Bibliothek aus den &uuml;blichen Quellen.

## Optionen der App

- `pruefstandort` (Standard: aus): die App nutzt ihren Pr&uuml;fstandort aus Attrappen. Aus: der Standort aus dem
  Konfigurationsordner der App.
- `discovery` (Standard: an): die App meldet sich bei der Integration (Home Assistant zeigt &bdquo;Energiesteuerung gefunden&ldquo;).
  Aus, wenn die Integration schon mit einem anderen Motor verbunden ist und so bleiben soll.
- `lan_probe` (frei lassen): `host:port` (mehrere mit Komma) f&uuml;r eine Messung beim Start &ndash; je Ziel ein
  Verbindungsaufbau ins Heimnetz, es wird nichts gesendet.
- `stuetze_von` (frei lassen = der Planer rechnet mit dem Code aus der App; ganz aus nur am Pr&uuml;fstandort): `<rechner>:8770` &ndash; Adresse und Port des Motors auf deinem eigenen Rechner im
  Heimnetz (eine private Adresse wie aus dem Router oder ein Name, ohne `http://` und ohne Pfad). Gilt nur am eigenen Standort. Eine
  andere Angabe nimmt die App nicht an: dann l&auml;uft sie ohne Schatten und nennt den Grund im Protokoll. Vor jedem Abgleich pr&uuml;ft
  die App die Adresse noch einmal (ein Name muss auf eine private Adresse im Heimnetz zeigen) und folgt keiner Umleitung.
  **Ausschalten:** das Feld leeren und die App neu starten &ndash; dann holt die App nichts mehr vom Rechner; ab App 0.13.0 rechnet der
  Planer mit dem Code aus der App weiter. Die zwei Ordner des Schattens in den Daten der App (`kette`, `lesetor`)
  bleiben liegen und kommen weiter mit in die Sicherung der App.

## Watchdog (Angebot, Standard aus)

Ein Watchdog ist vorbereitet, aber aus. Wer die App aus einer eigenen Kopie dieses Repositorys baut, kann ihn in der
Datei `config.yaml` der App einschalten (Zeile `watchdog: ...`); der Supervisor startet die App dann neu, wenn der Motor
nicht mehr antwortet.
