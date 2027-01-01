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


VERSION = 'ANLAGE_V62'   # V62 (Paket 78, 01.01.2027): AKKU_ZUERST_V1, SMART_EIN_V1 (aus); aeltere Fassungen: ein/claude/geschichte/anlage.md
GERAET_OHNE_HA = True   # ANLAGE_V24 GERAET_OHNE_HA_V1: False = wie V23 (Kennung nur ueber ha_regel, 'zwei Steller' nur mit ha_regel) -- Rueckweg sed -i 's/^GERAET_OHNE_HA = True/GERAET_OHNE_HA = False/'
_GERAET_KENNUNG = re.compile(r'^geraet:[a-z0-9_]{1,48}\Z')   # GERAET_OHNE_HA_V1: ein Geraet in schutz.fremd_aus
DACH_NAME = True   # DACH_NAME_V1 (25.12.2026): Kennwerte dach<n>_name am Platz pv; der Motor sagt es unter kann, sonst fragt die Integration keinen Namen
WR_AKKU = True   # HYBRID_PV_V1 (26.12.2026): Kennwerte wr<k>_akku am Platz pv (steckt der Hausakku im Messwert des Wechselrichters?) und mehrere Messwerte je Wechselrichter; der Motor sagt es unter kann
KESSEL_WW = True   # LADEWEG_V2 (27.12.2026): Rolle heizkessel.ww_laedt; der Motor sagt es unter kann, sonst bietet die Integration den Messwert nicht an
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


_KATALOG = [None, None]   # KATALOG_EINMAL_V1: (Pruefsumme des Textes, das Gelesene)


def _katalog_lesen(p):
    """KATALOG_EINMAL_V1 (28.12.2026, Raspberry Pi: jeder Unterpunkt der Einrichtung dauerte Sekunden): derselbe Text wird nur einmal zerlegt. Die Einrichtung prueft jeden Entwurf
    in einem eigenen Ordner mit einer Kopie des Katalogs und leert dafuer jedes Mal alles Gelesene. Gelesen und verglichen wird die Datei weiter jedes Mal. Der Katalog wird nur gelesen,
    nie veraendert."""
    with open(p, 'rb') as f:
        roh = f.read()
    s = hashlib.md5(roh).digest()
    alt = tuple(_KATALOG)
    if alt[0] == s:
        return alt[1]
    x = json.loads(roh.decode('utf-8'))
    _KATALOG[:] = (s, x)
    return x


def _lade(name):
    p = os.path.join(ordner(), name)
    x = _C.get(p)   # ein anderer Faden darf _C jederzeit leeren (neu_laden)
    if x is None:
        try:
            if name == 'katalog.json':
                x = _katalog_lesen(p)
            else:
                with open(p, encoding='utf-8') as f:
                    x = json.load(f)
            if name == 'anlage.json': x = _rollen_aus_text(x)   # KUEHLT_TEXT_V1
            if name == 'anlage.json' and os.environ.get(OHNE_PLAETZE): x = ohne_plaetze(x, os.environ[OHNE_PLAETZE])   # WAERME_WEG_V1
            _C[p] = x
        except FileNotFoundError:
            raise FileNotFoundError('anlage: %s fehlt -- ohne Katalog und Zuordnung kennt der Rechner keine Entity' % p) from None
    return x


# WAERME_WEG_V1 (31.12.2026): fallen die Werte der Heizung aus, rechnet der Verteiler den Plan fuer alles andere noch einmal, als gaebe es ihre Plaetze hier nicht. Die Namen stehen nur in der
# Umgebung dieses einen Laufs, nie in einer Datei: jeder andere Leser des Standorts sieht die Heizung weiter.
OHNE_PLAETZE = 'ES_OHNE_PLAETZE'
_WEGGELASSEN = []   # die Dinge, ohne die dieser Lauf rechnet


