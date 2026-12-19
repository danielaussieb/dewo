# DEWO Energiesteuerung

Energie- und W&auml;rme-Optimierer f&uuml;r Home Assistant: Strom vom Dach, Akkus, Netz, W&auml;rmepumpe, Heizstab, Puffer und Holz in einem
Bild &ndash; und ein Plan, der den eigenen Strom m&ouml;glichst sinnvoll in W&auml;rme bringt, ohne Netzstrom f&uuml;r die W&auml;rmepumpe.

Das Repository enth&auml;lt zwei Teile, die zusammengeh&ouml;ren:

- **die App** (Ordner `energiesteuerung`): der Motor. Er liest die Werte aus Home Assistant, plant, schaltet die Ger&auml;te, die du
  freigegeben hast, und schreibt das Protokoll. Er l&auml;uft als App unter Home Assistant OS.
- **die Integration** (Ordner `custom_components/energiesteuerung`): das Gesicht in Home Assistant &ndash; die Seite &bdquo;Strom + W&auml;rme&ldquo; in
  der Seitenleiste, die Einrichtung, die Ger&auml;te und der Download des Protokolls.

## Was die fertige Steuerung verspricht

- **Installieren, sehen und Plan sofort:** nach der Einrichtung zeigt die Seite &bdquo;Strom + W&auml;rme&ldquo; deine Anlage und den Plan.
- **Stellen je Ger&auml;t erst nach einem Test:** kein Ger&auml;t wird geschaltet, bevor es einen Schalt-Test bestanden hat und du es
  ausdr&uuml;cklich einschaltest.
- **Die ersten Wochen lernt es:** wie dein Haus W&auml;rme braucht und wie viel Strom das Dach bringt, lernt die Steuerung aus deinen
  eigenen Werten. Am Anfang sind Plan und Prognose deshalb grob.

## Stand dieser Fassung (App 0.22.1, Integration 1.19.1) &ndash; ein Pilot

- L&auml;uft seit Monaten an einem Standort mit eigenem Rechner; an einem fremden Standort ist sie ein **Pilot**.
- Installation, Einrichtung (Dialog), die Seite &bdquo;Strom + W&auml;rme&ldquo;, Ger&auml;te mit Schalt-Test, &bdquo;Anhalten&ldquo; und **&bdquo;Protokoll herunterladen&ldquo;**
  gehen ganz in der Oberfl&auml;che.
- Ein eigener Standort startet im **Leselauf**: die App liest, zeichnet auf und plant; geschaltet wird nur, was einen Schalt-Test
  bestanden hat und eingeschaltet ist.
- **Noch nicht in der Oberfl&auml;che:** das &Uuml;bernehmen der Einrichtung in die App. Der Dialog speichert einen Entwurf; bis es daf&uuml;r einen
  Knopf gibt, startet die App an einem neuen Standort nur mit dem **Pr&uuml;fstandort aus Attrappen** (sie zeigt, dass alles l&auml;uft, rechnet
  aber nicht mit deinen Werten) oder mit einer Standort-Datei, die jemand mit dem Werkzeug der Einrichtung gebaut hat und die du in den
  Konfigurationsordner der App legst. Den Weg beschreibt [DOCS.md](DOCS.md).

## Installation kurz

1. **App:** Einstellungen &rarr; Apps &rarr; App-Store &rarr; Men&uuml; (drei Punkte) &rarr; Repositories &rarr; `https://github.com/danielaussieb/dewo`
   eintragen. Danach &bdquo;DEWO Energiesteuerung&ldquo; installieren und starten.
2. **Integration:** Einstellungen &rarr; Marketplace &rarr; &bdquo;&Uuml;ber Link hinzuf&uuml;gen&ldquo; &rarr; `https://github.com/danielaussieb/dewo`, Typ Integration
   (daf&uuml;r will der Marketplace ein verbundenes GitHub-Konto) &ndash; oder den Ordner `custom_components/energiesteuerung` von Hand nach
   `/config/custom_components/` kopieren und Home Assistant neu starten.
3. Home Assistant meldet &bdquo;Energiesteuerung gefunden&ldquo; &ndash; best&auml;tigen. Die Seite &bdquo;Strom + W&auml;rme&ldquo; erscheint in der Seitenleiste.

Schritt f&uuml;r Schritt, mit Einrichtung, Anhalten, Protokoll, Update und R&uuml;ckweg: [DOCS.md](DOCS.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
