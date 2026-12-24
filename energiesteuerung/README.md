# DEWO Energiesteuerung (App f&uuml;r Home Assistant)

Der Motor der DEWO Energiesteuerung als App: Er liest die Werte aus Home Assistant, rechnet daraus einen Plan f&uuml;r Strom und W&auml;rme und schaltet
deine Ger&auml;te danach. Geschaltet wird nur, was einen Schalt-Test bestanden hat und von dir eingeschaltet ist.

## Einrichten

**[Zur Einrichtung](/energiesteuerung-einrichtung)** &ndash; dein Haus richtest du in der Integration &bdquo;DEWO Energiesteuerung&ldquo; ein, nicht im Reiter
Konfiguration der App. Geht der Link ins Leere, fehlt die Integration noch: [hier hinzuf&uuml;gen](/config/integrations/integration/energiesteuerung). Ist sie noch gar nicht installiert, zeigt die App nach dem Start eine Benachrichtigung mit dem Weg dorthin.

Die App meldet sich bei der Integration &bdquo;DEWO Energiesteuerung&ldquo; aus demselben Repository (Option `discovery`, Standard an);
Home Assistant fragt einmal nach, danach zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; ihre Werte. Einzelheiten: Reiter Dokumentation.

F&uuml;r Fachleute: Mit einem eigenen Rechner der Steuerung im Heimnetz (Option `stuetze_von`, Standard leer) gilt: Die App liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt.

Lizenz: MIT.