def ohne_plaetze(s, plaetze):
    """WAERME_WEG_V1: der Standort s ohne die Dinge an diesen Plaetzen (Namen mit Komma) und ohne Erzeuger, die nur in einen weggelassenen Speicher heizen. s bleibt, wie es ist."""
    w = {p.strip() for p in str(plaetze).split(',') if p.strip()}
    if not isinstance(s, dict) or not isinstance(s.get('dinge'), list):
        return s
    weg = [d for d in s['dinge'] if isinstance(d, dict) and d.get('platz') in w]
    ids = {str(d.get('id')) for d in weg if d.get('art') == 'waermespeicher'}
    rest = []
    for d in s['dinge']:
        if any(d is x for x in weg):
            continue
        kw = d.get('kennwerte') if isinstance(d, dict) else None
        if isinstance(kw, dict) and isinstance(kw.get('speicher'), str) and d.get('art') != 'waermespeicher':
            alle = [x.strip() for x in kw['speicher'].split(',') if x.strip()]
            da = [x for x in alle if x not in ids]
            if alle and not da:
                weg.append(d)
                continue
            if len(da) < len(alle):
                d = dict(d, kennwerte=dict(kw, speicher=', '.join(da)))
        rest.append(d)
    _WEGGELASSEN[:] = weg
    return dict(s, dinge=rest)


def ohne_dinge():
    """WAERME_WEG_V1: die Dinge, die dieser Lauf weglaesst (sonst leer)"""
    _lade('anlage.json')
    return [dict(d) for d in _WEGGELASSEN]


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
                 'regler.wp_puffer_ziel_temp': ('waermepumpe', 'ziel_c'),
                 'regler.wp_puffer_start_kwh': ('puffer', 'start_kwh'), 'regler.wp_puffer_stopp_kwh': ('puffer', 'stopp_kwh')}   # PUFFER_RAHMEN_V1 (28.12.2026): der vermessene Rahmen des Puffers als Angabe des Hauses. REGLER_ANGABE_V1 (ANLAGE_V37): Regler des Referenzstandorts -> der Kennwert, der ihm vorgeht
PUFFER_RAHMEN = ('start_kwh', 'stopp_kwh')   # PUFFER_RAHMEN_V1
PUFFER_LITER_REF_KWH_K = 4.641   # PUFFER_LITER_V1: der Puffer des Referenzstandorts, kWh je K (3 Zonen x 1,547) -- alle festen Puffer-Zahlen gelten fuer ihn
PUFFER_KWH_JE_L_K = 1.163 / 1000.0


