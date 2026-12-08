# DEWO Energiesteuerung

Daniels Energie- und W&auml;rme-Optimierer f&uuml;r Home Assistant: Strom vom Dach, Akkus, Netz, W&auml;rmepumpe, Heizstab,
Puffer und Holz in einem Bild &ndash; und ein Plan, der den eigenen Strom m&ouml;glichst sinnvoll in W&auml;rme bringt,
ohne Netzstrom f&uuml;r die W&auml;rmepumpe.

Das Repository enth&auml;lt zwei Teile, die zusammengeh&ouml;ren:

- **die App** (Ordner `energiesteuerung`): der Motor. Er liest die Werte aus Home Assistant, plant und meldet sich bei
  der Integration. Er l&auml;uft als App unter Home Assistant OS.
- **die Integration** (Ordner `custom_components/energiesteuerung`): das Gesicht in Home Assistant &ndash; die Seite
  &bdquo;Strom + W&auml;rme&ldquo; in der Seitenleiste, die Einrichtung und die Anzeigen.

## Was die fertige Steuerung verspricht

- **Installieren, sehen und Plan sofort:** nach der Einrichtung zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; deine Anlage
  und den Plan.
- **Stellen je Ger&auml;t erst nach einem Test:** kein Ger&auml;t wird gestellt, bevor sein Stellweg einen Test bestanden hat
  und du ihn ausdr&uuml;cklich freigibst.
- **Die ersten Wochen lernt es:** wie dein Haus W&auml;rme braucht und wie viel Strom das Dach bringt, lernt die
  Steuerung aus deinen eigenen Werten. Am Anfang sind Plan und Prognose deshalb grob.

**Stand dieser Fassung (0.8.1): die App liest und zeichnet auf, der Planer rechnet im Schatten mit; Zusatzakku, Hausakku und Ladeziel stellt sie nur, wenn sie hier eingerichtet sind und der eigene Rechner sie nicht stellt.** Sie startet mit einem Pr&uuml;fstandort
aus Attrappen oder mit deinem eigenen Standort &ndash; den nur im Leselauf: ohne Ger&auml;teadresse, ohne Ger&auml;te-Selbsttest,
jeder Stellweg &bdquo;nicht scharf&ldquo;. Sie liest die Werte aus Home Assistant, zeichnet sie auf und zeigt ihren Zustand. Neu ist der
**Schatten**: wer die Steuerung schon auf einem eigenen Rechner betreibt, kann den Planer in der App mitrechnen lassen (Option
`stuetze_von`) &ndash; er rechnet denselben Plan noch einmal zum Vergleich, seit 0.5.0 samt 48-Stunden-Reihe und W&auml;rmeplan, seit 0.6.0 unter einem eigenen Nutzer ohne Rechte, schreibt nichts an Home Assistant und stellt kein Ger&auml;t.
Ohne die Option ist er aus. Sein Code kommt von deinem eigenen Rechner und l&auml;uft unter einem eigenen Nutzer ohne Rechte (er kann den
Zugang der App nicht lesen, aber ins Heimnetz verbinden; Einzelheiten und Grenzen: DOCS.md). Weitere Stellwege kommen mit sp&auml;teren Fassungen.

## Installation kurz

1. App: in Home Assistant unter Einstellungen &rarr; Apps &rarr; App-Store &rarr; Men&uuml; &rarr; Repositories diese Adresse
   eintragen: `https://github.com/danielaussieb/dewo`. Danach &bdquo;DEWO Energiesteuerung&ldquo; installieren und starten.
2. Integration: den Ordner `custom_components/energiesteuerung` nach `/config/custom_components/` kopieren (oder &uuml;ber
   HACS als eigenes Repository mit derselben Adresse) und Home Assistant neu starten.
3. Home Assistant meldet &bdquo;Energiesteuerung gefunden&ldquo; &ndash; best&auml;tigen. Die Seite &bdquo;Strom + W&auml;rme&ldquo;
   erscheint in der Seitenleiste.

Einzelheiten zu Update, R&uuml;ckweg und Datenschutz: [DOCS.md](DOCS.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
