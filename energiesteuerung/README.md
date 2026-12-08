# DEWO Energiesteuerung (App f&uuml;r Home Assistant)

Der Motor der Energiesteuerung als App: ein Prozess, der liest, plant und &ndash; in einer sp&auml;teren Fassung, je Ger&auml;t
erst nach einem bestandenen Test &ndash; stellt. Diese Fassung liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt (seit 0.7.0; sonst stellt die App nichts): die App schreibt an kein Ger&auml;t und
nicht an Home Assistant. Der Schatten (Option `stuetze_von`, Standard aus) rechnet den Plan eines eigenen Rechners im Heimnetz zum Vergleich
noch einmal, nur lesend &ndash; seit 0.5.0 samt 48-Stunden-Reihe und W&auml;rmeplan, seit 0.6.0 unter einem eigenen Nutzer ohne Rechte.

Die App meldet sich bei der Integration &bdquo;Energiesteuerung&ldquo; aus demselben Repository (Option `discovery`, Standard an);
Home Assistant fragt einmal nach, danach zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; ihre Werte. Einzelheiten: Reiter Dokumentation.

Lizenz: MIT.