def regler_angabe(schluessel, sonst=None):
    """REGLER_ANGABE_V1 (ANLAGE_V37): -> die Angabe des Standorts (Kennwert am Ding, float), die dem Regler schluessel vorgeht, sonst den Wert sonst.
    EIN Vorrang fuer Verteiler, zeitreihe, byd_manager, zeitstrahl, wp_laeufe und modell. Wirft nie: ein kaputter Kennwert (pruefe() nennt ihn), ein
    Entwurf oder ein Katalog ohne die Liste -> sonst. Der Referenzstandort traegt keine Angabe: sein Regler gilt."""
    try:
        p_, n_ = REGLER_ANGABE[schluessel]
        w = kennwert(p_, n_)
        if n_ in PUFFER_RAHMEN and any(kennwert(p_, x_) is None for x_ in PUFFER_RAHMEN):   # PUFFER_RAHMEN_V1: nur zusammen, eine Haelfte allein gilt nicht
            return sonst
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
_SCHALTEN_SCHLUESSEL = ('art', 'kontakte', 'entity', 'bereich', 'schritt', 'normal', 'profil', 'bestaetige', 'stufen', 'ziel', 'status', 'griffe', 'bereiche', 'einheit', 'min_w', 'schritt_w', 'abstand_w', 'wiederholen_s', 'programm', 'wecken', 'aktion', 'smart_ein')   # LEISTUNG_V1: die letzten fuenf nur bei art leistung   # AKKU_HA_V1, WP_HA_V1: griffe/bereiche nur bei art akku und wp   # V28 FERNSTART_V1: status nur bei art fernstart   # V27 BETRIEBSART_V1: stufen/ziel nur bei art betriebsart
_DOMAINS_BETRIEBSART = ('select', 'input_select', 'water_heater')   # V27 BETRIEBSART_V1: eine Entity mit Betriebsarten (Option bzw. operation_mode)
BA_STUFEN_MAX = 6
AKKU_HA = True   # AKKU_HA_V1 (Hausakku ueber HA-Entities): schalten art akku (griffe je Faehigkeit) mit ziel art absicht am Stellweg hausakku. Rueckweg: sed -i 's/^AKKU_HA = True/AKKU_HA = False/' basis/anlage.py (dann ist art akku ein Befund)
AKKU_GRIFFE = ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen')   # AKKU_HA_V1: gleich basis/akku_ha.py GRIFFE
AKKU_GRIFF_W = ('entladen_grenze', 'laden_grenze', 'netzladen')   # AKKU_HA_V1: nur diese Griffe nehmen $w (die Leistung der Zeile)
_AKKU_DOMAINS = {'number': 'zahl', 'input_number': 'zahl', 'select': 'auswahl', 'input_select': 'auswahl', 'switch': 'schalter', 'input_boolean': 'schalter', 'button': 'knopf', 'input_button': 'knopf'}   # KNOPF_V1 (22.12.2026): ein Knopf uebernimmt die Zahlen desselben Griffs
_AKKU_SETZUNG = ('entity', 'wert', 'einheit', 'nenn_w', 'spannung_v', 'weich', 'erneuern_s', 'nachlesen_s', 'ablauf', 'minus')   # minus: negative Werte laden (GRIFF_MINUS_V1); weich: gibt nach, wenn ein zweiter Griff dieselbe Zahl begrenzt; erneuern_s: so oft neu senden; nachlesen_s: nach einem Druck mit Fehler so lange warten, dann im Geraet nachlesen (basis/akku_ha.py)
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
DRAUSSEN_C = (-10, 30)   # DRAUSSEN_V1: woraus.draussen_unter_c -- geheizt wird nur, wenn das Mittel der naechsten 24 h draussen darunter liegt; fehlt es, gilt die Regel wie bisher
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
SMART_EIN = False   # SMART_EIN_V1: fragt die Einrichtung, ob die App ein auf SmartStart eingestelltes und dann ausgegangenes Geraet einschalten darf? Scharf zusammen mit treiber_geraet.SMART_EIN; der Eintrag schalten.smart_ein gilt in jedem Fall (ohne den Treiber bewirkt er nichts)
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
            if z.get('minus') is not None and not (z['minus'] is True and w == '$w' and n == 'netzladen'):   # GRIFF_MINUS_V1
                f.append('%s: minus %r -- true, nur an $w von netzladen' % (wz, z['minus']))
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
        se_ = sch.get('smart_ein')   # SMART_EIN_V1
        if 'smart_ein' in sch and ka != 'fernstart':
            f.append('%s: schalten smart_ein nur mit art fernstart' % wo)
        elif se_ is not None and not (isinstance(se_, dict) and set(se_) == {'entity'} and _eid_ok(se_['entity']) and se_['entity'].split('.', 1)[0] == 'switch'):
            f.append('%s: schalten smart_ein -- {entity: switch.*} oder null' % wo)
        elif se_ is not None and (sch.get('programm') is not None or sch.get('aktion') is not None):
            f.append('%s: schalten smart_ein nur an einem Geraet, das allein sein Start-Knopf startet' % wo)
        elif se_ is not None and not any(isinstance(b, dict) and b.get('zustand') == 'off' for b in _d_(sch.get('status')).get('nur_wenn') or []):
            f.append('%s: schalten smart_ein ohne Tuer in status nur_wenn -- die App saehe nicht, ob jemand die Waesche herausnahm' % wo)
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
            f += [] if zi['budget_kwh_tag'] is None else _wert_fehler(zi['budget_kwh_tag'], wo + ': ziel budget_kwh_tag', vl, ab0=True)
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
            if ka not in ('akku', 'wp') and not (WAERME and (ka == 'thermostat' or ka == 'schalter' and _d_(g.get('waerme')).get('bauart') == 'speicher')) and not (WASSER and ka in ('schalter', 'betriebsart') and isinstance(g.get('wasser'), dict)) and not (ka == 'schalter' and g.get('vorlage') == 'heizstab_freigabe'):   # HEIZSTAB_FREIGABE_V1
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
        if wr.get('draussen_unter_c') is not None:   # DRAUSSEN_V1
            if not _zahl20(wr['draussen_unter_c']) or not DRAUSSEN_C[0] <= wr['draussen_unter_c'] <= DRAUSSEN_C[1]:
                f.append('%s: woraus draussen_unter_c %r -- eine Zahl von %g bis %g' % (wo, wr['draussen_unter_c'], DRAUSSEN_C[0], DRAUSSEN_C[1]))
            if ka != 'schalter' or g.get('wasser') is not None or _d_(zi).get('art') not in ('temperatur_halten', 'ueberschuss', 'absicht'):
                f.append('%s: woraus draussen_unter_c nur an einer Heizung am Schalter' % wo)
            elif zi['art'] == 'ueberschuss' and not _budget_wirkt(wr.get('budget')) and _ohne_ende(wr):   # kein Thermometer schaltet sie ab
                f.append('%s: woraus draussen_unter_c ohne Raumfuehler nur mit ueberschuss (bezug_zaehlt true) oder einer Tagesmenge (budget) -- sonst heizte sie im Winter rund um die Uhr' % wo)
        bu = wr['budget']
        if bu is not None:
            if not isinstance(bu, dict) or sorted(bu) != ['heute_kwh', 'max_kwh', 'max_kwh_vorladen']:
                f.append('%s: woraus budget -- {heute_kwh, max_kwh, max_kwh_vorladen}' % wo)
            else:
                for k in ('heute_kwh', 'max_kwh', 'max_kwh_vorladen'):
                    f += _wert_fehler(bu[k], '%s: woraus budget %s' % (wo, k), vl, null=k == 'heute_kwh', ab0=True)   # BUDGET_SELBST_V1: null = der Treiber zaehlt selbst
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
        if 'akku_zuerst' in su and not isinstance(su['akku_zuerst'], bool):   # AKKU_ZUERST_V1: fehlt es, gilt ja
            f.append('%s: schutz akku_zuerst %r -- true oder false' % (wo, su['akku_zuerst']))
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
    if (WAERME and vid in WAERME_VORLAGEN or WASSER and vid == 'elektroboiler' or vid == 'heizstab_freigabe') and _d_(v['vorschlag']).get('fassung') == GERAET_FASSUNG_V2 and not GERAET_V2:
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


