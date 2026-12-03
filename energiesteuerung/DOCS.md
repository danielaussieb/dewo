# DEWO Energiesteuerung &ndash; App

## Was die App tut (Fassung 0.3.0)

- Die App **liest und zeichnet auf, stellt nichts**: sie startet den Motor im **Leselauf**; er schreibt an kein Ger&auml;t und
  nicht an Home Assistant; &bdquo;scharf&ldquo; ist immer aus. Einen Plan rechnet diese Fassung noch nicht.
- Meldet sich bei der Integration &bdquo;Energiesteuerung&ldquo; (Option `discovery`, Standard an). Home Assistant zeigt dann &bdquo;Energiesteuerung gefunden&ldquo;;
  nach der Best&auml;tigung legt die Integration ihren Eintrag mit der Adresse der App an. Ist die Integration schon
  eingerichtet, passiert nichts (nur ein Eintrag je Home Assistant).
- Was es in der App nicht gibt &ndash; den Zeitplan des Rechners, das Systemprotokoll, den Ger&auml;te-Selbsttest &ndash;
  meldet der Motor als &bdquo;nicht da&ldquo;, nicht als Fehler.

## Optionen

- `pruefstandort` (Standard: aus): die App nutzt ihren Pr&uuml;fstandort aus Attrappen und h&auml;lt ihn bei jedem Start
  aktuell. Aus: der eigene Standort aus dem Konfigurationsordner der App (`anlage.json`, dazu optional `waechter_namen.json`, die
  Tabelle des W&auml;chters); die App kopiert beide bei jedem Start in ihre Daten.
- `discovery` (Standard: an): aus = die App meldet sich nicht bei der Integration; in Home Assistant &auml;ndert sich nichts.
- `lan_probe` (frei lassen): `host:port` (mehrere mit Komma) f&uuml;r eine Messung beim Start &ndash; je Ziel ein
  Verbindungsaufbau ins Heimnetz, es wird nichts gesendet. Ergebnis im Protokoll.

## Startpr&uuml;fung

Vor dem Start pr&uuml;ft die App den Standort. Sie verweigert den Start (Protokoll &bdquo;VERWEIGERT&ldquo;, die App endet mit
Fehler), wenn ein Stellweg nicht als &bdquo;nicht scharf&ldquo; eingetragen ist (mit Grund), oder in den Daten der App eine
Freigabe-Markierung, ein Stellweg-Test oder ein Schl&uuml;ssel des Schreibwegs liegt. Dazu je Art des Standorts:

- Pr&uuml;fstandort aus Attrappen: jede Entity eine Attrappe, jede Adresse eine Beispieladresse.
- Eigener Standort: nur im Leselauf (`betrieb` leselauf, `selbsttest_geraete` false in den Einstellungen des Motors), keine
  Ger&auml;teadresse (`adressen` leer, keine IP und keine URL in `anlage.json`), Mitschnitt h&ouml;chstens 300 MB. Der Motor fragt
  dann kein Ger&auml;t direkt, nur Home Assistant &ndash; und nur lesend.

## Daten

- Der Datenordner der App ist die Wahrheit und kommt mit in die Sicherung der App: Standort, Einstellungen des Motors,
  Laufprotokoll, Mitschnitt der Messwerte (h&ouml;chstens 300 MB, h&ouml;chstens 60 Tage; &auml;ltere Tage gehen zuerst).
- Der Konfigurationsordner der App (`/addon_configs/<Kennung der App>/`) h&auml;lt den eigenen Standort; die App liest ihn nur.
- Der Katalog (welche Ger&auml;te und Rollen es gibt) geh&ouml;rt zur App und wird bei jedem Start aktuell gehalten.
- Der Zugang zu Home Assistant (&uuml;ber den Supervisor) wird bei jedem Start neu geschrieben, ist nur f&uuml;r die App
  lesbar und nicht Teil der Sicherung.
- Den Konfigurationsordner von Home Assistant sieht die App nur lesend; sie schreibt dort nichts.
- Der Motor antwortet nur im internen Netz und nur auf lesende Anfragen; die Integration fragt ihn dort.

## Update und R&uuml;ckweg

Kein Auto-Update. Vor jedem Update ein Teil-Backup der App; es ist der einzige R&uuml;ckweg, weil die Daten mit jeder
Fassung vorw&auml;rts wandern. Einzelheiten in der Anleitung des Repositorys.

## Stoppen

Beim Stoppen bekommt der Motor das Signal und beendet sich sauber (h&ouml;chstens 50 Sekunden; die App hat 60 Sekunden).
