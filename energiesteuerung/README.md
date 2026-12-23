# DEWO Energiesteuerung (App f&uuml;r Home Assistant)

Der Motor der Energiesteuerung als App: Er liest die Werte aus Home Assistant, rechnet daraus einen Plan f&uuml;r Strom und W&auml;rme und schaltet
deine Ger&auml;te danach. Geschaltet wird nur, was einen Schalt-Test bestanden hat und von dir eingeschaltet ist.

Vor dem ersten Start im Reiter Konfiguration den Schalter `pruefstandort` einschalten und speichern. Ohne ihn geht die App sofort wieder aus, solange noch
kein Haus eingerichtet ist.

Die App meldet sich bei der Integration &bdquo;Energiesteuerung&ldquo; aus demselben Repository (Option `discovery`, Standard an);
Home Assistant fragt einmal nach, danach zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; ihre Werte. Einzelheiten: Reiter Dokumentation.

F&uuml;r Fachleute: Mit einem eigenen Rechner der Steuerung im Heimnetz (Option `stuetze_von`, Standard leer) gilt: Die App liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt.

Lizenz: MIT.