def _budget_wirkt(b):
    """BUDGET_SELBST_V1: begrenzt woraus.budget wirklich? Nur, wenn der Treiber selbst zaehlt (heute_kwh null) oder ein Zaehler gewaehlt ist; der leere Platz der Vorlage zaehlt immer 0."""
    h = b.get('heute_kwh') if isinstance(b, dict) else 0
    return h is None or isinstance(h, dict) and bool(h.get('entity'))


def _ohne_ende(wr):
    """DRAUSSEN_V1: liefe ein Geraet ohne Thermometer und ohne Tagesmenge mit diesem woraus durch? Abschalten kann dann nur der Ueberschuss, und nur, wenn er den eigenen Bezug mitzaehlt."""
    no, ge = _d_(wr.get('noetig')), _d_(wr.get('gern'))
    ue = ge.get('ueberschuss')
    if no.get('immer') is True or ge.get('wenn') or any(x.get(k_) is not None for x in (no, ge) for k_ in WORAUS_V2):
        return True
    return ue.get('bezug_zaehlt') is not True if isinstance(ue, dict) else ge.get('absicht') is True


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
         {'wort': 'normal', 'zusatz': {}, 'text': 'an (alle Kontakte an)'} if art == 'schalter' and (_d_(e.get('waerme')).get('bauart') == 'speicher' or _d_(e.get('schalten')).get('normal') == 'an' and (isinstance(e.get('wasser'), dict) or e.get('vorlage') == 'heizstab_freigabe')) else \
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
ANTWORT_APP = r'(?:frage\.[a-z_]{1,40}|hb\.(?:boiler_wer|solar)|annahme\.[a-z0-9_]{1,40}\.[a-z0-9_]{1,40})'   # VERKNUEPFT_V1: dazu die beiden Fragen zum Weg der Waerme (hausbild.EINZELN)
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


KENNWERT_LEER = True   # KENNWERT_LEER_V1 (26.12.2026, Nutzer: "ich kann nicht das Feld leer bekommen"): null im Overlay = dieser Kennwert ist hier leer, auch wenn die Basis ihn nennt. False = Befund wie bisher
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


SPERRE_FOLGT = True   # SPERRE_FOLGT_V1 (31.12.2026). Rueckweg: sed -i 's/^SPERRE_FOLGT = True/SPERRE_FOLGT = False/' basis/anlage.py


