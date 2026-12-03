# DEWO Energiesteuerung &ndash; App

## Was die App tut (Fassung 0.2.0)

- Startet den Motor im **Leselauf**: er liest, zeigt den Plan und schreibt an kein Ger&auml;t; &bdquo;scharf&ldquo; ist immer aus.
- Meldet sich bei der Integration &bdquo;Energiesteuerung&ldquo;. Home Assistant zeigt dann &bdquo;Energiesteuerung gefunden&ldquo;;
  nach der Best&auml;tigung legt die Integration ihren Eintrag mit der Adresse der App an. Ist die Integration schon
  eingerichtet, passiert nichts (nur ein Eintrag je Home Assistant).
- Was es in der App nicht gibt &ndash; den Zeitplan des Rechners, das Systemprotokoll, den Ger&auml;te-Selbsttest &ndash;
  meldet der Motor als &bdquo;nicht da&ldquo;, nicht als Fehler.

## Optionen

- `pruefstandort` (Standard: aus): die App nutzt ihren Pr&uuml;fstandort aus Attrappen und h&auml;lt ihn bei jedem Start
  aktuell. In dieser Fassung startet der Motor nur mit einem solchen Standort.
- `lan_probe` (frei lassen): `host:port` (mehrere mit Komma) f&uuml;r eine Messung beim Start &ndash; je Ziel ein
  Verbindungsaufbau ins Heimnetz, es wird nichts gesendet. Ergebnis im Protokoll.

## Startpr&uuml;fung

Vor dem Start pr&uuml;ft die App den Standort. Sie verweigert den Start (Protokoll &bdquo;VERWEIGERT&ldquo;, die App endet mit
Fehler), wenn der Standort kein Pr&uuml;fstandort aus Attrappen ist, eine Adresse keine Beispieladresse ist, ein Stellweg
nicht als &bdquo;nicht scharf&ldquo; eingetragen ist (mit Grund), oder in den Daten der App eine Freigabe-Markierung oder ein
Stellweg-Test liegt.

## Daten

- Der Datenordner der App ist die Wahrheit und kommt mit in die Sicherung der App: Standort, Einstellungen des Motors,
  Laufprotokoll, Mitschnitt der Messwerte (h&ouml;chstens 300 MB).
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
