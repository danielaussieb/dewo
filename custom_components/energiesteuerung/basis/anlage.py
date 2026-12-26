# -*- coding: ascii -*-
"""basis.anlage ANLAGE_V25 STELLER_MIT_V1 (19.12.2026, Paket 20a: steller_mit -- die Steller eines Standorts im Speicher, fuer das Uebernehmen in der App). Davor ANLAGE_V24 GERAET_OHNE_HA_V1 (19.12.2026, YAML-Abbau: Geraete ohne HA-Regel). Davor ANLAGE_V23 MERGE_APP_V1 EINSTELLUNG_V1 GERAET_V2_V1 OPTIMIERUNG_V1 NUR_ROLLE_V1 (15.12.2026, Paket 13 Bau 2b Strang A, Vertrag BAU2B_V1 par. 1/2, Katalog V37).
NUR_ROLLE_V1 (15.12.2026, Nachbesserung nach der Zweitpruefung Paket 13, M2): ein Eintrag der Katalog-Liste einstellungen darf zusaetzlich nur_rolle (bool)
  tragen = diese Einstellung liest kein Code ueber einstellung(), nur HA bzw. andere Leser direkt den Regler -- ein Wert der App wuerde nichts bewirken
  (der Motor nimmt dafuer keinen an). nur_rolle true nur mit einer Rolle (sonst Befund). Ohne das Feld wie V23. Kein Schalter: das Feld ist nur Form
  (kein Leser rechnet damit); widerlegt, wenn ein Rechenweg nur_rolle auswertet -- dann gehoert er hinter einen Schalter.
basis.anlage -- Rollen statt Namen (ANLAGE_V1, 09.11.2026, OPTIMIEREN 4 Schritt 3 = Zielbild E1).

Der Rechner fragt nie nach einer Entity, sondern nach einem Schluessel aus ~/anlage/katalog.json:
  rolle     -- ein Geraete-Messwert oder Stellglied; je Standort in ~/anlage/anlage.json zugeordnet (spaeter: Einrichtungsseite)
  eigen     -- eigener Regler oder eigene Ausgabe mit festem Namen (in der App legt die Integration sie an)
  ableitung -- heute eine Vorlage in HA, wandert mit E5 in den Rechner (fester Name)
  ent('puffer.oben_c') -> 'sensor.eta_...'   . anlage.json darf jeden Schluessel neu zuordnen; eine Rolle ohne Zuordnung -> RolleFehlt.
Ein unbekannter Schluessel ist ein Programmierfehler (KeyError), nie ein stiller Rueckfall. Ordner: $ANLAGE_DIR, sonst anlage/ neben
basis/ (live ~/anlage; ein Kandidat mit eigenem basis/ liest seinen eigenen Katalog, Zweitpruefer 09.11.). Dateien UTF-8.
Nur Standardbibliothek. Selbsttest: python3 -B ~/basis/anlage.py --selbsttest  ->  ANLAGE_V2 SELBSTTEST: n ok / 0 FEHL (V21: --mutanten)
ANLAGE_V2 (09.11.2026, Zielbild E2): Bausteine -- Teile, die ein Standort haben kann oder nicht (Auto, Zusatzakku, Netzladen des Hausakkus).
  Katalog bausteine {name: {text, rollen}}; anlage.json bausteine {name: true|false}. hat('auto') -> bool; ohne Eintrag im Standort:
  ein Baustein mit Rollen gilt, wenn alle seine Rollen zugeordnet sind, einer ohne Rollen (eine Faehigkeit) gilt nicht. Ein unbekannter
  Baustein ist ein Programmierfehler (KeyError). pruefe(): an -> alle seine Rollen zugeordnet; aus -> keine davon zugeordnet.
ANLAGE_V3 (10.11.2026, Zielbild E3 Stufe 1 "kriege ich die Werte?"): pruefe_live(zustaende) -- je Schluessel mit Entity am Standort:
  fehlt in HA, unavailable/unknown, Einheit != Katalog-einheit (nur wo der Katalog eine nennt), keine endliche Zahl, wo er eine Einheit
  nennt; rein, ohne I/O (Werkzeug: ~/werkzeug/rollen_live.py). Das Alter ist kein Befund (lebende Quellen stehen in HA stundenlang still).
  eigen und ableitung haben einen festen Namen: eine Zuordnung in anlage.json gilt fuer sie nicht (ent() nimmt den Namen aus dem Katalog,
  auch bei null), pruefe() meldet sie -- OPTIMIEREN 4 (e): sonst bog eine Zeile im Standort einen Schreiber auf eine fremde Entity.
ANLAGE_V4 (10.11.2026, Zielbild E3 Stufe 2 und OPTIMIEREN 4 (b)/(c)): der Standort traegt mehr als Einzel-Entities.
  Listen-Rollen  Katalog 'liste': true (nur Gruppe rolle), anlage.json zuordnung [entity_id, ...]; liste('pv.zaehler_tag_kwh') -> Liste
                 (leer = der Standort hat keine). ent() auf eine Listen-Rolle und liste() auf eine Einzel-Rolle sind Programmierfehler.
  Adressen       Katalog adressen {name: {text, pflicht}}, anlage.json adressen {name: 'http://host[:port]'} (ohne Pfad, ohne
                 Zugangsdaten); adresse('sg4_schalter') -> str, RolleFehlt ohne Eintrag am Standort.
  Ziele          Katalog ziele {name: {text, werte, vorgabe}}, anlage.json ziele {name: wert}; ziel('netz_fuer_wp') -> der Wert des
                 Standorts oder die Vorgabe. Ein Wert, den der Rechner nicht umsetzt, gilt nie still (ValueError, pruefe() meldet ihn).
  Live-Regeln    Katalog 'ohne_wert': true (die Quelle liefert nur zeitweise, z. B. die Wallbox ohne Ladung) und 'bereich': [min, max]
                 (null = offen; nur mit einheit); anlage.json bekannt {schluessel: Grund} (ein bekannter toter Fuehler dieses Standorts).
                 pruefe_live_voll() -> befunde, bekannt (stumm), lebt (ein bekannt-Eintrag liefert wieder), geprueft. Stumm wird nur
                 unavailable/unknown -- eine Entity, die in HA fehlt, bleibt immer ein Befund.
  entfaellt      Katalog 'entfaellt': Grund -- ein Schluessel, den noch ein Leser fragt, dessen Entity es aber nicht mehr geben muss
                 (der Leser rechnet mit seinem Vorgabewert); ent() loest ihn weiter auf, pruefe_live prueft ihn nicht.
ANLAGE_V5 (10.11.2026, Zielbild E3 Stufe 3 "was ist was?"): vorschlag(zustaende) -- je Rolle der Gruppe rolle die Entities, die sie sein
  koennten, sortiert; die Vorstufe der Einrichtungsseite. Der Mensch bestaetigt, nichts wird von selbst zugeordnet; gerechnet wird ohne
  den Standort (anlage.json wird nicht gelesen). Rein, ohne I/O (Werkzeug: ~/werkzeug/rollen_vorschlag.py).
  Harte Filter   nur Tatsachen aus HA, dieselben wie die Live-Pruefung: Domain aus dem Katalog . Einheit gleich, wo der Katalog eine
                 nennt . dort ist der Zustand eine endliche Zahl, und im Bereich, wo er einen nennt (eine Entity ohne Wert bleibt
                 Kandidat, mit Vermerk) . nicht der feste Name einer eigen- oder ableitung-Entity.
  Reihenfolge    weiche Hinweise, je Kandidat als Grund ausgeschrieben; je mehr zutreffen, desto weiter vorn, bei Gleichstand nach der
                 Kennung. Katalog 'klasse' {device_class, state_class} und 'woerter' ['puffer|buffer', 'oben|top|upper'] -- je
                 Eintrag ein Begriff, mit | seine Schreibweisen (deutsch, englisch); gesucht im Anzeigenamen, sonst in der Kennung.
                 Ein Wort trifft, wenn ein Wort des Namens damit beginnt (unter 4 Zeichen: wenn es genau so dasteht); Umlaute
                 zaehlen wie in HAs Kennungen (ae -> a, sz -> ss). Ein Name ist ein Hinweis fuer die Reihenfolge, nie ein Filter
                 und nie eine Zuordnung (Projektregel: aus einem Namen wird nichts geschlossen).
  pruefe_hinweise() meldet kaputte klasse/woerter im Katalog (--pruefe zeigt sie); pruefe() selbst bleibt unveraendert.
ANLAGE_V6 (10.11.2026, Zielbild E3 Stufe 4 "der Vorschlag je Geraet"): der Mensch waehlt zuerst das Geraet, dann die Rolle.
  Eingang        geraete = der Auszug aus HAs Registry (~/werkzeug/geraete_auszug.py): {'entities': {entity_id: {'geraet': device_id|null,
                 'integration': platform|null, ...}}, 'geraete': {device_id: {'name', 'hersteller', 'modell', 'ueber', ...}}}.
                 Eine Entity ohne Geraet gehoert zum Fach 'ohne:<integration>' (Vorlagen, Helfer; ohne Registry-Eintrag 'ohne:-').
  vorschlag(zustaende, geraete)  wie V5 (gleiche Kandidaten, gleiche Reihenfolge), je Kandidat dazu 'geraet' und 'integration' als
                 Tatsache; ohne geraete genau V5.
  Teile          Katalog 'teile' {name: {text}} und je Rolle 'teil': name -- die Rollen, die ihrem Text nach am selben Anlagenteil
                 gemessen werden (Hausakku, Heizkreis Haus, Waermepumpe ...). Ein Teil ist eine Frage an den Menschen ("welches
                 Geraet ist der Hausakku?"), die Antwort kann ein Geraet sein oder mehrere; eine Rolle ohne 'teil' ist ihr eigener.
  vorschlag_geraete(zustaende, geraete)  je Teil die Geraete, die mindestens eine seiner Rollen fuellen koennten, sortiert nach
                 Tatsachen: fuellt = wie viele Rollen des Teils das Geraet zugleich mit je einer eigenen Entity fuellen kann (harte
                 Filter wie vorschlag), klasse = dasselbe nur mit Kandidaten, deren Klassen zum Katalog passen; erst dann die
                 Woerter (hinweise = je Rolle der beste Kandidat des Geraets). Je Geraet die Kandidaten je Rolle wie vorschlag().
                 Die Faecher 'ohne:...' stehen hinter allen Geraeten: dort liegen fremde Entities beieinander, 'fuellt' sagt
                 nichts ueber ein Geraet. Nichts wird zugeordnet; der Standort wird nicht gelesen.
  pruefe_hinweise() meldet dazu kaputte teil/teile-Angaben.
ANLAGE_V7 (11.11.2026, Block U1 "der Standort als Liste von Dingen"): der Kern soll nur Arten kennen, nie ein bestimmtes Geraet.
  Katalog        arten {name: {text, kern, felder: {feld: {einheit, text[, liste][, stellt]}}}} -- quelle, stromspeicher, waermespeicher,
                 waermeerzeuger, verbraucher (die fuenf des Kerns) und umgebung (Messwerte um die Anlage, keine Art des Kerns);
                 plaetze {name: {art, text}} -- die festen Plaetze des heutigen Rechners (hausakku, puffer, waermepumpe ...); je Rolle
                 art, platz, feld: der Schluessel akku.soc fragt das Feld soc des Dings am Platz hausakku.
  Standort       anlage.json dinge [{id, art, platz, text, rollen: {feld: entity_id | [entity_id, ...]}, kennwerte: {...}}] statt
                 zuordnung. Eine Wahrheit: standort() bildet die Zuordnung aus den Dingen (je Ding mit platz: art + platz + feld ->
                 Schluessel); ent(), liste(), hat(), adresse(), ziel(), pruefe_live() rechnen darauf wie bisher. Ein Ding ohne platz
                 ist eines, das der heutige Rechner noch nicht liest (zweiter Hausakku, weiteres Geraet) -- es steht in dinge(),
                 bildet aber keinen Schluessel. Eine Listen-Rolle darf aus mehreren Dingen zusammenlaufen (Reihenfolge der Dinge).
                 Ein Standort mit zuordnung und ohne dinge gilt weiter wie V6 (dinge() bildet dann die Dinge aus der Zuordnung).
  dinge(art=None), hat_art(art), hat_platz(platz)  was der Standort hat. Unbekannte Art oder unbekannter Platz: KeyError
                 (Programmierfehler). Fehlerhafte dinge (Ding ohne Art, Rolle in zwei Dingen ...): ValueError -- ein Ding, das nur
                 falsch geschrieben ist, gilt nie still als 'nicht vorhanden'. ent() wirft fuer seine Rollen RolleFehlt.
  pruefe()       meldet dazu: dinge keine Liste, Ding ohne id / id doppelt / Art oder Platz nicht im Katalog / Platz einer anderen Art,
                 Feld ohne Katalog, Feld am Platz ohne Schluessel, Rolle in zwei Dingen (sie gilt dann in keinem), zuordnung neben dinge.
                 Pflicht gilt je Ding: bei einem Standort aus Dingen fehlt eine Pflicht-Rolle nur, wenn ein Ding an ihrem Platz steht.
  pruefe_arten() meldet kaputte arten/plaetze/art/platz/feld im Katalog (--pruefe zeigt sie); ein Katalog ohne arten ist gueltig.
  dinge_aus_zuordnung(zuordnung)  je Platz mit mindestens einer zugeordneten Rolle ein Ding (Werkzeug: ~/werkzeug/dinge_bilden.py).
ANLAGE_V8 (15.11.2026, Block N2 Nacht 6 "umkehren je Rolle" + Entwurf-Sperre): ein Messwandler, der andersherum misst, wird am Standort
  umgekehrt, nicht in einer HA-Vorlage. anlage.json umkehren [schluessel, ...] (Standort-Ebene wie bekannt). Erlaubt nur fuer die Rollen in
  UMKEHRBAR (Einheit W/kW, deren Leser alle umkehren: grundlast, zeitstrahl, wp_laeufe, modell, ecoflow_ost_manager, byd_manager,
  einrichtung -- je Datei EIN Aufruf mit Marke UMKEHREN_V1 an der Stelle, an der die Werte hereinkommen); pv.w ist einseitig (Verteiler,
  zeitreihe, lernen rechnen nur positiv) und wird verweigert. faktor(schluessel) -> -1 oder 1; umkehr_eids() -> die Entities;
  umkehren_zustaende/umkehren_zustand/umkehren_reihen/umkehren_reihe drehen das Vorzeichen der Zahlen dieser Entities (Text bleibt Text)
  und geben ohne Eintrag dasselbe Objekt zurueck (Referenzstandort: alt = neu). Ein kaputtes umkehren wirft ValueError (fail-safe), pruefe() nennt es.
  Entwurf-Sperre: ein Standort mit "entwurf" (nicht false) ist ein Entwurf der Einrichtung, nicht uebernommen -- als Fehler in dinge
  (dinge(), hat_platz() werfen ValueError wie bei jedem fehlerhaften Ding: Verteiler FEHLER ohne Plan, Manager fail-safe), pruefe() meldet ihn.
ANLAGE_V9 (17.11.2026, Nacht 8 Block N1 "Vorschlaege treffen besser"; gemessen 13.11. 20:16: von 33 falsch vorbelegten Einzel-Rollen standen 26 im
  Gleichstand, entschieden hat die Kennung im Alphabet): bei gleich vielen Gruenden zuerst die Deckung -- wie viele Woerter des Anzeigenamens eine
  Schreibweise der Rolle trifft (_deckung; ein Name, der fast nur aus den Woertern der Rolle besteht, ist spezifischer) --, mit Geraete-Auszug dann die
  Stuetze -- bei wie vielen anderen Rollen desselben Teils das Geraet des Kandidaten einen Kandidaten in deren Spitzengruppe traegt (ein Teil wird an
  einem Geraet gemessen: Puffer oben/Mitte/unten, Zusatzakku) --, erst dann die Kennung. Kandidaten und Gruende bleiben dieselben, nur die Reihenfolge
  innerhalb gleich vieler Gruende aendert sich; kein Wort aus Geraetename, Hersteller oder Modell (die Stuetze zaehlt Geraete, liest sie nicht).
ANLAGE_V10 (17.11.2026, Nacht 8 Block N2 "Messen und Stellen getrennt", Katalog V17 adapter): traegt der Katalog Stellwege (Abschnitt adapter), meldet
  pruefe() "Baustein aus: Rolle trotzdem zugeordnet" nur noch fuer Rollen mit adapter -- die Messwerte eines Platzes (Ladezustand, Leistung ...) duerfen
  bei ausgeschaltetem Stellweg zugeordnet bleiben (ein Zusatzakku oder ein Auto, das nur gemessen wird). "Baustein an: Rolle nicht zugeordnet" gilt
  unveraendert fuer alle Rollen des Bausteins (der Stellweg braucht seine Messwerte). Ohne Abschnitt adapter wie V9.
ANLAGE_V11 (18.11.2026, Nacht 9 Block N4, Funde der Pruefer-Agenten): pruefe() zaehlt die Rollen der Dinge ohne Platz mit -- dieselbe Entity an einer
  Rolle und an einem Geraet ohne Platz ist ein Befund, ebenso eine Leistung (Feld w eines Verbrauchers) nicht aus sensor oder keine entity_id; und
  pruefe() prueft den Abschnitt adapter des Katalogs (jeder Stellweg mit Platz und Text, sein Baustein im Katalog, jede Rolle mit adapter an einem
  bekannten Stellweg am selben Platz). Ein Standort ohne solche Befunde (Referenzstandort 14.11.: 2 Dinge ohne Platz, keine Ueberschneidung) rechnet wie V10.
ANLAGE_V12 (20.11.2026, Tag 11 T1, Katalog V19): ein Stellweg ohne Rolle in HA (hausakku: der Wechselrichter wird direkt gestellt) hat einen
  Baustein ohne Rolle; hat() sagt wie bisher, ob er an ist. pruefe() meldet 'Baustein <b> an: kein Ding am Platz <p> (Stellweg <a>)', wenn so ein
  Baustein an ist und an seinem Platz kein Ding steht (mit Rollen meldet das schon 'an: Rolle nicht zugeordnet'). Aus mit Ding ist gueltig (der
  Hausakku wird nur gemessen). Ein Standort ohne diesen Befund rechnet wie V11.
ANLAGE_V13 (20.11.2026, Tag 11 T3, Verteiler V123 FEHLT_STANDORT_V1): anlage.json darf 'ohne_vorlage' tragen -- die Katalog-Schluessel der Gruppe
  ableitung (HA-Vorlagen des Referenzstandorts mit festem Namen), die dieser Standort nicht hat. ohne_vorlage() gibt sie (leer ohne Eintrag) und wirft bei einem
  kaputten Eintrag (keine Liste, kein Schluessel der Gruppe ableitung, doppelt) ValueError; pruefe() nennt ihn. Dass eine Vorlage fehlt, ist damit eine
  Eigenschaft des Standorts, nicht des letzten Lesens. Der Referenzstandort traegt keinen Eintrag und rechnet wie V12.
ANLAGE_V14 (22.11.2026, EW2 T1, Plan "ein Weg", STELLER_V1, Katalog V21 stellwege): wer stellt. Der Katalog nennt je Stellweg (die Namen aus adapter,
  dazu ladeziel) die moeglichen Steller (eigen, evcc, ha_profil, niemand), die Vorgabe, den Normalzustand ohne frische Absicht und die Schutzregeln;
  anlage.json darf 'stellwege' {name: steller} tragen. stellweg(name) -> {name, platz, steller, normal {wort, zusatz, text}, schutz [{name, text}]}
  (die Form, die basis/treiber.py liest); ohne Eintrag am Standort gilt: der Stellweg laeuft hier (sein Baustein ist an bzw. ohne Baustein steht ein
  Ding an seinem Platz) -> die Vorgabe des Katalogs, sonst niemand -- so bildet sich Baustein an/aus auf eigen/niemand ab. KeyError bei unbekanntem
  Namen, ValueError bei einem kaputten Eintrag (zwei Steller, unbekannter Wert, hier nicht moeglich) -- nie ein stiller Rueckfall auf die Vorgabe.
  pruefe() nennt dieselben Fehler und drei Widersprueche: Steller eigen, wo der eigene Treiber nicht laeuft (Baustein aus bzw. kein Ding am Platz);
  ein anderer Steller, waehrend der eigene Treiber laeuft (Baustein an bzw. ohne Baustein ein Ding am Platz: dann stellten zwei); Steller evcc ohne Baustein auto (kein evcc am Standort; am Hausakku nicht: den stellt evcc auch ohne Wallbox).
  Kein Leser ausser dem abgelegten Rahmen: Manager, Verteiler und Einrichtung fragen weiter den Baustein. Der Referenzstandort traegt KEINEN Eintrag: der heutige
  Stand (alle eigen, die Wallbox evcc) ergibt sich aus Bausteinen und Dingen. Grund (Zweitpruefer e3011a): die Manager enden nur an einem Standort
  ohne Befund mit AUS -- ein Eintrag eigen neben einem ausgeschalteten Baustein waere ein Befund und liesse sie weiterstellen. Wer einen Eintrag
  setzt, aendert Baustein und Eintrag zusammen. Der Referenzstandort rechnet wie V13.
ANLAGE_V15 (23.11.2026, EW3 T1 "Preis ohne Tibber", Katalog V22, Verteiler V125 PREIS_FEST_V1): Kennwerte mit Liste. Traegt ein Platz im Katalog
  kennwerte {name: {einheit, bereich [min, max], text[, anzeige]}} (V22: netz mit bezug_ct_kwh, einspeisung_ct_kwh, grundlast_w, jahresverbrauch_kwh),
  meldet pruefe() an den Dingen dieses Platzes jeden unbekannten Kennwert-Namen, jeden Wert, der keine Zahl ist oder ausserhalb des Bereichs liegt, und
  einen Namen an mehreren Dingen des Platzes; dazu die Form der Liste im Katalog und ersatz_kennwert der Eintraege. Plaetze ohne Liste: Kennwerte frei wie V14.
  kennwert(platz, name) -> Zahl (float) oder None (kein Ding dort, kein Kennwert); KeyError bei unbekanntem Platz, Platz ohne Liste oder unbekanntem Namen,
  ValueError bei kaputtem Wert, an mehreren Dingen, fehlerhaften dinge oder Entwurf -- nie still None. Eine Rolle mit ersatz_kennwert (preis.tibber:
  bezug_ct_kwh, der feste Tarif) fehlt nicht, wenn der Kennwert gueltig am Ding ihres Platzes steht; fehlt beides, meldet pruefe() '<schluessel>: keine
  Zuordnung und kein Kennwert ... -- weder dynamischer Preis noch fester Tarif'. Der Referenzstandort (kennwerte {} am netz, Tibber zugeordnet) meldet nichts Neues,
  auch an keiner Abwandlung (Bausteine an/aus, ein Platz leer; Gate ein/claude/steller_gate.py (b) und (d)). Rechnung der Leser unveraendert.
ANLAGE_V16 (27.11.2026, EW4 T2 "Paar ohne Puffer", Katalog V24, Verteiler V128 DIREKT_PAAR_V1): Wort-Kennwerte. Ein Eintrag einer Kennwert-Liste darf
  wort: true statt bereich tragen ({einheit, wort, text[, anzeige]}): sein Wert muss ein nicht leerer Text sein (fuehrung, speicher an den Plaetzen
  waermepumpe, haus, warmwasser -- die Bedeutung prueft der Verteiler); kennwert() wirft fuer ihn KeyError (keine Zahl). Sonst wie V15. Der Referenzstandort traegt an
  diesen Plaetzen keine Kennwerte: pruefe() meldet nichts Neues.
ANLAGE_V17 (28.11.2026, Buendel e0312c "Prognose-Summen zu Ende", Katalog V25, Verteiler V129 PROGNOSE_REST_V1): Pflicht nur ohne Ersatz-Eintrag. Eine
  Rolle mit ersatz_eintrag (pv.prognose_heute_kwh: die Liste je Dach; pv.prognose_rest_kwh: die Stundenprognose aus.zeitreihe_plan_48h, eigen = immer da)
  fehlt nur, wenn auch der Ersatz fehlt (eine Listen-Rolle: nicht zugeordnet oder leer) -- dann '<schluessel>: keine Zuordnung und kein Ersatz <eintrag>'.
  Eine Rolle mit pflicht_mit_platz (wp.puffer_c: puffer) ist Pflicht nur mit einem Ding auch an diesem Platz -- ohne es entfaellt sie nur, wenn die
  Waermepumpe das Paar ohne Puffer ist wie im Verteiler (DIREKT_PAAR_V1: kein Kennwert speicher oder einer auf haus/warmwasser; Nachbesserung B1).
  pruefe() meldet kaputte Felder im Katalog
  (_pruefe_ersatz). Der Referenzstandort (alle Summen zugeordnet, Puffer da) meldet nichts Neues; Gate ein/claude/pflicht_gate.py (Abwandlungen des Referenzstandorts, neu = alt).
ANLAGE_V18 (16.11.2026, Buendel e0412a, Katalog V26, Verteiler V130 FLOOR_KENNWERT_V1; Entscheidung des Nutzers 16.11. 09:10 'auch einstellbar machen oder?'):
  ein Floor fuer drei Leser. Fehlt die Floor-Vorlage am Standort erklaert (ohne_vorlage UND Home Assistant kennt sie nicht), nehmen zeitreihe.py,
  Verteiler und byd_manager denselben Wert floor_ohne_vorlage(): den Kennwert floor_pct am Ding am Platz hausakku (Katalog V26
  plaetze.hausakku.kennwerte, Bereich 5..50 %), ohne ihn FLOOR_VORGABE_PCT = 15 % (vorher 5, 5 und 15 % -- der vorsichtigste der drei). Ein kaputter
  Kennwert gilt nicht (die Vorgabe; pruefe() nennt ihn). pruefe() prueft den Kennwert wie jeden Kennwert mit Liste (ANLAGE_V15): ein gesetzter
  ungueltiger Wert ist ein Befund, ohne Kennwert keiner; mit der Liste am Platz hausakku ist auch jeder andere Kennwert am Ding dort ein Befund (bis V17
  frei in pruefe(), der Verteiler brach daran ohne Plan ab). Ersetzt die Entscheidung 7 der Chronik EW3-4 (zwei Werte 5 %). Der Referenzstandort (Floor-Vorlagen da,
  kein Kennwert) meldet nichts Neues und rechnet wie V17; Gate ein/claude/floor_gate.py (Abwandlungen des Referenzstandorts, pruefe() neu = alt).
ANLAGE_V19 (24.11.2026, S4 Teil A1 NICHT_SCHARF_V1, Katalog V29): "nicht scharf" je Stellweg -- geplant und angezeigt, niemand schreibt.
  Standort       anlage.json darf 'nicht_scharf' {stellweg: Grund} tragen (Standort-Ebene wie bekannt): ein Stellweg mit einem Steller, der dort trotzdem
                 nie schreibt (kein bestandener Stellweg-Test, kein Testwerkzeug fuer diesen Steller, ein zweiter Schreiber am selben Stellglied). Der Plan
                 rechnet mit ihm wie bisher (er fragt Baustein und Ding, nie diesen Eintrag); gesperrt wird am Schreiber: der Rahmen basis/treiber.py
                 (TREIBER_RAHMEN_V2 NICHT_SCHARF_V1) schreibt fuer ihn nie, auch mit Marker. nicht_scharf() -> {stellweg: Grund} (leer ohne Eintrag);
                 ValueError bei einem kaputten Eintrag (kein Objekt, Stellweg nicht im Katalog, Grund leer) -- fail-safe: der Rahmen liest dann 'nicht
                 scharf'. pruefe() nennt denselben Fehler. Kein Leser ausser dem Rahmen und der Einrichtung; die drei Manager des Referenzstandorts lesen ihn nicht
                 (sie stellen nur mit ihrer eigenen Freigabe, die die Einrichtung nie anlegt).
  Katalog        stellwege.<name>.test: die Steller, fuer die es einen Stellweg-Test gibt (werkzeug/stellweg_test.py: hausakku eigen/evcc, ladeziel
                 eigen, d2 eigen); fehlt das Feld, gibt es keinen. test_steller(name) -> Liste; pruefe() meldet ein kaputtes Feld (keine Liste, ein
                 Steller, den der Stellweg nicht hat, niemand, doppelt).
  Der Referenzstandort traegt keinen Eintrag: pruefe() meldet nichts Neues, an keiner Abwandlung (Bausteine an/aus, ein Platz leer); ent/liste/hat/stellweg unveraendert. [BEREINIGT_V1]
ANLAGE_V20 (11.12.2026, Buendel e5912c, RESTPLAN Q1, STELLWEG_DING_V1, Katalog V35): ein Stellweg je Ding -- eine beliebige Entity in Home Assistant.
  Katalog        stellweg_arten {art: {text, art (Art des Dings), domains {schalter|zahl|auswahl: [domain, ...]}, steller, vorgabe (immer niemand),
                 ablauf_s [min, max], schutz [{name, text}], test [steller]}} -- kein fester Name, der Standort legt je Ding einen an.
  Standort       ein Ding darf 'stellweg' {art, entity, woerter {wort: ziel}, normal {wort, text}, ablauf_s[, min_lauf_s][, min_pause_s]} tragen
                 (woerter, ablauf_s, min_lauf_s, min_pause_s wie die Beschreibung des generischen Entity-Treibers). Der Stellweg heisst ding_<id>
                 (DING_VOR; die id dann nur a-z, 0-9, _); kein Stellweg des Katalogs darf so beginnen. Wer stellt: anlage.json stellwege
                 {ding_<id>: steller}, ohne Eintrag die Vorgabe der Art (niemand); nicht_scharf {ding_<id>: Grund} wie bei jedem Stellweg.
  stellweg('ding_<id>') -> {name, platz (des Dings oder None), steller, normal {wort, zusatz {}, text}, schutz, art, ding, geraet {entity,
                 woerter, ablauf_s[, min_lauf_s][, min_pause_s]}} -- geraet ist die Beschreibung, die der Entity-Treiber liest. KeyError ohne
                 solches Ding, ValueError bei einem kaputten Eintrag (nie still niemand). stellwege_dinge() -> die Namen, sortiert;
                 stellwege() bleibt die Liste des Katalogs (Motor, Manager und Verteiler sehen keinen neuen Namen). test_steller() kennt sie.
  pruefe()       meldet: stellweg_arten kaputt, ein Stellweg des Katalogs mit dem Vorsatz ding_, je Ding ein kaputter Eintrag (Art des
                 Katalogs, Art des Dings, id, Entity mit stellbarer Domain, woerter, Normal-Wort mit festem Ziel und Text, ablauf_s im Bereich),
                 dieselbe Entity an zwei Dingen oder zugleich an einer Rolle (nie zwei Schreiber), ein Eintrag stellwege/nicht_scharf ding_<id>
                 ohne solches Ding, ein Steller, den die Art nicht kennt.
  STELLEN_SPERRE_V1 (Zweitpruefer e5912c SOLL 1) nie zwei Schreiber: der Stellweg traegt dazu integration und geraet seiner Entity, der Standort
                 stellen_sperre {integrationen, geraete} = was laut Geraete-Auszug hinter einem Stellweg des Katalogs steht (stellen_sperre(),
                 geschrieben von der Einrichtung). pruefe() meldet 'zwei Schreiber' (Entity ist Rolle, gesperrte Integration, gesperrtes Geraet)
                 und 'nicht gegen zwei Schreiber geprueft' (eine der Angaben fehlt); stellweg() wirft dann. pruefe_stellen(geraete) rechnet frisch.
  Kein Standort traegt heute einen solchen Eintrag: pruefe(), ent/liste/hat/stellweg/dinge unveraendert.
ANLAGE_V21 (12.12.2026, Bau 1 Geraetekern, GERAET_V1, Katalog V36): Geraete -- ein Ding darf den Block 'geraet' tragen (Vertrag GERAET_V1.md).
  Katalog        geraete_vorlagen {id: {text, anzeige, schalten_art, ziel_art, abwesend, vorschlag}} (vorschlag = ein vollstaendiger Block, Entities null),
                 geraete_profile {id: {text, quelle, schritt, ein, aus, halten {ein, aus}}} (Schrittfolgen, stiebel_wpm_sg4 woertlich aus der YAML).
  Standort       dinge[].geraet {fassung, vorlage, name, stellweg, ha_regel, ha_regel_ids, rang, schalten, leistung, ziel, woraus, schutz}; die Vorlage
                 fuellt fehlende Felder (tiefes Mischen, das Geraet gewinnt; Listen und null ersetzen). Stellweg: geraet.stellweg (ein Stellweg des
                 Katalogs am Platz des Dings, der ha_profil kennt) oder null -> ding_<id> mit den Stellern der Stellweg-Art entity (Vorgabe niemand);
                 wer stellt wie bei jedem Stellweg (anlage.json stellwege, nicht_scharf).
  geraete()      -> [Block gemischt + id, stellweg, steller] je Ding mit geraet (Reihenfolge des Standorts); ValueError bei fehlerhaften dinge oder
                 einem kaputten Geraet (nie still). geraet(id) -> dasselbe fuer ein Ding (KeyError ohne, ValueError nur bei SEINEM Befund).
                 geraet_zu_stellweg(name) -> das Geraet am Stellweg oder None. geraete_hinweise() -> erlaubte Ausnahmen (schutz.fremd_aus), angezeigt,
                 nie in pruefe() (pruefe() leer heisst bei acht Lesern 'Standort gut'). stellweg('ding_<id>') kennt das Geraet (ohne Feld geraet:
                 das ist die Beschreibung des generischen Entity-Treibers); stellwege_dinge() bleibt bei den Stellwegen je Ding (V20).
  pruefe()       (ueber _pruefe_stellweg_dinge) meldet: Vorlagen/Profile des Katalogs kaputt, je Geraet Pflichtfelder je Art (GERAET_V1 par. 2), unbekannte
                 Vorlage/Art/Profil, Verweis ohne entity, Bedingung ohne op, Kontakt-Entity in falscher Domain, Stellweg doppelt, und ZWEI SCHREIBER:
                 jede schreibende Entity (Kontakte, schalten.entity, Profil) gehoert hoechstens einem Geraet; zugleich Stellweg je Ding (V20) oder
                 Rolle eines Dings ausserhalb des eigenen Stellwegs = Befund. Ausnahme nur ueber schutz.fremd_aus: ein Profil-Schritt eines anderen
                 Geraets darf die Entity AUS schalten (*.turn_off), wenn das Geraet eine seiner ha_regel in fremd_aus nennt -> Hinweis.
                 Der Befund 'zwei Steller' (Steller nicht eigen an einem Stellweg mit eigen und Ding am Platz) entfaellt fuer ha_profil, wenn am
                 Stellweg ein heiles Geraet mit ha_regel steht: dessen Treiber schreibt nur, wenn jede Automation aus ist (GERAET_V1 par. 0).
  STELLEN_SPERRE pruefe_stellen(auszug) prueft dazu jede schreibende Entity eines Geraets auf Geraete-Ebene (device) gegen die Sperre ohne den
                 eigenen Platz; die Integrations-Ebene gilt fuer Geraete nicht (die WP-Phasenmessung sperrt sonst jede Shelly-Steckdose).
  Ohne Geraete am Standort: jede bisherige Funktion Ergebnis fuer Ergebnis gleich (Gate ein/claude/anlage_gleich.py V13).
  PROFIL_PLATZHALTER_V1 (13.12.2026, Katalog oeffentlich): ein Profil nennt keine Entity, sondern Platzhalter -- $kontakt[:<id>], $fremd_aus (die
                 Kontakte der Geraete, die eine ha_regel dieses Geraets in fremd_aus nennen; leer -> Schritt entfaellt), $rolle:<schluessel> (auch im
                 Text einer Meldung). profil(geraet) -> die aufgeloeste Folge; ein unaufloesbarer Platzhalter ist ein Befund des Geraets (profil() wirft).
ANLAGE_V22 (13.12.2026, Bau 1b Strang G, Vertrag WP_GERAET.md par. 1): SPEICHER_REGEL_V1 -- ziel.art speicher mit regel. Traegt ein Geraet ziel
                 {art: speicher, regel, e, w}, prueft pruefe(): regel bekannt (SPEICHER_REGELN, heute stiebel_wpm_sg4_v1); e ein Objekt Schluessel ->
                 entity (geraete_w: eine Liste von Entities), jeder Pflicht-Schluessel der Regel da (aktiv, verteiler, kontakt, sg_zustand, verdichter,
                 puffer_kwh, isg_unten, netz_w, soc, floor), ein unbekannter Schluessel ist ein Befund; e.kontakt ist ein Kontakt des Geraets (die Formel
                 liest den Schalter, den das Profil schreibt); w (falls da) ein Objekt Schluessel -> Verweis {entity, attribut?, vorgabe: Zahl|null},
                 unbekannter Schluessel = Befund; sonst nur fuehler/decke/platz und Schluessel mit '_' im ziel. Ohne regel: wie V21 (kein Befund).
                 Die Entities in e liest das Geraet nur -- sie zaehlen nie als Schreiber (Ausnahme: e.zaehler_heartbeat, optional, nur counter.*, der
                 Zaehler des Zweigs C -- das Geraet schreibt ihn, er zaehlt fuer zwei Schreiber); die aufgeloesten Entities des Profils zaehlen (V21).
                 UMSCHALTEN_VORLAGEN_V1: geraet.umschalten_vorlagen (optional) = [{titel: Text, md5: 32 Hex klein}] -- die GUI-Vorlagen, deren Formel die
                 App nachbildet (werkzeug/geraet_umschalten.py V4 prueft sie live vor dem Umschalten); jede andere Form ist ein Befund.
ANLAGE_V24 (19.12.2026, YAML-Abbau Schritt 1, Schalter GERAET_OHNE_HA, Rueckweg sed -i 's/^GERAET_OHNE_HA = True/GERAET_OHNE_HA = False/'):
  GERAET_OHNE_HA_V1 -- ein Geraet braucht keine HA-Regel mehr, um erkannt zu werden. (1) Kennung: ein Geraet n wird in schutz.fremd_aus eines
  anderen Geraets ueber eine seiner ha_regel ODER ueber 'geraet:<id von n>' genannt ($fremd_aus, erlaubte Ausnahme 'darf nur AUS schalten');
  pruefe() nimmt in fremd_aus automation.<entity> oder geraet:<id>. (2) 'zwei Steller' entfaellt fuer ha_profil, wenn am Stellweg ein heiles Geraet
  steht -- auch mit ha_regel [] (der Standort sagt damit: keine HA-Regel stellt hier mit; sein Treiber ist der einzige Schreiber). Mit False wie V23.
ANLAGE_V23 (15.12.2026, Paket 13 Bau 2b Strang A, BAU2B_V1 E1/E3/E5/E6, Katalog V37). Vier Schalter oben, je mit Rueckweg in einer Zeile (False = wie V22):
  MERGE_APP_V1   merge_app(basis, overlay, kat=None) -> (merged, befunde), rein (Katalog aus kat oder katalog()): das Overlay der App (ANLAGE_APP_V1,
                 /data/anlage/anlage_app.json) ueber der Basis. Ohne Overlay (None): eine tiefe Kopie, befunde [], json.dumps gleich der Basis. Regeln
                 (BAU2B par. 1): dinge_dazu hinten an dinge (Ding {id, art verbraucher, platz null, text, rollen, kennwerte {}, geraet}; id der Basis,
                 doppelt, platz nicht null, geraet.stellweg nicht null -> Befund, nicht uebernommen); stellwege nur ding_<id> der uebernommenen dinge_dazu
                 und nur Namen, die die Basis nicht hat; ziele je Schluessel nur Werte des Katalogs; einstellungen -> merged['einstellungen'] (nur ids des
                 Katalogs, Zahl im Bereich); app_overlay {stand, md5: md5-8 der Overlay-Bytes} nur mit Overlay. overlay darf dict oder die Bytes der
                 Datei sein (dann md5 genau dieser Bytes; ein dict zaehlt als overlay_bytes(dict) = json ensure_ascii, indent 1, Zeilenende).
                 pruefe_mit(standort, kat=None) -> pruefe() an einem Standort im Speicher (ohne Datei; der Motor: neue Befunde = pruefe_mit(merged) minus
                 pruefe_mit(basis)). MERGE_APP False: merge_app gibt die Basis und mit Overlay den Befund 'abgeschaltet' (der Motor schreibt nie).
  EINSTELLUNG_V1 Katalog einstellungen [{id, gruppe, text, hinweis, einheit, bereich [lo, hi], schritt, vorgabe, rolle, fortgeschritten, leser}]:
                 einstellung(id, lesen=None) -> (wert, quelle): app (anlage.json einstellungen, im Bereich) > rolle (lesen(einstellung_entity(id)) ist
                 eine Zahl im Bereich; lesen darf den Zustand als Text/Zahl oder als Objekt mit state geben; wirft lesen, gilt die Rolle als unlesbar) >
                 vorgabe; ohne lesen keine Rolle. einstellung_entity(id) -> ent(rolle) oder None (keine Rolle, Rolle hier nicht zugeordnet).
                 einstellungen(lesen=None) -> [Katalogfelder + wert, quelle, entity] in der Folge des Katalogs. Unbekannte id -> KeyError; ein
                 kaputter Katalog-Eintrag -> ValueError (pruefe() nennt ihn). EINSTELLUNG False: die Werte der App gelten nicht (pruefe() sagt es).
  GERAET_V2_V1   fassung GERAET_V2 (V1 gilt weiter, ohne die neuen Felder; ein neues Feld in V1 ist ein Befund): ziel einmal {modus empfehlung|
                 start_planen, fertig_bis, dauer_min, kwh, fertig_w, fertig_min} (start_planen: schalten art schalter mit normal an, dauer_min/fertig_w/
                 fertig_min Pflicht); schalten.normal an fuer Schalter; woraus.gern/noetig akku_bis_pct (0..100) und netz_bis_ct je null|Zahl|Verweis.
                 Vorlagen duerfen modi [{id, text, hinweis, setzt {pfad.mit.punkten: wert}}] tragen: modus = Vorschlag tief gemischt mit setzt (als
                 Objekt), der erste ist die Vorgabe und gleich dem Vorschlag; vorlage_modus(vorlage, modus=None) -> dieser Block. GERAET_V2 False:
                 fassung GERAET_V2 ist ein Befund, ein Modus mit GERAET_V2 wird nicht geprueft und vorlage_modus wirft (ValueError).
  OPTIMIERUNG_V1 Katalog ziele.optimierung {werte [kosten, netz], vorgabe kosten, werte_anzeige, werte_hinweis}; ziel('optimierung') ohne
                 Eintrag im Standort kosten (auch an einem Katalog vor V37). OPTIMIERUNG False: ziel('optimierung') immer kosten, pruefe() nennt einen
                 anderen Eintrag des Standorts. Ohne Overlay, ohne einstellungen, ohne die neuen Felder: jede Funktion Ergebnis fuer Ergebnis wie V22.
"""
import contextlib, functools, hashlib, json, math, os, pickle, re, sys, threading, time, unicodedata


def _norm_laden(name='norm'):
    """NORM_V1: basis/norm.py (HAUSBILD_V1: mit name auch hausbild.py) neben dieser Datei -- als Paket-Teil, sonst ueber den Pfad (der Verteiler und Gates laden basis-Dateien per
    Dateipfad, ohne Paket); fehlt die Datei (allein kopiert), None: ohne Normierung im Standort aendert sich nichts, mit ihr nennt pruefe() es."""
    try:
        if name == 'hausbild':
            from . import hausbild as n
        else:
            from . import norm as n
        return n
    except ImportError:
        pass
    import importlib.util as _ilu
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py')
    m = sys.modules.get('es_basis_' + name)
    if m is not None and getattr(m, '__file__', None) == p:
        return m
    if not os.path.isfile(p):
        return None
    sp = _ilu.spec_from_file_location('es_basis_' + name, p)
    m = _ilu.module_from_spec(sp)
    sp.loader.exec_module(m)
    sys.modules['es_basis_' + name] = m
    return m


_norm = _norm_laden()   # NORM_V1: dieselbe Rechnung wie Lesetor und Integration
_hausbild = _norm_laden('hausbild')   # HAUSBILD_V1 (ANLAGE_V39): die Fragen der Einrichtung und ihre Zuordnung; None = allein kopiert (der Rechner braucht sie nicht)


def _ist_norm(x):
    return isinstance(x, str) and (x.startswith('sensor.es_norm_') or x.startswith('binary_sensor.es_norm_'))


VERSION = 'ANLAGE_V53'   # V53 (Paket 62, 26.12.2026): Messwert je Modulflaeche. V52 (26.12.2026): PV_WR_V1 (Wechselrichter je Modulflaeche). V51 (Paket 58): WARMWASSER_PLAN_V1 (geraet.wasser, Vorlage elektroboiler). V50 (Paket 54, 25.12.2026): DACH_NAME_V1 (ein Name je Modulflaeche, nur fuer die Anzeige). V49 (Paket 53, 25.12.2026): KUEHLT_TEXT_V1 (die Waermepumpe kuehlt gerade), GERAET_RUECKFALL_V1 (Laufzeit im Akku), UMBENANNT_V1, TAG_ZEITEN_V1, START_ZEITEN_V1, DRUCK_LESEN_V1. V48 (Paket 51, 24.12.2026): EVCC_AKKU_ALLEIN_V1 (Hausakku ueber evcc auch ohne Wallbox). V47 (Paket 49, 24.12.2026): ZWEI_MARKEN_V1, ZWEI_AKKU_V1, HK_NAME_V1 (zwei Wechselrichter oder Akkus verschiedener Marken), NUR_ZEIGEN_V1 (Feld schutz.nur_zeigen), RUHE_V1 (Ruhezeiten der Waermepumpe). V46 (Paket 48, 24.12.2026): URLAUB_ALLE_V1 (abwesend je Geraetevorlage Pflicht, eid_app fuer die Urlaubsfelder der Integration), ZWEI_WR_V1, EVCC_WELCHER_V1. V45 (Paket 46, 24.12.2026): GRIFF_EVCC_V1 erkennt evcc mitten im Namen, GRIFF_D2_V1 (Griff auf ein Stellglied des Zusatzakkus), EVCC_VORRANG_V1 (Katalog nur_steller). V44 (Paket 45, 23.12.2026): STROMHEIZUNG_V1 (Block waerme am Geraet, schalten art thermostat, ziel absicht am Nachtspeicher), Hausanschluss, Preis nach Uhrzeit. V43 (Paket 44, 23.12.2026): Vorschlaege fuer Fernstart mit Programm, Akku mit einem Wert, Waermepumpe mit Text. V42 (VERBRAUCH_FRAGE_V1, 22.12.2026): antworten im Overlay der App ({frage.<name>: Text}). V41 (VORSCHLAG_FLOTT_V1, 22.12.2026): der Vorschlag rechnet gleich, aber schneller (Suchmuster je Wort gemerkt, Texte je Entity in einem, kandidaten_merken). V40 (ROLLE_LEER_V1, 22.12.2026): rollen {rolle: null} im Overlay der App nimmt die Entity der Basis weg (die Solar-Prognose wechselt ihre Quelle als Ganzes). V39 (HAUSBILD_V1, GERAET_AN_V1, 22.12.2026): nur_gezeigt am Standort und sein Leser; ein Geraet der App haengt sich an ein vorhandenes, gemessenes Ding (dinge_dazu mit an: true), statt es zu verdoppeln. V38 (KENNWERT_ZIEL_V1, 22.12.2026): ein Kennwert speicher, der hier keinen Waermespeicher nennt, und eine Modulflaeche ohne Neigung oder Richtung sind Befunde. V37 (REGLER_ANGABE_V1, PUFFER_LITER_V1, 22.12.2026): regler_angabe() und puffer_faktor() -- Akku-Groesse, Ladeziel der Waermepumpe und Liter des Puffers als Angabe des Standorts statt der Regler und festen Zahlen des Referenzstandorts. V36 (LEISTUNG_V1, BEZUG_V1, 21.12.2026, Heizstab universell): schalten art leistung (stufenlos ueber eine Zahl-Entity), ueberschuss.bezug_zaehlt. V35 (FREMD_NAMEN_V1, 21.12.2026, elf fremde Anlagen und vier Haushalte: 12 von 79 Vorschlaegen falsch): der Vorschlag trennt, was ein Wert selbst heisst und was nur sein Geraet heisst; Teile, Diagnosewerte, Haelften eines Paars und fremde Messgroessen nie vorgewaehlt; ein einzelnes Wort genuegt nicht (genuegt); Felder bekannt_je, gegen_je, gegen_integration, gegen_groesse, geraet_braucht, geraet_nie, eindeutig, richtung, nur_ein_hersteller, integrationen (Katalog V51). V34 (KENNWERTE_APP_V1, 21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): das Overlay der App setzt Kennwerte des Katalogs (Zahl im Bereich) am Ding ihres Platzes. V33 (HAUSHALT_POPUP_V1, 21.12.2026): ziel einmal (start_planen/fernstart) darf anmeldung_helfer (Verweis auf einen Schalter in HA: an = angemeldet, das Geraete-Popup des Standorts; nur mit fertig_bis aus einem input_datetime) und profil (Name des gelernten Profils im Plan) tragen. V32 (GRIFFE_EIGEN_V1, 21.12.2026, Einrichtung der Griffe): am Ding mit Vorlage ersetzen die Griffe des Geraets die der Vorlage. V31 V31 (Paket 29): AKKU_HA_V1-Pruefung, art wp (_wp_fehler, PFLICHT_OHNE_ART_V1, WP_SPERREN_PFLICHT_V1) . V30: V30 (Paket 28, Zusammenfuehrung) = V29 + FERNSTART_V1 (als V28 gebaut, 20.12.2026, HAUSHALT_START_V1): schalten art fernstart (Start-Knopf button/input_button/script, status {entity, bereit, laeuft}), ziel einmal modus fernstart, start_erkennen/anlauf_w (Katalog V46); V27 BETRIEBSART_V1 (Paket 24): schalten art betriebsart (eine Entity select/input_select/water_heater, je Stufe eine Betriebsart); V26 LADEPUNKTE_V1 (Paket 20c): Stellweg auto mit Steller eigen (Katalog eigen_gewaehlt: der eigene Treiber laeuft nur, wenn gewaehlt); V25 . V29 = V28 NORM_V1 + V28 ROLLEN_APP_V1 (Overlay tauscht eine Rolle einzeln, bau/E7); NORM_V1 (Thread Normierung 20.12.): normierung je Rolle, Norm-Entities sensor.es_norm_<schluessel> (basis/norm.py), normiere_zustaende auch in umkehren_zustaende und pruefe_live_voll; V27 BETRIEBSART_V1 (Paket 24): schalten art betriebsart (eine Entity select/input_select/water_heater, je Stufe eine Betriebsart); V26 LADEPUNKTE_V1 (Paket 20c): Stellweg auto mit Steller eigen (Katalog eigen_gewaehlt: der eigene Treiber laeuft nur, wenn gewaehlt); V25
GERAET_OHNE_HA = True   # ANLAGE_V24 GERAET_OHNE_HA_V1: False = wie V23 (Kennung nur ueber ha_regel, 'zwei Steller' nur mit ha_regel) -- Rueckweg sed -i 's/^GERAET_OHNE_HA = True/GERAET_OHNE_HA = False/'
_GERAET_KENNUNG = re.compile(r'^geraet:[a-z0-9_]{1,48}\Z')   # GERAET_OHNE_HA_V1: ein Geraet in schutz.fremd_aus
DACH_NAME = True   # DACH_NAME_V1 (25.12.2026): Kennwerte dach<n>_name am Platz pv; der Motor sagt es unter kann, sonst fragt die Integration keinen Namen
DACH_MESS = True   # PV_SCHNEE_V1 (26.12.2026): Kennwerte dach<n>_mess am Platz pv; der Motor sagt es unter kann, sonst fragt die Integration keinen Messwert je Flaeche
PV_WR = True   # PV_WR_V1 (26.12.2026): Kennwerte dach<n>_wr und wr<k>_{name,kw,mess} am Platz pv; der Motor sagt es unter kann, sonst fragt die Integration keinen Wechselrichter je Flaeche
KENNWERTE_APP = True   # ANLAGE_V34 KENNWERTE_APP_V1: Overlay kennwerte {platz: {kennwert: Zahl}} -- Rueckweg sed -i 's/^KENNWERTE_APP = True/KENNWERTE_APP = False/'
VERKNUEPFT = True   # VERKNUEPFT_V1 (22.12.2026): das Overlay der App setzt auch den Kennwert speicher (wohin ein Erzeuger heizt) -- Rueckweg sed -i 's/^VERKNUEPFT = True/VERKNUEPFT = False/'
ROLLEN_APP = True    # ANLAGE_V28 ROLLEN_APP_V1: das Overlay der App kann die Entity einer Rolle an einem Ding der Basis tauschen -- Rueckweg sed -i 's/^ROLLEN_APP = True/ROLLEN_APP = False/'
MERGE_APP = True     # ANLAGE_V23 MERGE_APP_V1: False = merge_app gibt die Basis (mit Overlay: Befund 'abgeschaltet') -- Rueckweg sed -i 's/^MERGE_APP = True/MERGE_APP = False/'
EINSTELLUNG = True   # ANLAGE_V23 EINSTELLUNG_V1: False = die Werte der App (anlage.json einstellungen) gelten nicht, Rolle > Vorgabe -- Rueckweg sed -i 's/^EINSTELLUNG = True/EINSTELLUNG = False/'
GERAET_V2 = True     # ANLAGE_V23 GERAET_V2_V1: False = fassung GERAET_V2 ist ein Befund (nur GERAET_V1) -- Rueckweg sed -i 's/^GERAET_V2 = True/GERAET_V2 = False/'
OPTIMIERUNG = True   # ANLAGE_V23 OPTIMIERUNG_V1: False = ziel('optimierung') immer kosten -- Rueckweg sed -i 's/^OPTIMIERUNG = True/OPTIMIERUNG = False/'
_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')
_FEST = ('eigen', 'ableitung')         # ANLAGE_V3: feste Namen aus dem Katalog, keine Zuordnung am Standort
_TOT = ('unavailable', 'unknown')      # ANLAGE_V3: so meldet HA eine Entity ohne Wert
_URL = re.compile(r'^https?://[A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]{1,5})?\Z')   # ANLAGE_V4: Basis-URL ohne Pfad und ohne Zugangsdaten
_KLASSEN = ('device_class', 'state_class')   # ANLAGE_V5: die Klassen-Hinweise des Vorschlags
_UML = {0xe4: 'a', 0xf6: 'o', 0xfc: 'u', 0xdf: 'ss'}   # ANLAGE_V5: wie HA eine Kennung aus dem Namen bildet
_C = {}
UMKEHRBAR = ('akku.entlade_w', 'akku.lade_w', 'akku.w_evcc', 'd2.batterie_w', 'netz.w', 'pv.ac_w', 'wp.el_w')   # ANLAGE_V8: alle Leser auf LXC 107 kehren um (UMKEHREN_V1)
NORM = True   # NORM_V1 (ANLAGE_V28): Normierung je Rolle (anlage.json normierung). Rueckweg: sed -i 's/^NORM = True/NORM = False/' basis/anlage.py (beide Kopien)
NORM_KANDIDATEN = True   # NORM_EINRICHTUNG_V1: Kandidaten mit umrechenbarer Einheit (kW fuer eine W-Rolle) statt verworfen. Rueckweg: sed -i 's/^NORM_KANDIDATEN = True/NORM_KANDIDATEN = False/' basis/anlage.py
UMKEHREN_FREI = ('wp.el_w',)   # ANLAGE_V8: nur diese erlaubt pruefe() heute -- HA liest die anderen roh (Vorlagen hausverbrauch_ac/energie -> haus.grundlast_kw, Stopp-Vorlagen, Waechter, Automation; Zweitpruefer e2311b); wp.el_w nimmt ueberall den Betrag. Frei nach U8c-2 und einem Scan von /config
_STANDORT_SCHLUESSEL = ('version', 'standort', 'dinge', 'zuordnung', 'bausteine', 'ziele', 'adressen', 'bekannt', 'umkehren', 'entwurf', 'ohne_vorlage', 'stellwege', 'nicht_scharf', 'stellen_sperre', 'einstellungen', 'app_overlay', 'normierung', 'fehlt_hier', 'antworten', 'nur_gezeigt', 'kennwerte_geaendert')   # KENNWERT_WEG_V1: kennwerte_geaendert (nur im Entwurf); ANTWORTEN_V1: antworten (nur fuer die Einrichtung, kein Rechenweg liest sie); FEHLT_HIER_V1: fehlt_hier; V23: einstellungen, app_overlay (MERGE_APP_V1); ANLAGE_V8 (V20: der Stellweg je Ding steht im Ding; stellen_sperre = STELLEN_SPERRE_V1); V13: ohne_vorlage; V14: stellwege; V19: nicht_scharf
_EINSEITIG = {'pv.w': 'PV ist einseitig -- Verteiler, zeitreihe und lernen rechnen sie nur positiv; ein Zaehler, der PV negativ misst, gehoert in HA korrigiert'}


class RolleFehlt(LookupError):
    """Die Rolle ist an diesem Standort nicht zugeordnet (Geraet nicht vorhanden)."""


def ordner():
    return os.environ.get('ANLAGE_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'anlage')


def _lade(name):
    p = os.path.join(ordner(), name)
    x = _C.get(p)   # ein anderer Faden darf _C jederzeit leeren (neu_laden)
    if x is None:
        try:
            with open(p, encoding='utf-8') as f:
                x = json.load(f)
            if name == 'anlage.json': x = _rollen_aus_text(x)   # KUEHLT_TEXT_V1
            _C[p] = x
        except FileNotFoundError:
            raise FileNotFoundError('anlage: %s fehlt -- ohne Katalog und Zuordnung kennt der Rechner keine Entity' % p) from None
    return x


KUEHLT_TEXT = True   # KUEHLT_TEXT_V1 (24.12.2026) -- Rueckweg: sed -i 's/^KUEHLT_TEXT = True/KUEHLT_TEXT = False/' basis/anlage.py


def _rollen_aus_text(s):
    """KUEHLT_TEXT_V1: die Rollen, die der Text des Verdichters von selbst hergibt (norm.rollen_aus_text); das Lesetor rechnet dieselben (KUEHLT_TOR_V1)."""
    if not KUEHLT_TEXT or not NORM or _norm is None or not isinstance(s, dict) or not isinstance(s.get('normierung'), dict): return s
    try:
        return _norm.rollen_aus_text(s, katalog())
    except Exception:   # ohne Katalog
        return s


def katalog():
    return _lade('katalog.json')


# UMBENANNT_V1 (24.12.2026): heisst ein Messwert in Home Assistant anders, zieht der Standort nach. Nur sensor und binary_sensor: die kann niemand stellen, also haelt die App nichts an ihnen
UMBENANNT_DOMAENEN = ('sensor', 'binary_sensor')
_UMB = re.compile(r'(?:%s)\.[a-z0-9_]+\Z' % '|'.join(UMBENANNT_DOMAENEN))
_NAME = re.compile(r'[a-z_]+\.[a-z0-9_]+\Z')
_NAMEN = re.compile(r'[a-z_]+\.[a-z0-9_]+(?:,[a-z_]+\.[a-z0-9_]+)+\Z')


def _namen_gehen(x, tun):
    """UMBENANNT_V1: x mit tun(Text) auf jedem Text, auch auf den Schluesseln und auf jedem Namen einer Liste mit Komma (dach<n>_mess). Neu gebaut, x bleibt."""
    if isinstance(x, str) and _NAMEN.match(x):
        return ','.join(tun(t) for t in x.split(','))
    if isinstance(x, dict):
        return {(tun(k) if isinstance(k, str) else k): _namen_gehen(v, tun) for k, v in x.items()}
    return [_namen_gehen(v, tun) for v in x] if isinstance(x, list) else tun(x) if isinstance(x, str) else x


def namen_im_standort(S, alle=False):
    """UMBENANNT_V1, rein: die Messwerte (sensor, binary_sensor), die ein Standort, Overlay oder Entwurf nennt; nie die eigenen Norm-Entities. alle: jeder Text in der Form domain.name."""
    L = set()
    _namen_gehen(S, lambda t: (L.add(t) if (_NAME if alle else _UMB).match(t) and not _ist_norm(t) else None, t)[1])
    return L


def umbenannt(S, namen):
    """UMBENANNT_V1, rein: S mit den neuen Namen {alt: neu}. Nur ganze Namen, nie ein Teil davon (sensor.netz laesst sensor.netz_2 in Ruhe), alle in einem Zug (a -> b und b -> a tauschen)."""
    return _namen_gehen(S, lambda t: namen.get(t, t))


def umbenannt_plan(belegt, namen):
    """UMBENANNT_V1, rein: belegt = die Namen, die der Standort heute nennt (alle Domaenen). -> ({alt: neu}, die gehen, {alt: Grund}, die nicht gehen). Was der Standort nicht nennt, zaehlt nicht.
    Ein neuer Name, den der Standort schon nennt, geht nie -- auch nicht, wenn zwei ihre Namen tauschen: kaeme derselbe Auftrag noch einmal (Antwort verloren), tauschte er zurueck. So aendert
    jeder Auftrag beim zweiten Mal nichts mehr."""
    gut, offen = {}, {}
    for a, n in sorted(namen.items()):
        if a not in belegt or a == n:
            continue
        if not (_UMB.match(a) and _UMB.match(n) and a.split('.')[0] == n.split('.')[0]) or _ist_norm(a) or _ist_norm(n):
            offen[a] = 'stellt'
        else:
            gut[a] = n
    for a in [a for a, n in gut.items() if n in belegt or list(gut.values()).count(n) > 1]:
        offen[a] = 'belegt'
    return {a: n for a, n in gut.items() if a not in offen}, offen


def standort():
    """Der Standort, wie die Leser ihn sehen. ANLAGE_V7: mit dinge traegt er die daraus gebildete zuordnung (eine daneben gilt nicht)."""
    s = _lade('anlage.json')
    if _entwurf(s):   # ANLAGE_V8: Entwurf-Sperre -- ent(), liste(), hat() ... werfen mit Grund statt 'Rolle fehlt'
        raise ValueError('anlage: ' + ENTWURF_TEXT)
    if isinstance(s, dict) and 'dinge' in s:
        return dict(s, zuordnung=_dinge_stand()[0])
    return s


def neu_laden():
    _C.clear()


def _arten():
    a = katalog().get('arten')
    return a if isinstance(a, dict) else {}


def _plaetze():
    p = katalog().get('plaetze')
    return p if isinstance(p, dict) else {}


def _schluessel_je_feld():
    """ANLAGE_V7: {(art, platz, feld): schluessel} aus den Rollen des Katalogs (ein doppeltes Tripel meldet pruefe_arten; hier gilt das erste)."""
    r = {}
    for k, e in sorted(katalog()['eintraege'].items()):
        if e.get('gruppe') == 'rolle' and all(isinstance(e.get(x), str) for x in ('art', 'platz', 'feld')):
            r.setdefault((e['art'], e['platz'], e['feld']), k)
    return r


_DING_SCHLUESSEL = ('id', 'art', 'platz', 'text', 'rollen', 'kennwerte', 'stellweg', 'geraet')   # ein verschriebener Schluessel (plaz) darf nie still 'Ding ohne Platz' werden; geraet: GERAET_V1 (ANLAGE_V21)


def _dinge_lesen(s):
    """ANLAGE_V7: anlage.json mit dinge -> (zuordnung, dinge, fehler). Ein fehlerhaftes Ding traegt nichts bei (seine Rollen sind dann
    nicht zugeordnet), eine Rolle in zwei Dingen gilt in keinem. Form und Domain der Entities prueft pruefe() an der Zuordnung wie bisher."""
    roh = s.get('dinge')
    if not isinstance(roh, list):
        return {}, [], ['dinge: %s statt [{id, art, rollen}, ...]' % type(roh).__name__]
    if _entwurf(s):   # ANLAGE_V8: Entwurf-Sperre -- kein Leser rechnet mit einem ungeprueften Entwurf
        return {}, [], [ENTWURF_TEXT]
    A = _arten(); PL = _plaetze(); S = _schluessel_je_feld(); K = katalog()['eintraege']
    f = []; Z = {}; D = []; quelle = {}; doppelt = set(); ids = set()
    for i, d in enumerate(roh):
        if not isinstance(d, dict):
            f.append('Ding #%d: %s statt {id, art, rollen}' % (i + 1, type(d).__name__))
            continue
        n = d.get('id')
        if not isinstance(n, str) or not n.strip():
            f.append('Ding #%d: ohne id' % (i + 1))
            continue
        if n in ids:
            f.append('Ding %s: id doppelt' % n)
            continue
        ids.add(n)
        fremd = sorted(str(x) for x in d if x not in _DING_SCHLUESSEL)
        if fremd:
            f.append('Ding %s: unbekannte Schluessel %s (erlaubt: %s)' % (n, ', '.join(fremd), ', '.join(_DING_SCHLUESSEL)))
            continue
        if 'platz' not in d:
            f.append('Ding %s: platz fehlt (ein Ding ohne Platz traegt ausdruecklich platz null)' % n)
            continue
        art = d.get('art')
        if not isinstance(art, str) or not isinstance(A.get(art), dict):
            f.append('Ding %s: Art %r steht nicht im Katalog' % (n, art))
            continue
        platz = d.get('platz')
        if platz is not None and (not isinstance(platz, str) or not isinstance(PL.get(platz), dict)):
            f.append('Ding %s: Platz %r steht nicht im Katalog' % (n, platz))
            continue
        if platz is not None and PL[platz].get('art') != art:
            f.append('Ding %s: Platz %s gehoert zur Art %s, nicht %s' % (n, platz, PL[platz].get('art'), art))
            continue
        R = d.get('rollen', {})
        if not isinstance(R, dict):
            f.append('Ding %s: rollen %s statt {feld: entity_id}' % (n, type(R).__name__))
            continue
        kw = d.get('kennwerte', {})
        if not isinstance(kw, dict) or not all(isinstance(x, str) and x.strip() for x in kw):
            f.append('Ding %s: kennwerte %s statt {name: wert}' % (n, type(kw).__name__))
            continue
        felder = A[art].get('felder')
        felder = felder if isinstance(felder, dict) else {}
        gut = {}
        for feld in sorted(R, key=str):
            if feld not in felder:
                f.append('Ding %s: Feld %r kennt der Katalog fuer die Art %s nicht' % (n, feld, art))
                continue
            w = R[feld]
            gut[feld] = list(w) if isinstance(w, list) else w
            if platz is None:
                continue
            k = S.get((art, platz, feld))
            if k is None:
                f.append('Ding %s: Feld %s hat am Platz %s keinen Schluessel (kein Leser)' % (n, feld, platz))
                continue
            if k in quelle:
                if K[k].get('liste') and isinstance(w, list) and isinstance(Z.get(k), list) and k not in doppelt:
                    Z[k] = Z[k] + list(w)
                else:
                    doppelt.add(k)
                quelle[k].append(n)
            else:
                Z[k] = list(w) if isinstance(w, list) else w
                quelle[k] = [n]
        D.append({'id': n, 'art': art, 'platz': platz, 'text': str(d.get('text') or ''), 'rollen': gut, 'kennwerte': dict(kw)})
        if 'stellweg' in d:   # ANLAGE_V20 STELLWEG_DING_V1: roh -- die Form prueft _stellweg_ding_fehler (ein kaputter Stellweg nimmt dem Ding nie seine Messwerte)
            D[-1]['stellweg'] = json.loads(json.dumps(d['stellweg']))
        if 'geraet' in d:   # ANLAGE_V21 GERAET_V1: roh -- die Form prueft _geraete_stand (ein kaputtes Geraet nimmt dem Ding nie seine Messwerte)
            D[-1]['geraet'] = json.loads(json.dumps(d['geraet']))
    for k in sorted(doppelt):
        Z.pop(k, None)
        f.append('Rolle %s in zwei Dingen (%s) -- sie gilt in keinem' % (k, ', '.join(quelle[k])))
    return Z, D, f


ENTWURF_TEXT = 'Entwurf, nicht uebernommen: anlage.json traegt "entwurf" (aus der Einrichtung) -- erst pruefen und uebernehmen'


def _entwurf(s):
    """ANLAGE_V8: traegt der Standort die Marke eines Entwurfs? ("entwurf" vorhanden und nicht false)"""
    return isinstance(s, dict) and 'entwurf' in s and s['entwurf'] is not False


def _dinge_stand():
    """ANLAGE_V7: (zuordnung, dinge, fehler) dieses Standorts aus seinen dinge, einmal je Laden gerechnet."""
    p = ('dinge', os.path.join(ordner(), 'anlage.json'))
    if p not in _C:
        _C[p] = _dinge_lesen(_lade('anlage.json'))
    return _C[p]


def dinge_aus_zuordnung(zuordnung):
    """ANLAGE_V7: {schluessel: entity_id | [..]} -> [Ding, ...]: je Platz des Katalogs, an dem mindestens eine Rolle zugeordnet ist, ein
    Ding (id = Platz, text = Text des Platzes), in der Reihenfolge der plaetze im Katalog. Was keine Rolle mit art/platz/feld ist
    (fremder Schluessel, eigen, ableitung, null), traegt nichts bei -- der Aufrufer prueft den Rueckweg (Werkzeug dinge_bilden.py)."""
    PL = _plaetze(); K = katalog()['eintraege']; je = {}
    for k in sorted(zuordnung, key=str):
        e = K.get(k); w = zuordnung[k]
        if isinstance(e, dict) and e.get('gruppe') == 'rolle' and isinstance(e.get('feld'), str) and isinstance(PL.get(e.get('platz')), dict) and w is not None:
            je.setdefault(e['platz'], {})[e['feld']] = list(w) if isinstance(w, list) else w
    return [{'id': p, 'art': PL[p].get('art'), 'platz': p, 'text': str(PL[p].get('text') or ''), 'rollen': je[p], 'kennwerte': {}} for p in PL if p in je]


def dinge(art=None):
    """ANLAGE_V7: die Dinge dieses Standorts -> [{'id', 'art', 'platz', 'text', 'rollen': {feld: entity_id | [..]}, 'kennwerte': {}}, ...]
    in der Reihenfolge des Standorts; mit art nur die einer Art. KeyError bei unbekannter Art (nicht im Katalog), ValueError bei
    fehlerhaften dinge (pruefe() nennt sie alle). Ein Standort mit zuordnung (V6): die Dinge aus dinge_aus_zuordnung()."""
    if art is not None and art not in _arten():
        raise KeyError('anlage: unbekannte Art %r (nicht im Katalog)' % art)
    s = _lade('anlage.json')
    if _entwurf(s):   # ANLAGE_V8: auch in der alten Form (zuordnung)
        raise ValueError('anlage: ' + ENTWURF_TEXT)
    if isinstance(s, dict) and 'dinge' in s:
        z, D, f = _dinge_stand()
        if f:
            raise ValueError('anlage: dinge fehlerhaft -- %s' % '; '.join(f[:3]))
    else:
        if not (isinstance(s, dict) and isinstance(s.get('zuordnung'), dict)):
            raise ValueError('anlage: der Standort traegt weder dinge noch zuordnung')
        D = dinge_aus_zuordnung(s['zuordnung'])
    return [dict(d, rollen=dict(d['rollen']), kennwerte=dict(d['kennwerte']), **({'stellweg': json.loads(json.dumps(d['stellweg']))} if 'stellweg' in d else {}),
                 **({'geraet': json.loads(json.dumps(d['geraet']))} if 'geraet' in d else {}))   # ANLAGE_V20: Kopie; ANLAGE_V21: auch geraet
            for d in D if art is None or d['art'] == art]


def hat_art(art):
    """ANLAGE_V7: hat dieser Standort mindestens ein Ding dieser Art? KeyError bei unbekannter Art, ValueError bei fehlerhaften dinge."""
    return bool(dinge(art))


def hat_platz(platz):
    """ANLAGE_V7: steht an diesem Platz des heutigen Rechners ein Ding? KeyError bei unbekanntem Platz, ValueError bei fehlerhaften dinge."""
    if platz not in _plaetze():
        raise KeyError('anlage: unbekannter Platz %r (nicht im Katalog)' % platz)
    return any(d['platz'] == platz for d in dinge())


def _pflicht_hier(e):
    """ANLAGE_V7: Pflicht gilt je Ding -- bei einem Standort aus Dingen nur, wenn ein Ding am Platz der Rolle steht (eine Rolle ohne
    platz bleibt Pflicht); bei einem Standort mit zuordnung immer (wie V6)."""
    s = _lade('anlage.json')
    if not (isinstance(s, dict) and 'dinge' in s) or not isinstance(e.get('platz'), str):
        return True
    return any(d['platz'] == e['platz'] for d in _dinge_stand()[1])


def _pruefe_dinge():
    """ANLAGE_V7: -> die Fehler in dinge (leer bei einem Standort mit zuordnung)."""
    s = _lade('anlage.json')
    if not (isinstance(s, dict) and 'dinge' in s):
        return []
    f = list(_dinge_stand()[2])
    if 'zuordnung' in s:
        f.append('zuordnung neben dinge: die Zuordnung gilt nicht (eine Wahrheit: die Dinge)')
    return f


def pruefe_arten():
    """ANLAGE_V7: -> Liste der Fehler in arten, plaetze und den Feldern art/platz/feld der Rollen (leer = gut; ein Katalog ohne arten ist
    gueltig, dann kennt er keine Dinge)."""
    kat = katalog()
    if 'arten' not in kat and 'plaetze' not in kat and not any(x in e for e in kat['eintraege'].values() for x in ('art', 'platz', 'feld')):
        return []
    f = []
    A = kat.get('arten'); PL = kat.get('plaetze')
    if not isinstance(A, dict):
        f.append('arten: %s statt {name: {text, felder}}' % type(A).__name__); A = {}
    if not isinstance(PL, dict):
        f.append('plaetze: %s statt {name: {art, text}}' % type(PL).__name__); PL = {}
    for a in sorted(A, key=str):
        x = A[a]
        if not isinstance(x, dict) or not isinstance(x.get('text'), str) or not x['text'].strip():
            f.append('arten %s: ohne text' % a)
            continue
        if not isinstance(x.get('felder'), dict):
            f.append('arten %s: felder %s statt {feld: {einheit, text}}' % (a, type(x.get('felder')).__name__))
            continue
        if 'kern' in x and not isinstance(x['kern'], bool):
            f.append('arten %s: kern %r statt true/false' % (a, x['kern']))
        for n in sorted(x['felder'], key=str):
            fd = x['felder'][n]
            if not isinstance(fd, dict) or 'einheit' not in fd or not (fd['einheit'] is None or isinstance(fd['einheit'], str)) or not isinstance(fd.get('text'), str) or not fd['text'].strip():
                f.append('arten %s Feld %s: statt {einheit, text}' % (a, n))
    for p in sorted(PL, key=str):
        x = PL[p]
        if not isinstance(x, dict) or not isinstance(x.get('text'), str) or not x['text'].strip():
            f.append('plaetze %s: ohne text' % p)
        elif x.get('art') not in A:
            f.append('plaetze %s: Art %r steht nicht unter arten' % (p, x.get('art')))
        if isinstance(x, dict) and 'erkannt' in x:   # PLATZ_ERKANNT_V1
            d = x['erkannt']
            if not isinstance(d, dict) or not set(d) & {'integration', 'geraet', 'wert'} or set(d) - {'integration', 'geraet', 'wert', 'gegen'} or any(not isinstance(w, str) or not _gruppen([w]) for w in d.values()):
                f.append('plaetze %s: erkannt %r statt {integration, geraet, wert, gegen: Text}' % (p, d))
    tripel = {}; benutzt = set(); felder_benutzt = set()
    for k, e in sorted(kat['eintraege'].items()):
        hat_ = [x for x in ('art', 'platz', 'feld') if x in e]
        if e.get('gruppe') != 'rolle':
            if hat_:
                f.append('%s: %s nur fuer die Gruppe rolle' % (k, '/'.join(hat_)))
            continue
        if len(hat_) < 3:
            f.append('%s: ohne %s' % (k, '/'.join(x for x in ('art', 'platz', 'feld') if x not in e)))
            continue
        a, p, n = e['art'], e['platz'], e['feld']
        fa = A.get(a) if isinstance(a, str) else None
        fa = fa.get('felder') if isinstance(fa, dict) and isinstance(fa.get('felder'), dict) else None
        if fa is None:
            f.append('%s: art %r steht nicht unter arten' % (k, a))
            continue
        if not isinstance(p, str) or not isinstance(PL.get(p), dict):
            f.append('%s: platz %r steht nicht unter plaetze' % (k, p))
            continue
        if PL[p].get('art') != a:
            f.append('%s: platz %s gehoert zur Art %s, die Rolle nennt %s' % (k, p, PL[p].get('art'), a))
            continue
        if not isinstance(n, str) or not isinstance(fa.get(n), dict):
            f.append('%s: feld %r kennt die Art %s nicht' % (k, n, a))
            continue
        benutzt.add(p); felder_benutzt.add((a, n))
        if fa[n].get('einheit') != e.get('einheit'):
            f.append('%s: einheit %r, das Feld %s der Art %s nennt %r' % (k, e.get('einheit'), n, a, fa[n].get('einheit')))
        if bool(fa[n].get('liste')) != bool(e.get('liste')):
            f.append('%s: liste %r, das Feld %s der Art %s nennt %r' % (k, bool(e.get('liste')), n, a, bool(fa[n].get('liste'))))
        if (a, p, n) in tripel:
            f.append('%s und %s: dasselbe Feld %s am Platz %s' % (tripel[(a, p, n)], k, n, p))
        tripel[(a, p, n)] = k
    for p in sorted(PL, key=str):
        if isinstance(PL[p], dict) and PL[p].get('art') in A and p not in benutzt:
            f.append('plaetze %s: keine Rolle nennt ihn' % p)
    for a in sorted(A, key=str):
        if isinstance(A[a], dict) and isinstance(A[a].get('felder'), dict):
            for n in sorted(A[a]['felder'], key=str):
                if isinstance(A[a]['felder'][n], dict) and (a, n) not in felder_benutzt:
                    f.append('arten %s Feld %s: keine Rolle nennt es' % (a, n))
    return f


def _wirksam(schluessel, e, z):
    """ANLAGE_V3: die Entity des Schluessels an diesem Standort (None = Rolle nicht zugeordnet); eigen und ableitung immer aus dem Katalog."""
    return z[schluessel] if schluessel in z and e.get('gruppe') not in _FEST else e.get('eid')


def ent(schluessel):
    """Schluessel -> entity_id. KeyError bei unbekanntem Schluessel, RolleFehlt bei einer Rolle ohne Zuordnung."""
    e = katalog()['eintraege'].get(schluessel)
    if e is None:
        raise KeyError('anlage: unbekannter Schluessel %r (nicht im Katalog)' % schluessel)
    if e.get('liste'):   # ANLAGE_V4
        raise KeyError('anlage: %s ist eine Listen-Rolle -- liste() fragen, nicht ent()' % schluessel)
    w = _wirksam(schluessel, e, standort().get('zuordnung') or {})
    if w is None:
        w = _ersatz_rolle(schluessel, e, standort().get('zuordnung') or {})   # FEHLT_HIER_V1
    if w is None:
        raise RolleFehlt('anlage: Rolle %s ist hier nicht zugeordnet (%s)' % (schluessel, e.get('text', '')))
    return w


FEHLT_HIER = True   # FEHLT_HIER_V1 (21.12.2026, Uebernehmen lehnte drei von vier Haushalten ab) -- Rueckweg: sed -i 's/^FEHLT_HIER = True/FEHLT_HIER = False/' basis/anlage.py


def fehlt_hier(schluessel=None):
    """FEHLT_HIER_V1: die Pflicht-Rollen, die es an diesem Standort ausdruecklich nicht gibt ("Gibt es bei mir nicht" in der Einrichtung, Eintrag
    fehlt_hier = [schluessel, ...]) -> set, bzw. mit schluessel: True/False. Nur Rollen, ohne die der Plan rechnet (Katalog-Feld fehlt) und die nicht
    zugeordnet sind (eine Zuordnung geht vor). Wirft nie."""
    R = set()
    if FEHLT_HIER:
        try:
            s = standort(); L = s.get('fehlt_hier'); Z = s.get('zuordnung') or {}
            K = katalog()['eintraege']
            R = {k for k in (L if isinstance(L, list) else []) if isinstance(k, str) and _fehlt_geht(K.get(k), Z) and _wirksam(k, K[k], Z) is None}
        except (KeyError, ValueError):
            R = set()
    return R if schluessel is None else schluessel in R


def _ersatz_wert(e, z):
    """FEHLT_HIER_V1: die Entity der ersten zugeordneten Rolle aus fehlt.ersatz, sonst None."""
    K = katalog()['eintraege']
    return next((w for w in (_wirksam(x, K.get(x) or {}, z) for x in (e.get('fehlt') or {}).get('ersatz') or []) if isinstance(w, str)), None)


def _fehlt_geht(e, z):
    """FEHLT_HIER_V1: darf die Rolle e an diesem Standort (Zuordnung z) fehlen? Katalog-Feld fehlt = {folge: Text, ersatz: [rolle, ...], ohne_platz}: ohne_platz
    immer = ohne sie rechnet der Plan nicht, in der Einrichtung faellt ihr ganzer Platz weg; ohne_ersatz = ebenso, wenn auch keine Ersatz-Rolle da ist."""
    if not isinstance(e, dict) or e.get('gruppe') != 'rolle' or not isinstance(e.get('fehlt'), dict):
        return False
    o = e['fehlt'].get('ohne_platz')
    return o is None or (o == 'ohne_ersatz' and _ersatz_wert(e, z) is not None)


def _ersatz_rolle(schluessel, e, z):
    """FEHLT_HIER_V1: fehlt die Rolle hier ausdruecklich, die Entity ihrer ersten Ersatz-Rolle (Raum statt Mittel, Puffer Mitte statt unten), sonst None."""
    return _ersatz_wert(e, z) if fehlt_hier(schluessel) else None


NUR_GEZEIGT_KLASSEN = ('quelle', 'wandler', 'speicher', 'verbraucher')


def nur_gezeigt():
    """HAUSBILD_V1 (22.12.2026): was der Haushalt hat, die App aber weder plant noch schaltet (Gasheizung, Ofen im Raum, Heizstab mit Thermostat, Auto am Ladekabel ohne
    Messung) -> [{'id', 'name', 'nach': [ids], 'von': [ids], 'grund', 'haelt', 'klasse', 'strom'}], leer ohne Eintrag. id, nach und von nennen den Kasten im Bild; ein Ding des Standorts traegt
    dieselbe id. von: was die App plant oder schaltet und in diesen Kasten heizt (sein Weg im Plan geht daran vorbei). haelt: er haelt, wohin er liefert, von selbst warm -- fuer diesen Speicher meldet der Plan weder Reichweite noch Luecke. strom: er zieht aus dem Hausnetz.
    Wirft nie; kaputte Eintraege nennt pruefe()."""
    try:
        return nur_gezeigt_aus(standort())
    except (OSError, ValueError):
        return []


def nur_gezeigt_aus(S, roh=False):
    """HAUSBILD_V1: dasselbe aus einem Standort (Woerterbuch), ohne Datei. Rein. WORT_V2 (22.12.2026): Name und Grund mit den heutigen Woertern, auch wenn der Standort aelter ist.
    roh: wie gespeichert -- so fragt eine Integration bis 1.41.0, die die alten Woerter noch woertlich vergleicht (die neue rechnet selbst um)."""
    L = (S or {}).get('nur_gezeigt')
    L = [json.loads(json.dumps(x)) for x in L if not _gezeigt_fehler(x)] if isinstance(L, list) else []
    HB = _norm_laden('hausbild') if L else None
    return [dict(x, name=HB.heutig(x['name']), grund=HB.heutig(x['grund'])) for x in L] if HB is not None and hasattr(HB, 'heutig') and not roh else L


def _gezeigt_fehler(x):
    """HAUSBILD_V1: -> None oder was an einem Eintrag von nur_gezeigt nicht stimmt."""
    if not isinstance(x, dict) or set(x) != {'id', 'name', 'nach', 'von', 'grund', 'haelt', 'klasse', 'strom'}:
        return 'erwartet sind genau id, name, nach, von, grund, haelt, klasse, strom'
    if any(not isinstance(x[k], str) or not x[k].strip() for k in ('id', 'name', 'grund')) or not re.fullmatch(r'[a-z0-9_]{1,40}', x['id']):
        return 'id, name und grund sind Texte (id aus a-z, 0-9, _)'
    if any(not isinstance(x[k], list) or any(not isinstance(y, str) for y in x[k]) for k in ('nach', 'von')) or not isinstance(x['haelt'], bool) or not isinstance(x['strom'], bool):
        return 'nach und von sind Listen von ids, haelt und strom sind true oder false'
    return None if x['klasse'] in NUR_GEZEIGT_KLASSEN else 'klasse %r statt %s' % (x['klasse'], '/'.join(NUR_GEZEIGT_KLASSEN))


def _pruefe_gezeigt():
    """HAUSBILD_V1: -> Befunde im Eintrag nur_gezeigt des Standorts: die Form, doppelte Eintraege, und was zugleich im Plan steht (geplant oder nur gezeigt, nie beides)."""
    S = standort(); L = S.get('nur_gezeigt')
    if L is None:
        return []
    if not isinstance(L, list):
        return ['nur_gezeigt: %s statt [Eintrag, ...]' % type(L).__name__]
    f = ['nur_gezeigt %s: %s' % ((x.get('id') if isinstance(x, dict) else None) or i, _gezeigt_fehler(x)) for i, x in enumerate(L) if _gezeigt_fehler(x)]
    ids = [x['id'] for x in L if isinstance(x, dict) and isinstance(x.get('id'), str)]
    da = {d.get(k) for d in S.get('dinge') or [] if isinstance(d, dict) for k in ('id', 'platz')}
    return f + ['nur_gezeigt %s: steht zweimal da' % i for i in sorted({i for i in ids if ids.count(i) > 1})] + ['nur_gezeigt %s: steht zugleich als Ding im Plan' % i for i in sorted(set(ids) & da)]


def _pruefe_fehlt():
    """FEHLT_HIER_V1: -> Fehler im Katalog-Feld fehlt und im Eintrag fehlt_hier des Standorts."""
    f = []
    K = katalog()['eintraege']
    for k, e in sorted(K.items()):
        if 'fehlt' not in e:
            continue
        x = e['fehlt']
        if e.get('gruppe') != 'rolle' or not isinstance(x, dict) or set(x) - {'folge', 'ersatz', 'ohne_platz'} or not isinstance(x.get('folge'), str) or not x['folge'].strip():
            f.append('%s: fehlt %r statt {folge: Text, ersatz: [Rolle, ...], ohne_platz: immer/ohne_ersatz} an einer Rolle' % (k, x)); continue
        if x.get('ohne_platz') not in (None, 'immer', 'ohne_ersatz') or (x.get('ohne_platz') == 'ohne_ersatz' and not x.get('ersatz')):
            f.append('%s: fehlt.ohne_platz %r statt immer/ohne_ersatz (dann mit ersatz)' % (k, x['ohne_platz']))
        ers = x.get('ersatz', [])
        if not isinstance(ers, list) or any((K.get(y) or {}).get('gruppe') != 'rolle' or K[y].get('liste') or K[y].get('einheit') != e.get('einheit') or y == k for y in ers if isinstance(y, str)) or any(not isinstance(y, str) for y in ers):
            f.append('%s: fehlt.ersatz %r nennt nicht nur andere Einzel-Rollen gleicher Einheit' % (k, ers))
    AW = standort().get('antworten')   # ANTWORTEN_V1
    if AW is not None and not (isinstance(AW, dict) and all(isinstance(k, str) and isinstance(w, str) for k, w in AW.items())):
        f.append('antworten: %s statt {frage: antwort} (Texte)' % type(AW).__name__)
    L = standort().get('fehlt_hier')
    if L is None:
        return f
    if not isinstance(L, list) or any(not isinstance(k, str) for k in L) or len(set(L)) != len(L):
        return f + ['fehlt_hier: %r statt [Schluessel, ...]' % (L,)]
    for k in L:
        if k not in K:
            f.append('fehlt_hier %s: nicht im Katalog' % k)
        elif not _fehlt_geht(K[k], standort().get('zuordnung') or {}) and _wirksam(k, K[k], standort().get('zuordnung') or {}) is None:
            f.append('fehlt_hier %s: ohne diese Rolle rechnet die Steuerung nicht' % k)
    return f


def liste(schluessel):
    """ANLAGE_V4: Listen-Rolle -> [entity_id, ...] in der Reihenfolge des Standorts (leer = der Standort hat keine). KeyError bei
    unbekanntem Schluessel oder einer Einzel-Rolle, RolleFehlt ohne Zuordnung oder wenn die Zuordnung keine Liste ist."""
    e = katalog()['eintraege'].get(schluessel)
    if e is None:
        raise KeyError('anlage: unbekannter Schluessel %r (nicht im Katalog)' % schluessel)
    if not e.get('liste'):
        raise KeyError('anlage: %s ist keine Listen-Rolle -- ent() fragen, nicht liste()' % schluessel)
    w = (standort().get('zuordnung') or {}).get(schluessel)
    if not isinstance(w, list):
        raise RolleFehlt('anlage: Listen-Rolle %s ist hier nicht zugeordnet (%s)' % (schluessel, e.get('text', '')))
    return list(w)


def adresse(name):
    """ANLAGE_V4: Basis-URL eines Geraets an diesem Standort ('http://host[:port]'). KeyError bei unbekanntem Namen (nicht im Katalog),
    RolleFehlt ohne Eintrag am Standort oder wenn der Eintrag keine Adresse ist (dann scheitert der Leser wie an einem toten Geraet)."""
    if name not in (katalog().get('adressen') or {}):
        raise KeyError('anlage: unbekannte Adresse %r (nicht im Katalog)' % name)
    w = (standort().get('adressen') or {}).get(name)
    if not isinstance(w, str) or not _URL.match(w):
        raise RolleFehlt('anlage: Adresse %s ist hier nicht eingetragen (%s)' % (name, (katalog()['adressen'][name] or {}).get('text', '')))
    return w


def ziel(name):
    """ANLAGE_V4: das Ziel dieses Standorts (anlage.json ziele) oder die Vorgabe des Katalogs. KeyError bei unbekanntem Namen;
    ValueError bei einem Wert, den der Rechner nicht umsetzt -- nie ein stiller Rueckfall auf die Vorgabe."""
    if name == OPTIMIERUNG_ZIEL and not OPTIMIERUNG:   # ANLAGE_V23 OPTIMIERUNG_V1 abgeschaltet: wie vor V23 (pruefe() nennt einen anderen Eintrag)
        return OPTIMIERUNG_VORGABE
    z = (katalog().get('ziele') or {}).get(name)
    if z is None:
        if name == OPTIMIERUNG_ZIEL and OPTIMIERUNG_ZIEL not in (standort().get('ziele') or {}):   # V23: ein Katalog vor V37 kennt das Ziel nicht -- ohne Eintrag gilt die Vorgabe
            return OPTIMIERUNG_VORGABE
        raise KeyError('anlage: unbekanntes Ziel %r (nicht im Katalog)' % name)
    s = standort().get('ziele') or {}
    w = s[name] if name in s else z.get('vorgabe')
    if w not in (z.get('werte') or []):
        raise ValueError('anlage: Ziel %s = %r ist nicht umgesetzt (moeglich: %s)' % (name, w, ', '.join(str(x) for x in z.get('werte') or [])))
    return w


OPTIMIERUNG_ZIEL = 'optimierung'   # ANLAGE_V23 OPTIMIERUNG_V1 (BAU2B E5): Worauf optimieren
OPTIMIERUNG_VORGABE = 'kosten'      # = heute; der Referenzstandort rechnet gleich


def ohne_vorlage():
    """ANLAGE_V13: -> die Katalog-Schluessel der Gruppe ableitung, die dieser Standort nicht hat (anlage.json ohne_vorlage; [] ohne Eintrag).
    ValueError bei einem kaputten Eintrag -- nie still 'fehlt' (pruefe() nennt ihn)."""
    s = _lade('anlage.json')
    w = s.get('ohne_vorlage', []) if isinstance(s, dict) else []
    K = katalog()['eintraege']
    if not isinstance(w, list) or any(not isinstance(k, str) or (K.get(k) or {}).get('gruppe') != 'ableitung' for k in w) or len(set(w)) != len(w):
        raise ValueError('anlage: ohne_vorlage %r -- erlaubt ist eine Liste verschiedener Katalog-Schluessel der Gruppe ableitung' % (w,))
    return list(w)



def _kennwerte_katalog(platz):
    """ANLAGE_V15: -> {name: {einheit, bereich, text[, anzeige]}} -- die Kennwerte, die der Katalog am Platz kennt; None = der Platz traegt keine
    Liste (dort sind Kennwerte frei wie bis V14)."""
    x = _plaetze().get(platz)
    kw = x.get('kennwerte') if isinstance(x, dict) else None
    return kw if isinstance(kw, dict) else None


ZEITEN_FREI_MIN = 240   # RUHE_V1: so viele Minuten am Stueck muessen gesperrte Zeiten am Tag frei lassen (wie vt_01 RUHE_FREI_MIN)


def _kennwert_fehler(name, w, kat):
    """ANLAGE_V15: -> None oder der Fehler des Kennwerts name = w gegen die Liste kat seines Platzes (unbekannt, keine Zahl, ausserhalb des Bereichs)."""
    if name not in kat:
        return 'Kennwert %s kennt der Katalog hier nicht (erlaubt: %s)' % (name, ', '.join(sorted(str(x) for x in kat)))
    ka = kat[name] if isinstance(kat[name], dict) else {}
    if ka.get('wort') is True:   # ANLAGE_V16: ein Wort-Kennwert -- ein nicht leerer Text, kein Bereich
        if not isinstance(w, str) or not w.strip():
            return 'Kennwert %s = %s -- ein Wort (Text)' % (name, repr(w)[:20])
        return None
    if ka.get('zeiten') is True:   # RUHE_V1: Zeitfenster eines Tages; eine leere Liste heisst: keine
        if not isinstance(w, list) or any(not isinstance(z, list) or len(z) != 2 or not all(isinstance(x, str) and _HHMM.match(x) for x in z) or z[0] == z[1] for z in w):
            return 'Kennwert %s = %s -- [["HH:MM", "HH:MM"], ...]' % (name, repr(w)[:40])
        zu = sorted({m // 15 % 96 for a, b in ((int(z[0][:2]) * 60 + int(z[0][3:]), int(z[1][:2]) * 60 + int(z[1][3:])) for z in w) for m in range(a // 15 * 15, b if b > a else b + 1440, 15)})
        frei = 15 * max(b - a - 1 for a, b in zip(zu, zu[1:] + [zu[0] + 96])) if zu else 1440
        return None if frei >= ZEITEN_FREI_MIN else 'Kennwert %s laesst am Stueck nur %d Minuten frei -- mindestens %d' % (name, frei, ZEITEN_FREI_MIN)
    b = ka.get('bereich')
    lo, hi = (b[0], b[1]) if isinstance(b, list) and len(b) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in b) else (None, None)
    if isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or (lo is not None and w < lo) or (hi is not None and w > hi):
        return 'Kennwert %s = %s -- eine Zahl von %s bis %s %s' % (name, repr(w)[:20], lo, hi, ka.get('einheit') or '')
    return None


def kennwert(platz, name):
    """ANLAGE_V15: -> der Kennwert name am Ding am Platz platz als Zahl (float); None, wenn dort kein Ding steht oder es den Kennwert nicht traegt.
    KeyError bei einem Platz, den der Katalog nicht kennt oder der keine Kennwert-Liste traegt, und bei einem Namen, der nicht in der Liste steht;
    ValueError bei einem kaputten Wert (keine Zahl, ausserhalb des Bereichs), wenn ihn mehrere Dinge am Platz tragen, bei fehlerhaften dinge und am
    Entwurf -- nie still None (pruefe() nennt dieselben Fehler)."""
    if platz not in _plaetze():
        raise KeyError('anlage: unbekannter Platz %r (nicht im Katalog)' % platz)
    kat = _kennwerte_katalog(platz)
    if kat is None:
        raise KeyError('anlage: der Platz %s traegt im Katalog keine Kennwerte' % platz)
    if name not in kat:
        raise KeyError('anlage: Kennwert %r kennt der Katalog am Platz %s nicht' % (name, platz))
    if isinstance(kat[name], dict) and kat[name].get('wort') is True:   # ANLAGE_V16
        raise KeyError('anlage: Kennwert %s am Platz %s ist ein Wort, keine Zahl' % (name, platz))
    if isinstance(kat[name], dict) and kat[name].get('zeiten') is True:   # RUHE_V1
        raise KeyError('anlage: Kennwert %s am Platz %s sind Zeiten, keine Zahl' % (name, platz))
    w = [d['kennwerte'][name] for d in dinge() if d['platz'] == platz and name in d['kennwerte']]
    if not w:
        return None
    if len(w) > 1:
        raise ValueError('anlage: Kennwert %s steht an %d Dingen am Platz %s' % (name, len(w), platz))
    fe = _kennwert_fehler(name, w[0], kat)
    if fe:
        raise ValueError('anlage: %s am Platz %s' % (fe, platz))
    return float(w[0])


FLOOR_KENNWERT = 'floor_pct'   # ANLAGE_V18 FLOOR_KENNWERT_V1: der Kennwert am Ding am Platz hausakku (Katalog V26 plaetze.hausakku.kennwerte)
FLOOR_VORGABE_PCT = 15.0       # ANLAGE_V18: ohne Kennwert -- der vorsichtigste der drei Werte vor V18 (zeitreihe 5, Verteiler 5, byd_manager 15)


def floor_ohne_vorlage():
    """ANLAGE_V18 FLOOR_KENNWERT_V1: die Untergrenze des Hausakkus in %, wenn die Floor-Vorlage am Standort erklaert fehlt -- EIN Wert fuer zeitreihe.py,
    Verteiler und byd_manager (gefragt nur dort, wo die Vorlage erklaert fehlt). Der Kennwert floor_pct am Ding am Platz hausakku; ohne ihn, ohne Ding,
    mit einem kaputten Wert (pruefe() nennt ihn), einem Katalog ohne die Liste oder einem unlesbaren Standort: FLOOR_VORGABE_PCT. Wirft nie.
    -> (Zahl, Quelle): 'Angabe des Standorts' | 'Vorgabe' | 'Vorgabe, Kennwert floor_pct unlesbar'."""
    try:
        w = kennwert('hausakku', FLOOR_KENNWERT)
    except Exception:
        return FLOOR_VORGABE_PCT, 'Vorgabe, Kennwert %s unlesbar' % FLOOR_KENNWERT
    if w is None:
        return FLOOR_VORGABE_PCT, 'Vorgabe'
    return w, 'Angabe des Standorts'


REGLER_ANGABE = {'regler.byd_kapazitaet_nutzbar': ('hausakku', 'kap_kwh'), 'regler.byd_wirkungsgrad': ('hausakku', 'wirkungsgrad_pct'),
                 'regler.wp_puffer_ziel_temp': ('waermepumpe', 'ziel_c')}   # REGLER_ANGABE_V1 (ANLAGE_V37): Regler des Referenzstandorts -> der Kennwert, der ihm vorgeht
PUFFER_LITER_REF_KWH_K = 4.641   # PUFFER_LITER_V1: der Puffer des Referenzstandorts, kWh je K (3 Zonen x 1,547) -- alle festen Puffer-Zahlen gelten fuer ihn
PUFFER_KWH_JE_L_K = 1.163 / 1000.0


def regler_angabe(schluessel, sonst=None):
    """REGLER_ANGABE_V1 (ANLAGE_V37): -> die Angabe des Standorts (Kennwert am Ding, float), die dem Regler schluessel vorgeht, sonst den Wert sonst.
    EIN Vorrang fuer Verteiler, zeitreihe, byd_manager, zeitstrahl, wp_laeufe und modell. Wirft nie: ein kaputter Kennwert (pruefe() nennt ihn), ein
    Entwurf oder ein Katalog ohne die Liste -> sonst. Der Referenzstandort traegt keine Angabe: sein Regler gilt."""
    try:
        p_, n_ = REGLER_ANGABE[schluessel]
        w = kennwert(p_, n_)
    except Exception:
        return sonst
    return sonst if w is None else w


def angabe(platz, name, sonst=None):
    """REGLER_ANGABE_V1 (ANLAGE_V37): der Kennwert name am Ding am Platz (float) oder sonst -- fuer Rechner, die an einem Standort ohne Angabe oder mit
    einer kaputten (pruefe() nennt sie) weiterrechnen. Wirft nie."""
    try:
        w = kennwert(platz, name)
    except Exception:
        return sonst
    return sonst if w is None else w


HAUS_WUNSCH = (22.0, 1.5)   # HAUS_WUNSCH_V1 (24.12.2026, Hausregel "Wunschtemperatur"): so warm ist der Wohnraum ohne Angabe normal, und so viel darf er kaelter werden -- die Zahlen, mit denen der Verteiler bis V166 in jedem Haus rechnete (22 C, 20,5 C) und an denen die fremden Haeuser geprueft sind


def haus_wunsch():
    """HAUS_WUNSCH_V1: wie warm es im Haus sein soll und wie weit es hoechstens abkuehlen darf, eine Wahrheit fuer Waermeplan und Verteiler: Kennwerte raum_soll_c und raum_min_c am Platz
    haus, sonst HAUS_WUNSCH. -> {'normal': C, 'min': C, 'angabe': (soll angegeben, min angegeben)}. Die untere Grenze liegt nie ueber dem Wunsch; ist nur sie angegeben, bleibt der Wunsch
    die Vorgabe, mindestens so warm wie sie (dasselbe zeigt die Seite "Das gilt in deinem Haus", einrichtung.haus_regeln). Wirft nie."""
    s, m = angabe('haus', 'raum_soll_c'), angabe('haus', 'raum_min_c')
    n = s if s is not None else max(HAUS_WUNSCH[0], m if m is not None else 0.0)
    return {'normal': n, 'min': min(n, m) if m is not None else n - HAUS_WUNSCH[1], 'angabe': (s is not None, m is not None)}


def akku_kap(lese, sonst=None):
    """REGLER_ANGABE_V1 (ANLAGE_V37): nutzbare Kapazitaet des Hausakkus in kWh fuer die Leser neben dem Verteiler (zeitstrahl, modell, wp_laeufe): Angabe des
    Standorts, sonst der Regler (lese(entity_id) -> Zahl oder None). sonst gilt, wo der Regler keine Zahl meldet, wo es ihn nach dem Standort nicht geben
    kann (kein Ding am Platz hausakku) und wo HA ihn an einem Standort mit ohne_vorlage nicht kennt (HTTP 404). Jeder andere Fehler von lese kommt an,
    auch das 404 am Referenzstandort (ohne ohne_vorlage)."""
    w = regler_angabe('regler.byd_kapazitaet_nutzbar')
    if w is not None:
        return w
    try:
        return lese(ent('regler.byd_kapazitaet_nutzbar')) or sonst
    except Exception as x:
        if getattr(x, 'code', None) != 404 and 'HTTP 404' not in str(x):
            raise
        try:
            fremd = bool(ohne_vorlage()) or not hat_platz('hausakku')
        except Exception:
            fremd = False
        if not fremd:
            raise
        return sonst


def puffer_faktor():
    """PUFFER_LITER_V1 (ANLAGE_V37): -> Groesse des Puffers gegen den des Referenzstandorts (Kennwert volumen_l am Ding am Platz puffer x 1,163 Wh je Liter
    und Kelvin / 4,641 kWh je K); ohne Angabe genau 1.0. Wirft nie (wie regler_angabe)."""
    try:
        v = kennwert('puffer', 'volumen_l')
    except Exception:
        return 1.0
    return 1.0 if v is None else v * PUFFER_KWH_JE_L_K / PUFFER_LITER_REF_KWH_K


def _ersatz_da(e):
    """ANLAGE_V15: steht der ersatz_kennwert der Rolle e gueltig am Ding ihres Platzes? Fehlend, kaputt oder ein kaputter Standort -> False (den Grund
    nennen _pruefe_kennwerte bzw. _pruefe_dinge)."""
    n = e.get('ersatz_kennwert')
    if not isinstance(n, str) or not isinstance(e.get('platz'), str):
        return False
    try:
        return kennwert(e['platz'], n) is not None
    except (KeyError, ValueError):
        return False


def _pruefe_kennwerte():
    """ANLAGE_V15: -> die Fehler der Kennwert-Listen im Katalog (plaetze.*.kennwerte, ersatz_kennwert der Eintraege) und der Kennwerte der Dinge an
    Plaetzen mit Liste (unbekannter Name, keine Zahl, ausserhalb des Bereichs, an mehreren Dingen). Ohne Liste am Platz: nichts (frei wie V14)."""
    f = []
    PL = _plaetze()
    for p in sorted(PL, key=str):
        x = PL[p]
        if not isinstance(x, dict) or 'kennwerte' not in x:
            continue
        kat = x['kennwerte']
        if not isinstance(kat, dict):
            f.append('plaetze %s: kennwerte %s statt {name: {einheit, bereich, text}}' % (p, type(kat).__name__)); continue
        for n in sorted(kat, key=str):
            e = kat[n]; b = e.get('bereich') if isinstance(e, dict) else None
            wort_ = isinstance(e, dict) and (e.get('wort') is True) != (e.get('zeiten') is True) and 'bereich' not in e   # ANLAGE_V16: wort statt bereich; RUHE_V1: oder zeiten
            if (not isinstance(e, dict) or not isinstance(e.get('einheit'), str) or not e['einheit'].strip() or not isinstance(e.get('text'), str) or not e['text'].strip()
                    or not (wort_ or (isinstance(b, list) and len(b) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in b) and b[0] <= b[1]))
                    or ('anzeige' in e and not (isinstance(e['anzeige'], str) and e['anzeige'].strip())) or sorted(set(e) - {'einheit', 'bereich', 'text', 'anzeige'} - ({'wort' if e.get('wort') is True else 'zeiten'} if wort_ else set()))):
                f.append('plaetze %s Kennwert %s: statt {einheit, bereich [min, max], text[, anzeige]}' % (p, n))
    for k, e in sorted(katalog()['eintraege'].items()):
        if 'ersatz_kennwert' in e:
            kat = _kennwerte_katalog(e.get('platz')) if isinstance(e.get('platz'), str) else None
            if e.get('gruppe') != 'rolle' or kat is None or not isinstance(e['ersatz_kennwert'], str) or e['ersatz_kennwert'] not in kat:
                f.append('%s: ersatz_kennwert %r steht nicht unter den Kennwerten seines Platzes %s' % (k, e['ersatz_kennwert'], e.get('platz')))
    s = _lade('anlage.json')
    if not (isinstance(s, dict) and 'dinge' in s):
        return f
    D = _dinge_stand()[1]
    for p in sorted(PL, key=str):
        kat = _kennwerte_katalog(p)
        if kat is None:
            continue
        je = {}
        for d in D:
            if d['platz'] != p:
                continue
            for n in sorted(d['kennwerte'], key=str):
                je[n] = je.get(n, 0) + 1
                fe = _kennwert_fehler(n, d['kennwerte'][n], kat)
                if fe:
                    f.append('Ding %s: %s am Platz %s' % (d['id'], fe, p))
        f += ['Kennwert %s steht an %d Dingen am Platz %s' % (n, je[n], p) for n in sorted(je) if je[n] > 1]
    return f + _kennwert_ziel_fehler(D)


def _kennwert_ziel_fehler(D):
    """KENNWERT_ZIEL_V1 (ANLAGE_V38, Zweitpruefer 22.12.2026), rein: [dinge] -> Fehler von Kennwerten, die fuer sich gelten, an diesem Standort aber ins Leere zeigen:
    der Kennwert speicher eines Waermeerzeugers oder -speichers auf etwas, das hier kein Waermespeicher ist (der Verteiler bricht daran ab), und eine
    Modulflaeche ohne Neigung oder Himmelsrichtung (die eigene Prognose liesse sie still weg)."""
    f = []
    ids = {d['id'] for d in D if d.get('art') == 'waermespeicher'}
    for d in D:
        kw = d.get('kennwerte') or {}
        sp = kw.get('speicher')
        if d.get('art') in ('waermeerzeuger', 'waermespeicher') and isinstance(sp, str) and sp.strip():
            w = [x.strip() for x in sp.split(',')]
            falsch = [x for x in w if x not in ids or x == d['id']]
            if falsch or len(set(w)) != len(w):
                f.append('Ding %s: Kennwert speicher = %s -- %s' % (d['id'], repr(sp)[:60], 'kein Waermespeicher dieses Standorts (%s)' % (', '.join(sorted(ids - {d['id']})) or 'keiner') if falsch else 'ein Speicher doppelt'))
        for k in sorted(k_ for k_ in kw if d.get('platz') == 'pv' and isinstance(k_, str) and re.match(r'dach\d+_kwp\Z', k_)):
            if isinstance(kw[k], (int, float)) and kw[k] > 0:
                f += ['Ding %s: %s ohne %s' % (d['id'], k, t) for t in (k[:-3] + 'neigung_grad', k[:-3] + 'richtung_grad') if kw.get(t) is None]
    return f


STELLER = ('eigen', 'evcc', 'ha_profil', 'niemand')   # ANLAGE_V14 STELLER_V1: wer stellen kann (basis/treiber.py kennt dieselben vier)


def _stellweg_laeuft(x):
    """ANLAGE_V14: laeuft der Stellweg an diesem Standort? Mit Baustein: der Baustein ist an; ohne: an seinem Platz steht ein Ding."""
    if x.get('baustein') is not None:
        return hat(x['baustein'])
    if FEHLT_HIER and x.get('adapter') is not None and any(katalog()['eintraege'][k].get('adapter') == x['adapter'] for k in fehlt_hier()):   # FEHLT_HIER_V1: was der Stellweg braucht, gibt es hier nicht (Heizkurve, SG-Ready-Kontakt) -- er laeuft nicht
        return False
    return hat_platz(x['platz'])


def _stellweg_fehler(name, x, w):
    """ANLAGE_V14: -> None oder der Fehler im Eintrag stellwege[name] = w dieses Standorts (x = der Stellweg des Katalogs)."""
    if isinstance(w, (list, tuple, set, dict)):
        return 'Stellweg %s: %d Steller (%s) -- je Stellweg stellt genau einer' % (name, len(w), ', '.join(str(v) for v in w))
    if not isinstance(w, str) or w not in STELLER:
        return 'Stellweg %s: Steller %r unbekannt (moeglich: %s)' % (name, w, ', '.join(x.get('steller') or []))
    if w not in (x.get('steller') or []):
        return 'Stellweg %s: Steller %s ist hier nicht moeglich (moeglich: %s)' % (name, w, ', '.join(x.get('steller') or []))
    return None


def stellwege():
    """ANLAGE_V14: -> die Namen der Stellwege des Katalogs, sortiert ([] ohne Abschnitt stellwege)."""
    KS = katalog().get('stellwege')
    return sorted(KS) if isinstance(KS, dict) else []


def stellweg(name):
    """ANLAGE_V14 STELLER_V1: -> {name, platz, steller, normal: {wort, zusatz, text}, schutz: [{name, text}]} fuer diesen Standort. Der Steller ist
    der Eintrag stellwege[name] in anlage.json; ohne Eintrag die Vorgabe des Katalogs, wenn der Stellweg hier laeuft, sonst niemand. KeyError bei
    unbekanntem Namen (nicht im Katalog), ValueError bei einem kaputten Eintrag oder Standort -- nie ein stiller Rueckfall."""
    if _ding_name(name):   # ANLAGE_V20 STELLWEG_DING_V1
        return _stellweg_ding(name)
    KS = katalog().get('stellwege')
    if not isinstance(KS, dict) or not isinstance(KS.get(name), dict):
        raise KeyError('anlage: unbekannter Stellweg %r (nicht im Katalog)' % name)
    x = KS[name]
    SW = standort().get('stellwege')
    if SW is not None and not isinstance(SW, dict):
        raise ValueError('anlage: stellwege %r statt {stellweg: steller}' % (SW,))
    if SW is not None and name in SW:
        w = SW[name]
        fe = _stellweg_fehler(name, x, w)
        if fe:
            raise ValueError('anlage: ' + fe)
    else:
        w = x['vorgabe'] if _stellweg_laeuft(x) else 'niemand'
    n = x['normal']
    return {'name': name, 'platz': x['platz'], 'steller': w,
            'normal': {'wort': n['wort'], 'zusatz': dict(n.get('zusatz') or {}), 'text': n.get('text')},
            'schutz': [{'name': s['name'], 'text': s.get('text')} for s in x.get('schutz') or []]}


def _steller_da(name):
    """wer den Stellweg heute stellt (auch ohne Eintrag: die Vorgabe des Katalogs), None = unbekannt oder kaputt. Wirft nie."""
    try:
        return stellweg(name)['steller']
    except (KeyError, ValueError):
        return None


def test_steller(name):
    """ANLAGE_V19 NICHT_SCHARF_V1: -> die Steller, fuer die es am Stellweg name einen Stellweg-Test gibt (Katalog stellwege.<name>.test; [] ohne Feld).
    KeyError bei unbekanntem Namen, ValueError bei einem kaputten Feld."""
    if _ding_name(name):   # ANLAGE_V20 STELLWEG_DING_V1: der Test der Art (stellweg() wirft bei unbekanntem Namen oder kaputtem Eintrag)
        return list(_stellweg_arten()[stellweg(name)['art']].get('test', []))
    KS = katalog().get('stellwege')
    if not isinstance(KS, dict) or not isinstance(KS.get(name), dict):
        raise KeyError('anlage: unbekannter Stellweg %r (nicht im Katalog)' % name)
    t = KS[name].get('test', [])
    fe = _test_fehler(name, KS[name], t)
    if fe:
        raise ValueError('anlage: ' + fe)
    return list(t)


def _test_fehler(name, x, t):
    """ANLAGE_V19: -> None oder der Fehler im Feld test des Stellwegs name (x = Eintrag des Katalogs)."""
    st = x.get('steller') if isinstance(x.get('steller'), list) else []
    if not isinstance(t, list) or any(not isinstance(v, str) or v not in st or v == 'niemand' for v in t) or len(set(t)) != len(t):
        return 'Stellweg %s: test %r -- eine Liste verschiedener Steller des Stellwegs, ohne niemand' % (name, t)
    return None


def nicht_scharf():
    """ANLAGE_V19 NICHT_SCHARF_V1: -> {stellweg: Grund} der Stellwege, fuer die an diesem Standort niemand schreibt (leer ohne Eintrag). ValueError bei
    einem kaputten Eintrag oder Standort -- nie still 'scharf'."""
    N = standort().get('nicht_scharf')
    if N is None:
        return {}
    fe = _nicht_scharf_fehler(N)
    if fe:
        raise ValueError('anlage: ' + fe[0])
    return dict(N)


def _nicht_scharf_fehler(N):
    """ANLAGE_V19: -> die Fehler im Eintrag nicht_scharf (N nicht None)."""
    if not isinstance(N, dict):
        return ['nicht_scharf: %r statt {stellweg: Grund}' % (N,)]
    KS = katalog().get('stellwege') if isinstance(katalog().get('stellwege'), dict) else {}
    f = []
    dn = {DING_VOR + d['id'] for d in _stellweg_dinge_roh()} if STELLWEG_DING else set()   # ANLAGE_V20 STELLWEG_DING_V1
    dn |= set(_geraet_ding_namen_roh())   # ANLAGE_V21 GERAET_V1: ding_<id> eines Geraets
    for n_ in sorted(N, key=str):
        if n_ not in KS and n_ not in dn:
            f.append('nicht_scharf %s: Stellweg nicht im Katalog' % n_)
        elif not isinstance(N[n_], str) or not N[n_].strip():
            f.append('nicht_scharf %s: ohne Grund' % n_)
    return f


def _pruefe_nicht_scharf():
    """ANLAGE_V19: -> die Fehler im Eintrag nicht_scharf des Standorts (leer ohne Eintrag)."""
    try:
        N = standort().get('nicht_scharf')
    except ValueError:   # Entwurf: steht schon vorn
        return []
    return [] if N is None else _nicht_scharf_fehler(N)


def _pruefe_stellwege():
    """ANLAGE_V14: -> die Fehler im Abschnitt stellwege des Katalogs und im Eintrag stellwege des Standorts (leer ohne Abschnitt im Katalog und
    ohne Eintrag am Standort)."""
    KA = katalog(); KS = KA.get('stellwege'); f = []
    try:
        SW = standort().get('stellwege')
    except ValueError:   # Entwurf: steht schon vorn
        return f
    if KS is None:
        return ['stellwege: der Katalog kennt keine Stellwege'] if SW is not None else f
    if not isinstance(KS, dict):
        return ['stellwege: kein Abschnitt {name: {text, platz, steller, vorgabe, normal, schutz}} im Katalog']
    PLK = KA.get('plaetze') or {}; KB = KA.get('bausteine') or {}; AD = KA.get('adapter') if isinstance(KA.get('adapter'), dict) else {}
    gut = {}
    for a_, x in sorted(KS.items()):
        st = x.get('steller') if isinstance(x, dict) else None
        n = x.get('normal') if isinstance(x, dict) else None
        sch = x.get('schutz') if isinstance(x, dict) else None
        if not isinstance(x, dict) or x.get('platz') not in PLK or not isinstance(x.get('text'), str) or not x['text'].strip():
            f.append('Stellweg %s: ohne Platz des Katalogs oder ohne Text' % a_)
        elif not isinstance(st, list) or not st or any(v not in STELLER for v in st) or len(set(st)) != len(st) or 'niemand' not in st:
            f.append('Stellweg %s: steller %r -- eine Liste aus %s, immer mit niemand' % (a_, st, ', '.join(STELLER)))
        elif x.get('vorgabe') not in st or x.get('vorgabe') == 'niemand':
            f.append('Stellweg %s: Vorgabe %r ist keiner seiner Steller' % (a_, x.get('vorgabe')))
        elif not isinstance(n, dict) or not isinstance(n.get('wort'), str) or not n['wort'] or not isinstance(n.get('zusatz'), dict) or not isinstance(n.get('text'), str) or not n['text'].strip():
            f.append('Stellweg %s: Normalzustand ohne wort, zusatz oder text' % a_)
        elif not isinstance(sch, list) or any(not isinstance(s, dict) or not isinstance(s.get('name'), str) or not s['name'] or not isinstance(s.get('text'), str) or not s['text'].strip() for s in sch) or len(set(s['name'] for s in sch)) != len(sch):
            f.append('Stellweg %s: Schutzregeln -- eine Liste verschiedener {name, text}' % a_)
        elif x.get('baustein') is not None and x['baustein'] not in KB:
            f.append('Stellweg %s: Baustein %s nicht im Katalog' % (a_, x['baustein']))
        elif x.get('adapter') is not None and (not isinstance(AD.get(x['adapter']), dict) or AD[x['adapter']].get('platz') != x['platz'] or AD[x['adapter']].get('baustein') != x.get('baustein')):
            f.append('Stellweg %s: gehoert zu %r in adapter, dort aber unbekannt, an einem anderen Platz oder mit anderem Baustein' % (a_, x.get('adapter')))
        elif _test_fehler(a_, x, x.get('test', [])):   # ANLAGE_V19
            f.append(_test_fehler(a_, x, x.get('test', [])))
        else:
            gut[a_] = x
    for a_ in sorted(AD):
        if a_ not in KS:
            f.append('Stellweg %s: steht in adapter, aber nicht in stellwege (wer stellt?)' % a_)
    if SW is not None and not isinstance(SW, dict):
        f.append('stellwege: %r statt {stellweg: steller}' % (SW,)); SW = None
    SW = SW or {}
    for a_ in sorted(SW):
        if a_ not in KS and not _ding_name(a_):   # ANLAGE_V20: ding_<id> prueft _pruefe_stellweg_dinge
            f.append('Stellweg %s: nicht im Katalog' % a_)
    SB = standort().get('bausteine') or {}
    for a_, x in sorted(gut.items()):
        b = x.get('baustein')
        if a_ in SW:
            fe = _stellweg_fehler(a_, x, SW[a_])
            if fe:
                f.append(fe); continue
        if b is not None and not isinstance(SB.get(b), bool):   # ein nicht erklaerter Baustein steht schon oben
            continue
        try:
            lf = _stellweg_laeuft(x)
            w = SW[a_] if a_ in SW else (x['vorgabe'] if lf else 'niemand')
            evcc_da = x['platz'] == 'hausakku' or (hat('auto') if 'auto' in KB else False)   # EVCC_AKKU_ALLEIN_V1: den Hausakku stellt evcc auch ohne einen Ladepunkt (gemessen an evcc vom 24.12.2026: "meter-only mode", batterymode wirkt)
        except (KeyError, ValueError):   # fehlerhafte dinge bzw. Katalog ohne den Baustein: steht schon vorn
            continue
        wo = ('Baustein %s aus' % b) if b is not None else ('kein Ding am Platz %s oder eine Rolle dazu fehlt hier' % x['platz'])
        al_ = x.get('allein') if isinstance(x.get('allein'), dict) else {}
        if w != 'eigen' and isinstance(al_.get(w), dict):   # ALLEIN_V1 (EVCC_WAERME_V1): dieser Steller stellt den Stellweg allein (der eigene Treiber prueft den Steller und schweigt) -- kein 'zwei Steller', aber seine Bedingung
            if w == 'evcc' and not evcc_da:
                f.append('Stellweg %s: Steller evcc, aber Baustein auto aus (kein evcc an diesem Standort)' % a_)
            for zn_, zw_ in sorted((al_[w].get('ziel') or {}).items()):
                try:
                    zi_ = ziel(zn_)
                except (KeyError, ValueError) as x_:
                    f.append('Stellweg %s: Steller %s braucht das Ziel %s (%s)' % (a_, w, zn_, x_)); continue
                if zi_ not in (zw_ or []):
                    f.append('Stellweg %s: Steller %s nur mit Ziel %s %s, hier %s -- %s' % (a_, w, zn_, ' oder '.join(str(v_) for v_ in zw_ or []), zi_, al_[w].get('grund') or ''))
            continue
        if x.get('eigen_gewaehlt') is True and w != 'eigen':   # ANLAGE_V26 LADEPUNKTE_V1: hier laeuft der eigene Treiber nur, wenn der Standort ihn waehlt (Stellweg auto) -- kein 'zwei Steller'
            if w == 'evcc' and not evcc_da:
                f.append('Stellweg %s: Steller evcc, aber Baustein auto aus (kein evcc an diesem Standort)' % a_)
            continue
        if w == 'eigen' and not lf:
            f.append('Stellweg %s: Steller eigen, aber %s -- der eigene Treiber laeuft hier nicht' % (a_, wo))
        elif w != 'eigen' and lf and 'eigen' in x['steller'] and not (w == 'ha_profil' and _geraet_waechter(a_)):   # auch ohne Baustein: steht das Ding am Platz, stellen Verteiler und Home Assistant; ANLAGE_V21 GERAET_V1: ausser ha_profil mit einem heilen Geraet mit ha_regel am Stellweg (sein Treiber schreibt nur, wenn die HA-Regel aus ist)
            f.append('Stellweg %s: Steller %s, aber %s -- der eigene Treiber stellt dann mit (zwei Steller)' % (a_, w, ('Baustein %s an' % b) if b is not None else ('ein Ding am Platz %s' % x['platz'])))
        if w == 'evcc' and not evcc_da:
            f.append('Stellweg %s: Steller evcc, aber Baustein auto aus (kein evcc an diesem Standort)' % a_)
        if WP_HA and w == 'ha_profil' and a_ == WP_STELLWEG:   # WP_SPERREN_PFLICHT_V1: ohne Griff sperren regelt die Waermepumpe bei gesperrt selbst -- Ziel nie waere nicht durchsetzbar
            try:
                ns_ = ziel('netz_fuer_wp') == 'nie'
            except (KeyError, ValueError):
                ns_ = False
            if ns_ and _wp_ohne_sperren(a_):
                f.append('Stellweg %s: Ziel netz_fuer_wp nie braucht an der Waermepumpe ueber Griffe den Griff sperren (sonst heizt sie aus dem Netz)' % a_)
    return f


def _wp_ohne_sperren(name):
    """WP_SPERREN_PFLICHT_V1: steht am Stellweg name ein heiles Geraet mit schalten art wp ohne Griff sperren? Wirft nie; False ohne Geraete."""
    try:
        st = _geraete_stand()
        return any(e.get('stellweg') == name and not st['fehler'].get(n) and (e.get('schalten') or {}).get('art') == 'wp'
                   and not ((e.get('schalten') or {}).get('griffe') or {}).get('sperren') for n, e in st['eintraege'].items())
    except Exception:
        return False


DING_VOR = 'ding_'   # ANLAGE_V20 STELLWEG_DING_V1: der Vorsatz im Namen eines Stellwegs, den ein Ding traegt
STELLWEG_DING = True   # STELLWEG_DING_V1: False = der Standort liest keinen Stellweg je Ding (stellweg('ding_..') KeyError, pruefe() meldet jeden Eintrag) -- Rueckweg ohne Neubau
_DING_ID = re.compile(r'^[a-z0-9_]{1,48}\Z')   # ANLAGE_V20: die id eines Dings mit Stellweg (sie steht im Namen und damit in Pfaden)
_STELLWEG_DING_SCHLUESSEL = ('art', 'entity', 'woerter', 'normal', 'ablauf_s', 'min_lauf_s', 'min_pause_s', 'integration', 'geraet')   # integration, geraet: STELLEN_SPERRE_V1
_WORT_WERT = '$wert'   # ANLAGE_V20: wie WERT im generischen Entity-Treiber -- ein Ziel, das erst die Absicht nennt (nie der Normalzustand)


def _ding_name(name):
    """ANLAGE_V20: ist das der Name eines Stellwegs je Ding (Vorsatz DING_VOR, kein Stellweg des Katalogs)?"""
    KS = katalog().get('stellwege')
    return isinstance(name, str) and name.startswith(DING_VOR) and not (isinstance(KS, dict) and name in KS)


def _stellweg_arten():
    SA = katalog().get('stellweg_arten')
    return SA if isinstance(SA, dict) else {}


def _zahl20(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _stellweg_art_fehler(a_, x):
    """ANLAGE_V20: -> None oder der Fehler im Eintrag stellweg_arten[a_] = x des Katalogs."""
    if not isinstance(x, dict) or not isinstance(x.get('text'), str) or not x['text'].strip() or x.get('art') not in _arten():
        return 'Stellweg-Art %s: ohne Text oder ohne Art des Katalogs' % a_
    dm = x.get('domains')
    if not isinstance(dm, dict) or not dm or any(not isinstance(v, list) or not v or any(not isinstance(e, str) or not re.match(r'^[a-z_]+\Z', e) for e in v) for v in dm.values()):
        return 'Stellweg-Art %s: domains -- {schalter|zahl|auswahl: [domain, ...]}' % a_
    st = x.get('steller')
    if not isinstance(st, list) or not st or any(v not in STELLER for v in st) or len(set(st)) != len(st) or 'niemand' not in st:
        return 'Stellweg-Art %s: steller %r -- eine Liste aus %s, immer mit niemand' % (a_, st, ', '.join(STELLER))
    if x.get('vorgabe') != 'niemand':
        return 'Stellweg-Art %s: Vorgabe %r -- ein Stellweg je Ding stellt nur mit einem Eintrag am Standort (Vorgabe niemand)' % (a_, x.get('vorgabe'))
    ab = x.get('ablauf_s')
    if not isinstance(ab, list) or len(ab) != 2 or not all(_zahl20(v) for v in ab) or not 0 < ab[0] <= ab[1]:
        return 'Stellweg-Art %s: ablauf_s %r statt [min, max]' % (a_, ab)
    sch = x.get('schutz')
    if not isinstance(sch, list) or any(not isinstance(s, dict) or not isinstance(s.get('name'), str) or not s['name'] or not isinstance(s.get('text'), str) or not s['text'].strip() for s in sch) or len(set(s['name'] for s in sch)) != len(sch):
        return 'Stellweg-Art %s: Schutzregeln -- eine Liste verschiedener {name, text}' % a_
    fe = _test_fehler(a_, x, x.get('test', []))
    return fe.replace('Stellweg %s:' % a_, 'Stellweg-Art %s:' % a_, 1) if fe else None


def _stellweg_ding_fehler(d):
    """ANLAGE_V20: -> None oder der Fehler im Eintrag stellweg des Dings d (aus dinge()); nennt nie den Wert einer Entity."""
    n = d['id']; b = d.get('stellweg')
    if not STELLWEG_DING:
        return 'Ding %s: stellweg -- der Stellweg je Ding ist abgeschaltet (STELLWEG_DING = False)' % n
    if not isinstance(b, dict):
        return 'Ding %s: stellweg %s statt {art, entity, woerter, normal, ablauf_s}' % (n, type(b).__name__)
    fremd = sorted(str(k) for k in b if k not in _STELLWEG_DING_SCHLUESSEL)
    if fremd:
        return 'Ding %s: stellweg mit unbekannten Schluesseln %s (erlaubt: %s)' % (n, ', '.join(fremd), ', '.join(_STELLWEG_DING_SCHLUESSEL))
    x = _stellweg_arten().get(b.get('art')) if isinstance(b.get('art'), str) else None
    if not isinstance(x, dict) or _stellweg_art_fehler(b['art'], x):
        return 'Ding %s: Stellweg-Art %r steht nicht (heil) im Katalog (stellweg_arten)' % (n, b.get('art'))
    if x['art'] != d['art']:
        return 'Ding %s: ein Stellweg der Art %s gehoert an ein Ding der Art %s, nicht %s' % (n, b['art'], x['art'], d['art'])
    if not _DING_ID.match(n):
        return 'Ding %s: die id steht im Namen des Stellwegs -- nur a-z, 0-9 und _, hoechstens 48 Zeichen' % n
    e = b.get('entity'); dom = sorted(v for L in x['domains'].values() for v in L)
    if not isinstance(e, str) or not _EID.match(e) or e.split('.', 1)[0] not in dom:
        return 'Ding %s: stellweg entity %r ist keine stellbare Entity (%s)' % (n, e, ', '.join(dom))
    w = b.get('woerter')
    if not isinstance(w, dict) or not w or any(not isinstance(k, str) or not k for k in w) or any(not (isinstance(z, str) and z) and not _zahl20(z) for z in w.values()):
        return 'Ding %s: stellweg woerter -- {wort: ziel}, je Ziel ein Text oder eine Zahl' % n
    nm = b.get('normal')
    if not isinstance(nm, dict) or sorted(nm) != ['text', 'wort'] or not isinstance(nm['text'], str) or not nm['text'].strip() or not isinstance(nm['wort'], str) or nm['wort'] not in w:
        return 'Ding %s: stellweg normal -- {wort, text}, das Wort aus woerter' % n
    if w[nm['wort']] == _WORT_WERT:
        return 'Ding %s: stellweg normal -- das Normal-Wort %s braucht ein festes Ziel' % (n, nm['wort'])
    ab = b.get('ablauf_s')
    if not _zahl20(ab) or not x['ablauf_s'][0] <= ab <= x['ablauf_s'][1]:
        return 'Ding %s: stellweg ablauf_s %r ausserhalb %s..%s s' % (n, ab, x['ablauf_s'][0], x['ablauf_s'][1])
    for k in ('min_lauf_s', 'min_pause_s'):
        if k in b and (not _zahl20(b[k]) or b[k] < 0):
            return 'Ding %s: stellweg %s %r -- eine Zahl ab 0' % (n, k, b[k])
    for k in ('integration', 'geraet'):   # STELLEN_SPERRE_V1
        if k in b and (not isinstance(b[k], str) or not b[k].strip()):
            return 'Ding %s: stellweg %s -- ein Text aus der Geraeteliste' % (n, k)
    return _zwei_schreiber_fehler(n, b)   # STELLEN_SPERRE_V1: nie ein zweiter Schreiber, nie ungeprueft


def stellweg_plaetze(kat=None):
    """STELLEN_SPERRE_V1: -> die Plaetze, an denen der Katalog einen Stellweg fuehrt (stellwege.*.platz und adapter.*.platz)."""
    KA = katalog() if kat is None else kat; r = set()
    for ab in ('stellwege', 'adapter'):
        for x in (KA.get(ab).values() if isinstance(KA.get(ab), dict) else ()):
            if isinstance(x, dict) and isinstance(x.get('platz'), str):
                r.add(x['platz'])
    return r


def stellen_sperre(dinge_, geraete, kat=None):
    """ANLAGE_V20 STELLEN_SPERRE_V1 (Zweitpruefer e5912c SOLL 1): was hinter einem Stellweg des Katalogs steht -> {'integrationen': [...], 'geraete':
    [...]} (sortiert). Tatsachen aus dem Geraete-Auszug (werkzeug/geraete_auszug.py), nie aus einem Namen: jede Entity, die ein Ding an einem
    Platz mit Stellweg als Rolle traegt (Messwert oder Stellglied) -> ihre Integration, ihr Geraet, das Geraet, ueber das es haengt, und die
    Geraete, die an ihm haengen. Eine Einstellung an so einem Geraet oder aus so einer Integration stellt schon ein Manager, ein Treiber, evcc
    oder der eigene Weg in Home Assistant (auch ohne Rolle: der Wechselrichter wird direkt gestellt) -- ein Stellweg je Ding dort waere ein
    zweiter Schreiber. dinge_ = [{'platz', 'rollen'}] (Standort oder Entwurf). Rein, ohne I/O (mit kat liest es nichts)."""
    GE = (geraete or {}).get('entities') or {}; GG = (geraete or {}).get('geraete') or {}
    PL = stellweg_plaetze(kat); ents = []
    for d in dinge_ or []:
        if isinstance(d, dict) and d.get('platz') in PL and isinstance(d.get('rollen'), dict):
            for w in d['rollen'].values():
                ents += [e for e in (w if isinstance(w, list) else [w]) if isinstance(e, str)]
    V = [GE[e] for e in ents if isinstance(GE.get(e), dict)]
    integ = {v['integration'] for v in V if isinstance(v.get('integration'), str) and v['integration']}
    ger = {v['geraet'] for v in V if isinstance(v.get('geraet'), str) and v['geraet']}
    ger |= {GG[g]['ueber'] for g in list(ger) if isinstance(GG.get(g), dict) and isinstance(GG[g].get('ueber'), str) and GG[g]['ueber']}
    ger |= {g for g, v in GG.items() if isinstance(v, dict) and v.get('ueber') in ger}
    return {'integrationen': sorted(integ), 'geraete': sorted(ger)}


def stellen_fakten(eid, geraete):
    """STELLEN_SPERRE_V1: -> {'integration': ..., 'geraet': ...} der Entity aus dem Geraete-Auszug (nur was dort steht; {} ohne Eintrag)."""
    v = ((geraete or {}).get('entities') or {}).get(eid)
    return {k: v[k] for k in ('integration', 'geraet') if isinstance(v, dict) and isinstance(v.get(k), str) and v[k]}


def stellen_gesperrt(sperre, fakten):
    """STELLEN_SPERRE_V1: -> None oder der Grund ('integration' | 'geraet'), aus dem eine Entity mit diesen Tatsachen hinter einem Stellweg des
    Katalogs steht. Eine Entity ohne bekannte Integration ist nicht pruefbar -> 'integration' (nie still frei)."""
    if not isinstance(sperre, dict) or not isinstance(fakten, dict) or not fakten.get('integration'):
        return 'integration'
    if fakten['integration'] in (sperre.get('integrationen') or ()):
        return 'integration'
    if fakten.get('geraet') and fakten['geraet'] in (sperre.get('geraete') or ()):
        return 'geraet'
    return None


def _sperre_lesen():
    """STELLEN_SPERRE_V1: -> (der Eintrag stellen_sperre des Standorts, None) oder (None, Grund)."""
    try:
        sp = standort().get('stellen_sperre')
    except ValueError as x:
        return None, str(x)
    if (not isinstance(sp, dict) or sorted(sp, key=str) != ['geraete', 'integrationen']
            or any(not isinstance(sp[k], list) or any(not isinstance(v, str) or not v for v in sp[k]) or len(set(sp[k])) != len(sp[k]) for k in sp)):
        return None, 'der Eintrag stellen_sperre {integrationen: [...], geraete: [...]} fehlt am Standort oder ist kaputt'
    return sp, None


def _zwei_schreiber_fehler(n, b):
    """STELLEN_SPERRE_V1: -> None oder der Befund 'zwei Schreiber' / 'nicht geprueft' fuer den Stellweg b des Dings n -- aus dem, was der Standort
    selbst traegt (stellen_sperre und integration/geraet am Stellweg, geschrieben von der Einrichtung aus dem Geraete-Auszug)."""
    sp, g = _sperre_lesen()
    if sp is None or 'integration' not in b:
        return 'Ding %s: stellweg nicht gegen zwei Schreiber geprueft -- %s' % (n, g or 'am Stellweg fehlt die Integration seiner Entity (integration)')
    w = stellen_gesperrt(sp, b)
    if w:
        return 'Ding %s: zwei Schreiber -- die Entity des Stellwegs gehoert zu %s hinter einem Stellweg des Katalogs' % (n, 'einer Integration' if w == 'integration' else 'einem Geraet')
    return None


def pruefe_stellen(geraete):
    """ANLAGE_V20 STELLEN_SPERRE_V1: die Stellwege je Ding dieses Standorts gegen den Geraete-Auszug -> Befunde (leer = gut): die Entity steht nicht
    im Auszug, steht hinter einem Stellweg des Katalogs (zwei Schreiber, frisch gerechnet), oder integration/geraet am Stellweg bzw. stellen_sperre
    am Standort sind nicht mehr die des Auszugs. Rein. ValueError bei fehlerhaften dinge (wie dinge())."""
    D = dinge(); f = []
    S = [d for d in D if isinstance(d.get('stellweg'), dict) and isinstance(d['stellweg'].get('entity'), str)]
    fg = _pruefe_stellen_geraete(D, geraete)   # ANLAGE_V21 GERAET_V1 (leer ohne Geraete)
    if not S:
        return fg
    sp = stellen_sperre(D, geraete)
    for d in S:
        b = d['stellweg']; fk = stellen_fakten(b['entity'], geraete)
        if not fk.get('integration'):
            f.append('Ding %s: stellweg nicht gegen zwei Schreiber geprueft -- die Entity steht nicht (mit Integration) in der Geraeteliste' % d['id'])
        elif stellen_gesperrt(sp, fk):
            f.append('Ding %s: zwei Schreiber -- die Entity des Stellwegs gehoert laut Geraeteliste zu %s hinter einem Stellweg des Katalogs'
                     % (d['id'], 'einer Integration' if stellen_gesperrt(sp, fk) == 'integration' else 'einem Geraet'))
        elif fk != {k: b[k] for k in ('integration', 'geraet') if k in b}:
            f.append('Ding %s: stellweg integration/geraet sind nicht die der Geraeteliste' % d['id'])
    if _sperre_lesen()[0] != sp:
        f.append('stellen_sperre: nicht der Stand der Geraeteliste -- die Einrichtung neu durchlaufen')
    return f + fg


def _stellweg_dinge_roh():
    """ANLAGE_V20: -> [Ding, ...] der heilen Dinge dieses Standorts mit einem Eintrag stellweg (heil oder nicht); [] bei einem Standort ohne dinge
    und bei einem Entwurf. Wirft nie (fehlerhafte Dinge nennt pruefe() vorn)."""
    s = _lade('anlage.json')
    if not (isinstance(s, dict) and isinstance(s.get('dinge'), list)) or _entwurf(s):
        return []
    return [d for d in _dinge_stand()[1] if 'stellweg' in d]


def stellwege_dinge():
    """ANLAGE_V20 STELLWEG_DING_V1: -> die Namen der Stellwege, die Dinge dieses Standorts tragen (ding_<id>), sortiert; [] ohne solche Dinge.
    ValueError bei fehlerhaften dinge oder einem Entwurf (wie dinge())."""
    return sorted(DING_VOR + d['id'] for d in dinge() if 'stellweg' in d) if STELLWEG_DING else []


def _stellweg_ding(name):
    """ANLAGE_V20 STELLWEG_DING_V1: stellweg() fuer einen Stellweg je Ding (Form im Kopf)."""
    d = next((d_ for d_ in dinge() if 'stellweg' in d_ and DING_VOR + d_['id'] == name), None) if STELLWEG_DING else None
    if d is not None and name in _geraet_ding_namen_roh():   # ANLAGE_V21 GERAET_V1: ein Name, zwei Stellwege -- nie still einer davon
        raise ValueError('anlage: Stellweg %s doppelt -- das Ding traegt stellweg und ein Geraet ohne Katalog-Stellweg' % name)
    if d is None and name in _geraet_ding_namen_roh():   # ANLAGE_V21 GERAET_V1 (mit GERAET False leer)
        return _stellweg_geraet(name)
    if d is None:
        raise KeyError('anlage: unbekannter Stellweg %r (kein Ding mit stellweg)' % name)
    fe = _stellweg_ding_fehler(d)
    if fe:
        raise ValueError('anlage: ' + fe)
    b = d['stellweg']; x = _stellweg_arten()[b['art']]
    SW = standort().get('stellwege')
    if SW is not None and not isinstance(SW, dict):
        raise ValueError('anlage: stellwege %r statt {stellweg: steller}' % (SW,))
    if SW is not None and name in SW:
        w = SW[name]
        fe = _stellweg_fehler(name, x, w)
        if fe:
            raise ValueError('anlage: ' + fe)
    else:
        w = x['vorgabe']
    g = {'entity': b['entity'], 'woerter': dict(b['woerter']), 'ablauf_s': b['ablauf_s']}
    g.update({k: b[k] for k in ('min_lauf_s', 'min_pause_s') if k in b})
    return {'name': name, 'platz': d['platz'], 'steller': w,
            'normal': {'wort': b['normal']['wort'], 'zusatz': {}, 'text': b['normal']['text']},
            'schutz': [{'name': s['name'], 'text': s.get('text')} for s in x.get('schutz') or []],
            'art': b['art'], 'ding': d['id'], 'geraet': g}


def _pruefe_stellweg_dinge():
    """ANLAGE_V20 STELLWEG_DING_V1: -> die Fehler im Abschnitt stellweg_arten des Katalogs und an den Stellwegen je Ding (leer ohne beides)."""
    KA = katalog(); SA = KA.get('stellweg_arten'); f = []
    if SA is not None and not isinstance(SA, dict):
        f.append('stellweg_arten: kein Abschnitt {art: {text, art, domains, steller, vorgabe, ablauf_s, schutz, test}} im Katalog')
    for a_, x in sorted(_stellweg_arten().items()):
        fe = _stellweg_art_fehler(a_, x)
        if fe:
            f.append(fe)
    KS = KA.get('stellwege') if isinstance(KA.get('stellwege'), dict) else {}
    f += ['Stellweg %s: der Vorsatz %s gehoert den Stellwegen je Ding' % (a_, DING_VOR) for a_ in sorted(KS) if isinstance(a_, str) and a_.startswith(DING_VOR)]
    try:
        s = standort()
    except ValueError:   # Entwurf: steht schon vorn
        return f
    if 'stellen_sperre' in s and _sperre_lesen()[0] is None:   # STELLEN_SPERRE_V1
        f.append('stellen_sperre: %s' % _sperre_lesen()[1])
    D = _stellweg_dinge_roh(); je = {}; gut = {}
    for d in D:
        fe = _stellweg_ding_fehler(d)
        if fe:
            f.append(fe); continue
        gut[DING_VOR + d['id']] = d
        je.setdefault(d['stellweg']['entity'], []).append(d['id'])
    f += ['Stellweg je Ding: dieselbe Entity an %d Dingen (%s) -- nie zwei Schreiber' % (len(v), ', '.join(v)) for _e, v in sorted(je.items()) if len(v) > 1]
    rollen = {}
    for d in _dinge_stand()[1] if D else []:
        for feld, w in sorted(d['rollen'].items()):
            for e in (w if isinstance(w, list) else [w]):
                rollen.setdefault(e, '%s/%s' % (d['id'], feld))
    f += ['Ding %s: zwei Schreiber -- die Entity des Stellwegs ist zugleich die Rolle %s' % (d['id'], rollen[d['stellweg']['entity']])
          for _n, d in sorted(gut.items()) if d['stellweg']['entity'] in rollen]
    namen = {DING_VOR + d['id'] for d in D} | set(_geraet_ding_namen_roh())   # ANLAGE_V21: auch ding_<id> eines Geraets (seinen Steller prueft _geraete_stand)
    SW = s.get('stellwege') if isinstance(s.get('stellwege'), dict) else {}
    for a_ in sorted(k for k in SW if _ding_name(k)):
        if a_ not in namen:
            f.append('Stellweg %s: kein Ding mit stellweg an diesem Standort' % a_)
        elif a_ in gut:
            fe = _stellweg_fehler(a_, _stellweg_arten()[gut[a_]['stellweg']['art']], SW[a_])
            if fe:
                f.append(fe)
    f += _pruefe_geraete()   # ANLAGE_V21 GERAET_V1: hier eingehaengt (dieselbe Stelle wie die Stellwege je Ding; pruefe() selbst bleibt unveraendert)
    return f


GERAET = True   # GERAET_V1 (ANLAGE_V21): False = der Standort liest keine Geraete (jedes ist ein Befund 'abgeschaltet', geraete()/geraet() werfen, stellweg('ding_<id>') eines Geraets KeyError) -- nie still; der Rueckweg des Standorts ist anlage.json ohne Geraete (ohne_geraete())
GERAET_FASSUNG = 'GERAET_V1'
_GERAET_SCHLUESSEL = ('fassung', 'vorlage', 'name', 'stellweg', 'ha_regel', 'ha_regel_ids', 'rang', 'schalten', 'leistung', 'ziel', 'woraus', 'schutz', 'zeuge', 'umschalten_sperren', 'umschalten_vorlagen', 'waerme', 'wasser')   # waerme: WAERME_V1 (V43); zeuge: ZEUGE_BLOCK_V1, umschalten_sperren: UMSCHALTEN_SPERREN_V1 (Strang B, 13.12.); umschalten_vorlagen: UMSCHALTEN_VORLAGEN_V1 (V22)
_GERAET_PFLICHT = ('fassung', 'name', 'stellweg', 'ha_regel', 'ha_regel_ids', 'rang', 'schalten', 'leistung', 'ziel', 'woraus', 'schutz')
_SCHALTEN_SCHLUESSEL = ('art', 'kontakte', 'entity', 'bereich', 'schritt', 'normal', 'profil', 'bestaetige', 'stufen', 'ziel', 'status', 'griffe', 'bereiche', 'einheit', 'min_w', 'schritt_w', 'abstand_w', 'wiederholen_s', 'programm', 'wecken', 'aktion')   # LEISTUNG_V1: die letzten fuenf nur bei art leistung   # AKKU_HA_V1, WP_HA_V1: griffe/bereiche nur bei art akku und wp   # V28 FERNSTART_V1: status nur bei art fernstart   # V27 BETRIEBSART_V1: stufen/ziel nur bei art betriebsart
_DOMAINS_BETRIEBSART = ('select', 'input_select', 'water_heater')   # V27 BETRIEBSART_V1: eine Entity mit Betriebsarten (Option bzw. operation_mode)
BA_STUFEN_MAX = 6
AKKU_HA = True   # AKKU_HA_V1 (Hausakku ueber HA-Entities): schalten art akku (griffe je Faehigkeit) mit ziel art absicht am Stellweg hausakku. Rueckweg: sed -i 's/^AKKU_HA = True/AKKU_HA = False/' basis/anlage.py (dann ist art akku ein Befund)
AKKU_GRIFFE = ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen')   # AKKU_HA_V1: gleich basis/akku_ha.py GRIFFE
AKKU_GRIFF_W = ('entladen_grenze', 'laden_grenze', 'netzladen')   # AKKU_HA_V1: nur diese Griffe nehmen $w (die Leistung der Zeile)
_AKKU_DOMAINS = {'number': 'zahl', 'input_number': 'zahl', 'select': 'auswahl', 'input_select': 'auswahl', 'switch': 'schalter', 'input_boolean': 'schalter', 'button': 'knopf', 'input_button': 'knopf'}   # KNOPF_V1 (22.12.2026): ein Knopf uebernimmt die Zahlen desselben Griffs
_AKKU_SETZUNG = ('entity', 'wert', 'einheit', 'nenn_w', 'spannung_v', 'weich', 'erneuern_s', 'nachlesen_s', 'ablauf')   # weich: gibt nach, wenn ein zweiter Griff dieselbe Zahl begrenzt; erneuern_s: so oft neu senden; nachlesen_s: nach einem Druck mit Fehler so lange warten, dann im Geraet nachlesen (basis/akku_ha.py)
_AKKU_EINHEITEN = ('W', 'kW', 'MW', '%', 'A')
AKKU_STELLWEG = 'hausakku'
WP_HA = True   # WP_HA_V1 (Paket 29, basis/wp_ha.py): schalten art wp (griffe anheben/sperren) mit ziel art absicht am Stellweg sg_ready -- die Waermepumpe ueber die
# Entities ihrer Hersteller-Integration. Rueckweg: sed -i 's/^WP_HA = True/WP_HA = False/' basis/anlage.py (dann ist art wp ein Befund)
WP_GRIFFE = ('anheben', 'sperren', 'leistung')   # WP_HA_V1: gleich basis/wp_ha.py GRIFFE (anheben Pflicht; leistung = WP_LEISTUNG_V1, die elektrische Leistung einer stufenlosen Waermepumpe)
WP_STELLWEG = 'sg_ready'
GRIFFE_EIGEN = True   # GRIFFE_EIGEN_V1 (ANLAGE_V32, 21.12.2026, Einrichtung der Griffe): am Ding mit Vorlage ersetzen die Griffe des Geraets die der Vorlage, statt sich mit ihnen zu mischen -- sonst blieben Griffe der Vorlage ohne Entity stehen (Befund). Rueckweg: sed -i 's/^GRIFFE_EIGEN = True/GRIFFE_EIGEN = False/' basis/anlage.py
_WP_DOMAINS = dict({k: v for k, v in _AKKU_DOMAINS.items() if v != 'knopf'}, climate='zahl', water_heater='zahl')   # WP_HA_V1: dazu die Soll-Temperatur (climate/water_heater, Attribut temperature)
_WP_SETZUNG = ('entity', 'wert', 'plus')
WAERME = True   # WAERME_V1 (ANLAGE_V43, STROMHEIZUNG_V1): geraet.waerme beschreibt eine elektrische Heizung fuer den Plan -- Nachtspeicher (Schalter, normal an),
# Raum am Schalter (Fuehler, ziel temperatur_halten) oder Raum am Thermostat (schalten art thermostat). Rueckweg: sed -i 's/^WAERME = True/WAERME = False/' basis/anlage.py (dann ist waerme ein Befund)
WAERME_VORLAGEN = {'nachtspeicher': 'speicher', 'stromheizung_raum': 'raum', 'stromheizung_thermostat': 'raum'}   # Vorlage -> bauart; hier ist waerme Pflicht
_WAERME_ZAHLEN = {'kw': (0.1, 30), 'voll_h': (1, 24), 'cop': (1, 6), 'plus_k': (0.5, 5), 'norm_c': (-25, 5)}
_WAERME_NUR = {'voll_h': 'speicher', 'laden': 'speicher', 'plus_k': 'raum'}
WAERME_KONTAKTE_MAX = 3
WASSER = True   # WARMWASSER_PLAN_V1 (ANLAGE_V51, Paket 58): geraet.wasser beschreibt den Warmwasserspeicher einer Warmwasser-Waermepumpe oder eines Elektroboilers fuer den Plan (basis/warmwasser.py).
# Rueckweg: sed -i 's/^WASSER = True/WASSER = False/' basis/anlage.py (dann ist wasser ein Befund)
WASSER_VORLAGEN = {'elektroboiler': 'sperren', 'ww_waermepumpe': 'heben'}   # sperren: Schalter, normal an; heben: Eingang oder Betriebsart, normal aus. Am elektroboiler ist wasser Pflicht
_WASSER_ZAHLEN = {'liter': (30, 2000), 'personen': (1, 20), 'cop': (1, 6), 'eigen_c': (35, 70), 'eigen_k': (2, 20), 'hoch_c': (35, 80), 'warm_c': (38, 70)}
_HYGIENE_ZAHLEN = {'c': (55, 75), 'halten_min': (3, 240), 'alle_tage': (1, 31)}
_HYGIENE_UEBER_K = 1.5   # gleich basis/warmwasser.py HYG_UEBER_K
WAERME_SOLL = (5, 30)   # Wunschtemperatur eines Raums: 90 waere ein Tippfehler, der dauerhaft heizt
LEISTUNG = True   # LEISTUNG_V1 (ANLAGE_V35, 21.12.2026, Heizstab universell): schalten art leistung -- eine Zahl-Entity, die die Leistung eines Geraets
# stufenlos vorgibt (Heizstab mit Leistungssteller), Einheit W, kW oder % der hoechsten Leistung. Rueckweg: sed -i 's/^LEISTUNG = True/LEISTUNG = False/' basis/anlage.py (dann ist art leistung ein Befund)
_LS_SCHLUESSEL = ('einheit', 'min_w', 'schritt_w', 'abstand_w', 'wiederholen_s')
_LS_EINHEITEN = ('W', 'kW', '%')   # gleich basis/treiber_geraet.py LS_EINHEITEN; null = die Einheit der Entity
FERNSTART = True   # V28 FERNSTART_V1 (HAUSHALT_START_V1). Rueckweg: sed -i 's/^FERNSTART = True/FERNSTART = False/' basis/anlage.py (dann ist art fernstart ein Befund)
_DOMAINS_KNOPF = ('button', 'input_button', 'script')   # V28 FERNSTART_V1: der Start-Knopf (Treiber FS_DIENSTE)
_FS_STATUS_SCHLUESSEL = ('entity', 'bereit', 'laeuft', 'schlaf', 'nur_wenn')   # FS_PROGRAMM_V1: schlaf (Zustaende, in denen es sich ausgeschaltet hat), nur_wenn (Tuer zu, Fernstart an)
FS_START_NAMEN = ('home_connect.start_selected_program',)   # START_WEGE_V1: wie treiber_geraet FS_STARTAKTIONEN und geraete_tabelle START_OHNE_NUMMER
_DOMAINS_START_WAHL = ('select', 'input_select')   # START_WEGE_V1: eine Auswahl, deren option das Geraet startet
FS_AKTIONEN_NAMEN = ('miele.set_program',)   # FS_PROGRAMM_V1: wie treiber_geraet FS_AKTIONEN und geraete_tabelle START_AKTIONEN
_HEX32 = re.compile(r'^[0-9a-f]{32}\Z')
_LEISTUNG_ARTEN = ('fest', 'stufen', 'stufenlos')
_ZIEL_PFLICHT = {'temperatur_halten': ('fuehler', 'hysterese_k'), 'waerme_verschieben': ('quelle', 'ziel', 'gefaelle_min_k', 'hoechstens'), 'sollwert': (),
                 'einmal': ('fertig_bis', 'kwh'), 'ueberschuss': ('budget_kwh_tag',), 'speicher': (),
                 'frist': ('alle_tage', 'dauer_min', 'kwh', 'fertig_bis'), 'absicht': ()}   # absicht: AKKU_HA_V1 (folgt der Absicht des Stellwegs, nur art akku)   # GERAET_V1 par. 2.3 (speicher: Felder mit Bau 1b); frist: FRIST_V1 (19.12.2026, Verteiler V147)
FRIST = True   # FRIST_V1: ziel art frist (Aufgabe mit Frist). Rueckweg: sed -i 's/^FRIST = True/FRIST = False/' basis/anlage.py (dann ist frist ein Befund)
_OPS = ('==', '!=', '<', '<=', '>', '>=', 'in', 'nicht_in')   # GERAET_V1 par. 2.6
_BED_SCHLUESSEL = ('entity', 'attribut', 'op', 'wert', 'seit_min', 'frisch_min', 'unlesbar', 'text')
_VERWEIS_SCHLUESSEL = ('entity', 'attribut', 'vorgabe')
_GRUPPE_SCHLUESSEL = ('id', 'entities', 'wahl', 'bereich', 'namen')
_FUEHLER_SCHLUESSEL = ('entity', 'max_alter_h', 'alter_attribut', 'soll')
_SCHRITT_SCHLUESSEL = ('dienst', 'entity', 'entity_je_grund', 'wert', 'warte_s', 'warte_vor_s', 'bestaetige', 'ohne_bestaetigung', 'nur_wenn', 'bei_fehler', 'text')
_DOMAINS_VORGABE = {'schalter': ['switch', 'input_boolean'], 'zahl': ['number', 'input_number']}   # ohne Stellweg-Art entity im Katalog
_HHMM = re.compile(r'^([01][0-9]|2[0-3]):[0-5][0-9]\Z')
_MD5 = re.compile(r'^[0-9a-f]{32}\Z')   # ANLAGE_V22 UMSCHALTEN_VORLAGEN_V1
GERAET_FASSUNG_V2 = 'GERAET_V2'   # ANLAGE_V23 GERAET_V2_V1 (BAU2B par. 2): V1 gilt weiter, ohne die neuen Felder
EINMAL_MODI = ('empfehlung', 'start_planen', 'fernstart')   # V28 FERNSTART_V1: fernstart; V23 (BAU2B E3): ziel einmal modus; der erste = ohne Eintrag (wie heute); ueberschuss ist die Regel eigener Schalter (ziel ueberschuss)
FERTIG_REGELN_MAX = 4   # FRIST_REGEL_V1
EINMAL_V2 = ('modus', 'dauer_min', 'fertig_w', 'fertig_min', 'start_erkennen', 'anlauf_w', 'anmeldung_helfer', 'profil', 'fertig_regeln', 'start_zeiten')   # FRIST_REGEL_V1: fertig_regeln   # V33: anmeldung_helfer, profil   # V23: Felder des Ziels einmal, die nur GERAET_V2 traegt (V28: start_erkennen, anlauf_w)
WORAUS_V2 = ('akku_bis_pct', 'netz_bis_ct')   # V23: woraus.gern/noetig -- auch Akku bzw. Netz (null|Zahl|Verweis)
_SETZT_PFAD = re.compile(r'^[a-z0-9_]+(\.[a-z0-9_]+)*\Z')   # V23: Pfad in modi[].setzt
_DIENST = re.compile(r'^[a-z_]+\.[a-z0-9_]+\Z')
_MELDUNG = 'persistent_notification.'   # ein Schritt, der nur meldet, schreibt keine Entity
_HELFER_DOMAINS = ('counter', 'input_boolean', 'input_number', 'input_select', 'input_text', 'input_datetime', 'timer')   # Helfer von HA: nie an einem Geraet (device)
_PLATZHALTER = re.compile(r'^\$(kontakt(:[a-z0-9_]+)?|fremd_aus|rolle:[a-z0-9_]+\.[a-z0-9_]+)\Z')   # PROFIL_PLATZHALTER_V1: eine Entity des Profils, die der Standort aufloest
_PLATZHALTER_TEXT = re.compile(r'\$(rolle:[a-z0-9_]+\.[a-z0-9_]+|kontakt(?::[a-z0-9_]+)?)')   # PROFIL_PLATZHALTER_V1: im Text einer Meldung
# ANLAGE_V22 SPEICHER_REGEL_V1 (WP_GERAET par. 1): je bekannte Regel die Schluessel von ziel.e (Pflicht, Kann, Listen) und ziel.w; der Code kennt nur Schluessel
SPEICHER_REGELN = {'stiebel_wpm_sg4_v1': {
    'e_pflicht': ('aktiv', 'verteiler', 'kontakt', 'sg_zustand', 'verdichter', 'puffer_kwh', 'isg_unten', 'netz_w', 'soc', 'floor'),
    'e_kann': ('sommer_block', 'ueber_glatt', 'ueber', 'ohm', 'holz_aus_bis', 'urlaub_bis', 'urlaub_ab', 'isg_ziel', 'ruecklauf', 'angehalten', 'lade_w',
               'entlade_w', 'modell', 'sonne', 'zeuge_start', 'zeuge_stopp', 'zeuge_freigabe', 'zaehler_heartbeat'),
    'e_liste': ('geraete_w',),
    'schreibt': {'zaehler_heartbeat': ('counter', 'counter.increment')},   # Schluessel in e, die das Geraet SCHREIBT (Domain, Dienst): zaehlen fuer zwei Schreiber
    'w': ('start_netz_hart', 'start_deadband', 'kap', 'urlaub_auslauf_h', 'puffer_ziel_temp', 'stop_netzbezug', 'mindestlauf_min', 'puffer_start_kwh',
          'puffer_stopp_kwh', 'akku_reserve')}}
_SPEICHER_ZIEL = ('art', 'regel', 'e', 'w', 'fuehler', 'decke', 'platz')   # GERAET_V1 par. 2.3 speicher; Schluessel mit '_' bleiben frei


def _tief_mischen(basis, ueber):
    """GERAET_V1: die Vorlage (basis) mit dem Block des Dings (ueber) -> neues Objekt; Objekte werden gemischt, alles andere (Listen, null,
    Zahlen, Texte) aus ueber ersetzt -- das Geraet gewinnt."""
    if isinstance(basis, dict) and isinstance(ueber, dict):
        r = {k: json.loads(json.dumps(v)) for k, v in basis.items()}
        for k, v in ueber.items():
            r[k] = _tief_mischen(basis[k], v) if k in basis else json.loads(json.dumps(v))
        return r
    return json.loads(json.dumps(ueber))


def vorlage_mischen(vorschlag, roh):
    """der Block eines Geraets ueber dem Vorschlag seiner Vorlage. BEZUG_ERBT_NICHT_V1 (V35): nennt der Block eigene Schwellen ohne bezug_zaehlt, stammen sie aus
    der Zeit davor -- er erbt es nicht (die alten Schwellen liegen unter der Leistung des Geraets, das hiesse Netzbezug auf Dauer). Nennt er seine Leistung,
    aber keine Schwellen, kommen sie aus der Leistung statt aus der Vorlage."""
    g = _tief_mischen(vorschlag, roh)
    _waerme_ableiten(g, roh)   # WAERME_V1
    u = roh
    for k in ('woraus', 'gern', 'ueberschuss'):
        u = u.get(k) if isinstance(u, dict) else None
    if isinstance(u, dict) and ('ein_w' in u or 'aus_w' in u) and 'bezug_zaehlt' not in u:
        g['woraus']['gern']['ueberschuss'].pop('bezug_zaehlt', None)
        return g
    ug, sch, le = _pfad3(g, ('woraus', 'gern', 'ueberschuss')), _pfad3(g, ('schalten',)), _pfad3(g, ('leistung',))
    if ug.get('bezug_zaehlt') is not True or isinstance(u, dict) and ('ein_w' in u or 'aus_w' in u):
        return g
    if sch.get('art') == 'leistung':
        m = sch.get('min_w')
        if _zahl20(m) and m > 0:
            ug['ein_w'], ug['aus_w'] = [round(max(500, m + 300))], [round(max(200, m + 100))]
        return g
    n = len(sch['kontakte']) if sch.get('art') == 'schalter' and isinstance(sch.get('kontakte'), list) else None
    w_eigen = isinstance(roh, dict) and 'w' in _pfad3(roh, ('leistung',))
    if not w_eigen and n and isinstance(le.get('w'), list) and len(le['w']) > n:   # weniger Kontakte als die Vorlage: weniger Stufen
        le['w'] = le['w'][:n]
        w_eigen = True
    if w_eigen:   # eigene Leistung, keine Schwellen: aus der Leistung (wie geraet_flow._schwellen_vorschlag)
        w = le['w'] if isinstance(le['w'], list) else [le['w']] if (n or len(ug.get('ein_w') or [])) == 1 else []
        if w and all(_zahl20(x) for x in w):
            kum = stufen_kumuliert(w, sch.get('kontakte'))
            ug['ein_w'], ug['aus_w'] = [round(k + max(100, 0.1 * k)) for k in kum], [round(k) for k in kum]
        else:
            ug.pop('bezug_zaehlt')
    return g


def _waerme_ableiten(g, roh):
    """WAERME_V1: eine Zahl, eine Quelle -- nennt der Block nur waerme.kw oder nur leistung.w (ebenso waerme.plus_k / ziel.plus_k), folgt das andere daraus
    statt aus der Vorlage. Ohne waerme unveraendert."""
    wa, le, zi = (_pfad3(g, (k,)) for k in ('waerme', 'leistung', 'ziel'))
    if not wa:
        return
    rwa, rle, rzi = (_pfad3(roh, (k,)) for k in ('waerme', 'leistung', 'ziel'))
    if _zahl20(rwa.get('kw')) and 'w' not in rle and le:
        le['w'] = round(rwa['kw'] * 1000)
    elif 'kw' not in rwa and 'w' in rle:
        w = rle['w'] if isinstance(rle['w'], list) else [rle['w']]
        if w and all(_zahl20(x) for x in w):
            wa['kw'] = round(sum(w) / 1000.0, 3)
    if zi.get('art') == 'temperatur_halten':
        if 'plus_k' in rwa and 'plus_k' not in rzi:
            zi['plus_k'] = rwa['plus_k']
        elif 'plus_k' in rzi and 'plus_k' not in rwa:
            wa['plus_k'] = rzi['plus_k']


def stufen_kumuliert(w, kontakte):
    """STUFE_EINZELN_W_V1 (dritter Zweitpruefer 22.12.2026): Leistung, die Stufe k decken muss. Folgen die Kontakte verschiedenen Fuehlern (Heizkoerper oben/unten),
    kann als Stufe 1 auch der groesste allein laufen -- dort zaehlen die k groessten, sonst die ersten k. Rein; dieselbe Regel hat geraet_flow._w_stufen."""
    if len({str(k.get('ziel')) for k in (kontakte if isinstance(kontakte, list) else ()) if isinstance(k, dict)}) > 1:   # kaputte kontakte oder ein kaputtes ziel (Liste) sind ein Befund von pruefe(), kein Absturz
        w = sorted(w, reverse=True)
    return [sum(w[:i + 1]) for i in range(len(w))]


def _tief_setzen(g, pfad, wert):
    """nur fuer den Selbsttest: g[pfad...] = wert"""
    for k in pfad[:-1]:
        g = g[k]
    g[pfad[-1]] = wert


def _pfad3(g, pfad):
    for k in pfad:
        g = g.get(k) if isinstance(g, dict) else None
    return g if isinstance(g, dict) else {}


def _geraete_vorlagen():
    v = katalog().get('geraete_vorlagen')
    return v if isinstance(v, dict) else {}


def _geraete_profile():
    v = katalog().get('geraete_profile')
    return v if isinstance(v, dict) else {}


def _domains(art):
    """die stellbaren Domains je Schalt-Art aus der Stellweg-Art entity des Katalogs (sonst die Vorgabe)"""
    dm = (_stellweg_arten().get('entity') or {}).get('domains') if isinstance(_stellweg_arten().get('entity'), dict) else None
    L = dm.get(art) if isinstance(dm, dict) else None
    return list(L) if isinstance(L, list) and L else list(_DOMAINS_VORGABE.get(art, []))


def _eid_ok(e):
    return isinstance(e, str) and bool(_EID.match(e))


def _ist_verweis(v):
    return isinstance(v, dict) and 'entity' in v


def _verweis_fehler(v, wo, vl):
    """Verweis {entity, attribut?, vorgabe?}; vl = Vorlage (entity null erlaubt)"""
    if not isinstance(v, dict):
        return ['%s: Verweis %s statt {entity, attribut, vorgabe}' % (wo, type(v).__name__)]
    f = ['%s: Verweis mit unbekannten Schluesseln %s' % (wo, ', '.join(sorted(str(k) for k in v if k not in _VERWEIS_SCHLUESSEL)))] if any(k not in _VERWEIS_SCHLUESSEL for k in v) else []
    e = v.get('entity')
    if e is None and not vl:
        f.append('%s: Verweis ohne entity' % wo)
    elif e is not None and not _eid_ok(e):
        f.append('%s: Verweis entity %r ist keine entity_id' % (wo, e))
    if v.get('attribut') is not None and (not isinstance(v['attribut'], str) or not v['attribut']):
        f.append('%s: Verweis attribut %r -- ein Text oder null' % (wo, v['attribut']))
    return f


def _wert_fehler(v, wo, vl, zahl=True, null=False, ab0=False):
    """ein Wert: Zahl (bzw. Text, wenn zahl False) oder Verweis"""
    if _ist_verweis(v):
        return _verweis_fehler(v, wo, vl)
    if v is None and null:
        return []
    if zahl and (not _zahl20(v) or (ab0 and v < 0)):
        return ['%s: %r -- eine Zahl%s oder ein Verweis {entity, vorgabe}' % (wo, v, ' ab 0' if ab0 else '')]
    if not zahl and not (_zahl20(v) or (isinstance(v, str) and v)):
        return ['%s: %r -- eine Zahl, ein Text oder ein Verweis' % (wo, v)]
    return []


def _bedingung_fehler(b, wo, vl, text_pflicht, ph=False):
    """GERAET_V1 par. 2.6; ph: im Profil darf die Entity ein Platzhalter sein (PROFIL_PLATZHALTER_V1)"""
    if not isinstance(b, dict):
        return ['%s: Bedingung %s statt {entity, op, wert, unlesbar, text}' % (wo, type(b).__name__)]
    f = []
    fremd = sorted(str(k) for k in b if k not in _BED_SCHLUESSEL)
    if fremd:
        f.append('%s: Bedingung mit unbekannten Schluesseln %s' % (wo, ', '.join(fremd)))
    if b.get('entity') is None and not vl:
        f.append('%s: Bedingung ohne entity' % wo)
    elif b.get('entity') is not None and not _eid_ok(b['entity']) and not (ph and _ph_ok(b['entity'], True)):
        f.append('%s: Bedingung entity %r ist keine entity_id' % (wo, b['entity']))
    if 'op' not in b or b['op'] is None:
        f.append('%s: Bedingung ohne op' % wo)
    elif b['op'] not in _OPS:
        f.append('%s: Bedingung op %r unbekannt (%s)' % (wo, b['op'], ' '.join(_OPS)))
    if 'wert' not in b:
        f.append('%s: Bedingung ohne wert' % wo)
    elif b.get('op') in ('in', 'nicht_in'):
        if not isinstance(b['wert'], list) or not b['wert'] or any(not (isinstance(x, str) or _zahl20(x)) for x in b['wert']):
            f.append('%s: Bedingung op %s braucht eine Liste aus Texten/Zahlen' % (wo, b['op']))
    elif _ist_verweis(b['wert']):
        f += _verweis_fehler(b['wert'], wo + ' wert', vl)
    elif not (isinstance(b['wert'], str) or _zahl20(b['wert'])):
        f.append('%s: Bedingung wert %r -- Zahl, Text, Liste oder Verweis' % (wo, b['wert']))
    if b.get('attribut') is not None and (not isinstance(b['attribut'], str) or not b['attribut']):
        f.append('%s: Bedingung attribut %r' % (wo, b['attribut']))
    for k in ('seit_min', 'frisch_min'):
        if k in b and (not _zahl20(b[k]) or b[k] < 0):
            f.append('%s: Bedingung %s %r -- eine Zahl ab 0' % (wo, k, b[k]))
    if b.get('unlesbar') not in ('wahr', 'falsch'):
        f.append('%s: Bedingung unlesbar %r -- wahr oder falsch (fail-safe)' % (wo, b.get('unlesbar')))
    if 'text' in b or text_pflicht:
        if not isinstance(b.get('text'), str) or not b['text'].strip():
            f.append('%s: Bedingung ohne text (der Grund, der angezeigt wird)' % wo)
    return f


def _paar_fehler(b, wo):
    if not isinstance(b, list) or len(b) != 2 or not all(_zahl20(x) for x in b) or not b[0] < b[1]:
        return ['%s: %r statt [lo, hi] mit lo < hi' % (wo, b)]
    return []


def _gruppe_fehler(g, wo, vl):
    """Fuehler-Gruppe {id, entities, wahl, bereich} (GERAET_V1 par. 2.3)"""
    if not isinstance(g, dict):
        return ['%s: Fuehler-Gruppe %s statt {id, entities, wahl, bereich}' % (wo, type(g).__name__)]
    f = []
    fremd = sorted(str(k) for k in g if k not in _GRUPPE_SCHLUESSEL)
    if fremd:
        f.append('%s: Fuehler-Gruppe mit unbekannten Schluesseln %s' % (wo, ', '.join(fremd)))
    if not isinstance(g.get('id'), str) or not g['id'].strip():
        f.append('%s: Fuehler-Gruppe ohne id' % wo)
    E = g.get('entities')
    if not isinstance(E, list) or not E:
        f.append('%s: Fuehler-Gruppe ohne entities' % wo)
        E = []
    for i, e in enumerate(E):
        w_ = '%s entities[%d]' % (wo, i)
        if isinstance(e, dict):
            fremd = sorted(str(k) for k in e if k not in _FUEHLER_SCHLUESSEL)
            if fremd:
                f.append('%s: unbekannte Schluessel %s' % (w_, ', '.join(fremd)))
            if e.get('entity') is None and not vl:
                f.append('%s: Fuehler ohne entity' % w_)
            elif e.get('entity') is not None and not _eid_ok(e['entity']):
                f.append('%s: %r ist keine entity_id' % (w_, e['entity']))
            if 'max_alter_h' in e and (not _zahl20(e['max_alter_h']) or e['max_alter_h'] <= 0):
                f.append('%s: max_alter_h %r -- eine Zahl ueber 0' % (w_, e['max_alter_h']))
            if e.get('alter_attribut') is not None and (not isinstance(e['alter_attribut'], str) or not e['alter_attribut']):
                f.append('%s: alter_attribut %r' % (w_, e['alter_attribut']))
            if 'soll' in e:
                f += _wert_fehler(e['soll'], w_ + ' soll', vl)
        elif e is None:
            if not vl:
                f.append('%s: Fuehler ohne entity' % w_)
        elif not _eid_ok(e):
            f.append('%s: %r ist keine entity_id' % (w_, e))
    if g.get('wahl') not in ('erster', 'min', 'max'):
        f.append('%s: wahl %r -- erster, min oder max' % (wo, g.get('wahl')))
    f += _paar_fehler(g.get('bereich'), wo + ' bereich')
    if 'namen' in g and (not isinstance(g['namen'], list) or len(g['namen']) != len(E) or any(not isinstance(x, str) for x in g['namen'])):
        f.append('%s: namen -- je Entity ein Text' % wo)
    return f


def _schritt_fehler(s, wo, unter=False):
    """GERAET_V1 par. 4: Schritt eines Profils (Form: Katalog geraete_profile.<id>.schritt)"""
    if not isinstance(s, dict):
        return ['%s: Schritt %s statt {dienst, entity, ..., bei_fehler, text}' % (wo, type(s).__name__)]
    f = []
    fremd = sorted(str(k) for k in s if k not in _SCHRITT_SCHLUESSEL)
    if fremd:
        f.append('%s: Schritt mit unbekannten Schluesseln %s' % (wo, ', '.join(fremd)))
    d = s.get('dienst')
    if d is not None and (not isinstance(d, str) or not _DIENST.match(d)):
        f.append('%s: dienst %r -- domain.dienst oder null' % (wo, d))
    e = s.get('entity')
    ents = e if isinstance(e, list) else ([] if e is None else [e])
    if (isinstance(e, list) and not e) or any(not _eid_ok(x) and not _ph_ok(x, True) for x in ents):   # PROFIL_PLATZHALTER_V1
        f.append('%s: entity %r -- eine entity_id oder ein Platzhalter, eine Liste davon oder null' % (wo, e))
    jg = s.get('entity_je_grund')
    if jg is not None and (not isinstance(jg, dict) or not jg or any(not isinstance(k, str) or not (_eid_ok(v) or _ph_ok(v)) for k, v in jg.items())):
        f.append('%s: entity_je_grund -- {grund: entity_id}' % wo)
    if isinstance(d, str) and not d.startswith(_MELDUNG) and not ents and not jg:
        f.append('%s: dienst %s ohne entity' % (wo, d))
    if d is None and 'bestaetige' not in s:
        f.append('%s: ein Schritt ohne dienst wartet nur -- bestaetige fehlt' % wo)
    for k in ('warte_s', 'warte_vor_s'):
        if k in s and (not _zahl20(s[k]) or s[k] < 0):
            f.append('%s: %s %r -- eine Zahl ab 0' % (wo, k, s[k]))
    if 'bestaetige' in s:
        b = s['bestaetige']
        if not isinstance(b, dict) or sorted(b) != ['entity', 'frist_s', 'wert'] or not (_eid_ok(b.get('entity')) or _ph_ok(b.get('entity'))) or not _zahl20(b.get('frist_s')) or b['frist_s'] <= 0 \
                or not (isinstance(b.get('wert'), str) or _zahl20(b.get('wert'))):
            f.append('%s: bestaetige -- {entity, wert, frist_s > 0}' % wo)
    if 'ohne_bestaetigung' in s:
        if 'bestaetige' not in s or unter or not isinstance(s['ohne_bestaetigung'], list):
            f.append('%s: ohne_bestaetigung nur als Liste an einem Schritt mit bestaetige' % wo)
        else:
            for i, u in enumerate(s['ohne_bestaetigung']):
                f += _schritt_fehler(u, '%s ohne_bestaetigung[%d]' % (wo, i), unter=True)
    if 'nur_wenn' in s:
        nw = s['nur_wenn']
        if not isinstance(nw, dict) or len(nw) != 1 or list(nw)[0] not in ('alle', 'eine') or not isinstance(list(nw.values())[0], list) or not list(nw.values())[0]:
            f.append('%s: nur_wenn -- {alle|eine: [Bedingung, ...]}' % wo)
        else:
            for i, b in enumerate(list(nw.values())[0]):
                f += _bedingung_fehler(b, '%s nur_wenn[%d]' % (wo, i), False, False, ph=True)
    K_ = katalog().get('eintraege') if isinstance(katalog().get('eintraege'), dict) else {}
    for x in sorted(set(m.group(1)[6:] for m in _PLATZHALTER_TEXT.finditer(json.dumps(s)) if m.group(1).startswith('rolle:'))):   # PROFIL_PLATZHALTER_V1
        if x not in K_:
            f.append('%s: Platzhalter $rolle:%s -- kein Schluessel des Katalogs' % (wo, x))
    if s.get('bei_fehler') not in ('abbrechen', 'weiter'):
        f.append('%s: bei_fehler %r -- abbrechen oder weiter' % (wo, s.get('bei_fehler')))
    if not isinstance(s.get('text'), str) or not s['text'].strip():
        f.append('%s: Schritt ohne text (Herkunft)' % wo)
    return f


def _profil_schritte(p):
    """-> [Schritt, ...] aller Folgen eines Profils, auch ohne_bestaetigung (fuer die schreibenden Entities)"""
    r = []
    if isinstance(p, dict):
        H = p.get('halten') if isinstance(p.get('halten'), dict) else {}
        for L in (p.get('ein'), p.get('aus'), H.get('ein'), H.get('aus')):
            for s in (L if isinstance(L, list) else []):
                if isinstance(s, dict):
                    r.append(s)
                    r += [u for u in (s.get('ohne_bestaetigung') if isinstance(s.get('ohne_bestaetigung'), list) else []) if isinstance(u, dict)]
    return r


def _profil_fehler(pid, p):
    wo = 'Profil %s' % pid
    if not isinstance(p, dict) or not isinstance(p.get('text'), str) or not p['text'].strip():
        return ['%s: ohne text' % wo]
    f = []
    H = p.get('halten')
    if not isinstance(p.get('ein'), list) or not p['ein'] or not isinstance(p.get('aus'), list) or not p['aus'] or not isinstance(H, dict) \
            or sorted(H) != ['aus', 'ein'] or not all(isinstance(H[k], list) for k in H):
        return ['%s: ein, aus (nicht leer) und halten {ein, aus} -- Listen von Schritten' % wo]
    for n, L in (('ein', p['ein']), ('aus', p['aus']), ('halten.ein', H['ein']), ('halten.aus', H['aus'])):
        for i, s in enumerate(L):
            f += _schritt_fehler(s, '%s %s[%d]' % (wo, n, i))
    return f


def _ph_ok(x, liste=False):
    """PROFIL_PLATZHALTER_V1: ist x ein Platzhalter ($kontakt[:id], $rolle:<schluessel>, mit liste auch $fremd_aus)?"""
    return isinstance(x, str) and bool(_PLATZHALTER.match(x)) and (liste or x != '$fremd_aus')


def _kennung(n, g):
    """GERAET_OHNE_HA_V1: woran schutz.fremd_aus eines anderen Geraets das Geraet n (Block g) erkennt -- seine ha_regel und 'geraet:<n>'."""
    hr = set(x for x in g.get('ha_regel') if isinstance(x, str)) if isinstance(g, dict) and isinstance(g.get('ha_regel'), list) else set()
    if GERAET_OHNE_HA and isinstance(n, str):
        hr.add('geraet:' + n)
    return hr


def _profil_aufloesen(g, n, G, reihe):
    """PROFIL_PLATZHALTER_V1: das Profil des Geraets n (Block g, gemischt) mit den Entities des Standorts -> (Profil | None, [Befund]). G = {id: Block}
    aller Geraete, reihe = ihre Reihenfolge. $kontakt = der erste Kontakt, $kontakt:<id> = der Kontakt mit dieser id, $rolle:<k> = ent(k) (eine
    Einzel-Rolle), $fremd_aus = die Kontakte der anderen Geraete, die eine ha_regel von n in schutz.fremd_aus nennen (Reihenfolge des Standorts;
    leer -> der Schritt entfaellt; in nur_wenn je Entity eine Bedingung). Texte einer Meldung: $rolle/$kontakt ersetzt. Rein bis auf ent()."""
    sch = g.get('schalten') if isinstance(g.get('schalten'), dict) else {}
    pid = sch.get('profil')
    p = _geraete_profile().get(pid) if isinstance(pid, str) else None
    if not isinstance(p, dict):
        return None, []
    K = [k for k in (sch.get('kontakte') if isinstance(sch.get('kontakte'), list) else []) if isinstance(k, dict)]
    hr = _kennung(n, g)   # GERAET_OHNE_HA_V1 (V23: nur ha_regel)
    fa = []
    for m in reihe:
        b = G.get(m) if m != n else None
        su = b.get('schutz') if isinstance(b, dict) and isinstance(b.get('schutz'), dict) else {}
        if isinstance(su.get('fremd_aus'), list) and hr & set(x for x in su['fremd_aus'] if isinstance(x, str)):
            fa += [k['entity'] for k in ((b.get('schalten') or {}).get('kontakte') or []) if isinstance(k, dict) and _eid_ok(k.get('entity'))]
    f = []

    def eins(x):
        if not isinstance(x, str) or not x.startswith('$'):
            return x
        if x == '$kontakt' or x.startswith('$kontakt:'):
            k = next((k for k in K if x == '$kontakt' or k.get('id') == x[9:]), None)
            if k is None or not _eid_ok(k.get('entity')):
                f.append('Profil %s: %s nicht aufloesbar (kein solcher Kontakt mit entity)' % (pid, x)); return x
            return k['entity']
        if x.startswith('$rolle:'):
            try:
                e = ent(x[7:])
            except (KeyError, RolleFehlt, ValueError) as y:
                f.append('Profil %s: %s nicht aufloesbar (%s)' % (pid, x, str(y).replace('anlage: ', '', 1)[:120])); return x
            if not _eid_ok(e):
                f.append('Profil %s: %s nicht aufloesbar (keine einzelne Entity)' % (pid, x)); return x
            return e
        f.append('Profil %s: %s hier nicht erlaubt' % (pid, x)); return x

    def text(v):
        if isinstance(v, str):
            return _PLATZHALTER_TEXT.sub(lambda m: eins('$' + m.group(1)), v)
        if isinstance(v, dict):
            return {k: text(w) for k, w in v.items()}
        return v

    def schritt(s):
        s = json.loads(json.dumps(s))
        e = s.get('entity')
        if isinstance(e, list) or e == '$fremd_aus':
            L = []
            for x in (e if isinstance(e, list) else [e]):
                L += list(fa) if x == '$fremd_aus' else [eins(x)]
            if not L:
                return None   # nichts abzuwerfen: der Schritt entfaellt
            s['entity'] = L
        elif e is not None:
            s['entity'] = eins(e)
        if isinstance(s.get('entity_je_grund'), dict):
            s['entity_je_grund'] = {k: eins(v) for k, v in s['entity_je_grund'].items()}
        if isinstance(s.get('bestaetige'), dict):
            s['bestaetige']['entity'] = eins(s['bestaetige'].get('entity'))
        if isinstance(s.get('nur_wenn'), dict):
            for k, B in list(s['nur_wenn'].items()):
                neu = []
                for b in (B if isinstance(B, list) else []):
                    if isinstance(b, dict) and b.get('entity') == '$fremd_aus':
                        neu += [dict(b, entity=x) for x in fa]
                    else:
                        neu.append(dict(b, entity=eins(b.get('entity'))) if isinstance(b, dict) else b)
                if not neu:
                    return None
                s['nur_wenn'][k] = neu
        if 'wert' in s:
            s['wert'] = text(s['wert'])
        if isinstance(s.get('ohne_bestaetigung'), list):
            s['ohne_bestaetigung'] = [u for u in (schritt(u) for u in s['ohne_bestaetigung']) if u is not None]
        return s

    def folge(L):
        return [s for s in (schritt(s) for s in (L if isinstance(L, list) else []) if isinstance(s, dict)) if s is not None]
    H = p.get('halten') if isinstance(p.get('halten'), dict) else {}
    r = dict(json.loads(json.dumps(p)), ein=folge(p.get('ein')), aus=folge(p.get('aus')), halten={'ein': folge(H.get('ein')), 'aus': folge(H.get('aus'))})
    return r, [x for i, x in enumerate(f) if x not in f[:i]]


D2_STELLT = ('betriebsart', 'abgabe_w', 'ladegrenze')   # GRIFF_D2_V1: die Felder des Zusatzakkus, die das Schreibtor fuer den Stellweg d2 haelt (STELLGLIEDER['d2'])


def _schreib_entities(g, prof=None):
    """-> [(entity, woher, dienst)] die Entities, die das Geraet g (gemischt) schreibt: Kontakte, schalten.entity, Profil-Schritte (ohne Meldungen).
    prof = das aufgeloeste Profil (PROFIL_PLATZHALTER_V1); ohne es zaehlen nur die Entities des Katalog-Profils, die keine Platzhalter sind."""
    r = []
    sch = g.get('schalten') if isinstance(g.get('schalten'), dict) else {}
    for k in (sch.get('kontakte') if isinstance(sch.get('kontakte'), list) else []):
        if isinstance(k, dict) and _eid_ok(k.get('entity')):
            r.append((k['entity'], 'kontakt', None))
    if _eid_ok(sch.get('entity')):
        r.append((sch['entity'], 'entity', None))
    for n_, L_ in sorted((sch.get('griffe') if isinstance(sch.get('griffe'), dict) else {}).items(), key=str):   # GRIFF_SCHREIBER_V1: Akku und Waermepumpe ueber Griffe
        r += [(s_['entity'], 'griff', None) for s_ in (L_ if isinstance(L_, list) else []) if isinstance(s_, dict) and _eid_ok(s_.get('entity')) and (s_['entity'], 'griff', None) not in r]
    p = prof if prof is not None else (_geraete_profile().get(sch.get('profil')) if isinstance(sch.get('profil'), str) else None)
    zi = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}   # ANLAGE_V22: Schluessel in ziel.e, die das Geraet schreibt (zaehler_heartbeat)
    R_ = SPEICHER_REGELN.get(zi.get('regel')) if zi.get('art') == 'speicher' and isinstance(zi.get('regel'), str) else None
    for k_, (_dom, d_) in sorted(((R_ or {}).get('schreibt') or {}).items()):
        if isinstance(zi.get('e'), dict) and _eid_ok(zi['e'].get(k_)):
            r.append((zi['e'][k_], 'profil', d_))
    for s in _profil_schritte(p):
        d = s.get('dienst')
        if not isinstance(d, str) or d.startswith(_MELDUNG):
            continue
        e = s.get('entity'); jg = s.get('entity_je_grund')
        for x in (e if isinstance(e, list) else [e]) + (list(jg.values()) if isinstance(jg, dict) else []):
            if _eid_ok(x):
                r.append((x, 'profil', d))
    return r


def _zeuge_fehler(z):   # ZEUGE_BLOCK_V1 (Strang B, 13.12.2026): die Form; welche Arten es gibt, weiss basis/treiber_geraet.py (unbekannt: Zeuge null mit Grund)
    if not isinstance(z, dict) or not isinstance(z.get('art'), str) or not z['art'].strip() or not isinstance(z.get('entities'), dict) or not z['entities']:
        return True
    if any(k not in ('art', 'entities', 'frisch_min', 'schwellen') for k in z):
        return True
    for v in z['entities'].values():
        L = list(v.values()) if isinstance(v, dict) else [v]
        if not L or any(not isinstance(x, str) or not _eid_ok(x) for x in L):
            return True
    if 'frisch_min' in z and (not _zahl20(z['frisch_min']) or z['frisch_min'] <= 0):
        return True
    sw = z.get('schwellen')
    if sw is not None and (not isinstance(sw, dict) or any(not isinstance(sw.get(k), list) or not all(_zahl20(x) for x in sw[k]) for k in ('ein_w', 'aus_w'))):
        return True
    return False


def _speicher_fehler(zi, wo, vl, sch):
    """ANLAGE_V22 SPEICHER_REGEL_V1: ziel.art speicher -> Befunde. Ohne regel wie V21 (keine). sch = schalten (art schalter) fuer den Kontakt-Abgleich."""
    if 'regel' not in zi:
        return []
    r = zi['regel']
    if not isinstance(r, str) or r not in SPEICHER_REGELN:
        return ['%s: ziel speicher regel %r unbekannt (bekannt: %s)' % (wo, r, ', '.join(sorted(SPEICHER_REGELN)))]
    R = SPEICHER_REGELN[r]; f = []
    fremd = sorted(str(k) for k in zi if k not in _SPEICHER_ZIEL and not str(k).startswith('_'))
    if fremd:
        f.append('%s: ziel speicher mit unbekannten Schluesseln %s' % (wo, ', '.join(fremd)))
    e = zi.get('e')
    if not isinstance(e, dict):
        f.append('%s: ziel speicher e -- ein Objekt {schluessel: entity} (Regel %s)' % (wo, r))
    else:
        bekannt = R['e_pflicht'] + R['e_kann'] + R['e_liste']
        un = sorted(str(k) for k in e if k not in bekannt)
        if un:
            f.append('%s: ziel speicher e mit unbekannten Schluesseln %s (Regel %s)' % (wo, ', '.join(un), r))
        fehlt = [k for k in R['e_pflicht'] if k not in e]
        if fehlt:
            f.append('%s: ziel speicher e ohne Pflicht-Schluessel %s (Regel %s)' % (wo, ', '.join(fehlt), r))
        for k in sorted(k_ for k_ in e if k_ in bekannt):
            v = e[k]
            if k in R['e_liste']:
                if not isinstance(v, list) or not v or any(not (_eid_ok(x) or (vl and x is None)) for x in v) or len(set(map(str, v))) != len(v):
                    f.append('%s: ziel speicher e.%s -- eine Liste verschiedener entity_id' % (wo, k))
            elif not (_eid_ok(v) or (vl and v is None)):
                f.append('%s: ziel speicher e.%s %r ist keine entity_id' % (wo, k, v))
        for k, (dom_, _d) in sorted(R.get('schreibt', {}).items()):   # ein geschriebener Schluessel nur in seiner Domain (Zweig C zaehlt mit counter.increment)
            if _eid_ok(e.get(k)) and e[k].split('.', 1)[0] != dom_:
                f.append('%s: ziel speicher e.%s %s -- nur %s.* (das Geraet schreibt ihn)' % (wo, k, e[k], dom_))
        ks = [x.get('entity') for x in (sch.get('kontakte') if isinstance(sch.get('kontakte'), list) else []) if isinstance(x, dict)]
        if _eid_ok(e.get('kontakt')) and ks and e['kontakt'] not in ks:
            f.append('%s: ziel speicher e.kontakt %s ist kein Kontakt des Geraets (%s)' % (wo, e['kontakt'], ', '.join(str(x) for x in ks)))
    if 'w' in zi:
        w = zi['w']
        if not isinstance(w, dict):
            f.append('%s: ziel speicher w -- ein Objekt {schluessel: Verweis}' % wo)
        else:
            un = sorted(str(k) for k in w if k not in R['w'])
            if un:
                f.append('%s: ziel speicher w mit unbekannten Schluesseln %s (Regel %s)' % (wo, ', '.join(un), r))
            for k in sorted(k_ for k_ in w if k_ in R['w']):
                v = w[k]
                if not _ist_verweis(v):
                    f.append('%s: ziel speicher w.%s -- ein Verweis {entity, vorgabe}' % (wo, k)); continue
                f += _verweis_fehler(v, '%s: ziel speicher w.%s' % (wo, k), vl)
                if v.get('vorgabe') is not None and not _zahl20(v['vorgabe']):
                    f.append('%s: ziel speicher w.%s vorgabe %r -- eine Zahl oder null' % (wo, k, v['vorgabe']))
    return f


def _akku_fehler(sch, wo, vl):
    """AKKU_HA_V1: schalten art akku -> Befunde. griffe {griff: [Setzung]}; eine Setzung: entity (null nur in der Vorlage) einer stellbaren Domain,
    wert eine Zahl (Zahl-Entity), on/off (Schalter), eine Option (Auswahl) oder '$w' (nur Zahl, nur Leistungs-Griffe); einheit W/kW/MW/%/A
    (% braucht nenn_w, A braucht spannung_v); netzladen braucht eine Setzung mit $w. bereiche {entity: [min, max]} optional."""
    f = []
    if any(k in sch for k in ('kontakte', 'entity', 'bereich', 'schritt', 'bestaetige')) or sch.get('profil') is not None:
        f.append('%s: art akku ohne kontakte, entity, bereich, schritt, bestaetige und profil' % wo)
    if sch.get('normal') not in (None, 'frei'):
        f.append('%s: art akku -- schalten normal frei (jede gestellte Entity zurueck auf ihren Grundwert)' % wo)
    G = sch.get('griffe')
    if not isinstance(G, dict) or not G:
        return f + ['%s: schalten griffe -- {griff: [Setzung]} mit mindestens einem Griff (%s)' % (wo, ', '.join(AKKU_GRIFFE))]
    for n, L in G.items():
        w_ = '%s: Griff %s' % (wo, n)
        if n not in AKKU_GRIFFE:
            f.append('%s unbekannt (%s)' % (w_, ', '.join(AKKU_GRIFFE))); continue
        if not isinstance(L, list) or not L:
            f.append('%s -- eine Liste von Setzungen' % w_); continue
        hat_w = False
        if all(isinstance(z, dict) and str(z.get('entity')).split('.', 1)[0] in ('button', 'input_button') for z in L):
            f.append('%s: nur ein Knopf -- er hat keinen Zustand' % w_)
        for i, z in enumerate(L):
            wz = '%s[%d]' % (w_, i)
            if not isinstance(z, dict) or 'entity' not in z or 'wert' not in z or any(k not in _AKKU_SETZUNG for k in z):
                f.append('%s -- {entity, wert[, einheit, nenn_w, spannung_v]}' % wz); continue
            e, w = z['entity'], z['wert']
            a = None
            if e is None:
                if not vl:
                    f.append('%s: entity fehlt' % wz)
            elif not _eid_ok(e) or e.split('.', 1)[0] not in _AKKU_DOMAINS:
                f.append('%s: entity %r -- aus %s' % (wz, e, '/'.join(_AKKU_DOMAINS)))
            else:
                a = _AKKU_DOMAINS[e.split('.', 1)[0]]
            if w == '$w':
                hat_w = True
                if n not in AKKU_GRIFF_W:
                    f.append('%s: $w nur in %s' % (wz, ', '.join(AKKU_GRIFF_W)))
                if a not in (None, 'zahl'):
                    f.append('%s: $w nur an einer Zahl-Entity' % wz)
            elif a == 'knopf':
                if w != 'press':
                    f.append('%s: wert %r -- ein Knopf nimmt nur press' % (wz, w))
            elif a == 'zahl' and not _zahl20(w):
                f.append('%s: wert %r -- eine Zahl' % (wz, w))
            elif a == 'schalter' and w not in ('on', 'off'):
                f.append('%s: wert %r -- on oder off' % (wz, w))
            elif a == 'auswahl' and (not isinstance(w, str) or not w.strip()):
                f.append('%s: wert %r -- eine Option' % (wz, w))
            elif a is None and not (_zahl20(w) or (isinstance(w, str) and w.strip())):
                f.append('%s: wert %r -- Zahl, on/off, Option oder $w' % (wz, w))
            if z.get('weich') is not None and z['weich'] is not True:
                f.append('%s: weich %r -- true' % (wz, z['weich']))
            if z.get('erneuern_s') is not None and not (_zahl20(z['erneuern_s']) and 60 <= z['erneuern_s'] <= 86400):
                f.append('%s: erneuern_s %r -- 60 bis 86400' % (wz, z['erneuern_s']))
            if z.get('nachlesen_s') is not None and not (a == 'knopf' and _zahl20(z['nachlesen_s']) and 120 <= z['nachlesen_s'] <= 3600):   # DRUCK_LESEN_V1
                f.append('%s: nachlesen_s %r -- nur an einem Knopf, 120 bis 3600' % (wz, z['nachlesen_s']))
            if z.get('ablauf') is not None:   # GERAET_RUECKFALL_V1: die Laufzeit der Betriebsart davor; ihre Zahl zaehlt im Geraet herunter
                vor = L[i - 1] if i and isinstance(L[i - 1], dict) else {}
                if not (z['ablauf'] is True and a == 'zahl' and _zahl20(w) and _zahl20(z.get('erneuern_s')) and z['erneuern_s'] < w and i == len(L) - 1
                        and _AKKU_DOMAINS.get(str(vor.get('entity')).split('.', 1)[0]) in ('auswahl', 'schalter')):
                    f.append('%s: ablauf %r -- true, nur an der letzten Zahl nach einer Betriebsart, mit erneuern_s kleiner als wert' % (wz, z['ablauf']))
            ei = z.get('einheit')
            if ei is not None and ei not in _AKKU_EINHEITEN:
                f.append('%s: einheit %r -- %s' % (wz, ei, '/'.join(_AKKU_EINHEITEN)))
            if ei == '%' and not (_zahl20(z.get('nenn_w')) and z['nenn_w'] > 0) and not (vl and z.get('nenn_w') is None):
                f.append('%s: einheit %% braucht nenn_w > 0' % wz)
            if ei == 'A' and not (_zahl20(z.get('spannung_v')) and z['spannung_v'] > 0) and not (vl and z.get('spannung_v') is None):
                f.append('%s: einheit A braucht spannung_v > 0' % wz)
        if n == 'netzladen' and not hat_w:
            f.append('%s: braucht eine Setzung mit $w (die Ladeleistung)' % w_)
    B = sch.get('bereiche')
    if B is not None:
        if not isinstance(B, dict):
            f.append('%s: schalten bereiche -- {entity: [min, max]}' % wo)
        else:
            for e, b in B.items():
                if not _eid_ok(e):
                    f.append('%s: bereiche %r ist keine entity_id' % (wo, e))
                f += _paar_fehler(b, '%s: bereiche %s' % (wo, e))
    return f


def _wp_leistung_fehler(z, L, G, wz, vl):
    """WP_LEISTUNG_V1: der Griff leistung -> Befunde. Genau eine Setzung {entity, wert: '$w', einheit: W|kW|%, nenn_w (nur bei %)} an einer Zahl-Entity, die in keinem
    anderen Griff steht."""
    if not isinstance(z, dict) or 'entity' not in z or z.get('wert') != '$w' or z.get('einheit') not in ('W', 'kW', '%') or any(k not in ('entity', 'wert', 'einheit', 'nenn_w') for k in z):
        return ['%s -- {entity, wert: $w, einheit: W, kW oder %%}' % wz]
    f = []; e = z['entity']
    if len(L) != 1:
        f.append('%s: genau eine Zahl gibt die Leistung vor' % wz)
    if (z['einheit'] == '%') != (_zahl20(z.get('nenn_w')) and z['nenn_w'] > 0):
        f.append('%s: nenn_w (W) genau bei Einheit %%' % wz)
    if e is None:
        if not vl:
            f.append('%s: entity fehlt' % wz)
    elif not _eid_ok(e) or _AKKU_DOMAINS.get(e.split('.', 1)[0]) != 'zahl':
        f.append('%s: entity %r -- aus number/input_number' % (wz, e))
    elif any(isinstance(x, dict) and x.get('entity') == e for n, M in G.items() if n != 'leistung' and isinstance(M, list) for x in M):
        f.append('%s: entity %s steht auch in einem anderen Griff' % (wz, e))
    return f


def _wp_fehler(sch, wo, vl):
    """WP_HA_V1: schalten art wp -> Befunde. griffe {anheben: [Setzung], sperren?: [Setzung]}; eine Setzung: entity (null nur in der Vorlage) einer
    stellbaren Domain (dazu climate/water_heater = Soll-Temperatur) und genau eins von wert (Zahl/on|off/Option wie am Akku) oder plus (nur Zahl, ungleich 0:
    Grundwert + plus). bereiche {entity: [min, max]} optional."""
    f = []
    if any(k in sch for k in ('kontakte', 'entity', 'bereich', 'schritt', 'bestaetige')) or sch.get('profil') is not None:
        f.append('%s: art wp ohne kontakte, entity, bereich, schritt, bestaetige und profil' % wo)
    if sch.get('normal') not in (None, 'frei'):
        f.append('%s: art wp -- schalten normal frei (jede gestellte Entity zurueck auf ihren Grundwert)' % wo)
    G = sch.get('griffe')
    if not isinstance(G, dict) or 'anheben' not in G:
        return f + ['%s: schalten griffe -- {anheben: [Setzung], sperren: [Setzung]} (anheben Pflicht)' % wo]
    for n, L in G.items():
        w_ = '%s: Griff %s' % (wo, n)
        if n not in WP_GRIFFE:
            f.append('%s unbekannt (%s)' % (w_, ', '.join(WP_GRIFFE))); continue
        if not isinstance(L, list) or not L:
            f.append('%s -- eine Liste von Setzungen' % w_); continue
        ents = set()
        for i, z in enumerate(L):
            wz = '%s[%d]' % (w_, i)
            if n == 'leistung':   # WP_LEISTUNG_V1
                f += _wp_leistung_fehler(z, L, G, wz, vl); continue
            if isinstance(z, dict) and z.get('wert') == '$w':
                f.append('%s: $w nur im Griff leistung' % wz); continue
            if not isinstance(z, dict) or 'entity' not in z or ('wert' in z) == ('plus' in z) or any(k not in _WP_SETZUNG for k in z):
                f.append('%s -- {entity, wert} oder {entity, plus}' % wz); continue
            e = z['entity']
            a = None
            if e is None:
                if not vl:
                    f.append('%s: entity fehlt' % wz)
            elif not _eid_ok(e) or e.split('.', 1)[0] not in _WP_DOMAINS:
                f.append('%s: entity %r -- aus %s' % (wz, e, '/'.join(_WP_DOMAINS)))
            else:
                mo_ = e.split('.', 1)[0] in ('climate', 'water_heater') and isinstance(z.get('wert'), str) and bool(z['wert'].strip())   # GRIFF_MODUS_V1: ein Text dort ist die Betriebsart (z. B. off)
                if (e, mo_) in ents:
                    f.append('%s: entity %s zweimal im Griff' % (wz, e))
                else:
                    a = 'auswahl' if mo_ else _WP_DOMAINS[e.split('.', 1)[0]]
                    ents.add((e, mo_))
            if 'plus' in z:
                if a not in (None, 'zahl'):
                    f.append('%s: plus nur an einer Zahl-Entity' % wz)
                elif not _zahl20(z['plus']) or z['plus'] == 0:
                    f.append('%s: plus %r -- eine Zahl ungleich 0' % (wz, z['plus']))
                continue
            w = z['wert']
            if a == 'zahl' and not _zahl20(w):
                f.append('%s: wert %r -- eine Zahl' % (wz, w))
            elif a == 'schalter' and w not in ('on', 'off'):
                f.append('%s: wert %r -- on oder off' % (wz, w))
            elif a == 'auswahl' and (not isinstance(w, str) or not w.strip()):
                f.append('%s: wert %r -- eine Option' % (wz, w))
            elif a is None and not (_zahl20(w) or (isinstance(w, str) and w.strip())):
                f.append('%s: wert %r -- Zahl, on/off oder Option' % (wz, w))
    B = sch.get('bereiche')
    if B is not None:
        if not isinstance(B, dict):
            f.append('%s: schalten bereiche -- {entity: [min, max]}' % wo)
        else:
            for e, b in B.items():
                if not _eid_ok(e):
                    f.append('%s: bereiche %r ist keine entity_id' % (wo, e))
                f += _paar_fehler(b, '%s: bereiche %s' % (wo, e))
    return f


def _fenster_falsch(L):
    """[["HH:MM", "HH:MM"], ...], keins leer (Ladezeiten einer Heizung, Warmzeiten eines Wasserspeichers)"""
    return not isinstance(L, list) or not L or any(not isinstance(p, list) or len(p) != 2 or not all(isinstance(x, str) and _HHMM.match(x) for x in p) or p[0] == p[1] for p in L)


def _waerme_fehler(g, wo, vl):
    """WAERME_V1 (V43): geraet.waerme {bauart, kw, voll_h?, cop?, plus_k?, norm_c?, laden?} -> Befunde: Grenzen und ob der Rest des Blocks dazu passt."""
    vid, wa = g.get('vorlage'), g.get('waerme')
    soll = WAERME_VORLAGEN.get(vid) if isinstance(vid, str) else None
    sch, zi = _d_(g['schalten']), _d_(g['ziel'])
    if not WAERME:
        return ['%s: waerme -- die Stromheizung ist abgeschaltet (WAERME = False)' % wo] if wa is not None or soll or sch.get('art') == 'thermostat' else []
    if wa is None and 'waerme' not in g:
        return ['%s: waerme fehlt -- {bauart, kw, ...} (Heizen mit Strom)' % wo] if soll or sch.get('art') == 'thermostat' else []
    if not isinstance(wa, dict):
        return ['%s: waerme -- {bauart, kw, ...}' % wo]
    f, w_ = [], wo + ': waerme'
    fremd = sorted(str(k) for k in wa if k not in _WAERME_ZAHLEN and k not in ('bauart', 'laden'))
    if fremd:
        f.append('%s mit unbekannten Schluesseln %s' % (w_, ', '.join(fremd)))
    ba = wa.get('bauart')
    if ba not in ('speicher', 'raum'):
        return f + ['%s bauart %r -- speicher oder raum' % (w_, ba)]
    if soll and ba != soll:
        f.append('%s bauart %s passt nicht zur Vorlage %s (%s)' % (w_, ba, vid, soll))
    if 'kw' not in wa:
        f.append('%s kw fehlt (Leistung der Heizung)' % w_)
    for k, (lo, hi) in _WAERME_ZAHLEN.items():
        if k in wa and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):
            f.append('%s %s %r -- eine Zahl von %s bis %s' % (w_, k, wa[k], lo, hi))
    for k, b_ in _WAERME_NUR.items():
        if k in wa and b_ != ba:
            f.append('%s %s nur bei bauart %s' % (w_, k, b_))
    L = wa.get('laden')
    if L is not None and _fenster_falsch(L):
        f.append('%s laden -- [["HH:MM", "HH:MM"], ...] oder null (immer)' % w_)
    w = _d_(g['leistung']).get('w')
    w = w if isinstance(w, list) else [w]
    if _zahl20(wa.get('kw')) and all(_zahl20(x) for x in w) and abs(sum(w) - wa['kw'] * 1000.0) > max(1.0, 10.0 * wa['kw']):
        f.append('%s kw %s und leistung w %s widersprechen sich' % (w_, wa['kw'], sum(w)))
    if g['stellweg'] is not None:
        f.append('%s: eine Stromheizung hat ihren eigenen Stellweg -- stellweg null' % wo)
    art, K = sch.get('art'), [k for k in (sch.get('kontakte') if isinstance(sch.get('kontakte'), list) else []) if isinstance(k, dict)]
    no = _d_(_d_(g['woraus']).get('noetig'))
    if sch.get('profil') is not None:
        f.append('%s: eine Stromheizung hat kein Profil' % wo)
    if len(K) > WAERME_KONTAKTE_MAX:
        f.append('%s: eine Stromheizung hat hoechstens %d Schalter' % (wo, WAERME_KONTAKTE_MAX))
    if ba == 'raum' and _zahl20(zi.get('soll')) and not WAERME_SOLL[0] <= zi['soll'] <= WAERME_SOLL[1]:
        f.append('%s: Wunschtemperatur %s -- ein Raum hat %s bis %s Grad' % (wo, zi['soll'], *WAERME_SOLL))
    if ba == 'speicher':
        if art != 'schalter':
            f.append('%s: ein Nachtspeicher haengt an Schaltern -- schalten art schalter' % wo)
        elif sch.get('normal') != 'an':
            f.append('%s: ein Nachtspeicher bleibt ohne die App an -- schalten normal an (fassung %s)' % (wo, GERAET_FASSUNG_V2))
        if zi.get('art') != 'absicht':
            f.append('%s: ein Nachtspeicher folgt dem Plan -- ziel art absicht' % wo)
        if no.get('immer') is not True:
            f.append('%s: ein Nachtspeicher bleibt ohne Vorgabe des Plans an -- woraus noetig immer true' % wo)
    elif art == 'schalter':
        G = zi.get('fuehler') if isinstance(zi.get('fuehler'), list) else []
        if sch.get('normal') != 'aus':
            f.append('%s: eine Heizung mit Raumfuehler ist ohne die App aus -- schalten normal aus (niemand misst dann die Temperatur)' % wo)
        if zi.get('art') != 'temperatur_halten' or len(G) != 1:
            f.append('%s: eine Heizung mit Raumfuehler braucht ziel temperatur_halten mit genau einer Fuehlergruppe' % wo)
        elif any(k.get('ziel') != _d_(G[0]).get('id') for k in K):
            f.append('%s: jeder Schalter der Heizung folgt der einen Fuehlergruppe -- kontakte ziel %r' % (wo, _d_(G[0]).get('id')))
        elif _zahl20(wa.get('plus_k')) and zi.get('plus_k') != wa['plus_k']:
            f.append('%s plus_k %s und ziel plus_k %r sind verschieden -- der Plan und die Regel brauchen dieselbe Zahl' % (w_, wa['plus_k'], zi.get('plus_k')))
        if no.get('immer') is not True or no.get('ohne_plan') is not True:
            f.append('%s: eine Heizung mit Raumfuehler haelt ihre Temperatur auch ohne Plan -- woraus noetig immer und ohne_plan true' % wo)
        if _d_(_d_(g['woraus']).get('gern')).get('ueberschuss') is not None or _d_(g['woraus']).get('budget') is not None:
            f.append('%s: eine Heizung mit Raumfuehler haelt die Temperatur immer -- ohne ueberschuss und budget' % wo)
    elif art != 'thermostat':
        f.append('%s: waerme bauart raum nur mit schalten art schalter oder thermostat' % wo)
    return f


def _wasser_fehler(g, wo, vl):
    """WARMWASSER_PLAN_V1: geraet.wasser {liter, personen, cop?, eigen_c, eigen_k?, hoch_c?, netz, warm?, warm_c?, fuehler?, hygiene?} -> Befunde: Grenzen und ob der Rest des Blocks dazu passt."""
    vid, wa = g.get('vorlage'), g.get('wasser')
    soll = WASSER_VORLAGEN.get(vid) if isinstance(vid, str) else None
    sch, zi = _d_(g['schalten']), _d_(g['ziel'])
    if not WASSER:
        return ['%s: wasser -- das Einplanen des Warmwassers ist abgeschaltet (WASSER = False)' % wo] if wa is not None or vid == 'elektroboiler' else []
    if wa is None:
        return ['%s: wasser fehlt -- {liter, personen, eigen_c, ...} (Elektroboiler)' % wo] if vid == 'elektroboiler' else []
    if not isinstance(wa, dict):
        return ['%s: wasser -- {liter, personen, eigen_c, ...}' % wo]
    f, w_ = [], wo + ': wasser'
    fremd = sorted(str(k) for k in wa if k not in _WASSER_ZAHLEN and k not in ('netz', 'warm', 'fuehler', 'hygiene'))
    if fremd:
        f.append('%s mit unbekannten Schluesseln %s' % (w_, ', '.join(fremd)))
    if soll is None:
        f.append('%s nur an den Vorlagen %s' % (w_, ', '.join(sorted(WASSER_VORLAGEN))))
    for k, (lo, hi) in _WASSER_ZAHLEN.items():
        if wa.get(k) is not None and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):
            f.append('%s %s %r -- eine Zahl von %s bis %s' % (w_, k, wa[k], lo, hi))
    for k in ('liter', 'eigen_c'):
        if wa.get(k) is None:
            f.append('%s %s fehlt' % (w_, k))
    if not isinstance(wa.get('netz'), bool):
        f.append('%s netz -- true oder false (darf die App dafuer Netzstrom nehmen)' % w_)
    L = wa.get('warm')
    if L is not None and _fenster_falsch(L):
        f.append('%s warm -- [["HH:MM", "HH:MM"], ...] oder null (kein Wunsch)' % w_)
    if (L is None) != (wa.get('warm_c') is None):
        f.append('%s warm und warm_c nur zusammen' % w_)
    fu = wa.get('fuehler')
    if fu is not None and not _eid_ok(fu):
        f.append('%s fuehler %r ist keine entity_id' % (w_, fu))
    so = zi.get('soll'); so = so.get('vorgabe') if isinstance(so, dict) else so
    hoch = wa.get('hoch_c') if wa.get('hoch_c') is not None else so
    if hoch is None:
        f.append('%s hoch_c fehlt (bis dahin heizt die App auf Vorrat)' % w_)
    elif _zahl20(hoch) and _zahl20(wa.get('eigen_c')) and wa['eigen_c'] > hoch:
        f.append('%s eigen_c %s liegt ueber der hoechsten Temperatur %s' % (w_, wa['eigen_c'], hoch))
    h = wa.get('hygiene')
    if h is not None:
        if not isinstance(h, dict) or set(h) != set(_HYGIENE_ZAHLEN):
            f.append('%s hygiene -- {c, halten_min, alle_tage} oder null' % w_)
        else:
            for k, (lo, hi) in _HYGIENE_ZAHLEN.items():
                if not _zahl20(h[k]) or not lo <= h[k] <= hi:
                    f.append('%s hygiene %s %r -- eine Zahl von %s bis %s' % (w_, k, h[k], lo, hi))
            if soll == 'sperren' and _zahl20(hoch) and _zahl20(h['c']) and hoch < h['c'] + _HYGIENE_UEBER_K:
                f.append('%s hygiene c %s -- der Regler am Boiler steht mit %s Grad zu tief dafuer, noetig sind %s' % (w_, h['c'], hoch, h['c'] + _HYGIENE_UEBER_K))
    if g['stellweg'] is not None:
        f.append('%s: ein Warmwassergeraet hat seinen eigenen Stellweg -- stellweg null' % wo)
    if sch.get('profil') is not None:
        f.append('%s: ein Warmwassergeraet im Plan hat kein Profil' % wo)
    if soll == 'sperren':
        if sch.get('art') != 'schalter' or sch.get('normal') != 'an':
            f.append('%s: ein Elektroboiler bleibt ohne die App an -- schalten art schalter, normal an' % wo)
        if zi.get('art') != 'absicht':
            f.append('%s: ein Elektroboiler folgt dem Plan -- ziel art absicht' % wo)
        if _d_(_d_(g['woraus']).get('noetig')).get('immer') is not True:
            f.append('%s: ein Elektroboiler bleibt ohne Vorgabe des Plans an -- woraus noetig immer true' % wo)
        if fu is None and not vl:
            f.append('%s fuehler fehlt -- ohne Temperatur im Boiler sperrt die App ihn nicht' % w_)
        if _d_(g.get('schutz')).get('zeitfenster') is not None:
            f.append('%s: ein Elektroboiler hat keine Zeitfenster -- warm nennt, wann das Wasser warm sein soll' % wo)
    elif soll == 'heben' and sch.get('art') == 'schalter' and sch.get('normal') != 'aus':
        f.append('%s: der Eingang einer Warmwasser-Waermepumpe ist ohne die App aus -- schalten normal aus' % wo)
    return f


def _geraet_block_fehler(g, wo, vl=False, ding=None):
    """-> die Befunde des Blocks g (gemischt, GERAET_V1 par. 2); vl = Vorlage des Katalogs (Entities null erlaubt). ding = das Ding (fuer den Platz)."""
    if not isinstance(g, dict):
        return ['%s: geraet %s statt {fassung, name, schalten, ...}' % (wo, type(g).__name__)]
    f = []
    fremd = sorted(str(k) for k in g if k not in _GERAET_SCHLUESSEL and not str(k).startswith('_'))
    if fremd:
        f.append('%s: unbekannte Schluessel %s (erlaubt: %s)' % (wo, ', '.join(fremd), ', '.join(_GERAET_SCHLUESSEL)))
    fehlt = [k for k in _GERAET_PFLICHT if k not in g]
    if fehlt:
        return f + ['%s: Pflichtfelder fehlen: %s' % (wo, ', '.join(fehlt))]
    v2 = GERAET_V2 and g['fassung'] == GERAET_FASSUNG_V2   # ANLAGE_V23 GERAET_V2_V1
    if g['fassung'] != GERAET_FASSUNG and not v2:
        f.append('%s: fassung %r statt %s' % (wo, g['fassung'], GERAET_FASSUNG + (' oder ' + GERAET_FASSUNG_V2 if GERAET_V2 else '')))
    if g.get('vorlage') is not None and g['vorlage'] not in _geraete_vorlagen():
        f.append('%s: unbekannte Vorlage %r (Katalog geraete_vorlagen)' % (wo, g['vorlage']))
    if not isinstance(g['name'], str) or not g['name'].strip():
        f.append('%s: name -- ein Text' % wo)
    sw = g['stellweg']
    if sw is not None and not (vl and not isinstance(katalog().get('stellwege'), dict)):   # eine Vorlage im Katalog ohne Stellwege: erst das Geraet prueft
        KS = katalog().get('stellwege') if isinstance(katalog().get('stellwege'), dict) else {}
        if not isinstance(sw, str) or not isinstance(KS.get(sw), dict):
            f.append('%s: stellweg %r -- null (ding_<id>) oder ein Stellweg des Katalogs' % (wo, sw))
        elif 'ha_profil' not in (KS[sw].get('steller') or []):
            f.append('%s: am Stellweg %s ist ha_profil nicht moeglich (Steller %s)' % (wo, sw, ', '.join(KS[sw].get('steller') or [])))
        elif ding is not None and KS[sw].get('platz') != ding.get('platz'):
            f.append('%s: der Stellweg %s gehoert an den Platz %s, das Ding steht an %s' % (wo, sw, KS[sw].get('platz'), ding.get('platz')))
    hr, hi = g['ha_regel'], g['ha_regel_ids']
    if not isinstance(hr, list) or any(not _eid_ok(x) or not x.startswith('automation.') for x in hr) or len(set(hr)) != len(hr):
        f.append('%s: ha_regel -- eine Liste verschiedener automation.<entity>' % wo)
    elif not isinstance(hi, list) or any(not isinstance(x, str) or not x.strip() for x in hi) or len(hi) != len(hr):
        f.append('%s: ha_regel_ids -- je Automation ihr Feld id aus der YAML' % wo)
    if not isinstance(g['rang'], int) or isinstance(g['rang'], bool) or g['rang'] < 0:
        f.append('%s: rang %r -- eine ganze Zahl ab 0' % (wo, g['rang']))
    if g.get('zeuge') is not None and _zeuge_fehler(g['zeuge']):   # ZEUGE_BLOCK_V1: die Quellen des stillen Zeugen (nur gelesen, nie geschrieben)
        f.append('%s: zeuge -- null oder {art, entities: {rolle: entity | {kontakt: entity}}, frisch_min?, schwellen?}' % wo)
    us_ = g.get('umschalten_sperren')   # UMSCHALTEN_SPERREN_V1: wann werkzeug/geraet_umschalten.py nicht auf die App umschaltet (Bedingungen par. 2.6)
    if us_ is not None:
        if not isinstance(us_, list):
            f.append('%s: umschalten_sperren -- eine Liste von Bedingungen' % wo)
        else:
            for i_, b_ in enumerate(us_):
                f += _bedingung_fehler(b_, '%s: umschalten_sperren[%d]' % (wo, i_), vl, True)
    uv_ = g.get('umschalten_vorlagen')   # ANLAGE_V22 UMSCHALTEN_VORLAGEN_V1: die GUI-Vorlagen, deren Formel die App nachbildet (geraet_umschalten.py V4 prueft sie live)
    if uv_ is not None and (not isinstance(uv_, list) or any(not isinstance(x_, dict) or sorted(x_) != ['md5', 'titel'] or not isinstance(x_['titel'], str) or not x_['titel'].strip()
                                                             or not isinstance(x_['md5'], str) or not _MD5.match(x_['md5']) for x_ in uv_)):
        f.append('%s: umschalten_vorlagen -- null oder eine Liste von {titel: Text, md5: 32 Hex klein}' % wo)
    # 2.1 schalten
    sch = g['schalten']; ka = None; nk = 0
    if not isinstance(sch, dict):
        f.append('%s: schalten %s statt {art, ...}' % (wo, type(sch).__name__)); sch = {}
    else:
        fremd = sorted(str(k) for k in sch if k not in _SCHALTEN_SCHLUESSEL)
        if fremd:
            f.append('%s: schalten mit unbekannten Schluesseln %s' % (wo, ', '.join(fremd)))
        ka = sch.get('art')
        if ka not in ('schalter', 'zahl', 'empfehlung', 'betriebsart') + (('fernstart',) if FERNSTART else ()) + (('akku',) if AKKU_HA else ()) + (('wp',) if WP_HA else ()) + (('leistung',) if LEISTUNG else ()) + (('thermostat',) if WAERME else ()):
            f.append('%s: schalten art %r unbekannt (schalter, zahl, empfehlung, betriebsart%s%s%s%s%s)' % (wo, ka, ', thermostat' if WAERME else '', ', leistung' if LEISTUNG else '', ', fernstart' if FERNSTART else '', ', akku' if AKKU_HA else '', ', wp' if WP_HA else ''))
        elif ka == 'leistung':   # LEISTUNG_V1: eine Zahl-Entity = die Leistung; 0 = aus; jeder fremde Wert ist Hand
            e = sch.get('entity'); dom = _domains('zahl')
            if e is None:
                if not vl:
                    f.append('%s: schalten entity fehlt (art leistung)' % wo)
            elif not _eid_ok(e):
                f.append('%s: schalten entity %r ist keine entity_id' % (wo, e))
            elif e.split('.', 1)[0] not in dom:
                f.append('%s: schalten entity %s nicht aus %s (falsche Domain)' % (wo, e, '/'.join(dom)))
            if sch.get('kontakte') or any(k in sch for k in ('bereich', 'schritt', 'bestaetige')) or sch.get('profil') is not None:
                f.append('%s: art leistung ohne kontakte, bereich, schritt, bestaetige und profil' % wo)
            if sch.get('normal') != 'aus':
                f.append('%s: art leistung -- schalten normal aus (Leistung 0)' % wo)
            if sch.get('einheit') is not None and sch['einheit'] not in _LS_EINHEITEN:
                f.append('%s: schalten einheit %r -- %s oder null (die Einheit der Entity)' % (wo, sch['einheit'], ', '.join(_LS_EINHEITEN)))
            for k in ('min_w', 'schritt_w', 'abstand_w', 'wiederholen_s'):
                if sch.get(k) is not None and (not _zahl20(sch[k]) or sch[k] < 0):
                    f.append('%s: schalten %s %r -- eine Zahl ab 0 oder null' % (wo, k, sch[k]))
            le_ = g['leistung'] if isinstance(g['leistung'], dict) else {}
            if le_.get('art') != 'stufenlos':
                f.append('%s: art leistung braucht leistung art stufenlos' % wo)
            elif not (_zahl20(le_.get('w')) and le_['w'] > 0) and not (vl and le_.get('w') is None):
                f.append('%s: art leistung -- leistung w (die hoechste Leistung) fehlt, eine Zahl ueber 0' % wo)
            elif _zahl20(sch.get('min_w')) and _zahl20(le_.get('w')) and sch['min_w'] > le_['w']:
                f.append('%s: schalten min_w %r ueber der hoechsten Leistung %r' % (wo, sch['min_w'], le_['w']))
            wr_ = g['woraus'] if isinstance(g['woraus'], dict) else {}
            if not isinstance((wr_.get('gern') or {}).get('ueberschuss') if isinstance(wr_.get('gern'), dict) else None, dict):
                f.append('%s: art leistung folgt dem Ueberschuss -- woraus gern ueberschuss fehlt' % wo)
            if any(isinstance(wr_.get(t_), dict) and wr_[t_].get(k_) is not None for t_ in ('noetig', 'gern') for k_ in WORAUS_V2) or (isinstance(wr_.get('noetig'), dict) and wr_['noetig'].get('immer') is True):
                f.append('%s: art leistung laeuft nur aus Ueberschuss -- ohne akku_bis_pct, netz_bis_ct und noetig immer' % wo)
        elif ka == 'thermostat':   # WAERME_V1: ein Thermostat, die App hebt nur seine Soll-Temperatur um waerme.plus_k
            e = sch.get('entity')
            if e is None:
                if not vl:
                    f.append('%s: schalten entity fehlt (art thermostat)' % wo)
            elif not _eid_ok(e) or not e.startswith('climate.'):
                f.append('%s: schalten entity %r -- ein Thermostat climate.*' % (wo, e))
            if any(k in sch for k in _SCHALTEN_SCHLUESSEL if k not in ('art', 'entity', 'normal', 'profil')) or sch.get('normal') != 'frei':
                f.append('%s: art thermostat -- nur entity und normal frei (die Soll-Temperatur geht zurueck auf ihren Grundwert)' % wo)
        elif ka == 'wp':   # WP_HA_V1: Griffe anheben/sperren, je Griff Setzungen {entity, wert} oder {entity, plus}
            f += _wp_fehler(sch, wo, vl)
            if g['stellweg'] != WP_STELLWEG:
                f.append('%s: art wp nur am Stellweg %s' % (wo, WP_STELLWEG))
        elif ka == 'akku':   # AKKU_HA_V1: Griffe je Faehigkeit, je Griff Setzungen {entity, wert[, einheit, nenn_w, spannung_v]}
            f += _akku_fehler(sch, wo, vl)
            if g['stellweg'] != AKKU_STELLWEG:
                f.append('%s: art akku nur am Stellweg %s' % (wo, AKKU_STELLWEG))
        elif ka == 'fernstart':   # V28 FERNSTART_V1: genau ein Kontakt 'start' (der Start-Knopf), Status optional {entity, bereit, laeuft}
            K = sch.get('kontakte')
            if not isinstance(K, list) or len(K) != 1 or not isinstance(K[0], dict) or K[0].get('id') != 'start' or any(x not in ('id', 'entity', 'ziel', 'option') for x in K[0]):
                f.append('%s: art fernstart -- genau ein Kontakt {id start, entity}' % wo); K = [{}]
            e = K[0].get('entity')
            if e is None:
                if not vl:
                    f.append('%s: Start-Knopf ohne entity (art fernstart)' % wo)
            elif not _eid_ok(e):
                f.append('%s: Start-Knopf %r ist keine entity_id' % (wo, e))
            elif sch.get('aktion') is not None:
                pass   # START_WEGE_V1: der Dienst startet, die Entity ist der Status (_fs_wege_fehler)
            elif e.split('.', 1)[0] not in _DOMAINS_KNOPF + _DOMAINS_START_WAHL:
                f.append('%s: Start-Knopf %s nicht aus %s (falsche Domain)' % (wo, e, '/'.join(_DOMAINS_KNOPF)))
            S_ = sch.get('status')
            if S_ is not None:
                if not isinstance(S_, dict) or any(k not in _FS_STATUS_SCHLUESSEL for k in S_):
                    f.append('%s: schalten status -- null oder {entity, bereit, laeuft}' % wo)
                else:
                    if S_.get('entity') is not None and not _eid_ok(S_['entity']):
                        f.append('%s: schalten status entity %r ist keine entity_id' % (wo, S_['entity']))
                    nw_ = S_.get('nur_wenn')
                    if nw_ is not None and (not isinstance(nw_, list) or any(not isinstance(b, dict) or not set(b) <= {'entity', 'zustand', 'text'} or not _eid_ok(b.get('entity'))
                                                                              or not isinstance(b.get('zustand'), str) or not b['zustand'] for b in nw_)):
                        f.append('%s: schalten status nur_wenn -- Liste {entity, zustand, text}' % wo)
                    for k in ('bereit', 'laeuft', 'schlaf'):
                        if k in S_ and (not isinstance(S_[k], list) or not S_[k] or any(not isinstance(x, str) or not x.strip() for x in S_[k])):
                            f.append('%s: schalten status %s -- eine Liste von Zustaenden (Text)' % (wo, k))
            for n_, x_ in (('Start-Knopf', e), ('Status', S_.get('entity') if isinstance(S_, dict) else None)):   # EIGENE_NIE_V1 (Echtfall 23.12.2026): sonst drueckt die App ihren eigenen Knopf
                if isinstance(x_, str) and x_.split('.', 1)[-1].startswith('energiesteuerung_'):
                    f.append('%s: %s %s gehoert der App selbst, nicht dem Geraet' % (wo, n_, x_))
            f += _fs_programm_fehler(sch, wo) + _fs_wege_fehler(sch, K[0], wo)
            if sch.get('normal') != 'aus':
                f.append('%s: art fernstart -- schalten normal aus (ohne Plan drueckt die App nie)' % wo)
            if any(k in sch for k in ('entity', 'bereich', 'schritt', 'bestaetige', 'stufen', 'ziel')) or sch.get('profil') is not None:
                f.append('%s: art fernstart ohne entity, bereich, schritt, bestaetige, stufen, ziel und profil' % wo)
        elif ka == 'betriebsart':   # V27 BETRIEBSART_V1: eine Entity, je Stufe eine Betriebsart; die App schreibt EINEN Dienst, jede fremde Betriebsart ist Hand
            e = sch.get('entity')
            if e is None:
                if not vl:
                    f.append('%s: schalten entity fehlt (art betriebsart)' % wo)
            elif not _eid_ok(e):
                f.append('%s: schalten entity %r ist keine entity_id' % (wo, e))
            elif e.split('.', 1)[0] not in _DOMAINS_BETRIEBSART:
                f.append('%s: schalten entity %s nicht aus %s (falsche Domain)' % (wo, e, '/'.join(_DOMAINS_BETRIEBSART)))
            if sch.get('kontakte') or any(k in sch for k in ('bereich', 'schritt', 'bestaetige')) or sch.get('profil') is not None:
                f.append('%s: art betriebsart ohne kontakte, bereich, schritt, bestaetige und profil' % wo)
            nm_ = sch.get('normal')
            if nm_ is None:
                if not vl:
                    f.append('%s: schalten normal fehlt -- die Betriebsart, die ohne die App gilt' % wo)
            elif not isinstance(nm_, str) or not nm_.strip():
                f.append('%s: schalten normal %r -- der Name einer Betriebsart' % (wo, nm_))
            S_ = sch.get('stufen')
            if not isinstance(S_, list) or not S_ or len(S_) > BA_STUFEN_MAX:
                f.append('%s: schalten stufen -- 1 bis %d Stufen {id, wert}' % (wo, BA_STUFEN_MAX)); S_ = []
            nk = len(S_); ids = set(); ws = set()
            for i, st_ in enumerate(S_):
                w_ = '%s: Stufe %d' % (wo, i + 1)
                if not isinstance(st_, dict) or sorted(st_) != ['id', 'wert'] or not isinstance(st_['id'], str) or not st_['id'].strip():
                    f.append('%s -- {id, wert}' % w_); continue
                if st_['id'] in ids:
                    f.append('%s: id %s doppelt' % (w_, st_['id']))
                ids.add(st_['id'])
                v_ = st_['wert']
                if v_ is None:
                    if not vl:
                        f.append('%s (%s): ohne wert (Betriebsart)' % (w_, st_['id']))
                elif not isinstance(v_, str) or not v_.strip():
                    f.append('%s (%s): wert %r -- der Name einer Betriebsart' % (w_, st_['id'], v_))
                elif v_ == nm_:
                    f.append('%s (%s): wert %r ist die Normal-Betriebsart' % (w_, st_['id'], v_))
                elif v_ in ws:
                    f.append('%s (%s): wert %r doppelt' % (w_, st_['id'], v_))
                else:
                    ws.add(v_)
        elif ka == 'schalter':
            K = sch.get('kontakte')
            if not isinstance(K, list) or not K:
                f.append('%s: schalten kontakte fehlen (art schalter)' % wo); K = []
            nk = len(K); ids = set(); dom = _domains('schalter')
            for i, k in enumerate(K):
                w_ = '%s: Kontakt %d' % (wo, i + 1)
                if not isinstance(k, dict) or not isinstance(k.get('id'), str) or not k['id'].strip() or any(x not in ('id', 'entity', 'ziel') for x in k):
                    f.append('%s -- {id, entity, ziel}' % w_); continue
                if k['id'] in ids:
                    f.append('%s: id %s doppelt' % (w_, k['id']))
                ids.add(k['id'])
                if k.get('entity') is None:
                    if not vl:
                        f.append('%s (%s): ohne entity' % (w_, k['id']))
                elif not _eid_ok(k['entity']):
                    f.append('%s (%s): %r ist keine entity_id' % (w_, k['id'], k['entity']))
                elif k['entity'].split('.', 1)[0] not in dom:
                    f.append('%s (%s): %s nicht aus %s (Kontakt-Entity in falscher Domain)' % (w_, k['id'], k['entity'], '/'.join(dom)))
            if sch.get('entity') is not None:
                f.append('%s: schalten entity nur bei art zahl' % wo)
            if sch.get('normal') != 'aus' and not (v2 and sch.get('normal') == 'an'):   # V23 NORMAL_AN: GERAET_V2 darf normal an
                f.append('%s: schalten normal %r -- ein Schalter ist normal aus%s' % (wo, sch.get('normal'), ' oder an' if v2 else ''))
        elif ka == 'zahl':
            e = sch.get('entity'); dom = _domains('zahl')
            if e is None:
                if not vl:
                    f.append('%s: schalten entity fehlt (art zahl)' % wo)
            elif not _eid_ok(e):
                f.append('%s: schalten entity %r ist keine entity_id' % (wo, e))
            elif e.split('.', 1)[0] not in dom:
                f.append('%s: schalten entity %s nicht aus %s (falsche Domain)' % (wo, e, '/'.join(dom)))
            if sch.get('kontakte'):
                f.append('%s: kontakte nur bei art schalter' % wo)
            if 'bereich' in sch:
                f += _paar_fehler(sch['bereich'], wo + ': schalten bereich')
            if 'schritt' in sch and (not _zahl20(sch['schritt']) or sch['schritt'] <= 0):
                f.append('%s: schalten schritt %r -- eine Zahl ueber 0' % (wo, sch['schritt']))
            if sch.get('normal') != 'basis' and not _zahl20(sch.get('normal')):
                f.append('%s: schalten normal %r -- basis oder eine Zahl' % (wo, sch.get('normal')))
            if sch.get('bestaetige') is not None and not _eid_ok(sch['bestaetige']):
                f.append('%s: schalten bestaetige %r ist keine entity_id' % (wo, sch['bestaetige']))
        else:   # empfehlung: rechnet und meldet, stellt nie
            if sch.get('kontakte') or sch.get('entity') is not None or sch.get('profil') is not None:
                f.append('%s: schalten art empfehlung stellt nie -- ohne kontakte, entity und profil' % wo)
        if ka not in ('akku', 'wp') and ('griffe' in sch or 'bereiche' in sch):   # AKKU_HA_V1, WP_HA_V1
            f.append('%s: schalten griffe/bereiche nur bei art akku und wp' % wo)
        if ka in ('schalter', 'zahl', 'empfehlung', 'akku', 'wp') and ('stufen' in sch or 'ziel' in sch):
            f.append('%s: schalten stufen/ziel nur bei art betriebsart' % wo)
        if ka == 'leistung' and 'stufen' in sch:   # LEISTUNG_V1: ziel (ein Fuehler) ist erlaubt
            f.append('%s: schalten stufen nur bei art betriebsart' % wo)
        if ka != 'leistung' and any(k in sch for k in _LS_SCHLUESSEL):   # LEISTUNG_V1
            f.append('%s: schalten %s nur bei art leistung' % (wo, ', '.join(k for k in _LS_SCHLUESSEL if k in sch)))
        if ka != 'fernstart' and ('programm' in sch or 'wecken' in sch or 'aktion' in sch):   # FS_PROGRAMM_V1, START_WEGE_V1
            f.append('%s: schalten programm/wecken/aktion nur mit art fernstart' % wo)
        if ka != 'fernstart' and 'status' in sch:   # V28 FERNSTART_V1
            f.append('%s: schalten status nur bei art fernstart' % wo)
        pr = sch.get('profil')
        if pr is not None and (not isinstance(pr, str) or pr not in _geraete_profile()):
            f.append('%s: unbekanntes Profil %r (Katalog geraete_profile)' % (wo, pr))
    # 2.2 leistung
    le = g['leistung']
    if not isinstance(le, dict) or le.get('art') not in _LEISTUNG_ARTEN:
        f.append('%s: leistung art %r unbekannt (%s)' % (wo, le.get('art') if isinstance(le, dict) else le, ', '.join(_LEISTUNG_ARTEN)))
    else:
        w = le.get('w')
        if le['art'] == 'stufen':
            if not isinstance(w, list) or not w or any(not _zahl20(x) or x < 0 for x in w):
                f.append('%s: leistung w -- je Stufe eine Zahl ab 0 (art stufen)' % wo)
            elif ka == 'schalter' and nk and len(w) != nk:
                f.append('%s: leistung w hat %d Stufen, schalten %d Kontakte' % (wo, len(w), nk))
            elif ka == 'betriebsart' and nk and len(w) != nk:
                f.append('%s: leistung w hat %d Stufen, schalten %d Betriebsarten' % (wo, len(w), nk))
        elif not (vl and w is None and le['art'] == 'stufenlos'):   # LEISTUNG_V1: der Vorschlag im Katalog kennt die hoechste Leistung nicht
            f += _wert_fehler(w, wo + ': leistung w', vl, ab0=True)
        m = le.get('messung')
        if m is not None and not (_eid_ok(m) or (isinstance(m, list) and m and all(_eid_ok(x) for x in m))):
            f.append('%s: leistung messung %r -- entity_id, Liste oder null' % (wo, m))
        if le.get('laeuft') is not None and not _eid_ok(le['laeuft']):
            f.append('%s: leistung laeuft %r ist keine entity_id' % (wo, le['laeuft']))
    # 2.3 ziel
    zi = g['ziel']
    if not isinstance(zi, dict) or zi.get('art') not in _ZIEL_PFLICHT:
        f.append('%s: ziel art %r unbekannt (%s)' % (wo, zi.get('art') if isinstance(zi, dict) else zi, ', '.join(_ZIEL_PFLICHT)))
    else:
        za = zi['art']
        fehlt = [k for k in _ZIEL_PFLICHT[za] if k not in zi]
        if fehlt:
            f.append('%s: ziel %s ohne %s' % (wo, za, ', '.join(fehlt)))
        elif za == 'temperatur_halten':
            G = zi['fuehler']
            if not isinstance(G, list) or not G:
                f.append('%s: ziel fuehler -- eine Liste von Fuehler-Gruppen' % wo); G = []
            gids = []
            for i, gr in enumerate(G):
                f += _gruppe_fehler(gr, '%s: ziel fuehler[%d]' % (wo, i), vl)
                gids.append(gr.get('id') if isinstance(gr, dict) else None)
            if len(set(gids)) != len(gids):
                f.append('%s: ziel fuehler -- id doppelt' % wo)
            if 'soll' in zi:
                f += _wert_fehler(zi['soll'], wo + ': ziel soll', vl)
            elif any(not isinstance(e, dict) or 'soll' not in e for gr in G if isinstance(gr, dict) for e in (gr.get('entities') if isinstance(gr.get('entities'), list) else [])):
                f.append('%s: ziel soll fehlt (weder ziel.soll noch soll an jedem Fuehler)' % wo)
            f += _wert_fehler(zi['hysterese_k'], wo + ': ziel hysterese_k', vl, ab0=True)
            if 'plus_k' in zi:
                f += _wert_fehler(zi['plus_k'], wo + ': ziel plus_k', vl)
            if ka in ('betriebsart', 'leistung') and sch.get('ziel') is not None and sch['ziel'] not in gids:
                f.append('%s: schalten ziel %r ist keine Fuehler-Gruppe von ziel' % (wo, sch['ziel']))
            for k in (sch.get('kontakte') if ka == 'schalter' and isinstance(sch.get('kontakte'), list) else []):
                if isinstance(k, dict) and k.get('ziel') is not None and k['ziel'] not in gids:
                    f.append('%s: Kontakt %s zeigt auf die Fuehler-Gruppe %r, die ziel nicht hat' % (wo, k.get('id'), k['ziel']))
        elif za == 'waerme_verschieben':
            f += _gruppe_fehler(zi['quelle'], wo + ': ziel quelle', vl) + _gruppe_fehler(zi['ziel'], wo + ': ziel ziel', vl)
            f += _wert_fehler(zi['gefaelle_min_k'], wo + ': ziel gefaelle_min_k', vl, ab0=True)
            h = zi['hoechstens']
            if not isinstance(h, dict) or 'noetig' not in h or any(k not in ('noetig', 'gern', 'gern_gueltig') for k in h):
                f.append('%s: ziel hoechstens -- {noetig, gern?, gern_gueltig?}' % wo)
            else:
                f += _wert_fehler(h['noetig'], wo + ': ziel hoechstens.noetig', vl)
                if 'gern' in h:
                    f += _wert_fehler(h['gern'], wo + ': ziel hoechstens.gern', vl)
                if 'gern_gueltig' in h:
                    f += _paar_fehler(h['gern_gueltig'], wo + ': ziel hoechstens.gern_gueltig')
        elif za == 'sollwert':
            if ka != 'zahl':
                f.append('%s: ziel sollwert nur mit schalten art zahl' % wo)
            if zi.get('basis_auto') is not None:
                f += _bedingung_fehler(zi['basis_auto'], wo + ': ziel basis_auto', vl, True)
        elif za == 'einmal':
            fb = zi['fertig_bis']
            if not (_ist_verweis(fb) or (isinstance(fb, str) and _HHMM.match(fb))):
                f.append('%s: ziel fertig_bis %r -- HH:MM oder ein Verweis' % (wo, fb))
            elif _ist_verweis(fb):
                f += _verweis_fehler(fb, wo + ': ziel fertig_bis', vl)
            f += _wert_fehler(zi['kwh'], wo + ': ziel kwh', vl, ab0=True)
            f += _einmal_v2_fehler(zi, wo, vl, v2, ka, sch, le)   # ANLAGE_V23 GERAET_V2_V1
        elif za == 'ueberschuss':
            f += _wert_fehler(zi['budget_kwh_tag'], wo + ': ziel budget_kwh_tag', vl, ab0=True)
        elif za == 'frist':   # FRIST_V1: spaetestens alle alle_tage Tage ein Lauf von dauer_min mit kwh, faellig bis fertig_bis
            if not FRIST:
                f.append('%s: ziel frist abgeschaltet (FRIST)' % wo)
            if ka != 'schalter':
                f.append('%s: ziel frist nur mit schalten art schalter' % wo)
            for k_, lo_, hi_ in (('alle_tage', 1, 60), ('dauer_min', 15, 1440)):
                v_ = zi[k_]
                x_ = v_.get('vorgabe') if _ist_verweis(v_) else v_
                f += _wert_fehler(v_, wo + ': ziel ' + k_, vl)
                if _zahl20(x_) and not lo_ <= x_ <= hi_:
                    f.append('%s: ziel %s %r -- %d bis %d' % (wo, k_, x_, lo_, hi_))
            f += _wert_fehler(zi['kwh'], wo + ': ziel kwh', vl, ab0=True)
            if _d_(_d_(g.get('woraus')).get('gern')).get('absicht') is False and not _d_(_d_(g.get('woraus')).get('gern')).get('wenn'):   # P1-B40: dann hoert das Geraet nicht auf den Plan und liefe nie
                f.append('%s: ziel frist braucht woraus gern absicht true' % wo)
            zf_, dm_ = _d_(g.get('schutz')).get('zeitfenster'), zi['dauer_min'].get('vorgabe') if _ist_verweis(zi['dauer_min']) else zi['dauer_min']
            if isinstance(zf_, list) and zf_ and _zahl20(dm_) and all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) and _HHMM.match(x) for x in p) for p in zf_):
                m_ = lambda x: int(x[:2]) * 60 + int(x[3:])   # noqa: E731
                frei_ = [any(m_(a) <= x < m_(b) if m_(a) <= m_(b) else (x >= m_(a) or x < m_(b)) for a, b in zf_) for x in range(1440)] * 2   # angrenzende Fenster zaehlen zusammen, auch ueber Mitternacht
                lang_ = max(len(x) for x in ''.join('1' if x else '0' for x in frei_).split('0'))
                if lang_ < min(dm_, 1440):
                    f.append('%s: ziel dauer_min %g passt in kein schutz zeitfenster' % (wo, dm_))
            fb = zi['fertig_bis']
            if not (_ist_verweis(fb) or (isinstance(fb, str) and _HHMM.match(fb))):
                f.append('%s: ziel fertig_bis %r -- HH:MM oder ein Verweis' % (wo, fb))
            elif _ist_verweis(fb):
                f += _verweis_fehler(fb, wo + ': ziel fertig_bis', vl)
            if 'frueh_tage' in zi:   # FRIST_TEMP_V1: fruehestens nach so vielen Tagen (sonst die halbe Spanne)
                v_ = zi['frueh_tage']; x_ = v_.get('vorgabe') if _ist_verweis(v_) else v_
                f += _wert_fehler(v_, wo + ': ziel frueh_tage', vl)
                if _zahl20(x_) and not (1 <= x_ <= 60):   # mehr als alle_tage gilt als alle_tage (der Plan nimmt das kleinere, der Satz sagt es)
                    f.append('%s: ziel frueh_tage %r -- 1 bis 60' % (wo, x_))
            if ('fuehler' in zi) != ('erledigt_c' in zi):
                f.append('%s: ziel frist -- fuehler und erledigt_c nur zusammen' % wo)
            elif 'fuehler' in zi:   # FRIST_TEMP_V1: erledigt, wenn der Fuehler die Temperatur erreicht
                if zi['fuehler'] is None and not vl:
                    f.append('%s: ziel fuehler ohne entity' % wo)
                elif zi['fuehler'] is not None and not _eid_ok(zi['fuehler']):
                    f.append('%s: ziel fuehler %r ist keine entity_id' % (wo, zi['fuehler']))
                f += _wert_fehler(zi['erledigt_c'], wo + ': ziel erledigt_c', vl)
            if 'halten_min' in zi:   # LEGIO_NACHWEIS_V1: so lange am Stueck
                v_ = zi['halten_min']; x_ = v_.get('vorgabe') if _ist_verweis(v_) else v_
                f += _wert_fehler(v_, wo + ': ziel halten_min', vl)
                if 'fuehler' not in zi:
                    f.append('%s: ziel halten_min nur mit fuehler und erledigt_c' % wo)
                if _zahl20(x_) and not 1 <= x_ <= 240:
                    f.append('%s: ziel halten_min %r -- 1 bis 240' % (wo, x_))
        elif za == 'absicht':   # AKKU_HA_V1: nur der Hausakku folgt der Absicht seines Stellwegs; WP_HA_V1: und die Waermepumpe ueber Griffe
            if ka not in ('akku', 'wp') and not (WAERME and (ka == 'thermostat' or ka == 'schalter' and _d_(g.get('waerme')).get('bauart') == 'speicher')) and not (WASSER and ka in ('schalter', 'betriebsart') and isinstance(g.get('wasser'), dict)):
                f.append('%s: ziel absicht nur mit schalten art akku oder wp' % wo)
        elif za == 'speicher':   # ANLAGE_V22 SPEICHER_REGEL_V1
            f += _speicher_fehler(zi, wo, vl, sch if ka == 'schalter' else {})
    if ka == 'akku' and isinstance(zi, dict) and zi.get('art') != 'absicht':   # AKKU_HA_V1
        f.append('%s: art akku nur mit ziel art absicht' % wo)
    if ka == 'wp' and isinstance(zi, dict) and zi.get('art') != 'absicht':   # WP_HA_V1
        f.append('%s: art wp nur mit ziel art absicht' % wo)
    if ka == 'thermostat' and _d_(zi).get('art') != 'absicht':   # WAERME_V1
        f.append('%s: art thermostat nur mit ziel art absicht' % wo)
    f += _waerme_fehler(g, wo, vl)   # WAERME_V1
    f += _wasser_fehler(g, wo, vl)   # WARMWASSER_PLAN_V1
    # 2.4 woraus
    wr = g['woraus']
    if not isinstance(wr, dict) or not isinstance(wr.get('noetig'), dict) or not isinstance(wr.get('gern'), dict) or 'budget' not in wr:
        f.append('%s: woraus -- {noetig, gern, budget}' % wo)
    else:
        if any(not isinstance(wr['noetig'].get(k), bool) for k in ('immer', 'ohne_plan')):
            f.append('%s: woraus noetig -- {immer: true|false, ohne_plan: true|false}' % wo)
        ge = wr['gern']
        if not isinstance(ge.get('absicht'), bool):
            f.append('%s: woraus gern absicht -- true oder false' % wo)
        W = ge.get('wenn', [])
        if not isinstance(W, list):
            f.append('%s: woraus gern wenn -- eine Liste von Bedingungen' % wo); W = []
        for i, b in enumerate(W):
            f += _bedingung_fehler(b, '%s: woraus gern wenn[%d]' % (wo, i), vl, False)
        if 'export_min_kwh' in ge and (not _zahl20(ge['export_min_kwh']) or ge['export_min_kwh'] < 0):
            f.append('%s: woraus gern export_min_kwh -- eine Zahl ab 0' % wo)
        u = ge.get('ueberschuss')
        if u is not None:
            if not isinstance(u, dict) or any(k not in u for k in ('ein_w', 'aus_w', 'netz_w', 'glaetten_min', 'reserve')):
                f.append('%s: woraus gern ueberschuss -- {ein_w, aus_w, netz_w, glaetten_min, reserve}' % wo)
            else:
                e_, a_ = u['ein_w'], u['aus_w']
                if not isinstance(e_, list) or not isinstance(a_, list) or not e_ or len(e_) != len(a_) or any(not _zahl20(x) for x in e_ + a_):
                    f.append('%s: woraus gern ueberschuss ein_w/aus_w -- zwei gleich lange Zahlenlisten' % wo)
                else:
                    if any(a_[i] > e_[i] for i in range(len(e_))):
                        f.append('%s: woraus gern ueberschuss -- aus_w ueber ein_w (die Stufe flattert)' % wo)
                    if ka == 'schalter' and nk and len(e_) != nk:
                        f.append('%s: woraus gern ueberschuss hat %d Stufen, schalten %d Kontakte' % (wo, len(e_), nk))
                if ka == 'leistung' and isinstance(e_, list) and len(e_) != 1:   # LEISTUNG_V1: EINE Schwelle fuer an und aus, die Leistung folgt dem Ueberschuss
                    f.append('%s: woraus gern ueberschuss hat %d Stufen, art leistung genau eine' % (wo, len(e_)))
                if ka == 'leistung' and u.get('bezug_zaehlt') is not True:   # ohne ihn hielte sich die Leistung aus dem Netz selbst an
                    f.append('%s: woraus gern ueberschuss bezug_zaehlt -- art leistung verlangt true' % wo)
                if 'bezug_zaehlt' in u and not isinstance(u['bezug_zaehlt'], bool):   # BEZUG_V1 (ANLAGE_V35): Netzbezug und Entladung des Hausakkus mindern den Ueberschuss
                    f.append('%s: woraus gern ueberschuss bezug_zaehlt -- true oder false' % wo)
                elif u.get('bezug_zaehlt') is True and isinstance(a_, list) and all(_zahl20(x) for x in a_):   # unter der eigenen Leistung kaeme der Rest dauernd aus dem Netz
                    w_ = (g['leistung'].get('w') if isinstance(g['leistung'], dict) else None)
                    m_ = [sch.get('min_w') if _zahl20(sch.get('min_w')) else 0] if ka == 'leistung' else stufen_kumuliert(w_, sch.get('kontakte')) if isinstance(w_, list) and all(_zahl20(x) for x in w_) else [w_] if _zahl20(w_) and len(a_) == 1 else []
                    if any(x <= 0 for x in a_):   # f >= 0 gilt immer: es ginge nie aus
                        f.append('%s: woraus gern ueberschuss aus_w %r -- mit bezug_zaehlt groesser als 0' % (wo, a_))
                    if any(a_[i_] < m_[i_] - 1 for i_ in range(min(len(a_), len(m_)))):
                        f.append('%s: woraus gern ueberschuss aus_w %r unter der eigenen Leistung %r -- bezug_zaehlt hiesse Netzbezug auf Dauer' % (wo, a_, m_))
                if u['netz_w'] is not None and not _eid_ok(u['netz_w']):
                    f.append('%s: woraus gern ueberschuss netz_w %r ist keine entity_id' % (wo, u['netz_w']))
                if not _zahl20(u['glaetten_min']) or u['glaetten_min'] <= 0:
                    f.append('%s: woraus gern ueberschuss glaetten_min -- eine Zahl ueber 0' % wo)
                if u['reserve'] != 'rang' and not (_zahl20(u['reserve']) and u['reserve'] == 0):
                    f.append('%s: woraus gern ueberschuss reserve %r -- rang oder 0' % (wo, u['reserve']))
        for t_ in ('noetig', 'gern'):   # ANLAGE_V23 GERAET_V2_V1: auch aus dem Akku / aus dem Netz
            for k_ in WORAUS_V2:
                if k_ not in wr[t_]:
                    continue
                if not v2:
                    f.append('%s: woraus %s %s nur mit fassung %s' % (wo, t_, k_, GERAET_FASSUNG_V2))
                else:
                    f += _wert_fehler(wr[t_][k_], '%s: woraus %s %s' % (wo, t_, k_), vl, null=True, ab0=(k_ == 'akku_bis_pct'))
                    if k_ == 'akku_bis_pct' and _zahl20(wr[t_][k_]) and wr[t_][k_] > 100:
                        f.append('%s: woraus %s akku_bis_pct %r -- hoechstens 100' % (wo, t_, wr[t_][k_]))
        bu = wr['budget']
        if bu is not None:
            if not isinstance(bu, dict) or sorted(bu) != ['heute_kwh', 'max_kwh', 'max_kwh_vorladen']:
                f.append('%s: woraus budget -- {heute_kwh, max_kwh, max_kwh_vorladen}' % wo)
            else:
                for k in ('heute_kwh', 'max_kwh', 'max_kwh_vorladen'):
                    f += _wert_fehler(bu[k], '%s: woraus budget %s' % (wo, k), vl, ab0=True)
    # 2.5 schutz
    su = g['schutz']
    fehlt = [k for k in ('min_lauf_min', 'pause_min', 'sperren', 'freigabe', 'hand_min', 'fremd_aus', 'ablauf_s') if not isinstance(su, dict) or k not in su]
    if fehlt:
        f.append('%s: schutz ohne %s' % (wo, ', '.join(fehlt)))
    else:
        for k in ('min_lauf_min', 'pause_min'):
            f += _wert_fehler(su[k], '%s: schutz %s' % (wo, k), vl, ab0=True)
        if su.get('starts_tag') is not None and (not isinstance(su['starts_tag'], int) or isinstance(su['starts_tag'], bool) or su['starts_tag'] < 1):
            f.append('%s: schutz starts_tag %r -- eine ganze Zahl ab 1 oder null' % (wo, su['starts_tag']))
        zf = su.get('zeitfenster')
        if zf is not None and (not isinstance(zf, list) or not zf or any(not isinstance(p, list) or len(p) != 2 or not all(isinstance(x, str) and _HHMM.match(x) for x in p) for p in zf)):
            f.append('%s: schutz zeitfenster -- [["HH:MM", "HH:MM"], ...] oder null' % wo)
        if not isinstance(su['sperren'], list):
            f.append('%s: schutz sperren -- eine Liste von Bedingungen' % wo)
        else:
            for i, b in enumerate(su['sperren']):
                f += _bedingung_fehler(b, '%s: schutz sperren[%d]' % (wo, i), vl, True)
        if su['freigabe'] is not None:
            f += _bedingung_fehler(su['freigabe'], wo + ': schutz freigabe', vl, True)
        for k in ('hand_min', 'frische_min'):
            if su.get(k) is not None and (not _zahl20(su[k]) or su[k] < 0):
                f.append('%s: schutz %s %r -- eine Zahl ab 0 oder null' % (wo, k, su[k]))
        fa = su['fremd_aus']
        if not isinstance(fa, list) or any(not (_eid_ok(x) and x.startswith('automation.')) and not (GERAET_OHNE_HA and isinstance(x, str) and _GERAET_KENNUNG.match(x)) for x in fa) or len(set(fa)) != len(fa):
            f.append('%s: schutz fremd_aus -- eine Liste verschiedener automation.<entity>%s' % (wo, ' oder geraet:<id>' if GERAET_OHNE_HA else ''))
        if not _zahl20(su['ablauf_s']) or su['ablauf_s'] <= 0:
            f.append('%s: schutz ablauf_s %r -- eine Zahl ueber 0' % (wo, su['ablauf_s']))
    return f


GERAET_ABWESEND = ('aus', 'sonne', 'selbst', 'tiefer', 'weniger', 'plan', 'weiter')   # URLAUB_ALLE_V1, Leser: Verteiler vt_09 -- aus bis zum Aufheizen | aus bis zum Tag vor der Rueckkehr (heizt nur aus Ueberschuss) | kein Signal der App, regelt sich selbst | haelt die Notgrenze | laedt weniger | macht der Plan (Waermepumpe, Heizkurve, Akku) | wie immer


def _vorlage_fehler(vid, v):
    wo = 'Vorlage %s' % vid
    if not isinstance(v, dict) or sorted(k for k in v if k != 'modi') != ['abwesend', 'anzeige', 'schalten_art', 'text', 'vorschlag', 'ziel_art'] or any(not isinstance(v[k], str) or not v[k].strip() for k in ('text', 'anzeige')):
        return ['%s: {text, anzeige, schalten_art, ziel_art, abwesend, vorschlag[, modi]}' % wo]
    if v['abwesend'] not in GERAET_ABWESEND:   # URLAUB_ALLE_V1: jede Vorlage sagt, was im Urlaub gilt -- auch jede spaetere
        return ['%s: abwesend %r -- eins von %s' % (wo, v['abwesend'], ', '.join(GERAET_ABWESEND))]
    if (WAERME and vid in WAERME_VORLAGEN or WASSER and vid == 'elektroboiler') and _d_(v['vorschlag']).get('fassung') == GERAET_FASSUNG_V2 and not GERAET_V2:
        return []   # WAERME_V1: abgeschaltet -- die Vorlage ist nicht waehlbar (das Geraet meldet es), der Katalog bleibt heil
    f = _geraet_block_fehler(v['vorschlag'], wo + ' vorschlag', vl=True)
    if f:
        return f
    if v['vorschlag'].get('vorlage') != vid:
        f.append('%s: vorschlag nennt die Vorlage %r' % (wo, v['vorschlag'].get('vorlage')))
    if v['schalten_art'] != v['vorschlag']['schalten'].get('art') or v['ziel_art'] != v['vorschlag']['ziel'].get('art'):
        f.append('%s: schalten_art/ziel_art sind nicht die des Vorschlags' % wo)
    if 'modi' in v:   # ANLAGE_V23 GERAET_V2_V1
        f += _modi_fehler(vid, v)
    return f


def _setzt_objekt(setzt):
    """ANLAGE_V23 GERAET_V2_V1: {pfad.mit.punkten: wert} -> verschachteltes Objekt (fuer _tief_mischen). ValueError bei kaputtem Pfad oder zwei Pfaden,
    von denen einer im anderen liegt."""
    if not isinstance(setzt, dict):
        raise ValueError('setzt %s statt {pfad: wert}' % type(setzt).__name__)
    r = {}; gebaut = {id(r)}   # die Objekte, die die Pfade bilden (nie ein Wert)
    for p_ in sorted(setzt, key=str):
        if not isinstance(p_, str) or not _SETZT_PFAD.match(p_):
            raise ValueError('setzt: Pfad %r -- Schluessel a-z, 0-9, _ mit Punkten' % (p_,))
        t_ = r; teile_ = p_.split('.')
        for k_ in teile_[:-1]:
            if k_ not in t_:
                t_[k_] = {}; gebaut.add(id(t_[k_]))
            elif id(t_[k_]) not in gebaut:
                raise ValueError('setzt: Pfad %s liegt in einem anderen Pfad' % p_)
            t_ = t_[k_]
        if teile_[-1] in t_:
            raise ValueError('setzt: Pfad %s liegt ueber einem anderen Pfad' % p_)
        t_[teile_[-1]] = json.loads(json.dumps(setzt[p_]))
    return r


def _modus_block(v, m):
    """V23: der Vorschlag der Vorlage v mit dem Modus m (tief gemischt, setzt gewinnt)."""
    return _tief_mischen(v['vorschlag'], _setzt_objekt(m['setzt']))


def _modi_fehler(vid, v):
    """ANLAGE_V23 GERAET_V2_V1: die Liste modi einer Vorlage -- Form, ids, je Modus ein heiler Block (vl), der erste = der Vorschlag (die Vorgabe)."""
    wo = 'Vorlage %s modi' % vid; M = v['modi']; f = []
    if not isinstance(M, list) or not M:
        return ['%s -- eine nicht leere Liste von {id, text, hinweis, setzt}' % wo]
    ids = []
    for i, m in enumerate(M):
        w_ = '%s[%d]' % (wo, i)
        if not isinstance(m, dict) or sorted(m) != ['hinweis', 'id', 'setzt', 'text'] or not isinstance(m['id'], str) or not _DING_ID.match(m['id']) \
                or any(not isinstance(m[k], str) or not m[k].strip() for k in ('text', 'hinweis')):
            f.append('%s -- {id (a-z, 0-9, _), text, hinweis, setzt}' % w_); continue
        if m['id'] in ids:
            f.append('%s: id %s doppelt' % (w_, m['id']))
        ids.append(m['id'])
        try:
            B = _modus_block(v, m)
        except ValueError as x_:
            f.append('%s (%s): %s' % (w_, m['id'], x_)); continue
        if B.get('fassung') == GERAET_FASSUNG_V2 and not GERAET_V2:
            continue   # abgeschaltet: der Modus ist nicht waehlbar (vorlage_modus wirft), der Katalog bleibt heil
        f += _geraet_block_fehler(B, '%s (%s)' % (w_, m['id']), vl=True)
        if B.get('vorlage') != vid:
            f.append('%s (%s): setzt die Vorlage auf %r' % (w_, m['id'], B.get('vorlage')))
        if i == 0 and B != v['vorschlag']:
            f.append('%s (%s): der erste Modus ist die Vorgabe -- er muss der Vorschlag sein (setzt nichts anderes)' % (w_, m['id']))
    return f


def vorlage_modus(vid, modus=None):
    """ANLAGE_V23 GERAET_V2_V1: -> der Block der Vorlage vid mit dem Modus modus (None = der erste = die Vorgabe; eine Vorlage ohne modi: nur None,
    dann der Vorschlag). KeyError bei unbekannter Vorlage oder unbekanntem Modus; ValueError bei kaputter Vorlage oder einem Modus mit GERAET_V2,
    wenn GERAET_V2 abgeschaltet ist."""
    V = _geraete_vorlagen()
    if vid not in V:
        raise KeyError('anlage: unbekannte Vorlage %r' % (vid,))
    f = _vorlage_fehler(vid, V[vid])
    if f:
        raise ValueError('anlage: ' + f[0])
    M = V[vid].get('modi') or []
    if modus is None and not M:
        return json.loads(json.dumps(V[vid]['vorschlag']))
    m = M[0] if modus is None else next((x for x in M if x['id'] == modus), None)
    if m is None:
        raise KeyError('anlage: Vorlage %s kennt den Modus %r nicht' % (vid, modus))
    B = _modus_block(V[vid], m)
    if B.get('fassung') == GERAET_FASSUNG_V2 and not GERAET_V2:
        raise ValueError('anlage: Modus %s der Vorlage %s braucht %s (abgeschaltet: GERAET_V2 = False)' % (m['id'], vid, GERAET_FASSUNG_V2))
    return B


def _fs_wege_fehler(sch, k, wo):   # START_WEGE_V1: ohne Start-Knopf -- eine Auswahl mit option (Samsung, LG) oder schalten.aktion {dienst, geraet} (Home Connect)
    f, S, a, e, o = [], _d_(sch.get('status')), sch.get('aktion'), k.get('entity'), k.get('option')
    wahl = isinstance(e, str) and e.split('.', 1)[0] in _DOMAINS_START_WAHL
    if a is not None:
        if not isinstance(a, dict) or set(a) != {'dienst', 'geraet'} or a['dienst'] not in FS_START_NAMEN or not isinstance(a['geraet'], str) or not _HEX32.match(a['geraet']):
            f.append('%s: schalten aktion -- {dienst: %s, geraet: Kennung des Geraets in Home Assistant}' % (wo, '|'.join(FS_START_NAMEN)))
        if sch.get('programm') is not None or sch.get('wecken') is not None:
            f.append('%s: schalten aktion startet das am Geraet Gewaehlte -- ohne programm und wecken' % wo)
        if e is not None and e != S.get('entity'):
            f.append('%s: schalten aktion -- der Kontakt start nennt dieselbe Entity wie der Status' % wo)
    elif wahl and (not isinstance(o, str) or not 0 < len(o) <= 60 or any(ord(c) < 32 or ord(c) == 127 for c in o)):
        f.append('%s: Start ueber die Auswahl %s ohne option -- welcher Eintrag startet?' % (wo, e))
    if o is not None and (a is not None or not wahl):
        f.append('%s: option nur an einer Auswahl' % wo)
    if (a is not None or wahl) and not S.get('nur_wenn'):
        f.append('%s: Start ohne Knopf braucht status nur_wenn -- ohne Freigabe am Geraet (Fernstart an) startet die App nie' % wo)
    return f


def _fs_programm_fehler(sch, wo):   # FS_PROGRAMM_V1: schalten.programm {entity, standard, aktion {dienst, geraet}, nummern {name: nummer}}, schalten.wecken {entity}
    f, S = [], _d_(sch.get('status'))
    we = sch.get('wecken')
    if we is not None and not (isinstance(we, dict) and set(we) == {'entity'} and _eid_ok(we['entity']) and we['entity'].split('.', 1)[0] == 'switch'):
        f.append('%s: schalten wecken -- {entity: switch.*} oder null' % wo)
    P = sch.get('programm')
    if P is None:
        if we is not None:
            f.append('%s: schalten wecken ohne programm -- nach dem Wecken ist die Wahl am Geraet verloren' % wo)
        return f
    if not isinstance(P, dict) or not set(P) <= {'entity', 'standard', 'aktion', 'nummern'}:
        return f + ['%s: schalten programm -- {entity, standard, aktion, nummern} oder null' % wo]
    if not _eid_ok(P.get('entity')):
        f.append('%s: schalten programm entity %r ist keine entity_id' % (wo, P.get('entity')))
    if (P.get('standard') is not None or we is not None) and (not isinstance(P.get('standard'), str) or not P['standard']):   # ohne ihn zaehlte das Aufwachen als Wahl
        f.append('%s: schalten programm standard -- Name eines Programms' % wo)
    a = P.get('aktion')
    if not isinstance(a, dict) or set(a) != {'dienst', 'geraet'} or a['dienst'] not in FS_AKTIONEN_NAMEN or not isinstance(a['geraet'], str) or not _HEX32.match(a['geraet']):
        f.append('%s: schalten programm aktion -- {dienst: %s, geraet: Kennung des Geraets in Home Assistant}' % (wo, '|'.join(FS_AKTIONEN_NAMEN)))
    N = P.get('nummern')
    if not isinstance(N, dict) or not N or any(not isinstance(k, str) or not k or isinstance(n, bool) or not isinstance(n, int) or not 0 < n <= 99999 for k, n in N.items()):
        f.append('%s: schalten programm nummern -- {Name: Nummer}, mindestens eines' % wo)
    if not S.get('nur_wenn'):
        f.append('%s: schalten programm ohne status nur_wenn -- ohne Freigabe am Geraet (Fernstart an) startet die App nie' % wo)
    return f


def _einmal_v2_fehler(zi, wo, vl, v2, ka, sch, le):
    """ANLAGE_V23 GERAET_V2_V1: ziel einmal -- modus, dauer_min, fertig_w, fertig_min (nur GERAET_V2)."""
    neu_ = [k for k in EINMAL_V2 if k in zi]
    if not v2:
        return ['%s: ziel %s nur mit fassung %s' % (wo, ', '.join(neu_), GERAET_FASSUNG_V2)] if neu_ else []
    f = []
    mo = zi.get('modus', EINMAL_MODI[0])
    if mo not in EINMAL_MODI:
        f.append('%s: ziel modus %r unbekannt (%s)' % (wo, mo, ', '.join(EINMAL_MODI)))
    for k in ('dauer_min', 'fertig_w', 'fertig_min'):
        if k in zi:
            f += _wert_fehler(zi[k], '%s: ziel %s' % (wo, k), vl, ab0=True)
    if _zahl20(zi.get('dauer_min')) and zi['dauer_min'] <= 0:
        f.append('%s: ziel dauer_min %r -- eine Zahl ueber 0' % (wo, zi['dauer_min']))
    if mo == 'start_planen':
        fehlt = [k for k in ('dauer_min', 'fertig_w', 'fertig_min') if k not in zi]
        if fehlt:
            f.append('%s: ziel modus start_planen ohne %s' % (wo, ', '.join(fehlt)))
        if ka != 'schalter':
            f.append('%s: ziel modus start_planen schaltet den Stecker -- schalten art schalter' % wo)
        elif sch.get('normal') != 'an':
            f.append('%s: ziel modus start_planen -- schalten normal an (ohne Plan laeuft das Geraet wie ohne Steuerung)' % wo)
        if not vl and (not isinstance(le, dict) or le.get('messung') is None):
            f.append('%s: ziel modus start_planen ohne leistung messung -- ohne Messung erkennt die Steuerung nie, dass das Geraet fertig ist' % wo)
    elif mo == 'fernstart':   # V28 FERNSTART_V1
        fehlt = [k for k in ('dauer_min', 'fertig_w', 'fertig_min') if k not in zi]
        if fehlt:
            f.append('%s: ziel modus fernstart ohne %s' % (wo, ', '.join(fehlt)))
        if ka != 'fernstart':
            f.append('%s: ziel modus fernstart drueckt den Start-Knopf -- schalten art fernstart' % wo)
        elif not vl and not _d_(sch.get('status')).get('entity'):   # ZP_FS_V1: ohne Status erkennt die Steuerung nie sicher, ob ein Programm bereit ist oder laeuft
            f.append('%s: ziel modus fernstart ohne Status des Geraets (schalten status entity) -- ohne ihn drueckt die Steuerung nie' % wo)
    elif mo == 'empfehlung' and 'modus' in zi and ka != 'empfehlung':
        f.append('%s: ziel modus empfehlung schaltet nie -- schalten art empfehlung' % wo)
    if 'start_erkennen' in zi:   # V28 START_ERKENNEN_V1: nur am Stecker (start_planen)
        if not isinstance(zi['start_erkennen'], bool):
            f.append('%s: ziel start_erkennen %r -- true oder false' % (wo, zi['start_erkennen']))
        elif zi['start_erkennen'] and mo != 'start_planen':
            f.append('%s: ziel start_erkennen nur mit modus start_planen' % wo)
    if 'anlauf_w' in zi:
        f += _wert_fehler(zi['anlauf_w'], '%s: ziel anlauf_w' % wo, vl, ab0=True)
    if 'fertig_regeln' in zi:   # FRIST_REGEL_V1 (22.12.2026): fertig bis je nach Zeit der Anmeldung; fertig_bis bleibt der Rueckfall
        R = zi['fertig_regeln']
        if mo not in ('start_planen', 'fernstart'):
            f.append('%s: ziel fertig_regeln nur mit modus start_planen oder fernstart' % wo)
        if not isinstance(R, list) or not 1 <= len(R) <= FERTIG_REGELN_MAX or any(not isinstance(r, dict) or set(r) != {'ab', 'bis'} or any(
                not isinstance(r[k], str) or not _HHMM.match(r[k]) for k in ('ab', 'bis')) for r in R):
            f.append('%s: ziel fertig_regeln -- 1 bis %d Regeln {ab HH:MM, bis HH:MM}' % (wo, FERTIG_REGELN_MAX))
        elif len({r['ab'] for r in R}) != len(R):
            f.append('%s: ziel fertig_regeln -- zwei Regeln beginnen zur selben Zeit' % wo)
        elif any(r['ab'] == r['bis'] for r in R):
            f.append('%s: ziel fertig_regeln -- ab und bis sind gleich' % wo)
    if 'start_zeiten' in zi:   # START_ZEITEN_V1 (Paket 53): die App startet es nur in diesen Zeiten; der Lauf darf darueber hinausgehen (anders als schutz zeitfenster)
        S = zi['start_zeiten']
        if mo not in ('start_planen', 'fernstart'):
            f.append('%s: ziel start_zeiten nur mit modus start_planen oder fernstart' % wo)
        if not isinstance(S, list) or not 1 <= len(S) <= FERTIG_REGELN_MAX or any(not isinstance(p, list) or len(p) != 2 or any(
                not isinstance(x, str) or not _HHMM.match(x) for x in p) or p[0] == p[1] for p in S):
            f.append('%s: ziel start_zeiten -- [["HH:MM", "HH:MM"], ...], Anfang und Ende verschieden' % wo)
        elif _ist_verweis(zi.get('fertig_bis')) and not zi.get('anmeldung_helfer') and not zi.get('fertig_regeln'):
            f.append('%s: ziel start_zeiten braucht eine feste Uhrzeit fuer fertig_bis (oder den Schalter zum Anmelden)' % wo)
    if 'anmeldung_helfer' in zi or 'profil' in zi:   # V33 HAUSHALT_POPUP_V1
        if mo not in ('start_planen', 'fernstart'):
            f.append('%s: ziel anmeldung_helfer/profil nur mit modus start_planen oder fernstart' % wo)
        h_ = zi.get('anmeldung_helfer')
        if 'anmeldung_helfer' in zi and h_ is not None and not (_ist_verweis(h_) and set(h_) == {'entity'} and isinstance(h_['entity'], str)
                                                                 and h_['entity'].split('.')[0] in ('input_boolean', 'switch', 'binary_sensor') and _eid_ok(h_['entity'])):
            f.append('%s: ziel anmeldung_helfer %r -- {entity: input_boolean.*|switch.*|binary_sensor.*} oder null' % (wo, h_))
        fb_ = zi.get('fertig_bis')
        if h_ is not None and not (_ist_verweis(fb_) and isinstance(fb_.get('entity'), str) and fb_['entity'].split('.')[0] == 'input_datetime'):
            f.append('%s: ziel anmeldung_helfer braucht fertig_bis aus einem Datum-Feld {entity: input_datetime.*, vorgabe} (die Anmeldung gilt bis zu diesem Datum)' % wo)
        if 'profil' in zi and zi['profil'] is not None and not (isinstance(zi['profil'], str) and 0 < len(zi['profil'].strip()) <= 60):
            f.append('%s: ziel profil %r -- Name des Profils (Text) oder null' % (wo, zi['profil']))
    return f


def _d_(x):   # V28: dict oder {}
    return x if isinstance(x, dict) else {}


def _geraete_katalog_fehler():
    """-> die Befunde der Abschnitte geraete_vorlagen und geraete_profile des Katalogs (leer ohne beide)."""
    KA = katalog(); f = []
    for ab, fn in (('geraete_profile', _profil_fehler), ('geraete_vorlagen', _vorlage_fehler)):
        if ab in KA and not isinstance(KA[ab], dict):
            f.append('%s: kein Abschnitt {id: {...}} im Katalog' % ab); continue
        for k, v in sorted((KA.get(ab) or {}).items()):
            if not isinstance(k, str) or not _DING_ID.match(k):
                f.append('%s %r: id nur a-z, 0-9 und _' % (ab, k)); continue
            f += fn(k, v)
    return f


def _geraet_dinge_roh():
    """-> [Ding, ...] der heilen Dinge mit einem Eintrag geraet; [] ohne dinge, bei einem Entwurf. Wirft nie."""
    try:
        s = _lade('anlage.json')
        if not (isinstance(s, dict) and isinstance(s.get('dinge'), list)) or _entwurf(s):
            return []
        return [d for d in _dinge_stand()[1] if 'geraet' in d]
    except Exception:
        return []


def _geraet_ding_namen_roh():
    """-> die Namen ding_<id> der Geraete ohne Stellweg des Katalogs (roh: auch ein kaputtes Geraet hat seinen Namen; [] mit GERAET False). Wirft nie."""
    if not GERAET:
        return []
    try:
        V = _geraete_vorlagen()
    except Exception:
        V = {}
    r = []
    for d in _geraet_dinge_roh():
        g = d['geraet']
        if isinstance(g, dict) and 'stellweg' in g:
            sw = g['stellweg']
        elif isinstance(g, dict) and isinstance(g.get('vorlage'), str) and isinstance(V.get(g['vorlage']), dict) and isinstance(V[g['vorlage']].get('vorschlag'), dict):
            sw = V[g['vorlage']]['vorschlag'].get('stellweg')
        else:
            sw = None
        if sw is None:
            r.append(DING_VOR + d['id'])
    return r


def _geraete_stand():
    """ANLAGE_V21 GERAET_V1: {'eintraege': {id: Geraet}, 'fehler': {id: [Befund]}, 'allgemein': [Befund], 'hinweise': [Text], 'reihe': [id]} -- einmal je
    Laden gerechnet. Befunde je Geraet und die zwei Schreiber; die erlaubten Ausnahmen (fremd_aus) als Hinweis. Wirft nie (fehlerhafte dinge: leer)."""
    p = ('geraete', os.path.join(ordner(), 'anlage.json'))
    if p in _C:
        return _C[p]
    st = {'eintraege': {}, 'fehler': {}, 'allgemein': [], 'hinweise': [], 'reihe': [], 'profile': {}}   # profile: PROFIL_PLATZHALTER_V1 (aufgeloest)
    D = _geraet_dinge_roh()
    if not D:
        _C[p] = st
        return st
    KS = katalog().get('stellwege') if isinstance(katalog().get('stellwege'), dict) else {}
    V = _geraete_vorlagen(); G = {}; F = st['fehler']
    try:
        SW = standort().get('stellwege')
    except ValueError:
        SW = None
    SW = SW if isinstance(SW, dict) else {}
    for d in D:
        n = d['id']; roh = d['geraet']; F[n] = []; st['reihe'].append(n)
        wo = 'Geraet %s' % n
        if not GERAET:
            F[n].append('%s: geraet -- die Geraete sind abgeschaltet (GERAET = False)' % wo); continue
        if not isinstance(roh, dict):
            F[n].append('%s: geraet %s statt {fassung, name, schalten, ...}' % (wo, type(roh).__name__)); continue
        vid = roh.get('vorlage')
        if vid is not None and (not isinstance(vid, str) or not isinstance(V.get(vid), dict) or not isinstance(V[vid].get('vorschlag'), dict)):
            F[n].append('%s: unbekannte Vorlage %r (Katalog geraete_vorlagen)' % (wo, vid)); g = json.loads(json.dumps(roh))
        else:
            g = vorlage_mischen(V[vid]['vorschlag'], roh) if vid is not None else json.loads(json.dumps(roh))
            if GRIFFE_EIGEN and vid is not None and isinstance(roh.get('schalten'), dict) and isinstance(roh['schalten'].get('griffe'), dict) and isinstance(g.get('schalten'), dict):
                g['schalten']['griffe'] = json.loads(json.dumps(roh['schalten']['griffe']))   # GRIFFE_EIGEN_V1: die Griffe des Geraets ersetzen die der Vorlage (was fehlt, plant die App nicht)
        F[n] += [x for x in _geraet_block_fehler(g, wo, ding=d) if x not in F[n]]
        G[n] = g
        if not isinstance(g.get('stellweg'), (str, type(None))):
            continue
        name = g['stellweg'] if isinstance(g.get('stellweg'), str) else DING_VOR + n
        if g.get('stellweg') is None and not _DING_ID.match(n):
            F[n].append('%s: die id steht im Namen des Stellwegs -- nur a-z, 0-9 und _, hoechstens 48 Zeichen' % wo)
        if name in KS:
            try:
                steller = stellweg(name)['steller']
            except (KeyError, ValueError) as x:
                F[n].append('%s: Stellweg %s -- %s' % (wo, name, str(x).replace('anlage: ', '', 1))); steller = None
        else:
            xa = _stellweg_arten().get('entity')
            if not isinstance(xa, dict) or _stellweg_art_fehler('entity', xa):
                F[n].append('%s: Stellweg %s braucht die Stellweg-Art entity im Katalog (stellweg_arten)' % (wo, name)); steller = None
            elif name in SW:
                fe = _stellweg_fehler(name, xa, SW[name])
                if fe:
                    F[n].append(fe)
                steller = None if fe else SW[name]
            else:
                steller = xa['vorgabe']
        st['eintraege'][n] = dict(g, id=n, stellweg=name, steller=steller)
    # ein Stellweg hoechstens ein Geraet; ding_<id> nicht zugleich Stellweg je Ding (V20)
    je = {}
    for n, e in st['eintraege'].items():
        je.setdefault(e['stellweg'], []).append(n)
    v20 = {DING_VOR + d['id']: d for d in _stellweg_dinge_roh()} if STELLWEG_DING else {}
    for name, L in sorted(je.items()):
        if len(L) > 1:
            for n in L:
                F[n].append('Geraet %s: Stellweg %s doppelt (Geraete %s) -- ein Stellweg hoechstens ein Geraet' % (n, name, ', '.join(L)))
        if name in v20:
            for n in L:
                F[n].append('Geraet %s: Stellweg %s doppelt -- das Ding traegt zugleich stellweg (Stellweg je Ding)' % (n, name))
    # zwei Schreiber
    rollen = {}
    for d in _dinge_stand()[1]:
        for feld, w in sorted(d['rollen'].items()):
            for e in (w if isinstance(w, list) else [w]):
                if isinstance(e, str):
                    rollen.setdefault(e, (d, feld))
    v20e = {}
    for d in v20.values():
        if isinstance(d.get('stellweg'), dict) and isinstance(d['stellweg'].get('entity'), str):
            v20e.setdefault(d['stellweg']['entity'], d['id'])
    pl = stellweg_plaetze()
    for n in st['reihe']:   # PROFIL_PLATZHALTER_V1: die Profile mit den Entities des Standorts
        if n in G:
            pr, fp = _profil_aufloesen(G[n], n, G, st['reihe'])
            F[n] += ['Geraet %s: %s' % (n, x) for x in fp]
            if pr is not None:
                st['profile'][n] = pr
    schreiber = {}
    rahmen_ = (standort().get('stellwege') or {}).get('evcc_rahmen') == 'eigen'   # GRIFF_EVCC_V1
    for d in D:
        n = d['id']
        if n not in G:
            continue
        g = G[n]; sw = g.get('stellweg') if isinstance(g.get('stellweg'), str) else None
        eigen_platz = (KS.get(sw) or {}).get('platz') if sw in KS else None
        for e, woher, dienst in _schreib_entities(g, st['profile'].get(n)):
            schreiber.setdefault(e, []).append((n, woher, dienst))
            if e in v20e and v20e[e] != n:
                F[n].append('Geraet %s: zwei Schreiber -- %s ist zugleich der Stellweg je Ding von %s' % (n, e, v20e[e]))
            elif e in v20e:
                F[n].append('Geraet %s: zwei Schreiber -- %s ist zugleich sein Stellweg je Ding' % (n, e))
            if woher == 'griff' and rahmen_ and 'evcc' in e and re.search(r'\..*(priority_?soc|residual_?power)', e):   # GRIFF_EVCC_V1: die stellt der Rahmen direkt in evcc, auch wenn der Name anders beginnt (MQTT)
                F[n].append('Geraet %s: zwei Schreiber -- %s stellt die App schon selbst in evcc (Stellweg evcc_rahmen)' % (n, e))
            hk_ = [_steller_da(x) for x in ('heizkurve', sw)]   # schaltet niemand die Waermepumpe, merkt sich die App ihre Griffe nur
            if woher == 'griff' and e in rollen and rollen[e][0].get('platz') == 'zusatzakku' and rollen[e][1] in D2_STELLT and hk_[1] != 'niemand':   # GRIFF_D2_V1: sonst sagt es erst das Tor (403)
                F[n].append('Geraet %s: zwei Schreiber -- %s stellt die App schon am Zusatzakku (Rolle %s/%s)' % (n, e, rollen[e][0]['id'], rollen[e][1]))
            if woher == 'griff' and e in rollen and (rollen[e][0].get('platz'), rollen[e][1]) == ('haus', 'schieber_stellwert') and hk_ == ['eigen', 'ha_profil']:   # GRIFF_HK_V1: die Waermepumpe hebt ueber dieselbe Zahl an, mit der die App die Heizkurve stellt
                F[n].append('Geraet %s: zwei Schreiber -- %s stellt die App schon an der Heizkurve (Rolle %s/%s)' % (n, e, rollen[e][0]['id'], rollen[e][1]))
            if e in rollen and woher != 'griff':   # eine Soll-Temperatur darf zugleich der Messwert sein (water_heater)
                rd, feld = rollen[e]
                frei = (eigen_platz is not None and rd.get('platz') == eigen_platz) or (rd['id'] == n and (rd.get('platz') is None or rd['platz'] not in pl))
                if not frei:
                    F[n].append('Geraet %s: zwei Schreiber -- %s ist zugleich die Rolle %s/%s (Stellglied oder Messwert ausserhalb des eigenen Stellwegs)' % (n, e, rd['id'], feld))
    hr = {n: _kennung(n, G[n]) for n in G}   # GERAET_OHNE_HA_V1 (V23: nur ha_regel)
    fa = {n: list((G[n].get('schutz') or {}).get('fremd_aus') or []) if isinstance(G[n].get('schutz'), dict) and isinstance((G[n].get('schutz') or {}).get('fremd_aus'), list) else [] for n in G}
    gezeigt = set()
    for e, W in sorted(schreiber.items()):
        gs = []
        for n, _w, _d in W:
            if n not in gs:
                gs.append(n)
        if len(gs) < 2:
            continue
        besitzer = [n for n in gs if any(w_ in ('kontakt', 'entity', 'griff') for n_, w_, _d in W if n_ == n)]
        if len(besitzer) != 1:
            for n in gs:
                F[n].append('Geraet %s: zwei Schreiber -- %s gehoert zugleich den Geraeten %s' % (n, e, ', '.join(x for x in gs if x != n)))
            continue
        b = besitzer[0]
        for n in gs:
            if n == b:
                continue
            di = [d_ for n_, w_, d_ in W if n_ == n]
            erlaubt = sorted(set(fa.get(b, [])) & hr.get(n, set()))
            if erlaubt and all(isinstance(d_, str) and d_.endswith('.turn_off') for d_ in di):
                st['hinweise'].append('Geraet %s: %s (Geraet %s) darf %s nur AUS schalten (schutz.fremd_aus)' % (b, ', '.join(erlaubt), n, e))
                gezeigt.update((b, a_) for a_ in erlaubt)
            else:
                F[b].append('Geraet %s: zwei Schreiber -- %s schreibt auch das Geraet %s (%s)%s' % (b, e, n, ', '.join(sorted(set(str(x) for x in di))),
                            '' if erlaubt else ' -- ohne schutz.fremd_aus'))
                F[n].append('Geraet %s: zwei Schreiber -- %s gehoert dem Geraet %s' % (n, e, b))
    for n in st['reihe']:
        for a_ in fa.get(n, []):
            if (n, a_) not in gezeigt and isinstance(a_, str):
                st['hinweise'].append('Geraet %s: %s darf es nur AUS schalten (schutz.fremd_aus)' % (n, a_))
    for n in list(F):
        F[n] = [x for i, x in enumerate(F[n]) if x not in F[n][:i]]
    _C[p] = st
    return st


def _pruefe_geraete():
    """ANLAGE_V21 GERAET_V1: -> die Befunde der Geraete-Abschnitte des Katalogs und der Geraete dieses Standorts (leer ohne beides)."""
    f = _geraete_katalog_fehler()
    st = _geraete_stand()
    for n in st['reihe']:
        f += st['fehler'].get(n, [])
    return f + st['allgemein']


def _geraete_gelesen():
    """-> der Stand; ValueError bei fehlerhaften dinge oder einem Entwurf (wie dinge())."""
    dinge()
    return _geraete_stand()


def geraete():
    """ANLAGE_V21 GERAET_V1: -> [Geraet, ...] je Ding mit Block geraet (Reihenfolge des Standorts): der Block mit der Vorlage tief gemischt (das
    Geraet gewinnt), dazu id (Ding), stellweg (geraet.stellweg oder ding_<id>), steller (wie stellweg()). [] ohne Geraete. ValueError bei
    fehlerhaften dinge, einem Entwurf oder einem kaputten Geraet (die Befunde nennt pruefe()) -- nie still ein Teil."""
    st = _geraete_gelesen()
    bef = [x for n in st['reihe'] for x in st['fehler'].get(n, [])]
    if bef:
        raise ValueError('anlage: Geraete fehlerhaft -- %s' % '; '.join(bef[:3]))
    return [json.loads(json.dumps(st['eintraege'][n])) for n in st['reihe']]


def geraet(id_):
    """ANLAGE_V21 GERAET_V1: -> das Geraet des Dings id_ (wie ein Eintrag von geraete()). KeyError ohne solches Ding, ValueError bei SEINEM Befund
    (ein kaputtes anderes Geraet sperrt es nicht) oder fehlerhaften dinge."""
    st = _geraete_gelesen()
    if id_ not in st['fehler']:
        raise KeyError('anlage: kein Geraet %r (kein Ding mit geraet)' % (id_,))
    if st['fehler'][id_]:
        raise ValueError('anlage: ' + st['fehler'][id_][0])
    return json.loads(json.dumps(st['eintraege'][id_]))


def geraet_zu_stellweg(name):
    """ANLAGE_V21 GERAET_V1: -> das Geraet am Stellweg name oder None (kein Geraet dort). ValueError wie geraet()."""
    st = _geraete_gelesen()
    for n in st['reihe']:
        if (st['eintraege'].get(n) or {}).get('stellweg') == name:
            return geraet(n)
    return None


def profil(geraet_):
    """ANLAGE_V21 PROFIL_PLATZHALTER_V1: -> das Profil des Geraets (id oder ein Eintrag von geraete()) mit den Entities des Standorts:
    {text, ..., ein: [Schritt], aus: [Schritt], halten: {ein, aus}} -- jeder Platzhalter aufgeloest; None, wenn das Geraet kein Profil hat.
    KeyError ohne solches Geraet, ValueError bei einem Befund des Geraets (auch einem unaufloesbaren Platzhalter; pruefe() nennt ihn)."""
    n = geraet_.get('id') if isinstance(geraet_, dict) else geraet_
    geraet(n)   # wirft wie geraet()
    p = _geraete_stand()['profile'].get(n)
    return json.loads(json.dumps(p)) if p is not None else None


def geraete_hinweise():
    """ANLAGE_V21 GERAET_V1: -> die erlaubten Ausnahmen (schutz.fremd_aus) als Text -- angezeigt, kein Befund. [] ohne Geraete; wirft nie."""
    try:
        return list(_geraete_stand()['hinweise'])
    except Exception:
        return []


def _geraet_waechter(name):
    """GERAET_V1 par. 0: steht am Stellweg name ein heiles Geraet mit ha_regel? (dann schreibt sein Treiber nur, wenn jede Automation aus ist).
    Wirft nie; False ohne Geraete."""
    try:
        st = _geraete_stand()
        return any(e.get('stellweg') == name and not st['fehler'].get(n) and isinstance(e.get('ha_regel'), list) and (e['ha_regel'] or GERAET_OHNE_HA) for n, e in st['eintraege'].items())   # GERAET_OHNE_HA_V1
    except Exception:
        return False


def _stellweg_geraet(name):
    """ANLAGE_V21 GERAET_V1: stellweg() fuer ding_<id> eines Geraets -> {name, platz, steller, normal, schutz, art 'entity', ding} (kein Feld geraet:
    das ist die Beschreibung des generischen Entity-Treibers, die ein Geraet nicht hat). ValueError bei einem Befund des Geraets."""
    n = name[len(DING_VOR):]
    st = _geraete_gelesen()
    if st['fehler'].get(n):
        raise ValueError('anlage: ' + st['fehler'][n][0])
    e = st['eintraege'][n]; xa = _stellweg_arten()['entity']
    art = (e.get('schalten') or {}).get('art')
    nm = {'wort': 'normal', 'zusatz': {}, 'text': 'zurueck auf die gemerkte Basis'} if art == 'zahl' else \
         {'wort': 'normal', 'zusatz': {}, 'text': 'zurueck auf die Normal-Betriebsart'} if art == 'betriebsart' else \
         {'wort': 'normal', 'zusatz': {}, 'text': 'zurueck auf die gemerkte Soll-Temperatur'} if art == 'thermostat' else \
         {'wort': 'normal', 'zusatz': {}, 'text': 'an (alle Kontakte an)'} if art == 'schalter' and (_d_(e.get('waerme')).get('bauart') == 'speicher' or _d_(e.get('schalten')).get('normal') == 'an' and isinstance(e.get('wasser'), dict)) else \
         {'wort': 'aus', 'zusatz': {}, 'text': 'aus (alle Kontakte aus)' if art == 'schalter' else 'aus (Leistung 0)' if art == 'leistung' else 'aus (eine Empfehlung stellt nie)'}
    platz = next((d['platz'] for d in _dinge_stand()[1] if d['id'] == n), None)
    return {'name': name, 'platz': platz, 'steller': e['steller'], 'normal': nm,
            'schutz': [{'name': s['name'], 'text': s.get('text')} for s in xa.get('schutz') or []], 'art': 'entity', 'ding': n}


def ohne_geraete(S, kat=None):
    """ANLAGE_V21 GERAET_V1: -> eine Kopie des Standorts S ohne Geraete: ohne die Bloecke geraet und ohne die Eintraege in stellwege und nicht_scharf
    fuer deren Stellwege (ein leerer Eintrag faellt weg) -- so stand der Standort vor V21. Fuer Selbsttest und Gate ('ohne Geraete gleich'). Rein."""
    T = json.loads(json.dumps(S)); V = (kat if kat is not None else katalog()).get('geraete_vorlagen') or {}
    namen = set()
    for d in (T.get('dinge') if isinstance(T, dict) and isinstance(T.get('dinge'), list) else []):
        if isinstance(d, dict) and 'geraet' in d:
            g = d.pop('geraet')
            sw = g.get('stellweg') if isinstance(g, dict) and 'stellweg' in g else (((V.get(g.get('vorlage')) or {}).get('vorschlag') or {}).get('stellweg') if isinstance(g, dict) and isinstance(g.get('vorlage'), str) else None)
            namen.add(sw if isinstance(sw, str) else DING_VOR + str(d.get('id')))
    for k in ('stellwege', 'nicht_scharf'):
        if isinstance(T, dict) and isinstance(T.get(k), dict):
            T[k] = {n: v for n, v in T[k].items() if n not in namen}
            if not T[k]:
                del T[k]
    return T


def _pruefe_stellen_geraete(D, auszug):
    """ANLAGE_V21 GERAET_V1 + STELLEN_SPERRE_V1: jede schreibende Entity eines Geraets gegen den Geraete-Auszug -- ein Geraet (device) hinter einem
    Stellweg des Katalogs ausser dem eigenen Platz = zwei Schreiber; eine Entity, die nicht (mit Integration) im Auszug steht = nicht geprueft.
    Die Integrations-Ebene gilt hier nicht (Befund: die Sperre der WP-Phasenmessung traf jede Shelly-Steckdose). Rein; [] ohne Geraete."""
    st = _geraete_stand(); f = []
    if not st['reihe']:
        return f
    KS = katalog().get('stellwege') if isinstance(katalog().get('stellwege'), dict) else {}
    for n in st['reihe']:
        e = st['eintraege'].get(n)
        if e is None:
            continue
        sw = e.get('stellweg'); ep = (KS.get(sw) or {}).get('platz') if sw in KS else None
        sp = stellen_sperre([d for d in D if ep is None or d.get('platz') != ep], auszug)
        for eid in sorted(set(x for x, w_, _d in _schreib_entities(e, st['profile'].get(n)) if w_ != 'griff')):
            fk = stellen_fakten(eid, auszug)
            if not fk.get('integration') and eid.split('.', 1)[0] in _HELFER_DOMAINS:   # ein Helfer (auch aus YAML, ohne Registry) haengt nie an einem Geraet
                continue
            if not fk.get('integration'):
                f.append('Geraet %s: %s nicht gegen zwei Schreiber geprueft -- die Entity steht nicht (mit Integration) in der Geraeteliste' % (n, eid))
            elif fk.get('geraet') and fk['geraet'] in sp['geraete']:
                f.append('Geraet %s: zwei Schreiber -- %s gehoert laut Geraeteliste zu einem Geraet hinter einem Stellweg des Katalogs' % (n, eid))
    return f


def hat(baustein):
    """ANLAGE_V2: hat dieser Standort den Baustein? KeyError bei unbekanntem Namen (nicht im Katalog)."""
    b = (katalog().get('bausteine') or {}).get(baustein)
    if b is None:
        raise KeyError('anlage: unbekannter Baustein %r (nicht im Katalog)' % baustein)
    s = (standort().get('bausteine') or {})
    if baustein in s:
        return s[baustein] is True
    rollen = b.get('rollen') or []
    if not rollen:
        return False
    z = standort().get('zuordnung') or {}
    return all(z.get(r) is not None for r in rollen)


# ERSATZ_WEITER_V1 (21.12.2026, RECHERCHE_2026-12-73 Abschn. 2a): pv.prognose_heute_kwh hat einen zweiten Ersatz (ersatz_weiter: die 48-h-Reihe, aus der der Verteiler
# ab V155 heute und Rest nimmt). Ein Haus mit PV ohne Prognose-Entity ist damit gueltig; vorher lehnte 'Uebernehmen' es ab. Rueckweg: ERSATZ_WEITER = False.
ERSATZ_WEITER = True


def _ersatz_eintrag_da(e, z):
    """ANLAGE_V17: steht der Ersatz-Eintrag (ersatz_eintrag) der Rolle e am Standort? Eine Listen-Rolle: zugeordnet und nicht leer; ein eigener Eintrag
    (Gruppe eigen, fester Name der eigenen Steuerung -- pv.prognose_rest_kwh: die 48-h-Reihe mit der Stundenprognose): immer da. Sonst False (den
    Katalog-Fehler nennt _pruefe_ersatz)."""
    K = katalog()['eintraege']; n = e.get('ersatz_eintrag'); x = K.get(n) if isinstance(n, str) else None
    if not isinstance(x, dict):
        return False
    if x.get('gruppe') == 'eigen':
        return True
    w = _wirksam(n, x, z)
    if x.get('gruppe') == 'rolle' and x.get('liste') is True and isinstance(w, list) and len(w) > 0:
        return True
    m = K.get(e['ersatz_weiter']) if ERSATZ_WEITER and isinstance(e.get('ersatz_weiter'), str) else None   # ERSATZ_WEITER_V1: der zweite Ersatz, ein eigener Eintrag
    return isinstance(m, dict) and m.get('gruppe') == 'eigen'


_DIREKT_SPEICHER = ('haus', 'warmwasser')   # ANLAGE_V17 (Nachbesserung B1): die Plaetze, an denen das Paar ohne Puffer heizt (wie DIREKT_PAAR_V1 im Verteiler V128)


def _pflicht_platz_da(e):
    """ANLAGE_V17: Pflicht nur mit einem Ding auch am Platz pflicht_mit_platz (wp.puffer_c: puffer) -- ohne es entfaellt sie nur, wenn das Ding der Rolle
    das Paar ohne Puffer ist wie im Verteiler (DIREKT_PAAR_V1): kein Kennwert speicher oder einer auf ein Ding an haus/warmwasser. Ein Kennwert speicher
    auf ein anderes oder unbekanntes Ding (ein Puffer ohne Platz): Pflicht wie V16, der Verteiler liest die Rolle dort (Nachbesserung B1, Zweitpruefer).
    Ohne das Feld, an einem Standort mit zuordnung oder an einem unlesbaren Standort: True (wie V16).
    WP_HA_V1 (PFLICHT_OHNE_ART_V1): eine Rolle mit pflicht_ohne_art (wp.sg4: wp) ist keine Pflicht, wenn am Stellweg ihres Adapters ein heiles Geraet mit
    schalten art wp steht (die Waermepumpe ueber die Griffe ihrer Integration; der Plan liest dann ihren Verdichter, Verteiler WP_OHNE_SG4_V1)."""
    if WP_HA and e.get('pflicht_ohne_art') == 'wp' and _wp_art_da(e.get('adapter')):
        return False
    p = e.get('pflicht_mit_platz')
    if not isinstance(p, str):
        return True
    s = _lade('anlage.json')
    if not (isinstance(s, dict) and 'dinge' in s):
        return True
    try:
        D_ = _dinge_stand()[1]
        if any(d['platz'] == p for d in D_):
            return True
        ids = {d['id']: d for d in D_}
        for d in D_:
            if d['platz'] == e.get('platz'):
                sp = (d.get('kennwerte') or {}).get('speicher')
                if sp is not None and (sp not in ids or ids[sp]['platz'] not in _DIREKT_SPEICHER):
                    return True
        return False
    except Exception:
        return True


def _wp_art_da(name):
    """WP_HA_V1 (PFLICHT_OHNE_ART_V1): steht am Stellweg name ein heiles Geraet mit schalten art wp, und stellt es dort die App (Eintrag stellwege
    ha_profil; Zweitpruefer: mit eigen oder niemand stellte niemand die Waermepumpe)? Wirft nie; False ohne Geraete oder ohne Namen."""
    if not isinstance(name, str):
        return False
    try:
        if (standort().get('stellwege') or {}).get(name) != 'ha_profil':
            return False
        st = _geraete_stand()
        return any(e.get('stellweg') == name and not st['fehler'].get(n) and (e.get('schalten') or {}).get('art') == 'wp' for n, e in st['eintraege'].items())
    except Exception:
        return False


def wp_leistung(name=WP_STELLWEG):
    """WP_LEISTUNG_V1: gibt die App der Waermepumpe am Stellweg name ihre Leistung vor (heiles Geraet art wp mit Griff leistung, Steller ha_profil)? Nur dann plant
    der Verteiler sie stufenlos. Wirft nie; False ohne Geraete."""
    try:
        if not WP_HA or not _wp_art_da(name):
            return False
        st = _geraete_stand()
        return any(e.get('stellweg') == name and not st['fehler'].get(n) and 'leistung' in ((e.get('schalten') or {}).get('griffe') or {}) for n, e in st['eintraege'].items())
    except Exception:
        return False


def _pruefe_ersatz():
    """ANLAGE_V17: -> die Fehler der Felder ersatz_eintrag (eine Einzel-Rolle; der Eintrag eine Listen-Rolle am selben Platz oder ein eigener Eintrag) und
    pflicht_mit_platz (eine Rolle; ein Platz des Katalogs) im Katalog."""
    f = []; K = katalog()['eintraege']; PL = _plaetze()
    for k, e in sorted(K.items()):
        if 'ersatz_eintrag' in e:
            n = e['ersatz_eintrag']; x = K.get(n) if isinstance(n, str) else None
            if (e.get('gruppe') != 'rolle' or e.get('liste') or n == k or not isinstance(x, dict)
                    or not (x.get('gruppe') == 'eigen' or (x.get('gruppe') == 'rolle' and x.get('liste') is True and x.get('platz') == e.get('platz')))):
                f.append('%s: ersatz_eintrag %r ist weder eine Listen-Rolle am selben Platz noch ein eigener Eintrag' % (k, n))
        if 'ersatz_weiter' in e:   # ERSATZ_WEITER_V1
            m = K.get(e['ersatz_weiter']) if isinstance(e['ersatz_weiter'], str) else None
            if 'ersatz_eintrag' not in e or not isinstance(m, dict) or m.get('gruppe') != 'eigen':
                f.append('%s: ersatz_weiter %r ist kein eigener Eintrag neben ersatz_eintrag' % (k, e['ersatz_weiter']))
        if 'pflicht_mit_platz' in e and (e.get('gruppe') != 'rolle' or not isinstance(e['pflicht_mit_platz'], str) or e['pflicht_mit_platz'] not in PL):
            f.append('%s: pflicht_mit_platz %r ist kein Platz des Katalogs' % (k, e['pflicht_mit_platz']))
        if 'pflicht_ohne_art' in e and (e.get('gruppe') != 'rolle' or e['pflicht_ohne_art'] != 'wp' or e.get('adapter') != WP_STELLWEG):   # WP_HA_V1 PFLICHT_OHNE_ART_V1
            f.append('%s: pflicht_ohne_art %r -- nur wp an einer Rolle mit adapter %s' % (k, e['pflicht_ohne_art'], WP_STELLWEG))
    return f


FRAGE_MAX = 45   # KURZ_V1: der Feldname im Dialog
HILFE_SCHLUESSEL = ('art', 'beispiel', 'nicht', 'ausweg')   # HILFE_V1 (19.12.2026): die Rollenhilfe fuer Laien {art, beispiel[, nicht][, ausweg]}


def _pruefe_hilfe():
    """HILFE_V1: -> die Fehler der Rollenhilfe im Katalog. hilfe_arten {art: Wort} (nicht leer); jede Rolle traegt hilfe {art, beispiel[, nicht][, ausweg]}
    mit art aus hilfe_arten und nicht leeren Texten; ein Eintrag einer anderen Gruppe traegt keine. Ohne hilfe_arten darf keine Rolle hilfe tragen."""
    f = []; KA = katalog(); A = KA.get('hilfe_arten')
    if 'hilfe_arten' not in KA:   # ein Katalog ohne Rollenhilfe (Test-Kataloge, vor HILFE_V1) bleibt gueltig, solange keine Rolle eine traegt
        return ['%s: hilfe ohne hilfe_arten im Katalog' % k for k, e in sorted(KA['eintraege'].items()) if 'hilfe' in e]
    if not isinstance(A, dict) or not A or any(not isinstance(k, str) or not isinstance(v, str) or not v.strip() for k, v in A.items()):
        return ['hilfe_arten: statt {art: Wort} (nicht leer)']
    for k, e in sorted(KA['eintraege'].items()):
        h = e.get('hilfe')
        if e.get('gruppe') != 'rolle':
            if h is not None:
                f.append('%s: hilfe nur an einer Rolle' % k)
            continue
        if not isinstance(h, dict) or sorted(set(h) - set(HILFE_SCHLUESSEL)) or not isinstance(h.get('art'), str) or h['art'] not in A or 'beispiel' not in h \
                or any(not isinstance(h[x], str) or not h[x].strip().rstrip('.').strip() for x in h if x != 'art'):
            f.append('%s: hilfe statt {art (eine aus hilfe_arten), beispiel[, nicht][, ausweg]} mit Text' % k)
    gesehen = {}
    for k, e in sorted(KA['eintraege'].items()):   # KURZ_V1: frage = der kurze Feldname im Dialog, nur an einer Rolle, hoechstens FRAGE_MAX Zeichen, eindeutig
        if 'frage' not in e:
            continue
        q = e['frage']
        if e.get('gruppe') != 'rolle' or not isinstance(q, str) or not q.strip() or len(q) > FRAGE_MAX:
            f.append('%s: frage statt Text bis %d Zeichen an einer Rolle' % (k, FRAGE_MAX)); continue
        if q.strip().lower() in gesehen:
            f.append('%s: frage %r wie bei %s' % (k, q, gesehen[q.strip().lower()]))
        gesehen[q.strip().lower()] = k
    return f


def hilfe_text(KAT, k):
    """HILFE_V1: -> der Hilfetext einer Rolle fuer die Oberflaeche, eine Zeile: Art, Einheit, Beispiel, was nicht passt, Ausweg -- '' ohne gueltige hilfe.
    Rein (nimmt den Katalog als Wert), wirft nie."""
    try:
        e = (KAT.get('eintraege') or {}).get(k) or {}; h = e.get('hilfe'); A = KAT.get('hilfe_arten') or {}
        if not isinstance(h, dict) or not isinstance(A.get(h.get('art')), str) or not isinstance(h.get('beispiel'), str):
            return ''
        # KURZ_V1 (19.12.2026, Betreiber 22:52 'knackiger, kurz ... ohne dass Fragen aufkommen'): '<Art> in <Einheit>, z. B. <Beispiel>. Nicht: <...>. <Ausweg>'
        t = A[h['art']] + (' in %s' % e['einheit'] if isinstance(e.get('einheit'), str) and e['einheit'] else '') + ', z. B. %s.' % h['beispiel'].rstrip('.')
        if isinstance(h.get('nicht'), str) and h['nicht'].strip():
            t += ' Nicht: %s.' % h['nicht'].rstrip('.')
        if isinstance(h.get('ausweg'), str) and h['ausweg'].strip():
            w_ = h['ausweg'].strip()
            t += ' ' + (w_ if w_[-1] in '.?!' else w_ + '.')
        return t
    except Exception:   # noqa: BLE001
        return ''


# ---------------------------------------------------------------- ANLAGE_V23: Overlay der App, Einstellungen, Ziel optimierung
APP_FASSUNG = 'ANLAGE_APP_V1'   # MERGE_APP_V1: das Overlay der App (BAU2B par. 1)
ANTWORT_MAX = 400   # VERBRAUCH_FRAGE_V1: so lang darf eine Antwort im Overlay sein
ANTWORT_APP = r'(?:frage\.[a-z_]{1,40}|hb\.(?:boiler_wer|solar))'   # VERKNUEPFT_V1: dazu die beiden Fragen zum Weg der Waerme (hausbild.EINZELN)
_APP_SCHLUESSEL = ('fassung', 'stand', 'von', 'dinge_dazu', 'stellwege', 'ziele', 'einstellungen', 'rollen', 'kennwerte', 'normierung', 'antworten')   # VERBRAUCH_FRAGE_V1 (V42): antworten; ROLLEN_NORM_V1 (V35): normierung zu den Rollen des Overlays; V28 ROLLEN_APP_V1: rollen; V34 KENNWERTE_APP_V1: kennwerte
_APP_DING = ('id', 'platz', 'text', 'rollen', 'geraet', 'an')   # ein Ding des Overlays; art ist immer verbraucher (ein Geraet ohne Platz); an: true = haengt sich an das vorhandene Ding (GERAET_AN_V1)
EIN_GRUPPEN = ('W\u00e4rmepumpe', 'Puffer', 'Akku', 'Netz', 'Holz', 'Urlaub', 'Ger\u00e4te', 'Sicherheit', 'Haushalt')   # EINSTELLUNG_V1 (BAU2B par. 2)
_EIN_SCHLUESSEL = ('bereich', 'einheit', 'fortgeschritten', 'gruppe', 'hinweis', 'id', 'leser', 'rolle', 'schritt', 'text', 'vorgabe')
_EIN_OPTIONAL = ('nur_rolle', 'nur_mit', 'nur_alle', 'nur_regler', 'nur_baustein', 'nur_steller', 'nur_wenn', 'nur_von_hand')   # TAG_ZEITEN_V1: nur_von_hand true; EVCC_VORRANG_V1: nur_steller {Stellweg: Steller}; HOLZ_RAUM_WIRKT_V1: nur_wenn {rolle, nicht_ziel, ohne_regler}, siehe _ein_wenn; NUR_WIRKT_V1 (22.12.2026, gemessen an fremden Haeusern): nur_alle [Platz, ...] -- alle davon (der Vorrat im Akku begrenzt nur die Waermepumpe), nur_regler true -- nur, wo Home Assistant den Regler wirklich hat (Urlaub); NUR_ROLLE_V1: Felder, die ein Eintrag tragen darf; NUR_MIT_V1 (20d): nur_mit [Platz, ...] -- die Oberflaeche zeigt den Eintrag nur, wenn der Standort einen davon hat
_EIN_ID = re.compile(r'^[a-z][a-z0-9_]*(\.[a-z0-9_]+)*\Z')
_MD5_8 = re.compile(r'^[0-9a-f]{8}\Z')


def overlay_bytes(overlay):
    """MERGE_APP_V1: die Bytes, als die der Motor das Overlay schreibt (JSON, ASCII, Einzug 1, Zeilenende) -- md5 in app_overlay passt dann zur Datei."""
    return (json.dumps(overlay, ensure_ascii=True, indent=1) + '\n').encode('ascii')


ROLLE_LEER = True   # ROLLE_LEER_V1 (ANLAGE_V40): False = eine Rolle ohne Entity im Overlay ist ein Befund (Rueckweg ohne Neubau)
GERAET_AN = True   # GERAET_AN_V1 (ANLAGE_V39): False = ein Eintrag mit an: true ist ein Befund (Rueckweg ohne Neubau)


def geraet_erweiterbar(d, kat=None):
    """GERAET_AN_V1: -> None oder warum die App an dieses Ding der Basis keine Steuerung haengen darf. Es geht um Geraete: Verbraucher und der Heizstab. Ein Ding, dessen Schaltweg dem
    Katalog gehoert (Waermepumpe, Akku, Heizkurve) oder das schon einen eigenen Stellweg traegt, bleibt der Einrichtung. Rein."""
    if not isinstance(d, dict) or not isinstance(d.get('id'), str) or not _DING_ID.match(d['id']):
        return 'ohne brauchbare id'
    p = d.get('platz'); K = kat if kat is not None else katalog()
    art = ((K.get('plaetze') or {}).get(p) or {}).get('art') if isinstance(p, str) else d.get('art')
    if art != 'verbraucher' and p != 'heizstab':
        return 'kein Geraet (%s)' % (art or 'ohne Art')
    if p in {(x or {}).get('platz') for x in (K.get('stellwege') or {}).values()}:
        return 'sein Platz %s hat einen Schaltweg im Katalog' % p
    if d.get('stellweg') is not None:
        return 'es traegt schon einen eigenen Stellweg'
    if 'geraet' in d and (not isinstance(d['geraet'], dict) or d['geraet'].get('stellweg') is not None):
        return 'sein Schaltweg gehoert der Basis'
    return None


def merge_app(basis, overlay, kat=None):
    """ANLAGE_V23 MERGE_APP_V1 (BAU2B par. 1): (Basis, Overlay der App) -> (merged, befunde). Rein: keine Datei (der Katalog aus kat, sonst katalog()).
    overlay None -> eine tiefe Kopie der Basis und []. Was ein Befund ist, wird nicht uebernommen (der Rest schon); der Motor schreibt nur, wenn
    befunde leer ist und pruefe_mit(merged) keinen Befund hat, den pruefe_mit(basis) nicht hat."""
    import copy, hashlib
    M = copy.deepcopy(basis)
    if overlay is None:
        return M, []
    if not MERGE_APP:
        return M, ['Overlay: abgeschaltet (MERGE_APP = False) -- es gilt die Basis']
    if isinstance(overlay, (bytes, bytearray, str)):
        roh = overlay.encode('utf-8') if isinstance(overlay, str) else bytes(overlay)
        try:
            ov = json.loads(roh.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            return M, ['Overlay: kein JSON -- nicht uebernommen']
    else:
        ov = overlay
        try:
            roh = overlay_bytes(ov)
        except (TypeError, ValueError):
            return M, ['Overlay: kein JSON-Objekt -- nicht uebernommen']
    if not isinstance(ov, dict) or ov.get('fassung') != APP_FASSUNG:
        return M, ['Overlay: fassung %r statt %s -- nicht uebernommen' % (ov.get('fassung') if isinstance(ov, dict) else type(ov).__name__, APP_FASSUNG)]
    if not isinstance(M, dict):
        return M, ['Overlay: die Basis ist kein Objekt -- nicht uebernommen']
    K = kat if kat is not None else katalog()
    B = ['Overlay: unbekannter Schluessel %s (erlaubt: %s)' % (k, ', '.join(_APP_SCHLUESSEL)) for k in sorted(ov, key=str) if k not in _APP_SCHLUESSEL]
    for k in ('stand', 'von'):
        if ov.get(k) is not None and not isinstance(ov[k], str):
            B.append('Overlay: %s -- ein Text' % k)
    # dinge_dazu: hinten an dinge
    dd = ov.get('dinge_dazu', []); neu_ids, an_ids = [], []
    if not isinstance(dd, list):
        B.append('Overlay: dinge_dazu -- eine Liste'); dd = []
    if dd and not isinstance(M.get('dinge'), list):
        B.append('Overlay: die Basis hat keine Liste dinge -- dinge_dazu nicht uebernommen'); dd = []
    ids = {d.get('id') for d in (M.get('dinge') or []) if isinstance(d, dict)} if dd else set()
    for i, d in enumerate(dd):
        n = d.get('id') if isinstance(d, dict) else None
        wo = 'Overlay: dinge_dazu[%d]%s' % (i, (' (%s)' % n) if isinstance(n, str) else '')
        if not isinstance(d, dict) or not isinstance(n, str) or not _DING_ID.match(n):
            B.append('%s -- {id (a-z, 0-9, _), platz null, text, geraet}' % wo); continue
        fremd = sorted(str(k) for k in d if k not in _APP_DING)
        if fremd:
            B.append('%s: unbekannte Schluessel %s -- nicht uebernommen' % (wo, ', '.join(fremd))); continue
        if 'an' in d and (d['an'] is not True or not GERAET_AN):
            B.append('%s: an %r -- nur true (haengt sich an das vorhandene Ding), nicht uebernommen' % (wo, d['an'])); continue
        ziel = next((x for x in M['dinge'] if isinstance(x, dict) and x.get('id') == n), None) if GERAET_AN and n not in neu_ids else None   # GERAET_AN_V1; gibt es das Ding nicht mehr, steht das Geraet allein
        if ziel is not None and not d.get('an'):   # ein Geraet, das frueher allein stand: misst das neue Ding am selben Sensor, ist es dasselbe
            m_ = ((d.get('geraet') or {}).get('leistung') or {}).get('messung') if isinstance(d.get('geraet'), dict) and isinstance((d.get('geraet') or {}).get('leistung'), dict) else None
            ziel = ziel if isinstance(m_, str) and m_ in (ziel.get('rollen') or {}).values() and not geraet_erweiterbar(ziel, K) else None
        if n in ids and ziel is None:
            B.append('%s: die id gibt es schon (Basis oder doppelt) -- nicht uebernommen' % wo); continue
        if ziel is not None and geraet_erweiterbar(ziel, K):
            B.append('%s: an das vorhandene Ding geht es nicht: %s -- nicht uebernommen' % (wo, geraet_erweiterbar(ziel, K))); continue
        if d.get('platz') is not None:
            B.append('%s: platz %r -- ein Geraet der App steht ohne Platz (null), nicht uebernommen' % (wo, d.get('platz'))); continue
        g = d.get('geraet')
        if not isinstance(g, dict):
            B.append('%s: ohne Block geraet -- nicht uebernommen' % wo); continue
        if g.get('stellweg') is not None:
            B.append('%s: geraet.stellweg %r -- ein Geraet der App hat seinen eigenen Stellweg ding_%s (null), nicht uebernommen' % (wo, g.get('stellweg'), n)); continue
        if ziel is not None:   # GERAET_AN_V1: die Messung und der Name bleiben am Ding, dazu kommt nur, wie es geschaltet wird
            ziel['geraet'] = copy.deepcopy(g); neu_ids.append(n); an_ids.append(n)
            continue
        t = d.get('text') if isinstance(d.get('text'), str) and d.get('text') else (g.get('name') if isinstance(g.get('name'), str) and g.get('name') else n)
        M['dinge'].append({'id': n, 'art': 'verbraucher', 'platz': None, 'text': t, 'rollen': copy.deepcopy(d.get('rollen', {})), 'kennwerte': {},
                           'geraet': copy.deepcopy(g)})
        ids.add(n); neu_ids.append(n)
    # stellwege: nur ding_<id> der uebernommenen dinge_dazu, nur Namen, die die Basis nicht hat
    sw = ov.get('stellwege', {})
    if not isinstance(sw, dict):
        B.append('Overlay: stellwege -- {ding_<id>: steller}'); sw = {}
    if sw and M.get('stellwege') is not None and not isinstance(M.get('stellwege'), dict):
        B.append('Overlay: die Basis hat stellwege, aber kein Objekt -- stellwege nicht uebernommen'); sw = {}
    for a in sorted(sw, key=str):
        if a in (M.get('stellwege') or {}) and a not in [DING_VOR + x for x in an_ids]:
            B.append('Overlay: stellwege %s steht schon in der Basis -- nicht uebernommen' % a)
        elif a not in [DING_VOR + x for x in neu_ids]:
            B.append('Overlay: stellwege %s -- nur ding_<id> eines Geraets aus dinge_dazu, nicht uebernommen' % a)
        else:
            M.setdefault('stellwege', {})[a] = copy.deepcopy(sw[a])
    # ziele: je Schluessel, nur Werte des Katalogs
    zl = ov.get('ziele', {}); KZ = K.get('ziele') if isinstance(K.get('ziele'), dict) else {}
    if not isinstance(zl, dict):
        B.append('Overlay: ziele -- {name: wert}'); zl = {}
    if zl and M.get('ziele') is not None and not isinstance(M.get('ziele'), dict):
        B.append('Overlay: die Basis hat ziele, aber kein Objekt -- ziele nicht uebernommen'); zl = {}
    for z in sorted(zl, key=str):
        if not isinstance(KZ.get(z), dict):
            B.append('Overlay: Ziel %s nicht im Katalog -- nicht uebernommen' % z)
        elif isinstance(zl[z], (dict, list)) or zl[z] not in (KZ[z].get('werte') or []):
            B.append('Overlay: Ziel %s = %r ist kein Wert des Katalogs -- nicht uebernommen' % (z, zl[z]))
        else:
            M.setdefault('ziele', {})[z] = zl[z]
    # rollen: ROLLEN_APP_V1 (V28, Betreiber 20.12.: nach der Einrichtung einzeln aendern) -- je Rolle des Katalogs die Entity (Liste bei liste) am Ding ihres
    # Platzes in der Basis; nie ein neuer Platz, nie ein Geraet der App (die haben ihren Block geraet)
    if ROLLEN_APP:
        ro = ov.get('rollen', {}); KR = K.get('eintraege') if isinstance(K.get('eintraege'), dict) else {}
        if not isinstance(ro, dict):
            B.append('Overlay: rollen -- {rolle: entity}'); ro = {}
        # ROLLEN_NORM_V1 (V35, 21.12.2026): misst die gewaehlte Entity anders (kW, Wh, Hz) oder sind es mehrere, steht ihre Form hier -- rollen nennt die Quelle.
        # Ohne Form gilt die Entity selbst; eine Normierung der Basis fuer diese Rolle faellt dann weg (sie galt der alten Entity), ein Umkehren bleibt
        nf = ov.get('normierung', {})
        if not isinstance(nf, dict):
            B.append('Overlay: normierung -- {rolle: form}'); nf = {}
        for k in sorted(set(nf) - set(ro), key=str):
            B.append('Overlay: normierung %s ohne Eintrag in rollen -- nicht uebernommen' % k)
        for k in sorted(ro, key=str):
            e = KR.get(k) if isinstance(KR.get(k), dict) else {}
            v = ro[k]
            ziel_ = [d for d in (M.get('dinge') or []) if isinstance(d, dict) and e.get('platz') and d.get('platz') == e.get('platz')]
            if e.get('gruppe') != 'rolle' or not e.get('platz') or not e.get('feld'):
                B.append('Overlay: Rolle %s nicht im Katalog -- nicht uebernommen' % k)
            elif len(ziel_) != 1:
                B.append('Overlay: Rolle %s -- ihr Platz %s steht %s in der Basis, nicht uebernommen' % (k, e.get('platz'), 'nicht' if not ziel_ else 'mehrfach'))
            elif v is None and ROLLE_LEER:   # ROLLE_LEER_V1: an diesem Standort liest hier niemand mehr; ob die Rolle fehlen darf, sagt pruefe()
                if k in nf:
                    B.append('Overlay: normierung %s -- die Rolle ist leer, nicht uebernommen' % k); continue
                if isinstance(ziel_[0].get('rollen'), dict):
                    ziel_[0]['rollen'].pop(e['feld'], None)
                for x_, y_ in (('normierung', dict), ('umkehren', list)):
                    if isinstance(M.get(x_), y_) and k in M[x_]:
                        M[x_] = {a: b for a, b in M[x_].items() if a != k} if y_ is dict else [a for a in M[x_] if a != k]
                        if not M[x_]:
                            M.pop(x_)
            elif not ((isinstance(v, list) and v and len(set(v)) == len(v) and all(isinstance(x, str) and len(x) <= 255 and _EID.fullmatch(x) for x in v)) if e.get('liste')
                      else (isinstance(v, str) and len(v) <= 255 and _EID.fullmatch(v))):
                B.append('Overlay: Rolle %s = %r -- %s, nicht uebernommen' % (k, v, 'eine Liste von Entities' if e.get('liste') else 'eine Entity'))
            else:
                NM = M.get('normierung') if isinstance(M.get('normierung'), dict) else {}
                U = M.get('umkehren') if isinstance(M.get('umkehren'), list) else []
                um = k in U or bool(isinstance(NM.get(k), dict) and NM[k].get('umkehren') is True)
                if k in nf:   # ROLLEN_NORM_V1
                    form = copy.deepcopy(nf[k])
                    if um and isinstance(form, dict) and 'quelle' in form and 'umkehren' not in form:   # RICHTUNG_V1: sagt die Form es selbst, gilt das -- Bezug minus Einspeisung und eine Summe haben ihr Vorzeichen schon
                        form['umkehren'] = True
                    fe = ['basis/norm.py fehlt'] if _norm is None or not NORM else _norm.pruefe_form(k, form, e)
                    if fe or (v != _norm.quellen(form) if e.get('liste') else v not in _norm.quellen(form)):   # LISTE_NORM_V1: eine Liste nennt alle ihre Quellen
                        B.append('Overlay: normierung %s -- %s, nicht uebernommen' % (k, fe[0] if fe else 'nennt die Entity der Rolle nicht')); continue
                    NM = dict(NM, **{k: form}); v = _norm.rolle_wert(k, e); um = False
                else:
                    NM = {x: y for x, y in NM.items() if x != k}
                if NM or 'normierung' in M:
                    M['normierung'] = NM
                    if not NM:
                        M.pop('normierung')
                if um != (k in U):
                    M['umkehren'] = sorted(set(U) | {k}) if um else [x for x in U if x != k]
                    if not M['umkehren']:
                        M.pop('umkehren')
                if not isinstance(ziel_[0].get('rollen'), dict):
                    ziel_[0]['rollen'] = {}
                ziel_[0]['rollen'][e['feld']] = list(v) if e.get('liste') else v
    elif 'rollen' in ov:
        B.append('Overlay: rollen abgeschaltet (ROLLEN_APP = False) -- es gilt die Basis')
    # kennwerte: KENNWERTE_APP_V1 (V34) -- je Platz der Basis (genau ein Ding) Kennwerte des Katalogs mit Bereich, Zahl im Bereich (nie gekappt)
    if KENNWERTE_APP:
        kw = ov.get('kennwerte', {}); PLK = K.get('plaetze') if isinstance(K.get('plaetze'), dict) else {}
        if not isinstance(kw, dict):
            B.append('Overlay: kennwerte -- {platz: {kennwert: Zahl}}'); kw = {}
        for p in sorted(kw, key=str):
            ziel_ = [d for d in (M.get('dinge') or []) if isinstance(d, dict) and d.get('platz') == p]
            kk = (PLK.get(p) or {}).get('kennwerte') if isinstance((PLK.get(p) or {}).get('kennwerte'), dict) else {}
            if not isinstance(kw[p], dict) or not kw[p]:
                B.append('Overlay: kennwerte %s -- {kennwert: Zahl}, nicht uebernommen' % p); continue
            if len(ziel_) != 1:
                B.append('Overlay: kennwerte %s -- der Platz steht %s in der Basis, nicht uebernommen' % (p, 'nicht' if not ziel_ else 'mehrfach')); continue
            for n in sorted(kw[p], key=str):
                e = kk.get(n) if isinstance(kk.get(n), dict) else {}
                b_ = e.get('bereich') if isinstance(e.get('bereich'), list) and len(e.get('bereich')) == 2 else None
                v = kw[p][n]
                if VERKNUEPFT and _hausbild is not None and n == 'speicher' and e.get('wort') is True and isinstance(v, str):   # VERKNUEPFT_V1: Plaetze mit Komma, '' = ohne Kennwert
                    J_ = {}
                    for d in M.get('dinge') or []:
                        if isinstance(d, dict) and isinstance(d.get('platz'), str):
                            J_.setdefault(d['platz'], []).append(d.get('id'))
                    fe = _hausbild.weg_geht(p, v, {x for x, y in J_.items() if len(y) == 1 and isinstance(y[0], str)})
                    if fe:
                        B.append('Overlay: Kennwert %s.speicher = %r -- %s, nicht uebernommen' % (p, v[:60], fe))
                    elif v:
                        if not isinstance(ziel_[0].get('kennwerte'), dict):
                            ziel_[0]['kennwerte'] = {}
                        ziel_[0]['kennwerte']['speicher'] = ','.join(J_[x][0] for x in v.split(','))
                    elif isinstance(ziel_[0].get('kennwerte'), dict):
                        ziel_[0]['kennwerte'].pop('speicher', None)
                    continue
                if p == 'pv' and e.get('wort') is True and isinstance(n, str) and (re.match(r'(dach|wr)\d+_name\Z', n) and isinstance(v, str) and len(v) <= 40 or re.match(r'(dach|wr)\d+_mess\Z', n) and isinstance(v, str) and len(v) <= 255):   # DACH_NAME_V1, PV_WR_V1, PV_SCHNEE_V1; '' = keiner
                    if not isinstance(ziel_[0].get('kennwerte'), dict):
                        ziel_[0]['kennwerte'] = {}
                    ziel_[0]['kennwerte'][n] = v
                    if not v.strip():
                        del ziel_[0]['kennwerte'][n]
                    continue
                if e.get('zeiten') is True:   # RUHE_V1: eine leere Liste nimmt die Zeiten der Basis weg
                    fe = _kennwert_fehler(n, v, kk)
                    if fe:
                        B.append('Overlay: %s am Platz %s, nicht uebernommen' % (fe, p))
                    else:
                        if not isinstance(ziel_[0].get('kennwerte'), dict):
                            ziel_[0]['kennwerte'] = {}
                        ziel_[0]['kennwerte'][n] = [list(z) for z in v]
                        if not v:
                            del ziel_[0]['kennwerte'][n]
                    continue
                if b_ is None or e.get('wort'):
                    B.append('Overlay: Kennwert %s.%s nicht als Zahl mit Bereich im Katalog -- nicht uebernommen' % (p, n))
                elif isinstance(v, bool) or not isinstance(v, (int, float)) or not (b_[0] <= v <= b_[1]) or not math.isfinite(float(v)):   # Bereich vor float (Zweitpruefer: 10**400 wirft OverflowError)
                    B.append('Overlay: Kennwert %s.%s = %r -- keine Zahl von %s bis %s, nicht uebernommen' % (p, n, v, b_[0], b_[1]))
                elif n in ('min_lauf_min', 'min_pause_min') and v % 15:   # der Verteiler verlangt ein Vielfaches von 15 (das sagt der Katalog-Bereich nicht)
                    B.append('Overlay: Kennwert %s.%s = %r -- nur ein Vielfaches von 15, nicht uebernommen' % (p, n, v))
                else:
                    if not isinstance(ziel_[0].get('kennwerte'), dict):
                        ziel_[0]['kennwerte'] = {}
                    ziel_[0]['kennwerte'][n] = v
                    for k_, f_ in list((M.get('normierung') if isinstance(M.get('normierung'), dict) else {}).items()):   # PREIS_ZEITEN_V1: ein fester Preis mit Zeitfenstern steht auch in der Form -- ein Preis, eine Zahl
                        e_ = (K.get('eintraege') or {}).get(k_) or {}
                        if isinstance(f_, dict) and f_.get('fest_ct') is not None and e_.get('platz') == p and e_.get('ersatz_kennwert') == n:
                            M['normierung'][k_] = dict(f_, fest_ct=v)
    elif 'kennwerte' in ov:
        B.append('Overlay: kennwerte abgeschaltet (KENNWERTE_APP = False) -- es gilt die Basis')
    # antworten: VERBRAUCH_FRAGE_V1 (V42) -- was der Mensch unter Konfigurieren zu einem Kennwert gesagt hat (nur frage.*, kein Rechenweg liest es)
    if 'antworten' in ov:
        aw = ov['antworten']
        if not isinstance(aw, dict) or not all(isinstance(k, str) and re.fullmatch(ANTWORT_APP, k) and isinstance(w, str) and len(w) <= ANTWORT_MAX for k, w in aw.items()):
            B.append('Overlay: antworten -- {frage.<name> oder hb.boiler_wer, hb.solar: Text bis %d Zeichen}, nicht uebernommen' % ANTWORT_MAX)
        elif aw:
            M['antworten'] = dict(M['antworten'] if isinstance(M.get('antworten'), dict) else {}, **aw)
    # einstellungen: nur ids des Katalogs, Zahl im Bereich
    if 'einstellungen' in ov:
        E = ov['einstellungen']; KE = _ein_katalog(K)
        if not isinstance(E, dict):
            B.append('Overlay: einstellungen -- {id: Zahl}'); E = {}
        M['einstellungen'] = {}
        for i in sorted(E, key=str):
            if i not in KE:
                B.append('Overlay: Einstellung %s nicht im Katalog -- nicht uebernommen' % i)
            elif _einstellung_fehler(KE[i], K):
                B.append('Overlay: Einstellung %s -- der Katalog-Eintrag ist kaputt, nicht uebernommen' % i)
            elif not _im_bereich(E[i], KE[i]):
                B.append('Overlay: Einstellung %s = %r -- keine Zahl im Bereich %s, nicht uebernommen' % (i, E[i], KE[i].get('bereich')))
            else:
                M['einstellungen'][i] = E[i]
    M['app_overlay'] = {'stand': ov.get('stand') if isinstance(ov.get('stand'), str) else None, 'md5': hashlib.md5(roh).hexdigest()[:8]}
    return M, B


def pruefe_mit(standort_, kat=None):
    """MERGE_APP_V1: pruefe() an einem Standort im Speicher (ohne Datei) -- mit dem Katalog kat oder dem dieses Ordners. Der Zwischenspeicher dieses
    Moduls ist danach wie vorher."""
    import copy
    pa, pk = os.path.join(ordner(), 'anlage.json'), os.path.join(ordner(), 'katalog.json')
    K = copy.deepcopy(kat) if kat is not None else katalog()
    alt = dict(_C)
    try:
        _C.clear(); _C[pa] = copy.deepcopy(standort_); _C[pk] = K
        return pruefe()
    finally:
        _C.clear(); _C.update(alt)


def steller_mit(standort_, kat=None):
    """ANLAGE_V25 STELLER_MIT_V1 (Paket 20a, Uebernehmen in der App): -> {stellweg: steller oder None} fuer jeden Stellweg des Katalogs und jeden
    Stellweg je Ding dieses Standorts im Speicher (wie pruefe_mit: ohne Datei, Zwischenspeicher danach wie vorher). None = unlesbar (den Grund
    nennt pruefe_mit). Die Grundlage, aus der das Uebernehmen nicht_scharf baut (einrichtung.py liest dieselben Werte ueber stellweg())."""
    import copy
    pa, pk = os.path.join(ordner(), 'anlage.json'), os.path.join(ordner(), 'katalog.json')
    K = copy.deepcopy(kat) if kat is not None else katalog()
    alt = dict(_C)
    try:
        _C.clear(); _C[pa] = copy.deepcopy(standort_); _C[pk] = K
        try:
            namen = list(stellwege()) + list(stellwege_dinge())
        except (KeyError, ValueError):
            namen = list(stellwege())
        out = {}
        for n in namen:
            try:
                out[n] = stellweg(n)['steller']
            except (KeyError, ValueError):
                out[n] = None
        return out
    finally:
        _C.clear(); _C.update(alt)


def _ein_katalog(kat=None):
    """EINSTELLUNG_V1: {id: Eintrag} der Katalog-Liste einstellungen (der erste je id; {} ohne Abschnitt)."""
    L = (kat if kat is not None else katalog()).get('einstellungen')
    r = {}
    for e in (L if isinstance(L, list) else []):
        if isinstance(e, dict) and isinstance(e.get('id'), str) and e['id'] not in r:
            r[e['id']] = e
    return r


def _im_bereich(w, e):
    b = e.get('bereich') if isinstance(e, dict) else None
    return _zahl20(w) and isinstance(b, list) and len(b) == 2 and all(_zahl20(x) for x in b) and b[0] <= w <= b[1]


def _ein_wenn(w, K):
    """HOLZ_RAUM_WIRKT_V1: nur_wenn einer Einstellung -- die Oberflaeche zeigt sie nur mit dieser Rolle, nicht bei diesem Zielwert und nicht neben diesem Regler; rolle als Liste: eine davon genuegt. Rein."""
    d = lambda x: x if isinstance(x, dict) else {}
    if not isinstance(w, dict) or not w or set(w) - {'rolle', 'nicht_ziel', 'ohne_regler'}:
        return False
    E, Z, z = d(K.get('eintraege')), d(K.get('ziele')), w.get('nicht_ziel', {})
    r = w.get('rolle'); r = r if isinstance(r, list) and len(set(map(str, r))) == len(r) else [r]
    return (('rolle' not in w or (bool(r) and all(isinstance(x, str) and x in E for x in r))) and ('ohne_regler' not in w or (isinstance(w['ohne_regler'], str) and 'eid' in d(E.get(w['ohne_regler']))))
            and isinstance(z, dict) and (bool(z) or 'nicht_ziel' not in w) and all(isinstance(x, str) and x in (d(Z.get(k)).get('werte') or ()) for k, x in z.items()))


def _einstellung_fehler(e, K=None):
    """EINSTELLUNG_V1: die Befunde eines Eintrags der Katalog-Liste einstellungen (Form BAU2B par. 2)."""
    K = K if K is not None else katalog()
    if not isinstance(e, dict):
        return ['Einstellung %s statt {id, gruppe, text, hinweis, einheit, bereich, schritt, vorgabe, rolle, fortgeschritten, leser}' % type(e).__name__]
    i = e.get('id'); wo = 'Einstellung %s' % (i if isinstance(i, str) else repr(i)); f = []
    if sorted(str(k) for k in e if k not in _EIN_OPTIONAL) != list(_EIN_SCHLUESSEL):   # NUR_ROLLE_V1: dazu darf nur_rolle stehen
        f.append('%s: Schluessel %s statt %s' % (wo, ', '.join(sorted(str(k) for k in e)), ', '.join(_EIN_SCHLUESSEL)))
    for nk in ('nur_mit', 'nur_alle'):   # NUR_MIT_V1 (20d), NUR_WIRKT_V1
        if nk in e:
            nm = e[nk]; KP = K.get('plaetze') if isinstance(K.get('plaetze'), dict) else {}
            if not isinstance(nm, list) or not nm or any(not isinstance(x, str) or x not in KP for x in nm) or len(set(nm)) != len(nm):
                f.append('%s: %s -- eine Liste verschiedener Plaetze des Katalogs' % (wo, nk))
    if 'nur_baustein' in e and (not isinstance(e['nur_baustein'], str) or e['nur_baustein'] not in (K.get('bausteine') or {})):   # ANSCHLUSS_V1: die Oberflaeche zeigt sie nur, wo dieser Baustein an ist
        f.append('%s: nur_baustein -- ein Baustein des Katalogs' % wo)
    if 'nur_steller' in e:   # EVCC_VORRANG_V1: die Oberflaeche zeigt sie nur, wo dieser Steller diesen Stellweg stellt
        ns_, KS_ = e['nur_steller'], K.get('stellwege') if isinstance(K.get('stellwege'), dict) else {}
        if not isinstance(ns_, dict) or not ns_ or any(a not in KS_ or not isinstance(s, str) or s not in (KS_[a].get('steller') or []) for a, s in ns_.items()):
            f.append('%s: nur_steller -- {Stellweg: Steller} aus dem Katalog' % wo)
    if 'nur_wenn' in e and not _ein_wenn(e['nur_wenn'], K):
        f.append('%s: nur_wenn -- {rolle: Rolle, nicht_ziel: {Ziel: Wert}, ohne_regler: Rolle mit eid}, mindestens eines, alles aus dem Katalog' % wo)
    if 'nur_von_hand' in e and e['nur_von_hand'] is not True:   # TAG_ZEITEN_V1: die Oberflaeche zeigt sie nur, wo ein Mensch Geraete nach dem Rat der App startet
        f.append('%s: nur_von_hand -- true' % wo)
    if 'nur_regler' in e and (e['nur_regler'] is not True or e.get('rolle') is None):   # NUR_WIRKT_V1
        f.append('%s: nur_regler -- true, und nur mit einer Rolle' % wo)
    if 'nur_rolle' in e:   # NUR_ROLLE_V1
        if not isinstance(e['nur_rolle'], bool):
            f.append('%s: nur_rolle -- true oder false' % wo)
        elif e['nur_rolle'] and e.get('rolle') is None:
            f.append('%s: nur_rolle ohne Rolle -- wer liest sie dann?' % wo)
    if not isinstance(i, str) or not _EIN_ID.match(i) or len(i) > 64:
        f.append('%s: id -- a-z, 0-9, _ mit Punkten, hoechstens 64 Zeichen' % wo)
    if e.get('gruppe') not in EIN_GRUPPEN:
        f.append('%s: gruppe %r -- eine von %s' % (wo, e.get('gruppe'), ', '.join(EIN_GRUPPEN)))
    for k in ('text', 'hinweis'):
        if not isinstance(e.get(k), str) or not e[k].strip():
            f.append('%s: %s -- ein Text in Klartext' % (wo, k))
    if not isinstance(e.get('einheit'), str):
        f.append('%s: einheit -- ein Text (leer ohne Einheit)' % wo)
    b = e.get('bereich')
    if not (isinstance(b, list) and len(b) == 2 and all(_zahl20(x) for x in b) and b[0] < b[1]):
        f.append('%s: bereich %r -- [lo, hi] mit lo < hi' % (wo, b))
    elif not _im_bereich(e.get('vorgabe'), e):
        f.append('%s: vorgabe %r -- eine Zahl im Bereich %s' % (wo, e.get('vorgabe'), b))
    if not _zahl20(e.get('schritt')) or e['schritt'] <= 0:
        f.append('%s: schritt %r -- eine Zahl ueber 0' % (wo, e.get('schritt')))
    r = e.get('rolle')
    if r is not None:
        KE = K.get('eintraege') if isinstance(K.get('eintraege'), dict) else {}
        if not isinstance(r, str) or not isinstance(KE.get(r), dict):
            f.append('%s: rolle %r -- ein Schluessel des Katalogs oder null' % (wo, r))
        elif KE[r].get('liste'):
            f.append('%s: rolle %s ist eine Listen-Rolle' % (wo, r))
    if not isinstance(e.get('fortgeschritten'), bool):
        f.append('%s: fortgeschritten -- true oder false' % wo)
    L = e.get('leser')
    if not isinstance(L, list) or not L or any(not isinstance(x, str) or not x.strip() for x in L) or len(set(x for x in L if isinstance(x, str))) != len(L):
        f.append('%s: leser -- eine Liste verschiedener Dateien (wer die Einstellung liest)' % wo)
    return f


def _ein(id_):
    """-> der Katalog-Eintrag; KeyError unbekannt, ValueError kaputt."""
    e = _ein_katalog().get(id_)
    if e is None:
        raise KeyError('anlage: unbekannte Einstellung %r (nicht im Katalog)' % (id_,))
    f = _einstellung_fehler(e)
    if f:
        raise ValueError('anlage: ' + f[0])
    return e


def einstellung_entity(id_):
    """EINSTELLUNG_V1: -> die Entity der Rolle der Einstellung an diesem Standort oder None (keine Rolle, nicht zugeordnet). KeyError bei unbekannter id."""
    e = _ein(id_)
    if e.get('rolle') is None:
        return None
    try:
        return ent(e['rolle'])
    except RolleFehlt:
        return None


def _als_zahl(z):
    if isinstance(z, dict):
        z = z.get('state')
    if isinstance(z, bool) or z is None:
        return None
    try:
        w = float(z)
    except (TypeError, ValueError):
        return None
    return w if math.isfinite(w) else None


def einstellung(id_, lesen=None):
    """ANLAGE_V23 EINSTELLUNG_V1 (BAU2B E6): -> (wert, quelle) mit quelle app | rolle | vorgabe. app: anlage.json einstellungen (Zahl im Bereich;
    nur mit EINSTELLUNG); rolle: lesen(entity) -> Zustand (Text, Zahl oder Objekt mit state) als Zahl im Bereich (float); unlesbar, ausser Bereich
    oder ohne lesen -> die naechste Quelle; vorgabe: der Katalog. KeyError bei unbekannter id (wie ent())."""
    e = _ein(id_)
    if EINSTELLUNG:
        S = standort().get('einstellungen')
        w = S.get(id_) if isinstance(S, dict) else None
        if _im_bereich(w, e):
            return w, 'app'
    if lesen is not None and e.get('rolle') is not None:
        x = einstellung_entity(id_)
        if x is not None:
            try:
                w = _als_zahl(lesen(x))
            except Exception:   # die Lesestelle des Aufrufers scheitert: die Rolle ist unlesbar
                w = None
            if w is not None and _im_bereich(w, e):
                return w, 'rolle'
    return e['vorgabe'], 'vorgabe'


def einstellungen(lesen=None):
    """EINSTELLUNG_V1: -> [{...Katalogfelder, wert, quelle, entity}] in der Folge des Katalogs ([] ohne Abschnitt). ValueError bei einem kaputten Eintrag."""
    r = []
    for i, e in _ein_katalog().items():
        w, q = einstellung(i, lesen)
        r.append(dict(json.loads(json.dumps(e)), wert=w, quelle=q, entity=einstellung_entity(i)))
    return r


def _pruefe_v23():
    """ANLAGE_V23: Katalog einstellungen und ziele (werte_hinweis), Standort einstellungen und app_overlay, abgeschaltete Schalter."""
    f = []; K = katalog()
    L = K.get('einstellungen')
    if L is not None:
        if not isinstance(L, list):
            f.append('Katalog einstellungen: %s statt einer Liste' % type(L).__name__)
        else:
            gesehen = set()
            for e in L:
                f += ['Katalog ' + x for x in _einstellung_fehler(e, K)]
                if isinstance(e, dict) and isinstance(e.get('id'), str):
                    if e['id'] in gesehen:
                        f.append('Katalog Einstellung %s: id doppelt' % e['id'])
                    gesehen.add(e['id'])
    for z, d in sorted((K.get('ziele') or {}).items()):
        if not isinstance(d, dict):
            continue
        W = d.get('werte') or []
        for fe in ('werte_anzeige', 'werte_hinweis'):
            if fe in d or z == OPTIMIERUNG_ZIEL:
                x = d.get(fe)
                if not isinstance(x, dict) or sorted(x) != sorted(str(w) for w in W) or any(not isinstance(v, str) or not v.strip() for v in x.values()):
                    f.append('Ziel %s: %s -- je Wert ein Text in Klartext' % (z, fe))
    S = standort()
    if 'einstellungen' in S:
        E = S['einstellungen']; KE = _ein_katalog(K)
        if not isinstance(E, dict):
            f.append('einstellungen: %s statt {id: Zahl}' % type(E).__name__)
        else:
            for i in sorted(E, key=str):
                if i not in KE:
                    f.append('Einstellung %s: nicht im Katalog' % i)
                elif not _im_bereich(E[i], KE[i]):
                    f.append('Einstellung %s: %r keine Zahl im Bereich %s' % (i, E[i], KE[i].get('bereich')))
            if E and not EINSTELLUNG:
                f.append('einstellungen: die Werte der App gelten nicht (abgeschaltet: EINSTELLUNG = False)')
    if 'app_overlay' in S:
        o = S['app_overlay']
        if not isinstance(o, dict) or sorted(o) != ['md5', 'stand'] or not (o['stand'] is None or isinstance(o['stand'], str)) or not isinstance(o['md5'], str) or not _MD5_8.match(o['md5']):
            f.append('app_overlay: %r statt {stand, md5: 8 Hex}' % (o,))
    if not OPTIMIERUNG and isinstance(S.get('ziele'), dict) and S['ziele'].get(OPTIMIERUNG_ZIEL, OPTIMIERUNG_VORGABE) != OPTIMIERUNG_VORGABE:
        f.append('Ziel %s: %r gilt nicht (abgeschaltet: OPTIMIERUNG = False) -- es gilt %s' % (OPTIMIERUNG_ZIEL, S['ziele'][OPTIMIERUNG_ZIEL], OPTIMIERUNG_VORGABE))
    return f


def pruefe():
    """-> Liste der Fehler (leer = gut): Zuordnung zu unbekannten Schluesseln, Pflicht-Rolle fehlt, Form oder Domain falsch, Doppel;
    ANLAGE_V2: Bausteine -- unbekannt, nicht erklaert, nicht true/false, an ohne ihre Rollen, aus mit zugeordneten Rollen.
    ANLAGE_V7: vorn die Fehler in dinge (_pruefe_dinge); Pflicht je Ding (_pflicht_hier)."""
    f = _pruefe_dinge()
    if _entwurf(_lade('anlage.json')):   # ANLAGE_V8: ein Entwurf ist nur dieser Fehler (standort() wirft ihn, jede weitere Pruefung fragte ins Leere)
        return f if ENTWURF_TEXT in f else f + [ENTWURF_TEXT]
    f += _pruefe_umkehren()
    f += _pruefe_normierung()   # NORM_V1
    f += ['anlage.json: unbekannter Schluessel %s (erlaubt: %s)' % (k_, ', '.join(_STANDORT_SCHLUESSEL)) for k_ in sorted(_lade('anlage.json')) if k_ not in _STANDORT_SCHLUESSEL] if isinstance(_lade('anlage.json'), dict) else []   # ANLAGE_V8: ein vertippter Schluessel (Umkehren) gilt nie still
    try:   # ANLAGE_V13
        ohne_vorlage()
    except ValueError as x_ov:
        f.append(str(x_ov).replace('anlage: ', '', 1))
    f += _pruefe_stellwege()   # ANLAGE_V14
    f += _pruefe_nicht_scharf()   # ANLAGE_V19
    f += _pruefe_stellweg_dinge()   # ANLAGE_V20
    f += _pruefe_kennwerte()   # ANLAGE_V15
    f += _pruefe_ersatz()   # ANLAGE_V17
    f += _pruefe_fehlt()   # FEHLT_HIER_V1
    f += _pruefe_gezeigt()   # HAUSBILD_V1
    f += _pruefe_hilfe()   # HILFE_V1
    KB = katalog().get('bausteine') or {}; SB = standort().get('bausteine') or {}; Z0 = standort().get('zuordnung') or {}
    for b in SB:
        if b not in KB:
            f.append('Baustein %s: nicht im Katalog' % b)
        elif not isinstance(SB[b], bool):   # 1 und 0 sind keine Erklaerung (1 == True in Python, hat() fragt 'is True')
            f.append('Baustein %s: %r statt true/false' % (b, SB[b]))
    for b in sorted(KB):
        if b not in SB:   # jeder Baustein des Katalogs ausdruecklich erklaert (eine alte anlage.json ohne bausteine faellt auf)
            f.append('Baustein %s: im Standort nicht erklaert (true/false)' % b)
        if b in SB and not isinstance(SB[b], bool):
            continue
        an = hat(b); rz = [r for r in KB[b].get('rollen') or [] if Z0.get(r) is not None]
        offen = [r for r in KB[b].get('rollen') or [] if r not in rz and not fehlt_hier(r) and (not rz or ((katalog()['eintraege'].get(r) or {}).get('baustein_ohne') is not True and _pflicht_hier(katalog()['eintraege'].get(r) or {}) and _pflicht_platz_da(katalog()['eintraege'].get(r) or {})))]   # AUTO_OHNE_AKKU_V1: die Werte des Hausakkus an der Wallbox nur mit einem Hausakku   # ANLAGE_V7: je Ding (ohne Ding am Platz der Rolle fehlt sie nicht)
        if an and offen:
            f.append('Baustein %s an: Rolle %s nicht zugeordnet' % (b, ', '.join(offen)))
        if not an and rz and isinstance(katalog().get('adapter'), dict):   # ANLAGE_V10: mit Stellwegen nur deren Rollen
            rz = [r for r in rz if (katalog()['eintraege'].get(r) or {}).get('adapter') is not None]
        if not an and rz:
            f.append('Baustein %s aus: Rolle %s trotzdem zugeordnet' % (b, ', '.join(rz)))
    AD_ = katalog().get('adapter') if isinstance(katalog().get('adapter'), dict) else {}   # ANLAGE_V12: ein Stellweg ohne Rolle (hausakku) kennt nur seinen Platz
    for a_, x_ in sorted(AD_.items()):
        b_ = x_.get('baustein') if isinstance(x_, dict) else None
        if b_ in KB and not (KB[b_] or {}).get('rollen') and SB.get(b_) is True and x_.get('platz') in _plaetze():
            try:
                leer = not hat_platz(x_['platz'])
            except ValueError:   # fehlerhafte dinge: steht schon vorn (_pruefe_dinge)
                leer = False
            if leer:
                f.append('Baustein %s an: kein Ding am Platz %s (Stellweg %s)' % (b_, x_['platz'], a_))
    K = katalog()['eintraege']; Z = standort().get('zuordnung') or {}
    for k in Z:
        if k not in K:
            f.append('Zuordnung %s: nicht im Katalog' % k)
        elif K[k].get('gruppe') in _FEST:   # ANLAGE_V3
            f.append('Zuordnung %s: %s mit festem Namen %s -- die Zuordnung %r gilt nicht' % (k, K[k]['gruppe'], K[k].get('eid'), Z[k]))
    gesehen = {}
    for k, e in sorted(K.items()):
        if e.get('gruppe') not in ('rolle', 'eigen', 'ableitung'):
            f.append('%s: Gruppe %r' % (k, e.get('gruppe')))
        if 'liste' in e and not isinstance(e['liste'], bool):   # ANLAGE_V4
            f.append('%s: liste %r statt true/false' % (k, e['liste']))
        if e.get('liste') and e.get('gruppe') != 'rolle':
            f.append('%s: liste nur fuer die Gruppe rolle' % k)
        if 'baustein_ohne' in e and not (isinstance(e['baustein_ohne'], bool) and e.get('pflicht') is False and any(k in ((katalog().get('bausteine') or {}).get(b_) or {}).get('rollen', []) for b_ in katalog().get('bausteine') or {})):   # BAUSTEIN_OHNE_V1 (ANLAGE_V38)
            f.append('%s: baustein_ohne %r -- true/false an einer Rolle eines Bausteins mit pflicht false' % (k, e['baustein_ohne']))
        if 'ohne_wert' in e and not isinstance(e['ohne_wert'], bool):
            f.append('%s: ohne_wert %r statt true/false' % (k, e['ohne_wert']))
        if 'entfaellt' in e and not (isinstance(e['entfaellt'], str) and e['entfaellt'].strip()):
            f.append('%s: entfaellt ohne Grund' % k)
        if e.get('bereich') is not None:
            b = e['bereich']
            if not (isinstance(b, list) and len(b) == 2 and all(x is None or (isinstance(x, (int, float)) and not isinstance(x, bool)) for x in b)
                    and (None in b or b[0] <= b[1])):
                f.append('%s: bereich %r statt [min, max]' % (k, b))
            elif e.get('einheit') is None:
                f.append('%s: bereich ohne einheit (ohne Einheit wird keine Zahl gelesen)' % k)
        w = _wirksam(k, e, Z)
        if w is None:
            if e.get('gruppe') != 'rolle' or (e.get('pflicht', True) and _pflicht_hier(e) and _pflicht_platz_da(e)):   # ANLAGE_V17: pflicht_mit_platz
                if fehlt_hier(k):   # FEHLT_HIER_V1: der Mensch hat gesagt, dass es sie hier nicht gibt, und der Plan rechnet ohne sie
                    pass
                elif 'ersatz_eintrag' in e:   # ANLAGE_V17: Pflicht nur ohne Ersatz-Eintrag (pv.prognose_heute_kwh: die Liste je Dach; pv.prognose_rest_kwh: die Stundenprognose)
                    if not _ersatz_eintrag_da(e, Z):
                        f.append('%s: keine Zuordnung und kein Ersatz %s' % (k, e['ersatz_eintrag']))
                elif 'ersatz_kennwert' not in e:
                    f.append('%s: keine Zuordnung' % k)
                elif not _ersatz_da(e):   # ANLAGE_V15: eine Rolle mit Ersatz-Kennwert (preis.tibber -> fester Tarif bezug_ct_kwh) fehlt nur, wenn auch er fehlt
                    f.append('%s: keine Zuordnung und kein Kennwert %s am Platz %s -- weder dynamischer Preis noch fester Tarif' % (k, e['ersatz_kennwert'], e.get('platz')))
            continue
        if e.get('liste'):   # ANLAGE_V4: je Element dieselben Pruefungen
            if not isinstance(w, list):
                f.append('%s: %r ist keine Liste (Listen-Rolle)' % (k, w))
                continue
            elemente = [('%s[%d]' % (k, i), x) for i, x in enumerate(w)]
        else:
            elemente = [(k, w)]
        for kn, w in elemente:
            if not isinstance(w, str):   # ANLAGE_V3: eine Zahl oder Liste in anlage.json bricht die Pruefung nicht ab
                f.append('%s: %r ist keine entity_id' % (kn, w))
                continue
            if not _EID.match(w):
                f.append('%s: %r ist keine entity_id' % (kn, w))
            elif e.get('domain') and w.split('.', 1)[0] not in e['domain']:
                f.append('%s: %s nicht aus %s' % (kn, w, '/'.join(e['domain'])))
            if w in gesehen:
                f.append('%s und %s: dieselbe Entity %s' % (gesehen[w], kn, w))
            gesehen[w] = kn
    s_ = _lade('anlage.json')   # ANLAGE_V11: die Rollen der Dinge ohne Platz (Geraete) zaehlen beim Doppel mit
    for d in ((s_.get('dinge') if isinstance(s_, dict) else None) or []):
        if not isinstance(d, dict) or d.get('platz') is not None or not isinstance(d.get('rollen'), dict):
            continue
        for fd, w in sorted(d['rollen'].items()):
            kn = 'Ding %s/%s' % (d.get('id'), fd)
            if not isinstance(w, str) or not _EID.match(w):
                f.append('%s: %r ist keine entity_id' % (kn, w)); continue
            if d.get('art') == 'verbraucher' and fd == 'w' and w.split('.', 1)[0] != 'sensor':
                f.append('%s: %s nicht aus sensor' % (kn, w))
            if w in gesehen:
                f.append('%s und %s: dieselbe Entity %s' % (gesehen[w], kn, w))
            gesehen[w] = kn
    f += _pruefe_adapter()
    # ANLAGE_V4: Adressen, Ziele, bekannte Ausfaelle
    KA = katalog().get('adressen') or {}; SA = standort().get('adressen') or {}
    for a in sorted(SA):
        if a not in KA:
            f.append('Adresse %s: nicht im Katalog' % a)
        elif not isinstance(SA[a], str) or not _URL.match(SA[a]):
            f.append('Adresse %s: keine Basis-URL (http://host[:port], ohne Pfad und Zugangsdaten)' % a)   # nie den Wert zeigen
    for a in sorted(KA):
        if a not in SA and (KA[a] or {}).get('pflicht', True):
            f.append('Adresse %s: fehlt am Standort' % a)
    KZ = katalog().get('ziele') or {}; SZ = standort().get('ziele') or {}
    for z in sorted(KZ):
        if (KZ[z] or {}).get('vorgabe') not in ((KZ[z] or {}).get('werte') or []):
            f.append('Ziel %s: Vorgabe des Katalogs nicht unter seinen Werten' % z)
    for z in sorted(SZ):
        if z not in KZ:
            f.append('Ziel %s: nicht im Katalog' % z)
        elif SZ[z] not in ((KZ[z] or {}).get('werte') or []):
            f.append('Ziel %s: %r ist nicht umgesetzt (moeglich: %s)' % (z, SZ[z], ', '.join(str(x) for x in (KZ[z] or {}).get('werte') or [])))
    SBK = standort().get('bekannt') or {}
    if not isinstance(SBK, dict):
        f.append('bekannt: %r statt {schluessel: Grund}' % (SBK,)); SBK = {}
    for k in sorted(SBK):
        if k not in K:
            f.append('bekannt %s: nicht im Katalog' % k)
        elif K[k].get('liste'):   # ein Eintrag am Schluessel machte alle Elemente stumm (Zweitpruefer e1011l)
            f.append('bekannt %s: an einer Listen-Rolle nicht moeglich' % k)
        elif not isinstance(SBK[k], str) or not SBK[k].strip():
            f.append('bekannt %s: ohne Grund' % k)
    return f + _pruefe_v23()


def _pruefe_adapter():
    """ANLAGE_V11: -> die Fehler im Abschnitt adapter des Katalogs (leer ohne Abschnitt)."""
    KA = katalog()
    AD = KA.get('adapter')
    if AD is None:
        return []
    if not isinstance(AD, dict):
        return ['adapter: kein Abschnitt {name: {text, platz[, baustein]}}']
    PLK = KA.get('plaetze') or {}; KB = KA.get('bausteine') or {}; f = []
    for a, x in sorted(AD.items()):
        if not isinstance(x, dict) or x.get('platz') not in PLK or not isinstance(x.get('text'), str) or not x['text'].strip():
            f.append('Stellweg %s: ohne Platz des Katalogs oder ohne Text' % a); continue
        if x.get('baustein') is not None and x['baustein'] not in KB:
            f.append('Stellweg %s: Baustein %s nicht im Katalog' % (a, x['baustein']))
    for k, e in sorted(KA['eintraege'].items()):
        a = e.get('adapter')
        if a is not None and (a not in AD or not isinstance(AD.get(a), dict) or e.get('platz') != AD[a].get('platz')):
            f.append('Rolle %s: Stellweg %r unbekannt oder an einem anderen Platz' % (k, a))
    return f


def _pruefe_umkehren():
    """ANLAGE_V8: -> die Fehler in umkehren (leer ohne Eintrag)."""
    s = _lade('anlage.json')
    u = s.get('umkehren') if isinstance(s, dict) else None
    if u is None:
        return []
    if not isinstance(u, list):
        return ['umkehren: %s statt [schluessel, ...]' % type(u).__name__]
    K = katalog()['eintraege']; f = []; gesehen = set()
    try:
        Z = standort().get('zuordnung') or {}
    except ValueError:
        Z = {}
    for x in u:
        if not isinstance(x, str):
            f.append('umkehren: %r ist kein Schluessel' % (x,)); continue
        if x in gesehen:
            f.append('umkehren %s: doppelt' % x); continue
        gesehen.add(x)
        e = K.get(x)
        if not isinstance(e, dict):
            f.append('umkehren %s: nicht im Katalog' % x)
        elif e.get('gruppe') != 'rolle':
            f.append('umkehren %s: keine Rolle (nur gemessene Leistungen lassen sich umkehren)' % x)
        elif e.get('einheit') not in ('W', 'kW'):
            f.append('umkehren %s: ohne Einheit W/kW (nur Leistungen)' % x)
        elif x in _EINSEITIG:
            f.append('umkehren %s: verweigert -- %s' % (x, _EINSEITIG[x]))
        elif x not in UMKEHRBAR:
            f.append('umkehren %s: kein Leser kehrt diese Rolle um (umkehrbar: %s)' % (x, ', '.join(UMKEHRBAR)))
        elif x not in UMKEHREN_FREI:
            f.append('umkehren %s: noch nicht frei -- Home Assistant liest die Entity roh (Vorlagen, Stopp-Vorlagen, Waechter); frei: %s' % (x, ', '.join(UMKEHREN_FREI)))
        elif Z.get(x) in (None, []):
            f.append('umkehren %s: ohne Zuordnung an diesem Standort' % x)
    return f


def umkehren():
    """ANLAGE_V8: -> die Schluessel, die dieser Standort umkehrt (sortiert; leer ohne Eintrag). ValueError, wenn umkehren fehlerhaft ist."""
    s = _lade('anlage.json')
    if not isinstance(s, dict) or s.get('umkehren') is None:
        return []
    f = _pruefe_umkehren()
    if f:
        raise ValueError('anlage: umkehren fehlerhaft -- %s' % '; '.join(f[:3]))
    return sorted(s['umkehren'])


def faktor(schluessel):
    """ANLAGE_V8: -> -1, wenn der Standort diese Rolle umkehrt, sonst 1. KeyError bei unbekanntem Schluessel, ValueError bei kaputtem umkehren."""
    if schluessel not in katalog()['eintraege']:
        raise KeyError('anlage: unbekannter Schluessel %r (nicht im Katalog)' % schluessel)
    return -1 if schluessel in umkehren() else 1


def umkehr_eids():
    """ANLAGE_V8: -> frozenset der Entities der umgekehrten Rollen (Listen-Rollen: jedes Element)."""
    u = umkehren()
    if not u:
        return frozenset()
    Z = standort().get('zuordnung') or {}
    return frozenset(x for k in u for x in (Z[k] if isinstance(Z[k], list) else [Z[k]]) if isinstance(x, str))


def kehre(v):
    """ANLAGE_V8: ein Messwert mit umgekehrtem Vorzeichen -- Zahl -> -Zahl, Zahl als Text -> Text der Gegenzahl, alles andere (unknown,
    unavailable, None, nicht endlich) unveraendert."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return -v if math.isfinite(v) else v
    if isinstance(v, str):
        try:
            x = float(v)
        except ValueError:
            return v
        return repr(-x) if math.isfinite(x) else v
    return v


def normierung():
    """NORM_V1: -> {schluessel: form} dieses Standorts (leer ohne Eintrag oder mit NORM = False). ValueError, wenn normierung fehlerhaft ist."""
    if not NORM:
        return {}
    s = _lade('anlage.json')
    if not isinstance(s, dict) or s.get('normierung') is None:
        return {}
    f = _pruefe_normierung()
    if f:
        raise ValueError('anlage: normierung fehlerhaft -- %s' % '; '.join(f[:3]))
    return dict(s['normierung'])


def _pruefe_normierung():
    """NORM_V1: -> die Fehler in normierung (leer ohne Eintrag). Je Schluessel: im Katalog, Form gueltig (norm.pruefe_form), die Rolle zeigt auf
    ihre Norm-Entity (Zuordnung = norm_eid), nicht zugleich umgekehrt; jede Zuordnung auf eine Norm-Entity hat ihre Normierung."""
    s = _lade('anlage.json')
    if not isinstance(s, dict):
        return []
    N = s.get('normierung')
    f = []
    try:
        Z = standort().get('zuordnung') or {}
    except ValueError:
        Z = {}
    if N is not None and NORM:
        if not isinstance(N, dict):
            return ['normierung: %r ist kein Objekt {schluessel: form}' % (N,)]
        if _norm is None:
            return ['normierung: basis/norm.py fehlt neben basis/anlage.py -- die Normierung ist nicht rechenbar']
        K = katalog()['eintraege']
        U = s.get('umkehren') if isinstance(s.get('umkehren'), list) else []
        for k in sorted(N):
            f += _norm.pruefe_form(k, N[k], K.get(k))
            if k in K and Z.get(k) != _norm.rolle_wert(k, K[k]):
                f.append('normierung %s: die Rolle zeigt nicht auf %s (Zuordnung %r)' % (k, _norm.norm_eid(k, K[k]), Z.get(k)))
            if k in U:
                f.append('normierung %s: zugleich in umkehren -- das Vorzeichen gehoert in die Normierung (umkehren: true)' % k)
    N = N if isinstance(N, dict) and NORM else {}
    for k, w in sorted(Z.items()):
        for x in (w if isinstance(w, list) else [w]):
            if _ist_norm(x) and not (k in N and x == _norm.norm_eid(k, katalog()['eintraege'].get(k))):
                f.append('%s: %s ist eine Norm-Entity ohne Normierung dieser Rolle%s' % (k, x, '' if NORM else ' (NORM = False)'))
    return f


def normiere_zustaende(Z, basis=None):
    """NORM_V1: {entity_id: zustand} (wie /api/states) -> dasselbe mit den Norm-Entities dieses Standorts (aus den Quellen in Z gerechnet).
    Eine Norm-Entity, die Z schon traegt (das Lesetor hat sie gerechnet), bleibt. basis: {eid: Stand um 00:00} fuer zaehler tag (sonst
    unavailable mit Grund). Ohne Normierung dasselbe Objekt. ValueError bei fehlerhafter normierung (fail-safe wie umkehren)."""
    N = normierung()
    if not N or not isinstance(Z, dict):
        return Z
    K = katalog()['eintraege']
    Z2 = dict(Z)
    for k in sorted(N):
        e = _norm.norm_eid(k, K[k])
        if isinstance(Z2.get(e), dict) and ((Z2[e].get('attributes') or {}).get('fassung') == _norm.FASSUNG):
            continue
        Z2[e] = _norm.zustand(k, N[k], K[k], Z, basis=basis, anzeige=K[k].get('anzeige') or K[k].get('text'))
    return Z2


NORM_HILFE_ARTEN = ('jetzt', 'zaehler_tag', 'zaehler')   # NORM_EINRICHTUNG_V1: nur Rollen, deren Leser allein den Zustand lesen (keine Sollwerte, Prognosen, Preise)


ZUSTAND_WAHL = True   # ZUSTAND_WAHL_V1 (21.12.2026, Haushalt mit Panasonic-Waermepumpe: der Verdichter meldet nur Hz) -- Rueckweg: sed -i 's/^ZUSTAND_WAHL = True/ZUSTAND_WAHL = False/' basis/anlage.py
DREHZAHL = ('rpm', 'r/min', 'R/min', 'U/min', '1/min', 'min-1', 'min\u207b\u00b9')


def zustand_aus(u, e):
    """ZUSTAND_WAHL_V1: macht ein Messwert mit Einheit u die an/aus-Rolle e (Katalog zustand_aus = {einheit: schwelle}, erste zuerst)? -> ({an_wenn, einheit?},
    Rang) fuer die Normierung (ZUSTAND_V1) oder None. kW zaehlt gegen die Schwelle in W."""
    T = e.get('zustand_aus') if isinstance(e, dict) else None
    if not ZUSTAND_WAHL or not NORM or _norm is None or not isinstance(T, dict) or not isinstance(u, str) or not u.strip():
        return None
    u = 'rpm' if u.strip() in DREHZAHL else _norm.einheit(u)
    for i, (t, w) in enumerate(T.items()):
        if t == u and t not in _norm.EINHEITEN:
            return {'an_wenn': {'op': '>', 'wert': w}}, i
        if t in _norm.EINHEITEN and u in _norm.EINHEITEN and _norm.EINHEITEN[t][0] == _norm.EINHEITEN[u][0]:
            return {'an_wenn': {'op': '>', 'wert': w}, 'einheit': t}, i
    return None


ZUSTAND_TEXT = True   # ZUSTAND_TEXT_V1 (22.12.2026, 11 Haeuser: MELCloud Home, Vitocal, NIBE, Weheat melden nur "heating" oder "standby") -- Rueckweg: sed -i 's/^ZUSTAND_TEXT = True/ZUSTAND_TEXT = False/' basis/anlage.py
TEXT_HEIZT = 'seine Texte nennen Heizen'
_TEXT_NEBEN = ('mode', 'modus', 'betriebsart', 'reason', 'grund', 'priority', 'prioritaet', 'request', 'anforderung', 'program')   # was eingestellt oder gewuenscht ist, sagt nicht, dass der Verdichter laeuft
_WP_WORT = ('verdichter', 'kompressor', 'compressor', 'warmepumpe', 'waermepumpe', 'heat pump', 'heatpump', 'cop', 'melcloud', 'aquarea')   # daran ist eine Waermepumpe zu erkennen, auch wenn ihr Geraet "Mein Haus" heisst


def _an_waermepumpe(eid, name, kennung, FN, UM, fach):
    """ZUSTAND_TEXT_V1, rein: nennt der Wert selbst, sein Geraet, dessen Integration (melcloud_home) oder ein anderer Wert an diesem Geraet eine Waermepumpe? Auch Backofen und Heizkessel melden "heating"."""
    g, i = fach(eid) if fach is not None else (None, None)
    T = [name, kennung, _falte(str(i or ''))] + list((FN.get(eid) or {}).get('geraet') or ()) + [y for _x, _w, n in (UM.get(g) or () if g and not str(g).startswith('ohne:') else ()) for y in n]
    return any(_enthaelt(w, y) for w in _WP_WORT for y in T)


_text_art = _norm.text_art if _norm is not None else None   # KUEHLT_TOR_V1: die Worte liest basis/norm.py, damit das Lesetor dieselben kennt


def zustand_text(z, e):
    """ZUSTAND_TEXT_V1, rein: macht ein Sensor, der den Betrieb als Text meldet, die an/aus-Rolle e (Katalog zustand_text = {an: [Worte], aus: [Worte], offen: [Worte], bekannt: [Texte]})?
    z: der HA-Zustand. -> ({an_wenn_text}, [Texte fuer aus], [Texte, die die App nicht kennt]) oder None. Nennt der Sensor seine moeglichen Texte (options), zaehlt jeder fuer
    sich, und es muss an und aus geben; sonst gelten die bekannten Texte, und der Text jetzt muss einer davon sein. Ein Wort fuer aus geht vor ("compressor off"),
    eine Verneinung auch ("not heating"); was offen nennt, kann ohne den Verdichter laufen ("passive cooling", "aux heating"): das kennt die App nicht."""
    T = e.get('zustand_text') if isinstance(e, dict) else None
    at = z.get('attributes') if isinstance(z, dict) and isinstance(z.get('attributes'), dict) else {}
    if not ZUSTAND_TEXT or not NORM or _norm is None or not isinstance(T, dict) or not isinstance(z, dict) or at.get('unit_of_measurement'):
        return None

    def art(x):
        return _text_art(x, T)
    L = list(dict.fromkeys(x for x in at['options'] if isinstance(x, str) and x.strip())) if isinstance(at.get('options'), list) else None
    if L is None:
        L = list(T['bekannt'])
        if str(z.get('state')).strip().lower() not in [x.lower() for x in L]:
            return None
    an, aus = [x for x in L if art(x) == 'an'], [x for x in L if art(x) == 'aus']
    return ({'an_wenn_text': an}, aus, [x for x in L if x not in an and x not in aus]) if an and aus else None


def norm_umrechenbar(k, u, eintrag=None):
    """NORM_EINRICHTUNG_V1: -> (Faktor-Funktion x -> Wert in Katalog-Einheit) oder None. Eine Entity mit Einheit u passt zur Rolle k, wenn sie in
    die Katalog-Einheit umzurechnen ist (gleiche Groesse, andere Schreibweise oder Vorsatz: kW/W, Wh/kWh/MWh, K/Grad C) und die Rolle eine
    einfache Lese-Rolle ist (sensor, eine Liste nur nach norm.liste_geht, Hilfe-Art jetzt/zaehler_tag/zaehler -- nie Sollwerte, Stellgroessen, Prognosen, Preise:
    deren Leser brauchen die Attribute oder schreiben). Gleiche Einheit -> None (nichts umzurechnen). Ohne norm.py oder NORM = False: None."""
    if not NORM or _norm is None or not isinstance(u, str) or not u.strip():
        return None
    e = eintrag if isinstance(eintrag, dict) else katalog()['eintraege'].get(k)   # eintrag: der Katalog-Eintrag des Aufrufers (Einrichtung)
    if not isinstance(e, dict) or e.get('gruppe') != 'rolle' or (e.get('liste') and not _norm.liste_geht(e)) or e.get('domain') != ['sensor']:
        return None
    if (e.get('hilfe') or {}).get('art') not in NORM_HILFE_ARTEN if isinstance(e.get('hilfe'), dict) else True:
        return None
    soll, ist = _norm.einheit(e.get('einheit')), _norm.einheit(u)
    if soll == ist or soll not in _norm.EINHEITEN or ist not in _norm.EINHEITEN or _norm.EINHEITEN[soll][0] == 'preis':
        return None
    try:
        _norm.umrechnen(1.0, ist, soll)
    except _norm.NormFehler:
        return None
    return lambda x: _norm.umrechnen(x, ist, soll)


def temperatur_einheit(Z):
    """ATTRIBUT_V1: water_heater und climate nennen keine Einheit; Home Assistant zeigt ihre Temperatur in der des Hauses -- der der meisten Temperatur-Sensoren (sonst Grad C)."""
    n = {}
    for z in (Z or {}).values():
        at = z.get('attributes') if isinstance(z, dict) and isinstance(z.get('attributes'), dict) else {}
        u = _norm.einheit(at.get('unit_of_measurement')) if at.get('device_class') == 'temperature' else None
        if u in ('\u00b0C', '\u00b0F'):
            n[u] = n.get(u, 0) + 1
    return '\u00b0F' if n.get('\u00b0F', 0) > n.get('\u00b0C', 0) else '\u00b0C'


def attribut_form(k, eid, Z, eintrag=None):
    """ATTRIBUT_V1, rein: die Form der Normierung, wenn eid (water_heater, climate) ihren Messwert nur als Zusatzangabe traegt und die Rolle k eine einfache Temperatur-Lese-Rolle
    ist (wie norm_umrechenbar: ein Sensor, keine Liste, Hilfe-Art jetzt), sonst None."""
    if not NORM or _norm is None or not isinstance(eid, str):
        return None
    e = eintrag if isinstance(eintrag, dict) else katalog()['eintraege'].get(k)
    a = _norm.attribut_von(eid)
    if a is None or not isinstance(e, dict) or e.get('domain') != ['sensor'] or not isinstance(e.get('hilfe'), dict) or e['hilfe'].get('art') != 'jetzt':
        return None
    f = {'quelle': eid, 'attribut': a, 'einheit': temperatur_einheit(Z)}
    return None if _norm.pruefe_form(k, f, e) else f


def norm_quellen():
    """NORM_V1: -> {norm_eid: (schluessel, form, katalog-eintrag)} dieses Standorts (fuer Lesetor, Mitschnitt, Verlauf)."""
    K = katalog()['eintraege']
    return {_norm.norm_eid(k, K[k]): (k, f_, K[k]) for k, f_ in normierung().items()}


def umkehren_zustaende(Z):
    """ANLAGE_V8: {entity_id: {'state': ..}} -> dasselbe mit umgekehrten Zustaenden der umkehr_eids(); ohne Eintrag dasselbe Objekt.
    NORM_V1: vorher die Norm-Entities dazu (normiere_zustaende) -- jeder Leser, der hier umkehrt, sieht auch die Normierung."""
    Z = normiere_zustaende(Z)
    U = umkehr_eids()
    if not U:
        return Z
    Z2 = dict(Z)
    for e in U:
        if isinstance(Z2.get(e), dict) and 'state' in Z2[e]:
            Z2[e] = dict(Z2[e], state=kehre(Z2[e]['state']))
    return Z2


def umkehren_zustand(eid, z):
    """ANLAGE_V8: ein Zustand {'state': ..} einer Entity -> umgekehrt, wenn sie zu umkehr_eids() gehoert; sonst dasselbe Objekt."""
    U = umkehr_eids()
    if eid in U and isinstance(z, dict) and 'state' in z:
        return dict(z, state=kehre(z['state']))
    return z


def umkehren_reihe(eid, R):
    """ANLAGE_V8: Reihe [(t, wert, ...), ...] einer Entity -> mit umgekehrtem wert, wenn sie zu umkehr_eids() gehoert; sonst dasselbe Objekt."""
    U = umkehr_eids()
    if eid not in U:
        return R
    return [(x[0], kehre(x[1])) + tuple(x[2:]) for x in R]


def umkehren_reihen(H):
    """ANLAGE_V8: {entity_id: [(t, wert, ...), ...]} -> dasselbe mit umgekehrten Reihen der umkehr_eids(); ohne Eintrag dasselbe Objekt."""
    U = umkehr_eids()
    if not U:
        return H
    H2 = dict(H)
    for e in U:
        if e in H2:
            H2[e] = [(x[0], kehre(x[1])) + tuple(x[2:]) for x in H2[e]]
    return H2


def _paare():
    """ANLAGE_V4: -> [(name, schluessel, entity_id)] je Entity dieses Standorts; eine Listen-Rolle je Element mit name = schluessel[i]."""
    Z = standort().get('zuordnung') or {}
    R = []
    for k, e in sorted(katalog()['eintraege'].items()):
        w = _wirksam(k, e, Z)
        if w is None:
            continue
        if e.get('liste'):
            if isinstance(w, list):   # eine Listen-Rolle mit Einzelwert meldet pruefe(); hier zaehlt sie nicht
                R += [('%s[%d]' % (k, i), k, x) for i, x in enumerate(w)]
        else:
            R.append((k, k, w))
    return R


def zuordnungen():
    """ANLAGE_V3: -> [(schluessel, entity_id)] je Katalog-Schluessel, der an diesem Standort eine Entity hat (wie ent(), ohne Ausnahme);
    ANLAGE_V4: eine Listen-Rolle je Element als schluessel[i]."""
    return [(n, w) for n, k, w in _paare()]


def pruefe_live_voll(zustaende, domains=None):
    """ANLAGE_V4: kriege ich die Werte? zustaende wie basis.ha.HA.zustaende() ({entity_id: {state, attributes, ...}}); rein, ohne I/O.
    domains: nur Entities dieser Domains (ein Auszug ohne input_text sagt ueber input_text nichts); None = alle.
    -> {'befunde': [...], 'bekannt': [...], 'lebt': [...], 'geprueft': n}. Befund: fehlt in HA . unavailable/unknown . Einheit != Katalog .
    keine endliche Zahl, wo der Katalog eine Einheit nennt . Zahl nicht im Bereich. Kein Befund: unavailable/unknown bei einer
    Rolle mit ohne_wert (still) oder mit bekannt-Eintrag am Standort (-> bekannt); liefert ein bekannt-Eintrag wieder -> lebt.
    Eine kaputte Zuordnung (keine entity_id) meldet pruefe(), hier wird sie uebersprungen; ebenso ein Schluessel mit 'entfaellt'."""
    f, bek, lebt, n = [], [], [], 0
    K = katalog()['eintraege']
    try:   # NORM_V1: die Norm-Entities aus ihren Quellen (eine kaputte Normierung meldet pruefe())
        zustaende = normiere_zustaende(zustaende)
    except ValueError:
        pass
    B = standort().get('bekannt') or {}
    if not isinstance(B, dict):   # pruefe() meldet es; hier gilt dann kein Eintrag
        B = {}
    zahl = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    for name, k, w in _paare():
        if not isinstance(w, str) or not _EID.match(w):
            continue
        if domains is not None and w.split('.', 1)[0] not in domains:
            continue
        if isinstance(K[k].get('entfaellt'), str) and K[k]['entfaellt'].strip():
            continue
        n += 1
        s = zustaende.get(w)
        if not isinstance(s, dict):
            f.append('%s: %s fehlt in HA' % (name, w))
            continue
        st = str(s.get('state'))
        if st in _TOT or s.get('state') is None:
            if K[k].get('ohne_wert') is True:
                continue
            if isinstance(B.get(k), str) and B[k].strip() and not K[k].get('liste'):
                bek.append('%s: %s ist %s (bekannt: %s)' % (name, w, st, B[k].strip()[:80]))
                continue
            g_ = (s.get('attributes') or {}).get('grund') if isinstance(s.get('attributes'), dict) and _ist_norm(w) else None   # NORM_V1: der Grund aus den Quellen
            f.append('%s: %s ist %s' % (name, w, st) + (' (%s)' % g_ if g_ else ''))
            continue
        if k in B and not K[k].get('liste'):
            lebt.append('%s: %s liefert wieder (%s) -- den bekannt-Eintrag in anlage.json streichen' % (name, w, st[:20]))
        soll = K[k].get('einheit')
        if soll is None:
            continue
        at = s.get('attributes')
        ist = at.get('unit_of_measurement') if isinstance(at, dict) else None
        if _einheit(ist) != _einheit(soll) and not (K[k].get('art') == 'verbraucher' and soll == 'W' and ist in ('kW', 'MW')):   # EVCC_ZUERST_V1: gleiche Einheit in anderer Schreibweise (EUR = Euro-Zeichen) gilt; MESSUNG_KW_V1: der Zaehler eines Geraets darf in kW messen, jeder Leser rechnet um
            f.append('%s: %s Einheit %r, Katalog %r' % (name, w, ist, soll))
        try:
            x = float(st); ok = math.isfinite(x)
        except (TypeError, ValueError):
            ok = False
        if not ok:
            f.append('%s: %s liefert keine Zahl (%r)' % (name, w, st[:40]))
            continue
        b = K[k].get('bereich')
        if isinstance(b, list) and len(b) == 2 and all(y is None or zahl(y) for y in b) and ((b[0] is not None and x < b[0]) or (b[1] is not None and x > b[1])):
            f.append('%s: %s liefert %s %s, erlaubt %s' % (name, w, st[:20], soll, ('bis %s' % b[1]) if b[0] is None else (('ab %s' % b[0]) if b[1] is None else '%s bis %s' % (b[0], b[1]))))
    return {'befunde': f, 'bekannt': bek, 'lebt': lebt, 'geprueft': n}


def pruefe_live(zustaende, domains=None):
    """ANLAGE_V3: -> Liste der Befunde (leer = gut); seit ANLAGE_V4 die Befunde von pruefe_live_voll()."""
    return pruefe_live_voll(zustaende, domains)['befunde']


def _falte(text):
    """ANLAGE_V5: Text -> ' wort wort ' -- klein, Umlaute wie in HAs Kennungen, alles ausser a-z und 0-9 trennt."""
    return _falte_text(str(text))


@functools.lru_cache(maxsize=32768)
def _falte_text(text):
    """FREMD_NAMEN_V1: der Rechenteil von _falte, gemerkt -- die Suche faltet dieselben Katalog-Woerter je Entity neu."""
    s = unicodedata.normalize('NFC', text).lower().translate(_UML)
    return ' ' + ' '.join(''.join(c if ('a' <= c <= 'z' or '0' <= c <= '9') else ' ' for c in s).split()) + ' '


_OHNE_WAS = r'(?:heat pump|hot water|electric (?:vehicle|car)|ev charger|[a-z0-9]+)'
_OHNE = re.compile(r' (?:ohne|without|excluding|excl|exkl|ausser|except)(?: (?:die|den|das|the))? %s(?:(?: (?:und|and|oder|or|u))+ %s)*(?= )' % (_OHNE_WAS, _OHNE_WAS))


def _falte_name(text):
    """OHNE_ZAEHLT_NICHT_V1 (Zweitpruefer 22.12.2026): der Name eines Werts gefaltet; was er ausdruecklich nicht enthaelt ("Hausverbrauch ohne Wallbox Leistung"),
    nennt er nicht."""
    return _OHNE.sub('', _falte(text))


_OHNE_NEBEN = {'ohne', 'without', 'excluding', 'excl', 'exkl', 'ausser', 'except', 'die', 'den', 'das', 'the', 'und', 'and', 'oder', 'or', 'u'}


def _teil_ohne(E):
    """TEIL_OHNE_V1 (Nachmessung 22.12.2026: "PV Ertrag heute" und "PV Ertrag heute ohne Garage" zaehlten zusammen), rein: ein Name "X ohne Y" ist ein Teilwert von X.
    E wie in _kandidaten -> ({entity: Woerter von Y}, {entity, deren X es selbst gibt})."""
    Y = {}
    for x in E:
        roh = [_falte(x[2].get('friendly_name')) if isinstance(x[2].get('friendly_name'), str) else ' ', _falte(x[0].split('.', 1)[1])]
        w = {y for r, s in zip(roh, (x[6], x[7])) for y in set(r.split()) - set(s.split())} if any(r != s for r, s in zip(roh, (x[6], x[7]))) else set()
        if w - _OHNE_NEBEN:
            Y[x[0]] = w - _OHNE_NEBEN
    ganz = {(i, x[i], x[2].get('unit_of_measurement')) for x in E if x[0] not in Y for i in (6, 7) if x[i].strip()}
    return Y, {x[0] for x in E if x[0] in Y and any((i, x[i], x[2].get('unit_of_measurement')) in ganz for i in (6, 7))}


def _trifft(wort, gefaltet):
    """ANLAGE_V5: beginnt ein Wort des gefalteten Texts mit wort? Unter 4 Zeichen nur das ganze Wort ('soc', 'pv', 'ww')."""
    m = _muster_anfang(str(wort))
    return m is not None and m in gefaltet


@functools.lru_cache(maxsize=8192)
def _muster_anfang(wort):
    """VORSCHLAG_FLOTT_V1 (22.12.2026): was _trifft im Text sucht; None = nichts. Haengt nur am Wort -- vorher je Entity neu gebildet (Millionen Mal je Vorschlag)."""
    w = _falte_text(wort).strip()
    return None if not w else ' ' + w + ' ' if len(w) < 4 else ' ' + w


@functools.lru_cache(maxsize=8192)
def _muster_mitte(wort):
    """VORSCHLAG_FLOTT_V1: was _enthaelt im Text sucht; None = nichts."""
    w = _falte_text(wort).strip()
    if not w:
        return None
    if wort.startswith('='):   # nur das ganze Wort ('=rated': 'generated' ist kein Nennwert)
        return ' ' + w + ' '
    if ' ' in w:   # ZWEIT_V1: mehrere Woerter -- als Folge im Text (vorher traf so ein Begriff nie)
        return ' ' + w
    return ' ' + w + ' ' if len(w) < 4 else w   # ohne Leerzeichen in w dasselbe wie je Wort


EINHEIT_GLEICH = {'\u20ac/kWh': 'EUR/kWh', '\u20ac': 'EUR', 'ct/kWh': 'ct/kWh'}   # EVCC_ZUERST_V1: nur Schreibweisen derselben Einheit (nie ein anderer Massstab)


def _einheit(u):
    """EVCC_ZUERST_V1: Einheit -> ihre eine Schreibweise ('\u20ac/kWh' wie evcc schreibt = 'EUR/kWh' wie Tibber); sonst unveraendert."""
    return EINHEIT_GLEICH.get(u, u) if isinstance(u, str) else u


def _nennt(wort, gefaltet):
    """FREMD_NAMEN_V1: wie _trifft; mit * davor auch mitten in einem Wort ('*entlad' trifft 'batterieentladung')."""
    if FREMD_NAMEN and wort.startswith('*'):
        return _enthaelt(wort, gefaltet)
    return _trifft(wort, gefaltet)


def _enthaelt(wort, gefaltet):
    """RANKING_V1: steckt wort in einem Wort des gefalteten Texts (auch mitten drin: 'yieldtotal' enthaelt 'total')? Unter 4 Zeichen nur das ganze Wort."""
    m = _muster_mitte(wort)
    return m is not None and m in gefaltet


def _gruppen(L):
    """RANKING_V1: ['a|b', 'c'] -> [['a', 'b'], ['c']] (wie _begriffe); kaputt -> []."""
    G = [[x.strip() for x in g.split('|') if _falte(x).strip()] for g in L if isinstance(g, str)] if isinstance(L, list) else []
    return [g for g in G if g]   # eine leere Gruppe zaehlt nicht (pruefe_hinweise meldet sie)


def _begriffe(e):
    """ANLAGE_V5: Katalog-Eintrag -> [[schreibweise, ...], ...]; was keine Liste aus Texten ist, zaehlt nicht (pruefe_hinweise meldet es)."""
    w = e.get('woerter')
    if not isinstance(w, list):
        return []
    return [[x.strip() for x in g.split('|') if _falte(x).strip()] for g in w if isinstance(g, str)]


def _pruefe_fremd_namen(k, e):
    """FREMD_NAMEN_V1: -> Fehler in den Feldern, mit denen eine Rolle fremde Namen liest (nur an der Gruppe rolle)."""
    f = []
    lst = ('gegen_groesse', 'geraet_braucht', 'geraet_nie', 'geraet_doch', 'eindeutig', 'gegen_integration', 'nur_ein_hersteller', 'richtung')
    for feld in lst + ('bekannt_je', 'gegen_je', 'genuegt'):
        if feld in e and e.get('gruppe') != 'rolle':
            f.append('%s: %s nur fuer die Gruppe rolle' % (k, feld))
    for feld in lst:
        if feld in e and (not isinstance(e[feld], list) or not e[feld] or len(_gruppen(e[feld])) != len(e[feld])):
            f.append('%s: %s %r statt [Text, ...]' % (k, feld, e[feld]))
    if 'zustand_aus' in e:   # ZUSTAND_WAHL_V1
        t = e['zustand_aus']
        if not isinstance(t, dict) or not t or any(not isinstance(u, str) or not u or isinstance(w, bool) or not isinstance(w, (int, float)) for u, w in t.items()):
            f.append('%s: zustand_aus %r statt {einheit: schwelle}' % (k, t))
        if e.get('gruppe') != 'rolle' or e.get('domain') != ['binary_sensor'] or e.get('liste') or e.get('einheit') is not None:
            f.append('%s: zustand_aus nur an einer an/aus-Rolle (binary_sensor, ohne Einheit)' % k)
    if 'aus_text' in e and not ('zustand_text' in e and 'zustand_text' in (katalog()['eintraege'].get(e['aus_text']) or {}) and e.get('pflicht') is False):   # KUEHLT_TEXT_V1
        f.append('%s: aus_text %r nennt keine Rolle mit zustand_text, oder diese Rolle ist Pflicht' % (k, e['aus_text']))
    if 'zustand_text' in e:   # ZUSTAND_TEXT_V1
        t = e['zustand_text']
        if not isinstance(t, dict) or t.get('sonst', 'aus') != 'aus' or sorted(set(t) - {'offen', 'sonst', 'ohne'}) != ['an', 'aus', 'bekannt'] or any(not isinstance(L_, list) or not L_ or any(not isinstance(x, str) or not x.strip() for x in L_) for L_ in [y for n_, y in t.items() if n_ != 'sonst']):
            f.append('%s: zustand_text %r statt {an, aus, bekannt (und offen, ohne): [Text, ...]}' % (k, t))
        if e.get('gruppe') != 'rolle' or e.get('domain') != ['binary_sensor'] or e.get('liste') or e.get('einheit') is not None:
            f.append('%s: zustand_text nur an einer an/aus-Rolle (binary_sensor, ohne Einheit)' % k)
    if 'auswahl_braucht' in e and (not isinstance(e['auswahl_braucht'], str) or not _gruppen([e['auswahl_braucht']]) or e.get('gruppe') != 'rolle' or not isinstance(e.get('domain'), list) or 'select' not in e['domain']):   # AUSWAHL_PASST_V1
        f.append('%s: auswahl_braucht %r statt Text an einer Rolle mit select' % (k, e['auswahl_braucht']))
    if 'sonst_aus' in e and ('zustand_aus' not in e or (katalog()['eintraege'].get(e['sonst_aus']) or {}).get('einheit') not in ('W', 'kW')):   # LAEUFT_AUS_LEISTUNG_V1
        f.append('%s: sonst_aus %r nennt keine Leistung, oder zustand_aus fehlt' % (k, e['sonst_aus']))
    if 'nur_ein_geraet' in e and (e['nur_ein_geraet'] not in ('fragen', 'offen') or e.get('gruppe') != 'rolle' or e.get('liste')):   # NUR_EIN_GERAET_V1
        f.append('%s: nur_ein_geraet %r statt fragen oder offen an einer einzelnen Rolle' % (k, e['nur_ein_geraet']))
    if 'nebenwert' in e:   # NEBENWERT_V1
        n = e['nebenwert']
        if not isinstance(n, dict) or 'selbst' not in n or set(n) - {'selbst', 'nie', 'neben', 'einzeln', 'eingang'} or any(not isinstance(w, str) or not _gruppen([w]) for w in n.values()) or e.get('gruppe') != 'rolle':
            f.append('%s: nebenwert %r statt {selbst, nie, neben, einzeln, eingang: Text} an einer Rolle' % (k, n))
    if isinstance(e.get('richtung'), list) and len(e['richtung']) != 2:
        f.append('%s: richtung braucht genau zwei Wortgruppen' % k)
    for x in (e['nur_ein_hersteller'] if isinstance(e.get('nur_ein_hersteller'), list) else []):
        if (katalog()['eintraege'].get(x) or {}).get('gruppe') != 'rolle':
            f.append('%s: nur_ein_hersteller nennt %r, das ist keine Rolle' % (k, x))
    for feld in ('bekannt_je', 'gegen_je'):
        if feld in e and not (isinstance(e[feld], dict) and e[feld] and all(isinstance(n, str) and n.strip() and isinstance(L, list) and L
                                                                         and all(isinstance(x, str) and _falte(x).strip() for x in L) for n, L in e[feld].items())):
            f.append('%s: %s %r statt {integration: [Text, ...]}' % (k, feld, e[feld]))
    if 'genuegt' in e and not (isinstance(e['genuegt'], int) and not isinstance(e['genuegt'], bool) and 1 <= e['genuegt'] <= len(_begriffe(e))):
        f.append('%s: genuegt %r, die Rolle hat %d Wortgruppen' % (k, e['genuegt'], len(_begriffe(e))))
    if 'geraet_doch' in e and 'geraet_nie' not in e:   # GERAET_DOCH_V1
        f.append('%s: geraet_doch ohne geraet_nie' % k)
    if 'eindeutig' in e and 'geraet_braucht' not in e:
        f.append('%s: eindeutig ohne geraet_braucht' % k)
    return f


def pruefe_hinweise():
    """ANLAGE_V5: -> Liste der Fehler in den Hinweis-Feldern des Katalogs (leer = gut): klasse und woerter nur an der Gruppe rolle,
    klasse {device_class|state_class: Text}, woerter [Text, ...] mit Schreibweisen zwischen |, keine leere, kein Begriff doppelt."""
    f = []
    T = katalog().get('teile')   # ANLAGE_V6
    if T is not None and not isinstance(T, dict):
        f.append('teile: %r statt {name: {text}}' % (T,)); T = {}
    T = T or {}
    benutzt = set()
    for k, e in sorted(katalog()['eintraege'].items()):
        for feld in ('klasse', 'woerter', 'teil'):
            if feld in e and e.get('gruppe') != 'rolle':
                f.append('%s: %s nur fuer die Gruppe rolle' % (k, feld))
        if 'teil' in e and e.get('gruppe') == 'rolle':   # ANLAGE_V6
            if not isinstance(e['teil'], str) or e['teil'] not in T:
                f.append('%s: teil %r steht nicht unter teile' % (k, e['teil']))
            else:
                benutzt.add(e['teil'])
        if e.get('gruppe') == 'rolle' and not (isinstance(e.get('domain'), list) and e['domain'] and all(isinstance(d, str) for d in e['domain'])):
            f.append('%s: domain %r statt [Text, ...] -- der Vorschlag findet dann keinen Kandidaten' % (k, e.get('domain')))
        if 'klasse' in e:
            kl = e['klasse']
            if not isinstance(kl, dict) or not kl:
                f.append('%s: klasse %r statt {device_class|state_class: Text}' % (k, kl))
            else:
                for n, w in sorted(kl.items()):
                    if n not in _KLASSEN:
                        f.append('%s: klasse kennt %r nicht (nur %s)' % (k, n, ', '.join(_KLASSEN)))
                    elif not isinstance(w, str) or not w.strip():
                        f.append('%s: klasse %s %r ist kein Text' % (k, n, w))
        for feld in ('gegen_woerter', 'muss_woerter', 'evcc', 'bekannt', 'bekannt_integration'):   # RANKING_V1, EVCC_ZUERST_V1, ZWEIT_V1
            if feld in e:
                if e.get('gruppe') != 'rolle':
                    f.append('%s: %s nur fuer die Gruppe rolle' % (k, feld))
                elif not isinstance(e[feld], list) or not e[feld] or len(_gruppen(e[feld])) != len(e[feld]):
                    f.append('%s: %s %r statt [Text, ...]' % (k, feld, e[feld]))
        if e.get('gruppe') == 'rolle' and 'bekannt_integration' in e and 'bekannt' not in e:
            f.append('%s: bekannt_integration ohne bekannt' % k)
        f += _pruefe_fremd_namen(k, e)
        eig_ = [_falte(x) for gruppe in _begriffe(e) for x in gruppe]   # ZWEIT_V1: ein eigenes Gegenwort, das ein eigenes Wort trifft, schliesst die Rolle selbst aus
        for w in _gruppen(e.get('gegen_woerter')):
            for x in w:
                if any(_enthaelt(x, y) for y in eig_):
                    f.append('%s: gegen_woerter %r trifft ein eigenes Wort' % (k, x))
        if 'summe_von' in e and not (e.get('gruppe') == 'rolle' and isinstance(e['summe_von'], str)
                                     and (katalog()['eintraege'].get(e['summe_von']) or {}).get('liste') is True):   # RANKING_V1
            f.append('%s: summe_von %r nennt keine Liste' % (k, e['summe_von']))
        if 'woerter' in e:
            w = e['woerter']
            if not isinstance(w, list) or not w:
                f.append('%s: woerter %r statt [Text, ...]' % (k, w))
                continue
            gesehen = set()
            for g in w:
                if not isinstance(g, str) or not g.strip():
                    f.append('%s: woerter-Eintrag %r ist kein Text' % (k, g))
                    continue
                for x in g.split('|'):
                    y = _falte(x).strip()
                    if not y:
                        f.append('%s: woerter %r hat eine leere Schreibweise' % (k, g))
                    elif y in gesehen:
                        f.append('%s: woerter nennt %r doppelt' % (k, x.strip()))
                    gesehen.add(y)
    IN = katalog().get('integrationen')   # FREMD_NAMEN_V1: {integration: 'was ihre Geraete sind'}
    if IN is not None and not (isinstance(IN, dict) and all(isinstance(n, str) and n.strip() and isinstance(w, str) and _falte(w).strip() for n, w in IN.items())):
        f.append('integrationen: %r statt {integration: Text}' % (IN,))
    PN = katalog().get('produkte')   # PRODUKT_V1
    if PN is not None and not (isinstance(PN, dict) and all(isinstance(n, str) and _falte(n).strip() and isinstance(w, str) and _falte(w).strip() for n, w in PN.items())):
        f.append('produkte: %r statt {Name: Text}' % (PN,))
    RG = katalog().get('hilfe_regeln')   # RANKING_V1: {art: {gegen|muss: [Text, ...]}}, art aus hilfe_arten
    if RG is not None:
        HA_ = katalog().get('hilfe_arten') if isinstance(katalog().get('hilfe_arten'), dict) else {}
        if not isinstance(RG, dict):
            f.append('hilfe_regeln: %r statt {art: {gegen, muss}}' % (RG,))
        else:
            for n, r in sorted(RG.items(), key=lambda x: str(x[0])):
                if n not in HA_:
                    f.append('hilfe_regeln %s: keine Art unter hilfe_arten' % (n,))
                if not isinstance(r, dict) or not r or set(r) - {'gegen', 'muss'}:
                    f.append('hilfe_regeln %s: %r statt {gegen|muss: [Text, ...]}' % (n, r)); continue
                for feld, L in sorted(r.items()):
                    if not isinstance(L, list) or not L or len(_gruppen(L)) != len(L):
                        f.append('hilfe_regeln %s: %s %r statt [Text, ...]' % (n, feld, L))
    for n in sorted(T, key=str):   # ANLAGE_V6
        if not isinstance(n, str) or not n.strip() or n in katalog()['eintraege']:
            f.append('teile %r: kein eigener Name (leer oder gleich einem Schluessel)' % (n,))
        elif not isinstance(T[n], dict) or not isinstance(T[n].get('text'), str) or not T[n]['text'].strip():
            f.append('teile %s: ohne text' % n)
        elif n not in benutzt:
            f.append('teile %s: keine Rolle nennt ihn' % n)
    return f


def _fach(geraete):
    """ANLAGE_V6: Auszug -> Funktion entity_id -> (fach, integration); fach = device_id oder 'ohne:<integration>' ('ohne:-' ohne
    Registry-Eintrag). Ein Eingang, der kein Auszug ist, wirft (ValueError) -- nie ein stiller Lauf ohne Geraete."""
    E = geraete.get('entities') if isinstance(geraete, dict) else None
    if not isinstance(E, dict) or not isinstance(geraete.get('geraete'), dict):
        raise ValueError('anlage: geraete ist kein Auszug ({entities: {...}, geraete: {...}})')

    def fach(eid):
        v = E.get(eid)
        v = v if isinstance(v, dict) else {}
        i = v.get('integration') if isinstance(v.get('integration'), str) and v['integration'] else None
        g = v.get('geraet')
        return (g if isinstance(g, str) and g else 'ohne:%s' % (i or '-')), i
    return fach


AUS_LEISTUNG = 'ihre Stromaufnahme sagt, ob sie l\u00e4uft'   # LAEUFT_AUS_LEISTUNG_V1
UMDREHBAR = ('pv.w',)   # RICHTUNG_V1 (22.12.2026, eGauge und Matter melden Erzeugung als Minus): die Einrichtung dreht den Wert um (normierung umkehren)
GENAU = 'dieser Hersteller misst genau das'   # FREMD_NAMEN_V1: Grund aus bekannt_je (die Einrichtung kennt ihn: _rang)
FREMD_NAMEN = True   # FREMD_NAMEN_V1 -- Rueckweg: sed -i 's/^FREMD_NAMEN = True/FREMD_NAMEN = False/' basis/anlage.py
_MESS_EINHEIT = ('W', 'kW', 'kWh', '%')   # FREMD_NAMEN_V1: an diesen Einheiten gibt es Teile (Phase, String, Teilpack) und Diagnosewerte
_MESS_ART = ('jetzt', 'zaehler_tag', 'zaehler')
_INDEX = re.compile(r'^(?:[a-z]*\d+[a-z]?|[a-z0-9]*\d{3,}[a-z0-9]*|[abcrst]|i{1,3}|iv)$')   # FREMD_NAMEN_V1: ein Wort, das nur zaehlt (1, l1, pv2, phase a, eine Seriennummer)


def _vorn_gemeinsam(L):
    """FREMD_NAMEN_V1: [[wort, ...], ...] -> die Woerter, mit denen mindestens drei Viertel der Listen beginnen (ab drei Listen; nie ein ganzer Name)."""
    if len(L) < 3:
        return []
    n = 0
    while True:
        z = {}
        for w in L:
            if len(w) > n:
                z[tuple(w[:n + 1])] = z.get(tuple(w[:n + 1]), 0) + 1
        b = max(z.items(), key=lambda x: (x[1], x[0])) if z else None
        if b is None or 4 * b[1] < 3 * len(L):
            return list(best) if n else []
        best = b[0]; n += 1


def _eigen(E, geraete):
    """FREMD_NAMEN_V1 (21.12.2026, elf fremde Anlagen: "SolarNet" im Geraetenamen machte jeden Wert des Geraets zu PV): was der Wert selbst heisst und was nur
    das Geraet heisst. E wie in _kandidaten; geraete = Auszug oder None -> {entity: {'eigen': [gefaltet, ...] (Name, Kennung, Schluessel ohne den
    Geraeteteil), 'geraet': [gefaltet, ...], 'diagnose': bool, 'teil': bool (eines von mehreren gleichen: Phase, String, Teilpack)}}. Ohne Registry
    gehoert der ganze Name dem Wert. Rein, wirft nie."""
    GE = geraete.get('entities') if isinstance(geraete, dict) and isinstance(geraete.get('entities'), dict) else {}
    GG = geraete.get('geraete') if isinstance(geraete, dict) and isinstance(geraete.get('geraete'), dict) else {}
    ger = lambda eid: (GE.get(eid) or {}).get('geraet') if isinstance(GE.get(eid), dict) else None
    je = {}
    for x in E:
        if isinstance(ger(x[0]), str) and ger(x[0]):
            je.setdefault(ger(x[0]), []).append(x)
    vor = {}
    for g, L in je.items():
        dn = (GG.get(g) or {}).get('name') if isinstance(GG.get(g), dict) else None
        vor[g] = (_falte(dn).split() if isinstance(dn, str) else [], _vorn_gemeinsam([x[6].split() for x in L if x[6].split()]), _vorn_gemeinsam([x[7].split() for x in L]))
    IN = katalog().get('integrationen') if isinstance(katalog().get('integrationen'), dict) else {}   # {integration: 'was ihre Geraete sind'}
    PN = katalog().get('produkte') if isinstance(katalog().get('produkte'), dict) else {}   # PRODUKT_V1: {Name eines Geraets: 'was es ist'} (eine Vitocal ist eine Waermepumpe, vicare allein sagt es nicht)
    art = lambda i, *n: _falte(' '.join([x for x in [IN.get(i)] if isinstance(x, str)] + [w for p_, w in PN.items() if isinstance(w, str) and any(_enthaelt(p_, y) for y in n)]))
    ohne = lambda w, v: w[len(v):] if v and w[:len(v)] == v else w
    zu = lambda w: ' ' + ' '.join(w) + ' '
    R = {}
    for x in E:
        eid, g = x[0], ger(x[0])
        n, k = x[6].split(), x[7].split()
        dn, vn, vk = vor.get(g, ([], [], []))
        n1 = min((ohne(n, dn), ohne(n, vn)), key=len)
        k1 = min((ohne(k, dn), ohne(k, vk)), key=len)
        s = GE.get(eid) if isinstance(GE.get(eid), dict) else {}
        R[eid] = {'eigen': [zu(n1), zu(k1), _falte(s['schluessel']) if isinstance(s.get('schluessel'), str) else ' '],
                  'geraet': [zu(dn), zu(n[:len(n) - len(n1)]), zu(k[:len(k) - len(k1)]), art(s.get('integration') if isinstance(s.get('integration'), str) else None, zu(dn), x[6], x[7])], 'diagnose': s.get('art') == 'diagnostic', 'teil': False}
    M = {}   # eines von mehreren gleichen: derselbe Name bis auf Woerter, die nur zaehlen -- an derselben Integration (auch ueber Geraete)
    for x in E:
        eid = x[0]
        w = _falte(x[2].get('friendly_name')).split() if isinstance(x[2].get('friendly_name'), str) else x[7].split()
        i = [y for y in w if _INDEX.match(y)]
        if i:
            o = str((GE.get(eid) or {}).get('integration')) if isinstance(GE.get(eid), dict) else '-'
            M.setdefault((o, x[1], str(x[2].get('unit_of_measurement')), tuple(('#' if len(y) == 1 or re.search(r'\d{3}', y) else re.sub(r'\d+', '#', y)) if _INDEX.match(y) else y for y in w)), {}).setdefault(tuple(i), []).append(eid)
    for m in M.values():
        if len(m) > 1:
            for L in m.values():
                for eid in L:
                    R[eid]['teil'] = True
    D = {}   # NEBENWERT_V1: Geraete derselben Integration, die sich nur in einer Nummer unterscheiden (Wechselrichter 1 und 2, Mikrowechselrichter nach Seriennummer): keines ist die Anlage
    for g, L in je.items():
        w = vor[g][0]; i = tuple(y for y in w if _INDEX.match(y))
        if i:
            D.setdefault((str((GE.get(L[0][0]) or {}).get('integration')), tuple('#' if _INDEX.match(y) else y for y in w)), {}).setdefault(i, []).extend(x[0] for x in L)
    for m in D.values():
        if len(m) > 1:
            for L in m.values():
                for eid in L:
                    R[eid]['teil'] = True
    N = {}   # DIAGNOSE_NUR_NEBEN_V1 (22.12.2026, Imeon: jeder Messwert steht unter Diagnose): sagt eine Integration das von allen Leistungen und Zaehlern, sagt es nichts
    for x in E:
        if x[2].get('unit_of_measurement') in ('W', 'kW', 'Wh', 'kWh', 'MWh') and isinstance(GE.get(x[0]), dict) and GE[x[0]].get('integration'):
            N.setdefault(GE[x[0]]['integration'], []).append(R[x[0]]['diagnose'])
    alle = {i for i, L in N.items() if len(L) > 2 and all(L)}
    for x in E if alle else ():
        if isinstance(GE.get(x[0]), dict) and GE[x[0]].get('integration') in alle:
            R[x[0]]['diagnose'] = False
    return R


def _umfeld(E, FN, fach):
    """FREMD_NAMEN_V1: {ort: [(entity, misst eine Leistung oder Energie, [eigene Namen]), ...]} -- was sonst noch am selben Geraet haengt (ohne Geraet: an
    derselben Integration). Ohne Registry {} (dann urteilt niemand darueber)."""
    U = {}
    if fach is not None:
        for x in E:
            g, i = fach(x[0])
            U.setdefault(g if g and not str(g).startswith('ohne:') else 'ohne:' + str(i), []).append((x[0], x[2].get('unit_of_measurement') in ('W', 'kW', 'Wh', 'kWh', 'MWh'), (FN.get(x[0]) or {}).get('eigen') or [x[6], x[7]]))
    return U


_MELDER = ('problem', 'safety', 'tamper', 'connectivity', 'update', 'smoke', 'gas', 'moisture')   # STOERMELDER_V1
_EINZEL_W = ('inverter', 'wechselrichter', 'mikro', 'micro', 'panel', 'modul', 'optimi')   # NEBENWERT_V1


_LADESTAND = ('ladezustand', 'ladestand', 'state of charge', 'soc')   # NEBENWERT_V2
_EIGENER_ZAEHLER = re.compile(r'sensor\.pv_erzeugung_heute(_kwh)?(_\d+)?$')   # der Tageszaehler, den die Einrichtung selbst anlegt (config_flow, H_TAG), ist kein zweiter Hersteller
_HELFER = ('template', 'min_max', 'group', 'utility_meter', 'integration', 'statistics', 'derivative', 'filter')   # Helfer in Home Assistant: was der Mensch selbst gebaut hat, ist kein weiteres Geraet
_SAMMEL = _HELFER + ('modbus', 'mqtt', 'knx', 'rest', 'sql', 'command_line', 'scrape')   # ohne Geraet sagt der Nachbar dort nichts: alles Moegliche steht nebeneinander
_ALLERLEI = _SAMMEL + ('shelly', 'esphome', 'tasmota', 'zha', 'matter', 'tuya', 'localtuya', 'homekit_controller', 'smartthings', 'overkiz', 'homematic', 'homematicip_cloud', 'hue', 'tado', 'home_connect', 'lg_thinq', 'tplink', 'meross_lan', 'switchbot', 'sonoff', 'tapo', 'zwave_js', 'deconz', 'bosch_shc', 'eltako', 'mystrom', 'fritz', 'fritzbox', 'homewizard')   # Geraete aller Art: dieselbe Integration sagt nicht, dass sie zusammengehoeren
_SUMME = ('total', 'gesamt', 'summe', 'sum', 'insgesamt', 'overall')   # SUMME_PHASE_V1
_KANAL = re.compile(r' (ch|mppt)\d+ ')   # ZWEI_WR_V1: OpenDTU nennt neben "YieldDay" auch "CH1 YieldDay" je Modulfeld
_PHASE = re.compile(r' (l[123]|phase [a-c123]|ph[123]) ')   # NUR_EIN_GERAET_V1: eine Phase ist kein Ladepunkt


def _nebenwert(e, x, fn, UM_I):
    """NEBENWERT_V1: -> (zweite Wahl, Grund oder None). Katalog nebenwert {selbst: Woerter, die der Wert selbst tragen muss, um die Groesse zu sein; nie: Woerter, die
    ihn zum Nebenwert machen; neben: was an derselben Integration nicht auch messen darf; einzeln: Geraetenamen, die nur einen Teil meinen}. Der Ausgang (AC) eines
    Hybrid-Wechselrichters traegt den Akku mit: neben einem Akku ist er nie die PV-Leistung, sonst nur, wenn kein Wert die PV selbst nennt.
    eingang (NEBENWERT_V2): Woerter fuer den Eingang des Wechselrichters -- ohne Akku an derselben Integration kommt dort nur die PV an, der Wert ist sie selbst;
    neben einem Akku sagt es niemand, dann bleibt er zweite Wahl."""
    n = e.get('nebenwert') if isinstance(e.get('nebenwert'), dict) else {}
    g = lambda feld: [y for w in _gruppen([n[feld]] if isinstance(n.get(feld), str) else []) for y in w]
    hat = lambda feld, texte: any(_nennt(w, y) if w.startswith('*') else _enthaelt(w, y) for w in g(feld) for y in texte)
    if not n:
        return False, None
    zweit = not hat('selbst', fn['eigen']) or hat('nie', fn['eigen'])
    akku = bool(n.get('neben') and UM_I and any(m and any(_enthaelt(w, y) for w in g('neben') + [_LADESTAND[0]] for y in namen) for z, m, namen in UM_I if z != x))
    if zweit and akku:
        return True, 'misst den Akku mit'
    if zweit and hat('eingang', fn['eigen']) and not hat('nie', fn['eigen']):
        zweit = False
    return zweit or hat('einzeln', fn['geraet']), None


_ANGEBOT_VORN = 5   # VERDICHTER_ANGEBOT_V1: so viele der Stromaufnahme stehen vorn; dahinter bleibt Platz fuer die Melder
_ANLAGE_W = ('plant', 'anlage', 'site', 'gesamt', 'gesamtanlage', 'total')
_ZENTRALE_W = ('envoy', 'gateway', 'solarnet', 'zentrale', 'logger', 'manager', 'portal', 'dtu', 'solarlog', 'solar log', 'cerbo', 'dongle', 'venus', ' gx ', ' ecu ', ' emma ', 'plant', 'site', 'system', ' total ', ' gesamt ')   # ZWEI_WR_V1: so heisst das Geraet, das fuer alle Wechselrichter spricht (auch im Wort: OpenDTU)
_ANLAGE_NAME = {'pv', 'solar', 'photovoltaik', 'solaranlage', 'pvanlage', 'photovoltaikanlage', 'zuhause', 'home', 'mein', 'meine', 'my'} | set(_ANLAGE_W)   # ... und so die Anlage, wenn sonst nichts dabeisteht ("PV-Anlage", nicht "PV-Anlage Garage")
_KEIN_WR_W = ('meter', 'zahler', 'zaehler', 'batter', 'akku', 'speicher', 'storage', 'string', 'mppt', 'modul', 'optimi', 'tracker', 'wallbox', 'charger', 'sensor', 'pump', 'therm', 'lampe', 'leuchte')   # ... und so ein Teil daneben
_SERIE = re.compile(r' (?=[a-z]*\d[a-z]*\d)(?=\d*[a-z])[a-z0-9]{8,} ')   # ... und so eine Seriennummer (Growatt nennt den Wechselrichter so)
_BALKON_I = ('apsystems', 'apsystems_ecur', 'hoymiles_wifi', 'hoymiles_dtu', 'zendure', 'zendure_ha', 'anker_solix')   # ... und diese Integrationen melden nur die eigenen Module, meist die am Balkon: was eine andere Marke daneben misst, ist ein anderes Dach
_WR_MARKE = {w: L[0] for L in (('solaredge', 'solaredgeoptimizers'), ('fronius',), ('sma', 'pysmaplus'), ('huawei', 'fusion', 'fusionsolar', 'fusionsolarplus'), ('growatt',), ('goodwe', 'sems'), ('solax',), ('sungrow', 'isolarcloud'), ('kostal', 'kostalpiko'), ('enphase',), ('foxess',), ('solis', 'ginlong'), ('solarman',), ('deye',), ('sunsynk',),
                               ('sofar',), ('saj', 'esolar'), ('omnik',), ('zeversolar',), ('aurora_abb', 'abb_powerone', 'abb_fimer'), ('kaco',), ('refusol',), ('solplanet',), ('afore',), ('hopewind',), ('sigen', 'sigenergy'), ('lxp', 'luxpower', 'luxcloud'), ('zcsazzurro',), ('danfoss_tlx',), ('hinen',), ('weg_solar',), ('tsun',), ('imeon',), ('eg4',), ('solarmax',), ('waaree',), ('envertech',), ('sunspec',), ('rct_power',)) for w in L}   # ZWEI_MARKEN_V1: Anfang der Integration bis zum Strich -> Marke; diese melden nur die eigenen Wechselrichter. Speicher (E3DC, Senec, Powerwall, AlphaESS) messen auch fremde mit
_YAML_NIE = ('batter', 'akku', 'speicher', 'ladestand', ' wp ', 'heizung', 'heizst', 'heizk', 'heizp', 'warm', 'ubersch', 'uebersch', 'surplus', 'zahler', 'zaehler', 'meter', 'ladestation', 'gen24')   # ... per Modbus-YAML meint so ein Name nicht den Wechselrichter, oder den, der schon als Geraet da ist
_YAML_KEINE = ('inverter', 'wechselrichter', 'power', 'leistung', 'energy', 'energie', 'total', 'plant', 'hybrid', 'plus', 'string', 'storage', 'battery', 'phase', 'three', 'single', 'modbus', 'system', 'device', 'gateway', 'cloud', 'smart', 'mppt')   # ... und diese Woerter sagen nicht, welcher es ist
_WR_NIE = ('ohmpilot', 'thor', 'plug', 'steckdose', 'wallbox', 'charger', 'solarthermi', 'solarmodul', 'kollektor', 'ksem', 'dehumid', 'entfeucht', 'heizstab', 'evcc', 'openwb')   # ... und so ein Geraet derselben Marke ist keiner
_AKKU_WR = re.compile(r' sbs ?\d| si ?\d| sunny (island|boy storage|tripower storage)| stps ?\d| gw\w*( \d+k)? (bt|bh|bp|sbp) | x[13] (ac|fit|retrofit) | plenticore bi | spa ?\d| ac[13] \d+ \d+ | evc ?\d| ev charger |' r' (battery|batterie|akku)(wechselrichter| inverter)')   # was der Typ allein verraet: ein Wechselrichter nur fuer den Akku (SMA Storage und Sunny Island, GoodWe BT, SolaX AC, FIT und RetroFit, Kostal BI, Growatt SPA, FoxESS AC1) und eine Wallbox (SMA EVC)
_TYP = re.compile(r' (?:[a-z]{2,}\d{2,}[a-z0-9]*|[a-z]{1,6} \d{3,}[a-z0-9]*|[a-z]{2,}\d+ \d[a-z0-9]*) ')   # ... und so ein Typ: SH10RT, STP 8000, SG5.0RT
_NETZ_WERT = ('import', 'export', 'grid', 'netz', 'bezug', 'einspeis', 'feed in', 'batter', 'state of', 'soc', 'ladestand')   # ... und so ein Wert, den ein Zaehler oder Akku meldet
_PV_WERT = ('pv', 'solar', 'photovolt', 'yield', 'ertrag', 'erzeug', 'produ', 'generation', 'mppt', 'string', 'modul')


def _wr_marke(i):
    """ZWEI_MARKEN_V1, rein: die Marke der Wechselrichter-Integration i (auch mit Anhang wie "_modbus"), sonst None. Nie ein Stueck des Namens: "smartthings" ist nicht SMA."""
    return next((m for w, m in _WR_MARKE.items() if str(i) == w or str(i).startswith(w + '_')), None)


def _gleiche(E, FN, fach, geraete):
    """ZWEI_WR_V1 (23.12.2026: von zwei Wechselrichtern war einer als ganze Anlage vorgewaehlt), rein: ({Geraet: {die gleichartigen neben ihm}}, {Geraet: {die vielleicht gleichartigen}}, {Entity: ihr Name ohne den des Geraets}, {Zaehler und Akkus, die an einem davon haengen, und Wechselrichter nur fuer den Akku}, {Geraet: {dasselbe auf einem anderen Weg}}).
    Gleichartig sind Wechselrichter derselben Integration, die dieselben Werte melden (der Akku an einem bringt eigene dazu). Nicht zu sagen ist es, wenn nur einer von zweien mit Name oder Modell sagt,
    dass er einer ist ("Meier" neben "Inverter" kann auch die Anlage sein), oder wenn zwei je eigene PV-Werte haben, aber andere (zwei Marken an einer Integration). Zaehler, Akku, Modulfeld und Zentrale sind keine."""
    GG = geraete.get('geraete') if isinstance(geraete, dict) and isinstance(geraete.get('geraete'), dict) else {}
    J, KU = {}, {}   # KU: {entity: [Name, Kennung ohne den Namen des Geraets]}
    for x in E if fach is not None else ():
        g, i = fach(x[0]); u = x[2].get('unit_of_measurement')
        if x[1] == 'sensor' and isinstance(u, str) and isinstance(GG.get(g), dict) and i not in _HELFER:
            dn = _falte(GG[g].get('name') or '').split(); KU[x[0]] = []
            for y, f in zip((x[6].split(), x[7].split()), (FN.get(x[0]) or {}).get('eigen') or ['', '']):
                z = y[len(dn):] if dn and y[:len(dn)] == dn else f.split()
                KU[x[0]].append(' '.join([''] + (z[:len(z) - len(dn)] if dn and len(z) > len(dn) and z[-len(dn):] == dn else z) + ['']))   # FoxESS nennt den Wechselrichter hinten: "PV Power (Garage)"
            J.setdefault(i, {}).setdefault(g, {}).update({(j, w): u for j, w in enumerate(KU[x[0]]) if w.strip()})
    name = lambda g: _falte(GG[g].get('name') or '')
    modell = lambda g: _falte(str(GG[g].get('modell') or ''))
    ziffer = lambda g: any(y.isdigit() for y in modell(g))
    pv = lambda w: 'metering' not in w and (any(y in w for y in _PV_WERT) or any(y.startswith('dc') or y.endswith('dc') for y in w.split()))
    sagt = lambda t: any(w in t for w in ('wechselrichter', 'inverter', ' wr '))
    kein = lambda t: any(w in t for w in _KEIN_WR_W) or _AKKU_WR.search(t) is not None
    anlage = lambda g: all(y in _ANLAGE_NAME or _INDEX.match(y) for y in name(g).split()) and (bool(set(name(g).split()) & (_ANLAGE_NAME - {'pv', 'solar'})) or bool(name(g).strip()) and not _SERIE.search(name(g)) and all(_INDEX.match(y) for y in name(g).split()))   # so heisst die Anlage; traegt sie ein Modell, kann es auch der eine Wechselrichter sein
    strom = lambda M: {w for (j, w), u in M.items() if j == 0 and u in ('W', 'kW', 'Wh', 'kWh', 'MWh')}
    R, U, T, MA, SE = {}, {}, set(), {}, {}   # MA: {Marke: [Wechselrichter oder ihre Zentrale]}
    for i, G in J.items():
        frei = i in _ALLERLEI   # Steckdosen und Zaehler aller Art: das Modell sagt dort nicht, dass es ein Wechselrichter ist
        hat = {g: any(pv(w) for w in strom(G[g])) for g in G}   # eigene PV-Werte
        wr = lambda g: sagt(name(g)) or sagt(modell(g)) or not frei and (any(x.search(name(g)) for x in (_TYP, _SERIE)) or ziffer(g))
        beleg = lambda g: sagt(name(g)) or pv(name(g)) or not frei and (_TYP.search(name(g)) is not None or wr(g) and hat[g])
        teil = lambda g: any(h != g and name(g).startswith(name(h)) and kein(name(g)[len(name(h)) - 1:]) for h in G if name(h).strip())   # "Wechselrichter MPPT 1" neben "Wechselrichter"
        L = [g for g in sorted(G) if not any(w in name(g) for w in _ZENTRALE_W) and not (anlage(g) and not ziffer(g)) and not (kein(name(g)) and not sagt(name(g))) and not kein(modell(g)) and not teil(g)]
        T |= {g for g in G if L and _AKKU_WR.search(name(g) + modell(g))}
        marke = _wr_marke(i) or ('mqtt' if i in ('mqtt', 'esphome') else None)
        if marke:   # an MQTT sagt es nur ein Name wie "SG10RT" und ein eigener PV-Wert
            MA.setdefault(marke, []).extend(g for g in sorted(G) if any(not any(y in w for y in _NETZ_WERT + ('meter',)) for w in strom(G[g])) and not any(w in name(g) + modell(g) for w in _WR_NIE) and not (kein(name(g)) and not sagt(name(g))) and not kein(modell(g)) and not teil(g)
                                            and (marke != 'mqtt' or hat[g] and (sagt(name(g)) or any(_wr_typ(t) for t in (name(g), modell(g))))))
        for n, g in enumerate(L):
            for h in L[n + 1:]:
                if any(name(y).startswith(name(x)) and not wr(x) and any(w in name(y)[len(name(x)):] for w in _EINZEL_W) for x, y in ((g, h), (h, g))):   # "S10" neben "S10 Wechselrichter 1"
                    continue
                haengt = g in _kette(GG, h) or h in _kette(GG, g); Z = None
                for j in (0, 1):   # der Name, sonst die Kennung
                    a, b = ({w for k, w in G[y] if k == j} for y in (g, h)); c = a & b
                    if (len(c) >= 0.6 * min(len(a), len(b)) and (not haengt or len(c) >= 0.5 * max(len(a), len(b))) and any(G[g][(j, w)] in ('W', 'kW', 'Wh', 'kWh', 'MWh') for w in c)
                            and (any(pv(w) for w in c) or beleg(g) and beleg(h))):
                        Z = R if wr(g) == wr(h) and (not anlage(g) and not anlage(h) or ziffer(g) and ziffer(h) and (modell(g).split()[0] == modell(h).split()[0] or all(_INDEX.match(y) for y in (name(g) + name(h)).split()))) else U
                        break
                if Z is None and not frei and all(wr(y) and not anlage(y) and not set(_kette(GG, y)) & set(G) for y in (g, h)) and (hat[g] and hat[h] or sagt(name(g)) and sagt(name(h)) and not any(name(x).startswith(name(y)) for x, y in ((g, h), (h, g)))):   # zwei Marken an einer Integration nennen ihre Werte verschieden
                    Z = R
                if Z is not None:
                    Z.setdefault(g, set()).add(h); Z.setdefault(h, set()).add(g)
    eig = {w for w, m in _WR_MARKE.items() if MA.get(m)} | {w for L in MA.values() for g in L for w in modell(g).split() + [w for w in name(g).split() if any(y.isdigit() for y in w)] if len(w) > 3 and not w.isdigit()} - _ANLAGE_NAME - set(_YAML_KEINE)   # so heissen die Wechselrichter, die schon als Geraet da sind
    kw = lambda x: (x[5] * {'Wh': 0.001, 'kWh': 1, 'MWh': 1000}[x[2]['unit_of_measurement']], 10 if x[2]['unit_of_measurement'] == 'MWh' else 2) if x[1] == 'sensor' and x[2].get('unit_of_measurement') in ('Wh', 'kWh', 'MWh') and isinstance(x[5], (int, float)) and not any(y in x[6] for y in _NETZ_WERT + ('verbrauch', 'consum', 'load', 'last ', 'haus')) else None
    kwh = lambda L: [kw(x) for x in E if L and fach(x[0])[0] in L and kw(x)]
    yaml = [x for x in E if x[1] == 'sensor' and fach(x[0]) == ('ohne:modbus', 'modbus') and x[2].get('unit_of_measurement') in ('W', 'kW', 'Wh', 'kWh', 'MWh') and pv(x[6].replace('modul', '')) and not any(w in x[6] for w in _ZWILLING_KEINER + _YAML_NIE)] if fach is not None else []   # der per Modbus-YAML ohne Geraet
    seine, ihre = ([v for v, _t in L if v >= 1000] for L in ([kw(x) for x in yaml if kw(x)], kwh({g for L in MA.values() for g in L})))   # die Gesamtstaende
    zweiter = bool(seine and ihre) and not any(abs(v - y) <= 0.1 * max(v, y) for v in seine for y in ihre)   # "Fronius Garage" neben dem Fronius: dieselbe Marke, ein anderer Gesamtstand
    MA['modbus'] = ['ohne:modbus'] if any(zweiter or not any(w in x[6] for w in eig) for x in yaml) else []
    ME = {w: kwh(L) for w, L in MA.items() if L} if sum(map(bool, MA.values())) > 1 else {}
    trifft = lambda w, w2: len({v for v, _t in ME[w] if v > 1 and any(abs(v - y) <= 0.005 * max(v, y) for y, _t in ME[w2])})
    stand = lambda w, w2: any(v >= 1000 and abs(v - y) <= max(t, u) for v, t in ME[w] for y, u in ME[w2])   # derselbe Gesamtstand: zwei Daecher stehen nie auf zwei kWh gleich, und das gilt auch morgens und wenn die Cloud ein paar Minuten spaeter kommt
    for w, w2 in ((a, b) for a in ME for b in ME if a != b):   # ZWEI_MARKEN_V1: "SG10RT Total DC power" und "Symo PV power" sind zwei Daecher, keines ist die ganze Anlage -- ausser beide zaehlen gleich viel: dann ist es einer auf zwei Wegen
        if not stand(w, w2) and min(trifft(w, w2), trifft(w2, w)) < min(2, max(1, min(len(ME[w]), len(ME[w2])))):   # sonst heute und gesamt; eine Zahl allein trifft sich auch zufaellig
            for g in MA[w]:
                U.setdefault(g, set()).update(MA[w2])
        elif stand(w, w2):
            for g in MA[w]:
                SE.setdefault(g, set()).update(MA[w2])
    T |= {g for G in J.values() for g in G if g not in R and set(_kette(GG, g)) & set(R) and any(y in w for j, w in G[g] if j < 2 for y in _NETZ_WERT) and not any(pv(w) for j, w in G[g] if j < 2)}
    return R, U, {e: w[0] for e, w in KU.items()}, T, SE


_WR_TYP = re.compile(r' (?:hms?|hmt|mi|sg|sh|sun|stp|sb|shp|gw|mic|min|mod|mid|mac|sph|spa|wit|x[13]|symo|primo|gen|h[13]|s[56]|rhi|piko|plenticore|hyd|evo|ds3|qt2|tsun|se|kh) ?\d')   # an MQTT und ESPHome heissen auch Platinen und Zaehler wie ein Typ ("wt32", "SDM630"): nur diese sind Wechselrichter
_KEIN_TYP = re.compile(r'(?<= )(?:(?:esp|eth|ebusd|shelly|sonoff|tasmota|nous|sdm|dtsu|ddsu|dds|dts|drt|sml|hichi|nodemcu|wemos|lolin|lilygo|ttgo|olimex|raspberry|pico)[a-z]*\d*[a-z0-9]*(?: \d+[a-z0-9]*)?|(?:ems|wt|em|ct|rp|sm|mm|rc|bc)(?: ?\d+[a-z0-9]*)?)(?= )')   # ... und so ein Zusatz nennt die Platine, den Zaehler oder das Modul der Heizung
_ZWILLING_G = r'(?:sg|sh|wr|nr|no|inv|inverter|wechselrichter|gera?et|gerat|device|unit|anlage|system|akku|batterie|battery|speicher|storage)'
_ZWILLING_NR = re.compile(r'^(?:%s ?)?(?:0?[2-9]|iii?)$|^(?:0?[2-9]|2nd|3rd|second|third|zweite[nrs]?|dritte[nrs]?) %s$' % (_ZWILLING_G, _ZWILLING_G))   # OHNE_GERAET_V1: ein Zusatz, der nur zaehlt: "2", "SG2", "Inverter 2", "2. WR"
_ZWILLING_KEINER = ('evcc', 'openwb', 'wallbox', 'charger', 'elwa', ' thor ', 'ohmpilot', 'heizstab', 'heat', 'warme', 'waerme', 'therm', 'vitocal', ' auto ')   # ... und so ein Geraet, das PV-Leistung nur mitliest
_ZWILLING_ERSTER = {'2nd': '1st', '3rd': '1st', 'second': 'first', 'third': 'first', 'ii': 'i', 'iii': 'i'}
_ZWILLING_NIE = re.compile(   # ... und ein Zusatz, der das Erste oder das Ganze nennt, eine andere Groesse, eine andere Zeit, einen anderen Weg derselben Zahl oder nur einen Weg des Stroms meint, kein zweites Geraet
    r'^(?:(?:%s ?)?0?1|[a-z]\w+ 0?1|(?:0?1|1st|first|erste[nrs]?) %s|(?:%s )?i)$|'
    r'^(?:(?:pv|pva|solar|solar(?:anlage|strom|energie|leistung|ertrag|erzeugung)|photovolt\w*|erzeug\w*|generat\w*|produ\w*|energie|energy|leistung|power|ertrag|yield|strom|anlage|pvanlage|plant|site|alle|all|insgesamt|overall|kombiniert|combined|komplett|beide|both|activ\w*|aktiv\w*|wirk\w*|wechselrichter|inverter|wr|system|[a-wyz]\d|'
    r'haus|house|home|load|last|netz|grid|akku|batterie|battery|speicher|storage|wallbox|auto|car|ev|e auto|elektroauto|fahrzeug|vehicle|heizstab|wa?e?rmepumpe|verbraucher|consumer|warmwasser|brauchwasser|boiler|hot water|heizung|heater|(haus|strom|netz|energie)?za?e?hler|(smart|energie|energy|power|strom|haus|netz)?meter|smart|handy|phone|tablet)(?: |$))+$|'
    r'\b(ohne|without|ex|excl\w*|exkl\w*|bis|per|pro(?= )|je|von|aus|zu[mr]?|to|from|for|fur|fuer|of|mit|with|and|und|in|out|ein|an|on|off|prognose|forecast|vorhersage|predict\w*|solcast|estimat\w*|gescha\w*|expected|erwartet|theor\w*|mo?e?glich\w*|possible|'
    r'nominal|rated|nenn\w*|health|usable|nutzbar\w*|install\w*|(?<!\d )max(?! \d)|maxim\w*|min(?! \d)|minim\w*|minuten?|mins|peak|spitze\w*|limit\w*|grenze\w*|reserve|soll\w*|ziel|target|setpoint|raw|roh\w*|delay\w*|smooth\w*|gegla\w*|filter\w*|avg|average|mittel\w*|durchschnitt\w*|mean|median|stat\w*|trend|'
    r'today|heute|gestern|yesterday|morgen|tomorrow|daily|ta?e?glich|tage?|days?|week\w*|woche\w*|month\w*|monat\w*|year\w*|jahr\w*|hour\w*|stunde\w*|total|gesamt\w*|sum|summe|lifetime|rest\w*|remaining|jetzt|now|current|aktuell\w*|live|'
    r'phase|string(?! wr)|mppt|tracker|modul\w*|panel|channel|eingang|input|output|ausgang|\d+ ?(min\w*|se[ck]\w*|std|[mhs])|(mppt|string|phase|kanal|channel|pv|dc|ac|ph|ch|ct) ?\d+|ac|dc|k?wh?|watt|kilowatt\w*|prozent|percent|import\w*|export\w*|(uberschuss|netz|pv|solar|strom)?einspeis\w*|\w*bezug|(ent|be|auf)?lad\w*|(dis)?charg\w*|'
    r'kopie|copy|test|round\w*|gerundet|positiv\w*|negativ\w*|abs\w*|invertiert\w*|inverted|inverse|corrected|korrigiert|direct|direkt\w*|eigen\w*|self|consum\w*|\w*verbrauch|bms|zellen?|cells?|'
    r'backup|notstrom|eps|clip\w*|curtail\w*|abgeregelt|sensor|template|helper|helfer|anzeige|display|card|chart|graph|dashboard|widget|influx\w*|db|calc\w*|berechnet|gemessen|measured|za?e?hler|meter|wa?e?rmepumpe|heat ?pump|wallbox|ladestation|counter|evcc\w*|openwb\w*|iobroker|openems|solaranzeige|thermi\w*|thermal|solarthermie|kollektor\w*|collector|node ?red|api|cloud|modbus|mqtt|local|lokal|portal|app|'
    r'wert|value|bereinigt|brutto|gross|netto|net|apparent|reactive|signed|unscaled|scaled|skaliert|begrenzt|previous|bisher|so far|mitternacht|midnight|nacht|verfugbar|available|potent?z?ial|anteil|savings|ersparnis|clear ?sky|ideal|real|actual|ist|tatsachlich|errechnet|simul\w*|debug|histor\w*|history|log|ui|ems|'
    r'regelung|steuerung|excess|surplus|uberschuss|frei|zusammen|glatt|tiefpass|lowpass|ema|gleitend\w*|interpol\w*|stabil|entprellt|fallback|ersatz|safe|sicher|gultig|valid|clean|fix\w*|korr\w*|vorlage|virtu\w*|proxy|spiegel|mirror|orig\w*|te?mp|duplikat|summiert|kumul\w*|cumul\w*|kwp|hochstwert|rekord|record|'
    r'optimal|erwartung|plan|planned|geplant|abweichung|differenz|difference|kompensiert|ganzzahl|int|integer|float|num\w*|register|hex|update|refresh|online|zustand|entity|vortag|vorjahr|kosten|costs?|verlust\w*|loss|losses|efficiency|energiedashboard)\b' % ((_ZWILLING_G,) * 3))


def _zwillinge(E, fach, KU, geraete=None):
    """OHNE_GERAET_V1 (24.12.2026, Gesamtpruefung P1-B43: zwei Wechselrichter per Modbus-YAML, der erste galt als die ganze Anlage), rein -> ({Entity: {ihre Zwillinge}}, {Summe: {ihre Teile}}).
    Ohne Geraet in Home Assistant sagen es nur die Namen: "Total DC power" neben "Total DC power 2" oder "SG2 Total DC power". Ein anderer Zusatz ("Shed") muss an zwei Groessen stehen (Leistung, Energie,
    Ladestand), sonst ist es ein Teil des Ganzen; was ein Helfer oder eine Vorlage aus dem anderen Wert macht, belegt keinen. Der Name ohne Zusatz ist die Summe, wenn es auch die 1 gibt oder wenn die Teile
    sie ergeben ("Ost" und "West"; bei "2" und "3" ist er der erste).
    Heissen Werte ohne Geraet genau wie die eines Geraets und einer nennt die PV oder den Wechselrichter, sind es auch zwei ("Battery level" hat auch ein Telefon); Waermepumpe, Wallbox und evcc lesen die PV nur mit.
    Sagt Home Assistant nicht, woher ein Wert kommt (YAML ohne eindeutige Kennung), und stimmen alle Zahlen ueberein, ist er eine Kopie."""
    ART = {'W': ('W', 1), 'kW': ('W', 1000), 'Wh': ('E', 0.001), 'kWh': ('E', 1), 'MWh': ('E', 1000), '%': ('%', 1)}
    eins_ = lambda z: ' '.join(_ZWILLING_ERSTER.get(w) or re.sub(r'^([a-z]*0?)[2-9]$', r'\g<1>1', re.sub('^(zwei|drit)te', 'erste', w)) for w in z.split())
    namen, wert, misst, spiel = {x[0]: x[6] for x in E}, {}, {}, {}
    GG = geraete.get('geraete') if isinstance(geraete, dict) and isinstance(geraete.get('geraete'), dict) else {}
    was = lambda g, i: _falte('%s %s %s' % (*((GG[g].get('name') or '', GG[g].get('modell') or '') if isinstance(GG.get(g), dict) else ('', '')), i))
    N, D, P, SU, S, Z = {}, {}, {}, {}, {}, {}   # {(Groesse, Name): [(Entity, Integration)]} ohne Geraet, dasselbe am Geraet, {Zusatz: [(Groesse, Entity, Zwilling, belegt es)]}
    for x in E if fach is not None else ():
        u, (g, i) = x[2].get('unit_of_measurement'), fach(x[0])
        if x[1] != 'sensor' or not isinstance(u, str) or u not in ART:
            continue
        da = isinstance(x[5], (int, float)) and not re.search(r'\b(rated|nominal|nenn\w*|max(?! \d)|maxim\w*|min(?! \d)|minim\w*|limit\w*|capacity|\w*kapazit\w*|install\w*|kwp)\b', x[6])
        wert[x[0]] = abs(x[5]) * ART[u][1] if isinstance(x[5], (int, float)) else 0   # ohne Vorzeichen: das dreht auch eine Vorlage
        if da:
            spiel[x[0]] = {'W': (0.25, 5), 'E': (0.005, 0.05), '%': (0, 5)}[ART[u][0]]   # ab da widersprechen sich zwei Zahlen: Leistungen schwanken zwischen zwei Abfragen, der Tagesertrag nicht
        if da and u != '%':
            misst[x[0]] = (300, 10) if ART[u][0] == 'W' else (3, 0.1)   # ab wann eine Summe etwas sagt, und wie genau sie stimmt
        if not str(g).startswith('ohne:') and (any(w in was(g, i) for w in ('wechselrichter', 'inverter', 'mppt', 'solarcharger', 'solar charger')) or not any(w in was(g, i) for w in _ZWILLING_KEINER)):
            D.setdefault((ART[u][0], (KU.get(x[0]) or '').strip()), []).append((x[0], g))
        elif str(g).startswith('ohne:'):
            n = x[2].get('friendly_name')   # "3.0" ist ein Wort, "power2" sind zwei
            n = _falte_name(re.sub(r'(?<=\d)[.,](?=\d)', '', n)) if isinstance(n, str) else ''
            N.setdefault((ART[u][0], ' '.join(re.sub(r'\b([a-z]{4,})([1-9])\b', r'\1 \2', n).replace(' e3 dc ', ' e3dc ').split())), []).append((x[0], i))
    gleich = lambda Q: all(abs(wert[e] - wert[y]) <= 0.005 * max(wert[e], wert[y]) for e, y in Q) and (any(e in misst and misst[e][0] > 100 and wert[e] > 0 for e, _y in Q) or len({wert[e] for e, _y in Q if e in misst and wert[e] > 0}) > 1)
    anders = lambda e, y: e in spiel and y in spiel and abs(wert[e] - wert[y]) > spiel[e][0] * max(wert[e], wert[y]) + spiel[e][1]
    zaehlt = lambda i: 1 if i in _HELFER and i != 'template' else 0
    gebaut = lambda i, k: i != k and (None if None in (i, k) else 'template' in (i, k))   # None = nicht bekannt; auch eine Vorlage ist nur eine Kopie, solange keine Zahl deutlich widerspricht

    def dazu(e, Y):
        for y in Y:
            Z.setdefault(e, set()).add(y); Z.setdefault(y, set()).add(e)
    for (a, n), L in N.items():
        w = n.split()
        for m in range(1, min(5, len(w))):
            for j in range(len(w) - m + 1):
                z = ' '.join(w[j:j + m]); B_ = N.get((a, ' '.join(w[:j] + w[j + m:])))
                T_ = N.get((a, ' '.join(w[:j] + [eins_(z)] + w[j + m:]))) if B_ and eins_(z) != z else None
                if z.isdigit() and j and re.search('[a-z]1$', w[j - 1]):   # "(epv1+2)" ist eine Summe
                    continue
                for e, i in B_ or ():
                    if T_:
                        SU.setdefault(e, set()).update(y for y, _j in L + T_)
                    else:
                        P.setdefault(z, []).extend((a, e, y, zaehlt(i) == zaehlt(k), gebaut(i, k)) for y, k in L)
    for z, L in P.items():
        kopie, wider = gleich([t[1:3] for t in L if t[4] is None]), any(anders(t[1], t[2]) for t in L if t[4])
        if any(t[3] for t in L) and _ZWILLING_NR.match(z) or len({t[0] for t in L if t[3] and not (kopie if t[4] is None else t[4] and not wider)}) > 1 and not _ZWILLING_NIE.search(z):
            for t in L:
                S.setdefault(t[1], {}).setdefault(z, set()).add(t[2])
    ja, nein = set(), set()
    for e, M in S.items():
        v, T = wert[e], [max(wert[y] for y in Y) for Y in M.values()]
        if len(T) > 1 and e in misst and min(T) > 0 and v >= misst[e][0] and not any(_ZWILLING_NR.match(z) for z in M):
            ab = abs(v - sum(T))
            (ja if ab <= 0.01 * v + misst[e][1] else nein if misst[e][0] < 100 or ab > 0.25 * v else set()).add(frozenset(M))   # Leistungen schwanken zwischen zwei Abfragen, der Tagesertrag nicht
    ganz = ja - nein
    for e, M in S.items():   # "PV Leistung" neben "PV Leistung Ost" und "PV Leistung West": ergeben die Teile sie, ist sie die Summe
        Y = set().union(*M.values())
        if frozenset(M) in ganz:
            SU.setdefault(e, set()).update(Y)
        else:
            dazu(e, Y)
    G = {}   # {Geraet: [(Entity ohne Geraet, seine)]}
    for (a, n), L in D.items():
        for y, g in L if n else ():
            G.setdefault(g, []).extend((e, y, i) for e, i in N.get((a, n), ()) if i not in _HELFER)
    for L in G.values():
        U = [t[:2] for t in L if t[2] is None]
        L = [t[:2] for t in L if t[2] is not None or not gleich(U)]
        if any(w in namen[e] for e, _y in L for w in _PV_WERT + ('wechselrichter', 'inverter')):
            for e, y in L:
                dazu(e, {y})
    return Z, SU


_ALLEIN = 'am Ger\u00e4t misst nichts sonst davon'
_HK_WORT = ('heizkreis', 'heizungskreis', 'heating circuit', 'heat circuit', 'circuit 0', 'circuit 1', 'hk', 'hk1', 'zone', 'mischer', 'mixer', 'heizkurve', 'heating curve', 'heat curve')   # HK_NAME_V1: der Wert selbst nennt seinen Heizkreis
_HK_ORT = ('haus', 'house', 'nebengeb', 'outbuilding', 'annex')   # ... oder das Haus, solange er nicht auch die Waermepumpe nennt
_WP_IM_NAMEN = re.compile(r'\b(?:\w*wa?e?rmepumpen?|heat ?pumps?|wp)\b')

_AKKU_MARKE = dict({'ksem': 'kostal'}, **dict.fromkeys(('powerwall', 'teslemetry', 'tessie', 'tesla_fleet', 'tesla_custom'), 'tesla'))   # ZWEI_AKKU_V1: derselbe Akku, die Tesla-App zaehlt ihn bis zu fuenf Punkte anders


def _wr_typ(t):
    """ZWEI_MARKEN_V1: nennt ein Name oder Modell an MQTT (gefaltet) den Typ eines Wechselrichters? Bekannte Typen immer, sonst alles, was wie einer aussieht ("PVI-6000", "EVT800"), ausser Platinen und Zaehlern:
    einen zu uebersehen waehlte still den falschen vor, einen zu viel laesst nur den Menschen waehlen."""
    return bool(_WR_TYP.search(t) or _TYP.search(_KEIN_TYP.sub(' ', t)))


def _zwei_akkus(R, K, FN, E, fach, GU, GS):
    """ZWEI_AKKU_V1 (24.12.2026: der erste Akku als Geraet, der zweite per YAML oder von einer anderen Marke -- vorgewaehlt war nur einer), aendert R: Nennen zwei Quellen (Marke, Geraet) einen Hausakku
    und liegt kein Ladestand der einen auf zwei Punkte bei einem der anderen, sind es zwei, und keiner ist der ganze; der Mensch waehlt einen oder beide. Bei zwei Wechselrichtern verschiedener
    Marken (GU) gilt das auch, wenn beide gerade gleich voll sind, bei demselben Wechselrichter auf zwei Wegen (GS) nie. Nennt die zweite Quelle ohne Geraet nur Prozent ("Akku Ziel SoC" aus einer
    Vorlage), bleibt offen, welcher der Ladestand ist; Laden und Entladen misst dann trotzdem nur einer. Der Balkonspeicher und ein Akku mit 0 %, der noch nie geladen wurde (den es nicht gibt), zaehlen nur, wenn es
    keinen anderen gibt; 0 % allein kann auch ein leerer Akku im Winter sein."""
    marke = lambda i: _AKKU_MARKE.get(i) or _wr_marke(i) or i   # zwei Wege derselben Marke (das Geraet und seine Cloud, die spaeter kommt) sind ein Akku
    wert = {x[0]: x[5] for x in E if isinstance(x[5], (int, float))}
    misst = {fach(x[0])[0] for x in E if x[1] == 'sensor' and x[2].get('unit_of_measurement') in ('W', 'kW', 'Wh', 'kWh') and any(w in x[6] for w in ('batter', 'akku', 'speicher', 'storage'))} if fach is not None else set()
    ZL = {}   # {Geraet: [Zaehlerstaende seines Akkus, ohne die des Tages]}
    for x in E if fach is not None else ():
        if x[1] == 'sensor' and x[2].get('unit_of_measurement') in ('Wh', 'kWh', 'MWh') and x[0] in wert and any(w in x[6] for w in ('batter', 'akku', 'speicher', 'storage')) and not any(w in x[6] for w in ('heut', 'today', 'tag', 'daily', 'day')):
            ZL.setdefault(fach(x[0])[0], []).append(x[5])
    nie = lambda g: bool(ZL.get(g)) and all(v == 0 for v in ZL[g])
    for k in R:
        if K[k].get('platz') != 'hausakku' or K[k].get('feld') != 'soc' or any('von evcc' in c['gruende'] for c, _kp, _nw in R[k] if c.get('vorbelegbar')):
            continue
        A = [c for c, _kp, _nw in R[k] if c.get('integration') not in _HELFER and c['entity'] in wert and (c.get('vorbelegbar')
             or _wr_marke(c.get('integration')) and 'Klasse battery' in c['gruende'] and not set(c.get('passt_nicht') or ()) - {_ALLEIN, 'nennt "min"', 'nennt "max"'})]   # "Growatt MIN 4200" ist ein Typ, keine Grenze (die hiesse: misst "max")
        nichts = [c for c in A if c.get('integration') in _BALKON_I or wert[c['entity']] <= 0 and nie(c.get('geraet'))]
        Q = {}
        for c in A:
            if c not in nichts:
                Q.setdefault((marke(c.get('integration')), c.get('geraet')), []).append(c)
        leer = {c.get('geraet') for c in nichts if not str(c.get('geraet')).startswith('ohne:')}
        for c in nichts + [c for r in R for c, _kp, _nw in R[r] if K[r].get('platz') == 'hausakku' and c.get('geraet') in leer] if Q else ():
            c['vorbelegbar'] = False
        for c in A if Q and nichts else ():
            c['da'] = True
        P = [(a, b) for a in Q for b in Q if a[0] != b[0] and any(c.get('vorbelegbar') for c in Q[a]) and b[1] not in GS.get(a[1], ())
             and (b[1] in GU.get(a[1], ()) or not any(abs(wert[x['entity']] - wert[y['entity']]) <= 2 for x in Q[a] for y in Q[b]))]
        messen = any(all(not str(g).startswith('ohne:') or g in misst for _m, g in p) for p in P)
        for r in R if P else ():
            for c, _kp, _nw in R[r] if K[r].get('platz') == 'hausakku' and not K[r].get('liste') and (r == k or messen) else ():
                summe = c.get('integration') in _HELFER and any(y in _ANLAGE_W[:3] or y in _SUMME[1:3] or y.startswith('gesamt') for w in FN[c['entity']]['eigen'] for y in w.split())   # "Akkus gesamt", selbst gebaut
                if c.get('vorbelegbar') and not summe and 'von evcc' not in c['gruende']:
                    c['vorbelegbar'] = False; c['da'] = True
                    c['passt_nicht'] = (c.get('passt_nicht') or []) + ['nur eines von mehreren']


def _kette(GG, g):
    """rein: die Geraete, ueber die g haengt (ein Kreis endet)."""
    K = []
    while isinstance(GG.get(g), dict) and GG[g].get('ueber') and GG[g]['ueber'] not in K:
        g = GG[g]['ueber']; K.append(g)
    return K


def _ganze_anlage(gd):
    """ANLAGE_GERAET_V1, rein: {Geraet: sein Eintrag im Auszug} -> das eine, das die ganze Anlage ist: die anderen haengen an ihm, oder nur es heisst so. Sonst None."""
    _w = lambda d: {y for y in _falte(d.get('name') or '').split() if not _INDEX.match(y)}
    oben = [g for g in gd if all(d.get('ueber') == g for h, d in gd.items() if h != g)] or [g for g, d in gd.items() if _w(d) & set(_ANLAGE_W) and all(_w(d) - set(_ANLAGE_W) <= _w(h) for h in gd.values())]   # Zweitpruefer 22.12.2026: "PV Anlage Garage" neben "PV Dach" ist nicht die ganze Anlage
    return oben[0] if len(oben) == 1 else None


def _anlage_vorn(L, gl, geraete):
    """ANLAGE_GERAET_V1 (22.12.2026: Anlage und Wechselrichter melden denselben Ladestand): stehen an einer Integration mehrere Geraete gleich gut da und ist genau
    eines davon die ganze Anlage, gilt sein Wert. L wird umgestellt; -> der Gleichstand, der bleibt."""
    GG = geraete.get('geraete') if isinstance(geraete, dict) and isinstance(geraete.get('geraete'), dict) else {}
    gd = {x[0].get('geraet'): GG.get(x[0].get('geraet')) for x in gl}
    if len(gd) != len(gl) or len(gl) < 2 or not all(isinstance(d, dict) for d in gd.values()) or len({x[0].get('integration') for x in gl}) != 1 or gl[0][0].get('integration') in _ALLERLEI:
        return gl
    oben = _ganze_anlage(gd)
    if oben is None:
        return gl
    x = next(x for x in gl if x[0].get('geraet') == oben)
    L.remove(x); L.insert(0, x)
    return [x]


def _nachlesen(L, R_NAMEN, FN, eig, hinten, k, richtung, liste=False, zweit=None, einzeln=False, geraete=None, summe=False, reicht=1, teil_ohne=None, gleich=None):
    """FREMD_NAMEN_V1, je Rolle nach dem ersten Lesen: (a) richtung = [Woerter der einen, Woerter der anderen Richtung]: nennt ein Wert nur eine davon und
    steht am selben Geraet (ohne Geraet: an derselben Integration) ein Wert der anderen, ist er die Haelfte eines Paars; nur die zweite allein nie. (b) traegt
    nur der Geraetename die Rolle, zaehlt das nur, wenn kein anderer Wert sie selbst nennt und am Geraet genau einer vorn ist -- sonst sagt der Name nichts. Aendert c und hinten."""
    def ab(c, grund):
        c.setdefault('passt_nicht', []).append(grund); c['vorbelegbar'] = False
        hinten[(k, c['entity'])] = (True, hinten[(k, c['entity'])][1])
    O_ = [c for c, _kp, _nw in L if c.get('vorbelegbar') and c['entity'] in (teil_ohne or {})]
    if O_:   # TEIL_OHNE_V1: "PV Leistung ohne Balkonkraftwerk" steht hinter jedem ganzen Wert; daneben nur das Balkonkraftwerk selbst: zusammen das Ganze (Liste), einzeln waehlt der Mensch
        A_ = [c for c, _kp, _nw in L if c.get('vorbelegbar') and c['entity'] not in teil_ohne]
        for o in O_:
            rest = [a for a in A_ if set((R_NAMEN[a['entity']][6] + R_NAMEN[a['entity']][7]).split()) & teil_ohne[o['entity']]]
            if len(rest) < len(A_):
                ab(o, 'nur ein Teil davon')
            elif rest and not liste:
                for c in [o] + rest:
                    c['vorbelegbar'] = False; c['da'] = True
    ort = lambda c: c.get('geraet') if c.get('geraet') and not str(c['geraet']).startswith('ohne:') else str(c.get('integration'))
    if len(richtung) == 2:
        ri = {}
        for c, _kp, _nw in L:
            y = (FN.get(c['entity']) or {}).get('eigen') or [R_NAMEN[c['entity']][6], R_NAMEN[c['entity']][7]]
            ri[c['entity']] = tuple(any(_enthaelt(w, z) for w in r for z in y) for r in richtung)
        orte = {(ort(c), ri[c['entity']]) for c, _kp, _nw in L}
        netto = any(c.get('vorbelegbar') and ri[c['entity']] in ((False, False), (True, True)) for c, _kp, _nw in L)
        for c, _kp, _nw in L:
            r = ri[c['entity']]
            if c['gruende'] and 'von evcc' in c['gruende']:
                continue
            if r == (False, True) or (r == (True, False) and (netto or (ort(c), (False, True)) in orte)):
                ab(c, 'nur eine Richtung')
    za = [(c['zustand_aus'] if 'zustand_aus' in c else -1, i) for i, (c, _kp, _nw) in enumerate(L) if c.get('vorbelegbar')]   # ZUSTAND_WAHL_V1: ein echter Melder vor jeder Zahl, dann die Reihenfolge des Katalogs
    if za:
        for c, _kp, _nw in L:
            if c.get('zustand_aus', -1) > min(za)[0] and c.get('vorbelegbar'):
                ab(c, 'ein anderer Wert sagt es genauer')
    if einzeln or summe:   # NEBENWERT_V1: derselbe eigene Name an mehreren Geraeten derselben Integration (Tagesertrag je Mikrowechselrichter mit freiem Namen)
        gl = {}
        for c, _kp, _nw in L:
            if c.get('vorbelegbar') and 'von evcc' not in c['gruende'] and c.get('geraet') and not str(c['geraet']).startswith('ohne:'):
                gl.setdefault((c.get('integration'), ((FN.get(c['entity']) or {}).get('eigen') or [''])[0]), {}).setdefault(c['geraet'], []).append(c)
        GG = geraete.get('geraete') if isinstance(geraete, dict) and isinstance(geraete.get('geraete'), dict) else {}
        gd = lambda g: GG.get(g) if isinstance(GG.get(g), dict) else {}
        for m in gl.values():
            if len(m) > 1:   # das eine Geraet, an dem alle anderen haengen (oder das eine, das sich nicht Wechselrichter nennt), ist die Anlage
                oben = [g for g in m if all(gd(h).get('ueber') == g for h in m if h != g)]
                kein = [g for g in m if not any(_enthaelt(w, _falte(gd(g).get('name') or '')) for w in _EINZEL_W)]
                if gleich and all(h in gleich.get(g, ()) for g in m for h in m if h != g):   # ZWEI_WR_V1: lauter gleichartige Wechselrichter -- keiner ist die Anlage, auch wenn der eine am anderen haengt oder anders heisst
                    for c in [y for z in m.values() for y in z] if einzeln else []:
                        ab(c, 'nur eines von mehreren')
                    continue
                if not einzeln:   # NEBENWERT_V2, eine Liste (je Wechselrichter): haengen die anderen an einem Geraet, traegt es schon ihre Summe; nennt sich nur eines nicht Wechselrichter, ist es das vielleicht -- dann waehlt der Mensch
                    if len(oben) == 1 or len(kein) == 1:
                        for c in [y for g, z in m.items() if len(oben) != 1 or g != oben[0] for y in z]:
                            ab(c, 'steckt in der Summe' if len(oben) == 1 else 'nur eines von mehreren')
                    continue
                oben = _ganze_anlage({g: gd(g) for g in m}) or (kein[0] if len(kein) == 1 else None)
                for c in [y for g, z in m.items() if g != oben for y in z]:
                    ab(c, 'nur eines von mehreren')
    if summe:   # SUMME_NAME_V1 (22.12.2026): "PV Energie heute" neben "PV Ost Energie heute" und "PV West Energie heute" ist deren Summe -- nie beides; neben nur einem ist es nicht zu sagen, dann waehlt der Mensch
        V_ = [(c, set(R_NAMEN[c['entity']][6].split() or R_NAMEN[c['entity']][7].split())) for c, _kp, _nw in L if c.get('vorbelegbar') and 'von evcc' not in c['gruende']]
        for a_, wa in V_:
            T_ = [b_ for b_, wb in V_ if wa < wb and not all(_INDEX.match(y) for y in wb - wa)]
            for b_ in T_:
                if b_.get('vorbelegbar'):
                    ab(b_, 'steckt in der Summe')
            if len(T_) == 1:
                ab(a_, 'nur eines von mehreren')
    if liste:   # SUMME_PHASE_V1 (22.12.2026, Wechselrichter mit L1, L2, L3 und Summe): neben der Summe zaehlen ihre Teile nicht noch einmal
        S_ = {}
        for c, _kp, _nw in L:
            if c.get('vorbelegbar') and 'von evcc' not in c['gruende']:
                voll = [z for y in R_NAMEN[c['entity']][6].split() or R_NAMEN[c['entity']][7].split() for z in ((y[:6], y[6:]) if y.startswith('gesamt') and len(y) > 9 else (y,))]   # Gesamtleistung = gesamt + leistung
                dn = ((FN.get(c['entity']) or {}).get('geraet') or [''])[0].split()
                w = voll[len(dn):] if dn and voll[:len(dn)] == dn else voll   # die Zahl im Namen des Geraets (Symo 10.0) zaehlt nichts
                nur = lambda L_: tuple(y for y in L_ if y not in _SUMME and not _INDEX.match(y) and y != 'phase')
                S_.setdefault((c.get('geraet') or c.get('integration'), nur(w)), []).append((c, bool(set(w) & set(_SUMME)), any(_INDEX.match(y) for y in w), ' '.join([''] + w + [''])))
                S_.setdefault(('Helfer', nur(voll)), []).append((c, bool(set(voll) & set(_SUMME)) and c.get('integration') in _HELFER, any(_INDEX.match(y) for y in voll), ' '.join([''] + voll + [''])))   # die selbst gebaute Summe ueber mehrere Geraete
        for (wo, kern_), M in S_.items():
            if wo == 'Helfer' and not any(s and not i for _c, s, i, _w in M):
                continue
            je_ = bool(M[0][0].get('geraet')) and wo == M[0][0]['geraet'] and not str(wo).startswith('ohne:') and {'1', '2'} <= {y for _c, _s, i, w in M if i for y in w.split()}   # ZWEI_WR_V1: "Today Production" und "Today Production 1" bis "4" an einem Geraet
            ganz = [c for c, s, i, _w in M if s and not i] or ([c for c, _s, i, _w in M if not i] if je_ or all(_PHASE.search(w) or _KANAL.search(w) for _c, _s, i, w in M if i) else [])
            for c, _s, i, _w in M if ganz else ():
                if i:
                    ab(c, 'steckt in der Summe')
            if wo != 'Helfer' and any(not i for _c, _s, i, _w in M):   # SUMME_TEILE_V1 (Nachmessung 22.12.2026, Waermepumpe mit Total, Heizen, Warmwasser): "X gesamt" oder "X" am selben Geraet traegt auch "X Heizen"; "X" neben nur einem ist nicht zu sagen, dann waehlt der Mensch
                T_ = [c for (wo2, w2), M2 in S_.items() if wo2 == wo and set(kern_) < set(w2) for c, _s, _i, _x in M2]
                for c in T_ if len(T_) != 1 or any(s for _c, s, _i, _w in M) else T_ + [c for c, _s, _i, _w in M]:
                    ab(c, 'steckt in der Summe' if c in T_ else 'nur eines von mehreren')
    if einzeln and zweit is not None:   # TEIL_ANDERSWO_V1 (22.12.2026, drei Wechselrichter und ein Balkonspeicher): messen Geraete einer anderen Integration je einen Teil derselben Groesse, ist dieser Wert nicht die ganze Anlage -- der Mensch waehlt
        teile_ = {c.get('integration') for c, _kp, nw in L if c.get('passt_nicht') == ['nur eines von mehreren'] and nw >= reicht}
        for c, _kp, _nw in L:
            if c.get('passt_nicht') == ['nur eines von mehreren'] and _nw >= reicht:
                c['da'] = True   # da: es gibt den Teil, nur nicht, welcher Wert es ist
            if c.get('vorbelegbar') and teile_ - {c.get('integration')} and c.get('integration') not in _HELFER and not {'von evcc', 'bekannte Quelle', GENAU} & set(c['gruende']):
                c['vorbelegbar'] = False; c['da'] = True
    zweit = zweit or {}
    if any(not zweit.get(c['entity']) and not [y for y in c.get('passt_nicht') or [] if y not in ('nur eines von mehreren', 'nur ein Diagnosewert')] and zweit for c, _kp, _nw in L):   # NEBENWERT_V1: ein anderer nennt es selbst
        for c, _kp, _nw in L:
            if zweit.get(c['entity']) and c.get('vorbelegbar') and 'von evcc' not in c['gruende'] and GENAU not in c['gruende']:
                ab(c, 'ein anderer Wert sagt es genauer')
    selbst = any(c.get('vorbelegbar') and eig.get((k, c['entity']), 0) for c, _kp, _nw in L)   # einer sagt es selbst: dann traegt kein anderer die Rolle nur ueber sein Geraet
    for c, _kp, _nw in ([] if liste else L):   # eine Liste darf mehrere Werte eines Geraets tragen (Heizen und Warmwasser einer Waermepumpe)
        eid = c['entity']
        if not c.get('vorbelegbar') or eig.get((k, eid), 0) >= sum(1 for g in c['gruende'] if ' nennt ' in g):
            continue
        if selbst and not eig.get((k, eid), 0):
            c['vorbelegbar'] = False
            continue
        gleich = [d for d, _a, _b in L if d is not c and d.get('geraet') == c.get('geraet') and not d.get('passt_nicht')
                  and (len(d['gruende']), eig.get((k, d['entity']), 0)) >= (len(c['gruende']), eig.get((k, eid), 0))]
        if gleich:
            c['vorbelegbar'] = False


_MERKEN = threading.local()
_SUCHE = []   # SUCHE_MERKEN_V1: die letzten Suchen [(ganz, gestalt, Zeit der Rechnung, Ergebnis)], die zuletzt gebrauchte zuerst
SUCHE_S, SUCHE_N = 300, 4
_SUCHE_AT = ('friendly_name', 'unit_of_measurement', 'device_class', 'state_class', 'options')   # mehr liest die Suche nicht von einem Zustand (dazu die Zusatzangabe aus norm.attribut_von)
_SUCHE_LEISTUNG = ('W', 'kW', 'MW', 'mW', 'GW')


@contextlib.contextmanager
def kandidaten_merken(lange=0):
    """VORSCHLAG_FLOTT_V1 (22.12.2026): im Block rechnet _kandidaten fuer dieselben Objekte zustaende und geraete nur einmal -- die Einrichtung fragt je Seite dreimal
    dasselbe (vorschlag, vorschlag_geraete, vorschlag). Jeder Aufrufer bekommt eigene Kopien. Bedingung: zustaende, geraete, Katalog und die Schalter
    dieser Datei (FREMD_NAMEN) aendern sich im Block nicht. Je Faden; verschachtelt gilt der aeussere Block.
    lange (SUCHE_MERKEN_V1): auch ueber den Block hinaus, nach dem Inhalt statt nach dem Objekt (_suche_lange); so viele Sekunden, wenn sich nur Zahlen bewegt haben. Nur, wo ein
    Faden zugleich rechnet."""
    if getattr(_MERKEN, 'd', None) is not None:
        yield
        return
    _MERKEN.d = {}
    _MERKEN.lange = lange
    try:
        yield
    finally:
        _MERKEN.d = None


def _suche_inhalt(zustaende, geraete, ohne_fach):
    """SUCHE_MERKEN_V1, rein: -> (gestalt, ganz), zwei Pruefsummen ueber alles, was _kandidaten_rechnen liest. ganz: mit jedem Messwert. gestalt: ohne die Zahlen, aber mit dem, was an
    ihnen haengt -- ob es eine Zahl ist, ob ein Wert fehlt und in welchen Bereichen des Katalogs er liegt (ausser bei Leistungen: die wechseln staendig ihr Vorzeichen)."""
    KAT = katalog()
    K = KAT['eintraege']
    bekannt = {x.lower() for e in K.values() if isinstance(e, dict) and isinstance(e.get('zustand_text'), dict) for x in e['zustand_text'].get('bekannt') or ()}
    grenzen = {}

    def lage(x, u):
        if u in _SUCHE_LEISTUNG:
            return None
        if u not in grenzen:
            G_ = {}
            for k, e in K.items():
                b = e.get('bereich') if isinstance(e, dict) and e.get('gruppe') == 'rolle' else None
                if e.get('einheit') is not None and isinstance(b, list) and len(b) == 2:
                    um = None if _einheit(u) == _einheit(e['einheit']) else norm_umrechenbar(k, u, e)
                    if um is not None or _einheit(u) == _einheit(e['einheit']):
                        G_[(e['einheit'], tuple(b))] = um
            grenzen[u] = [(um, b) for (_e, b), um in G_.items()]
        return [(b[0] is not None and w < b[0], b[1] is not None and w > b[1], b[1] is not None and -w > b[1]) for um, b in grenzen[u] for w in [um(x) if um is not None else x]]

    def lesen(st, u):
        if st is None or str(st) in _TOT:
            return str(st)
        try:
            x = float(str(st))
        except ValueError:
            return str(st).strip().lower() if str(st).strip().lower() in bekannt else 'text'
        return lage(x, u if isinstance(u, str) else None) if math.isfinite(x) else 'text'
    L, W = [], []
    grad = temperatur_einheit(zustaende)
    for eid in sorted(x for x in zustaende if isinstance(x, str)):
        s = zustaende[eid]
        if not isinstance(s, dict):
            L.append((eid, None))
            continue
        at = s.get('attributes') if isinstance(s.get('attributes'), dict) else {}
        a = _norm.attribut_von(eid) if _norm is not None else None
        L.append((eid, [at.get(n) for n in _SUCHE_AT], lesen(s.get('state'), at.get('unit_of_measurement')), lesen(at.get(a), grad) if a else None))
        W.append((s.get('state'), at.get(a) if a else None))
    summe = lambda *x: hashlib.md5(json.dumps(x, sort_keys=True, default=repr).encode('utf-8', 'surrogatepass')).hexdigest()
    G = {k: v for k, v in geraete.items() if k != 'um'} if isinstance(geraete, dict) else geraete
    gestalt = summe(L, G, KAT, ohne_fach, grad, [FREMD_NAMEN, NORM, NORM_KANDIDATEN, ZUSTAND_TEXT, _norm is not None and _norm.ATTRIBUT])
    return gestalt, summe(gestalt, W)


def _suche_lange(zustaende, fach, geraete, lange):
    """SUCHE_MERKEN_V1 (26.12.2026, "wieso steht im Einstellungsmenue so oft ein Moment"): dieselbe Suche ueber alle Werte des Hauses lief bei jedem Klick neu. -> pickle.
    Mit genau denselben Zustaenden gilt sie weiter; haben sich nur Zahlen bewegt, hoechstens lange Sekunden seit der Rechnung (auch, wenn an den Zahlen eine Vorwahl haengt: zwei Zaehler mit demselben Stand). Ein neues oder umbenanntes Geraet, eine andere Einheit, ein Wert, der
    fehlt oder wieder da ist, rechnet sofort neu. Gemerkt wird nur, was zur Wahl steht: jede Eingabe prueft der Aufrufer weiter am Zustand von jetzt."""
    gestalt, ganz = _suche_inhalt(zustaende, geraete, fach is None)
    jetzt = time.monotonic()
    x = next((x for x in _SUCHE if x[0] == ganz), None) or next((x for x in _SUCHE if x[1] == gestalt and 0 <= jetzt - x[2] < lange), None)
    x = x or (ganz, gestalt, jetzt, pickle.dumps(_kandidaten_rechnen(zustaende, fach, geraete), pickle.HIGHEST_PROTOCOL))
    _SUCHE[:] = ([x] + [y for y in _SUCHE if y[0] != x[0]])[:SUCHE_N]
    return x[3]


def _kandidaten(zustaende, fach=None, geraete=None):
    """Wie _kandidaten_rechnen; in kandidaten_merken() je (zustaende, geraete) nur einmal gerechnet."""
    d = getattr(_MERKEN, 'd', None)
    if d is None:
        return _kandidaten_rechnen(zustaende, fach, geraete)
    k = (id(zustaende), id(geraete), fach is None)
    if k not in d:
        lange = getattr(_MERKEN, 'lange', 0)
        d[k] = (zustaende, geraete, pickle.dumps(_kandidaten_rechnen(zustaende, fach, geraete), pickle.HIGHEST_PROTOCOL) if not lange else _suche_lange(zustaende, fach, geraete, lange))   # die Objekte bleiben gehalten: ihre id gilt weiter
    return pickle.loads(d[k][2])


ATTRIBUT_VOR = {'ww.oben_c': 'water_heater'}   # ATTRIBUT_V1: vorgewaehlt wird nur hier -- ein water_heater ist von Home Assistant aus der Warmwasserspeicher; ein climate sagt nie, ob es Raum, Vorlauf oder Auto ist
_ATTRIBUT_GEGEN = ('durchlauferhitzer', 'tankless', 'instantaneous', 'wasserkocher', 'kettle', 'teekocher', 'kaffee', 'coffee', 'pool', 'whirlpool', 'spa', 'hot tub', 'jacuzzi', 'aquarium', 'puffer', 'pufferspeicher', 'buffer',
                   'heizkreis', 'heating circuit', 'central heating', 'space heating', 'fussbodenheizung', 'underfloor')
_ATTRIBUT_NICHT = ('incomfort',)   # ihr water_heater zeigt ausserhalb des Zapfens das Heizungswasser


def _attribut_dazu(R, zustaende, fach, geraete):
    """ATTRIBUT_V1 (22.12.2026, fuenf fremde Haeuser: die Temperatur des Boilers gibt es nur an water_heater.*): Entities, deren Temperatur nur eine Zusatzangabe ist, als
    Kandidaten der Temperatur-Lese-Rollen -- hinter jedem Sensor, der die Rolle selbst nennt, vor denen, die sie nicht nennen. Vorgewaehlt nur nach ATTRIBUT_VOR, wenn
    kein Sensor sie nennt und genau ein solches Geraet da ist. Aendert R."""
    if not NORM_KANDIDATEN or not NORM or _norm is None:
        return
    K, E = katalog()['eintraege'], []
    u = temperatur_einheit(zustaende)
    for eid in sorted(x for x in zustaende if isinstance(x, str)):
        a = _norm.attribut_von(eid)
        z = _norm.attribut_sicht(zustaende[eid], a, u) if a and _EID.match(eid) else None
        if not isinstance(z, dict) or z.get('state') is None:   # ohne Zusatzangabe misst sie nichts
            continue
        try:
            x = float(z['state'])
            x = x if math.isfinite(x) else None
        except ValueError:
            x = None
        if x is None and z['state'] not in _TOT:
            continue
        n = z['attributes'].get('friendly_name')
        E.append((eid, eid.split('.', 1)[0], z['attributes'], x is None, str(z['state']), x, _falte_name(n) if isinstance(n, str) else ' ', _falte_name(eid.split('.', 1)[1])))
    if not E:
        return
    FN = _eigen(E, geraete) if FREMD_NAMEN else {}
    for k, L in R.items():
        e = K[k]
        if attribut_form(k, E[0][0], zustaende, e) is None:
            continue
        b, gr_ = e.get('bereich'), _begriffe(e)
        gegen_ = _gruppen(e.get('gegen_woerter')) + _gruppen(e.get('gegen_groesse')) + _gruppen(e.get('geraet_nie'))
        N = []
        for eid, d, at, tot, st, x, name, kennung in E:
            um_ = norm_umrechenbar(k, u, e)
            w = um_(x) if um_ is not None and x is not None else x
            if w is not None and isinstance(b, list) and len(b) == 2 and ((b[0] is not None and w < b[0]) or (b[1] is not None and w > b[1])):
                continue
            ger, integ = fach(eid) if fach is not None else (None, None)
            T = [name, kennung] + list((FN.get(eid) or {}).get('geraet') or ()) + ([' warmwasser '] if d == 'water_heater' else [])
            g = ['Name nennt "%s"' % y.lstrip('*') for y in (next((w_ for w_ in gruppe if any(_nennt(w_, t) for t in T)), None) for gruppe in gr_) if y]
            pn = ['nennt "%s"' % y for y in (next((w_ for w_ in gruppe if any(_enthaelt(w_, t) for t in T)), None) for gruppe in gegen_) if y]
            pn += ['ohne "%s"' % gruppe[0] for gruppe in _gruppen(e.get('muss_woerter')) if not any(_enthaelt(w_, t) for w_ in gruppe for t in T)]
            if ATTRIBUT_VOR.get(k) == d and (integ in _ATTRIBUT_NICHT or any(_enthaelt(w_, t) for w_ in _ATTRIBUT_GEGEN for t in T)) or integ in (e.get('gegen_integration') or ()):
                pn.append('ein anderes Ger\u00e4t')
            c = {'entity': eid, 'gruende': g, 'vermerk': ('ohne Wert (%s)' % st) if tot else None, 'attribut': True, 'vorbelegbar': False}
            if pn:
                c['passt_nicht'] = pn
            if fach is not None:
                c['geraet'], c['integration'] = ger, integ
            N.append((c, True, len(g)))
        gut = [i for i, (c, _kp, nw) in enumerate(L) if c.get('vorbelegbar') or nw and not c.get('passt_nicht')]
        V = [c for c, _kp, nw in N if nw and not c.get('passt_nicht')]
        if k in ATTRIBUT_VOR and not gut and len(V) == 1 and V[0]['entity'].startswith(ATTRIBUT_VOR[k] + '.') and not V[0]['vermerk']:
            V[0]['vorbelegbar'] = True
        i = gut[-1] + 1 if gut else 0
        L[i:i] = [x for x in N if x[2] and not x[0].get('passt_nicht')]
        L += [x for x in N if not (x[2] and not x[0].get('passt_nicht'))]


def _kandidaten_rechnen(zustaende, fach=None, geraete=None):
    """ANLAGE_V6: der Rechenkern von vorschlag() -- {schluessel: [(kandidat, klasse_passt, n_woerter), ...]}, sortiert wie dort.
    klasse_passt: jede Klasse, die der Katalog fuer die Rolle nennt, traegt die Entity (ohne Angabe im Katalog: ja)."""
    K = katalog()['eintraege']
    fest = {x for e in K.values() if e.get('gruppe') in _FEST for x in (e.get('eid'), e.get('eid_app')) if isinstance(x, str)}   # URLAUB_ALLE_V1: eid_app = das Feld, das die Integration selbst anlegt
    E = []
    for eid in sorted(x for x in zustaende if isinstance(x, str)):
        s = zustaende[eid]
        if not _EID.match(eid) or not isinstance(s, dict) or eid in fest:
            continue
        at = s.get('attributes')
        at = at if isinstance(at, dict) else {}
        st = s.get('state')
        tot = st is None or str(st) in _TOT
        x = None
        if not tot:
            try:
                x = float(str(st))
                x = x if math.isfinite(x) else None
            except (TypeError, ValueError):
                x = None
        name = at.get('friendly_name')
        E.append((eid, eid.split('.', 1)[0], at, tot, str(st), x, _falte_name(name) if isinstance(name, str) else ' ', _falte_name(eid.split('.', 1)[1])))
    FN = _eigen(E, geraete) if FREMD_NAMEN else {}   # FREMD_NAMEN_V1
    OH, OH_X = _teil_ohne(E) if FREMD_NAMEN else ({}, set())   # TEIL_OHNE_V1
    UM = _umfeld(E, FN, fach) if FREMD_NAMEN else {}
    UI = {}   # NEBENWERT_V1: dasselbe je Integration (Akku und Wechselrichter sind oft zwei Geraete)
    for x in (E if FREMD_NAMEN and fach is not None else []):
        if x[2].get('unit_of_measurement') in ('W', 'kW') and fach(x[0])[1]:
            UI.setdefault(fach(x[0])[1], []).append((x[0], True, FN[x[0]]['eigen'] + FN[x[0]]['geraet'][:3]))
        elif x[2].get('unit_of_measurement') == '%' and fach(x[0])[1] and (x[2].get('device_class') == 'battery' or any(_enthaelt(w, y) for w in _LADESTAND for y in FN[x[0]]['eigen'])):
            UI.setdefault(fach(x[0])[1], []).append((x[0], True, [_falte(_LADESTAND[0])]))   # NEBENWERT_V2: ein Ladestand an derselben Integration ist ein Akku, wie er auch heisst
    GL, GU, KU, GT, GS = _gleiche(E, FN, fach, geraete) if FREMD_NAMEN else ({}, {}, {}, set(), {})   # ZWEI_WR_V1
    eig = {}   # FREMD_NAMEN_V1: (Rolle, Entity) -> Woerter, die der Wert selbst nennt (nicht nur sein Geraet) -- Reihenfolge bei gleich vielen Gruenden
    dk = {}   # ANLAGE_V9: (Rolle, Entity) -> Deckung, nur fuer die Reihenfolge
    RG_ = katalog().get('hilfe_regeln') if isinstance(katalog().get('hilfe_regeln'), dict) else {}   # RANKING_V1
    hinten = {}   # RANKING_V1: (Rolle, Entity) -> (passt nicht, ohne Wert) -- nach hinten
    zahl = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool)
    TX = {}   # VORSCHLAG_FLOTT_V1: je Entity ihre gefalteten Texte in einem -- ein Suchwort traegt nur a-z, 0-9 und Leerzeichen, trifft also nie ueber den Zeilenwechsel
    R = {}
    for k, e in sorted(K.items()):
        if e.get('gruppe') != 'rolle' or (isinstance(e.get('entfaellt'), str) and e['entfaellt'].strip()):
            continue
        dom = e['domain'] if isinstance(e.get('domain'), list) else []   # ein Text waere ein Teilstring-Vergleich (pruefe_hinweise meldet ihn)
        soll = e.get('einheit')
        b = e.get('bereich')
        b = b if soll is not None and isinstance(b, list) and len(b) == 2 and all(y is None or zahl(y) for y in b) else None
        kl = e.get('klasse') if isinstance(e.get('klasse'), dict) else {}
        beg = _begriffe(e)
        art_ = e['hilfe'].get('art') if isinstance(e.get('hilfe'), dict) else None
        rg_ = RG_.get(art_) if isinstance(art_, str) else None   # RANKING_V1: Regeln je Art der Rolle (ZWEIT_V1: kaputte Art oder Regel wirft nicht)
        rg_ = rg_ if isinstance(rg_, dict) else {}
        eigen_ = [_falte(x) for gruppe in beg for x in gruppe]   # ZWEIT_V1: ein Gegenwort der Art, das ein eigenes Wort der Rolle trifft, gilt fuer sie nicht
        gegen_ = _gruppen(e.get('gegen_woerter')) + [w for w in _gruppen(rg_.get('gegen')) if not any(_enthaelt(x, y) for x in w for y in eigen_)]
        muss_ = _gruppen(rg_.get('muss')) + _gruppen(e.get('muss_woerter'))
        kb_ = [_falte(x).strip() for x in (e.get('bekannt') if isinstance(e.get('bekannt'), list) else []) if isinstance(x, str) and _falte(x).strip()]   # PROGNOSE_QUELLEN_V1
        ki_ = [x for x in (e.get('bekannt_integration') if isinstance(e.get('bekannt_integration'), list) else []) if isinstance(x, str)]
        kbt = lambda kn: any(re.search(r' %s(?: \d+)? $' % re.escape(x), kn) for x in kb_)
        # ZWEIT_V1: der Schluessel allein beweist nichts (ein Ist-Zaehler heisst auch ..._energy_production_today); Quelle bekannt nur mit Registry und
        # einer Integration aus bekannt_integration -- sonst muss der Name die Art tragen (Prognose-Wort) wie bei jedem anderen Kandidaten
        kbq = lambda eid, kn: kbt(kn) and (fach is None or not ki_ or fach(eid)[1] in ki_)
        kbi = lambda eid: fach is not None and fach(eid)[1] in ki_
        dach_ = bool(kb_) and not e.get('liste') and sum(1 for y in E if y[1] in dom and kbq(y[0], y[7])) > 1   # mehrere Daecher derselben Quelle: keins ist die Summe
        gr_ = _gruppen(e.get('gegen_groesse')) if FREMD_NAMEN else []   # FREMD_NAMEN_V1: Woerter einer anderen Messgroesse im eigenen Namen des Werts
        einzeln_ = FREMD_NAMEN and not e.get('liste') and soll in _MESS_EINHEIT and art_ in _MESS_ART   # FREMD_NAMEN_V1: diese Rolle ist die Summe, nie ein Teil, nie ein Diagnosewert
        zi_ = e.get('bekannt_je') if FREMD_NAMEN and isinstance(e.get('bekannt_je'), dict) else {}
        fi_ = e.get('gegen_je') if FREMD_NAMEN and isinstance(e.get('gegen_je'), dict) else {}
        ri_ = _gruppen(e.get('richtung')) if FREMD_NAMEN else []
        gb_ = _gruppen(e.get('geraet_braucht')) if FREMD_NAMEN else []   # FREMD_NAMEN_V1: am selben Geraet misst ein anderer Wert (Leistung/Energie) genau das (ein Heizkoerper-Thermostat hat auch eine Batterie in %)
        gn_ = _gruppen(e.get('geraet_nie')) if FREMD_NAMEN else []       # ... und das haengt nie an ihm (Kilometerstand: ein Auto)
        gd_ = _gruppen(e.get('geraet_doch')) if FREMD_NAMEN else []
        ed_ = _gruppen(e.get('eindeutig')) if FREMD_NAMEN else []   # FREMD_NAMEN_V1: nennt der Wert selbst eines davon (SoC) und passt die Klasse oder nennt er auch die erste Wortgruppe (Hausakku SoC), braucht es geraet_braucht nicht
        op_ = [x for w in _gruppen([e['auswahl_braucht']] if isinstance(e.get('auswahl_braucht'), str) else []) for x in w] if FREMD_NAMEN else []   # AUSWAHL_PASST_V1
        in_ = e.get('gegen_integration') if FREMD_NAMEN and isinstance(e.get('gegen_integration'), list) else []
        reicht_ = e['genuegt'] if isinstance(e.get('genuegt'), int) and not isinstance(e.get('genuegt'), bool) else len(beg)
        lade_ = [' ' + _falte(x[1:]).strip() + ' ' for y in K.values() if isinstance(y, dict) and isinstance(y.get('evcc'), list) for x in y['evcc'] if isinstance(x, str) and x.startswith('*')]   # LADEPUNKT_V1
        ev_ = []   # EVCC_ZUERST_V1; ZWEIT_V1: Werte der Anlage nur genau (Schluessel grid_power), '*schluessel' je Ladepunkt (sensor.evcc_<ladepunkt>_charge_power)
        for x in (e.get('evcc') if isinstance(e.get('evcc'), list) else []):
            if isinstance(x, str) and _falte(x).strip():
                ev_.append((x.strip().startswith('*'), ' ' + _falte(x).strip() + ' '))
        L = []; nb_ = {}
        for eid, d, at, tot, st, x, name, kennung in E:
            za_ = zustand_aus(at.get('unit_of_measurement'), e) if d == 'sensor' and 'zustand_aus' in e else None   # ZUSTAND_WAHL_V1
            if za_ is not None and x is None and not tot:
                za_ = None
            zt_ = zustand_text({'state': st, 'attributes': at}, e) if d == 'sensor' and 'zustand_text' in e and za_ is None else None   # ZUSTAND_TEXT_V1
            if zt_ is not None and 'sonst' in e['zustand_text']:   # KUEHLT_TEXT_V1: "cooling" sagt auch das Klimageraet
                if not _an_waermepumpe(eid, name, kennung, FN, UM, fach): zt_ = None
            elif zt_ is not None and not any(_enthaelt(w, _falte(y)) for w in ('heating', 'heizen', 'heat', 'dhw', 'warmwasser', 'defrost') for y in (zt_[0]['an_wenn_text'] if isinstance(at.get('options'), list) else [st])) and not any(_nennt(w, y) for gr in beg for w in gr for y in (name, kennung)):
                zt_ = None   # "running" sagt auch die Spuelmaschine: zur Wahl steht, wer Heizen nennt oder den Verdichter im Namen traegt
            if d not in dom and za_ is None and zt_ is None:
                continue
            um_ = None
            minus_ = False   # RICHTUNG_V1: ein Zaehler, der andersherum zaehlt, steht zur Wahl, vorgewaehlt wird er nie
            if soll is not None:
                if _einheit(at.get('unit_of_measurement')) != _einheit(soll):   # EVCC_ZUERST_V1
                    um_ = norm_umrechenbar(k, at.get('unit_of_measurement'), e) if NORM_KANDIDATEN else None   # NORM_EINRICHTUNG_V1
                    if um_ is None and e.get('art') == 'verbraucher' and soll == 'W' and at.get('unit_of_measurement') in ('kW', 'MW'):   # MESSUNG_KW_V1: ohne Form, jeder Leser rechnet selbst um
                        um_ = lambda x_, f_={'kW': 1000.0, 'MW': 1e6}[at.get('unit_of_measurement')]: x_ * f_
                    if um_ is None:
                        continue
                    x = um_(x) if x is not None else None
                if not tot:
                    if x is None:
                        continue
                    if b and ((b[0] is not None and x < b[0]) or (b[1] is not None and x > b[1])):
                        if k not in UMDREHBAR or x >= 0 or (b[1] is not None and -x > b[1]):
                            continue
                        minus_ = True
            g = []
            kp = True
            for n, wort in (('device_class', 'Klasse'), ('state_class', 'Zaehlweise')):
                if isinstance(kl.get(n), str):
                    if at.get(n) == kl[n]:
                        g.append('%s %s' % (wort, kl[n]))
                    else:
                        kp = False
            nw = ne_ = 0
            fn = FN.get(eid) or {'eigen': [name, kennung], 'geraet': [], 'diagnose': False, 'teil': False}
            if eid not in TX:   # VORSCHLAG_FLOTT_V1
                TX[eid] = tuple('\n'.join(y) for y in (fn['eigen'], fn['geraet'], [name, kennung], [name, kennung] + (fn['eigen'][2:] + fn['geraet'][3:] if FREMD_NAMEN else [])))
            t_eig, t_ger, t_nk, t_alle = TX[eid]
            erste_ = False   # FREMD_NAMEN_V1: der Wert selbst nennt die erste Wortgruppe der Rolle (was er ist)
            for i_, gruppe in enumerate(beg):
                treffer = next((('Name', w) for w in gruppe if _nennt(w, name)), None) or next((('Kennung', w) for w in gruppe if _nennt(w, kennung)), None)
                if not treffer and FREMD_NAMEN:
                    treffer = next((('Kennung', w) for w in gruppe if _nennt(w, t_eig)), None) or next((('Ger\u00e4t', w) for w in gruppe if _nennt(w, t_ger)), None)
                if treffer:
                    g.append('%s nennt "%s"' % (treffer[0], treffer[1].lstrip('*'))); nw += 1
                    if any(_nennt(w, t_eig) for w in gruppe):
                        ne_ += 1; erste_ = erste_ or i_ == 0
            c = {'entity': eid, 'gruende': g, 'vermerk': ('ohne Wert (%s)' % st) if tot else None}
            if um_ is not None:   # NORM_EINRICHTUNG_V1: die Einrichtung rechnet still um (normierung im Entwurf) -- kein Grund, nur ein Vermerk
                c['umrechnung'] = 'rechnet %s in %s um' % (at.get('unit_of_measurement'), soll)
            if za_ is not None:   # ZUSTAND_WAHL_V1
                c['umrechnung'] = 'l\u00e4uft, wenn \u00fcber %s %s' % (('%s' % za_[0]['an_wenn']['wert']).replace('.', ','), za_[0].get('einheit') or at.get('unit_of_measurement'))
                c['zustand_aus'] = za_[1]
            if zt_ is not None:   # ZUSTAND_TEXT_V1
                c['umrechnung'] = 'l\u00e4uft bei: %s' % ', '.join(zt_[0]['an_wenn_text'][:8])
                c['zustand_aus'] = len(e.get('zustand_aus') or ())   # nach jeder Zahl
                if len(zt_[0]['an_wenn_text']) > 1 and isinstance(at.get('options'), list) and any(y in x.lower() for y in ('heat', 'heiz') for x in zt_[0]['an_wenn_text']) and not any(_enthaelt(w, y) for w in _TEXT_NEBEN for y in (name, kennung)) and _an_waermepumpe(eid, name, kennung, FN, UM, fach):   # steht damit oben zur Wahl; vorgewaehlt nur, wenn sein Name den Verdichter nennt
                    g.append(TEXT_HEIZT)
            ev = kennung.startswith(' evcc ') and any((kennung.endswith(x) and len(kennung) > len(x) + 5) if lp else kennung == ' evcc' + x for lp, x in ev_)   # EVCC_ZUERST_V1
            if ev and fach is not None and fach(eid)[1] not in ('evcc_intg', '-', None):
                ev = False   # mit Registry: nur, wenn die Entity wirklich von der evcc-Integration kommt (oder ohne Registry-Eintrag)
            if ev:
                g.append('von evcc'); nw += 1
            kb = kbq(eid, kennung) and not dach_   # PROGNOSE_QUELLEN_V1: fester Schluessel einer verbreiteten Integration (auch _2, _3 je Dach)
            if kb:
                g.append('bekannte Quelle'); nw += 1
            gg_ = [w[0] for w in gegen_ if any(_enthaelt(x, t_nk) for x in w)]   # RANKING_V1
            if za_ is not None and za_[0].get('einheit') and 'sonst_aus' in e:   # LAEUFT_AUS_LEISTUNG_V1: eine Leistung muss zu diesem Geraet gehoeren (der Kompressor in der Werkstatt ist keine Waermepumpe)
                sm_ = _gruppen(K[e['sonst_aus']].get('muss_woerter')) if isinstance(K.get(e['sonst_aus']), dict) else []
            else:
                sm_ = []
            mf_ = [w[0] for w in sm_ + (_gruppen(e.get('muss_woerter')) if kb and kbi(eid) else muss_) if not any(_enthaelt(x, t_alle) for x in w)]   # die bekannte Integration ist die Art
            pn_ = ['nennt "%s"' % x for x in gg_] + ['ohne "%s"' % x for x in mf_]
            if eid in OH_X:   # TEIL_OHNE_V1: den ganzen Wert gibt es auch
                pn_.append('nur ein Teil davon')
            if FREMD_NAMEN and not ev:   # FREMD_NAMEN_V1
                i__ = fach(eid)[1] if fach is not None else None
                selbst_ = [y.strip() for y in fn['eigen'] if y.strip()]
                genau_ = not kb and any(x in selbst_ for x in (_falte(y).strip() for y in (zi_.get(i__) or []) if isinstance(y, str)))
                if genau_:   # der Hersteller misst genau das (Zaehler am Hausanschluss)
                    g.append(GENAU); nw += 1; ne_ += 1; erste_ = True
                    pn_ = [x for x in pn_ if not x.startswith('ohne ')]
                pn_ += ['misst "%s"' % w[0].lstrip('*') for w in gr_ if any(_enthaelt(x, t_eig) or not erste_ and _enthaelt(x, t_ger) for x in w)]
                if any(x in selbst_ for x in (_falte(y).strip() for y in (fi_.get(i__) or []) if isinstance(y, str))):
                    pn_.append('misst bei diesem Hersteller etwas anderes')
                if einzeln_ and fn['teil']:
                    pn_.append('nur eines von mehreren')
                if einzeln_ and fn['diagnose']:
                    pn_.append('nur ein Diagnosewert')
                if i__ in in_:
                    pn_.append('ein anderes Ger\u00e4t')
                if d == 'binary_sensor' and at.get('device_class') in _MELDER and 'device_class' not in kl and not (at['device_class'] == 'connectivity' and e.get('feld') == 'verbunden'):   # STOERMELDER_V1 (22.12.2026: "Compressor alarm" stand als "Verdichter laeuft")
                    pn_.append('meldet eine St\u00f6rung')
                if op_ and isinstance(at.get('options'), list) and at['options'] and not any(_enthaelt(x, _falte(o)) for x in op_ for o in at['options'] if isinstance(o, str)) and not all(str(o).strip().isdigit() for o in at['options']):   # AUSWAHL_PASST_V1 (22.12.2026: eine Wallbox waehlt unter "Charge mode" ein- oder dreiphasig)
                    pn_.append('stellt etwas anderes ein')
                if gn_ and (fach is not None and (i__ is None or i__ in _SAMMEL) and str(fach(eid)[0]).startswith('ohne:') or any(_enthaelt(x, y) for w in gd_ for x in w for y in [name, kennung] + fn['geraet'])):
                    gn__ = []   # GERAET_DOCH_V1: ohne Geraet an einer Sammel-Integration und ohne Eintrag in der Registry (Handarbeit in YAML) sagt der Nachbar nichts; nennt es sich selbst so (iDM mit PV-Werten, ein ESP mit "WP SG Ready"), gilt das
                else:
                    gn__ = gn_
                if (gb_ or gn__) and fach is not None:
                    g__ = fach(eid)[0]
                    um = UM.get(g__ if g__ and not str(g__).startswith('ohne:') else 'ohne:' + str(i__)) or []
                    if not ((kp or erste_) and any(_enthaelt(x, y) for w in ed_ for x in w for y in fn['eigen'])) and any(not any(_enthaelt(x, y) for z, w_, n__ in um if z != eid and w_ for x in w for y in n__) for w in gb_):
                        pn_.append(_ALLEIN)
                    if any(_enthaelt(x, y) for w in gn_ for x in w for _z, _w, n__ in um for y in n__):
                        pn_.append('ein anderes Ger\u00e4t')
                if 'nebenwert' in e and not genau_ and not kb:   # NEBENWERT_V1
                    nb_[eid], w__ = _nebenwert(e, eid, fn, UI.get(i__) if i__ else None)
                    if w__:
                        pn_.append(w__)
            if not ev and e.get('art') == 'stromspeicher' and kennung.startswith(' evcc ') and ' battery ' not in kennung and any(kennung.endswith(x) for x in lade_):
                pn_.append('ein anderes Ger\u00e4t')   # LADEPUNKT_V1 (22.12.2026, Zweitpr\u00fcfer): was an einem Ladepunkt von evcc flie\u00dft, l\u00e4dt ein Auto, nie den Hausakku
            eig[(k, eid)] = ne_
            if dach_ and kbq(eid, kennung):
                pn_.append('nur eines von mehreren Daechern')   # ZWEIT_V1: die Gesamt-Rolle braucht die Summe, nie ein Dach allein
            if pn_:
                c['passt_nicht'] = pn_
            c['vorbelegbar'] = nw >= 1 and not pn_   # RANKING_V1: vorbelegt wird nur, was die Rolle im Namen traegt und nichts Gegenteiliges
            if FREMD_NAMEN and not (ev or kb or GENAU in g) and nw < reicht_:   # ein einzelnes Wort ('Leistung', 'Pumpe') traegt keine Rolle -- freiwillige Rollen uebernimmt die Einrichtung ohne Frage
                c['vorbelegbar'] = False
            if minus_ or (zt_ is not None and (zt_[2] or not isinstance(at.get('options'), list))):   # ZUSTAND_TEXT_V1: kennt die App einen Text nicht oder nennt der Sensor seine Texte nicht, waehlt der Mensch
                c['vorbelegbar'] = False
            hinten[(k, eid)] = (bool(pn_), 0 if ev else 1 if GENAU in g else 2)   # EVCC_ZUERST_V1: was evcc sauber liefert, steht vor den anderen (auch leer: Restdauer ohne Ladung)
            if fach is not None:
                c['geraet'], c['integration'] = fach(eid)
            dk[(k, eid)] = _deckung(beg, name)
            L.append((c, kp, nw))
        if FREMD_NAMEN:
            _nachlesen(L, R_NAMEN={x[0]: x for x in E}, FN=FN, eig=eig, hinten=hinten, k=k, richtung=ri_, liste=bool(e.get('liste')), zweit=nb_ if 'nebenwert' in e else None, reicht=reicht_, einzeln=einzeln_ and 'nur_ein_geraet' not in e, geraete=geraete, summe=bool(e.get('liste')) and 'nebenwert' in e, teil_ohne=OH, gleich=GL if e.get('platz') == 'pv' else None)
            if e.get('liste') and any(c.get('vorbelegbar') and 'umrechnung' not in c for c, _kp, _nw in L):   # LISTE_NORM_V1: dieselbe Leistung in W und in kW zaehlte doppelt
                da_w = {c.get('geraet') for c, _kp, _nw in L if c.get('vorbelegbar') and 'umrechnung' not in c}
                for c, _kp, _nw in L:   # ZWEI_WR_V1: ein Wechselrichter meldet W, der andere kW -- das ist nicht dieselbe Leistung
                    if 'umrechnung' in c and not (e.get('platz') == 'pv' and c.get('geraet') not in da_w and GL.get(c.get('geraet'), set()) & da_w):
                        c['vorbelegbar'] = False
        elif any('umrechnung' not in x[0] for x in L):   # NORM_EINRICHTUNG_V1: umgerechnet nur als Ausweg -- traegt eine Entity die Katalog-Einheit, nur diese
            L = [x for x in L if 'umrechnung' not in x[0]]
        R[k] = L
    if FREMD_NAMEN and fach is not None:   # nur_ein_hersteller: eine halbe Liste ist falscher als keine (Wechselrichter zweier Hersteller, einer passt im Namen) -- dann waehlt der Mensch
        for k in R:
            ne = K[k].get('nur_ein_hersteller')
            if isinstance(ne, list) and len({c.get('integration') for k2 in [k] + [x for x in ne if x in R] for c, _kp, _nw in R[k2] if c.get('vorbelegbar') and 'von evcc' not in c['gruende']
                                              and not (k2 != k and _EIGENER_ZAEHLER.match(c['entity']))}) > 1:
                for c, _kp, _nw in R[k]:
                    c['vorbelegbar'] = False
        PV_ = [k for k in R if K[k].get('platz') == 'pv' and ('nebenwert' in K[k] or K[k].get('nur_ein_hersteller'))]   # ZWEI_WR_V1: das Dach und der Balkon, zwei Marken -- keiner misst die ganze Anlage
        mb_ = {k: [c for c, _kp, _nw in R[k] if (c.get('vorbelegbar') or c.get('da') or c.get('passt_nicht') == ['nur eines von mehreren']) and c.get('integration') and c['integration'] not in _ALLERLEI] for k in PV_}
        dach_ = any(c['integration'] not in _BALKON_I and 'von evcc' not in c['gruende'] for k in PV_ for c in mb_[k])
        for k in PV_:
            if not any('von evcc' in c['gruende'] for c in mb_[k]):
                balkon_ = not K[k].get('liste') and any(c['integration'] in _BALKON_I for c in mb_[k])
                for c in mb_[k]:   # der Balkon nie allein, das Dach nur, wo der Balkon nichts Gleiches nennt
                    if dach_ if c['integration'] in _BALKON_I else balkon_:
                        c['vorbelegbar'] = False; c['da'] = True
        ZW, ZS = _zwillinge(E, fach, KU, geraete)
        for k in R if ZS else ():
            da_ = {c['entity']: c for c, _kp, _nw in R[k] if K[k].get('liste') and K[k].get('platz') == 'pv' and c.get('vorbelegbar')}
            for x in set(da_) & set(ZS):   # die Summe und ihre Teile in einer Liste zaehlten doppelt: alle Teile, sonst waehlt der Mensch
                for y in {x} if ZS[x] <= set(da_) else {x} | ZS[x] & set(da_) if ZS[x] & set(da_) else ():
                    da_[y]['vorbelegbar'] = False
        ZP = {k: {c['entity'] for c, _kp, _nw in R[k] if c['entity'] in ZW and (c.get('vorbelegbar') or c.get('da') and not K[k].get('liste')) and 'von evcc' not in c['gruende']} for k in R
              if ZW and (K[k].get('platz') == 'hausakku' or K[k].get('platz') == 'pv' and ('nebenwert' in K[k] or K[k].get('nur_ein_hersteller')))}
        nie_ = {k: {c['entity'] for c, _kp, _nw in R[k] if K[k]['platz'] == 'hausakku' and any(y.startswith('nennt "') and y not in ('nennt "min"', 'nennt "max"') for y in c.get('passt_nicht') or ())} for k in ZP}   # das Auto ist kein zweiter Hausakku, "Growatt MIN 4200" schon
        ZP = {k: {x for x in t if ZW[x] - nie_[k]} for k, t in ZP.items()}
        zwei_ = {p: {x for k in ZP if K[k]['platz'] == p for t in ZP[k] for x in ZW[t] | {t}} for p in ('pv', 'hausakku')}
        wort_ = lambda x: {y for w in (FN.get(x) or {}).get('eigen') or [] for y in w.split()}
        selbst_ = {p: {y for x in t for y in wort_(x)} for p, t in zwei_.items()}   # "PV-Anlage" neben "PV-Anlage 2" ist nicht die ganze
        nennt_ = lambda x, p: {y for y in wort_(x) - selbst_[p] if y in _ANLAGE_W[:3] or y in _SUMME[1:3] or y.startswith('gesamt')}
        for k, tr_ in ZP.items():   # OHNE_GERAET_V1: zwei Wechselrichter oder Akkus ohne Geraet in Home Assistant -- keiner ist der ganze; in der Liste stehen alle oder keiner
            da_ = {c['entity']: c for c, _kp, _nw in R[k]}
            pl_ = K[k]['platz']
            if not tr_:   # nennt nur einer den Tagesertrag, ist auch der vielleicht nur die Haelfte
                g_ = {fach(x)[0] for x in zwei_[pl_]}
                for x, c in da_.items() if g_ else ():
                    if c.get('vorbelegbar') and (str(c.get('geraet')).startswith('ohne:') or c.get('geraet') in g_) and 'von evcc' not in c['gruende'] and not nennt_(x, pl_):
                        c['vorbelegbar'] = False; c['da'] = True
                continue
            alle_, neu_ = set(), set(tr_)
            while neu_:
                alle_ |= neu_; neu_ = {y for x in neu_ for y in ZW[x]} - alle_
            if K[k].get('liste'):
                ja_ = all(x in da_ and (da_[x].get('vorbelegbar') or not da_[x].get('passt_nicht')) for x in alle_)
                hat_ = {(FN[x]['eigen'][0], da_[x].get('geraet')) for x in alle_ if ja_ and da_[x].get('vorbelegbar')}
                for x in alle_ & set(da_):   # steht derselbe Wert in W und in kW da, bleibt es bei dem, der schon zaehlt
                    da_[x]['vorbelegbar'] = ja_ and (da_[x].get('vorbelegbar') or (FN[x]['eigen'][0], da_[x].get('geraet')) not in hat_)
                    if da_[x]['vorbelegbar']:
                        da_[x]['zwilling'] = sorted(alle_ - {x})
                continue
            for x, c in da_.items():   # auch der Schwaechere dahinter rueckt nicht nach; was die ganze Anlage nennt, bleibt
                if c.get('vorbelegbar') and 'von evcc' not in c['gruende'] and not nennt_(x, pl_):
                    c['vorbelegbar'] = False; c['da'] = True
                    if x in alle_:
                        c['passt_nicht'] = (c.get('passt_nicht') or []) + ['nur eines von mehreren']
        for k in R if GL or GU or GT else ():   # ZWEI_WR_V1: ein Wert an einem von mehreren gleichartigen Wechselrichtern ist nie die ganze Anlage (ausser er nennt sie: "Plant power"); in der Liste stehen alle oder keiner
            if K[k].get('platz') != 'pv' or not ('nebenwert' in K[k] or K[k].get('nur_ein_hersteller')):
                continue
            liste_ = bool(K[k].get('liste'))
            for c, _kp, _nw in R[k] if liste_ else ():   # der Zaehler am Wechselrichter ("Wechselrichter Sued M1 AC Power") ist keiner
                if c.get('geraet') in GT:
                    c['vorbelegbar'] = False
            da_ = {c.get('geraet') for c, _kp, _nw in R[k] if c.get('vorbelegbar')}
            halb_ = any(GU.get(g) or GL.get(g, set()) - da_ for g in da_)
            if liste_ and not halb_ and da_ & set(GL):   # nennt einer dieselbe Menge zweimal ("PV energy today" und "PV yield today"), zaehlt der Wert, den alle nennen
                kurz_ = lambda c: KU.get(c['entity'], c['entity'])
                je_ = {g: [c for c, _kp, _nw in R[k] if c.get('geraet') == g and c.get('vorbelegbar')] for g in da_ & set(GL)}
                for g, C_ in je_.items():
                    alle_ = set.intersection(*[{kurz_(c) for c in je_[h]} for h in [g] + sorted(GL[g])])
                    pv_ = {w for w in alle_ if any(y in w for y in ('pv', 'solar', 'photovolt'))}   # "Today's Solar Energy" neben "Today's Yield": der Hybrid zaehlt dort mit, was aus dem Akku kommt
                    alle_ = pv_ if len(alle_) > 1 and len(pv_) == 1 else alle_
                    if len(C_) > 1:
                        halb_ = halb_ or not alle_
                        for c in C_:
                            c['vorbelegbar'] = kurz_(c) in alle_
            for c, _kp, _nw in R[k]:
                g = c.get('geraet')
                if liste_:
                    if g in GL:
                        c['gleich'] = sorted(GL[g])
                    if halb_:
                        c['vorbelegbar'] = False
                elif (g in GL or g in GU) and c.get('vorbelegbar') and 'von evcc' not in c['gruende'] and not {y for w in (FN.get(c['entity']) or {}).get('eigen') or [] for y in w.split()} & set(_ANLAGE_W[:3]):
                    c['vorbelegbar'] = False; c['da'] = True
                    c['passt_nicht'] = (c.get('passt_nicht') or []) + ['nur eines von mehreren']
        _zwei_akkus(R, K, FN, E, fach, GU, GS)
        WP_ = {c['geraet'] for k in R if K[k].get('teil') == 'waermepumpe' for c, _kp, _nw in R[k] if c.get('vorbelegbar') and c.get('geraet') and not str(c['geraet']).startswith('ohne:')}
        for k in R:   # HK_NAME_V1 (24.12.2026, Gesamtpruefung P1-C38): "Waermepumpe Haus" nennt sich nur so -- ihr Vorlauf und ihre Pumpe sind nicht die des Heizkreises, das sagt erst der Name des Wertes selbst
            for c, _kp, _nw in R[k] if str(K[k].get('teil')).startswith('heizkreis') else ():
                eigen_ = FN[c['entity']]['eigen'] if c.get('vorbelegbar') else ()
                ihr_ = any(_WP_IM_NAMEN.search(y) for y in eigen_)   # ohne Geraet: "Waermepumpe Haus Vorlauf"
                if eigen_ and (ihr_ or c.get('geraet') in WP_) and not any(_enthaelt(w, y) for y in eigen_ for w in _HK_WORT + (() if ihr_ else _HK_ORT)):
                    c['vorbelegbar'] = False
                    c['passt_nicht'] = (c.get('passt_nicht') or []) + ['ohne "heizkreis"']
        for k in R:   # NUR_EIN_GERAET_V1 (22.12.2026): zwei Geraete messen dasselbe (zwei Wallboxen, zwei Ladepunkte) und evcc sagt nicht, welches gilt -- dann waehlt der Mensch
            if not K[k].get('nur_ein_geraet') or any(c.get('vorbelegbar') and 'von evcc' in c['gruende'] for c, _kp, _nw in R[k]):
                continue
            G_ = [c for c, _kp, _nw in R[k] if c.get('vorbelegbar')]
            if not G_:   # gleich benannt bis auf die Nummer: auch dann stehen beide zur Wahl, eine Phase nie
                G_ = [c for c, _kp, _nw in R[k] if set(c.get('passt_nicht') or ()) == {'nur eines von mehreren'} and not any(_PHASE.search(y) for y in FN[c['entity']]['eigen'])]
                if len(G_) < 2:
                    continue
            elif len({c.get('geraet') for c in G_}) < 2:
                continue
            for c in G_:
                c['vorbelegbar'] = False
                if K[k]['nur_ein_geraet'] == 'fragen':
                    c['mehrere'] = True
                    c.pop('passt_nicht', None)
                    hinten[(k, c['entity'])] = (False, hinten[(k, c['entity'])][1])
    for k in R:   # LAEUFT_AUS_LEISTUNG_V1 (22.12.2026): kein Melder, aber die Stromaufnahme des Geraets ist bekannt (genau ein Wert) -- darueber laeuft es
        so_ = K[k].get('sonst_aus') if FREMD_NAMEN else None
        L_ = [c for c, _kp, _nw in R.get(so_) or [] if c.get('vorbelegbar')]
        if len(L_) == 1 and not any(c.get('vorbelegbar') for c, _kp, _nw in R[k]):
            for c, _kp, _nw in R[k]:
                if c['entity'] == L_[0]['entity'] and not c.get('passt_nicht'):
                    c['gruende'].append(AUS_LEISTUNG); c['vorbelegbar'] = True
                    hinten[(k, c['entity'])] = (False, 2)
    stz = _stuetze(R) if fach is not None else {}
    for k, L in R.items():   # ANLAGE_V9: Gruende, Deckung, (mit Geraeten) Stuetze, Kennung
        rg = lambda x: (hinten.get((k, x[0]['entity']), (False, 2)), FREMD_NAMEN and not x[0].get('vorbelegbar', True), -len(x[0]['gruende']), bool(x[0]['vermerk']), -dk[(k, x[0]['entity'])], -stz.get((k, x[0]['entity']), 0), -eig.get((k, x[0]['entity']), 0) if FREMD_NAMEN else 0)
        L.sort(key=lambda x: rg(x) + ((_beiwerk(K[k], FN.get(x[0]['entity'])),) if FREMD_NAMEN and fach is not None else ()) + ('umrechnung' in x[0], x[0]['entity']))   # RANKING_V1: Unpassendes hinten; ZWEIT_V1: ohne Wert nur bei gleich vielen Gruenden hinten
        if FREMD_NAMEN and fach is not None and not K[k].get('liste') and len(L) > 1 and L[0][0].get('vorbelegbar') and 'von evcc' not in L[0][0]['gruende']:   # GLEICHSTAND_V1 (22.12.2026: die Kennung entschied, und im Alphabet steht die Wallbox vor der Solaranlage): zwei Geraete sagen dasselbe gleich gut -- der Mensch waehlt
            gl = [x for x in L if rg(x) == rg(L[0]) and _beiwerk(K[k], FN.get(x[0]['entity'])) == _beiwerk(K[k], FN.get(L[0][0]['entity']))]
            gl = _anlage_vorn(L, gl, geraete)   # ANLAGE_GERAET_V1
            if len(gl) > 1:   # auch am selben Geraet ("Leistung ins Netz" stand vor "Leistung aus dem Netz"): die Kennung entscheidet nie
                for x in L:   # auch der Schwaechere dahinter: er rueckt nie nach (zwei Hausakkus, dann das Auto)
                    if x[0].get('vorbelegbar'):
                        x[0]['vorbelegbar'] = False; x[0]['da'] = x in gl or x[0].get('da', False)
    for k in R:   # VERDICHTER_ANGEBOT_V1 (22.12.2026: zur Wahl standen nur Wallbox und Autotueren, die Waermepumpe fiel aus dem Plan): nennt sich nichts so, stehen die besten Werte ihrer Stromaufnahme vorn
        so_ = K[k].get('sonst_aus') if FREMD_NAMEN else None
        if so_ and not any(nw or c.get('vorbelegbar') or TEXT_HEIZT in c['gruende'] and not c.get('passt_nicht') for c, _kp, nw in R[k]):   # ZUSTAND_TEXT_V1: wer in seinen Texten Heizen nennt, steht vor der Leistung der Solaranlage
            gut = [c['entity'] for c, _kp, _nw in R.get(so_) or [] if c.get('vorbelegbar')] or [c['entity'] for c, _kp, _nw in R.get(so_) or [] if len(c['gruende']) > 1 and not [y for y in c.get('passt_nicht') or [] if not y.startswith('ohne ')]]
            gut = gut[:_ANGEBOT_VORN]
            for c, _kp, _nw in R[k]:
                if c['entity'] in gut:
                    c['vorn'] = gut.index(c['entity'])
            R[k].sort(key=lambda x: x[0].get('vorn', len(gut)))
    _attribut_dazu(R, zustaende, fach, geraete)   # ATTRIBUT_V1: ganz am Schluss -- an den Sensoren aendert sich nichts
    return R


def platz_erkannt(zustaende, geraete=None):
    """PLATZ_ERKANNT_V1 (22.12.2026, eine Vitocal ohne passenden Wert stand nicht als Waermepumpe da): {platz: entity} -- ein Geraet, das eindeutig dieser Teil ist, auch
    wenn keiner seiner Werte eine Rolle vorbelegt. Katalog plaetze.<p>.erkannt {integration: was ihre Geraete sind, geraet: Woerter im Namen, wert: Woerter, die nur
    ein Wert dieses Geraets traegt (nur mit einer Temperatur am selben Geraet), gegen: Woerter dagegen}. Rein, wirft nicht."""
    PL = {p: d['erkannt'] for p, d in (katalog().get('plaetze') or {}).items() if isinstance(d, dict) and isinstance(d.get('erkannt'), dict)}
    if not PL or not FREMD_NAMEN:
        return {}
    E = []
    for eid in sorted(x for x in zustaende if isinstance(x, str) and _EID.match(x) and x.split('.', 1)[0] in ('sensor', 'binary_sensor', 'climate', 'water_heater', 'number', 'select', 'switch')):
        at = zustaende[eid].get('attributes') if isinstance(zustaende[eid], dict) else None
        at = at if isinstance(at, dict) else {}
        n = at.get('friendly_name')
        E.append((eid, eid.split('.', 1)[0], at, False, '', None, _falte_name(n) if isinstance(n, str) else ' ', _falte_name(eid.split('.', 1)[1])))
    FN = _eigen(E, geraete)
    fach = _fach(geraete) if geraete is not None else (lambda eid: (None, None))
    luft = {fach(x[0])[0] if fach(x[0])[0] else x[0] for x in E if x[1] == 'climate' and isinstance(x[2].get('hvac_modes'), list) and {'dry', 'fan_only'} & {str(y) for y in x[2]['hvac_modes']}}   # ein Klimageraet heisst auf Englisch auch Heat Pump
    warm = {fach(x[0])[0] for x in E if x[2].get('unit_of_measurement') in ('\u00b0C', '\u00b0F')} - {None}
    R = {}
    for p, d in sorted(PL.items()):
        w = {f: [y for g in _gruppen([d[f]] if isinstance(d.get(f), str) else []) for y in g] for f in ('integration', 'geraet', 'wert', 'gegen')}
        for x in E:
            fn = FN[x[0]]; alle = [x[6], x[7]] + fn['geraet'][:1]; ort = fach(x[0])[0]
            if any(_enthaelt(y, z) for y in w['gegen'] for z in alle) or ort in luft or x[0] in luft:
                continue
            if any(_enthaelt(y, fn['geraet'][3]) for y in w['integration']) or any(_enthaelt(y, z) for y in w['geraet'] + w['integration'] for z in alle + fn['geraet'][3:]) \
                    or (ort in warm and not str(ort).startswith('ohne:') and any(_enthaelt(y, z) for y in w['wert'] for z in fn['eigen'])):
                R[p] = x[0]; break
    return R


@functools.lru_cache(maxsize=1024)
def _begriffe_flach(woerter):
    """VORSCHLAG_FLOTT_V2: alle Schreibweisen einer Rolle hintereinander, gemerkt je Wortliste (nur Texte)."""
    return tuple(x for g in _begriffe({'woerter': list(woerter)}) for x in g)


@functools.lru_cache(maxsize=16384)
def _wort_gesagt(beg, w, _fremd):
    """VORSCHLAG_FLOTT_V2: nennt eine der Schreibweisen (Wort fuer Wort) das Wort w? Gemerkt, denn Namen teilen sich ihre Woerter. _fremd: der Schalter
    FREMD_NAMEN, von dem _nennt abhaengt."""
    return any(_nennt(x, ' ' + w + ' ') for z in beg for x in z.split())


@functools.lru_cache(maxsize=16384)
def _wort_deckt(sw, w):
    """VORSCHLAG_FLOTT_V2: der Vergleich aus _deckung fuer ein Wort, gemerkt."""
    return any((w == x) if len(x) < 4 else w.startswith(x) for x in sw)


def _beiwerk(e, fn):
    """GLEICHSTAND_V1: wie viele Woerter im eigenen Namen des Werts sagt die Rolle nicht? "Buffer top" vor "Buffer stage 1 top": der schlichtere Name meint das
    Ganze. Nur fuer die Reihenfolge bei sonst Gleichen."""
    w_ = e.get('woerter')
    beg = _begriffe_flach(tuple(w_)) if isinstance(w_, list) and all(isinstance(x, str) for x in w_) else tuple(x for g in _begriffe(e) for x in g)
    if not any(_nennt(x, y) for x in beg for y in (fn or {}).get('eigen', [])):
        return 0   # sagt der Name nichts zur Rolle, ordnet er auch nichts
    return min([sum(1 for w in y.split() if not _wort_gesagt(beg, w, FREMD_NAMEN)) for y in (fn or {}).get('eigen', [])[:2] if y.strip()] or [99])


def _deckung(beg, gefaltet):
    """ANLAGE_V9: wie viele Woerter des gefalteten Namens eine Schreibweise der Rolle trifft (wie _trifft: das Wort beginnt damit, unter 4 Zeichen genau
    gleich); eine Schreibweise aus mehreren Woertern zaehlt mit ihrem ersten Wort. Nur fuer die Reihenfolge bei gleich vielen Gruenden."""
    sw = [x for x in (_falte(y).split() for gruppe in beg for y in gruppe) if x]
    sw = tuple(x[0] for x in sw)
    return sum(1 for w in gefaltet.split() if _wort_deckt(sw, w))


def _stuetze(R):
    """ANLAGE_V9: {(rolle, entity): n} -- n = bei wie vielen anderen Rollen desselben Teils (teile()) das Geraet des Kandidaten einen Kandidaten in deren
    Spitzengruppe (gleich viele Gruende wie ihr erster) traegt. Faecher 'ohne:...' stuetzen nie (dort liegen fremde Entities beieinander)."""
    spitze = {}
    for k, L in R.items():
        m = max([len(c['gruende']) for c, _kp, _nw in L] or [0])
        spitze[k] = {c.get('geraet') for c, _kp, _nw in L if len(c['gruende']) == m and isinstance(c.get('geraet'), str) and not c['geraet'].startswith('ohne:')}
    S = {}
    for _t, T in teile().items():
        for k in T['rollen']:
            andere = [k2 for k2 in T['rollen'] if k2 != k]
            for c, _kp, _nw in R.get(k, []):
                g = c.get('geraet')
                if andere and isinstance(g, str) and not g.startswith('ohne:'):
                    S[(k, c['entity'])] = sum(1 for k2 in andere if g in spitze.get(k2, ()))
    return S


def vorschlag(zustaende, geraete=None):
    """ANLAGE_V5: was ist was? zustaende wie basis.ha.HA.zustaende() ({entity_id: {state, attributes, ...}}); rein, ohne I/O, ohne den
    Standort. -> {schluessel: [{'entity': id, 'gruende': [Text, ...], 'vermerk': Text|None}, ...]} fuer jede Rolle der Gruppe rolle
    (auch Listen-Rollen und entfallende nicht: ein Schluessel mit 'entfaellt' braucht keine Entity), sortiert nach der Zahl der Gruende,
    dann (ANLAGE_V9) nach der Deckung, dann nach der Kennung; eine Rolle ohne Kandidaten steht mit leerer Liste da. Filter und Hinweise: Kopf der Datei (ANLAGE_V5).
    ANLAGE_V6: mit geraete (Auszug der Registry) traegt jeder Kandidat dazu 'geraet' (device_id oder 'ohne:<integration>') und
    'integration' -- Tatsachen; Kandidaten bleiben dieselben. ANLAGE_V9: bei gleich vielen Gruenden zuerst die Deckung, mit geraete dann die Stuetze
    (Kopf der Datei), erst dann die Kennung."""
    return {k: [c for c, _kp, _nw in L] for k, L in _kandidaten(zustaende, _fach(geraete) if geraete is not None else None, geraete).items()}


def teile():
    """ANLAGE_V6: -> {teil: {'text': Text, 'rollen': [schluessel, ...]}} -- jede Rolle der Gruppe rolle (ohne entfallende) in genau
    einem Teil: dem aus ihrem Feld 'teil' (Katalog 'teile'), sonst allein unter ihrem eigenen Schluessel mit ihrem Text."""
    KT = katalog().get('teile')
    KT = KT if isinstance(KT, dict) else {}
    T = {}
    for k, e in sorted(katalog()['eintraege'].items()):
        if e.get('gruppe') != 'rolle' or (isinstance(e.get('entfaellt'), str) and e['entfaellt'].strip()):
            continue
        n = e.get('teil')
        if isinstance(n, str) and isinstance(KT.get(n), dict):
            T.setdefault(n, {'text': str(KT[n].get('text') or ''), 'rollen': []})['rollen'].append(k)
        else:
            T[k] = {'text': str(e.get('text') or ''), 'rollen': [k]}
    return T


def _paarung(kand):
    """ANLAGE_V6: {rolle: [entity, ...]} -> wie viele Rollen zugleich je eine eigene Entity bekommen koennen (groesste Paarung)."""
    hat = {}

    def versuch(k, gesehen):
        for e in kand[k]:
            if e in gesehen:
                continue
            gesehen.add(e)
            if e not in hat or versuch(hat[e], gesehen):
                hat[e] = k
                return True
        return False
    return sum(1 for k in sorted(kand) if versuch(k, set()))


def vorschlag_geraete(zustaende, geraete):
    """ANLAGE_V6: welches Geraet ist welcher Anlagenteil? Rein, ohne I/O, ohne den Standort. -> {teil: {'text', 'rollen': [schluessel],
    'geraete': [{'geraet': device_id|'ohne:<integration>', 'art': 'geraet'|'fach', 'name', 'hersteller', 'modell', 'ueber',
    'integration': [..], 'fuellt': n, 'klasse': n, 'hinweise': n, 'rollen': {schluessel: [Kandidat wie vorschlag(), ...]}}, ...]}} --
    je Teil nur Geraete mit mindestens einem Kandidaten; erst die Geraete, dann die Faecher ohne Geraet; darin nach fuellt, dann
    klasse (beides Tatsachen), dann hinweise (Woerter), dann Name und Kennung. Kopf der Datei (ANLAGE_V6)."""
    fach = _fach(geraete)
    KD = _kandidaten(zustaende, fach, geraete)
    GR = geraete['geraete']
    R = {}
    for t, T in sorted(teile().items()):
        je = {}
        for k in T['rollen']:
            for c, kp, nw in KD.get(k, []):
                if c.get('attribut') and not c.get('vorbelegbar'):   # ATTRIBUT_V1: ein Thermostat macht sein Geraet nicht zum Teil des Hauses
                    continue
                je.setdefault(c['geraet'], {}).setdefault(k, []).append((c, kp, nw))
        L = []
        for g, rk in je.items():
            d = GR.get(g)
            d = d if isinstance(d, dict) else {}
            L.append({'geraet': g, 'art': 'fach' if g.startswith('ohne:') else 'geraet', 'name': d.get('name'), 'hersteller': d.get('hersteller'), 'modell': d.get('modell'), 'ueber': d.get('ueber'),
                      'integration': sorted({c['integration'] for x in rk.values() for c, _kp, _nw in x if c['integration']}),
                      'fuellt': _paarung({k: [c['entity'] for c, _kp, _nw in x] for k, x in rk.items()}),
                      'klasse': _paarung({k: [c['entity'] for c, kp, _nw in x if kp] for k, x in rk.items()}),
                      'hinweise': sum(max(nw for _c, _kp, nw in x) for x in rk.values()),
                      'rollen': {k: [c for c, _kp, _nw in x] for k, x in sorted(rk.items())}})
        L.sort(key=lambda x: (x['art'] == 'fach', -x['fuellt'], -x['klasse'], -x['hinweise'], str(x['name'] or ''), x['geraet']))
        R[t] = {'text': T['text'], 'rollen': list(T['rollen']), 'geraete': L}
    return R


def pruefe_alles():
    """ANLAGE_V6: was --pruefe zeigt -- pruefe() (Standort) und pruefe_hinweise() (Hinweis- und Teil-Felder des Katalogs);
    ANLAGE_V7: dazu pruefe_arten() (arten, plaetze, art/platz/feld)."""
    return pruefe() + pruefe_hinweise() + pruefe_arten()


def _zwei_wr_haus(H, integ='foo'):
    """Probehaus fuer die Selbsttests hier und in werkzeug/einrichtung.py: {Geraet: (haengt an, Modell, [(Name, Einheit)])} -> (Zustaende, Auszug)"""
    Z, G = {}, {'entities': {}, 'geraete': {}}
    for g, (ueber, modell, W) in H.items():
        G['geraete'][g] = {'name': g.split('#')[0], 'ueber': ueber, 'modell': modell}
        for n, u in W:
            e = 'sensor.' + '_'.join(_falte(g + ' ' + n).split())
            Z[e] = {'state': '5', 'last_updated': '2026-12-22T10:00:00+00:00', 'attributes': {'friendly_name': g.split('#')[0] + ' ' + n, 'unit_of_measurement': u,
                    'device_class': {'W': 'power', 'kW': 'power', '%': 'battery'}.get(u, 'energy'), 'state_class': 'measurement' if u in ('W', 'kW', '%') else 'total_increasing'}}
            G['entities'][e] = {'integration': integ, 'geraet': g}
    return Z, G


def _selbst_zwei_wr(ck):
    """ZWEI_WR_V1 (23.12.2026): Wechselrichter, Zaehler, Akku und Zentrale, wie die Integrationen sie anlegen."""
    W, K, P = 'W', 'kWh', '%'
    se = [('Inverter AC Power', W), ('AC Energy', K), ('DC Power', W), ('Yield today', K)]
    hu = [('Active power', W), ('Input power', W), ('Daily yield', K), ('Total yield', K)]
    od = [('Power', W), ('PowerDC', W), ('YieldDay', K), ('YieldTotal', K)]
    sg = [('Total PV input power', W), ('Total active power', W), ('Daily PV generation', K)]
    sh = sg + [('Battery power', W), ('Battery level', P), ('Load power', W), ('Export power', W), ('Daily battery charge', K)]
    pv2 = [('PV power', W), ('PV energy today', K), ('AC power', W)]; pvd = [('PV Leistung', W), ('PV Ertrag heute', K), ('AC Leistung', W)]
    i1, i2 = ('Solaredge I1', (None, 'SE10K', se)), ('Solaredge I2', (None, 'SE5K', se))
    m1 = ('Solaredge I1 M1', ('Solaredge I1', 'WND-3Y-400', [('Inverter AC Power', W), ('AC Energy Imported', K), ('AC Energy Exported', K)])); b1 = ('Solaredge I1 B1', ('Solaredge I1', 'RESU', [('DC Power', W), ('State of Energy', P), ('State of Health', P)]))
    e = lambda g, n: 'sensor.' + '_'.join(_falte(g + ' ' + n).split())
    F = [
        ('SolarEdge, ein Wechselrichter mit Zaehler und Akku', [i1, m1, b1], 'pv.zaehler_tag', {e('Solaredge I1', 'Yield today')}),
        ('SolarEdge, zwei Wechselrichter mit Zaehler und Akku', [i1, m1, b1, i2], 'pv.zaehler_tag', {e('Solaredge I1', 'Yield today'), e('Solaredge I2', 'Yield today')}),
        ('SolarEdge, der Zaehler ist kein dritter Wechselrichter', [i1, m1, b1, i2], 'pv.ac_w', {e('Solaredge I1', 'Inverter AC Power'), e('Solaredge I2', 'Inverter AC Power')}),
        ('SolarEdge, zwei Wechselrichter, einer als ganze Anlage', [i1, m1, b1, i2], 'pv.heute_kwh', set()),
        ('Huawei, der zweite haengt am ersten', [('Inverter', (None, 'SUN2000-10KTL', hu)), ('Inverter#2', ('Inverter', 'SUN2000-5KTL', hu))], 'pv.zaehler_tag', {e('Inverter', 'Daily yield'), e('Inverter#2', 'Daily yield')}),
        ('Huawei, der erste ist nicht die Anlage', [('Inverter', (None, 'SUN2000-10KTL', hu)), ('Inverter#2', ('Inverter', 'SUN2000-5KTL', hu))], 'pv.w', set()),
        ('Huawei, der zweite heisst Garage, das Modell sagt es', [('Inverter', (None, 'SUN2000-10KTL', hu)), ('Garage', (None, 'SUN2000-5KTL', hu))], 'pv.heute_kwh', set()),
        ('Sungrow, Hybrid und kleiner Wechselrichter', [('SH10RT', (None, 'SH10RT', sh)), ('SG5.0RT', (None, 'SG5.0RT', sg))], 'pv.zaehler_tag', {e('SH10RT', 'Daily PV generation'), e('SG5.0RT', 'Daily PV generation')}),
        ('Sungrow, keiner ist die Anlage', [('SH10RT', (None, 'SH10RT', sh)), ('SG5.0RT', (None, 'SG5.0RT', sg))], 'pv.w', set()),
        ('je Modulfeld und zusammen', [('Balkon Wechselrichter', (None, 'HM-800', od + [('CH1 YieldDay', K), ('CH2 YieldDay', K)]))], 'pv.zaehler_tag', {e('Balkon Wechselrichter', 'YieldDay')}),
        ('Anlage neben ihrem Wechselrichter', [('Sigen Plant', (None, None, pv2)), ('Sigen Inverter', ('Sigen Plant', None, pv2))], 'pv.w', {e('Sigen Plant', 'PV power')}),
        ('PV-Anlage neben ihrem Wechselrichter', [('PV-Anlage', (None, None, pv2)), ('Wechselrichter', (None, None, pv2))], 'pv.heute_kwh', {e('PV-Anlage', 'PV energy today')}),
        ('Meier neben dem Wechselrichter: Anlage oder zweiter', [('Meier', (None, None, pv2)), ('Wechselrichter', (None, None, pv2))], 'pv.w', set()),
        ('Meier neben dem Wechselrichter in der Liste', [('Meier', (None, None, pv2)), ('Wechselrichter', (None, None, pv2))], 'pv.zaehler_tag', set()),
        ('Meier fehlt in der Liste', [('Meier', (None, None, pv2)), ('Wechselrichter', (None, None, pv2))], 'pv.ac_w', set()),
        ('der zweite heisst Garage, in der Liste stehen beide', [('Inverter', (None, 'SUN2000-10KTL', hu)), ('Garage', (None, 'SUN2000-5KTL', hu))], 'pv.zaehler_tag', {e('Inverter', 'Daily yield'), e('Garage', 'Daily yield')}),
        ('Optimierer sind keine Wechselrichter', [('Wechselrichter', (None, None, pv2)), ('Optimierer A', (None, None, pv2[:1])), ('Optimierer B', (None, None, pv2[:1]))], 'pv.heute_kwh', {e('Wechselrichter', 'PV energy today')}),
        ('zwei Namen fuer dieselbe Menge', [('Wechselrichter 1', (None, None, pvd + [('PV Energie heute', K)])), ('Wechselrichter 2', (None, None, pvd))], 'pv.zaehler_tag', {e('Wechselrichter 1', 'PV Ertrag heute'), e('Wechselrichter 2', 'PV Ertrag heute')}),
        ('zwei Namen, sonst nichts', [('Wechselrichter 1', (None, None, [('PV Ertrag heute', K), ('PV Energie heute', K)])), ('Wechselrichter 2', (None, None, [('PV Ertrag heute', K)]))], 'pv.zaehler_tag', {e('Wechselrichter 1', 'PV Ertrag heute'), e('Wechselrichter 2', 'PV Ertrag heute')}),
        ('der zweite Name rueckt nicht nach', [('Wechselrichter 1', (None, None, pvd + [('PV Energie heute', K)])), ('Wechselrichter 2', (None, None, pvd))], 'pv.heute_kwh', set()),
        ('der fuehrende nennt die ganze Anlage', [('Wechselrichter Ost', (None, None, pv2 + [('Plant PV power', W)])), ('Wechselrichter West', (None, None, pv2))], 'pv.w', {e('Wechselrichter Ost', 'Plant PV power')}),
        ('zwei Zaehler, einer misst auch die PV', [('Keller', (None, None, [('Power', W), ('Energy', K), ('PV power', W)])), ('Garage', (None, None, [('Power', W), ('Energy', K)]))], 'pv.w', {e('Keller', 'PV power')}),
        ('nur der Typ im Namen', [('Inverter', (None, None, sg)), ('SH10RT', (None, None, sh))], 'pv.zaehler_tag', {e('Inverter', 'Daily PV generation'), e('SH10RT', 'Daily PV generation')}),
        ('ein Teil des Wechselrichters als Geraet', [('Wechselrichter', (None, None, pv2)), ('Sued', ('Wechselrichter', None, [('PV power', W)]))], 'pv.heute_kwh', {e('Wechselrichter', 'PV energy today')}),
        ('dieselbe Leistung in W und in kW, zweimal', [('Wechselrichter 1', (None, None, pv2 + [('AC output', 'kW')])), ('Wechselrichter 2', (None, None, pv2 + [('AC output', 'kW')]))], 'pv.ac_w', {e('Wechselrichter 1', 'AC power'), e('Wechselrichter 2', 'AC power')}),
        ('die Anlage in W, ihr Wechselrichter in kW', [('Sigen Plant', (None, None, [('Inverter AC power', W), ('PV power', W)])), ('Sigen Inverter', ('Sigen Plant', None, [('AC power', 'kW'), ('PV power', 'kW')]))], 'pv.ac_w', {e('Sigen Plant', 'Inverter AC power')}),
        ('ein Wechselrichter, sein Modulfeld als Geraet', [('Wechselrichter', (None, None, pv2)), ('Wechselrichter MPPT 1', ('Wechselrichter', None, [('PV power', W)]))], 'pv.zaehler_tag', {e('Wechselrichter', 'PV energy today')}),
    ]
    pm, dy, sm = [('Power', W), ('Energy', K)], [('Inverter DC power', W), ('Today production', K)], [('Metering Total Yield', K), ('Metering Power supplied', W), ('Metering Power absorbed', W)]
    sma = ('SN: 3012345678', (None, 'STP8.0-3AV-40', [('PV Power', W), ('Grid Power', W), ('Daily Yield', K), ('Total Yield', K)]))
    F += [   # Gegenleser 23.12.2026
        ('zwei Messsteckdosen, eine an der PV', [('PV', (None, 'Shelly Plus 1PM', pm)), ('Waschmaschine', (None, 'Shelly Plus 1PM', pm))], 'pv.w', {e('PV', 'Power')}, 'shelly'),
        ('Steckdose mit Typ im Namen', [('PV', (None, 'TS011F', pm)), ('TS011F Keller', (None, 'TS011F', pm))], 'pv.w', {e('PV', 'Power')}, 'mqtt'),
        ('OpenDTU und eine Steckdose', [('Wechselrichter Ost', (None, 'HM-800', [('Power', W), ('YieldDay', K)])), ('Wechselrichter West', (None, 'HM-800', [('Power', W), ('YieldDay', K)])), ('Kuehlschrank', (None, 'TS011F', pm))], 'pv.zaehler_tag', {e('Wechselrichter Ost', 'YieldDay'), e('Wechselrichter West', 'YieldDay')}, 'mqtt'),
        ('SMA, der Wechselrichter fuer den Akku', [sma, ('SN: 3087654321', (None, 'SBS3.7-10', [('Grid Power', W), ('Daily Yield', K), ('Total Yield', K), ('Battery Power', W)]))], 'pv.zaehler_tag', {e('SN: 3012345678', 'Daily Yield')}, 'sma'),
        ('SMA, der Zaehler im Home Manager', [('Wechselrichter', (None, 'STP8.0-3AV-40', sma[1][2] + sm)), ('SHM2/EM', (None, '372', sm + [('Grid Power', W)]))], 'pv.w', {e('Wechselrichter', 'PV Power')}, 'pysmaplus'),
        ('zwei Typen, nur einer nennt die PV', [('STP 8000', (None, None, [('AC power', W), ('Energy', K)])), ('SH10RT', (None, None, [('AC power', W), ('Energy', K), ('PV power', W)]))], 'pv.w', set(), 'foo'),
        ('zwei Marken an einer Integration', [('Wechselrichter Haus', (None, 'SG04LP3', [('PV Power', W), ('Daily PV generation', K)])), ('Wechselrichter Garage', (None, 'G3', dy))], 'pv.w', set(), 'solarman'),
        ('zwei Marken, das Modell sagt es', [('Haus', (None, 'Microinverter', [('PV Power', W), ('Daily PV generation', K)])), ('Garage', (None, 'G3', dy))], 'pv.w', set(), 'solarman'),
        ('zwei Marken, die eine ohne PV im Namen', [('Wechselrichter Sued', (None, None, pv2)), ('Wechselrichter Nord', (None, None, [('AC output', W), ('Energy', K)]))], 'pv.w', set(), 'solarman'),
        ('der Wechselrichter und seine Anzeige', [('Wechselrichter', (None, None, pv2)), ('Wechselrichter Anzeige', (None, None, [('Grid import', W), ('Energy', K)]))], 'pv.w', {e('Wechselrichter', 'PV power')}, 'solarman'),
        ('S10 neben ihren Wechselrichtern', [('S10', (None, None, pv2)), ('WR 1', (None, None, pv2)), ('WR 2', (None, None, pv2))], 'pv.w', {e('S10', 'PV power')}, 'foo'),
        ('zwei Seriennummern', [('NTCVE8U0AB', (None, None, [('PV Power', W), ('Solar energy today', K)])), ('MHK0CCB012', (None, None, [('All PV wattage', W), ('System production today', K)]))], 'pv.heute_kwh', set(), 'growatt_server'),
        ('nach der Bauart benannt', [('Stringwechselrichter', (None, None, hu)), ('Mikrowechselrichter', (None, None, hu))], 'pv.heute_kwh', set(), 'huawei_solar'),
        ('PV-Anlage und Garage aus einer Baureihe', [('PV-Anlage', (None, 'SUN2000-10KTL', hu)), ('Garage', (None, 'SUN2000-5KTL', hu))], 'pv.zaehler_tag', {e('PV-Anlage', 'Daily yield'), e('Garage', 'Daily yield')}, 'huawei_solar'),
        ('PV-Anlage mit fremdem Modell', [('PV-Anlage', (None, 'Portal 2', hu)), ('Garage', (None, 'SUN2000-5KTL', hu))], 'pv.zaehler_tag', set(), 'huawei_solar'),
        ('Teile zweier Eingaenge', [('Wechselrichter', (None, None, pv2)), ('Wechselrichter String 1', (None, None, pv2[:2])), ('Wechselrichter String 2', (None, None, pv2[:2]))], 'pv.heute_kwh', {e('Wechselrichter', 'PV energy today')}, 'foo'),
        ('Victron, das Zentralgeraet und zwei Laderegler', [('Victron Venus', (None, 'Venus GX 2', [('PV Power', W)])), ('Dach', (None, 'SmartSolar 150/35', [('Solar power', W), ('Yield today', K)])), ('Garage', (None, 'SmartSolar 100/20', [('Solar power', W), ('Yield today', K)]))], 'pv.w', {e('Victron Venus', 'PV Power')}, 'victron'),
    ] + [('%s mit Akku-Wechselrichter oder Wallbox, %s' % (m_, k_), [('Dach', (None, m_, hy)), (n_, (None, t_, [w for w in hy[1:] if t_ != 'EVC22-3AC-10' or w[0] != 'Daily yield']))], k_, {e('Dach', w_)}, i_)   # Gegenleser 24.12.2026
          for n_, m_, t_, i_ in (('Sunny Island', 'STP 10000TL-20', None, 'sma'), ('SN: 1900123456', 'STP 10000TL-20', 'SI 6.0H-13', 'sma'), ('Speicher Keller', 'STP8.0', 'STPS60-10', 'sma'), ('GoodWe BT', 'GW10K-ET', 'GW10K-BT', 'goodwe'),
                                 ('SolaX AC', 'X3-MIC-10K', 'X1-AC-3.7', 'solax_modbus'), ('Kostal 2', 'PLENTICORE plus 10', 'PLENTICORE BI 10/26', 'kostal_plenticore'), ('SMA EVC22', 'STP10.0-3SE-40', 'EVC22-3AC-10', 'pysmaplus'),
                                 ('SolaX FIT', 'X3-MIC-10K', 'X1-FIT', 'solax_modbus'), ('SolaX R', 'X3-MIC-10K', 'X3-RetroFit', 'solax_modbus'), ('GoodWe S', 'GW10K-SDT-G2', 'GW3600S-BP', 'goodwe'), ('GoodWe 9', 'GW10K-SDT-G2', 'GW9.9K-BT', 'goodwe'),
                                 ('Growatt 2', 'MOD 10KTL3-X', 'SPA 3000TL BL', 'growatt_server'), ('Fox 2', 'T10-G3', 'AC1-5.0-E', 'foxess_modbus'))
          for hy in ([('PV Power', W), ('Grid Power', W), ('Daily yield', K), ('Total yield', K)],) for k_, w_ in (('pv.w', 'PV Power'), ('pv.zaehler_tag', 'Daily yield'))] + [
        ('zwei SolaX-Hybride, "Solar Energy" und "Yield"', [(n_, (None, m_, [("Today's Solar Energy", K), ("Today's Yield", K), ('Inverter Power', W)])) for n_, m_ in (('Inverter', 'X3-Hybrid-10kW'), ('Inverter 2', 'X3-Hybrid-15kW'))], 'pv.zaehler_tag',
         {e('Inverter', "Today's Solar Energy"), e('Inverter 2', "Today's Solar Energy")}, 'solax_modbus'),
        ('zwei Speicher S10, jeder mit eigenen Modulen', [('S10E', (None, 'S10E', pv2)), ('S10X', (None, 'S10X', pv2))], 'pv.zaehler_tag', {e('S10E', 'PV energy today'), e('S10X', 'PV energy today')}, 'e3dc_rscp'),
        ('zwei Sonoff, einer an der PV', [('Solar', (None, 'POWR316D', pm)), ('POWR316D Boiler', (None, 'POWR316D', pm))], 'pv.w', {e('Solar', 'Power')}, 'sonoff'),
        ('Ertrag und seine Eingaenge', [('Inverter', (None, 'Microinverter', [('Today Production', K)] + [('Today Production %d' % i, K) for i in (1, 2, 3, 4)]))], 'pv.zaehler_tag', {e('Inverter', 'Today Production')}, 'solarman'),
    ]
    for n, H, k, soll, *i in F:
        v = {c['entity'] for c in vorschlag(*_zwei_wr_haus(dict(H), *i))[k] if c['vorbelegbar']}
        ck(v == soll, 'ZWEI_WR_V1 %s: %s statt %s' % (n, sorted(v), sorted(soll)))
    Z_, G_ = _zwei_wr_haus({'Fox (Ost)': (None, 'H3', []), 'Fox (West)': (None, 'H1', [])})   # FoxESS nennt den Wechselrichter hinten
    for g, o in (('Fox (Ost)', 'Ost'), ('Fox (West)', 'West')):
        G_['geraete'][g]['name'] = o
        for m, u in (('PV Power', W), ('PV Energy Today', K), ('PV1 Power', W), ('PV2 Power', W)) + ((('Daily PV Generation', K),) if o == 'Ost' else ()):
            x = 'sensor.' + '_'.join(_falte(m + ' ' + o).split())
            Z_[x] = {'state': '5', 'attributes': {'friendly_name': '%s (%s)' % (m, o), 'unit_of_measurement': u, 'device_class': 'power' if u == W else 'energy', 'state_class': 'measurement' if u == W else 'total_increasing'}}
            G_['entities'][x] = {'integration': 'foxess_modbus', 'geraet': g}
    V_ = vorschlag(Z_, G_)
    ck(not any(c['vorbelegbar'] for c in V_['pv.w']) and {c['entity'] for c in V_['pv.zaehler_tag'] if c['vorbelegbar']} == {'sensor.pv_energy_today_ost', 'sensor.pv_energy_today_west'}, 'ZWEI_WR_V1 der Name steht hinten: %s' % [[c['entity'] for c in V_[k] if c['vorbelegbar']] for k in ('pv.w', 'pv.zaehler_tag')])
    a_ = {c['geraet']: c['gleich'] for c in vorschlag(*_zwei_wr_haus(dict([i1, m1, b1, i2])))['pv.ac_w'] if c.get('gleich')}
    ck(a_.get('Solaredge I1') == ['Solaredge I2'] and a_.get('Solaredge I2') == ['Solaredge I1'] and 'Solaredge I1 M1' not in a_, 'ZWEI_WR_V1: gleichartig sind nur die Wechselrichter %s' % a_)
    ck(not any('gleich' in c for L in vorschlag(*_zwei_wr_haus(dict([i1, m1, b1]))).values() for c in L), 'ZWEI_WR_V1: ein Haus mit einem Wechselrichter bleibt, wie es war')


def _selbst_nebenwert(ck):
    """NEBENWERT_V1 am ausgelieferten Katalog: vier Verwechslungen an erfundenen Haeusern (Vorgabe statt Messwert, Ausgang des Wechselrichters statt PV, Tarifstufe
    statt Preis, ein Wechselrichter statt der Anlage). Je Fall: Rolle, Werte (Geraet, Integration, Entity, Name, Einheit, Zustand), was vorbelegt sein darf."""
    hu_ = [['Inverter', 'huawei_solar', 'sensor.h1', 'Inverter PV 1 power', 'W', '2000'], ['Inverter', 'huawei_solar', 'sensor.h2', 'Inverter PV 2 power', 'W', '2000'], ['Inverter', 'huawei_solar', 'sensor.hd', 'Inverter Daily yield', 'kWh', '20']]
    ba_ = [['Balkon', 'apsystems', 'sensor.bg', 'Solar Balkon Total power', 'W', '400'], ['Balkon', 'apsystems', 'sensor.b1', 'Solar Balkon Power of P1', 'W', '200'], ['Balkon', 'apsystems', 'sensor.b2', 'Solar Balkon Power of P2', 'W', '200'],
           ['Balkon', 'apsystems', 'sensor.bt', 'Solar Balkon Production of today', 'kWh', '2']]
    bd_ = [['Balkon', 'apsystems', 'sensor.bg', 'Solar Balkon Gesamtleistung', 'W', '400'], ['Balkon', 'apsystems', 'sensor.bt', 'Solar Balkon Heutige Erzeugung', 'kWh', '1.4']]
    vi_ = [['Vitosol', 'vicare', 'sensor.vh', 'Vitosol Solarenergie-Erzeugung heute', 'kWh', '3'], ['Vitosol', 'vicare', 'sensor.ve', 'Vitosol Solar energy production today', 'kWh', '3']]
    F = [
        ('Vorgabe Laden', 'akku.lade_w', [['Battery', 'foo', 'sensor.b_soc', 'Battery SoC', '%', '50'], ['Battery', 'foo', 'sensor.b_cmd', 'Battery Charge power command', 'W', '2000'], ['Battery', 'foo', 'sensor.b_ref', 'Battery Commanded charge power', 'W', '2000']], []),
        ('Vorgabe neben Messung', 'akku.lade_w', [['Battery', 'foo', 'sensor.b_soc', 'Battery SoC', '%', '50'], ['Battery', 'foo', 'sensor.b_cmd', 'Battery Requested charge power', 'W', '2000'], ['Battery', 'foo', 'sensor.b_ist', 'Battery Charge power', 'W', '1000'], ['Battery', 'foo', 'sensor.b_dis', 'Battery Discharge power', 'W', '0']], ['sensor.b_ist']),
        ('AC mit Akku', 'pv.w', [['Inverter', 'foo', 'sensor.i_ac', 'Inverter Output power', 'W', '3000'], ['Battery', 'foo', 'sensor.b_w', 'Battery Power', 'W', '500']], []),
        ('AC neben DC', 'pv.w', [['Inverter', 'foo', 'sensor.i_ac', 'Inverter AC power', 'W', '3000'], ['Inverter', 'foo', 'sensor.i_dc', 'Inverter PV power', 'W', '3100']], ['sensor.i_dc']),
        ('Wirkleistung am Hybrid', 'pv.w', [['Hybrid inverter', 'foo', 'sensor.i_ac', 'Hybrid inverter Total active power', 'W', '3000'], ['Hybrid inverter', 'foo', 'sensor.i_ein', 'Hybrid inverter Input power', 'W', '3100'], ['Hybrid inverter', 'foo', 'sensor.i_b', 'Hybrid inverter Battery charge power', 'W', '100']], []),
        ('Eingang ohne Akku', 'pv.w', [['Inverter', 'foo', 'sensor.i_ac', 'Inverter Active power', 'W', '3000'], ['Inverter', 'foo', 'sensor.i_ein', 'Inverter Input power', 'W', '3100']], ['sensor.i_ein']),
        ('Eingang neben Akku', 'pv.w', [['Inverter', 'foo', 'sensor.i_ac', 'Inverter Active power', 'W', '3000'], ['Inverter', 'foo', 'sensor.i_ein', 'Inverter Input power', 'W', '3100'], ['Battery', 'foo', 'sensor.b_w', 'Battery Power', 'W', '500']], []),
        ('AC-Eingang', 'pv.w', [['Inverter', 'foo', 'sensor.i_ein', 'Inverter AC input power', 'W', '3100'], ['Inverter', 'foo', 'sensor.i_pv', 'Inverter PV power', 'W', '3100']], ['sensor.i_pv']),
        ('Eingang deutsch', 'pv.w', [['Wechselrichter', 'foo', 'sensor.i_ac', 'Wechselrichter Wirkleistung', 'W', '3000'], ['Wechselrichter', 'foo', 'sensor.i_ein', 'Wechselrichter Eingangsleistung', 'W', '3100']], ['sensor.i_ein']),
        ('Eingang neben Akku, der nur seinen Ladestand nennt', 'pv.w', [['Inverter', 'foo', 'sensor.i_ein', 'Inverter Input power', 'W', '3100'], ['Inverter', 'foo', 'sensor.i_soc', 'Inverter Bat SOC', '%', '50']], []),
        ('Blockheizkraftwerk', 'pv.w', [['BHKW', 'foo', 'sensor.b', 'BHKW Current power production', 'W', '750'], ['Wechselrichter', 'bar', 'sensor.w', 'Wechselrichter Leistung', 'W', '2000']], ['sensor.w']),
        ('Netzzaehler am P1', 'pv.w', [['P1', 'foo', 'sensor.p', 'P1 Current power production', 'W', '200'], ['P1', 'foo', 'sensor.v', 'P1 Current power consumption', 'W', '0']], []),
        ('Stromproduktion ohne PV', 'pv.w', [['Zaehlerschrank', 'foo', 'sensor.p', 'Zaehlerschrank Aktuelle Stromproduktion', 'W', '200']], []),
        ('USV', 'pv.w', [['USV', 'foo', 'sensor.u', 'USV Wechselrichter Eingangsleistung', 'W', '90']], []),
        ('Klimageraet', 'pv.w', [['Klima', 'foo', 'sensor.k', 'Klimageraet Wechselrichter Eingangsleistung', 'W', '700']], []),
        ('Summe neben ihren Teilen', 'pv.zaehler_tag', [['a', 'utility_meter', 'sensor.o', 'PV Ost Energie heute', 'kWh', '5'], ['a', 'utility_meter', 'sensor.w', 'PV West Energie heute', 'kWh', '5'],
                                                        ['a', 'utility_meter', 'sensor.s', 'PV Energie heute', 'kWh', '10']], ['sensor.s']),
        ('Summe oder zweites Dach', 'pv.zaehler_tag', [['a', 'utility_meter', 'sensor.o', 'PV Garage Energie heute', 'kWh', '5'], ['a', 'utility_meter', 'sensor.s', 'PV Energie heute', 'kWh', '10']], []),
        ('zweiter Wechselrichter mit Nummer', 'pv.zaehler_tag', [['a', 'foo', 'sensor.o', 'Wechselrichter Energie heute', 'kWh', '5'], ['b', 'foo', 'sensor.p', 'Wechselrichter 2 Energie heute', 'kWh', '6']], ['sensor.o', 'sensor.p']),
        ('Stromproduktion neben einem Mikro', 'pv.w', [['Inverter 7', 'enphase_envoy', 'sensor.i', 'Inverter 7', 'W', '300'], ['Zentrale', 'enphase_envoy', 'sensor.z', 'Zentrale Aktuelle Stromproduktion', 'W', '3100']], ['sensor.z']),
        ('Netzdienste', 'netz.w', [['Haus', 'foo', 'sensor.d', 'Haus Netzdienste Leistung', 'W', '0'], ['Haus', 'foo', 'sensor.n', 'Haus Netzleistung', 'W', '700']], ['sensor.n']),
        ('Balkon ohne PV-Wort', 'pv.w', [['Balkon', 'apsystems', 'sensor.g', 'Balkon Gesamtleistung', 'W', '400'], ['Balkon', 'apsystems', 'sensor.e', 'Balkon Leistung von P1', 'W', '200']], ['sensor.g']),
        ('Fronius auf dem Dach, APsystems am Balkon', 'pv.w', [['SolarNet', 'fronius', 'sensor.s', 'SolarNet Power photovoltaics', 'W', '4000'], ['Balkon', 'apsystems', 'sensor.g', 'Solar Balkon Total power', 'W', '400'], ['Balkon', 'apsystems', 'sensor.e', 'Solar Balkon Power of P1', 'W', '200'], ['Balkon', 'apsystems', 'sensor.f', 'Solar Balkon Power of P2', 'W', '200']], []),
        ('Huawei auf dem Dach, APsystems am Balkon', 'pv.w', hu_ + ba_, []),
        ('Huawei auf dem Dach, APsystems am Balkon, heute', 'pv.heute_kwh', hu_ + ba_, []),
        ('das Dach nennt keinen Tageswert', 'pv.heute_kwh', hu_[:2] + ba_, []),
        ('das Dach nennt keinen Tageswert, die Liste', 'pv.zaehler_tag', hu_[:2] + ba_, []),
        ('der Balkon nennt keinen Tageswert', 'pv.heute_kwh', hu_ + ba_[:3], ['sensor.hd']),
        ('Dach und Balkon, die selbst gebaute Summe', 'pv.w', hu_ + ba_ + [['a', 'template', 'sensor.su', 'PV Leistung gesamt', 'W', '4400']], ['sensor.su']),
        ('Dach und Balkon, evcc misst beide', 'pv.w', hu_ + ba_ + [['evcc', 'evcc_intg', 'sensor.%s_pv_power' % 'evcc', 'evcc PV Power', 'W', '4400']], ['sensor.%s_pv_power' % 'evcc', 'sensor.bg']),
        ('nur der Balkon', 'pv.heute_kwh', ba_, ['sensor.bt']),
        ('nur der Balkon, deutsch', 'pv.heute_kwh', bd_, ['sensor.bt']),
        ('das deutsche Dach nennt den Tagesertrag, der Balkon Heutige Erzeugung', 'pv.heute_kwh', [['Wechselrichter', 'huawei_solar', 'sensor.hd', 'Wechselrichter Tagesertrag', 'kWh', '20']] + bd_, []),
        ('das deutsche Dach nennt Heutige Erzeugung', 'pv.zaehler_tag', [['Hybrid', 'foo', 'sensor.f', 'Hybrid Heutige PV-Energie', 'kWh', '20']], ['sensor.f']),
        ('Solarthermie ist keine PV', 'pv.heute_kwh', vi_, []),
        ('Solarthermie ist keine PV, die Liste', 'pv.zaehler_tag', vi_, []),
        ('Solarthermie schliesst den Balkon nicht', 'pv.heute_kwh', vi_ + bd_, ['sensor.bt']),
    ] + [
        ('%s ist nicht die Erzeugung der Anlage' % n_, 'pv.heute_kwh', [['Wechselrichter', 'huawei_solar', 'sensor.hd', 'Wechselrichter Tagesertrag', 'kWh', '20'], ['x', 'template', 'sensor.x', n_, 'kWh', '3']], ['sensor.hd']) for n_ in (
            'Solarthermie Heutiger Ertrag', 'PV Erwartete heutige Erzeugung', 'PV Verbleibende Erzeugung heute', 'PV Direktnutzung heute', 'PV \u00dcberschuss heute', 'PV Heute verkaufte Energie', 'PV Heute abgeregelte Energie')
    ] + [
        ('die PV desselben Herstellers', 'pv.heute_kwh', [['Vitocharge', 'vicare', 'sensor.vp', 'Vitocharge PV-Erzeugung heute', 'kWh', '9']], ['sensor.vp']),
        ('der Balkon an seinem Speicher', 'pv.heute_kwh', ba_ + [['SolarFlow', 'zendure_ha', 'sensor.zf', 'SolarFlow Solar Input Power', 'W', '410']], ['sensor.bt']),
        ('APsystems und die Messsteckdose davor', 'pv.w', [['PV Balkon', 'shelly', 'sensor.s', 'PV Balkon Leistung', 'W', '390'], ['Balkon', 'apsystems', 'sensor.g', 'Solar Balkon Total power', 'W', '400'], ['Balkon', 'apsystems', 'sensor.e', 'Solar Balkon Power of P1', 'W', '200'], ['Balkon', 'apsystems', 'sensor.f', 'Solar Balkon Power of P2', 'W', '200']], ['sensor.g']),
        ('Gesamtleistung bei anderen', 'pv.w', [['Zaehler', 'foo', 'sensor.g', 'Zaehler Gesamtleistung', 'W', '400']], []),
        ('Tageszaehler je Wechselrichter, Zentrale traegt die Summe', 'pv.zaehler_tag', [['Inverter 1', 'foo', 'sensor.g', 'Inverter 1 Energy production today', 'kWh', '1.2'], ['Gateway 9', 'foo', 'sensor.h', 'Gateway 9 Energy production today', 'kWh', '15']], []),
        ('Tageszaehler zweier Wechselrichter', 'pv.zaehler_tag', [['Wechselrichter Ost', 'foo', 'sensor.g', 'Wechselrichter Ost Energie heute', 'kWh', '1.2'], ['Wechselrichter West', 'foo', 'sensor.h', 'Wechselrichter West Energie heute', 'kWh', '1.5']], ['sensor.g', 'sensor.h']),
        ('eine Wallbox', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Ladeleistung', 'kW', '7']], ['sensor.a']),
        ('zwei Wallboxen', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Ladeleistung', 'kW', '7'], ['Charger', 'bar', 'sensor.b', 'Charger Charging power', 'kW', '0']], []),
        ('zwei Wallboxen desselben Herstellers', 'auto.w', [['Garage', 'foo', 'sensor.a', 'Garage Charger power', 'kW', '7'], ['Carport', 'foo', 'sensor.b', 'Carport Charger power', 'kW', '0']], []),
        ('zwei Wallboxen mit Nummer', 'auto.w', [['Wallbox 1', 'foo', 'sensor.a', 'Wallbox 1 Ladeleistung', 'kW', '7'], ['Wallbox 2', 'foo', 'sensor.b', 'Wallbox 2 Ladeleistung', 'kW', '0']], []),
        ('zwei Wallboxen mit Phasen', 'auto.w', [['Wallbox A', 'foo', 'sensor.a', 'Wallbox A Ladeleistung', 'kW', '7'], ['Wallbox A', 'foo', 'sensor.a1', 'Wallbox A Ladeleistung L1', 'kW', '7'],
                                                 ['Wallbox B', 'foo', 'sensor.b', 'Wallbox B Ladeleistung', 'kW', '0'], ['Wallbox B', 'foo', 'sensor.b1', 'Wallbox B Ladeleistung L1', 'kW', '0']], []),
        ('eine Wallbox mit Phasen', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Ladeleistung L1', 'kW', '7'], ['Wallbox', 'foo', 'sensor.b', 'Wallbox Ladeleistung L2', 'kW', '7']], []),
        ('zwei Wallboxen, evcc sagt welche', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Ladeleistung', 'kW', '7'], ['Charger', 'bar', 'sensor.b', 'Charger Charging power', 'kW', '0'],
                                                       ['evcc', 'evcc_intg', 'sensor.evcc_garage_charge_power', 'evcc Garage Charge power', 'kW', '7']], ['sensor.evcc_garage_charge_power', 'sensor.b', 'sensor.a']),
        ('nur AC ohne Akku', 'pv.w', [['Solar inverter', 'foo', 'sensor.i_ac', 'Solar inverter Power', 'W', '3000']], ['sensor.i_ac']),
        ('Tarifstufe', 'preis.jetzt_eur_kwh', [['Tarif', 'foo', 'sensor.p_h', 'Tarif Price high', 'EUR/kWh', '0.30'], ['Tarif', 'foo', 'sensor.p_l', 'Tarif Price low', 'EUR/kWh', '0.20'], ['Tarif', 'foo', 'sensor.p_e', 'Tarif Einspeisepreis', 'EUR/kWh', '0.08']], []),
        ('Tarifstufe neben Preis', 'preis.jetzt_eur_kwh', [['Tarif', 'foo', 'sensor.p_h', 'Tarif Strompreis Hochtarif', 'EUR/kWh', '0.30'], ['Tarif', 'foo', 'sensor.p_n', 'Tarif Strompreis aktuell', 'EUR/kWh', '0.20']], ['sensor.p_n']),
        ('Mikro frei benannt', 'pv.heute_kwh', [['Garage', 'foo', 'sensor.g', 'Garage PV yield today', 'kWh', '1.2'], ['Gaube', 'foo', 'sensor.h', 'Gaube PV yield today', 'kWh', '1.5']], []),
        ('Mikro nach Nummer', 'pv.heute_kwh', [['Inverter 1212', 'foo', 'sensor.g', 'Inverter 1212 Energy production today', 'kWh', '1.2'], ['Inverter 1313', 'foo', 'sensor.h', 'Inverter 1313 Power', 'W', '1500']], []),
        ('Gateway mit Mikros', 'pv.heute_kwh', [['Inverter 1', 'foo', 'sensor.g', 'Inverter 1 Energy production today', 'kWh', '1.2'], ['Gateway 9', 'foo', 'sensor.h', 'Gateway 9 Energy production today', 'kWh', '15']], ['sensor.h']),
        ('Mikro neben Anlage', 'pv.heute_kwh', [['Micro inverter', 'foo', 'sensor.g', 'Micro inverter Energy production today', 'kWh', '1.2'], ['Gateway', 'foo', 'sensor.h', 'Gateway PV energy production today', 'kWh', '15']], ['sensor.h']),
    ]
    for n, k, z, soll in F:
        Z = {}; G = {'entities': {}, 'geraete': {}}
        for g, integ, eid, name, u, w in z:
            Z[eid] = {'state': w, 'attributes': dict({'friendly_name': name, 'unit_of_measurement': u}, **({'device_class': 'power', 'state_class': 'measurement'} if u == 'W' else {'device_class': 'energy', 'state_class': 'total_increasing'} if u == 'kWh' else {}))}
            G['entities'][eid] = {'geraet': 'g ' + g, 'integration': integ}; G['geraete']['g ' + g] = {'name': g}
        v = [c['entity'] for c in vorschlag(Z, G)[k] if c['vorbelegbar']]
        ck(v == soll, 'NEBENWERT_V1 %s: %s statt %s' % (n, v, soll))
        m = sorted(c['entity'] for c in vorschlag(Z, G)[k] if c.get('mehrere') and not c.get('passt_nicht'))   # NUR_EIN_GERAET_V1: zwei Wallboxen -- gefragt, beide gleich gut angeboten
        ck(m == (['sensor.a', 'sensor.b'] if n.startswith('zwei Wallboxen') and 'evcc' not in n else []), 'NUR_EIN_GERAET_V1 %s: gefragt %s' % (n, m))
    # derselbe Name an zwei Geraeten: das eine, an dem die anderen haengen, ist die Anlage
    Z = {'sensor.a': {'state': '1', 'attributes': {'friendly_name': 'Garage PV yield today', 'unit_of_measurement': 'kWh', 'device_class': 'energy', 'state_class': 'total_increasing'}}}
    Z['sensor.b'] = json.loads(json.dumps(Z['sensor.a'])); Z['sensor.b']['attributes']['friendly_name'] = 'Zentrale PV yield today'
    G = {'entities': {'sensor.a': {'geraet': 'g1', 'integration': 'foo'}, 'sensor.b': {'geraet': 'g2', 'integration': 'foo'}}, 'geraete': {'g1': {'name': 'Garage', 'ueber': 'g2'}, 'g2': {'name': 'Zentrale'}}}
    ck([c['entity'] for c in vorschlag(Z, G)['pv.heute_kwh'] if c['vorbelegbar']] == ['sensor.b'], 'NEBENWERT_V1 das obere Geraet ist die Anlage')


def _selbst_zehn_haeuser(ck):
    """FREMD_ZEHN_V1 (ANLAGE_V38, 22.12.2026, Messung an zehn neuen fremden Haeusern) am ausgelieferten Katalog, erfundene Geraete. Je Fall: Rolle, Werte (Geraet, Integration, Entity, Name,
    Einheit, Klasse, Attribute), was vorbelegt sein darf (Reihenfolge zaehlt)."""
    C = '\u00b0C'
    wr = lambda *x: [['WR', 'foo', 'sensor.x%d' % i, 'Wechselrichter Output power' + n, 'W', 'power'] for i, n in enumerate(x)]
    pw = lambda *x: [['WP', 'foo', 'sensor.x%d' % i, 'W\u00e4rmepumpe Leistung' + n, 'W', 'power'] for i, n in enumerate(x)]
    tag = lambda g, i, n, x: [g, i, x, g + ' ' + n, 'kWh', 'energy', {'state_class': 'total_increasing'}]
    diag = lambda *x: [['WR', 'foo', 'sensor.d%d' % i, 'WR ' + n, 'W', 'power', {}, 'diagnostic' if d else None] for i, (n, d) in enumerate(x)]
    F = [
        ('Alarm ist kein Lauf', 'wp.verdichter', [['WP', 'foo', 'binary_sensor.a', 'W\u00e4rmepumpe Verdichter St\u00f6rung', None, None], ['WP', 'foo', 'sensor.d', 'W\u00e4rmepumpe Verdichter Drehzahl', 'rpm', None]], ['sensor.d']),
        ('Melder einer Stoerung', 'wp.verdichter', [['WP', 'foo', 'binary_sensor.a', 'W\u00e4rmepumpe Verdichter', None, 'problem']], []),
        ('Melder', 'wp.verdichter', [['WP', 'foo', 'binary_sensor.a', 'W\u00e4rmepumpe Verdichter', None, 'running']], ['binary_sensor.a']),
        ('laeuft aus der Stromaufnahme', 'wp.verdichter', pw(''), ['sensor.x0']),
        ('Stromaufnahme neben der Drehzahl', 'wp.verdichter', pw('') + [['WP', 'foo', 'sensor.d', 'W\u00e4rmepumpe Verdichter Drehzahl', 'rpm', None]], ['sensor.d']),
        ('Stromaufnahme an zwei Phasen', 'wp.verdichter', pw(' L1', ' L2'), []),
        ('Kompressor in der Werkstatt', 'wp.verdichter', [['Werkstatt', 'foo', 'sensor.k', 'Werkstatt Kompressor Leistung', 'W', 'power']], []),
        ('Brauchwasser-Waermepumpe heizt nicht', 'wp.verdichter', [['Brauchwasser-W\u00e4rmepumpe', 'foo', 'sensor.k', 'Brauchwasser-W\u00e4rmepumpe Leistung', 'W', 'power']], []),
        ('Nennleistung einer Vitocal', 'wp.verdichter', [['Vitocal', 'vicare', 'sensor.n', 'Vitocal Compressor power', 'kW', 'power'], ['Vitocal', 'vicare', 'sensor.p', 'Vitocal Power consumption', 'kW', 'power']], ['sensor.p']),
        ('moegliche Ladeleistung', 'akku.lade_w', [['Akku', 'foo', 'sensor.a', 'Akku Available charging power', 'W', 'power']], []),
        ('Phasen und Summe', 'pv.ac_w', wr(' L1', ' L2', ' L3', ' total'), ['sensor.x3']),
        ('Phasen und schlichte Summe', 'pv.ac_w', wr(' L1', ' L2', ' L3', ''), ['sensor.x3']),
        ('nur Phasen', 'pv.ac_w', wr(' L1', ' L2', ' L3'), ['sensor.x0', 'sensor.x1', 'sensor.x2']),
        ('zwei Wechselrichter, einer ohne Nummer', 'pv.ac_w', wr('', ' 2'), ['sensor.x0', 'sensor.x1']),
        ('Phasen der Waermepumpe', 'wp.el_w', pw('', ' L1', ' L2'), ['sensor.x0']),
        ('Aussentemperatur eines Autos', 'aussen.kessel_c', [['Auto', 'foo', 'sensor.a', 'Auto Outside temperature', C, 'temperature'], ['Auto', 'foo', 'sensor.k', 'Auto Odometer', 'km', 'distance']], []),
        ('Aussenfuehler', 'aussen.kessel_c', [['Garten', 'foo', 'sensor.a', 'Garten Au\u00dfentemperatur', C, 'temperature']], ['sensor.a']),
        ('drei Wechselrichter und ein Balkonspeicher', 'pv.heute_kwh', [tag('Dach (1)', 'foo', 'Daily yield', 'sensor.a'), tag('Dach (2)', 'foo', 'Daily yield', 'sensor.b'), tag('Balkon', 'bar', 'Daily production', 'sensor.c')], []),
        ('ein Balkonspeicher', 'pv.heute_kwh', [tag('Balkon', 'bar', 'Daily production', 'sensor.c')], ['sensor.c']),
        ('zwei Geraete, gleich gut', 'pv.w', [['Dach', 'foo', 'sensor.a', 'Dach Solar power', 'W', 'power'], ['Zentrale', 'bar', 'sensor.b', 'Zentrale Solar power', 'W', 'power']], []),
        ('der schlichte Name', 'puffer.oben_c', [['Kessel', 'foo', 'sensor.kessel_buffer_stage_1_top', 'Kessel Buffer stage 1 top temperature', C, 'temperature'], ['Kessel', 'foo', 'sensor.kessel_buffer_top', 'Kessel Buffer top temperature', C, 'temperature']], ['sensor.kessel_buffer_top', 'sensor.kessel_buffer_stage_1_top']),
        ('drei gleiche mit Nummer', 'aussen.kessel_c', [['Haus', 'foo', 'sensor.a', 'Haus Outdoor sensor 1', C, 'temperature'], ['Haus', 'foo', 'sensor.b', 'Haus Outdoor sensor 2', C, 'temperature']], []),
        ('Wallbox misst die Sonne', 'pv.w', [['Box', 'v2c', 'sensor.a', 'Box Photovoltaic power', 'W', 'power']], []),
        ('Wallbox laedt keinen Akku', 'akku.lade_w', [['EVSE 1', 'foo', 'sensor.a', 'EVSE 1 Charge power', 'W', 'power']], []),
        ('ein- oder dreiphasig', 'auto.modus', [['Wallbox', 'foo', 'select.a', 'Wallbox Charge mode', None, None, {'options': ['monophasic', 'threephasic']}]], []),
        ('Lademodus', 'auto.modus', [['Wallbox', 'foo', 'select.a', 'Wallbox Charge mode', None, None, {'options': ['fast', 'solar', 'stop']}]], ['select.a']),
        ('alles Diagnose', 'pv.w', diag(('PV power', 1), ('Netz Leistung', 1), ('Last Leistung', 1)), ['sensor.d0']),
        ('ein Diagnosewert', 'pv.w', diag(('PV power', 1), ('Netz Leistung', 0), ('Last Leistung', 0)), []),
        ('zu wenig fuer ein Urteil', 'pv.w', diag(('PV power', 1), ('Netz Leistung', 1)), []),
        ('Abluft ist kein Abgas', 'kessel.abgas_c', [['Haus', 'foo', 'sensor.a', 'Haus Exhaust air', C, 'temperature']], []),
        ('Heissgas ist kein Abgas', 'kessel.abgas_c', [['Haus', 'foo', 'sensor.a', 'Haus Exhaust temperature', C, 'temperature'], ['Haus', 'foo', 'sensor.b', 'Haus Compressor speed', 'rpm', None]], []),
        ('Abgas', 'kessel.abgas_c', [['Kessel', 'foo', 'sensor.a', 'Kessel Abgastemperatur', C, 'temperature']], ['sensor.a']),
        ('Betriebsart eines Akkus', 'wp.betriebsart', [['Haus', 'foo', 'select.a', 'Haus Operation mode', None, None, {'options': ['a', 'b']}]], []),
        ('SG Ready am Wechselrichter', 'wp.sg_zustand', [['S10', 'foo', 'sensor.a', 'S10 SG Ready status', None, None], ['S10', 'foo', 'sensor.b', 'S10 Battery power', 'W', 'power']], []),
        ('SG Ready an der Waermepumpe', 'wp.sg_zustand', [['WP', 'foo', 'sensor.a', 'WP SG Ready status', None, None]], ['sensor.a']),
        ('Wallbox im Speicher', 'auto.w', [['S10', 'foo', 'sensor.a', 'S10 Wallbox solar power', 'W', 'power'], ['S10', 'foo', 'sensor.b', 'S10 Wallbox power', 'W', 'power']], ['sensor.b']),
    ]
    F4 = [   # die Funde der vierten Zweitpruefung (22.12.2026), dieselbe Form; Geraet None = ohne Geraet
        ('zwei Hausakkus, dahinter das Auto', 'akku.soc', [['BYD', 'byd', 'sensor.a', 'BYD Battery SoC', '%', 'battery'], ['GEN24', 'fronius_modbus', 'sensor.b', 'GEN24 Battery SoC', '%', 'battery'], ['Ioniq', 'kia_uvo', 'sensor.c', 'Ioniq SoC', '%', 'battery']], []),
        ('zwei Aussenfuehler, dahinter die Kamera', 'aussen.kessel_c', [['Garten', 'x', 'sensor.a', 'Garten Au\xdfentemperatur', '\xb0C', 'temperature'], ['Nord', 'y', 'sensor.b', 'Nord Au\xdfentemperatur', '\xb0C', 'temperature'], ['Kamera', 'reolink', 'sensor.c', 'Au\xdfenkamera Temperatur', '\xb0C', 'temperature']], []),
        ('die selbst gebaute Summe', 'pv.w', [['HM-800 1', 'opendtu', 'sensor.a', 'HM-800 1 PV Leistung', 'W', 'power'], ['HM-800 2', 'opendtu', 'sensor.b', 'HM-800 2 PV Leistung', 'W', 'power'], [None, 'template', 'sensor.s', 'PV Leistung gesamt', 'W', 'power']], ['sensor.s']),
        ('die Gruppe ueber zwei Mikros', 'pv.heute_kwh', [['HM-800 1', 'opendtu', 'sensor.a', 'HM-800 1 PV Ertrag heute', 'kWh', 'energy', {'state_class': 'total_increasing'}], ['HM-800 2', 'opendtu', 'sensor.b', 'HM-800 2 PV Ertrag heute', 'kWh', 'energy', {'state_class': 'total_increasing'}], [None, 'group', 'sensor.s', 'PV Ertrag heute', 'kWh', 'energy', {'state_class': 'total_increasing'}]], ['sensor.s']),
        ('SolarEdge neben zwei Balkon-Mikros', 'pv.w', [['HM-400 1', 'opendtu', 'sensor.a', 'HM-400 1 PV Leistung', 'W', 'power'], ['HM-400 2', 'opendtu', 'sensor.b', 'HM-400 2 PV Leistung', 'W', 'power'], ['SolarEdge', 'solaredge', 'sensor.s', 'SolarEdge PV Leistung gesamt', 'W', 'power']], []),
        ('Hausverbrauch ohne Wallbox', 'auto.w', [[None, 'template', 'sensor.a', 'Hausverbrauch ohne Wallbox Leistung', 'W', 'power']], []),
        ('without wallbox', 'auto.w', [[None, 'template', 'sensor.a', 'Home consumption without wallbox power', 'W', 'power']], []),
        ('verfuegbare Leistung', 'auto.w', [[None, 'template', 'sensor.a', 'Verf\xfcgbare Wallbox Leistung', 'W', 'power']], []),
        ('Leistungsgrenze', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Leistungsgrenze', 'W', 'power']], []),
        ('Netz ohne Wallbox ist das Netz', 'netz.w', [[None, 'template', 'sensor.a', 'Netz ohne Wallbox Leistung', 'W', 'power']], ['sensor.a']),
        ('die Wallbox neben ihrer Grenze', 'auto.w', [['go-e', 'goecharger', 'sensor.g', 'go-e Ladeleistung', 'kW', 'power'], [None, 'template', 'sensor.a', 'Verf\xfcgbare Wallbox Leistung', 'W', 'power']], ['sensor.g']),
        ('Wallbox Leistung', 'auto.w', [['Wallbox', 'foo', 'sensor.a', 'Wallbox Leistung', 'W', 'power']], ['sensor.a']),
        ('SG Ready am KNX neben einem Akku', 'wp.sg4', [[None, 'knx', 'switch.a', 'WP SG Ready', None, None], [None, 'knx', 'sensor.b', 'Batterie Leistung', 'W', 'power']], ['switch.a']),
        ('Abgas am Modbus neben der Waermepumpe', 'kessel.abgas_c', [[None, 'modbus', 'sensor.a', 'Kessel Abgastemperatur', '\xb0C', 'temperature'], [None, 'modbus', 'sensor.b', 'WP Kompressor Drehzahl', 'rpm', None]], ['sensor.a']),
        ('Vorlagen nebeneinander', 'aussen.kessel_c', [[None, 'template', 'sensor.a', 'Au\xdfentemperatur', '\xb0C', 'temperature'], [None, 'template', 'sensor.b', 'Auto Kilometerstand', 'km', 'distance']], ['sensor.a']),
        ('Waermepumpe mit eigenen PV-Werten', 'wp.betriebsart', [['iDM', 'idm_heatpump', 'select.a', 'iDM Betriebsart', None, None, {'options': ['a', 'b']}], ['iDM', 'idm_heatpump', 'sensor.b', 'iDM Batterie F\xfcllstand', '%', None], ['iDM', 'idm_heatpump', 'sensor.c', 'iDM PV Produktion', 'W', 'power']], ['select.a']),
        ('ihr Smart-Grid-Zustand', 'wp.sg_zustand', [['iDM', 'idm_heatpump', 'sensor.a', 'iDM Smart Grid Status', None, None], ['iDM', 'idm_heatpump', 'sensor.b', 'iDM Batterie F\xfcllstand', '%', None]], ['sensor.a']),
        ('Relais am ESP neben einem Akku', 'wp.sg4', [['Technik', 'esphome', 'switch.a', 'Technik WP SG Ready', None, None], ['Technik', 'esphome', 'sensor.b', 'Technik Batterie Spannung', 'V', None]], ['switch.a']),
        ('Klimageraet mit Steckdose', 'wp.verdichter', [['Klima', 'shelly', 'sensor.a', 'Klima W\xe4rmepumpe Leistung', 'W', 'power']], []),
        ('Pool', 'wp.verdichter', [['Pool', 'shelly', 'sensor.a', 'Pool W\xe4rmepumpe Leistung', 'W', 'power']], []),
        ('Trockner', 'wp.verdichter', [['W\xe4rmepumpentrockner', 'shelly', 'sensor.a', 'W\xe4rmepumpentrockner Leistung', 'W', 'power']], []),
        ('Trockner ist keine Stromaufnahme der Waermepumpe', 'wp.el_w', [['W\xe4rmepumpentrockner', 'shelly', 'sensor.a', 'W\xe4rmepumpentrockner Leistung', 'W', 'power']], []),
        ('Pool ist keine', 'wp.el_w', [['Pool', 'shelly', 'sensor.a', 'Pool W\xe4rmepumpe Leistung', 'W', 'power']], []),
        ('Vitocal', 'wp.betriebsart', [['Vitocal 200', 'vicare', 'select.a', 'Vitocal 200 Betriebsart', None, None, {'options': ['a', 'b']}]], ['select.a']),
        ('HeishaMon', 'wp.betriebsart', [['HeishaMon', 'mqtt', 'select.a', 'HeishaMon Operating Mode', None, None, {'options': ['a', 'b']}]], ['select.a']),
        ('Vitodens ist keine', 'wp.betriebsart', [['Vitodens', 'vicare', 'select.a', 'Vitodens Betriebsart', None, None, {'options': ['a', 'b']}]], []),
        ('Zahl im Namen des Geraets', 'pv.ac_w', [['Symo 10.0', 'fronius', 'sensor.x0', 'Symo 10.0 Wechselrichter AC Leistung L1', 'W', 'power'], ['Symo 10.0', 'fronius', 'sensor.x1', 'Symo 10.0 Wechselrichter AC Leistung L2', 'W', 'power'], ['Symo 10.0', 'fronius', 'sensor.x2', 'Symo 10.0 Wechselrichter AC Leistung L3', 'W', 'power'], ['Symo 10.0', 'fronius', 'sensor.x3', 'Symo 10.0 Wechselrichter AC Leistung gesamt', 'W', 'power']], ['sensor.x3']),
        ('Phase A bis C neben der Summe', 'wp.el_w', [['W\xe4rmepumpe LWZ 5', 'foo', 'sensor.x0', 'W\xe4rmepumpe LWZ 5 Phase A Leistung', 'W', 'power'], ['W\xe4rmepumpe LWZ 5', 'foo', 'sensor.x1', 'W\xe4rmepumpe LWZ 5 Phase B Leistung', 'W', 'power'], ['W\xe4rmepumpe LWZ 5', 'foo', 'sensor.x2', 'W\xe4rmepumpe LWZ 5 Phase C Leistung', 'W', 'power'], ['W\xe4rmepumpe LWZ 5', 'foo', 'sensor.x3', 'W\xe4rmepumpe LWZ 5 Leistung', 'W', 'power']], ['sensor.x3']),
        ('je Phase ein Geraet, die Summe selbst gebaut', 'wp.el_w', [['WP L1', 'shelly', 'sensor.x1', 'WP L1 Leistung', 'W', 'power'], ['WP L2', 'shelly', 'sensor.x2', 'WP L2 Leistung', 'W', 'power'], ['WP L3', 'shelly', 'sensor.x3', 'WP L3 Leistung', 'W', 'power'], [None, 'template', 'sensor.s', 'WP Leistung gesamt', 'W', 'power']], ['sensor.s']),
        ('zwei Wechselrichter', 'pv.ac_w', [['WR 1', 'foo', 'sensor.x1', 'Wechselrichter 1 AC Leistung', 'W', 'power'], ['WR 2', 'foo', 'sensor.x2', 'Wechselrichter 2 AC Leistung', 'W', 'power']], ['sensor.x1', 'sensor.x2']),
        ('Aquarium', 'ww.oben_c', [['Aqua', 'esphome', 'sensor.a', 'Fish Tank Water Temperature', '\xb0C', 'temperature']], []),
        ('Wassertank', 'ww.oben_c', [[None, 'template', 'sensor.a', 'Wassertank Temperatur', '\xb0C', 'temperature']], []),
        ('Speicher der Luftwaermepumpe', 'ww.oben_c', [['MELCloud', 'melcloud', 'sensor.a', 'MELCloud Tank water temperature', '\xb0C', 'temperature']], ['sensor.a']),
        ('Klimasensor aussen', 'aussen.kessel_c', [['Klimasensor', 'homematicip_local', 'sensor.a', 'Klimasensor Au\xdfen Temperatur', '\xb0C', 'temperature']], ['sensor.a']),
        ('Aussenklima', 'aussen.kessel_c', [['Au\xdfenklima', 'zha', 'sensor.a', 'Au\xdfenklima Temperatur', '\xb0C', 'temperature']], ['sensor.a']),
        ('Klimaanlage', 'aussen.kessel_c', [['Klimaanlage', 'x', 'sensor.a', 'Klimaanlage Au\xdfentemperatur', '\xb0C', 'temperature']], []),
        ('Heizung Verdichter', 'wp.verdichter', [[None, 'template', 'binary_sensor.a', 'Heizung Verdichter', None, None]], ['binary_sensor.a']),
        ('Verdichter Heizung', 'wp.verdichter', [['Luxtronik', 'luxtronik2', 'binary_sensor.a', 'Luxtronik Verdichter Heizung', None, None]], ['binary_sensor.a']),
        ('Heizung des Verdichters', 'wp.verdichter', [['WP', 'foo', 'binary_sensor.a', 'WP Compressor heater', None, None]], []),
        ('Fahrzeug verbunden', 'auto.verbunden', [['Wallbox', 'foo', 'binary_sensor.a', 'Wallbox Fahrzeug verbunden', None, 'connectivity']], ['binary_sensor.a']),
        ('Manuell oder Automatik', 'auto.modus', [['Wallbox', 'foo', 'select.a', 'Wallbox Lademodus', None, None, {'options': ['Manuell', 'Automatik']}]], ['select.a']),
        ('Auswahl in Zahlen', 'auto.modus', [['Wallbox', 'foo', 'select.a', 'Wallbox Lademodus', None, None, {'options': ['3', '4', '5']}]], ['select.a']),
        ('von Hand in YAML neben einem Akku', 'wp.sg4', [[None, None, 'switch.a', 'SG Ready State4 On', None, None], [None, None, 'sensor.b', 'Batterie Leistung', 'W', 'power']], ['switch.a']),
        ('zwei Fuehler von Hand in YAML', 'ww.oben_c', [[None, None, 'sensor.a', 'Warmwasser Temperatur', '\xb0C', 'temperature'], [None, None, 'sensor.b', 'Temperatur Warmwasser', '\xb0C', 'temperature']], []),
        ('zwei Vorlagen', 'ww.oben_c', [[None, 'template', 'sensor.a', 'Warmwasser Temperatur', '\xb0C', 'temperature'], [None, 'template', 'sensor.b', 'Temperatur Warmwasser', '\xb0C', 'temperature']], []),
        ('ein Fuehler von Hand in YAML', 'ww.oben_c', [[None, None, 'sensor.a', 'Warmwasser Temperatur', '\xb0C', 'temperature']], ['sensor.a']),
        ('die Steckdose der Pumpe misst sich selbst', 'ww.oben_c', [['Warmwasserpumpe DECT200', 'fritzbox', 'sensor.a', 'Warmwasserpumpe DECT200 Temperatur', '\xb0C', 'temperature']], []),
        ('Waermepumpen-Manager', 'wp.betriebsart', [[None, None, 'select.a', 'Stiebel Eltron WPM_3i Betriebsart', None, None, {'options': ['a', 'b']}]], ['select.a']),
        ('ISG', 'wp.betriebsart', [[None, None, 'select.stiebel_eltron_wpm_operation_mode', 'Betriebsart', None, None, {'options': ['a', 'b']}]], ['select.stiebel_eltron_wpm_operation_mode']),
    ]

    def welt(z):
        Z = {}; G = {'entities': {}, 'geraete': {}}
        for g, integ, eid, name, u, kl, *r in z:
            Z[eid] = {'state': 'off' if eid.startswith(('binary', 'switch')) else 'a' if u is None else '10', 'attributes': dict({'friendly_name': name}, **dict({'unit_of_measurement': u} if u else {}, **dict({'device_class': kl} if kl else {}, **(r[0] if r else {})))),
                      'last_updated': '2026-12-22T10:00:00+00:00'}
            G['entities'][eid] = dict({'integration': integ}, **dict({'geraet': 'g ' + g} if g else {}, **({'art': r[1]} if len(r) > 1 and r[1] else {})))
            if g:
                G['geraete']['g ' + g] = {'name': g}
        return Z, G
    F5 = [   # die Funde der Nachmessung an zehn wieder anderen Haeusern (22.12.2026)
        ('ZWEI_WR_V1 zwei Wechselrichter, einer heisst anders', 'pv.w', [['Inverter', 'foo', 'sensor.a', 'Inverter PV power', 'W', 'power'], ['Garage', 'foo', 'sensor.b', 'Garage PV power', 'W', 'power']], []),
        ('ZWEI_WR_V1 Typschild statt Wechselrichter', 'pv.w', [['Wechselrichter', 'foo', 'sensor.a', 'Wechselrichter PV Leistung', 'W', 'power'], ['STP 8000', 'foo', 'sensor.b', 'STP 8000 PV Leistung', 'W', 'power']], []),
        ('ZWEI_WR_V1 die Zentrale spricht fuer alle', 'pv.w', [['Inverter', 'foo', 'sensor.a', 'Inverter PV power', 'W', 'power'], ['Envoy 12', 'foo', 'sensor.b', 'Envoy 12 PV power', 'W', 'power']], ['sensor.b']),
        ('ZWEI_WR_V1 zwei mit Nummer, der dritte heisst anders', 'pv.heute_kwh', [['Powador 1', 'foo', 'sensor.a', 'Powador 1 PV yield today', 'kWh', 'energy'], ['Powador 2', 'foo', 'sensor.b', 'Powador 2 PV yield today', 'kWh', 'energy'], ['STP 8000', 'foo', 'sensor.c', 'STP 8000 PV yield today', 'kWh', 'energy']], []),
        ('ZWEI_WR_V1 zwei mit Nummer an ihrer Anlage', 'pv.heute_kwh', [['S10 X Inverter 1', 'foo', 'sensor.a', 'S10 X Inverter 1 PV yield today', 'kWh', 'energy'], ['S10 X Inverter 2', 'foo', 'sensor.b', 'S10 X Inverter 2 PV yield today', 'kWh', 'energy'], ['S10 X', 'foo', 'sensor.c', 'S10 X PV yield today', 'kWh', 'energy']], ['sensor.c']),
        ('ZWEI_WR_V1 zwei Ausgaenge in der Liste', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Nord', 'foo', 'sensor.b', 'Wechselrichter Nord AC Leistung', 'W', 'power']], ['sensor.a', 'sensor.b']),
        ('ZWEI_WR_V1 einer in W, einer in kW', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Nord', 'foo', 'sensor.b', 'Wechselrichter Nord AC Leistung', 'kW', 'power']], ['sensor.a', 'sensor.b']),
        ('ZWEI_WR_V1 dieselbe Leistung in W und in kW', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.b', 'Wechselrichter Sued AC Power', 'kW', 'power']], ['sensor.a']),
        ('ZWEI_WR_V1 die Messsteckdose am Wechselrichter', 'pv.ac_w', [['Wechselrichter', 'shelly', 'sensor.a', 'Wechselrichter AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.b', 'Wechselrichter Sued AC Leistung', 'kW', 'power']], []),
        ('ZWEI_WR_V1 selbst umgerechnet', 'pv.ac_w', [[None, 'template', 'sensor.a', 'Wechselrichter AC Leistung Watt', 'W', 'power'], ['Wechselrichter', 'foo', 'sensor.b', 'Wechselrichter AC Leistung', 'kW', 'power']], []),
        ('ZWEI_WR_V1 am Hybrid meldet der zweite keinen Ausgang', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.c', 'Wechselrichter Sued PV Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.s', 'Wechselrichter Sued Batterie Ladestand', '%', 'battery'], ['Wechselrichter Nord', 'foo', 'sensor.b', 'Wechselrichter Nord PV Leistung', 'W', 'power']], []),
        ('ZWEI_WR_V1 der zweite nennt nur sein Modulfeld', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.c', 'Wechselrichter Sued PV1 Leistung', 'W', 'power'], ['Wechselrichter Nord', 'foo', 'sensor.b', 'Wechselrichter Nord PV1 Leistung', 'W', 'power']], []),
        ('ZWEI_WR_V1 die Zentrale misst den Ausgang aller', 'pv.ac_w', [['Gateway', 'foo', 'sensor.a', 'Gateway Wechselrichter AC Leistung', 'W', 'power'], ['Wechselrichter 1', 'foo', 'sensor.b', 'Wechselrichter 1 PV Leistung', 'W', 'power'], ['Wechselrichter 2', 'foo', 'sensor.c', 'Wechselrichter 2 PV Leistung', 'W', 'power']], ['sensor.a']),
        ('ZWEI_WR_V1 einer von zweien meldet keinen Ausgang', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.c', 'Wechselrichter Sued PV Leistung', 'W', 'power'], ['Wechselrichter Nord', 'foo', 'sensor.b', 'Wechselrichter Nord PV Leistung', 'W', 'power']], []),
        ('ZWEI_WR_V1 ein Ausgang, die Zentrale nennt nur die PV', 'pv.ac_w', [['Wechselrichter Sued', 'foo', 'sensor.a', 'Wechselrichter Sued AC Leistung', 'W', 'power'], ['Wechselrichter Sued', 'foo', 'sensor.c', 'Wechselrichter Sued PV Leistung', 'W', 'power'], ['Gateway', 'foo', 'sensor.b', 'Gateway PV Leistung', 'W', 'power']], ['sensor.a']),
        ('ganz und ohne Garage', 'pv.zaehler_tag', [[None, 'template', 'sensor.a', 'PV Ertrag heute', 'kWh', 'energy'], [None, 'template', 'sensor.b', 'PV Ertrag heute ohne Garage', 'kWh', 'energy']], ['sensor.a']),
        ('ohne Heizstab', 'wp.el_w', [[None, 'template', 'sensor.a', 'Heat pump power without backup heater', 'W', 'power'], [None, 'template', 'sensor.b', 'Heat pump power', 'W', 'power']], ['sensor.b']),
        ('gesamt neben Heizen und Warmwasser', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Total power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.c', 'Heat pump Hot water power', 'W', 'power']], ['sensor.a']),
        ('Heizen und Warmwasser ohne gesamt', 'wp.el_w', [['Heat pump', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.c', 'Heat pump Hot water power', 'W', 'power']], ['sensor.b', 'sensor.c']),
        ('Leistung neben Heizen und Warmwasser', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.c', 'Heat pump Hot water power', 'W', 'power']], ['sensor.a']),
        ('Leistung nur neben Heizen', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power']], []),
        ('gesamt nur neben Heizen', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Total power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power']], ['sensor.a']),
        ('Anlage im Namen eines von zwei Zaehlern', 'pv.w', [['PV Anlage Garage', 'shelly', 'sensor.a', 'PV Anlage Garage Leistung', 'W', 'power'], ['PV Dach', 'shelly', 'sensor.b', 'PV Dach Leistung', 'W', 'power']], []),
        ('Anlage im Namen, anderer Hersteller', 'pv.w', [['PV Anlage Garage', 'foo', 'sensor.a', 'PV Anlage Garage Leistung', 'W', 'power'], ['PV Dach', 'foo', 'sensor.b', 'PV Dach Leistung', 'W', 'power']], []),
        ('gesamt am anderen Geraet', 'wp.el_w', [['Heat pump 1', 'foo', 'sensor.a', 'Heat pump Total power', 'W', 'power'], ['Heat pump 2', 'foo', 'sensor.b', 'Heat pump Heating power', 'W', 'power']], ['sensor.b', 'sensor.a']),
        ('Gesamtleistung in einem Wort', 'wp.el_w', [['W\xe4rmepumpe', 'foo', 'sensor.a', 'W\xe4rmepumpe Gesamtleistung', 'W', 'power'], ['W\xe4rmepumpe', 'foo', 'sensor.b', 'W\xe4rmepumpe Heizen Leistung', 'W', 'power']], ['sensor.a']),
        ('Verdichter neben Luefter und Pumpe', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Compressor power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.b', 'Heat pump Fan power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.c', 'Heat pump Loop pump power', 'W', 'power']], ['sensor.a']),
        ('gerechnete Werte neben den Phasen', 'wp.el_w', [[None, 'template', 'sensor.m', 'WP Leistung Modell', 'W', 'power'], [None, 'template', 'sensor.t', 'WP Leistung theoretisch', 'W', 'power'], [None, 'template', 'sensor.u', 'WP genutzter \xdcberschuss Leistung', 'W', 'power'], [None, 'template', 'sensor.n', 'WP Netzbezug Leistung', 'W', 'power']] + [['Shelly WP Kompressor', 'shelly', 'sensor.x%d' % i, 'Shelly WP Kompressor Phase %d Leistung' % i, 'W', 'power'] for i in (1, 2, 3)], ['sensor.x1', 'sensor.x2', 'sensor.x3']),
        ('nur der Ueberschuss', 'wp.el_w', [[None, 'template', 'sensor.u', 'W\xe4rmepumpe PV-\xdcberschuss Leistung', 'W', 'power']], []),
        ('Verdichter neben der Stromaufnahme', 'wp.el_w', [['Heat pump', 'foo', 'sensor.a', 'Heat pump Compressor power', 'W', 'power'], ['Heat pump', 'foo', 'sensor.d', 'Heat pump Power consumption', 'W', 'power']], ['sensor.d']),
        ('Gehaeusefuehler der Wallbox ist nicht draussen', 'aussen.kessel_c', [['openevse_mock_config', 'openevse', 'sensor.a', 'openevse_mock_config Ambient temperature', '\u00b0C', 'temperature']], []),
        ('Ecodan: tank temperature ist das Warmwasser', 'ww.oben_c', [['Ecodan', 'melcloud', 'sensor.a', 'Ecodan Tank temperature', '\u00b0C', 'temperature'], ['Ecodan', 'melcloud', 'sensor.b', 'Ecodan Mixing tank temperature', '\u00b0C', 'temperature']], ['sensor.a']),
        ('NRGkick: total active power', 'auto.w', [['NRGkick Test', 'nrgkick', 'sensor.a', 'NRGkick Test Total active power', 'W', 'power'], ['NRGkick Test', 'nrgkick', 'sensor.b', 'NRGkick Test L1 active power', 'W', 'power']], ['sensor.a']),
        ('Kaelteleistung ist kein Strom', 'wp.el_w', [['W\xe4rmepumpe', 'foo', 'sensor.a', 'W\xe4rmepumpe Elektrische Leistung', 'W', 'power'], ['W\xe4rmepumpe', 'foo', 'sensor.b', 'W\xe4rmepumpe K\xe4lteleistung', 'W', 'power'], ['W\xe4rmepumpe', 'foo', 'sensor.c', 'W\xe4rmepumpe Umweltleistung', 'W', 'power']], ['sensor.a']),
        ('nur ohne Heizstab', 'wp.el_w', [[None, 'template', 'sensor.a', 'Heat pump power without backup heater', 'W', 'power']], ['sensor.a']),
        ('ohne Garage, der ganze Wert taugt nicht', 'pv.w', [['WR', 'foo', 'sensor.a', 'PV Leistung ohne Garage', 'W', 'power'], ['WR', 'foo', 'sensor.b', 'PV Leistung', 'W', 'power', {}, 'diagnostic'], ['WR', 'foo', 'sensor.c', 'WR Netz Leistung', 'W', 'power']], []),
        ('gesamt neben ohne Balkonkraftwerk', 'pv.w', [[None, 'template', 'sensor.a', 'PV Leistung ohne Balkonkraftwerk', 'W', 'power'], [None, 'template', 'sensor.b', 'PV Leistung gesamt', 'W', 'power']], ['sensor.b']),
        ('ohne Garage neben der Garage', 'pv.w', [[None, 'template', 'sensor.a', 'PV Leistung ohne Garage', 'W', 'power'], [None, 'template', 'sensor.b', 'PV Leistung Garage', 'W', 'power']], []),
        ('beide Teile zusammen', 'pv.ac_w', [['WR', 'foo', 'sensor.a', 'Wechselrichter AC Leistung ohne Garage', 'W', 'power'], ['WR 2', 'foo', 'sensor.b', 'Wechselrichter AC Leistung Garage', 'W', 'power']], ['sensor.a', 'sensor.b']),
        ('ein Dach fehlt, das Ganze steht woanders', 'pv.prognose_morgen_daecher_kwh', [[None, 'template', 'sensor.a', 'PV Prognose morgen', 'MWh', 'energy'], [None, 'template', 'sensor.c', 'PV Prognose morgen Rest', 'kWh', 'energy'], [None, 'template', 'sensor.b', 'PV Prognose morgen Rest ohne Westdach', 'kWh', 'energy']], []),
        ('ein Dach fehlt ist kein Dach', 'pv.prognose_morgen_daecher_kwh', [[None, 'template', 'sensor.a', 'PV Prognose morgen', 'kWh', 'energy'], [None, 'template', 'sensor.b', 'PV Prognose morgen ohne Westdach', 'kWh', 'energy']], ['sensor.a']),
        ('andere Einheit ist nicht das Ganze', 'pv.w', [[None, 'template', 'sensor.a', 'PV Leistung ohne Garage', 'W', 'power'], [None, 'template', 'sensor.b', 'PV Leistung', '%', None]], ['sensor.a']),
        ('Verbrauchsprognose', 'pv.prognose_heute_kwh', [['VRM', 'victron_remote_monitoring', 'sensor.a', 'VRM Estimated energy consumption - Today', 'kWh', 'energy'], ['VRM', 'victron_remote_monitoring', 'sensor.b', 'VRM Estimated energy production - Today', 'kWh', 'energy']], ['sensor.b']),
        ('Verbrauchsprognose je Dach', 'pv.prognose_morgen_daecher_kwh', [['VRM', 'victron_remote_monitoring', 'sensor.a', 'VRM Gesch\xe4tzter Energieverbrauch - Morgen', 'kWh', 'energy']], []),
        ('Rest gesamt', 'pv.prognose_rest_kwh', [[None, 'template', 'sensor.a', 'Prognose Rest heute', 'kWh', 'energy'], [None, 'template', 'sensor.b', 'Prognose Rest heute gesamt', 'kWh', 'energy']], ['sensor.b', 'sensor.a']),
        ('Einspeisung nach Tarif', 'pv.heute_kwh', [['P1', 'huisbaasje', 'sensor.a', 'Energy production peak today', 'kWh', 'energy', {'state_class': 'total_increasing'}]], []),
        ('Zaehler mit Gas', 'pv.heute_kwh', [['Z', 'foo', 'sensor.a', 'Z Energy production today', 'kWh', 'energy', {'state_class': 'total_increasing'}], ['Z', 'foo', 'sensor.b', 'Z Gas power', 'W', 'power']], []),
        ('PV am Zaehler mit Gas', 'pv.heute_kwh', [['Z', 'foo', 'sensor.a', 'Z Solar production today', 'kWh', 'energy', {'state_class': 'total_increasing'}], ['Z', 'foo', 'sensor.b', 'Z Gas power', 'W', 'power']], ['sensor.a']),
        ('netto ist nicht der Ertrag', 'pv.heute_kwh', [['Sense', 'sense', 'sensor.a', 'Sense Daily net production', 'kWh', 'energy', {'state_class': 'total_increasing'}]], []),
        ('Laden pausiert', 'auto.laedt', [['Laadpaal', 'zonneplan', 'binary_sensor.a', 'Laadpaal Automatic charging paused', None, None]], []),
        ('laedt', 'auto.laedt', [['Wallbox', 'foo', 'binary_sensor.a', 'Wallbox Charging', None, 'battery_charging']], ['binary_sensor.a']),
        ('Wallbox auf Niederlaendisch', 'auto.w', [['Laadpaal', 'zonneplan', 'sensor.a', 'Laadpaal Charging power', 'W', 'power']], ['sensor.a']),
        ('Lastausgleich ist kein Lademodus', 'auto.modus', [['1P7K', 'lektrico', 'select.a', '1P7K Load balancing mode', None, None, {'options': ['disabled', 'green']}]], []),
        ('Ladeleistung ohne Akku am Geraet (Kostal KSEM: die Wallbox)', 'akku.lade_w', [['KSEM', 'foo', 'sensor.a', 'Enector Ladeleistung', 'W', 'power'], ['KSEM', 'foo', 'sensor.b', 'KSEM Netzbezug', 'W', 'power']], []),
        ('Ladeleistung nur neben einem Ladestand (kann das Auto an der Wallbox sein)', 'akku.lade_w', [['Hof', 'foo', 'sensor.a', 'Hof Ladeleistung', 'W', 'power'], ['Hof', 'foo', 'sensor.b', 'Hof SoC', '%', None]], []),
        ('Ladeleistung neben der Entladeleistung', 'akku.lade_w', [['Hybrid', 'foo', 'sensor.a', 'Hybrid Ladeleistung', 'W', 'power'], ['Hybrid', 'foo', 'sensor.b', 'Hybrid Entladeleistung', 'W', 'power']], ['sensor.a']),
        ('Wallbox ist kein Akku', 'akku.lade_w', [['Garage', 'foo', 'sensor.a', 'Garage Charging power', 'W', 'power'], ['Garage', 'foo', 'sensor.b', 'Garage Session energy', 'kWh', 'energy']], []),
        ('ins Netz und aus dem Netz', 'netz.w', [['Haus', 'foo', 'sensor.a', 'Haus Leistung ins Netz', 'W', 'power'], ['Haus', 'foo', 'sensor.b', 'Haus Leistung aus dem Netz', 'W', 'power']], []),
        ('Gleichstand am selben Geraet', 'ww.oben_c', [['WP', 'foo', 'sensor.a', 'WP Warmwasser Temperatur Alpha', '\xb0C', 'temperature'], ['WP', 'foo', 'sensor.b', 'WP Warmwasser Temperatur Beta', '\xb0C', 'temperature']], []),
        ('Sperrtemperatur', 'ww.oben_c', [['WP', 'foo', 'sensor.a', 'WP Warmwassertemperatur f\xfcr Raumheizungssperre', '\xb0C', 'temperature'], ['WP', 'foo', 'sensor.b', 'WP Obere Temperatur im Warmwasserspeicher', '\xb0C', 'temperature']], ['sensor.b']),
        ('Anlage und Wechselrichter', 'akku.soc', [['Sigen Inverter', 'sigen', 'sensor.a', 'Sigen Inverter Battery SoC', '%', 'battery'], ['Sigen Plant', 'sigen', 'sensor.b', 'Sigen Plant Battery SoC', '%', 'battery']], ['sensor.b']),
        ('Anlage und Speicher', 'akku.soc', [['Sigen ESS', 'sigen', 'sensor.a', 'Sigen ESS Battery SoC', '%', 'battery'], ['Sigen Plant', 'sigen', 'sensor.b', 'Sigen Plant Battery SoC', '%', 'battery']], ['sensor.b']),
        ('Anlage und Speicher, anders benannt', 'akku.soc', [['Sigen ESS', 'sigen', 'sensor.a', 'Sigen ESS Battery SoC', '%', 'battery'], ['Sigen Plant', 'sigen', 'sensor.b', 'Sigen Plant Akku SoC', '%', 'battery']], ['sensor.b', 'sensor.a']),
        ('zwei Anlagen, anders benannt', 'akku.soc', [['Plant Nord', 'sigen', 'sensor.a', 'Plant Nord Battery SoC', '%', 'battery'], ['Plant Sued', 'sigen', 'sensor.b', 'Plant Sued Akku SoC', '%', 'battery']], []),
        ('Anlage einer anderen Integration, anders benannt', 'akku.soc', [['BYD', 'byd', 'sensor.a', 'BYD Akku SoC', '%', 'battery'], ['Plant', 'sigen', 'sensor.b', 'Plant Battery SoC', '%', 'battery']], []),
        ('zwei Anlagen', 'akku.soc', [['Anlage 1', 'sigen', 'sensor.a', 'Anlage 1 Battery SoC', '%', 'battery'], ['Anlage 2', 'sigen', 'sensor.b', 'Anlage 2 Battery SoC', '%', 'battery']], []),
        ('zwei Anlagen ohne Nummer', 'akku.soc', [['Site', 'sigen', 'sensor.a', 'Site Battery SoC', '%', 'battery'], ['Plant', 'sigen', 'sensor.b', 'Plant Battery SoC', '%', 'battery']], []),
        ('Leistung nur neben einem Teil, an einer Liste ohne Nebenwerte', 'pv.ac_w', [['Wechselrichter', 'foo', 'sensor.a', 'Wechselrichter AC Leistung', 'W', 'power'], ['Wechselrichter', 'foo', 'sensor.b', 'Wechselrichter AC Leistung Ost', 'W', 'power']], []),
        ('Leistung neben beiden Teilen', 'pv.ac_w', [['Wechselrichter', 'foo', 'sensor.a', 'Wechselrichter AC Leistung', 'W', 'power'], ['Wechselrichter', 'foo', 'sensor.b', 'Wechselrichter AC Leistung Ost', 'W', 'power'], ['Wechselrichter', 'foo', 'sensor.c', 'Wechselrichter AC Leistung West', 'W', 'power']], ['sensor.a']),
        ('Anlage einer anderen Integration', 'akku.soc', [['BYD', 'byd', 'sensor.a', 'BYD Battery SoC', '%', 'battery'], ['Plant', 'sigen', 'sensor.b', 'Plant Battery SoC', '%', 'battery']], []),
    ]
    for n, k, z, soll in F + F4 + F5:
        v = [c['entity'] for c in vorschlag(*welt(z))[k] if c['vorbelegbar']]
        ck(v == soll, 'FREMD_ZEHN_V1 %s: %s statt %s' % (n, v, soll))
    zw = vorschlag(*welt(next(z for n, _k, z, _s in F5 if n == 'ZWEI_WR_V1 zwei Wechselrichter, einer heisst anders')))['pv.w']
    ck(len(zw) == 2 and all(c.get('passt_nicht') == ['nur eines von mehreren'] for c in zw), 'ZWEI_WR_V1: bei beiden steht, dass es nur einer von mehreren ist %s' % [(c['entity'], c.get('passt_nicht')) for c in zw])
    PW, PE, BL, BW, BE = ('Total DC power', 'W', 'power'), ('Daily PV generation', 'kWh', 'energy'), ('Battery level', '%', 'battery'), ('Battery charging power', 'W', 'power'), ('Battery discharging power', 'W', 'power')   # OHNE_GERAET_V1: so heissen sie in der YAML fuer Sungrow
    satz = lambda art, werte=(PW, PE, BL, BW, BE), g=None, i='modbus': [[g, i, 'sensor.' + _falte(art % n).strip().replace(' ', '_') + ('_g' if g else ''), art % n, u, kl] for n, u, kl in werte]
    pvw, pve, bl, bw = ('sensor.' + n[0].lower().replace(' ', '_') for n in (PW, PE, BL, BW)); eins_ = ([pvw], [pve], [pve], [bl], [bw]); offen_ = ([], [], [], [], [])
    PVP = ('PV power', 'W', 'power')
    for n, z, soll in (('einer allein', satz('%s'), eins_),
                       ('die 2 hinten', satz('%s') + satz('%s 2'), ([], [], [pve, pve + '_2'], [], [])),
                       ('drei', satz('%s') + satz('%s 2') + satz('%s 3'), ([], [], [pve, pve + '_2', pve + '_3'], [], [])),
                       ('SG2 vorn', satz('%s') + satz('SG2 %s'), ([], [], [pve, 'sensor.sg2_daily_pv_generation'], [], [])),
                       ('die 2 in der Mitte', satz('Sungrow %s') + satz('Sungrow 2 %s'), ([], [], ['sensor.sungrow_daily_pv_generation', 'sensor.sungrow_2_daily_pv_generation'], [], [])),
                       ('der zweite heisst anders', satz('%s') + satz('%s Shed'), offen_),
                       ('der zweite nennt seinen Typ', satz('%s') + satz('SH10RT %s'), offen_),
                       ('sein Typ heisst MIN', satz('%s') + satz('Growatt MIN 4200 %s'), offen_),
                       ('nur eine Groesse, ein Teil', satz('%s') + satz('%s Garage', (PW,)), ([pvw, pvw + '_garage'],) + eins_[1:]),
                       ('eine andere Zeit', satz('%s') + satz('%s 5min'), ([pvw, pvw + '_5min'], [pve, pve + '_5min'], [], [bl, bl + '_5min'], [bw, bw + '_5min'])),
                       ('nur die Nummer eines Eingangs', satz('%s') + satz('%s String 2'), eins_[:3] + (None, None)),
                       ('selbst gezaehlt', satz('%s') + satz('%s 2', (PE,), None, 'utility_meter'), ([pvw], [pve, pve + '_2'], [], [bl], [bw])),
                       ('der ohne Nummer ist die Summe', satz('%s') + satz('%s 1') + satz('%s 2'), ([pvw], [pve], [pve + '_1', pve + '_2'], [bl], [bw])),
                       ('eine Summe daneben', satz('%s') + satz('%s 2') + satz('Gesamt %s'), (['sensor.gesamt_total_dc_power'], ['sensor.gesamt_daily_pv_generation'], [], ['sensor.gesamt_battery_level'], ['sensor.gesamt_battery_charging_power'])),
                       ('einer mit Geraet, derselbe Name', satz('%s') + satz('SG10RT %s', (PW, PE), 'SG10RT'), ([], [], [], [bl], [bw])),
                       ('zwei per Vorlage', satz('%s', i='template') + satz('%s 2', i='template'), ([], [], [pve, pve + '_2'], [], [])),
                       ('einer per Vorlage, der andere per Modbus', satz('%s', i='template') + satz('%s 2'), ([], [], None, [], [])),
                       ('der zweite heisst Anlage 2', satz('%s') + satz('Anlage 2 %s'), ([], [], None, [], [])),
                       ('ein Geraet mit nur einem gleichen Wert', satz('%s') + satz('Kasten %s', (PE,), 'Kasten', 'modbus'), ([], [], [], [bl], [bw])),
                       ('das Telefon', satz('%s') + satz('Pixel 8 %s', (BL, ('Battery power', 'W', 'power')), 'Pixel 8', 'mobile_app') + satz('%s', (('Battery power', 'W', 'power'),)), eins_),
                       ('evcc liest mit', satz('%s') + satz('%s', (('PV power', 'W', 'power'),)) + satz('evcc %s', (('PV power', 'W', 'power'), BL), 'evcc', 'evcc_intg'), (None, [pve], None, None, [bw])),
                       ('der Zweite nennt keinen Tagesertrag', satz('%s') + satz('%s 2', (PW,)), ([], [], [], [bl], [bw])),
                       ('der Zusatz an anderer Stelle', satz('%s', (PW, PE)) + satz('%s Shed', (PW,)) + satz('Shed %s', (PE,)), ([], [], [], [], [])),
                       ('die Tage je ein Helfer', satz('%s', (PW,)) + satz('%s 2', (PW,)) + satz('%s', (PE,), i='utility_meter') + satz('%s 2', (PE,), i='utility_meter'), ([], [], [], [], [])),
                       ('die Nummer klebt am Wort', satz('%s') + satz('%s2') + satz('%s3'), ([], [], [pve, pve + '2', pve + '3'], [], [])),
                       ('eine Vorlage aus dem Wert der Marke', satz('%s', i='template') + satz('Fronius %s'), ([pvw, 'sensor.fronius_total_dc_power'], [pve, 'sensor.fronius_daily_pv_generation'], [], [bl, 'sensor.fronius_battery_level'], None)),
                       ('das Auto neben dem Hausakku', satz('%s') + satz('E-Auto %s', (BL, BW)) + satz('Auto Kona %s', (BL, BW)), eins_),
                       ('die Waermepumpe liest mit', satz('%s') + satz('%s', (PVP,)) + satz('iDM Aero %s', (PVP, BL), 'iDM Aero', 'idm_heatpump'), (None, [pve], None, None, [bw])),
                       ('der Heizstab meldet PV-Leistung', satz('%s') + satz('AC ELWA 2 %s', (PW, PE), 'AC ELWA 2', 'my_pv'), (['sensor.ac_elwa_2_total_dc_power_g', pvw], None, None, [bl], [bw])),
                       ('der Tagesertrag nur am Geraet', satz('%s', (PVP,)) + satz('SG10RT %s', (PVP, PE), 'SG10RT', 'foo'), ([], [], [], [], [])),
                       ('PV-Anlage und PV-Anlage 2', satz('PV-Anlage %s', (('Leistung', 'W', 'power'), ('Ertrag heute', 'kWh', 'energy'))) + satz('PV-Anlage 2 %s', (('Leistung', 'W', 'power'),)), ([], [], [], [], [])),
                       ('zwei Ladestaende, eine Ladeleistung', satz('%s') + satz('%s 2', (BL,)), eins_[:3] + ([], [])),
                       ('ein dritter anderer Marke', satz('%s') + satz('%s 2') + [['Symo', 'fronius', 'sensor.f', 'Symo Daily PV generation', 'kWh', 'energy']], ([], [], [], [], []))):
        V_ = vorschlag(*welt(z))
        for k, ist, so in zip(('pv.w', 'pv.heute_kwh', 'pv.zaehler_tag', 'akku.soc', 'akku.lade_w'), [[c['entity'] for c in V_[k] if c['vorbelegbar']] for k in ('pv.w', 'pv.heute_kwh', 'pv.zaehler_tag', 'akku.soc', 'akku.lade_w')], soll):
            ck(so is None or ist == so, 'OHNE_GERAET_V1 %s, %s: %s statt %s' % (n, k, ist, so))
    for zz, soll in (('2 #2 (2) 02 II III WR2 WR-2 WR02', 2), ('Nr._2 Inverter_2 2._WR 2nd_Inverter Second_Inverter Zweiter_Wechselrichter Zweite_Anlage Speicher_2', 1), ('Sungrow_2 Garage_2 Haus_2 STP_5000 HM-800 X1 Shed_Inverter Inverter_B Garage Neue_Anlage Sunny_Tripower_5000 Sunny_Boy_3.0 Sunny_Boy_Storage_3.0 Pool Pumpenhaus Zwischenz\u00e4hler_Garage Ertragsz\u00e4hler SG_8.0_RT SolarEdge Solarbank MIN_4200 S10_E_Pro Delta_2_Max String-WR Volleinspeisung Deye_SUN-12K-SG04LP3 E3/DC Hybrid Plenticore_G3', 1),
                     ('1 WR1 WR_01 Sungrow_1 First_Inverter Erster_Wechselrichter PV Solar Wechselrichter Anlage Haus Netz Akku PV_2 MPPT2 L2 G3 Max min pro_Tag Einspeisung String Stromz\u00e4hler Stromz\u00e4hler_Haus Smart_Meter iDM_W\u00e4rmepumpe Wallbox_Garage E-Auto Verbraucher Warmwasser 5min 7_Tage gestern gegl\u00e4ttet kWh nominal ohne_Garage Prognose Dashboard Z\u00e4hler Modbus evcc brutto', 0)):
        for zs in (y.replace('_', ' ') for y in zz.split()):   # 2: der Zusatz zaehlt schon an einer Groesse, 1: erst an zweien, 0: er meint kein zweites Geraet
            ist = [len(_zwillinge([(e_, 'sensor', {'unit_of_measurement': u, 'friendly_name': n}, False, '5', 5.0, _falte_name(n), '') for _g, _i, e_, n, u, _k in satz('%s', W_) + [r[:2] + [r[2] + '_z'] + r[3:] for r in satz('%s ' + zs, W_)]], lambda e_: ('ohne:modbus', 'modbus'), {})[0]) for W_ in ((PW,), (PW, PE))]
            ck(ist == [2 if soll == 2 or soll == 1 and _ZWILLING_NR.match(_falte(zs).strip()) else 0, 4 if soll else 0], 'OHNE_GERAET_V1 Zusatz %r: %s, erwartet %s' % (zs, ist, soll))
    for n, zz, w_, soll in (('Ost und West', ('', ' Ost', ' West'), {pve: (10, 6, 4)}, [pvw]), ('die Teile sind weniger', ('', ' Ost', ' West'), {pve: (10, 6, 2)}, []), ('West steht', ('', ' Ost', ' West'), {pve: (10, 10, 0)}, []),   # nachts sagt es nur der Tagesertrag
                            ('2 und 3', ('', ' 2', ' 3'), {pve: (10, 6, 4)}, []), ('der Tag widerspricht', ('', ' Ost', ' West'), {pve: (10, 8, 6), pvw: (5000, 3000, 2000)}, []), ('nur die Ladestaende', ('', ' Ost', ' West'), {bl: (90, 50, 40)}, []),
                            ('die Leistung schwankt', ('', ' Ost', ' West'), {pve: (10, 6, 4), pvw: (5000, 3300, 2000)}, [pvw])):   # die Teile ergeben die Summe -- oder nicht
        Zs, Gs = welt([r for y in zz for r in satz('%s' + y)])
        for e_ in Zs:
            Zs[e_]['state'] = str(next((v for m, W_ in w_.items() for y, v in zip(zz, W_) if e_ == m + y.lower().replace(' ', '_')), 0))
        v = [c['entity'] for c in vorschlag(Zs, Gs)['pv.w'] if c['vorbelegbar']][:1]
        ck(v == soll, 'OHNE_GERAET_V1 Summe, %s: %s' % (n, v))
    RP, BC, NW = ('Rated power', 'W', 'power'), ('Battery capacity', 'kWh', None), ('Netz Leistung', 'W', 'power')   # Zahlen je Satz in der Reihenfolge der Werte
    eins = lambda W_, i='modbus': satz('%s', W_, i=i)
    zwei = lambda W_, i='modbus': satz('%s Shed', W_, i=i)
    for n, z, werte_, rolle, soll in (('ohne Kennung dasselbe', eins((PVP, PE), None) + satz('SG10RT %s', (PVP, PE), 'SG10RT', 'foo'), (10, 10), 'pv.heute_kwh', True),   # die eigene Vorlage ohne eindeutige Kennung: Home Assistant sagt nicht, woher sie kommt
                                      ('ohne Kennung ein anderer Tag', eins((PVP, PE), None) + satz('SG10RT %s', (PVP, PE), 'SG10RT', 'foo'), (10, 10, 10, 4), 'pv.heute_kwh', False),
                                      ('ohne Kennung und ohne Geraet dasselbe', eins((PVP, PE)) + zwei((PVP, PE), None), (10, 10), 'pv.heute_kwh', True),
                                      ('ohne Kennung und ohne Geraet ein anderer Tag', eins((PVP, PE)) + zwei((PVP, PE), None), (10, 10, 10, 4), 'pv.heute_kwh', False),
                                      ('nachts fast derselbe Tag', eins((PVP, PE)) + zwei((PVP, PE), None), (0, 30.1, 0, 30.2), 'pv.heute_kwh', False),
                                      ('nachts dieselbe Nennleistung', eins((PVP, PE, RP)) + zwei((PVP, PE, RP), None), (0, 0, 10000), 'pv.heute_kwh', False),
                                      ('beide Akkus voll', eins((BL, BW, BC)) + zwei((BL, BW, BC), None), (100, 0, 10.2), 'akku.soc', False),
                                      ('Vorlage aus demselben Wert', eins((PVP, PE), 'template') + zwei((PVP, PE)), (5000, 20, 4600, 20), 'pv.heute_kwh', True),
                                      ('Vorlage mit anderem Tag', eins((PVP, PE), 'template') + zwei((PVP, PE)), (0, 20, 0, 6), 'pv.heute_kwh', False),
                                      ('Vorlage mit anderer Leistung', eins((PVP, PE), 'template') + zwei((PVP, PE)), (5000, 0, 1200, 0), 'pv.heute_kwh', False),
                                      ('Nennleistung ist keine Summe', eins((PVP, PE, RP)) + zwei((PVP, PE, RP)) + satz('%s Garage', (PVP, PE, RP)), (0, 0, 10000, 0, 0, 5000, 0, 0, 5000), 'pv.w', False),
                                      ('der Zweite steht im Pumpenhaus', eins((PVP, PE)) + satz('Pumpenhaus %s', (PVP, PE)), (10, 10), 'pv.w', False),
                                      ('Vorlage beim Einspeisen', eins((PVP, PE, NW), 'template') + zwei((PVP, PE, NW)), (5000, 20, -3000), 'pv.heute_kwh', True),
                                      ('Vorlage dreht das Vorzeichen', eins((PVP, PE, NW), 'template') + zwei((PVP, PE, NW)), (5000, 20, -3000, 5000, 20, 3000), 'pv.heute_kwh', True),
                                      ('Vorlage gerade nicht da', eins((PVP, PE), 'template') + zwei((PVP, PE)), ('unavailable', 'unavailable', 5000, 20), 'pv.heute_kwh', True),
                                      ('Quelle gerade nicht da', eins((PVP, PE), 'template') + zwei((PVP, PE)), (5000, 20, 'unavailable', 'unavailable'), 'pv.heute_kwh', True),
                                      ('Vorlage mit anderem Ladestand', eins((BL, BW), 'template') + zwei((BL, BW)), (90, 0, 40, 0), 'akku.soc', False),
                                      ('Growatt MIN 4200 mit Ost und West', satz('Growatt MIN 4200 %s', (PVP, PE)) + satz('Growatt MIN 4200 %s Ost', (PVP, PE)) + satz('Growatt MIN 4200 %s West', (PVP, PE)), (0, 20, 0, 12, 0, 8), 'pv.heute_kwh', True),
                                      ('ein Laderegler', eins((PVP, PE)) + satz('%s', (PVP,), 'SmartSolar Charger MPPT 100/20', 'victron_ble'), (10, 10, 7), 'pv.heute_kwh', False)):
        Zs, Gs = welt(z)
        for t, w_ in zip(z, werte_ * 9):
            Zs[t[2]]['state'] = str(w_)
        v = [c['entity'] for c in vorschlag(Zs, Gs)[rolle] if c['vorbelegbar']]
        ck(bool(v) == soll, 'OHNE_GERAET_V1 Zahlen, %s: %s' % (n, v))
    v = vorschlag(*welt([[None, 'mqtt', 'sensor.e1', 'Solar energy (epv1) (Today)', 'kWh', 'energy'], [None, 'mqtt', 'sensor.e2', 'Solar energy (epv1+2) (Today)', 'kWh', 'energy']]))['pv.heute_kwh']
    ck(not any(c.get('passt_nicht') == ['nur eines von mehreren'] and c.get('da') for c in v), 'OHNE_GERAET_V1 epv1+2 ist kein zweites Geraet %s' % [(c['entity'], c.get('passt_nicht'), c.get('da')) for c in v])
    AC = lambda e_, n, u, g=None: [g, 'modbus', e_, n, u, 'power']
    for n, z, soll in (('einer in W, einer in kW', [AC('sensor.a', 'Wechselrichter AC Leistung', 'W'), AC('sensor.b', 'Wechselrichter AC Leistung 2', 'kW')], ['sensor.a', 'sensor.b']),
                       ('beide in W und in kW', [AC('sensor.a', 'Wechselrichter AC Leistung', 'W'), AC('sensor.ak', 'Wechselrichter AC Leistung', 'kW'), AC('sensor.b', 'Wechselrichter AC Leistung 2', 'W'), AC('sensor.bk', 'Wechselrichter AC Leistung 2', 'kW')], ['sensor.a', 'sensor.b']),
                       ('einer mit Geraet, der Name nennt den Wechselrichter', [AC('sensor.a', 'Wechselrichter AC Leistung', 'W'), AC('sensor.b', 'SG10RT Wechselrichter AC Leistung', 'W', 'SG10RT')], ['sensor.a', 'sensor.b'])):
        V_ = vorschlag(*welt(z))
        ck(sorted(c['entity'] for c in V_['pv.ac_w'] if c['vorbelegbar']) == soll and not any(c['vorbelegbar'] for c in V_['pv.w']), 'OHNE_GERAET_V1 Liste, %s: %s' % (n, [[c['entity'] for c in V_[k] if c['vorbelegbar']] for k in ('pv.ac_w', 'pv.w')]))
    FR_, SE_ = (('PV power', 'W', 'power'), ('Energy day', 'kWh', 'energy')), (('Current power', 'W', 'power'), ('Energy today', 'kWh', 'energy'))   # ZWEI_MARKEN_V1: zwei Daecher mit Wechselrichtern verschiedener Marken nennen ihre Werte verschieden
    WM_, TO_ = (('Power', 'W', 'power'), ('Energy', 'kWh', 'energy')), ('Total PV generation', 'kWh', 'energy')
    sg_ = lambda i='sungrow': satz('SG10RT %s', (PW, PE, BL), 'SG10RT', i)
    fr_ = lambda werte=FR_, g='Symo', i='fronius': satz(g + ' %s', werte, g, i)
    for n, z, werte_, soll in (('Sungrow und Fronius', sg_() + fr_(), (), False), ('eine Marke', sg_(), (), True), ('SolarEdge nennt weder PV noch Typ', sg_() + fr_(SE_, 'SolarEdge', 'solaredge'), (), False),
                               ('die Zentrale der zweiten Marke', sg_() + fr_((('Solar power', 'W', 'power'),), 'SolarNet', 'fronius'), (), False), ('dieselbe Marke auf zwei Wegen', satz('SUN2000 %s', (PW, PE), 'SUN2000', 'huawei_solar') + satz('FusionSolar %s', (('Lifetime', 'kWh', 'energy'),), 'FusionSolar', 'fusion_solar'), (), True),
                               ('nur der Zaehler der zweiten Marke', sg_() + fr_((('Grid power', 'W', 'power'), ('Metering power supplied', 'W', 'power')), 'Sunny Home', 'sma'), (), True), ('der Akkuwechselrichter der zweiten Marke', sg_() + fr_((('Power', 'W', 'power'),), 'SBS 3.7', 'sma'), (), True),
                               ('der Speicher misst mit', sg_() + fr_(FR_, 'S10 E', 'e3dc_rscp'), (), None), ('YAML und Fronius', satz('%s') + fr_(), (5000, 20, 50, 100, 5, 1900, 7), False), ('YAML und Fronius, derselbe Tag', satz('%s') + fr_(), (5000, 20, 50, 100, 5, 1900, 20.1), True), ('YAML und Fronius, dieselbe Leistung', satz('%s') + fr_(), (5000, 20, 50, 100, 5, 5000, 7), False), ('Sungrow zweimal, einmal ueber eine Datenlogger-Integration', sg_() + fr_(FR_, 'Logger 3000', 'solarman'), (5000, 20, 50, 4000, 20), True),
                               ('beide am selben Netzzaehler', sg_() + satz('SG10RT %s', (('Grid import energy', 'kWh', 'energy'),), 'SG10RT', 'sungrow') + fr_(FR_ + (('Grid import energy', 'kWh', 'energy'),)), (5000, 20, 50, 900, 1900, 7, 900), False), ('nachts nach null Uhr', sg_() + fr_(), (0, 0, 50, 0, 0), False),
                               ('die Waschmaschine an SmartThings', sg_() + fr_(WM_, 'Waschmaschine', 'smartthings'), (), True), ('Waermemenge von Resol', sg_() + fr_(WM_, 'DeltaSol', 'deltasol'), (), True),
                               ('der Verbrauch im Haus ist zufaellig gleich', sg_() + satz('SG10RT %s', (('House consumption today', 'kWh', 'energy'),), 'SG10RT', 'sungrow') + fr_(), (5000, 20, 50, 7, 1900, 7), False),
                               ('morgens derselbe Tag, insgesamt nicht', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,)), (500, 2.3, 50, 9000, 480, 2.3, 7000), False), ('zwei fast gleiche Zahlen treffen dieselbe', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,)), (500, 800, 50, 802, 480, 800, 7), False), ('Tag und Summe gleich', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,), 'Logger 3000', 'solax_modbus'), (500, 2.3, 50, 9000, 480, 2.3, 9001), True),
                               ('nach null Uhr derselbe Gesamtstand', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,), 'Logger 3000', 'solax_modbus'), (0, 0, 50, 31234.6, 0, 0, 31234), True),
                               ('die Cloud kommt spaeter', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,), 'Logger 3000', 'solax_modbus'), (3000, 8.1, 50, 9008.1, 2900, 7.6, 9007.6), True), ('zwei aehnlich alte Daecher', sg_() + satz('SG10RT %s', (TO_,), 'SG10RT', 'sungrow') + fr_(FR_ + (TO_,)), (3000, 8.1, 50, 9000, 2900, 7.6, 9020), False),
                               ('GEN24 noch einmal per YAML', satz('GEN24 %s', (('MPPT 1 DC Power', 'W', 'power'),)) + fr_(), (500, 1900, 7), True), ('die Marke noch einmal per YAML', satz('Fronius %s', (('MPPT 1 DC Power', 'W', 'power'),)) + fr_(), (500, 1900, 7), True), ('der Typ noch einmal per YAML', satz('SG10RT %s', (PW,)) + sg_(), (500, 510, 7, 50), True),
                               ('die Heizung liest PV per YAML mit', satz('Heizung %s', (PVP,)) + fr_(), (500, 1900, 7), True), ('ein ESP32 liest mit', satz('ESP32 %s', (PVP, PE), 'ESP32 Strom', 'mqtt') + fr_(), (), True), ('die Solarthermie an EMS-ESP', satz('EMS-ESP SM100 %s', (('Solar energy today', 'kWh', 'energy'),), 'EMS-ESP SM100', 'mqtt') + fr_(), (), True), ('OpenDTU in der Garage', satz('Garage %s', (PVP, PE), 'Garage', 'mqtt') + fr_(), (), False),
                               ('ein Aktor von ABB free@home', sg_() + fr_(WM_, 'Keller', 'abb_free_at_home'), (), True), ('GoodWe ueber SEMS', satz('GW10K-ET %s', (PVP, PE), 'GW10K-ET', 'goodwe') + satz('Portal %s', WM_, 'Portal', 'sems'), (), True), ('Sigenergy neben Fronius', satz('Sigen %s', (PVP, PE), 'Sigen', 'sigen') + fr_(), (), False),
                               ('Smart Plug an Solarman', sg_() + fr_(WM_, 'Smart Plug', 'solarman'), (), True), ('der Ohmpilot', sg_() + fr_(WM_, 'Ohmpilot', 'fronius'), (), True),
                               ('SunGather meldet sich per MQTT', satz('SG10RT %s', (PW, PE), 'SG10RT', 'mqtt') + fr_(), (), False), ('ein Messgeraet an ESPHome', satz('Schaltschrank %s', (PVP, PE), 'Schaltschrank', 'esphome') + fr_(), (), True), ('Fronius Garage per YAML', satz('Fronius Garage %s', (PW, PE, TO_)) + fr_(FR_ + (TO_,)), (900, 3.3, 8112, 3000, 12.1, 20345), False),
                               ('dieselbe YAML zaehlt etwas anders', satz('Fronius %s', (PW, PE, TO_)) + fr_(FR_ + (TO_,)), (3000, 12.4, 19800, 3000, 12.1, 20345), True), ('Fronius per YAML ohne Gesamtstand', satz('Fronius %s', (PW, PE)) + fr_(FR_ + (TO_,)), (900, 3.3, 3000, 12.1, 20345), True),
                               ('das Heizhaus', satz('Heizhaus %s', (PW, PE)) + fr_(), (900, 3.3, 3000, 12.1), False), ('ein Zwischenstecker an MQTT', satz('Kueche %s', WM_, 'Kueche', 'mqtt') + fr_(), (), True),
                               ('YAML und Fronius, nachts derselbe Tag', satz('%s') + fr_(), (0, 20, 50, 0, 5, 0, 20.1), True), ('YAML und Fronius, nachts', satz('%s') + fr_(), (0, 20, 50, 0, 5, 0, 7), False), ('nur die Wallbox per YAML', satz('Wallbox %s', (PW,)) + fr_(), (500, 1900, 7), True), ('nur die Lueftung per YAML', satz('Lueftung %s', (('Modul Leistung', 'W', 'power'),)) + fr_(), (500, 1900, 7), True), ('nur der Akku per YAML', satz('Battery %s', (('DC Power', 'W', 'power'),)) + fr_(), (500, 1900, 7), True), ('nur die Waermepumpe per YAML', satz('WP %s', (('Erzeugte Energie heute', 'kWh', 'energy'),)) + fr_(), (30, 1900, 7), True)):
        Zs, Gs = welt(z)
        for t, w_ in zip(z, werte_ or range(100, 900, 7)):
            Zs[t[2]]['state'] = str(w_)
        if 'g Garage' in Gs['geraete']:   # OpenDTU: der Name ist frei, der Typ steht im Modell
            Gs['geraete']['g Garage']['modell'] = 'HM-1500'
        if 'g Schaltschrank' in Gs['geraete']:
            Gs['geraete']['g Schaltschrank']['modell'] = 'wt32-eth01'
        v = [c['entity'] for k in ('pv.w', 'pv.heute_kwh', 'pv.zaehler_tag') for c in vorschlag(Zs, Gs)[k] if c['vorbelegbar']]
        ck(soll is None or bool(v) == soll, 'ZWEI_MARKEN_V1 %s: %s' % (n, v))
    for mod, soll in (('PVI-6000', True), ('ASW5000', True), ('EVT800', True), ('TL3000', True), ('DNS5000', True), ('HM-1500', True), ('WT32-ETH01', False), ('ESP32-WROOM', False), ('SDM630', False), ('SDM 630', False), ('SM100', False), ('Shelly 3EM', False), ('', False)):
        z = satz('Garage %s', (PVP, PE), 'Garage', 'mqtt') + fr_(); Zs, Gs = welt(z); Gs['geraete']['g Garage']['modell'] = mod
        for t, w_ in zip(z, (900, 3.3, 3000, 12.1)):
            Zs[t[2]]['state'] = str(w_)
        v = [c['entity'] for k in ('pv.w', 'pv.heute_kwh') for c in vorschlag(Zs, Gs)[k] if c['vorbelegbar']]
        ck(bool(v) != soll, 'ZWEI_MARKEN_V1: %s an MQTT ist %s Wechselrichter %s' % (mod, 'ein' if soll else 'kein', v))
    zw = vorschlag(*welt(satz('%s') + satz('%s 2')))
    ck(all([c.get('passt_nicht') for c in zw[k][:2]] == [['nur eines von mehreren']] * 2 for k in ('pv.w', 'pv.heute_kwh')) and {c['entity']: c['zwilling'] for c in zw['pv.zaehler_tag'] if 'zwilling' in c} == {pve: [pve + '_2'], pve + '_2': [pve]},
       'OHNE_GERAET_V1: bei beiden steht, dass es nur einer von mehreren ist %s' % [(c['entity'], c.get('passt_nicht')) for c in zw['pv.w']])
    SC, LP, EP = ('State of charge', '%', 'battery'), ('Battery charging power', 'W', 'power'), ('Battery discharging power', 'W', 'power')
    BG_, BH_ = ('Battery charge total', 'kWh', 'energy'), ('Battery charge today', 'kWh', 'energy')
    fa_, ya_ = satz('Symo %s', (SC,), 'Symo', 'fronius'), satz('%s', (BL, LP, EP))   # ZWEI_AKKU_V1: der zweite Akku kommt per YAML oder von einer anderen Marke
    for n, z, werte_, soll in (('der zweite per YAML', fa_ + ya_, (61, 23, 400, 0), 0), ('derselbe auf zwei Wegen', fa_ + ya_, (61, 60, 400, 0), 2), ('nur einer', ya_, (23, 400, 0), 2), ('der zweite ohne Wert', fa_ + ya_, (61, 'unavailable', 400, 0), 2),
                               ('zwei Daecher, beide Akkus gerade voll', satz('Symo %s', (PVP, SC), 'Symo', 'fronius') + satz('%s', (PW, BL, LP, EP)), (300, 100, 900, 100, 0, 5), 0),
                               ('das Geraet und seine Cloud', satz('Batteries %s', (SC, LP, EP), 'Batteries', 'huawei_solar') + satz('Portal %s', (SC, LP, EP), 'Portal', 'fusion_solar'), (61, 400, 0, 48, 300, 0), 2),
                               ('Kostal und sein Zaehler', satz('SCB %s', (SC, LP, EP), 'SCB', 'kostal_plenticore') + satz('System %s', (SC,), 'System', 'ksem'), (61, 400, 0, 48), 2),
                               ('Powerwall und Tesla-App', satz('Powerwall %s', (SC, LP, EP), 'Powerwall', 'powerwall') + satz('Haus %s', (('Battery level', '%', 'battery'),), 'Haus', 'teslemetry'), (61, 400, 0, 57), 2),
                               ('Huawei LUNA nennt es anders', satz('Batteries %s', (('State of capacity', '%', 'battery'), ('Charge/Discharge power', 'W', 'power')), 'Batteries', 'huawei_solar') + satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp'), (61, 1200, 23, 400, 0), 0),
                               ('Fronius zaehlt auch die Autarkie', satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp') + satz('SolarNet %s', (('Relative autonomy', '%', None), ('Self consumption', '%', None)), 'SolarNet', 'fronius'), (61, 400, 0, 100, 30), 2),
                               ('ein Wechselrichter ohne Akku nennt 0 % und hat nie geladen', fa_ + satz('Plenticore %s', (SC, LP, EP, BG_), 'Plenticore', 'kostal_plenticore'), (61, 0, 0, 0, 0), 1),
                               ('ein leerer Akku im Winter', fa_ + satz('Plenticore %s', (SC, LP, EP, BG_), 'Plenticore', 'kostal_plenticore'), (61, 0, 0, 0, 2210), 0), ('0 % ohne Zaehler: offen', fa_ + satz('Plenticore %s', (SC, LP, EP, BH_), 'Plenticore', 'kostal_plenticore'), (61, 0, 0, 0, 0), 0),
                               ('E3DC leer, Huawei nicht', satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp') + satz('Batteries %s', (SC, LP, EP), 'Batteries', 'huawei_solar'), (0, 0, 0, 45, 0, 300), 0),
                               ('der Balkonspeicher', satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp') + satz('Solarbank %s', (SC, LP), 'Solarbank', 'anker_solix'), (61, 400, 0, 30, 100), 2),
                               ('nur der Balkonspeicher', satz('Solarbank %s', (SC, LP, EP), 'Solarbank', 'anker_solix'), (30, 100, 0), 2),
                               ('der Balkonspeicher neben Huawei', satz('Batteries %s', (('State of capacity', '%', 'battery'),), 'Batteries', 'huawei_solar') + satz('Solarbank %s', (SC, LP, EP), 'Solarbank', 'anker_solix'), (61, 30, 100, 0), 0),
                               ('YAML und Cloud, derselbe Gesamtstand', satz('%s', (PW, BL, LP, EP, TO_)) + satz('SH10RT %s', (SC, TO_), 'SH10RT', 'isolarcloud'), (3000, 61, 400, 0, 20345, 57, 20344.5), 2),
                               ('das Ziel aus einer Vorlage', satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp') + satz('Akku %s', (('Ziel SoC', '%', 'battery'),), None, 'rest'), (61, 400, 0, 90), 1),
                               ('ein zweiter an MQTT ohne Geraet', satz('E3DC %s', (SC, LP, EP), 'E3DC', 'e3dc_rscp') + satz('Garage Akku %s', (('Ladestand', '%', 'battery'), ('Leistung', 'W', 'power')), None, 'mqtt'), (61, 400, 0, 90, 700), 0),
                               ('seine Reserve daneben', satz('Plenticore %s', (SC, ('Backup SoC', '%', 'battery'), LP, EP), 'Plenticore', 'kostal_plenticore') + satz('BYD %s', (('SOC', '%', 'battery'),), 'BYD', 'bydhvs'), (61, 10, 400, 0, 60), 2),
                               ('Growatt MIN', fa_ + satz('MIN 4200 %s', (SC,), 'MIN 4200', 'growatt_server'), (61, 23), 0), ('der zweite nennt sonst nichts vom Akku', fa_ + satz('Inverter %s', (('Battery state of capacity', '%', 'battery'), ('Input power', 'W', 'power')), 'Inverter', 'huawei_solar'), (61, 23, 900), 0),
                               ('seine Untergrenze', fa_ + satz('Inverter %s', (('Battery min SoC', '%', 'battery'),), 'Inverter', 'growatt_server'), (61, 10), 1),
                               ('der Staubsauger', fa_ + satz('Roborock %s', (('Battery', '%', 'battery'),), 'Roborock', 'roborock'), (61, 23), 1),
                               ('evcc zaehlt beide zusammen', fa_ + ya_ + [['evcc', 'evcc_intg', 'sensor.%s_battery_soc' % 'evcc', 'evcc Battery SoC', '%', 'battery']], (61, 23, 400, 0, 42), 2),
                               ('selbst zusammengerechnet', fa_ + ya_ + satz('Akku gesamt %s', (('Ladezustand', '%', 'battery'), ('Leistung', 'W', 'power')), None, 'template'), (61, 23, 400, 0, 42, 300), 1),
                               ('eine Vorlage von einem', fa_ + ya_ + satz('Akku %s', (('Ladezustand', '%', 'battery'), ('Leistung', 'W', 'power')), None, 'template'), (61, 23, 400, 0, 61, 300), 0),
                               ('eine Vorlage ist kein zweiter', fa_ + satz('Akku %s', (('Ladezustand', '%', 'battery'), ('Leistung', 'W', 'power')), None, 'template'), (61, 23, 300), 1)):
        Zs, Gs = welt(z)
        for t, w_ in zip(z, werte_):
            Zs[t[2]]['state'] = str(w_)
        V_ = vorschlag(Zs, Gs); v = [[c['entity'] for c in V_[k] if c['vorbelegbar']] for k in ('akku.soc', 'akku.lade_w')]
        ck((bool(v[0]) + bool(v[1])) == soll and (soll or all(c.get('da') for c in V_['akku.soc'][:1])), 'ZWEI_AKKU_V1 %s: %s' % (n, v))
        ck(n != 'der zweite per YAML' or all(c.get('passt_nicht') == ['nur eines von mehreren'] for c in V_['akku.soc'][:2]), 'ZWEI_AKKU_V1: bei beiden steht, dass es nur einer von mehreren ist')
    VT, RT, UP, HL = (('Vorlauftemperatur', C, 'temperature'), ('R\u00fccklauftemperatur', C, 'temperature'), ('Umw\u00e4lzpumpe', '%', None), ('Leistung', 'W', 'power'))   # HK_NAME_V1
    for n, z, soll in (('Waermepumpe Haus', satz('W\u00e4rmepumpe Haus %s', (VT, RT, UP, HL), 'W\u00e4rmepumpe Haus', 'foo'), []), ('aroTHERM Haus', satz('aroTHERM Haus %s', (VT, RT, UP, HL), 'aroTHERM Haus', 'foo'), []),
                       ('ohne Geraet', satz('W\u00e4rmepumpe Haus %s', (VT, UP)), []), ('ohne Geraet, das Haus steht vorn', satz('Haus %s W\u00e4rmepumpe', (VT,)), []), ('ohne Geraet, dazwischen', satz('W\u00e4rmepumpe im Haus %s', (VT,)), []), ('Haus Waermepumpe', satz('Haus W\u00e4rmepumpe %s', (VT,)), []), ('ihr Heizkreis', satz('W\u00e4rmepumpe Haus Heizkreis 1 %s', (VT,), 'W\u00e4rmepumpe Haus', 'foo') + satz('W\u00e4rmepumpe Haus %s', (HL,), 'W\u00e4rmepumpe Haus', 'foo'), ['hk.vorlauf_c']),
                       ('der Wert nennt das Haus', satz('W\u00e4rmepumpe Haus %s', (VT,), 'W\u00e4rmepumpe', 'foo') + satz('W\u00e4rmepumpe %s', (HL, RT), 'W\u00e4rmepumpe', 'foo'), ['hk.vorlauf_c']), ('ihre Heizkurve', satz('W\u00e4rmepumpe Haus %s', (HL, RT, ('Heizkurve Verschiebung', '%', None)), 'W\u00e4rmepumpe Haus', 'foo'), ['hk.schieber']), ('der Regler vom Haus', satz('Haus %s', (VT,), 'Haus', 'foo'), ['hk.vorlauf_c']),
                       ('ohne Geraet der Heizkreis', satz('Haus %s', (VT,)), ['hk.vorlauf_c'])):
        V_ = vorschlag(*welt(z))
        ck([k for k in ('hk.vorlauf_c', 'hk.pumpe', 'hk.schieber') if any(c['vorbelegbar'] for c in V_[k])] == soll, 'HK_NAME_V1 %s: %s' % (n, [(k, c['entity'], c['vorbelegbar'], c.get('passt_nicht')) for k in ('hk.vorlauf_c', 'hk.pumpe') for c in V_[k]]))
    Z5 = welt([[None, None, 'switch.a', 'WP SG Ready', None, None], [None, None, 'sensor.b', 'Batterie Leistung', 'W', 'power']])[0]
    ck([c['entity'] for c in vorschlag(Z5)['wp.sg4'] if c['vorbelegbar']] == ['switch.a'], 'FREMD_ZEHN_V1 ganz ohne Geraete-Auszug')
    for n, z, soll in (('Vitocal', [['Heizung', 'vicare', 'sensor.a', 'Heizung Compressor hours', 'h', None], ['Heizung', 'vicare', 'sensor.b', 'Heizung Supply temperature', C, 'temperature']], ['waermepumpe']),
                       ('Druckluft', [['Werkstatt', 'shelly', 'sensor.a', 'Werkstatt Kompressor Leistung', 'W', 'power']], []),
                       ('Name des Geraets', [['Heat Pump', 'foo', 'sensor.a', 'Heat Pump Error', None, None]], ['waermepumpe']),
                       ('Brauchwasser', [['Brauchwasser-W\u00e4rmepumpe', 'foo', 'sensor.a', 'Brauchwasser-W\u00e4rmepumpe Leistung', 'W', 'power']], []),
                       ('Trockner', [['W\u00e4rmepumpentrockner', 'foo', 'sensor.a', 'W\u00e4rmepumpentrockner Leistung', 'W', 'power']], []),
                       ('Klimageraet, auf Englisch', [['Living Room Heat Pump', 'melcloud', 'climate.a', 'Living Room Heat Pump', None, None, {'hvac_modes': ['heat', 'cool', 'dry', 'fan_only', 'off']}],
                                                      ['Living Room Heat Pump', 'melcloud', 'sensor.b', 'Living Room Heat Pump Energy', 'kWh', 'energy']], []),
                       ('kuehlt auch', [['Heat Pump', 'foo', 'climate.a', 'Heat Pump', None, None, {'hvac_modes': ['heat', 'cool', 'off']}]], ['waermepumpe']),
                       ('Vitocal ohne Verdichter', [['Vitocal 200', 'vicare', 'sensor.a', 'Vitocal 200 Status', None, None]], ['waermepumpe']),
                       ('Holzvorrat', [['Schuppen', 'foo', 'sensor.a', 'Scheitholz Vorrat', '%', None]], []),
                       ('Scheitholzkessel', [['Keller', 'foo', 'sensor.a', 'Scheitholzkessel Temperatur', C, 'temperature']], ['holzkessel']),
                       ('Holzkessel', [['Keller', 'guntamatic', 'sensor.a', 'Keller Status', None, None]], ['holzkessel']),
                       ('nichts davon', [['Dach', 'foo', 'sensor.a', 'Dach PV power', 'W', 'power']], [])):
        v = sorted(platz_erkannt(*welt(z)))
        ck(v == soll, 'PLATZ_ERKANNT_V1 %s: %s statt %s' % (n, v, soll))
    alt_kat = katalog()
    for falsch in ({'gerat': 'x'}, {'geraet': ''}, {'gegen': 'pool'}, [], 'x'):
        K2 = json.loads(json.dumps(alt_kat)); K2['plaetze']['waermepumpe']['erkannt'] = falsch
        td = __import__('tempfile').mkdtemp(prefix='anlage_erk_'); alt = os.environ.get('ANLAGE_DIR')
        try:
            json.dump(K2, open(os.path.join(td, 'katalog.json'), 'w')); os.environ['ANLAGE_DIR'] = td; neu_laden()
            ck(any('erkannt' in x for x in pruefe_arten()), 'PLATZ_ERKANNT_V1: falsches Feld %r faellt auf' % (falsch,))
        finally:
            os.environ.pop('ANLAGE_DIR', None)
            if alt is not None:
                os.environ['ANLAGE_DIR'] = alt
            neu_laden(); __import__('shutil').rmtree(td, ignore_errors=True)
    for n, soll in (('Hausverbrauch ohne Wallbox Leistung', 'hausverbrauch leistung'), ('Home without heat pump and wallbox power', 'home power'), ('Netz ohne', 'netz ohne'), ('ohne WP, Auto', 'auto'),
                    ('Ohnesorg Leistung', 'ohnesorg leistung')):
        ck(_falte_name(n).strip() == soll and _falte_name(n)[:1] == ' ' and _falte_name(n)[-1:] == ' ', 'OHNE_ZAEHLT_NICHT_V1 %r -> %r' % (n, _falte_name(n)))
    ck(platz_erkannt({'sensor.wp_strom': {'state': '1', 'attributes': {'friendly_name': 'Heat pump power'}}, 'sensor.kaputt': None}) == {'waermepumpe': 'sensor.wp_strom'}, 'PLATZ_ERKANNT_V1 ohne Registry')
    L = [c for c in vorschlag(*welt(F[17][2]))['pv.heute_kwh']]
    ck(len(L) == 3 and all(c.get('da') for c in L), 'FREMD_ZEHN_V1 gefunden ist der Teil trotzdem (da) %s' % [c.get('da') for c in L])
    Z5, G5 = welt([['Keller', 'sigen', 'sensor.a', 'Keller Battery SoC', '%', 'battery'], ['Zentrale', 'sigen', 'sensor.b', 'Zentrale Battery SoC', '%', 'battery']])
    G5['geraete']['g Keller']['ueber'] = 'g Zentrale'
    ck([c['entity'] for c in vorschlag(Z5, G5)['akku.soc'] if c['vorbelegbar']] == ['sensor.b'] and vorschlag(Z5, G5)['akku.soc'][0]['entity'] == 'sensor.b', 'ANLAGE_GERAET_V1 woran die anderen haengen, ist die Anlage')
    L = vorschlag(*welt([['Auto', 'tessie', 'binary_sensor.a', 'Auto Sitzheizung', None, None], ['Auto', 'tessie', 'sensor.a_ladung', 'Auto Speed', 'W', None], ['Yutaki', 'foo', 'sensor.z', 'Yutaki Heating power consumption', 'W', 'power'], ['Yutaki', 'foo', 'sensor.y', 'Yutaki Hot water power consumption', 'W', 'power']]))['wp.verdichter']
    ck([c['entity'] for c in L[:2]] == ['sensor.z', 'sensor.y'] and len(L) == 4 and not any(c['vorbelegbar'] for c in L), 'VERDICHTER_ANGEBOT_V1 die Stromaufnahme steht vorn, gewaehlt ist nichts %s' % [c['entity'] for c in L])
    for x_, soll_ in (('-850', ['sensor.a']), ('-1', ['sensor.a']), ('850', ['sensor.a'])):   # RICHTUNG_V1: ein Minus steht zur Wahl, vorgewaehlt wird es nie
        w_ = welt([['Mock solar inverter', 'matter', 'sensor.a', 'Mock solar inverter Power', 'W', 'power']])
        w_[0]['sensor.a']['state'] = x_
        V_ = vorschlag(*w_)
        ck([c['entity'] for c in V_['pv.w']] == soll_ and V_['pv.w'][0]['vorbelegbar'] is (x_ != '-850') and not [c for c in V_.get('pv.heute_kwh') or []], 'RICHTUNG_V1 PV %s W: %s' % (x_, V_['pv.w'][:1]))


def _selbst_v35(ck):
    """V35: FEHLT_HIER_V1, ANTWORTEN_V1, ZUSTAND_WAHL_V1, ROLLEN_NORM_V1 an einem kleinen Katalog im Wegwerf-Ordner."""
    import shutil, tempfile
    global FEHLT_HIER, ZUSTAND_WAHL, NORM
    ro = lambda platz, feld, einheit='W', **kw: dict({'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': True, 'einheit': einheit, 'text': feld, 'platz': platz, 'feld': feld}, **kw)
    K = {'version': 'T', 'plaetze': {p: {'art': 'x', 'text': p} for p in ('netz', 'puffer', 'waermepumpe', 'haus', 'hausakku')}, 'eintraege': {
        'netz.w': ro('netz', 'w', fehlt={'folge': 'Kein Ueberschuss.'}),
        'akku.soc': ro('hausakku', 'soc', '%', fehlt={'folge': 'Kein Akku.', 'ohne_platz': 'immer'}),
        'haus.eg_c': ro('haus', 'eg', '\u00b0C', fehlt={'folge': 'Nur Wetter.', 'ersatz': ['haus.mittel_c']}),
        'haus.mittel_c': ro('haus', 'mittel', '\u00b0C', fehlt={'folge': 'Bezugsraum.', 'ersatz': ['haus.eg_c']}),
        'puffer.oben_c': ro('puffer', 'oben', '\u00b0C', fehlt={'folge': 'Andere Fuehler.', 'ersatz': ['puffer.unten_c'], 'ohne_platz': 'ohne_ersatz'}),
        'puffer.unten_c': ro('puffer', 'unten', '\u00b0C', fehlt={'folge': 'Andere Fuehler.', 'ersatz': ['puffer.oben_c'], 'ohne_platz': 'ohne_ersatz'}),
        'wp.verdichter': ro('waermepumpe', 'laeuft', None, domain=['binary_sensor'], woerter=['verdichter|compressor'], zustand_aus={'Hz': 5, 'rpm': 100, 'W': 100})}}
    alt = os.environ.get('ANLAGE_DIR'); td = tempfile.mkdtemp(prefix='anlage_v35_')

    def st(zu, **mehr):
        json.dump(dict({'zuordnung': zu}, **mehr), open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()

    def wirft(k):
        try:
            return ent(k)
        except RolleFehlt:
            return 'RolleFehlt'
    try:
        os.environ['ANLAGE_DIR'] = td
        json.dump(K, open(os.path.join(td, 'katalog.json'), 'w'))
        voll = {'netz.w': 'sensor.n', 'akku.soc': 'sensor.s', 'haus.eg_c': 'sensor.e', 'haus.mittel_c': 'sensor.m', 'puffer.oben_c': 'sensor.o', 'puffer.unten_c': 'sensor.u', 'wp.verdichter': 'binary_sensor.v'}
        ohne = lambda *x: {k: w for k, w in voll.items() if k not in x}
        st(voll); ck(pruefe() == [] and fehlt_hier() == set(), 'V35 voll: kein Befund %s' % pruefe())
        st(ohne('netz.w')); ck(any('netz.w' in x for x in pruefe()) and wirft('netz.w') == 'RolleFehlt', 'V35 Gegenprobe: ohne Eintrag bleibt die leere Pflicht ein Befund')
        st(ohne('netz.w'), fehlt_hier=['netz.w']); ck(pruefe() == [] and fehlt_hier('netz.w') and wirft('netz.w') == 'RolleFehlt', 'FEHLT_HIER_V1: ausdruecklich nicht da -> kein Befund, ent() wirft weiter %s' % pruefe())
        st(ohne('haus.mittel_c'), fehlt_hier=['haus.mittel_c']); ck(pruefe() == [] and ent('haus.mittel_c') == 'sensor.e', 'FEHLT_HIER_V1: Ersatz-Rolle liefert die Entity')
        st(ohne('haus.mittel_c', 'haus.eg_c'), fehlt_hier=['haus.mittel_c', 'haus.eg_c']); ck(pruefe() == [] and wirft('haus.eg_c') == 'RolleFehlt', 'FEHLT_HIER_V1: beide weg -> kein Kreis, RolleFehlt')
        st(ohne('puffer.oben_c'), fehlt_hier=['puffer.oben_c']); ck(pruefe() == [] and ent('puffer.oben_c') == 'sensor.u', 'FEHLT_HIER_V1: ohne_ersatz mit Ersatz geht')
        st(ohne('puffer.oben_c', 'puffer.unten_c'), fehlt_hier=['puffer.oben_c', 'puffer.unten_c']); ck(len([x for x in pruefe() if 'puffer' in x]) >= 2 and fehlt_hier() == set(), 'FEHLT_HIER_V1: kein einziger Fuehler -> Befund')
        st(ohne('akku.soc'), fehlt_hier=['akku.soc']); ck(any('akku.soc' in x for x in pruefe()), 'FEHLT_HIER_V1: ohne Ladezustand geht der Platz nie -> Befund')
        st(voll, fehlt_hier=['netz.w']); ck(ent('netz.w') == 'sensor.n' and fehlt_hier() == set(), 'FEHLT_HIER_V1: eine Zuordnung geht vor')
        for L in ('netz.w', ['gibt.es_nicht'], [1], ['netz.w', 'netz.w']):
            st(ohne('netz.w'), fehlt_hier=L); ck(any('fehlt_hier' in x for x in pruefe()), 'FEHLT_HIER_V1: kaputter Eintrag %r -> Befund %s' % (L, pruefe()[:2]))
        FEHLT_HIER = False
        try:
            st(ohne('netz.w'), fehlt_hier=['netz.w']); ck(any('netz.w' in x for x in pruefe()), 'FEHLT_HIER_V1: Schalter aus -> wie vorher ein Befund')
        finally:
            FEHLT_HIER = True
        st(voll, antworten={'pv': 'ja'}); ck(pruefe() == [], 'ANTWORTEN_V1: kein Befund')
        st(voll, antworten=['pv']); ck(any(x.startswith('antworten') for x in pruefe()), 'ANTWORTEN_V1: falsche Form -> Befund')
        ng_ = {'id': 'andere', 'name': 'Gas', 'nach': ['haus'], 'von': [], 'grund': 'regelt sich selbst', 'haelt': True, 'klasse': 'wandler', 'strom': False}   # HAUSBILD_V1
        st(voll); ck(nur_gezeigt() == [], 'HAUSBILD_V1: ohne Eintrag leer')
        st(voll, nur_gezeigt=[ng_]); ck(pruefe() == [] and nur_gezeigt() == [ng_] and nur_gezeigt()[0] is not standort()['nur_gezeigt'][0], 'HAUSBILD_V1: gut -> kein Befund, eine Kopie %s' % pruefe())
        st(voll, nur_gezeigt=[dict(ng_, name='Zweites Geb\u00e4ude', grund='haengt am Heizwasser-Beh\u00e4lter')]); ck([(x['name'], x['grund']) for x in nur_gezeigt()] == [('Nebengeb\u00e4ude', 'haengt am Pufferspeicher')], 'WORT_V2: ein \u00e4lterer Standort zeigt die heutigen Woerter')
        for L_, n_ in (({'id': 'andere'}, 0), ([ng_, 7], 1), ([dict(ng_, nach='haus')], 0), ([dict(ng_, von='haus')], 0), ([dict(ng_, haelt='ja')], 0), ([dict(ng_, klasse='erzeuger')], 0), ([dict(ng_, id='Gas Heizung')], 0), ([dict(ng_, grund=' ')], 0),
                       ([{k: w for k, w in ng_.items() if k != 'strom'}], 0), ([dict(ng_, mehr=1)], 0), ([ng_, ng_], 2)):
            st(voll, nur_gezeigt=L_); ck(any(x.startswith('nur_gezeigt') for x in pruefe()) and len(nur_gezeigt()) == n_, 'HAUSBILD_V1: kaputt %r -> Befund, Leser nimmt nur Gutes %s' % (L_, pruefe()))
        st(voll, nur_gezeigt=[dict(ng_, id='netz')], dinge=[{'id': 'netz', 'platz': 'netz'}]); ck(any('zugleich als Ding' in x for x in _pruefe_gezeigt()), 'HAUSBILD_V1: geplant und nur gezeigt -> Befund')
        # ZUSTAND_WAHL_V1
        e = K['eintraege']['wp.verdichter']
        ck(zustand_aus('Hz', e) == ({'an_wenn': {'op': '>', 'wert': 5}}, 0) and zustand_aus('R/min', e)[1] == 1 and zustand_aus('kW', e)[0] == {'an_wenn': {'op': '>', 'wert': 100}, 'einheit': 'W'}
           and zustand_aus('\u00b0C', e) is None and zustand_aus(None, e) is None and zustand_aus('Hz', K['eintraege']['netz.w']) is None, 'ZUSTAND_WAHL_V1: Einheit -> Form und Rang')
        z = lambda n, w, u=None: {'state': w, 'attributes': dict({'friendly_name': n}, **({'unit_of_measurement': u} if u else {}))}
        st({})
        Z = {'sensor.wp_compressor_speed': z('Compressor speed', '0', 'rpm'), 'sensor.wp_compressor_freq': z('Compressor frequency', '38', 'Hz'), 'sensor.wp_compressor_temp': z('Compressor temperature', '40', '\u00b0C'),
             'sensor.wp_compressor_text': z('Compressor state', 'ready'), 'sensor.haus_hz': z('Netzfrequenz', '50', 'Hz')}
        V = vorschlag(Z).get('wp.verdichter') or []
        ck([c['entity'] for c in V if c['vorbelegbar']] == ['sensor.wp_compressor_freq'] and V[0]['entity'] == 'sensor.wp_compressor_freq' and '5 Hz' in V[0]['umrechnung']
           and {c['entity'] for c in V} <= {'sensor.wp_compressor_freq', 'sensor.wp_compressor_speed', 'sensor.haus_hz'}, 'ZUSTAND_WAHL_V1: Frequenz vor Drehzahl, Temperatur und Text nie %s' % [(c['entity'], c['vorbelegbar']) for c in V])
        V = vorschlag(dict(Z, **{'binary_sensor.wp_compressor': z('Compressor', 'on')})).get('wp.verdichter') or []
        ck([c['entity'] for c in V if c['vorbelegbar']] == ['binary_sensor.wp_compressor'], 'ZUSTAND_WAHL_V1: ein echter Melder geht vor')
        ZUSTAND_WAHL = False
        try:
            ck(not vorschlag(Z).get('wp.verdichter'), 'ZUSTAND_WAHL_V1: Schalter aus -> kein Vorschlag aus Zahlen')
        finally:
            ZUSTAND_WAHL = True
        # UMBENANNT_V1
        U_ = {'dinge': [{'id': 'netz', 'rollen': {'w': 'sensor.netz', 'l': ['sensor.netz_2', 'sensor.a'], 'an': 'switch.netz'}}], 'normierung': {'pv.w': {'paar': ['sensor.a', 'sensor.b']}}, 'x': {'sensor.a': 1}, 'n': 'sensor.es_norm_pv_w'}; r_ = json.dumps(U_)
        V_ = umbenannt(U_, {'sensor.netz': 'sensor.haus', 'sensor.a': 'sensor.b', 'sensor.b': 'sensor.a'})
        ck(V_ == {'dinge': [{'id': 'netz', 'rollen': {'w': 'sensor.haus', 'l': ['sensor.netz_2', 'sensor.b'], 'an': 'switch.netz'}}], 'normierung': {'pv.w': {'paar': ['sensor.b', 'sensor.a']}}, 'x': {'sensor.b': 1}, 'n': 'sensor.es_norm_pv_w'}
           and json.dumps(U_) == r_, 'UMBENANNT_V1: ganze Namen, zwei getauscht, der alte Standort bleibt')
        ck(namen_im_standort(U_) == {'sensor.netz', 'sensor.netz_2', 'sensor.a', 'sensor.b'} and 'switch.netz' in namen_im_standort(U_, True), 'UMBENANNT_V1: die Namen eines Standorts')
        B_ = {'sensor.a', 'sensor.b', 'sensor.c', 'switch.s'}
        ck([umbenannt_plan(B_, x) for x in ({'sensor.a': 'sensor.n', 'sensor.weg': 'sensor.m'}, {'sensor.a': 'sensor.b', 'sensor.b': 'sensor.a'}, {'sensor.a': 'sensor.b', 'sensor.b': 'sensor.c'}, {'switch.s': 'switch.t', 'sensor.a': 'number.a'}, {'sensor.a': 'sensor.n', 'sensor.b': 'sensor.n'})]
           == [({'sensor.a': 'sensor.n'}, {}), ({}, {'sensor.a': 'belegt', 'sensor.b': 'belegt'}), ({}, {'sensor.b': 'belegt', 'sensor.a': 'belegt'}), ({}, {'switch.s': 'stellt', 'sensor.a': 'stellt'}), ({}, {'sensor.a': 'belegt', 'sensor.b': 'belegt'})],
           'UMBENANNT_V1: was geht und was nicht')
        # KUEHLT_TEXT_V1
        VT_ = {'an': ['heating', 'cooling'], 'aus': ['off'], 'bekannt': ['heating', 'cooling', 'off']}; KT_ = {'an': ['cooling'], 'aus': ['off'], 'offen': ['passive'], 'bekannt': ['cooling', 'off'], 'sonst': 'aus'}
        Kk = json.loads(json.dumps(K)); Kk['eintraege']['wp.verdichter']['zustand_text'] = VT_
        Kk['eintraege']['wp.kuehlt'] = dict(ro('waermepumpe', 'kuehlt', None, domain=['binary_sensor']), pflicht=False, zustand_text=KT_, aus_text='wp.verdichter')
        ck([_text_art(x, KT_) for x in ('Cooling', 'heating', 'passive cooling', 'cooling off', 'irgendwas', 'not cooling')] == ['an', 'aus', None, 'aus', 'aus', 'aus'] and _text_art('irgendwas', VT_) is None, 'KUEHLT_TEXT_V1: Worte')
        json.dump(Kk, open(os.path.join(td, 'katalog.json'), 'w'))
        def kt_(form, rollen=None):
            S_ = {'dinge': [{'id': 'wp', 'platz': 'waermepumpe', 'rollen': dict({'laeuft': 'binary_sensor.es_norm_wp_verdichter'}, **(rollen or {}))}], 'normierung': {'wp.verdichter': form}}; r_ = json.dumps(S_)
            neu_laden(); katalog(); X_ = _rollen_aus_text(S_); ck(json.dumps(S_) == r_, 'KUEHLT_TEXT_V1: der Standort selbst bleibt'); return X_, X_ is S_
        X_, gl_ = kt_({'quelle': 'sensor.t', 'an_wenn_text': ['heating', 'cooling']})
        ck(not gl_ and X_['dinge'][0]['rollen'].get('kuehlt') == 'binary_sensor.es_norm_wp_kuehlt' and X_['normierung'].get('wp.kuehlt') == {'quelle': 'sensor.t', 'an_wenn_text': ['cooling']}, 'KUEHLT_TEXT_V1: aus dem Text des Verdichters %s' % X_)
        ck([kt_(*x)[1] for x in (({'quelle': 'sensor.t', 'an_wenn_text': ['heating']},), ({'quelle': 'sensor.hz', 'an_wenn': {'op': '>', 'wert': 5}},), ({'quelle': 'sensor.t', 'an_wenn_text': ['cooling']}, {'kuehlt': 'binary_sensor.k'}))] == [True] * 3,
           'KUEHLT_TEXT_V1: ohne Kuehlen im Text, aus einer Zahl, eigene Zuordnung -> der Standort selbst')
        json.dump(K, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
        # ROLLEN_NORM_V1
        B = {'dinge': [{'id': 'netz', 'platz': 'netz', 'rollen': {'w': 'sensor.es_norm_netz_w'}}, {'id': 'wp', 'platz': 'waermepumpe', 'rollen': {'laeuft': 'binary_sensor.v'}}],
             'normierung': {'netz.w': {'quelle': 'sensor.alt_kw', 'umkehren': True}}}
        roh = json.dumps(B)
        ov = lambda **kw: dict({'fassung': APP_FASSUNG}, **kw)
        M, b = merge_app(B, ov(rollen={'netz.w': 'sensor.neu_kw'}, normierung={'netz.w': {'quelle': 'sensor.neu_kw'}}), K)
        ck(b == [] and M['dinge'][0]['rollen']['w'] == 'sensor.es_norm_netz_w' and M['normierung'] == {'netz.w': {'quelle': 'sensor.neu_kw', 'umkehren': True}} and json.dumps(B) == roh, 'ROLLEN_NORM_V1: neue Quelle, Umkehren bleibt %s %s' % (b, M.get('normierung')))
        M, b = merge_app(B, ov(rollen={'netz.w': 'sensor.neu_kw'}, normierung={'netz.w': {'quelle': 'sensor.neu_kw', 'umkehren': False}}), K)
        ck(b == [] and M['normierung'] == {'netz.w': {'quelle': 'sensor.neu_kw', 'umkehren': False}} and 'umkehren' not in M, 'RICHTUNG_V1: ein ausdrueckliches Nein gewinnt gegen das Umkehren von gestern %s %s' % (b, M.get('normierung')))
        M, b = merge_app(B, ov(rollen={'netz.w': 'sensor.neu_w'}), K)
        ck(b == [] and M['dinge'][0]['rollen']['w'] == 'sensor.neu_w' and 'normierung' not in M and M['umkehren'] == ['netz.w'], 'ROLLEN_NORM_V1: gleiche Einheit -> die alte Form faellt weg, Umkehren bleibt %s %s' % (b, M.get('umkehren')))
        KW_ = json.loads(json.dumps(K)); KW_['eintraege']['wp.el_w'] = {'gruppe': 'rolle', 'platz': 'waermepumpe', 'feld': 'el_phasen_w', 'domain': ['sensor'], 'einheit': 'W', 'liste': True, 'pflicht': False, 'text': 'x', 'hilfe': {'art': 'jetzt'}}
        M, b = merge_app(B, ov(rollen={'wp.el_w': ['sensor.a', 'sensor.b']}, normierung={'wp.el_w': {'summe': ['sensor.a', 'sensor.b']}}), KW_)
        ck(b == [] and M['dinge'][1]['rollen']['el_phasen_w'] == ['sensor.es_norm_wp_el_w'] and M['normierung']['wp.el_w'] == {'summe': ['sensor.a', 'sensor.b']}, 'LISTE_NORM_V1: Overlay an einer Liste %s %s' % (b, M.get('normierung')))
        M, b = merge_app(B, ov(rollen={'wp.el_w': ['sensor.a', 'sensor.b']}, normierung={'wp.el_w': {'quelle': 'sensor.a'}}), KW_)
        ck(len(b) == 1 and 'nennt die Entity der Rolle nicht' in b[0] and 'el_phasen_w' not in M['dinge'][1]['rollen'], 'LISTE_NORM_V1: die Form nennt alle Quellen %s' % b)
        M, b = merge_app(B, ov(rollen={'wp.verdichter': 'sensor.hz'}, normierung={'wp.verdichter': {'quelle': 'sensor.hz', 'an_wenn': {'op': '>', 'wert': 5}}}), K)
        ck(b == [] and M['dinge'][1]['rollen']['laeuft'] == 'binary_sensor.es_norm_wp_verdichter' and set(M['normierung']) == {'netz.w', 'wp.verdichter'}, 'ROLLEN_NORM_V1: Verdichter aus Hz, die uebrigen Formen bleiben %s' % b)
        for kw, t in (({'rollen': {'netz.w': 'sensor.a'}, 'normierung': {'netz.w': {'quelle': 'sensor.b'}}}, 'nennt die Entity der Rolle nicht'), ({'rollen': {'netz.w': 'sensor.a'}, 'normierung': {'netz.w': {'paar': ['sensor.a']}}}, 'paar'),
                      ({'normierung': {'netz.w': {'quelle': 'sensor.b'}}}, 'ohne Eintrag in rollen'), ({'rollen': {'netz.w': 'sensor.a'}, 'normierung': []}, 'normierung -- ')):
            M, b = merge_app(B, ov(**kw), K)
            ck(any(t in x for x in b) and (t == 'normierung -- ' or M['dinge'] == B['dinge']), 'ROLLEN_NORM_V1: %s -> Befund %s' % (t, b))
    finally:
        if alt is None:
            os.environ.pop('ANLAGE_DIR', None)
        else:
            os.environ['ANLAGE_DIR'] = alt
        shutil.rmtree(td, ignore_errors=True); neu_laden()


def selftest():
    import tempfile
    ok, fe = 0, []

    def ck(bed, txt):
        nonlocal ok
        if bed:
            ok += 1
        else:
            fe.append(txt)
    alt = os.environ.get('ANLAGE_DIR')
    with tempfile.TemporaryDirectory() as td:
        try:
            os.environ['ANLAGE_DIR'] = td
            K = {'version': 'T', 'eintraege': {
                'puffer.oben_c': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': True, 'text': 'Puffer oben'},
                'd2.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'text': 'Zusatzakku'},
                'regler.x': {'gruppe': 'eigen', 'eid': 'input_number.x'},
                'aus.v': {'gruppe': 'eigen', 'eid': 'sensor.v'}}}
            json.dump(K, open(os.path.join(td, 'katalog.json'), 'w'))
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben'}}, open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden()
            ck(ent('puffer.oben_c') == 'sensor.p_oben', 'Rolle -> Zuordnung')
            ck(ent('regler.x') == 'input_number.x', 'eigen -> fester Name')
            ck(ent('aus.v') == 'sensor.v', 'eigen ohne Zuordnung -> fester Name')
            try:
                ent('d2.soc'); ck(False, 'Rolle ohne Zuordnung muss RolleFehlt werfen')
            except RolleFehlt as x:
                ck('d2.soc' in str(x), 'RolleFehlt nennt die Rolle')
            try:
                ent('tippfehler.x'); ck(False, 'unbekannter Schluessel muss KeyError werfen')
            except RolleFehlt:
                ck(False, 'unbekannter Schluessel ist kein RolleFehlt')
            except KeyError:
                ck(True, '')
            ck(pruefe() == [], 'pruefe gut (d2.soc darf fehlen) %s' % pruefe())
            # ANLAGE_V3: eine Zuordnung fuer eigen gilt nicht (auch null nicht), pruefe meldet sie
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'aus.v': 'sensor.v2', 'regler.x': None}}, open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden(); p = pruefe()
            ck(ent('aus.v') == 'sensor.v' and ent('regler.x') == 'input_number.x', 'V3: eigen am Standort umgebogen oder null -> fester Name bleibt')
            ck(len(p) == 2 and all('gilt nicht' in x for x in p) and any("aus.v: eigen mit festem Namen sensor.v -- die Zuordnung 'sensor.v2'" in x for x in p)
               and any('regler.x: eigen mit festem Namen input_number.x -- die Zuordnung None' in x for x in p), 'V3: pruefe meldet beide Zuordnungen %s' % p)
            ck([k for k, w in zuordnungen()] == ['aus.v', 'puffer.oben_c', 'regler.x'] and dict(zuordnungen())['aus.v'] == 'sensor.v',
               'V3: zuordnungen() wie ent(), ohne die nicht zugeordnete Rolle %s' % zuordnungen())
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben'}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            # ANLAGE_V2: Bausteine
            K['bausteine'] = {'d2': {'text': 'Zusatzakku', 'rollen': ['d2.soc']}, 'netzladen': {'text': 'Netzladen', 'rollen': []}}
            json.dump(K, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
            ck(hat('d2') is False and hat('netzladen') is False, 'ohne Eintrag: d2 (Rolle leer) aus, netzladen (Faehigkeit) aus')
            try:
                hat('auto'); ck(False, 'unbekannter Baustein muss KeyError werfen')
            except KeyError as x:
                ck('auto' in str(x), 'unbekannter Baustein: KeyError nennt ihn')
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'd2.soc': 'sensor.d2'}, 'bausteine': {'netzladen': True}},
                      open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            ck(hat('d2') is True and hat('netzladen') is True and pruefe() == ['Baustein d2: im Standort nicht erklaert (true/false)'],
               'Rolle zugeordnet -> d2 an; netzladen erklaert an; pruefe: d2 nicht erklaert %s' % pruefe())
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'd2.soc': 'sensor.d2'}, 'bausteine': {'d2': True, 'netzladen': True}},
                      open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            ck(hat('d2') is True and pruefe() == [], 'beide erklaert, Rolle zugeordnet -> pruefe gut %s' % pruefe())
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'd2.soc': 'sensor.d2'}, 'bausteine': {'d2': True, 'netzladen': 1}},
                      open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            ck(hat('netzladen') is False and any("netzladen: 1 statt true/false" in x for x in pruefe()), 'netzladen 1 ist kein true: aus und Fehler %s' % pruefe())
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'd2.soc': 'sensor.d2'}, 'bausteine': {'d2': False, 'zz': True, 'netzladen': 'ja'}},
                      open(os.path.join(td, 'anlage.json'), 'w')); neu_laden(); p = pruefe()
            ck(hat('d2') is False and any('d2 aus: Rolle d2.soc trotzdem' in x for x in p) and any('zz: nicht im Katalog' in x for x in p)
               and any("netzladen: 'ja' statt true/false" in x for x in p), 'pruefe: aus mit Rolle, fremder Baustein, kein bool %s' % p)
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben'}, 'bausteine': {'d2': True}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            ck(hat('d2') is True and any('d2 an: Rolle d2.soc nicht zugeordnet' in x for x in pruefe()), 'pruefe: an ohne Rolle %s' % pruefe())
            json.dump({'zuordnung': {'puffer.oben_c': 'sensor.p_oben', 'aus.v': 'sensor.v2'}}, open(os.path.join(td, 'anlage.json'), 'w'))
            json.dump({'zuordnung': {'puffer.oben_c': 'binary_sensor.p', 'zz.q': 'sensor.q', 'd2.soc': 'sensor.v'}},
                      open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden(); p = pruefe()
            ck(any('nicht im Katalog' in x for x in p) and any('nicht aus sensor' in x for x in p) and any('aus.v und d2.soc: dieselbe Entity sensor.v' in x for x in p),
               'pruefe findet fremden Schluessel, falsche Domain, Doppel (Rolle auf dem festen Namen einer eigenen Ausgabe) %s' % p)
            json.dump({'zuordnung': {}}, open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden()
            ck(any('puffer.oben_c: keine Zuordnung' in x for x in pruefe()), 'Pflicht-Rolle ohne Zuordnung -> Fehler')
            # ANLAGE_V3: pruefe_live -- je Befund-Art ein Fall, dazu der gute Fall
            json.dump({'version': 'T', 'eintraege': {
                'p.c': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'pflicht': True, 'text': 'c'},
                'p.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': True, 'text': 'w'},
                'p.s': {'gruppe': 'rolle', 'domain': ['switch'], 'einheit': None, 'pflicht': True, 'text': 's'},
                'p.opt': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'opt'},
                'aus.v': {'gruppe': 'eigen', 'eid': 'sensor.v', 'text': 'v'},
                'txt.t': {'gruppe': 'eigen', 'eid': 'input_text.t', 'text': 't'}}}, open(os.path.join(td, 'katalog.json'), 'w'))
            json.dump({'zuordnung': {'p.c': 'sensor.c', 'p.w': 'sensor.w', 'p.s': 'switch.s', 'aus.v': 'sensor.falsch'}}, open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden()

            def zs(**ab):
                g = {'sensor.c': {'state': '21.5', 'attributes': {'unit_of_measurement': '\u00b0C'}}, 'sensor.w': {'state': '1200', 'attributes': {'unit_of_measurement': 'W'}},
                     'switch.s': {'state': 'on', 'attributes': {}}, 'sensor.v': {'state': 'OK', 'attributes': {}}, 'input_text.t': {'state': 'x', 'attributes': {}},
                     'sensor.falsch': {'state': 'unavailable', 'attributes': {}}}
                for k, v in ab.items():
                    k = k.replace('__', '.')
                    if v is None:
                        g.pop(k)
                    else:
                        g[k] = v
                return g
            ck(pruefe_live(zs()) == [], 'live gut (opt ohne Zuordnung, eigen auf dem festen Namen, Schalter ohne Einheit) %s' % pruefe_live(zs()))
            ck(pruefe_live(zs(sensor__w=None)) == ['p.w: sensor.w fehlt in HA'], 'live: Entity fehlt %s' % pruefe_live(zs(sensor__w=None)))
            ck(pruefe_live(zs(sensor__c={'state': 'unavailable', 'attributes': {}})) == ['p.c: sensor.c ist unavailable'], 'live: unavailable, nur ein Befund')
            ck(pruefe_live(zs(switch__s={'state': 'unknown', 'attributes': {}})) == ['p.s: switch.s ist unknown'], 'live: unknown auch ohne Einheit')
            ck(pruefe_live(zs(sensor__w={'state': '1.2', 'attributes': {'unit_of_measurement': 'kW'}})) == ["p.w: sensor.w Einheit 'kW', Katalog 'W'"], 'live: Einheit falsch')
            ck(_einheit('\u20ac/kWh') == 'EUR/kWh' and _einheit('EUR/kWh') == 'EUR/kWh' and _einheit('kW') == 'kW' and _einheit(None) is None, 'EVCC_ZUERST_V1: Euro-Zeichen = EUR, kW bleibt kW')
            ck(pruefe_live(zs(sensor__w={'state': '1200', 'attributes': None})) == ["p.w: sensor.w Einheit None, Katalog 'W'"], 'live: Einheit fehlt (attributes None)')
            ck(pruefe_live(zs(sensor__w={'state': 'abc', 'attributes': {'unit_of_measurement': 'W'}})) == ["p.w: sensor.w liefert keine Zahl ('abc')"], 'live: keine Zahl')
            ck(pruefe_live(zs(sensor__w={'state': 'nan', 'attributes': {'unit_of_measurement': 'W'}})) == ["p.w: sensor.w liefert keine Zahl ('nan')"], 'live: nan ist keine Zahl')
            ck(pruefe_live(zs(sensor__v=None)) == ['aus.v: sensor.v fehlt in HA'], 'live: eigen wird am festen Namen geprueft, nicht an der Zuordnung')
            ck(pruefe_live(zs(input_text__t=None), {'sensor', 'switch'}) == [] and pruefe_live(zs(input_text__t=None)) == ['txt.t: input_text.t fehlt in HA'],
               'live: Domain ausserhalb des Auszugs ungeprueft, sonst Befund')
            ck(pruefe_live({}) == ['aus.v: sensor.v fehlt in HA', 'p.c: sensor.c fehlt in HA', 'p.s: switch.s fehlt in HA', 'p.w: sensor.w fehlt in HA',
                                   'txt.t: input_text.t fehlt in HA'], 'live: leeres HA -> jede zugeordnete Entity, sortiert %s' % pruefe_live({}))
            ck(pruefe_live(zs(switch__s={'attributes': {}})) == ['p.s: switch.s ist None'], 'live: ohne state-Feld ist kein Wert (Zweitpruefer e1011k)')
            # Zweitpruefer e1011k: ableitung wie eigen; kaputte Zuordnung meldet nur pruefe(), pruefe_live ueberspringt sie (auch mit domains)
            K3 = json.load(open(os.path.join(td, 'katalog.json')))
            K3['eintraege']['abl.a'] = {'gruppe': 'ableitung', 'eid': 'sensor.a', 'text': 'a'}
            json.dump(K3, open(os.path.join(td, 'katalog.json'), 'w'))
            json.dump({'zuordnung': {'p.c': 'sensor.c', 'p.w': 'kein eid', 'p.s': 5, 'abl.a': 'sensor.a2'}}, open(os.path.join(td, 'anlage.json'), 'w'))
            neu_laden(); p = pruefe()
            ck(ent('abl.a') == 'sensor.a' and any("abl.a: ableitung mit festem Namen sensor.a -- die Zuordnung 'sensor.a2' gilt nicht" in x for x in p),
               'V3: ableitung am Standort umgebogen -> fester Name, pruefe meldet es %s' % p)
            z5 = zs(); z5['sensor.a'] = {'state': '1', 'attributes': {}}
            ck(pruefe_live(z5) == [] and pruefe_live(z5, {'sensor', 'switch', 'input_text'}) == [],
               'live: kaputte Zuordnungen (kein eid, keine Zeichenkette) ueberspringt pruefe_live %s' % pruefe_live(z5))
            # ANLAGE_V4: Listen-Rollen, Adressen, Ziele, Live-Regeln
            K4 = {'version': 'T', 'eintraege': {
                'p.c': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'pflicht': True, 'text': 'c', 'bereich': [0, 110]},
                'p.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': True, 'text': 'w', 'bereich': [-50, None]},
                'p.pct': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '%', 'pflicht': False, 'text': 'pct', 'bereich': [None, 100]},
                'p.auto': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': None, 'pflicht': False, 'text': 'auto', 'ohne_wert': True},
                'p.tot': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'pflicht': False, 'text': 'tot'},
                'p.dach': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kWh', 'pflicht': False, 'text': 'daecher', 'liste': True, 'bereich': [0, None]},
                'alt.x': {'gruppe': 'eigen', 'eid': 'input_number.alt_x', 'text': 'alt', 'entfaellt': 'kein Leser mehr ab der naechsten Fassung'},
                'aus.v': {'gruppe': 'eigen', 'eid': 'sensor.v', 'text': 'v'}},
                'adressen': {'schalter': {'text': 'Schalter'}, 'opt': {'text': 'optional', 'pflicht': False}},
                'ziele': {'netz': {'text': 'Netz fuer die WP', 'werte': ['nie'], 'vorgabe': 'nie'}}}
            S4 = {'zuordnung': {'p.c': 'sensor.c', 'p.w': 'sensor.w', 'p.auto': 'sensor.auto', 'p.tot': 'sensor.tot', 'p.dach': ['sensor.d1', 'sensor.d2']},
                  'adressen': {'schalter': 'http://192.0.2.7'}, 'bekannt': {'p.tot': 'Fuehler tot'}}

            def setze(k4=None, **s4):
                json.dump(k4 or K4, open(os.path.join(td, 'katalog.json'), 'w'))
                json.dump(dict(S4, **s4), open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
            setze()
            ck(pruefe() == [], 'V4: Standort mit Liste, Adresse, bekannt gueltig %s' % pruefe())
            ck(liste('p.dach') == ['sensor.d1', 'sensor.d2'], 'V4: liste() in der Reihenfolge des Standorts')
            for aufruf, was in ((lambda: ent('p.dach'), 'ent() auf eine Listen-Rolle'), (lambda: liste('p.c'), 'liste() auf eine Einzel-Rolle'),
                                (lambda: liste('zz.q'), 'liste() unbekannt'), (lambda: adresse('zz'), 'adresse() unbekannt'), (lambda: ziel('zz'), 'ziel() unbekannt')):
                try:
                    aufruf(); ck(False, 'V4: %s muss KeyError werfen' % was)
                except RolleFehlt:
                    ck(False, 'V4: %s ist kein RolleFehlt' % was)
                except KeyError:
                    ck(True, '')
            ck(ent('alt.x') == 'input_number.alt_x', 'V4: ein entfallender Schluessel loest weiter auf')
            ck([n for n, w in zuordnungen()] == ['alt.x', 'aus.v', 'p.auto', 'p.c', 'p.dach[0]', 'p.dach[1]', 'p.tot', 'p.w'], 'V4: zuordnungen() je Listen-Element %s' % zuordnungen())
            ck(adresse('schalter') == 'http://192.0.2.7' and ziel('netz') == 'nie', 'V4: adresse() und ziel() (Vorgabe)')
            try:
                adresse('opt'); ck(False, 'V4: Adresse ohne Eintrag muss RolleFehlt werfen')
            except RolleFehlt as x:
                ck('opt' in str(x), 'V4: RolleFehlt nennt die Adresse')
            z4 = {'sensor.c': {'state': '46.6', 'attributes': {'unit_of_measurement': '\u00b0C'}}, 'sensor.w': {'state': '0', 'attributes': {'unit_of_measurement': 'W'}},
                  'sensor.auto': {'state': 'unknown', 'attributes': {}}, 'sensor.tot': {'state': 'unknown', 'attributes': {'unit_of_measurement': '\u00b0C'}},
                  'sensor.d1': {'state': '1.5', 'attributes': {'unit_of_measurement': 'kWh'}}, 'sensor.d2': {'state': '0.2', 'attributes': {'unit_of_measurement': 'kWh'}},
                  'sensor.v': {'state': 'OK', 'attributes': {}}}
            v = pruefe_live_voll(z4)
            ck(v == {'befunde': [], 'bekannt': ['p.tot: sensor.tot ist unknown (bekannt: Fuehler tot)'], 'lebt': [], 'geprueft': 7} and pruefe_live(z4) == [],
               'V4: guter Tag -- ohne_wert still, bekannt stumm gezaehlt, entfaellt ungeprueft (fehlt in HA), 7 geprueft %s' % v)
            ck(pruefe_live(dict(z4, **{'sensor.c': {'state': '140', 'attributes': {'unit_of_measurement': '\u00b0C'}}})) == ['p.c: sensor.c liefert 140 \u00b0C, erlaubt 0 bis 110'],
               'V4: ueber dem Bereich')
            ck(pruefe_live(dict(z4, **{'sensor.w': {'state': '-300', 'attributes': {'unit_of_measurement': 'W'}}})) == ['p.w: sensor.w liefert -300 W, erlaubt ab -50'],
               'V4: unter dem Bereich, oben offen (Vorzeichen)')
            ck(pruefe_live(dict(z4, **{'sensor.w': {'state': '99999', 'attributes': {'unit_of_measurement': 'W'}}, 'sensor.c': {'state': '0', 'attributes': {'unit_of_measurement': '\u00b0C'}}})) == [],
               'V4: offene Seite und Rand sind im Bereich')
            setze(zuordnung=dict(S4['zuordnung'], **{'p.pct': 'sensor.pct'}))
            ck(pruefe_live(dict(z4, **{'sensor.pct': {'state': '101', 'attributes': {'unit_of_measurement': '%'}}})) == ['p.pct: sensor.pct liefert 101 %, erlaubt bis 100']
               and pruefe_live(dict(z4, **{'sensor.pct': {'state': '-5', 'attributes': {'unit_of_measurement': '%'}}})) == [], 'V4: unten offen, oben begrenzt')
            setze()
            ck(pruefe_live(dict(z4, **{'sensor.d2': {'state': '-1', 'attributes': {'unit_of_measurement': 'kWh'}}})) == ['p.dach[1]: sensor.d2 liefert -1 kWh, erlaubt ab 0'],
               'V4: Bereich je Listen-Element')
            z4b = dict(z4); z4b.pop('sensor.tot'); z4c = dict(z4); z4c.pop('sensor.auto'); z4d = dict(z4); z4d.pop('sensor.d1')
            ck(pruefe_live(z4b) == ['p.tot: sensor.tot fehlt in HA'] and pruefe_live(z4c) == ['p.auto: sensor.auto fehlt in HA'] and pruefe_live(z4d) == ['p.dach[0]: sensor.d1 fehlt in HA'],
               'V4: fehlt in HA bleibt ein Befund -- auch bekannt, ohne_wert, Listen-Element')
            v = pruefe_live_voll(dict(z4, **{'sensor.tot': {'state': '51', 'attributes': {'unit_of_measurement': '\u00b0C'}}}))
            ck(v['befunde'] == [] and v['bekannt'] == [] and len(v['lebt']) == 1 and v['lebt'][0].startswith('p.tot: sensor.tot liefert wieder (51)'), 'V4: bekannt liefert wieder -> lebt %s' % v)
            ck(pruefe_live(dict(z4, **{'sensor.auto': {'state': 'unavailable', 'attributes': {}}})) == [], 'V4: ohne_wert auch bei unavailable still')
            # Zweitpruefer e1011l: Raender, Typen, bekannt/ohne_wert mit Wert
            ck(pruefe_live(dict(z4, **{'sensor.c': {'state': '110', 'attributes': {'unit_of_measurement': '\u00b0C'}}})) == []
               and pruefe_live(dict(z4, **{'sensor.c': {'state': '110.1', 'attributes': {'unit_of_measurement': '\u00b0C'}}})) == ['p.c: sensor.c liefert 110.1 \u00b0C, erlaubt 0 bis 110'],
               'V4: die obere Grenze gehoert zum Bereich')
            ck(pruefe_live(dict(z4, **{'sensor.w': {'state': 'inf', 'attributes': {'unit_of_measurement': 'W'}}})) == ["p.w: sensor.w liefert keine Zahl ('inf')"], 'V4: inf ist keine Zahl')
            ck(pruefe_live(dict(z4, **{'sensor.w': {'state': '5', 'attributes': 'kaputt'}})) == ["p.w: sensor.w Einheit None, Katalog 'W'"], 'V4: attributes ohne Objekt wirft nicht')
            v = pruefe_live_voll(dict(z4, **{'sensor.tot': {'state': '51', 'attributes': {'unit_of_measurement': 'K'}}}))
            ck(len(v['lebt']) == 1 and v['befunde'] == ["p.tot: sensor.tot Einheit 'K', Katalog '\u00b0C'"], 'V4: bekannt liefert wieder, aber mit falscher Einheit -> lebt UND Befund %s' % v)
            v = pruefe_live_voll(dict(z4, **{'sensor.tot': {'state': 'abc', 'attributes': {'unit_of_measurement': '\u00b0C'}}}))
            ck(len(v['lebt']) == 1 and v['befunde'] == ["p.tot: sensor.tot liefert keine Zahl ('abc')"], 'V4: bekannt liefert wieder, aber keine Zahl -> Befund %s' % v)
            K4c = json.loads(json.dumps(K4)); K4c['eintraege']['p.auto'].update(einheit='kWh', bereich=[0, None], ohne_wert=True)
            setze(K4c)
            ck(pruefe_live(z4) == [] and pruefe_live(dict(z4, **{'sensor.auto': {'state': '-2', 'attributes': {'unit_of_measurement': 'kWh'}}})) == ['p.auto: sensor.auto liefert -2 kWh, erlaubt ab 0']
               and pruefe_live(dict(z4, **{'sensor.auto': {'state': '3', 'attributes': {'unit_of_measurement': 'Wh'}}})) == ["p.auto: sensor.auto Einheit 'Wh', Katalog 'kWh'"],
               'V4: ohne_wert macht nur den toten Zustand still -- ein Wert wird auf Einheit und Bereich geprueft')
            K4c['eintraege']['p.auto']['ohne_wert'] = 1; K4c['eintraege']['p.c']['bereich'] = [0, '110']; K4c['eintraege']['p.dach']['liste'] = 'ja'
            setze(K4c)
            ck(pruefe_live(dict(z4, **{'sensor.c': {'state': '500', 'attributes': {'unit_of_measurement': '\u00b0C'}}})) == ['p.auto: sensor.auto ist unknown'],
               'V4: ohne_wert 1 ist nicht wahr; ein Bereich mit Text wirft nicht (pruefe meldet ihn) %s' % pruefe_live(dict(z4, **{'sensor.c': {'state': '500', 'attributes': {'unit_of_measurement': '\u00b0C'}}})))
            ck(pruefe() == ["p.auto: ohne_wert 1 statt true/false", "p.c: bereich [0, '110'] statt [min, max]", "p.dach: liste 'ja' statt true/false"], 'V4: pruefe meldet die drei kaputten Felder %s' % pruefe())
            for kaputt in (['p.tot'], 'p.tot', 7):
                setze(bekannt=kaputt)
                ck(pruefe() == ['bekannt: %r statt {schluessel: Grund}' % (kaputt,)] and pruefe_live(z4) == ['p.tot: sensor.tot ist unknown'], 'V4: bekannt %r ist kein Objekt -- gemeldet, live gilt kein Eintrag' % (kaputt,))
            setze(bekannt={'p.dach': 'ein Dach tot', 'p.tot': 'Fuehler tot'})
            v = pruefe_live_voll(dict(z4, **{'sensor.d2': {'state': 'unavailable', 'attributes': {}}}))
            ck(pruefe() == ['bekannt p.dach: an einer Listen-Rolle nicht moeglich'] and v['befunde'] == ['p.dach[1]: sensor.d2 ist unavailable'] and v['lebt'] == [] and not any(x.startswith('p.dach') for x in v['bekannt']),
               'V4: bekannt an einer Listen-Rolle gilt nicht (kein Element wird stumm, keins meldet "liefert wieder") %s' % v)
            setze(zuordnung=dict(S4['zuordnung'], **{'p.dach': ['sensor.d1', 'sensor.d1']}))
            ck(pruefe() == ['p.dach[0] und p.dach[1]: dieselbe Entity sensor.d1'], 'V4: Doppel innerhalb einer Liste %s' % pruefe())
            setze(adressen={'schalter': 'http://192.0.2.7\n'})
            ck(pruefe() == ['Adresse schalter: keine Basis-URL (http://host[:port], ohne Pfad und Zugangsdaten)'], 'V4: Adresse mit Zeilenende ist keine Basis-URL')
            setze()
            ck(pruefe_live_voll(z4, {'switch'})['geprueft'] == 0 and pruefe_live(z4, {'switch'}) == [], 'V4: geprueft zaehlt nur die Domains des Auszugs')
            setze(bekannt={'p.tot': '  '})
            ck(pruefe_live(z4) == ['p.tot: sensor.tot ist unknown'] and pruefe() == ['bekannt p.tot: ohne Grund'], 'V4: bekannt ohne Grund gilt nicht %s' % pruefe())
            setze(bekannt={'zz.q': 'x'}, adressen={'schalter': 'http://nutzer:wort@192.0.2.7', 'fremd': 'http://192.0.2.8'}, ziele={'netz': 'budget', 'zz': 1})
            p = pruefe()
            ck(p == ['Adresse fremd: nicht im Katalog', 'Adresse schalter: keine Basis-URL (http://host[:port], ohne Pfad und Zugangsdaten)',
                     "Ziel netz: 'budget' ist nicht umgesetzt (moeglich: nie)", 'Ziel zz: nicht im Katalog', 'bekannt zz.q: nicht im Katalog'], 'V4: pruefe Adressen, Ziele, bekannt %s' % p)
            ck(not any('wort' in x for x in p), 'V4: pruefe zeigt nie den Wert einer Adresse')
            try:
                ziel('netz'); ck(False, 'V4: nicht umgesetztes Ziel muss ValueError werfen')
            except ValueError as x:
                ck('budget' in str(x) and 'nie' in str(x), 'V4: ValueError nennt Wert und Moegliches')
            try:
                adresse('schalter'); ck(False, 'V4: Adresse mit Zugangsdaten muss RolleFehlt werfen')
            except RolleFehlt as x:
                ck('wort' not in str(x), 'V4: RolleFehlt zeigt die Adresse nicht')
            for schlecht in ('http://192.0.2.7/pfad', 'ftp://192.0.2.7', '192.0.2.7', 'http://192.0.2.7:', 'http://a b', 7, None):
                setze(adressen={'schalter': schlecht})
                ck(pruefe() == ['Adresse schalter: keine Basis-URL (http://host[:port], ohne Pfad und Zugangsdaten)'], 'V4: Adresse %r ist keine Basis-URL %s' % (schlecht, pruefe()))
            setze(adressen={'schalter': 'https://shelly.lan:8443'})
            ck(pruefe() == [] and adresse('schalter') == 'https://shelly.lan:8443', 'V4: https mit Port und Name gilt')
            setze(adressen={})
            ck(pruefe() == ['Adresse schalter: fehlt am Standort'], 'V4: Pflicht-Adresse fehlt, optionale nicht %s' % pruefe())
            setze(zuordnung={'p.c': 'sensor.c', 'p.w': 'sensor.w', 'p.dach': 'sensor.d1'})
            ck(pruefe() == ["p.dach: 'sensor.d1' ist keine Liste (Listen-Rolle)"], 'V4: Listen-Rolle mit Einzelwert %s' % pruefe())
            try:
                liste('p.dach'); ck(False, 'V4: liste() ohne Liste muss RolleFehlt werfen')
            except RolleFehlt:
                ck(True, '')
            ck(pruefe_live(dict(z4, **{'sensor.d1': {'state': 'unavailable', 'attributes': {}}})) == [] and 'p.dach' not in [n for n, w in zuordnungen()],
               'V4: eine Listen-Rolle mit Einzelwert prueft pruefe_live nicht (auch nicht als Einzel-Entity; pruefe meldet sie)')
            setze(zuordnung={'p.c': 'sensor.c', 'p.w': ['sensor.w'], 'p.dach': ['sensor.c', 'switch.d', 7]})
            p = pruefe()
            ck(p == ['p.c und p.dach[0]: dieselbe Entity sensor.c', 'p.dach[1]: switch.d nicht aus sensor', 'p.dach[2]: 7 ist keine entity_id',
                     "p.w: ['sensor.w'] ist keine entity_id"], 'V4: Listen-Elemente: Doppel, Domain, keine entity_id; Liste an einer Einzel-Rolle %s' % p)
            setze(zuordnung={'p.c': 'sensor.c', 'p.w': 'sensor.w', 'p.dach': []})
            ck(pruefe() == [] and liste('p.dach') == [], 'V4: leere Liste ist eine Zuordnung')
            setze(zuordnung={'p.c': 'sensor.c', 'p.w': 'sensor.w'})
            try:
                liste('p.dach'); ck(False, 'V4: Listen-Rolle ohne Zuordnung muss RolleFehlt werfen')
            except RolleFehlt:
                ck(pruefe() == [], 'V4: optionale Listen-Rolle darf fehlen')
            K4b = json.loads(json.dumps(K4))
            K4b['eintraege']['aus.v']['liste'] = True; K4b['eintraege']['p.auto']['bereich'] = [0, 1]; K4b['eintraege']['p.c']['bereich'] = [5, 1]
            K4b['eintraege']['p.w']['ohne_wert'] = 1; K4b['eintraege']['alt.x']['entfaellt'] = ' '; K4b['eintraege']['p.tot']['bereich'] = [0, True]; K4b['ziele']['netz']['vorgabe'] = 'immer'
            setze(K4b)
            p = pruefe()
            ck(pruefe_live(z4b)[:1] == ['alt.x: input_number.alt_x fehlt in HA'], 'V4: entfaellt ohne Grund gilt nicht -- der Schluessel wird wieder geprueft %s' % pruefe_live(z4b))
            ck(p == ['alt.x: entfaellt ohne Grund', "aus.v: liste nur fuer die Gruppe rolle", 'aus.v: \'sensor.v\' ist keine Liste (Listen-Rolle)', 'p.auto: bereich ohne einheit (ohne Einheit wird keine Zahl gelesen)',
                     'p.c: bereich [5, 1] statt [min, max]', 'p.tot: bereich [0, True] statt [min, max]', 'p.w: ohne_wert 1 statt true/false',
                     'Ziel netz: Vorgabe des Katalogs nicht unter seinen Werten'], 'V4: pruefe findet kaputte Katalog-Felder %s' % p)
            try:
                # ANLAGE_V5: vorschlag() -- je Filter und je Hinweis ein Fall und ein Gegenfall; ohne den Standort
                K5 = {'version': 'T', 'eintraege': {
                    'p.oben': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'pflicht': True, 'text': 'Puffer oben', 'bereich': [0, 110],
                               'klasse': {'device_class': 'temperature'}, 'woerter': ['puffer|buffer', 'oben|top|upper']},
                    'p.zaehler': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kWh', 'pflicht': False, 'text': 'Zaehler',
                                  'klasse': {'device_class': 'energy', 'state_class': 'total_increasing'}, 'woerter': ['r\u00fccklauf|return', 'soc']},
                    'p.schalter': {'gruppe': 'rolle', 'domain': ['switch', 'input_boolean'], 'einheit': None, 'pflicht': False, 'text': 'Schalter'},
                    'p.lade': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'Laden', 'woerter': ['lade|charg']},
                    'p.liste': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'liste': True, 'text': 'Liste', 'woerter': ['dach|roof']},
                    'p.leer': {'gruppe': 'rolle', 'domain': ['fan'], 'einheit': None, 'pflicht': False, 'text': 'nichts da'},
                    'alt.r': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': None, 'pflicht': False, 'text': 'alt', 'entfaellt': 'kein Leser mehr'},
                    'aus.v': {'gruppe': 'eigen', 'eid': 'sensor.eigen_v', 'text': 'v'},
                    'abl.a': {'gruppe': 'ableitung', 'eid': 'sensor.abl_a', 'text': 'a'}}}

                def z5(st, einheit=None, name=None, **at):
                    at = dict(at)
                    if einheit is not None:
                        at['unit_of_measurement'] = einheit
                    if name is not None:
                        at['friendly_name'] = name
                    return {'state': st, 'attributes': at}
                Z5 = {'sensor.a_puffer_oben': z5('61.5', '\u00b0C', 'Speicher > Puffer oben', device_class='temperature'),
                      'sensor.b_puffer_mitte': z5('48', '\u00b0C', 'Speicher > Puffer mitte', device_class='temperature'),
                      'sensor.c_buffer_top': z5('60', '\u00b0C', 'Tank probe 1'),
                      'sensor.d_raum': z5('21', '\u00b0C', 'Wohnzimmer', device_class='temperature'),
                      'sensor.e_fahrenheit': z5('140', '\u00b0F', 'Puffer oben', device_class='temperature'),
                      'sensor.f_bruch': z5('250', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'sensor.f_frost': z5('-30', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'sensor.g_text': z5('warm', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'sensor.h_tot': z5('unavailable', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'binary_sensor.puffer_oben': z5('on', '\u00b0C', 'Puffer oben'),
                      'sensor.eigen_v': z5('55', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'sensor.abl_a': z5('55', '\u00b0C', 'Puffer oben', device_class='temperature'),
                      'sensor.z1': z5('754', 'kWh', 'R\u00fccklaufz\u00e4hler', device_class='energy', state_class='total_increasing'),
                      'sensor.z2_rucklauf': z5('12', 'kWh', 'Zaehler zwei', device_class='energy', state_class='total'),
                      'sensor.z3': z5('3', 'kWh', 'Akku SOC heute'),
                      'sensor.z4': z5('3', 'kWh', 'Sockelleiste'),
                      'sensor.l1': z5('500', 'W', 'Akku Ladeleistung'), 'sensor.l2': z5('0', 'W', 'Akku Entladeleistung'),
                      'sensor.l3': z5('0', 'W', 'Battery charging power'), 'sensor.l4': z5('0', 'W', 'Battery discharging power'),
                      'sensor.l5_dach': z5('nan', 'W', 'Dach'),
                      'switch.s1': z5('off'), 'input_boolean.s2': z5('unknown'), 'light.s3': z5('off'),
                      'sensor.i_none': {'attributes': {'unit_of_measurement': '\u00b0C', 'friendly_name': 'x'}},
                      'sensor.kaputt': 'kein Objekt', 7: z5('1', 'W'), 'KEINE_ID': z5('1', 'W'), 'sensor.ohne_attr': {'state': '5', 'attributes': 'kaputt'}}
                json.dump(K5, open(os.path.join(td, 'katalog.json'), 'w'))
                if os.path.exists(os.path.join(td, 'anlage.json')):
                    os.remove(os.path.join(td, 'anlage.json'))
                neu_laden()
                v = vorschlag(Z5)
                ck(sorted(v) == ['p.lade', 'p.leer', 'p.liste', 'p.oben', 'p.schalter', 'p.zaehler'],
                   'V5: ohne anlage.json gerechnet; jede Rolle der Gruppe rolle (auch die Liste), ohne eigen, ableitung und entfaellt %s' % sorted(v))
                ids = lambda k: [c['entity'] for c in v[k]]
                ck(ids('p.oben') == ['sensor.a_puffer_oben', 'sensor.h_tot', 'sensor.c_buffer_top', 'sensor.b_puffer_mitte', 'sensor.d_raum', 'sensor.i_none'],
                   'V5/ZWEIT_V1/FREMD_NAMEN_V1: vorbelegbare zuerst (alle Wortgruppen), dann nach der Zahl der Gruende, ohne Wert erst bei gleich vielen hinten, dann nach der Kennung %s' % ids('p.oben'))
                ck(v['p.oben'][0] == {'entity': 'sensor.a_puffer_oben', 'gruende': ['Klasse temperature', 'Name nennt "puffer"', 'Name nennt "oben"'], 'vermerk': None, 'vorbelegbar': True},
                   'V5: Gruende ausgeschrieben (Klasse, zwei Begriffe im Namen) %s' % v['p.oben'][0])
                ck(v['p.oben'][2] == {'entity': 'sensor.c_buffer_top', 'gruende': ['Kennung nennt "buffer"', 'Kennung nennt "top"'], 'vermerk': None, 'vorbelegbar': True},
                   'V5: ohne Treffer im Namen zaehlt die Kennung; ohne Klasse fehlt nur dieser Grund %s' % v['p.oben'][2])
                ck(v['p.oben'][4]['gruende'] == ['Klasse temperature'] and not v['p.oben'][4]['vorbelegbar'] and v['p.oben'][3]['gruende'] == ['Klasse temperature', 'Name nennt "puffer"'] and not v['p.oben'][3]['vorbelegbar'],
                   'V5: ein Wort ist kein Filter -- der Raumfuehler bleibt Kandidat, nur weiter hinten und nicht vorbelegbar')
                ck(v['p.oben'][1] == {'entity': 'sensor.h_tot', 'gruende': ['Klasse temperature', 'Name nennt "puffer"', 'Name nennt "oben"'], 'vermerk': 'ohne Wert (unavailable)', 'vorbelegbar': True},
                   'V5: eine Entity ohne Wert bleibt Kandidat, mit Vermerk %s' % v['p.oben'][1])
                ck(v['p.oben'][5] == {'entity': 'sensor.i_none', 'gruende': [], 'vermerk': 'ohne Wert (None)', 'vorbelegbar': False}, 'V5: ohne state-Feld ist ohne Wert, kein Absturz %s' % v['p.oben'][5])
                for weg, was in (('sensor.e_fahrenheit', 'Einheit anders'), ('sensor.f_bruch', 'Zahl ueber dem Bereich'), ('sensor.f_frost', 'Zahl unter dem Bereich'), ('sensor.g_text', 'keine Zahl, wo der Katalog eine Einheit nennt'),
                                 ('binary_sensor.puffer_oben', 'Domain anders'), ('sensor.eigen_v', 'fester Name einer eigenen Ausgabe'), ('sensor.abl_a', 'fester Name einer Ableitung'),
                                 ('sensor.kaputt', 'Zustand ohne Objekt'), ('sensor.ohne_attr', 'attributes ohne Objekt: keine Einheit')):
                    ck(not any(weg in ids(k) for k in ('p.oben', 'p.zaehler', 'p.lade', 'p.liste')), 'V5: harter Filter -- %s (%s)' % (was, weg))
                ck(ids('p.schalter') == ['switch.s1', 'input_boolean.s2'] and v['p.schalter'][1]['vermerk'] == 'ohne Wert (unknown)' and v['p.schalter'][0] == {'entity': 'switch.s1', 'gruende': [], 'vermerk': None, 'vorbelegbar': False},
                   'V5: ohne Einheit im Katalog filtert nur die Domain (zwei Domains erlaubt, light nicht); ohne Hinweis keine Gruende %s' % v['p.schalter'])
                ck(v['p.leer'] == [], 'V5: eine Rolle ohne Kandidaten steht mit leerer Liste da')
                ck([(c['entity'], c['gruende']) for c in v['p.zaehler']] == [
                    ('sensor.z1', ['Klasse energy', 'Zaehlweise total_increasing', 'Name nennt "r\u00fccklauf"']),
                    ('sensor.z2_rucklauf', ['Klasse energy', 'Kennung nennt "r\u00fccklauf"']),
                    ('sensor.z3', ['Name nennt "soc"']), ('sensor.z4', [])],
                   'V5: Zaehlweise nur bei Gleichheit; Umlaut im Namen und gefaltet in der Kennung; ein kurzes Wort nur ganz (soc nicht in Sockelleiste) %s' % v['p.zaehler'])
                ck([(c['entity'], len(c['gruende'])) for c in v['p.lade']] == [('sensor.l1', 1), ('sensor.l3', 1), ('sensor.l2', 0), ('sensor.l4', 0)],
                   'V5: ein Wort trifft nur am Wortanfang -- Ladeleistung ja, Entladeleistung nein; charging ja, discharging nein %s' % v['p.lade'])
                ck(ids('p.liste') == ['sensor.l1', 'sensor.l2', 'sensor.l3', 'sensor.l4'] and 'sensor.l5_dach' not in ids('p.lade'),
                   'V5: nan ist keine Zahl -- auch ohne Bereich gefiltert, wo der Katalog eine Einheit nennt %s' % ids('p.liste'))
                ck(_falte('ETA > Nebengeb\u00e4ude Ausg\u00e4nge: Au\u00dfen +10\u00b0C') == ' eta nebengebaude ausgange aussen 10 c ' and _trifft('Au\u00dfen', ' aussentemperatur ')
                   and not _trifft('', ' x ') and not _trifft('|', ' x ') and _trifft('state of charge', ' akku state of charge ') and not _trifft('top', ' stop topf ') and _trifft('top', ' tank top '),
                   'V5: falten wie HAs Kennung, Wortanfang, Wortgruppe, leeres Wort trifft nie')
                # gleiche Antwort mit einem (beliebigen) Standort: die Zuordnung beeinflusst den Vorschlag nicht
                json.dump({'zuordnung': {'p.oben': 'sensor.d_raum', 'p.liste': ['sensor.l4']}, 'bekannt': {'p.oben': 'x'}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(vorschlag(Z5) == v, 'V5: mit Standort (echte Zuordnung auf einen hinteren Kandidaten) derselbe Vorschlag')
                ck(pruefe_live(dict(Z5, **{'sensor.d_raum': Z5['sensor.a_puffer_oben']})) == [] and all(
                    pruefe_live(dict({k2: w2 for k2, w2 in Z5.items() if isinstance(k2, str)}, **{'sensor.d_raum': Z5[c['entity']]})) == [] for c in v['p.oben'] if not c['vermerk']),
                   'V5: jeder Kandidat mit Wert bestuende an der Stelle der Rolle die Live-Pruefung (gleiche Filter)')
                ck(pruefe_hinweise() == [], 'V5: pruefe_hinweise gut %s' % pruefe_hinweise())
                # Zweitpruefer e1011p: Raender des Bereichs, Grossumlaut und NFD, Mehrwort, Typen
                Zr = {'sensor.r0': z5('0', '\u00b0C'), 'sensor.r110': z5('110', '\u00b0C'), 'sensor.r_tief': z5('-0.1', '\u00b0C'), 'sensor.r_hoch': z5('110.1', '\u00b0C')}
                ck([c['entity'] for c in vorschlag(Zr)['p.oben']] == ['sensor.r0', 'sensor.r110'], 'V5: beide Grenzen gehoeren zum Bereich, knapp daneben nicht %s' % vorschlag(Zr)['p.oben'])
                ck(_trifft('r\u00fccklauf', _falte('R\u00dcCKLAUF Temperatur')) and _trifft('r\u00fccklauf', _falte('Ru\u0308cklauf')) and _falte('\u00c4\u00d6\u00dc') == ' aou ',
                   'V5: Grossumlaut und zerlegter Umlaut (NFD) falten wie der kleine')
                ck(_trifft('state of charge', ' state of charge ') and _trifft('smart met', ' ein smart meter ') and not _trifft('state of charge', ' state charge of ') and not _trifft('of charge', ' state ofcharge '),
                   'V5: eine Wortgruppe trifft nur zusammenhaengend, ab einem Wortanfang')
                K5c = json.loads(json.dumps(K5)); K5c['eintraege']['p.oben']['bereich'] = [0, '110']; K5c['eintraege']['p.schalter']['domain'] = 'input_boolean_switch'
                K5c['eintraege']['p.lade']['domain'] = 5; K5c['eintraege']['aus.v']['eid'] = ['sensor.eigen_v']; K5c['eintraege']['p.liste']['klasse'] = {}
                json.dump(K5c, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                vc = vorschlag(dict(Z5, **Zr))
                ck('sensor.f_bruch' in [c['entity'] for c in vc['p.oben']] and 'sensor.r_hoch' in [c['entity'] for c in vc['p.oben']] and vc['p.schalter'] == [] and vc['p.lade'] == [],
                   'V5: ein Bereich mit Text gilt nicht (wie die Live-Pruefung), eine domain als Text oder Zahl gibt keinen Kandidaten und wirft nicht, eine eid-Liste wirft nicht')
                ck(pruefe_hinweise() == ["p.lade: domain 5 statt [Text, ...] -- der Vorschlag findet dann keinen Kandidaten", 'p.liste: klasse {} statt {device_class|state_class: Text}',
                                         "p.schalter: domain 'input_boolean_switch' statt [Text, ...] -- der Vorschlag findet dann keinen Kandidaten"], 'V5: pruefe_hinweise meldet domain ohne Liste und leere klasse %s' % pruefe_hinweise())
                K5d = json.loads(json.dumps(K5)); K5d['eintraege']['p.oben']['woerter'] = ['puffer|buffer', 'oben|Puffer']
                json.dump(K5d, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                ck(pruefe_hinweise() == ["p.oben: woerter nennt 'Puffer' doppelt"], 'V5: doppelt gilt ueber alle Begriffe einer Rolle %s' % pruefe_hinweise())
                json.dump(K5, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                K5b = json.loads(json.dumps(K5))
                K5b['eintraege']['aus.v']['woerter'] = ['x']; K5b['eintraege']['abl.a']['klasse'] = {'device_class': 'power'}
                K5b['eintraege']['p.oben']['klasse'] = {'device_class': 'temperature', 'einheit': 'x', 'state_class': 7}
                K5b['eintraege']['p.oben']['woerter'] = ['puffer|Puffer', 'oben||top', 7, ' ']
                K5b['eintraege']['p.lade']['woerter'] = 'lade'; K5b['eintraege']['p.liste']['klasse'] = ['power']; K5b['eintraege']['p.zaehler']['woerter'] = []
                json.dump(K5b, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                ph = pruefe_hinweise()
                ck(ph == ['abl.a: klasse nur fuer die Gruppe rolle', 'aus.v: woerter nur fuer die Gruppe rolle', "p.lade: woerter 'lade' statt [Text, ...]",
                          "p.liste: klasse ['power'] statt {device_class|state_class: Text}", "p.oben: klasse kennt 'einheit' nicht (nur device_class, state_class)",
                          'p.oben: klasse state_class 7 ist kein Text', "p.oben: woerter nennt 'Puffer' doppelt", "p.oben: woerter 'oben||top' hat eine leere Schreibweise",
                          'p.oben: woerter-Eintrag 7 ist kein Text', "p.oben: woerter-Eintrag ' ' ist kein Text", 'p.zaehler: woerter [] statt [Text, ...]'],
                   'V5: pruefe_hinweise findet kaputte Felder %s' % ph)
                vb = vorschlag(Z5)
                ck([c['entity'] for c in vb['p.oben']][:3] == ['sensor.a_puffer_oben', 'sensor.h_tot', 'sensor.b_puffer_mitte'] and vb['p.oben'][0]['gruende'] == ['Klasse temperature', 'Name nennt "puffer"', 'Name nennt "oben"']
                   and [len(c['gruende']) for c in vb['p.lade']] == [0, 0, 0, 0] and [len(c['gruende']) for c in vb['p.liste']] == [0, 0, 0, 0],
                   'V5: kaputte Hinweis-Felder werfen nicht -- was lesbar ist, zaehlt, der Rest nicht %s' % vb['p.oben'][0])
                ck(pruefe() == [] , 'V5: pruefe() kennt die Hinweis-Felder nicht (unveraendert) %s' % pruefe())
            except Exception as x:   # ein Selbsttest faellt, statt abzustuerzen
                ck(False, 'V5: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:120]))
            try:
                # RANKING_V1: gegen_woerter, muss_woerter, hilfe_regeln je Art -> passt_nicht, vorbelegbar, Reihenfolge; pruefe_hinweise
                ck(_enthaelt('total', _falte('yieldtotal')) and not _enthaelt('total', _falte('yield heute')) and _enthaelt('soc', _falte('akku soc'))
                   and not _enthaelt('soc', _falte('sockel')) and not _enthaelt(' ', _falte('x')), 'RANKING_V1: _enthaelt mitten im Wort ab 4 Zeichen, darunter nur ganz, leer nie')
                ck(_gruppen(['a|b', 7, 'c', ' | ']) == [['a', 'b'], ['c']] and _gruppen('a') == [], 'RANKING_V1: _gruppen, leere Gruppe faellt weg')
                ck(_enthaelt('pro tag', _falte('Verbrauch pro Tag')) and not _enthaelt('pro tag', _falte('Protagonist')), 'ZWEIT_V1: _enthaelt mit mehreren Woertern als Folge')
                tq = lambda **kw: dict({'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kWh', 'pflicht': False, 'text': 't', 'woerter': ['prognose|forecast'], 'hilfe': {'art': 'prognose', 'beispiel': 'b'}}, **kw)
                KR = {'version': 'T', 'hilfe_arten': {'prognose': 'Vorhersage', 'jetzt': 'Messwert'}, 'hilfe_regeln': {'prognose': {'muss': ['prognose|forecast']}},
                      'eintraege': {'q.heute': tq(gegen_woerter=['morgen|tomorrow']), 'q.rest': tq(muss_woerter=['rest|remaining']),
                                    'q.d': tq(liste=True), 'q.s': tq(summe_von='q.d')}}
                ZR = {'sensor.a_ertrag_heute': z5('5', 'kWh', 'Ertrag heute'), 'sensor.b_prognose_heute': z5('7', 'kWh', 'Prognose heute'),
                      'sensor.c_prognose_morgen': z5('9', 'kWh', 'Prognose morgen'), 'sensor.d_prognose_rest': z5('3', 'kWh', 'Prognose Rest heute'),
                      'sensor.e_prognose_tot': z5('unavailable', 'kWh', 'Prognose heute')}
                json.dump(KR, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                vr = vorschlag(ZR)
                h_ = {c['entity']: c for c in vr['q.heute']}
                ck([c['entity'] for c in vr['q.heute']][:2] == ['sensor.b_prognose_heute', 'sensor.d_prognose_rest'] and h_['sensor.b_prognose_heute']['vorbelegbar']
                   and 'passt_nicht' not in h_['sensor.b_prognose_heute'], 'RANKING_V1: passende Prognose vorn und vorbelegbar %s' % [c['entity'] for c in vr['q.heute']])
                ck(h_['sensor.c_prognose_morgen']['passt_nicht'] == ['nennt "morgen"'] and not h_['sensor.c_prognose_morgen']['vorbelegbar'],
                   'RANKING_V1: gegen_woerter -- morgen passt nicht zu heute %s' % h_['sensor.c_prognose_morgen'])
                ck(h_['sensor.a_ertrag_heute']['passt_nicht'] == ['ohne "prognose"'] and not h_['sensor.a_ertrag_heute']['vorbelegbar']
                   and [c['entity'] for c in vr['q.heute']][-2:] == ['sensor.c_prognose_morgen', 'sensor.a_ertrag_heute'],
                   'RANKING_V1: hilfe_regeln je Art -- ein Ist-Zaehler ist keine Prognose, Unpassendes ganz hinten %s' % [c['entity'] for c in vr['q.heute']])
                ck([c['entity'] for c in vr['q.heute']].index('sensor.e_prognose_tot') == 2 and h_['sensor.e_prognose_tot']['vorbelegbar'],
                   'RANKING_V1: ohne Wert hinter den lebenden Passenden, vor dem Unpassenden %s' % [c['entity'] for c in vr['q.heute']])
                r_ = {c['entity']: c for c in vr['q.rest']}
                ck(r_['sensor.d_prognose_rest']['vorbelegbar'] and r_['sensor.b_prognose_heute']['passt_nicht'] == ['ohne "rest"'] and vr['q.rest'][0]['entity'] == 'sensor.d_prognose_rest',
                   'RANKING_V1: muss_woerter -- ohne rest nicht vorbelegbar %s' % [c['entity'] for c in vr['q.rest']])
                ck(pruefe_hinweise() == [], 'RANKING_V1: pruefe_hinweise gut %s' % pruefe_hinweise())
                KR['eintraege']['q.heute']['gegen_woerter'] = 'morgen'; KR['eintraege']['q.rest']['muss_woerter'] = ['rest', ' | ']
                KR['eintraege']['q.s']['summe_von'] = 'q.heute'; KR['eintraege']['x.e'] = {'gruppe': 'eigen', 'eid': 'sensor.x', 'text': 'x', 'muss_woerter': ['a']}
                KR['hilfe_regeln'] = {'prognose': {'muss': []}, 'gibtsnicht': {'gegen': ['a']}, 'jetzt': {'sonst': ['a']}}
                json.dump(KR, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ph_ = pruefe_hinweise()
                ck(ph_ == ["q.heute: gegen_woerter 'morgen' statt [Text, ...]", "q.rest: muss_woerter ['rest', ' | '] statt [Text, ...]", "q.s: summe_von 'q.heute' nennt keine Liste",
                           'x.e: muss_woerter nur fuer die Gruppe rolle', 'hilfe_regeln gibtsnicht: keine Art unter hilfe_arten',
                           "hilfe_regeln jetzt: {'sonst': ['a']} statt {gegen|muss: [Text, ...]}", "hilfe_regeln prognose: muss [] statt [Text, ...]"],
                   'RANKING_V1: pruefe_hinweise findet kaputte Ranking-Felder %s' % ph_)
                vr2 = vorschlag(ZR)
                ck([c['entity'] for c in vr2['q.heute']][0] == 'sensor.b_prognose_heute', 'RANKING_V1: kaputte Ranking-Felder werfen nicht %s' % [c['entity'] for c in vr2['q.heute']])
                # EVCC_ZUERST_V1: ein fester evcc-Schluessel steht vorn (auch ohne Wert), gilt als Namenstreffer; fremde Integration mit Registry nicht
                KE = {'version': 'T', 'eintraege': {'n.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'n', 'woerter': ['netz|grid'],
                                                         'evcc': ['grid_energy']}}}
                ZE = {'sensor.a_netz_leistung': z5('300', 'W', 'Netz Leistung', device_class='power'), 'sensor.evcc_grid_energy': z5('unavailable', 'W', 'Leistung'),
                      'sensor.evcc_grid_energy_x': z5('1', 'W', 'x'), 'sensor.zz_evcc_grid_energy': z5('1', 'W', 'y')}
                json.dump(KE, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ve = vorschlag(ZE)['n.w']
                ck([c['entity'] for c in ve][:2] == ['sensor.evcc_grid_energy', 'sensor.a_netz_leistung'] and 'von evcc' in ve[0]['gruende'] and ve[0]['vorbelegbar']
                   and not any('von evcc' in c['gruende'] for c in ve[1:]), 'EVCC_ZUERST_V1: evcc vorn, auch leer; nur der genaue Schluessel %s' % ve)
                fx = lambda eid: ('g', 'mqtt' if eid == 'sensor.evcc_grid_energy' else '-')
                ve2 = {c['entity']: c for c, _kp, _nw in _kandidaten(ZE, fx)['n.w']}
                ck('von evcc' not in ve2['sensor.evcc_grid_energy']['gruende'], 'EVCC_ZUERST_V1: mit Registry nur von der evcc-Integration')
                # PROGNOSE_QUELLEN_V1/ZWEIT_V1: bekannter Schluessel ohne Prognose-Wort trifft nur mit Registry und bekannter Integration (ein Ist-Zaehler
                # heisst auch ..._energy_production_today); mehrere Daecher derselben Quelle -> fuer die Gesamt-Rolle keins (auch nicht ueber den Namen)
                KI = ['forecast_solar']
                KB = {'version': 'T', 'hilfe_arten': {'prognose': 'Vorhersage'}, 'hilfe_regeln': {'prognose': {'muss': ['prognose|forecast']}},
                      'eintraege': {'q.h': tq(bekannt=['energy_production_today'], bekannt_integration=KI), 'q.l': tq(liste=True, bekannt=['energy_production_today'], bekannt_integration=KI)}}
                json.dump(KB, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                Z1 = {'sensor.dach_energy_production_today': z5('5', 'kWh', 'Haus heute'), 'sensor.x_heute': z5('5', 'kWh', 'Ertrag heute')}
                vb1 = vorschlag(Z1)
                ck(not vb1['q.h'][0]['vorbelegbar'] and vb1['q.h'][0].get('passt_nicht') == ['ohne "prognose"'],
                   'ZWEIT_V1: ohne Registry beweist der Schluessel nichts -- ohne Prognose-Wort nicht vorbelegbar %s' % vb1['q.h'][:1])
                fk = lambda i: (lambda eid: ('g', i if 'energy_production' in eid else None))
                vk = {c['entity']: c for c, _kp, _nw in _kandidaten(Z1, fk('forecast_solar'))['q.h']}['sensor.dach_energy_production_today']
                ck(vk['vorbelegbar'] and 'bekannte Quelle' in vk['gruende'], 'PROGNOSE_QUELLEN_V1: bekannte Integration ohne Prognose-Wort trifft %s' % vk)
                vn = {c['entity']: c for c, _kp, _nw in _kandidaten(dict(Z1, **{'sensor.envoy_1_energy_production_today': z5('9', 'kWh', 'Envoy Energy production today')}), fk('enphase_envoy'))['q.h']}
                ck(not vn['sensor.envoy_1_energy_production_today']['vorbelegbar'] and 'bekannte Quelle' not in vn['sensor.envoy_1_energy_production_today']['gruende'],
                   'ZWEIT_V1: Ist-Zaehler einer anderen Integration mit demselben Schluessel ist keine Prognose %s' % vn['sensor.envoy_1_energy_production_today'])
                Z2 = {'sensor.dach_energy_production_today': z5('5', 'kWh', 'Prognose Haus heute'), 'sensor.dach_energy_production_today_2': z5('3', 'kWh', 'Prognose Nord heute'),
                      'sensor.y_prognose_gesamt': z5('8', 'kWh', 'Prognose gesamt heute')}
                vb2 = vorschlag(Z2)
                ck([c['entity'] for c in vb2['q.h'] if c['vorbelegbar']] == ['sensor.y_prognose_gesamt'] and vb2['q.h'][0]['entity'] == 'sensor.y_prognose_gesamt'
                   and all('nur eines von mehreren Daechern' in c.get('passt_nicht', []) for c in vb2['q.h'][1:])
                   and sum('bekannte Quelle' in c['gruende'] for c in vb2['q.l']) == 2,
                   'ZWEIT_V1: zwei Daecher -- Gesamt-Rolle nimmt kein Dach (auch nicht ueber das Prognose-Wort), Liste beide %s' % vb2)
                # ZWEIT_V1: Anlagen-Schluessel nur genau, '*schluessel' je Ladepunkt; ohne Registry-Eintrag (None) bleibt es evcc
                KE['eintraege']['a.w'] = {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'a', 'woerter': ['laden|charge'], 'evcc': ['*charge_power']}
                json.dump(KE, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ZL = dict(ZE, **{'sensor.evcc_garage_grid_energy': z5('1', 'W', 'z'), 'sensor.evcc_garage_charge_power': z5('0', 'W', 'Garage'), 'sensor.evcc_charge_power': z5('0', 'W', 'ohne')})
                vl = {k_: {c['entity']: c for c, _kp, _nw in L_} for k_, L_ in _kandidaten(ZL, lambda eid: ('g', None)).items()}
                ck('von evcc' in vl['n.w']['sensor.evcc_grid_energy']['gruende'] and 'von evcc' not in vl['n.w']['sensor.evcc_garage_grid_energy']['gruende']
                   and 'von evcc' in vl['a.w']['sensor.evcc_garage_charge_power']['gruende'] and 'von evcc' not in vl['a.w']['sensor.evcc_charge_power']['gruende'],
                   'ZWEIT_V1: evcc Anlage genau, Ladepunkt mit Namen, Registry ohne Integration zaehlt %s' % vl)
                del KE['eintraege']['a.w']
                # ZWEIT_V1: ein Gegenwort der Art, das ein eigenes Wort trifft, gilt nicht (Mitteltemperatur); kaputte Art/Regel wirft nicht; pruefe meldet eigenes Gegenwort
                KM = {'version': 'T', 'hilfe_arten': {'jetzt': 'Messwert'}, 'hilfe_regeln': {'jetzt': {'gegen': ['mittel|average', 'prognose']}},
                      'eintraege': {'h.m': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'm', 'woerter': ['mittel'], 'hilfe': {'art': 'jetzt', 'beispiel': 'b'}},
                                    'h.x': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'x', 'woerter': ['haus'], 'hilfe': {'art': ['jetzt'], 'beispiel': 'b'}},
                                    'h.g': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'g', 'woerter': ['haus|leistung'], 'gegen_woerter': ['hausmeister']}}}
                json.dump(KM, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ZM = {'sensor.haus_mittel': z5('5', 'W', 'Haus Mittelwert'), 'sensor.haus_prognose': z5('5', 'W', 'Haus Prognose')}
                vm = {c['entity']: c for c in vorschlag(ZM)['h.m']}
                ck(vm['sensor.haus_mittel']['vorbelegbar'] and not vm['sensor.haus_prognose'].get('vorbelegbar'), 'ZWEIT_V1: eigenes Wort schlaegt das Gegenwort der Art %s' % vm)
                KM['hilfe_regeln']['jetzt'] = ['a']
                json.dump(KM, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                try:
                    vorschlag(ZM); ok_ = True
                except Exception:
                    ok_ = False
                ck(ok_, 'ZWEIT_V1: hilfe.art als Liste und hilfe_regeln als Liste werfen nicht')
                KM['hilfe_regeln']['jetzt'] = {'gegen': ['mittel']}
                KM['eintraege']['h.g']['gegen_woerter'] = ['leist']
                json.dump(KM, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ck("h.g: gegen_woerter 'leist' trifft ein eigenes Wort" in pruefe_hinweise(), 'ZWEIT_V1: pruefe meldet ein Gegenwort, das ein eigenes Wort trifft %s' % pruefe_hinweise())
                json.dump(KE, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                KE['eintraege']['n.w']['evcc'] = 'grid_power'
                json.dump(KE, open(os.path.join(td, 'katalog.json'), 'w'))
                neu_laden()
                ck(pruefe_hinweise() == ["n.w: evcc 'grid_power' statt [Text, ...]"], 'EVCC_ZUERST_V1: pruefe_hinweise %s' % pruefe_hinweise())
            except Exception as x:
                ck(False, 'RANKING_V1: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:120]))
            try:
                # ANLAGE_V6: Geraete -- vorschlag(zustaende, geraete), teile(), vorschlag_geraete(); je Regel ein Fall und ein Gegenfall
                tr = lambda teil, **kw: dict({'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'pflicht': False, 'bereich': [0, 110], 'klasse': {'device_class': 'temperature'}, 'teil': teil}, **kw)
                K6 = {'version': 'T', 'teile': {'puffer': {'text': 'Pufferspeicher'}, 'akku': {'text': 'Hausakku'}, 'eng': {'text': 'zwei Bereiche'}, 'zaehler': {'text': 'Zaehler'}}, 'eintraege': {
                    'z.kwh': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kWh', 'pflicht': False, 'text': 'Zaehler', 'klasse': {'device_class': 'energy', 'state_class': 'total_increasing'}, 'teil': 'zaehler'},
                    'l.leer': {'gruppe': 'rolle', 'domain': ['fan'], 'einheit': None, 'pflicht': False, 'text': 'nichts da'},
                    'p.oben': tr('puffer', text='Puffer oben', woerter=['puffer|buffer', 'oben|top']), 'p.mitte': tr('puffer', text='Puffer Mitte', woerter=['puffer|buffer', 'mitte|middle']),
                    'p.unten': tr('puffer', text='Puffer unten', woerter=['puffer|buffer', 'unten|bottom']),
                    'a.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '%', 'pflicht': False, 'text': 'Ladezustand', 'bereich': [0, 100], 'klasse': {'device_class': 'battery'}, 'teil': 'akku'},
                    'a.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'Leistung', 'klasse': {'device_class': 'power'}, 'teil': 'akku', 'liste': True},
                    'm.a': tr('eng', text='weit', klasse={'device_class': 'x'}), 'm.b': tr('eng', text='eng', bereich=[0, 50], klasse={'device_class': 'x'}),
                    'x.allein': {'gruppe': 'rolle', 'domain': ['switch'], 'einheit': None, 'pflicht': False, 'text': 'Schalter allein'},
                    'x.fremd': {'gruppe': 'rolle', 'domain': ['switch'], 'einheit': None, 'pflicht': False, 'text': 'Teil unbekannt', 'teil': 'gibt_es_nicht'},
                    'alt.r': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': None, 'pflicht': False, 'text': 'alt', 'entfaellt': 'kein Leser mehr', 'teil': 'puffer'},
                    'aus.v': {'gruppe': 'eigen', 'eid': 'sensor.eigen_v', 'text': 'v'}}}
                T6 = lambda name, st='55': z5(st, '\u00b0C', name, device_class='temperature')
                Z6 = {'sensor.e1_oben': T6('Kessel Puffer oben'), 'sensor.e1_mitte': T6('Kessel Puffer Mitte'), 'sensor.e1_unten': T6('Kessel Puffer unten'),
                      'sensor.e2_oben': T6('Zweiter Puffer oben'), 'sensor.e2_mitte': T6('Zweiter Puffer Mitte'), 'sensor.e2_unten': z5('40', '\u00b0C', 'Zweiter Puffer unten'),
                      'sensor.k_oben': T6('Klein Puffer oben'), 'sensor.eins': T6('Raum'), 'sensor.k_tot': z5('unavailable', '\u00b0C', 'Klein tot', device_class='temperature'),
                      'sensor.kaputt_eintrag': T6('Kaputt', '70'),
                      'sensor.fr_a': z5('70', '\u00b0C', 'Frei A'), 'sensor.fr_b': z5('70', '\u00b0C', 'Frei B'), 'sensor.fr_c': z5('70', '\u00b0C', 'Frei C'),
                      'sensor.fz_a': T6('Zwei A', '70'), 'sensor.fz_b': T6('Zwei B', '70'),
                      'sensor.za': z5('5', 'kWh', 'Zaehler A', device_class='energy', state_class='total_increasing'), 'sensor.zb': z5('5', 'kWh', 'Zaehler B', device_class='energy', state_class='total'),
                      'sensor.zc': z5('5', 'kWh', 'Zaehler C'),
                      'sensor.roh_a': z5('55', '\u00b0C', 'Roh A'), 'sensor.roh_b': z5('55', '\u00b0C', 'Roh B'), 'sensor.roh_c': z5('55', '\u00b0C', 'Roh C'),
                      'sensor.z_a': T6('Raum A', '70'), 'sensor.z_b': T6('Raum B', '70'),
                      'sensor.v_oben': T6('Vorlage Puffer oben', '70'), 'sensor.v_mitte': T6('Vorlage Puffer Mitte', '70'), 'sensor.v_unten': T6('Vorlage Puffer unten', '70'),
                      'sensor.y_oben': T6('YAML Puffer oben', '70'), 'sensor.nicht_im_auszug': T6('Puffer oben', '70'),
                      'sensor.t_40': T6('Trick vierzig', '40'), 'sensor.t_80': T6('Trick achtzig', '80'),
                      'sensor.b_soc': z5('55', '%', 'Akku', device_class='battery'), 'sensor.b_w': z5('120', 'W', 'Akku', device_class='power'), 'sensor.b_w2': z5('0', 'W', 'Akku 2', device_class='power'),
                      'sensor.w_w': z5('300', 'W', 'Wechselrichter', device_class='power'),
                      'switch.s_a': z5('on'), 'switch.s_b': z5('off'), 'sensor.eigen_v': T6('Puffer oben')}
                ge = lambda g, i: {'geraet': g, 'integration': i}
                G6 = {'entities': {'sensor.e1_oben': ge('d_e1', 'eta'), 'sensor.e1_mitte': ge('d_e1', 'eta'), 'sensor.e1_unten': ge('d_e1', 'eta'),
                                   'sensor.e2_oben': ge('d_e2', 'eta'), 'sensor.e2_mitte': ge('d_e2', 'eta'), 'sensor.e2_unten': ge('d_e2', 'eta'),
                                   'sensor.k_oben': ge('d_klein', 'shelly'), 'sensor.eins': ge('d_eins', 'shelly'), 'sensor.k_tot': ge('d_klein', 'shelly'),
                                   'sensor.fr_a': ge(None, 'roh'), 'sensor.fr_b': ge(None, 'roh'), 'sensor.fr_c': ge(None, 'roh'), 'sensor.fz_a': ge(None, 'zwei'), 'sensor.fz_b': ge(None, 'zwei'),
                                   'sensor.za': {'geraet': 'd_za', 'integration': 5}, 'sensor.zb': ge('d_zb', 'zaehl'), 'sensor.zc': {'geraet': 7, 'integration': 5},
                                   'sensor.roh_a': ge('d_roh', 'x'), 'sensor.roh_b': ge('d_roh', 'x'), 'sensor.roh_c': ge('d_roh', 'x'), 'sensor.z_a': ge('d_zwei', 'fritz'), 'sensor.z_b': ge('d_zwei', 'fritz'),
                                   'sensor.v_oben': ge(None, 'template'), 'sensor.v_mitte': ge(None, 'template'), 'sensor.v_unten': ge(None, 'template'),
                                   'sensor.y_oben': ge(None, None), 'sensor.t_40': ge('d_trick', 'x'), 'sensor.t_80': ge('d_trick', 'x'),
                                   'sensor.b_soc': ge('d_akku', 'fronius'), 'sensor.b_w': ge('d_akku', 'fronius'), 'sensor.b_w2': ge('d_akku', 'modbus'), 'sensor.w_w': ge('d_wr', 'fronius'),
                                   'switch.s_a': ge('d_e1', 'eta'), 'switch.s_b': ge('', ''), 'sensor.kaputt_eintrag': 'kein Objekt'},
                      'geraete': {'d_e1': {'name': 'Kessel', 'hersteller': 'ETA', 'modell': None, 'ueber': None}, 'd_e2': {'name': 'Kessel', 'hersteller': 'ETA', 'modell': None, 'ueber': 'd_e1'},
                                  'd_klein': {'name': 'Klein'}, 'd_eins': {'name': 'Anton'}, 'd_roh': {'name': 'Roh'}, 'd_zwei': {'name': 'Alpha'}, 'd_trick': {'name': 'Zett'}, 'd_akku': {'name': 'Speicher', 'hersteller': 'BYD', 'modell': 'HV'}, 'd_wr': 'kein Objekt', 'd_za': {'name': 'Zaehler A'}}}
                json.dump(K6, open(os.path.join(td, 'katalog.json'), 'w'))
                if os.path.exists(os.path.join(td, 'anlage.json')):
                    os.remove(os.path.join(td, 'anlage.json'))
                neu_laden()
                v0, v6 = vorschlag(Z6), vorschlag(Z6, G6)
                _p6 = lambda L: sorted([{x: c[x] for x in ('entity', 'gruende', 'vermerk')} for c in L], key=lambda c: c['entity'])
                ck(sorted(v0) == sorted(v6) and all(_p6(v6[k]) == _p6(v0[k]) for k in v0)
                   and all([len(c['gruende']) for c in v6[k]] == [len(c['gruende']) for c in v0[k]] for k in v0) and all(set(c) - {'passt_nicht'} == {'entity', 'gruende', 'vermerk', 'vorbelegbar'} for k in v0 for c in v0[k]),
                   'V6/V9: mit geraete dieselben Kandidaten mit denselben Gruenden, anders nur innerhalb gleich vieler Gruende; ohne geraete keine neuen Felder')
                Z9 = {'sensor.a_oben': T6('Puffer oben'), 'sensor.b_oben': T6('Puffer oben'), 'sensor.b_mitte': T6('Puffer Mitte'), 'sensor.b_unten': T6('Puffer unten'),
                      'sensor.c_oben': T6('Alter Puffer oben Fuehler'), 'sensor.d_oben': T6('Puffer Pufferspeicher oben'), 'sensor.v_oben': T6('Puffer oben'),
                      'sensor.v_mitte': T6('Puffer Mitte'), 'sensor.v_unten': T6('Puffer unten'), 'sensor.e_oben': T6('Puffer obenauf')}
                G9 = {'entities': {'sensor.a_oben': ge('d_a', 'x'), 'sensor.b_oben': ge('d_b', 'x'), 'sensor.b_mitte': ge('d_b', 'x'), 'sensor.b_unten': ge('d_b', 'x'),
                                   'sensor.c_oben': ge('d_c', 'x'), 'sensor.d_oben': ge('d_d', 'x'), 'sensor.v_oben': ge(None, 'template'), 'sensor.v_mitte': ge(None, 'template'),
                                   'sensor.v_unten': ge(None, 'template'), 'sensor.e_oben': ge('d_e', 'x')}, 'geraete': {}}
                o9 = [c['entity'] for c in vorschlag(Z9)['p.oben']][:6]
                g9 = [c['entity'] for c in vorschlag(Z9, G9)['p.oben']][:6]
                ck(o9 == ['sensor.d_oben', 'sensor.a_oben', 'sensor.b_oben', 'sensor.c_oben', 'sensor.e_oben', 'sensor.v_oben'],
                   'V9: gleich viele Gruende -> zuerst die Deckung (Puffer Pufferspeicher oben: 3 Woerter), dann die Kennung; ein Wort, das nur mit einer Schreibweise beginnt, deckt (obenauf) %s' % o9)
                ck(g9 == ['sensor.d_oben', 'sensor.b_oben', 'sensor.a_oben', 'sensor.e_oben', 'sensor.v_oben', 'sensor.c_oben'],
                   'V9: mit Geraeten nach der Deckung die Stuetze (das Geraet traegt auch Mitte und unten), ein Fach ohne Geraet stuetzt nie %s' % g9)
                K10 = json.loads(json.dumps(K6)); K10['bausteine'] = {'st': {'text': 'Stellweg', 'rollen': ['a.soc', 'x.allein']}}
                K10['eintraege']['x.allein'] = dict(K10['eintraege']['x.allein'], adapter='st')
                json.dump(K10, open(os.path.join(td, 'katalog.json'), 'w'))
                json.dump({'zuordnung': {'a.soc': 'sensor.b_soc'}, 'bausteine': {'st': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                v10a = [x for x in pruefe() if x.startswith('Baustein st')]
                K10['adapter'] = {'st': {'text': 'S', 'platz': None, 'baustein': 'st'}}; json.dump(K10, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                v10b = [x for x in pruefe() if x.startswith('Baustein st')]
                json.dump({'zuordnung': {'a.soc': 'sensor.b_soc', 'x.allein': 'switch.s_a'}, 'bausteine': {'st': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                v10c = [x for x in pruefe() if x.startswith('Baustein st')]
                json.dump({'zuordnung': {'x.allein': 'switch.s_a'}, 'bausteine': {'st': True}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                v10d = [x for x in pruefe() if x.startswith('Baustein st')]
                ck(len(v10a) == 1 and v10b == [] and len(v10c) == 1 and 'x.allein' in v10c[0] and 'a.soc' not in v10c[0] and len(v10d) == 1 and 'a.soc' in v10d[0],
                   'V10: ohne adapter-Abschnitt wie V9; mit Stellwegen "aus, trotzdem zugeordnet" nur fuer Stellweg-Rollen; "an, nicht zugeordnet" fuer alle %s %s %s %s' % (v10a, v10b, v10c, v10d))
                json.dump(K6, open(os.path.join(td, 'katalog.json'), 'w'))
                if os.path.exists(os.path.join(td, 'anlage.json')):
                    os.remove(os.path.join(td, 'anlage.json'))
                neu_laden()
                ck(_deckung([['puffer', 'buffer'], ['oben']], _falte('Puffer Pufferspeicher oben')) == 3 and _deckung([['soc', 'state of charge']], _falte('State SOC soc2')) == 2
                   and _deckung([], _falte('Puffer')) == 0 and _deckung([['pv']], ' ') == 0,
                   'V9: _deckung -- unter 4 Zeichen nur das ganze Wort, eine Schreibweise aus mehreren Woertern mit ihrem ersten Wort')
                je = {c['entity']: (c['geraet'], c['integration']) for c in v6['p.oben']}
                ck(je['sensor.e1_oben'] == ('d_e1', 'eta') and je['sensor.v_oben'] == ('ohne:template', 'template') and je['sensor.y_oben'] == ('ohne:-', None) and je['sensor.nicht_im_auszug'] == ('ohne:-', None),
                   'V6: je Kandidat Geraet und Integration; ohne Geraet das Fach der Integration, ohne Registry-Eintrag ohne:- %s' % je)
                ck({c['entity']: c['geraet'] for c in v6['x.allein']} == {'switch.s_a': 'd_e1', 'switch.s_b': 'ohne:-'}, 'V6: ein leerer Text im Auszug ist kein Geraet und keine Integration')
                for kaputt in ({}, {'entities': {}}, {'geraete': {}}, {'entities': [], 'geraete': {}}, {'entities': {}, 'geraete': None}, 'text', 7):
                    for fn in (vorschlag, vorschlag_geraete):
                        try:
                            fn(Z6, kaputt); ck(False, 'V6: %s mit %r muss werfen' % (fn.__name__, kaputt))
                        except ValueError as x:
                            ck('kein Auszug' in str(x), 'V6: kein Auszug -> ValueError')
                T = teile()
                ck(sorted(T) == ['akku', 'eng', 'l.leer', 'puffer', 'x.allein', 'x.fremd', 'zaehler'] and T['puffer'] == {'text': 'Pufferspeicher', 'rollen': ['p.mitte', 'p.oben', 'p.unten']} and T['akku']['rollen'] == ['a.soc', 'a.w']
                   and T['x.allein'] == {'text': 'Schalter allein', 'rollen': ['x.allein']} and T['x.fremd']['rollen'] == ['x.fremd'],
                   'V6: teile() -- jede Rolle in genau einem Teil; ohne teil (oder mit unbekanntem) allein unter ihrem Schluessel; entfallende und eigene nicht %s' % T)
                ck(_paarung({'a': ['x', 'y'], 'b': ['x']}) == 2 and _paarung({'a': ['x'], 'b': ['x'], 'c': ['x']}) == 1 and _paarung({'a': [], 'b': ['x', 'y']}) == 1 and _paarung({}) == 0
                   and _paarung({'a': ['x', 'y'], 'b': ['x', 'y'], 'c': ['x', 'y']}) == 2 and _paarung({'a': ['x'], 'b': ['x', 'y'], 'c': ['y', 'z']}) == 3,
                   'V6: groesste Paarung -- eine Entity fuellt nur eine Rolle, eine Rolle weicht aus, wenn eine andere ihre Entity braucht')
                VG = vorschlag_geraete(Z6, G6)
                n_ = []; kern_ = globals()['_kandidaten_rechnen']   # VORSCHLAG_FLOTT_V1: im Block einmal gerechnet, jeder Aufrufer mit eigener Kopie, danach wieder frisch
                globals()['_kandidaten_rechnen'] = lambda *a: (n_.append(1), kern_(*a))[1]
                try:
                    with kandidaten_merken():
                        a1 = vorschlag(Z6, G6); a2 = vorschlag_geraete(Z6, G6)
                        for L_ in a1.values():
                            for c_ in L_:
                                c_['gruende'].append('fremd')
                        a3 = vorschlag(Z6, G6); eins_ = len(n_)
                        with kandidaten_merken():
                            a4 = vorschlag(Z6)
                        a5 = vorschlag({}, G6); drei_ = len(n_)
                        halt_ = any(x_[0] is Z6 and x_[1] is G6 for x_ in _MERKEN.d.values())   # gehalten, damit ihre id nicht neu vergeben wird
                        f_ = threading.Thread(target=lambda: vorschlag(Z6, G6)); f_.start(); f_.join(); faden_ = len(n_) - drei_
                    vorschlag(Z6, G6); vier_ = len(n_) - faden_
                    try:
                        with kandidaten_merken():
                            raise KeyError
                    except KeyError:
                        pass
                    leer_ = getattr(_MERKEN, 'd', None) is None; _MERKEN.d = None
                finally:
                    globals()['_kandidaten_rechnen'] = kern_
                ck((eins_, drei_, vier_) == (1, 3, 4), 'V39: im Block je (Zustaende, Geraete) einmal gerechnet, danach frisch %s' % ((eins_, drei_, vier_),))
                ck(a2 == VG and a3 == vorschlag(Z6, G6) and a4 == vorschlag(Z6) and not any(a5.values()) and a1 != a3, 'V39: gemerkt = frisch gerechnet, eine Aenderung am Ergebnis trifft nur den, der sie macht')
                ck(halt_ and faden_ == 1 and leer_, 'V39: Objekte gehalten, ein anderer Faden rechnet selbst, nach einer Ausnahme ist nichts gemerkt %s' % ((halt_, faden_, leer_),))
                n_ = []; uhr_ = [1000.0]; alt_ = (globals()['time'], list(_SUCHE))   # SUCHE_MERKEN_V1
                Z7_ = dict(Z6, **{'sensor.suche_soc': {'state': '55', 'attributes': {'friendly_name': 'Hausakku Ladestand', 'unit_of_measurement': '%', 'device_class': 'battery'}},
                                  'sensor.suche_w': {'state': '900', 'attributes': {'friendly_name': 'PV Leistung', 'unit_of_measurement': 'W', 'device_class': 'power'}}})
                neu_ = lambda e_, st_=None, **at_: dict(Z7_, **{e_: dict(Z7_[e_], state=Z7_[e_]['state'] if st_ is None else st_, attributes=dict(Z7_[e_]['attributes'], **at_))})

                def suche_(Z_, G_=G6, lange=SUCHE_S):
                    n0_ = len(n_)
                    with kandidaten_merken(lange=lange):
                        r_ = vorschlag(dict(Z_), json.loads(json.dumps(G_)))
                    return len(n_) - n0_, r_
                try:
                    globals()['_kandidaten_rechnen'] = lambda *a: (n_.append(1), kern_(*a))[1]
                    globals()['time'] = type('Uhr', (), {'monotonic': staticmethod(lambda: uhr_[0])}); _SUCHE.clear()
                    s_ = [suche_(Z7_), suche_(Z7_), suche_(neu_('sensor.suche_soc', '56')), suche_(neu_('sensor.suche_w', '-3')), suche_(Z7_, dict(G6, um='spaeter'))]
                    einzeln_ = lambda *a_: (_SUCHE.clear(), suche_(Z7_), suche_(*a_))[2]   # sonst verdraengt ein Fall den Fund, an dem sich der naechste misst
                    s2_ = {'Name': einzeln_(neu_('sensor.suche_soc', friendly_name='Auto Ladestand')), 'Einheit': einzeln_(neu_('sensor.suche_soc', unit_of_measurement='kWh')), 'ohne Wert': einzeln_(neu_('sensor.suche_soc', 'unavailable')), 'Leistung ohne Wert': einzeln_(neu_('sensor.suche_w', 'unavailable')),
                           'ausserhalb': einzeln_(neu_('sensor.suche_soc', '4711')), 'Text': einzeln_(neu_('sensor.suche_soc', 'voll')), 'neu': einzeln_(dict(Z7_, **{'sensor.suche_2': Z7_['sensor.suche_soc']}))}
                    f2_ = {'Name': neu_('sensor.suche_soc', friendly_name='Auto Ladestand'), 'ohne Wert': neu_('sensor.suche_soc', 'unavailable'), 'ausserhalb': neu_('sensor.suche_soc', '4711')}
                    f2_ = [x_ for x_, Z_ in f2_.items() if s2_[x_][1] != vorschlag(Z_, G6)]
                    s3_ = einzeln_(Z7_, dict(G6, geraete=dict(G6['geraete'], suche={'name': 'Neues Geraet'})))
                    _SUCHE.clear(); suche_(Z7_); uhr_[0] += SUCHE_S - 1; s4_ = suche_(neu_('sensor.suche_soc', '57'))[0]; uhr_[0] += 2
                    s5_ = (suche_(Z7_)[0], suche_(neu_('sensor.suche_soc', '57'))[0], suche_(neu_('sensor.suche_soc', '58'))[0], suche_(Z7_, lange=0)[0], len(_SUCHE) <= SUCHE_N)
                finally:
                    globals()['_kandidaten_rechnen'] = kern_; globals()['time'] = alt_[0]; _SUCHE[:] = alt_[1]
                ck([x_[0] for x_ in s_] == [1, 0, 0, 0, 0] and all(x_[1] == s_[0][1] for x_ in s_), 'SUCHE_MERKEN_V1: gleicher Inhalt oder nur andere Zahlen wird nicht neu gesucht %s' % [x_[0] for x_ in s_])
                ck(all(x_[0] == 1 for x_ in s2_.values()) and s3_[0] == 1 and not f2_, 'SUCHE_MERKEN_V1: anderer Name, andere Einheit, ohne Wert, ausserhalb des Bereichs, neues Geraet: sofort neu und richtig %s %s' % ({y_: x_[0] for y_, x_ in s2_.items()}, f2_))
                ck((s4_, s5_) == (0, (0, 1, 0, 1, True)), 'SUCHE_MERKEN_V1: nur andere Zahlen gelten hoechstens SUCHE_S ab der Rechnung, genau die gerechneten Zustaende weiter, ohne lange nie %s' % ((s4_, s5_),))
                ck([_trifft(w_, ' pv leistung heute ') for w_ in ('pv', 'leist', 'eistung', 'p', '', '=pv')] == [True, True, False, False, False, True]
                   and [_enthaelt(w_, ' pv leistung heute ') for w_ in ('eistung', '=eistung', '=leistung', 'v', 'pv leist', 'v leist', '', '*heut')] == [True, False, True, False, True, False, False, True], 'V39: Suchmuster')
                ck(sorted(VG) == sorted(T) and all(VG[t]['rollen'] == T[t]['rollen'] and VG[t]['text'] == T[t]['text'] for t in T), 'V6: je Teil ein Eintrag mit Text und Rollen')
                kurz = lambda t: [(x['geraet'], x['fuellt'], x['klasse'], x['hinweise']) for x in VG[t]['geraete']]
                ck(kurz('puffer') == [('d_e1', 3, 3, 6), ('d_e2', 3, 2, 6), ('d_roh', 3, 0, 0), ('d_klein', 2, 2, 4), ('d_zwei', 2, 2, 0), ('d_trick', 2, 2, 0), ('d_eins', 1, 1, 0),
                                       ('ohne:template', 3, 3, 6), ('ohne:-', 3, 3, 4), ('ohne:roh', 3, 0, 0), ('ohne:zwei', 2, 2, 0)],
                   'V6: erst die Geraete nach fuellt (drei ohne Klasse vor zwei mit), klasse, hinweise (Woerter vor dem Alphabet), Name; die Faecher ohne Geraet dahinter, auch mit vollen Zahlen, unter sich nach derselben Regel; ein Fuehler fuellt eine Rolle, nicht drei; eine Entity ohne Wert zaehlt mit, ein kaputter Eintrag im Auszug ist ohne Registry %s' % kurz('puffer'))
                ck(kurz('zaehler') == [('d_za', 1, 1, 0), ('d_zb', 1, 0, 0), ('ohne:-', 1, 0, 0)] and VG['zaehler']['geraete'][1]['art'] == 'geraet' and VG['zaehler']['geraete'][0]['integration'] == []
                   and {c['entity']: (c['geraet'], c['integration']) for c in v6['z.kwh']} == {'sensor.za': ('d_za', None), 'sensor.zb': ('d_zb', 'zaehl'), 'sensor.zc': ('ohne:-', None)},
                   'V6: klasse verlangt jede Klasse der Rolle (auch die Zaehlweise); eine Integration oder ein Geraet, die kein Text sind, gelten nicht; ein Geraet, das unter geraete fehlt, bleibt ein Geraet %s %s' % (kurz('zaehler'), v6['z.kwh']))
                ck(next(x for x in VG['puffer']['geraete'] if x['geraet'] == 'ohne:-')['integration'] == [] and VG['l.leer'] == {'text': 'nichts da', 'rollen': ['l.leer'], 'geraete': []},
                   'V6: das Fach ohne Registry nennt keine Integration (leere Liste, kein None); ein Teil ohne Kandidaten steht mit leerer Liste da %s' % VG['l.leer'])
                ck(list(v0) == sorted(v0) and list(v6) == sorted(v6) and list(VG) == sorted(VG), 'V6: Rollen und Teile stehen sortiert im Ergebnis %s' % list(VG))
                ck(vorschlag({'sensor.q': {'state': '5', 'attributes': {'unit_of_measurement': '\u00b0C', 'friendly_name': ['Puffer', 'oben']}}})['p.oben'][0]['gruende'] == [],
                   'V6: ein Anzeigename, der kein Text ist, gibt keinen Hinweis (Zweitpruefer e1011r)')
                ck(('d_trick', 2, 0, 0) in kurz('eng') and ('d_eins', 1, 0, 0) in kurz('eng') and ('d_klein', 2, 0, 0) in kurz('eng') and ('d_e1', 1, 0, 0) in kurz('eng') and ('d_e2', 2, 0, 0) in kurz('eng'), 'V6: zwei Rollen mit verschiedenem Bereich -- 40 fuellt die enge, 80 die weite (Paarung, nicht der Reihe nach); klasse zaehlt nur, was die Klasse traegt %s' % kurz('eng'))
                ck(kurz('akku') == [('d_akku', 2, 2, 0), ('d_wr', 1, 1, 0)], 'V6: eine Listen-Rolle zaehlt als eine Rolle; ein Geraet ohne Eintrag in geraete wirft nicht %s' % kurz('akku'))
                e1 = VG['puffer']['geraete'][0]; wr = VG['akku']['geraete'][1]; fa = next(x for x in VG['puffer']['geraete'] if x['geraet'] == 'ohne:template')
                ck({k: e1[k] for k in ('art', 'name', 'hersteller', 'modell', 'ueber', 'integration')} == {'art': 'geraet', 'name': 'Kessel', 'hersteller': 'ETA', 'modell': None, 'ueber': None, 'integration': ['eta']}
                   and VG['puffer']['geraete'][1]['ueber'] == 'd_e1' and wr['name'] is None and wr['art'] == 'geraet' and fa['art'] == 'fach' and fa['name'] is None and fa['integration'] == ['template']
                   and VG['akku']['geraete'][0]['integration'] == ['fronius', 'modbus'], 'V6: Name, Hersteller, Modell, ueber und die Integrationen als Tatsachen; ein Fach hat keinen Namen %s' % e1)
                ck(sorted(e1['rollen']) == ['p.mitte', 'p.oben', 'p.unten'] and [c['entity'] for c in e1['rollen']['p.oben']] == ['sensor.e1_oben', 'sensor.e1_mitte', 'sensor.e1_unten']
                   and e1['rollen']['p.oben'] == [c for c in v6['p.oben'] if c['geraet'] == 'd_e1'], 'V6: je Geraet die Kandidaten je Rolle wie vorschlag(), nur die des Geraets %s' % e1['rollen']['p.oben'])
                ck(kurz('x.allein') == [('d_e1', 1, 1, 0), ('ohne:-', 1, 1, 0)] and not any(x['geraet'] == 'ohne:eigen' or 'sensor.eigen_v' in str(x['rollen']) for t in VG for x in VG[t]['geraete']),
                   'V6: eine Rolle allein ist ihr eigener Teil; ein fester Name ist auch hier kein Kandidat %s' % kurz('x.allein'))
                json.dump({'zuordnung': {'p.oben': 'sensor.k_oben', 'a.w': ['sensor.w_w']}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(vorschlag_geraete(Z6, G6) == VG and vorschlag(Z6, G6) == v6, 'V6: mit Standort (echte Zuordnung auf ein hinteres Geraet) derselbe Vorschlag')
                ck(pruefe_hinweise() == ['x.fremd: teil \'gibt_es_nicht\' steht nicht unter teile'], 'V6: pruefe_hinweise meldet einen unbekannten Teil %s' % pruefe_hinweise())
                K6b = json.loads(json.dumps(K6)); del K6b['eintraege']['x.fremd']
                K6b['eintraege']['aus.v']['teil'] = 'puffer'; K6b['eintraege']['x.allein']['teil'] = 7
                K6b['teile'].update({'leer': {'text': 'keine Rolle'}, 'ohne_text': {}, 'p.oben': {'text': 'heisst wie ein Schluessel'}, 'kein_objekt': 'x'})
                K6b['eintraege']['p.unten']['teil'] = 'ohne_text'; K6b['eintraege']['m.a']['teil'] = 'kein_objekt'
                json.dump(K6b, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                ck(pruefe_hinweise() == ['aus.v: teil nur fuer die Gruppe rolle', 'x.allein: teil 7 steht nicht unter teile', 'teile kein_objekt: ohne text', 'teile leer: keine Rolle nennt ihn',
                                         'teile ohne_text: ohne text', "teile 'p.oben': kein eigener Name (leer oder gleich einem Schluessel)"], 'V6: pruefe_hinweise findet kaputte teil/teile %s' % pruefe_hinweise())
                ck(pruefe_alles() == pruefe() + pruefe_hinweise() and len(pruefe_alles()) >= 6, 'V6: --pruefe zeigt auch die Fehler der Hinweis- und Teil-Felder %s' % len(pruefe_alles()))
                ck(sorted(teile()) == ['akku', 'eng', 'l.leer', 'm.a', 'ohne_text', 'puffer', 'x.allein', 'zaehler'] and teile()['puffer']['rollen'] == ['p.mitte', 'p.oben'] and teile()['ohne_text'] == {'text': '', 'rollen': ['p.unten']} and teile()['eng']['rollen'] == ['m.b'],
                   'V6: ein kaputter Teil wirft nicht -- ohne Objekt steht seine Rolle allein, ohne Text bleibt er ein Teil (gemeldet) %s' % sorted(teile()))
                K6c = json.loads(json.dumps(K6)); K6c['teile'] = ['puffer']
                json.dump(K6c, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                ck(pruefe_hinweise()[0] == "teile: ['puffer'] statt {name: {text}}" and sorted(teile()) == sorted(k for k, e in K6['eintraege'].items() if e['gruppe'] == 'rolle' and 'entfaellt' not in e),
                   'V6: teile ohne Objekt -- gemeldet, jede Rolle allein %s' % pruefe_hinweise()[:1])
                K6d = json.loads(json.dumps(K6)); del K6d['teile']
                for e in K6d['eintraege'].values():
                    e.pop('teil', None)
                json.dump(K6d, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
                ck(pruefe_hinweise() == [] and len(teile()) == 11 and vorschlag(Z6) == v0, 'V6: ein Katalog ohne teile (V11) ist gueltig -- jede Rolle allein, der Vorschlag derselbe %s' % pruefe_hinweise())
                ck(pruefe() == [], 'V6: pruefe() kennt teil und teile nicht (unveraendert) %s' % pruefe())
            except Exception as x:   # ein Selbsttest faellt, statt abzustuerzen
                ck(False, 'V6: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:160]))
            try:   # ANLAGE_V7: der Standort als Liste von Dingen
                K7 = {'version': 'T7', 'eintraege': {
                    'akku.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '%', 'pflicht': True, 'text': 'Hausakku, Ladezustand', 'art': 'stromspeicher', 'platz': 'hausakku', 'feld': 'soc'},
                    'akku.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': False, 'text': 'Hausakku, Leistung', 'art': 'stromspeicher', 'platz': 'hausakku', 'feld': 'w'},
                    'd2.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '%', 'pflicht': False, 'text': 'Zusatzakku, Ladezustand', 'art': 'stromspeicher', 'platz': 'zusatzakku', 'feld': 'soc'},
                    'pv.zaehler': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': None, 'pflicht': False, 'liste': True, 'text': 'PV je Zaehler', 'art': 'quelle', 'platz': 'pv', 'feld': 'zaehler'},
                    'pv.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'pflicht': True, 'text': 'PV-Leistung', 'art': 'quelle', 'platz': 'pv', 'feld': 'w'},
                    'regler.x': {'gruppe': 'eigen', 'eid': 'input_number.x', 'text': 'x'}},
                    'bausteine': {'d2': {'text': 'Zusatzakku', 'rollen': ['d2.soc']}},
                    'arten': {'quelle': {'text': 'liefert Strom', 'kern': True, 'felder': {'w': {'einheit': 'W', 'text': 'Leistung'}, 'zaehler': {'einheit': None, 'text': 'Zaehler', 'liste': True}}},
                              'stromspeicher': {'text': 'speichert Strom', 'kern': True, 'felder': {'soc': {'einheit': '%', 'text': 'Ladezustand'}, 'w': {'einheit': 'W', 'text': 'Leistung'}}},
                              'verbraucher': {'text': 'zieht Strom', 'kern': True, 'felder': {}}},
                    'plaetze': {'pv': {'art': 'quelle', 'text': 'PV-Anlage'}, 'hausakku': {'art': 'stromspeicher', 'text': 'Hausakku'}, 'zusatzakku': {'art': 'stromspeicher', 'text': 'Zusatzakku'}}}
                json.dump(K7, open(os.path.join(td, 'katalog.json'), 'w'))
                D7 = [{'id': 'dach_sued', 'art': 'quelle', 'platz': 'pv', 'text': 'Sued', 'rollen': {'w': 'sensor.pv_w', 'zaehler': ['sensor.z1']}},
                      {'id': 'dach_ost', 'art': 'quelle', 'platz': 'pv', 'rollen': {'zaehler': ['sensor.z2', 'sensor.z3']}},
                      {'id': 'akku', 'art': 'stromspeicher', 'platz': 'hausakku', 'rollen': {'soc': 'sensor.soc'}, 'kennwerte': {'kap_kwh': 10}},
                      {'id': 'akku_keller', 'art': 'stromspeicher', 'platz': None, 'rollen': {'soc': 'sensor.soc_keller'}}]

                def s7(dinge_, **mehr):
                    json.dump(dict({'dinge': dinge_, 'bausteine': {'d2': False}}, **mehr), open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()

                def wirft(fn, art_):
                    try:
                        fn()
                    except art_ as x:
                        return str(x) or type(x).__name__
                    except Exception as x:
                        return ''
                    return ''
                s7(D7)
                ck(ent('akku.soc') == 'sensor.soc' and ent('pv.w') == 'sensor.pv_w' and liste('pv.zaehler') == ['sensor.z1', 'sensor.z2', 'sensor.z3'] and ent('regler.x') == 'input_number.x',
                   'V7: die Zuordnung kommt aus den Dingen (Einzel-Rolle, Listen-Rolle aus zwei Dingen in ihrer Reihenfolge, eigen wie bisher)')
                ck('akku.w' in wirft(lambda: ent('akku.w'), RolleFehlt) and 'd2.soc' in wirft(lambda: ent('d2.soc'), RolleFehlt), 'V7: ein Feld, das kein Ding traegt -> RolleFehlt')
                ck(standort()['zuordnung'] == {'akku.soc': 'sensor.soc', 'pv.w': 'sensor.pv_w', 'pv.zaehler': ['sensor.z1', 'sensor.z2', 'sensor.z3']} and pruefe() == [] and hat('d2') is False,
                   'V7: standort() traegt die gebildete Zuordnung, pruefe gut, Baustein wie bisher %s' % pruefe())
                ck([d['id'] for d in dinge()] == ['dach_sued', 'dach_ost', 'akku', 'akku_keller'] and [d['id'] for d in dinge('stromspeicher')] == ['akku', 'akku_keller']
                   and dinge('verbraucher') == [] and dinge('stromspeicher')[0]['kennwerte'] == {'kap_kwh': 10} and dinge()[3]['platz'] is None and dinge()[1]['text'] == '',
                   'V7: dinge() in der Reihenfolge des Standorts, je Art, mit Kennwerten; das Ding ohne Platz steht darin')
                ck(hat_art('quelle') is True and hat_art('stromspeicher') is True and hat_art('verbraucher') is False and hat_platz('hausakku') is True and hat_platz('zusatzakku') is False,
                   'V7: hat_art / hat_platz')
                ck('waermepumpe' in wirft(lambda: hat_art('waermepumpe'), KeyError) and 'keller' in wirft(lambda: hat_platz('keller'), KeyError) and 'x' in wirft(lambda: dinge('x'), KeyError),
                   'V7: unbekannte Art, unbekannter Platz -> KeyError (Programmierfehler)')
                dinge()[0]['rollen']['w'] = 'sensor.fremd'; ck(ent('pv.w') == 'sensor.pv_w' and dinge()[0]['rollen']['w'] == 'sensor.pv_w', 'V7: dinge() gibt Kopien')
                # Pflicht je Ding: ohne Ding am Platz fehlt nichts; mit Ding ohne die Pflicht-Rolle fehlt sie
                s7([D7[2]])
                ck(pruefe() == [] and hat_art('quelle') is False and 'pv.w' in wirft(lambda: ent('pv.w'), RolleFehlt), 'V7: ein Standort ohne PV ist gueltig (Pflicht je Ding) %s' % pruefe())
                s7([D7[1], D7[2]])
                ck(pruefe() == ['pv.w: keine Zuordnung'], 'V7: ein Ding am Platz ohne seine Pflicht-Rolle -> keine Zuordnung %s' % pruefe())
                K7['bausteine']['paar'] = {'text': 'zwei Plaetze', 'rollen': ['d2.soc', 'akku.w']}; json.dump(K7, open(os.path.join(td, 'katalog.json'), 'w'))
                json.dump({'dinge': [{'id': 'z', 'art': 'stromspeicher', 'platz': 'zusatzakku', 'rollen': {'soc': 'sensor.zs'}}], 'bausteine': {'d2': True, 'paar': True}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe() == [], 'V7: Baustein an -- die Rolle an einem Platz ohne Ding fehlt nicht (Pflicht je Ding) %s' % pruefe())
                json.dump({'dinge': [{'id': 'z', 'art': 'stromspeicher', 'platz': 'zusatzakku', 'rollen': {'soc': 'sensor.zs'}}, D7[2]], 'bausteine': {'d2': True, 'paar': True}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe() == ['Baustein paar an: Rolle akku.w nicht zugeordnet'], 'V7: Baustein an -- mit Ding am Platz fehlt die Rolle %s' % pruefe())
                json.dump({'dinge': [D7[2]], 'bausteine': {'d2': True, 'paar': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe() == ['Baustein d2 an: Rolle d2.soc nicht zugeordnet'], 'V7: Baustein an ohne eine einzige seiner Rollen -> gemeldet %s' % pruefe())
                del K7['bausteine']['paar']; json.dump(K7, open(os.path.join(td, 'katalog.json'), 'w'))
                s7([]); ck(pruefe() == [] and dinge() == [] and hat_art('stromspeicher') is False, 'V7: ein Standort ohne ein einziges Ding ist gueltig %s' % pruefe())
                # gestoerte Standorte: pruefe meldet, dinge()/hat_art()/hat_platz() werfen, ent() der betroffenen Rolle wirft RolleFehlt
                for name, kaputt, text, weg in (
                        ('Ding ohne Art', dict(D7[2], art=None), 'Ding akku: Art None steht nicht im Katalog', 'akku.soc'),
                        ('unbekannte Art', dict(D7[2], art='akku'), "Ding akku: Art 'akku' steht nicht im Katalog", 'akku.soc'),
                        ('Platz einer anderen Art', dict(D7[2], platz='pv'), 'Ding akku: Platz pv gehoert zur Art quelle, nicht stromspeicher', 'akku.soc'),
                        ('unbekannter Platz', dict(D7[2], platz='keller'), "Ding akku: Platz 'keller' steht nicht im Katalog", 'akku.soc'),
                        ('ohne id', dict(D7[2], id=''), 'Ding #3: ohne id', 'akku.soc'),
                        ('Schluessel verschrieben', dict({k_: v_ for k_, v_ in D7[2].items() if k_ != 'platz'}, plaz='hausakku'), 'Ding akku: unbekannte Schluessel plaz (erlaubt: id, art, platz, text, rollen, kennwerte, stellweg, geraet)', 'akku.soc'),   # ANLAGE_V21: geraet erlaubt
                        ('platz fehlt', {k_: v_ for k_, v_ in D7[2].items() if k_ != 'platz'}, 'Ding akku: platz fehlt (ein Ding ohne Platz traegt ausdruecklich platz null)', 'akku.soc'),
                        ('rollen keine Zuordnung', dict(D7[2], rollen=['sensor.soc']), 'Ding akku: rollen list statt {feld: entity_id}', 'akku.soc'),
                        ('kennwerte kaputt', dict(D7[2], kennwerte=[1]), 'Ding akku: kennwerte list statt {name: wert}', 'akku.soc'),
                        ('kein Objekt', 'akku', 'Ding #3: str statt {id, art, rollen}', 'akku.soc')):
                    s7([D7[0], D7[1], kaputt]); p = pruefe()
                    ck(text in p and 'dinge fehlerhaft' in wirft(dinge, ValueError) and 'dinge fehlerhaft' in wirft(lambda: hat_art('quelle'), ValueError)
                       and 'dinge fehlerhaft' in wirft(lambda: hat_platz('hausakku'), ValueError) and weg in wirft(lambda: ent(weg), RolleFehlt) and ent('pv.w') == 'sensor.pv_w',
                       'V7 gestoert (%s): pruefe meldet, dinge/hat_art/hat_platz werfen, die Rolle fehlt, die uebrigen gelten %s' % (name, p))
                s7(D7 + [{'id': 'akku2', 'art': 'stromspeicher', 'platz': 'hausakku', 'rollen': {'soc': 'sensor.soc2'}}]); p = pruefe()
                ck('Rolle akku.soc in zwei Dingen (akku, akku2) -- sie gilt in keinem' in p and 'akku.soc' in wirft(lambda: ent('akku.soc'), RolleFehlt)
                   and 'dinge fehlerhaft' in wirft(dinge, ValueError) and 'akku.soc: keine Zuordnung' in p,
                   'V7 gestoert (Rolle in zwei Dingen): gilt in keinem, pruefe meldet beide Namen %s' % p)
                s7(D7 + [{'id': 'akku', 'art': 'stromspeicher', 'rollen': {}}]); ck('Ding akku: id doppelt' in pruefe(), 'V7 gestoert: id doppelt %s' % pruefe())
                s7([D7[0], dict(D7[2], rollen={'soc': 'sensor.soc', 'temperatur': 'sensor.t'})]); p = pruefe()
                ck(p == ["Ding akku: Feld 'temperatur' kennt der Katalog fuer die Art stromspeicher nicht"] and ent('akku.soc') == 'sensor.soc', 'V7 gestoert: Feld ohne Katalog (die uebrigen Felder des Dings gelten) %s' % p)
                s7([D7[0], {'id': 'z', 'art': 'stromspeicher', 'platz': 'zusatzakku', 'rollen': {'w': 'sensor.zw'}}]); p = pruefe()
                ck(p == ['Ding z: Feld w hat am Platz zusatzakku keinen Schluessel (kein Leser)'], 'V7 gestoert: Feld am Platz ohne Schluessel %s' % p)
                s7([D7[0], D7[2]], zuordnung={'akku.soc': 'sensor.alt', 'akku.w': 'sensor.alt_w'}); p = pruefe()
                ck(p == ['zuordnung neben dinge: die Zuordnung gilt nicht (eine Wahrheit: die Dinge)'] and ent('akku.soc') == 'sensor.soc' and 'akku.w' in wirft(lambda: ent('akku.w'), RolleFehlt),
                   'V7: zuordnung neben dinge -- gemeldet, es gelten die Dinge %s' % p)
                s7({'akku': {}}); p = pruefe()
                ck(p[0] == 'dinge: dict statt [{id, art, rollen}, ...]' and 'dinge fehlerhaft' in wirft(dinge, ValueError) and 'pv.w' in wirft(lambda: ent('pv.w'), RolleFehlt), 'V7 gestoert: dinge keine Liste %s' % p)
                json.dump({'Dinge': [], 'bausteine': {}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck('weder dinge noch zuordnung' in wirft(dinge, ValueError) and 'weder dinge noch zuordnung' in wirft(lambda: hat_platz('hausakku'), ValueError), 'V7: ein Standort ohne dinge und ohne zuordnung wirft in dinge() und hat_platz()')
                s7([D7[0], dict(D7[2], rollen={'soc': ['sensor.soc']})]); p = pruefe()
                ck(any('akku.soc' in x and 'keine entity_id' in x for x in p), 'V7: eine Liste an einer Einzel-Rolle meldet pruefe() wie bisher %s' % p)
                s7([dict(D7[0], rollen={'w': 'sensor.pv_w', 'zaehler': 'sensor.z1'})]); p = pruefe()
                ck(p == ["pv.zaehler: 'sensor.z1' ist keine Liste (Listen-Rolle)"] and 'pv.zaehler' in wirft(lambda: liste('pv.zaehler'), RolleFehlt), 'V7: ein Einzelwert an einer Listen-Rolle meldet pruefe() wie bisher %s' % p)
                s7([dict(D7[0], rollen={'w': 'sensor.pv_w', 'zaehler': ['sensor.z1']}), dict(D7[1], rollen={'zaehler': 'sensor.z2'})]); p = pruefe()
                ck('Rolle pv.zaehler in zwei Dingen (dach_sued, dach_ost) -- sie gilt in keinem' in p, 'V7: Liste und Einzelwert an derselben Listen-Rolle -> in zwei Dingen %s' % p)
                # der alte Standort (zuordnung) gilt weiter; dinge() bildet die Dinge daraus; der Weg hin und zurueck ist gleich
                Zalt = {'akku.soc': 'sensor.soc', 'pv.w': 'sensor.pv_w', 'pv.zaehler': ['sensor.z1', 'sensor.z2']}
                json.dump({'zuordnung': Zalt, 'bausteine': {'d2': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                Dalt = dinge()
                ck(pruefe() == [] and [(d['id'], d['art'], d['platz'], d['rollen']) for d in Dalt] == [('pv', 'quelle', 'pv', {'w': 'sensor.pv_w', 'zaehler': ['sensor.z1', 'sensor.z2']}),
                   ('hausakku', 'stromspeicher', 'hausakku', {'soc': 'sensor.soc'})] and Dalt[0]['text'] == 'PV-Anlage' and hat_art('quelle') and hat_platz('hausakku') and not hat_platz('zusatzakku'),
                   'V7: ein Standort mit zuordnung -- dinge() je Platz, in der Reihenfolge des Katalogs %s' % Dalt)
                s7(Dalt); ck(standort()['zuordnung'] == Zalt and pruefe() == [] and dinge() == Dalt, 'V7: Zuordnung -> Dinge -> Zuordnung ist gleich')
                json.dump({'zuordnung': dict(Zalt, **{'pv.w': None}), 'bausteine': {'d2': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe() == ['pv.w: keine Zuordnung'], 'V7: beim Standort mit zuordnung bleibt Pflicht wie V6 (ohne Ruecksicht auf Dinge) %s' % pruefe())
                # pruefe_arten: der gute Katalog, dann je Fehler einer
                s7(D7); ck(pruefe_arten() == [] and pruefe_alles() == [], 'V7: pruefe_arten gut %s' % pruefe_arten())
                K7b = json.loads(json.dumps(K7))
                K7b['eintraege']['akku.w']['feld'] = 'soc'; K7b['eintraege']['d2.soc']['art'] = 'quelle'; del K7b['eintraege']['pv.w']['platz']; K7b['eintraege']['regler.x']['art'] = 'quelle'
                K7b['eintraege']['pv.zaehler']['einheit'] = 'kWh'; K7b['plaetze']['leer'] = {'art': 'verbraucher', 'text': 'leer'}; K7b['plaetze']['ohne'] = {'art': 'nix', 'text': 'x'}
                K7b['arten']['verbraucher']['felder']['w'] = {'einheit': 'W', 'text': 'Leistung'}; K7b['arten']['kaputt'] = {'text': ''}
                json.dump(K7b, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden(); pa = pruefe_arten()
                ck(pa == ['arten kaputt: ohne text', "plaetze ohne: Art 'nix' steht nicht unter arten", "akku.w: einheit 'W', das Feld soc der Art stromspeicher nennt '%'", 'akku.soc und akku.w: dasselbe Feld soc am Platz hausakku',
                          'd2.soc: platz zusatzakku gehoert zur Art stromspeicher, die Rolle nennt quelle', 'pv.w: ohne platz',
                          "pv.zaehler: einheit 'kWh', das Feld zaehler der Art quelle nennt None", 'regler.x: art nur fuer die Gruppe rolle',
                          'plaetze leer: keine Rolle nennt ihn', 'plaetze zusatzakku: keine Rolle nennt ihn', 'arten quelle Feld w: keine Rolle nennt es', 'arten stromspeicher Feld w: keine Rolle nennt es',
                          'arten verbraucher Feld w: keine Rolle nennt es'], 'V7: pruefe_arten findet kaputte arten/plaetze/art/platz/feld %s' % pa)
                ck(pruefe_alles() == pruefe() + pruefe_hinweise() + pruefe_arten() and len(pruefe_alles()) >= 12, 'V7: --pruefe zeigt auch pruefe_arten')
                K7c = json.loads(json.dumps(K7)); del K7c['arten']; del K7c['plaetze']
                for e in K7c['eintraege'].values():
                    for x in ('art', 'platz', 'feld'):
                        e.pop(x, None)
                json.dump(K7c, open(os.path.join(td, 'katalog.json'), 'w'))
                json.dump({'zuordnung': Zalt, 'bausteine': {'d2': False}}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe_arten() == [] and pruefe() == [] and dinge() == [] and ent('akku.soc') == 'sensor.soc' and 'quelle' in wirft(lambda: hat_art('quelle'), KeyError),
                   'V7: ein Katalog ohne arten (V12) ist gueltig -- keine Dinge, hat_art kennt keine Art, ent wie V6')
                s7(D7); p = pruefe()
                ck(any("Art 'quelle' steht nicht im Katalog" in x for x in p) and 'akku.soc' in wirft(lambda: ent('akku.soc'), RolleFehlt),
                   'V7: dinge an einem Katalog ohne arten -- jedes Ding gemeldet, keine Rolle zugeordnet (nie still) %s' % p[:2])
                json.dump(K, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
            except Exception as x:   # ein Selbsttest faellt, statt abzustuerzen
                ck(False, 'V7: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:200]))
            try:   # ANLAGE_V8: umkehren je Rolle und Entwurf-Sperre
                K8 = {'version': 'T8', 'eintraege': {
                    'netz.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'art': 'quelle', 'platz': 'netz', 'feld': 'w', 'text': 'Netz'},
                    'pv.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'art': 'quelle', 'platz': 'pv', 'feld': 'w', 'pflicht': False, 'text': 'PV'},
                    'pv.ac_w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'art': 'quelle', 'platz': 'pv', 'feld': 'ac_w', 'liste': True, 'pflicht': False, 'text': 'WR'},
                    'auto.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kW', 'art': 'stromspeicher', 'platz': 'auto', 'feld': 'w', 'pflicht': False, 'text': 'Auto'},
                    'akku.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '%', 'art': 'stromspeicher', 'platz': 'hausakku', 'feld': 'soc', 'pflicht': False, 'text': 'SoC'},
                    'akku.lade_w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'art': 'stromspeicher', 'platz': 'hausakku', 'feld': 'lade_w', 'pflicht': False, 'text': 'Laden'},
                    'aus.x': {'gruppe': 'eigen', 'eid': 'sensor.x'}},
                    'arten': {'quelle': {'felder': {'w': {'einheit': 'W'}, 'ac_w': {'einheit': 'W', 'liste': True}}},
                              'stromspeicher': {'felder': {'w': {'einheit': 'kW'}, 'soc': {'einheit': '%'}, 'lade_w': {'einheit': 'W'}}}},
                    'plaetze': {'netz': {'art': 'quelle'}, 'pv': {'art': 'quelle'}, 'auto': {'art': 'stromspeicher'}, 'hausakku': {'art': 'stromspeicher'}}}
                json.dump(K8, open(os.path.join(td, 'katalog.json'), 'w'))
                D8 = [{'id': 'netz', 'art': 'quelle', 'platz': 'netz', 'rollen': {'w': 'sensor.netz'}},
                      {'id': 'pv', 'art': 'quelle', 'platz': 'pv', 'rollen': {'w': 'sensor.pv', 'ac_w': ['sensor.wr1', 'sensor.wr2']}},
                      {'id': 'akku', 'art': 'stromspeicher', 'platz': 'hausakku', 'rollen': {'soc': 'sensor.soc', 'lade_w': 'sensor.lade'}}]

                def s8(**mehr):
                    json.dump(dict({'dinge': D8}, **mehr), open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                s8()
                Z8 = {'sensor.netz': {'state': '480', 'attributes': {}}, 'sensor.wr1': {'state': '-1500.5'}, 'sensor.wr2': {'state': 'unavailable'},
                      'sensor.pv': {'state': '200'}, 'sensor.soc': {'state': '50'}}
                H8 = {'sensor.netz': [(1, '480'), (2, 'unknown')], 'sensor.lade': [(1, '10', {'a': 1})]}
                ck(umkehren() == [] and faktor('netz.w') == 1 and umkehr_eids() == frozenset() and umkehren_zustaende(Z8) is Z8 and umkehren_reihen(H8) is H8
                   and umkehren_zustand('sensor.netz', Z8['sensor.netz']) is Z8['sensor.netz'] and umkehren_reihe('sensor.netz', H8['sensor.netz']) is H8['sensor.netz'],
                   'V8: ohne umkehren -- Faktor 1, dieselben Objekte (alt = neu)')
                frei_alt = globals()['UMKEHREN_FREI']; globals()['UMKEHREN_FREI'] = UMKEHRBAR   # der Mechanismus fuer alle Leser-Rollen; frei ist heute nur wp.el_w (unten)
                s8(umkehren=['netz.w', 'pv.ac_w', 'akku.lade_w'])
                Z8b = umkehren_zustaende(Z8)
                ck(pruefe() == [] and faktor('netz.w') == -1 and faktor('pv.w') == 1 and umkehr_eids() == {'sensor.netz', 'sensor.wr1', 'sensor.wr2', 'sensor.lade'},
                   'V8: umkehren gut -- Faktor -1 an netz.w, Liste je Element %s' % pruefe())
                ck(Z8b['sensor.netz']['state'] == '-480.0' and Z8b['sensor.wr1']['state'] == '1500.5' and Z8b['sensor.wr2']['state'] == 'unavailable'
                   and Z8b['sensor.pv'] is Z8['sensor.pv'] and Z8['sensor.netz']['state'] == '480' and Z8b['sensor.netz']['attributes'] == {},
                   'V8: Zustaende -- Zahl gedreht, Text bleibt, fremde Entity unberuehrt, das Original unveraendert %s' % Z8b)
                H8b = umkehren_reihen(H8)
                ck(H8b['sensor.netz'] == [(1, '-480.0'), (2, 'unknown')] and H8b['sensor.lade'] == [(1, '-10.0', {'a': 1})] and H8['sensor.netz'][0][1] == '480'
                   and umkehren_reihe('sensor.netz', [(5, 3.0)]) == [(5, -3.0)] and umkehren_zustand('sensor.netz', {'state': 7}) == {'state': -7},
                   'V8: Reihen mit 2 und 3 Feldern, Zahl und Text %s' % H8b)
                ck(kehre('nan') == 'nan' and kehre(True) is True and kehre(None) is None and kehre('-0') == '0.0' and kehre(float('inf')) == float('inf'),
                   'V8: kehre -- nicht endlich, bool, None bleiben')
                globals()['UMKEHREN_FREI'] = frei_alt
                ck(UMKEHREN_FREI == ('wp.el_w',) and set(UMKEHREN_FREI) <= set(UMKEHRBAR), 'V8: heute frei nur wp.el_w (HA liest die anderen roh)')
                for u_, w_ in ((['netz.w'], 'noch nicht frei'), (['pv.w'], 'einseitig'), (['auto.w'], 'kein Leser'), (['akku.soc'], 'Einheit'), (['aus.x'], 'keine Rolle'), (['gibt.es_nicht'], 'nicht im Katalog'),
                               (['netz.w', 'netz.w'], 'doppelt'), ('netz.w', 'statt'), ([3], 'kein Schluessel')):
                    s8(umkehren=u_)
                    ck(any(w_ in x for x in pruefe()) and w_ in wirft(lambda: umkehr_eids(), ValueError) and w_ in wirft(lambda: faktor('netz.w'), ValueError),
                       'V8: umkehren %r -> pruefe meldet, faktor und umkehr_eids werfen (%s)' % (u_, pruefe()[:1]))
                json.dump({'dinge': [d for d in D8 if d['id'] != 'akku'] + [{'id': 'akku', 'art': 'stromspeicher', 'platz': 'hausakku', 'rollen': {'soc': 'sensor.soc'}}],
                           'umkehren': ['akku.lade_w']}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                globals()['UMKEHREN_FREI'] = UMKEHRBAR
                ck(any('ohne Zuordnung' in x for x in pruefe()), 'V8: umkehren einer Rolle ohne Zuordnung -> Fehler')
                globals()['UMKEHREN_FREI'] = frei_alt
                ck('Schluessel' in wirft(lambda: faktor('tipp.fehler'), KeyError), 'V8: faktor mit unbekanntem Schluessel -> KeyError')
                s8(Umkehren=['netz.w'])
                ck(any('unbekannter Schluessel Umkehren' in x for x in pruefe()), 'V8: vertippter Schluessel im Standort -> pruefe meldet %s' % pruefe()[:1])
                s8(entwurf=True)
                ck(pruefe() == [ENTWURF_TEXT] and 'Entwurf' in wirft(lambda: dinge(), ValueError) and 'Entwurf' in wirft(lambda: hat_platz('netz'), ValueError)
                   and 'Entwurf' in wirft(lambda: ent('netz.w'), ValueError) and 'Entwurf' in wirft(lambda: liste('pv.ac_w'), ValueError),
                   'V8: Entwurf-Sperre -- pruefe meldet, dinge und hat_platz werfen %s' % pruefe()[:1])
                s8(entwurf=False)
                ck(ENTWURF_TEXT not in pruefe() and len(dinge()) == 3, 'V8: "entwurf": false ist kein Entwurf')
                json.dump({'zuordnung': {'netz.w': 'sensor.netz'}, 'entwurf': True}, open(os.path.join(td, 'anlage.json'), 'w')); neu_laden()
                ck(pruefe() == [ENTWURF_TEXT] and 'Entwurf' in wirft(lambda: ent('netz.w'), ValueError) and 'Entwurf' in wirft(lambda: dinge(), ValueError),
                   'V8: Entwurf in der alten Form (zuordnung) -> pruefe meldet, ent und dinge werfen')
                json.dump(K, open(os.path.join(td, 'katalog.json'), 'w')); neu_laden()
            except Exception as x:   # ein Selbsttest faellt, statt abzustuerzen
                ck(False, 'V8: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:200]))
            os.remove(os.path.join(td, 'katalog.json')); neu_laden()
            try:
                ent('regler.x'); ck(False, 'fehlender Katalog muss werfen')
            except FileNotFoundError as x:
                ck('katalog.json fehlt' in str(x), 'fehlender Katalog: klare Meldung')
        finally:
            if alt is None:
                os.environ.pop('ANLAGE_DIR', None)
            else:
                os.environ['ANLAGE_DIR'] = alt
            neu_laden()
    # der echte Standort (falls vorhanden): gueltig
    if os.path.isfile(os.path.join(ordner(), 'katalog.json')):
        p = pruefe(); ck(p == [], 'Standort %s gueltig %s' % (ordner(), p[:3]))
        p = pruefe_hinweise(); ck(p == [], 'Katalog %s: Hinweis-Felder gueltig %s' % (ordner(), p[:3]))
        p = pruefe_arten(); ck(p == [], 'Katalog %s: arten, plaetze, art/platz/feld gueltig %s' % (ordner(), p[:3]))
        try:   # ANLAGE_V7: die Dinge des Standorts sind lesbar, und aus ihnen entsteht dieselbe Zuordnung noch einmal
            D = dinge(); ck(all(isinstance(d.get('id'), str) for d in D), 'Standort %s: dinge() lesbar (%d)' % (ordner(), len(D)))
            if _arten():
                Z = standort().get('zuordnung') or {}; D2 = dinge_aus_zuordnung(Z); Z2, D3, f3 = _dinge_lesen({'dinge': D2})
                ck(f3 == [] and D3 == D2 and all(Z.get(k) == w for k, w in Z2.items()) and len(Z2) == len([k for k in Z if Z[k] is not None]),
                   'Standort %s: Zuordnung -> Dinge -> Zuordnung bleibt gleich (%d von %d) %s' % (ordner(), len(Z2), len(Z), f3[:2]))
        except Exception as x:
            ck(False, 'Standort %s: dinge() wirft %s: %s' % (ordner(), type(x).__name__, str(x)[:160]))
    if os.path.isfile(os.path.join(ordner(), 'katalog.json')) and isinstance(katalog().get('adapter'), dict):   # ANLAGE_V11 am echten Katalog, in einer Kopie
        import shutil as _sh, tempfile as _tf
        alt11 = os.environ.get('ANLAGE_DIR'); td11 = _tf.mkdtemp(prefix='anlage_v11_')
        try:
            KK = json.loads(json.dumps(katalog())); SG = _lade('anlage.json')
            SG = json.loads(json.dumps(SG)) if isinstance(SG, dict) and 'dinge' in SG else None
            S0 = ohne_geraete(SG, KK) if SG is not None else None   # ANLAGE_V21: die Proben V11-V20 am Standort ohne Geraete (so stand er vor V21); mit Geraeten: V21 unten
            os.environ['ANLAGE_DIR'] = td11
            def s11(S, K_=None):
                json.dump(K_ or KK, open(os.path.join(td11, 'katalog.json'), 'w')); json.dump(S, open(os.path.join(td11, 'anlage.json'), 'w')); neu_laden()
            if S0 is not None:
                s11(S0); p0 = pruefe()
                e0 = next((w for d in S0['dinge'] if d.get('platz') for w in (d.get('rollen') or {}).values() if isinstance(w, str)), None)
                S1 = json.loads(json.dumps(S0)); S1['dinge'].append({'id': 'v11_doppel', 'art': 'verbraucher', 'platz': None, 'text': 'x', 'rollen': {'w': e0}, 'kennwerte': {}})
                s11(S1); ck(any('Ding v11_doppel/w: dieselbe Entity' in x for x in pruefe()) and len(pruefe()) == len(p0) + 1, 'V11: Geraet ohne Platz mit der Entity einer Rolle -> ein Befund')
                S2 = json.loads(json.dumps(S0)); S2['dinge'].append({'id': 'v11_bin', 'art': 'verbraucher', 'platz': None, 'text': 'x', 'rollen': {'w': 'binary_sensor.v11_x'}, 'kennwerte': {}})
                s11(S2); ck(len(pruefe()) == len(p0) + 1 and 'Ding v11_bin/w: binary_sensor.v11_x nicht aus sensor' in pruefe(), 'V11: Leistung eines Geraets nicht aus sensor -> Befund %s' % pruefe()[-1:])
                S3 = json.loads(json.dumps(S0)); S3['dinge'].append({'id': 'v11_ok', 'art': 'verbraucher', 'platz': None, 'text': 'x', 'rollen': {'w': 'sensor.v11_neu'}, 'kennwerte': {}})
                s11(S3); ck(pruefe() == p0, 'V11: ein neues Geraet ohne Platz ist kein Befund')
                K2 = json.loads(json.dumps(KK)); a_ = sorted(K2['adapter'])[0]; K2['adapter'][a_]['platz'] = 'gibt_es_nicht'
                s11(S0, K2); ck(any(x.startswith('Stellweg %s:' % a_) for x in pruefe()), 'V11: Stellweg ohne Platz des Katalogs -> Befund')
                K3 = json.loads(json.dumps(KK)); r_ = sorted(k for k, e in K3['eintraege'].items() if e.get('adapter'))[0]; K3['eintraege'][r_]['adapter'] = 'gibt_es_nicht'
                s11(S0, K3); ck(any(x.startswith('Rolle %s: Stellweg' % r_) for x in pruefe()), 'V11: Rolle an einem unbekannten Stellweg -> Befund')
                if (KK.get('adapter') or {}).get('hausakku', {}).get('baustein') == 'hausakku' and (S0.get('bausteine') or {}).get('hausakku') is True:   # ANLAGE_V12
                    S4 = json.loads(json.dumps(S0)); S4['dinge'] = [d for d in S4['dinge'] if d.get('platz') != 'hausakku']
                    s11(S4); ck('Baustein hausakku an: kein Ding am Platz hausakku (Stellweg hausakku)' in pruefe(), 'V12: Stellweg ohne Rolle an, Platz leer -> Befund')
                    S5 = json.loads(json.dumps(S4)); S5['bausteine']['hausakku'] = False
                    s11(S5); ck(not any('Baustein hausakku' in x for x in pruefe()), 'V12: Stellweg ohne Rolle aus, Platz leer -> kein Befund')
                    S6 = json.loads(json.dumps(S0)); S6['bausteine']['hausakku'] = False
                    s11(S6); ck(pruefe() == p0, 'V12: Stellweg ohne Rolle aus, Ding da -> kein Befund (nur gemessen) %s' % pruefe()[:2])
                    S7 = json.loads(json.dumps(S0)); del S7['bausteine']['hausakku']
                    s11(S7); ck('Baustein hausakku: im Standort nicht erklaert (true/false)' in pruefe(), 'V12: Baustein hausakku nicht erklaert -> Befund')
                    S8 = json.loads(json.dumps(S0)); S8['bausteine']['hausakku'] = 1
                    s11(S8); ck('Baustein hausakku: 1 statt true/false' in pruefe() and not any('kein Ding am Platz' in x for x in pruefe()), 'V12: Baustein 1 statt true -> nur dieser Befund')
                ab_ = sorted(k for k, e in KK['eintraege'].items() if e.get('gruppe') == 'ableitung')[:2]   # ANLAGE_V13
                s11(S0); ck(ohne_vorlage() == [], 'V13: Referenzstandort ohne Eintrag ohne_vorlage -> [] %s' % ohne_vorlage())
                S9 = json.loads(json.dumps(S0)); S9['ohne_vorlage'] = ab_
                s11(S9); ck(ohne_vorlage() == ab_ and pruefe() == p0, 'V13: ohne_vorlage mit zwei Vorlagen -> gueltig, kein Befund %s' % pruefe()[-1:])
                for w_, tag_ in ((ab_ + ab_[:1], 'doppelt'), (['netz.w'], 'eine Rolle'), (['gibt.es_nicht'], 'unbekannt'), ('akku.floor_wp', 'keine Liste'), ([3], 'keine Kennung')):
                    S10 = json.loads(json.dumps(S0)); S10['ohne_vorlage'] = w_
                    s11(S10); _w_ = None
                    try:
                        ohne_vorlage()
                    except ValueError as x_:
                        _w_ = str(x_)
                    ck(_w_ is not None and len(pruefe()) == len(p0) + 1 and any(x.startswith('ohne_vorlage ') for x in pruefe()), 'V13: ohne_vorlage %s -> wirft und ein Befund' % tag_)
                if isinstance(KK.get('stellwege'), dict):   # ANLAGE_V14 STELLER_V1
                    def wirft14(S_, name_='hausakku', K_=None):
                        s11(S_, K_)
                        try:
                            stellweg(name_)
                        except (ValueError, KeyError) as x_:
                            return type(x_).__name__
                        return None
                    T0 = json.loads(json.dumps(S0)); T0.pop('stellwege', None)
                    s11(T0); ck(pruefe() == p0, 'V14: Standort ohne stellwege -> kein neuer Befund %s' % pruefe()[-1:])
                    ck(stellwege() == sorted(KK['stellwege']) and set(KK.get('adapter') or {}) <= set(stellwege()) and 'ladeziel' in stellwege(), 'V14: Namen = adapter plus ladeziel')
                    for n_ in stellwege():
                        r_ = stellweg(n_); x_ = KK['stellwege'][n_]
                        lf_ = hat(x_['baustein']) if x_.get('baustein') else hat_platz(x_['platz'])
                        ck(sorted(r_) == ['name', 'normal', 'platz', 'schutz', 'steller'] and r_['name'] == n_ and r_['platz'] == x_['platz']
                           and r_['steller'] == (x_['vorgabe'] if lf_ else 'niemand') and sorted(r_['normal']) == ['text', 'wort', 'zusatz']
                           and [s_['name'] for s_ in r_['schutz']] == [s_['name'] for s_ in x_['schutz']], 'V14: %s ohne Eintrag -> Vorgabe bzw. niemand, Form STELLER_V1' % n_)
                    r_ = stellweg('d2'); r_['normal']['zusatz']['x'] = 1; r_['schutz'].append(1)
                    ck('x' not in stellweg('d2')['normal']['zusatz'] and 1 not in stellweg('d2')['schutz'], 'V14: stellweg() gibt Kopien')
                    if (T0.get('bausteine') or {}).get('hausakku') is True and (T0.get('bausteine') or {}).get('auto') is True:
                        T1 = json.loads(json.dumps(T0)); T1['bausteine']['hausakku'] = False
                        s11(T1); ck(stellweg('hausakku')['steller'] == 'niemand' and stellweg('ladeziel')['steller'] == 'niemand' and pruefe() == p0, 'V14: Baustein hausakku aus -> niemand, kein Befund')
                        T2 = json.loads(json.dumps(T0)); T2['stellwege'] = {'hausakku': ['eigen', 'evcc']}
                        ck(wirft14(T2) == 'ValueError' and len(pruefe()) == len(p0) + 1 and any('2 Steller' in x for x in pruefe()), 'V14: zwei Steller -> wirft und ein Befund')
                        for w_ in ('jeder', '', None, 3, True, 'Eigen'):
                            T3 = json.loads(json.dumps(T0)); T3['stellwege'] = {'hausakku': w_}
                            ck(wirft14(T3) == 'ValueError' and len(pruefe()) == len(p0) + 1 and any('unbekannt' in x for x in pruefe()), 'V14: Steller %r -> wirft und ein Befund' % (w_,))
                        T4 = json.loads(json.dumps(T0)); T4['stellwege'] = {'auto': 'ha_profil'}   # ANLAGE_V26: eigen ist am Stellweg auto jetzt moeglich
                        if (KK['stellwege'].get('auto') or {}).get('eigen_gewaehlt') is True:   # ANLAGE_V26 LADEPUNKTE_V1
                            s11(T0); ck(not any(x.startswith('Stellweg auto:') for x in pruefe()) and stellweg('auto')['steller'] == 'evcc', 'V26: Stellweg auto, Vorgabe evcc -- kein Befund zwei Steller (%s)' % [x for x in pruefe() if 'auto' in x])
                            T4e = json.loads(json.dumps(T0)); T4e['stellwege'] = {'auto': 'eigen'}
                            s11(T4e); ck(stellweg('auto')['steller'] == 'eigen' and pruefe() == p0, 'V26: Steller eigen am Stellweg auto gueltig (%s)' % pruefe()[-1:])
                        ck(wirft14(T4, 'auto') == 'ValueError' and any('hier nicht moeglich' in x for x in pruefe()), 'V14: Steller, den der Stellweg nicht kennt -> wirft und Befund')
                        if isinstance((KK['stellwege'].get('sg_ready') or {}).get('allein'), dict):   # ALLEIN_V1 (EVCC_WAERME_V1)
                            def t_al(netz, auto=True):
                                T_ = json.loads(json.dumps(T0)); T_['stellwege'] = {'sg_ready': 'evcc'}; T_.setdefault('ziele', {})['netz_fuer_wp'] = netz
                                T_.setdefault('bausteine', {})['auto'] = auto
                                s11(T_)
                                return [x for x in pruefe() if x.startswith('Stellweg sg_ready:')]
                            r_ = t_al('grundbedarf')
                            ck(stellweg('sg_ready')['steller'] == 'evcc' and r_ == [], 'ALLEIN_V1: evcc an sg_ready mit Ziel grundbedarf -> kein Befund, auch nicht zwei Steller (%s)' % r_)
                            ck(t_al('nach_preis') == [], 'ALLEIN_V1: nach_preis -> kein Befund')
                            r_ = t_al('nie')
                            ck(len(r_) == 1 and 'nur mit Ziel netz_fuer_wp' in r_[0] and 'nicht sperren' in r_[0], 'ALLEIN_V1: Ziel nie -> Befund (%s)' % r_)
                            r_ = t_al('grundbedarf', False)
                            ck(len(r_) == 1 and 'Baustein auto aus' in r_[0], 'ALLEIN_V1: ohne evcc (Baustein auto aus) -> Befund (%s)' % r_)
                            T_h = json.loads(json.dumps(T0)); T_h['stellwege'] = {'sg_ready': 'ha_profil'}; T_h.setdefault('ziele', {})['netz_fuer_wp'] = 'nie'
                            s11(T_h); ck(not any('nur mit Ziel' in x for x in pruefe()), 'ALLEIN_V1: die Bedingung gilt nur fuer evcc, nicht fuer ha_profil')
                            s11(T0)
                        T5 = json.loads(json.dumps(T0)); T5['stellwege'] = {'gibt_es_nicht': 'eigen'}
                        s11(T5); ck(pruefe() == p0 + ['Stellweg gibt_es_nicht: nicht im Katalog'] or 'Stellweg gibt_es_nicht: nicht im Katalog' in pruefe() and len(pruefe()) == len(p0) + 1, 'V14: unbekannter Stellweg am Standort -> Befund')
                        ck(wirft14(T0, 'gibt_es_nicht') == 'KeyError', 'V14: stellweg(unbekannt) -> KeyError')
                        T6 = json.loads(json.dumps(T0)); T6['stellwege'] = {'hausakku': 'evcc'}
                        s11(T6); ck(stellweg('hausakku')['steller'] == 'evcc' and len(pruefe()) == len(p0) + 1 and any('zwei Steller' in x for x in pruefe()), 'V14: evcc am Hausakku bei Baustein an -> Befund zwei Steller')
                        T7 = json.loads(json.dumps(T6)); T7['bausteine']['hausakku'] = False; T7['stellwege']['ladeziel'] = 'evcc'
                        s11(T7); ck(pruefe() == p0 and stellweg('ladeziel')['steller'] == 'evcc', 'V14: evcc am Hausakku, Baustein aus, evcc da -> gueltig %s' % pruefe()[-1:])
                        T8 = json.loads(json.dumps(T7)); T8['bausteine']['auto'] = False
                        s11(T8); ck([x for x in pruefe() if x not in p0 and x.startswith('Stellweg')] == [] and stellweg('hausakku')['steller'] == stellweg('ladeziel')['steller'] == 'evcc', 'EVCC_AKKU_ALLEIN_V1: evcc am Hausakku ohne Baustein auto -> gueltig %s' % [x for x in pruefe() if x not in p0][:3])
                        T8['stellwege']['evcc_rahmen'] = 'evcc'; T8['stellwege']['sg_ready'] = 'evcc'; T8.setdefault('ziele', {})['netz_fuer_wp'] = 'grundbedarf'
                        s11(T8); ck(sorted(x.split(':')[0] for x in pruefe() if 'Steller evcc, aber Baustein auto aus' in x) == ['Stellweg evcc_rahmen', 'Stellweg sg_ready'], 'V14: evcc ohne Baustein auto -> Befund an Rahmen und Waermepumpe, nie am Hausakku %s' % [x for x in pruefe() if x not in p0][:3])
                        T9 = json.loads(json.dumps(T0)); T9['bausteine']['hausakku'] = False; T9['stellwege'] = {'hausakku': 'eigen'}
                        s11(T9); ck(len(pruefe()) == len(p0) + 1 and any('Steller eigen, aber Baustein hausakku aus' in x for x in pruefe()), 'V14: eigen bei Baustein aus -> Befund')
                        T10 = json.loads(json.dumps(T0)); T10['stellwege'] = 'eigen'
                        ck(wirft14(T10) == 'ValueError' and any(x.startswith('stellwege: ') for x in pruefe()), 'V14: stellwege kein Objekt -> wirft und Befund')
                        T11 = json.loads(json.dumps(T0)); T11['dinge'] = [d_ for d_ in T11['dinge'] if d_.get('platz') != 'nebengebaeude']
                        s11(T11); ck(stellweg('heizkurve_ng')['steller'] == 'niemand' and stellweg('heizkurve')['steller'] == 'eigen', 'V14: Stellweg ohne Baustein: Ding am Platz entscheidet')
                        T12 = json.loads(json.dumps(T11)); T12['stellwege'] = {'heizkurve_ng': 'eigen'}
                        s11(T12); ck(any('Steller eigen, aber kein Ding am Platz nebengebaeude' in x for x in pruefe()), 'V14: eigen ohne Ding am Platz -> Befund')
                        for feld_, wert_, tag_ in (('steller', ['eigen'], 'ohne niemand'), ('steller', ['eigen', 'wer', 'niemand'], 'fremder Steller'), ('vorgabe', 'niemand', 'Vorgabe niemand'),
                                                   ('normal', {'wort': 'frei'}, 'Normal ohne Text'), ('schutz', [{'name': 'a', 'text': 't'}, {'name': 'a', 'text': 't'}], 'Schutz doppelt'),
                                                   ('platz', 'gibt_es_nicht', 'Platz'), ('baustein', 'gibt_es_nicht', 'Baustein'), ('baustein', None, 'Baustein anders als in adapter'), ('adapter', 'd2', 'falscher adapter')):
                            K14 = json.loads(json.dumps(KK)); K14['stellwege']['hausakku'][feld_] = wert_
                            s11(T0, K14); ck(sum(1 for x in pruefe() if x.startswith('Stellweg hausakku:')) == 1, 'V14: Katalog-Fehler %s -> ein Befund %s' % (tag_, [x for x in pruefe() if x not in p0][:2]))
                        K15 = json.loads(json.dumps(KK)); del K15['stellwege']['sg_ready']
                        s11(T0, K15); ck(any('sg_ready: steht in adapter, aber nicht in stellwege' in x for x in pruefe()), 'V14: Stellweg in adapter ohne stellwege -> Befund')
                        T13 = json.loads(json.dumps(T0)); T13['stellwege'] = {'sg_ready': 'ha_profil'}
                        s11(T13); ck(len(pruefe()) == len(p0) + 1 and any('aber ein Ding am Platz waermepumpe' in x and 'zwei Steller' in x for x in pruefe()), 'V14: fremder Steller ohne Baustein, Ding am Platz -> Befund zwei Steller')
                        s11(S0); ck(pruefe() == p0, 'V14: der Standort selbst ohne neuen Befund')
                KW15 = ((KK.get('plaetze') or {}).get('netz') or {}).get('kennwerte')
                if isinstance(KW15, dict) and (KK['eintraege'].get('preis.tibber') or {}).get('ersatz_kennwert') and any(d_.get('platz') == 'netz' for d_ in S0['dinge']):   # ANLAGE_V15
                    def nd15(S_):
                        return next(d_ for d_ in S_['dinge'] if d_.get('platz') == 'netz')
                    def kp15(S_):
                        return json.loads(json.dumps(S_))
                    def kw15(S_, platz_='netz', name_='bezug_ct_kwh', K_=None):
                        s11(S_, K_)
                        try:
                            return kennwert(platz_, name_)
                        except (KeyError, ValueError) as x_:
                            return type(x_).__name__
                    s11(S0); ck(pruefe() == p0 and kw15(S0) is None, 'V15: Referenzstandort ohne Kennwert -> kein neuer Befund, kennwert() None')
                    U1 = kp15(S0); nd15(U1)['kennwerte'].update(bezug_ct_kwh=31.5, einspeisung_ct_kwh=8, grundlast_w=450, jahresverbrauch_kwh=4000)
                    s11(U1); ck(pruefe() == p0 and kw15(U1) == 31.5 and kw15(U1, name_='grundlast_w') == 450.0 and type(kw15(U1, name_='einspeisung_ct_kwh')) is float,
                                'V15: vier gueltige Kennwerte am Platz netz -> kein Befund, Zahlen als float')
                    for n_, w_ in (('bezug_ct_kwh', 4.99), ('bezug_ct_kwh', 200.01), ('bezug_ct_kwh', 0.3), ('bezug_ct_kwh', '30'), ('bezug_ct_kwh', True), ('bezug_ct_kwh', None),
                                   ('bezug_ct_kwh', [30]), ('bezug_ct_kwh', float('inf')), ('einspeisung_ct_kwh', -0.1), ('einspeisung_ct_kwh', 50.1), ('grundlast_w', 49), ('jahresverbrauch_kwh', 50001)):
                        U2 = kp15(S0); nd15(U2)['kennwerte'][n_] = w_
                        s11(U2); p_ = pruefe()
                        ck(len(p_) == len(p0) + 1 and any(x.startswith('Ding %s: Kennwert %s = ' % (nd15(U2)['id'], n_)) for x in p_) and kw15(U2, name_=n_) == 'ValueError',
                           'V15: %s = %r -> ein Befund, kennwert() wirft %s' % (n_, w_, [x for x in p_ if x not in p0][:1]))
                    for n_, w_ in (('bezug_ct_kwh', 5), ('bezug_ct_kwh', 200), ('einspeisung_ct_kwh', 0), ('einspeisung_ct_kwh', 50), ('grundlast_w', 50), ('jahresverbrauch_kwh', 50000)):
                        U3 = kp15(S0); nd15(U3)['kennwerte'][n_] = w_
                        s11(U3); ck(pruefe() == p0 and kw15(U3, name_=n_) == float(w_), 'V15: Grenze %s = %r gilt' % (n_, w_))
                    U4 = kp15(S0); nd15(U4)['kennwerte']['bezug_eur_kwh'] = 0.3
                    s11(U4); ck(len(pruefe()) == len(p0) + 1 and any('Kennwert bezug_eur_kwh kennt der Katalog hier nicht' in x for x in pruefe()) and kw15(U4, name_='bezug_eur_kwh') == 'KeyError',
                                'V15: unbekannter Kennwert -> ein Befund, kennwert() KeyError')
                    W15 = 'preis.tibber: keine Zuordnung und kein Kennwert bezug_ct_kwh am Platz netz -- weder dynamischer Preis noch fester Tarif'
                    U5 = kp15(S0); nd15(U5)['rollen'].pop('preise', None); nd15(U5)['kennwerte']['bezug_ct_kwh'] = 30
                    s11(U5); ck(pruefe() == p0, 'V15: ohne Tibber mit festem Tarif -> kein Befund (der Kennwert ersetzt die Pflicht-Rolle) %s' % [x for x in pruefe() if x not in p0][:1])
                    U6 = kp15(S0); nd15(U6)['rollen'].pop('preise', None)
                    s11(U6); ck(len(pruefe()) == len(p0) + 1 and W15 in pruefe(), 'V15: weder Tibber noch Tarif -> der eine Befund im Klartext %s' % [x for x in pruefe() if x not in p0][:1])
                    U7 = kp15(U6); nd15(U7)['kennwerte']['bezug_ct_kwh'] = 0.3
                    s11(U7); ck(len(pruefe()) == len(p0) + 2 and W15 in pruefe(), 'V15: ohne Tibber, Tarif kaputt -> zwei Befunde (der Wert und weder noch)')
                    U8 = kp15(S0); nd15(U8)['kennwerte']['bezug_ct_kwh'] = 30
                    U8['dinge'].append({'id': 'v15_netz2', 'art': nd15(S0)['art'], 'platz': 'netz', 'text': 'zweites Ding am Platz netz', 'rollen': {}, 'kennwerte': {'bezug_ct_kwh': 31}})
                    s11(U8); ck(len(pruefe()) == len(p0) + 1 and 'Kennwert bezug_ct_kwh steht an 2 Dingen am Platz netz' in pruefe() and kw15(U8) == 'ValueError',
                                'V15: derselbe Kennwert an zwei Dingen am Platz -> Befund, kennwert() wirft')
                    U9 = kp15(S0); dp_ = next((d_ for d_ in U9['dinge'] if d_.get('platz') and not isinstance(_plaetze().get(d_['platz'], {}).get('kennwerte'), dict)), None)
                    if dp_ is not None:
                        dp_['kennwerte']['irgendwas_v15'] = 'frei'
                        s11(U9); ck(pruefe() == p0 and kw15(U9, platz_=dp_['platz'], name_='irgendwas_v15') == 'KeyError', 'V15: Kennwerte an einem Platz ohne Liste bleiben frei (kein Befund), kennwert() KeyError')
                    ck(kw15(S0, platz_='gibt_es_nicht', name_='x') == 'KeyError', 'V15: kennwert() am unbekannten Platz -> KeyError')
                    U10 = kp15(U1); U10['entwurf'] = True
                    ck(kw15(U10) == 'ValueError', 'V15: kennwert() am Entwurf -> ValueError')
                    for tag_, aend_, n_ in (('kennwerte keine Liste', lambda K_: K_['plaetze']['netz'].update(kennwerte=['bezug_ct_kwh']), 2),
                                            ('Bereich verkehrt', lambda K_: K_['plaetze']['netz']['kennwerte']['bezug_ct_kwh'].update(bereich=[200, 5]), 1),
                                            ('ohne einheit', lambda K_: K_['plaetze']['netz']['kennwerte']['grundlast_w'].pop('einheit'), 1),
                                            ('fremdes Feld', lambda K_: K_['plaetze']['netz']['kennwerte']['grundlast_w'].update(vorgabe=450), 1),
                                            ('ersatz_kennwert unbekannt', lambda K_: K_['eintraege']['preis.tibber'].update(ersatz_kennwert='gibt_es'), 1)):
                        K15 = json.loads(json.dumps(KK)); aend_(K15)
                        s11(S0, K15); ck(len(pruefe()) == len(p0) + n_, 'V15: Katalog %s -> %d Befund(e) %s' % (tag_, n_, [x for x in pruefe() if x not in p0][:2]))
                    K16 = json.loads(json.dumps(KK)); del K16['plaetze']['netz']['kennwerte']; del K16['eintraege']['preis.tibber']['ersatz_kennwert']
                    s11(U1, K16); ck(pruefe() == p0 and kw15(U1, K_=K16) == 'KeyError', 'V15: Katalog ohne Liste (V21) -> Kennwerte frei, kein Befund; kennwert() KeyError')
                    s11(S0); ck(pruefe() == p0, 'V15: der Standort selbst ohne neuen Befund')
                    KW16 = ((KK.get('plaetze') or {}).get('waermepumpe') or {}).get('kennwerte')   # ANLAGE_V16: Wort-Kennwerte (Katalog V24)
                    if isinstance(KW16, dict) and isinstance(KW16.get('speicher'), dict) and all(any(d_.get('platz') == p_ for d_ in S0['dinge']) for p_ in ('waermepumpe', 'haus', 'warmwasser')):
                        def nd16(S_, p_):
                            return next(d_ for d_ in S_['dinge'] if d_.get('platz') == p_)
                        V1 = kp15(S0); nd16(V1, 'waermepumpe')['kennwerte'].update(cop=3.5, aufnahme_kw=2.0, min_lauf_min=60, fuehrung='plan', speicher='haus')
                        nd16(V1, 'haus')['kennwerte'].update(verlust_kw_k=0.2, raum_max_c=23, fuehrung='masse'); nd16(V1, 'warmwasser')['kennwerte'].update(ww_max_c=55)
                        s11(V1); ck(pruefe() == p0 and kw15(V1, 'waermepumpe', 'cop') == 3.5 and kw15(V1, 'haus', 'raum_max_c') == 23.0 and kw15(V1, 'waermepumpe', 'speicher') == 'KeyError'
                                    and kw15(V1, 'haus', 'fuehrung') == 'KeyError', 'V16: Zahl- und Wort-Kennwerte an Waermepumpe, Haus, Warmwasser -> kein Befund; kennwert() eines Worts KeyError')
                        for kw_, soll_ in (({}, {'normal': 22.0, 'min': 20.5, 'angabe': (False, False)}), ({'raum_soll_c': 21}, {'normal': 21.0, 'min': 19.5, 'angabe': (True, False)}), ({'raum_min_c': 19}, {'normal': 22.0, 'min': 19.0, 'angabe': (False, True)}),
                                           ({'raum_min_c': 21.5}, {'normal': 22.0, 'min': 21.5, 'angabe': (False, True)}), ({'raum_min_c': 23}, {'normal': 23.0, 'min': 23.0, 'angabe': (False, True)}), ({'raum_soll_c': 23, 'raum_min_c': 20}, {'normal': 23.0, 'min': 20.0, 'angabe': (True, True)}), ({'raum_soll_c': 20, 'raum_min_c': 21}, {'normal': 20.0, 'min': 20.0, 'angabe': (True, True)})):   # HAUS_WUNSCH_V1
                            VW = kp15(S0); nd16(VW, 'haus')['kennwerte'].update(kw_); s11(VW); ck(pruefe() == p0 and haus_wunsch() == soll_, 'HAUS_WUNSCH_V1: %s -> %s (%s)' % (kw_, soll_, haus_wunsch()))
                        for p_, n_, w_ in (('waermepumpe', 'cop', 1.4), ('haus', 'raum_soll_c', 25), ('haus', 'raum_min_c', 14.5), ('waermepumpe', 'cop', 7.01), ('waermepumpe', 'aufnahme_kw', 0.2), ('waermepumpe', 'speicher', 3), ('waermepumpe', 'speicher', ''),
                                           ('waermepumpe', 'fuehrung', None), ('haus', 'raum_max_c', 30), ('haus', 'verlust_kw_k', 6), ('warmwasser', 'ww_max_c', '55'), ('warmwasser', 'ww_max_c', 39)):
                            V2 = kp15(S0); nd16(V2, p_)['kennwerte'][n_] = w_
                            s11(V2); p_2 = pruefe()
                            ck(len(p_2) == len(p0) + 1 and any(('Kennwert %s = ' % n_) in x for x in p_2), 'V16: %s %s = %r -> ein Befund %s' % (p_, n_, w_, [x for x in p_2 if x not in p0][:1]))
                        for w_, gut_ in (([['22:00', '06:00']], True), ([], True), ([['22:00', '06:00'], ['13:00', '15:00']], True), ([['06:00', '02:00']], True), ([['06:00', '02:15']], False), ([['22:00', '22:00']], False),
                                         ([['22', '06:00']], False), (['22:00', '06:00'], False), ('22:00-06:00', False), (8, False), (None, False)):   # RUHE_V1
                            V2 = kp15(S0); nd16(V2, 'waermepumpe')['kennwerte']['ruhe'] = w_; s11(V2); p_2 = [x for x in pruefe() if x not in p0]
                            ck((p_2 == []) if gut_ else (len(p_2) == 1 and 'Kennwert ruhe' in p_2[0]), 'RUHE_V1: ruhe %r -> %s' % (w_, p_2[:1]))
                            o_, ob_ = merge_app(V1, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {'waermepumpe': {'ruhe': w_}}})
                            ck((nd16(o_, 'waermepumpe')['kennwerte'].get('ruhe') == (w_ or None) and not any('ruhe' in x for x in ob_)) if gut_ else any('Kennwert ruhe' in x for x in ob_) and 'ruhe' not in nd16(o_, 'waermepumpe')['kennwerte'], 'RUHE_V1: Overlay %r -> %s' % (w_, ob_[:1]))
                        ck(kw15(V1, 'waermepumpe', 'ruhe') == 'KeyError', 'RUHE_V1: Zeiten sind keine Zahl')
                        V3 = kp15(S0); nd16(V3, 'haus')['kennwerte']['raum_quatsch_c'] = 18
                        s11(V3); ck(len(pruefe()) == len(p0) + 1 and any('Kennwert raum_quatsch_c kennt der Katalog hier nicht' in x for x in pruefe()), 'V16: unbekannter Kennwert am Haus -> ein Befund')
                        for tag_, aend_ in (('wort ohne Text', lambda K_: K_['plaetze']['waermepumpe']['kennwerte']['speicher'].pop('text')),
                                            ('ohne bereich und ohne wort', lambda K_: K_['plaetze']['waermepumpe']['kennwerte']['speicher'].pop('wort')),
                                            ('RUHE_V1: wort und zeiten zugleich', lambda K_: K_['plaetze']['waermepumpe']['kennwerte']['speicher'].update(zeiten=True)),
                                            ('wort und bereich zugleich', lambda K_: K_['plaetze']['waermepumpe']['kennwerte']['speicher'].update(bereich=[0, 1])),
                                            ('wort nicht true', lambda K_: K_['plaetze']['waermepumpe']['kennwerte']['speicher'].update(wort='ja'))):
                            K17 = json.loads(json.dumps(KK)); aend_(K17)
                            s11(S0, K17); ck(len(pruefe()) == len(p0) + 1, 'V16: Katalog %s -> ein Befund %s' % (tag_, [x for x in pruefe() if x not in p0][:1]))
                        s11(S0); ck(pruefe() == p0, 'V16: der Standort selbst ohne neuen Befund')
                if (KK['eintraege'].get('pv.prognose_rest_kwh') or {}).get('ersatz_eintrag') and all(any(d_.get('platz') == p_ for d_ in S0['dinge']) for p_ in ('pv', 'waermepumpe', 'puffer')):   # ANLAGE_V17
                    def nd17(S_, p_):
                        return next(d_ for d_ in S_['dinge'] if d_.get('platz') == p_)
                    def ohne17(*felder, platz='pv', weg=()):
                        V_ = json.loads(json.dumps(S0))
                        for f_ in felder:
                            nd17(V_, platz)['rollen'].pop(f_, None)
                        V_['dinge'] = [d_ for d_ in V_['dinge'] if d_.get('platz') not in weg]
                        return V_
                    W17 = 'pv.prognose_heute_kwh: keine Zuordnung und kein Ersatz pv.prognose_heute_daecher_kwh'
                    s11(S0); ck(pruefe() == p0, 'V17: Referenzstandort (alle Summen zugeordnet, Puffer da) ohne neuen Befund')
                    s11(ohne17('prognose_rest_kwh')); ck(pruefe() == p0, 'V17: ohne pv.prognose_rest_kwh -> kein Befund (Ersatz: die Stundenprognose der 48-h-Reihe) %s' % pruefe()[:1])
                    s11(ohne17('prognose_heute_kwh')); ck(pruefe() == p0, 'V17: ohne pv.prognose_heute_kwh, Liste je Dach da -> kein Befund %s' % pruefe()[:1])
                    s11(ohne17('prognose_heute_kwh', 'prognose_rest_kwh')); ck(pruefe() == p0, 'V17: nur die Liste je Dach -> kein Befund %s' % pruefe()[:1])
                    s11(ohne17('prognose_heute_kwh', 'prognose_heute_je_dach_kwh')); ck(pruefe() == p0, 'ERSATZ_WEITER_V1: weder Summe noch Liste -> kein Befund (Ersatz: die Stundenprognose) %s' % pruefe()[:1])
                    globals()['ERSATZ_WEITER'] = False
                    neu_laden(); ck(len(pruefe()) == len(p0) + 1 and W17 in pruefe(), 'V17: weder Summe noch Liste, ERSATZ_WEITER aus -> der eine Befund im Klartext %s' % pruefe()[:1])
                    V17 = ohne17('prognose_heute_kwh'); nd17(V17, 'pv')['rollen']['prognose_heute_je_dach_kwh'] = []
                    s11(V17); ck(W17 in pruefe(), 'V17: leere Liste je Dach ersetzt die Summe nicht %s' % [x for x in pruefe() if x not in p0][:2])
                    globals()['ERSATZ_WEITER'] = True
                    s11(ohne17('speicher_c', platz='waermepumpe')); ck(len(pruefe()) == len(p0) + 1 and 'wp.puffer_c: keine Zuordnung' in pruefe(), 'V17: ohne wp.puffer_c, Puffer da -> der Befund bleibt')
                    s11(ohne17(weg=('puffer',))); pp_ = pruefe()
                    s11(ohne17('speicher_c', platz='waermepumpe', weg=('puffer',))); ck(pruefe() == pp_, 'V17: ohne wp.puffer_c und ohne Ding am Platz puffer -> kein Befund dafuer %s' % [x for x in pruefe() if x not in pp_][:1])
                    V17b = ohne17(weg=('puffer',)); V17b['dinge'].append({'id': 'v17_puf', 'art': 'waermespeicher', 'platz': None, 'text': 'Puffer ohne Platz', 'rollen': {}, 'kennwerte': {}})
                    nd17(V17b, 'waermepumpe')['kennwerte']['speicher'] = 'v17_puf'
                    s11(V17b); pb_ = pruefe(); V17c = json.loads(json.dumps(V17b)); nd17(V17c, 'waermepumpe')['rollen'].pop('speicher_c', None)
                    s11(V17c); ck(pruefe() == pb_ + ['wp.puffer_c: keine Zuordnung'] or (len(pruefe()) == len(pb_) + 1 and 'wp.puffer_c: keine Zuordnung' in pruefe()),
                                  'V17 B1: WP mit Kennwert speicher auf einen Puffer ohne Platz -> wp.puffer_c bleibt Pflicht %s' % [x for x in pruefe() if x not in pb_][:1])
                    nd17(V17b, 'waermepumpe')['kennwerte']['speicher'] = nd17(V17b, 'haus')['id']; V17d = json.loads(json.dumps(V17b)); nd17(V17d, 'waermepumpe')['rollen'].pop('speicher_c', None)
                    s11(V17b); pb_ = pruefe(); s11(V17d); ck(pruefe() == pb_, 'V17 B1: WP mit Kennwert speicher auf das Haus (Paar ohne Puffer) -> keine Pflicht %s' % [x for x in pruefe() if x not in pb_][:1])
                    for tag_, aend_ in (('ersatz_eintrag unbekannt', lambda K_: K_['eintraege']['pv.prognose_heute_kwh'].update(ersatz_eintrag='gibt_es')),
                                        ('ersatz_weiter keine eigene', lambda K_: K_['eintraege']['pv.prognose_heute_kwh'].update(ersatz_weiter='pv.w')),
                                        ('ersatz_eintrag keine Liste', lambda K_: K_['eintraege']['pv.prognose_heute_kwh'].update(ersatz_eintrag='pv.w')),
                                        ('ersatz_eintrag auf sich selbst', lambda K_: K_['eintraege']['pv.prognose_rest_kwh'].update(ersatz_eintrag='pv.prognose_rest_kwh')),
                                        ('pflicht_mit_platz unbekannt', lambda K_: K_['eintraege']['wp.puffer_c'].update(pflicht_mit_platz='gibt_es'))):
                        K17 = json.loads(json.dumps(KK)); aend_(K17)
                        s11(S0, K17); ck(len(pruefe()) == len(p0) + 1, 'V17: Katalog %s -> ein Befund %s' % (tag_, [x for x in pruefe() if x not in p0][:1]))
                    s11(S0); ck(pruefe() == p0, 'V17: der Standort selbst ohne neuen Befund')
                if isinstance(KK.get('hilfe_arten'), dict):   # HILFE_V1
                    s11(S0); ck(not any('hilfe' in x_ for x_ in pruefe()), 'HILFE_V1: der Katalog selbst ohne Befund zur Hilfe %s' % [x_ for x_ in pruefe() if 'hilfe' in x_][:1])
                    ck(all(hilfe_text(KK, k_) for k_, e_ in KK['eintraege'].items() if e_.get('gruppe') == 'rolle'), 'HILFE_V1: jede Rolle hat einen Hilfetext')
                    th_ = hilfe_text(KK, 'pv.heute_kwh')
                    ck(th_.startswith(KK['hilfe_arten']['zaehler_tag'] + ' in kWh, z. B. ') and ' Nicht: ' in th_ and th_.endswith(KK['eintraege']['pv.heute_kwh']['hilfe']['ausweg']) and '..' not in th_ and len(th_) < 230, 'HILFE_V1/KURZ_V1: Text pv.heute_kwh %r' % th_[:160])
                    ck(all(len(hilfe_text(KK, k_)) <= 260 for k_, e_ in KK['eintraege'].items() if e_.get('gruppe') == 'rolle') and all(isinstance(e_.get('frage'), str) for e_ in KK['eintraege'].values() if e_.get('gruppe') == 'rolle'),
                       'KURZ_V1: jede Rolle mit frage, jeder Hilfetext kurz %r' % (max((len(hilfe_text(KK, k_)), k_) for k_ in KK['eintraege']),))
                    ck(hilfe_text(KK, 'auto.laedt').count('Nicht:') == 1 and ' in ' not in hilfe_text(KK, 'auto.laedt').split(',')[0], 'HILFE_V1: ohne Einheit keine Einheit %r' % hilfe_text(KK, 'auto.laedt')[:80])
                    ck(hilfe_text(KK, 'gibt_es') == '' and hilfe_text({}, 'pv.w') == '' and hilfe_text(None, 'pv.w') == '', 'HILFE_V1: ohne Rolle/Katalog leer, wirft nie')
                    for tag_, aend_ in (('ohne hilfe', lambda K_: K_['eintraege']['pv.heute_kwh'].pop('hilfe')),
                                        ('art unbekannt', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].update(art='gibt_es')),
                                        ('ohne beispiel', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].pop('beispiel')),
                                        ('leeres nicht', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].update(nicht=' ')),
                                        ('beispiel nur Punkte', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].update(beispiel='..')),
                                        ('art als Liste', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].update(art=['jetzt'])),
                                        ('fremder Schluessel', lambda K_: K_['eintraege']['pv.heute_kwh']['hilfe'].update(zeitraum='heute')),
                                        ('hilfe an eigen', lambda K_: next(e_ for e_ in K_['eintraege'].values() if e_.get('gruppe') == 'eigen').update(hilfe={'art': 'jetzt', 'beispiel': '1'}))):
                        K19 = json.loads(json.dumps(KK)); aend_(K19)
                        s11(S0, K19); n_ = [x for x in pruefe() if x not in p0]; ck(len(n_) == 1 and 'hilfe' in n_[0], 'HILFE_V1: Katalog %s -> ein Befund %s' % (tag_, n_[:1]))
                    for tag_, aend_ in (('frage zu lang', lambda K_: K_['eintraege']['pv.w'].update(frage='x' * (FRAGE_MAX + 1))),
                                        ('frage doppelt', lambda K_: K_['eintraege']['pv.w'].update(frage=K_['eintraege']['netz.w']['frage'].upper())),
                                        ('frage leer', lambda K_: K_['eintraege']['pv.w'].update(frage=' ')),
                                        ('frage an eigen', lambda K_: next(e_ for e_ in K_['eintraege'].values() if e_.get('gruppe') == 'eigen').update(frage='x'))):
                        K19 = json.loads(json.dumps(KK)); aend_(K19)
                        s11(S0, K19); n_ = [x for x in pruefe() if x not in p0]; ck(len(n_) == 1 and 'frage' in n_[0], 'KURZ_V1: Katalog %s -> ein Befund %s' % (tag_, n_[:1]))
                    K19 = json.loads(json.dumps(KK)); K19.pop('hilfe_arten')
                    s11(S0, K19); n_ = [x for x in pruefe() if x not in p0]; ck(len(n_) == sum(1 for e_ in KK['eintraege'].values() if 'hilfe' in e_) and all('ohne hilfe_arten' in x for x in n_), 'HILFE_V1: hilfe ohne hilfe_arten -> je Rolle ein Befund %s' % n_[:1])
                    K19 = json.loads(json.dumps(K19)); [e_.pop('hilfe', None) for e_ in K19['eintraege'].values()]
                    s11(S0, K19); ck(pruefe() == p0, 'HILFE_V1: Katalog ganz ohne Rollenhilfe bleibt gueltig')
                    K19 = json.loads(json.dumps(KK)); K19['hilfe_arten'] = {}
                    s11(S0, K19); ck([x for x in pruefe() if x not in p0] == ['hilfe_arten: statt {art: Wort} (nicht leer)'], 'HILFE_V1: hilfe_arten leer -> ein Befund')
                    ck(hilfe_text(K19, 'pv.heute_kwh') == '', 'HILFE_V1: Art ohne Wort -> leer')
                    s11(S0); ck(pruefe() == p0, 'HILFE_V1: der Standort selbst ohne neuen Befund')
                if (((KK.get('plaetze') or {}).get('hausakku') or {}).get('kennwerte') or {}).get(FLOOR_KENNWERT) and any(d_.get('platz') == 'hausakku' for d_ in S0['dinge']):   # ANLAGE_V18
                    def mit18(w_, n_=FLOOR_KENNWERT):
                        V_ = json.loads(json.dumps(S0)); next(d_ for d_ in V_['dinge'] if d_.get('platz') == 'hausakku').setdefault('kennwerte', {})[n_] = w_
                        return V_
                    s11(S0); ck(floor_ohne_vorlage() == (FLOOR_VORGABE_PCT, 'Vorgabe') and FLOOR_VORGABE_PCT == 15.0 and pruefe() == p0, 'V18: ohne Kennwert -> die Vorgabe 15 %%, kein Befund %s' % (floor_ohne_vorlage(),))
                    for w_ in (5, 25, 50, 12.5):
                        s11(mit18(w_)); ck(floor_ohne_vorlage() == (float(w_), 'Angabe des Standorts') and pruefe() == p0, 'V18: Kennwert floor_pct %r -> dieser Wert, kein Befund %s' % (w_, pruefe()[:1]))
                    for w_ in (4.9, 50.1, 0, 100, '15', True, None):
                        s11(mit18(w_)); ck(floor_ohne_vorlage() == (FLOOR_VORGABE_PCT, 'Vorgabe, Kennwert floor_pct unlesbar') and len(pruefe()) == len(p0) + 1
                                           and any('Kennwert floor_pct' in x and 'Platz hausakku' in x for x in pruefe()), 'V18: Kennwert floor_pct %r -> ein Befund, die Vorgabe %s' % (w_, [x for x in pruefe() if x not in p0][:1]))
                    s11(mit18(12, 'kapazitaet')); ck(len(pruefe()) == len(p0) + 1 and any('Kennwert kapazitaet kennt der Katalog hier nicht' in x for x in pruefe()) and floor_ohne_vorlage()[0] == FLOOR_VORGABE_PCT,
                                                  'V18: ein anderer Kennwert am Hausakku -> ein Befund %s' % [x for x in pruefe() if x not in p0][:1])
                    V18 = json.loads(json.dumps(S0)); V18['dinge'] = [d_ for d_ in V18['dinge'] if d_.get('platz') != 'hausakku']
                    s11(V18); ck(floor_ohne_vorlage() == (FLOOR_VORGABE_PCT, 'Vorgabe'), 'V18: ohne Ding am Platz hausakku -> die Vorgabe')
                    V18['entwurf'] = True; s11(V18); ck(floor_ohne_vorlage() == (FLOOR_VORGABE_PCT, 'Vorgabe, Kennwert floor_pct unlesbar'), 'V18: Entwurf -> die Vorgabe (wirft nie)')
                    K18 = json.loads(json.dumps(KK)); K18['plaetze']['hausakku'].pop('kennwerte', None)
                    s11(mit18(25), K18); ck(floor_ohne_vorlage() == (FLOOR_VORGABE_PCT, 'Vorgabe, Kennwert floor_pct unlesbar'), 'V18: Katalog ohne die Liste am Hausakku -> die Vorgabe')
                    s11(S0); ck(pruefe() == p0, 'V18: der Standort selbst ohne neuen Befund')
                if 'kap_kwh' in (((KK.get('plaetze') or {}).get('hausakku') or {}).get('kennwerte') or {}) and any(d_.get('platz') == 'puffer' for d_ in S0['dinge']):   # ANLAGE_V37
                    def mit37(p_, n_, w_):
                        V_ = json.loads(json.dumps(S0)); next(d_ for d_ in V_['dinge'] if d_.get('platz') == p_).setdefault('kennwerte', {})[n_] = w_
                        return V_
                    s11(S0); ck(all(regler_angabe(k_, 'x') == 'x' for k_ in REGLER_ANGABE) and regler_angabe('regler.byd_kapazitaet_nutzbar') is None and puffer_faktor() == 1.0,
                                'V37: der Standort ohne Angaben -> der Regler gilt, Faktor des Puffers genau 1.0')
                    ck(all(KK['eintraege'].get(k_, {}).get('gruppe') == 'eigen' and n_ in KK['plaetze'][p_]['kennwerte'] for k_, (p_, n_) in REGLER_ANGABE.items()), 'V37: jeder Regler und jeder Kennwert steht im Katalog')
                    for k_, (p_, n_) in sorted(REGLER_ANGABE.items()):
                        b_ = KK['plaetze'][p_]['kennwerte'][n_]['bereich']
                        s11(mit37(p_, n_, b_[1])); ck(regler_angabe(k_, 1.5) == float(b_[1]) and pruefe() == p0, 'V37: Angabe %s = %s geht dem Regler vor, kein Befund %s' % (n_, b_[1], pruefe()[:1]))
                        s11(mit37(p_, n_, b_[1] + 1)); ck(regler_angabe(k_, 1.5) == 1.5 and len(pruefe()) == len(p0) + 1, 'V37: Angabe %s ausserhalb -> der Regler, ein Befund' % n_)
                    ck(regler_angabe('regler.unbekannt', 7) == 7, 'V37: ein Regler ohne Angabe im Katalog -> sein Wert')
                    s11(mit37('puffer', 'volumen_l', 800)); ck(abs(puffer_faktor() - 800 * 1.163 / 4641.0) < 1e-12 and pruefe() == p0, 'V37: 800 Liter -> Faktor %.4f' % puffer_faktor())
                    s11(mit37('puffer', 'volumen_l', 5)); ck(puffer_faktor() == 1.0 and len(pruefe()) == len(p0) + 1, 'V37: 5 Liter -> Faktor 1.0 und ein Befund')
                    def kap37(st_, f_=None):   # akku_kap: Lesen wie zeitstrahl, modell und wp_laeufe
                        def lese_(e_):
                            if f_ is not None:
                                raise f_
                            return st_
                        try:
                            return akku_kap(lese_, 7.0)
                        except Exception as x_:
                            return type(x_).__name__

                    class F404(Exception):
                        code = 404
                    s11(S0); ck(kap37(12.0) == 12.0 and kap37(None) == 7.0, 'V37: akku_kap: der Regler gilt, ohne Zahl der Ersatz')
                    ck(kap37(None, F404()) == ('F404' if not ohne_vorlage() and hat_platz('hausakku') else 7.0) and kap37(None, RuntimeError('HTTP 500')) == 'RuntimeError', 'V37: akku_kap: ein geloeschter oder toter Regler bleibt am Referenzstandort ein Fehler')
                    if any(d_.get('platz') == 'hausakku' for d_ in S0['dinge']):
                        s11(mit37('hausakku', 'kap_kwh', 9.5)); ck(kap37(12.0) == 9.5 and kap37(None, F404()) == 9.5, 'V37: akku_kap: die Angabe geht vor, der Regler wird nicht gebraucht')
                        V37 = json.loads(json.dumps(S0)); V37['ohne_vorlage'] = [next(k_ for k_, e_ in sorted(KK['eintraege'].items()) if e_.get('gruppe') == 'ableitung')]
                        s11(V37); ck(kap37(None, F404()) == 7.0 and kap37(None, RuntimeError('x: HTTP 404')) == 7.0 and kap37(None, RuntimeError('HTTP 500')) == 'RuntimeError', 'V37: akku_kap: fremder Standort, HTTP 404 -> der Ersatz; HTTP 500 bleibt ein Fehler')
                        V37 = json.loads(json.dumps(S0)); V37['dinge'] = [d_ for d_ in V37['dinge'] if d_.get('platz') != 'hausakku']
                        s11(V37); ck(kap37(None, F404()) == 7.0, 'V37: akku_kap: ohne Hausakku der Ersatz')
                    s11(mit37('puffer', 'max_c', 75)); ck(angabe('puffer', 'max_c', 80.0) == 75.0 and angabe('puffer', 'volumen_l', 3.0) == 3.0 and angabe('gibt_es_nicht', 'x', 4.0) == 4.0, 'V37: angabe(): Kennwert, sonst der Ersatz, wirft nie')
                    s11(S0); ck(pruefe() == p0, 'V37: der Standort selbst ohne neuen Befund')
                    ra_ = {k_: KK['eintraege'][k_] for k_ in KK['bausteine']['auto']['rollen']}   # BAUSTEIN_OHNE_V1 (ANLAGE_V38)
                    au_ = next((d_ for d_ in S0['dinge'] if d_.get('platz') == 'auto'), {}).get('rollen') or {}
                    if (S0.get('bausteine') or {}).get('auto') is True and all(e_['feld'] in au_ for e_ in ra_.values()):
                        def ohne38(k_, K_=None):
                            V_ = json.loads(json.dumps(S0)); next(d_ for d_ in V_['dinge'] if d_.get('platz') == 'auto')['rollen'].pop(ra_[k_]['feld'])
                            s11(V_, *([K_] if K_ else [])); return [x for x in pruefe() if x not in p0]
                        ck(all((ohne38(k_) == []) is (ra_[k_].get('baustein_ohne') is True) for k_ in ra_) and any(e_.get('baustein_ohne') for e_ in ra_.values()), 'V38: ohne eine Rolle mit baustein_ohne bleibt der Baustein heil, ohne jede andere ein Befund %s' % {k_: ohne38(k_) for k_ in ra_})
                        for k_, w_ in (('auto.rest_dauer', 'ja'), ('netz.w', True)):
                            Kb_ = json.loads(json.dumps(KK)); Kb_['eintraege'][k_]['baustein_ohne'] = w_
                            s11(S0, Kb_); ck(any(x.startswith('%s: baustein_ohne' % k_) for x in pruefe()), 'V38: baustein_ohne %r an %s -> Befund' % (w_, k_))
                        s11(S0, KK)
                    else:
                        ck(False, 'V38: der Referenzstandort traegt den Baustein auto nicht mehr ganz')
                    ws_ = sorted(d_['id'] for d_ in S0['dinge'] if d_.get('art') == 'waermespeicher'); we_ = [d_ for d_ in S0['dinge'] if d_.get('art') == 'waermeerzeuger' and d_.get('platz')]
                    if len(ws_) > 1 and we_ and any(d_.get('platz') == 'pv' for d_ in S0['dinge']):   # KENNWERT_ZIEL_V1 (ANLAGE_V38)
                        fz_ = lambda w_: _kennwert_ziel_fehler([dict(d_, kennwerte=dict(d_.get('kennwerte') or {}, speicher=w_)) if d_ is we_[0] else d_ for d_ in S0['dinge']])
                        ck(_kennwert_ziel_fehler(S0['dinge']) == [] and fz_(ws_[0]) == [] and fz_('%s, %s' % (ws_[1], ws_[0])) == [] and fz_('') == [], 'V38: Speicher dieses Standorts -> kein Fehler')
                        ck(all(len(fz_(w_)) == 1 and repr(w_)[:60] in fz_(w_)[0] for w_ in ('gibt_es_nicht', ws_[0] + ',gibt_es_nicht', we_[0]['id'], ws_[0] + ',' + ws_[0])), 'V38: speicher zeigt ins Leere, auf einen Erzeuger oder doppelt -> ein Fehler %s' % fz_('gibt_es_nicht'))
                        ck(len(_kennwert_ziel_fehler([{'id': ws_[0], 'art': 'waermespeicher', 'kennwerte': {'speicher': ws_[0]}}])) == 1, 'V38: ein Speicher laedt nie sich selbst')
                        s11(mit37(we_[0]['platz'], 'speicher', 'gibt_es_nicht')); ck(any('kein Waermespeicher dieses Standorts' in x for x in pruefe() if x not in p0), 'V38: pruefe() meldet es')
                        pz_ = lambda **k_: _kennwert_ziel_fehler([{'id': 'pv', 'art': 'erzeuger', 'platz': 'pv', 'kennwerte': k_}])
                        ck(pz_(dach2_kwp=5, dach2_neigung_grad=30, dach2_richtung_grad=0) == [] and pz_(dach2_kwp=0) == [] and pz_(pv_wr_kw=8) == [] and len(pz_(dach2_kwp=5)) == 2 and len(pz_(dach2_kwp=5, dach2_neigung_grad=0)) == 1,
                           'V38: Modulflaeche ohne Neigung oder Richtung -> je ein Fehler, 0 kWp und 0 Grad sind Angaben %s' % pz_(dach2_kwp=5))
                if isinstance(KK.get('stellwege'), dict) and 'hausakku' in KK['stellwege']:   # ANLAGE_V19 NICHT_SCHARF_V1
                    s11(S0); ck(nicht_scharf() == {} and pruefe() == p0, 'V19: Referenzstandort ohne Eintrag nicht_scharf -> {} und kein Befund')
                    S19 = json.loads(json.dumps(S0)); S19['nicht_scharf'] = {'sg_ready': 'kein Stellweg-Test', 'hausakku': 'zweiter Schreiber'}
                    s11(S19); ck(nicht_scharf() == {'sg_ready': 'kein Stellweg-Test', 'hausakku': 'zweiter Schreiber'} and pruefe() == p0, 'V19: gueltiger Eintrag -> gelesen, kein Befund %s' % pruefe()[-1:])
                    ck(stellweg('hausakku') == (s11(S0) or stellweg('hausakku')), 'V19: stellweg() unveraendert mit und ohne Eintrag')
                    for w_, tag_ in ((['sg_ready'], 'Liste'), ({'gibt_es_nicht': 'x'}, 'unbekannt'), ({'sg_ready': ''}, 'ohne Grund'), ({'sg_ready': 3}, 'Zahl'), ('sg_ready', 'Text')):
                        S20 = json.loads(json.dumps(S0)); S20['nicht_scharf'] = w_
                        s11(S20); _w_ = None
                        try:
                            nicht_scharf()
                        except ValueError as x_:
                            _w_ = str(x_)
                        ck(_w_ is not None and len(pruefe()) == len(p0) + 1 and any(x.startswith('nicht_scharf') for x in pruefe()), 'V19: nicht_scharf %s -> wirft und ein Befund %s' % (tag_, pruefe()[-1:]))
                    for b_ in sorted(S0.get('bausteine') or {}):   # V19: kein Schalter allein bringt am Referenzstandort einen nicht_scharf-Befund
                        S21 = json.loads(json.dumps(S0)); S21['bausteine'][b_] = not S21['bausteine'][b_]
                        s11(S21); ck(not any('nicht_scharf' in x for x in pruefe()), 'V19: Baustein %s umgelegt -> kein nicht_scharf-Befund' % b_)
                    s11(S0); ck(test_steller('hausakku') == list(KK['stellwege']['hausakku'].get('test', [])) and test_steller('auto') == list(KK['stellwege']['auto'].get('test', [])), 'V19: test_steller wie im Katalog')
                    for t_, tag_ in (('eigen', 'kein Liste'), (['niemand'], 'niemand'), (['eigen', 'eigen'], 'doppelt'), (['gibt_es_nicht'], 'fremder Steller')):
                        K19 = json.loads(json.dumps(KK)); K19['stellwege']['hausakku']['test'] = t_
                        s11(S0, K19); _w_ = None
                        try:
                            test_steller('hausakku')
                        except ValueError as x_:
                            _w_ = str(x_)
                        ck(_w_ is not None and any(x.startswith('Stellweg hausakku: test') for x in pruefe()), 'V19: Katalog test %s -> wirft und Befund' % tag_)
                    K19 = json.loads(json.dumps(KK)); [x_.pop('test', None) for x_ in K19['stellwege'].values()]
                    s11(S0, K19); ck(test_steller('hausakku') == [] and pruefe() == p0, 'V19: Katalog ohne Feld test -> [] und kein Befund')
                    try:
                        test_steller('gibt_es_nicht'); ck(False, 'V19: test_steller unbekannt wirft nicht')
                    except KeyError:
                        ck(True, 'V19: test_steller unbekannt -> KeyError')
                    S22 = json.loads(json.dumps(S0)); S22['entwurf'] = True; S22['nicht_scharf'] = {'sg_ready': 'x'}
                    s11(S22); _w_ = None
                    try:
                        nicht_scharf()
                    except ValueError as x_:
                        _w_ = str(x_)
                    ck(_w_ is not None, 'V19: Entwurf -> nicht_scharf() wirft (wie standort())')
                    s11(S0)
                if isinstance(KK.get('stellweg_arten'), dict) and 'entity' in KK['stellweg_arten']:   # ANLAGE_V20 STELLWEG_DING_V1
                    s11(S0); ck(stellwege_dinge() == [] and pruefe() == p0 and not any('stellweg' in d for d in dinge()), 'V20: Referenzstandort ohne Stellweg je Ding -> [] und kein Befund')
                    k20 = {n_: stellweg(n_) for n_ in stellwege()}
                    SW20 = {'art': 'entity', 'entity': 'switch.test_steckdose', 'woerter': {'aus': 'off', 'an': 'on'}, 'normal': {'wort': 'aus', 'text': 'aus'}, 'ablauf_s': 300, 'integration': 'test', 'geraet': 'g1'}
                    def s20(sw='-', ding=None, **mehr):
                        T = json.loads(json.dumps(S0)); T.pop('stellwege', None); T.pop('nicht_scharf', None); T['stellen_sperre'] = {'integrationen': [], 'geraete': []}
                        T['dinge'].append(dict({'id': 'v20', 'art': 'verbraucher', 'platz': None, 'text': 'Steckdose', 'rollen': {'w': 'sensor.test_steckdose_w'}, 'kennwerte': {}, 'stellweg': json.loads(json.dumps(SW20 if sw == '-' else sw))}, **(ding or {})))
                        T.update(mehr); s11(T); return T
                    def w20(n_='ding_v20', f_=None):
                        try:
                            (f_ or stellweg)(n_)
                        except (KeyError, ValueError) as x_:
                            return type(x_).__name__
                        return None
                    s20(); r20 = stellweg('ding_v20')
                    ck(pruefe() == p0 and stellwege_dinge() == ['ding_v20'] and 'ding_v20' not in stellwege(), 'V20: Ding mit Stellweg -> kein Befund, Name ding_<id>, stellwege() bleibt der Katalog %s' % pruefe()[-1:])
                    ck(r20['steller'] == 'niemand' and r20['platz'] is None and r20['normal'] == {'wort': 'aus', 'zusatz': {}, 'text': 'aus'} and r20['geraet'] == {'entity': 'switch.test_steckdose', 'woerter': {'aus': 'off', 'an': 'on'}, 'ablauf_s': 300}
                       and r20['ding'] == 'v20' and r20['art'] == 'entity' and [s_['name'] for s_ in r20['schutz']] == [s_['name'] for s_ in KK['stellweg_arten']['entity']['schutz']], 'V20: stellweg(ding_v20) ohne Eintrag -> niemand, Normalzustand und Beschreibung aus dem Ding')
                    r20['geraet']['woerter']['x'] = 1; ck('x' not in stellweg('ding_v20')['geraet']['woerter'], 'V20: stellweg() gibt Kopien')
                    dinge()[-1]['stellweg']['woerter']['y'] = 1; ck('y' not in stellweg('ding_v20')['geraet']['woerter'], 'V20: dinge() gibt den Stellweg als Kopie')
                    s20(stellwege={'ding_v20': 'ha_profil'}, nicht_scharf={'ding_v20': 'ohne bestandenen Stellweg-Test'})
                    ck(pruefe() == p0 and stellweg('ding_v20')['steller'] == 'ha_profil' and nicht_scharf() == {'ding_v20': 'ohne bestandenen Stellweg-Test'} and test_steller('ding_v20') == ['ha_profil'], 'V20: ha_profil + nicht_scharf -> gueltig, kein Befund, Test bekannt %s' % pruefe()[-1:])
                    ck({n_: stellweg(n_) for n_ in stellwege()} == k20 and len(k20) == len(KK['stellwege']), 'V20: stellweg() jedes Stellwegs des Katalogs unveraendert neben einem Stellweg je Ding')
                    # ANLAGE_V25 STELLER_MIT_V1
                    T25 = s20(stellwege={'ding_v20': 'ha_profil'}, nicht_scharf={'ding_v20': 'ohne bestandenen Stellweg-Test'}); st25 = json.dumps(standort(), sort_keys=True)
                    soll25 = {n_: stellweg(n_)['steller'] for n_ in stellwege() + stellwege_dinge()}
                    ck(steller_mit(T25, KK) == soll25 and steller_mit(T25) == soll25 and soll25.get('ding_v20') == 'ha_profil' and json.dumps(standort(), sort_keys=True) == st25,
                       'V25: steller_mit(Standort) == stellweg() je Stellweg, Zwischenspeicher danach wie vorher %s' % sorted(set(soll25.items()) ^ set(steller_mit(T25, KK).items()))[:3])
                    U25 = json.loads(json.dumps(T25)); U25['stellwege'] = {}; m25 = steller_mit(U25, KK)
                    ck(m25.get('ding_v20') == 'niemand' and stellweg('ding_v20')['steller'] == 'ha_profil' and set(m25) == set(soll25), 'V25: steller_mit eines anderen Standorts aendert den geladenen nicht %s' % m25.get('ding_v20'))
                    U25['stellwege'] = {'ding_v20': 'x'}; m25 = steller_mit(U25, KK)
                    ck(m25.get('ding_v20') is None and stellweg('ding_v20')['steller'] == 'ha_profil', 'V25: kaputter Eintrag -> None statt Ausnahme %s' % m25.get('ding_v20'))
                    U25 = json.loads(json.dumps(T25)); U25['stellwege'] = 7; m25 = steller_mit(U25, KK)
                    ck(set(m25) == set(soll25) and all(v_ is None for v_ in m25.values()), 'V25: stellwege kein dict -> alle None %s' % list(m25.items())[:2])
                    for st_, tag_ in (('eigen', 'eigen'), ('evcc', 'evcc'), ('x', 'unbekannt'), (['ha_profil', 'niemand'], 'zwei')):
                        s20(stellwege={'ding_v20': st_}); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1 and any(x.startswith('Stellweg ding_v20:') for x in pruefe()), 'V20: Steller %s am Ding -> wirft und ein Befund %s' % (tag_, pruefe()[-1:]))
                    s20(stellwege={'ding_gibt_es_nicht': 'ha_profil'}); ck(len(pruefe()) == len(p0) + 1 and 'Stellweg ding_gibt_es_nicht: kein Ding mit stellweg an diesem Standort' in pruefe() and w20('ding_gibt_es_nicht') == 'KeyError', 'V20: Eintrag stellwege ohne Ding -> Befund, stellweg() KeyError')
                    s20(nicht_scharf={'ding_gibt_es_nicht': 'x'}); ck(len(pruefe()) == len(p0) + 1 and any(x.startswith('nicht_scharf ding_gibt_es_nicht') for x in pruefe()) and w20('x', lambda _n: nicht_scharf()) == 'ValueError', 'V20: nicht_scharf ohne Ding -> Befund und wirft')
                    for tag_, sw_ in (('kein Objekt', 'switch.test_steckdose'), ('null', None), ('Art unbekannt', dict(SW20, art='gibt_es_nicht')), ('ohne Art', {k_: v_ for k_, v_ in SW20.items() if k_ != 'art'}),
                                      ('Entity keine Kennung', dict(SW20, entity='Steckdose')), ('Domain sensor', dict(SW20, entity='sensor.test_steckdose_w2')), ('Domain light', dict(SW20, entity='light.test_lampe')),
                                      ('woerter leer', dict(SW20, woerter={})), ('Ziel true', dict(SW20, woerter={'aus': 'off', 'an': True})), ('Ziel leer', dict(SW20, woerter={'aus': '', 'an': 'on'})),
                                      ('Normal-Wort fremd', dict(SW20, normal={'wort': 'zu', 'text': 'zu'})), ('Normal ohne Text', dict(SW20, normal={'wort': 'aus'})), ('Normal-Text leer', dict(SW20, normal={'wort': 'aus', 'text': ' '})),
                                      ('Normal mit zusatz', dict(SW20, normal={'wort': 'aus', 'text': 'aus', 'zusatz': {}})), ('Normal = $wert', dict(SW20, woerter={'aus': '$wert', 'an': 'on'})),
                                      ('ablauf fehlt', {k_: v_ for k_, v_ in SW20.items() if k_ != 'ablauf_s'}), ('ablauf 10', dict(SW20, ablauf_s=10)), ('ablauf 4000', dict(SW20, ablauf_s=4000)), ('ablauf true', dict(SW20, ablauf_s=True)),
                                      ('min_pause -1', dict(SW20, min_pause_s=-1)), ('min_lauf Text', dict(SW20, min_lauf_s='5')), ('fremder Schluessel', dict(SW20, rolle='netz.w'))):
                        s20(sw_); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1 and any(x.startswith('Ding v20: ') and 'stellweg' in x.lower() for x in pruefe()), 'V20: Stellweg am Ding kaputt (%s) -> wirft und ein Befund %s' % (tag_, pruefe()[-1:]))
                    s20(dict(SW20, min_lauf_s=0, min_pause_s=300)); ck(pruefe() == p0 and stellweg('ding_v20')['geraet'] == {'entity': 'switch.test_steckdose', 'woerter': {'aus': 'off', 'an': 'on'}, 'ablauf_s': 300, 'min_lauf_s': 0, 'min_pause_s': 300}, 'V20: min_lauf_s/min_pause_s gehen in die Beschreibung')
                    for e_, wo_, nw_ in (('number.test_sollwert', {'normal': 45, 'wert': '$wert'}, 'normal'), ('input_number.test_sollwert', {'normal': 45.5}, 'normal'), ('select.test_betriebsart', {'Auto': 'Auto', 'Eco': 'Eco'}, 'Auto'), ('input_select.test_betriebsart', {'Auto': 'Auto'}, 'Auto'), ('input_boolean.test_freigabe', {'aus': 'off', 'an': 'on'}, 'an')):
                        s20(dict(SW20, entity=e_, woerter=wo_, normal={'wort': nw_, 'text': 'Normalzustand'})); ck(pruefe() == p0 and stellweg('ding_v20')['geraet']['entity'] == e_ and stellweg('ding_v20')['normal']['wort'] == nw_, 'V20: %s -> gueltig %s' % (e_.split('.')[0], pruefe()[-1:]))
                    pv_ = next((d_['id'] for d_ in S0['dinge'] if d_.get('platz') and d_['art'] == 'verbraucher'), None)
                    if pv_ is not None and _DING_ID.match(pv_):
                        T20 = json.loads(json.dumps(S0)); T20['stellen_sperre'] = {'integrationen': [], 'geraete': []}; [d_.update(stellweg=dict(SW20)) for d_ in T20['dinge'] if d_['id'] == pv_]
                        s11(T20); ck(pruefe() == p0 and stellweg(DING_VOR + pv_)['platz'] == next(d_['platz'] for d_ in S0['dinge'] if d_['id'] == pv_), 'V20: Stellweg an einem Ding mit Platz der Art verbraucher -> gueltig, platz = der des Dings')
                    fa_ = next((d_['id'] for d_ in S0['dinge'] if d_['art'] != 'verbraucher'), None)
                    if fa_ is not None:
                        T21 = json.loads(json.dumps(S0)); [d_.update(stellweg=dict(SW20)) for d_ in T21['dinge'] if d_['id'] == fa_]
                        s11(T21); ck(len(pruefe()) == len(p0) + 1 and any('gehoert an ein Ding der Art verbraucher' in x for x in pruefe()) and w20(DING_VOR + fa_) == 'ValueError', 'V20: Stellweg an einem Ding anderer Art -> Befund und wirft')
                    s20(ding={'id': 'V20-gross'}); ck(len(pruefe()) == len(p0) + 1 and any('die id steht im Namen des Stellwegs' in x for x in pruefe()), 'V20: id mit Grossbuchstaben oder Strich -> Befund %s' % pruefe()[-1:])
                    T22 = s20(); T22['dinge'].append(dict(T22['dinge'][-1], id='v20b', rollen={'w': 'sensor.test_steckdose_w_b'}))
                    s11(T22); ck(len(pruefe()) == len(p0) + 1 and any('dieselbe Entity an 2 Dingen (v20, v20b)' in x for x in pruefe()), 'V20: dieselbe Entity an zwei Dingen -> Befund (nie zwei Schreiber) %s' % pruefe()[-1:])
                    sr_ = next(((d_['id'], f_, w_) for d_ in S0['dinge'] for f_, w_ in sorted((d_.get('rollen') or {}).items()) if isinstance(w_, str) and w_.split('.')[0] in ('switch', 'number', 'select', 'input_number', 'input_boolean', 'input_select')), None)
                    if sr_ is not None:
                        s20(dict(SW20, entity=sr_[2], woerter={'normal': 'x'} if not sr_[2].startswith(('switch.', 'input_boolean.')) else SW20['woerter'], normal={'wort': 'normal', 'text': 'x'} if not sr_[2].startswith(('switch.', 'input_boolean.')) else SW20['normal']))
                        ck(len(pruefe()) == len(p0) + 1 and any('zugleich die Rolle %s/%s' % sr_[:2] in x for x in pruefe()), 'V20: die Entity des Stellwegs ist schon ein Stellglied einer Rolle -> Befund (nie zwei Schreiber) %s' % pruefe()[-1:])
                    for tag_, k_, v_ in (('Vorgabe ha_profil', 'vorgabe', 'ha_profil'), ('ohne niemand', 'steller', ['ha_profil']), ('Art unbekannt', 'art', 'gibt_es_nicht'), ('domains leer', 'domains', {}), ('ablauf_s Zahl', 'ablauf_s', 300), ('Schutz doppelt', 'schutz', [{'name': 'a', 'text': 'x'}, {'name': 'a', 'text': 'y'}]), ('test niemand', 'test', ['niemand'])):
                        K20 = json.loads(json.dumps(KK)); K20['stellweg_arten']['entity'][k_] = v_
                        s11(S0, K20); ck(len(pruefe()) == len(p0) + 1 and any(x.startswith('Stellweg-Art entity:') for x in pruefe()), 'V20: Katalog stellweg_arten kaputt (%s) -> ein Befund %s' % (tag_, pruefe()[-1:]))
                    K21 = json.loads(json.dumps(KK)); K21['stellweg_arten'] = ['entity']
                    s11(S0, K21); ck(len(pruefe()) == len(p0) + 1 and any(x.startswith('stellweg_arten: kein Abschnitt') for x in pruefe()), 'V20: stellweg_arten keine Tabelle -> Befund')
                    K22 = json.loads(json.dumps(KK)); K22['stellwege']['ding_x'] = json.loads(json.dumps(K22['stellwege']['heizkurve_ng'])) if 'heizkurve_ng' in K22['stellwege'] else {}
                    s11(S0, K22); ck(any('Stellweg ding_x: der Vorsatz ding_ gehoert den Stellwegen je Ding' in x for x in pruefe()), 'V20: Stellweg des Katalogs mit dem Vorsatz ding_ -> Befund')
                    K23 = json.loads(json.dumps(KK)); del K23['stellweg_arten']
                    s11(S0, K23); ck(pruefe() == p0 and stellwege_dinge() == [], 'V20: Katalog ohne stellweg_arten (V34) -> kein Befund am Referenzstandort')
                    T23 = s20(); s11(T23, K23); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1, 'V20: Ding mit Stellweg, Katalog ohne die Art -> wirft und Befund')
                    T24 = s20(stellwege={'ding_v20': 'ha_profil'}); T24['entwurf'] = True
                    s11(T24); ck(w20() == 'ValueError' and w20('x', lambda _n: stellwege_dinge()) == 'ValueError', 'V20: Entwurf -> stellweg() und stellwege_dinge() werfen (wie standort())')
                    # STELLEN_SPERRE_V1 (Zweitpruefer e5912c SOLL 1): zwei Schreiber
                    G20 = {'entities': {'sensor.test_steckdose_w': {'geraet': 'g1', 'integration': 'test'}, 'switch.test_steckdose': {'geraet': 'g1', 'integration': 'test'},
                                        'sensor.test_wr_soc': {'geraet': 'g2', 'integration': 'wr'}, 'switch.test_wr_netzladen': {'geraet': 'g3', 'integration': 'wr'},
                                        'switch.test_wr_kind': {'geraet': 'g4', 'integration': 'anders'}, 'switch.test_ohne': {'geraet': None, 'integration': None}},
                           'geraete': {'g1': {'ueber': None}, 'g2': {'ueber': 'g5'}, 'g3': {'ueber': None}, 'g4': {'ueber': 'g2'}, 'g5': {'ueber': None}}}
                    pm_ = sorted(stellweg_plaetze())[0]
                    DS_ = [{'platz': pm_, 'rollen': {'a': 'sensor.test_wr_soc', 'b': ['sensor.fehlt_im_auszug']}}, {'platz': None, 'rollen': {'w': 'sensor.test_steckdose_w'}}]
                    sp_ = stellen_sperre(DS_, G20)
                    ck(sp_ == {'integrationen': ['wr'], 'geraete': ['g2', 'g4', 'g5']} and stellen_sperre(DS_[1:], G20) == {'integrationen': [], 'geraete': []} and stellen_sperre(DS_, None) == {'integrationen': [], 'geraete': []},
                       'V20 Sperre: Integration, Geraet, das Geraet darueber und die Geraete daran -- nur von Plaetzen mit Stellweg %s' % sp_)
                    ck([stellen_gesperrt(sp_, stellen_fakten(e_, G20)) for e_ in ('switch.test_steckdose', 'switch.test_wr_netzladen', 'switch.test_wr_kind', 'switch.test_ohne', 'switch.fehlt')] == [None, 'integration', 'geraet', 'integration', 'integration'],
                       'V20 Sperre: frei nur mit bekannter Integration ausserhalb der Sperre')
                    ck(stellweg_plaetze() == {x_['platz'] for x_ in list(KK['stellwege'].values()) + list(KK['adapter'].values())} and len(stellweg_plaetze()) >= 5, 'V20 Sperre: die Plaetze aus stellwege und adapter des Katalogs')
                    s20(stellen_sperre={'integrationen': ['test'], 'geraete': []}); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1 and any(x.startswith('Ding v20: zwei Schreiber -- ') and 'einer Integration' in x for x in pruefe()), 'V20 Sperre: Stellweg aus einer gesperrten Integration -> zwei Schreiber, stellweg() wirft %s' % pruefe()[-1:])
                    s20(stellen_sperre={'integrationen': [], 'geraete': ['g1']}); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1 and any(x.startswith('Ding v20: zwei Schreiber -- ') and 'einem Geraet' in x for x in pruefe()), 'V20 Sperre: Stellweg an einem gesperrten Geraet -> zwei Schreiber')
                    T30 = s20(); del T30['stellen_sperre']; s11(T30); ck(w20() == 'ValueError' and len(pruefe()) == len(p0) + 1 and any('nicht gegen zwei Schreiber geprueft' in x for x in pruefe()), 'V20 Sperre: Standort ohne stellen_sperre -> nicht geprueft, stellweg() wirft')
                    s20({k_: v_ for k_, v_ in SW20.items() if k_ != 'integration'}); ck(w20() == 'ValueError' and any('nicht gegen zwei Schreiber geprueft' in x for x in pruefe()), 'V20 Sperre: Stellweg ohne integration -> nicht geprueft')
                    for tag_, sp2_ in (('Liste', []), ('ohne geraete', {'integrationen': []}), ('fremder Schluessel', {'integrationen': [], 'geraete': [], 'x': []}), ('Zahl', {'integrationen': [3], 'geraete': []}), ('doppelt', {'integrationen': ['a', 'a'], 'geraete': []})):
                        s20(stellen_sperre=sp2_); ck(w20() == 'ValueError' and any(x.startswith('stellen_sperre: ') for x in pruefe()), 'V20 Sperre kaputt (%s) -> Befund und stellweg() wirft' % tag_)
                    T31 = json.loads(json.dumps(S0)); T31['stellen_sperre'] = {'integrationen': ['wr'], 'geraete': []}
                    s11(T31); ck(pruefe() == p0, 'V20 Sperre: Eintrag ohne Stellweg je Ding -> kein Befund')
                    s20(); ck(pruefe_stellen(G20) == [], 'V20 pruefe_stellen: Stellweg frei laut Geraeteliste -> kein Befund %s' % pruefe_stellen(G20))
                    e1 = next((w_ for d_ in S0['dinge'] if d_.get('platz') in stellweg_plaetze() for w_ in (d_.get('rollen') or {}).values() if isinstance(w_, str)), None)
                    G21 = json.loads(json.dumps(G20)); G21['entities'][e1 or 'x.y'] = {'geraet': 'g1', 'integration': 'x'}
                    ck(e1 is not None and any('zwei Schreiber' in x and 'einem Geraet' in x for x in pruefe_stellen(G21)) and any(x.startswith('stellen_sperre: nicht der Stand') for x in pruefe_stellen(G21)), 'V20 pruefe_stellen: eine Rolle an einem Platz mit Stellweg am selben Geraet -> zwei Schreiber und Sperre veraltet %s' % pruefe_stellen(G21)[:1])
                    G22 = json.loads(json.dumps(G20)); G22['entities']['switch.test_steckdose']['integration'] = 'neu'
                    ck(any('nicht die der Geraeteliste' in x for x in pruefe_stellen(G22)), 'V20 pruefe_stellen: Integration am Stellweg veraltet -> Befund')
                    ck(any('nicht (mit Integration) in der Geraeteliste' in x for x in pruefe_stellen({'entities': {}, 'geraete': {}})), 'V20 pruefe_stellen: Entity nicht in der Geraeteliste -> nicht geprueft')
                    s11(S0); ck(pruefe_stellen(G20) == [], 'V20 pruefe_stellen: Standort ohne Stellweg je Ding -> nichts')
                    global STELLWEG_DING
                    s20(stellwege={'ding_v20': 'ha_profil'}); STELLWEG_DING = False
                    try:
                        ck(w20() == 'KeyError' and stellwege_dinge() == [] and any('abgeschaltet' in x for x in pruefe()), 'V20: Schalter STELLWEG_DING aus -> kein Stellweg je Ding, pruefe() sagt es')
                    finally:
                        STELLWEG_DING = True
                    s11(S0)
                if isinstance(KK.get('geraete_vorlagen'), dict) and isinstance(KK.get('stellweg_arten'), dict) and 'entity' in KK['stellweg_arten']:   # ANLAGE_V21 GERAET_V1
                    global GERAET
                    s11(S0); ck(geraete() == [] and geraete_hinweise() == [] and geraet_zu_stellweg('heizkurve') is None and pruefe() == p0, 'V21: Standort ohne Geraete -> [] und kein Befund')
                    ck(_geraete_katalog_fehler() == [], 'V21: Vorlagen und Profile des Katalogs heil %s' % _geraete_katalog_fehler()[:2])
                    def g21(id_, geraet_, **ding_):
                        return dict({'id': id_, 'art': 'verbraucher', 'platz': None, 'text': id_, 'rollen': {'w': 'sensor.%s_w' % id_}, 'kennwerte': {}, 'geraet': geraet_}, **ding_)
                    def k21(**ueber):
                        b = {'fassung': 'GERAET_V1', 'vorlage': 'eigener_schalter', 'name': 'A', 'stellweg': None, 'ha_regel': ['automation.v21a'], 'ha_regel_ids': ['v21a'],
                             'schalten': {'kontakte': [{'id': 'k', 'entity': 'switch.v21a', 'ziel': None}]}}
                        b.update(ueber); return b
                    def s21(*extra, K_=None, **mehr):
                        T = json.loads(json.dumps(S0)); T['dinge'] += [json.loads(json.dumps(x)) for x in extra]; T.update(mehr); s11(T, K_); return T
                    def wg(f_, *a):
                        try:
                            f_(*a)
                        except (KeyError, ValueError) as x_:
                            return type(x_).__name__
                        return None
                    VS = KK['geraete_vorlagen']['eigener_schalter']['vorschlag']
                    # Vorlage tief mischen: das Geraet gewinnt, Objekte gemischt, Listen und null ersetzen
                    s21(g21('v21a', k21(schutz={'min_lauf_min': 7}, woraus={'gern': {'ueberschuss': {'ein_w': [999]}}})))
                    G_ = geraet('v21a')
                    ck(pruefe() == p0 and G_['schutz']['min_lauf_min'] == 7 and G_['schutz']['ablauf_s'] == VS['schutz']['ablauf_s'] and G_['schalten']['art'] == 'schalter'
                       and G_['schalten']['kontakte'] == [{'id': 'k', 'entity': 'switch.v21a', 'ziel': None}] and G_['leistung'] == VS['leistung']
                       and G_['woraus']['gern']['ueberschuss']['ein_w'] == [999] and G_['woraus']['gern']['ueberschuss']['aus_w'] == VS['woraus']['gern']['ueberschuss']['aus_w'],
                       'V21: Vorlage gemischt -- Geraet gewinnt, Objekte gemischt, Listen ersetzt %s' % pruefe()[-1:])
                    ck(G_['id'] == 'v21a' and G_['stellweg'] == 'ding_v21a' and G_['steller'] == 'niemand' and geraete() == [G_] and geraet_zu_stellweg('ding_v21a') == G_,
                       'V21: id, stellweg ding_<id>, Steller ohne Eintrag niemand (Vorgabe der Art entity)')
                    G_['schutz']['x'] = 1; dinge()[-1]['geraet']['name'] = 'y'; ck('x' not in geraet('v21a')['schutz'] and geraet('v21a')['name'] == 'A', 'V21: geraet() und dinge() geben Kopien')
                    ck(KK['geraete_vorlagen']['eigener_schalter']['vorschlag']['schutz']['min_lauf_min'] != 7, 'V21: das Mischen aendert die Vorlage nicht')
                    s21(g21('v21a', k21(woraus={'gern': {'ueberschuss': None}}))); ck(geraet('v21a')['woraus']['gern']['ueberschuss'] is None and pruefe() == p0, 'V21: null im Geraet ersetzt ein Objekt der Vorlage')
                    # AKKU_HA_V1: schalten art akku (Griffe) mit ziel absicht am Stellweg hausakku
                    if AKKU_HA and 'hausakku_ha' in KK['geraete_vorlagen']:
                        VA = json.loads(json.dumps(KK['geraete_vorlagen']['hausakku_ha']['vorschlag']))
                        ck(_vorlage_fehler('hausakku_ha', KK['geraete_vorlagen']['hausakku_ha']) == [], 'AKKU_HA_V1: Vorlage hausakku_ha gueltig')
                        VA['schalten']['griffe'] = {'halten': [{'entity': 'number.t_ent', 'wert': 0}], 'laden_grenze': [{'entity': 'number.t_lad', 'wert': '$w', 'einheit': 'kW'}],
                                                    'netzladen': [{'entity': 'number.t_netz', 'wert': '$w', 'einheit': '%', 'nenn_w': 5000}, {'entity': 'select.t_modus', 'wert': 'force'}]}
                        ck(_geraet_block_fehler(VA, 'G', ding={'platz': 'hausakku'}) == [], 'AKKU_HA_V1: voller Block gueltig %s' % _geraet_block_fehler(VA, 'G', ding={'platz': 'hausakku'})[:1])
                        AB_ = {'entity': 'number.a', 'wert': 900, 'erneuern_s': 300, 'ablauf': True}   # GERAET_RUECKFALL_V1
                        LA_ = [('$w in halten', {'halten': [{'entity': 'number.t', 'wert': '$w'}]}, '$w nur in'), ('$w an select', {'laden_grenze': [{'entity': 'select.t', 'wert': '$w'}]}, 'nur an einer Zahl'),
                               ('switch an', {'nicht_laden': [{'entity': 'switch.t', 'wert': 'an'}]}, 'on oder off'), ('netzladen ohne $w', {'netzladen': [{'entity': 'select.t', 'wert': 'x'}]}, 'braucht eine Setzung mit $w'),
                               ('sensor', {'halten': [{'entity': 'sensor.t', 'wert': 0}]}, 'aus number'), ('% ohne nenn', {'laden_grenze': [{'entity': 'number.t', 'wert': '$w', 'einheit': '%'}]}, 'nenn_w'),
                               ('A ohne Spannung', {'laden_grenze': [{'entity': 'number.t', 'wert': '$w', 'einheit': 'A'}]}, 'spannung_v'), ('Einheit Wh', {'laden_grenze': [{'entity': 'number.t', 'wert': '$w', 'einheit': 'Wh'}]}, 'einheit'),
                               ('Zahl-Wert Text', {'halten': [{'entity': 'number.t', 'wert': 'x'}]}, 'eine Zahl'), ('Option leer', {'halten': [{'entity': 'select.t', 'wert': ' '}]}, 'eine Option'),
                               ('unbekannt', {'zaubern': [{'entity': 'number.t', 'wert': 0}]}, 'unbekannt'), ('entity null', {'halten': [{'entity': None, 'wert': 0}]}, 'entity fehlt'),
                               ('fremder Schluessel', {'halten': [{'entity': 'number.t', 'wert': 0, 'x': 1}]}, '{entity, wert'), ('leer', {}, 'mindestens einem Griff'),
                               ('weich', {'halten': [{'entity': 'number.t', 'wert': 0, 'weich': 1}]}, 'weich'), ('erneuern_s', {'halten': [{'entity': 'number.t', 'wert': 0, 'erneuern_s': 5}]}, 'erneuern_s'), ('nachlesen_s an einer Zahl', {'halten': [{'entity': 'number.t', 'wert': 0, 'nachlesen_s': 300}]}, 'nachlesen_s'),
                               *[('ablauf %s' % t_, {'netzladen': G_}, 'ablauf') for t_, G_ in (
                                   ('nicht zuletzt', [{'entity': 'select.t', 'wert': 'x'}, AB_, {'entity': 'number.t', 'wert': '$w'}]), ('ohne Betriebsart', [{'entity': 'number.t', 'wert': '$w'}, AB_]),
                                   ('ohne Erneuern', [{'entity': 'number.t', 'wert': '$w'}, {'entity': 'select.t', 'wert': 'x'}, {'entity': 'number.a', 'wert': 900, 'ablauf': True}]),
                                   ('Erneuern zu selten', [{'entity': 'number.t', 'wert': '$w'}, {'entity': 'select.t', 'wert': 'x'}, dict(AB_, erneuern_s=900)]),
                                   ('ja', [{'entity': 'number.t', 'wert': '$w'}, {'entity': 'select.t', 'wert': 'x'}, dict(AB_, ablauf='ja')]))],
                               ('nur ein Knopf', {'halten': [{'entity': 'button.t', 'wert': 'press'}]}, 'nur ein Knopf'), ('Knopf an', {'halten': [{'entity': 'number.t', 'wert': 0}, {'entity': 'button.t', 'wert': 'on'}]}, 'nimmt nur press'),
                               ('$w am Knopf', {'laden_grenze': [{'entity': 'number.t', 'wert': '$w'}, {'entity': 'button.t', 'wert': '$w'}]}, 'nur an einer Zahl')]
                        bad_ = []
                        for t_, G_, txt_ in LA_:
                            W_ = json.loads(json.dumps(VA)); W_['schalten']['griffe'] = G_
                            if not any(txt_ in x_ for x_ in _geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'})):
                                bad_.append(t_)
                        W_ = json.loads(json.dumps(VA)); W_['schalten']['griffe'] = {'halten': [{'entity': 'number.t', 'wert': 0}, {'entity': 'button.t', 'wert': 'press'}]}
                        ck(_geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'}) == [], 'KNOPF_V1: Zahl und Knopf im Griff gueltig %s' % _geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'})[:1])
                        W_ = json.loads(json.dumps(VA)); W_['schalten']['griffe'] = {'netzladen': [{'entity': 'number.t', 'wert': '$w'}, {'entity': 'select.t', 'wert': 'x'}, AB_]}
                        ck(_geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'}) == [], 'GERAET_RUECKFALL_V1: Laufzeit nach der Betriebsart gueltig')
                        W_ = json.loads(json.dumps(VA)); W_['stellweg'] = None
                        if not any('nur am Stellweg hausakku' in x_ for x_ in _geraet_block_fehler(W_, 'G')):
                            bad_.append('Stellweg')
                        W_ = json.loads(json.dumps(VA)); W_['ziel'] = {'art': 'ueberschuss', 'budget_kwh_tag': 1}
                        if not any('nur mit ziel art absicht' in x_ for x_ in _geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'})):
                            bad_.append('ziel')
                        W_ = json.loads(json.dumps(VA)); W_['schalten']['bereiche'] = {'number.t_ent': [5, 5]}
                        if not _geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'}):
                            bad_.append('bereiche lo=hi')
                        W_ = json.loads(json.dumps(VA)); W_['schalten']['normal'] = 'aus'
                        if not _geraet_block_fehler(W_, 'G', ding={'platz': 'hausakku'}):
                            bad_.append('normal aus')
                        Z_ = json.loads(json.dumps(KK['geraete_vorlagen']['eigener_schalter']['vorschlag'])); Z_['ziel'] = {'art': 'absicht'}; Z_['schalten']['kontakte'][0]['entity'] = 'switch.t'
                        if not any('ziel absicht nur mit schalten art akku' in x_ for x_ in _geraet_block_fehler(Z_, 'G')):
                            bad_.append('absicht ohne akku')
                        Z_['ziel'] = {'art': 'ueberschuss', 'budget_kwh_tag': 1}; Z_['schalten']['griffe'] = {'halten': []}
                        if not any('griffe/bereiche nur bei art akku' in x_ for x_ in _geraet_block_fehler(Z_, 'G')):
                            bad_.append('griffe am Schalter')
                        ck(not bad_, 'AKKU_HA_V1: Befunde an %d Lagen %s' % (len(LA_) + 6, bad_))
                    # WP_HA_V1: schalten art wp (Griffe anheben/sperren) mit ziel absicht am Stellweg sg_ready
                    if WP_HA and 'waermepumpe_integration' in KK['geraete_vorlagen']:
                        VW = json.loads(json.dumps(KK['geraete_vorlagen']['waermepumpe_integration']['vorschlag']))
                        ck(_vorlage_fehler('waermepumpe_integration', KK['geraete_vorlagen']['waermepumpe_integration']) == [], 'WP_HA_V1: Vorlage waermepumpe_integration gueltig %s' % _vorlage_fehler('waermepumpe_integration', KK['geraete_vorlagen']['waermepumpe_integration'])[:1])
                        VW['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_hk', 'plus': 3}, {'entity': 'select.t_modus', 'wert': 'komfort'}],
                                                    'sperren': [{'entity': 'water_heater.t_ww', 'plus': -10}, {'entity': 'switch.t_frei', 'wert': 'off'}]}
                        VW['schalten']['bereiche'] = {'climate.t_hk': [15, 30]}
                        ck(_geraet_block_fehler(VW, 'G', ding={'platz': 'waermepumpe'}) == [], 'WP_HA_V1: voller Block gueltig %s' % _geraet_block_fehler(VW, 'G', ding={'platz': 'waermepumpe'})[:1])
                        LW_ = [('ohne anheben', {'sperren': [{'entity': 'number.t', 'wert': 0}]}, 'anheben Pflicht'), ('unbekannt', {'anheben': [{'entity': 'number.t', 'plus': 1}], 'zaubern': [{'entity': 'number.t', 'wert': 0}]}, 'unbekannt'),
                               ('leer', {'anheben': []}, 'Liste von Setzungen'), ('wert und plus', {'anheben': [{'entity': 'number.t', 'wert': 1, 'plus': 1}]}, '{entity, wert} oder'),
                               ('weder wert noch plus', {'anheben': [{'entity': 'number.t'}]}, '{entity, wert} oder'), ('fremder Schluessel', {'anheben': [{'entity': 'number.t', 'plus': 1, 'einheit': 'K'}]}, '{entity, wert} oder'),
                               ('sensor', {'anheben': [{'entity': 'sensor.t', 'plus': 1}]}, 'aus number'), ('zweimal', {'anheben': [{'entity': 'number.t', 'plus': 1}, {'entity': 'number.t', 'wert': 2}]}, 'zweimal'),
                               ('plus an select', {'anheben': [{'entity': 'select.t', 'plus': 1}]}, 'plus nur an einer Zahl'), ('plus 0', {'anheben': [{'entity': 'number.t', 'plus': 0}]}, 'ungleich 0'),
                               ('plus Text', {'anheben': [{'entity': 'climate.t', 'plus': '3'}]}, 'ungleich 0'), ('switch an', {'anheben': [{'entity': 'switch.t', 'wert': 'an'}]}, 'on oder off'),
                               ('Zahl-Wert Text', {'anheben': [{'entity': 'number.t', 'wert': 'x'}]}, 'eine Zahl'), ('Option leer', {'anheben': [{'entity': 'select.t', 'wert': ' '}]}, 'eine Option'),
                               ('entity null', {'anheben': [{'entity': None, 'plus': 1}]}, 'entity fehlt'),
                               ('Knopf an der WP', {'anheben': [{'entity': 'number.t', 'plus': 1}, {'entity': 'button.t', 'wert': 'press'}]}, 'aus number'),
                               ('Betriebsart zweimal', {'anheben': [{'entity': 'climate.t', 'wert': 'heat'}, {'entity': 'climate.t', 'wert': 'auto'}]}, 'zweimal'),
                               ('Betriebsart leer', {'anheben': [{'entity': 'climate.t', 'wert': ' '}]}, 'eine Zahl')]
                        AN_ = {'anheben': [{'entity': 'number.t', 'plus': 1}]}; LS_ = {'entity': 'number.l', 'wert': '$w', 'einheit': 'W'}   # WP_LEISTUNG_V1
                        LW_ += [('Leistung ' + t_, dict(AN_, leistung=x_), txt_) for t_, x_, txt_ in (
                            ('fester Wert', [dict(LS_, wert=5)], 'wert: $w'), ('Einheit', [dict(LS_, einheit='A')], 'einheit: W'), ('Prozent ohne Nennleistung', [dict(LS_, einheit='%')], 'nenn_w'),
                            ('Watt mit Nennleistung', [dict(LS_, nenn_w=100)], 'nenn_w'), ('Auswahl', [dict(LS_, entity='select.l')], 'aus number'), ('Soll-Temperatur', [dict(LS_, entity='climate.l')], 'aus number'),
                            ('zwei', [LS_, dict(LS_, entity='number.m')], 'genau eine Zahl'), ('auch in anheben', [dict(LS_, entity='number.t')], 'anderen Griff'), ('entity null', [dict(LS_, entity=None)], 'entity fehlt'))]
                        LW_ += [('$w in anheben', {'anheben': [{'entity': 'number.t', 'wert': '$w'}]}, 'nur im Griff leistung')]
                        for x_ in (LS_, dict(LS_, einheit='%', nenn_w=3000), dict(LS_, einheit='kW')):
                            W_ = json.loads(json.dumps(VW)); W_['schalten']['griffe']['leistung'] = [x_]
                            ck(_geraet_block_fehler(W_, 'G', ding={'platz': 'waermepumpe'}) == [], 'WP_LEISTUNG_V1: Griff leistung in %s gueltig' % x_['einheit'])
                        W_ = json.loads(json.dumps(VW)); W_['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t', 'wert': 'heat'}, {'entity': 'climate.t', 'plus': 2}], 'sperren': [{'entity': 'climate.t', 'wert': 'off'}, {'entity': 'water_heater.t', 'wert': 'off'}]}
                        ck(_geraet_block_fehler(W_, 'G', ding={'platz': 'waermepumpe'}) == [], 'GRIFF_MODUS_V1: Betriebsart und Soll-Temperatur derselben Entity gueltig %s' % _geraet_block_fehler(W_, 'G', ding={'platz': 'waermepumpe'})[:1])
                        bad_ = []
                        for t_, G_, txt_ in LW_:
                            W_ = json.loads(json.dumps(VW)); W_['schalten']['griffe'] = G_
                            if not any(txt_ in x_ for x_ in _geraet_block_fehler(W_, 'G', ding={'platz': 'waermepumpe'})):
                                bad_.append(t_)
                        for t_, mach_, txt_ in (('Stellweg', lambda W_: W_.update(stellweg='hausakku'), 'art wp nur am Stellweg sg_ready'),
                                                ('ziel', lambda W_: W_.update(ziel={'art': 'speicher'}), 'art wp nur mit ziel art absicht'),
                                                ('kontakte', lambda W_: W_['schalten'].update(kontakte=[{'id': 'k', 'entity': 'switch.t', 'ziel': None}]), 'art wp ohne kontakte'),
                                                ('profil', lambda W_: W_['schalten'].update(profil='stiebel_wpm_sg4'), 'art wp ohne kontakte'),
                                                ('normal aus', lambda W_: W_['schalten'].update(normal='aus'), 'schalten normal frei'),
                                                ('stufen', lambda W_: W_['schalten'].update(stufen={}), 'stufen/ziel nur bei art betriebsart'),
                                                ('bereiche lo=hi', lambda W_: W_['schalten'].update(bereiche={'climate.t_hk': [5, 5]}), 'bereiche climate.t_hk'),
                                                ('griffe kein dict', lambda W_: W_['schalten'].update(griffe=[]), 'anheben Pflicht')):
                            W_ = json.loads(json.dumps(VW)); mach_(W_)
                            if not any(txt_ in x_ for x_ in _geraet_block_fehler(W_, 'G', ding={'platz': 'waermepumpe'})):
                                bad_.append(t_)
                        ck(not bad_, 'WP_HA_V1: Befunde an %d Lagen %s' % (len(LW_) + 8, bad_))
                        ck(not any('art wp' in x_ for x_ in _geraet_block_fehler(json.loads(json.dumps(KK['geraete_vorlagen']['hausakku_ha']['vorschlag'])), 'G', vl=True)), 'WP_HA_V1: die Vorlage des Hausakkus bleibt ohne Befund zu art wp')
                        # PFLICHT_OHNE_ART_V1 + WP_SPERREN_PFLICHT_V1 am Standort mit Geraeten: die Waermepumpe ohne SG-Ready-Kontakt, ueber Griffe
                        fs_ = (KK['eintraege'].get('wp.sg4') or {}).get('feld')
                        T_ = json.loads(json.dumps(SG)); wd_ = next((d_ for d_ in T_['dinge'] if isinstance(d_.get('geraet'), dict) and d_['geraet'].get('stellweg') == WP_STELLWEG
                                                                    and fs_ in (d_.get('rollen') or {})), None)
                        if wd_ is not None and (KK['eintraege'].get('wp.sg4') or {}).get('pflicht_ohne_art') == 'wp' and (T_.get('stellwege') or {}).get(WP_STELLWEG) == 'ha_profil':
                            s11(T_); pS_ = pruefe()
                            del wd_['rollen'][fs_]; s11(T_)
                            ck('wp.sg4: keine Zuordnung' in pruefe(), 'PFLICHT_OHNE_ART_V1: ohne Kontakt und ohne Waermepumpe ueber Griffe bleibt wp.sg4 Pflicht %s' % pruefe()[-1:])
                            wd_['geraet'] = {'fassung': 'GERAET_V1', 'vorlage': 'waermepumpe_integration', 'schalten': {'griffe': {'anheben': [{'entity': 'climate.t_hk', 'plus': 3}], 'sperren': [{'entity': 'climate.t_hk', 'plus': -5}]}}}
                            T_.setdefault('ziele', {})['netz_fuer_wp'] = 'nie'; s11(T_)
                            ck(pruefe() == pS_ and geraet_zu_stellweg(WP_STELLWEG)['schalten']['art'] == 'wp', 'PFLICHT_OHNE_ART_V1: mit Waermepumpe ueber Griffe entfaellt die Pflicht wp.sg4 %s' % pruefe()[-2:])
                            del wd_['geraet']['schalten']['griffe']['sperren']; s11(T_)
                            ck(any('braucht an der Waermepumpe ueber Griffe den Griff sperren' in x_ for x_ in pruefe()), 'WP_SPERREN_PFLICHT_V1: Ziel nie ohne Griff sperren -> Befund %s' % pruefe()[-1:])
                            T_['ziele']['netz_fuer_wp'] = 'grundbedarf'; s11(T_)
                            ck(not any('Griff sperren' in x_ for x_ in pruefe()), 'WP_SPERREN_PFLICHT_V1: Ziel grundbedarf ohne sperren -> kein Befund %s' % pruefe()[-1:])
                            T_['stellwege'][WP_STELLWEG] = 'eigen'; s11(T_)
                            ck('wp.sg4: keine Zuordnung' in pruefe(), 'PFLICHT_OHNE_ART_V1: Steller eigen (niemand stellt die Griffe) -> wp.sg4 bleibt Pflicht %s' % pruefe()[-2:])
                            T_['stellwege'][WP_STELLWEG] = 'ha_profil'
                            wd_['geraet']['schalten']['griffe']['leistung'] = [{'entity': 'number.t_wp', 'wert': '$w', 'einheit': 'W'}]
                            wl_ = []
                            for st_ in ('ha_profil', 'eigen', 'niemand'):
                                T_['stellwege'][WP_STELLWEG] = st_; s11(T_); wl_.append(wp_leistung())
                            T_['stellwege'][WP_STELLWEG] = 'ha_profil'; del wd_['geraet']['schalten']['griffe']['leistung']; s11(T_); wl_.append(wp_leistung())
                            ck(wl_ == [True, False, False, False], 'WP_LEISTUNG_V1: stufenlos geplant nur, wenn die App stellt und der Griff leistung da ist %s' % wl_)
                            wd_['geraet']['schalten']['griffe'] = {'anheben': [{'entity': 'sensor.t', 'plus': 3}]}; s11(T_)
                            ck('wp.sg4: keine Zuordnung' in pruefe(), 'PFLICHT_OHNE_ART_V1: ein Geraet art wp mit Befund hebt die Pflicht nicht auf %s' % pruefe()[-2:])
                            K_ = json.loads(json.dumps(KK)); K_['eintraege']['wp.verdichter']['pflicht_ohne_art'] = 'wp'; s11(SG, K_)
                            ck(any('wp.verdichter: pflicht_ohne_art' in x_ for x_ in pruefe()), 'PFLICHT_OHNE_ART_V1: pflicht_ohne_art an einer Rolle ohne adapter sg_ready -> Befund %s' % pruefe()[-1:])
                            K_ = json.loads(json.dumps(KK)); K_['eintraege']['wp.sg4']['pflicht_ohne_art'] = 'akku'; s11(SG, K_)
                            ck(any('wp.sg4: pflicht_ohne_art' in x_ for x_ in pruefe()), 'PFLICHT_OHNE_ART_V1: pflicht_ohne_art nicht wp -> Befund %s' % pruefe()[-1:])
                            s11(S0)
                    # WAERME_V1 (V43): Block waerme, die drei Vorlagen der Stromheizung
                    if WAERME and set(WAERME_VORLAGEN) <= set(KK['geraete_vorlagen']):
                        bad_ = [(v_, _vorlage_fehler(v_, KK['geraete_vorlagen'][v_])[:1]) for v_ in WAERME_VORLAGEN if _vorlage_fehler(v_, KK['geraete_vorlagen'][v_])]
                        ck(not bad_, 'WAERME_V1: die drei Vorlagen gueltig %s' % bad_)

                        def wa_(v_, mach_=None, **roh_):
                            W_ = vorlage_mischen(KK['geraete_vorlagen'][v_]['vorschlag'], dict({'vorlage': v_}, **roh_))
                            for i_, k_ in enumerate(W_['schalten'].get('kontakte') or []):
                                k_['entity'] = k_.get('entity') or 'switch.t%d' % i_
                            if W_['schalten']['art'] == 'thermostat':
                                W_['schalten']['entity'] = W_['schalten'].get('entity') or 'climate.t'
                            for gr_ in W_['ziel'].get('fuehler') or []:
                                gr_['entities'] = [dict(x_, entity=x_.get('entity') or 'sensor.t') if isinstance(x_, dict) else x_ or 'sensor.t' for x_ in gr_['entities']]
                            if mach_:
                                mach_(W_)
                            return W_
                        NS_, RA_, TH_ = 'nachtspeicher', 'stromheizung_raum', 'stromheizung_thermostat'
                        bad_ = [(v_, _geraet_block_fehler(wa_(v_), 'G')[:1]) for v_ in (NS_, RA_, TH_) if _geraet_block_fehler(wa_(v_), 'G')]
                        ck(not bad_, 'WAERME_V1: mit Entities gueltig %s' % bad_)
                        gut_ = [wa_(NS_, waerme={'kw': 0.1, 'voll_h': 1, 'cop': 1, 'norm_c': -25, 'laden': [['22:00', '06:00'], ['13:00', '15:00']]}), wa_(NS_, waerme={'kw': 30, 'voll_h': 24, 'cop': 6, 'norm_c': 5}),
                                wa_(RA_, waerme={'plus_k': 0.5}), wa_(TH_, waerme={'plus_k': 5, 'cop': 3.2}),
                                wa_(NS_, schalten={'kontakte': [{'id': i_, 'entity': 'switch.' + i_, 'ziel': None} for i_ in ('a', 'b', 'c')]})]
                        ck(not [x_ for W_ in gut_ for x_ in _geraet_block_fehler(W_, 'G')], 'WAERME_V1: die Grenzen selbst gelten %s' % [x_ for W_ in gut_ for x_ in _geraet_block_fehler(W_, 'G')][:1])
                        W1_, W2_, W3_ = wa_(RA_, waerme={'kw': 1.4, 'plus_k': 2}), wa_(NS_, leistung={'art': 'stufen', 'w': [1000, 1500]}), wa_(RA_, ziel={'plus_k': 1})
                        ck(W1_['leistung']['w'] == 1400 and W1_['ziel']['plus_k'] == 2 and W2_['waerme']['kw'] == 2.5 and W3_['waerme']['plus_k'] == 1 and wa_(RA_)['leistung']['w'] == 2000,
                           'WAERME_V1: Leistung und plus_k folgen der genannten Zahl')
                        s_ = lambda *p_: (lambda W_: _tief_setzen(W_, p_[:-1], p_[-1]))   # noqa: E731
                        LW_ = [(NS_, s_('waerme', 'kw', 0.05), 'kw 0.05 -- eine Zahl'), (NS_, s_('waerme', 'kw', 31), 'kw 31 -- eine Zahl'), (NS_, s_('waerme', 'kw', True), 'kw True'), (NS_, lambda W_: W_['waerme'].pop('kw'), 'kw fehlt'),
                               (NS_, s_('waerme', 'voll_h', 25), 'voll_h'), (NS_, s_('waerme', 'cop', 0.9), 'cop'), (NS_, s_('waerme', 'norm_c', 6), 'norm_c'), (RA_, s_('waerme', 'plus_k', 5.5), 'plus_k 5.5 -- eine Zahl'),
                               (RA_, s_('waerme', 'plus_k', 0.4), 'plus_k 0.4 -- eine Zahl'), (NS_, s_('waerme', 'plus_k', 1), 'plus_k nur bei bauart raum'), (RA_, s_('waerme', 'voll_h', 8), 'voll_h nur bei bauart speicher'),
                               (RA_, s_('waerme', 'laden', None), 'laden nur bei bauart speicher'), (NS_, s_('waerme', 'laden', [['22:00', '22:00']]), 'waerme laden'), (NS_, s_('waerme', 'laden', []), 'waerme laden'),
                               (NS_, s_('waerme', 'laden', [['22', '06:00']]), 'waerme laden'), (NS_, s_('waerme', 'x', 1), 'unbekannten Schluesseln x'), (NS_, s_('waerme', 'bauart', 'ofen'), 'speicher oder raum'),
                               (NS_, s_('waerme', 'bauart', 'raum'), 'passt nicht zur Vorlage'), (NS_, s_('waerme', None), 'waerme -- {bauart'), (NS_, lambda W_: W_.pop('waerme'), 'waerme fehlt'), (TH_, lambda W_: W_.pop('waerme'), 'waerme fehlt'),
                               (NS_, s_('leistung', 'w', 2000), 'widersprechen sich'), (NS_, s_('stellweg', 'sg_ready'), 'stellweg null'), (NS_, s_('schalten', 'normal', 'aus'), 'bleibt ohne die App an'),
                               (NS_, s_('ziel', {'art': 'ueberschuss', 'budget_kwh_tag': 1}), 'folgt dem Plan'), (NS_, s_('woraus', 'noetig', 'immer', False), 'noetig immer true'),
                               (NS_, s_('schalten', 'kontakte', [{'id': i_, 'entity': 'switch.' + i_, 'ziel': None} for i_ in 'abcd']), 'hoechstens 3 Schalter'), (NS_, s_('fassung', 'GERAET_V1'), 'ein Schalter ist normal aus'),
                               (RA_, lambda W_: (s_('fassung', 'GERAET_V2')(W_), s_('schalten', 'normal', 'an')(W_)), 'ist ohne die App aus'), (RA_, lambda W_: W_['ziel']['fuehler'].append(dict(W_['ziel']['fuehler'][0], id='b')), 'genau einer Fuehlergruppe'),
                               (RA_, s_('schalten', 'kontakte', [{'id': 'a', 'entity': 'switch.a', 'ziel': None}]), 'folgt der einen Fuehlergruppe'), (RA_, s_('ziel', 'plus_k', 3), 'dieselbe Zahl'),
                               (RA_, s_('woraus', 'noetig', 'immer', False), 'auch ohne Plan'), (RA_, s_('woraus', 'noetig', 'ohne_plan', False), 'auch ohne Plan'), (RA_, s_('woraus', 'budget', {'heute_kwh': 0, 'max_kwh': 1, 'max_kwh_vorladen': 1}), 'ohne ueberschuss und budget'),
                               (TH_, s_('schalten', 'entity', 'switch.t'), 'ein Thermostat climate'), (TH_, s_('schalten', 'entity', None), 'entity fehlt'), (TH_, s_('schalten', 'normal', 'aus'), 'normal frei'), (TH_, s_('schalten', 'griffe', {}), 'nur entity und normal frei'),
                               (TH_, s_('ziel', {'art': 'ueberschuss', 'budget_kwh_tag': 1}), 'art thermostat nur mit ziel'), (TH_, s_('stellweg', 'sg_ready'), 'stellweg null')]
                        bad_ = []
                        for v_, mach_, txt_ in LW_:
                            f_ = _geraet_block_fehler(wa_(v_, mach_), 'G')
                            if not any(txt_ in x_ for x_ in f_):
                                bad_.append((v_, txt_, f_[:1]))
                        ck(not bad_, 'WAERME_V1: Befunde an %d Lagen %s' % (len(LW_), bad_))
                        if WASSER and set(WASSER_VORLAGEN) <= set(KK['geraete_vorlagen']):   # WARMWASSER_PLAN_V1
                            EB_, WP_ = 'elektroboiler', 'ww_waermepumpe'; WW_ = {'liter': 300, 'personen': 4, 'cop': 3, 'eigen_c': 50, 'hoch_c': 60, 'netz': True, 'warm': None, 'warm_c': None, 'fuehler': None, 'hygiene': None}
                            HY_ = {'c': 60, 'halten_min': 60, 'alle_tage': 7}; F_ = 'sensor.t_boiler'

                            def ww_(v_, mach_=None, **wasser_):
                                return wa_(v_, mach_, wasser=dict(WW_ if v_ == WP_ else {'fuehler': F_}, **wasser_), **({'ziel': {'soll': 55}} if v_ == WP_ else {}))
                            gut_ = [ww_(EB_), ww_(WP_), wa_(WP_, ziel={'soll': 55}), ww_(EB_, hygiene=HY_), ww_(WP_, hygiene=HY_, hoch_c=50), ww_(EB_, warm=[['05:30', '08:00'], ['22:00', '01:00']], warm_c=45), ww_(WP_, warm=None, warm_c=None),
                                    ww_(EB_, liter=30, personen=1, cop=1, eigen_c=35, eigen_k=2, hoch_c=35), ww_(WP_, liter=2000, personen=20, cop=6, eigen_c=70, eigen_k=20, hoch_c=80, netz=False),
                                    ww_(WP_, lambda W_: W_.update(ziel={'art': 'absicht'}, schalten={'art': 'betriebsart', 'entity': 'water_heater.t', 'normal': 'eco', 'ziel': None, 'stufen': [{'id': 'wp', 'wert': 'auto'}, {'id': 'heizstab', 'wert': 'strom'}]},
                                                                  leistung={'art': 'stufen', 'w': [500, 1500], 'messung': None}))]
                            bad_ = [x_ for W_ in gut_ for x_ in _geraet_block_fehler(W_, 'G')]
                            ck(not bad_ and not _vorlage_fehler(EB_, KK['geraete_vorlagen'][EB_]), 'WARMWASSER_PLAN_V1: Boiler und Waermepumpe gueltig, auch ohne Block wasser an der Waermepumpe und an den Grenzen selbst %s' % bad_[:1])
                            ck('wasser' not in wa_(WP_), 'WARMWASSER_PLAN_V1: die Vorlage der Waermepumpe schlaegt keinen Block vor, sonst aenderte sich ein bestehendes Haus von selbst')
                            LW_ = [(ww_(EB_, x=1), 'unbekannten Schluesseln x'), (wa_(NS_, wasser=dict(WW_)), 'nur an den Vorlagen'), (ww_(EB_, liter=29), 'liter 29 -- eine Zahl'), (ww_(EB_, liter=True), 'liter True'), (ww_(EB_, liter=None), 'liter fehlt'),
                                   (ww_(EB_, personen=0), 'personen 0'), (ww_(WP_, cop=6.5), 'cop 6.5'), (ww_(EB_, eigen_c=None), 'eigen_c fehlt'), (ww_(EB_, eigen_c=71, hoch_c=75), 'eigen_c 71'), (ww_(EB_, eigen_k=1), 'eigen_k 1'), (ww_(EB_, hoch_c=81), 'hoch_c 81'),
                                   (ww_(EB_, netz=None), 'netz -- true oder false'), (ww_(EB_, warm=[], warm_c=45), 'warm --'), (ww_(EB_, warm=[['06:00', '06:00']], warm_c=45), 'warm --'), (ww_(EB_, warm=[['6', '08:00']], warm_c=45), 'warm --'),
                                   (ww_(EB_, warm=[['06:00', '08:00']]), 'nur zusammen'), (ww_(EB_, warm_c=45), 'nur zusammen'), (ww_(EB_, fuehler='boiler'), 'keine entity_id'), (ww_(EB_, fuehler=None), 'fuehler fehlt'), (ww_(EB_, hoch_c=None), 'hoch_c fehlt'),
                                   (ww_(EB_, eigen_c=66), 'liegt ueber der hoechsten'), (ww_(EB_, hygiene={'c': 60}), 'hygiene --'), (ww_(WP_, hygiene=dict(HY_, alle_tage=0)), 'hygiene alle_tage 0'), (ww_(EB_, hygiene=HY_, hoch_c=60), 'zu tief dafuer'),
                                   (ww_(EB_, s_('stellweg', 'sg_ready')), 'eigenen Stellweg'), (ww_(EB_, s_('schalten', 'normal', 'aus')), 'bleibt ohne die App an'), (ww_(EB_, s_('ziel', {'art': 'ueberschuss', 'budget_kwh_tag': 1})), 'folgt dem Plan -- ziel'),
                                   (ww_(EB_, s_('woraus', 'noetig', 'immer', False)), 'ohne Vorgabe des Plans an'), (ww_(EB_, s_('schutz', 'zeitfenster', [['06:00', '08:00']])), 'keine Zeitfenster'), (ww_(EB_, lambda W_: W_.pop('wasser')), 'wasser fehlt'),
                                   (ww_(EB_, s_('wasser', 5)), 'wasser -- {liter'), (ww_(EB_, s_('schalten', 'profil', 'x')), 'kein Profil'), (ww_(WP_, lambda W_: W_['schalten'].update(art='schalter', normal='an')), 'ohne die App aus')]
                            bad_ = [(txt_, _geraet_block_fehler(W_, 'G')[:1]) for W_, txt_ in LW_ if not any(txt_ in x_ for x_ in _geraet_block_fehler(W_, 'G'))]
                            ck(not bad_, 'WARMWASSER_PLAN_V1: Befunde an %d Lagen %s' % (len(LW_), bad_))
                            s21(g21('v21w', {'vorlage': EB_, 'schalten': {'kontakte': [{'id': 'boiler', 'entity': 'switch.v21w', 'ziel': None}]}, 'wasser': {'fuehler': F_}})); p_, n_ = pruefe(), stellweg('ding_v21w')['normal']
                            ck(p_ == p0 and n_['wort'] == 'normal' and n_['text'].startswith('an'), 'WARMWASSER_PLAN_V1: Boiler am Standort gueltig, ohne die App an %s %s' % (p_[-1:], n_))
                        s21(g21('v21n', {'vorlage': NS_, 'schalten': {'kontakte': [{'id': 'speicher', 'entity': 'switch.v21n', 'ziel': None}]}, 'waerme': {'kw': 4}})); p_, n_ = pruefe(), stellweg('ding_v21n')['normal']
                        ck(p_ == p0 and geraet('v21n')['leistung']['w'] == 4000 and n_ == {'wort': 'normal', 'zusatz': {}, 'text': 'an (alle Kontakte an)'}, 'WAERME_V1: Nachtspeicher am Standort gueltig, Normalzustand an %s' % p_[-1:])
                        s21(g21('v21t', {'vorlage': TH_, 'schalten': {'entity': 'climate.v21t'}})); p_, n_ = pruefe(), stellweg('ding_v21t')['normal']
                        ck(p_ == p0 and n_['wort'] == 'normal' and 'Soll-Temperatur' in n_['text'], 'WAERME_V1: Thermostat am Standort gueltig, Normalzustand die gemerkte Soll-Temperatur %s' % p_[-1:])
                        s21(g21('v21t', {'vorlage': TH_})); ck(any('entity fehlt' in x_ for x_ in pruefe()), 'WAERME_V1: Thermostat ohne Entity -> Befund')
                    if AKKU_HA and S0 is not None and 'hausakku_ha' in KK['geraete_vorlagen'] and any(d_.get('platz') == AKKU_STELLWEG for d_ in S0['dinge']):   # GRIFFE_EIGEN_V1
                        T_ = json.loads(json.dumps(S0)); hd_ = next(d_ for d_ in T_['dinge'] if d_.get('platz') == AKKU_STELLWEG)
                        hd_['geraet'] = {'fassung': 'GERAET_V1', 'vorlage': 'hausakku_ha', 'schalten': {'griffe': {'halten': [{'entity': 'number.t_ent', 'wert': 0}]}}}
                        T_.setdefault('stellwege', {})[AKKU_STELLWEG] = 'ha_profil'; s11(T_)
                        ck(not any('entity fehlt' in x_ for x_ in pruefe()) and geraet_zu_stellweg(AKKU_STELLWEG)['schalten']['griffe'] == {'halten': [{'entity': 'number.t_ent', 'wert': 0}]},
                           'GRIFFE_EIGEN_V1: nur der Griff halten gewaehlt -> die Griffe der Vorlage ohne Entity fallen weg %s' % pruefe()[-1:])
                        s11(S0)
                    s21(g21('v21h', {'vorlage': 'haushaltsgeraet_stecker'})); ck(pruefe() == p0 and geraet('v21h')['schalten']['art'] == 'empfehlung' and geraet('v21h')['fassung'] == 'GERAET_V1', 'V21: nur die Vorlage genannt (Empfehlung) -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(schalten={}))); ck(len(pruefe()) == len(p0) + 1 and any('Kontakt 1 (schalter): ohne entity' in x for x in pruefe()) and wg(geraet, 'v21a') == 'ValueError', 'V21: Entity der Vorlage nicht gefuellt (null) -> Befund')
                    s21(g21('v21a', k21(stellweg=None)), stellwege={'ding_v21a': 'ha_profil'}, nicht_scharf={'ding_v21a': 'ohne Test'})
                    r_ = stellweg('ding_v21a')
                    ck(pruefe() == p0 and r_['steller'] == 'ha_profil' and r_['normal'] == {'wort': 'aus', 'zusatz': {}, 'text': 'aus (alle Kontakte aus)'} and r_['art'] == 'entity' and r_['ding'] == 'v21a'
                       and 'geraet' not in r_ and test_steller('ding_v21a') == ['ha_profil'] and nicht_scharf() == {'ding_v21a': 'ohne Test'} and stellwege_dinge() == [] and geraet('v21a')['steller'] == 'ha_profil',
                       'V21: stellweg(ding_<id>) eines Geraets -- Steller, Normalzustand, Art entity, ohne Beschreibung; nicht_scharf gilt; stellwege_dinge() unveraendert %s' % pruefe()[-1:])
                    for st_ in ('eigen', 'evcc', 'x', ['ha_profil']):
                        s21(g21('v21a', k21()), stellwege={'ding_v21a': st_}); ck(len(pruefe()) == len(p0) + 1 and wg(stellweg, 'ding_v21a') == 'ValueError' and wg(geraet, 'v21a') == 'ValueError', 'V21: Steller %r am Geraet -> Befund, stellweg() und geraet() werfen' % (st_,))
                    # FRIST_V1 (19.12.2026): ziel art frist
                    ZF_ = {'art': 'frist', 'alle_tage': 7, 'dauer_min': 120, 'kwh': 3.0, 'fertig_bis': '17:00'}
                    s21(g21('v21f', k21(ziel=ZF_))); ck(pruefe() == p0 and geraet('v21f')['ziel']['art'] == 'frist', 'FRIST_V1: ziel frist am Schalter -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v21f', k21(ziel=dict(ZF_, alle_tage={'entity': 'input_number.v21f_tage', 'vorgabe': 7})))); ck(pruefe() == p0, 'FRIST_V1: alle_tage als Verweis -> gueltig %s' % pruefe()[-1:])
                    for fz_, m_ in (({'alle_tage': 0}, 'alle_tage'), ({'alle_tage': 61}, 'alle_tage'), ({'dauer_min': 5}, 'dauer_min'), ({'kwh': -1}, 'kwh'),
                                    ({'fertig_bis': '7 Uhr'}, 'fertig_bis'), ({'alle_tage': 'x'}, 'alle_tage')):
                        s21(g21('v21f', k21(ziel=dict(ZF_, **fz_)))); ck(any(m_ in x_ and 'v21f' in x_ for x_ in pruefe()) and wg(geraet, 'v21f') == 'ValueError', 'FRIST_V1: %s -> Befund %s' % (fz_, [x_ for x_ in pruefe() if x_ not in p0][:1]))
                    s21(g21('v21f', k21(ziel={k_: v_ for k_, v_ in ZF_.items() if k_ != 'fertig_bis'}))); ck(any('ziel frist ohne fertig_bis' in x_ for x_ in pruefe()), 'FRIST_V1: Pflichtfeld fehlt -> Befund')
                    for fz_, n_ in (([['22:00', '06:00']], 0), ([['11:00', '12:30'], ['15:00', '16:30']], 1), ([['11:00', '13:00']], 0), ([['10:00', '11:00'], ['11:00', '12:00']], 0), ([['23:00', '23:59'], ['23:59', '01:00']], 0), ([['00:00', '01:30']], 1)):
                        s21(g21('v21f', k21(ziel=ZF_, schutz={'zeitfenster': fz_}))); ck(sum('passt in kein' in x_ for x_ in pruefe()) == n_, 'P1-B40: 120 min in %s -> %s' % (fz_, 'Befund' if n_ else 'gueltig'))
                    gf_ = k21(ziel=ZF_, woraus={'gern': {'absicht': False}})
                    s21(g21('v21f', gf_)); ck(any('ziel frist braucht' in x_ for x_ in pruefe()), 'P1-B40: Pflichtlauf hoert nicht auf den Plan -> Befund')
                    # BETRIEBSART_V1 (ANLAGE_V27, 20.12.2026): schalten art betriebsart
                    SB_ = {'art': 'betriebsart', 'kontakte': [], 'entity': 'water_heater.v21w', 'normal': 'eco', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'hs', 'wert': 'electric'}]}
                    LB_ = {'art': 'stufen', 'w': [500, 2000]}
                    def b21(sch_=None, **ueber_):
                        return k21(schalten=dict(SB_, **(sch_ or {})), leistung=ueber_.pop('leistung', LB_), **ueber_)
                    s21(g21('v21w', b21())); ck(pruefe() == p0 and geraet('v21w')['schalten']['art'] == 'betriebsart' and geraet('v21w')['schalten']['stufen'][1]['wert'] == 'electric',
                                               'BETRIEBSART_V1: water_heater mit zwei Stufen -> gueltig %s' % pruefe()[-1:])
                    ck(('water_heater.v21w', 'entity', None) in _schreib_entities(geraet('v21w')), 'BETRIEBSART_V1: die Entity zaehlt als geschrieben (zwei Schreiber)')
                    for e_ in ('select.v21w', 'input_select.v21w'):
                        s21(g21('v21w', b21({'entity': e_}))); ck(pruefe() == p0, 'BETRIEBSART_V1: %s -> gueltig %s' % (e_, pruefe()[-1:]))
                    s21(g21('v21w', b21(stellweg=None)), stellwege={'ding_v21w': 'ha_profil'}, nicht_scharf={'ding_v21w': 'ohne Test'})
                    ck(stellweg('ding_v21w')['normal']['text'] == 'zurueck auf die Normal-Betriebsart', 'BETRIEBSART_V1: Normalzustand im Stellweg ist die Normal-Betriebsart')
                    for fb_, m_ in ((b21({'entity': 'switch.v21w'}), 'falsche Domain'), (b21({'entity': 'x'}), 'keine entity_id'),
                                    (b21({'kontakte': [{'id': 'k', 'entity': 'switch.v21a', 'ziel': None}]}), 'ohne kontakte'), (b21({'schritt': 1}), 'ohne kontakte'),
                                    (b21({'normal': 3}), 'der Name einer Betriebsart'), (b21({'stufen': []}), 'schalten stufen'),
                                    (b21({'stufen': [{'id': 's%d' % i_, 'wert': 'm%d' % i_} for i_ in range(BA_STUFEN_MAX + 1)]}, leistung={'art': 'stufen', 'w': [1] * (BA_STUFEN_MAX + 1)}), 'schalten stufen'),
                                    (b21({'stufen': [{'id': 'wp', 'wert': 'eco'}]}, leistung={'art': 'stufen', 'w': [500]}), 'Normal-Betriebsart'),
                                    (b21({'stufen': [{'id': 'a', 'wert': 'x'}, {'id': 'b', 'wert': 'x'}]}), 'doppelt'),
                                    (b21({'stufen': [{'id': 'a', 'wert': 'x'}, {'id': 'a', 'wert': 'y'}]}), 'doppelt'),
                                    (b21({'stufen': [{'id': 'a'}]}, leistung={'art': 'stufen', 'w': [500]}), '{id, wert}'),
                                    (b21(leistung={'art': 'stufen', 'w': [500]}), 'Betriebsarten'),
                                    (k21(schalten={'stufen': SB_['stufen']}), 'nur bei art betriebsart'),
                                    (b21({'ziel': 'ww'}), 'keine Fuehler-Gruppe')):
                        if fb_['schalten'].get('ziel') is not None:
                            fb_['ziel'] = {'art': 'temperatur_halten', 'fuehler': [{'id': 'oben', 'entities': ['sensor.v21w_c'], 'wahl': 'erster', 'bereich': [0, 95]}], 'soll': 55, 'hysterese_k': 5}
                        s21(g21('v21w', fb_)); ck(any(m_ in x_ and 'v21w' in x_ for x_ in pruefe()) and wg(geraet, 'v21w') == 'ValueError', 'BETRIEBSART_V1: %s -> Befund %s' % (m_, [x_ for x_ in pruefe() if x_ not in p0][:1]))
                    s21(g21('v21w', b21({'entity': None, 'normal': None, 'stufen': [{'id': 'wp', 'wert': None}]}, leistung={'art': 'stufen', 'w': [500]})))
                    ck(any('entity fehlt (art betriebsart)' in x_ for x_ in pruefe()) and any('ohne wert' in x_ for x_ in pruefe()) and any('normal fehlt' in x_ for x_ in pruefe()), 'BETRIEBSART_V1: Luecken ausserhalb einer Vorlage -> Befund')
                    s21(g21('v21f', k21(ziel=dict(ZF_, frueh_tage=4, fuehler='sensor.v21f_ww_c', erledigt_c=67)))); ck(pruefe() == p0, 'FRIST_TEMP_V1: frueh_tage, fuehler und erledigt_c -> gueltig %s' % pruefe()[-1:])
                    TF_ = dict(ZF_, fuehler='sensor.v21f_ww_c', erledigt_c=60)   # LEGIO_NACHWEIS_V1
                    for ho_, m_ in ((60, None), ({'entity': 'input_number.v21f_min', 'vorgabe': 30}, None), (0, 'halten_min 0'), (241, 'halten_min 241'), ('x', 'halten_min')):
                        s21(g21('v21f', k21(ziel=dict(TF_, halten_min=ho_)))); ck(pruefe() == p0 if m_ is None else any(m_ in x_ for x_ in pruefe()), 'LEGIO_NACHWEIS_V1: halten_min %r -> %s %s' % (ho_, m_ or 'gueltig', pruefe()[-1:]))
                    s21(g21('v21f', k21(ziel=dict(ZF_, halten_min=60)))); ck(any('halten_min nur mit fuehler' in x_ for x_ in pruefe()), 'LEGIO_NACHWEIS_V1: ohne Fuehler keine Haltezeit')
                    s21(g21('v21f', k21(ziel=dict(ZF_, frueh_tage=9)))); ck(pruefe() == p0, 'FRIST_TEMP_V1: frueh_tage ueber alle_tage -> gueltig (gilt als alle_tage) %s' % pruefe()[-1:])
                    for fz_, m_ in (({'frueh_tage': 61}, 'frueh_tage'), ({'frueh_tage': 0}, 'frueh_tage'), ({'fuehler': 'sensor.x'}, 'nur zusammen'), ({'fuehler': 'kein id', 'erledigt_c': 67}, 'keine entity_id'),
                                    ({'fuehler': 'sensor.x', 'erledigt_c': 'heiss'}, 'erledigt_c')):
                        s21(g21('v21f', k21(ziel=dict(ZF_, **fz_)))); ck(any(m_ in x_ and 'v21f' in x_ for x_ in pruefe()), 'FRIST_TEMP_V1: %s -> Befund %s' % (fz_, [x_ for x_ in pruefe() if x_ not in p0][:1]))
                    s21(g21('v21f', {'vorlage': 'haushaltsgeraet_stecker', 'ziel': ZF_})); ck(any('ziel frist nur mit schalten art schalter' in x_ for x_ in pruefe()), 'FRIST_V1: Empfehlung statt Schalter -> Befund %s' % [x_ for x_ in pruefe() if x_ not in p0][:2])
                    global FRIST
                    FRIST = False
                    try:
                        s21(g21('v21f', k21(ziel=ZF_))); ck(any('abgeschaltet (FRIST)' in x_ for x_ in pruefe()), 'FRIST_V1: Schalter FRIST aus -> Befund, nie still')
                    finally:
                        FRIST = True
                    s11(S0)
                    # kaputte Bloecke: je Regel ein Befund, geraet() und geraete() werfen, ein heiles zweites Geraet bleibt lesbar
                    for tag_, b_, muster_ in (('kein Objekt', 'switch.x', 'geraet str statt'), ('Pflicht fehlt', {k_: v_ for k_, v_ in k21(vorlage=None, **{k2_: VS[k2_] for k2_ in ('rang', 'schalten', 'leistung', 'ziel', 'woraus')}).items()}, 'Pflichtfelder fehlen: schutz'),
                                              ('fassung', k21(fassung='GERAET_V3'), 'fassung'), ('Vorlage unbekannt', k21(vorlage='gibt_es_nicht'), 'unbekannte Vorlage'),
                                              ('Schluessel fremd', k21(farbe='rot'), 'unbekannte Schluessel farbe'), ('schalten art', k21(schalten={'art': 'dimmer'}), 'schalten art'),
                                              ('ziel art', k21(ziel={'art': 'glueck'}), 'ziel art'), ('Profil unbekannt', k21(schalten={'profil': 'gibt_es_nicht'}), 'unbekanntes Profil'),
                                              ('Kontakt-Domain', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'sensor.v21a', 'ziel': None}]}), 'falscher Domain'),
                                              ('Kontakt light', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'light.v21a', 'ziel': None}]}), 'falscher Domain'),
                                              ('Kontakt-id doppelt', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21a', 'ziel': None}, {'id': 'k', 'entity': 'switch.v21b', 'ziel': None}]}, leistung={'art': 'stufen', 'w': [1, 2]}, woraus={'gern': {'ueberschuss': {'ein_w': [2, 3], 'aus_w': [1, 2]}}}), 'doppelt'),
                                              ('Verweis ohne entity', k21(ziel={'budget_kwh_tag': {'entity': None, 'vorgabe': 2}}), 'Verweis ohne entity'),
                                              ('Bedingung ohne op', k21(schutz={'sperren': [{'entity': 'sensor.v21_t', 'wert': 1, 'unlesbar': 'wahr', 'text': 't'}]}), 'Bedingung ohne op'),
                                              ('Bedingung ohne entity', k21(schutz={'freigabe': {'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 't'}}), 'Bedingung ohne entity'),
                                              ('Bedingung unlesbar', k21(woraus={'gern': {'wenn': [{'entity': 'sensor.v21_t', 'op': '==', 'wert': 1}]}}), 'unlesbar'),
                                              ('Sperre ohne text', k21(schutz={'sperren': [{'entity': 'sensor.v21_t', 'op': '<', 'wert': 1, 'unlesbar': 'wahr'}]}), 'ohne text'),
                                              ('Stufen-Laenge', k21(leistung={'art': 'stufen', 'w': [1, 2]}), 'leistung w hat 2 Stufen, schalten 1 Kontakte'), ('aus_w ueber ein_w', k21(woraus={'gern': {'ueberschuss': {'ein_w': [100], 'aus_w': [200]}}}), 'aus_w ueber ein_w'),
                                              ('ha_regel', k21(ha_regel=['switch.v21a']), 'ha_regel'), ('ha_regel_ids', k21(ha_regel_ids=[]), 'ha_regel_ids'),
                                              ('Stellweg unbekannt', k21(stellweg='gibt_es_nicht'), 'stellweg'), ('Stellweg ohne ha_profil', k21(stellweg='auto'), 'ha_profil nicht moeglich'),
                                              ('Stellweg anderer Platz', k21(stellweg='heizkurve'), 'gehoert an den Platz'), ('sollwert am Schalter', k21(ziel={'art': 'sollwert'}), 'sollwert nur mit'),
                                              ('Zahl in Schalter-Domain', k21(vorlage='heizkurve', stellweg=None, schalten={'entity': 'switch.v21_hk'}, ziel={'basis_auto': None}), 'falsche Domain'),
                                              ('temperatur ohne soll', k21(ziel={'art': 'temperatur_halten', 'fuehler': [{'id': 'r', 'entities': ['sensor.v21_t'], 'wahl': 'erster', 'bereich': [0, 40]}], 'hysterese_k': 1}), 'soll fehlt'),
                                              ('Kontakt auf fremde Gruppe', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21a', 'ziel': 'x'}]}, ziel={'art': 'temperatur_halten', 'soll': 20, 'fuehler': [{'id': 'r', 'entities': ['sensor.v21_t'], 'wahl': 'erster', 'bereich': [0, 40]}], 'hysterese_k': 1}), 'Fuehler-Gruppe'),
                                              ('Gruppe bereich', k21(ziel={'art': 'temperatur_halten', 'soll': 20, 'fuehler': [{'id': 'r', 'entities': ['sensor.v21_t'], 'wahl': 'erster', 'bereich': [40, 0]}], 'hysterese_k': 1}), 'bereich'),
                                              ('zeitfenster', k21(schutz={'zeitfenster': [['8:00', '20:00']]}), 'zeitfenster'), ('ablauf_s', k21(schutz={'ablauf_s': 0}), 'ablauf_s'),
                                              ('fremd_aus', k21(schutz={'fremd_aus': ['switch.x']}), 'fremd_aus'), ('Empfehlung mit Kontakt', k21(schalten={'art': 'empfehlung'}), 'empfehlung stellt nie'),
                                              ('zeuge kaputt', k21(zeuge={'art': 'x', 'entities': {'a': 'kein eid'}}), 'zeuge'),
                                              ('umschalten_sperren kein Text', k21(umschalten_sperren=[{'entity': 'input_boolean.v21_u', 'op': '==', 'wert': 'on', 'unlesbar': 'wahr'}]), 'umschalten_sperren'),
                                              ('umschalten_sperren keine Liste', k21(umschalten_sperren={'x': 1}), 'umschalten_sperren'),
                                              ('umschalten_vorlagen keine Liste', k21(umschalten_vorlagen={'titel': 'a', 'md5': 'a' * 32}), 'umschalten_vorlagen'),
                                              ('umschalten_vorlagen md5 kurz', k21(umschalten_vorlagen=[{'titel': 'a', 'md5': 'a' * 31}]), 'umschalten_vorlagen'),
                                              ('umschalten_vorlagen md5 gross', k21(umschalten_vorlagen=[{'titel': 'a', 'md5': 'A' * 32}]), 'umschalten_vorlagen'),
                                              ('umschalten_vorlagen titel leer', k21(umschalten_vorlagen=[{'titel': ' ', 'md5': 'a' * 32}]), 'umschalten_vorlagen'),
                                              ('umschalten_vorlagen fremder Schluessel', k21(umschalten_vorlagen=[{'titel': 'a', 'md5': 'a' * 32, 'x': 1}]), 'umschalten_vorlagen'), ('zeuge fremder Schluessel', k21(zeuge={'art': 'x', 'entities': {'a': 'sensor.v21_z'}, 'farbe': 1}), 'zeuge')):
                        s21(g21('v21a', b_), g21('v21h', {'vorlage': 'haushaltsgeraet_stecker'}))
                        neu_ = [x for x in pruefe() if x not in p0]
                        ck(len(neu_) >= 1 and all(x.startswith('Geraet v21a:') for x in neu_) and any(muster_ in x for x in neu_) and wg(geraet, 'v21a') == 'ValueError' and wg(geraete) == 'ValueError'
                           and wg(geraet, 'v21h') is None, 'V21: Block kaputt (%s) -> Befund mit %r, geraet()/geraete() werfen, das heile Geraet bleibt lesbar %s' % (tag_, muster_, neu_[:2]))
                    s21(g21('v21a', k21(zeuge={'art': 'bad_manager', 'entities': {'aktiv': 'input_boolean.v21_z', 'freigabe': {'k': 'binary_sensor.v21_z'}}, 'schwellen': {'ein_w': [1], 'aus_w': [1]}})))
                    ck(pruefe() == p0 and geraet('v21a')['zeuge']['art'] == 'bad_manager', 'V21: zeuge im Geraet (ZEUGE_BLOCK_V1) -> gueltig, mitgeliefert %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(umschalten_sperren=[{'entity': 'input_boolean.v21_u', 'op': '==', 'wert': 'on', 'unlesbar': 'wahr', 'text': 'u'}])))
                    ck(pruefe() == p0 and geraet('v21a')['umschalten_sperren'][0]['text'] == 'u', 'V21: umschalten_sperren (UMSCHALTEN_SPERREN_V1) -> gueltig %s' % pruefe()[-1:])
                    UV_ = [{'titel': 'WP Startbedingung', 'md5': 'ecb56fcd' + '0' * 24}, {'titel': 'WP Stop Freigabe', 'md5': '0123456789abcdef' * 2}]
                    s21(g21('v21a', k21(umschalten_vorlagen=UV_))); ck(pruefe() == p0 and geraet('v21a')['umschalten_vorlagen'] == UV_, 'V22: umschalten_vorlagen (UMSCHALTEN_VORLAGEN_V1) -> gueltig, mitgeliefert %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(umschalten_vorlagen=[]))); ck(pruefe() == p0, 'V22: umschalten_vorlagen leer -> gueltig')
                    s21(g21('v21a', k21())); ck(wg(geraet, 'v21x') == 'KeyError' and wg(stellweg, 'ding_v21x') == 'KeyError', 'V21: unbekanntes Geraet -> KeyError')
                    T21 = s21(g21('v21a', k21()), stellwege={'ding_v21x': 'ha_profil'}); ck(any('Stellweg ding_v21x: kein Ding mit stellweg' in x for x in pruefe()), 'V21: Eintrag stellwege ding_<id> ohne Geraet -> Befund wie V20')
                    # Stellweg doppelt: dasselbe Ding mit Stellweg je Ding (V20) und Geraet ohne Katalog-Stellweg
                    SWd = {'art': 'entity', 'entity': 'switch.v21_d', 'woerter': {'aus': 'off', 'an': 'on'}, 'normal': {'wort': 'aus', 'text': 'aus'}, 'ablauf_s': 300, 'integration': 'test'}
                    s21(g21('v21a', k21(), stellweg=SWd), stellen_sperre={'integrationen': [], 'geraete': []}); ck(any('Stellweg ding_v21a doppelt' in x for x in pruefe()) and wg(stellweg, 'ding_v21a') == 'ValueError', 'V21: Stellweg je Ding und Geraet am selben Ding -> doppelt, stellweg() wirft')
                    # zwei Schreiber
                    GW_ = {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.v21', 'plus': 3}], 'sperren': [{'entity': 'climate.v21', 'wert': 'off'}]}}
                    ck(_schreib_entities({'schalten': GW_}) == [('climate.v21', 'griff', None)], 'GRIFF_SCHREIBER_V1: ein Griff zaehlt als geschrieben, einmal je Entity')
                    s21(g21('v21a', b21({'entity': 'water_heater.v21w'})), g21('v21b', k21(ha_regel=[], ha_regel_ids=[], schalten={'art': 'wp', 'kontakte': [], 'griffe': {'anheben': [{'entity': 'water_heater.v21w', 'wert': 55}]}})))
                    ck(sum(1 for x in pruefe() if 'zwei Schreiber -- water_heater.v21w gehoert zugleich' in x) == 2, 'GRIFF_SCHREIBER_V1: Griff der Waermepumpe = Entity eines anderen Geraets -> Befund an beiden %s' % pruefe()[-3:])
                    for r_, n_, e_ in (('eigen', 1, 'number.evcc_residualpower'), ('evcc', 0, 'number.evcc_residualpower'), (None, 0, 'number.evcc_residualpower'),
                                       ('eigen', 1, 'number.sensor_evcc_prioritysoc'), ('eigen', 0, 'number.akku_priority_soc'), ('eigen', 0, 'number.evcc_reserve')):   # GRIFF_EVCC_V1: nur, solange die App den Rahmen selbst stellt
                        s21(g21('v21b', k21(ha_regel=[], ha_regel_ids=[], schalten={'art': 'wp', 'kontakte': [], 'griffe': {'anheben': [{'entity': e_, 'wert': 55}]}})),
                            **({'stellwege': {'evcc_rahmen': r_}} if r_ else {}))
                        ck(sum(1 for x in pruefe() if 'stellt die App schon selbst in evcc' in x and e_ in x) == n_, 'GRIFF_EVCC_V1: Griff auf ein Feld, das der Rahmen stellt (%s, %s) -> %d Befund' % (r_, e_, n_))
                    ck(sorted(D2_STELLT) == sorted(e_['feld'] for r_, e_ in KK['eintraege'].items() if r_.startswith('d2.') and (e_.get('hilfe') or {}).get('art') == 'stellen')
                       and all(KK['eintraege'][r_]['platz'] == 'zusatzakku' for r_ in ('d2.modus', 'd2.last_w', 'd2.ladegrenze')), 'GRIFF_D2_V1: die Felder stehen so im Katalog')
                    for f_, dom_, pl_, n_ in [(f_, d_, 'zusatzakku', 1) for f_, d_ in (('betriebsart', 'select'), ('abgabe_w', 'number'), ('ladegrenze', 'number'))] + [
                            ('soc', 'sensor', 'zusatzakku', 0), ('entladegrenze', 'number', 'zusatzakku', 0)]:   # GRIFF_D2_V1: nur, was die App dort stellt, nie ein Messwert oder eine Einstellung
                        T_ = s21(g21('v21b', k21(ha_regel=[], ha_regel_ids=[], schalten={'art': 'wp', 'kontakte': [], 'griffe': {'anheben': [{'entity': dom_ + '.v21_d2', 'wert': 55}]}})))
                        T_['dinge'] = [d_ for d_ in T_['dinge'] if d_.get('platz') != pl_] + [{'id': 'v21z', 'art': 'stromspeicher', 'platz': pl_, 'rollen': {f_: dom_ + '.v21_d2'}}]; s11(T_)
                        ck(sum(1 for x in pruefe() if 'Geraet v21b: zwei Schreiber -- %s.v21_d2 stellt die App schon am Zusatzakku (Rolle v21z/%s)' % (dom_, f_) in x) == n_, 'GRIFF_D2_V1: Griff auf %s des Zusatzakkus -> %d Befund %s' % (f_, n_, pruefe()[-2:]))
                    T_ = s21(g21('v21b', k21(ha_regel=[], ha_regel_ids=[], stellweg='sg_ready', schalten={'art': 'wp', 'kontakte': [], 'griffe': {'anheben': [{'entity': 'number.v21_d2', 'wert': 55}]}})), stellwege={'sg_ready': 'niemand'})
                    T_['dinge'] = [d_ for d_ in T_['dinge'] if d_.get('platz') != 'zusatzakku'] + [{'id': 'v21z', 'art': 'stromspeicher', 'platz': 'zusatzakku', 'rollen': {'abgabe_w': 'number.v21_d2'}}]; s11(T_)
                    ck(not any('stellt die App schon am Zusatzakku' in x for x in pruefe()), 'GRIFF_D2_V1: stellt niemand die Waermepumpe, sperrt ihr gemerkter Griff nichts %s' % pruefe()[-2:])
                    for r_, w_, f_, n_ in (('eigen', 'ha_profil', 'schieber_stellwert', 1), ('eigen', 'ha_profil', 'vorlauf_max_c', 0), ('niemand', 'ha_profil', 'schieber_stellwert', 0), (None, 'ha_profil', 'schieber_stellwert', 1), ('eigen', 'niemand', 'schieber_stellwert', 0)):   # GRIFF_HK_V1: nur, solange die App die Heizkurve selbst stellt
                        T_ = s21(g21('v21b', k21(ha_regel=[], ha_regel_ids=[], stellweg='sg_ready', schalten={'art': 'wp', 'kontakte': [], 'griffe': {'anheben': [{'entity': 'number.v21_hk', 'plus': 5}]}})), stellwege=dict({'sg_ready': w_}, **({'heizkurve': r_} if r_ else {})))
                        T_['dinge'] = [d_ for d_ in T_['dinge'] if d_.get('platz') != 'haus'] + [{'id': 'v21z', 'art': 'waermespeicher', 'platz': 'haus', 'rollen': {f_: 'number.v21_hk'}}]; s11(T_)
                        ck(sum(1 for x in pruefe() if 'Geraet v21b: zwei Schreiber -- number.v21_hk stellt die App schon an der Heizkurve (Rolle v21z/%s)' % f_ in x) == n_, 'GRIFF_HK_V1: Griff auf %s der Heizkurve, Steller %s und %s -> %d Befund %s' % (f_, r_, w_, n_, pruefe()[-2:]))
                    s21(g21('v21a', k21()), g21('v21b', k21(ha_regel=[], ha_regel_ids=[]))); ck(sum(1 for x in pruefe() if 'zwei Schreiber -- switch.v21a gehoert zugleich' in x) == 2, 'V21: dieselbe Kontakt-Entity an zwei Geraeten -> Befund an beiden')
                    s21(g21('v21a', k21()), {k_: v_ for k_, v_ in g21('v21d', None, stellweg=dict(SWd, entity='switch.v21a')).items() if k_ != 'geraet'}, stellen_sperre={'integrationen': [], 'geraete': []})
                    ck(any('Geraet v21a: zwei Schreiber -- switch.v21a ist zugleich der Stellweg je Ding von v21d' in x for x in pruefe()), 'V21: Kontakt = Entity eines Stellwegs je Ding -> zwei Schreiber')
                    rs_ = next(((d_['id'], f_, w_, d_.get('platz')) for d_ in S0['dinge'] if d_.get('platz') in stellweg_plaetze() for f_, w_ in sorted((d_.get('rollen') or {}).items()) if isinstance(w_, str) and w_.split('.')[0] in ('switch', 'input_boolean')), None)
                    if rs_ is not None:
                        s21(g21('v21a', k21(schalten={'kontakte': [{'id': 'k', 'entity': rs_[2], 'ziel': None}]}))); ck(any('zugleich die Rolle %s/%s' % rs_[:2] in x for x in pruefe()) and wg(geraet, 'v21a') == 'ValueError', 'V21: Kontakt = Stellglied einer Rolle an einem anderen Stellweg -> zwei Schreiber')
                        sw_r = next((n_ for n_, x_ in KK['stellwege'].items() if x_.get('platz') == rs_[3] and 'ha_profil' in x_.get('steller', [])), None)
                        if sw_r is not None:
                            T_ = json.loads(json.dumps(S0)); [d_.update(geraet=k21(stellweg=sw_r, ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': rs_[2], 'ziel': None}]})) for d_ in T_['dinge'] if d_['id'] == rs_[0]]
                            s11(T_); ck(pruefe() == p0 and geraet(rs_[0])['stellweg'] == sw_r, 'V21: Kontakt = Stellglied des eigenen Katalog-Stellwegs (%s) -> erlaubt %s' % (sw_r, pruefe()[-1:]))
                    K21 = json.loads(json.dumps(KK))
                    K21['geraete_profile']['v21p'] = {'text': 'Probe', 'ein': [{'dienst': 'switch.turn_off', 'entity': ['switch.v21a'], 'bei_fehler': 'weiter', 'text': 'Abwurf'},
                                                                                {'dienst': 'switch.turn_on', 'entity': 'switch.v21p', 'bestaetige': {'entity': 'sensor.v21p', 'wert': '4', 'frist_s': 60},
                                                                                 'ohne_bestaetigung': [{'dienst': 'switch.turn_off', 'entity': 'switch.v21p', 'bei_fehler': 'abbrechen', 'text': 'aus'}], 'bei_fehler': 'abbrechen', 'text': 'an'}],
                                                       'aus': [{'dienst': 'switch.turn_off', 'entity': 'switch.v21p', 'bei_fehler': 'weiter', 'text': 'aus', 'warte_s': 5}], 'halten': {'ein': [], 'aus': []}}
                    GP = g21('v21p', k21(name='P', ha_regel=['automation.v21p'], ha_regel_ids=['v21p'], schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21p', 'ziel': None}], 'profil': 'v21p'}))
                    s21(g21('v21a', k21()), GP, K_=K21); ck(any('Geraet v21a: zwei Schreiber -- switch.v21a schreibt auch das Geraet v21p' in x and 'ohne schutz.fremd_aus' in x for x in pruefe()) and geraete_hinweise() == [], 'V21: Profil eines anderen Geraets schaltet den Kontakt, ohne fremd_aus -> zwei Schreiber')
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), GP, K_=K21)
                    ck(pruefe() == p0 and geraete_hinweise() == ['Geraet v21a: automation.v21p (Geraet v21p) darf switch.v21a nur AUS schalten (schutz.fremd_aus)'] and len(geraete()) == 2, 'V21: dasselbe mit fremd_aus -> erlaubt, Hinweis, kein Befund %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.andere']})), GP, K_=K21); ck(any('ohne schutz.fremd_aus' in x for x in pruefe()), 'V21: fremd_aus nennt eine andere Automation -> zwei Schreiber')
                    K22 = json.loads(json.dumps(K21)); K22['geraete_profile']['v21p']['ein'][0]['dienst'] = 'switch.turn_on'
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), GP, K_=K22); ck(any('switch.v21a schreibt auch das Geraet v21p (switch.turn_on)' in x for x in pruefe()), 'V21: fremd_aus, aber das Profil schaltet AN -> zwei Schreiber')
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), K_=K21); ck(pruefe() == p0 and geraete_hinweise() == ['Geraet v21a: automation.v21p darf es nur AUS schalten (schutz.fremd_aus)'], 'V21: fremd_aus ohne Geraet dahinter -> nur Hinweis')
                    # GERAET_OHNE_HA_V1 (ANLAGE_V24): fremd_aus nennt das Geraet selbst (geraet:<id>), das Profil-Geraet hat keine ha_regel
                    GP0 = g21('v21p', k21(name='P', ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21p', 'ziel': None}], 'profil': 'v21p'}))
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['geraet:v21p']})), GP0, K_=K21)
                    ck(pruefe() == p0 and geraete_hinweise() == ['Geraet v21a: geraet:v21p (Geraet v21p) darf switch.v21a nur AUS schalten (schutz.fremd_aus)'], 'V24: fremd_aus geraet:<id>, Geraet ohne ha_regel -> erlaubt, Hinweis %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['geraet:v21q']})), GP0, K_=K21); ck(any('ohne schutz.fremd_aus' in x for x in pruefe()), 'V24: fremd_aus nennt ein anderes Geraet -> zwei Schreiber')
                    s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), GP0, K_=K21); ck(any('ohne schutz.fremd_aus' in x for x in pruefe()), 'V24: fremd_aus nennt eine Automation, die das Profil-Geraet nicht hat -> zwei Schreiber')
                    for tag_, fa_ in (('Grossbuchstaben', ['geraet:V21P']), ('doppelt', ['geraet:v21p', 'geraet:v21p']), ('ohne id', ['geraet:']), ('kein Text', [7])):
                        s21(g21('v21a', k21(schutz={'fremd_aus': fa_})), GP0, K_=K21); ck(any('fremd_aus -- eine Liste' in x for x in pruefe()), 'V24: fremd_aus %s -> Befund' % tag_)
                    globals()['GERAET_OHNE_HA'] = False
                    try:
                        s21(g21('v21a', k21(schutz={'fremd_aus': ['geraet:v21p']})), GP0, K_=K21); ck(any('fremd_aus -- eine Liste verschiedener automation.<entity>' in x for x in pruefe()), 'V24 mit GERAET_OHNE_HA False: geraet:<id> -> Befund (wie V23)')
                    finally:
                        globals()['GERAET_OHNE_HA'] = True
                    # PROFIL_PLATZHALTER_V1: das Profil nennt Platzhalter, der Standort loest auf (profil())
                    s11(S0); kr_ = next((k_ for k_, e_ in zuordnungen() if '[' not in k_ and isinstance(e_, str) and (KK['eintraege'].get(k_) or {}).get('gruppe') == 'rolle'), None); kl_ = next((k_ for k_, e_ in sorted(KK['eintraege'].items()) if e_.get('liste')), None)
                    if kr_ is not None:
                        er_ = ent(kr_)
                        K25 = json.loads(json.dumps(K21))
                        K25['geraete_profile']['v21p']['ein'] = [{'dienst': 'switch.turn_off', 'entity': '$fremd_aus', 'nur_wenn': {'eine': [{'entity': '$fremd_aus', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch'}]}, 'bei_fehler': 'weiter', 'text': 'Abwurf'},
                                                                 {'dienst': 'switch.turn_on', 'entity': '$kontakt', 'bestaetige': {'entity': '$rolle:' + kr_, 'wert': '4', 'frist_s': 60},
                                                                  'ohne_bestaetigung': [{'dienst': 'persistent_notification.create', 'entity': None, 'wert': {'title': 't', 'message': "Ist {{ states('$rolle:%s') }} / $kontakt:k" % kr_}, 'bei_fehler': 'weiter', 'text': 'm'}],
                                                                  'bei_fehler': 'abbrechen', 'text': 'an'},
                                                                 {'dienst': 'switch.turn_off', 'entity': '$fremd_aus', 'bei_fehler': 'weiter', 'text': 'Abwurf ohne Bedingung'}]
                        K25['geraete_profile']['v21p']['aus'] = [{'dienst': 'switch.turn_off', 'entity': '$kontakt:k', 'entity_je_grund': None, 'bei_fehler': 'weiter', 'text': 'aus'}]
                        del K25['geraete_profile']['v21p']['aus'][0]['entity_je_grund']
                        s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), g21('v21b', k21(ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21b', 'ziel': None}]}, schutz={'fremd_aus': ['automation.v21p']})), GP, K_=K25)
                        P_ = profil('v21p'); e0_ = P_['ein'][0]; e1_ = P_['ein'][1]
                        ck(pruefe() == p0 and e0_['entity'] == ['switch.v21a', 'switch.v21b'] and [b_['entity'] for b_ in e0_['nur_wenn']['eine']] == ['switch.v21a', 'switch.v21b']
                           and e1_['entity'] == 'switch.v21p' and e1_['bestaetige']['entity'] == er_ and e1_['ohne_bestaetigung'][0]['wert']['message'] == "Ist {{ states('%s') }} / switch.v21p" % er_
                           and P_['aus'][0]['entity'] == 'switch.v21p' and P_['ein'][2]['entity'] == ['switch.v21a', 'switch.v21b'] and '$' not in json.dumps(P_) and profil(geraet('v21p')) == P_ and profil('v21a') is None and len(geraete_hinweise()) == 2,
                           'V21 Platzhalter: $fremd_aus (Liste und je Entity eine Bedingung), $kontakt, $kontakt:<id>, $rolle (auch im Text) aufgeloest, fremd_aus als Hinweis %s' % pruefe()[-1:])
                        s21(g21('v21a', k21(schutz={'fremd_aus': ['geraet:v21p']})), dict(GP, geraet=dict(GP['geraet'], ha_regel=[], ha_regel_ids=[])), K_=K25)
                        ck(pruefe() == p0 and profil('v21p')['ein'][0]['entity'] == ['switch.v21a'] and profil('v21p')['ein'][2]['entity'] == ['switch.v21a'], 'V24 Platzhalter: $fremd_aus ueber geraet:<id> (Profil-Geraet ohne ha_regel) aufgeloest %s' % pruefe()[-1:])
                        s21(g21('v21a', k21()), GP, K_=K25); ck(pruefe() == p0 and [s_['text'] for s_ in profil('v21p')['ein']] == ['an'], 'V21 Platzhalter: $fremd_aus leer -> die Schritte entfallen (mit und ohne Bedingung) %s' % pruefe()[-1:])
                        for tag_, aend_, muster_ in (('Kontakt-id fehlt', lambda K_: K_['geraete_profile']['v21p']['aus'][0].update(entity='$kontakt:gibt_es_nicht'), '$kontakt:gibt_es_nicht nicht aufloesbar'),
                                                     ('Liste als Rolle', lambda K_: K_['geraete_profile']['v21p']['aus'][0].update(entity='$rolle:' + str(kl_)), 'nicht aufloesbar'),
                                                     ('$fremd_aus im bestaetige', lambda K_: K_['geraete_profile']['v21p']['ein'][1]['bestaetige'].update(entity='$fremd_aus'), 'bestaetige')):
                            K26 = json.loads(json.dumps(K25)); aend_(K26)
                            s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), GP, K_=K26)
                            ck(any(muster_ in x for x in pruefe()) and wg(profil, 'v21p') == 'ValueError' and wg(geraet, 'v21p') == 'ValueError', 'V21 Platzhalter kaputt (%s) -> Befund, profil() und geraet() werfen %s' % (tag_, [x for x in pruefe() if x not in p0][:1]))
                        K27 = json.loads(json.dumps(K25)); K27['geraete_profile']['v21p']['aus'][0]['entity'] = '$rolle:gibt.es_nicht'
                        s11(S0, K27); ck(any('Platzhalter $rolle:gibt.es_nicht -- kein Schluessel des Katalogs' in x for x in pruefe()), 'V21 Platzhalter: $rolle ohne Schluessel des Katalogs -> Befund am Katalog')
                        K28 = json.loads(json.dumps(K25)); K28['geraete_profile']['v21p']['aus'][0]['entity'] = '$irgendwas'
                        s11(S0, K28); ck(any('entity' in x and 'Platzhalter' in x for x in pruefe()), 'V21 Platzhalter: unbekannte Form -> Befund am Katalog')
                        K29 = json.loads(json.dumps(K25)); K29['geraete_profile']['v21p']['aus'][0]['entity'] = '$rolle:' + kr_
                        s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), GP, K_=K29)
                        ck(any(('%s ist zugleich die Rolle' % er_) in x for x in pruefe()), 'V21 Platzhalter: die aufgeloeste Entity zaehlt bei den zwei Schreibern (Rolle eines anderen Dings) %s' % [x for x in pruefe() if x not in p0][:1])
                        s21(g21('v21a', k21(schutz={'fremd_aus': ['automation.v21p']})), dict(GP, geraet=dict(GP['geraet'], schalten={'kontakte': [{'id': 'k', 'entity': None, 'ziel': None}], 'profil': 'v21p'})), K_=K25)
                        ck(any('$kontakt nicht aufloesbar' in x for x in pruefe()), 'V21 Platzhalter: Kontakt ohne entity -> $kontakt nicht aufloesbar')
                    # Profile und Vorlagen des Katalogs
                    for tag_, aend_, muster_ in (('Schritt ohne text', lambda K_: K_['geraete_profile']['v21p']['aus'][0].pop('text'), 'ohne text'),
                                                 ('bei_fehler', lambda K_: K_['geraete_profile']['v21p']['aus'][0].update(bei_fehler='egal'), 'bei_fehler'),
                                                 ('Dienst ohne entity', lambda K_: K_['geraete_profile']['v21p']['aus'][0].pop('entity'), 'ohne entity'),
                                                 ('warten ohne bestaetige', lambda K_: K_['geraete_profile']['v21p']['aus'][0].update(dienst=None), 'bestaetige fehlt'),
                                                 ('ohne_bestaetigung ohne bestaetige', lambda K_: K_['geraete_profile']['v21p']['ein'][1].pop('bestaetige'), 'ohne_bestaetigung nur'),
                                                 ('nur_wenn kaputt', lambda K_: K_['geraete_profile']['v21p']['aus'][0].update(nur_wenn={'alle': [], 'eine': []}), 'nur_wenn'),
                                                 ('halten fehlt', lambda K_: K_['geraete_profile']['v21p'].pop('halten'), 'halten'),
                                                 ('Profile keine Tabelle', lambda K_: K_.update(geraete_profile=['v21p']), 'geraete_profile: kein Abschnitt'),
                                                 ('Vorlage Art falsch', lambda K_: K_['geraete_vorlagen']['eigener_schalter'].update(schalten_art='zahl'), 'Vorlage eigener_schalter'),
                                                 ('Vorlage kaputt', lambda K_: K_['geraete_vorlagen']['heizstab_ww']['vorschlag']['schutz'].pop('ablauf_s'), 'Vorlage heizstab_ww'),
                                                 ('Vorlage nennt sich anders', lambda K_: K_['geraete_vorlagen']['umwaelzpumpe']['vorschlag'].update(vorlage='x'), 'Vorlage umwaelzpumpe')):
                        K23 = json.loads(json.dumps(K21)); aend_(K23)
                        s11(S0, K23); ck(any(muster_ in x for x in pruefe()) and len(pruefe()) > len(p0), 'V21: Katalog kaputt (%s) -> Befund %s' % (tag_, [x for x in pruefe() if x not in p0][:1]))
                    K24 = json.loads(json.dumps(KK)); del K24['geraete_vorlagen']; del K24['geraete_profile']
                    s11(S0, K24); ck(pruefe() == p0 and geraete() == [], 'V21: Katalog ohne Geraete-Abschnitte (V35) -> kein Befund am Standort ohne Geraete')
                    s21(g21('v21a', k21()), K_=K24); ck(any('unbekannte Vorlage' in x for x in pruefe()), 'V21: Geraet mit Vorlage, Katalog ohne Vorlagen -> Befund')
                    # Steller nicht eigen an einem Katalog-Stellweg mit eigen: zwei Steller -- ausser ein heiles Geraet mit ha_regel steht dort (GERAET_V1 par. 0)
                    xh_ = KK['stellwege'].get('heizkurve') or {}
                    dh_ = next((d_ for d_ in S0['dinge'] if d_.get('platz') == xh_.get('platz')), None)
                    if dh_ is not None and 'eigen' in xh_.get('steller', []) and 'ha_profil' in xh_.get('steller', []) and xh_.get('baustein') is None:
                        HK = {'fassung': 'GERAET_V1', 'vorlage': 'heizkurve', 'name': 'HK', 'stellweg': 'heizkurve', 'ha_regel': ['automation.v21_hk'], 'ha_regel_ids': ['v21_hk'],
                              'schalten': {'entity': 'input_number.v21_hk'}, 'ziel': {'basis_auto': {'entity': 'input_boolean.v21_hk', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'aus'}}}
                        def shk(hk_):
                            T_ = json.loads(json.dumps(S0)); T_['stellwege'] = dict(T_.get('stellwege') or {}, heizkurve='ha_profil')
                            [d_.update(geraet=hk_) for d_ in T_['dinge'] if d_['id'] == dh_['id'] and hk_ is not None]; s11(T_)
                        shk(None); ck(any('Stellweg heizkurve: Steller ha_profil' in x and 'zwei Steller' in x for x in pruefe()), 'V21: heizkurve ha_profil ohne Geraet -> zwei Steller (wie V14)')
                        shk(HK); ck(pruefe() == p0 and geraet_zu_stellweg('heizkurve')['id'] == dh_['id'] and geraet(dh_['id'])['steller'] == 'ha_profil' and stellweg('heizkurve')['steller'] == 'ha_profil',
                                    'V21: heizkurve ha_profil mit Geraet und ha_regel -> kein Befund %s' % pruefe()[-1:])
                        shk(dict(HK, ha_regel=[], ha_regel_ids=[])); ck(pruefe() == p0 and geraet_zu_stellweg('heizkurve')['id'] == dh_['id'], 'V24 GERAET_OHNE_HA_V1: heiles Geraet ohne ha_regel -> kein Befund zwei Steller %s' % pruefe()[-1:])
                        globals()['GERAET_OHNE_HA'] = False
                        try:
                            shk(dict(HK, ha_regel=[], ha_regel_ids=[])); ck(any('zwei Steller' in x for x in pruefe()), 'V24 mit GERAET_OHNE_HA False: Geraet ohne ha_regel -> zwei Steller bleibt (wie V21)')
                        finally:
                            globals()['GERAET_OHNE_HA'] = True
                        T_ = json.loads(json.dumps(S0)); T_['stellwege'] = dict(T_.get('stellwege') or {}, heizkurve='niemand'); [d_.update(geraet=HK) for d_ in T_['dinge'] if d_['id'] == dh_['id']]
                        s11(T_); ck(any('Stellweg heizkurve: Steller niemand' in x and 'zwei Steller' in x for x in pruefe()), 'V21: Steller niemand mit Geraet -> zwei Steller bleibt (die HA-Regel stellt weiter)')
                        shk(dict(HK, schalten={'entity': 'switch.v21_hk'})); ck(any('zwei Steller' in x for x in pruefe()) and any('falsche Domain' in x for x in pruefe()), 'V21: kaputtes Geraet -> zwei Steller bleibt')
                        T_ = json.loads(json.dumps(S0)); [d_.update(geraet=HK) for d_ in T_['dinge'] if d_['id'] == dh_['id']]
                        T_['dinge'].append({'id': 'v21_hk2', 'art': dh_['art'], 'platz': dh_['platz'], 'text': 'x', 'rollen': {}, 'kennwerte': {}, 'geraet': dict(HK, schalten={'entity': 'input_number.v21_hk2'}, ha_regel=['automation.v21_hk2'])})
                        s11(T_); ck(sum(1 for x in pruefe() if 'Stellweg heizkurve doppelt' in x) == 2 and wg(geraet_zu_stellweg, 'heizkurve') == 'ValueError', 'V21: zwei Geraete am selben Stellweg -> Befund an beiden %s' % [x for x in pruefe() if x not in p0][:1])
                    # STELLEN_SPERRE_V1 auf Geraete-Ebene (pruefe_stellen)
                    pw_ = next(((d_['id'], d_['platz'], w_) for d_ in S0['dinge'] if d_.get('platz') in stellweg_plaetze() for w_ in (d_.get('rollen') or {}).values() if isinstance(w_, str)), None)
                    if pw_ is not None:
                        GA = {'entities': {pw_[2]: {'geraet': 'g_wr', 'integration': 'wr'}, 'switch.v21a': {'geraet': 'g_frei', 'integration': 'wr'}, 'switch.v21b': {'geraet': 'g_wr', 'integration': 'wr'}},
                              'geraete': {'g_wr': {'ueber': None}, 'g_frei': {'ueber': None}}}
                        s21(g21('v21a', k21())); ck(pruefe_stellen(GA) == [], 'V21 Sperre: Kontakt an einem freien Geraet, gleiche Integration wie ein Stellweg -> frei (Integrations-Ebene gilt fuer Geraete nicht) %s' % pruefe_stellen(GA)[:1])
                        s21(g21('v21a', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21b', 'ziel': None}]}))); ck(any('Geraet v21a: zwei Schreiber -- switch.v21b' in x for x in pruefe_stellen(GA)), 'V21 Sperre: Kontakt an einem Geraet hinter einem Stellweg -> zwei Schreiber')
                        s21(g21('v21a', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21c', 'ziel': None}]}))); ck(any('switch.v21c nicht gegen zwei Schreiber geprueft' in x for x in pruefe_stellen(GA)), 'V21 Sperre: Kontakt nicht in der Geraeteliste -> nicht geprueft')
                        s21(g21('v21a', k21(schalten={'kontakte': [{'id': 'k', 'entity': 'input_boolean.v21c', 'ziel': None}]}))); ck(pruefe_stellen(GA) == [], 'V21 Sperre: ein Helfer ohne Registry -> kein Befund (haengt nie an einem Geraet)')
                        swp_ = next((n_ for n_, x_ in KK['stellwege'].items() if x_.get('platz') == pw_[1] and 'ha_profil' in x_.get('steller', [])), None)
                        if swp_ is not None:
                            T_ = json.loads(json.dumps(S0)); [d_.update(geraet=k21(stellweg=swp_, ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21b', 'ziel': None}]})) for d_ in T_['dinge'] if d_['id'] == pw_[0]]
                            s11(T_); ck(not any('switch.v21b' in x and 'zwei Schreiber' in x for x in pruefe_stellen(GA)), 'V21 Sperre: das Geraet am eigenen Katalog-Stellweg -- sein Platz sperrt es nicht %s' % pruefe_stellen(GA)[:1])
                    # Rueckweg: GERAET = False
                    s21(g21('v21a', k21()), stellwege={'ding_v21a': 'ha_profil'}); GERAET = False
                    try:
                        ck(any('abgeschaltet' in x for x in pruefe()) and wg(stellweg, 'ding_v21a') == 'KeyError' and wg(geraet, 'v21a') == 'ValueError', 'V21: Schalter GERAET aus -> pruefe() sagt es, kein Stellweg des Geraets')
                    finally:
                        GERAET = True
                    T_ = s21(g21('v21a', k21())); T_['entwurf'] = True; s11(T_); ck(wg(geraete) == 'ValueError' and geraete_hinweise() == [], 'V21: Entwurf -> geraete() wirft (wie dinge())')
                    # der Standort selbst mit seinen Geraeten (falls er welche traegt): kein Befund, die Ausnahmen als Hinweis
                    if any('geraet' in d_ for d_ in SG['dinge']):
                        s11(SG); nfa_ = sum(len((d_['geraet'].get('schutz') or {}).get('fremd_aus') or []) for d_ in SG['dinge'] if isinstance(d_.get('geraet'), dict))
                        ck(pruefe() == p0 and len(geraete()) == sum(1 for d_ in SG['dinge'] if 'geraet' in d_) and (len(geraete_hinweise()) >= nfa_) and stellwege_dinge() == [],
                           'V21: der Standort mit Geraeten -> kein Befund, %d Geraete, %d Hinweise %s' % (sum(1 for d_ in SG['dinge'] if 'geraet' in d_), len(geraete_hinweise()), pruefe()[-1:]))
                        ohne_t_ = lambda x_: {k_: ohne_t_(v_) for k_, v_ in x_.items() if k_ != 'text'} if isinstance(x_, dict) else ([ohne_t_(v_) for v_ in x_] if isinstance(x_, list) else x_)
                        ck(all('$' not in json.dumps(ohne_t_({k_: profil(g_)[k_] for k_ in ('ein', 'aus', 'halten')})) for g_ in geraete() if (g_.get('schalten') or {}).get('profil')), 'V21: die Profile des Standorts sind ganz aufgeloest (ohne Texte)')
                        ck(ohne_geraete(SG, KK) == S0 and not any('geraet' in d_ for d_ in S0['dinge']), 'V21: ohne_geraete() nimmt Bloecke und ihre Stellweg-Eintraege')
                        # ANLAGE_V22 SPEICHER_REGEL_V1: ziel.art speicher mit regel (WP_GERAET par. 1) -- am Geraet des Standorts, das eine Regel traegt
                        wp_ = next((d_['id'] for d_ in SG['dinge'] if isinstance(d_.get('geraet'), dict) and isinstance(d_['geraet'].get('ziel'), dict) and 'regel' in d_['geraet']['ziel']), None)
                        if wp_ is not None:
                            def s22(aend_, *extra):
                                T_ = json.loads(json.dumps(SG)); d_ = next(x_ for x_ in T_['dinge'] if x_['id'] == wp_); aend_(d_['geraet']['ziel'], d_['geraet'])
                                T_['dinge'] += [json.loads(json.dumps(x_)) for x_ in extra]; s11(T_); return [x_ for x_ in pruefe() if x_ not in p0]
                            ck(s22(lambda z_, g_: None) == [] and geraet(wp_)['ziel']['regel'] in SPEICHER_REGELN, 'V22: das Geraet mit Regel am Standort -> kein Befund')
                            for tag_, aend_, muster_ in (('regel unbekannt', lambda z_, g_: z_.update(regel='gibt_es_nicht'), 'regel'),
                                                         ('regel kein Text', lambda z_, g_: z_.update(regel=7), 'regel'),
                                                         ('e fehlt', lambda z_, g_: z_.pop('e'), 'ziel speicher e --'),
                                                         ('e Pflicht fehlt', lambda z_, g_: z_['e'].pop('sg_zustand'), 'ohne Pflicht-Schluessel sg_zustand'),
                                                         ('e Pflicht floor fehlt', lambda z_, g_: z_['e'].pop('floor'), 'ohne Pflicht-Schluessel floor'),
                                                         ('e unbekannter Schluessel', lambda z_, g_: z_['e'].update(farbe='sensor.v22_x'), 'unbekannten Schluesseln farbe'),
                                                         ('e keine entity', lambda z_, g_: z_['e'].update(aktiv='kein eid'), 'e.aktiv'),
                                                         ('e null am Standort', lambda z_, g_: z_['e'].update(soc=None), 'e.soc'),
                                                         ('geraete_w kein Liste', lambda z_, g_: z_['e'].update(geraete_w='sensor.v22_x'), 'e.geraete_w'),
                                                         ('geraete_w leer', lambda z_, g_: z_['e'].update(geraete_w=[]), 'e.geraete_w'),
                                                         ('geraete_w doppelt', lambda z_, g_: z_['e'].update(geraete_w=['sensor.v22_x', 'sensor.v22_x']), 'e.geraete_w'),
                                                         ('Einzel-Schluessel als Liste', lambda z_, g_: z_['e'].update(netz_w=['sensor.v22_x']), 'e.netz_w'),
                                                         ('e.kontakt fremd', lambda z_, g_: z_['e'].update(kontakt='switch.v22_fremd'), 'kein Kontakt des Geraets'),
                                                         ('w kein Objekt', lambda z_, g_: z_.update(w=[1]), 'ziel speicher w --'),
                                                         ('w unbekannter Schluessel', lambda z_, g_: z_.setdefault('w', {}).update(farbe={'entity': 'input_number.v22', 'vorgabe': 1}), 'w mit unbekannten Schluesseln farbe'),
                                                         ('w kein Verweis', lambda z_, g_: z_.setdefault('w', {}).update(akku_reserve=15), 'w.akku_reserve'),
                                                         ('w ohne entity', lambda z_, g_: z_.setdefault('w', {}).update(akku_reserve={'entity': None, 'vorgabe': 15}), 'Verweis ohne entity'),
                                                         ('w vorgabe Text', lambda z_, g_: z_.setdefault('w', {}).update(akku_reserve={'entity': 'input_number.v22', 'vorgabe': 'abc'}), 'vorgabe'),
                                                         ('ziel fremder Schluessel', lambda z_, g_: z_.update(farbe=1), 'ziel speicher mit unbekannten Schluesseln farbe'),
                                                         ('zaehler_heartbeat kein counter', lambda z_, g_: z_['e'].update(zaehler_heartbeat='input_number.v22_hb'), 'e.zaehler_heartbeat')):
                                n_ = s22(aend_)
                                sw_ = next(x_ for x_ in SG['dinge'] if x_['id'] == wp_)['geraet'].get('stellweg')   # WP_STELLER_V1 (Paket 8): mit Steller ha_profil macht ein
                                zs_ = 'Stellweg %s: Steller ha_profil, aber ein Ding am Platz' % sw_                  # kaputtes Geraet den Stellweg zu zwei Stellern (gewollt)
                                ck(len(n_) >= 1 and all(x_.startswith('Geraet %s:' % wp_) or (x_.startswith(zs_) and (SG.get('stellwege') or {}).get(sw_) == 'ha_profil') for x_ in n_)
                                   and any(muster_ in x_ for x_ in n_) and wg(geraet, wp_) == 'ValueError',
                                   'V22: ziel speicher kaputt (%s) -> Befund mit %r, geraet() wirft %s' % (tag_, muster_, n_[:1]))
                            ck(s22(lambda z_, g_: (z_.pop('regel'), z_.pop('e'), z_.pop('w', None), z_.update(_bau='1b'))) == [], 'V22: ziel speicher ohne regel (Form V21, Schluessel mit _) -> kein Befund (wie V21)')
                            ck(s22(lambda z_, g_: z_.pop('w', None)) == [], 'V22: ohne w -> kein Befund (die Vorgaben der Vorlagen gelten)')
                            ck(s22(lambda z_, g_: z_['e'].update(zaehler_heartbeat='counter.v22_hb')) == [], 'V22: zaehler_heartbeat (counter) -> kein Befund')
                            n_ = s22(lambda z_, g_: z_['e'].update(zaehler_heartbeat='counter.v22_hb'), g21('v22h', k21(ha_regel=['automation.v22h'], ha_regel_ids=['v22h'], schalten={'kontakte': [{'id': 'k', 'entity': 'counter.v22_hb', 'ziel': None}]})))
                            ck(any('zwei Schreiber -- counter.v22_hb' in x_ for x_ in n_), 'V22: zaehler_heartbeat zaehlt fuer zwei Schreiber (das Geraet schreibt ihn) %s' % n_[:2])
                            ck(s22(lambda z_, g_: [z_['e'].pop(k_) for k_ in list(z_['e']) if k_ not in SPEICHER_REGELN[z_['regel']]['e_pflicht']]) == [], 'V22: nur die Pflicht-Schluessel -> kein Befund')
                            ck(s22(lambda z_, g_: z_.setdefault('w', {}).update(kap={'entity': 'input_number.v22', 'vorgabe': None})) == [], 'V22: w mit vorgabe null -> kein Befund')
                            e_lies_ = (geraet(wp_)['ziel']['e'] or {}).get('aktiv') if s22(lambda z_, g_: None) == [] else None
                            if _eid_ok(e_lies_):   # gelesen ist nicht geschrieben: ein anderes Geraet darf eine Entity aus e schalten (die Regel liest sie nur)
                                n_ = s22(lambda z_, g_: None, g21('v22l', k21(ha_regel=['automation.v22l'], ha_regel_ids=['v22l'], schalten={'kontakte': [{'id': 'k', 'entity': e_lies_, 'ziel': None}]})))
                                ck(not any('zwei Schreiber' in x_ and e_lies_ in x_ for x_ in n_), 'V22: eine Entity aus ziel.e zaehlt nie als Schreiber %s' % n_[:1])
                            pr_ = profil(wp_) if s22(lambda z_, g_: None) == [] else None
                            cz_ = sorted({v_ for s_ in (pr_ or {}).get('aus', []) for v_ in (s_.get('entity_je_grund') or {}).values()})
                            if cz_:   # die aufgeloesten Entities des Profils zaehlen: ein Kontakt eines anderen Geraets auf einem Zaehler des Profils -> zwei Schreiber
                                n_ = s22(lambda z_, g_: None, g21('v22z', k21(ha_regel=['automation.v22z'], ha_regel_ids=['v22z'], schalten={'kontakte': [{'id': 'k', 'entity': cz_[0], 'ziel': None}]})))
                                ck(any(('zwei Schreiber -- %s' % cz_[0]) in x_ and 'Geraet %s' % wp_ in x_ for x_ in n_), 'V22: die aufgeloeste Entity des Profils (%s) zaehlt fuer zwei Schreiber %s' % (cz_[0], n_[:2]))
                    # ---------------------------------------------------------------- ANLAGE_V23 (Paket 13 Strang A): MERGE_APP_V1, EINSTELLUNG_V1, GERAET_V2_V1, OPTIMIERUNG_V1
                    import hashlib as _hl
                    def sch23(name_, wert_, fn_):   # ein Schalter oben im Modul kurz umgelegt (der Rueckweg in einer Zeile)
                        alt_ = globals()[name_]; globals()[name_] = wert_
                        try:
                            neu_laden(); return fn_()
                        finally:
                            globals()[name_] = alt_; neu_laden()
                    s11(S0); S0_roh = json.dumps(S0)
                    # MERGE_APP_V1 ohne Overlay: tiefe Kopie, keine Befunde, json.dumps gleich -- am Standort ohne und mit Geraeten
                    for B_ in [x_ for x_ in (S0, SG) if x_ is not None]:
                        M_, b_ = merge_app(B_, None, KK)
                        ck(b_ == [] and M_ is not B_ and M_ == B_ and json.dumps(M_) == json.dumps(B_) and json.dumps(M_, ensure_ascii=False, indent=1) == json.dumps(B_, ensure_ascii=False, indent=1),
                           'V23: merge_app ohne Overlay -> Kopie, json.dumps gleich, keine Befunde')
                        M_['dinge'][0]['id'] = 'v23_geaendert'; ck(B_['dinge'][0]['id'] != 'v23_geaendert', 'V23: merge_app ohne Overlay -> tiefe Kopie (die Basis bleibt)')
                    ck(merge_app(S0, None)[1] == [] and json.dumps(merge_app(S0, None)[0]) == json.dumps(S0), 'V23: merge_app ohne kat liest den Katalog')
                    # Einstellungen im Katalog (V37 traegt []: Test-Eintraege; Strang F liefert den Inhalt)
                    ei_ = sorted(k_ for k_, e_ in KK['eintraege'].items() if e_.get('gruppe') == 'eigen' and not e_.get('liste') and isinstance(e_.get('eid'), str))
                    re_ = None
                    for k_ in sorted(k_ for k_, e_ in KK['eintraege'].items() if e_.get('gruppe') == 'rolle' and not e_.get('liste')):
                        try:
                            ent(k_)
                        except RolleFehlt:
                            re_ = k_; break
                    def ein23(**ueber):
                        b_ = {'id': 'v23.a', 'gruppe': 'Netz', 'text': 'Testwert', 'hinweis': 'falsch: der Test merkt es', 'einheit': 'kW', 'bereich': [0, 10],
                              'schritt': 0.5, 'vorgabe': 4, 'rolle': ei_[0] if ei_ else None, 'fortgeschritten': False, 'leser': ['verteiler.py']}
                        b_.update(ueber); return b_
                    KE = json.loads(json.dumps(KK)); KE['einstellungen'] = [ein23(), ein23(id='v23.b', gruppe=EIN_GRUPPEN[0], rolle=None, bereich=[1, 3], vorgabe=2, schritt=1, fortgeschritten=True)]
                    if re_:
                        KE['einstellungen'].append(ein23(id='v23.c', rolle=re_))
                    s11(S0, KE); ck(pruefe() == p0, 'V23: Katalog mit heilen Einstellungen -> kein Befund %s' % [x_ for x_ in pruefe() if x_ not in p0][:2])
                    ck(einstellung('v23.a') == (4, 'vorgabe') and einstellung('v23.b') == (2, 'vorgabe'), 'V23: ohne lesen -> Vorgabe (die Rolle wird uebersprungen)')
                    if ei_:
                        ck(einstellung_entity('v23.a') == ent(ei_[0]) and einstellung_entity('v23.b') is None, 'V23: einstellung_entity -> Entity der Rolle bzw. None')
                        gel_ = []
                        def les_(w_):
                            def f_(e_):
                                gel_.append(e_)
                                if isinstance(w_, Exception):
                                    raise w_
                                return w_
                            return f_
                        ck(einstellung('v23.a', les_('7')) == (7.0, 'rolle') and gel_ == [ent(ei_[0])], 'V23: Rolle lesbar im Bereich -> rolle (float), gelesen wird die Entity der Rolle')
                        ck(einstellung('v23.a', les_({'state': '3.5'})) == (3.5, 'rolle') and einstellung('v23.a', les_(6)) == (6.0, 'rolle'), 'V23: Zustand als Objekt oder Zahl')
                        for w_, t_ in (('unavailable', 'unavailable'), ('11', 'ueber dem Bereich'), ('-1', 'unter dem Bereich'), (None, 'None'), (True, 'bool'), ('nan', 'nan'),
                                       (RuntimeError('x'), 'lesen wirft'), ({'state': 'unknown'}, 'Objekt unknown')):
                            ck(einstellung('v23.a', les_(w_)) == (4, 'vorgabe'), 'V23: Rolle %s -> Vorgabe' % t_)
                        ck(einstellung('v23.b', les_('2.5')) == (2, 'vorgabe'), 'V23: ohne Rolle wird nie gelesen')
                    if re_:
                        ck(einstellung_entity('v23.c') is None and einstellung('v23.c', lambda e_: '5') == (4, 'vorgabe'), 'V23: Rolle hier nicht zugeordnet -> None, Vorgabe')
                    ck(wg(einstellung, 'v23.x') == 'KeyError' and wg(einstellung_entity, 'v23.x') == 'KeyError', 'V23: unbekannte Einstellung -> KeyError')
                    L_ = einstellungen()
                    ck([x_['id'] for x_ in L_] == [x_['id'] for x_ in KE['einstellungen']] and L_[0]['wert'] == 4 and L_[0]['quelle'] == 'vorgabe' and L_[0]['text'] == 'Testwert'
                       and L_[1]['fortgeschritten'] is True and 'entity' in L_[0], 'V23: einstellungen() -> Katalogfelder + wert, quelle, entity in der Folge des Katalogs')
                    # Werte der App im Standort
                    s21(K_=KE, einstellungen={'v23.a': 6, 'v23.b': 3}); ck(einstellung('v23.a', lambda e_: '7') == (6, 'app') and einstellung('v23.b') == (3, 'app') and pruefe() == p0,
                                                                           'V23: Wert der App gewinnt vor Rolle und Vorgabe, kein Befund')
                    ck(einstellungen()[0]['quelle'] == 'app', 'V23: einstellungen() nennt die Quelle app')
                    ck(sch23('EINSTELLUNG', False, lambda: (s21(K_=KE, einstellungen={'v23.a': 6}), einstellung('v23.a', lambda e_: '7'), pruefe())[1:]) ==
                       (((7.0, 'rolle') if ei_ else (4, 'vorgabe')), p0 + ['einstellungen: die Werte der App gelten nicht (abgeschaltet: EINSTELLUNG = False)']),
                       'V23: Schalter EINSTELLUNG aus -> Rolle/Vorgabe, pruefe() sagt es')
                    for E_, m_ in (({'v23.a': 12}, 'keine Zahl im Bereich'), ({'v23.x': 1}, 'nicht im Katalog'), ({'v23.a': True}, 'keine Zahl'), ([1], 'statt {id: Zahl}')):
                        s21(K_=KE, einstellungen=E_)
                        ck(len(pruefe()) == len(p0) + 1 and any(m_ in x_ for x_ in pruefe()) and einstellung('v23.a') == (4, 'vorgabe'), 'V23: Standort einstellungen %r -> Befund, Vorgabe' % (E_,))
                    s21(K_=KE, app_overlay={'stand': '2026-12-15T10:00:00+01:00', 'md5': 'abcdef01'}); ck(pruefe() == p0, 'V23: app_overlay heil -> kein Befund')
                    for o_ in ({'stand': None, 'md5': 'ABCDEF01'}, {'md5': 'abcdef01'}, 'x', {'stand': 3, 'md5': 'abcdef01'}):
                        s21(K_=KE, app_overlay=o_); ck(len(pruefe()) == len(p0) + 1 and any(x_.startswith('app_overlay') for x_ in pruefe()), 'V23: app_overlay %r -> Befund' % (o_,))
                    # Katalog einstellungen kaputt
                    for e_, m_ in ((ein23(gruppe='Garten'), 'gruppe'), (ein23(vorgabe=11), 'vorgabe'), (ein23(bereich=[5, 5]), 'bereich'), (ein23(schritt=0), 'schritt'),
                                   (ein23(rolle='gibt.es_nicht'), 'rolle'), (ein23(leser=[]), 'leser'), (ein23(fortgeschritten=1), 'fortgeschritten'), (ein23(hinweis=' '), 'hinweis'),
                                   (ein23(id='V23 A'), 'id'), (ein23(einheit=None), 'einheit'), (dict(ein23(), extra=1), 'Schluessel'), (ein23(vorgabe=True), 'vorgabe')):
                        K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [e_]
                        s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                        ck(n_ and all(x_.startswith('Katalog Einstellung') for x_ in n_) and any(m_ in x_ for x_ in n_) and wg(einstellung, e_['id']) == 'ValueError',
                           'V23: Katalog-Einstellung kaputt (%s) -> Befund, einstellung() wirft %s' % (m_, n_[:1]))
                    K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(), ein23()]
                    s11(S0, K_); ck(any('id doppelt' in x_ for x_ in pruefe()), 'V23: Einstellung doppelt -> Befund')
                    K_['einstellungen'] = {'v23.a': ein23()}; s11(S0, K_); ck(any('Katalog einstellungen: dict statt einer Liste' in x_ for x_ in pruefe()), 'V23: einstellungen kein Liste -> Befund')
                    # NUR_ROLLE_V1: nur_rolle (bool, nur mit Rolle) ist erlaubt, einstellungen() traegt es weiter
                    for e_, gut_ in ((ein23(nur_rolle=True, rolle='x.y'), None), (ein23(nur_rolle=False, rolle=None), None), (ein23(nur_rolle=1), 'nur_rolle -- true oder false'),
                                     (ein23(nur_rolle=True, rolle=None), 'nur_rolle ohne Rolle'), (dict(ein23(), nur_rolle=None), 'nur_rolle -- true oder false')):
                        K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [e_]
                        if gut_ is None and e_.get('rolle') == 'x.y':
                            if not ei_:
                                continue
                            e_['rolle'] = ei_[0]
                        s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                        if gut_ is None:
                            ck(n_ == [] and einstellungen()[0].get('nur_rolle') is e_['nur_rolle'], 'NUR_ROLLE_V1: nur_rolle %r -> kein Befund, einstellungen() traegt es %s' % (e_['nur_rolle'], n_[:1]))
                        else:
                            ck(len(n_) == 1 and gut_ in n_[0] and wg(einstellung, e_['id']) == 'ValueError', 'NUR_ROLLE_V1: %s -> Befund %s' % (gut_, n_[:1]))
                    # NUR_MIT_V1 (20d): nur_mit = Liste verschiedener Plaetze des Katalogs
                    pl_ = sorted(KK.get('plaetze') or {})[:2]
                    if pl_:
                        for nm_, gut_ in ((pl_, True), ([pl_[0]], True), ([], False), (['kein_platz_x'], False), ([pl_[0], pl_[0]], False), ('holz', False)):
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_mit=nm_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == [] and einstellungen()[0].get('nur_mit') == nm_) if gut_ else (len(n_) == 1 and 'nur_mit' in n_[0]), 'NUR_MIT_V1: nur_mit %r -> %s %s' % (nm_, 'gut' if gut_ else 'Befund', n_[:1]))
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_alle=nm_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if gut_ else (len(n_) == 1 and 'nur_alle' in n_[0]), 'NUR_WIRKT_V1: nur_alle %r -> %s %s' % (nm_, 'gut' if gut_ else 'Befund', n_[:1]))
                        for w_, gut_ in ([(sorted(KK['bausteine'])[0], True)] if KK.get('bausteine') else []) + [('kein_baustein_x', False), (['netzladen'], False)]:
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_baustein=w_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if gut_ else (len(n_) == 1 and 'nur_baustein' in n_[0]), 'ANSCHLUSS_V1: nur_baustein %r %s' % (w_, n_[:1]))
                        for w_, gut_ in ([({'auto': 'evcc'}, True)] if isinstance((KK.get('stellwege') or {}).get('auto'), dict) and 'evcc' in KK['stellwege']['auto'].get('steller', ()) else []) + [({}, False), ({'auto': 'kein_steller_x'}, False), ({'kein_weg_x': 'evcc'}, False), ('auto', False), ({'auto': ['evcc']}, False)]:
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_steller=w_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if gut_ else (len(n_) == 1 and 'nur_steller' in n_[0]), 'EVCC_VORRANG_V1: nur_steller %r %s' % (w_, n_[:1]))
                        r_ = next((k for k, x_ in sorted(KK['eintraege'].items()) if x_.get('platz')), None); g_ = next((k for k, x_ in sorted(KK['eintraege'].items()) if 'eid' in x_), None)
                        z_ = {'netz_fuer_wp': 'nach_preis'} if 'nach_preis' in ((KK.get('ziele') or {}).get('netz_fuer_wp') or {}).get('werte', ()) else None
                        for w_, gut_ in ([({'rolle': r_}, True), ({'rolle': [r_]}, True), ({'rolle': [r_, 'keine.rolle_x']}, False), ({'rolle': [r_, r_]}, False), ({'rolle': []}, False), ({'rolle': r_, 'nicht_ziel': z_, 'ohne_regler': g_}, True)] if r_ and g_ and z_ else []) + [({}, False), ({'rolle': 'keine.rolle_x'}, False), ({'nicht_ziel': {}}, False),
                                         ({'nicht_ziel': {'netz_fuer_wp': 'nichts_x'}}, False), ({'ohne_regler': 'regler.nichts_x'}, False), ({'rollen': 'x'}, False), ('haus.eg_c', False)]:   # HOLZ_RAUM_WIRKT_V1
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_wenn=w_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if gut_ else (len(n_) == 1 and 'nur_wenn' in n_[0]), 'HOLZ_RAUM_WIRKT_V1: nur_wenn %r %s' % (w_, n_[:1]))
                        for w_ in (True, False, 'ja'):
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_von_hand=w_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if w_ is True else (len(n_) == 1 and 'nur_von_hand' in n_[0]), 'TAG_ZEITEN_V1: nur_von_hand %r %s' % (w_, n_[:1]))
                        for w_ in (True, False, 'ja'):
                            K_ = json.loads(json.dumps(KK)); K_['einstellungen'] = [ein23(nur_regler=w_)]
                            s11(S0, K_); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                            ck((n_ == []) if w_ is True and K_['einstellungen'][0].get('rolle') else (len(n_) == 1 and 'nur_regler' in n_[0]), 'NUR_WIRKT_V1: nur_regler %r %s' % (w_, n_[:1]))
                    s11(S0); ck(isinstance(einstellungen(), list) and pruefe() == p0, 'V23: der echte Katalog -> einstellungen() leer oder heil %s' % pruefe()[-1:])
                    # MERGE_APP_V1 mit Overlay
                    def ov23(**ueber):
                        o_ = {'fassung': 'ANLAGE_APP_V1', 'stand': '2026-12-15T10:00:00+01:00', 'von': 'test',
                              'dinge_dazu': [{'id': 'v23a', 'platz': None, 'text': 'Dose', 'geraet': k21(ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v23a', 'ziel': None}]})}],
                              'stellwege': {'ding_v23a': 'ha_profil'}, 'ziele': {'optimierung': 'netz'}, 'einstellungen': {'v23.a': 5}}
                        o_.update(ueber); return o_
                    O_ = ov23(); M_, b_ = merge_app(S0, O_, KE)
                    ck(b_ == [] and len(M_['dinge']) == len(S0['dinge']) + 1 and M_['dinge'][-1] == {'id': 'v23a', 'art': 'verbraucher', 'platz': None, 'text': 'Dose', 'rollen': {}, 'kennwerte': {}, 'geraet': O_['dinge_dazu'][0]['geraet']}
                       and M_['stellwege']['ding_v23a'] == 'ha_profil' and M_['ziele']['optimierung'] == 'netz' and M_['einstellungen'] == {'v23.a': 5}
                       and M_['app_overlay'] == {'stand': O_['stand'], 'md5': _hl.md5(overlay_bytes(O_)).hexdigest()[:8]} and M_['dinge'][:-1] == S0['dinge'],
                       'V23: merge_app -- Ding hinten an, Stellweg, Ziel, Einstellung, app_overlay %s' % b_[:2])
                    ck(json.dumps(S0) == S0_roh, 'V23: merge_app aendert die Basis nicht')
                    ck(pruefe_mit(M_, KE) == pruefe_mit(S0, KE) == p0, 'V23: der gemischte Standort ist heil (pruefe_mit) %s' % [x_ for x_ in pruefe_mit(M_, KE) if x_ not in p0][:2])
                    s11(S0, KE); pv_ = pruefe(); pm_ = pruefe_mit(M_, KE)
                    ck(pruefe() == pv_ and wg(geraet, 'v23a') == 'KeyError' and wg(stellweg, 'ding_v23a') == 'KeyError', 'V23: pruefe_mit laesst den Zwischenspeicher wie vorher')
                    T_ = json.loads(json.dumps(M_)); s11(T_, KE)
                    ck(pruefe() == p0 and geraet('v23a')['steller'] == 'ha_profil' and ziel('optimierung') == 'netz' and einstellung('v23.a') == (5, 'app'), 'V23: der gemischte Standort als anlage.json -- Geraet, Ziel, Einstellung gelten')
                    rb_ = (json.dumps(O_, indent=2) + '\n').encode('ascii'); M2_, b2_ = merge_app(S0, rb_, KE)
                    ck(b2_ == [] and M2_['app_overlay']['md5'] == _hl.md5(rb_).hexdigest()[:8] and dict(M2_, app_overlay=None) == dict(M_, app_overlay=None), 'V23: Overlay als Bytes -> md5 genau dieser Bytes')
                    # GERAET_AN_V1 (V39): an ein vorhandenes, gemessenes Ding haengen statt verdoppeln
                    D39_ = {'id': 'v39w', 'art': 'verbraucher', 'platz': None, 'text': 'Kocher', 'rollen': {'w': 'sensor.v39_w'}, 'kennwerte': {'name': 'Kocher'}}
                    S39_ = json.loads(json.dumps(S0)); S39_['dinge'].append(D39_); g39_ = json.loads(json.dumps(O_['dinge_dazu'][0]['geraet']))
                    o39_ = lambda g_=g39_, i_='v39w', **m_: ov23(dinge_dazu=[dict({'id': i_, 'platz': None, 'geraet': g_, 'an': True}, **m_)], stellwege={'ding_' + i_: 'ha_profil'})
                    M_, b_ = merge_app(S39_, o39_(), KE); d_ = M_['dinge'][-1]
                    ck(b_ == [] and len(M_['dinge']) == len(S39_['dinge']) and d_ == dict(D39_, geraet=g39_) and M_['stellwege']['ding_v39w'] == 'ha_profil' and 'geraet' not in S39_['dinge'][-1]
                       and pruefe_mit(M_, KE) == pruefe_mit(S39_, KE), 'GERAET_AN_V1: haengt am Ding, Messung und Name bleiben, kein Befund %s %s' % (b_[:2], [x_ for x_ in pruefe_mit(M_, KE) if x_ not in p0][:2]))
                    M_, b_ = merge_app(S0, o39_(), KE)
                    ck(b_ == [] and M_['dinge'][-1]['id'] == 'v39w' and M_['dinge'][-1]['rollen'] == {} and M_['dinge'][-1]['geraet'] == g39_, 'GERAET_AN_V1: gibt es das Ding nicht mehr, steht das Geraet allein %s' % b_[:1])
                    gm_ = json.loads(json.dumps(g39_)); gm_.setdefault('leistung', {})['messung'] = 'sensor.v39_w'
                    for g_, soll_ in ((gm_, 0), (g39_, 1)):   # ohne an: nur derselbe Sensor macht es zum selben Geraet
                        O3_ = o39_(g_); del O3_['dinge_dazu'][0]['an']; M_, b_ = merge_app(S39_, O3_, KE)
                        ck(sum('gibt es schon' in x_ for x_ in b_) == soll_ and ('geraet' in M_['dinge'][-1]) == (soll_ == 0), 'GERAET_AN_V1: dieselbe id ohne an, Messung gleich=%s %s' % (soll_ == 0, b_[:1]))
                    S39b_ = json.loads(json.dumps(S39_)); S39b_['dinge'][-1]['geraet'] = dict(g39_, name='Alt'); S39b_.setdefault('stellwege', {})['ding_v39w'] = 'niemand'
                    M_, b_ = merge_app(S39b_, o39_(), KE)
                    ck(b_ == [] and M_['dinge'][-1]['geraet'] == g39_ and M_['stellwege']['ding_v39w'] == 'ha_profil', 'GERAET_AN_V1: ein Geraet der Basis mit eigenem Schaltweg bekommt neue Werte %s' % b_[:1])
                    for O3_, m_ in ((o39_(an=False), 'nur true'), (o39_(an='ja'), 'nur true'), (o39_(i_=S0['dinge'][0]['id']), 'geht es nicht'), (ov23(dinge_dazu=o39_()['dinge_dazu'] * 2, stellwege={}), 'gibt es schon')):
                        M_, b_ = merge_app(S39_, O3_, KE); ck(any(m_ in x_ for x_ in b_), 'GERAET_AN_V1: %s -> Befund %s' % (m_, b_[:1]))
                    e39_ = lambda **m_: geraet_erweiterbar(dict(D39_, **m_), KE)
                    ck(e39_() is None and e39_(platz='geschirrspueler') is None and e39_(platz='heizstab', art='waermeerzeuger') is None and e39_(geraet=g39_) is None
                       and all(e39_(**m_) for m_ in ({'platz': 'hausakku'}, {'platz': 'waermepumpe'}, {'platz': 'puffer'}, {'platz': 'haus'}, {'art': 'umgebung'}, {'stellweg': {'art': 'entity'}}, {'geraet': dict(g39_, stellweg='heizkurve')}, {'geraet': 7}, {'id': 'A b'})),
                       'GERAET_AN_V1: erweiterbar sind Verbraucher und der Heizstab, nie Akku, Waermepumpe, Speicher oder ein fremder Schaltweg')
                    ck(any('nur true' in x_ for x_ in sch23('GERAET_AN', False, lambda: merge_app(S39_, o39_(), KE))[1]), 'GERAET_AN_V1: Schalter aus -> Befund')
                    d0_ = S0['dinge'][0]['id']
                    B5_ = dict(json.loads(json.dumps(S0)), stellwege=dict(S0.get('stellwege') or {}, v23_basis='niemand'))
                    M5_, b5_ = merge_app(B5_, ov23(stellwege={'ding_v23a': 'ha_profil', 'v23_basis': 'ha_profil'}), KE)
                    ck(any('stellwege v23_basis steht schon in der Basis' in x_ for x_ in b5_) and M5_['stellwege']['v23_basis'] == 'niemand' and M5_['stellwege']['ding_v23a'] == 'ha_profil',
                       'V23: Overlay-Stellweg, den die Basis hat -> Befund, die Basis bleibt %s' % b5_[:1])
                    for O2_, m_, weg_ in ((ov23(dinge_dazu=[dict(ov23()['dinge_dazu'][0], id=d0_)], stellwege={}), 'gibt es schon', 'ding'),
                                          (ov23(dinge_dazu=ov23()['dinge_dazu'] * 2), 'gibt es schon', None),
                                          (ov23(dinge_dazu=[dict(ov23()['dinge_dazu'][0], platz='haus')], stellwege={}), 'ohne Platz', 'ding'),
                                          (ov23(dinge_dazu=[dict(ov23()['dinge_dazu'][0], geraet=dict(ov23()['dinge_dazu'][0]['geraet'], stellweg='heizkurve'))], stellwege={}), 'eigenen Stellweg', 'ding'),
                                          (ov23(dinge_dazu=[dict(ov23()['dinge_dazu'][0], art='quelle')], stellwege={}), 'unbekannte Schluessel', 'ding'),
                                          (ov23(dinge_dazu=[{'id': 'v23a', 'platz': None}], stellwege={}), 'ohne Block geraet', 'ding'),
                                          (ov23(dinge_dazu='x', stellwege={}), 'dinge_dazu -- eine Liste', 'ding'),
                                          (ov23(stellwege={'ding_v23a': 'ha_profil', 'ding_andere': 'ha_profil'}), 'nur ding_<id>', 'ding_andere'),
                                          (ov23(ziele={'optimierung': 'teuer'}), 'kein Wert des Katalogs', 'ziel'), (ov23(ziele={'gibt_es_nicht': 'x'}), 'nicht im Katalog', 'ziel2'),
                                          (ov23(einstellungen={'v23.a': 50}), 'keine Zahl im Bereich', 'ein'), (ov23(einstellungen={'v23.x': 1}), 'nicht im Katalog', 'ein'),
                                          (ov23(einstellungen={'v23.a': '5'}), 'keine Zahl im Bereich', 'ein'), (ov23(extra=1), 'unbekannter Schluessel', None),
                                          (ov23(fassung='ANLAGE_APP_V2'), 'fassung', 'alles'), ('{kaputt', 'kein JSON', 'alles'), (b'\xff', 'kein JSON', 'alles')):
                        M3_, b3_ = merge_app(S0, O2_, KE)
                        if weg_ == 'alles':
                            gut_ = M3_ == S0
                        elif weg_ == 'ding':
                            gut_ = [d_['id'] for d_ in M3_['dinge']] == [d_['id'] for d_ in S0['dinge']]
                        elif weg_ == 'ziel':
                            gut_ = (M3_.get('ziele') or {}).get('optimierung') == (S0.get('ziele') or {}).get('optimierung')
                        elif weg_ == 'ziel2':
                            gut_ = 'gibt_es_nicht' not in (M3_.get('ziele') or {})
                        elif weg_ == 'ein':
                            gut_ = M3_.get('einstellungen') == {}
                        elif weg_ is not None:
                            gut_ = M3_['stellwege'].get(weg_) == (S0.get('stellwege') or {}).get(weg_)
                        else:
                            gut_ = True
                        ck(len(b3_) >= 1 and any(m_ in x_ for x_ in b3_) and gut_, 'V23: Overlay %s -> Befund, nicht uebernommen %s' % (m_, b3_[:1]))
                    kd_ = next((k_['entity'] for d_ in (SG or {}).get('dinge', []) if isinstance(d_, dict) and isinstance(d_.get('geraet'), dict)
                                for k_ in ((d_['geraet'].get('schalten') or {}).get('kontakte') or []) if isinstance(k_, dict) and _eid_ok(k_.get('entity'))), None)
                    if kd_:   # ein Geraet des Overlays am Kontakt eines Geraets der Basis -> zwei Schreiber, pruefe_mit meldet neu (der Motor schreibt nicht)
                        M4_, b4_ = merge_app(SG, ov23(dinge_dazu=[dict(ov23()['dinge_dazu'][0], geraet=k21(ha_regel=[], ha_regel_ids=[], schalten={'kontakte': [{'id': 'k', 'entity': kd_, 'ziel': None}]}))]), KE)
                        p4_ = [x_ for x_ in pruefe_mit(M4_, KE) if x_ not in pruefe_mit(SG, KE)]
                        ck(b4_ == [] and any('zwei Schreiber' in x_ and 'v23a' in x_ for x_ in p4_), 'V23: Overlay-Geraet am Kontakt eines Basis-Geraets -> pruefe_mit meldet zwei Schreiber %s' % p4_[:1])
                    ck(sch23('MERGE_APP', False, lambda: merge_app(S0, ov23(), KE)) == (S0, ['Overlay: abgeschaltet (MERGE_APP = False) -- es gilt die Basis']) and merge_app(S0, None, KE) == (S0, []),
                       'V23: Schalter MERGE_APP aus -> die Basis, mit Overlay ein Befund')
                    # KENNWERTE_APP_V1 (V34): ein Kennwert am Ding seines Platzes, Bereich hart, sonst alles wie die Basis
                    PLK_ = KE.get('plaetze') or {}
                    kp_ = next(((d_['platz'], n_, e_['bereich']) for d_ in S0['dinge'] if d_.get('platz') and sum(1 for x_ in S0['dinge'] if x_.get('platz') == d_['platz']) == 1
                                for n_, e_ in sorted(((PLK_.get(d_['platz']) or {}).get('kennwerte') or {}).items()) if isinstance(e_, dict) and isinstance(e_.get('bereich'), list) and not e_.get('wort')), None)
                    if kp_:
                        pk_, nk_, bk_ = kp_
                        Mk_, bk2_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {pk_: {nk_: bk_[1]}}}, KE)
                        dk_ = next(d_ for d_ in Mk_['dinge'] if d_.get('platz') == pk_)
                        ck(bk2_ == [] and dk_['kennwerte'][nk_] == bk_[1] and [d_ for d_ in Mk_['dinge'] if d_.get('platz') != pk_] == [d_ for d_ in S0['dinge'] if d_.get('platz') != pk_]
                           and json.dumps(S0) == S0_roh, 'V34: KENNWERTE_APP_V1 -- der Kennwert am Ding seines Platzes %s' % bk2_[:2])
                    fp_ = next(((k_, e_) for k_, e_ in KE['eintraege'].items() if e_.get('ersatz_kennwert') == 'bezug_ct_kwh'), None)   # PREIS_ZEITEN_V1: ein Preis, eine Zahl
                    if fp_ and any(d_.get('platz') == fp_[1]['platz'] for d_ in S0['dinge']):
                        Sf_ = json.loads(S0_roh); Sf_['normierung'] = dict(Sf_.get('normierung') or {}, **{fp_[0]: {'reihe': 'preis', 'quelle': 'sensor.es_festpreis', 'fest_ct': 30, 'zonen': [{'von': '22:00', 'bis': '06:00', 'ct': -5}]}})
                        Mf_ = [merge_app(Sf_, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {fp_[1]['platz']: {n_: w_}}}, KE)[0]['normierung'][fp_[0]] for n_, w_ in (('bezug_ct_kwh', 28), ('einspeisung_ct_kwh', 8))]
                        ck([f_['fest_ct'] for f_ in Mf_] == [28, 30] and Mf_[0]['zonen'] == Sf_['normierung'][fp_[0]]['zonen'], 'PREIS_ZEITEN_V1: der feste Preis unter Konfigurieren gilt auch in der Form %s' % Mf_)
                        for v_ in (bk_[1] + 1, bk_[0] - 1, True, 'x', float('nan'), 10 ** 400, -10 ** 400):   # Zweitpruefer KANN 7: riesige Ganzzahl nie OverflowError
                            Mk3_, bk3_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {pk_: {nk_: v_}}}, KE)
                            ck(len(bk3_) == 1 and 'nicht uebernommen' in bk3_[0] and Mk3_['dinge'] == S0['dinge'], 'V34: Kennwert %r ausserhalb/keine Zahl -> Befund, nichts gesetzt' % (v_,))
                        Mk4_, bk4_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {pk_: {'gibt_es_nicht': 1}, 'kein_platz_v34': {nk_: bk_[0]}}}, KE)
                        ck(len(bk4_) == 2 and Mk4_['dinge'] == S0['dinge'], 'V34: fremder Kennwert und Platz ohne Ding -> je ein Befund %s' % bk4_)
                        ck(sch23('KENNWERTE_APP', False, lambda: merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {pk_: {nk_: bk_[1]}}}, KE))[1] != [], 'V34: Schalter aus -> Befund')
                        wp_ = [d_ for d_ in S0['dinge'] if d_.get('platz') == 'waermepumpe']   # Zweitpruefer KANN 12: min_lauf/min_pause nur als Vielfaches von 15
                        if len(wp_) == 1 and 'min_lauf_min' in ((PLK_.get('waermepumpe') or {}).get('kennwerte') or {}):
                            Mk5_, bk5_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {'waermepumpe': {'min_lauf_min': 20}}}, KE)
                            Mk6_, bk6_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {'waermepumpe': {'min_lauf_min': 30}}}, KE)
                            ck(len(bk5_) == 1 and 'Vielfaches von 15' in bk5_[0] and Mk5_['dinge'] == S0['dinge'] and bk6_ == [], 'V34: min_lauf_min 20 -> Befund, 30 gilt %s %s' % (bk5_, bk6_))
                        # VERBRAUCH_FRAGE_V1 (V42): die Antwort des Menschen neben dem Kennwert
                        Mq_, bq_ = merge_app(dict(S0, antworten={'pv': 'ja', 'frage.a': 'alt'}), {'fassung': 'ANLAGE_APP_V1', 'antworten': {'frage.a': 'neu', 'frage.b': ''}}, KE)
                        ck(bq_ == [] and Mq_['antworten'] == {'pv': 'ja', 'frage.a': 'neu', 'frage.b': ''}, 'V42: Antworten aus dem Overlay gehen vor, die uebrigen bleiben %s %s' % (bq_, Mq_.get('antworten')))
                        for v_ in ([1], {'pv': 'nein'}, {'frage.a': 1}, {'frage.a': 'x' * (ANTWORT_MAX + 1)}, {'frage.A b': 'x'}):
                            Mr_, br_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'antworten': v_}, KE)
                            ck(len(br_) == 1 and 'nicht uebernommen' in br_[0] and 'antworten' not in Mr_, 'V42: antworten %r -> Befund, nichts gesetzt %s' % (str(v_)[:40], br_))
                        for v_, gut_ in (({'hb.boiler_wer': 'wp,holz', 'hb.solar': 'boiler'}, True), ({'hb.heizung': 'wp'}, False), ({'hb.boiler_wer2': 'wp'}, False)):   # VERKNUEPFT_V1
                            Mr_, br_ = merge_app(dict(S0, antworten={'hb.solar': 'beide'}), {'fassung': 'ANLAGE_APP_V1', 'antworten': v_}, KE)
                            ck((br_ == [] and Mr_['antworten'] == dict({'hb.solar': 'beide'}, **v_)) if gut_ else (len(br_) == 1 and Mr_['antworten'] == {'hb.solar': 'beide'}), 'VERKNUEPFT_V1: Antwort %s %s' % (v_, br_))
                    else:
                        ck(False, 'V34: kein Platz mit Kennwert-Bereich im Selbsttest-Standort')
                    # VERKNUEPFT_V1 (22.12.2026): der Kennwert speicher aus der App -- Plaetze werden Kennungen, nur Wege, die der Plan rechnet; '' nimmt den Kennwert weg
                    vd_ = lambda p_, i_=None, **k_: {'id': i_ or 'v_' + p_, 'art': 'waermespeicher' if p_ in ('puffer', 'warmwasser', 'haus') else 'waermeerzeuger', 'platz': p_, 'kennwerte': k_}
                    SV_ = {'dinge': [vd_('puffer', speicher='v_warmwasser'), vd_('warmwasser'), vd_('haus'), vd_('waermepumpe', cop=3.5), vd_('holzkessel', speicher='v_warmwasser,v_puffer'), vd_('heizstab'), vd_('solarthermie')]}
                    SD_ = {'dinge': [vd_('warmwasser'), vd_('haus'), vd_('waermepumpe'), vd_('heizstab')]}
                    sp_ = lambda S_, p_: next((d_['kennwerte'].get('speicher', '') for d_ in S_['dinge'] if d_['platz'] == p_), None)
                    vm_ = lambda S_, p_, v_: merge_app(S_, {'fassung': 'ANLAGE_APP_V1', 'kennwerte': {p_: {'speicher': v_}}}, KE)
                    for S_, p_, v_, w_ in ((SV_, 'waermepumpe', 'warmwasser,puffer', 'v_warmwasser,v_puffer'), (SV_, 'waermepumpe', 'puffer', 'v_puffer'), (SV_, 'holzkessel', '', ''), (SV_, 'puffer', '', ''),
                                           (SV_, 'solarthermie', 'warmwasser', 'v_warmwasser'), (SV_, 'heizstab', 'puffer', 'v_puffer'), (SD_, 'waermepumpe', 'haus', 'v_haus'), (SD_, 'waermepumpe', 'warmwasser,haus', 'v_warmwasser,v_haus')):
                        roh_ = json.dumps(S_); M_, b_ = vm_(S_, p_, v_)
                        ck(b_ == [] and sp_(M_, p_) == w_ and [d_ for d_ in M_['dinge'] if d_['platz'] != p_] == [d_ for d_ in S_['dinge'] if d_['platz'] != p_] and json.dumps(S_) == roh_
                           and (p_ != 'waermepumpe' or S_ is SD_ or next(d_ for d_ in M_['dinge'] if d_['platz'] == p_)['kennwerte'].get('cop') == 3.5), 'VERKNUEPFT_V1: %s -> %r gilt %s %s' % (p_, v_, b_, sp_(M_, p_)))
                    for S_, p_, v_ in ((SV_, 'waermepumpe', 'puffer,warmwasser'), (SV_, 'waermepumpe', 'warmwasser'), (SV_, 'waermepumpe', 'haus'), (SV_, 'puffer', 'puffer'), (SV_, 'solarthermie', 'v_warmwasser'), (SV_, 'holzkessel', ' puffer'),
                                       (SV_, 'heizstab', 'warmwasser,puffer'), (SV_, 'waermepumpe', 5), (SV_, 'warmwasser', 'puffer'), (SD_, 'waermepumpe', 'warmwasser,puffer'), (SD_, 'heizstab', 'puffer'),
                                       ({'dinge': [d_ for d_ in SV_['dinge'] if d_['platz'] != 'warmwasser']}, 'waermepumpe', 'warmwasser,puffer'), ({'dinge': SV_['dinge'] + [vd_('warmwasser', 'zwei')]}, 'waermepumpe', 'warmwasser,puffer')):
                        M_, b_ = vm_(S_, p_, v_)
                        ck(len(b_) == 1 and 'nicht uebernommen' in b_[0] and M_['dinge'] == S_['dinge'], 'VERKNUEPFT_V1: %s -> %r rechnet der Plan nicht: Befund, nichts gesetzt %s' % (p_, v_, b_))
                    ck(len(sch23('VERKNUEPFT', False, lambda: vm_(SV_, 'waermepumpe', 'puffer'))[1]) == 1, 'VERKNUEPFT_V1: Schalter aus -> Befund')
                    # ROLLEN_APP_V1 (V28): eine Rolle am Ding der Basis tauschen
                    KR_ = KE['eintraege']
                    r1_ = next((k_ for k_, e_ in sorted(KR_.items()) if e_.get('gruppe') == 'rolle' and not e_.get('liste') and e_.get('platz')
                                and sum(1 for d_ in S0['dinge'] if d_.get('platz') == e_['platz']) == 1), None)
                    rl_ = next((k_ for k_, e_ in sorted(KR_.items()) if e_.get('gruppe') == 'rolle' and e_.get('liste') and e_.get('platz')
                                and sum(1 for d_ in S0['dinge'] if d_.get('platz') == e_['platz']) == 1), None)
                    S0x_ = json.loads(S0_roh); px_ = next((d_['platz'] for d_ in S0x_['dinge'] if d_.get('platz') and d_.get('platz') != (KR_.get(r1_ or '') or {}).get('platz')), None)
                    S0x_['dinge'] = [d_ for d_ in S0x_['dinge'] if d_.get('platz') != px_]
                    rx_ = next((k_ for k_, e_ in sorted(KR_.items()) if e_.get('gruppe') == 'rolle' and e_.get('platz') == px_), None)
                    if r1_:
                        p1_, f1_ = KR_[r1_]['platz'], KR_[r1_]['feld']
                        O_ = {'fassung': 'ANLAGE_APP_V1', 'rollen': {r1_: 'sensor.v28_neu'}}
                        M_, b_ = merge_app(S0, O_, KE)
                        d1_ = next(d_ for d_ in M_['dinge'] if d_.get('platz') == p1_)
                        ck(b_ == [] and d1_['rollen'][f1_] == 'sensor.v28_neu' and len(M_['dinge']) == len(S0['dinge'])
                           and [d_ for d_ in M_['dinge'] if d_.get('platz') != p1_] == [d_ for d_ in S0['dinge'] if d_.get('platz') != p1_]
                           and {k_: v_ for k_, v_ in d1_['rollen'].items() if k_ != f1_} == {k_: v_ for k_, v_ in (next(d_ for d_ in S0['dinge'] if d_.get('platz') == p1_).get('rollen') or {}).items() if k_ != f1_}
                           and json.dumps(S0) == S0_roh, 'V28: ROLLEN_APP_V1 -- genau diese Rolle am Ding ihres Platzes, sonst alles wie die Basis %s' % b_[:2])
                        for v_, m_ in ((['sensor.a'], 'eine Entity'), ('kein_punkt', 'eine Entity'), ('', 'eine Entity'), ('Sensor.A', 'eine Entity'), ('sensor.a\n', 'eine Entity'), ('sensor.' + 'a' * 260, 'eine Entity')):
                            M3_, b3_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'rollen': {r1_: v_}}, KE)
                            ck(any(m_ in x_ for x_ in b3_) and M3_['dinge'] == S0['dinge'], 'V28: Rolle %r -> Befund, nicht uebernommen %s' % (v_, b3_[:1]))
                        ck(sch23('ROLLEN_APP', False, lambda: merge_app(S0, O_, KE))[0]['dinge'] == S0['dinge'], 'V28: Schalter ROLLEN_APP aus -> die Basis')
                        # ROLLE_LEER_V1 (V40)
                        S4_ = json.loads(S0_roh); S4_['umkehren'] = sorted(set(S4_.get('umkehren') or []) | {r1_}); S4_['normierung'] = dict(S4_.get('normierung') or {}, **{r1_: {'quelle': 'sensor.v40_kw'}})
                        OL_ = {'fassung': 'ANLAGE_APP_V1', 'rollen': {r1_: None}}
                        M4_, b4_ = merge_app(S4_, OL_, KE); d4_ = next(d_ for d_ in M4_['dinge'] if d_.get('platz') == p1_)
                        ck(b4_ == [] and f1_ not in d4_['rollen'] and d4_['rollen'] == {k_: v_ for k_, v_ in next(d_ for d_ in S0['dinge'] if d_.get('platz') == p1_)['rollen'].items() if k_ != f1_}
                           and [d_ for d_ in M4_['dinge'] if d_.get('platz') != p1_] == [d_ for d_ in S0['dinge'] if d_.get('platz') != p1_],
                           'V40: ROLLE_LEER_V1 -- null nimmt genau diese Entity weg %s' % b4_[:2])
                        ck(r1_ not in (M4_.get('umkehren') or []) and r1_ not in (M4_.get('normierung') or {}) and M4_.get('umkehren') == S0.get('umkehren') and M4_.get('normierung') == S0.get('normierung'),
                           'V40: Umkehren und Umrechnung der leeren Rolle gehen mit, die der anderen bleiben (%s, %s)' % (M4_.get('umkehren'), M4_.get('normierung')))
                        ck(merge_app(M4_, OL_, KE) == (dict(M4_, app_overlay=merge_app(M4_, OL_, KE)[0].get('app_overlay')) if 'app_overlay' in merge_app(M4_, OL_, KE)[0] else M4_, []), 'V40: schon leer -> kein Befund, nichts anders')
                        M5_, b5_ = merge_app(S0, dict(OL_, normierung={r1_: {'quelle': 'sensor.v40_kw'}}), KE)
                        ck(any('die Rolle ist leer' in x_ for x_ in b5_) and M5_['dinge'] == S0['dinge'], 'V40: leer und zugleich eine Umrechnung -> Befund %s' % b5_[:1])
                        M5_, b5_ = sch23('ROLLE_LEER', False, lambda: merge_app(S0, OL_, KE))
                        ck(any('eine Entity' in x_ for x_ in b5_) and M5_['dinge'] == S0['dinge'], 'V40: Schalter ROLLE_LEER aus -> Befund wie bisher')
                    if rl_:
                        M_, b_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'rollen': {rl_: ['sensor.v28_a', 'sensor.v28_b']}}, KE)
                        ck(b_ == [] and next(d_ for d_ in M_['dinge'] if d_.get('platz') == KR_[rl_]['platz'])['rollen'][KR_[rl_]['feld']] == ['sensor.v28_a', 'sensor.v28_b'], 'V28: Listen-Rolle -> die Liste %s' % b_[:1])
                        for v_ in ('sensor.v28_a', [], ['sensor.a', 'sensor.a'], ['x']):
                            M3_, b3_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'rollen': {rl_: v_}}, KE)
                            ck(any('Liste von Entities' in x_ for x_ in b3_) and M3_['dinge'] == S0['dinge'], 'V28: Listen-Rolle %r -> Befund %s' % (v_, b3_[:1]))
                    if rx_:
                        M3_, b3_ = merge_app(S0x_, {'fassung': 'ANLAGE_APP_V1', 'rollen': {rx_: 'sensor.v28_x'}}, KE)
                        ck(any('nicht in der Basis' in x_ for x_ in b3_) and M3_['dinge'] == S0x_['dinge'], 'V28: Rolle ohne ihren Platz in der Basis -> Befund, kein neues Ding %s' % b3_[:1])
                    M3_, b3_ = merge_app(S0, {'fassung': 'ANLAGE_APP_V1', 'rollen': {'gibt.es_nicht': 'sensor.a'}}, KE)
                    ck(any('nicht im Katalog' in x_ for x_ in b3_) and M3_['dinge'] == S0['dinge'], 'V28: unbekannte Rolle -> Befund')
                    ck(bool(r1_) and bool(rl_) and bool(rx_), 'V28: der Test-Standort hat eine Rolle, eine Listen-Rolle und einen fehlenden Platz (%s, %s, %s)' % (r1_, rl_, rx_))
                    # OPTIMIERUNG_V1
                    s11(S0); ck(ziel('optimierung') == 'kosten' and 'optimierung' in KK['ziele'], 'V23: ziel(optimierung) ohne Eintrag -> kosten')
                    T_ = json.loads(json.dumps(S0)); T_.setdefault('ziele', {})['optimierung'] = 'netz'; s11(T_); ck(ziel('optimierung') == 'netz' and pruefe() == p0, 'V23: optimierung netz -> netz, kein Befund')
                    ck(sch23('OPTIMIERUNG', False, lambda: (s11(T_), ziel('optimierung'), pruefe())[1:]) == ('kosten', p0 + ["Ziel optimierung: 'netz' gilt nicht (abgeschaltet: OPTIMIERUNG = False) -- es gilt kosten"]),
                       'V23: Schalter OPTIMIERUNG aus -> kosten, pruefe() sagt es')
                    T_['ziele']['optimierung'] = 'teuer'; s11(T_); ck(wg(ziel, 'optimierung') == 'ValueError' and any("Ziel optimierung: 'teuer' ist nicht umgesetzt" in x_ for x_ in pruefe()), 'V23: optimierung teuer -> ValueError, Befund')
                    K_ = json.loads(json.dumps(KK)); del K_['ziele']['optimierung']; s11(S0, K_); ck(ziel('optimierung') == 'kosten' and pruefe() == p0, 'V23: Katalog vor V37 -> kosten')
                    T_['ziele']['optimierung'] = 'netz'; s11(T_, K_); ck(wg(ziel, 'optimierung') == 'KeyError' and any('Ziel optimierung: nicht im Katalog' in x_ for x_ in pruefe()), 'V23: Katalog vor V37, Standort netz -> KeyError, Befund')
                    for fe_ in ('werte_anzeige', 'werte_hinweis'):
                        K_ = json.loads(json.dumps(KK)); K_['ziele']['optimierung'][fe_].pop('netz'); s11(S0, K_)
                        ck([x_ for x_ in pruefe() if x_ not in p0] == ['Ziel optimierung: %s -- je Wert ein Text in Klartext' % fe_], 'V23: optimierung ohne %s fuer netz -> Befund' % fe_)
                    # GERAET_V2_V1
                    def w23(**ueber):
                        b_ = {'fassung': 'GERAET_V2', 'vorlage': 'haushaltsgeraet_stecker', 'name': 'W', 'stellweg': None, 'ha_regel': [], 'ha_regel_ids': [],
                              'schalten': {'art': 'schalter', 'kontakte': [{'id': 'stecker', 'entity': 'switch.v23w', 'ziel': None}], 'normal': 'an'},
                              'leistung': {'messung': 'sensor.v23w_w'}, 'ziel': {'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5}}
                        b_.update(ueber); return b_
                    s21(g21('v23w', w23())); G_ = geraet('v23w')
                    ck(pruefe() == p0 and G_['ziel'] == {'art': 'einmal', 'fertig_bis': '18:00', 'kwh': 1.0, 'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5}
                       and G_['schalten']['normal'] == 'an' and G_['fassung'] == 'GERAET_V2', 'V23: Haushaltsgeraet start_planen (GERAET_V2) -> gueltig %s' % pruefe()[-1:])
                    VM_ = vorlage_modus('haushaltsgeraet_stecker', 'start_planen')
                    s21(g21('v23w', _tief_mischen(VM_, {'name': 'W', 'schalten': {'kontakte': [{'id': 'stecker', 'entity': 'switch.v23w', 'ziel': None}]}, 'leistung': {'messung': 'sensor.v23w_w'}})))
                    ck(pruefe() == p0 and geraet('v23w')['ziel']['modus'] == 'start_planen', 'V23: Block aus vorlage_modus(start_planen) mit Entities -> gueltig %s' % pruefe()[-1:])
                    VU_ = vorlage_modus('haushaltsgeraet_stecker', 'ueberschuss')
                    s21(g21('v23u', _tief_mischen(VU_, {'name': 'U', 'schalten': {'kontakte': [{'id': 'schalter', 'entity': 'switch.v23u', 'ziel': None}]}})))
                    ck(pruefe() == p0 and geraet('v23u')['ziel']['art'] == 'ueberschuss' and geraet('v23u')['fassung'] == 'GERAET_V1', 'V23: Block aus vorlage_modus(ueberschuss) -> gueltig (GERAET_V1) %s' % pruefe()[-1:])
                    ck(vorlage_modus('haushaltsgeraet_stecker') == vorlage_modus('haushaltsgeraet_stecker', 'empfehlung') == KK['geraete_vorlagen']['haushaltsgeraet_stecker']['vorschlag']
                       and vorlage_modus('eigener_schalter') == KK['geraete_vorlagen']['eigener_schalter']['vorschlag'] and VM_['fassung'] == 'GERAET_V2' and VM_['schalten']['normal'] == 'an'
                       and VU_['woraus']['gern']['ueberschuss'] == dict(KK['geraete_vorlagen']['eigener_schalter']['vorschlag']['woraus']['gern']['ueberschuss'], ein_w=[2200], aus_w=[2000]),
                       'V23: vorlage_modus -- Vorgabe = Vorschlag, start_planen V2 mit normal an, ueberschuss wie eigener Schalter')
                    ck(wg(vorlage_modus, 'haushaltsgeraet_stecker', 'gibt_es_nicht') == 'KeyError' and wg(vorlage_modus, 'gibt_es_nicht') == 'KeyError' and wg(vorlage_modus, 'eigener_schalter', 'x') == 'KeyError',
                       'V23: vorlage_modus unbekannt -> KeyError')
                    ck(_setzt_objekt({'a.b': 1, 'a.c': [2], 'd': None}) == {'a': {'b': 1, 'c': [2]}, 'd': None} and wg(_setzt_objekt, {'a': {}, 'a.b': 1}) == 'ValueError'
                       and wg(_setzt_objekt, {'A.b': 1}) == 'ValueError' and wg(_setzt_objekt, {'a..b': 1}) == 'ValueError' and wg(_setzt_objekt, []) == 'ValueError', 'V23: setzt -> Objekt, kaputter Pfad wirft')
                    for G2_, m_ in ((w23(leistung={'messung': None}), 'ohne leistung messung'), (w23(schalten={'art': 'schalter', 'kontakte': [{'id': 'stecker', 'entity': 'switch.v23w', 'ziel': None}], 'normal': 'aus'}), 'schalten normal an'),
                                    (w23(schalten={'art': 'empfehlung', 'kontakte': [], 'normal': 'aus'}), 'schalten art schalter'), (w23(ziel={'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5}), 'ohne fertig_min'),
                                    (w23(ziel={'modus': 'sofort', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5}), 'modus'), (w23(ziel={'modus': 'start_planen', 'dauer_min': 0, 'fertig_w': 5, 'fertig_min': 5}), 'dauer_min'),
                                    (w23(ziel={'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': -5, 'fertig_min': 5}), 'fertig_w'),
                                    (w23(ziel={'modus': 'empfehlung'}), 'schaltet nie'), (w23(fassung='GERAET_V1'), 'nur mit fassung GERAET_V2'),
                                    (w23(fassung='GERAET_V1', ziel={}), 'ein Schalter ist normal aus'),
                                    (k21(woraus={'gern': {'akku_bis_pct': 40}}), 'akku_bis_pct nur mit fassung GERAET_V2'), (k21(woraus={'noetig': {'netz_bis_ct': 10}}), 'netz_bis_ct nur mit fassung GERAET_V2'),
                                    (k21(fassung='GERAET_V2', woraus={'gern': {'akku_bis_pct': 120}}), 'hoechstens 100'), (k21(fassung='GERAET_V2', woraus={'gern': {'akku_bis_pct': -1}}), 'akku_bis_pct'),
                                    (k21(fassung='GERAET_V2', woraus={'gern': {'netz_bis_ct': 'billig'}}), 'netz_bis_ct'), (k21(fassung='GERAET_V2', woraus={'gern': {'netz_bis_ct': {'entity': None, 'vorgabe': 1}}}), 'Verweis ohne entity'), (k21(fassung='GERAET_V2', woraus={'gern': {'netz_bis_ct': {'vorgabe': 1}}}), 'netz_bis_ct')):
                        gid_ = 'v23w' if G2_.get('vorlage') == 'haushaltsgeraet_stecker' else 'v21a'
                        s21(g21(gid_, G2_)); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                        ck(n_ and any(m_ in x_ for x_ in n_) and all(('Geraet %s' % gid_) in x_ for x_ in n_) and wg(geraet, gid_) == 'ValueError', 'V23: GERAET_V2 kaputt (%s) -> Befund, geraet() wirft %s' % (m_, n_[:2]))
                    s21(g21('v21a', k21(fassung='GERAET_V2', woraus={'gern': {'akku_bis_pct': 40, 'netz_bis_ct': {'entity': 'input_number.v23_ct', 'vorgabe': 10}}, 'noetig': {'akku_bis_pct': None, 'netz_bis_ct': -2.5}})))
                    ck(pruefe() == p0 and geraet('v21a')['woraus']['gern']['akku_bis_pct'] == 40 and geraet('v21a')['woraus']['noetig']['netz_bis_ct'] == -2.5, 'V23: akku_bis_pct/netz_bis_ct Zahl, Verweis, null -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v21a', k21(fassung='GERAET_V2', schalten={'kontakte': [{'id': 'k', 'entity': 'switch.v21a', 'ziel': None}], 'normal': 'an'}))); ck(pruefe() == p0, 'V23: Schalter GERAET_V2 mit normal an (ohne Modus) -> gueltig')
                    r_ = sch23('GERAET_V2', False, lambda: (s21(g21('v23w', w23())), [x_ for x_ in pruefe() if x_ not in p0], wg(vorlage_modus, 'haushaltsgeraet_stecker', 'start_planen'),
                                                           vorlage_modus('haushaltsgeraet_stecker', 'ueberschuss') == VU_))
                    r2_ = sch23('GERAET_V2', False, lambda: (s11(S0), pruefe()))
                    ck(any('fassung' in x_ for x_ in r_[1]) and r_[2] == 'ValueError' and r_[3] is True and r2_[1] == p0, 'V23: Schalter GERAET_V2 aus -> V2 ein Befund, Modus start_planen wirft, der Katalog bleibt heil %s' % (r_[1:3],))
                    # V28 FERNSTART_V1 + START_ERKENNEN_V1
                    VF_ = vorlage_modus('haushaltsgeraet_stecker', 'fernstart')
                    def f28(**ueber):
                        b_ = _tief_mischen(VF_, {'name': 'F', 'schalten': {'kontakte': [{'id': 'start', 'entity': 'button.v28_start', 'ziel': None}],
                                                                          'status': {'entity': 'sensor.v28_status', 'bereit': ['programmed'], 'laeuft': ['in_use']}}})
                        b_.update(ueber); return b_
                    s21(g21('v28f', f28())); G28_ = geraet('v28f')
                    ck(pruefe() == p0 and G28_['schalten']['art'] == 'fernstart' and G28_['ziel']['modus'] == 'fernstart' and G28_['fassung'] == 'GERAET_V2',
                       'V28: Fernstart aus vorlage_modus mit Knopf und Status -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v28f', f28(leistung={'art': 'fest', 'w': 2000, 'messung': None})))
                    ck(pruefe() == p0, 'V28: Fernstart mit Status, ohne Leistungsmessung -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v23w', w23(ziel={'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5, 'start_erkennen': True, 'anlauf_w': 10})))
                    ck(pruefe() == p0 and geraet('v23w')['ziel']['start_erkennen'] is True, 'V28: start_planen mit start_erkennen/anlauf_w -> gueltig %s' % pruefe()[-1:])
                    s21(g21('v28f', f28(ziel=dict(f28()['ziel'], anmeldung_helfer={'entity': 'input_boolean.v33_angemeldet'}, profil='Sp\u00fcler',
                                                  fertig_bis={'entity': 'input_datetime.v33_fertig_bis', 'vorgabe': '18:00'}))))
                    ck(pruefe() == p0, 'V33: fernstart mit anmeldung_helfer, profil und fertig_bis aus input_datetime -> gueltig %s' % pruefe()[-1:])
                    PG_ = lambda **x_: f28(schalten=dict(f28()['schalten'], **dict({'wecken': {'entity': 'switch.v44_strom'}, 'status': dict(f28()['schalten']['status'] or {'entity': 'sensor.v44_st'},   # noqa: E731  FS_PROGRAMM_V1
                                           schlaf=['off'], nur_wenn=[{'entity': 'binary_sensor.v44_mobil', 'zustand': 'on', 'text': 'Fernstart aus'}]),
                                           'programm': {'entity': 'sensor.v44_prog', 'standard': 'eco', 'aktion': {'dienst': 'miele.set_program', 'geraet': 'a' * 32}, 'nummern': {'eco': 200}}}, **x_)))
                    s21(g21('v28f', PG_()))
                    ck(pruefe() == p0, 'FS_PROGRAMM_V1: Programm, Wecken, Freigabe -> gueltig %s' % pruefe()[-2:])
                    WG_ = lambda k_, **x_: f28(schalten=dict(f28()['schalten'], kontakte=[dict({'id': 'start', 'ziel': None}, **k_)], **dict({'status': {'entity': 'sensor.v45_st', 'bereit': ['ready'], 'laeuft': ['run'],   # noqa: E731  START_WEGE_V1
                                              'nur_wenn': [{'entity': 'binary_sensor.v45_fern', 'zustand': 'on'}]}}, **x_)))
                    AK_ = {'dienst': 'home_connect.start_selected_program', 'geraet': 'b' * 32}
                    for b_ in (WG_({'entity': 'sensor.v45_st'}, aktion=AK_), WG_({'entity': 'select.v45_b', 'option': 'run'})):
                        s21(g21('v28f', b_))
                        ck(pruefe() == p0, 'START_WEGE_V1: Home Connect bzw. Auswahl -> gueltig %s' % pruefe()[-2:])
                    for b_, t_ in ((WG_({'entity': 'sensor.v45_x'}, aktion=AK_), 'dieselbe Entity'), (WG_({'entity': 'sensor.v45_st'}, aktion=dict(AK_, geraet='x')), 'schalten aktion --'),
                                   (WG_({'entity': 'sensor.v45_st'}, aktion=dict(AK_, dienst='homeassistant.restart')), 'schalten aktion --'), (WG_({'entity': 'sensor.v45_st'}, aktion=AK_, wecken={'entity': 'switch.a'}), 'ohne programm und wecken'),
                                   (WG_({'entity': 'button.energiesteuerung_sofort_v28f'}), 'Start-Knopf button.energiesteuerung_sofort_v28f gehoert der App selbst'), (WG_({'entity': 'button.v45_b'}, status={'entity': 'sensor.energiesteuerung_geraet_v28f'}), 'Status sensor.energiesteuerung_geraet_v28f gehoert der App selbst'),
                                   (WG_({'entity': 'select.v45_b'}), 'ohne option'), (WG_({'entity': 'button.v45_b', 'option': 'run'}), 'option nur an einer Auswahl'), (WG_({'entity': 'sensor.v45_st'}), 'falsche Domain'),
                                   (WG_({'entity': 'select.v45_b', 'option': 'run'}, status={'entity': 'sensor.v45_st'}), 'braucht status nur_wenn')):
                        s21(g21('v28f', b_))
                        ck(any(t_ in x_ for x_ in pruefe() if x_ not in p0), 'START_WEGE_V1: %s -> Befund %s' % (t_, [x_ for x_ in pruefe() if x_ not in p0][:2]))
                    P_ = PG_()['schalten']['programm']
                    for x_, t_ in (({'programm': None}, 'wecken ohne programm'), ({'wecken': {'entity': 'light.x'}}, 'schalten wecken --'), ({'programm': dict(P_, nummern={})}, 'nummern'), ({'programm': dict(P_, nummern={'eco': True})}, 'nummern'),
                                   ({'programm': dict(P_, aktion={'dienst': 'homeassistant.restart', 'geraet': 'a' * 32})}, 'aktion'), ({'programm': dict(P_, aktion={'dienst': 'miele.set_program', 'geraet': 'x'})}, 'aktion'),
                                   ({'programm': dict(P_, entity='kaputt')}, 'keine entity_id'), ({'programm': dict(P_, standard=None)}, 'programm standard'), ({'status': {'entity': 'sensor.v44_st'}}, 'ohne Freigabe'), ({'status': {'entity': 'sensor.v44_st', 'nur_wenn': [{'entity': 'x'}]}}, 'nur_wenn -- Liste')):
                        s21(g21('v28f', PG_(**x_)))
                        ck(any(t_ in b_ for b_ in pruefe()), 'FS_PROGRAMM_V1: %s -> Befund %s' % (str(x_)[:70], pruefe()[-1:]))
                    RG_ = [{'ab': '19:30', 'bis': '06:00'}, {'ab': '06:00', 'bis': '15:00'}]   # FRIST_REGEL_V1
                    s21(g21('v28f', f28(ziel=dict(f28()['ziel'], fertig_regeln=RG_))))
                    ck(pruefe() == p0, 'FRIST_REGEL_V1: zwei Regeln je Tageszeit -> gueltig %s' % pruefe()[-1:])
                    for r_, t_ in ((RG_ + RG_[:1], 'zur selben Zeit'), ([], '1 bis 4 Regeln'), ([{'ab': '6 Uhr', 'bis': '15:00'}], '1 bis 4 Regeln'), ([dict(RG_[0], x=1)], '1 bis 4 Regeln'),
                                   ([{'ab': '0%d:00' % i_, 'bis': '12:00'} for i_ in range(5)], '1 bis 4 Regeln'), ([{'ab': '06:00', 'bis': '06:00'}], 'sind gleich'), ('06:00', '1 bis 4 Regeln')):
                        s21(g21('v28f', f28(ziel=dict(f28()['ziel'], fertig_regeln=r_))))
                        ck(any(t_ in x_ for x_ in pruefe()), 'FRIST_REGEL_V1: %s -> Befund %s' % (str(r_)[:60], pruefe()[-1:]))
                    s21(g21('v28f', f28()))
                    for G3_, m3_ in ((f28(ziel=dict(f28()['ziel'], anmeldung_helfer={'entity': 'sensor.v33'})), 'anmeldung_helfer'),
                                     (f28(ziel=dict(f28()['ziel'], anmeldung_helfer='input_boolean.v33')), 'anmeldung_helfer'),
                                     (f28(ziel=dict(f28()['ziel'], profil='')), 'ziel profil'),
                                     (f28(ziel=dict(f28()['ziel'], anmeldung_helfer={'entity': 'input_boolean.v33'})), 'braucht fertig_bis aus einem Datum-Feld'),
                                     (w23(ziel={'modus': 'empfehlung', 'profil': 'X'}), 'nur mit modus start_planen oder fernstart')):
                        s21(g21('v33x', G3_)); ck(any(m3_ in x_ for x_ in pruefe()), 'V33: %s -> Befund %s' % (m3_, pruefe()[-1:]))
                    sf_ = f28()['schalten']
                    for G2_, m_ in ((f28(schalten=dict(sf_, kontakte=[{'id': 'start', 'entity': 'switch.v28', 'ziel': None}])), 'falsche Domain'),
                                    (f28(schalten=dict(sf_, kontakte=[])), 'genau ein Kontakt'), (f28(schalten=dict(sf_, normal='an')), 'normal aus'),
                                    (f28(schalten=dict(sf_, status={'entity': 'sensor.v28_status', 'bereit': []})), 'Liste von Zustaenden'),
                                    (f28(schalten=dict(sf_, status={'entity': 'sensor.v28_status', 'x': 1})), 'status -- null oder'),
                                    (f28(schalten=dict(sf_, status=None), leistung={'art': 'fest', 'w': 2000, 'messung': 'sensor.v28_w'}), 'ohne Status des Geraets'),
                                    (f28(ziel=dict(f28()['ziel'], modus='start_planen')), 'schalten art schalter'),
                                    (w23(ziel={'modus': 'fernstart', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5}), 'schalten art fernstart'),
                                    (w23(schalten={'art': 'schalter', 'kontakte': [{'id': 'stecker', 'entity': 'switch.v23w', 'ziel': None}], 'normal': 'an', 'status': None}), 'status nur bei art fernstart'),
                                    (w23(ziel={'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5, 'start_erkennen': 'ja'}), 'true oder false'),
                                    (f28(ziel=dict(f28()['ziel'], start_erkennen=True)), 'start_erkennen nur mit modus start_planen'),
                                    (w23(ziel={'modus': 'start_planen', 'dauer_min': 120, 'fertig_w': 5, 'fertig_min': 5, 'anlauf_w': -1}), 'anlauf_w')):
                        gid_ = 'v23w' if G2_.get('name') == 'W' else 'v28f'
                        s21(g21(gid_, G2_)); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                        ck(n_ and any(m_ in x_ for x_ in n_) and wg(geraet, gid_) == 'ValueError', 'V28: kaputt (%s) -> Befund, geraet() wirft %s' % (m_, n_[:2]))
                    r28_ = sch23('FERNSTART', False, lambda: (s21(g21('v28f', f28())), [x_ for x_ in pruefe() if x_ not in p0]))
                    ck(any('fernstart' in x_ for x_ in r28_[1]), 'V28: Schalter FERNSTART aus -> art fernstart ist ein Befund %s' % (r28_[1][:1],))
                    s21(g21('v28f', f28())); s21(g21('v23w', w23()))
                    # V35 LEISTUNG_V1
                    def l35(sch_=None, **ueber):
                        b_ = json.loads(json.dumps(KK['geraete_vorlagen']['heizstab_ww']['vorschlag'])); b_.pop('vorlage', None)
                        b_['schalten'] = dict({'art': 'leistung', 'entity': 'number.v35_w', 'normal': 'aus', 'profil': None, 'einheit': None, 'min_w': 0, 'schritt_w': 50, 'abstand_w': 100, 'wiederholen_s': 60}, **(sch_ or {}))
                        b_['leistung'] = {'art': 'stufenlos', 'w': 6000, 'messung': None}
                        b_['ziel']['fuehler'][0]['entities'] = ['sensor.v35_t']; b_['ziel']['soll'], b_['ziel']['plus_k'] = 55, 10
                        b_['woraus']['gern']['ueberschuss'] = {'ein_w': [500], 'aus_w': [100], 'netz_w': None, 'glaetten_min': 3, 'reserve': 'rang', 'bezug_zaehlt': True}
                        return _tief_mischen(b_, ueber)
                    def wr35(u_=None, **x_):
                        return {'gern': dict({'ueberschuss': dict(l35()['woraus']['gern']['ueberschuss'], **(u_ or {}))}, **x_)}
                    s21(g21('v35l', l35())); G35_ = geraet('v35l')
                    ck(pruefe() == p0 and G35_['schalten']['art'] == 'leistung' and G35_['woraus']['gern']['ueberschuss']['bezug_zaehlt'] is True, 'V35: art leistung -> gueltig %s' % pruefe()[-1:])
                    ck(_stellweg_geraet('ding_v35l')['normal']['text'] == 'aus (Leistung 0)', 'V35: Normal eines Leistungsstellers im Klartext')
                    s21(g21('v35l', l35({'ziel': 'ww', 'einheit': '%'}))); ck(pruefe() == p0, 'V35: mit Ziel-Fuehler und Einheit %% -> gueltig %s' % pruefe()[-1:])
                    for G4_, m_ in ((l35({'entity': None}), 'entity fehlt (art leistung)'), (l35({'entity': 'switch.v35'}), 'falsche Domain'), (l35({'entity': 'kaputt'}), 'keine entity_id'),
                                    (l35({'normal': 0}), 'normal aus (Leistung 0)'), (l35({'einheit': 'A'}), 'die Einheit der Entity'), (l35({'min_w': -1}), 'eine Zahl ab 0 oder null'),
                                    (l35({'bereich': [0, 6000]}), 'art leistung ohne kontakte'), (l35({'stufen': []}), 'stufen nur bei art betriebsart'), (l35({'ziel': 'gibtsnicht'}), 'gibtsnicht'),
                                    (l35(leistung={'art': 'fest'}), 'braucht leistung art stufenlos'), (l35(leistung={'w': None}), 'die hoechste Leistung'), (l35(leistung={'w': 0}), 'die hoechste Leistung'),
                                    (l35({'min_w': 7000}), 'ueber der hoechsten Leistung'), (l35(woraus=wr35({'ein_w': [500, 900], 'aus_w': [100, 500]})), 'art leistung genau eine'),
                                    (l35(woraus=wr35({'bezug_zaehlt': 'ja'})), 'bezug_zaehlt -- true oder false'), (l35(woraus=wr35({'bezug_zaehlt': False})), 'bezug_zaehlt -- art leistung verlangt true'), (l35(woraus={'gern': {'ueberschuss': None}}), 'ueberschuss fehlt'),
                                    (l35(fassung='GERAET_V2', woraus=wr35(akku_bis_pct=40)), 'laeuft nur aus Ueberschuss'), (l35(woraus={'noetig': {'immer': True}}), 'laeuft nur aus Ueberschuss')):
                        s21(g21('v35l', G4_)); n_ = [x_ for x_ in pruefe() if x_ not in p0]
                        ck(n_ and any(m_ in x_ for x_ in n_) and wg(geraet, 'v35l') == 'ValueError', 'V35: kaputt (%s) -> Befund, geraet() wirft %s' % (m_, n_[:2]))
                    s21(g21('v23w', dict(w23(), schalten=dict(w23()['schalten'], min_w=5)))); ck(any('min_w nur bei art leistung' in x_ for x_ in pruefe()), 'V35: min_w an einem Schalter -> Befund')
                    VH_ = KK['geraete_vorlagen']['heizstab_ww']['vorschlag']   # BEZUG_ERBT_NICHT_V1
                    ue_ = lambda g_: g_['woraus']['gern']['ueberschuss']   # noqa: E731
                    ck('bezug_zaehlt' not in ue_(vorlage_mischen(VH_, {'woraus': {'gern': {'ueberschuss': {'ein_w': [3300], 'aus_w': [2700]}}}}))
                       and ue_(vorlage_mischen(VH_, {'name': 'X'}))['bezug_zaehlt'] is True and ue_(VH_)['bezug_zaehlt'] is True
                       and ue_(vorlage_mischen(VH_, {'woraus': {'gern': {'ueberschuss': {'ein_w': [3300], 'aus_w': [3000], 'bezug_zaehlt': True}}}}))['bezug_zaehlt'] is True,
                       'BEZUG_ERBT_NICHT_V1: ein Block mit eigenen Schwellen von frueher erbt bezug_zaehlt nicht')
                    K1_ = {'schalten': {'kontakte': [{'id': 'heizstab', 'entity': 'switch.test_hs', 'ziel': None}]}}
                    r_ = [[ue_(vorlage_mischen(KK['geraete_vorlagen'][v_]['vorschlag'], b_)).get(k_) for k_ in ('ein_w', 'aus_w', 'bezug_zaehlt')] for v_, b_ in (
                        ('eigener_schalter', {'leistung': {'w': 2000}}), ('heizstab_ww', K1_), ('heizstab_ww', dict(K1_, leistung={'art': 'fest', 'w': 6000})),
                        ('heizstab_ww', {'leistung': {'art': 'stufen', 'w': [1000, 500]}}), ('eigener_schalter', {'leistung': {'w': {'entity': 'sensor.x', 'vorgabe': 1}}}),
                        ('heizstab_stufenlos', {'schalten': {'min_w': 1000}}), ('heizstab_stufenlos', {}), ('heizkoerper_elektrisch', {'leistung': {'w': [500, 1500]}}),
                        ('heizkoerper_elektrisch', {}))]
                    ck(r_ == [[[2200], [2000], True], [[3300], [3000], True], [[6600], [6000], True], [[1100, 1650], [1000, 1500], True], [[200], [100], None], [[1300], [1100], True], [[500], [200], True], [[1650, 2200], [1500, 2000], True], [[2200, 3300], [2000, 3000], True]],
                       'BEZUG_ERBT_NICHT_V1: eigene Leistung ohne Schwellen -> Schwellen aus der Leistung %r' % (r_,))
                    for w_, aus_, gut_ in ((3000, 3000, True), (3000, 2700, False)):
                        s21(g21('v35b', k21(leistung={'art': 'fest', 'w': w_, 'messung': None}, woraus={'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None, 'gern': {
                            'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [3300], 'aus_w': [aus_], 'netz_w': None, 'glaetten_min': 5, 'reserve': 'rang', 'bezug_zaehlt': True}}})))
                        ck((not any('unter der eigenen Leistung' in x_ for x_ in pruefe())) is gut_, 'BEZUG_V1: aus ab %d W bei %d W Leistung -> %s' % (aus_, w_, 'gueltig' if gut_ else 'Befund'))
                    for z_, gut_ in ((('oben', 'unten'), False), (('oben', 'oben'), True)):   # STUFE_EINZELN_W_V1 auch in pruefe(): mit zwei Fuehlern laeuft der groessere allein
                        s21(g21('v35b', k21(leistung={'art': 'stufen', 'w': [1000, 2000], 'messung': None}, schalten=dict(k21()['schalten'], kontakte=[
                            {'id': 'k%d' % i_, 'entity': 'switch.v35_k%d' % i_, 'ziel': x_} for i_, x_ in enumerate(z_)]), woraus={'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None, 'gern': {
                                'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [1100, 3300], 'aus_w': [1000, 3000], 'netz_w': None, 'glaetten_min': 5, 'reserve': 'rang', 'bezug_zaehlt': True}}})))
                        ck((not any('unter der eigenen Leistung' in x_ for x_ in pruefe())) is gut_, 'STUFE_EINZELN_W_V1: 1000/2000 W, aus ab 1000 W, Fuehler %s -> %s' % (z_, 'gueltig' if gut_ else 'Befund'))
                    ck(stufen_kumuliert([500, 1500], [{'ziel': ['oben']}, {'ziel': 'unten'}]) == [1500, 2000], 'STUFE_EINZELN_W_V1: ein kaputtes ziel ist kein Absturz')
                    ck(all(stufen_kumuliert([500, 1500], x) == [500, 2000] for x in (None, 5, True, 'oben', {'ziel': 'oben'}, [5, None])), 'STUFE_EINZELN_W_V1: kaputte kontakte sind kein Absturz')
                    s21(g21('v35b', k21(leistung={'art': 'fest', 'w': 0, 'messung': None}, woraus={'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None, 'gern': {
                        'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [100], 'aus_w': [0], 'netz_w': None, 'glaetten_min': 5, 'reserve': 'rang', 'bezug_zaehlt': True}}})))
                    ck(any('groesser als 0' in x_ for x_ in pruefe()), 'BEZUG_V1: aus ab 0 W -> Befund (es ginge nie aus)')
                    r35_ = sch23('LEISTUNG', False, lambda: (s21(g21('v35l', l35())), [x_ for x_ in pruefe() if x_ not in p0]))
                    ck(any("art 'leistung' unbekannt" in x_ for x_ in r35_[1]), 'V35: Schalter LEISTUNG aus -> art leistung ist ein Befund %s' % (r35_[1][:1],))
                    s21(g21('v28f', f28())); s21(g21('v23w', w23()))
                    # modi im Katalog kaputt
                    def km23(fn_):
                        K_ = json.loads(json.dumps(KK)); fn_(K_['geraete_vorlagen']['haushaltsgeraet_stecker']); s11(S0, K_)
                        return [x_ for x_ in pruefe() if x_ not in p0]
                    for fn_, m_ in ((lambda v_: v_.__setitem__('modi', []), 'nicht leere Liste'), (lambda v_: v_['modi'].reverse(), 'der erste Modus ist die Vorgabe'),
                                    (lambda v_: v_['modi'].append(dict(v_['modi'][0])), 'doppelt'), (lambda v_: v_['modi'][1]['setzt'].__setitem__('Ziel.art', 'x'), 'Pfad'),
                                    (lambda v_: v_['modi'][1]['setzt'].__setitem__('ziel', {}), 'in einem anderen Pfad'), (lambda v_: v_['modi'][1]['setzt'].__setitem__('schalten.normal', 'vielleicht'), 'normal'),
                                    (lambda v_: v_['modi'][1].__setitem__('extra', 1), '{id (a-z'), (lambda v_: v_['modi'][2]['setzt'].__setitem__('vorlage', 'eigener_schalter'), 'setzt die Vorlage'),
                                    (lambda v_: v_['modi'][1].__setitem__('hinweis', ''), '{id (a-z'), (lambda v_: v_['modi'][1]['setzt'].pop('ziel.dauer_min'), 'ohne dauer_min'),
                                    (lambda v_: v_.__setitem__('extra', 1), '[, modi]')):
                        n_ = km23(fn_); ck(n_ and any(m_ in x_ for x_ in n_), 'V23: modi kaputt (%s) -> Befund %s' % (m_, n_[:1]))
                    s11(S0)
                    s11(S0)
        except Exception as x:
            ck(False, 'V11: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:200]))
        finally:
            if alt11 is None:
                os.environ.pop('ANLAGE_DIR', None)
            else:
                os.environ['ANLAGE_DIR'] = alt11
            _sh.rmtree(td11, ignore_errors=True); neu_laden()
    _selbst_v35(ck)
    _selbst_nebenwert(ck)
    _selbst_zwei_wr(ck)
    _selbst_zehn_haeuser(ck)
    # NORM_V1: Normierung je Rolle
    altn = os.environ.get('ANLAGE_DIR'); tdn = tempfile.mkdtemp(prefix='anlage_norm_')
    try:
        os.environ['ANLAGE_DIR'] = tdn
        KN = {'version': 'T', 'eintraege': {
            'netz.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': True, 'einheit': 'W', 'text': 'Netz'},
            'pv.heute_kwh': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'kWh', 'text': 'PV heute'},
            'puffer.oben_c': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': '\u00b0C', 'text': 'Puffer oben'}}}
        json.dump(KN, open(os.path.join(tdn, 'katalog.json'), 'w'))

        def sn(S_):
            json.dump(S_, open(os.path.join(tdn, 'anlage.json'), 'w')); neu_laden()
        sn({'zuordnung': {'netz.w': 'sensor.netz'}})
        Z0 = {'sensor.netz': {'state': '450', 'attributes': {'unit_of_measurement': 'W'}}}
        ck(normierung() == {} and normiere_zustaende(Z0) is Z0 and umkehren_zustaende(Z0) is Z0, 'NORM_V1: ohne Eintrag dasselbe Objekt')
        NP = {'netz.w': {'paar': ['sensor.bezug', 'sensor.einsp']}}
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w'}, 'normierung': NP})
        ck(pruefe() == [] and ent('netz.w') == 'sensor.es_norm_netz_w', 'NORM_V1: Paar gueltig, ent() -> Norm-Entity %s' % pruefe())
        ZP = {'sensor.bezug': {'state': '0', 'attributes': {'unit_of_measurement': 'kW'}, 'last_updated': '2026-12-20T12:00:00+00:00'},
              'sensor.einsp': {'state': '2.9', 'attributes': {'unit_of_measurement': 'kW'}, 'last_updated': '2026-12-20T12:00:01+00:00'}}
        Zn = umkehren_zustaende(ZP)
        ck(Zn['sensor.es_norm_netz_w']['state'] == '-2900.0' and 'sensor.es_norm_netz_w' not in ZP, 'NORM_V1: umkehren_zustaende rechnet die Norm-Entity %s' % Zn.get('sensor.es_norm_netz_w'))
        ck(pruefe_live(ZP) == [], 'NORM_V1: pruefe_live sieht die Norm-Entity in W %s' % pruefe_live(ZP))
        lv = pruefe_live(dict(ZP, **{'sensor.einsp': {'state': 'unavailable', 'attributes': {}}}))
        ck(len(lv) == 1 and 'sensor.einsp' in lv[0], 'NORM_V1: pruefe_live nennt die tote Quelle %s' % lv)
        ck(pruefe_live(dict(ZP, **{'sensor.einsp': {'state': '2', 'attributes': {'unit_of_measurement': 'kWh'}}})) != [], 'NORM_V1: falsche Dimension ist ein Befund')
        vorh = dict(ZP, **{'sensor.es_norm_netz_w': {'state': '7', 'attributes': {'fassung': _norm.FASSUNG}}})
        ck(normiere_zustaende(vorh)['sensor.es_norm_netz_w']['state'] == '7', 'NORM_V1: was das Lesetor schon gerechnet hat, bleibt')
        sn({'zuordnung': {'netz.w': 'sensor.bezug'}, 'normierung': NP})
        ck(any('zeigt nicht auf sensor.es_norm_netz_w' in x for x in pruefe()), 'NORM_V1: Normierung ohne Zuordnung auf die Norm-Entity -> Befund')
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w'}})
        ck(any('Norm-Entity ohne Normierung' in x for x in pruefe()), 'NORM_V1: Zuordnung auf Norm-Entity ohne Normierung -> Befund')
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w'}, 'normierung': {'netz.w': {'paar': ['sensor.a']}}})
        ck(any('paar braucht' in x for x in pruefe()), 'NORM_V1: kaputte Form -> Befund')
        try:
            normiere_zustaende(ZP); ck(False, 'NORM_V1: kaputte Normierung muss werfen')
        except ValueError:
            ck(True, '')
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w'}, 'normierung': {'netz.w': {'quelle': 'sensor.g', 'umkehren': True}}, 'umkehren': ['netz.w']})
        ck(any('zugleich in umkehren' in x for x in pruefe()), 'NORM_V1: Normierung und umkehren zugleich -> Befund')
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w'}, 'normierung': {'puffer.x': {'quelle': 'sensor.g'}, 'netz.w': {'quelle': 'sensor.g'}}})
        ck(any('puffer.x: nicht im Katalog' in x for x in pruefe()), 'NORM_V1: unbekannter Schluessel -> Befund')
        sn({'zuordnung': {'netz.w': 'sensor.es_norm_netz_w', 'pv.heute_kwh': 'sensor.es_norm_pv_heute_kwh'},
            'normierung': {'netz.w': {'quelle': 'sensor.g', 'einheit': 'kW'}, 'pv.heute_kwh': {'quelle': 'sensor.t', 'zaehler': 'tag'}}})
        ck(pruefe() == [] and set(norm_quellen()) == {'sensor.es_norm_netz_w', 'sensor.es_norm_pv_heute_kwh'}, 'NORM_V1: zwei Normierungen %s' % pruefe())
        Zt = {'sensor.g': {'state': '1.5', 'attributes': {}}, 'sensor.t': {'state': '45210900', 'attributes': {'unit_of_measurement': 'Wh'}}}
        Zt2 = normiere_zustaende(Zt, basis={'sensor.t': '45192450'})
        ck(Zt2['sensor.es_norm_netz_w']['state'] == '1500.0' and Zt2['sensor.es_norm_pv_heute_kwh']['state'] == '18.45', 'NORM_V1: einheit der Form, zaehler tag mit Basis')
        ck(normiere_zustaende(Zt)['sensor.es_norm_pv_heute_kwh']['state'] == 'unavailable', 'NORM_V1: zaehler tag ohne Basis -> unavailable')
        global NORM, NORM_KANDIDATEN
        NORM = False
        try:
            ck(normierung() == {} and any('NORM = False' in x for x in pruefe()), 'NORM_V1: Schalter aus -> keine Normierung, Zuordnung auf Norm-Entity ist ein Befund')
        finally:
            NORM = True
        KL = json.loads(json.dumps(KN)); KL['eintraege']['wp.el_w'] = {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'liste': True, 'einheit': 'W', 'text': 'WP', 'hilfe': {'art': 'jetzt'}}   # LISTE_NORM_V1
        json.dump(KL, open(os.path.join(tdn, 'katalog.json'), 'w'))
        sn({'zuordnung': {'netz.w': 'sensor.netz', 'wp.el_w': ['sensor.es_norm_wp_el_w']}, 'normierung': {'wp.el_w': {'quelle': 'sensor.wp_kw'}}})
        Zl = normiere_zustaende(dict(Z0, **{'sensor.wp_kw': {'state': '1.85', 'attributes': {'unit_of_measurement': 'kW'}}}))
        ck([x for x in pruefe() if 'hilfe_arten' not in x] == [] and liste('wp.el_w') == ['sensor.es_norm_wp_el_w'] and Zl['sensor.es_norm_wp_el_w']['state'] == '1850.0', 'LISTE_NORM_V1: Stromaufnahme in kW, als Liste mit einem Element %s %s' % (pruefe(), Zl.get('sensor.es_norm_wp_el_w')))
        for z_ in ('sensor.es_norm_wp_el_w', ['sensor.es_norm_wp_el_w', 'sensor.l2'], ['sensor.l2']):
            sn({'zuordnung': {'netz.w': 'sensor.netz', 'wp.el_w': z_}, 'normierung': {'wp.el_w': {'quelle': 'sensor.wp_kw'}}})
            ck(any('zeigt nicht auf' in x for x in pruefe()), 'LISTE_NORM_V1: die Liste traegt nur ihre Norm-Entity, nie eine Phase daneben (%s)' % z_)
        ck(norm_umrechenbar('wp.el_w', 'kW')(2) == 2000 and norm_umrechenbar('wp.el_w', 'W') is None and norm_umrechenbar('wp.el_w', 'kWh') is None, 'LISTE_NORM_V1: kW an der Liste umrechenbar')
        json.dump(KN, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        # FREMD_NAMEN_V1: Namen fremder Geraete
        global FREMD_NAMEN
        KF = {'version': 'T', 'integrationen': {'marke_a': 'pv wechselrichter'}, 'eintraege': {
            'pv.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'W', 'text': 'PV', 'hilfe': {'art': 'jetzt'}, 'woerter': ['pv|solar|wechselrichter', 'leistung|power'], 'gegen_groesse': ['blindleistung', 'nenn']},
            'netz.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'W', 'text': 'Netz', 'hilfe': {'art': 'jetzt'}, 'woerter': ['netz|grid|*stromzaehler', 'leistung|power'],
                       'richtung': ['bezug|import', 'einspeis|export'], 'bekannt_je': {'zaehler_x': ['power']}, 'gegen_je': {'marke_b': ['grid power']}, 'gegen_integration': ['mobile_app']},
            'akku.soc': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': '%', 'text': 'Akku', 'hilfe': {'art': 'jetzt'}, 'woerter': ['akku|battery', 'soc|ladestand|level'], 'genuegt': 1,
                         'geraet_braucht': ['akku|battery|laden|charg'], 'geraet_nie': ['kilometer'], 'eindeutig': ['soc']},
            'auto.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'W', 'text': 'Auto', 'hilfe': {'art': 'jetzt'}, 'woerter': ['auto|garage', 'laden|charg'], 'evcc': ['*charge_power']},
            'akku.lade_w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'W', 'art': 'stromspeicher', 'text': 'Akku laden', 'hilfe': {'art': 'jetzt'}, 'woerter': ['laden|charg', 'akku|battery'], 'genuegt': 1},
            'pv.ac_w': {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': 'W', 'liste': True, 'text': 'WR', 'hilfe': {'art': 'jetzt'}, 'woerter': ['pv|solar|wechselrichter', 'ac'], 'nur_ein_hersteller': ['pv.w']}}}
        json.dump(KF, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        def haus(werte):   # {entity: (Name, Einheit, Geraet, Integration, art)} -> (zustaende, geraete)
            Z, G = {}, {'geraete': {}, 'entities': {}}
            for eid, (nm, un, g_, ig, art) in werte.items():
                Z[eid] = {'state': '50', 'attributes': {'unit_of_measurement': un, 'friendly_name': nm}}
                G['geraete'].setdefault(g_, {'name': g_, 'integration': ig})
                G['entities'][eid] = {'geraet': g_, 'integration': ig, 'art': art}
            return Z, G
        def vorn(rolle, werte):
            return [c['entity'] for c in vorschlag(*haus(werte)).get(rolle) or [] if c.get('vorbelegbar')]
        ck(pruefe_hinweise() == [], 'FREMD_NAMEN: der Testkatalog ist gut %s' % pruefe_hinweise())
        A_ = {'sensor.a1': ('SolarNet PV Leistung', 'W', 'SolarNet', 'marke_a', None), 'sensor.a2': ('SolarNet Hausverbrauch Leistung', 'W', 'SolarNet', 'marke_a', None)}
        ck(vorn('pv.w', A_) == ['sensor.a1'], 'FREMD_NAMEN: der Name des Geraets traegt die Rolle nicht, wenn ein Wert sie selbst nennt %s' % vorn('pv.w', A_))
        B_ = {'sensor.b1': ('Box Leistung', 'W', 'Box', 'marke_a', None)}
        ck(vorn('pv.w', B_) == ['sensor.b1'], 'FREMD_NAMEN: integrationen sagt, was das Geraet ist -- ein einziger Wert traegt die Rolle dann %s' % vorn('pv.w', B_))
        ck(vorn('pv.w', dict(B_, **{'sensor.b2': ('Box Eigen Leistung', 'W', 'Box', 'marke_a', None)})) == [], 'FREMD_NAMEN: zwei gleich gute Werte am selben Geraet -- keiner, der Mensch waehlt')
        ck(vorn('pv.w', {'sensor.b1': ('Box Leistung', 'W', 'Box', 'marke_z', None)}) == [], 'FREMD_NAMEN: ein einzelnes Wort (Leistung) traegt keine Rolle')
        ck(vorn('pv.w', {'sensor.p1': ('PV Leistung', 'W', 'Kiste', 'marke_z', 'diagnostic')}) == [] and vorn('pv.w', {'sensor.p1': ('PV Nennleistung', 'W', 'Kiste', 'marke_z', None)}) == [], 'FREMD_NAMEN: Diagnosewert und andere Messgroesse nie')
        L_ = lambda e_, n_, i_='evcc_intg': vorn('akku.lade_w', {e_: (n_, 'W', 'evcc', i_, None)})   # noqa: E731
        ck(L_('sensor.evcc_garage_charge_power', 'evcc Garage Charge power') == [] and L_('sensor.evcc_battery_charge_power', 'evcc Battery Charge power') == ['sensor.evcc_battery_charge_power']
           and L_('sensor.wr_charge_power', 'WR Charge power', 'marke_z') == ['sensor.wr_charge_power'] and 'sensor.evcc_garage_charge_power' in vorn('auto.w', {'sensor.evcc_garage_charge_power': ('evcc Garage Charge power', 'W', 'evcc', 'evcc_intg', None)}),
           'LADEPUNKT_V1: die Leistung eines Ladepunkts von evcc ist nie die des Hausakkus')
        C_ = {'sensor.s1': ('PV Leistung 1', 'W', 'K', 'marke_z', None), 'sensor.s2': ('PV Leistung 2', 'W', 'K', 'marke_z', None)}
        ck(vorn('pv.w', C_) == [] and vorn('pv.w', dict(C_, **{'sensor.s': ('PV Leistung', 'W', 'K', 'marke_z', None)})) == ['sensor.s'], 'FREMD_NAMEN: eines von mehreren gleichen (Strings) ist nie die Summe')
        P_ = {'sensor.n1': ('Netz Bezug Leistung', 'W', 'Z', 'marke_z', None), 'sensor.n2': ('Netz Einspeisung Leistung', 'W', 'Z', 'marke_z', None)}
        ck(vorn('netz.w', P_) == [] and vorn('netz.w', {'sensor.n1': P_['sensor.n1']}) == ['sensor.n1'] and vorn('netz.w', {'sensor.n2': P_['sensor.n2']}) == [], 'FREMD_NAMEN: richtung -- ein Paar ist keine Netzleistung, Einspeisung allein nie')
        ck(vorn('netz.w', dict(P_, **{'sensor.n0': ('Netz Leistung', 'W', 'Z', 'marke_z', None)})) == ['sensor.n0'], 'FREMD_NAMEN: neben dem Paar gilt der Wert mit Vorzeichen')
        ck(vorn('netz.w', {'sensor.x': ('Keller Power', 'W', 'Keller', 'zaehler_x', None)}) == ['sensor.x'] and vorn('netz.w', {'sensor.x': ('Inverter Grid Power', 'W', 'Inverter', 'marke_b', None)}) == []
           and vorn('netz.w', {'sensor.x': ('Netz Leistung', 'W', 'Handy', 'mobile_app', None)}) == [], 'FREMD_NAMEN: bekannt_je, gegen_je und gegen_integration')
        ck(vorn('netz.w', {'sensor.x': ('Hauptstromzaehler Leistung', 'W', 'K', 'marke_z', None)}) == ['sensor.x'], 'FREMD_NAMEN: *wort trifft auch mitten im Wort')
        D_ = {'sensor.d1': ('Thermostat Battery Level', '%', 'Thermostat', 'marke_z', None)}
        ck(vorn('akku.soc', D_) == [] and vorn('akku.soc', dict(D_, **{'sensor.d2': ('Thermostat Battery Charging', 'W', 'Thermostat', 'marke_z', None)})) == ['sensor.d1']
           and vorn('akku.soc', dict(D_, **{'sensor.d2': ('Thermostat Battery Charging', 'W', 'Thermostat', 'marke_z', None), 'sensor.d3': ('Thermostat Kilometerstand', 'km', 'Thermostat', 'marke_z', None)})) == [],
           'FREMD_NAMEN: geraet_braucht und geraet_nie -- die Batterie eines Thermostats oder Autos ist kein Hausakku')
        ck(vorn('akku.soc', {'sensor.d1': ('Haus SoC', '%', 'Haus', 'marke_z', None)}) == ['sensor.d1'], 'FREMD_NAMEN: eindeutig (SoC) braucht geraet_braucht nicht')
        H_ = {'sensor.h1': ('PV AC', 'W', 'WR1', 'marke_z', None), 'sensor.h2': ('Solar Leistung', 'W', 'WR2', 'marke_y', None)}
        ck(vorn('pv.ac_w', {'sensor.h1': H_['sensor.h1']}) == ['sensor.h1'] and vorn('pv.ac_w', H_) == [], 'FREMD_NAMEN: nur_ein_hersteller -- zwei Hersteller, eine halbe Liste wird nie vorgewaehlt')
        h2_ = lambda x_: vorn('pv.ac_w', {'sensor.h1': H_['sensor.h1'], x_: H_['sensor.h2'][:3] + ('utility_meter', None)})   # noqa: E731
        ck([h2_('sensor.pv_erzeugung_heute' + x_) for x_ in ('', '_2', '_kwh')] == [['sensor.h1']] * 3 and [h2_(x_) for x_ in ('sensor.pv_erzeugung_heute_sued', 'sensor.h2')] == [[], []],
           'FREMD_NAMEN: nur_ein_hersteller -- der Tageszaehler der Einrichtung ist keiner, eine selbst gebaute Summe kann es sein')
        FREMD_NAMEN = False
        try:
            ck(vorn('netz.w', P_) == ['sensor.n1', 'sensor.n2'] and len(vorn('pv.w', A_)) == 2, 'FREMD_NAMEN: Schalter aus -> jedes Wort genuegt, wie V34')
        finally:
            FREMD_NAMEN = True
        for feld, wert in (('richtung', ['nur eine']), ('genuegt', 5), ('genuegt', True), ('bekannt_je', ['x']), ('gegen_je', {'m': []}), ('gegen_groesse', 'text'), ('nur_ein_hersteller', ['gibt.es_nicht']), ('geraet_braucht', [])):
            KX = json.loads(json.dumps(KF)); KX['eintraege']['pv.w'][feld] = wert
            json.dump(KX, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
            ck(any(feld in x and 'pv.w' in x for x in pruefe_hinweise()), 'FREMD_NAMEN: pruefe_hinweise meldet %s %r %s' % (feld, wert, pruefe_hinweise()))
        KX = json.loads(json.dumps(KF)); KX['integrationen'] = {'m': 3}
        json.dump(KX, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        ck(any('integrationen' in x for x in pruefe_hinweise()), 'FREMD_NAMEN: pruefe_hinweise meldet integrationen')
        # NORM_EINRICHTUNG_V1: Vorschlag nimmt kW fuer eine W-Rolle (Lese-Rolle) mit Grund; Sollwert-Rolle und andere Groesse nie
        KE = json.loads(json.dumps(KN)); KE['eintraege']['netz.w']['hilfe'] = {'art': 'jetzt'}
        KE['eintraege']['hk.soll_c'] = {'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': '\u00b0C', 'text': 'Soll', 'hilfe': {'art': 'sollwert'}}
        json.dump(KE, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        ZE = {'sensor.netz_kw': {'state': '1.5', 'attributes': {'unit_of_measurement': 'kW', 'friendly_name': 'Netz'}},
              'sensor.netz_kwh': {'state': '1.5', 'attributes': {'unit_of_measurement': 'kWh', 'friendly_name': 'Netz'}},
              'sensor.soll_k': {'state': '300', 'attributes': {'unit_of_measurement': 'K', 'friendly_name': 'Soll'}}}
        VE = vorschlag(ZE)
        ne_ = [c for c in VE.get('netz.w') or [] if c['entity'] == 'sensor.netz_kw']
        ck(len(ne_) == 1 and ne_[0].get('umrechnung') == 'rechnet kW in W um' and not any(c['entity'] == 'sensor.netz_kwh' for c in VE.get('netz.w') or [])
           and not VE.get('hk.soll_c'), 'NORM_EINRICHTUNG: kW-Kandidat fuer W-Rolle mit Grund, kWh nie, Sollwert nie umgerechnet %s' % {k_: VE.get(k_) for k_ in ('netz.w', 'hk.soll_c')})
        VW = vorschlag(dict(ZE, **{'sensor.netz_w': {'state': '1500', 'attributes': {'unit_of_measurement': 'W', 'friendly_name': 'Netz'}}}))
        ck([c['entity'] for c in VW.get('netz.w') or []] == ['sensor.netz_w', 'sensor.netz_kw'], 'NORM_EINRICHTUNG/FREMD_NAMEN_V1: die W-Entity vor der umgerechneten; beide bleiben waehlbar %s' % VW.get('netz.w'))
        ck(norm_umrechenbar('netz.w', 'kW')(1.5) == 1500.0 and norm_umrechenbar('netz.w', 'W') is None and norm_umrechenbar('netz.w', 'EUR/kWh') is None,
           'NORM_EINRICHTUNG: norm_umrechenbar rechnet, gleiche Einheit/fremde Groesse None')
        # ATTRIBUT_V1: Boiler und Thermostat, deren Temperatur nur eine Zusatzangabe ist
        KA = json.loads(json.dumps(KE)); lesen_ = lambda t, wo, **x: dict({'gruppe': 'rolle', 'domain': ['sensor'], 'pflicht': False, 'einheit': '\u00b0C', 'text': t, 'bereich': [0, 110], 'woerter': wo, 'hilfe': {'art': 'jetzt'}}, **x)
        KA['eintraege']['ww.oben_c'] = lesen_('Warmwasser', ['warmwasser|hot water|dhw', 'oben|top'], muss_woerter=['warmwasser|hot water|dhw'], genuegt=1)
        KA['eintraege']['haus.eg_c'] = lesen_('Raum', ['raum|wohn|living'], bereich=[0, 45])
        json.dump(KA, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        z_ = lambda st, c, n, **a: {'state': st, 'attributes': dict({'current_temperature': c, 'friendly_name': n}, **a)}
        ZA = {'water_heater.b': z_('eco', 47, 'Boiler'), 'climate.w': z_('heat', 21.5, 'Wohnzimmer'), 'climate.a': z_('off', 19, 'Auto'), 'water_heater.leer': z_('eco', None, 'Leer')}
        s_ = lambda st, n, u='\u00b0C': {'state': st, 'attributes': {'unit_of_measurement': u, 'device_class': 'temperature', 'friendly_name': n}}
        va_ = lambda Z, k='ww.oben_c': [(c['entity'], c['vorbelegbar']) for c in vorschlag(Z).get(k) or []]
        ck(va_(ZA)[0] == ('water_heater.b', True) and sum(v for _e, v in va_(ZA)) == 1 and not any(e == 'water_heater.leer' for e, _v in va_(ZA)), 'ATTRIBUT_V1: der Boiler traegt das Warmwasser, ein Thermostat nie, ohne Temperatur kein Kandidat %s' % va_(ZA))
        ck(va_(ZA, 'haus.eg_c')[0] == ('climate.w', False) and not any(v for _e, v in va_(ZA, 'haus.eg_c')), 'ATTRIBUT_V1: der Raumthermostat steht zur Wahl, vorgewaehlt nie %s' % va_(ZA, 'haus.eg_c'))
        ck(not vorschlag(ZA).get('hk.soll_c'), 'ATTRIBUT_V1: nie ein Sollwert')
        ck(va_(dict(ZA, **{'sensor.w': s_('46', 'Warmwasser oben')}))[:2] == [('sensor.w', True), ('water_heater.b', False)], 'ATTRIBUT_V1: der Sensor geht vor %s' % va_(dict(ZA, **{'sensor.w': s_('46', 'Warmwasser oben')})))
        ck(va_(dict(ZA, **{'sensor.x': s_('8', 'Keller')}))[:1] == [('water_heater.b', True)], 'ATTRIBUT_V1: ein Fuehler, der die Rolle nicht nennt, steht dahinter')
        ck(not any(v for _e, v in va_(dict(ZA, **{'water_heater.c': z_('eco', 50, 'Boiler Keller')}))), 'ATTRIBUT_V1: zwei Boiler -- der Mensch waehlt')
        for n_ in ('Durchlauferhitzer Bad', 'Pool', 'Wasserkocher', 'Puffer', 'Heizkreis 1'):
            ck(not any(v for _e, v in va_({'water_heater.b': z_('eco', 47, n_)})), 'ATTRIBUT_V1: %s ist kein Warmwasser' % n_)
        ck(not any(v for _e, v in va_({'water_heater.b': z_('unavailable', None, 'Boiler')})) and not va_({'water_heater.b': z_('eco', 400, 'Boiler')}), 'ATTRIBUT_V1: nicht erreichbar nie vorgewaehlt, unmoegliche Temperatur nie')
        ck(attribut_form('ww.oben_c', 'water_heater.b', ZA) == {'quelle': 'water_heater.b', 'attribut': 'current_temperature', 'einheit': '\u00b0C'}
           and attribut_form('ww.oben_c', 'water_heater.b', {'sensor.t': s_('70', 'x', '\u00b0F')})['einheit'] == '\u00b0F'
           and [attribut_form(*x, ZA) for x in (('netz.w', 'water_heater.b'), ('hk.soll_c', 'water_heater.b'), ('ww.oben_c', 'sensor.x'), ('ww.oben_c', None))] == [None] * 4, 'ATTRIBUT_V1: die Form, mit der Einheit des Hauses')
        _norm.ATTRIBUT = False
        try:
            ck(not va_(ZA) and attribut_form('ww.oben_c', 'water_heater.b', ZA) is None, 'ATTRIBUT_V1: Schalter aus -> wie vorher')
        finally:
            _norm.ATTRIBUT = True
        json.dump(KE, open(os.path.join(tdn, 'katalog.json'), 'w')); neu_laden()
        NORM_KANDIDATEN = False
        try:
            ck(not any(c['entity'] == 'sensor.netz_kw' for c in vorschlag(ZE).get('netz.w') or []), 'NORM_EINRICHTUNG: Schalter aus -> kW-Kandidat verworfen wie V27')
        finally:
            NORM_KANDIDATEN = True
    except Exception as x:
        ck(False, 'NORM_V1: Absturz im Selbsttest %s: %s' % (type(x).__name__, str(x)[:200]))
    finally:
        if altn is None:
            os.environ.pop('ANLAGE_DIR', None)
        else:
            os.environ['ANLAGE_DIR'] = altn
        _sh.rmtree(tdn, ignore_errors=True); neu_laden()
    print('%s SELBSTTEST: %d ok / %d FEHL %s' % (VERSION, ok, len(fe), fe))
    return 0 if not fe else 1


MUTANTEN = [   # GRIFF_MODUS_V1, KNOPF_V1
    ("                    a = 'auswahl' if mo_ else _WP_DOMAINS", "                    a = _WP_DOMAINS", 'GRIFF_MODUS_V1: Text an climate ist die Betriebsart'),
    ("                if (e, mo_) in ents:", "                if e in [x_[0] for x_ in ents]:", 'GRIFF_MODUS_V1: Betriebsart neben der Soll-Temperatur'),
    ("        if all(isinstance(z, dict) and str(z.get('entity')).split('.', 1)[0] in ('button', 'input_button') for z in L):", "        if False:", 'KNOPF_V1: nur ein Knopf ist kein Griff'),
    ("                if w != 'press':", "                if False:", 'KNOPF_V1: ein Knopf nimmt nur press'),
    ("for k, v in _AKKU_DOMAINS.items() if v != 'knopf'}", "for k, v in _AKKU_DOMAINS.items()}", 'KNOPF_V1: an der Waermepumpe kein Knopf'),
    # ATTRIBUT_V1
    ("if k in ATTRIBUT_VOR and not gut and len(V) == 1 and", "if k in ATTRIBUT_VOR and len(V) == 1 and", 'ATTRIBUT_V1: Boiler neben dem Sensor vorgewaehlt'),
    ("not gut and len(V) == 1 and V[0]", "not gut and V and V[0]", 'ATTRIBUT_V1: einer von zwei Boilern geraten'),
    ("(integ in _ATTRIBUT_NICHT or any(_enthaelt(w_, t) for w_ in _ATTRIBUT_GEGEN for t in T))", "integ in _ATTRIBUT_NICHT", 'ATTRIBUT_V1: der Pool wird Warmwasser'),
    ("    return '\\u00b0F' if n.get(", "    return '\\u00b0C' if n.get(", 'ATTRIBUT_V1: Fahrenheit als Celsius gelesen'),
    # ANLAGE_V21 GERAET_V1: jede neue Regel absichtlich kaputt -> --selbsttest rot (Lauf: --mutanten)
    ('        if wa.get(k) is not None and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):', '        if False:', 'WARMWASSER_PLAN_V1: Grenzen egal'),
    ('        if wa.get(k) is not None and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):', '        if wa.get(k) is not None and (not _zahl20(wa[k]) or not lo < wa[k] < hi):', 'WARMWASSER_PLAN_V1: Grenzwert selbst gilt'),
    ("    if soll is None:\n        f.append('%s nur an", "    if False:\n        f.append('%s nur an", 'WARMWASSER_PLAN_V1: jede Vorlage'),
    ("    if (L is None) != (wa.get('warm_c') is None):", '    if False:', 'WARMWASSER_PLAN_V1: Warmzeit ohne Temperatur'),
    ("    if not isinstance(wa.get('netz'), bool):", '    if False:', 'WARMWASSER_PLAN_V1: Netzbezug offen'),
    ('        if fu is None and not vl:', '        if False:', 'WARMWASSER_PLAN_V1: Boiler ohne Fuehler sperren'),
    ("            if soll == 'sperren' and _zahl20(hoch) and _zahl20(h['c'])", "            if False and _zahl20(h['c'])", 'WARMWASSER_PLAN_V1: Legionellen ueber dem Regler'),
    ("        if sch.get('art') != 'schalter' or sch.get('normal') != 'an':\n            f.append('%s: ein Elektroboiler bleibt ohne die App an", "        if False:\n            f.append('%s: ein Elektroboiler bleibt ohne die App an", 'WARMWASSER_PLAN_V1: Boiler ohne die App aus'),
    ("        if _d_(_d_(g['woraus']).get('noetig')).get('immer') is not True:\n            f.append('%s: ein Elektroboiler", "        if False:\n            f.append('%s: ein Elektroboiler", 'WARMWASSER_PLAN_V1: Boiler ohne Vorgabe aus'),
    ("    elif soll == 'heben' and sch.get('art') == 'schalter' and sch.get('normal') != 'aus':", '    elif False:', 'WARMWASSER_PLAN_V1: Eingang ohne die App an'),
    ("        return ['%s: wasser fehlt -- {liter, personen, eigen_c, ...} (Elektroboiler)' % wo] if vid == 'elektroboiler' else []", '        return []', 'WARMWASSER_PLAN_V1: Boiler ohne Angaben'),
    ("    elif _zahl20(hoch) and _zahl20(wa.get('eigen_c')) and wa['eigen_c'] > hoch:", '    elif False:', 'WARMWASSER_PLAN_V1: eigener Regler ueber der hoechsten Temperatur'),
    ("                if 'fuehler' not in zi:\n", "                if False:\n", 'LEGIO_NACHWEIS_V1: Haltezeit ohne Fuehler'),
    ("not 1 <= x_ <= 240:", "False:", 'LEGIO_NACHWEIS_V1: jede Haltezeit'),
    ('    _waerme_ableiten(g, roh)   # WAERME_V1\n', '', 'WAERME_V1: die Zahlen folgen nicht'),
    ("        le['w'] = round(rwa['kw'] * 1000)", '        pass', 'WAERME_V1: Leistung folgt kw nicht'),
    ("            wa['kw'] = round(sum(w) / 1000.0, 3)", '            pass', 'WAERME_V1: kw folgt der Leistung nicht'),
    ("            zi['plus_k'] = rwa['plus_k']", '            pass', 'WAERME_V1: plus_k der Regel folgt nicht'),
    ('    if k in wa and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):', '    if False:', 'WAERME_V1: Grenzen egal'),
    ('    if k in wa and (not _zahl20(wa[k]) or not lo <= wa[k] <= hi):', '    if k in wa and (not _zahl20(wa[k]) or not lo < wa[k] < hi):', 'WAERME_V1: Grenzwert selbst gilt'),
    ('        if k in wa and b_ != ba:', '        if False:', 'WAERME_V1: Schluessel der anderen Bauart'),
    (' or p[0] == p[1] for p in L)\n', ' for p in L)\n', 'WAERME_V1: leeres Ladefenster'),
    ("] if soll or sch.get('art') == 'thermostat' else []\n    if not isinstance(wa, dict):", '] if False else []\n    if not isinstance(wa, dict):', 'WAERME_V1: waerme ist Pflicht'),
    ('    if soll and ba != soll:', '    if False:', 'WAERME_V1: Vorlage und Bauart'),
    (" > max(1.0, 10.0 * wa['kw']):", ' > 1e9:', 'WAERME_V1: kw und Leistung widersprechen sich'),
    ("        elif sch.get('normal') != 'an':\n            f.append('%s: ein Nachtspeicher", "        elif False:\n            f.append('%s: ein Nachtspeicher", 'WAERME_V1: Nachtspeicher ohne normal an'),
    ("        if no.get('immer') is not True:\n", '        if False:\n', 'WAERME_V1: Nachtspeicher ohne immer'),
    ("        if sch.get('normal') != 'aus':\n            f.append('%s: eine Heizung mit Raumfuehler ist", "        if False:\n            f.append('%s: eine Heizung mit Raumfuehler ist", 'WAERME_V1: Raum normal an'),
    ("        if zi.get('art') != 'temperatur_halten' or len(G) != 1:", "        if zi.get('art') != 'temperatur_halten':", 'WAERME_V1: zwei Fuehlergruppen'),
    ("        if no.get('immer') is not True or no.get('ohne_plan') is not True:", "        if no.get('immer') is not True:", 'WAERME_V1: Raum ohne ohne_plan'),
    ("zi.get('plus_k') != wa['plus_k']:", 'False:', 'WAERME_V1: zwei verschiedene plus_k'),
    ("not e.startswith('climate.'):", 'False:', 'WAERME_V1: Thermostat an jeder Entity'),
    ('    if len(K) > WAERME_KONTAKTE_MAX:', '    if False:', 'WAERME_V1: beliebig viele Schalter'),
    ("if art == 'schalter' and (_d_(e.get('waerme')).get('bauart') == 'speicher' or", "if art == 'schalter' and (False or", 'WAERME_V1: Normalzustand des Nachtspeichers'),
    (" or ka == 'schalter' and _d_(g.get('waerme')).get('bauart') == 'speicher')) and not (WASSER", " or ka == 'schalter')) and not (WASSER", 'WAERME_V1: ziel absicht an jedem Schalter'),
    ("            if not ev and e.get('art') == 'stromspeicher' and kennung.startswith(' evcc ')", "            if False and kennung.startswith(' evcc ')", 'LADEPUNKT_V1 Ladepunkt als Hausakku'),
    ("and ' battery ' not in kennung and any(kennung.endswith(x) for x in lade_):", "and any(kennung.endswith(x) for x in lade_):", 'LADEPUNKT_V1 Akku aus evcc nie'),
    ("            M['antworten'] = dict(M['antworten'] if isinstance(M.get('antworten'), dict) else {}, **aw)", "            M['antworten'] = dict(aw)", 'VERBRAUCH_FRAGE_V1: die uebrigen Antworten gehen verloren'),
    (" and isinstance(w, str) and len(w) <= ANTWORT_MAX for k, w in aw.items())", " and isinstance(w, str) for k, w in aw.items())", 'VERBRAUCH_FRAGE_V1: beliebig lange Antwort'),
    ("isinstance(k, str) and re.fullmatch(ANTWORT_APP, k) and", "isinstance(k, str) and", 'VERBRAUCH_FRAGE_V1: jede Antwort ueberschreibbar'),
    ("|hb\\.(?:boiler_wer|solar))'", "|hb\\.[a-z_]+)'", 'VERKNUEPFT_V1: jede Antwort zum Haus ueberschreibbar'),
    ("                    if fe:\n                        B.append('Overlay: Kennwert %s.speicher", "                    if False:\n                        B.append('Overlay: Kennwert %s.speicher", 'VERKNUEPFT_V1: jeder Weg gilt'),
    ("','.join(J_[x][0] for x in v.split(','))", "v", 'VERKNUEPFT_V1: Platz statt Kennung'),
    ("                        ziel_[0]['kennwerte'].pop('speicher', None)\n", "                        pass\n", 'VERKNUEPFT_V1: abgewaehlt bleibt stehen'),
    ("{x for x, y in J_.items() if len(y) == 1 and isinstance(y[0], str)}", "set(J_)", 'VERKNUEPFT_V1: Platz mit zwei Dingen'),
    ("    f += _pruefe_gezeigt()", "    f += []", 'V39: nur_gezeigt ungeprueft'),
    (" if HB is not None and hasattr(HB, 'heutig') and not roh else L", " if False else L", 'WORT_V2: ein \u00e4lterer Standort zeigt die alten Woerter'),
    ("if not _gezeigt_fehler(x)] if isinstance(L, list) else []", "] if isinstance(L, list) else []", 'V39: der Leser gibt Kaputtes weiter'),
    ("for i in sorted(set(ids) & da)]", "for i in ()]", 'V39: geplant und nur gezeigt zugleich'),
    ("    k = (id(zustaende), id(geraete), fach is None)", "    k = 1", 'V41: gemerkt ohne die Zustaende'),
    ("    k = (id(zustaende), id(geraete), fach is None)", "    k = (id(zustaende),)", 'V41: gemerkt ohne die Geraete'),
    ("        _MERKEN.d = None\n", "        pass\n", 'V41: der Block endet nie'),
    ("    try:\n        yield\n    finally:\n        _MERKEN.d = None\n", "    yield\n    _MERKEN.d = None\n", 'V41: nach einer Ausnahme bleibt gemerkt'),
    ("_MERKEN = threading.local()", "_MERKEN = type('M', (), {})()", 'V41: alle Faeden teilen'),
    ("        d[k] = (zustaende, geraete, pickle", "        d[k] = (None, None, pickle", 'V41: Objekte nicht gehalten'),
    ("    if d is None:\n        return _kandidaten_rechnen(", "    if True:\n        return _kandidaten_rechnen(", 'V41: nie gemerkt'),
    ("    return pickle.loads(d[k][2])", "    d[k] = d[k] if len(d[k]) > 3 else d[k] + (pickle.loads(d[k][2]),)\n    return d[k][3]", 'V41: alle teilen eine Kopie'),
    ("    return None if not w else ' ' + w + ' ' if len(w) < 4 else ' ' + w", "    return None if not w else ' ' + w", 'V41: kurze Woerter treffen den Anfang'),
    ("    if ' ' in w:   # ZWEIT_V1", "    if False:   # ZWEIT_V1", 'V41: Wortfolge mitten im Wort'),
    ("    if wort.startswith('='):   # nur das ganze Wort", "    if False:   # nur das ganze Wort", 'V41: ganzes Wort ungelesen'),
    ("((katalog()['eintraege'].get(r) or {}).get('baustein_ohne') is not True and ", "(True and ", 'V38: baustein_ohne ungelesen'),
    ("        if 'baustein_ohne' in e and not (", "        if False and not (", 'V38: baustein_ohne ungeprueft'),
    ("    return f + _kennwert_ziel_fehler(D)", "    return f", 'V38: pruefe ohne die Ziele der Kennwerte'),
    ("            falsch = [x for x in w if x not in ids or x == d['id']]", "            falsch = [x for x in w if x not in ids]", 'V38: Speicher laedt sich selbst'),
    ("            if falsch or len(set(w)) != len(w):", "            if falsch:", 'V38: Speicher doppelt'),
    ("            if isinstance(kw[k], (int, float)) and kw[k] > 0:", "            if False:", 'V38: Modulflaeche ohne Neigung'),
    ("if kw.get(t) is None]", "if not kw.get(t)]", 'V38: 0 Grad gilt als fehlend'),
    ("            if GRIFFE_EIGEN and vid is not None and isinstance(roh.get('schalten'), dict)", "            if False and vid is not None and isinstance(roh.get('schalten'), dict)", 'GRIFFE_EIGEN_V1: Griffe der Vorlage gemischt'),
    ("            elif e.split('.', 1)[0] not in _DOMAINS_BETRIEBSART:", "            elif False:", 'V27: Betriebsart-Domain ungeprueft'),
    ("                elif v_ == nm_:", "                elif False:", 'V27: Stufe gleich Normal-Betriebsart erlaubt'),
    ("            elif ka == 'betriebsart' and nk and len(w) != nk:", "            elif False:", 'V27: Leistung je Stufe ungezaehlt'),
    ("                if ka == 'leistung' and isinstance(e_, list) and len(e_) != 1:", "                if False:", 'V35: art leistung mit mehreren Schwellen'),
    ("        g['woraus']['gern']['ueberschuss'].pop('bezug_zaehlt', None)", "        pass", 'BEZUG_ERBT_NICHT_V1'),
    ("    w_eigen = isinstance(roh, dict) and 'w' in _pfad3(roh, ('leistung',))\n", "    w_eigen = False\n", 'BEZUG_ERBT_NICHT_V1 Schwellen aus der Leistung'),
    ('                    if any(x <= 0 for x in a_):', '                    if False:', 'BEZUG_V1 aus ab 0 W'),
    ("        le['w'] = le['w'][:n]\n", "        pass\n", 'BEZUG_ERBT_NICHT_V1 weniger Kontakte'),
    ("        w = sorted(w, reverse=True)\n", "        pass\n", 'STUFE_EINZELN_W_V1: der groesste kann allein laufen'),
    ('(kontakte if isinstance(kontakte, list) else ())', '(kontakte or ())', 'STUFE_EINZELN_W_V1: kaputte kontakte stuerzen ab'),
    ("else stufen_kumuliert(w_, sch.get('kontakte')) if", "else [sum(w_[:i_ + 1]) for i_ in range(len(w_))] if", 'STUFE_EINZELN_W_V1: pruefe zaehlt die Stufen der Reihe nach'),
    ("                    if any(a_[i_] < m_[i_] - 1 for", "                    if False and any(a_[i_] < m_[i_] - 1 for", 'BEZUG_V1: Schwelle unter der eigenen Leistung'),
    ("            if le_.get('art') != 'stufenlos':", "            if False:", 'V35: art leistung ohne stufenlose Leistung'),
    ("                if 'bezug_zaehlt' in u and not isinstance(u['bezug_zaehlt'], bool):", "                if False:", 'V35: bezug_zaehlt ungeprueft'),
    ("                if ka == 'leistung' and u.get('bezug_zaehlt') is not True:", "                if False:", 'V35: art leistung ohne bezug_zaehlt'),
    ("        if ka != 'leistung' and any(k in sch for k in _LS_SCHLUESSEL):", "        if False:", 'V35: Leistungsfelder an fremder Art'),
    ("            if ka in ('betriebsart', 'leistung') and sch.get('ziel') is not None and sch['ziel'] not in gids:", "            if False:", 'V27: schalten ziel ungeprueft'),
    ("        if w != 'eigen' and isinstance(al_.get(w), dict):   # ALLEIN_V1", "        if False:   # ALLEIN_V1", 'ALLEIN_V1: allein hebt zwei Steller auf / Bedingung'),
    ("                if zi_ not in (zw_ or []):", "                if False:", 'ALLEIN_V1: Ziel-Bedingung'),
    ("evcc_da = x['platz'] == 'hausakku' or (hat('auto') if 'auto' in KB else False)", "evcc_da = hat('auto') if 'auto' in KB else False", 'EVCC_AKKU_ALLEIN_V1: Hausakku ueber evcc nur mit Wallbox'),
    ("evcc_da = x['platz'] == 'hausakku' or (hat('auto') if 'auto' in KB else False)", "evcc_da = True", 'EVCC_AKKU_ALLEIN_V1: evcc ohne Wallbox auch an Rahmen und Waermepumpe'),
    ("            if w == 'evcc' and not evcc_da:\n                f.append('Stellweg %s: Steller evcc, aber Baustein auto aus (kein evcc an diesem Standort)' % a_)\n            for zn_", "            for zn_", 'ALLEIN_V1: evcc ohne Baustein auto'),
    ("        if x.get('eigen_gewaehlt') is True and w != 'eigen':   # ANLAGE_V26", "        if False:   # ANLAGE_V26", 'V26: eigen_gewaehlt hebt zwei Steller auf'),
    ("        hr.add('geraet:' + n)", "        pass", 'V24 GERAET_OHNE_HA_V1: Kennung geraet:<id>'),
    ("not (GERAET_OHNE_HA and isinstance(x, str) and _GERAET_KENNUNG.match(x))", "not (isinstance(x, str) and x.startswith('geraet:'))", 'V24: geraet:<id> nur in der strengen Form'),
    ("    hr = {n: _kennung(n, G[n]) for n in G}", "    hr = {n: set(G[n].get('ha_regel') or []) for n in G}", 'V24: zwei Schreiber -- fremd_aus kennt geraet:<id>'),
    ("    hr = _kennung(n, g)   # GERAET_OHNE_HA_V1", "    hr = set(g.get('ha_regel') or [])   # GERAET_OHNE_HA_V1", 'V24: $fremd_aus kennt geraet:<id>'),
    ("and (e['ha_regel'] or GERAET_OHNE_HA) for n, e in", "and (e['ha_regel']) for n, e in", 'V24: heiles Geraet ohne ha_regel hebt zwei Steller auf'),
    ("            r[k] = _tief_mischen(basis[k], v) if k in basis else json.loads(json.dumps(v))", "            r[k] = json.loads(json.dumps(basis[k])) if k in basis else json.loads(json.dumps(v))", 'Mischen: das Geraet gewinnt'),
    ("    fehlt = [k for k in _GERAET_PFLICHT if k not in g]", "    fehlt = []", 'Pflichtfelder des Blocks'),
    ("                elif k['entity'].split('.', 1)[0] not in dom:", "                elif False:", 'Kontakt-Entity in falscher Domain'),
    ("    if e is None and not vl:\n        f.append('%s: Verweis ohne entity' % wo)", "    if False:\n        f.append('%s: Verweis ohne entity' % wo)", 'Verweis ohne entity'),
    ("    if 'op' not in b or b['op'] is None:", "    if False:", 'Bedingung ohne op'),
    ("        if pr is not None and (not isinstance(pr, str) or pr not in _geraete_profile()):", "        if False:", 'unbekanntes Profil'),
    ("            elif ka == 'schalter' and nk and len(w) != nk:", "            elif False:", 'Stufen = Kontakte'),
    ("        if len(L) > 1:\n            for n in L:", "        if False:\n            for n in L:", 'ein Stellweg hoechstens ein Geraet'),
    ("        if len(besitzer) != 1:", "        if False:", 'zwei Schreiber: dieselbe Entity an zwei Geraeten'),
    ("            if erlaubt and all(isinstance(d_, str) and d_.endswith('.turn_off') for d_ in di):", "            if erlaubt:", 'fremd_aus nur fuer AUS'),
    ("            erlaubt = sorted(set(fa.get(b, [])) & hr.get(n, set()))", "            erlaubt = sorted(set(fa.get(b, [])))", 'fremd_aus nennt eine ha_regel des Schreibers'),
    ("                if not frei:", "                if False:", 'zwei Schreiber: Rolle eines anderen Stellwegs'),
    ("            if e in v20e and v20e[e] != n:", "            if False:", 'zwei Schreiber: Stellweg je Ding'),
    ("        elif w != 'eigen' and lf and 'eigen' in x['steller'] and not (w == 'ha_profil' and _geraet_waechter(a_)):", "        elif w != 'eigen' and lf and 'eigen' in x['steller']:", 'zwei Steller entfaellt mit Geraet und ha_regel'),
    ("and not (w == 'ha_profil' and _geraet_waechter(a_)):", "and not _geraet_waechter(a_):", 'nur ha_profil hebt zwei Steller auf (niemand nicht)'),
    ("        return any(e.get('stellweg') == name and not st['fehler'].get(n) and isinstance(e.get('ha_regel'), list) and (e['ha_regel'] or GERAET_OHNE_HA) for n, e in st['eintraege'].items())   # GERAET_OHNE_HA_V1", "        return any(e.get('stellweg') == name for n, e in st['eintraege'].items())", 'Waechter nur fuer ein heiles Geraet mit ha_regel'),
    ("                steller = xa['vorgabe']", "                steller = 'ha_profil'", 'ding_<id> ohne Eintrag: Vorgabe niemand'),
    ("    if st['fehler'][id_]:", "    if any(st['fehler'].values()):", 'geraet(): nur der eigene Befund sperrt'),
    ("            elif fk.get('geraet') and fk['geraet'] in sp['geraete']:", "            elif False:", 'Sperre auf Geraete-Ebene'),
    ("        sp = stellen_sperre([d for d in D if ep is None or d.get('platz') != ep], auszug)", "        sp = stellen_sperre(D, auszug)", 'Sperre ohne den eigenen Platz'),
    ("    if s.get('bei_fehler') not in ('abbrechen', 'weiter'):", "    if False:", 'Schritt: bei_fehler'),
    ("    if v['schalten_art'] != v['vorschlag']['schalten'].get('art') or v['ziel_art'] != v['vorschlag']['ziel'].get('art'):", "    if False:", 'Vorlage: Arten = Vorschlag'),
    ("            if w == '$w':\n                hat_w = True\n                if n not in AKKU_GRIFF_W:", "            if w == '$w':\n                hat_w = True\n                if False:", 'AKKU_HA_V1: $w nur in Leistungs-Griffen'),
    ("        if n == 'netzladen' and not hat_w:", "        if False:", 'AKKU_HA_V1: netzladen braucht $w'),
    ("            if g['stellweg'] != AKKU_STELLWEG:", "            if False:", 'AKKU_HA_V1: nur am Stellweg hausakku'),
    ("    if ka == 'akku' and isinstance(zi, dict) and zi.get('art') != 'absicht':", "    if False:", 'AKKU_HA_V1: akku nur mit ziel absicht'),
    ("            elif not _eid_ok(e) or e.split('.', 1)[0] not in _AKKU_DOMAINS:", "            elif not _eid_ok(e):", 'AKKU_HA_V1: nur stellbare Domains'),
    ("            if ei == '%' and not (_zahl20(z.get('nenn_w')) and z['nenn_w'] > 0) and not (vl and z.get('nenn_w') is None):", "            if False:", 'AKKU_HA_V1: % braucht nenn_w'),
    ("        if not GERAET:\n            F[n].append(", "        if False:\n            F[n].append(", 'Rueckweg GERAET = False'),
    ("    dn |= set(_geraet_ding_namen_roh())", "    dn |= set()", 'nicht_scharf kennt ding_<id> eines Geraets'),
    ("        if isinstance(su.get('fremd_aus'), list) and hr & set(x for x in su['fremd_aus'] if isinstance(x, str)):", "        if False:", 'Platzhalter $fremd_aus: Kontakte der Geraete mit fremd_aus'),
    ("                if isinstance(x_, str) and x_.split('.', 1)[-1].startswith('energiesteuerung_'):", "                if False:", 'EIGENE_NIE_V1: die App als ihr eigener Start-Knopf'),
    ("                        neu += [dict(b, entity=x) for x in fa]", "                        neu += [b]", 'Platzhalter $fremd_aus in nur_wenn: je Entity eine Bedingung'),
    ("            if not L:\n                return None   # nichts abzuwerfen", "            if False:\n                return None   # nichts abzuwerfen", 'Platzhalter $fremd_aus leer: Schritt entfaellt'),
    ("            return _PLATZHALTER_TEXT.sub(lambda m: eins('$' + m.group(1)), v)", "            return v", 'Platzhalter im Text einer Meldung'),
    ("        r += [(s_['entity'], 'griff', None) for s_ in", "        r += [(s_['entity'], 'griff', None) for s_ in () and", 'Griffe zaehlen als Schreiber'),
    ("if woher == 'griff' and rahmen_ and 'evcc' in e", "if False and 'evcc' in e", 'Griff auf ein Feld des Rahmens (GRIFF_EVCC_V1)'),
    ("rahmen_ and 'evcc' in e and", "rahmen_ and '.evcc_' in e and", 'evcc mitten im Namen (GRIFF_EVCC_V1)'),
    ("rahmen_ and 'evcc' in e and", "rahmen_ and", 'ohne evcc im Namen kein Befund (GRIFF_EVCC_V1)'),
    ("if woher == 'griff' and e in rollen and rollen[e][0]", "if False and rollen[e][0]", 'Griff auf ein Stellglied des Zusatzakkus (GRIFF_D2_V1)'),
    (" and hk_ == ['eigen', 'ha_profil']:", " and hk_[1] == 'ha_profil':", 'eine Heizkurve, die niemand stellt, sperrt ihre Zahl (GRIFF_HK_V1)'),
    (" and hk_ == ['eigen', 'ha_profil']:", " and hk_[0] == 'eigen':", 'eine Waermepumpe, die niemand stellt, sperrt die Heizkurve (GRIFF_HK_V1)'),
    (" and hk_ == ['eigen', 'ha_profil']:", " and False:", 'Waermepumpe und Heizkurve an derselben Zahl (GRIFF_HK_V1)'),
    ("(rollen[e][0].get('platz'), rollen[e][1]) == ('haus', 'schieber_stellwert') and hk_", "rollen[e][0].get('platz') == 'haus' and hk_", 'Messwert der Heizkurve ist kein Stellglied (GRIFF_HK_V1)'),
    (" in D2_STELLT and hk_[1] != 'niemand':", " in D2_STELLT:", 'eine Waermepumpe, die niemand stellt, sperrt den Zusatzakku (GRIFF_D2_V1)'),
    (" and rollen[e][1] in D2_STELLT and", " and", 'Messwert des Zusatzakkus ist kein Stellglied (GRIFF_D2_V1)'),
    ("in ('kontakt', 'entity', 'griff') for n_", "in ('kontakt', 'entity') for n_", 'Griff ist Besitzer'),
    ("        for e, woher, dienst in _schreib_entities(g, st['profile'].get(n)):", "        for e, woher, dienst in _schreib_entities(g):", 'zwei Schreiber mit dem aufgeloesten Profil'),
    ("        if x not in K_:\n            f.append('%s: Platzhalter $rolle:%s", "        if False:\n            f.append('%s: Platzhalter $rolle:%s", 'Platzhalter $rolle: Schluessel des Katalogs'),
    ("            if k is None or not _eid_ok(k.get('entity')):", "            if k is None:", 'Platzhalter $kontakt unaufloesbar -> Befund'),
    ("    if not isinstance(r, str) or r not in SPEICHER_REGELN:", "    if not isinstance(r, str):", 'V22: regel bekannt'),
    ("        fehlt = [k for k in R['e_pflicht'] if k not in e]", "        fehlt = []", 'V22: Pflicht-Schluessel in e'),
    ("        un = sorted(str(k) for k in e if k not in bekannt)", "        un = []", 'V22: unbekannter Schluessel in e'),
    ("            un = sorted(str(k) for k in w if k not in R['w'])", "            un = []", 'V22: unbekannter Schluessel in w'),
    ("                if not isinstance(v, list) or not v or any(", "                if not isinstance(v, list) or any(", 'V22: geraete_w nicht leer'),
    ("            elif not (_eid_ok(v) or (vl and v is None)):", "            elif not (_eid_ok(v) or v is None):", 'V22: e-Wert am Standort eine entity_id'),
    ("        if _eid_ok(e.get('kontakt')) and ks and e['kontakt'] not in ks:", "        if False:", 'V22: e.kontakt ist ein Kontakt des Geraets'),
    ("                if not _ist_verweis(v):\n", "                if False:\n", 'V22: w nur Verweise'),
    ("                if v.get('vorgabe') is not None and not _zahl20(v['vorgabe']):", "                if False:", 'V22: w vorgabe Zahl oder null'),
    ("    fremd = sorted(str(k) for k in zi if k not in _SPEICHER_ZIEL and not str(k).startswith('_'))", "    fremd = []", 'V22: fremde Schluessel im ziel speicher'),
    ("            f += _speicher_fehler(zi, wo, vl, sch if ka == 'schalter' else {})", "            pass", 'V22: speicher geprueft'),
    ("            if _eid_ok(e.get(k)) and e[k].split('.', 1)[0] != dom_:", "            if False:", 'V22: zaehler_heartbeat nur counter'),
    ("            r.append((zi['e'][k_], 'profil', d_))", "            pass", 'V22: zaehler_heartbeat zaehlt als Schreiber'),
    ("                                                             or not isinstance(x_['md5'], str) or not _MD5.match(x_['md5']) for x_ in uv_)):", "                                                             or not isinstance(x_['md5'], str) for x_ in uv_)):", 'V22: umschalten_vorlagen md5 32 Hex'),
    ("or not isinstance(x_['titel'], str) or not x_['titel'].strip()", "or not isinstance(x_['titel'], str)", 'V22: umschalten_vorlagen titel nicht leer'),
    ("    if 'regel' not in zi:\n        return []", "    if 'regel' not in zi:\n        return ['%s: regel fehlt' % wo]", 'V22: ohne regel wie V21'),
    # ANLAGE_V23 (Paket 13 Strang A): die schreibenden Stellen -- Overlay (merge_app), NORMAL_AN, EINMAL (start_planen), QUELLEN (akku_bis_pct/netz_bis_ct), Einstellung
    ("    M = copy.deepcopy(basis)\n    if overlay is None:", "    M = basis\n    if overlay is None:", 'V23: ohne Overlay eine Kopie'),
    ("        if n in ids and ziel is None:\n            B.append('%s: die id gibt es schon", "        if False:\n            B.append('%s: die id gibt es schon", 'V23: Overlay-Ding mit id der Basis'),
    ("        if ziel is not None and geraet_erweiterbar(ziel, K):", "        if False:", 'V39: an jedes Ding gehaengt'),
    ("ziel if isinstance(m_, str) and m_ in (ziel.get('rollen') or {}).values() and not geraet_erweiterbar(ziel, K) else None", "ziel", 'V39: gleiche id genuegt'),
    ("    if d.get('stellweg') is not None:\n        return 'es traegt schon", "    if False:\n        return 'es traegt schon", 'V39: zwei Schaltwege an einem Ding'),
    ("    if 'geraet' in d and (not isinstance(d['geraet'], dict) or d['geraet'].get('stellweg') is not None):", "    if False:", 'V39: Schaltweg des Katalogs ersetzt'),
    ("        if d.get('platz') is not None:\n            B.append(", "        if False:\n            B.append(", 'V23: Overlay-Ding ohne Platz'),
    ("        if g.get('stellweg') is not None:\n            B.append(", "        if False:\n            B.append(", 'V23: Overlay-Geraet mit eigenem Stellweg'),
    ("        if a in (M.get('stellwege') or {}) and a not in [DING_VOR + x for x in an_ids]:", "        if False:", 'V23: Overlay-Stellweg nur, wo die Basis keinen hat'),
    ("        elif a not in [DING_VOR + x for x in neu_ids]:", "        elif False:", 'V23: Overlay-Stellweg nur fuer dinge_dazu'),
    ("        elif isinstance(zl[z], (dict, list)) or zl[z] not in (KZ[z].get('werte') or []):", "        elif isinstance(zl[z], (dict, list)):", 'V23: Overlay-Ziel nur Werte des Katalogs'),
    ("            elif not _im_bereich(E[i], KE[i]):\n                B.append('Overlay: Einstellung", "            elif False:\n                B.append('Overlay: Einstellung", 'V23: Overlay-Einstellung im Bereich'),
    ("        roh = overlay.encode('utf-8') if isinstance(overlay, str) else bytes(overlay)", "        roh = b''", 'V23: md5 der Overlay-Bytes'),
    ("    if not MERGE_APP:\n        return M, [", "    if False:\n        return M, [", 'V23: Schalter MERGE_APP'),
    ("            if sch.get('normal') != 'aus' and not (v2 and sch.get('normal') == 'an'):", "            if sch.get('normal') != 'aus' and not (sch.get('normal') == 'an'):", 'V23: normal an nur GERAET_V2'),
    ("    if not v2:\n        return ['%s: ziel %s nur mit fassung %s'", "    if False:\n        return ['%s: ziel %s nur mit fassung %s'", 'V23: Felder einmal nur GERAET_V2'),
    ("        if ka != 'schalter':\n            f.append('%s: ziel modus start_planen", "        if False:\n            f.append('%s: ziel modus start_planen", 'V23: start_planen braucht einen Schalter'),
    ("        elif sch.get('normal') != 'an':\n            f.append('%s: ziel modus start_planen", "        elif False:\n            f.append('%s: ziel modus start_planen", 'V23: start_planen normal an'),
    ("        if not vl and (not isinstance(le, dict) or le.get('messung') is None):", "        if False:", 'V23: start_planen braucht eine Messung'),
    ("                    if k_ == 'akku_bis_pct' and _zahl20(wr[t_][k_]) and wr[t_][k_] > 100:", "                    if False:", 'V23: akku_bis_pct hoechstens 100'),
    ("                if not v2:\n                    f.append('%s: woraus %s %s nur mit fassung %s'", "                if False:\n                    f.append('%s: woraus %s %s nur mit fassung %s'", 'V23: akku_bis_pct/netz_bis_ct nur GERAET_V2'),
    ("    v2 = GERAET_V2 and g['fassung'] == GERAET_FASSUNG_V2", "    v2 = g['fassung'] == GERAET_FASSUNG_V2", 'V23: Schalter GERAET_V2'),
    ("        if i == 0 and B != v['vorschlag']:", "        if False:", 'V23: der erste Modus = der Vorschlag'),
    ("            elif id(t_[k_]) not in gebaut:", "            elif False:", 'V23: setzt -- Pfad in einem anderen Pfad'),
    ("    if EINSTELLUNG:\n        S = standort().get('einstellungen')", "    if True:\n        S = standort().get('einstellungen')", 'V23: Schalter EINSTELLUNG'),
    ("            if w is not None and _im_bereich(w, e):\n                return w, 'rolle'", "            if w is not None:\n                return w, 'rolle'", 'V23: Rolle nur im Bereich'),
    ("        if _im_bereich(w, e):\n            return w, 'app'", "        if w is not None:\n            return w, 'app'", 'V23: Wert der App nur im Bereich'),
    ("    elif not _im_bereich(e.get('vorgabe'), e):", "    elif False:", 'V23: Vorgabe des Katalogs im Bereich'),
    ("    if sorted(str(k) for k in e if k not in _EIN_OPTIONAL) != list(_EIN_SCHLUESSEL):", "    if sorted(str(k) for k in e) != list(_EIN_SCHLUESSEL):", 'NUR_ROLLE_V1: nur_rolle erlaubt'),
    ("        if not isinstance(e['nur_rolle'], bool):\n            f.append", "        if False:\n            f.append", 'NUR_ROLLE_V1: nur_rolle nur bool'),
    ("        elif e['nur_rolle'] and e.get('rolle') is None:", "        elif False:", 'NUR_ROLLE_V1: nur_rolle nur mit Rolle'),
    ("    if name == OPTIMIERUNG_ZIEL and not OPTIMIERUNG:", "    if False:", 'V23: Schalter OPTIMIERUNG'),
    ("        if name == OPTIMIERUNG_ZIEL and OPTIMIERUNG_ZIEL not in (standort().get('ziele') or {}):", "        if name == OPTIMIERUNG_ZIEL:", 'V23: Katalog vor V37 nur ohne Eintrag'),
    ("+ (('wp',) if WP_HA else ())", "+ ()", 'WP_HA_V1: art wp erlaubt'),
    ("            if g['stellweg'] != WP_STELLWEG:", "            if False:", 'WP_HA_V1: art wp nur am Stellweg sg_ready'),
    ("    if ka == 'wp' and isinstance(zi, dict) and zi.get('art') != 'absicht':", "    if False:", 'WP_HA_V1: art wp nur mit ziel absicht'),
    ("                if a not in (None, 'zahl'):\n                    f.append('%s: plus nur an einer Zahl-Entity' % wz)", "                if False:\n                    f.append('%s: plus nur an einer Zahl-Entity' % wz)", 'WP_HA_V1: plus nur an Zahl'),
    ("            if n == 'leistung':   # WP_LEISTUNG_V1", "            if False:", 'WP_LEISTUNG_V1: Griff leistung'),
    ("    if len(L) != 1:\n        f.append('%s: genau eine Zahl gibt", "    if False:\n        f.append('%s: genau eine Zahl gibt", 'WP_LEISTUNG_V1: genau eine Zahl'),
    ("    if (z['einheit'] == '%') != (", "    if False != (", 'WP_LEISTUNG_V1: Prozent braucht die Nennleistung'),
    ("_AKKU_DOMAINS.get(e.split('.', 1)[0]) != 'zahl':\n        f.append('%s: entity %r -- aus number/input_number' % (wz, e))", "False:\n        f.append('%s: entity %r -- aus number/input_number' % (wz, e))", 'WP_LEISTUNG_V1: nur Zahl-Entity'),
    ("    elif any(isinstance(x, dict) and x.get('entity') == e for n, M in G.items() if n != 'leistung'", "    elif any(False for n, M in G.items() if n != 'leistung'", 'WP_LEISTUNG_V1: Entity nur in einem Griff'),
    ("            if isinstance(z, dict) and z.get('wert') == '$w':", "            if False:", 'WP_LEISTUNG_V1: $w nur in leistung'),
    ("        if not WP_HA or not _wp_art_da(name):", "        if not WP_HA:", 'WP_LEISTUNG_V1: nur wenn die App stellt'),
    ("    if not isinstance(G, dict) or 'anheben' not in G:", "    if not isinstance(G, dict):", 'WP_HA_V1: anheben Pflicht'),
    ("    if WP_HA and e.get('pflicht_ohne_art') == 'wp' and _wp_art_da(e.get('adapter')):", "    if False:", 'PFLICHT_OHNE_ART_V1: Pflicht entfaellt'),
    ("        if (standort().get('stellwege') or {}).get(name) != 'ha_profil':\n            return False\n        st = _geraete_stand()", "        st = _geraete_stand()", 'PFLICHT_OHNE_ART_V1: nur mit Steller ha_profil'),
    ("        return any(e.get('stellweg') == name and not st['fehler'].get(n) and (e.get('schalten') or {}).get('art') == 'wp' for n, e in st['eintraege'].items())", "        return any(e.get('stellweg') == name and (e.get('schalten') or {}).get('art') == 'wp' for n, e in st['eintraege'].items())", 'PFLICHT_OHNE_ART_V1: nur ein heiles Geraet'),
    ("        if 'pflicht_ohne_art' in e and (e.get('gruppe') != 'rolle' or e['pflicht_ohne_art'] != 'wp' or e.get('adapter') != WP_STELLWEG):", "        if False:", 'PFLICHT_OHNE_ART_V1: Katalog-Feld geprueft'),
    ("            if ns_ and _wp_ohne_sperren(a_):", "            if False:", 'WP_SPERREN_PFLICHT_V1: Ziel nie braucht sperren'),
    ("    alle = {i for i, L in N.items() if len(L) > 2 and all(L)}", "    alle = set()", 'FREMD_ZEHN_V1: alles Diagnose sagt nichts'),
    ("    alle = {i for i, L in N.items() if len(L) > 2 and all(L)}", "    alle = {i for i, L in N.items() if any(L)}", 'FREMD_ZEHN_V1: ein Diagnosewert neben echten'),
    ("    alle = {i for i, L in N.items() if len(L) > 2 and all(L)}", "    alle = {i for i, L in N.items() if all(L)}", 'FREMD_ZEHN_V1: zwei Werte sind zu wenig'),
    ("                if d == 'binary_sensor' and at.get('device_class') in _MELDER and 'device_class' not in kl and not (at['device_class'] == 'connectivity' and e.get('feld') == 'verbunden'):", "                if False:", 'FREMD_ZEHN_V1: Stoermelder'),
    ("            if za_ is not None and za_[0].get('einheit') and 'sonst_aus' in e:", "            if False:", 'FREMD_ZEHN_V1: Kompressor in der Werkstatt'),
    ("                if op_ and isinstance(at.get('options'), list) and at['options'] and not any(", "                if False and not any(", 'FREMD_ZEHN_V1: Auswahl mit anderem Sinn'),
    ("                if i:\n                    ab(c, 'steckt in der Summe')", "                if False:\n                    ab(c, 'steckt in der Summe')", 'FREMD_ZEHN_V1: Phasen neben der Summe'),
    (" if je_ or all(_PHASE.search(w) or _KANAL.search(w) for _c, _s, i, w in M if i) else [])", " if True else [])", 'FREMD_ZEHN_V1: zwei Wechselrichter, einer ohne Nummer'),
    ("            if c.get('vorbelegbar') and teile_ - {c.get('integration')} and c.get('integration') not in _HELFER and not {'von evcc', 'bekannte Quelle', GENAU} & set(c['gruende']):", "            if False:", 'FREMD_ZEHN_V1: Teil an anderer Integration'),
    ("                c['da'] = True   # da: es gibt den Teil, nur nicht, welcher Wert es ist", "                pass", 'FREMD_ZEHN_V1: gefunden, auch wenn offen'),
    ("        if len(L_) == 1 and not any(c.get('vorbelegbar') for c, _kp, _nw in R[k]):", "        if False:", 'FREMD_ZEHN_V1: laeuft aus der Stromaufnahme'),
    ("        if len(L_) == 1 and not any(c.get('vorbelegbar') for c, _kp, _nw in R[k]):", "        if L_ and not any(c.get('vorbelegbar') for c, _kp, _nw in R[k]):", 'FREMD_ZEHN_V1: Stromaufnahme an zwei Phasen'),
    ("(_beiwerk(K[k], FN.get(x[0]['entity'])),) if FREMD_NAMEN and fach is not None else ()", "()", 'FREMD_ZEHN_V1: der schlichte Name vorn'),
    ("            if any(_enthaelt(y, z) for y in w['gegen'] for z in alle) or ort in luft or x[0] in luft:\n                continue", "            if False:\n                continue", 'FREMD_ZEHN_V1: Brauchwasser und Trockner'),
    ("ort in warm and not str(ort).startswith('ohne:') and any(", "any(", 'FREMD_ZEHN_V1: Druckluft ohne Temperatur'),
    ("            if not isinstance(d, dict) or not set(d) & {'integration', 'geraet', 'wert'} or", "            if not isinstance(d, dict) or", 'FREMD_ZEHN_V1: erkannt ohne Merkmal'),
    ("x[0]['vorbelegbar'] = False; x[0]['da'] = x in gl or x[0].get('da', False)", "x[0]['vorbelegbar'] = x not in gl; x[0]['da'] = x in gl or x[0].get('da', False)", 'FREMD_ZEHN_V1: der Schwaechere rueckt nach'),
    (" and c.get('integration') not in _HELFER and not", "  and not", 'FREMD_ZEHN_V1: die selbst gebaute Summe'),
    ("    return _OHNE.sub('', _falte(text))", "    return _falte(text)", 'FREMD_ZEHN_V1: ohne Wallbox'),
    ("            if len(gl) > 1:   # auch am selben Geraet", "            if len({x[0]['entity'] if str(x[0].get('geraet')).startswith('ohne:') else x[0].get('geraet') for x in gl}) > 1:   # auch am selben Geraet", 'FREMD_ZEHN_V1: Gleichstand am selben Geraet'),
    ("            if len(gl) > 1:   # auch am selben Geraet", "            if False:   # auch am selben Geraet", 'FREMD_ZEHN_V1: Gleichstand'),
    ("            gl = _anlage_vorn(L, gl, geraete)", "            gl = gl", 'FREMD_ZEHN_V1: Anlage vor Wechselrichter'),
    ("[g for g in gd if all(d.get('ueber') == g for h, d in gd.items() if h != g)] or [g", "[g", 'FREMD_ZEHN_V1: Anlage am Geraetebaum'),
    (" or len({x[0].get('integration') for x in gl}) != 1 or gl[0][0].get('integration') in _ALLERLEI:", " or gl[0][0].get('integration') in _ALLERLEI:", 'FREMD_ZEHN_V1: Anlage einer anderen Integration'),
    ("    return oben[0] if len(oben) == 1 else None", "    return oben[0] if oben else None", 'FREMD_ZEHN_V1: zwei Anlagen'),
    ("                oben = _ganze_anlage({g: gd(g) for g in m}) or (", "                oben = (", 'FREMD_ZEHN_V1: Anlage neben ihrem Speicher'),
    (" or bool(name(g).strip()) and not _SERIE.search(name(g)) and all(_INDEX.match(y) for y in name(g).split()))", ')', 'ZWEI_WR_V1: S10 ist einer der Wechselrichter'),
    ('L = [g for g in sorted(G) if not any(w in name(g) for w in _ZENTRALE_W) and', 'L = [g for g in sorted(G) if', 'ZWEI_WR_V1: die Zentrale ist ein Wechselrichter'),
    (' and not (anlage(g) and not ziffer(g))', '', 'ZWEI_WR_V1: die Anlage ist ein Wechselrichter'),
    (' and not (kein(name(g)) and not sagt(name(g))) and not kein(modell(g)) and not teil(g)]', ' and not kein(modell(g)) and not teil(g)]', 'ZWEI_WR_V1: ein Modulfeld ist ein Wechselrichter'),
    (' and not kein(modell(g)) and not teil(g)]', ' and not teil(g)]', 'ZWEI_WR_V1: der Wechselrichter fuer den Akku ist einer'),
    (' and not teil(g)]', ']', 'ZWEI_WR_V1: der Eingang eines Wechselrichters ist einer'),
    ("pv = lambda w: 'metering' not in w and (", 'pv = lambda w: (', 'ZWEI_WR_V1: der Zaehler nennt "Yield"'),
    (' for x, y in ((g, h), (h, g))):   # "S10"', ' for x, y in ()):   # "S10"', 'ZWEI_WR_V1: die Anlage neben ihren Teilen'),
    (' and (not haengt or len(c) >= 0.5 * max(len(a), len(b)))', '', 'ZWEI_WR_V1: was daran haengt'),
    ('len(c) >= 0.6 * min(len(a), len(b))', 'True', 'ZWEI_WR_V1: verschiedene Werte'),
    ('(any(pv(w) for w in c) or beleg(g) and beleg(h))', 'True', 'ZWEI_WR_V1: gleichartig ohne PV'),
    ('                        Z = R if wr(g) == wr(h) and (', '                        Z = R if True or (', 'ZWEI_WR_V1: Meier ist sicher der zweite'),
    ('                        Z = R if wr(g) == wr(h) and (not', '                        Z = {} if wr(g) != wr(h) else R if (not', 'ZWEI_WR_V1: Meier ist sicher die Anlage'),
    ("(not anlage(g) and not anlage(h) or ziffer(g) and ziffer(h) and (modell(g).split()[0] == modell(h).split()[0] or all(_INDEX.match(y) for y in (name(g) + name(h)).split())))", 'True', 'ZWEI_WR_V1: PV-Anlage mit fremdem Modell'),
    ("modell(g).split()[0] == modell(h).split()[0] or all(_INDEX", 'all(_INDEX', 'ZWEI_WR_V1: PV-Anlage aus derselben Baureihe'),
    ('                if Z is None and not frei and all(', '                if False and all(', 'ZWEI_WR_V1: zwei Marken'),
    ('(hat[g] and hat[h] or sagt(name(g)) and sagt(name(h)) and not any(name(x).startswith(name(y)) for x, y in ((g, h), (h, g))))', 'hat[g] and hat[h]', 'ZWEI_WR_V1: zwei Marken, eine ohne PV im Namen'),
    (' and not any(name(x).startswith(name(y)) for x, y in ((g, h), (h, g)))', '', 'ZWEI_WR_V1: die Anzeige des Wechselrichters ist einer'),
    ('wr = lambda g: sagt(name(g)) or sagt(modell(g)) or not frei and', 'wr = lambda g: sagt(name(g)) or not frei and', 'ZWEI_WR_V1: das Modell sagt es im Wort'),
    (' or ziffer(g))\n', ')\n', 'ZWEI_WR_V1: das Modell zaehlt nicht'),
    ('for x in (_TYP, _SERIE))', 'for x in (_TYP,))', 'ZWEI_WR_V1: die Seriennummer zaehlt nicht'),
    ('beleg = lambda g: sagt(name(g)) or pv(name(g)) or not frei and (', 'beleg = lambda g: sagt(name(g)) or pv(name(g)) or (', 'ZWEI_WR_V1: jede Steckdose ist ein Wechselrichter'),
    ('or not frei and (_TYP.search(name(g)) is not None or', 'or not frei and (', 'ZWEI_WR_V1: der Typ im Namen zaehlt nicht'),
    ('(z[:len(z) - len(dn)] if dn and len(z) > len(dn) and z[-len(dn):] == dn else z)', 'z', 'ZWEI_WR_V1: der Name des Geraets steht hinten'),
    ('        T |= {g for g in G if L and _AKKU_WR.search(name(g) + modell(g))}\n', '', 'ZWEI_WR_V1: der Akku-Wechselrichter in der Liste'),
    ('if je_ or all(_PHASE', 'if all(_PHASE', 'ZWEI_WR_V1: der Ertrag und seine Eingaenge'),
    ("                if c.get('geraet') in GT:", '                if False:', 'ZWEI_WR_V1: der Zaehler am Wechselrichter'),
    ('        _zwei_akkus(R, K, FN, E, fach, GU, GS)\n', '', 'ZWEI_AKKU_V1: der eine ist der ganze Akku'),
    ('(b[1] in GU.get(a[1], ()) or not any(abs(', '(not any(abs(', 'ZWEI_AKKU_V1: mittags sind beide voll'),
    ("not any(abs(wert[x['entity']] - wert[y['entity']]) <= 2 for x in Q[a] for y in Q[b])", 'True', 'ZWEI_AKKU_V1: derselbe auf zwei Wegen sind zwei'),
    ("not any(abs(wert[x['entity']] - wert[y['entity']]) <= 2 for x", "not all(abs(wert[x['entity']] - wert[y['entity']]) <= 2 for x", 'ZWEI_AKKU_V1: die Reserve ist ein zweiter Akku'),
    ('for b in Q if a[0] != b[0] and', 'for b in Q if a != b and', 'ZWEI_AKKU_V1: die Cloud ist ein zweiter Akku'),
    ("             or _wr_marke(c.get('integration')) and 'Klasse", "             or 'Klasse", 'ZWEI_AKKU_V1: der Staubsauger ist ein zweiter Akku'),
    (" and 'Klasse battery' in c['gruende'] and not set(", ' and not set(', 'ZWEI_AKKU_V1: die Autarkie ist ein zweiter Akku'),
    ("not set(c.get('passt_nicht') or ()) - {_ALLEIN", "not set(c.get('passt_nicht') or [None]) - {_ALLEIN", 'ZWEI_AKKU_V1: Huawei nennt den Ladestand anders'),
    ("        A = [c for c, _kp, _nw in R[k] if c.get('integration') not in _HELFER and c['entity'] in wert", "        A = [c for c, _kp, _nw in R[k] if c['entity'] in wert", 'ZWEI_AKKU_V1: die Vorlage ist ein zweiter Akku'),
    ("c.get('integration') in _BALKON_I or wert[c['entity']] <= 0 and nie(c.get('geraet'))]", "wert[c['entity']] <= 0 and nie(c.get('geraet'))]", 'ZWEI_AKKU_V1: der Balkonspeicher ist ein zweiter Akku'),
    ("wert[c['entity']] <= 0 and nie(c.get('geraet'))]", "wert[c['entity']] <= 0]", 'ZWEI_AKKU_V1: ein leerer Akku ist keiner'),
    ("c.get('integration') in _BALKON_I or wert[c['entity']] <= 0 and nie(c.get('geraet'))]", "c.get('integration') in _BALKON_I]", 'ZWEI_AKKU_V1: 0 % ist ein zweiter Akku'),
    ('        for c in nichts + [c for r in R', '        for c in [] and [c for r in R', 'ZWEI_AKKU_V1: der Balkonspeicher ist der Hausakku'),
    ("c.get('geraet') in leer] if Q else ():", "c.get('geraet') in leer]:", 'ZWEI_AKKU_V1: auch der Balkonspeicher allein faellt weg'),
    (' and b[1] not in GS.get(a[1], ())\n', '\n', 'ZWEI_AKKU_V1: YAML und Cloud sind zwei'),
    ('(r == k or messen) else ():', 'r == k else ():', 'ZWEI_AKKU_V1: die Ladeleistung des einen'),
    ('(r == k or messen) else ():', 'True else ():', 'ZWEI_AKKU_V1: ein Ziel aus der Vorlage laedt mit'),
    ("not str(g).startswith('ohne:') or g in misst for", "not str(g).startswith('ohne:') for", 'ZWEI_AKKU_V1: der zweite an MQTT laedt nicht'),
    ('                if eigen_ and (ihr_ or', '                if False and (ihr_ or', 'HK_NAME_V1: der Vorlauf der Waermepumpe ist der des Heizkreises'),
    ("if eigen_ and (ihr_ or c.get('geraet') in WP_) and", 'if eigen_ and ihr_ and', 'HK_NAME_V1: nur ohne Geraet'),
    ("if eigen_ and (ihr_ or c.get('geraet') in WP_) and", "if eigen_ and c.get('geraet') in WP_ and", 'HK_NAME_V1: nur mit Geraet'),
    ('(() if ihr_ else _HK_ORT)', '_HK_ORT', 'HK_NAME_V1: ohne Geraet nennt der Name immer das Haus'),
    ('(() if ihr_ else _HK_ORT)', '()', 'HK_NAME_V1: das Haus im Namen des Wertes zaehlt nicht'),
    (' and not any(_enthaelt(w, y) for y in eigen_ for w in _HK_WORT + (() if ihr_ else _HK_ORT)):', ':', 'HK_NAME_V1: auch ihr Heizkreis'),
    (", 'mixer', 'heizkurve', 'heating curve', 'heat curve')", ", 'mixer')", 'HK_NAME_V1: ihre Heizkurve'),
    ('for x in yaml) else []', 'for x in yaml if False) else []', 'ZWEI_MARKEN_V1: YAML neben einem Geraet'),
    ('    zweiter = bool(seine and ihre) and', '    zweiter = False and', 'ZWEI_MARKEN_V1: dieselbe Marke per YAML ist immer derselbe'),
    ('    zweiter = bool(seine and ihre) and', '    zweiter =', 'ZWEI_MARKEN_V1: ohne Gesamtstand ist es ein zweiter'),
    ('abs(v - y) <= 0.1 * max(v, y) for v in seine', 'abs(v - y) <= 10 for v in seine', 'ZWEI_MARKEN_V1: der Zaehler dahinter ist ein zweiter'),
    ("_KEIN_TYP.sub(' ', t)", 't', 'ZWEI_MARKEN_V1: ein ESP32 ist ein Wechselrichter'), ('return bool(_WR_TYP.search(t) or _TYP', 'return bool(_WR_TYP.search(t) or None and _TYP', 'ZWEI_MARKEN_V1: ein seltener Typ ist kein Wechselrichter'),
    ("(marke != 'mqtt' or hat[g] and (sagt(name(g)) or any(_wr_typ(t) for t in (name(g), modell(g)))))", 'True', 'ZWEI_MARKEN_V1: jeder Zwischenstecker an MQTT ist ein Dach'),
    ('in _ZWILLING_KEINER + _YAML_NIE)]', 'in _YAML_NIE)]', 'ZWEI_MARKEN_V1: die Wallbox per YAML'),
    ('in _ZWILLING_KEINER + _YAML_NIE)]', 'in _ZWILLING_KEINER)]', 'ZWEI_MARKEN_V1: der Akku per YAML ist ein Dach'),
    ('zweiter or not any(w in x[6] for w in eig) for x in yaml)', 'True for x in yaml)', 'ZWEI_MARKEN_V1: Fronius per YAML ist ein zweites Dach'),
    ("' wp ', 'heizung', 'heizst',", "' wp ', 'heiz',", 'ZWEI_MARKEN_V1: das Heizhaus ist eine Heizung'),
    ('    for w, w2 in ((a, b) for a in ME for b in ME if a != b):', '    for w, w2 in ():', 'ZWEI_MARKEN_V1: der staerkere ist die ganze Anlage'),
    ('    marke = lambda i: _AKKU_MARKE.get(i) or _wr_marke(i)', '    marke = lambda i: _wr_marke(i)', 'ZWEI_AKKU_V1: der Zaehler von Kostal ist ein zweiter Akku'),
    ('{_ALLEIN, \'nennt "min"\', \'nennt "max"\'}', '{_ALLEIN}', 'ZWEI_AKKU_V1: Growatt MIN ist eine Untergrenze'),
    ('{_ALLEIN, \'nennt "min"\', \'nennt "max"\'}', '{\'nennt "min"\', \'nennt "max"\'}', 'ZWEI_AKKU_V1: der zweite ohne Nachbarn'),
    ("K[k].get('feld') != 'soc' or any('von evcc' in c['gruende'] for c, _kp, _nw in R[k] if c.get('vorbelegbar')):", "K[k].get('feld') != 'soc':", 'ZWEI_AKKU_V1: auch neben evcc'),
    ("if c.get('vorbelegbar') and not summe and 'von evcc'", "if c.get('vorbelegbar') and 'von evcc'", 'ZWEI_AKKU_V1: auch die eigene Summe'),
    ("if c.get('vorbelegbar') and not summe and 'von evcc'", "if c.get('vorbelegbar') and c.get('integration') not in _HELFER and 'von evcc'", 'ZWEI_AKKU_V1: die Vorlage von einem ist der ganze'),
    ('v >= 1000 and abs(v - y) <= max(t, u)', 'False', 'ZWEI_MARKEN_V1: derselbe Gesamtstand reicht nicht'),
    ('v >= 1000 and abs(v - y) <= max(t, u)', 'v >= 1000 and abs(v - y) <= 0.005 * v', 'ZWEI_MARKEN_V1: fast derselbe Gesamtstand ist derselbe Wechselrichter'),
    ('v >= 1000 and abs(v - y) <= max(t, u)', 'abs(v - y) <= max(t, u)', 'ZWEI_MARKEN_V1: morgens zaehlt jeder gleich viel'),
    ('len({v for v, _t in ME[w] if v > 1 and any(', 'len({v for v, _t in ME[w] if False and any(', 'ZWEI_MARKEN_V1: derselbe auf zwei Wegen'),
    ('if v > 1 and any(abs(v - y)', 'if any(abs(v - y)', 'ZWEI_MARKEN_V1: nach null Uhr zaehlen beide 0'),
    ("isinstance(x[5], (int, float)) and not any(y in x[6] for y in _NETZ_WERT + ('verbrauch', 'consum', 'load', 'last ', 'haus')) else None", 'isinstance(x[5], (int, float)) else None', 'ZWEI_MARKEN_V1: derselbe Netzzaehler, also derselbe Wechselrichter'),
    ("('Wh', 'kWh', 'MWh') and isinstance(x[5]", "('W', 'kWh') and isinstance(x[5]", 'ZWEI_MARKEN_V1: dieselbe Leistung, also derselbe'),
    ("str(i) == w or str(i).startswith(w + '_')", 'str(i).startswith(w)', 'ZWEI_MARKEN_V1: SmartThings ist SMA'),
    ("'abb_powerone', 'abb_fimer'", "'abb'", 'ZWEI_MARKEN_V1: ABB free@home ist ein Wechselrichter'),
    ("('goodwe', 'sems')", "('goodwe',), ('sems',)", 'ZWEI_MARKEN_V1: SEMS ist eine eigene Marke'),
    (" + ('verbrauch', 'consum', 'load', 'last ', 'haus')) else None", ') else None', 'ZWEI_MARKEN_V1: der Verbrauch im Haus sagt, dass es derselbe ist'),
    ("pv(x[6].replace('modul', ''))", 'pv(x[6])', 'ZWEI_MARKEN_V1: ein Modul der Lueftung ist ein PV-Modul'),
    (' and min(trifft(w, w2), trifft(w2, w)) <', ' and trifft(w, w2) <', 'ZWEI_MARKEN_V1: zwei fast gleiche Zahlen der einen treffen dieselbe'),
    ("0 <= jetzt - x[2] < lange), None)", "True), None)", 'SUCHE_MERKEN_V1: alte Zahlen gelten fuer immer'),
    ("    x = x or (ganz,", "    x = x and (x[0], gestalt, jetzt, x[3]) or (ganz,", 'SUCHE_MERKEN_V1: jeder Klick verlaengert die Frist'),
    ("    x = x or (ganz,", "    x = x and (ganz,) + x[1:] or (ganz,", 'SUCHE_MERKEN_V1: alte Zahlen gelten als gerechnet fuer die neuen'),
    ("[at.get(n) for n in _SUCHE_AT], lesen(", "[at.get(n) for n in _SUCHE_AT[1:]], lesen(", 'SUCHE_MERKEN_V1: ein neuer Name zaehlt nicht'),
    ("            return str(st)\n        try:\n            x = float(str(st))\n        except ValueError:", "            return None\n        try:\n            x = float(str(st))\n        except ValueError:", 'SUCHE_MERKEN_V1: ohne Wert faellt nicht auf'),
    ("return lage(x, u if isinstance(u, str) else None) if math.isfinite(x)", "return None if math.isfinite(x)", 'SUCHE_MERKEN_V1: der Bereich zaehlt nicht'),
    ('< min(2, max(1, min(', '< min(1, max(1, min(', 'ZWEI_MARKEN_V1: morgens derselbe Tag'),
    ("('ohmpilot', 'thor', 'plug',", "('thor',", 'ZWEI_MARKEN_V1: der Ohmpilot ist ein Wechselrichter'),
    (" for t in (name(g), modell(g)))))", " for t in (name(g),))))", 'ZWEI_MARKEN_V1: OpenDTU nennt den Typ nur im Modell'),
    ("'mqtt' if i in ('mqtt', 'esphome') else None", 'None', 'ZWEI_MARKEN_V1: SunGather an MQTT'),
    ("_NETZ_WERT + ('meter',)", '()', 'ZWEI_MARKEN_V1: der Netzzaehler ist ein Wechselrichter'),
    (" and not (kein(name(g)) and not sagt(name(g))) and not kein(modell(g)) and not teil(g)\n", ' and not teil(g)\n', 'ZWEI_MARKEN_V1: der Akkuwechselrichter hat ein Dach'),
    ('            halb_ = any(GU.get(g) or GL.get(g, set()) - da_ for g in da_)', '            halb_ = False', 'ZWEI_WR_V1: halbe Liste'),
    ('            halb_ = any(GU.get(g) or GL.get(g, set()) - da_ for g in da_)', '            halb_ = any(GL.get(g, set()) - da_ for g in da_)', 'ZWEI_WR_V1: die Anlage vielleicht in der Liste'),
    ('            if liste_ and not halb_ and da_ & set(GL):', '            if False:', 'ZWEI_WR_V1: ein Wert zaehlt doppelt'),
    ("                elif (g in GL or g in GU) and c.get('vorbelegbar')", "                elif False and c.get('vorbelegbar')", 'ZWEI_WR_V1: einer gilt als die ganze Anlage'),
    (" and not {y for w in (FN.get(c['entity']) or {}).get('eigen') or [] for y in w.split()} & set(_ANLAGE_W[:3]):", ':', 'ZWEI_WR_V1: der fuehrende nennt die Anlage'),
    ("not (e.get('platz') == 'pv' and c.get('geraet') not in da_w and GL", 'not (False and GL', 'ZWEI_WR_V1: einer in W, einer in kW'),
    ("and c.get('geraet') not in da_w and GL.get(c.get('geraet'), set()) & da_w)", "and c.get('geraet') not in da_w)", 'ZWEI_WR_V1: jeder andere in kW'),
    ("c.get('geraet') not in da_w and GL.get(c.get('geraet'), set()) & da_w", "GL.get(c.get('geraet'), set()) & (da_w | GL.get(c.get('geraet'), set()))", 'ZWEI_WR_V1: dieselbe Leistung in W und in kW'),
    ('                if gleich and all(h in gleich.get(g, ()) for g in m for h in m if h != g):', '                if False:', 'ZWEI_WR_V1: der erste ist die Anlage'),
    ('_PHASE.search(w) or _KANAL.search(w)', '_PHASE.search(w)', 'ZWEI_WR_V1: je Modulfeld und zusammen'),
    ('| si ?\\d', '', 'ZWEI_WR_V1: Akku-Typ SI'),
    ('| sunny (island|boy storage|tripower storage)', '', 'ZWEI_WR_V1: Akku-Typ Sunny Island'),
    ('| stps ?\\d', '', 'ZWEI_WR_V1: Akku-Typ STPS'),
    ('| gw\\w*( \\d+k)? (bt|bh|bp|sbp) ', '', 'ZWEI_WR_V1: Akku-Typ GoodWe BT'),
    ('| x[13] (ac|fit|retrofit) ', '', 'ZWEI_WR_V1: Akku-Typ SolaX AC'),
    ('| plenticore bi ', '', 'ZWEI_WR_V1: Akku-Typ Kostal BI'),
    ('| evc ?\\d', '', 'ZWEI_WR_V1: Akku-Typ SMA EVC'),
    (" or all(_INDEX.match(y) for y in (name(g) + name(h)).split())))", "))", 'ZWEI_WR_V1: zwei S10'),
    ("'switchbot', 'sonoff', 'tapo',", "'switchbot', 'tapo',", 'ZWEI_WR_V1: Sonoff ist ein Allerlei'),
    ("                    if dach_ if c['integration'] in _BALKON_I else balkon_:", "                    if False:", 'ZWEI_WR_V1: der Balkon gilt als ganze Anlage'),
    ("                    if dach_ if c['integration'] in _BALKON_I else balkon_:", "                    if dach_:", 'ZWEI_WR_V1: das Dach auch offen, wo der Balkon nichts nennt'),
    ("                    if dach_ if c['integration'] in _BALKON_I else balkon_:", "                    if balkon_ and dach_:", 'ZWEI_WR_V1: der Balkon allein in der Liste'),
    ("        dach_ = any(c['integration'] not in _BALKON_I and", "        dach_ = any(", 'ZWEI_WR_V1: der Balkon neben seinem eigenen Speicher ist kein Dach'),
    ("            if not any('von evcc' in c['gruende'] for c in mb_[k]):", "            if True:", 'ZWEI_WR_V1: evcc misst Dach und Balkon zusammen'),
    ("and c['integration'] not in _ALLERLEI] for k in PV_}", "] for k in PV_}", 'ZWEI_WR_V1: die selbst gebaute Summe und die Messsteckdose sind keine dritte Marke'),
    ("                    alle_ = pv_ if len(alle_) > 1 and len(pv_) == 1 else alle_\n", "", 'ZWEI_WR_V1: der Hybrid zaehlt seinen Tag zweimal'),
    ("x[13] (ac|fit|retrofit) ", "x[13] ac ", 'ZWEI_WR_V1: SolaX FIT und RetroFit haben keine Module'),
    ("gw\\w*( \\d+k)? (bt|bh|bp|sbp) ", "gw\\w* (bt|bh|sbp) ", 'ZWEI_WR_V1: GoodWe GW3600S-BP und GW9.9K-BT'),
    ("| spa ?\\d| ac[13] \\d+ \\d+ |", "|", 'ZWEI_WR_V1: Growatt SPA und FoxESS AC1'),
    ("            if eid in OH_X:", "            if False:", 'FREMD_ZEHN_V1: X ohne Y neben X'),
    ('        ZW, ZS = _zwillinge(E, fach, KU, geraete)', '        ZW, ZS = {}, {}', 'OHNE_GERAET_V1: der erste gilt als die ganze Anlage'),
    (" or not any(w in was(g, i) for w in _ZWILLING_KEINER))", ' or True)', 'OHNE_GERAET_V1: evcc und die Waermepumpe sind Wechselrichter'),
    ('        kopie, wider = gleich([', '        kopie, wider = [] and gleich([', 'OHNE_GERAET_V1: die Kopie ohne Herkunft'),
    (' else t[4] and not wider)', ' else t[4])', 'OHNE_GERAET_V1: jede Vorlage ist eine Kopie'),
    ("{'W': (0.25, 5), 'E'", "{'W': (0.005, 5), 'E'", 'OHNE_GERAET_V1: die Leistung der Vorlage schwankt'),
    (' > spiel[e][0] * max(', ' > 9 * max(', 'OHNE_GERAET_V1: die Vorlage mit anderen Zahlen'),
    ("'%': (0, 5)}", "'%': (0, 99)}", 'OHNE_GERAET_V1: ein anderer Ladestand ist kein Widerspruch'),
    ('wert[x[0]] = abs(x[5]) *', 'wert[x[0]] = x[5] *', 'OHNE_GERAET_V1: beim Einspeisen widerspricht sich alles'),
    ('e in spiel and y in spiel and', 'e in spiel and', 'OHNE_GERAET_V1: ein fehlender Wert ist 0'),
    ('|wa?e?rmepumpe|heat ?pump|wallbox|ladestation|', '|', 'OHNE_GERAET_V1: was die iDM Waermepumpe mitliest'),
    ('|min(?! \\d)|minim\\w*|limit\\w*|capacity', '|min|limit\\w*|capacity', 'OHNE_GERAET_V1: MIN 4200 ist eine Grenze'),
    ("(rated|nominal|", '(', 'OHNE_GERAET_V1: Nennleistung und Kapazitaet sind Messwerte'),
    (" or len({wert[e] for e, _y in Q if e in misst and wert[e] > 0}) > 1)", ' or any(e in misst and wert[e] > 0 for e, _y in Q))', 'OHNE_GERAET_V1: nachts fast derselbe Tag'),
    ("if K[k]['platz'] == 'hausakku' and any(", 'if any(', 'OHNE_GERAET_V1: der Wechselrichter im Pumpenhaus'),
    (", 'mppt', 'solarcharger', 'solar charger')) or", ')) or', 'OHNE_GERAET_V1: der Laderegler ist eine Wallbox'),
    (' or not gleich(U)]', ']', 'OHNE_GERAET_V1: ohne Herkunft ist es immer eine Kopie'),
    ('t[2] is not None or not gleich(U)', 'True', 'OHNE_GERAET_V1: die Kopie neben dem Geraet'),
    ("    zaehlt = lambda i: 1 if i in _HELFER and i != 'template' else 0", '    zaehlt = lambda i: 0', 'OHNE_GERAET_V1: der selbst gezaehlte Tag ist ein zweites Geraet'),
    ("    zaehlt = lambda i: 1 if i in _HELFER and i != 'template' else 0", '    zaehlt = lambda i: 1 if i in _HELFER else 0', 'OHNE_GERAET_V1: die Vorlage nur gezaehlt'),
    ("i != k and (None if None in (i, k) else 'template' in (i, k))", 'i != k and (None if None in (i, k) else False)', 'OHNE_GERAET_V1: die Kopie per Vorlage'),
    ('        for m in range(1, min(5, len(w))):', '        for m in range(1, min(4, len(w))):', 'OHNE_GERAET_V1: ein Zusatz aus vier Woertern'),
    ('            for j in range(len(w) - m + 1):', '            for j in (0, len(w) - m):', 'OHNE_GERAET_V1: die Nummer in der Mitte'),
    ('            for j in range(len(w) - m + 1):', '            for j in range(len(w) - m):', 'OHNE_GERAET_V1: die Nummer hinten'),
    ('                    if T_:\n', '                    if False:\n', 'OHNE_GERAET_V1: Summe und Teile in einer Liste'),
    ('        if any(t[3] for t in L) and _ZWILLING_NR.match(z) or len(', '        if len(', 'OHNE_GERAET_V1: die Nummer zaehlt nicht'),
    ('        if any(t[3] for t in L) and _ZWILLING_NR.match(z) or', '        if _ZWILLING_NR.match(z) or', 'OHNE_GERAET_V1: ein Helfer belegt den zweiten'),
    ('len({t[0] for t in L if t[3] and not (kopie if t[4] is None else t[4] and not wider)}) > 1 and not _ZWILLING_NIE', 'not _ZWILLING_NIE', 'OHNE_GERAET_V1: ein Teil des Ganzen'),
    (' and not wider)}) > 1 and not _ZWILLING_NIE.search(z)', ' and not wider)}) > 1', 'OHNE_GERAET_V1: eine andere Zeit ist ein zweites Geraet'),
    ('len({t[0] for t in L if t[3] and not (kopie if t[4] is None else t[4] and not wider)}) > 1 and not _ZWILLING_NIE.search(z)', 'False', 'OHNE_GERAET_V1: der zweite heisst anders'),
    ('        if frozenset(M) in ganz:', '        if False:', 'OHNE_GERAET_V1: die Summe aus Ost und West'),
    ('        if frozenset(M) in ganz:', '        if len(M) > 1:', 'OHNE_GERAET_V1: drei Dachflaechen sind immer die Summe'),
    ('and min(T) > 0 and v >=', 'and v >=', 'OHNE_GERAET_V1: West allein ergibt die Summe'),
    (' and not any(_ZWILLING_NR.match(z) for z in M):', ':', 'OHNE_GERAET_V1: 2 und 3 ergeben zufaellig den ersten'),
    ('    ganz = ja - nein\n', '    ganz = ja\n', 'OHNE_GERAET_V1: der Tagesertrag widerspricht'),
    ("        if da and u != '%':", '        if da:', 'OHNE_GERAET_V1: Ladestaende zusammengezaehlt'),
    (" and re.search('[a-z]1$', w[j - 1]):", ' and False:', 'OHNE_GERAET_V1: epv1+2 ist ein zweites Geraet'),
    (r"re.sub(r'\b([a-z]{4,})([1-9])\b', r'\1 \2', n)", 'n', 'OHNE_GERAET_V1: power2 ist kein zweites Geraet'),
    (r"_falte_name(re.sub(r'(?<=\d)[.,](?=\d)', '', n))", '_falte_name(n)', 'OHNE_GERAET_V1: Sunny Boy 3.0'),
    ('        ZP = {k: {x for x in t if ZW[x] - nie_[k]} for k, t in ZP.items()}\n', '', 'OHNE_GERAET_V1: das Auto ist ein Hausakku'),
    (' and y not in (\'nennt "min"\', \'nennt "max"\')', '', 'OHNE_GERAET_V1: Growatt MIN 4200 ist kein Geraet'),
    (' for y in ZW[x]} - alle_', ' for y in ()} - alle_', 'OHNE_GERAET_V1: der Zwilling des Zwillings'),
    ("wort_(x) - selbst_[p] if y", 'wort_(x) if y', 'OHNE_GERAET_V1: PV-Anlage neben PV-Anlage 2'),
    (" or c.get('geraet') in g_)", ')', 'OHNE_GERAET_V1: der Tagesertrag am Geraet'),
    ("        if any(w in namen[e] for e, _y in L for w in _PV_WERT + ('wechselrichter', 'inverter')):", '        if False:', 'OHNE_GERAET_V1: einer ohne, einer mit Geraet'),
    ("        if any(w in namen[e] for e, _y in L for w in _PV_WERT + ('wechselrichter', 'inverter')):", '        if True:', 'OHNE_GERAET_V1: das Telefon ist ein Hausakku'),
    ("_PV_WERT + ('wechselrichter', 'inverter')", '_PV_WERT', 'OHNE_GERAET_V1: der Name nennt nur den Wechselrichter'),
    ('                for y in {x} if ZS[x] <= set(da_) else', '                for y in', 'OHNE_GERAET_V1: mit der Summe fallen die Teile'),
    ('for x, c in da_.items() if g_ else ():', 'for x, c in ():', 'OHNE_GERAET_V1: der Tagesertrag des einen'),
    ('                g_ = {fach(x)[0] for x in zwei_[pl_]}', "                g_ = {fach(x)[0] for x in zwei_['pv'] | zwei_['hausakku']}", 'OHNE_GERAET_V1: zwei Wechselrichter, also zwei Akkus'),
    ("                ja_ = all(x in da_ and (da_[x].get('vorbelegbar') or not da_[x].get('passt_nicht')) for x in alle_)", '                ja_ = True', 'OHNE_GERAET_V1: ein Zwilling, der nicht passt, in der Liste'),
    (" or (FN[x]['eigen'][0], da_[x].get('geraet')) not in hat_)", ' or True)', 'OHNE_GERAET_V1: jeder in W und in kW zaehlt doppelt'),
    (" or (FN[x]['eigen'][0], da_[x].get('geraet')) not in hat_)", ')', 'OHNE_GERAET_V1: der zweite nur in kW'),
    ("not in c['gruende'] and not nennt_(x, pl_):\n                    c['vorbelegbar'] = False; c['da'] = True\n                    if", "not in c['gruende']:\n                    c['vorbelegbar'] = False; c['da'] = True\n                    if", 'OHNE_GERAET_V1: die selbst gebaute Summe'),
    ("x[2].get('unit_of_measurement')) in ganz for i", "None) in {(a, b, None) for a, b, _u in ganz} for i", 'FREMD_ZEHN_V1: X in anderer Einheit'),
    ("            if len(rest) < len(A_):", "            if False:", 'FREMD_ZEHN_V1: ohne Y hinter dem ganzen Wert'),
    ("            if len(rest) < len(A_):", "            if A_:", 'FREMD_ZEHN_V1: der Rest Y ist nicht das Ganze'),
    ("            elif rest and not liste:", "            elif rest:", 'FREMD_ZEHN_V1: ohne Y und Y zusammen'),
    ("            elif rest and not liste:", "            elif False:", 'FREMD_ZEHN_V1: ohne Y oder Y waehlt der Mensch'),
    ("                T_ = [c for (wo2, w2), M2 in S_.items() if wo2 == wo and", "                T_ = [c for (wo2, w2), M2 in S_.items() if False and", 'FREMD_ZEHN_V1: gesamt neben Heizen'),
    ("for (wo2, w2), M2 in S_.items() if wo2 == wo and", "for (wo2, w2), M2 in S_.items() if", 'FREMD_ZEHN_V1: gesamt am anderen Geraet'),
    ("                for c in T_ if len(T_) != 1 or any(s for _c, s, _i, _w in M) else ", "                for c in T_ if True else ", 'FREMD_ZEHN_V1: Leistung nur neben Heizen'),
    ("                for c in T_ if len(T_) != 1 or any(s for _c, s, _i, _w in M) else ", "                for c in T_ if len(T_) != 1 else ", 'FREMD_ZEHN_V1: gesamt nur neben Heizen'),
    (" if y.startswith('gesamt') and len(y) > 9 else (y,))]", " if False else (y,))]", 'FREMD_ZEHN_V1: Gesamtleistung in einem Wort'),
    ("            R[k].sort(key=lambda x: x[0].get('vorn'", "            sorted(R[k], key=lambda x: x[0].get('vorn'", 'FREMD_ZEHN_V1: Stromaufnahme vorn im Angebot'),
    ("(i__ is None or i__ in _SAMMEL) and str(fach(eid)[0])", "i__ is None and str(fach(eid)[0])", 'FREMD_ZEHN_V1: ohne Geraet an einer Sammel-Integration'),
    ("(i__ is None or i__ in _SAMMEL) and str(fach(eid)[0])", "i__ in _SAMMEL and str(fach(eid)[0])", 'FREMD_ZEHN_V1: ohne Eintrag in der Registry'),
    ("if gn_ and (fach is not None and (i__ is None", "if gn_ and ((i__ is None", 'FREMD_ZEHN_V1: ganz ohne Geraete-Auszug'),
    (" or any(_enthaelt(x, y) for w in gd_ for x in w for y in [name, kennung] + fn['geraet'])):", "):", 'FREMD_ZEHN_V1: nennt sich selbst so'),
    ("                if c['entity'] == L_[0]['entity'] and not c.get('passt_nicht'):", "                if c['entity'] == L_[0]['entity']:", 'FREMD_ZEHN_V1: Pool und Trockner'),
    ("[w for p_, w in PN.items() if isinstance(w, str) and any(_enthaelt(p_, y) for y in n)]", "[]", 'FREMD_ZEHN_V1: Vitocal'),
    ("                w = voll[len(dn):] if dn and voll[:len(dn)] == dn else voll", "                w = voll", 'FREMD_ZEHN_V1: Zahl im Namen des Geraets'),
    ("bool(set(voll) & set(_SUMME)) and c.get('integration') in _HELFER, ", "False, ", 'FREMD_ZEHN_V1: je Phase ein Geraet'),
    (" and not (at['device_class'] == 'connectivity' and e.get('feld') == 'verbunden'):", ":", 'FREMD_ZEHN_V1: Fahrzeug verbunden'),
    (" and not all(str(o).strip().isdigit() for o in at['options']):", ":", 'FREMD_ZEHN_V1: Auswahl in Zahlen'),
    ("UMDREHBAR = ('pv.w',)", "UMDREHBAR = ()", 'FREMD_ZEHN_V1: PV als Minus gar nicht zur Wahl'),
    ("            if minus_ or (zt_ is not None", "            if (zt_ is not None", 'FREMD_ZEHN_V1: PV als Minus vorgewaehlt'),
    ("'quelle' in form and 'umkehren' not in form:", "'quelle' in form:", 'FREMD_ZEHN_V1: das Nein zur Richtung geht verloren'),
    (" or ort in luft or x[0] in luft:", ":", 'FREMD_ZEHN_V1: Klimageraet'),
]


def mutanten(nur=None, teil=None):
    """nur: nur Mutanten, deren Name den Text traegt; teil (k, n): der k-te von n Teilen, damit mehrere Laeufe nebeneinander passen. ANLAGE_V21 (V23: dazu die Mutanten des Overlays, der Einstellungen und von GERAET_V2): je Mutant eine Kopie dieser Datei in einem Wegwerf-Ordner (basis/anlage.py), --selbsttest gegen den Katalog und Standort dieses
    Ordners (ANLAGE_DIR) muss rot sein. Letzte Zeile 'MUTANTEN ANLAGE_V21: n rot / m leben' (rc 0 nur ohne Lebende)."""
    import subprocess, tempfile, shutil
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = leben = 0
    for alt, neu, was in [('', '', None)] + [x for i, x in enumerate(MUTANTEN) if (nur is None or nur in x[2]) and (teil is None or i % teil[1] == teil[0] - 1)]:
        if was is not None and kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig (%d): %s' % (kopf.count(alt), was)); leben += 1; continue
        td = tempfile.mkdtemp(prefix='anlage_mut_')
        try:
            os.makedirs(os.path.join(td, 'basis'))
            open(os.path.join(td, 'basis', 'anlage.py'), 'w', encoding='ascii').write(src.replace(alt, neu, 1))
            for n_ in ('norm.py', 'hausbild.py'):   # MUTANT_NACHBAR_V1 (Paket 29; hausbild.py 23.12.2026): fehlt ein Nachbar, ist schon die Kopie ohne Mutant rot
                if os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), n_)):
                    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), n_), os.path.join(td, 'basis', n_))
            env = dict(os.environ, ANLAGE_DIR=ordner())
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'basis', 'anlage.py'), '--selbsttest'], capture_output=True, text=True, env=env, timeout=300)
            z = (r.stdout.strip().splitlines() or [''])[-1]
            if was is None:   # KONTROLLE_V1 (23.12.2026): die unveraenderte Kopie muss gruen sein, sonst zaehlt kein Mutant
                if r.returncode != 0:
                    print('  FEHL Kontrolle: die Kopie ohne Mutant ist rot (%s)' % z[:200])
                    print('MUTANTEN %s: 0 rot / 1 leben' % VERSION)
                    return 1
            elif r.returncode != 0 and ' 0 FEHL' not in z:
                rot += 1; print('  rot   %s' % was)
            else:
                leben += 1; print('  LEBT  %s (%s)' % (was, z[:120]))
        finally:
            shutil.rmtree(td, ignore_errors=True)
    print('MUTANTEN %s: %d rot / %d leben' % (VERSION, rot, leben))
    return 0 if leben == 0 else 1


if __name__ == '__main__':
    if sys.argv[1:] == ['--selbsttest']:
        sys.exit(selftest())
    if sys.argv[1:] == ['--mutanten']:   # ANLAGE_V21
        sys.exit(mutanten())
    if sys.argv[1:2] == ['--mutanten'] and len(sys.argv) == 4 and sys.argv[2] in ('--nur', '--teil'):
        sys.exit(mutanten(nur=sys.argv[3]) if sys.argv[2] == '--nur' else mutanten(teil=tuple(int(x) for x in sys.argv[3].split('/'))))
    if sys.argv[1:] == ['--pruefe']:
        p = pruefe_alles()
        kb = sorted(katalog().get('bausteine') or {})
        try:   # ANLAGE_V7
            nd = '%d Dinge' % len(dinge()) if _arten() else 'Katalog ohne arten'
        except ValueError:
            nd = 'dinge fehlerhaft'
        print('ANLAGE %s: %d Eintraege, %d zugeordnet, Bausteine %s . %s . %s' % (ordner(), len(katalog()['eintraege']), len(standort().get('zuordnung') or {}),
              ' '.join('%s %s' % (b, 'an' if hat(b) else 'aus') for b in kb) or '-', nd, 'OK' if not p else 'FEHL: ' + '; '.join(p)))
        sys.exit(0 if not p else 1)
    print('Aufruf: anlage.py --selbsttest | --mutanten | --pruefe'); sys.exit(2)