FOLGT_NIE = (('schalten',), ('ziel', 'fuehler'), ('ziel', 'quelle'), ('ziel', 'ziel'))   # schalten gehoert zum bestandenen Schalt-Test; die Fuehler im Ziel hat der Mensch fuer dieses Geraet gewaehlt:
# steht dort auch der Raumfuehler des Hauses, darf das Bad nicht nach einem anderen Raum heizen, nur weil das Haus einen neuen bekam


def _folgt_stellen(g):
    """SPERRE_FOLGT_V1, rein: -> [(Behaelter, Schluessel)] jeder Stelle im Block geraet, an der ein sensor oder binary_sensor steht und einer Wahl folgen darf (FOLGT_NIE nie, ein Attribut nie)"""
    L = []
    def geh(x, weg):
        if weg in FOLGT_NIE:
            return
        for k, v in list(x.items()) if isinstance(x, dict) else list(enumerate(x)):
            if isinstance(v, (dict, list)):
                geh(v, weg + (k,))
            elif isinstance(v, str) and _FOLGT_NAME.match(v) and not (isinstance(x, dict) and x.get('attribut') is not None):
                L.append((x, k))
    if isinstance(g, dict):
        geh(g, ())
    return L


_FOLGT_NAME = re.compile(r'(?:binary_)?sensor\.[a-z0-9_]+\Z')


