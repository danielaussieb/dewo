# DEWO Energiesteuerung

Energie- und W&auml;rme-Optimierer f&uuml;r Home Assistant: Strom vom Dach, Akkus, Netz, W&auml;rmepumpe, Heizstab, Puffer und Holz in einem
Bild &ndash; und ein Plan, der den eigenen Strom m&ouml;glichst sinnvoll in W&auml;rme bringt. Netzstrom f&uuml;r die W&auml;rmepumpe gibt es nur, wenn du ihn erlaubst.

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

## Stand dieser Fassung (App 0.73.0, Integration 1.70.0) &ndash; ein Pilot

- L&auml;uft seit Monaten an einem Standort mit eigenem Rechner; an einem fremden Standort ist sie ein **Pilot**.
- Installation, Einrichtung (Dialog), die Seite &bdquo;Strom + W&auml;rme&ldquo;, Ger&auml;te mit Schalt-Test, &bdquo;Anhalten&ldquo; und **&bdquo;Protokoll herunterladen&ldquo;**
  gehen ganz in der Oberfl&auml;che.
- Ein eigener Standort startet im **Leselauf**: die App liest, zeichnet auf und plant; geschaltet wird nur, was einen Schalt-Test
  bestanden hat und eingeschaltet ist.
- **Neu: &Uuml;bernehmen in der Oberfl&auml;che.** Der Dialog speichert einen Entwurf; unter &bdquo;Einrichtung&ldquo; &uuml;bernimmst du ihn als Standort
  der App (zeigt vorher, was sich &auml;ndert; schaltet nie etwas; zur&uuml;ck mit &bdquo;Letzte &Uuml;bernahme r&uuml;ckg&auml;ngig machen&ldquo;). Die App startet danach von selbst neu. Den Weg
  beschreibt [DOCS.md](DOCS.md).

## Installation in drei Schritten

1. **Integration laden:** [Integration im Marketplace &ouml;ffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=danielaussieb&repository=dewo&category=integration) &rarr; Herunterladen &rarr; Home Assistant neu starten.
2. **Hinzuf&uuml;gen:** Einstellungen &rarr; Ger&auml;te &amp; Dienste &rarr; Integration hinzuf&uuml;gen &rarr; &bdquo;DEWO Energiesteuerung&ldquo;. Fehlt die App noch, fragt sie dich
   und installiert und startet sie dann selbst. Das dauert je nach Ger&auml;t einige Minuten.
3. **Einrichten:** &bdquo;Einrichtung &ouml;ffnen&ldquo; f&uuml;hrt zu den Fragen zu deinem Haus. Auf jeder Seite geht es mit &bdquo;Zur&uuml;ck&ldquo; wieder einen Schritt zur&uuml;ck.

Du kannst auch mit der App beginnen: [App-Repository hinzuf&uuml;gen](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fdanielaussieb%2Fdewo) &rarr; &bdquo;DEWO Energiesteuerung&ldquo; installieren &rarr; Starten. Dann zeigt dir Home Assistant
als Benachrichtigung den jeweils n&auml;chsten Schritt, bis beides da ist.

Danach steht die Seite **&bdquo;Strom + W&auml;rme&ldquo;** in der Seitenleiste.

Schritt f&uuml;r Schritt, mit Einrichtung, Anhalten, Protokoll, Update und R&uuml;ckweg: [DOCS.md](DOCS.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