def sperren_folgen(S, *vorher):
    """SPERRE_FOLGT_V1: waehlt der Mensch fuer einen Messwert einen anderen Sensor, gilt der auch ueberall in den Bloecken der Geraete, wo der alte stand (Sperre, Freigabe, Regeln, Leistung) --
    sonst hinge ein Geraet an einem Sensor, den es nicht mehr gibt. S = der neue Standort (wird geaendert), vorher = die Staende davor, der aelteste zuerst. Eine Stelle folgt nur, wenn der
    Sensor am selben Geraet schon im Stand davor stand (was mit dem neuen Stand erst kam, ist gewollt) und klar ist, wohin: gehoerte er zu mehreren Messwerten, muessen alle denselben neuen haben.
    Rechnet die App den neuen um (norm), steht dort der umgerechnete Name wie in der Rolle: das Lesetor liefert ihn. -> [(id, alt, neu)]. Wirft nie."""
    def dinge(X): return [d for d in (X.get('dinge') if isinstance(X, dict) else None) or [] if isinstance(d, dict)]
    def rollen(X):
        R = {}
        for d in dinge(X):
            for f, v in (d['rollen'].items() if isinstance(d.get('rollen'), dict) else ()):
                for i, e in enumerate(v if isinstance(v, list) else [v]):
                    if isinstance(e, str):
                        R[(d.get('platz') or '#%s' % d.get('id'), f, i, len(v) if isinstance(v, list) else 1)] = e   # eine Liste folgt nur in gleicher Laenge
        return R
    if not SPERRE_FOLGT:
        return []
    neu, W, G = rollen(S), [], []
    for V in vorher:
        M = {}
        for k, e in rollen(V).items():
            M.setdefault(e, set()).add(neu.get(k))
        W.append(({d.get('id'): ({x[k] for x, k in _folgt_stellen(d.get('geraet'))}, {e for e in (d['rollen'].values() if isinstance(d.get('rollen'), dict) else ()) if isinstance(e, str)}) for d in dinge(V)},
                  {e: n for e, N in M.items() if len(N) == 1 for n in N if n and n != e and n.split('.')[0] == e.split('.')[0]}))
    for d in dinge(S):
        for x, k in _folgt_stellen(d.get('geraet')):
            n = next((m[x[k]] for da, m in W if x[k] in m and (x[k] in da.get(d.get('id'), ((), ()))[0] or k == 'messung' and x[k] in da.get(d.get('id'), ((), ()))[1])), None)   # messung: dieselbe wie die Rolle am selben Ding, auch wenn erst die App den Block dazugab
            if n:
                G.append((d.get('id'), x[k], n)); x[k] = n
    return G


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
        if ro:
            sperren_folgen(M, basis)   # SPERRE_FOLGT_V1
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
                if v is None and KENNWERT_LEER and e and n != 'speicher' and e.get('zeiten') is not True:   # KENNWERT_LEER_V1: ob er fehlen darf, sagt pruefe()
                    if isinstance(ziel_[0].get('kennwerte'), dict):
                        ziel_[0]['kennwerte'].pop(n, None)
                    continue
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
            B.append('Overlay: antworten -- {frage.<name>, annahme.<platz>.<kennwert> oder hb.boiler_wer, hb.solar: Text bis %d Zeichen}, nicht uebernommen' % ANTWORT_MAX)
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
        if not isinstance(t, dict) or t.get('sonst', 'aus') != 'aus' or sorted(set(t) - {'offen', 'sonst', 'ohne', 'ganz'}) != ['an', 'aus', 'bekannt'] or any(not isinstance(L_, list) or not L_ or any(not isinstance(x, str) or not x.strip() for x in L_) for L_ in [y for n_, y in t.items() if n_ != 'sonst']):
            f.append('%s: zustand_text %r statt {an, aus, bekannt (und offen, ohne, ganz): [Text, ...]}' % (k, t))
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
    klasse {device_class|state_class: Text}, woerter [Text, ...] mit Schreibweisen zwischen |, keine leere, innerhalb eines Eintrags keine doppelt."""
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
            for g in w:
                gesehen = set()   # je Gruppe: jede Gruppe muss treffen, ein Wort wie Gaszaehler erfuellt allein Kessel und Zaehler (KESSEL_V1)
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


def _ein_dach(L, namen, werte):
    """EIN_DACH_V1 (30.12.2026: "PV: Erzeugung heute" stand in sechs Testhaeusern auf dem Carport, 5 statt 58 kWh; an vier echten Marken mit zwei Wechselrichtern auf dem ersten), je Einzel-Rolle der
    PV als letzter Schritt vor dem Sortieren, aendert L: (a) "PV Ertrag heute gesamt" neben "PV Ost Ertrag heute" ist die Summe, ihre Teile werden nie vorgewaehlt -- ausser ein Teil zaehlt mehr als sie.
    (b) "PV Ost ..." neben "PV West ..." ohne Summe: keines ist die ganze Anlage, der Mensch waehlt alle, die Einrichtung zaehlt sie zusammen. Zwei Werte EINES Geraets (Eingang und Ausgang) sind keine zwei Daecher."""
    ganz = lambda w: {y for y in w if y in _SUMME or y in _ANLAGE_W[:3] or y.startswith('gesamt')}
    am = lambda c: None if str(c.get('geraet') or 'ohne:').startswith('ohne:') else c['geraet']
    zwei = lambda x, y: am(x) is None or am(x) != am(y)
    rolle = lambda c: {y for g in c['gruende'] for y in _falte((re.findall('nennt "(.*)"', g) or [''])[0]).split()}
    wahl = lambda: [(c, set(namen[c['entity']].split())) for c, _kp, _nw in L if c.get('vorbelegbar') and 'von evcc' not in c['gruende']]
    for a_, wa in wahl():
        kern = wa - ganz(wa)
        T_ = [b_ for b_, wb in wahl() if len(kern) > 1 and kern < wb and not ganz(wb) and zwei(a_, b_) and not all(_INDEX.match(y) for y in wb - kern) and not _ZWILLING_NIE.search(' '.join(sorted(wb - kern)))]
        if len(T_) < (1 if kern != wa else 2) or werte.get(a_['entity'], 0) * 1.02 + 0.2 < max(werte.get(b_['entity'], 0) for b_ in T_):   # neben nur einem zweiten Dach sagt es der Name nicht
            continue
        for b_ in T_:
            b_['vorbelegbar'] = False; b_.setdefault('passt_nicht', []).append('steckt in der Summe')
    W_ = [(c, w, rolle(c)) for c, w in wahl()]
    if any(ganz(w) for _c, w, _r in W_):
        return
    eines = {id(a_): a_ for a_, wa, ra in W_ for b_, wb, rb in W_ if a_ is not b_ and zwei(a_, b_) and ra == rb and 0 < len(wa - wb) < 4 and 0 < len(wb - wa) < 4 and len(wa & wb) > 1}
    for a_, wa, _ra in W_:   # (c) "Kostal Yield day" und "Kostal 2 Yield day" an zwei Geraeten: zwei Wechselrichter
        for b_, wb, _rb in W_:
            if wa < wb and am(a_) and am(b_) and am(a_) != am(b_) and _ZWILLING_NR.match(' '.join(sorted(wb - wa))):
                eines.update({id(a_): a_, id(b_): b_})
    for c in eines.values():
        c['vorbelegbar'] = False; c['da'] = True; c.setdefault('passt_nicht', []).append('nur eines von mehreren')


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
def kandidaten_merken(lange=0, melden=None):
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
    _MERKEN.melden = melden   # BEREIT_V1: melden(Anteil 0 bis 1), waehrend gesucht wird
    try:
        yield
    finally:
        _MERKEN.d = None
        _MERKEN.melden = None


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
    melden_ = getattr(_MERKEN, 'melden', None)
    for i_k, (k, e) in enumerate(sorted(K.items())):
        if melden_ is not None:
            melden_(i_k / len(K))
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
                pn_ += ['misst "%s"' % w[0].lstrip('*') for w in gr_ if not (w[0] == '=charge' and re.search('entlad|discharg', t_eig)) and any(_enthaelt(x, t_eig) or not erste_ and _enthaelt(x, t_ger) for x in w)]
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
            if any(w[0] == '=charge' and any(_enthaelt(x, t_eig) for x in w) for w in gr_) and re.search('entlad|discharg', t_eig):   # D2_RICHTUNG_V1: ein Wert fuer beide Richtungen passt, sagt aber nicht, ob Plus Laden oder Abgeben heisst: das waehlt der Mensch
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
    for k in R if FREMD_NAMEN else ():   # EIN_DACH_V1
        if 'nebenwert' in K[k] and not K[k].get('liste'):
            _ein_dach(R[k], {x[0]: x[6].strip() or x[7] for x in E}, {x[0]: x[5] * (1000 if x[2].get('unit_of_measurement') in ('kW', 'MWh') else 0.001 if x[2].get('unit_of_measurement') == 'Wh' else 1) for x in E if isinstance(x[5], (int, float))})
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
    if not getattr(_MERKEN, 'lange', 0) or getattr(_MERKEN, 'd', None) is None:
        return _platz_rechnen(PL, zustaende, geraete)
    s = _platz_inhalt(zustaende, geraete)   # PLATZ_MERKEN_V1
    alt = next((x for x in _PLATZ if x[0] == s), None) or (s, _platz_rechnen(PL, zustaende, geraete))
    _PLATZ[:] = ([alt] + [x for x in _PLATZ if x[0] != s])[:SUCHE_N]
    return dict(alt[1])


_PLATZ = []   # PLATZ_MERKEN_V1: [(Pruefsumme, Ergebnis)], das zuletzt gebrauchte zuerst


def _platz_inhalt(zustaende, geraete):
    """PLATZ_MERKEN_V1 (28.12.2026), rein: Pruefsumme ueber alles, was _platz_rechnen liest -- Namen, Einheiten und Klimageraete, keine Messwerte."""
    L = []
    for eid in sorted(x for x in zustaende if isinstance(x, str)):
        at = zustaende[eid].get('attributes') if isinstance(zustaende[eid], dict) else None
        at = at if isinstance(at, dict) else {}
        L.append((eid, at.get('friendly_name'), at.get('unit_of_measurement'), at.get('hvac_modes') if eid.startswith('climate.') else None))
    G = {k: v for k, v in geraete.items() if k != 'um'} if isinstance(geraete, dict) else geraete
    return hashlib.md5(json.dumps((L, G, katalog(), FREMD_NAMEN), sort_keys=True, default=repr).encode('utf-8', 'surrogatepass')).hexdigest()


def _platz_rechnen(PL, zustaende, geraete):
    """platz_erkannt ohne das Merken."""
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/anlage_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selftest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'anlage', name)


if __name__ == '__main__':
    if sys.argv[1:] == ['--selbsttest']:
        sys.exit(__getattr__('selftest')())
    if sys.argv[1:] == ['--mutanten']:   # ANLAGE_V21
        sys.exit(__getattr__('mutanten')())
    if sys.argv[1:2] == ['--mutanten'] and len(sys.argv) == 4 and sys.argv[2] in ('--nur', '--teil'):
        sys.exit(__getattr__('mutanten')(nur=sys.argv[3]) if sys.argv[2] == '--nur' else __getattr__('mutanten')(teil=tuple(int(x) for x in sys.argv[3].split('/'))))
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
