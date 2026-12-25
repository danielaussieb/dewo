# -*- coding: ascii -*-
"""motor.py -- MOTOR_V20 (19.12.2026, Paket 20a P1 Uebernehmen ohne Rechner; Schalter UEBERNAHME_APP unten, Rueckweg sed auf False -- dann wie V19):
  UEBERNAHME_APP_V1 POST /api/v1/uebernehmen {aktion zeigen|uebernehmen|verwerfen, entwurf?, von?} (LAN + Schluessel wie die anderen, Body bis 512 KiB):
                    nur in der App (anlage_basis.json da, sonst 409) und nur ohne Rechner (im Konfigurationsordner weder anlage.json noch rechner.json
                    noch .motor_schluessel, sonst 409 "der Standort gehoert dem Rechner"); kein Stellweg scharf (sonst 409). Die Regel ist die des
                    Rechners (basis/uebernahme.py, Gate uebernahme_gleich): am Pruefstandort beginnt ein leerer Standort, jeder Stellweg ohne bestandenen
                    Test (Berichte unter ~/einrichtung/stellweg_test) steht in nicht_scharf -- Uebernehmen stellt nie. pruefe() am Ergebnis (und mit dem
                    Overlay) muss leer sein, sonst 400 und nichts geschrieben. Schreiben unter motor.lock: Sicherung der alten Basis
                    (ANLAGE_DIR/sicherung_uebernahme, letzte 10) -> Marke ANLAGE_DIR/uebernommen.json -> Basis und anlage.json atomar. verwerfen: die
                    juengste Sicherung zurueck (die aktuelle vorher gesichert); war sie der Pruefstandort, faellt die Marke. Antwort: Arten und Anzahlen
                    der Unterschiede, nicht_scharf mit Grund, Befunde, basis_md5, handgriff "App neu starten". Am Pruefstandort oeffnet der Schluessel
                    nur diesen Pfad: jeder andere POST -> 409.
motor.py -- MOTOR_V19 (19.12.2026, Paket 19 P2 Protokoll-Export; Schalter PROTOKOLL unten, Rueckweg sed auf False -- dann wie V18):
  PROTOKOLL_EXPORT_V1 GET /api/v1/protokoll?tage=N|alles (N 1..400, Vorgabe 7) -- nur LAN UND mit dem Schluessel im Kopf X-Motor-Schluessel
                    (wie POST; falscher/fehlender Kopf 401); liegt am Motor kein Schluessel (Pruefstandort), auch ohne Kopf (Schalter
                    PROTOKOLL_OHNE_SCHLUESSEL; aus: 503); hoechstens ein Export zugleich (sonst 429). Antwort: ein tgz
                    (basis/protokoll.py export: UEBERSICHT, Luecken, Fassungen mit md5 von /app und dem Kettenheim, Protokoll-Tage der App,
                    Zustaende, Standort, Plaene, Lauf-Logs, Mitschnitte des Planers der juengsten Tage, INDEX, MD5SUMS, FEHLT), ohne Geheimnisse
                    (Schluessel des Motors, geheime Umgebung, Werte der Zugangsdateien im Konfigurationsordner werden geschwaerzt; ein Glied mit
                    Fund faellt heraus). Kopf X-Protokoll-Info (JSON, ascii) und X-App-Zeit (Uhrvergleich der Integration). Liest nur.
motor.py -- MOTOR_V18 (17.12.2026, Bau 3 Nacht, Befunde des Durchlaufs 16.12. 20:25 am Referenzstandort; Schalter unten, Rueckweg sed auf False -- dann wie V17):
  PLAN_ANMELDUNG_V1 auch ein wirksames POST /api/v1/anmeldung (an, oder ab mit liegendem Eintrag) legt <Motor-Ordner>/plan_auftrag.json ab
                    (PLAN_ANSTOSS_V1, Grund 'anmeldung <sw> an|ab') -- sonst hielt eine Anmeldung bis zum naechsten Viertel nichts aus (der Planer legt
                    den Start erst mit dem naechsten Plan). Ohne Wirkung (ab ohne Eintrag, abgelehnt) kein Auftrag. Schalter PLAN_ANMELDUNG.
  PROBE_KLARTEXT_V1 geraete.<sw>.probe traegt dazu klartext (basis/geraet_satz.py probe_klartext(kanal.probe): je Phase wartet/laeuft/endet/fertig/
                    abgelehnt ein Klartext, abgelehnt mit Grund) -- nur wenn der Kanal ein Feld probe traegt (ohne Probe Byte fuer Byte wie V17);
                    Modul ohne die Funktion oder ein Fehler -> null. Schalter PROBE_KLARTEXT.
motor.py -- MOTOR_V17 (16.12.2026, Bau 3; Entscheidung des Betreibers 16.12.: ein neues oder geaendertes Geraet wirkt sofort, nicht erst mit dem
naechsten Plan; Schalter unten, Rueckweg sed auf False -- dann wie V16):
  PLAN_ANSTOSS_V1   nach jedem erfolgreichen POST /api/v1/standort (Geraet uebernehmen, entfernen, Ziele, Einstellungen) und nach einem
                    wirksamen POST /api/v1/scharf an einem Geraet (an oder aus) legt der Motor <Motor-Ordner>/plan_auftrag.json ab
                    {fassung PLAN_AUFTRAG_V1, um, grund} (unter motor.lock, atomar 644). Leser: start.py PLAN_NACH_GERAET_V1 -- die App rechnet
                    daraufhin die ganze Kette sofort (ausserhalb der Fenster 7..9 des Viertels). Ohne Wirkung (abgelehnt, schon so) kein Auftrag.
                    Ein Fehler beim Ablegen wird vermerkt und aendert die Antwort nie. Auf dem Rechner liest die Datei niemand.
Vorher MOTOR_V16 (15.12.2026, Paket 13 / Bau 2b Strang B, Vertrag ein/claude/BAU2B_V1.md par. 0 E1/E2, par. 1, par. 3; je Marke ein
Schalter unten, Rueckweg sed auf False -- dann Pfad 404 bzw. Feld fehlt, wie V15):
  STANDORT_APP_V1   POST /api/v1/standort {aktion, ...} (Schluessel wie scharf): geraet_uebernehmen {geraet, id?, text?} (id aus dem Namen wie der
                    Assistent, nie eine der Basis; ein Geraet des Overlays nur ersetzen, wenn sein Stellweg nicht scharf ist, sonst 409; nur Geraete
                    mit eigenem Stellweg ding_<id>, Steller ha_profil), geraet_entfernen {id} (nur Overlay, nur nicht scharf; seine Anmeldung und die
                    Berichte seiner Stellweg-Tests unter ~/einrichtung/stellweg_test gehen mit -- die Berichte in die Sicherung, sonst verweigerte T4
                    den naechsten Start), ziele {ziele} und einstellungen {werte} (null = Wert weg). Ablauf unter motor.lock: Overlay
                    ANLAGE_DIR/anlage_app.json lesen (unlesbar -> 409, nie still ersetzt) -> aendern -> merge_app(Basis, Overlay) + pruefe() ->
                    ein NEUER Befund (weder die Basis allein noch der Stand vorher hat ihn) -> 400 mit Befund, nichts geschrieben -> Sicherung
                    des alten Overlays (ANLAGE_DIR/sicherung_app/, letzte 10) -> Overlay und anlage.json atomar. Basis = ANLAGE_DIR/anlage_basis.json
                    (legt nur die App ab 0.18.0 an; fehlt sie -- der Rechner -- 409: der Rechner kennt kein Overlay). pruefe() laeuft in einer
                    eigenen Instanz von basis/anlage.py (ordner() auf einen Wegwerf-Ordner) -- ANLAGE_DIR und die Instanz des Zustands bleiben
                    unberuehrt. GET /api/v1/standort -> {overlay, befunde, basis_md5, einstellungen: [{id, wert, quelle}], ziele}.
  STELLWEG_TEST_APP_V1  POST /api/v1/stellweg_test {stellweg}: nur in der App (Steller-Heim != HOME), Geraet mit Steller ha_profil, nicht scharf,
                    kein Not-Aus, kein Test laeuft, treiber/<stellweg> im Kettenheim kein Verweis -> werkzeug/stellweg_test_ha.py --stellweg X
                    --ausfuehren als eigener Prozess (Code im Paket), Bericht nach ~/einrichtung/stellweg_test (dort zaehlt test_bestanden; Namen
                    nach GERAETE_T4_V1), test.json im Kettenheim (--treiber-heim), Motor ueber 127.0.0.1 (ES_MOTOR_URL), Protokoll
                    ~/motor/lauf/stellweg_test_<sw>.log. Zustand geraete.<sw>.test {phase laeuft|bestanden|fehl|keiner, stand, grund}.
  ANMELDUNG_V1      POST /api/v1/anmeldung {stellweg, an, fertig_bis?} -> ~/motor/anmeldung.json {fassung ANMELDUNG_V1, stellwege: {<sw>: {seit,
                    fertig_bis, von}}}; nur Geraete mit ziel.modus start_planen. Der Motor loescht den Eintrag je Runde, sobald der Kanal
                    einmal.phase fertig meldet (und der Lauf zu dieser Anmeldung gehoert). Zustand geraete.<sw>.anmeldung.
  KLARTEXT_ZUSTAND_V1  geraete.<sw> dazu grund_klartext (basis/geraet_satz.py grund_klartext(grund, geraet), geladen wie satz; fehlt die Funktion
                    -> null), test, anmeldung, quelle (basis|app). Ohne Overlay, Anmeldung und Test ist der Zustand ohne diese vier Felder Byte fuer
                    Byte der von V15 (Gleich-Probe im Selbsttest; alle vier Schalter aus -> ganz wie V15).
Nachbesserung MOTOR_V16 nach der Zweitpruefung Paket 13 (15.12.2026; je Marke ein Schalter unten, Rueckweg sed auf False -- dann wie V16 vorher):
  ERSETZEN_TEST_V1  (M3) geraet_uebernehmen ueber eine id des Overlays (Ersetzen, "Werte aendern"): die Berichte der Stellweg-Tests des Stellwegs gehen
                    wie beim Entfernen in die Sicherung (ANLAGE_DIR/sicherung_app/tests) und die Test-Phase des Zustands faellt auf keiner -- immer,
                    auch bei gleichem schalten (ein Test haengt nur an Stellweg-Name + Steller; ohne das ginge Scharf nach einem Wechsel der Entity
                    ohne Test durch). TEST_BLEIBT_V1: ausser es aendern sich nur PLAN_FELDER (Name, Rang, woraus) -- dann schaltet er nichts anders, der
                    Bericht bleibt und die Antwort traegt test_gilt. Vor dem Schreiben: scheitert das Verschieben -> 500, nichts geschrieben. Ersetzen/Entfernen, waehrend der
                    Test dieses Stellwegs laeuft -> 409. (start.py TESTS_VERWORFEN_V1 holt einen verworfenen Bericht nicht aus dem Konfigurationsordner zurueck.)
  EINSTELLUNG_ROLLE_V1  (M2) GET /api/v1/standort: jeder Eintrag in einstellungen dazu entity (basis.anlage.einstellung_entity(id) oder null) und
                    nur_rolle (bool, Katalogfeld). POST aktion einstellungen: ein Wert (nicht null) fuer eine id mit zugeordneter Entity oder nur_rolle
                    -> 400 {ok false, befunde, befund, grund} 'wird in Home Assistant am Regler eingestellt', nichts geschrieben (sonst zwei Zahlen
                    fuer dieselbe Groesse); null (Wert weg) geht immer.
  ENTFERNEN_RUECKZUG_V1  (S1) Ersetzen und Entfernen -> 409, solange der Kanal des Geraets (treiber/<sw>/kanal.json im Steller-Heim) stellt_hier
                    nicht leer meldet (eigener Wert steht noch; erst nach dem Rueckzug) oder vorhanden, aber unlesbar ist. Kein Kanal: frei.
  STANDORT_LAGE_ZUSTAND_V1  (S3) GET /api/v1/zustand standort_lage {overlay: true, angewandt: bool, grund: Text|null} -- nur wenn ANLAGE_DIR/
                    anlage_app.json liegt (ohne Overlay fehlt das Feld, Zustand byte-gleich). angewandt = anlage.json traegt app_overlay.md5 = md5-8
                    der Overlay-Bytes (gemessen, nicht geglaubt); grund aus ANLAGE_DIR/standort_lage.json (start.py STANDORT_LAGE_V1) des
                    Mischens dieses Overlays, sonst ein eigener Satz.
  ANMELDUNG_ABLAUF_V1  (S4) je Runde loescht der Motor eine Anmeldung, wenn fertig_bis + 6 h vorbei ist (ohne fertig_bis: seit + 24 h + 6 h; seit
                    unlesbar: sofort), auch wenn das Geraet nie fertig meldet. Grund im Zustand geraete.<sw>.anmeldung_ende {um, grund} (nur nach
                    einem Ablauf, 24 h lang bzw. bis zur naechsten Anmeldung; nur im Speicher, dauerhaft im Log). Widerlegt: ein Lauf dauert
                    laenger als 6 h ueber fertig_bis hinaus.
Nachbesserung 2 MOTOR_V16 (15.12.2026, Paket 13; Schalter EINSTELLUNG_DA unten, Rueckweg sed auf False -- dann wie EINSTELLUNG_ROLLE_V1):
  EINSTELLUNG_DA_V1  eine Rolle zaehlt nur als Quelle, wenn ihre Entity in HA existiert (an einem fremden Standort ohne die Regler des Katalogs war
                    sonst keine Einstellung setzbar). GET /api/v1/standort: jeder Eintrag dazu entity_da (true: HA kennt die Entity; false: HA
                    antwortet, es gibt sie nicht; null: HA nicht erreichbar/unklar oder keine Entity zugeordnet). POST aktion einstellungen mit
                    einer Zahl: 400 bei nur_rolle oder bei zugeordneter Entity, die HA kennt oder deren Dasein unklar ist (lieber ablehnen); bei
                    entity_da false wird der App-Wert geschrieben. Gelesen ueber den HA-Weg des Selbsttests (staende.HaLeser, ~/.wp_env) als EIN
                    Sammel-GET /api/states je Anfrage (Frist HA_DA_FRIST_S), nur wenn eine Entity zu pruefen ist; im POST vor motor.lock.
                    Leere Liste von HA = unklar. Widerlegt: HA hat ein Regler-Entity, liefert es aber nicht im Sammel-GET (dann false statt true).
Vorher MOTOR_V15 (14.12.2026, Paket 11, Vertrag ein/claude/PROBE_V1.md par. 2; Rueckweg: Schalter PROBE unten auf False -- dann
Endpunkt 404 und die Felder fehlen, wie V14): PROBE_V1 -- der Geraete-Selbsttest mit Rueckweg. POST /api/v1/probe (Schluessel wie POST /api/v1/scharf,
dieselbe Pruefung, derselbe Kopf; POST_PFADE bleibt bei drei, der vierte Pfad haengt am Schalter): Koerper {stellweg, dauer_min, stufe?, delta?,
trotz_sperre?, von?} legt einen befristeten Auftrag in ~/motor/probe.json (PROBE_V1 {fassung, stellwege: {<sw>: {art, stufe, delta, trotz_sperre, seit,
bis, von}}}; eine zweite Probe ersetzt die erste) bzw. {stellweg, ende: true} loescht ihn (fehlt er: 200 mit Hinweis). Geprueft: ein Geraet der
Geraete-Tabelle mit Steller ha_profil (sonst 400), Art aus dem Geraet (schalter ohne Profil, zahl, wp = Profil + ziel.art speicher + bekannte Regel),
scharf.json traegt scharf true (sonst 409), kein Not-Aus ausser WP (WP_NOT_AUS_V1; sonst 409), dauer_min 1..60, stufe 1..Kontakte (nur schalter),
|delta| 1..50 (nur zahl, Vorgabe 10), trotz_sperre Bool (sonst 400). Atomar unter motor.lock, eine SCHUTZ-Zeile. GET /api/v1/zustand: geraete.<sw> dazu
formel ({start, stop, freigabe} je Bool oder null aus dem Kanal wie motor/waechter.py formel_bool; null ohne Formel), probe ({auftrag: Eintrag aus
probe.json oder null, kanal: kanal.probe oder null}), satz (basis/geraet_satz.py satz(geraet) ueber das Geraet des Standorts; Modul fehlt oder wirft
-> null; geladen wie basis/geraete_tabelle.py).
Vorher MOTOR_V14 (13.12.2026, Bau 1b Strang G, Vertrag ein/claude/WP_GERAET.md par. 4; Rueckweg: Schalter GERAETE_FOLGE unten auf False --
dann der Eintrag wie V13): GERAETE_FOLGE_V1 -- jeder Eintrag geraete.<stellweg> traegt dazu profil (Name des Profils aus dem Geraet,
schalten.profil; null ohne Profil), folge ({art, schritt} aus dem Feld folge des Kanals; null ohne laufende Folge oder ohne Kanal) und meldung
({text, um} aus dem Feld meldung des Kanals -- der Text der letzten Meldung des Treibers statt persistent_notification, um = ihre Zeit wie im Kanal
(Feld um, sonst zeit); null ohne). Der Waechter (WAECHTER_V7) zeigt sie und macht aus einer neuen Meldung einen Befund. Ohne Geraete wie V12.
PROFIL_SCHUTZ_FELDER_V1 (fuer den Schutz ohne App der Integration 1.10.0, WP_GERAET par. 6): dazu ha_regel (die Automationen des Geraets, Liste) und
platzhalter ({Platzhalter: entity} -- jeder $kontakt[:id] und $rolle:<schluessel> des Katalog-Profils, aufgeloest wie basis.anlage.profil; {} ohne
Profil; null, wenn einer nicht aufloesbar ist): die Integration loest damit halten.aus aus ihrem eigenen Katalog auf (sie kennt den Standort nicht).
Vorher MOTOR_V13 (12./13.12.2026, App 0.15.0, Bau 1 Geraetekern Strang D1, GERAETE_ZUSTAND_V1; Vertrag ein/claude/GERAET_V1.md par. 4-6):
die Geraete des Standorts (anlage.json dinge[].geraet, gelesen ueber basis/geraete_tabelle.py) im Zustand und im Schreibweg.
  - GET /api/v1/zustand traegt -- NUR wenn der Standort Geraete mit Steller ha_profil hat (sonst byte-gleich V12) -- das Feld geraete {<stellweg>: {id, name, status,
    wort, grund, stufe, steller, scharf, stellt_hier, zeuge, stand, alter_s}} aus dem Kanal ~/treiber/<stellweg>/kanal.json im Steller-Heim
    (MOTOR_STELLER_HOME; der Treiber basis/treiber_geraet.py schreibt ihn). wort = Wort des Kanals (laeuft . wartet auf Sonne . gesperrt . aus .
    Fehler), sonst aus der Stufe; Kanal fehlt, kaputt, aelter als 300 s oder Status FEHLER -> Fehler. stellt_hier aus dem Kanal: dessen
    stellt_hier ({entity: wert} unserer Nicht-Normal-Werte, TREIBER_GERAET_V1), sonst {} (wie STELLER_AUSSEN_V1: nie ein Wert, den die App nicht
    gestellt hat). RUECKZUG_V1 (Zweitpruefung M1): auch OHNE Treiber-Marker -- faellt der Marker weg (Test abgelaufen, nicht_scharf ...), stehen
    eigene Werte bis zum Rueckzug des Treibers noch; der Integrations-Schutz muss sie sehen. STELLT_HIER_ALT_V1 (Zweitpruefung N2): stellt_hier und
    basis aus dem LETZTEN Kanal unabhaengig von seinem Alter (mit alter_s) -- laeuft der Treiber nicht, waehrend der Motor lebt, stellt die
    Integration ab alter_s > 600 s zurueck; leer nur, wenn der Kanal es leer sagt, fehlt oder das Geraet vom Standort gesperrt ist.
  - POST /api/v1/scharf nimmt die Stellwege der Geraete mit Steller ha_profil (ding_<id>, ein Katalog-Stellweg wie heizkurve) an -- an nur mit
    bestandenem Stellweg-Test des heutigen Stellers (an_pruefen wie jeder Stellweg mit Test; Test = werkzeug/stellweg_test_ha.py). GERAETE_SCHARF_V1:
    fuer Geraete gilt "an" nur mit Eintrag {"scharf": true} in ~/motor/scharf.json (Akt des Betreibers, GERAET_V1 par. 6) -- ohne Eintrag ist ein Geraet
    aus (nie still an); an schreibt den Eintrag, aus schreibt false; die Absturz-Regel schaltet nur Geraete mit Eintrag true aus.
  - schutz.stellwege zeigt die Geraete-Stellwege wie die anderen (marker = Treiber-Marker, keine eigene Freigabe: stellt_hier = marker).
Schalter GERAETE_ZUSTAND unten (Rueckweg: False -> wie V12). Ohne Geraete am Standort: Zustand, Schutz und Schreibweg wie V12.
Vorher MOTOR_V12 (11.12.2026, Buendel e5912b, EVCC_STAND_V1; Anlass: BAUPLAN par. 4 Nr. 5 / Paket 5 Q2): der Selbsttest der Geraete
prueft jetzt auch Akku-Stellwege mit Steller evcc (motor/staende.py STAENDE_V3): GET /api/state der evcc (Adresse EVCC_URL aus der Umgebung,
sonst ~/.wp_env; URL-Regel, Anfrage, Modusliste und ABBILD aus basis/treiber_evcc.py), Fassung gegen die feste Liste gepruefter Staende und
den gelernten Stand, Felder und Modi. Unbekannte Fassung ohne gelernten Stand, Feld fehlt, Modus fehlt -> UNBEKANNT -> der Stellweg geht aus
(bestehende Mechanik; wieder an nur mit juengerem Stellweg-Test, dann gilt der gemessene Stand). evcc nicht erreichbar, keine Adresse, evcc
startet -> NICHT PRUEFBAR (nie aus, dreimal WARNUNG). Andere Steller unveraendert. Dazu GERAETE_APP_V1 (fuer den Motor der App, APP_START_V15):
motor.json "selbsttest_nur_gelernte" true -> ein Stellweg ohne gelernten Stand, ein d2 ohne ecoflow_ost_manager.py und ein Gen24-Stellweg ohne
Feldnamen-Datei sind NICHT EINGERICHTET (still: an diesem Standort nicht gelesen), nie NICHT PRUEFBAR; die Woerter des Managers liest der Motor im
Steller-Heim (MOTOR_STELLER_HOME; auf dem Rechner = HOME, also wie V11; dort nie einem Verweis folgend). Ohne den Schluessel wie V11.
Rueckweg: ein --zurueck e5912b (Motor neu).
Vorher MOTOR_V11 (09.12.2026, Buendel e5512b, PLAN_STELLER_HEIM_V1; Anlass: SCHNITT_48 Abschnitt 4, Paket 2 -- Kette und Kern ziehen in
die App): GET /api/v1/plan und GET /api/v1/lernen lesen ihre Dateien (~/zeitstrahl/plan_anzeige.json, ~/modell/parameter.json, ~/lernen/status.txt)
im Steller-Heim motor.steller_home (Umgebung MOTOR_STELLER_HOME, sonst HOME) statt im HOME des Motors. Auf dem Rechner ist das dasselbe Heim
(ohne die Umgebung steller_home == HOME, Antworten Byte fuer Byte wie V10); in der App ist es das Kettenheim (Plan und Lernzustand, die die App
selbst rechnet). Kein neuer Pfad, kein schreibender Pfad. Rueckweg: ein --zurueck e5512b (Motor neu).
Vorher MOTOR_V10 (07.12.2026, Buendel e4412a, MARKER_V1; Anlass: RESTPLAN P3 A2 "Delta 2 zieht in die App", Auskunft (d)): ein lesender
Pfad GET /api/v1/marker meldet je Stellweg (hausakku, ladeziel, d2) frisch, ob der Treiber-Marker <SH>/treiber/<s>/SCHARF_OK, die Freigabe des
Managers (FREIGABE) und ein gueltiger Stellweg-Test <SH>/treiber/<s>/test.json liegen (mit Zeitstempel) -- <SH> = Steller-Heim = Umgebung
MOTOR_STELLER_HOME, sonst HOME. Die App stellt einen Stellweg nur, wenn der Motor des Rechners hier hindernis false sagt (alles andere wie "da").
Dazu zustand.schutz.stellwege[n].stellt_hier = Marker und Freigabe (Integration: nur der Motor des Stellers stellt aussen). Kein schreibender Pfad.
Vorher MOTOR_V9 (03.12.2026, Buendel e3512e, STUETZE_V1; Anlass: Bauplan S9 Teil 1b "Planer in der App im Schatten"): ein lesender
Stuetzen-Weg. GET /api/v1/stuetze listet, GET /api/v1/stuetze/datei?pfad=... liefert die Dateien, die die Standort-Datei ~/motor/stuetze.json
nennt (STUETZE_V1; nur werkzeug/stuetze_bilden.py schreibt sie, nie im Repository) -- fuer die App des Nutzers, die den Plan im Schatten
mitrechnet. Ohne die Datei 404 (an jedem anderen Standort und in der App ist der Weg aus); kaputt/fremd -> 503 mit Grund (Zustand stuetze).
Fail closed: nur regulaere Dateien unter HOME nach realpath, keine Punkt-Datei/-Ordner, kein Geheim-Name, kein Marker eines Stellwegs, kein
Geheim-Inhalt (nicht gelistet, Zaehler verweigert), Grenzen 5 MB je Datei, 40 MB Summe, 400 Dateien (darueber 503, nie still gekuerzt).
Es bleibt bei genau drei schreibenden Pfaden. Schnittstelle Abschnitt 11. Rueckweg: ein --zurueck e3512e (Motor neu; eine liegende
~/motor/stuetze.json liest MOTOR_V8 nicht).
Davor MOTOR_V8 (03.12.2026, Buendel e3412c, WP_ANHALTEN_V1; Nutzer 03.12. ~10:35 "so wie vorgeschlagen"): die Waermepumpe anhalten. Die zwei
bestehenden POST-Pfade /api/v1/not_aus und /api/v1/not_aus_aufheben nehmen ein Feld "bereich": "akku" | "wp" (ohne Feld = akku wie MOTOR_V7; kein
vierter Pfad, /api/v1/scharf nur akku). bereich wp legt ~/motor/wp_anhalten.json an (WP_ANHALTEN_V1 {fassung, seit, von, rolle}; rolle Admin|Nutzer
Pflicht) bzw. entfernt sie; eine EIGENE Datei neben not_aus.json (die Akku-Leser kennen nur NOT_AUS_V1). Lesen wie basis.treiber.wp_anhalten_lesen:
fehlt = die WP folgt dem Plan, kaputt = angehalten (fail-safe). Zustand schutz.wp_angehalten (null | {seit, von, rolle, grund, kaputt}). Wirkung:
der Verteiler V134 plant die WP aus (Freigabe aus); Akkus und Heizkurve unberuehrt. Kein Eingriff nach einem Absturz (die Datei bleibt, wie sie
ist). SCHUTZ-Zeile in ereignisse.log: "not_aus wp an|aus (von X[, Rolle])". Schnittstelle Abschnitt 7.
Davor MOTOR_V7 (01.12.2026, Nacht-Auftrag 6, Buendel e3312e, GEN24_FELDER_V1): der Selbsttest prueft am Hausakku/Ladeziel (adapter
hausakku) die Feldnamen-Menge (nie Werte) der zwei Gen24-Schreib-Schnittstellen /api/config/batteries und /api/config/timeofuse -- gelesen aus
~/motor/lauf/gen24_felder.json (gen24_config_poll.py V3 schreibt sie taeglich 06:20 in seiner Sitzung unter ~/gen24.lock; der Motor fragt den Gen24
dafuer nie). Datei fehlt/unlesbar/aelter als 26 h/ein Teil nicht gelesen: NICHT PRUEFBAR; ein Name dazu oder weg: UNBEKANNT (Grund nennt die
Namen). Das Firmware-Feld aus motor.json gen24_version bleibt zusaetzlich, nur mit Eintrag (ohne Eintrag kein NICHT EINGERICHTET mehr, die
Felder gelten). schutz.selbsttest zeigt eine Namensliste als "<n> Felder". motor/staende.py STAENDE_V2. Schnittstelle Abschnitt 8.
Davor:
MOTOR_V6 (01.12.2026, Bauplan S8 Teil 1, Buendel e3312d, WAECHTER_KANAL_V1): GET /api/v1/waechter liefert
~/motor/lauf/waechter.json aus (motor/waechter.py WAECHTER_V1: die Befund-Regeln des YAML-Waechters, lesend, parallel zum YAML, eigener
Takt der Takt-Liste) mit alter_s; fehlt, kaputt, fremd oder aelter als 15 min -> 200 mit ok false und Grund. Nur ein GET mehr, die
drei Schreibpfade unveraendert. Schnittstelle Abschnitt 10.
Vorher MOTOR_V5 (01.12.2026, S4B2, Buendel e3212c, SELBSTTEST_GERAETE_V1 und LERNZUSTAND_V1). SELBSTTEST_GERAETE_V1: 5 min
nach dem Start und taeglich 03:17 prueft der Motor (eigener Faden) je Akku-Stellweg mit Test die Staende, die sein Schreibweg braucht
(motor/staende.py: d2 -> Integration, deren Version, Stellglieder, Einheiten, Options-Woerter; Gen24 -> das Firmware-Feld aus motor.json
gen24_version, ohne Eintrag NICHT PRUEFBAR), gegen ~/motor/staende.json (STAENDE_V1, angelegt mit --staende-lernen). UNBEKANNT schaltet
den Stellweg in scharf.json aus (grund "Selbsttest: <Merkmal> <alt> -> <neu> (unbekannt)", von Motor) und warnt; wieder an nur mit einem
bestandenen Stellweg-Test, der juenger ist als das Abschalten -- dann gelten die neuen Werte (staende.json, Zeile in ereignisse.log).
NICHT PRUEFBAR schaltet nie ab, dreimal in Folge WARNUNG. Zustand schutz.selbsttest. LERNZUSTAND_V1: GET /api/v1/lernen liest
~/modell/parameter.json und ~/lernen/status.txt (nur lesen). Werkzeug: --staende-lernen, --gen24-felder [PFAD] (lesend, unter
~/gen24.lock). Schnittstelle Abschnitte 8 und 9.
Vorher MOTOR_V4 (01.12.2026, S4B, Buendel e3212a, SCHREIBWEG_V1): der Schutz mit Motor. Drei POST-Pfade (nur LAN, nur mit Kopf
X-Motor-Schluessel = ~/motor/.schluessel, je Anfrage gelesen, verglichen mit hmac.compare_digest; Body ein JSON-Objekt bis 4096 Byte):
/api/v1/not_aus (legt ~/motor/not_aus.json an), /api/v1/not_aus_aufheben (entfernt sie), /api/v1/scharf (ein Stellweg mit Test nach Plan an/aus in
~/motor/scharf.json; aus geht immer, an nur ohne nicht_scharf des Standorts UND mit bestandenem Stellweg-Test des heutigen Stellers oder als Rueckweg
der eigenen Sicherheitspause nach einem Absturz). Schreiben atomar unter ~/motor/motor.lock, je Aenderung eine Zeile SCHUTZ in ereignisse.log,
nie der Schluessel. Leser der zwei Dateien: basis/treiber.py (SPERRE_V1: Not-Aus bzw. aus = Normalzustand) und platte.py. Zustand traegt schutz
(Not-Aus, Schluessel da, je Stellweg scharf/Kanal/Test/an_moeglich, nicht_im_not_aus); Katalog, Steller und nicht_scharf ueber basis.anlage und
basis.treiber -- scheitert der Import, ist die Liste leer und schutz.fehler sagt warum (die Hauptschleife laeuft weiter). Neustart nach Absturz:
der erste binnen einer Stunde und jeder Stromausfall geht nach Plan weiter (ABSTURZ_WEITER_V1), beim zweiten
wird jeder scharfe Stellweg mit Test aus (grund "Motor nach Absturz neu gestartet (HH:MM)"), WARNUNG 1 h. Ohne die zwei Dateien stellt jeder
Manager wie in MOTOR_V3. Schnittstelle Abschnitt 7.
Vorher MOTOR_V3 (29.11.2026, Bauplan S1 Abschluss, Buendel e2912b, FUEHRT_V1): der Motor loest die Crontab ab. Mit
~/motor/motor.json "betrieb": "fuehrt" liest er die Takt-Liste aus ~/motor/takte.txt (Format der Crontab, die Sicherung der Crontab
beim Uebernehmen) und startet jeden Takt selbst, wie cron: /bin/sh -c <Befehl> im Heimordner, Umgebung wie cron (HOME, LOGNAME,
SHELL=/bin/sh, PATH=/usr/bin:/bin, dazu LANG aus /etc/default/locale und Zeilen NAME=wert der Takt-Liste), Ausgabe verworfen (wie cron
ohne Mail), % wie cron. Eigene Prozessgruppe: ein Stopp oder Neustart des Motors laesst laufende Takte zu Ende laufen (systemd
KillMode=process, Drop-in ~/motor/... siehe uebernehmen). Laeuft ein Takt beim naechsten Start noch, wird der Start ausgelassen und
gezaehlt (Urteil fehlt, Quelle "motor: laeuft noch"); dreimal in Folge = WARNUNG (haengt). Mehr als 120 s nach der Minute startet er
nicht mehr nach (Urteil fehlt, "motor: zu spaet", WARNUNG). Sicherung gegen zwei Starter: hat die Crontab wieder Zeilen (Rueckweg, Zeile
von Hand), startet der Motor nichts und vergleicht wie im Leselauf (WARNUNG); ist die Crontab unlesbar, bevor er sie einmal leer
gesehen hat, startet er nichts (FEHLER). Uebernehmen (einmal, aus dem Buendel): motor.py --uebernehmen NAME. Rueckweg: Crontab aus
~/motor/crontab_vor_NAME.txt, motor.json "leselauf" (ein --zurueck NAME).
Vorher MOTOR_V2 (24.11.2026, Bauplan S2 Teil a, Buendel e1612b): dazu der Mitschnitt (motor/mitschnitt.py MITSCHNITT_V1),
wenn ~/motor/motor.json "mitschnitt": true traegt; ein Fehler dort kostet nur den Mitschnitt (Zustand mitschnitt.fehler), nie den
Leselauf. Vorher MOTOR_V1 (24.11.2026, Bauplan S1 "Motor-Huelle", Buendel e1612a). Schnittstelle: MOTOR_SCHNITTSTELLE_V1.

Ein Prozess mit Zeitplaner aus einer Takt-Liste. Die Takt-Liste bildet er aus der Crontab (`crontab -l`; die Crontab bleibt
vorerst fuehrend, die Liste liegt als Datei ~/motor/lauf/takte.json im Motor). LESELAUF: der Motor startet nichts. Er schreibt
je Takt "wuerde starten X um T" (eine Zeile je Urteil in ~/motor/lauf/leselauf/L_<tag>.jsonl) und vergleicht gegen die
tatsaechlichen Laeufe: Quelle journal (Zeilen `CRON[..]: (root) CMD (..)`), sonst syslog-Datei, sonst die Dateien der Zeile
(Puls `echo $? > ~/puls/X`, Log `>> X`). Urteile: gleich, fehlt, extra, ohne_beleg (Schnittstelle Abschnitt 4).
Lokale Schnittstelle: HTTP nur GET, nur LAN (Schnittstelle Abschnitt 1). Stopp (SIGTERM/SIGINT) und Absturz: Normalzustand -- im
Leselauf gibt es nichts zu stellen; "scharf" ist nach jedem Start false. Fehlerkanal unabhaengig vom Betrieb: Statusfeld
`status`/`grund`/`fehler` in ~/motor/lauf/zustand.json und /api/v1/zustand, jede Minute mit echtem Zeitstempel.
Schreibt nur unter ~/motor/lauf/. Liest nur: Crontab, Journal/syslog, mtime der Puls- und Log-Dateien.

Aufrufe (Interpreter ~/wp/bin/python -B):
  motor.py --dienst            der Dienst (systemd motor.service)
  motor.py --pruefe            einmal: Takt-Liste und Quellen zeigen (lesend); letzte Zeile 'PRUEFE OK' oder 'PRUEFE FEHL'
  motor.py --gesund [--warte S] fragt den laufenden Motor (127.0.0.1) bis zu S Sekunden; 'GESUND ok' oder 'GESUND FEHL'
  motor.py --nachlauf          Nachlauf von ein: der Dienst laeuft, Herzschlag frisch, mindestens ein Urteil 'gleich'
  motor.py --mitschnitt [--warte S] fragt den laufenden Motor nach dem Mitschnitt; 'MITSCHNITT OK' oder 'MITSCHNITT FEHL'
  motor.py --bilanz [--tage N] Abnahme S1: je Tag gleich/fehlt/extra/ohne_beleg; letzte Zeile 'BILANZ GLEICH' oder 'BILANZ ANDERS'
  motor.py --uebernehmen NAME  (V3, einmal) Crontab sichern -> ~/motor/takte.txt, systemd-Drop-in, Dienst neu, Crontab leeren;
                               letzte Zeile 'UEBERNEHMEN OK' (der Motor fuehrt) oder 'UEBERNEHMEN FEHL'
  motor.py --selbsttest        ohne Netz, ohne Crontab, ohne Uhr; letzte Zeile 'SELBSTTEST n ok / m FEHL'
  motor.py --staende-lernen    (V5) die Staende der Akku-Stellwege messen und nach ~/motor/staende.json; letzte Zeile 'STAENDE OK|FEHL ...'
  motor.py --gen24-felder [PFAD]  (V5) lesend: Kandidaten fuer das Firmware-Feld des Gen24 (Vorgabe /components/readable)
  motor.py --stuetze [--warte S]  (V9) fragt den laufenden Motor nach /api/v1/gesund und /api/v1/stuetze (lesend);
                               letzte Zeile 'STUETZE OK <Fassung> . n Dateien . verweigert v' oder 'STUETZE FEHL ...'
"""
import argparse
import copy
import glob as globmod   # STUETZE_V1
import stat   # STUETZE_V1
import datetime as dt
import fcntl   # SCHREIBWEG_V1
import gzip
import hashlib
import hmac   # SCHREIBWEG_V1
import ipaddress
import json
import math   # BASIS_ZUSTAND_V1
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VERSION = 'MOTOR_V51'   # V51 (Paket 52, 24.12.2026): PREISGRENZE_V1 (Rahmen fuer die Autos in evcc), GEM_FRIST_V1 (alle Stufen des gemeinsamen Plans teilen sich 40 s). V50 (Paket 51, 24.12.2026): FRIST_LUECKE_V1 (naechste Frist nach einem Ausfall der App), WERT_ANGESAGT_V1, STARTET_GERADE_V1 und WARTET_KLAR_V1 (nach dem Start kein Fehler, sondern worauf er wartet), ZIEL_ENTWURF_V1 (das Ziel aus Neu einrichten gilt). V49 (Paket 50, 24.12.2026): GEMEINSAM_TEXT_V1 (der Satz der gemeinsamen Rechnung steht auf der Kachel), SATZ_WERT_V1 (der Regel-Satz nennt die eingestellten Werte). V48 (Paket 49, 24.12.2026): NUR_ZEIGEN_V1 (ein Schalter fuers ganze Haus), ECHT_TEST_V1 und RUECKSTELL_V1 (der Schalt-Test schaltet echt und stellt nach einem Absturz zurueck), EINRICHTUNG_GILT_V1, WEG_ZURUECK_V1, ABSTURZ_STELLEN_V1, MOTOR_NEUSTART_V1 (Neustart jederzeit). V47 (Paket 48, 24.12.2026): AUTOMATIK_AUS_V1 (ist die Automatik eines Geraets aus, sagt der Klartext das statt des Grundes der Regel), FRIST_WEITER_V1 (die Anmeldung haelt die naechste zu schaffende Frist fest), GLEICH_V1 (POST nachsehen: der Treiber sieht gleich nach dem Tuerschliessen nach), EVCC_WELCHER_V1. V46 (Paket 47, 24.12.2026): WIRKUNG_OFFEN_V1 (der Schalt-Test sagt, dass nur der Befehl geprueft ist), START_ANGESAGT_V1, der Grund beim Anhalten nennt das Feld wie die Seite. V45 (Paket 46, 24.12.2026): KOSTEN_JAHR_V1 (GET /api/v1/kosten mit monate und jahr), PLAN_LAGE_V1 (ohne Plan der Satz der App), WP_STEHT_V1, WEITERGABE_V1 (Protokoll ohne Namen, mit Stelljournalen). V44 (Paket 45, 23.12.2026): STROMHEIZUNG_V1 (Heizung mit Thermostat), KOSTEN_V1 (GET /api/v1/kosten), Verbindung zum Ohmpilot, Auskunft kann. V43 (Paket 44, 23.12.2026): WAERME_WEG_V1, UEB_RUECK_V2, FERNSTART_TOR_V1, angenommene Tageszahl mit Wert. V42 (Paket 43, 22.12.2026): STELLJOURNAL_V1 (GET /api/v1/stellt), BAENDER_V1 (GET /api/v1/baender), LERNKARTE_V1 (GET und POST /api/v1/lernen). V41 (UEB_FUEHRT_V1, 22.12.2026): beim Uebernehmen legt die App fest, dass sie plant, lernt und aufpasst (bisher blieb ein fremdes Haus ohne Plan, bis jemand unter Zugaenge den Haken fand), und nimmt die evcc-Adresse aus der evcc-Integration; (NACHEINANDER_V1, NAME_LESBAR_V1, 22.12.2026): geraet_uebernehmen nimmt vorher (Kennung des Blocks, von dem der Assistent ausging) -- hat sich das Geraet seither geaendert, 409 statt still ersetzen; Geraete ohne Namen heissen nicht mehr wie ihre Kennung. V40 (ROLLE_LEER_V1, 22.12.2026): aktion rollen nimmt leer [rollen] (Entity der Basis weg) und wechselt die Solar-Prognose, ohne dass Geraete vorher aus muessen -- nur der Plan liest sie. V39 (PV_EVCC_KURVE_V1, 22.12.2026): GET /api/v1/pv_prognose?quelle=evcc -- die Solar-Prognose von evcc. V38 (PV_VORSCHAU_V1, 22.12.2026): GET /api/v1/pv_prognose?dach1_kwp=.. -- heute und morgen in kWh aus eingegebenen Modulflaechen. V37 (BOERSE_ANZEIGE_V1, 22.12.2026): GET /api/v1/boersenpreis -- der Boersenpreis von heute fuer die Einrichtung. V36 (HAELT_AN_V1, 22.12.2026): schutz.haelt_an nennt, was der Not-Aus an diesem Standort wirklich anhaelt. V35 (KENNWERT_WEG_V1, 22.12.2026): GET standort nennt auch Kennwerte in Worten (speicher), Uebernehmen liest kennwerte_geaendert und vergleicht mit dem, was nach einem Sensor-Tausch heute gilt (HEUTE_GILT_V1). V34 (ANZEIGE_MODELL_V1, 22.12.2026): GET anzeige -- das Anzeige-Modell des heutigen Standorts (Anlagenbild, Zeitstrahl, "Anlage aendern" an jedem Standort) . V33 (FEHLT_HIER_V1, ANTWORTEN_V1, ROLLEN_NORM_V1, 21.12.2026): GET standort nennt fehlt_hier, antworten und normierung (Neu konfigurieren zeigt sie wieder), POST rollen nimmt normierung (ein getauschter Sensor in kW wird umgerechnet); SCHALTWEG_NEU_V1: ein neuer Schaltweg nur ueber Neu konfigurieren. V32 (SCHALT_TEST_V1, 22.12.2026, Paket 39): GET schalt_test und zustand.schalt_tests -- was ein Schalt-Test gerade tut, Schritt fuer Schritt in Klartext . V31 (KENNWERTE_APP_V1, 21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): POST standort aktion kennwerte, GET standort kennwerte, Uebernehmen nimmt Kennwerte, die der Entwurf nennt, aus dem Overlay; GERAETE_KLAR_V1: 409 nennt Geraete im Klartext und die Stellwege. V30 (Paket 34): TEST_ANZEIGE_V1 (an_grund eines schon stellenden Stellwegs ohne Test sagt, dass er stellt) . V29: V29 (Paket 29): AKKU_BASIS_ZUSTAND_V1/AKKU_LEER_V1 (Hausakku ueber HA) + WP_WAECHTER_V1 (WP ueber Hersteller-Integration) . V28: V28 (Paket 28, Zusammenfuehrung) = beide V27: ERKANNT_V1 (V27, 20.12.2026, HAUSHALT_START_V1: erkannter Start -> Anmeldung; Anmelden auch bei modus fernstart) . ROLLEN_APP_V2 (V27, bau/E7: aktion rollen -- eine Rolle einzeln tauschen, nur solange kein Stellweg stellt; Uebernehmen nimmt rollen aus dem Overlay); RAHMEN_TEST_APP (V26, Paket 25: Stellweg-Test auch fuer evcc_rahmen mit Steller eigen); EVCC_RAHMEN_ZUSTAND/RAHMEN_WAECHTER_V1 (V25, Paket 24: Feld evcc_rahmen fuer den Rahmen-Waechter, waechter.json rahmen); BETRIEBSART_V1, ADRESSE_RAUS_V1 (V24, Paket 24: Probe/Grundzustand fuer Geraete mit Betriebsarten; zustand.json und Export ohne evcc-Adresse); WAERME_TEST_APP_V1, EVCC_WAERME_ZUSTAND_V1 (V23, Paket 22: Stellweg-Test und Zustand fuer einen Stellweg, den evcc allein stellt); ZUGANG_APP_V1 (V22, Paket 20c: POST /api/v1/zugang, Zugaenge der App ohne Datei); ERNEUERN_APP_V1 (V21); UEBERNAHME_APP_V1 (V20); PROTOKOLL_EXPORT_V1 (V19); PLAN_ANMELDUNG_V1, PROBE_KLARTEXT_V1 (V18); PLAN_ANSTOSS_V1 (V17); STANDORT_APP_V1, STELLWEG_TEST_APP_V1, ANMELDUNG_V1, KLARTEXT_ZUSTAND_V1 (V16); PROBE_V1 (V15); GERAETE_FOLGE_V1 (V14); GERAETE_ZUSTAND_V1, GERAETE_SCHARF_V1 (V12: EVCC_STAND_V1, GERAETE_APP_V1; V11: PLAN_STELLER_HEIM_V1; V10: MARKER_V1; V9: STUETZE_V1; V8: WP_ANHALTEN_V1; V7: GEN24_FELDER_V1; V6: e3312d WAECHTER_KANAL_V1; V5: SELBSTTEST_GERAETE_V1, LERNZUSTAND_V1; V4: SCHREIBWEG_V1; V3: FUEHRT_V1)
# PLAN_ANZEIGE_V1 (01.12.2026, Buendel e3112b = e1912c, Nutzer 01.12.: 'motor plan vorschau kommt noch nicht?'): GET /api/v1/plan liefert die Datei
#   ~/zeitstrahl/plan_anzeige.json aus (zeitstrahl.py V9 schreibt sie je Lauf: Plan-Reihen ab dem laufenden Viertel, Absicht je Stellweg). Liest nur;
#   fehlt sie, ist sie kaputt, nicht ok oder aelter als PLAN_ALTER_MAX_S -> 200 mit ok false und Grund (die Seite zeigt den Grund).
PLAN_ANZEIGE = os.path.join('zeitstrahl', 'plan_anzeige.json')
PLAN_FASSUNG = 'PLAN_ANZEIGE_V1'
PLAN_NAME = re.compile(r'^plan_\d{8}_\d{4}\.json$')   # BAENDER_V1: die Plan-Dateien des Verteilers
PLAN_ALTER_MAX_S = 7200
# SCHREIBWEG_V1 (MOTOR_V4, 01.12.2026, S4B): Not-Aus und "scharf" je Stellweg -- Dateien unter ~/motor (Leser basis/treiber.py, platte.py)
NOT_AUS_DATEI, NOT_AUS_FASSUNG = 'not_aus.json', 'NOT_AUS_V1'
SCHARF_DATEI, SCHARF_FASSUNG = 'scharf.json', 'SCHARF_V1'
WP_DATEI, WP_FASSUNG = 'wp_anhalten.json', 'WP_ANHALTEN_V1'   # WP_ANHALTEN_V1 (MOTOR_V8): Leser basis/treiber.py wp_anhalten_lesen (Verteiler), platte.py
WP_ROLLEN = ('Admin', 'Nutzer')   # WP_ANHALTEN_V1: wie basis.treiber WP_ROLLEN
NUR_ZEIGEN = 'nur_zeigen'   # NUR_ZEIGEN_V1: bereich UND Feld art in not_aus.json (basis/treiber.py): das ganze Haus samt Waermepumpe stellt nichts, der Plan rechnet weiter
NEU_ERST_ZEIGEN = True   # NUR_ZEIGEN_V1: nach dem ersten Uebernehmen. Rueckweg: sed -i 's/^NEU_ERST_ZEIGEN = True/NEU_ERST_ZEIGEN = False/' motor/motor.py
BEREICHE = ('akku', 'wp', NUR_ZEIGEN)   # WP_ANHALTEN_V1: Feld bereich der zwei Not-Aus-Pfade (ohne Feld: akku)
SCHLUESSEL_DATEI = '.schluessel'           # 64 Hex-Zeichen + Zeilenende, Modus 600; nie im Code, nie im Log, nie in einer Antwort
SCHLUESSEL_FORM = re.compile(r'^[0-9a-f]{64}\n?$')
SCHLUESSEL_KOPF = 'X-Motor-Schluessel'
SCHUTZ_LOCK = 'motor.lock'
POST_PFADE = ('/api/v1/not_aus', '/api/v1/not_aus_aufheben', '/api/v1/scharf')
BODY_MAX = 4096
VON_MAX = 60
SCHUTZ_MAX_BYTES = 64 * 1024               # wie basis.treiber SPERRE_MAX_BYTES: groesser = kaputt
TEST_FASSUNG, TEST_TAGE, TEST_VOR_S = 'STELLWEG_TEST_V1', 30, 300   # derselbe Vertrag wie werkzeug/einrichtung.py bestanden_tests
ABSTURZ_GRUND = 'Motor nach Absturz'
ABSTURZ_WEITER = True                       # ABSTURZ_WEITER_V1 (P1-B46): Stromausfall oder ein einzelner Absturz -> es geht nach Plan weiter; erst der zweite Absturz binnen ABSTURZ_FRIST_S sperrt
ABSTURZ_FRIST_S = 3600
ABSTURZ_MERKEN_S = 86400                   # ABSTURZ_OFT_V1: so lange stehen sie in der Datei; der Waechter meldet ab dem dritten
ABSTURZ_DATEI = 'absturz.json'              # unter ~/motor/lauf: {boot, um: [Zeiten der letzten Abstuerze]}
BOOT_ID = '/proc/sys/kernel/random/boot_id'   # je Start des Rechners eine andere; haengt nicht an der Uhr
SCHUTZ_ERSATZ = ('hausakku', 'ladeziel', 'd2')   # nur wenn der Katalog nicht lesbar ist (Absturz-Regel)
NICHT_IM_NOT_AUS_FEST = ('sg_ready', 'heizkurve', 'heizkurve_ng')   # ohne Katalog: diese, soweit sie in der juengsten Absicht stehen
ANZEIGE = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel', 'd2': 'Zusatzakku'}
HAELT_WORT = dict(ANZEIGE, auto='Wallbox', evcc_rahmen='Rahmen f\u00fcrs Autoladen')   # HAELT_AN_V1; ein Geraet heisst wie am Standort
SELBST_START_S = 300           # SELBSTTEST_GERAETE_V1: der erste Selbsttest 5 min nach dem Start
SELBST_UHR = (3, 17)           # SELBSTTEST_GERAETE_V1: danach taeglich 03:17
SELBST_DATEI = 'selbsttest.json'   # SELBSTTEST_GERAETE_V1: ~/motor/lauf/, das letzte Ergebnis (fuer das Uebernehmen nach einem Neustart)
LERN_RE = re.compile(r'ZU WENIG: ([0-9]+) g\S* F\S+ \(mind\. ([0-9]+)\)')   # LERNZUSTAND_V1: 'ZU WENIG: 3 gueltige Faelle (mind. 5)'
FREIGABE = {'hausakku': 'byd_manager/SCHARF_OK', 'ladeziel': '', 'd2': 'ecoflow_ost_manager/SCHARF_OK'}   # wie platte.py TREIBER (aufruf; '' = keine eigene)
SCHNITTSTELLE = 1
MARKER_FASSUNG = 'MARKER_V1'   # MARKER_V1 (MOTOR_V10, e4412a): GET /api/v1/marker
MARKER_TEST_MAX_S = 15 * 60    # MARKER_V1: wie ecoflow_ost_manager.TEST_SPERRE_MAX_MIN -- so weit darf bis einer gueltigen test.json voraus liegen
MARKER_UMGEBUNG = 'MOTOR_STELLER_HOME'   # MARKER_V1: das Heim der Manager (App: das Kettenheim); ohne -- HOME des Motors (Rechner)
GERAETE_ZUSTAND = True   # GERAETE_ZUSTAND_V1 (MOTOR_V13). Rueckweg: sed -i 's/^GERAETE_ZUSTAND = True/GERAETE_ZUSTAND = False/' motor/motor.py
GERAETE_FOLGE = True   # GERAETE_FOLGE_V1 (MOTOR_V14). Rueckweg: sed -i 's/^GERAETE_FOLGE = True/GERAETE_FOLGE = False/' motor/motor.py
MELDUNG_TEXT_MAX = 500   # GERAETE_FOLGE_V1: Text einer Meldung hoechstens so lang
PROBE = True   # PROBE_V1 (MOTOR_V15). Rueckweg: sed -i 's/^PROBE = True/PROBE = False/' motor/motor.py
PROBE_PFAD = '/api/v1/probe'   # PROBE_V1: der vierte schreibende Pfad (nur mit dem Schalter)
PROBE_DATEI, PROBE_FASSUNG = 'probe.json', 'PROBE_V1'   # PROBE_V1: Leser basis/treiber_geraet.py (TREIBER_GERAET_V4)
PROBE_DAUER_MAX_MIN = 60   # PROBE_V1: dauer_min 1..60
PROBE_DELTA_MAX = 50       # PROBE_V1: |delta| 1..50
PROBE_DELTA_VORGABE = 10   # PROBE_V1: Vorgabe delta der Zahl
PROBE_WP_REGELN = ('stiebel_wpm_sg4_v1',)   # PROBE_V1: wie basis/treiber_geraet.py WP_REGELN (ist_wp)
STANDORT_APP = True   # STANDORT_APP_V1 (MOTOR_V16). Rueckweg: sed -i 's/^STANDORT_APP = True/STANDORT_APP = False/' motor/motor.py
EVCC_WAERME_TEST = True   # WAERME_TEST_APP_V1 (Thread B, Waerme ueber evcc): POST /api/v1/stellweg_test auch fuer einen Stellweg, den evcc allein stellt (Steller evcc, Katalog allein.evcc) -- Werkzeug basis/treiber_evcc.py --waerme-test. Rueckweg: sed -i 's/^EVCC_WAERME_TEST = True/EVCC_WAERME_TEST = False/' motor/motor.py
STELLWEG_TEST_APP = True   # STELLWEG_TEST_APP_V1 (MOTOR_V16). Rueckweg: sed -i 's/^STELLWEG_TEST_APP = True/STELLWEG_TEST_APP = False/' motor/motor.py
ANMELDUNG = True   # ANMELDUNG_V1 (MOTOR_V16). Rueckweg: sed -i 's/^ANMELDUNG = True/ANMELDUNG = False/' motor/motor.py
PROTOKOLL = True   # PROTOKOLL_EXPORT_V1 (MOTOR_V19). Rueckweg: sed -i 's/^PROTOKOLL = True/PROTOKOLL = False/' motor/motor.py
PROTOKOLL_PFAD = '/api/v1/protokoll'   # PROTOKOLL_EXPORT_V1: lesend, aber nur mit Schluessel (der Export traegt Standort und Logs)
PROTOKOLL_TAGE_MAX = 400
PROTOKOLL_OHNE_SCHLUESSEL = True   # PROTOKOLL_EXPORT_V1: liegt am Motor KEIN Schluessel (Pruefstandort; ein Standort, dessen Schluessel fehlt), gibt er den
# Export auch ohne Kopf (nur LAN wie jedes GET) -- gerade dann braucht man das Protokoll; mit Schluessel nur mit dem Schluessel. Rueckweg sed auf False (503).
KLARTEXT_ZUSTAND = True   # KLARTEXT_ZUSTAND_V1 (MOTOR_V16). Rueckweg: sed -i 's/^KLARTEXT_ZUSTAND = True/KLARTEXT_ZUSTAND = False/' motor/motor.py
KENNWERTE_APP = True   # KENNWERTE_APP_V1 (MOTOR_V31): aktion kennwerte, GET kennwerte -- Rueckweg sed -i 's/^KENNWERTE_APP = True/KENNWERTE_APP = False/' motor/motor.py
SCHALTWEG_NEU = True   # SCHALTWEG_NEU_V1 (MOTOR_V33, Zweitpruefer 21.12.2026). Rueckweg: sed -i 's/^SCHALTWEG_NEU = True/SCHALTWEG_NEU = False/' motor/motor.py
# ROLLE_LEER_V1 (MOTOR_V40): diese Rollen liest nur die Rechenkette (zeitreihe.py, lernen.py), keine Regel eines Stellwegs -- ein anderer Wert wirkt wie anderes Wetter, darum ohne Ausschalten
ROLLEN_NUR_PLAN = frozenset(('pv.prognose_kurve', 'pv.prognose_heute_kwh', 'pv.prognose_rest_kwh', 'pv.prognose_morgen_kwh', 'pv.prognose_heute_daecher_kwh', 'pv.prognose_morgen_daecher_kwh'))
ROLLEN_APP = True   # ROLLEN_APP_V1 (MOTOR_V25, Betreiber 20.12.: nach der Einrichtung einzeln aendern): POST /api/v1/standort aktion rollen; beim Uebernehmen faellt rollen aus dem Overlay (der Entwurf traegt sie). Rueckweg: sed -i 's/^ROLLEN_APP = True/ROLLEN_APP = False/' motor/motor.py
ERSETZEN_TEST = True   # ERSETZEN_TEST_V1 (MOTOR_V16, ZP M3). Rueckweg: sed -i 's/^ERSETZEN_TEST = True/ERSETZEN_TEST = False/' motor/motor.py
TEST_BLEIBT = True   # TEST_BLEIBT_V1 (22.12.2026): aendert sich nur, wann das Geraet laufen soll, gilt der bestandene Test weiter. Rueckweg: sed -i 's/^TEST_BLEIBT = True/TEST_BLEIBT = False/' motor/motor.py
PLAN_FELDER = ('name', 'rang', 'woraus')   # TEST_BLEIBT_V1: diese Felder sagen, wann und mit welchem Strom das Geraet dran ist (Plan, Freigabe im Betrieb); der Schalt-Test liest schalten und leistung
PLAN_ZIEL = ('fertig_bis', 'fertig_regeln', 'dauer_min', 'kwh', 'alle_tage', 'budget_kwh_tag')   # TEST_BLEIBT_V1: dasselbe im ziel -- wann und wie viel, nicht womit
EINSTELLUNG_ROLLE = True   # EINSTELLUNG_ROLLE_V1 (MOTOR_V16, ZP M2). Rueckweg: sed -i 's/^EINSTELLUNG_ROLLE = True/EINSTELLUNG_ROLLE = False/' motor/motor.py
ENTFERNEN_RUECKZUG = True   # ENTFERNEN_RUECKZUG_V1 (MOTOR_V16, ZP S1). Rueckweg: sed -i 's/^ENTFERNEN_RUECKZUG = True/ENTFERNEN_RUECKZUG = False/' motor/motor.py
EVCC_WAERME_ZUSTAND = True   # EVCC_WAERME_ZUSTAND_V1 (Thread B): Feld evcc_waerme {stellweg: {url, nr, stand, alter_s}} fuer den Waechter in Home Assistant -- nur mit einem Stellweg, den evcc allein stellt (sonst byte-gleich). Rueckweg: sed -i 's/^EVCC_WAERME_ZUSTAND = True/EVCC_WAERME_ZUSTAND = False/' motor/motor.py
WAECHTER_MELDEN = True   # WAECHTER_LAUFZEIT_V1 (Paket 24): fragt die Integration den Zustand mit ?waechter=WAERME_WAECHTER_V1, legt der Motor <Steller-Heim>/treiber/waechter.json {fassung, stand} ab (hoechstens je 60 s, nie ueber einen Verweis) -- daran sieht der evcc-Treiber, dass der Waechter in Home Assistant laeuft. Rueckweg: sed -i 's/^WAECHTER_MELDEN = True/WAECHTER_MELDEN = False/' motor/motor.py (dann sendet der Treiber kein now mehr)
WMELDE_FASSUNGEN = ('WAERME_WAECHTER_V1',)
EVCC_RAHMEN_ZUSTAND = True   # RAHMEN_WAECHTER_V1 (Thread B, nach Paket 23): Feld evcc_rahmen {stellweg: {url, wir, seit, stand, alter_s}} fuer den Waechter in Home Assistant -- nur mit Steller eigen am Stellweg evcc_rahmen oder noch unserem Wert in evcc (sonst byte-gleich); fragt die Integration mit rahmen=RAHMEN_WAECHTER_V1, traegt waechter.json rahmen. Rueckweg: sed -i 's/^EVCC_RAHMEN_ZUSTAND = True/EVCC_RAHMEN_ZUSTAND = False/' motor/motor.py (dann hebt der Treiber den Rahmen nie)
WMELDE_RAHMEN = 'RAHMEN_WAECHTER_V1'
WMELDE_PREIS = 'PREIS_WAECHTER_V1'   # PREISGRENZE_V1: die Integration nimmt auch die Preisgrenze je Ladepunkt zurueck -- erst dann setzt basis/treiber_evcc.py eine
WMELDE_AKKU = 'AKKU_SCHUTZ_V1'   # AKKU_WAECHTER_V1: fragt die Integration mit akku=AKKU_SCHUTZ_V1 und hat ein Geraet Grundwerte je Entity (Hausakku), traegt waechter.json akku -- erst dann laedt basis/akku_ha.py aus dem Netz
WMELDE_WP = 'WP_SCHUTZ_V1'   # WP_WAECHTER_V1 (WP_HA_V1, Paket 29): fragt die Integration mit wp=WP_SCHUTZ_V1 und hat ein Geraet art wp Grundwerte je Entity, traegt waechter.json wp -- erst dann hebt basis/wp_ha.py die Waermepumpe an
WMELDE_MODUS = 'MODUS_SCHUTZ_V1'   # GRIFF_MODUS_V1 (22.12.2026): die Integration stellt ohne App auch eine Betriebsart (climate, water_heater) zurueck -- erst dann schaltet basis/wp_ha.py eine Waermepumpe darueber aus
WMELDE_DATEI = 'waechter.json'   # unter <Steller-Heim>/treiber (nicht WAECHTER_DATEI: das ist der Waechter-Lauf der Integration)
WMELDE_TAKT_S = 60
STANDORT_LAGE_ZUSTAND = True   # STANDORT_LAGE_ZUSTAND_V1 (MOTOR_V16, ZP S3). Rueckweg: sed -i 's/^STANDORT_LAGE_ZUSTAND = True/STANDORT_LAGE_ZUSTAND = False/' motor/motor.py
ANMELDUNG_ABLAUF = True   # ANMELDUNG_ABLAUF_V1 (MOTOR_V16, ZP S4). Rueckweg: sed -i 's/^ANMELDUNG_ABLAUF = True/ANMELDUNG_ABLAUF = False/' motor/motor.py
EINSTELLUNG_DA = True   # EINSTELLUNG_DA_V1 (MOTOR_V16, Nachbesserung 2). Rueckweg: sed -i 's/^EINSTELLUNG_DA = True/EINSTELLUNG_DA = False/' motor/motor.py
ERKANNT = True   # ERKANNT_V1 (MOTOR_V27, HAUSHALT_START_V1). Rueckweg: sed -i 's/^ERKANNT = True/ERKANNT = False/' motor/motor.py (nur Knopf-Anmeldung, nur start_planen)
GLEICH = True   # GLEICH_V1 (23.12.2026, Nutzer: die Nachricht aufs Handy soll sofort kommen): die Integration sieht Tuer, Status oder Programm eines Geraets mit
#   Fernstart wechseln und ruft POST /api/v1/nachsehen {stellweg}; der Motor legt <Motor-Ordner>/nachsehen.json ab, die App laesst den Treiber fuer dieses eine Geraet
#   gleich laufen (start.py) statt erst zur naechsten Minute, und ein 'erkannt' meldet der Motor sofort an. Es entscheidet weiter nur der Treiber.
#   Rueckweg: sed -i 's/^GLEICH = True/GLEICH = False/' motor/motor.py (dann alles im Minutentakt)
NACHSEHEN_PFAD = '/api/v1/nachsehen'
NACHSEHEN_DATEI, NACHSEHEN_FASSUNG = 'nachsehen.json', 'NACHSEHEN_V1'   # Leser start.py nachsehen_takt
NACHSEHEN_ABSTAND_S = 1      # so dicht legt der Pfad je Geraet hoechstens Auftraege ab
NACHSEHEN_MIT_S = 10         # so lange nimmt ein neuer Auftrag die Geraete des vorigen mit
NACHSEHEN_WACH_S = 45        # so lange nach einem Auftrag schaut der Motor jede Sekunde nach 'erkannt'
ERKANNT_MAX_S = 1200         # ERKANNT_V1: ein 'erkannt' im Kanal gilt so lange (wie EINMAL_PLAN_WARTE_MIN des Treibers)
ERKANNT_KANAL_S = 300        # ERKANNT_V1: der Kanal muss so frisch sein
PLAN_ANMELDUNG = True   # PLAN_ANMELDUNG_V1 (MOTOR_V18). Rueckweg: sed -i 's/^PLAN_ANMELDUNG = True/PLAN_ANMELDUNG = False/' motor/motor.py
LAUF_DAUER = True   # LAUF_DAUER_V1 (Paket 49). Rueckweg: sed -i 's/^LAUF_DAUER = True/LAUF_DAUER = False/' motor/motor.py (Laufzeit wie zuvor aus dem Plan)
AUTOMATIK_AUS = True   # AUTOMATIK_AUS_V1 (Paket 48, Echtfall 23.12.: "Nicht angemeldet" an einem Geraet, dessen Automatik nie eingeschaltet war). Rueckweg: sed -i 's/^AUTOMATIK_AUS = True/AUTOMATIK_AUS = False/' motor/motor.py
AUTOMATIK_AUS_TEXT = 'Automatik aus \u2013 die App schaltet hier nichts'
PROBE_KLARTEXT = True   # PROBE_KLARTEXT_V1 (MOTOR_V18). Rueckweg: sed -i 's/^PROBE_KLARTEXT = True/PROBE_KLARTEXT = False/' motor/motor.py
TEST_ANZEIGE = True   # TEST_ANZEIGE_V1 (MOTOR_V30, Paket 34): an_grund eines Stellwegs, der schon nach Plan stellt, sagt das statt "erst den Test laufen lassen". Rueckweg: sed -i 's/^TEST_ANZEIGE = True/TEST_ANZEIGE = False/' motor/motor.py
ERNEUERN_APP = True   # ERNEUERN_APP_V1 (MOTOR_V21, Paket 20b). Rueckweg: sed -i 's/^ERNEUERN_APP = True/ERNEUERN_APP = False/' motor/motor.py
ERNEUERN_EVCC_APP = True   # ERNEUERN_EVCC_APP_V1 (App-Paket nach 22): die Selbst-Erneuerung auch fuer einen Stellweg, den evcc allein stellt (Werkzeug basis/treiber_evcc.py --waerme-test --erneuern; der Treiber pausiert ueber test.json). Rueckweg: sed -i 's/^ERNEUERN_EVCC_APP = True/ERNEUERN_EVCC_APP = False/' motor/motor.py
ERNEUERN_AB_TAGE = 21              # ERNEUERN_APP_V1: ab diesem Alter des juengsten bestandenen Tests erneuert die App ihn selbst (er gilt TEST_TAGE)
ERNEUERN_FENSTER = (10, 16)        # ERNEUERN_APP_V1: nur zwischen diesen Ortsstunden (tagsueber: jemand ist da, die WP laeuft selten durch)
ERNEUERN_ABSTAND_S = 3600          # ERNEUERN_APP_V1: hoechstens ein Versuch je Stellweg und Stunde
GEPRUEFT_AN = True                 # GEPRUEFT_AN_V1: nach bestandenem Schalt-Test geht ein Geraet aus der Einrichtung mit EINEM Klick an (vorher erst nach einem zweiten Uebernehmen). Rueckweg: sed -i 's/^GEPRUEFT_AN = True/GEPRUEFT_AN = False/' motor/motor.py
OHNE_TEST_ANFANG = 'ohne bestandenen Stellweg-Test'   # Anfang von OHNE_TEST_GRUND in basis/uebernahme.py
KEIN_TEST_ENDE = 'gibt es keinen Stellweg-Test'       # Ende von KEIN_TEST_GRUND dort
LADEN_NACHHOLEN_S = (3 * 3600, 3 * 3600, 86400, 3 * 86400, 7 * 86400)        # AKKU_EVCC_APP_V1: probierte der Schalt-Test das Laden aus dem Netz nicht (Auto lud, Akku voll), holt ihn die App nach, fruehestens so lange nach dem letzten Versuch (je vergeblichem Versuch der naechste Wert)
UEBERNAHME_APP = True   # UEBERNAHME_APP_V1 (MOTOR_V20, Paket 20a). Rueckweg: sed -i 's/^UEBERNAHME_APP = True/UEBERNAHME_APP = False/' motor/motor.py
PLAN_ANSTOSS = True   # PLAN_ANSTOSS_V1 (MOTOR_V17). Rueckweg: sed -i 's/^PLAN_ANSTOSS = True/PLAN_ANSTOSS = False/' motor/motor.py
PLAN_AUFTRAG_DATEI, PLAN_AUFTRAG_FASSUNG = 'plan_auftrag.json', 'PLAN_AUFTRAG_V1'   # PLAN_ANSTOSS_V1: im Motor-Ordner; Leser start.py PLAN_NACH_GERAET_V1
LAGE_DATEI, LAGE_FASSUNG = 'standort_lage.json', 'STANDORT_LAGE_V1'   # STANDORT_LAGE_ZUSTAND_V1: im Standort-Ordner, Schreiber start.py (STANDORT_LAGE_V1)
ANMELDUNG_ABLAUF_H = 6        # ANMELDUNG_ABLAUF_V1: eine Anmeldung gilt bis fertig_bis + 6 h
ANMELDUNG_OHNE_BIS_H = 24     # ANMELDUNG_ABLAUF_V1: ohne fertig_bis gilt ziel.fertig_bis (HH:MM) -- hoechstens 24 h nach seit
ANMELDUNG_ENDE_HALTEN_S = 86400   # ANMELDUNG_ABLAUF_V1: so lange zeigt der Zustand den Grund
STANDORT_PFAD = '/api/v1/standort'          # STANDORT_APP_V1
SCHARF_WAISE = True   # SCHARF_WAISE_V1 (P1-B47): gelten die Aenderungen der Oberflaeche nicht, kennt der Standort ihre Geraete nicht -- ausschalten (und danach entfernen) geht trotzdem, einschalten nie. Rueckweg: sed -i 's/^SCHARF_WAISE = True/SCHARF_WAISE = False/' motor.py
STELLWEG_TEST_PFAD = '/api/v1/stellweg_test'   # STELLWEG_TEST_APP_V1
ANMELDUNG_PFAD = '/api/v1/anmeldung'        # ANMELDUNG_V1
UEBERNEHMEN_PFAD = '/api/v1/uebernehmen'    # UEBERNAHME_APP_V1: der Entwurf der Einrichtung wird die Basis (nur App, nur ohne Rechner)
UEB_FUEHRT = True   # UEB_FUEHRT_V1. Rueckweg: sed -i 's/^UEB_FUEHRT = True/UEB_FUEHRT = False/' motor/motor.py (dann setzt nur die Seite Zugaenge der App, was sie fuehrt)
ZUGANG_APP = True   # ZUGANG_APP_V1 (Paket 20d, PAKET20 P1.7). Rueckweg: sed -i 's/^ZUGANG_APP = True/ZUGANG_APP = False/' motor/motor.py (dann 404 wie V20)
LERNEN_PFAD = '/api/v1/lernen'              # LERNKARTE_V1 (22.12.2026): POST {art tag|geraet, name, an, von?} -- vom Lernen ausnehmen (an true) oder das zuruecknehmen; GET liest
LERNEN_POST = True   # LERNKARTE_V1. Rueckweg: sed -i 's/^LERNEN_POST = True/LERNEN_POST = False/' motor/motor.py -- dann nur Anzeige (404)
ZUGANG_PFAD = '/api/v1/zugang'              # ZUGANG_APP_V1: POST {aktion zeigen|setzen|loeschen, name evcc|tibber|schreiber, wert?, von?} (nur App, nur Admin)
UEBERNEHMEN_BODY_MAX = 512 * 1024           # UEBERNAHME_APP_V1: ein ganzer Entwurf
WEG_AUS_ENTWURF = True   # WEG_AUS_ENTWURF_V1 (22.12.2026): traegt der Entwurf die Antworten zum Haus, gilt nur sein Weg der Waerme (Kennwert speicher). Rueckweg: sed -i 's/^WEG_AUS_ENTWURF = True/WEG_AUS_ENTWURF = False/' motor/motor.py
ZIEL_ENTWURF = True   # ZIEL_ENTWURF_V1 (24.12.2026): nennt der Entwurf ein Ziel, gilt es -- eine fruehere Wahl unter Konfigurieren weicht ihm (sonst gaelte sie still weiter). Rueckweg: sed -i 's/^ZIEL_ENTWURF = True/ZIEL_ENTWURF = False/' motor/motor.py
ZURUECK_GANZ = True   # ZURUECK_GANZ_V1 (22.12.2026): "Zurueck zum Stand vor der letzten Uebernahme" gibt auch wieder, was sie den Aenderungen unter Konfigurieren nahm. Rueckweg: sed -i 's/^ZURUECK_GANZ = True/ZURUECK_GANZ = False/' motor/motor.py
SICHERUNG_UEB, SICHERUNG_UEB_N = 'sicherung_uebernahme', 10   # UEBERNAHME_APP_V1: die letzten 10 Basen vor einem Uebernehmen/Verwerfen
UEB_MARKE, UEB_FASSUNG = 'uebernommen.json', 'UEBERNAHME_APP_V1'   # UEBERNAHME_APP_V1: start.py laesst dann die Attrappe weg
OVERLAY_DATEI, OVERLAY_FASSUNG = 'anlage_app.json', 'ANLAGE_APP_V1'   # STANDORT_APP_V1: im Standort-Ordner der App (ANLAGE_DIR), Eigentuemer dieser Motor
BASIS_DATEI = 'anlage_basis.json'           # STANDORT_APP_V1: die Basis, die start.py (APP_START_V20) dort ablegt
OVERLAY_MAX = 256 * 1024                    # STANDORT_APP_V1: groesser = kaputt
STANDORT_BODY_MAX = 32 * 1024               # STANDORT_APP_V1: ein Geraete-Block ist groesser als BODY_MAX (nur dieser Pfad)
SICHERUNG_APP, SICHERUNG_APP_N = 'sicherung_app', 10   # STANDORT_APP_V1: die letzten 10 Overlays vor einer Aenderung
APP_ID = re.compile(r'^[a-z0-9_]{1,40}\Z')   # STANDORT_APP_V1: wie der Assistent (geraet_flow.ID_MAX 40)
APP_UML = {'\u00e4': 'ae', '\u00f6': 'oe', '\u00fc': 'ue', '\u00df': 'ss', '\u00c4': 'ae', '\u00d6': 'oe', '\u00dc': 'ue'}   # STANDORT_APP_V1: wie geraet_flow._UML
ERKANNT_SPERRE_DATEI = 'erkannt_sperre.json'   # ERKANNT_BLEIBT_V1: nur der Motor liest und schreibt sie
ANMELDUNG_DATEI, ANMELDUNG_FASSUNG = 'anmeldung.json', 'ANMELDUNG_V1'   # ANMELDUNG_V1: Leser basis/treiber_geraet.py (EINMAL_V1), Verteiler vt_09
ANMELDUNG_MAX_H = 48                        # ANMELDUNG_V1: fertig_bis hoechstens so weit voraus
START_MELDUNG = True                         # START_MELDUNG_V1 (22.12.2026): zustand.geraete.<sw>.einmal {phase, start, geplant, fertig_bis, programm}. Rueckweg: sed -i 's/^START_MELDUNG = True/START_MELDUNG = False/' motor/motor.py
ANMELDUNG_FERTIG_NACH_S = 120               # ANMELDUNG_V1: ohne einmal.start loescht 'fertig' nur, wenn der Kanal so lange nach der Anmeldung steht
HA_DA_FRIST_S = 4                           # EINSTELLUNG_DA_V1: Frist des Sammel-GET an HA (die Integration wartet 10 s auf den Motor)
HA_UNKLAR = 'gerade unklar (Home Assistant nicht erreichbar)'   # EINSTELLUNG_DA_V1: Wortlaut im Befund, wenn HA nicht antwortet
KATALOG_EIN_REFERENZ = [   # EINSTELLUNG_DA_V1, nur Selbsttest: (id, Entity der Rolle, nur_rolle) aus katalog.json V38 des Referenzstandorts (der Selbsttest vergleicht, wenn er liegt)
    ('wp_start_eur', 'input_number.wp_start_eur', False), ('estrich_raum_max_c', 'input_number.estrich_raum_max_c', False),
    ('holz_raum_min_c', 'input_number.holz_raum_min_c', False), ('holz_bruecke_max_h', 'input_number.holz_bruecke_max_h', False),
    ('holz_nachlegen_ab_h', 'input_number.holz_nachlegen_ab_h', False), ('holz_nachlegen_bis_h', 'input_number.holz_nachlegen_bis_h', False),
    ('holz_waermepreis_ct', None, False),   # 20d HOLZ_WERT_V1: der Holzpreis (ohne Rolle -- die App haelt ihn)
    ('holz_reserve_k', 'input_number.holz_reserve_k', False), ('urlaub_notgrenze_c', 'input_number.urlaub_notgrenze_c', False),
    ('urlaub_vorheiz_h', 'input_number.urlaub_vorheiz_h', False), ('urlaub_auslauf_h', 'input_number.urlaub_auslauf_h', False),
    ('akku_reserve_pct', 'input_number.wp_akku_reserve', True), ('d2_reserve_pct', 'input_number.ecoflow_ost_reserve_pct', False),
    ('schutz_pct', None, False), ('netzladen_max_ct', None, False), ('netz_max_kw', None, False),   # ANSCHLUSS_V1 (Katalog V59); V18: Katalog V38 (Speicher-Schutz, ohne Rolle -- die App haelt sie)
    ('evcc_reserve_max_w', None, False)]   # 20c EVCC_RAHMEN_V1 (Katalog V39): die evcc-Reserve fuer eine startende WP (ohne Rolle -- die App haelt sie)
RAHMEN_TEST_APP = True   # RAHMEN_APP_V1 (Thread B, nach Paket 24): POST /api/v1/stellweg_test auch fuer den Stellweg evcc_rahmen mit Steller eigen -- Werkzeug basis/treiber_evcc.py --rahmen-test (Bericht steller eigen), Selbst-Erneuerung wie die Waerme. Rueckweg: sed -i 's/^RAHMEN_TEST_APP = True/RAHMEN_TEST_APP = False/' motor/motor.py
SCHALT_TEST = True   # SCHALT_TEST_V1 (MOTOR_V32, Paket 39, Nutzer 21.12.: beim Schalt-Test sieht man nicht, was passiert): GET /api/v1/schalt_test[?stellweg=<sw>]
# und zustand.schalt_tests: je Stellweg der juengste Schalt-Test mit seinen Schritten in Klartext, laufend und danach. Rueckweg: sed -i 's/^SCHALT_TEST = True/SCHALT_TEST = False/' motor/motor.py
SCHALT_TEST_PFAD = '/api/v1/schalt_test'   # lesend, ohne Schluessel (wie zustand)
ANZEIGE_APP = True   # ANZEIGE_MODELL_V1 (MOTOR_V34): GET /api/v1/anzeige {anzeige: ANZEIGE_V1 | null, grund} -- basis/anzeige.py am Standort mit Overlay. Rueckweg: sed -i 's/^ANZEIGE_APP = True/ANZEIGE_APP = False/' motor/motor.py
ANZEIGE_PFAD = '/api/v1/anzeige'   # lesend, ohne Schluessel (wie standort)
BOERSE_ANZEIGE = True   # BOERSE_ANZEIGE_V1 (MOTOR_V37): GET /api/v1/boersenpreis {boerse: {jetzt, mittel, von, bis, einheit, quelle, stand} | null, grund} -- damit der Laie in der Einrichtung sieht, ob sein Aufschlag stimmt. Rueckweg: sed -i 's/^BOERSE_ANZEIGE = True/BOERSE_ANZEIGE = False/' motor/motor.py
BOERSE_PFAD = '/api/v1/boersenpreis'   # lesend, ohne Schluessel (wie anzeige); geholt wird nur auf Anfrage
BOERSE_GUT_S, BOERSE_NOCHMAL_S = 3600, 60   # so lange gilt ein guter Abruf bzw. ein Fehlschlag (Energy-Charts erlaubt 2 Abfragen je Minute)
PV_VORSCHAU = True   # PV_VORSCHAU_V1 (MOTOR_V38): GET /api/v1/pv_prognose?dach1_kwp=..&dach1_neigung_grad=..&dach1_richtung_grad=.. (bis dach6, pv_verlust_pct, pv_wr_kw) -> {tage: {datum: kWh}, quelle, grund} -- die Einrichtung zeigt, ob die Module stimmen. Rueckweg: sed -i 's/^PV_VORSCHAU = True/PV_VORSCHAU = False/' motor/motor.py
PV_VORSCHAU_PFAD = '/api/v1/pv_prognose'   # lesend, ohne Schluessel (wie boersenpreis); schreibt nichts, der Ort kommt aus HA und steht nie in der Antwort
PV_VORSCHAU_GUT_S, PV_VORSCHAU_NOCHMAL_S = 3600, 20   # je Neigung und Richtung: so lange gilt eine Antwort bzw. ein Fehlschlag (kWp rechnet die App, ohne neuen Abruf)
PV_VORSCHAU_MAX, PV_VORSCHAU_FENSTER_S = 60, 600   # hoechstens so viele Abrufe je Fenster (Open-Meteo: 10 000 am Tag frei)
# NICHT_ANGEKOMMEN_V1 (23.12.2026): kam ein Befehl nicht an, steht im Fenster das statt des Gewollten. Rueckweg: sed -i 's/^NICHT_ANGEKOMMEN = .*/NICHT_ANGEKOMMEN = ()/' motor/motor.py
NICHT_ANGEKOMMEN = ('FEHLER: Schreiben: ', 'FEHLER: Zuruecklesen: ')
STELLT = True   # STELLJOURNAL_V1 (Nutzer 22.12.: in der App sehen, was sie wann wie regelt): GET /api/v1/stellt[?stellweg=<sw>] {vorgaenge, seit, tage} -- was die App in den
# letzten Tagen gestellt hat: Satz, Grund, Technik (Entity, vorher, gesetzt, nachgelesen); basis/stelljournal.py. Rueckweg: sed -i 's/^STELLT = True/STELLT = False/' motor/motor.py
STELLT_PFAD = '/api/v1/stellt'   # lesend, ohne Schluessel (wie schalt_test)
BAENDER = True   # BAENDER_V1 (Nutzer 22.12.: Rueckschau, aktueller Stand und Vorschau je Geraet, leicht verstaendlich): GET /api/v1/baender {lage, plan, zeilen} -- basis/baender.py.
#   Rueckweg: sed -i 's/^BAENDER = True/BAENDER = False/' motor/motor.py -- dann ist der Pfad 404 und die Seite steht ohne Zeitbaender.
ANLAUF_S = 900   # ANLAUF_BAND_V1: die Kette laeuft in Minute 7 des Viertels; bis dahin fehlen nach einem Neustart die Marker aller Geraete
BAENDER_PFAD = '/api/v1/baender'   # lesend, ohne Schluessel (wie stellt)
KOSTEN = True   # KOSTEN_V1 (Nutzer 22.12. 22:54, RECHERCHE_2026-12-74_ENDZIEL Punkt 3): GET /api/v1/kosten {tage, summe, vergleich, ...} -- was der Strom gekostet hat (gemessen) und
#   ohne Steuerung gekostet haette (gerechnet); basis/nutzen.py ueber ~/modell/kosten.csv. Rueckweg: sed -i 's/^KOSTEN = True/KOSTEN = False/' motor/motor.py -- dann ist der Pfad 404.
KOSTEN_PFAD = '/api/v1/kosten'   # lesend, ohne Schluessel (wie stellt)
STELLT_NAMEN = {'hausakku': 'Hausakku', 'ladeziel': 'Hausakku', 'd2': 'Zusatzakku', 'evcc_rahmen': 'Autoladen (evcc)', 'sg_ready': 'W\u00e4rmepumpe', 'auto': 'Auto',
                'heizkurve': 'Heizung', 'heizkurve_ng': 'Heizung Nebengeb\u00e4ude'}   # Geraete am Standort tragen ihren eigenen Namen
STELLT_DING = {'hausakku': 'hausakku', 'ladeziel': 'hausakku', 'd2': 'zusatzakku', 'sg_ready': 'waermepumpe', 'heizkurve': 'haus', 'heizkurve_ng': 'nebengebaeude',
               'auto': 'auto', 'evcc_rahmen': 'auto'}   # an welcher Kachel des Anlagenbildes es steht; ein Geraet an seiner eigenen
SCHALT_TEST_LESEN_B = 65536                # vom Protokoll eines Tests hoechstens das Ende
SCHALT_TEST_EIGEN = ('hausakku', 'ladeziel', 'd2')   # die App testet sie selbst (start.py TEST_EIGEN_V1); Protokoll im Kettenheim einrichtung/stellweg_test_<sw>.log
SCHALT_TEST_EIGEN_S = 16 * 60              # laenger laeuft ein eigener Test nie (start.py TEST_EIGEN_ZEIT_S 900): danach gilt er als abgebrochen
SCHALT_TEST_ABBRUCH = 'Der Test wurde abgebrochen (die App hat zwischendurch neu gestartet)'
SCHALT_TEST_NAMEN = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel des Hausakkus', 'd2': 'Zusatzakku', 'evcc_rahmen': 'Rahmen f\u00fcrs Autoladen', 'sg_ready': 'W\u00e4rmepumpe'}
RAHMEN_STELLT = True   # RAHMEN_STELLT_V1 (MOTOR_V31, Paket 38): stellt_hier des Stellwegs evcc_rahmen (Steller eigen) = Treiber-Marker, wie bei Geraeten -- vorher immer nein, obwohl die App stellte. Rueckweg: sed -i 's/^RAHMEN_STELLT = True/RAHMEN_STELLT = False/' motor/motor.py
EVCC_TEST_SKRIPT = os.path.join('basis', 'treiber_evcc.py')   # WAERME_TEST_APP_V1: neben motor/ (App: /app/basis)
TEST_SKRIPT = os.path.join('werkzeug', 'stellweg_test_ha.py')   # STELLWEG_TEST_APP_V1: neben motor/ (App: /app/werkzeug)
TEST_LAUF_DATEI = 'test_lauf.json'          # STELLWEG_TEST_APP_V1: ~/motor/lauf/, der letzte Test je Stellweg (nach einem Neustart)
ECHT_ZEIT_S = 10800                         # ECHT_TEST_V1: der echte Lauf darf laenger dauern (Waermepumpe: Anlauf, Mindestlauf, Nachlauf; Pause davor)
VORSCHAU_ZEIT_S = 25                        # ECHT_TEST_V1: so lange darf die Frage vor dem Test rechnen
VORSCHAU_FELDER = {'geht': (bool,), 'was': (str,), 'dauer_min': (int,), 'grund': (str,), 'ab': (str,), 'trotz': (str,)}
ZURUECK_ALLE_S, ZURUECK_ZEIT_S = 50, 600      # RUECKSTELL_V1 (50: die Runde kommt je Minute, mal eine Zehntelsekunde frueher): so oft versucht die App das Zurueckstellen nach einem abgebrochenen Test; so lange darf ein Versuch dauern
ZURUECK_MAX_S, RUECKWEG_NIE = 86400, 4      # RUECKSTELL_V1: danach gibt die App auf und sagt es; rc 4 der Werkzeuge: die Sicherung taugt nicht mehr
TEST_STOPP_S = 8                            # RUECKSTELL_V1: so lange wartet der Motor beim Beenden auf Tests, die zurueckstellen
TEST_ZEIT_S = 1200                          # STELLWEG_TEST_APP_V1: Gesamtfrist des Prozesses (Werkzeug: 240 s warten + 660 s Test + Rueckweg)
TEST_PHASEN = ('laeuft', 'bestanden', 'fehl', 'keiner')
GERAET_KANAL_ALT_S = 300   # GERAETE_ZUSTAND_V1: ein Kanal, der aelter ist, gilt als Fehler (der Treiber laeuft je Minute)
GERAET_WORTE = ('l\u00e4uft', 'wartet auf Sonne', 'gesperrt', 'aus', 'Fehler')   # GERAETE_ZUSTAND_V1: die Woerter der Anzeige (GERAET_V1 par. 5)


def _basis_zahl(x):
    """BASIS_ZUSTAND_V1: endliche Zahl (kein bool) -> float, sonst None"""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return float(x) if math.isfinite(float(x)) else None


AKKU_BASIS_ZUSTAND = True   # AKKU_BASIS_ZUSTAND_V1 (AKKU_HA_V1). Rueckweg: sed -i 's/^AKKU_BASIS_ZUSTAND = True/AKKU_BASIS_ZUSTAND = False/' motor/motor.py -- dann basis None (kein Schutz stellt den Akku)


def _akku_wert(x):
    """AKKU_BASIS_ZUSTAND_V1: Grundwert einer Akku-Entity -> float | Text (1..255 Zeichen, ohne Steuerzeichen) | None"""
    z = _basis_zahl(x)
    if z is not None:
        return z
    if isinstance(x, str) and 1 <= len(x) <= 255 and not any(ord(c) < 32 or ord(c) == 127 for c in x):
        return x
    return None


def _akku_ablage(e, heim):
    """AKKU_BASIS_ZUSTAND_V1: <heim>/treiber/<stellweg>/akku_basis.json (AKKU_BASIS_V1, nie einem Verweis folgend) -> basis-dict | None"""
    teil = heim
    for n_ in ('treiber', e['stellweg']):
        teil = os.path.join(teil, n_)
        if not stat.S_ISDIR(os.lstat(teil).st_mode):
            return None
    fd = os.open(os.path.join(teil, 'akku_basis.json'), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None
        raw = os.read(fd, 4097)
    finally:
        os.close(fd)
    d = json.loads(raw.decode('utf-8')) if len(raw) <= 4096 else None
    return d.get('basis') if isinstance(d, dict) and d.get('fassung') == 'AKKU_BASIS_V1' and isinstance(d.get('basis'), dict) else None


def akku_basis(e, k, heim):
    """AKKU_BASIS_ZUSTAND_V1: -> {entity: Grundwert} nur fuer die Entities des Geraets (Tabelle), aus dem Kanal (basis {entity: wert}); fehlt er dort,
    aus <heim>/treiber/<stellweg>/akku_basis.json. Nichts gemerkt -> {} (AKKU_LEER_V1, Zweitpruefer 2: das Akku-Geraet ist trotzdem da -- so meldet der
    Motor den Akku-Schutz der Integration auch, wenn noch nichts gestellt ist, sonst gaebe es nie das erste Netzladen). Schalter aus -> None. Wirft nie."""
    if not AKKU_BASIS_ZUSTAND:
        return None
    try:
        ents = [x for x in (e.get('entities') or []) if isinstance(x, str)]
        b = k.get('basis') if isinstance(k, dict) and isinstance(k.get('basis'), dict) else None
        if b is None:
            try:
                b = _akku_ablage(e, heim)
            except (OSError, ValueError, KeyError, TypeError):
                b = None
        ents = ents + [x + '@modus' for x in ents if x.split('.', 1)[0] in ('climate', 'water_heater')]   # GRIFF_MODUS_V1: ihre Betriebsart steht neben der Soll-Temperatur
        r = {x: _akku_wert(b.get(x)) for x in ents if x in b} if isinstance(b, dict) else {}
        return {x: v for x, v in r.items() if v is not None}
    except Exception:   # noqa: BLE001
        return {}


def geraet_basis(e, k, heim):
    """BASIS_ZUSTAND_V1 (D2: Schutz 'Motor schweigt' stellt eine Zahl auf die Basis): nur Geraete der Art zahl -- Feld basis des Kanals
    ({entity: zahl} TREIBER_GERAET_V1 BASIS_KANAL_V1, oder eine Zahl), sonst <heim>/treiber/<stellweg>/basis.json (Ablage des Treibers, nie
    einem Verweis folgend); unbekannt -> None. Wirft nie."""
    try:
        if e.get('art') == 'betriebsart':   # BETRIEBSART_V1: der Name der Normal-Betriebsart (Tabelle: schalten.normal) -- der Schutz stellt dorthin zurueck
            n_ = e.get('normal')
            return n_ if isinstance(n_, str) and n_ else None
        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1, WP_WAECHTER_V1, STROMHEIZUNG_V1: je eigene Entity ihr Grundwert (Kanal basis, sonst akku_basis.json der Ablage)
            return akku_basis(e, k, heim)
        if e.get('art') == 'leistung':   # LEISTUNG_V1: der Schutz stellt einen Leistungssteller auf 0
            return 0.0
        if e.get('art') != 'zahl':
            return None
        b = k.get('basis') if isinstance(k, dict) else None
        if isinstance(b, dict):
            ents = e.get('entities') or []
            b = b.get(ents[0]) if len(ents) == 1 else None
        b = _basis_zahl(b)
        if b is not None:
            return b
        teil = heim
        for n_ in ('treiber', e['stellweg']):
            teil = os.path.join(teil, n_)
            if not stat.S_ISDIR(os.lstat(teil).st_mode):
                return None
        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return None
            raw = os.read(fd, 4097)
        finally:
            os.close(fd)
        d = json.loads(raw.decode('utf-8')) if len(raw) <= 4096 else None
        return _basis_zahl(d.get('basis')) if isinstance(d, dict) else None
    except Exception:   # noqa: BLE001
        return None


def geraet_folge(k):   # GERAETE_FOLGE_V1
    """Kanal (dict oder None) -> {art, schritt} der laufenden Folge (Feld folge des Kanals) oder None. Wirft nie."""
    f = k.get('folge') if isinstance(k, dict) else None
    if not isinstance(f, dict):
        return None
    a, sc = f.get('art'), f.get('schritt')
    return {'art': str(a)[:40] if isinstance(a, str) else None, 'schritt': sc if isinstance(sc, int) and not isinstance(sc, bool) else None}


def geraet_meldung(k):   # GERAETE_FOLGE_V1
    """Kanal -> {text, um} der letzten Meldung (Feld meldung: {text, um|zeit}) oder None. um bleibt, wie der Kanal es schreibt (Text oder Zahl). Wirft nie."""
    m = k.get('meldung') if isinstance(k, dict) else None
    if not isinstance(m, dict) or not isinstance(m.get('text'), str) or not m['text'].strip():
        return None
    um = m.get('um', m.get('zeit'))
    um = um if isinstance(um, str) or (_basis_zahl(um) is not None) else None
    return {'text': m['text'][:MELDUNG_TEXT_MAX], 'um': um[:40] if isinstance(um, str) else um}


def satz_werte(k):   # SATZ_WERT_V1
    """Kanal -> {entity: {state | attributes}} fuer geraet_satz.satz(geraet, werte): die eingestellten Werte, mit denen der Treiber zuletzt rechnete (basis/treiber_geraet.py satz_werte);
    {} ohne dieses Feld (Kanal von vor dem Einspielen, HA unlesbar): dann nennt der Satz wie bisher die Vorgaben. Wirft nie."""
    w = k.get('satz_werte') if isinstance(k, dict) else None
    return dict((e, x) for e, x in w.items() if isinstance(e, str) and isinstance(x, dict)) if isinstance(w, dict) else {}


def geraet_formel(k):   # PROBE_V1
    """Kanal -> {start, stop, freigabe} je Bool oder None (Teil wie motor/waechter.py formel_bool: dict wert|an|ergebnis, Liste [Bool, ...], Bool);
    None, wenn der Kanal keine Formel traegt. Wirft nie."""
    f = k.get('formel') if isinstance(k, dict) else None
    if not isinstance(f, dict):
        return None

    def b_(v):
        if isinstance(v, dict):
            v = next((v[x] for x in ('wert', 'an', 'ergebnis') if x in v), None)
        elif isinstance(v, (list, tuple)) and v:
            v = v[0]
        return v if isinstance(v, bool) else None
    return {'start': b_(f.get('start')), 'stop': b_(f.get('stop', f.get('stopp'))), 'freigabe': b_(f.get('freigabe'))}


def probe_lesen(ort):   # PROBE_V1
    """-> {stellweg: Eintrag} aus ~/motor/probe.json; {} wenn sie fehlt, kaputt (auch Verweis, zu gross) oder fremd ist. Wirft nie."""
    try:
        d, g = _schutz_json(os.path.join(ort, PROBE_DATEI))
        sws = d.get('stellwege') if isinstance(d, dict) and d.get('fassung') == PROBE_FASSUNG else None
        return dict((n, e) for n, e in sws.items() if isinstance(e, dict)) if isinstance(sws, dict) else {}
    except Exception:   # noqa: BLE001
        return {}


ADRESSE_RAUS = True   # ADRESSE_RAUS_V1 (Paket 24, ZP 11): zustand.json und der Protokoll-Export ohne evcc-Adresse; die Antwort /api/v1/zustand behaelt sie (der Waechter in HA braucht sie). Rueckweg: sed -i 's/^ADRESSE_RAUS = True/ADRESSE_RAUS = False/' motor/motor.py


def ohne_adressen(d):
    """ADRESSE_RAUS_V1: Kopie des Zustands ohne url in evcc_waerme und evcc_rahmen (RAHMEN_WAECHTER_V1) je Stellweg. Rein."""
    if not isinstance(d, dict) or not any(isinstance(d.get(f_), dict) for f_ in ('evcc_waerme', 'evcc_rahmen')):
        return d
    d = dict(d)
    for f_ in ('evcc_waerme', 'evcc_rahmen'):
        if isinstance(d.get(f_), dict):
            d[f_] = {k: ({k2: v2 for k2, v2 in v.items() if k2 != 'url'} if isinstance(v, dict) else v) for k, v in d[f_].items()}
    return d


def probe_art(G):   # PROBE_V1: wie basis/treiber_geraet.py probe_art
    """Geraete-Block -> 'wp' | 'schalter' | 'zahl' | None"""
    sch = G.get('schalten') if isinstance(G, dict) and isinstance(G.get('schalten'), dict) else {}
    z = G.get('ziel') if isinstance(G, dict) and isinstance(G.get('ziel'), dict) else {}
    if sch.get('profil'):
        return 'wp' if z.get('art') == 'speicher' and z.get('regel') in PROBE_WP_REGELN else None
    if sch.get('art') in ('betriebsart', 'leistung'):   # BETRIEBSART_V1: Probe wie am Schalter, Stufe = Betriebsart; LEISTUNG_V1: eine Stufe, kleine Leistung (LS_PROBE_W)
        return 'schalter'
    return sch.get('art') if sch.get('art') in ('schalter', 'zahl') else None


def post_v16():   # MOTOR_V16: die neuen POST-Pfade, je an ihrem Schalter
    return tuple(p_ for p_, an_ in ((STANDORT_PFAD, STANDORT_APP), (STELLWEG_TEST_PFAD, STELLWEG_TEST_APP), (ANMELDUNG_PFAD, ANMELDUNG),
                                    (UEBERNEHMEN_PFAD, UEBERNAHME_APP), (ZUGANG_PFAD, ZUGANG_APP), (LERNEN_PFAD, LERNEN_POST), (NACHSEHEN_PFAD, GLEICH)) if an_)   # LERNKARTE_V1; UEBERNAHME_APP_V1; ZUGANG_APP_V1


ZURUECK_SATZ = {'offen': 'Sie stellt das Ger\u00e4t gerade auf den Stand von vorher zur\u00fcck', 'ok': 'Das Ger\u00e4t steht wieder wie vorher',   # RUECKSTELL_V1
                'nie': 'Zur\u00fcckstellen gescheitert, bitte am Ger\u00e4t nachsehen'}
TEST_UNTERBROCHEN = 'Motor neu gestartet w\u00e4hrend des Tests'


def dauer_dazu(x):   # LAUF_DAUER_V1: (min, Programm, gemessen) -> was die Anmeldung davon traegt
    return dict({'dauer_min': x[0]}, **({'dauer_fuer': x[1]} if isinstance(x[1], str) else {})) if x[0] else {}


def _test_starten(cmd, env, log_):   # STELLWEG_TEST_APP_V1: eigener Prozess (eigene Sitzung), Ausgabe ins Protokoll
    with open(log_, 'w', encoding='utf-8') as f:
        return subprocess.Popen(cmd, env=env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, close_fds=True)


def bytes_atomar(pfad, b):   # STANDORT_APP_V1: wie schutz_atomar, aber fertige Bytes (overlay_bytes von basis.anlage)
    o = os.path.dirname(pfad)
    fd, tmp = tempfile.mkstemp(prefix='.' + os.path.basename(pfad) + '.', suffix='.neu', dir=o)
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, 'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def overlay_lesen(ad):   # STANDORT_APP_V1
    """-> (overlay dict | None, Grund) aus ANLAGE_DIR/anlage_app.json: (None, '') fehlt; (None, Grund) kaputt (Verweis, zu gross, kein JSON, fremde
    Fassung, Form). Wirft nie."""
    p = os.path.join(ad, OVERLAY_DATEI)
    try:
        if os.path.islink(p):
            return None, 'anlage_app.json ist ein Verweis'
        try:
            st_ = os.stat(p)
        except FileNotFoundError:
            return None, ''
        if not stat.S_ISREG(st_.st_mode) or st_.st_size > OVERLAY_MAX:
            return None, 'anlage_app.json ist keine Datei bis %d Bytes' % OVERLAY_MAX
        with open(p, 'rb') as f:
            d = json.loads(f.read(OVERLAY_MAX + 1).decode('utf-8'))
    except Exception as x:   # noqa: BLE001
        return None, 'anlage_app.json unlesbar (%s)' % type(x).__name__
    if not isinstance(d, dict) or d.get('fassung') != OVERLAY_FASSUNG:
        return None, 'anlage_app.json: Fassung nicht %s' % OVERLAY_FASSUNG
    for k_, t_ in (('dinge_dazu', list), ('stellwege', dict), ('ziele', dict), ('einstellungen', dict), ('rollen', dict), ('kennwerte', dict), ('normierung', dict), ('antworten', dict)):   # VERBRAUCH_FRAGE_V1: antworten; ROLLEN_NORM_V1: normierung; ROLLEN_APP_V1: rollen; KENNWERTE_APP_V1
        if k_ in d and not isinstance(d[k_], t_):
            return None, 'anlage_app.json: %s hat die falsche Form' % k_
    return d, ''


GERAET_AN = True   # GERAET_AN_V1 (MOTOR_V37): ein Geraet der App haengt sich an ein vorhandenes, gemessenes Ding der Basis (geraet_uebernehmen mit an: true); GET standort nennt sie unter geraete_da


def overlay_ids(ov):   # STANDORT_APP_V1: die ids der Geraete des Overlays
    return {x.get('id') for x in (ov or {}).get('dinge_dazu') or [] if isinstance(x, dict) and isinstance(x.get('id'), str)}


def block_md5(b):
    """NACHEINANDER_V1 (rein): die Kennung eines Blocks geraet (oder None) -- geraet_flow.block_md5 der Integration rechnet genauso."""
    return hashlib.md5(json.dumps(b, sort_keys=True, ensure_ascii=True).encode()).hexdigest() if isinstance(b, dict) else None


def schalt_gleich(a, b):
    """TEST_BLEIBT_V1 (rein): zwei Bloecke geraet, die gleich schalten -- sie unterscheiden sich hoechstens in PLAN_FELDER und PLAN_ZIEL. Jedes andere Feld, auch ein unbekanntes: nein."""
    if not isinstance(a, dict) or not isinstance(b, dict):
        return False
    ohne = lambda g: {k: {x: y for x, y in v.items() if x not in PLAN_ZIEL} if k == 'ziel' and isinstance(v, dict) else v for k, v in g.items() if k not in PLAN_FELDER}
    return block_md5(ohne(a)) == block_md5(ohne(b))


def name_lesbar(i):
    """NAME_LESBAR_V1 (rein): die Kennung eines Geraets ohne Namen -> lesbar: 'aquarium_leistung' ist 'Aquarium'."""
    w = [x for x in re.split(r'[^a-z0-9]+', str(i).lower()) if x]
    while len(w) > 1 and w[-1] in ('w', 'leistung', 'power', 'watt', 'verbrauch'):
        w.pop()
    return ' '.join(w).capitalize() or str(i)


def app_id(name, belegt):   # STANDORT_APP_V1: wie geraet_flow.geraet_id der Integration (der Assistent bildet dieselbe id)
    s_ = ''.join(APP_UML.get(c, c) for c in str(name or '').lower())
    s_ = re.sub(r'[^a-z0-9]+', '_', s_).strip('_')[:40].strip('_') or 'geraet'
    if s_ not in belegt:
        return s_
    for n_ in range(2, 100):
        x_ = '%s_%d' % (s_[:37], n_)
        if x_ not in belegt:
            return x_
    return s_[:34] + '_neu'


def erkannt_sperre_lesen(ort):   # ERKANNT_BLEIBT_V1 -> {stellweg: Zeit}; fehlt oder unlesbar: leer. Wirft nie.
    try:
        with open(os.path.join(ort, ERKANNT_SPERRE_DATEI), encoding='utf-8') as f:
            d = json.load(f)['stellwege']
        return {str(k): float(v) for k, v in d.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v <= time.time() + 60}   # ging die Uhr vor: nie eine Sperre in der Zukunft
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def anmeldung_lesen(ort):   # ANMELDUNG_V1
    """-> {stellweg: Eintrag} aus ~/motor/anmeldung.json; {} wenn sie fehlt, kaputt oder fremd ist. Wirft nie."""
    try:
        d, g = _schutz_json(os.path.join(ort, ANMELDUNG_DATEI))
        sws = d.get('stellwege') if isinstance(d, dict) and d.get('fassung') == ANMELDUNG_FASSUNG else None
        return dict((n, e) for n, e in sws.items() if isinstance(e, dict)) if isinstance(sws, dict) else {}
    except Exception:   # noqa: BLE001
        return {}


def _iso_zeit(v):   # ANMELDUNG_V1: iso mit Zeitzone -> epoch, sonst None
    try:
        t = dt.datetime.fromisoformat(v) if isinstance(v, str) else None
        return t.timestamp() if t is not None and t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def frist_satz(e, k):   # FRIST_SATZ_V1: warum die Frist der Anmeldung e weiterrueckte -- nur, solange der Kanal k auf genau diese Frist wartet, sonst ''
    m = k.get('einmal') if isinstance(k, dict) and isinstance(k.get('einmal'), dict) else {}
    f, s, b = [_iso_zeit((x or {}).get(n)) for x, n in ((e, 'frist'), (e, 'frist_statt'), (m, 'fertig_bis'))]
    if m.get('phase') != 'wartet' or f is None or s is None or b is None or abs(b - f) >= 60:
        return ''
    return '; bis %s Uhr war nicht mehr zu schaffen, darum bis %s Uhr' % tuple(dt.datetime.fromtimestamp(x).strftime('%H:%M') for x in (s, f))


def anmeldung_fertig(e, k):   # ANMELDUNG_V1
    """meldet der Kanal k (dict) den Lauf dieser Anmeldung e als fertig? einmal.phase 'fertig' UND (einmal.start >= seit ODER -- ohne start --
    Kanal-Stand >= seit + ANMELDUNG_FERTIG_NACH_S): ein 'fertig' des vorigen Laufs loescht eine neue Anmeldung nie."""
    m = k.get('einmal') if isinstance(k, dict) else None
    if not isinstance(m, dict) or m.get('phase') != 'fertig' or not isinstance(e, dict):
        return False
    seit = _iso_zeit(e.get('seit'))
    if seit is None:
        return True
    st = _iso_zeit(m.get('start'))
    if st is not None:
        return st >= seit
    sd = _iso_zeit(k.get('stand'))
    return sd is not None and sd >= seit + ANMELDUNG_FERTIG_NACH_S


def anmeldung_abgelaufen(e, jetzt):   # ANMELDUNG_ABLAUF_V1
    """-> Grund (Text), wenn die Anmeldung e abgelaufen ist (fertig_bis + 6 h vorbei; ohne fertig_bis seit + 24 h + 6 h; seit unlesbar: sofort),
    sonst None. Wirft nie."""
    if not isinstance(e, dict):
        return 'Anmeldung unlesbar'
    fb, seit = _iso_zeit(e.get('fertig_bis')), _iso_zeit(e.get('seit'))
    if fb is None and seit is None:
        return 'Anmeldung ohne lesbare Zeit'
    bis = (fb if fb is not None else seit + ANMELDUNG_OHNE_BIS_H * 3600) + ANMELDUNG_ABLAUF_H * 3600
    if jetzt <= bis:
        return None
    return ('abgelaufen: %d h nach %s ohne Meldung fertig' % (ANMELDUNG_ABLAUF_H, 'fertig_bis' if fb is not None else 'dem sp\u00e4testen Ende (seit + %d h)' % ANMELDUNG_OHNE_BIS_H))


PLATZHALTER_RE = re.compile(r'\$(kontakt(?::[a-z0-9_]+)?|rolle:[a-z0-9_]+\.[a-z0-9_]+)')   # PROFIL_SCHUTZ_FELDER_V1: wie basis.anlage (ohne $fremd_aus)


def geraet_platzhalter(A, gid, pid):   # PROFIL_SCHUTZ_FELDER_V1
    """basis.anlage A, Geraet gid, Profil pid -> {Platzhalter: entity} fuer jeden $kontakt[:id]/$rolle:<k> im Katalog-Profil; {} ohne Profil;
    None, wenn einer nicht aufloesbar ist (dann stellt die Integration nichts). Wirft nie."""
    if not isinstance(pid, str) or not pid:
        return {}
    try:
        P = (A.katalog().get('geraete_profile') or {}).get(pid)
        if not isinstance(P, dict):
            return None
        G = A.geraet(gid)
        K = [k for k in ((G.get('schalten') or {}).get('kontakte') or []) if isinstance(k, dict)]
        out = {}
        for m in sorted(set(m_.group(0) for m_ in PLATZHALTER_RE.finditer(json.dumps({k_: P.get(k_) for k_ in ('ein', 'aus', 'halten')})))):
            if m.startswith('$kontakt'):
                k = next((k for k in K if m == '$kontakt' or k.get('id') == m[9:]), None)
                e = k.get('entity') if k else None
            else:
                e = A.ent(m[7:])
            if not isinstance(e, str) or not re.match(r'^[a-z_]+\.[a-z0-9_]+$', e):
                return None
            out[m] = e
        return out
    except Exception:   # noqa: BLE001
        return None


def geraet_wort(k, alter):   # GERAETE_ZUSTAND_V1
    """Kanal (dict oder None) + Alter in s -> ein Wort aus GERAET_WORTE. Fehler: kein/alter Kanal oder Status FEHLER; sonst das Wort des Kanals,
    sonst aus der Stufe (> 0 laeuft, sonst aus)."""
    if not isinstance(k, dict) or alter is None or not -60 <= alter <= GERAET_KANAL_ALT_S or str(k.get('status') or '').startswith('FEHLER'):
        return GERAET_WORTE[4]
    if k.get('wort') in GERAET_WORTE:
        return k['wort']
    st = k.get('stufe')
    return GERAET_WORTE[0] if isinstance(st, int) and not isinstance(st, bool) and st > 0 else GERAET_WORTE[3]


def steller_heim(home):   # MARKER_V1
    """MARKER_V1: wo die Manager ihre Marker, Freigaben, Kanaele und Test-Dateien haben (Umgebung MOTOR_STELLER_HOME, sonst HOME des Motors)."""
    h = os.environ.get(MARKER_UMGEBUNG) or ''   # MARKER_V1
    return h if os.path.isabs(h) else home   # MARKER_V1: nur ein absoluter Pfad gilt


def _marker_seit(p):   # MARKER_V1: mtime als ISO (lstat: ein Verweis zaehlt selbst)
    try:   # MARKER_V1
        return jetzt_iso(os.lstat(p).st_mtime)   # MARKER_V1
    except OSError:   # MARKER_V1
        return None   # MARKER_V1


def marker_test(pfad, stellweg, jetzt):   # MARKER_V1
    """MARKER_V1: test.json nach den Regeln von ecoflow_ost_manager.test_sperre -> {liegt, gilt, bis, grund}. Wirft nie."""
    t = {'liegt': os.path.lexists(pfad), 'gilt': False, 'bis': None, 'grund': None}   # MARKER_V1
    if not t['liegt']:   # MARKER_V1
        return t   # MARKER_V1
    try:   # MARKER_V1
        with open(pfad, 'rb') as f:   # MARKER_V1
            b = f.read(SCHUTZ_MAX_BYTES + 1)   # MARKER_V1
        if len(b) > SCHUTZ_MAX_BYTES:   # MARKER_V1
            raise ValueError('zu gross')   # MARKER_V1
        o = json.loads(b.decode('utf-8'))   # MARKER_V1
        if not isinstance(o, dict):   # MARKER_V1
            t['grund'] = 'kein Objekt'; return t   # MARKER_V1
        if o.get('fassung') != TEST_FASSUNG:   # MARKER_V1
            t['grund'] = 'fremde Fassung'; return t   # MARKER_V1
        if o.get('stellweg') != stellweg:   # MARKER_V1
            t['grund'] = 'falscher Stellweg'; return t   # MARKER_V1
        if not isinstance(o.get('bis'), str):   # MARKER_V1
            t['grund'] = 'bis fehlt oder ist kein Text'; return t   # MARKER_V1
        bis = dt.datetime.fromisoformat(o['bis'])   # MARKER_V1
        if bis.tzinfo is None or bis.utcoffset() is None:   # MARKER_V1
            t['grund'] = 'bis ohne Zeitzone'; return t   # MARKER_V1
        t['bis'] = bis.astimezone().isoformat(timespec='seconds')   # MARKER_V1
        rest = bis.timestamp() - jetzt   # MARKER_V1
        if rest <= 0:   # MARKER_V1
            t['grund'] = 'abgelaufen'; return t   # MARKER_V1
        if rest > MARKER_TEST_MAX_S:   # MARKER_V1
            t['grund'] = 'mehr als %d min voraus' % (MARKER_TEST_MAX_S // 60); return t   # MARKER_V1
        t['gilt'], t['grund'] = True, 'Stellweg-Test laeuft bis %s' % t['bis'][11:16]   # MARKER_V1
    except Exception as e:   # MARKER_V1
        t['gilt'], t['grund'] = False, 'unlesbar (%s)' % type(e).__name__   # MARKER_V1
    return t   # MARKER_V1


def marker_lesen(sh, jetzt):   # MARKER_V1
    """MARKER_V1: -> {fassung, stellwege: {s: {marker, marker_seit, freigabe, freigabe_seit, test, hindernis, grund}}} fuer die Stellwege
    aus FREIGABE, gelesen unter dem Steller-Heim sh. Wirft nie; ein Fehler je Stellweg -> hindernis true ('nicht lesbar')."""
    out = {}   # MARKER_V1
    for s in sorted(FREIGABE):   # MARKER_V1
        try:   # MARKER_V1
            pm = os.path.join(sh, 'treiber', s, 'SCHARF_OK')   # MARKER_V1
            e = {'marker': os.path.lexists(pm), 'marker_seit': None, 'freigabe': None, 'freigabe_seit': None}   # MARKER_V1
            if e['marker']:   # MARKER_V1
                e['marker_seit'] = _marker_seit(pm)   # MARKER_V1
            if FREIGABE[s]:   # MARKER_V1
                pf = os.path.join(sh, FREIGABE[s])   # MARKER_V1
                e['freigabe'] = os.path.lexists(pf)   # MARKER_V1
                if e['freigabe']:   # MARKER_V1
                    e['freigabe_seit'] = _marker_seit(pf)   # MARKER_V1
            e['test'] = marker_test(os.path.join(sh, 'treiber', s, 'test.json'), s, jetzt)   # MARKER_V1
            g = []   # MARKER_V1
            if e['marker']:   # MARKER_V1
                g.append('Marker da (treiber/%s/SCHARF_OK)' % s)   # MARKER_V1
            if e['freigabe'] is True:   # MARKER_V1
                g.append('Freigabe da (%s)' % FREIGABE[s])   # MARKER_V1
            tt = e['test']   # MARKER_V1
            if tt['gilt']:   # MARKER_V1
                g.append(tt['grund'])   # MARKER_V1
            elif tt['liegt'] and str(tt['grund'] or '').startswith('unlesbar'):   # MARKER_V1
                g.append('Test-Datei %s' % tt['grund'])   # MARKER_V1
            e['hindernis'] = bool(g)   # MARKER_V1
            e['grund'] = '; '.join(g) if g else 'kein Marker, keine Freigabe, kein Stellweg-Test'   # MARKER_V1
        except Exception as x:   # MARKER_V1
            e = {'marker': None, 'marker_seit': None, 'freigabe': None, 'freigabe_seit': None,   # MARKER_V1
                 'test': {'liegt': None, 'gilt': None, 'bis': None, 'grund': None}, 'hindernis': True,   # MARKER_V1
                 'grund': 'nicht lesbar: %s' % str(x)[:100]}   # MARKER_V1
        out[s] = e   # MARKER_V1
    return {'fassung': MARKER_FASSUNG, 'stellwege': out}   # MARKER_V1
PORT_VORGABE = 8770
FENSTER_JOURNAL_S = 90          # ein Start um T steht spaetestens T+60 s im Journal; geurteilt wird bei T+60+90 s
FENSTER_DATEI_MAX_S = 3600      # Datei-Beleg: Fenster bis zum naechsten Start, hoechstens 1 h (+ 60 s)
BEHALTE_TAGE = 30
FEHLER_MAX = 20
ABWEICH_MAX = 20
QUELLE_WARTE_S = 600            # Journal/syslog lesbar, aber 10 min kein Start dieser Crontab darin -> naechste Quelle (Dateien)
QUELLE_FEHL_MAX = 10            # so viele Runden in Folge unlesbar -> Dateien
RUNDEN_FEHLER_MAX = 5           # so viele Runden in Folge mit Ausnahme -> Prozess endet mit rc 1 (systemd startet neu)
SPAET_MAX_S = 120               # FUEHRT_V1: so lange nach der Minute startet der Motor einen Takt noch (Runde verspaetet), danach nicht mehr
HAENGT_AB = 3                   # FUEHRT_V1: so viele ausgelassene Starts in Folge (der Takt laeuft noch) -> WARNUNG
LEER_MARKE = 'crontab_leer_um.txt'   # FUEHRT_V1: --uebernehmen schreibt hierher (~/motor/lauf/), wann die Crontab leer war
DROPIN = '/etc/systemd/system/motor.service.d/fuehrt.conf'
DROPIN_TEXT = ('# FUEHRT_V1 (motor.py --uebernehmen): der Motor startet die Takte; ein Stopp oder Neustart des Motors laesst laufende Takte\n'
               '# zu Ende laufen (wie cron), und der Dienst kommt immer wieder.\n'
               '[Unit]\nStartLimitIntervalSec=0\n\n[Service]\nKillMode=process\nRestart=always\nRestartSec=10\n')
LEER_TEXT = ('# FUEHRT_V1: die Takte startet der Motor (~/motor/takte.txt, motor.py --dienst). Diese Crontab bleibt ohne Zeilen --\n'
             '# eine Zeile hier liesse cron UND den Motor starten; der Motor startet dann nichts mehr (WARNUNG).\n'
             '# Rueckweg: crontab ~/motor/crontab_vor_<name>.txt (bzw. ein --zurueck <name>)\n')


def jetzt_iso(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t).astimezone().isoformat(timespec='seconds')


def md5_text(s):
    return hashlib.md5(s.encode('utf-8')).hexdigest()


# ---------------------------------------------------------------- Crontab -> Takt-Liste
MAKRO = {'@yearly': '0 0 1 1 *', '@annually': '0 0 1 1 *', '@monthly': '0 0 1 * *', '@weekly': '0 0 * * 0',
         '@daily': '0 0 * * *', '@midnight': '0 0 * * *', '@hourly': '0 * * * *'}
GRENZEN = ((0, 59), (0, 23), (1, 31), (1, 12), (0, 7))
NAMEN = ({}, {}, {}, {n: i + 1 for i, n in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())},
         {n: i for i, n in enumerate('sun mon tue wed thu fri sat'.split())})
ENV_ZEILE = re.compile(r'^\s*[A-Za-z_][A-Za-z0-9_]*\s*=')
ZEILE = re.compile(r'^\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.*?)\s*$')


def _zahl(s, i):
    s = s.lower()
    if s in NAMEN[i]:
        return NAMEN[i][s]
    if not re.match(r'^[0-9]+$', s):
        raise ValueError('kein Wert: %r' % s)
    return int(s)


def feld(text, i):
    """ein Crontab-Feld -> Menge der Werte (vixie cron: *, a, a-b, */n, a-b/n, a/n = a-max/n, Listen, Namen)."""
    lo, hi = GRENZEN[i]
    out = set()
    for teil in text.split(','):
        schritt, mit_schritt = 1, False
        if '/' in teil:
            teil, s = teil.split('/', 1)
            schritt, mit_schritt = int(s), True
            if schritt < 1:
                raise ValueError('Schritt < 1')
        if teil == '*':
            a, b = lo, hi
        elif '-' in teil:
            x, y = teil.split('-', 1)
            a, b = _zahl(x, i), _zahl(y, i)
        else:
            a = _zahl(teil, i)
            b = hi if mit_schritt else a
        if a < lo or b > hi or a > b:
            raise ValueError('ausserhalb %d-%d: %s' % (lo, hi, text))
        out.update(range(a, b + 1, schritt))
    if i == 4 and 7 in out:
        out.discard(7)
        out.add(0)
    return out


def kurz(befehl):
    """Anzeige: Skriptname und die Schalter dahinter ohne --cron/--apply/--scharf. Nie Grundlage einer Entscheidung."""
    w = befehl.replace(';', ' ; ').split()
    for k, x in enumerate(w):
        if x.endswith('.py'):
            n = os.path.basename(x)[:-3]
            sch = []
            for y in w[k + 1:]:
                if not y.startswith('--'):
                    break
                if y not in ('--cron', '--apply', '--scharf'):
                    sch.append(y)
            return ' '.join([n] + sch)
    return w[0] if w else '?'


def _pfad(p, home):
    p = p.strip('"\'')
    if p.startswith('~/'):
        return os.path.join(home, p[2:])
    for v in ('$HOME/', '${HOME}/'):
        if p.startswith(v):
            return os.path.join(home, p[len(v):])
    return p


def belege(befehl, home):
    """-> [{art: puls|log, pfad}] aus den Umleitungen der Zeile (echo $? > X = Puls; >> X, 2>> X, > X = Log; /dev/null nie)."""
    out, gesehen = [], set()
    for m in re.finditer(r'echo\s+\$\?\s*>\s*(\S+)', befehl):
        p = _pfad(m.group(1), home)
        if p not in gesehen:
            gesehen.add(p)
            out.append({'art': 'puls', 'pfad': p})
    rest = re.sub(r'echo\s+\$\?\s*>\s*\S+', ' ', befehl)
    for m in re.finditer(r'(?:^|[\s;])(?:[12])?>>?\s*([^\s&;|]+)', rest):
        p = _pfad(m.group(1), home)
        if p == '/dev/null' or p.startswith('&') or p in gesehen:
            continue
        gesehen.add(p)
        out.append({'art': 'log', 'pfad': p})
    return out


def takt_aus_zeile(z, home):
    """-> Takt-dict, None (Kommentar, leer, Umgebung) oder ValueError (kaputte Zeile)."""
    s = z.strip()
    if not s or s.startswith('#') or ENV_ZEILE.match(s):
        return None
    if s.startswith('@'):
        teile = s.split(None, 1)
        mak = teile[0].lower()
        befehl = teile[1].strip() if len(teile) > 1 else ''
        if mak == '@reboot':
            return {'id': md5_text('@reboot ' + befehl)[:8], 'plan': '@reboot', 'befehl': befehl, 'kurz': kurz(befehl),
                    'belege': belege(befehl, home), 'nie': True}
        if mak not in MAKRO:
            raise ValueError('unbekanntes Makro %s' % mak)
        f = MAKRO[mak].split()
        plan = mak
    else:
        m = ZEILE.match(s)
        if not m:
            raise ValueError('keine Crontab-Zeile')
        f = list(m.groups()[:5])
        befehl = m.group(6)
        plan = ' '.join(f)
    if not befehl:
        raise ValueError('ohne Befehl')
    mengen = [feld(f[i], i) for i in range(5)]
    return {'id': md5_text(plan + ' ' + befehl)[:8], 'plan': plan, 'befehl': befehl, 'kurz': kurz(befehl),
            'belege': belege(befehl, home), 'nie': False,
            '_m': mengen[0], '_h': mengen[1], '_dom': mengen[2], '_mon': mengen[3], '_dow': mengen[4],
            '_dom_stern': f[2].startswith('*'), '_dow_stern': f[4].startswith('*'),
            '_fest': not (f[0].startswith('*') or f[1].startswith('*'))}   # FUEHRT_V1: wie vixie-cron (Zeitumstellung)


def takte_aus_crontab(text, home):
    """-> (takte, fehler[]) -- eine kaputte Zeile kostet nur sich selbst (steht in fehler), nie die Liste. FUEHRT_V1: Zeilen NAME=wert
    gelten wie bei cron fuer die Zeilen danach (je Takt 'env')."""
    takte, fehl, umg = [], [], {}
    for nr, z in enumerate(text.splitlines(), 1):
        if ENV_ZEILE.match(z) and not z.strip().startswith('#'):
            k, v = z.split('=', 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
                v = v[1:-1]
            umg[k.strip()] = v
            continue
        try:
            t = takt_aus_zeile(z, home)
        except (ValueError, IndexError) as e:
            fehl.append('Crontab-Zeile %d unlesbar: %s' % (nr, e))
            continue
        if t:
            t['zeile'] = nr
            t['env'] = dict(umg)
            takte.append(t)
    return takte, fehl


def prozent(befehl):
    """FUEHRT_V1, wie cron: ein ungeschuetztes % beendet den Befehl, der Rest ist die Eingabe (jedes weitere % = Zeilenumbruch);
    \\% steht fuer ein %. -> (befehl, eingabe oder None)"""
    out, i = [], 0
    while i < len(befehl):
        c = befehl[i]
        if c == '\\' and befehl[i + 1:i + 2] == '%':
            out.append('%')
            i += 2
            continue
        if c == '%':
            rest = befehl[i + 1:]
            ein = re.sub(r'(?<!\\)%', '\n', rest).replace('\\%', '%')
            return ''.join(out), ein + '\n'
        out.append(c)
        i += 1
    return ''.join(out), None


def _kv_datei(p):
    out = {}
    try:
        with open(p, encoding='utf-8', errors='replace') as f:
            for z in f:
                z = z.strip()
                if not z or z.startswith('#') or '=' not in z:
                    continue
                if z.startswith('export '):
                    z = z[7:]
                k, v = z.split('=', 1)
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
                    v = v[1:-1]
                if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', k.strip()):
                    out[k.strip()] = v
    except OSError:
        pass
    return out


def cron_umgebung(home, extra=None, dateien=('/etc/default/locale',)):
    """FUEHRT_V1: die Umgebung, die cron einem Takt gibt (Debian: HOME, LOGNAME, SHELL=/bin/sh, PATH=/usr/bin:/bin; die Sprache aus
    /etc/default/locale), dazu die Zeilen NAME=wert der Takt-Liste. Nichts aus der Umgebung des Motors (systemd)."""
    try:
        import pwd
        nm = pwd.getpwuid(os.getuid()).pw_name
    except (ImportError, KeyError):
        nm = 'root'
    env = {}
    for p in dateien:
        env.update({k: v for k, v in _kv_datei(p).items() if k.startswith('LANG') or k.startswith('LC_')})
    env.update({'HOME': home, 'LOGNAME': nm, 'SHELL': '/bin/sh', 'PATH': '/usr/bin:/bin'})   # USER setzt Debian-cron nicht
    env.update(extra or {})
    return env


def starte_takt(t, home):
    """FUEHRT_V1: ein Takt wie cron -- /bin/sh -c im Heimordner, eigene Sitzung (ein Stopp des Motors trifft ihn nicht), Ausgabe verworfen."""
    cmd, ein = prozent(t['befehl'])
    p = subprocess.Popen(['/bin/sh', '-c', cmd], cwd=home, env=cron_umgebung(home, t.get('env')), close_fds=True, start_new_session=True,
                         stdin=subprocess.PIPE if ein is not None else subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if ein is not None:
        try:
            p.stdin.write(ein.encode('utf-8'))
            p.stdin.close()
        except OSError:
            pass
    return p


def crontab_jobs(text):
    """Zahl der Takt-Zeilen einer Crontab (Kommentare, Leerzeilen, NAME=wert zaehlen nicht; eine kaputte Zeile zaehlt -- cron
    koennte sie anders lesen)."""
    t, f = takte_aus_crontab(text, '/')
    return len(t) + len(f)


def trifft(t, d):
    """startet cron diesen Takt in der Minute d (datetime, Ortszeit)?"""
    if t.get('nie') or d.minute not in t['_m'] or d.hour not in t['_h'] or d.month not in t['_mon']:
        return False
    dom_ok = d.day in t['_dom']
    dow_ok = (d.isoweekday() % 7) in t['_dow']
    if t['_dom_stern'] or t['_dow_stern']:
        return dom_ok and dow_ok
    return dom_ok or dow_ok


def naechster(t, nach):
    """erste Minute > nach (datetime, Ortszeit, naiv), in der der Takt startet; None fuer @reboot oder > 400 Tage."""
    if t.get('nie'):
        return None
    tag = nach.replace(hour=0, minute=0, second=0, microsecond=0)
    for k in range(401):
        d0 = tag + dt.timedelta(days=k)
        probe = d0.replace(hour=0, minute=0)
        if probe.month not in t['_mon']:
            continue
        dom_ok = probe.day in t['_dom']
        dow_ok = (probe.isoweekday() % 7) in t['_dow']
        if not ((dom_ok and dow_ok) if (t['_dom_stern'] or t['_dow_stern']) else (dom_ok or dow_ok)):
            continue
        for h in sorted(t['_h']):
            for m in sorted(t['_m']):
                c = d0.replace(hour=h, minute=m)
                if c > nach:
                    return c
    return None


def takt_oeffentlich(t, jetzt=None):
    n = naechster(t, jetzt or dt.datetime.now())
    return {'id': t['id'], 'plan': t['plan'], 'befehl': t['befehl'], 'kurz': t['kurz'], 'belege': t['belege'],
            'naechster_start': n.astimezone().isoformat(timespec='seconds') if n else None}


# ---------------------------------------------------------------- Quellen der tatsaechlichen Starts
CMD = re.compile(r'\((\S+)\) CMD \((.*)\)\s*$')
MONATE = {n: i + 1 for i, n in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}


def norm(b):
    return ' '.join(b.split())


def journal_starts(seit, bis=None, lauf=None):
    """-> [(epoch, user, befehl)] aus journalctl (Kennung CRON/cron) oder None, wenn journalctl fehlt/scheitert."""
    lauf = lauf or subprocess.run
    cmd = ['journalctl', '-t', 'CRON', '-t', 'cron', '--since', '@%d' % int(seit), '-o', 'json', '--no-pager']
    if bis:
        cmd += ['--until', '@%d' % int(bis)]
    try:
        r = lauf(cmd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    out = []
    for z in r.stdout.splitlines():
        try:
            j = json.loads(z)
        except ValueError:
            continue
        msg = j.get('MESSAGE')
        if isinstance(msg, list):
            msg = bytes(msg).decode('utf-8', 'replace')
        m = CMD.search(msg or '')
        if not m:
            continue
        try:
            t = int(j.get('__REALTIME_TIMESTAMP')) / 1e6
        except (TypeError, ValueError):
            continue
        out.append((t, m.group(1), m.group(2)))
    return out


SYSLOG_ISO = re.compile(r'^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:[+-]\d\d:?\d\d|Z)?)\s')
SYSLOG_ALT = re.compile(r'^([A-Z][a-z]{2})\s+(\d{1,2})\s(\d\d):(\d\d):(\d\d)\s')


def syslog_zeit(z, jahr):
    m = SYSLOG_ISO.match(z)
    if m:
        s = m.group(1).replace('Z', '+00:00')
        d = dt.datetime.fromisoformat(s)
        return d.timestamp() if d.tzinfo else time.mktime(d.timetuple()) + d.microsecond / 1e6
    m = SYSLOG_ALT.match(z)
    if m and m.group(1).lower() in MONATE:
        d = dt.datetime(jahr, MONATE[m.group(1).lower()], int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)))
        return time.mktime(d.timetuple())
    return None


def syslog_starts(text, jahr):
    out = []
    for z in text.splitlines():
        if 'CRON' not in z and 'cron' not in z:
            continue
        m = CMD.search(z)
        if not m:
            continue
        t = syslog_zeit(z, jahr)
        if t is not None:
            out.append((t, m.group(1), m.group(2)))
    return out


SYSLOG_DATEIEN = ('/var/log/cron.log', '/var/log/syslog', '/var/log/messages')


# ---------------------------------------------------------------- Schutz und Schreibweg (SCHREIBWEG_V1)
def schutz_hhmm(s):   # SCHREIBWEG_V1
    try:
        z = dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
        return z.strftime('%H:%M') if z.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def _schutz_json(pfad):   # SCHREIBWEG_V1
    """-> (obj, '') | (None, 'fehlt') | (None, 'kaputt') -- wie basis.treiber._sperre_json (ein Symlink, auch ein toter, ist kaputt)"""
    if os.path.islink(pfad):   # SCHREIBWEG_V1 (Nachbesserung e3212a)
        return None, 'kaputt'
    try:
        with open(pfad, 'rb') as f:
            roh = f.read(SCHUTZ_MAX_BYTES + 1)
    except FileNotFoundError:
        return None, 'fehlt'
    except Exception:
        return None, 'kaputt'
    if len(roh) > SCHUTZ_MAX_BYTES:
        return None, 'kaputt'
    try:
        return json.loads(roh.decode('utf-8')), ''
    except Exception:
        return None, 'kaputt'


def _von_text(v):   # SCHREIBWEG_V1
    return ' '.join(v.split())[:VON_MAX] if isinstance(v, str) and v.strip() else None


def not_aus_lesen(ort):   # SCHREIBWEG_V1
    """-> None (kein Not-Aus) | {seit, von, grund} -- kaputt: seit/von None, grund 'Not-Aus-Datei unlesbar' (aktiv, wie basis.treiber)"""
    n, g = _schutz_json(os.path.join(ort, NOT_AUS_DATEI))
    if g == 'fehlt':
        return None
    hm = schutz_hhmm(n.get('seit')) if isinstance(n, dict) else None
    von = _von_text(n.get('von')) if isinstance(n, dict) else None
    if isinstance(n, dict) and n.get('fassung') == NOT_AUS_FASSUNG and hm and von:
        if n.get('art') == NUR_ZEIGEN:   # NUR_ZEIGEN_V1
            return {'seit': n['seit'], 'von': von, 'grund': 'Not-Aus, nur zeigen seit %s (von %s)' % (hm, von), 'art': NUR_ZEIGEN}
        return {'seit': n['seit'], 'von': von, 'grund': 'Not-Aus seit %s (von %s)' % (hm, von)}
    return {'seit': None, 'von': None, 'grund': 'Not-Aus-Datei unlesbar', 'art': NUR_ZEIGEN}   # im Zweifel das Groessere: auch die Waermepumpe laesst los


def wp_lesen(ort):   # WP_ANHALTEN_V1
    """-> None (keine Datei: die WP folgt dem Plan) | {seit, von, rolle, grund, kaputt} -- wie basis.treiber.wp_anhalten_lesen (sperre_gate W)"""
    n, g = _schutz_json(os.path.join(ort, WP_DATEI))
    if g == 'fehlt':
        return None
    hm = schutz_hhmm(n.get('seit')) if isinstance(n, dict) else None
    von = _von_text(n.get('von')) if isinstance(n, dict) else None
    if isinstance(n, dict) and n.get('fassung') == WP_FASSUNG and hm and von and n.get('rolle') in WP_ROLLEN:
        return {'seit': n['seit'], 'von': von, 'rolle': n['rolle'], 'grund': 'Waermepumpe angehalten (seit %s, von %s)' % (hm, n['rolle']), 'kaputt': False}
    return {'seit': None, 'von': None, 'rolle': None, 'grund': 'Waermepumpe angehalten (Datei unlesbar)', 'kaputt': True}


def _absturz_aus(e):   # ABSTURZ_STELLEN_V1
    """hat der Motor diesen Stellweg selbst nach einem Absturz ausgeschaltet (absturz_sperren)?"""
    return isinstance(e, dict) and e.get('scharf') is False and str(e.get('grund') or '').startswith(ABSTURZ_GRUND)


def scharf_lesen(ort):   # SCHREIBWEG_V1
    """-> {} (Datei fehlt: alle scharf) | {name: Eintrag} | None (kaputt: alle aus, wie basis.treiber)"""
    s, g = _schutz_json(os.path.join(ort, SCHARF_DATEI))
    if g == 'fehlt':
        return {}
    sws = s.get('stellwege') if isinstance(s, dict) and s.get('fassung') == SCHARF_FASSUNG else None
    if not isinstance(sws, dict) or any(not isinstance(e, dict) or not isinstance(e.get('scharf'), bool) for e in sws.values()):
        return None
    return sws


def schluessel_lesen(ort):   # SCHREIBWEG_V1
    """-> der Schluessel (64 Hex) oder None (fehlt, unlesbar, falsche Form). Der Wert geht nie in eine Ausgabe."""
    try:
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'rb') as f:
            roh = f.read(200)
        s = roh.decode('ascii')
    except (OSError, UnicodeDecodeError):
        return None
    return s[:64] if SCHLUESSEL_FORM.match(s) else None


def griffe_heute(M):
    """GRIFFE_HEUTE_V1 (22.12.2026, Pruefer): die Geraete, die die App ueber Einstellungen in Home Assistant stellt, je Platz mit ihren Griffen -> {platz: geraet}. Neu konfigurieren
    zeigt sie vorgewaehlt; ohne sie standen die Felder leer, und zweimal Weiter nahm der Waermepumpe ihren Weg. Rein, wirft nie."""
    aus = {}
    for d in M.get('dinge') or [] if isinstance(M, dict) else []:
        g = d.get('geraet') if isinstance(d, dict) else None
        sch = g.get('schalten') if isinstance(g, dict) else None
        if isinstance(d.get('platz') if isinstance(d, dict) else None, str) and isinstance(sch, dict) and isinstance(sch.get('griffe'), dict):
            aus[d['platz']] = json.loads(json.dumps(g))
    return aus


def weg_aus_entwurf(SE, KAT):
    """WEG_AUS_ENTWURF_V1, rein: traegt der Entwurf die Antworten zum Haus (hb.*), gilt sein Weg der Waerme ganz -- der Kennwert speicher zaehlt an jedem Platz als geaendert
    (kennwerte_geaendert), also bleibt nirgends einer von frueher, weder aus der Basis noch aus der Oberflaeche. Eine falsche Form bleibt, wie sie ist: das Uebernehmen lehnt sie ab."""
    if not isinstance(SE, dict) or not isinstance(SE.get('antworten'), dict) or not any(str(k).startswith('hb.') for k in SE['antworten']):
        return SE
    G = SE.get('kennwerte_geaendert') or {}
    if not isinstance(G, dict) or not all(isinstance(L, list) and all(isinstance(k, str) for k in L) for L in G.values()):
        return SE
    return dict(SE, kennwerte_geaendert=dict(G, **{p: sorted(set(G.get(p) or ()) | {'speicher'}) for p, e in (KAT.get('plaetze') or {}).items()
                                                   if isinstance(e, dict) and 'speicher' in (e.get('kennwerte') or {})}))


def overlay_zurueck(heute, vorher, alles=True):
    """ZURUECK_GANZ_V1, rein: das Overlay von heute und das von vor der letzten Uebernahme (None: keins bekannt) -> das Overlay zum Stand von davor.
    Der Weg der Waerme (Kennwert speicher) und die Antworten zum Haus (hb.*) gelten nur zusammen mit ihrer Basis: heutige fallen, die von davor kommen wieder.
    alles: auch Sensoren, Angaben und Antworten, die das Uebernehmen aus dem Overlay nahm -- wo heute etwas eingetragen ist, gilt das von heute."""
    if not isinstance(heute, dict) and not isinstance(vorher, dict):
        return heute
    H, V = copy.deepcopy(heute if isinstance(heute, dict) else {k: w for k, w in vorher.items() if k in ('fassung', 'stand', 'von')}), copy.deepcopy(vorher) if isinstance(vorher, dict) else {}
    D = lambda x, k: x.get(k) if isinstance(x.get(k), dict) else {}
    haus = lambda k: str(k).startswith('hb.')
    kw = {p: {k: w for k, w in kv.items() if k != 'speicher'} if isinstance(kv, dict) else kv for p, kv in D(H, 'kennwerte').items()}
    for p, kv in D(V, 'kennwerte').items():
        for k, w in kv.items() if isinstance(kv, dict) and isinstance(kw.get(p, {}), dict) else ():
            if k == 'speicher' or alles and k not in kw.get(p, {}):
                kw.setdefault(p, {})[k] = w
    an = {k: w for k, w in D(H, 'antworten').items() if not haus(k)}
    an.update({k: w for k, w in D(V, 'antworten').items() if haus(k) or alles and k not in an})
    neu = {'kennwerte': {p: kv for p, kv in kw.items() if kv}, 'antworten': an}
    if alles:
        neu_r = {k: w for k, w in D(V, 'rollen').items() if k not in D(H, 'rollen')}
        neu['rollen'] = dict(D(H, 'rollen'), **neu_r)
        neu['normierung'] = dict(D(H, 'normierung'), **{k: w for k, w in D(V, 'normierung').items() if k in neu_r})
        neu['ziele'] = dict(D(V, 'ziele'), **D(H, 'ziele'))   # ZIEL_ENTWURF_V1
    for k, w in neu.items():
        if w:
            H[k] = w
        elif k in H and isinstance(H[k], dict):
            del H[k]
    return H


def overlay_ohne_platz(ov, basis, KAT):
    """ZURUECK_GANZ_V1, rein: Sensoren und Angaben zu einem Teil, den diese Basis nicht genau einmal hat, fallen -> (Overlay, was fiel: [(Art, Schluessel)])."""
    if not isinstance(ov, dict):
        return ov, []
    n = {}
    for d in basis.get('dinge') or []:
        if isinstance(d, dict) and isinstance(d.get('platz'), str):
            n[d['platz']] = n.get(d['platz'], 0) + 1
    E, o, weg = KAT.get('eintraege') or {}, copy.deepcopy(ov), []
    ro, kw = (o.get(k) if isinstance(o.get(k), dict) else {} for k in ('rollen', 'kennwerte'))
    for k in sorted(ro):
        p = (E.get(k) or {}).get('platz')
        if p and n.get(p) != 1:
            weg.append(('rollen', k)); del ro[k]
            if isinstance(o.get('normierung'), dict):
                o['normierung'].pop(k, None)
    for p in sorted(kw):
        if p in (KAT.get('plaetze') or {}) and n.get(p) != 1:
            weg += [('kennwerte', p + '.' + k) for k in sorted(kw[p] if isinstance(kw[p], dict) else ())]; del kw[p]
    for k in ('rollen', 'normierung', 'kennwerte'):
        if k in o and o[k] == {}:
            del o[k]
    return o, weg


def richtung_fest(ov, heute, frueher):
    """ZURUECK_GANZ_V1, rein: ein seitdem eingetragener Sensor behaelt sein Vorzeichen, auch wenn der fruehere Stand (frueher) diese Rolle andersherum las als der heutige (heute)."""
    um = lambda S, k: k in (S.get('umkehren') or ()) or bool(isinstance((S.get('normierung') or {}).get(k), dict) and S['normierung'][k].get('umkehren') is True)
    o = copy.deepcopy(ov)
    for k, v in (o.get('rollen') or {}).items() if isinstance(o.get('rollen'), dict) else ():
        f = (o.get('normierung') or {}).get(k)
        if isinstance(v, str) and um(heute, k) != um(frueher, k) and (f is None or isinstance(f, dict) and 'quelle' in f and 'umkehren' not in f):
            o.setdefault('normierung', {})[k] = dict(f or {'quelle': v}, umkehren=um(heute, k))
    return o


def schutz_atomar(pfad, d):   # SCHREIBWEG_V1: tmp + fsync + os.replace, Modus 644
    o = os.path.dirname(pfad)
    fd, tmp = tempfile.mkstemp(prefix='.' + os.path.basename(pfad) + '.', suffix='.neu', dir=o)
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            json.dump(d, f, ensure_ascii=True, indent=1, sort_keys=True)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    try:
        dfd = os.open(o, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass


def test_bestanden(home, name, steller, jetzt):   # SCHREIBWEG_V1
    """der juengste bestandene Stellweg-Test (~/einrichtung/stellweg_test/*.json: Fassung, stellweg, steller, ergebnis 'bestanden', mtime -300 s ..
    30 Tage) -> {'bestanden_am': iso|None, 'gilt_bis': iso|None}"""
    best = _test_best(home, name, steller, jetzt)
    if best is None:
        return {'bestanden_am': None, 'gilt_bis': None}
    am = best[1] if schutz_hhmm(best[1]) else jetzt_iso(best[0])
    return {'bestanden_am': am, 'gilt_bis': jetzt_iso(best[0] + TEST_TAGE * 86400)}


def _test_best(home, name, steller, jetzt):   # SELBSTTEST_GERAETE_V1 (aus test_bestanden): -> (mtime, geprueft_am) des juengsten oder None
    import glob
    best = None
    for q in sorted(glob.glob(os.path.join(home, 'einrichtung', 'stellweg_test', '*.json'))):
        try:
            if os.path.islink(q) or not os.path.isfile(q):
                continue
            mt = os.stat(q).st_mtime
            with open(q, 'rb') as f:
                B = json.loads(f.read(SCHUTZ_MAX_BYTES * 4).decode('utf-8'))
        except (OSError, ValueError):
            continue
        if (isinstance(B, dict) and B.get('fassung') == TEST_FASSUNG and B.get('ergebnis') == 'bestanden' and B.get('stellweg') == name
                and isinstance(steller, str) and B.get('steller') == steller and -TEST_VOR_S <= jetzt - mt <= TEST_TAGE * 86400):
            if best is None or mt > best[0]:
                best = (mt, B.get('geprueft_am'))
    return best


def _laden_versuche(home, jetzt):   # AKKU_EVCC_APP_V1
    """-> (juengste Aussage zum Laden aus dem Netz ueber evcc: bestanden | gescheitert | kann nicht | None, Versuche seitdem ohne Erfolg, mtime des juengsten
    Berichts oder None). Dieselbe Regel wie akku_laden_geprueft in start.py: uebersprungen sagt nichts."""
    import glob
    L = []
    for q in glob.glob(os.path.join(home, 'einrichtung', 'stellweg_test', '*.json')):
        try:
            if os.path.islink(q) or not os.path.isfile(q):
                continue
            mt = os.stat(q).st_mtime
            with open(q, 'rb') as f:
                B = json.loads(f.read(SCHUTZ_MAX_BYTES * 4).decode('utf-8'))
        except (OSError, ValueError):
            continue
        if isinstance(B, dict) and (B.get('fassung'), B.get('stellweg'), B.get('steller')) == (TEST_FASSUNG, 'hausakku', 'evcc') and -TEST_VOR_S <= jetzt - mt <= TEST_TAGE * 86400:
            L.append((mt, str(B.get('laden') or '')))
    L.sort(reverse=True)
    n = 0
    for _mt, w in L:
        if w in ('bestanden', 'kann nicht'):
            break
        n += w == 'gescheitert' or w.startswith('uebersprungen')
    return next((w for _mt, w in L if w in ('bestanden', 'gescheitert', 'kann nicht')), None), n, L[0][0] if L else None


def lernen_lesen(home):   # LERNZUSTAND_V1
    """-> {status, grund, lerner: [{name, status OK|LERNT|AUS|FEHLER, text, n, n_min, quelle, stand}], lauf: letzte Zeile ~/lernen/status.txt}.
    Liest nur. Fehlt eine Datei: status FEHLER mit Grund (die andere wird trotzdem gelesen)."""
    d = {'status': 'OK', 'grund': '', 'lerner': [], 'lauf': None}
    gr = []
    try:
        with open(os.path.join(home, 'modell', 'parameter.json'), encoding='utf-8') as f:
            p = json.load(f)
        par = p.get('parameter') if isinstance(p, dict) else None
        if not isinstance(par, dict):
            raise ValueError('ohne Feld parameter')
        for name, v in par.items():
            v = v if isinstance(v, dict) else {}
            st = str(v.get('status') or '')
            n, n_min = (v.get('n') if isinstance(v.get('n'), int) and not isinstance(v.get('n'), bool) else None), None
            if st.startswith('OK'):
                s = 'OK'
            elif st.startswith('ZU WENIG'):
                s = 'LERNT'
                m = LERN_RE.match(st)
                if m:
                    n, n_min = int(m.group(1)), int(m.group(2))
            elif st.startswith('AUS'):
                s = 'AUS'
            else:
                s = 'FEHLER'
            d['lerner'].append({'name': str(name)[:60], 'status': s, 'text': str(v.get('text') or st)[:200], 'n': n, 'n_min': n_min,
                                'quelle': v.get('quelle') if isinstance(v.get('quelle'), str) else None,
                                'stand': v.get('stand') if isinstance(v.get('stand'), str) else (p.get('stand') if isinstance(p.get('stand'), str) else None)})
    except FileNotFoundError:
        gr.append('modell/parameter.json fehlt')
    except (OSError, ValueError) as e:
        gr.append('modell/parameter.json nicht lesbar (%s)' % type(e).__name__)
    try:
        with open(os.path.join(home, 'lernen', 'status.txt'), encoding='utf-8', errors='replace') as f:
            z = [x.strip() for x in f.read().splitlines() if x.strip()]
        d['lauf'] = z[-1][:300] if z else None
        if not z:
            gr.append('lernen/status.txt leer')
    except FileNotFoundError:
        gr.append('lernen/status.txt fehlt')
    except OSError as e:
        gr.append('lernen/status.txt nicht lesbar (%s)' % type(e).__name__)
    try:   # LERNKARTE_V1: die Karte "Was die App gelernt hat"; ein Fehler dort kostet nur sie
        from basis import lernkarte as LK
        d['karten'] = LK.karten(home, dt.datetime.now(dt.timezone.utc).astimezone())
        d['ohne_lernen'] = LK.ohne_lernen(home)
        d['ausnahmen'] = LK.ausnahmen_lesen(home)
        d['ausnehmen'] = LERNEN_POST
        d['stand'] = next((x['stand'] for x in d['lerner'] if x['stand']), None)   # wann zuletzt gelernt wurde
    except Exception as e:   # noqa: BLE001
        d.update(karten=[], ohne_lernen={}, ausnahmen={'tage': {}, 'geraete': {}}, ausnehmen=False)
        gr.append('Karte nicht lesbar (%s)' % type(e).__name__)
    if gr:
        d['status'], d['grund'] = 'FEHLER', '; '.join(gr)
    return d


def kanal_kurz(home, name):   # SCHREIBWEG_V1: was der Treiber zuletzt sagte (~/treiber/<name>/kanal.json)
    k, g = _schutz_json(os.path.join(home, 'treiber', name, 'kanal.json'))
    if not isinstance(k, dict):
        return {'status': None if g == 'fehlt' else 'Kanal nicht lesbar', 'stand': None, 'betrieb': None}
    return {'status': str(k.get('status'))[:300] if k.get('status') is not None else None,
            'stand': k.get('stand') if isinstance(k.get('stand'), str) else None,
            'betrieb': k.get('betrieb') if isinstance(k.get('betrieb'), str) else None}


# ---------------------------------------------------------------- der Motor
def _evcc_name_da(A):
    """EVCC_WELCHER_V1: kennt der Katalog dieser App den Namen der Waermepumpe in evcc? Wirft nie."""
    try:
        return 'evcc_name' in A.katalog()['plaetze']['waermepumpe']['kennwerte']
    except Exception:   # noqa: BLE001
        return False


def _hausregeln_da(A):
    """HAUS_REGELN_V1: kennt der Katalog dieser App die Wunschtemperatur des Hauses? Wirft nie."""
    try:
        return 'raum_soll_c' in A.katalog()['plaetze']['haus']['kennwerte']
    except Exception:   # noqa: BLE001
        return False


def unterbrochen_text(um):
    """NEUSTART_UHR_V1: der Satz steht eine Stunde lang oben auf der Seite; um = ISO-Zeit in Ortszeit"""
    return 'nach einer Unterbrechung um %s Uhr neu gestartet' % str(um)[11:16]


class Motor:
    def __init__(self, home, crontab=None, journal=None, syslog=None, uhr=None, mtime=None, port=None, bind=None, laut=False,
                 takte_lesen=None, starter=None, basis=None, st_ha=None, st_gen24=None, st_evcc=None):
        self.home = home
        self.steller_home = steller_heim(home)   # MARKER_V1: Marker, Freigaben, Kanaele der Manager
        self.ort = os.path.join(home, 'motor')
        self.lauf = os.path.join(self.ort, 'lauf')
        self.cfg = self._cfg()
        self.port = port if port is not None else int(self.cfg.get('port', PORT_VORGABE))
        self.bind = bind if bind is not None else str(self.cfg.get('bind', '0.0.0.0'))
        self.crontab_lesen = crontab or self._crontab_live
        self.journal = journal if journal is not None else journal_starts
        self.syslog = syslog if syslog is not None else self._syslog_live
        self.uhr = uhr or time.time
        self.mtime = mtime or self._mtime
        self.laut = laut
        self.lock = threading.RLock()
        self.waechter_sperre = threading.Lock()
        self.protokoll_sperre = threading.Lock()   # PROTOKOLL_EXPORT_V1: hoechstens ein Export zugleich
        self.stop = threading.Event()
        self.takte, self.crontab = [], {'md5': None, 'zeilen': 0, 'gelesen_um': None, 'quelle': 'crontab -l'}
        self.offen = {}            # minute_epoch -> [Takt]
        self.puffer = {}           # Starts aus journal/syslog, noch nicht geurteilt
        self.mt_hist = {}          # Beleg-Datei -> gemerkte Schreibzeiten
        self.mt_benutzt = set()
        self.quelle_fehl = 0
        self.urteile = []          # die letzten 2000 Urteile (Speicher)
        self.fehler = []
        self.quelle = None
        self.syslog_stand = {}
        self.gestartet = self.uhr()
        self.herzschlag = None
        self.neustart = None
        self.server = None
        self.runden_fehler = 0
        self.letzte_minute = None
        self.tag = None
        self.zaehl = {}
        self.extra_fremd = 0
        self.mitschnitt = None     # S2a haengt sich hier an (Objekt mit .zustand())
        # FUEHRT_V1
        self.fuehrt_cfg = str(self.cfg.get('betrieb', 'leselauf')) == 'fuehrt'
        self.takte_pfad = os.path.join(self.ort, str(self.cfg.get('takte_datei', 'takte.txt')))
        self.takte_lesen = takte_lesen or self._takte_datei
        self.starter = starter or starte_takt
        self.betrieb = 'leselauf'  # was gerade gilt: 'fuehrt' nur mit fuehrt_cfg UND leerer Crontab
        self.cron_jobs = None      # Takt-Zeilen der Crontab (None = noch nie gelesen)
        self.cron_fehler = None
        self.prozesse = {}         # Takt-id -> [(Popen, start)]
        self.folge_aus = {}        # Takt-id -> ausgelassene Starts in Folge (laeuft noch)
        self.letzte_rc = {}        # Takt-id -> (rc, ende)
        self.spaet = {}            # Tag -> Starts, die zu spaet kamen
        self.start_fehl = {}       # Tag -> Starts, die scheiterten
        self.gestartet_n = 0       # Starts seit dem Start des Prozesses (die Tageszahl kommt nach einem Neustart aus T_<tag>.json)
        self.cron_voll_um = None   # zuletzt eine Crontab mit Zeilen gesehen
        self.fuehrt_ab = None      # nach dem Wechsel cron -> Motor: Minuten bis hierher hatte cron (Urteil wie im Leselauf)
        self.wand = None           # (epoch der letzten Minute, Wanduhr) -- Zeitumstellung wie vixie-cron
        self.wand_fest = {}        # (Takt-id, Wanduhr) -> epoch: feste Takte je Wanduhr-Minute nur einmal
        # SCHREIBWEG_V1
        self.basis = basis         # (basis.anlage, basis.treiber) gereicht (Selbsttest) oder None: aus ~/basis geladen
        self.basis_fehler = None   # warum basis nicht ladbar ist (schutz.fehler)
        self.basis_stand = None    # mtime von katalog.json/anlage.json beim letzten Laden
        self.absturz_text = None   # Grund der WARNUNG nach einem Absturz, der Stellwege aus gesetzt hat
        # SELBSTTEST_GERAETE_V1
        self.st_ha = st_ha         # HA-Leser (Attrappe im Selbsttest) oder None: live staende.HaLeser
        self.st_gen24 = st_gen24   # hole(pfad) -> JSON (Attrappe) oder None: live GET am Gen24 unter ~/gen24.lock
        self.st_evcc = st_evcc     # EVCC_STAND_V1: hole() -> /api/state (Attrappe) oder None: live GET an EVCC_URL (basis/treiber_evcc.py)
        self.st_ergebnis = None    # das letzte Ergebnis {um, stellwege: {name: {status, merkmale, grund}}}
        self.st_folge = {}         # name -> NICHT PRUEFBAR in Folge
        self.st_naechster = None   # epoch des naechsten Selbsttests
        self.st_faden = None
        # STUETZE_V1 (MOTOR_V9): das Ergebnis der letzten Auflistung (der Zustand liest nur sie, er liest keine Dateien)
        self.stuetze_letzt = None   # {um, code, dateien, verweigert, grund}
        self.stuetze_zaehl = {'listen': 0, 'abrufe': 0, 'abgelehnt': 0}
        self.stuetze_cache = None   # {t, roh, d}: die letzte Auflistung fuer Datei-Abrufe (STUETZE_CACHE_S)
        # MOTOR_V16 (BAU2B_V1 par. 3)
        self.pruefe_fn = None       # STANDORT_APP_V1: pruefe(standort-dict) -> [Befund] (Selbsttest: Attrappe); None = eigene Pruef-Instanz von basis.anlage
        self.pruef_mod = None       # STANDORT_APP_V1: die eigene Instanz (nie die des Motors: ANLAGE_DIR bleibt unberuehrt)
        self.boerse, self.boerse_lock, self.boerse_hole = {'um': None, 'R': None, 'grund': None}, threading.Lock(), None   # BOERSE_ANZEIGE_V1: letzter Abruf; boerse_hole(url) nur im Test
        self.pvv, self.pvv_lock, self.pvv_hole, self.pvv_ort = {'om': {}, 'abrufe': [], 'ort': None}, threading.Lock(), None, None; self.pvv_evcc, self.pvv_evcc_lock = None, threading.Lock()   # PV_VORSCHAU_V1: Antworten je Neigung/Richtung; pvv_hole(url)/pvv_ort() nur im Test
        self.tests = None           # STELLWEG_TEST_APP_V1: {stellweg: {phase, stand, grund, pid, start, von}} (aus ~/motor/lauf/test_lauf.json)
        self.vorschau_starter = None   # ECHT_TEST_V1 (Selbsttest)
        self.test_prozesse = {}     # STELLWEG_TEST_APP_V1: stellweg -> Popen
        self.zurueck_prozesse = {}  # RUECKSTELL_V1: stellweg -> (Popen, gestartet)
        self.test_sperre = threading.RLock()   # SCHALT_TEST_V1: tests_ernten in der Runde und je Anfrage der Anzeige
        self.wach_bis, self.nachsehen_um, self.nachsehen_l = 0.0, {}, {}   # GLEICH_V1: bis wann jede Sekunde nach 'erkannt' geschaut wird; stellweg -> letzter Auftrag
        self.erkannt_sperre = erkannt_sperre_lesen(self.ort)    # ZP_ERKANNT_V1: stellweg -> Zeit; ein 'erkannt' im Kanal, das nicht juenger ist, legt keine Anmeldung an. ERKANNT_BLEIBT_V1: ueber den Neustart
        self.anmeldung_ende = {}    # ANMELDUNG_ABLAUF_V1: stellweg -> {um, grund, t} der abgelaufenen Anmeldung (nur im Speicher)
        self.test_starter = None    # STELLWEG_TEST_APP_V1: (cmd, env, log) -> Popen (Selbsttest: Attrappe)
        self.test_skript = None     # STELLWEG_TEST_APP_V1: Pfad des Werkzeugs (Selbsttest: Attrappe); None = <Code>/werkzeug/stellweg_test_ha.py
        self.ha_da_leser = None   # EINSTELLUNG_DA_V1: () -> Menge der entity_ids in HA (Selbsttest: Attrappe); None = live (_ha_entities)
        self.satz_mod = None   # PROBE_V1: basis/geraet_satz.py (Attrappe im Selbsttest) oder None: geladen wie basis/geraete_tabelle.py

    # -- Ablage
    def _cfg(self):
        p = os.path.join(self.ort, 'motor.json')
        try:
            with open(p, encoding='utf-8') as f:
                c = json.load(f)
            return c if isinstance(c, dict) else {}
        except (OSError, ValueError):
            return {}

    def _pfad(self, *x):
        return os.path.join(self.lauf, *x)

    def _schreibe_json(self, pfad, d):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        tmp = pfad + '.neu'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=True, indent=1, sort_keys=True)
        os.replace(tmp, pfad)

    def fehl(self, text):
        with self.lock:
            self.fehler.append({'um': jetzt_iso(self.uhr()), 'text': str(text)[:300]})
            del self.fehler[:-FEHLER_MAX]
        if self.laut:
            print('FEHLER %s' % text, flush=True)

    # -- Quellen live
    def _crontab_live(self):
        r = subprocess.run(['crontab', '-l'], capture_output=True, text=True, timeout=30)
        if r.returncode != 0 and 'no crontab for' in (r.stderr or ''):
            return ''          # FUEHRT_V1: keine Crontab = leer
        if r.returncode != 0:
            raise RuntimeError('crontab -l rc %d: %s' % (r.returncode, (r.stderr or '').strip()[:200]))
        return r.stdout

    def _takte_datei(self):
        with open(self.takte_pfad, encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def _mtime(p):
        try:
            return os.stat(p).st_mtime
        except OSError:
            return None

    def _syslog_live(self, seit):
        """neue Zeilen der ersten vorhandenen syslog-Datei seit dem letzten Lesen -> Starts; None ohne Datei."""
        for p in SYSLOG_DATEIEN:
            if not os.path.isfile(p):
                continue
            try:
                st = os.stat(p)
                pos = self.syslog_stand.get(p)
                if pos is None or pos > st.st_size:
                    pos = max(0, st.st_size - 2000000)
                with open(p, 'rb') as f:
                    f.seek(pos)
                    roh = f.read()
                self.syslog_stand[p] = pos + len(roh)
                return [s for s in syslog_starts(roh.decode('utf-8', 'replace'), time.localtime(self.uhr()).tm_year) if s[0] >= seit]
            except OSError:
                continue
        return None

    # -- Crontab
    def lies_crontab(self):
        if self.fuehrt_cfg:
            return self._lies_fuehrt()
        try:
            text = self.crontab_lesen()
        except Exception as e:
            self.fehl('Crontab unlesbar: %s' % e)
            self.crontab['fehler'] = str(e)[:200]
            return False
        return self._takte_setzen(text, 'crontab -l')

    def _lies_fuehrt(self):
        """FUEHRT_V1: Takt-Liste aus ~/motor/takte.txt; die Crontab nur zaehlen -- hat sie Zeilen, startet cron, nicht der Motor."""
        ok = True
        try:
            text = self.takte_lesen()
            self._takte_setzen(text, os.path.relpath(self.takte_pfad, self.home) if self.takte_pfad.startswith(self.home) else self.takte_pfad)
        except Exception as e:
            self.fehl('Takt-Liste unlesbar: %s' % e)
            self.crontab['fehler'] = 'Takt-Liste unlesbar: %s' % str(e)[:180]
            ok = False
        try:
            n = crontab_jobs(self.crontab_lesen())
            if n and self.cron_jobs == 0:
                self.fehl('Crontab hat wieder %d Zeilen -- cron startet, der Motor nicht mehr' % n)
            self.cron_jobs, self.cron_fehler = n, None
            if n:
                self.cron_voll_um = self.uhr()
        except Exception as e:
            if not self.cron_fehler:
                self.fehl('Crontab unlesbar: %s' % e)
            self.cron_fehler = str(e)[:200]     # unlesbar: der letzte gelesene Stand gilt (None = noch nie: nichts starten)
        with self.lock:
            neu = 'fuehrt' if ok and self.cron_jobs == 0 else 'leselauf'
            if neu == 'fuehrt' and self.betrieb != 'fuehrt' and self.cron_voll_um is not None:
                # Wechsel cron -> Motor (Zweitpruefer e2912b): cron startet die Minute m, wenn um m:00 noch Zeilen standen. Wann die
                # Crontab leer wurde, sagt die Marke von --uebernehmen; ohne Marke (von Hand) gilt dieser Augenblick -- die laufende
                # Minute startet dann niemand doppelt, sie gehoert cron (Urteil ueber das Journal).
                leer = self.uhr()
                try:
                    with open(self._pfad(LEER_MARKE), encoding='ascii') as f:
                        mk = float(f.read().strip())
                    if self.cron_voll_um <= mk <= leer:
                        leer = mk
                except (OSError, ValueError):
                    pass
                self.fuehrt_ab = leer
            self.betrieb = neu
        return ok

    def _takte_setzen(self, text, quelle):
        h = md5_text(text)
        if h != self.crontab.get('md5'):
            takte, fehler = takte_aus_crontab(text, self.home)
            for f in fehler:
                self.fehl(f)
            with self.lock:
                self.takte = takte
                self.crontab = {'md5': h, 'zeilen': len(takte), 'gelesen_um': jetzt_iso(self.uhr()), 'quelle': quelle, 'fehler': None}
            self._schreibe_json(self._pfad('takte.json'), {'version': VERSION, 'um': jetzt_iso(self.uhr()), 'crontab_md5': h,
                                                            'takte': [takt_oeffentlich(t) for t in takte]})
        else:
            self.crontab['fehler'] = None
        return True

    # -- Zaehlen und Urteile
    def _tag_von(self, t):
        return time.strftime('%Y%m%d', time.localtime(t))

    def _zaehle(self, u):
        tag = self._tag_von(u['t_s'])
        z = self.zaehl.setdefault(tag, {'gleich': 0, 'fehlt': 0, 'extra': 0, 'ohne_beleg': 0, 'je_takt': {}, 'abweichungen': []})
        z[u['urteil']] += 1
        jt = z['je_takt'].setdefault(u['id'], {'kurz': u['kurz'], 'gleich': 0, 'fehlt': 0, 'extra': 0, 'ohne_beleg': 0})
        jt[u['urteil']] += 1
        if u['urteil'] in ('fehlt', 'extra'):
            z['abweichungen'].append({k: v for k, v in u.items() if k != 't_s'})
            del z['abweichungen'][:-ABWEICH_MAX]

    def urteile_schreiben(self, liste):
        if not liste:
            return
        je_tag = {}
        for u in liste:
            je_tag.setdefault(self._tag_von(u['t_s']), []).append(u)
        os.makedirs(self._pfad('leselauf'), exist_ok=True)
        for tag, us in je_tag.items():
            p = self._pfad('leselauf', 'L_%s.jsonl' % tag)
            gz = os.path.isfile(p + '.gz')      # Tag schon gepackt (Urteile fuer 23:5x kommen nach Mitternacht): an das gz haengen
            with (gzip.open(p + '.gz', 'at', encoding='utf-8') if gz else open(p, 'a', encoding='utf-8')) as f:
                for u in us:
                    f.write(json.dumps({k: v for k, v in u.items() if k != 't_s'}, ensure_ascii=True, sort_keys=True) + '\n')
        with self.lock:
            for u in liste:
                self._zaehle(u)
                self.urteile.append({k: v for k, v in u.items() if k != 't_s'})
            del self.urteile[:-2000]
            for tag in je_tag:
                self._schreibe_json(self._pfad('leselauf', 'T_%s.json' % tag), dict(self.zaehl[tag], tag=tag, version=VERSION))

    def zaehl_laden(self):
        """nach einem Neustart: die Tagesbilanzen von heute und gestern aus T_<tag>.json weiterfuehren (sonst ueberschreibt der
        Neustart sie mit den Zahlen seit dem Start -- Zweitpruefer e1612a)."""
        for t in (self.uhr(), self.uhr() - 86400):
            tag = self._tag_von(t)
            try:
                with open(self._pfad('leselauf', 'T_%s.json' % tag), encoding='utf-8') as f:
                    z = json.load(f)
                self.zaehl[tag] = {k: z.get(k, 0) for k in ('gleich', 'fehlt', 'extra', 'ohne_beleg')}
                self.zaehl[tag]['je_takt'] = z.get('je_takt') or {}
                self.zaehl[tag]['abweichungen'] = z.get('abweichungen') or []
            except (OSError, ValueError, AttributeError):
                pass

    def _urteil(self, t_s, takt, urteil, quelle, beleg_um=None, wuerde='starten'):
        return {'t_s': t_s, 't': jetzt_iso(t_s), 'id': takt['id'] if takt else None, 'kurz': takt['kurz'] if takt else None,
                'wuerde': wuerde, 'urteil': urteil, 'quelle': quelle, 'beleg_um': jetzt_iso(beleg_um) if beleg_um else None}

    def erwarte(self, minute_s):
        """'wuerde starten': die Takte dieser Minute in die offene Liste -- der Takt selbst, nicht seine id (aendert sich die
        Crontab vor dem Urteil, bleibt die Erwartung; Zweitpruefer e1612a)."""
        d = dt.datetime.fromtimestamp(minute_s)
        ts = [t for t in self.takte if trifft(t, d)]
        if ts:
            self.offen[minute_s] = ts

    def _ernten(self):
        """FUEHRT_V1: beendete Takte einsammeln (kein Zombie), rc merken."""
        for tid, ps in list(self.prozesse.items()):
            rest = []
            for p, t0 in ps:
                rc = p.poll()
                if rc is None:
                    rest.append((p, t0))
                else:
                    self.letzte_rc[tid] = (rc, self.uhr())
            if rest:
                self.prozesse[tid] = rest
            else:
                del self.prozesse[tid]

    def starten(self, minute_s, jetzt):
        """FUEHRT_V1: die Takte dieser Minute starten (wie cron). Laeuft der Takt noch: auslassen und zaehlen; mehr als SPAET_MAX_S
        nach der Minute: nicht mehr starten. -> Urteile (gleich = gestartet, fehlt = ausgelassen)."""
        d = dt.datetime.fromtimestamp(minute_s)
        # Zeitumstellung wie vixie-cron (Zweitpruefer e2912b): springt die Wanduhr vor, starten feste Takte der uebersprungenen
        # Minuten jetzt; laeuft sie zurueck, startet ein fester Takt dieselbe Wanduhr-Minute nicht zweimal. Takte mit * in Minute
        # oder Stunde folgen der echten Zeit.
        zusatz = []
        if self.wand and self.wand[0] == minute_s - 60:
            w = self.wand[1] + dt.timedelta(minutes=1)
            while w < d and len(zusatz) < 180:
                zusatz.append(w)
                w += dt.timedelta(minutes=1)
        self.wand = (minute_s, d)
        for k_ in [k_ for k_, v in self.wand_fest.items() if v < minute_s - 2 * 86400]:
            del self.wand_fest[k_]
        aus = []
        for t in self.takte:
            fest = t.get('_fest', False)
            treffer = [d] if trifft(t, d) else []
            if fest and not treffer:
                treffer = [w for w in zusatz if trifft(t, w)][:1]
            if not treffer:
                continue
            if fest:
                sch = (t['id'], treffer[0].strftime('%Y-%m-%d %H:%M'))
                if sch in self.wand_fest:
                    continue           # dieselbe Wanduhr-Minute schon gestartet (Uhr zurueckgestellt)
                self.wand_fest[sch] = minute_s
            if jetzt - minute_s > SPAET_MAX_S:
                tag = self._tag_von(minute_s)
                self.spaet[tag] = self.spaet.get(tag, 0) + 1
                aus.append(self._urteil(minute_s, t, 'fehlt', 'motor: zu spaet'))
                continue
            laeuft = len(self.prozesse.get(t['id'], []))
            if laeuft:
                self.folge_aus[t['id']] = self.folge_aus.get(t['id'], 0) + 1
                aus.append(self._urteil(minute_s, t, 'fehlt', 'motor: laeuft noch'))
                continue
            try:
                p = self.starter(t, self.home)
            except Exception as e:
                self.fehl('Start %s: %s' % (t['kurz'], e))
                tag = self._tag_von(minute_s)
                self.start_fehl[tag] = self.start_fehl.get(tag, 0) + 1
                aus.append(self._urteil(minute_s, t, 'fehlt', 'motor: Start scheitert'))
                continue
            self.prozesse.setdefault(t['id'], []).append((p, jetzt))
            self.gestartet_n += 1
            self.folge_aus[t['id']] = 0
            aus.append(self._urteil(minute_s, t, 'gleich', 'motor', jetzt))
        return aus

    def urteile_journal(self, bis_minute):
        """offene Minuten <= bis_minute gegen die gepufferten Starts (journal/syslog) urteilen; verbrauchte Starts verlassen den
        Puffer. Starts eines bekannten Befehls ohne Erwartung = extra; Befehle, die nicht in dieser Crontab stehen, nur gezaehlt."""
        nach_befehl = {}
        for t in self.takte:
            nach_befehl.setdefault(norm(t['befehl']), []).append(t)
        je_min = {}
        for k, (ts, user, b) in list(self.puffer.items()):
            ms = int(ts // 60 * 60)
            if ms > bis_minute:
                continue
            je_min.setdefault(ms, []).append((ts, user, norm(b)))
            del self.puffer[k]
        aus = []
        minuten = sorted(set([m for m in self.offen if m <= bis_minute]) | set(je_min))
        for ms in minuten:
            erw = list(self.offen.pop(ms, []))
            beob = sorted(je_min.get(ms, []))
            for t in erw:
                treffer = [x for x in beob if x[2] == norm(t['befehl'])]
                if treffer:
                    beob.remove(treffer[0])
                    aus.append(self._urteil(ms, t, 'gleich', self.quelle, treffer[0][0]))
                else:
                    aus.append(self._urteil(ms, t, 'fehlt', self.quelle))
            for (ts, user, b) in beob:
                ts_t = nach_befehl.get(b)
                if ts_t:
                    aus.append(self._urteil(ms, ts_t[0], 'extra', self.quelle, ts, wuerde=None))
                else:
                    self.extra_fremd += 1
        return aus

    def dateien_beobachten(self, jetzt_s):
        """je Runde die mtime jeder Beleg-Datei merken (eine Datei zeigt nur ihren letzten Schreibzeitpunkt; ein Minutenjob ueberschreibt
        seinen Puls, bevor das Fenster zu ist -- Zweitpruefer e1612a). Gemerkt werden 2 h."""
        for t in self.takte:
            for b in t['belege']:
                mt = self.mtime(b['pfad'])
                h = self.mt_hist.setdefault(b['pfad'], [])
                if mt is not None and (not h or mt != h[-1]):
                    h.append(mt)
        for p, h in self.mt_hist.items():
            h[:] = [x for x in h if x >= jetzt_s - FENSTER_DATEI_MAX_S - 3600]

    def urteile_dateien(self, jetzt_s):
        """ohne Journal: je offene Minute, deren Fenster zu ist, die gemerkten Schreibzeiten der Beleg-Dateien. Jede Schreibzeit belegt
        hoechstens einen Start (frueheste zuerst). Puls = gleich/fehlt; nur Log: gleich/ohne_beleg; extra gibt es hier nicht."""
        aus = []
        for ms in sorted(list(self.offen)):
            rest = []
            for t in self.offen[ms]:
                if not t['belege']:
                    aus.append(self._urteil(ms, t, 'ohne_beleg', 'keine'))
                    continue
                n = naechster(t, dt.datetime.fromtimestamp(ms))
                ende = ms + min(FENSTER_DATEI_MAX_S, (time.mktime(n.timetuple()) - ms) if n else FENSTER_DATEI_MAX_S) + 60
                if jetzt_s < ende + 2:
                    rest.append(t)
                    continue
                puls = [b for b in t['belege'] if b['art'] == 'puls']
                beleg = None
                for b in t['belege']:
                    frei = [x for x in self.mt_hist.get(b['pfad'], []) if ms <= x < ende and (b['pfad'], x) not in self.mt_benutzt]
                    if frei:
                        beleg = (b['art'], frei[0])
                        self.mt_benutzt.add((b['pfad'], frei[0]))
                        break
                if beleg:
                    aus.append(self._urteil(ms, t, 'gleich', beleg[0], beleg[1]))
                elif puls:
                    aus.append(self._urteil(ms, t, 'fehlt', 'puls'))
                else:
                    aus.append(self._urteil(ms, t, 'ohne_beleg', 'log still'))
            if rest:
                self.offen[ms] = rest
            else:
                self.offen.pop(ms, None)
        grenze = jetzt_s - FENSTER_DATEI_MAX_S - 3600
        self.mt_benutzt = {x for x in self.mt_benutzt if x[1] >= grenze}
        return aus

    # -- eine Runde
    def runde(self):
        jetzt = self.uhr()
        minute = int(jetzt // 60 * 60)
        self.lies_crontab()
        if ANMELDUNG:   # ANMELDUNG_V1 (V16): fertige Anmeldungen weg
            self.anmeldung_aufraeumen()
            self.anmeldung_regeln()   # REGEL_NEU_V1
            self.anmeldung_erkannt()   # ERKANNT_V1 (V27): erkannte Starts anmelden
        if STELLWEG_TEST_APP:   # STELLWEG_TEST_APP_V1 (V16); RUECKSTELL_V1: auch ohne eigenen Prozess, ein Test von vor dem Neustart wartet vielleicht aufs Zurueckstellen
            self.tests_ernten()
        if STELLWEG_TEST_APP and GEPRUEFT_AN:
            self._rahmen_frei()
        if STELLWEG_TEST_APP and ERNEUERN_APP:   # ERNEUERN_APP_V1 (V21)
            self.tests_erneuern()
        gestartet = []
        with self.lock:
            self._ernten()
            if self.letzte_minute is None:
                self.letzte_minute = minute           # die laufende Minute ist schon begonnen: erst ab der naechsten erwarten
                self._journal_seit = minute + 60
            m = self.letzte_minute + 60
            while m <= minute:
                if m > minute - 6 * 3600:   # nach langem Schlaf (Uhr springt) nicht Tausende Minuten nachtragen
                    if self.betrieb == 'fuehrt' and (self.fuehrt_ab is None or m > self.fuehrt_ab):
                        gestartet += self.starten(m, jetzt)      # FUEHRT_V1: zuerst starten, dann alles andere
                    else:
                        self.erwarte(m)
                m += 60
            self.letzte_minute = minute
        bis = int((jetzt - 60 - FENSTER_JOURNAL_S) // 60 * 60)
        starts, quelle, warten = None, None, False
        for name, hole in (('journal', self.journal), ('syslog', self.syslog)):
            if self.quelle not in (None, name) or hole is None:
                continue          # einmal gewaehlt, bleibt die Quelle
            st = hole(self._journal_seit, jetzt) if name == 'journal' else hole(self._journal_seit)
            if st is None:
                if self.quelle == name:
                    self.quelle_fehl += 1     # gewaehlte Quelle gerade unlesbar: diese Runde nicht urteilen (Zweitpruefer e1612a)
                    if self.quelle_fehl < QUELLE_FEHL_MAX:
                        warten = True
                        break
                    self.fehl('Quelle %s %d Runden in Folge unlesbar -- weiter mit den Dateien' % (name, self.quelle_fehl))
                continue
            self.quelle_fehl = 0
            if any(norm(x[2]) in self._bekannt() for x in st) or self.quelle == name:
                starts, quelle = st, name
                break
            if jetzt - self.gestartet < QUELLE_WARTE_S:
                warten = True     # lesbar, aber noch kein Start dieser Crontab gesehen: mit dem Urteil warten
                break
        self.dateien_beobachten(jetzt)
        with self.lock:
            if starts is not None:
                self.quelle = quelle
                for s_ in starts:
                    if s_[0] >= self._journal_seit:
                        self.puffer[(round(s_[0], 6), s_[1], s_[2])] = s_
                aus = self.urteile_journal(bis)
                self._journal_seit = max(self._journal_seit, bis + 60)
            elif warten:
                aus = []
            else:
                self.quelle = 'dateien'
                aus = self.urteile_dateien(jetzt)
        aus = gestartet + aus
        self.urteile_schreiben(aus)
        self.herzschlag = jetzt
        self.aufraeumen(jetzt)
        self._selbsttest_takt(jetzt)   # SELBSTTEST_GERAETE_V1 (eigener Faden: die Runde wartet nie auf HA oder den Gen24)
        self.zustand_schreiben()
        return aus

    def _bekannt(self):
        return {norm(t['befehl']) for t in self.takte}

    def aufraeumen(self, jetzt):
        tag = self._tag_von(jetzt)
        if tag == self.tag:
            return
        self.tag = tag
        ordner = self._pfad('leselauf')
        if not os.path.isdir(ordner):
            return
        grenze = time.strftime('%Y%m%d', time.localtime(jetzt - BEHALTE_TAGE * 86400))
        for f in sorted(os.listdir(ordner)):
            m = re.match(r'^([LT])_(\d{8})\.(jsonl|json|jsonl\.gz)$', f)
            if not m:
                continue
            p = os.path.join(ordner, f)
            if m.group(2) < grenze:
                os.remove(p)
            elif m.group(1) == 'L' and m.group(3) == 'jsonl' and m.group(2) < tag:
                with open(p, 'rb') as a, gzip.open(p + '.gz', 'ab') as b:    # anhaengen: ein schon gepacktes gz bleibt ganz
                    shutil.copyfileobj(a, b)
                os.remove(p)
        with self.lock:
            for k in [k for k in self.zaehl if k < grenze]:
                del self.zaehl[k]

    # -- Zustand
    def protokoll_export(self, tage, schluessel, kopf=None):
        """PROTOKOLL_EXPORT_V1: -> (tgz bytes, info). Geheim sind: der Schluessel, Umgebungswerte mit geheimen Namen, Werte der Zugangsdateien im
        Konfigurationsordner der App (ES_KONFIG, Vorgabe /config) und unter HOME (Punkt-Dateien, Namen mit token/passw/..., tibber/gen24/eta/evcc).
        kopf (WEITERGABE_V1): die Namen und der Standort, die die Integration kennt -- sie kommen im Paket nicht vor (basis/weitergabe.py)."""
        try:
            from basis import protokoll as P
        except ImportError:
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from basis import protokoll as P
        dateien = []
        for o in (os.environ.get('ES_KONFIG') or '/config', self.home, self.ort, os.path.join(self.home, 'anlage')):
            try:
                for n in sorted(os.listdir(o)):
                    p = os.path.join(o, n)
                    if os.path.isfile(p) and not os.path.islink(p) and P.GEHEIM_NAME.search(n):
                        dateien.append(p)
            except OSError:
                pass
        geheim = P.geheime_werte(dict(os.environ), dateien, extra=(schluessel,))
        try:
            z = self.zustand()
            z = ohne_adressen(z) if ADRESSE_RAUS else z   # ADRESSE_RAUS_V1: der Export ohne evcc-Adresse
        except Exception as x:   # noqa: BLE001
            z = {'fehler': str(x)[:200]}
        with self.lock:
            urteile = list(self.urteile[-500:])
        stellt_fehlt = []
        try:   # STELLT_EXPORT_V1: was die App verstellt hat, im Zeitraum des Exports
            from basis import stelljournal as SJ
            stellt = self._stellt_roh(SJ, None if tage is None else dt.datetime.fromtimestamp(self.uhr() - int(tage) * 86400).astimezone(), stellt_fehlt)
        except Exception as x:   # noqa: BLE001 -- der Export kommt trotzdem und nennt den Grund
            stellt = None
            stellt_fehlt.append('nicht lesbar (%s)' % type(x).__name__)
        app = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        wurzeln = {'app': app}
        if os.path.realpath(self.steller_home) != os.path.realpath(self.home):
            wurzeln['kettenheim'] = self.steller_home
        return P.export(self.home, tage=tage, geheim=geheim, zusatz={'motor': z, 'laeufe': urteile, 'motor_version': VERSION},
                        wurzeln=wurzeln, kopf=P._w.kopf_lesen(kopf), stellt=stellt, stellt_fehlt=stellt_fehlt)

    def zustand(self):
        jetzt = self.uhr()
        with self.lock:
            tag = self._tag_von(jetzt)
            z = self.zaehl.get(tag, {'gleich': 0, 'fehlt': 0, 'extra': 0, 'ohne_beleg': 0, 'abweichungen': []})
            hs_alter = None if self.herzschlag is None else round(jetzt - self.herzschlag, 1)
            offen = sum(len(v) for v in self.offen.values())
            laufen = sum(len(v) for v in self.prozesse.values())
            haengt = sorted(self._kurz(i) for i, n in self.folge_aus.items() if n >= HAENGT_AB)
            spaet = self.spaet.get(tag, 0)
            sfehl = self.start_fehl.get(tag, 0)
            status, grund = 'OK', 'Leselauf: startet nichts, vergleicht %d Takte mit cron (Quelle %s)' % (len(self.takte), self.quelle or '-')
            if self.betrieb == 'fuehrt':
                status, grund = 'OK', 'f\u00fchrt: startet %d Takte selbst (Crontab leer), %d laufen gerade' % (len(self.takte), laufen)
            if self.crontab.get('fehler'):
                status, grund = 'FEHLER', 'Crontab unlesbar: %s' % self.crontab['fehler']
            elif hs_alter is None and jetzt - self.gestartet <= START_FRIST_S:   # STARTET_GERADE_V1: vor dem ersten Umlauf ist nichts kaputt
                status, grund = 'OK', 'startet gerade'
            elif hs_alter is None or hs_alter > 180:
                status, grund = 'FEHLER', 'Hauptschleife steht (Herzschlag %s s alt)' % hs_alter
            elif self.fuehrt_cfg and self.cron_jobs is None:
                status, grund = 'FEHLER', 'Crontab unlesbar (%s): der Motor startet nichts' % (self.cron_fehler or '-')
            elif self.fuehrt_cfg and self.cron_jobs:
                status, grund = 'WARNUNG', 'Crontab hat %d Zeilen: cron startet, der Motor startet nichts' % self.cron_jobs
            elif self.betrieb == 'fuehrt' and sfehl:
                status, grund = 'WARNUNG', 'heute %d Starts gescheitert (siehe fehler)' % sfehl
            elif self.betrieb == 'fuehrt' and haengt:
                status, grund = 'WARNUNG', 'l\u00e4uft noch beim %d. Start in Folge (h\u00e4ngt?): %s' % (HAENGT_AB, ', '.join(haengt))
            elif self.betrieb == 'fuehrt' and spaet:
                status, grund = 'WARNUNG', 'heute %d Starts zu sp\u00e4t (Runde des Motors mehr als %d s nach der Minute)' % (spaet, SPAET_MAX_S)
            elif self.betrieb != 'fuehrt' and (z['fehlt'] or z['extra']):
                status, grund = 'WARNUNG', 'heute %d fehlt, %d extra gegen cron' % (z['fehlt'], z['extra'])
            elif self.neustart and jetzt - self.neustart['t'] < 3600 and self.neustart['grund'] == 'nach Absturz':
                status, grund = 'WARNUNG', unterbrochen_text(self.neustart['um'])
                if self.absturz_text:   # SCHREIBWEG_V1
                    grund = self.absturz_text
            elif self._st_warnung():   # SELBSTTEST_GERAETE_V1
                status, grund = 'WARNUNG', self._st_warnung()
            d = {'schnittstelle': SCHNITTSTELLE, 'version': VERSION, 'um': jetzt_iso(jetzt), 'pid': os.getpid(),
                 'betrieb': self.betrieb, 'scharf': False, 'status': status, 'grund': grund,
                 'gestartet_um': jetzt_iso(self.gestartet), 'herzschlag_um': jetzt_iso(self.herzschlag) if self.herzschlag else None,
                 'herzschlag_alter_s': hs_alter,
                 'neustart': {k: v for k, v in self.neustart.items() if k != 't'} if self.neustart else None,
                 'crontab': {k: v for k, v in self.crontab.items() if k != 'fehler'},
                 'leselauf': {'tag': tag, 'gleich': z['gleich'], 'fehlt': z['fehlt'], 'extra': z['extra'],
                              'ohne_beleg': z['ohne_beleg'], 'offen': offen, 'quelle': 'motor' if self.betrieb == 'fuehrt' else (self.quelle or '-'),
                              'fremde_starts': self.extra_fremd, 'abweichungen': list(z['abweichungen'])},
                 'fehler': list(self.fehler), 'laeuft': not self.stop.is_set()}
            if self.fuehrt_cfg:   # FUEHRT_V1
                d['fuehrt'] = {'takte_datei': self.takte_pfad, 'crontab_zeilen': self.cron_jobs, 'crontab_fehler': self.cron_fehler,
                               'laufen': laufen, 'haengt': haengt, 'zu_spaet_heute': spaet, 'gescheitert_heute': sfehl,
                               'gestartet_seit_start': self.gestartet_n,
                               'rc_nicht_0': sorted('%s rc %s' % (self._kurz(i), r[0]) for i, r in self.letzte_rc.items() if r[0] != 0)}
        if self.mitschnitt is not None:
            try:
                d['mitschnitt'] = self.mitschnitt.zustand()
                if d['status'] == 'OK' and d['mitschnitt'].get('warnung'):
                    d['status'], d['grund'] = 'WARNUNG', d['mitschnitt']['warnung']
            except Exception as e:
                d['mitschnitt'] = {'aktiv': False, 'fehler': str(e)[:200]}
        else:
            d['mitschnitt'] = {'aktiv': False}
        d['stuetze'] = self.stuetze_zustand()   # STUETZE_V1 (MOTOR_V9): wirft nie, liest keine der gelisteten Dateien
        try:   # SCHREIBWEG_V1: der Schutz, ausserhalb der Sperre gelesen; nie ein Absturz der Hauptschleife
            d['schutz'] = self.schutz()
        except Exception as e:
            d['schutz'] = {'not_aus': None, 'schluessel': False, 'stellwege': {}, 'nicht_im_not_aus': [], 'fehler': 'Schutz nicht lesbar: %s' % str(e)[:200]}
            try:   # WP_ANHALTEN_V1: die WP-Sperre auch dann (eigene Datei, eigener Leser)
                d['schutz']['wp_angehalten'] = wp_lesen(self.ort)
            except Exception:
                pass
        if GERAETE_ZUSTAND:   # GERAETE_ZUSTAND_V1: nur mit Geraeten am Standort (sonst byte-gleich V12)
            try:
                g_ = self.geraete_zustand()
            except Exception as e:
                g_ = {'_fehler': {'status': 'FEHLER: %s' % type(e).__name__, 'wort': GERAET_WORTE[4]}}
            if g_:
                d['geraete'] = g_
        if SCHALT_TEST:   # SCHALT_TEST_V1: nur, wo es Stellwege mit Schalt-Test gibt
            try:
                t_ = self.schalt_tests()
            except Exception:   # noqa: BLE001
                t_ = {}
            if t_:
                d['schalt_tests'] = t_
        if EVCC_WAERME_ZUSTAND:   # EVCC_WAERME_ZUSTAND_V1: nur mit einem Stellweg, den evcc allein stellt
            try:
                ew_ = self.evcc_waerme_zustand()
            except Exception as e:   # noqa: BLE001
                ew_ = {'_fehler': {'fehler': type(e).__name__}}
            if ew_:
                d['evcc_waerme'] = ew_
        if EVCC_RAHMEN_ZUSTAND:   # RAHMEN_WAECHTER_V1: nur mit dem Rahmen-Stellweg in unserer Hand (oder noch unserem Wert in evcc)
            try:
                er_ = self.evcc_rahmen_zustand()
            except Exception as e:   # noqa: BLE001
                er_ = {'_fehler': {'fehler': type(e).__name__}}
            if er_:
                d['evcc_rahmen'] = er_
        if STANDORT_LAGE_ZUSTAND:   # STANDORT_LAGE_ZUSTAND_V1 (S3): nur mit Overlay (sonst byte-gleich)
            L_ = self.standort_lage_zustand()
            if L_ is not None:
                d['standort_lage'] = L_
        return d

    def waechter_melden(self, *a_):   # der Motor antwortet mehreren zugleich; zwei Schreiber derselben Datei .neu machten sie unlesbar
        with self.waechter_sperre:
            return self._waechter_melden(*a_)

    def _waechter_melden(self, fassung, rahmen_=None, akku_=None, wp_=None, modus_=None, preis_=None):   # WP_WAECHTER_V1: wp_ = WMELDE_WP -> Feld wp   # WAECHTER_LAUFZEIT_V1; RAHMEN_WAECHTER_V1: rahmen_ = WMELDE_RAHMEN -> Feld rahmen; AKKU_WAECHTER_V1: akku_ = WMELDE_AKKU -> Feld akku
        """Die Integration meldet ihren Waechter (Fassung aus WMELDE_FASSUNGEN) -> <Steller-Heim>/treiber/waechter.json {fassung, stand}, hoechstens je
        WMELDE_TAKT_S; nur wenn der Ordner treiber da ist, nie ueber einen Verweis. Wirft nie. -> True wenn geschrieben."""
        try:
            if fassung not in WMELDE_FASSUNGEN:
                return False
            t = self.uhr()
            mit_ = {x_ for x_ in (rahmen_, akku_, wp_, modus_, preis_) if x_ in (WMELDE_RAHMEN, WMELDE_AKKU, WMELDE_WP, WMELDE_MODUS, WMELDE_PREIS)}   # GERAET_ANGESAGT_V1: kommt ein Schutz dazu (der Grundwert des Akkus steht erst jetzt im Bericht), wird gleich geschrieben
            if 0 <= t - (getattr(self, '_waechter_t', None) or -1e18) < WMELDE_TAKT_S and mit_ <= getattr(self, '_waechter_mit', set()):
                return False
            o = os.path.join(self.steller_home, 'treiber')
            p = os.path.join(o, WMELDE_DATEI)
            if not os.path.isdir(o) or os.path.islink(o) or os.path.islink(p):
                return False
            tmp = p + '.neu'
            if os.path.lexists(tmp):   # Nachpruefer N7: nie ueber einen Verweis (remove nimmt den Verweis selbst)
                os.remove(tmp)
            with open(tmp, 'x', encoding='ascii') as f:
                f.write(json.dumps(dict({'fassung': fassung, 'stand': jetzt_iso(t)}, **({'rahmen': WMELDE_RAHMEN} if EVCC_RAHMEN_ZUSTAND and rahmen_ == WMELDE_RAHMEN else {}),
                                        **({'preis': WMELDE_PREIS} if EVCC_RAHMEN_ZUSTAND and rahmen_ == WMELDE_RAHMEN and preis_ == WMELDE_PREIS else {}),
                                        **({'akku': WMELDE_AKKU} if AKKU_BASIS_ZUSTAND and akku_ == WMELDE_AKKU else {}),
                                        **({'wp': WMELDE_WP} if AKKU_BASIS_ZUSTAND and wp_ == WMELDE_WP else {}),
                                        **({'modus': WMELDE_MODUS} if AKKU_BASIS_ZUSTAND and wp_ == WMELDE_WP and modus_ == WMELDE_MODUS else {}))))
            os.chmod(tmp, 0o644)
            os.replace(tmp, p)
            self._waechter_t, self._waechter_mit = t, mit_
            return True
        except Exception:   # noqa: BLE001
            return False

    def evcc_waerme_zustand(self):   # EVCC_WAERME_ZUSTAND_V1
        """-> {stellweg: {url, nr, stand, alter_s}} je Stellweg, den evcc allein stellt (Katalog allein.evcc, Steller evcc); {} ohne. url: EVCC_URL
        (Umgebung vor ~/.wp_env, nur http://host[:port] -- die Regel von treiber_evcc), nr: der Waerme-Ladepunkt aus dem Zustand des Treibers, stand und
        alter_s: der Kanal des Treibers. Der Waechter in Home Assistant stellt mit url und nr den Ladepunkt auf off, wenn die App schweigt."""
        b_ = self._basis_holen()
        if b_ is None:
            return {}
        out = {}
        for sw, x_ in sorted((b_[0].katalog().get('stellwege') or {}).items()):
            if not (isinstance(x_, dict) and isinstance(x_.get('allein'), dict) and isinstance(x_['allein'].get('evcc'), dict)):
                continue
            try:
                verwaist = b_[0].stellweg(sw).get('steller') != 'evcc'
            except Exception:   # noqa: BLE001
                continue
            from basis import zugang as z_, treiber_evcc as te_, geraete_tabelle as GT
            u = str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip()
            try:
                u = te_.EvccGeraet(u).url if u else None
            except ValueError:
                u = None
            nr, wir, seit = None, False, None
            try:
                zp_ = os.path.join(self.steller_home, 'treiber', sw, 'zustand.json')
                if os.path.islink(zp_):
                    raise ValueError('Verweis')
                with open(zp_, encoding='utf-8') as f:
                    zw_ = (json.loads(f.read(262144)) or {}).get('waerme') or {}
                nr = zw_.get('nr') if isinstance(zw_.get('nr'), int) and not isinstance(zw_.get('nr'), bool) and zw_['nr'] >= 1 else None
                wir = zw_.get('wir') == 'now' or zw_.get('gesendet') == 'now'   # WAERME_WAECHTER_V1: unser now (Hand-now bleibt)
                s_ = zw_.get('seit') if zw_.get('wir') == 'now' else zw_.get('gesendet_seit')   # WAERME_NOCHMAL_V1: der Lauf, den der Waechter einmal beendet
                if not wir and isinstance(zw_.get('angesagt'), dict):   # START_ANGESAGT_V1: der Treiber schaltet gleich ein -- stirbt die App dabei, muss der Waechter es schon wissen
                    wir, s_ = True, zw_['angesagt'].get('seit')
                seit = round(float(s_), 3) if wir and isinstance(s_, (int, float)) and not isinstance(s_, bool) else None
            except FileNotFoundError:
                nr, wir = None, False   # der Treiber lief hier nie
            except (OSError, ValueError, AttributeError, TypeError):
                nr, wir = None, None   # WAERME_NOCHMAL_V1: unlesbar -- unbekannt, ob unser now steht; der Waechter nimmt im Zweifel zurueck
            if wir is False:   # Nachpruefer N5: das now eines laufenden oder toten Stellweg-Tests (test.json gesendet now) ist auch unseres
                try:
                    tp_ = os.path.join(self.steller_home, 'treiber', sw, 'test.json')
                    if not os.path.islink(tp_):
                        with open(tp_, encoding='utf-8') as f:
                            t_ = json.loads(f.read(4096))
                        if isinstance(t_, dict) and t_.get('fassung') == 'STELLWEG_TEST_V1' and t_.get('gesendet') == 'now':
                            wir = True
                except (OSError, ValueError):
                    pass
            if verwaist and wir is False:   # WAERME_WAECHTER_V1 (ZP 3): anderer Steller -- nur wenn noch unser now in evcc stehen kann
                continue
            k, _g = GT.kanal_lesen(self.steller_home, sw)
            stand = k.get('stand') if isinstance(k, dict) and isinstance(k.get('stand'), str) else None
            try:
                alter = round(self.uhr() - dt.datetime.fromisoformat(stand).timestamp(), 1) if stand else None
            except ValueError:
                alter = None
            out[sw] = {'url': u, 'nr': nr, 'stand': stand, 'alter_s': alter, 'wir': wir, 'seit': seit}
            if verwaist:   # ZP 3: der evcc-Treiber laeuft nicht mehr (Steller gewechselt), der Kanal gehoert dem neuen Steller -- der Waechter nimmt now sofort zurueck
                out[sw].update(verwaist=True, stand=None, alter_s=None)
        return out

    def evcc_rahmen_zustand(self):   # RAHMEN_WAECHTER_V1
        """-> {evcc_rahmen: {url, wir, seit, stand, alter_s[, verwaist]}} oder {}. Nur mit dem Stellweg evcc_rahmen im Katalog und Steller eigen oder noch
        unserem Wert in evcc (Zustand des Treibers). wir: {residual: [unser, mensch], prio: [unser, mensch]} aus treiber/evcc_rahmen/zustand.json
        (gesendet ohne Antwort zaehlt als unseres, Lauf = gesendet_seit), False ohne unseren Wert, None unlesbar (der Waechter sendet dann nie -- ohne
        die Werte des Menschen weiss er nicht, wohin zurueck). Der Waechter in Home Assistant setzt mit url die Felder auf den Wert des Menschen."""
        sw = 'evcc_rahmen'
        b_ = self._basis_holen()
        if b_ is None or not isinstance((b_[0].katalog().get('stellwege') or {}).get(sw), dict):
            return {}
        try:
            verwaist = b_[0].stellweg(sw).get('steller') != 'eigen'
        except Exception:   # noqa: BLE001
            return {}
        from basis import zugang as z_, treiber_evcc as te_, geraete_tabelle as GT
        wir, seit = False, None
        try:
            zp_ = os.path.join(self.steller_home, 'treiber', sw, 'zustand.json')
            if os.path.islink(zp_):
                raise ValueError('Verweis')
            with open(zp_, encoding='utf-8') as f:
                zr_ = (json.loads(f.read(262144)) or {}).get('rahmen') or {}
            m_ = zr_.get('mensch') if isinstance(zr_.get('mensch'), dict) else {}
            ok_ = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x == x
            Q_ = [(zr_.get(w_), zr_.get(s_)) for w_, s_ in (('wir', 'wir_seit'), ('gesendet', 'gesendet_seit')) if isinstance(zr_.get(w_), dict)]   # Zweitpruefer 1: beide sind unsere
            if Q_:
                if not all(ok_(m_.get(k)) for u_, _s in Q_ for k in ('residual', 'prio') if ok_(u_.get(k))):
                    wir = None   # unser Wert ohne Wert des Menschen: wohin zurueck, ist unbekannt
                else:
                    wir = {}
                    for k in ('residual', 'prio'):   # [unser, mensch, weitere eigene Werte ...] -- nur Werte, die vom Menschen abweichen
                        us_ = []
                        for u_, _s in Q_:
                            if ok_(u_.get(k)) and abs(float(u_[k]) - float(m_[k])) > 1.0 and float(u_[k]) not in us_:
                                us_.append(float(u_[k]))
                        if us_:
                            wir[k] = [us_[0], float(m_[k])] + us_[1:]
                    wir = wir or False
                ss_ = [float(x) for _u, x in Q_ if ok_(x)]
                seit = round(max(ss_), 3) if ss_ else None
            for nr_, p_ in sorted((zr_.get('preis') or {}).items()):   # PREISGRENZE_V1: grenze_<n>: [unser, mensch | None, weitere eigene]
                us_ = []
                for x_ in ([p_['wir']] if 'wir' in p_ else []) + list(p_.get('gesendet') or []):
                    if ok_(x_) and x_ not in us_ and not (ok_(p_['mensch']) and abs(x_ - p_['mensch']) <= 5e-5):
                        us_.append(x_)
                if us_ and wir is not None:
                    wir = dict(wir or {}, **{'grenze_%s' % nr_: [us_[0], p_['mensch']] + us_[1:]})
                    seit = max([x_ for x_ in (seit, p_.get('seit'), p_.get('gesendet_seit')) if ok_(x_)], default=None)
        except FileNotFoundError:
            wir = False   # der Treiber lief hier nie
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            wir = None
        if verwaist and wir is False:
            return {}
        u = str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip()
        try:
            u = te_.EvccGeraet(u).url if u else None
        except ValueError:
            u = None
        k, _g = GT.kanal_lesen(self.steller_home, sw)
        stand = k.get('stand') if isinstance(k, dict) and isinstance(k.get('stand'), str) else None
        try:
            alter = round(self.uhr() - dt.datetime.fromisoformat(stand).timestamp(), 1) if stand else None
        except ValueError:
            alter = None
        e = {'url': u, 'wir': wir, 'seit': seit, 'stand': stand, 'alter_s': alter}
        if verwaist:   # Steller gewechselt: der Treiber laeuft nicht mehr -- der Waechter nimmt unseren Wert sofort zurueck
            e.update(verwaist=True, stand=None, alter_s=None)
        return {sw: e}

    def standort_lage_zustand(self):   # STANDORT_LAGE_ZUSTAND_V1 (S3)
        """-> {overlay: true, angewandt, grund} wenn ANLAGE_DIR/anlage_app.json liegt, sonst None. angewandt gemessen: anlage.json traegt
        app_overlay.md5 = md5-8 der Overlay-Bytes. grund (nur nicht angewandt): aus standort_lage.json (start.py), wenn sie dieses Overlay meint. Wirft nie."""
        try:
            ad = self._ordner()
            if not ad:
                return None
            op = os.path.join(ad, OVERLAY_DATEI)
            if not os.path.lexists(op):
                return None
            md = None
            if not os.path.islink(op):
                try:
                    with open(op, 'rb') as f:
                        b_ = f.read(OVERLAY_MAX + 1)
                    md = hashlib.md5(b_).hexdigest()[:8] if len(b_) <= OVERLAY_MAX else None
                except OSError:
                    md = None
            try:
                with open(os.path.join(ad, 'anlage.json'), 'rb') as f:
                    s_ = json.loads(f.read().decode('utf-8'))
                ao = s_.get('app_overlay') if isinstance(s_, dict) else None
                am = ao.get('md5') if isinstance(ao, dict) else None
            except Exception:   # noqa: BLE001
                am = None
            out = {'overlay': True, 'angewandt': md is not None and am == md, 'grund': None}
            if not out['angewandt']:
                L, _g = _schutz_json(os.path.join(ad, LAGE_DATEI))
                if isinstance(L, dict) and L.get('fassung') == LAGE_FASSUNG and L.get('md5') == md and isinstance(L.get('grund'), str) and L['grund'].strip():
                    out['grund'] = L['grund'][:300]
                elif md is None:
                    out['grund'] = 'anlage_app.json unlesbar (Verweis oder zu gro\u00df) -- nicht angewandt'
                elif am is not None:
                    out['grund'] = 'anlage.json tr\u00e4gt ein anderes Overlay (%s statt %s) -- ge\u00e4ndert seit dem Mischen? App neu starten' % (str(am)[:8], md)
                else:
                    out['grund'] = 'Overlay liegt, ist aber nicht angewandt (Grund unbekannt: standort_lage.json fehlt oder meint ein anderes Overlay) -- App neu starten'
            return out
        except Exception as x:   # noqa: BLE001
            return {'overlay': True, 'angewandt': False, 'grund': 'Lage nicht lesbar (%s)' % type(x).__name__}

    # -- Stuetze (STUETZE_V1, MOTOR_V9)
    def stuetze(self, nur=None):
        """eine Auflistung (stuetze_bilden), gemerkt fuer den Zustand; ein neuer Grund fuer 503 steht einmal in fehler (ohne Pfad).
        nur: ein Datei-Abruf -- die Auflistung gilt STUETZE_CACHE_S lang fuer dieselbe Standort-Datei (Bytes gleich); die Datei selbst wird je
        Abruf neu, rennfest und mit allen Verboten gelesen. -> wie stuetze_bilden (inhalt nur mit nur)."""
        try:
            roh = _stuetze_roh(self.home)
        except StuetzeFehler as e:
            roh, code, d, inhalt = None, 503, {'fehler': 'Stuetze: %s' % e}, None
        else:
            code = None
        if code is None:
            with self.lock:
                c_ = self.stuetze_cache
            if nur is not None and c_ and roh is not None and c_['roh'] == roh and self.uhr() - c_['t'] < STUETZE_CACHE_S:
                code, d = 200, c_['d']
            else:
                code, d, _i = stuetze_bilden(self.home, None, roh=roh) if roh is not None else (404, {'fehler': 'keine Stuetze'}, None)
                if code == 200:
                    with self.lock:
                        self.stuetze_cache = {'t': self.uhr(), 'roh': roh, 'd': d}
            inhalt = None
            if code == 200 and nur is not None and nur in d['_wo']:
                i = d['_wo'][nur]
                try:
                    r = stuetze_eine(os.path.realpath(self.home), nur, d['_E'][i - 1], i)
                except StuetzeFehler as x:
                    code, d, r = 503, {'fehler': 'Stuetze: %s' % x}, None
                except (OSError, ValueError, RuntimeError):
                    r = None
                inhalt = r[0] if r else None
        grund = d.get('fehler') if code == 503 else None
        with self.lock:
            alt = self.stuetze_letzt
            if nur is None or code != 200 or alt is None:
                self.stuetze_letzt = {'um': jetzt_iso(self.uhr()), 'code': code, 'dateien': len(d.get('dateien') or []) if code == 200 else None,
                                      'verweigert': d.get('verweigert') if code == 200 else None, 'grund': grund}
            self.stuetze_zaehl['listen'] += 1
        if grund and (alt is None or alt.get('grund') != grund):
            self.fehl(grund)
        return code, d, inhalt

    def stuetze_sicher(self, nur=None):
        """wie stuetze(), wirft nie: eine unerwartete Ausnahme ist 503 mit der Fehlerart (ohne Text: der koennte einen Pfad tragen)"""
        try:
            return self.stuetze(nur)
        except Exception as e:   # noqa: BLE001
            g = 'Stuetze: interner Fehler (%s)' % type(e).__name__
            self.fehl(g)
            return 503, {'fehler': g}, None

    def stuetze_zustand(self):
        """-> {an, eintraege, dateien, verweigert, grund, gelistet_um, abrufe}: die Standort-Datei je Aufruf (klein), Zahlen der letzten Auflistung.
        Wirft nie."""
        try:
            try:
                E, grund = stuetze_liste_lesen(self.home), None
            except StuetzeFehler as e:
                E, grund = None, 'Stuetze: %s' % e
            with self.lock:
                l_ = dict(self.stuetze_letzt or {})
                z_ = dict(self.stuetze_zaehl)
            if E is None and grund is None:
                return {'an': False, 'eintraege': 0, 'dateien': 0, 'verweigert': 0, 'grund': 'aus: keine Standort-Datei', 'gelistet_um': None, 'abrufe': z_['abrufe']}
            if grund is None and l_.get('code') == 503:
                grund = l_.get('grund')
            return {'an': grund is None, 'eintraege': len(E or []), 'dateien': l_.get('dateien'), 'verweigert': l_.get('verweigert'), 'grund': grund,
                    'gelistet_um': l_.get('um'), 'abrufe': z_['abrufe']}
        except Exception as e:   # noqa: BLE001 -- der Zustand faellt nie an der Stuetze
            return {'an': False, 'eintraege': 0, 'dateien': None, 'verweigert': None, 'grund': 'Stuetze: %s' % type(e).__name__, 'gelistet_um': None, 'abrufe': None}

    # -- Schutz (SCHREIBWEG_V1)
    def _basis_holen(self):
        """-> (anlage, treiber) oder None (Grund in self.basis_fehler). Laedt ~/basis wie mitschnitt.py (sys.path + import); liest Katalog und
        Standort neu, wenn sich eine der zwei Dateien geaendert hat."""
        if self.basis is None:
            try:
                if not os.path.isfile(os.path.join(self.home, 'basis', 'anlage.py')):
                    raise ImportError('~/basis/anlage.py fehlt')
                sys.path.append(self.home) if self.home not in sys.path else None
                from basis import anlage as a_, treiber as t_
                self.basis = (a_, t_)
            except Exception as e:
                if self.basis_fehler is None:
                    self.fehl('Schutz: basis nicht ladbar (%s) -- keine Stellwege im Schutz' % str(e)[:160])
                self.basis_fehler = 'basis nicht ladbar: %s' % str(e)[:160]
                return None
        a_ = self.basis[0]
        try:
            o = a_.ordner()
            st = tuple(self._mtime(os.path.join(o, n)) for n in ('katalog.json', 'anlage.json'))
            if st != self.basis_stand:
                a_.neu_laden()
                self.basis_stand = st
        except Exception:
            pass
        self.basis_fehler = None
        return self.basis

    def schutz_stellwege(self):
        """-> (Stellwege des Katalogs mit Test [Reihenfolge des Katalogs], die ohne Test, fehler | None)"""
        b = self._basis_holen()
        if b is None:
            return [], [], self.basis_fehler
        try:
            KS = b[0].katalog().get('stellwege')
            if not isinstance(KS, dict):
                return [], [], 'Katalog ohne stellwege'
            mit = [n for n, x_ in KS.items() if isinstance(x_, dict) and isinstance(x_.get('test'), list) and x_['test']]
            return mit, [n for n in KS if n not in mit], None
        except Exception as e:
            return [], [], 'Katalog nicht lesbar: %s' % str(e)[:160]

    def an_pruefen(self, name, eintrag):
        """darf der Stellweg name wieder nach Plan laufen? -> (bool, Klartext). (a) nicht in nicht_scharf des Standorts UND ((b) bestandener
        Stellweg-Test des heutigen Stellers ODER (c) der Eintrag ist die eigene Sicherheitspause nach einem Absturz)."""
        wer = ANZEIGE.get(name, name)
        b = self._basis_holen()
        if b is None:
            return False, '%s: der Motor kann den Standort nicht lesen (%s)' % (wer, self.basis_fehler)
        a_, t_ = b
        try:
            N = a_.nicht_scharf()
        except Exception as e:
            return False, '%s: der Eintrag "nicht scharf" des Standorts ist nicht lesbar (%s)' % (wer, str(e)[:100])
        if isinstance(N, dict) and name in N and not self._nur_test_fehlt(N.get(name), name):
            return False, '%s bleibt im Grundzustand: der Standort sagt "nicht scharf" (%s)' % (wer, str(N.get(name))[:100])   # e3212b: Woerter fuer Menschen
        if isinstance(eintrag, dict) and str(eintrag.get('grund') or '').startswith(ABSTURZ_GRUND):
            return True, ''
        try:
            sw, g = t_.stellweg_holen(name, None, a_)
        except Exception as e:
            sw, g = None, str(e)
        if sw is None:
            return False, '%s: wer stellt, ist nicht lesbar (%s)' % (wer, str(g)[:100])
        tb = test_bestanden(self.home, name, sw.get('steller'), self.uhr())
        if tb['bestanden_am'] is None:
            return False, ('%s: kein bestandener Test f\u00fcr den heutigen Steller (%s) in den letzten %d Tagen -- erst den Test laufen lassen, dann '
                           'nach Plan' % (wer, sw.get('steller'), TEST_TAGE))
        if isinstance(eintrag, dict) and str(eintrag.get('grund') or '').startswith(self._st_mod().GRUND_ANFANG):   # SELBSTTEST_GERAETE_V1
            best = _test_best(self.home, name, sw.get('steller'), self.uhr())
            try:
                seit = dt.datetime.fromisoformat(str(eintrag.get('seit'))).timestamp()
            except (TypeError, ValueError):
                seit = None
            if best is None or seit is None or best[0] <= seit:
                return False, ('%s: nach dem Update braucht es einen bestandenen Test, der j\u00fcnger ist als das Abschalten (%s) -- erst den Test '
                               'laufen lassen, dann nach Plan' % (wer, str(eintrag.get('seit'))[11:16] or '?'))
        return True, ''

    def _sperren(self):   # GEPRUEFT_AN_V1: nicht_scharf des Standorts oder None. Wirft nie.
        try:
            N = self._basis_holen()[0].nicht_scharf()
            return N if isinstance(N, dict) else None
        except Exception:   # noqa: BLE001
            return None

    def _nur_test_fehlt(self, grund, name):   # GEPRUEFT_AN_V1
        """steht der Stellweg nur deshalb auf "nicht scharf", weil beim Uebernehmen der Schalt-Test noch fehlte -- und gehoert der Standort der App? Auch der Grund
        "fuer den Steller ... gibt es keinen Stellweg-Test", wenn der Katalog von heute einen hat (Waermepumpe ueber Home Assistant bis Paket 44)."""
        if not GEPRUEFT_AN or not grund:
            return False
        if str(grund).endswith(KEIN_TEST_ENDE):
            try:
                A = self._basis_holen()[0]
                if A.stellweg(name).get('steller') not in (A.katalog()['stellwege'][name].get('test') or []):
                    return False
            except Exception:   # noqa: BLE001
                return False
        elif not str(grund).startswith(OHNE_TEST_ANFANG):
            return False
        return self._standort_lage()[0] is not None and self._rechner_da() is None

    def _geprueft_frei(self, name):   # GEPRUEFT_AN_V1
        """Einschalten nach bestandenem Schalt-Test: der Eintrag nicht_scharf "ohne bestandenen Stellweg-Test" aus der Basis (sonst braeuchte es ein zweites
        Uebernehmen, das nirgends steht). Unter motor.lock. Es zaehlt derselbe Test wie beim Uebernehmen (Steller, je Geraet dieselbe Entity). -> Grund oder None"""
        b = self._basis_holen()
        N = b[0].nicht_scharf() if b is not None else None
        if not isinstance(N, dict) or name not in N:
            return None
        if not self._nur_test_fehlt(N[name], name):
            return str(N[name])[:100]
        L = self._standort_lage()
        if L[0] is None:
            return str(L[1])[:160]
        A, ad, basis, _roh = L
        ov, g_ov = overlay_lesen(ad)
        if g_ov:
            return str(g_ov)[:160]
        UM, P, KAT = self._ueb_mod(A), self._pruef_instanz(A), A.katalog()
        S = json.loads(json.dumps(basis))
        ns = S.get('nicht_scharf') if isinstance(S.get('nicht_scharf'), dict) else {}
        with self.lock:
            st = P.steller_mit(A.standort(), kat=KAT).get(name)
            if (name, st) not in UM.bestanden_tests(self.home, self.uhr(), UM.stellen_entities(A.standort())):
                return 'kein bestandener Test f\u00fcr das Ger\u00e4t, das heute dort eingetragen ist -- erst den Test laufen lassen'
            ns.pop(name, None)
            bef = [str(x) for x in P.pruefe_mit(S, kat=KAT)]
        bef = bef or (self._befunde_neu(A, S, None, ov)[0] if ov is not None else [])
        if bef:
            return 'der Standort ohne diese Sperre hat einen Befund (%s)' % str(bef[0])[:120]
        self._basis_setzen(A, ad, (json.dumps(S, ensure_ascii=False, indent=1) + '\n').encode('utf-8'), ov)
        return None

    def _nicht_im_not_aus(self, ohne_test, fehler):
        """die Stellwege der Absicht ohne Treiber (der Not-Aus wirkt dort nicht): Katalog ohne Test, die in der juengsten Absicht stehen;
        ohne Absicht die, fuer die dieser Standort einen Steller hat; ohne Katalog die feste Liste."""
        a, g = _schutz_json(os.path.join(self.home, 'verteiler', 'absicht.json'))
        sws = a.get('stellwege') if isinstance(a, dict) else None
        liste = list(NICHT_IM_NOT_AUS_FEST) if fehler else list(ohne_test)
        if isinstance(sws, dict):
            return [n for n in liste if n in sws]
        if fehler:
            return liste
        out = []
        for n in liste:
            try:
                if self.basis[0].stellweg(n).get('steller') != 'niemand':
                    out.append(n)
            except Exception:
                pass
        return out

    def _regelt_selbst(self):   # NUR_ZEIGEN_V1
        """was auch bei "Nur zeigen" weiter schaltet, weil es ohne die App laeuft: das kann sie nicht abschalten, also sagt sie es. -> [Worte]. Wirft nie."""
        out = []
        try:
            from basis import zugang as z_
            if str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip():
                out.append('evcc mit seinen eigenen Einstellungen')
        except Exception:   # noqa: BLE001
            pass
        try:
            if any(d_.get('platz') == 'hausakku' for d_ in self._basis_holen()[0].dinge()):
                out.append('der Wechselrichter mit dem Hausakku')
        except Exception:   # noqa: BLE001
            pass
        return out + ['eigene Automationen in Home Assistant']

    def _nach_absturz_an(self, von):   # ABSTURZ_STELLEN_V1
        """"Ab jetzt stellen" (nur Admins) ist auch die Antwort auf die eigene Sperre nach einem Absturz: was sie ausgeschaltet hat, laeuft wieder nach Plan, sonst sagte die
        Seite, die App stelle, und nichts geschaehe. Was jemand von Hand oder das Update ausgeschaltet hat, bleibt aus. Dieselben Pruefungen wie beim Einschalten. Unter motor.lock."""
        sws = scharf_lesen(self.ort)
        if not sws:
            return
        gopt, tests, um, an = self.nur_mit_ja(), self._tests(), jetzt_iso(self.uhr()), []
        for n in sorted(x for x, e in sws.items() if _absturz_aus(e)):
            t_ = tests.get(n) or {}
            try:
                grund = 'ein Schalt-Test ist noch offen' if t_.get('phase') == 'laeuft' or t_.get('offen') else (self.an_pruefen(n, sws[n])[1] or self._geprueft_frei(n))
            except Exception as x:   # noqa: BLE001
                grund = str(x)[:120] or type(x).__name__
            if grund:
                self._schutz_log('scharf %s bleibt aus (%s)' % (n, grund))
                continue
            sws.pop(n)
            if n in gopt:   # GERAETE_SCHARF_V1
                sws[n] = {'scharf': True, 'seit': um, 'von': von, 'grund': 'von Hand an'}
            an.append(n)
        if an:
            schutz_atomar(os.path.join(self.ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': sws})
            self.absturz_text = None
            for n in an:
                self._schutz_log('scharf %s an (von %s)' % (n, von))

    def _schaltet(self, sws, nz):   # NUR_ZEIGEN_V1
        """-> [{name, wort}]: was die App schaltet, sobald sie stellen darf, die Waermepumpe eingeschlossen. Bei "Nur zeigen" raeumen manche Treiber ihren Marker:
        dann gilt, was davor in der Liste stand, ohne das inzwischen Ausgeschaltete. Nach einem Neustart mitten darin zaehlt der eigene Eintrag oder der Marker;
        steht ein Weg ohne beides da, weiss es die App nicht genau: None (die Seite sagt dann "alle eingeschalteten Geraete"). Wirft nie."""
        if nz and sws:   # ABSTURZ_STELLEN_V1: auch das kommt mit "Ab jetzt stellen" zurueck
            sws = {n: {'scharf': True} if _absturz_aus(e) and not e.get('ohne_freigabe') else e for n, e in sws.items()}
        jetzt = self._stellt(sws, None, None)
        if not nz:
            self._schaltet_vor = jetzt
            return jetzt
        alle, da = self._stellt(sws, None, None, alles=True), {x['name'] for x in jetzt or []}
        if alle is None:
            return None
        vor = {x['name'] for x in getattr(self, '_schaltet_vor', None) or []}
        mit = lambda n: n in da or n in vor or isinstance((sws or {}).get(n), dict)
        if not vor and not all(mit(x['name']) for x in alle):
            return None
        return [x for x in alle if mit(x['name'])]

    def _haelt_an(self, sws):   # HAELT_AN_V1
        """-> [{name, wort}]: was der Not-Aus an diesem Standort wirklich anhaelt -- jeder Stellweg, der hier einen Steller hat, nicht in nicht_scharf steht,
        dessen Treiber-Marker liegt und der nach Plan laeuft. Nie die Waermepumpe (WP_NOT_AUS_V1: sie hat ihren eigenen Knopf). Im Not-Aus haelt
        _haelt_bleibt die Liste fest. None, wenn der Standort nicht lesbar ist. Wirft nie."""
        b = self._basis_holen()
        if b is None or sws is None:
            return None
        try:
            A_ = b[0]
            KS, N = A_.katalog().get('stellwege') or {}, A_.nicht_scharf() or {}
            G = {e['stellweg']: e for e in (self._geraete() or {}).get('geraete') or [] if e.get('stellweg')}
            out = []
            for n in list(KS) + sorted(x for x in G if x not in KS):
                g = G.get(n) or {}
                if n == 'sg_ready' or g.get('art') == 'wp' or n in N or not os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):
                    continue
                e = sws.get(n)
                if (n in G and g.get('app')) or self._evcc_akku(n):
                    an = isinstance(e, dict) and e.get('scharf') is True   # GERAETE_SCHARF_V1: ein Geraet nur mit Eintrag true
                else:
                    an = (e is None or e.get('scharf') is True) and A_.stellweg(n).get('steller') != 'niemand'
                if an:
                    out.append({'name': n, 'wort': HAELT_WORT.get(n) or str(g.get('name') or n)[:60]})
            return out
        except Exception:   # noqa: BLE001
            return None

    def _haelt_bleibt(self, ha, na, sws):   # HAELT_BLEIBT_V1 (23.12.2026)
        """Hausakku-Gruppe und Zusatzakku raeumen im Not-Aus nach einer Minute ihren Marker; die Liste nannte sie dann nicht mehr, obwohl sie angehalten sind.
        Solange der Not-Aus gilt, bleibt stehen, was davor in der Liste stand -- ausser es wurde inzwischen ausgeschaltet. Nur Anzeige. Wirft nie."""
        if na is None:
            self._haelt_vor = ha
            return ha
        vor = getattr(self, '_haelt_vor', None)
        if not vor or ha is None or sws is None:
            return ha
        def noch(n):   # weder ausgeschaltet noch inzwischen am Standort abgemeldet
            try:
                A_ = self._basis_holen()[0]
                return (sws.get(n) or {'scharf': True}).get('scharf') is True and n not in (A_.nicht_scharf() or {}) and A_.stellweg(n).get('steller') not in (None, 'niemand')
            except Exception:   # noqa: BLE001
                return False
        jetzt = {x['name'] for x in ha}
        an = [x for x in vor if x['name'] in jetzt or noch(x['name'])]
        return an + [x for x in ha if x['name'] not in {y['name'] for y in an}]

    def _wp_not_aus_frei(self, A_, g, st):   # STELLT_ECHT_V1
        """laeuft die Waermepumpe im Not-Aus weiter? Dieselbe Bedingung wie treiber_geraet.py (WP_NOT_AUS_V1): art wp oder ist_wp; nie ueber evcc, und nie ein
        einfacher Schalter ohne Profil am Stellweg sg_ready."""
        if st != 'ha_profil':
            return False
        if g.get('art') == 'wp':
            return True
        from basis.treiber_geraet import ist_wp
        return ist_wp(A_.geraet(g.get('id')))

    def _wp_haelt(self, sws):   # WP_STEHT_V1
        """-> kann die App die Waermepumpe hier anhalten, und steht sie? None: keine Waermepumpe oder der Standort ist nicht lesbar (dann wie bisher: der Knopf ist da).
        {kann, wie 'aus'|'tiefer'|None, warum (Klartext, wenn nicht; bei kann True: was sie gerade daran hindert), steht True|False|None (None: die App weiss es nicht), wartet}. Wirft nie."""
        b = self._basis_holen()
        if b is None:
            return None
        nein = lambda t: {'kann': False, 'wie': None, 'warum': t, 'steht': None, 'wartet': False}
        try:
            A_ = b[0]
            sw = A_.stellweg('sg_ready')
            if not any(d_.get('platz') == 'waermepumpe' for d_ in A_.dinge()):
                return None
            st = sw.get('steller')
            if st in (None, 'niemand'):
                return nein('Die App steuert deine W\u00e4rmepumpe nicht.')
            if st == 'evcc':
                return nein('Deine W\u00e4rmepumpe l\u00e4uft \u00fcber evcc, und evcc kann sie nicht anhalten.')
            ja = {'kann': True, 'wie': 'aus', 'warum': None, 'steht': None, 'wartet': False}
            e = next((e_ for e_ in (self._geraete() or {}).get('geraete') or [] if e_.get('stellweg') == 'sg_ready'), None)
            g = A_.geraet(e.get('id')) if e else {}
            from basis.treiber_geraet import ist_wp
            if st == 'eigen' or ist_wp(g):
                return ja
            if (g.get('schalten') or {}).get('art') != 'wp':   # ein einfacher Kontakt hebt nur an; mit Ziel nie steht das Haus so, dass sie ohne ihn nicht laeuft
                return ja if A_.ziel('netz_fuer_wp') == 'nie' else nein('Deine W\u00e4rmepumpe h\u00e4ngt an einem Kontakt, der sie nur mehr heizen l\u00e4sst.')
            sp = ((g.get('schalten') or {}).get('griffe') or {}).get('sperren') or []
            if not sp:
                f_ = 'Zweites Relais, das sie sperrt' if (A_.standort().get('antworten') or {}).get('frage.wp_relais') == 'ja' else 'Sperren'   # das Feld heisst wie auf der Seite (RELAIS_FELDER, GRIFF_FELDER)
                return nein('Die App wei\u00df nicht, womit sie deine W\u00e4rmepumpe anh\u00e4lt. Unter \u201eKonfigurieren\u201c bei der W\u00e4rmepumpe das Feld \u201e%s\u201c ausf\u00fcllen.' % f_)
            if (sws or {}).get('sg_ready', {}).get('scharf') is not True or not os.path.exists(os.path.join(self.steller_home, 'treiber', 'sg_ready', 'SCHARF_OK')):
                return nein('Die Automatik der W\u00e4rmepumpe ist aus, sie regelt sich selbst.')
            k = _schutz_json(os.path.join(self.steller_home, 'treiber', 'sg_ready', 'kanal.json'))[0]
            k = k if isinstance(k, dict) and isinstance(k.get('stand'), str) and -60 <= self.uhr() - dt.datetime.fromisoformat(str(k.get('stand'))).timestamp() <= 600 else {}
            st_, hin = k.get('sperre_steht') if isinstance(k.get('sperre_steht'), bool) else None, None
            if st_ is False:
                if str(k.get('status')).startswith('OK: steht auf gesperrt'):   # schon von Hand auf dem Sperrwert: der Treiber hatte nichts zu schreiben (P5-B5)
                    st_ = True
                elif 'nur mit dem Waechter' in str(k.get('grund')) + str(k.get('status')):
                    hin = 'Der Schutz in Home Assistant meldet sich nicht. Ohne ihn h\u00e4lt die App die W\u00e4rmepumpe nicht an.'
            return dict(ja, warum=hin, wie='aus' if any('wert' in s_ and not re.fullmatch(r'-?[0-9.]+', str(s_['wert'])) for s_ in sp) else 'tiefer', steht=st_,
                        wartet='Mindestlauf' in str(k.get('status')))
        except Exception:   # noqa: BLE001
            return None

    def _stellt(self, sws, not_aus, wp_an, alles=False):   # STELLT_ECHT_V1; alles: auch ohne Marker
        """-> [{name, wort}]: was die App in der Hand hat (Sensor 'Motor stellt Geraete'; ohne frischen Plan stellt sie dort den Normalzustand) -- wie _haelt_an, dazu die Waermepumpe (auch
        angehalten: ihr Treiber haelt sie dann auf normal und schreibt weiter). Der Not-Aus haelt alles an ausser der Waermepumpe; stellt evcc sie, haelt er auch sie an (basis/treiber.py). Beim
        Steller eigen zaehlt die eigene Freigabe des Managers mit. sws None (scharf-Datei kaputt) = alle Treiber aus = []. None: Standort unlesbar. Wirft nie."""
        b = self._basis_holen()
        if b is None:
            return None
        if sws is None:
            return []
        try:
            A_ = b[0]
            KS, N = A_.katalog().get('stellwege') or {}, A_.nicht_scharf() or {}
            G = {e['stellweg']: e for e in (self._geraete() or {}).get('geraete') or [] if e.get('stellweg')}
            out = []
            for n in list(KS) + sorted(x for x in G if x not in KS):
                g = G.get(n) or {}
                if n in N or not alles and not os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):
                    continue
                st = A_.stellweg(n).get('steller') if n in KS else g.get('steller')
                e = sws.get(n)
                if n not in KS or (n in G and st == 'ha_profil'):
                    an = st == 'ha_profil' and bool(g.get('app')) and isinstance(e, dict) and e.get('scharf') is True   # GERAETE_SCHARF_V1: ein Geraet nur mit Eintrag true
                elif self._evcc_akku(n):   # AKKU_EVCC_APP_V1
                    an = isinstance(e, dict) and e.get('scharf') is True
                else:
                    an = (e is None or e.get('scharf') is True) and st != 'niemand'
                if n == 'evcc_rahmen' and st != 'eigen':   # Steller evcc: evcc rechnet selbst, die App stellt den Rahmen nicht
                    an = False
                if st == 'eigen' and FREIGABE.get(n) and not alles and not os.path.exists(os.path.join(self.steller_home, FREIGABE[n])):   # alles: der Manager raeumt seine Freigabe bei Nur zeigen selbst
                    an = False
                wp = n == 'sg_ready' or g.get('art') == 'wp'
                if not_aus is not None and not (wp and self._wp_not_aus_frei(A_, g, st)):
                    an = False
                if wp and wp_an is None and (not_aus or {}).get('art') == NUR_ZEIGEN:   # NUR_ZEIGEN_V1: dann laesst die App auch sie los
                    an = False
                if an:
                    out.append({'name': n, 'wort': ('W\u00e4rmepumpe' if wp_an is None else 'W\u00e4rmepumpe (angehalten)') if wp else HAELT_WORT.get(n) or str(g.get('name') or n)[:60]})
            return out
        except Exception:   # noqa: BLE001
            return None

    def _geraete(self):   # GERAETE_ZUSTAND_V1
        """-> die Tabelle der Geraete (basis/geraete_tabelle.py, Standort ueber basis.anlage) oder None (Schalter aus, basis nicht ladbar). Wirft nie."""
        if not GERAETE_ZUSTAND:
            return None
        b = self._basis_holen()
        if b is None:
            return None
        try:
            try:
                from basis import geraete_tabelle as GT
            except ImportError:
                sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from basis import geraete_tabelle as GT
            return GT.tabelle(b[0].ordner(), b[0])
        except Exception:
            return None

    def geraete_stellwege(self):   # GERAETE_ZUSTAND_V1
        """-> die Stellwege der Geraete, die die App stellen darf (Steller ha_profil), sortiert; [] ohne Geraete."""
        T = self._geraete()
        return sorted({e['stellweg'] for e in (T or {}).get('geraete') or [] if e.get('app') and e.get('stellweg')})

    def nur_mit_ja(self):   # AKKU_EVCC_APP_V1
        """-> die Stellwege, die nur mit Eintrag true in scharf.json an sind: die Geraete und der Hausakku mit Steller evcc (die App laedt ihn aus dem Netz,
        also erst nach dem Test und von Hand). Der Hausakku mit eigenem Treiber bleibt ohne Eintrag an."""
        return sorted(set(self.geraete_stellwege()) | ({'hausakku'} if self._evcc_akku('hausakku') else set()))

    def _kanal_wartet(self, sw, kg):   # ERSTER_PLAN_WARTET_V1
        """Kanal eines Geraets fehlt, weil sein Treiber noch nicht laufen konnte -> der Satz dazu, sonst None. Ohne Absicht laeuft kein Treiber; mit ihr hat er
        GERAET_KANAL_ALT_S Zeit, danach ist der fehlende Kanal ein Fehler. Nur fuer die Anzeige: status und wort bleiben Fehler. Wirft nie."""
        ab = self.__dict__.setdefault('_kanal_fehlt_ab', {})
        if kg != 'fehlt':
            ab.pop(sw, None)
            return None
        if not os.path.lexists(os.path.join(self.steller_home, 'verteiler', 'absicht.json')):   # dort liest sie der Treiber
            ab.pop(sw, None)
            return WARTET_ERST
        return 'startet gerade' if 0 <= self.uhr() - ab.setdefault(sw, self.uhr()) <= GERAET_KANAL_ALT_S else None

    def geraete_zustand(self):   # GERAETE_ZUSTAND_V1
        """-> {<stellweg>: {id, name, status, wort, grund, stufe, steller, scharf, stellt_hier, zeuge, stand, alter_s}} je Geraet; {} ohne Geraete.
        Wirft nie (ein Fehler je Geraet steht in status/grund)."""
        T = self._geraete()
        if not T or not T.get('geraete'):
            return {}
        from basis import geraete_tabelle as GT
        sws = scharf_lesen(self.ort)
        jetzt = self.uhr()
        out = {}
        A_ = (self._basis_holen() or (None,))[0] if (GERAETE_FOLGE or PROBE or KLARTEXT_ZUSTAND) else None   # PROFIL_SCHUTZ_FELDER_V1; PROBE_V1 (satz); KLARTEXT_ZUSTAND_V1
        pj = probe_lesen(self.ort) if PROBE else {}   # PROBE_V1: die Auftraege, einmal je Zustand gelesen
        if KLARTEXT_ZUSTAND:   # KLARTEXT_ZUSTAND_V1 (V16): Anmeldungen, Overlay und Tests einmal je Zustand
            an_ = anmeldung_lesen(self.ort) if ANMELDUNG else {}
            try:
                ov_ids = overlay_ids(overlay_lesen(A_.ordner())[0]) if A_ is not None else set()
            except Exception:   # noqa: BLE001
                ov_ids = set()
            if STELLWEG_TEST_APP and self.test_prozesse:
                self.tests_ernten()
        nm_ = set(self.nur_mit_ja()) if AUTOMATIK_AUS else set()
        for e in T['geraete']:
            sw = e.get('stellweg')
            if not sw or e.get('steller') != GT.STELLER_APP:   # nur die Geraete, die die App stellt (Steller ha_profil); die anderen stellt HA
                continue
            try:
                k, kg = GT.kanal_lesen(self.steller_home, sw)
                if not e.get('app'):   # Steller ha_profil, aber der Standort sperrt das Geraet (Grund): Fehler, nie ein Wort aus einem alten Kanal
                    k, kg = None, 'gesperrt -- Standort: %s' % (e.get('grund') or 'nicht stellbar')[:160]
                stand = k.get('stand') if isinstance(k, dict) and isinstance(k.get('stand'), str) else None
                try:
                    alter = round(jetzt - dt.datetime.fromisoformat(stand).timestamp(), 1) if stand else None
                except (TypeError, ValueError):
                    alter = None
                st = k.get('stufe') if isinstance(k, dict) else None
                out[sw] = {'id': e.get('id'), 'name': e.get('name'),
                           'status': (str(k.get('status'))[:300] if k.get('status') is not None else None) if isinstance(k, dict) else 'FEHLER: Kanal %s' % kg,
                           'wort': geraet_wort(k, alter),
                           'grund': (str(k.get('grund'))[:300] if k.get('grund') is not None else None) if isinstance(k, dict) else (e.get('grund') or 'Kanal %s' % kg),
                           'stufe': st if isinstance(st, int) and not isinstance(st, bool) else None, 'steller': e.get('steller'),
                           'scharf': bool(e.get('app')) and isinstance(sws, dict) and isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True,
                           'stellt_hier': dict(k['stellt_hier']) if isinstance(k, dict) and isinstance(k.get('stellt_hier'), dict) else {},   # RUECKZUG_V1, STELLT_HIER_ALT_V1
                           'zeuge': k.get('zeuge') if isinstance(k, dict) and isinstance(k.get('zeuge'), dict) else None,
                           'stand': stand, 'alter_s': alter, 'basis': geraet_basis(e, k, self.steller_home) if isinstance(k, dict) else None}   # BASIS_ZUSTAND_V1
                if e.get('art') in ('wp', 'leistung', 'thermostat'):   # STROMHEIZUNG_V1; WP_WAECHTER_V1: nur die Waermepumpe ueber Griffe und die stufenlose Leistung (LEISTUNG_V1) tragen art (sonst byte-gleich) -- die Integration erkennt daran, wie sie zuruecknimmt
                    out[sw]['art'] = e['art']
                wa_ = self._kanal_wartet(sw, kg)
                if wa_:   # ERSTER_PLAN_WARTET_V1: das Feld gibt es nur so lange
                    out[sw]['wartet'] = wa_
                fo_ = [x_ for x_ in k['folgt'] if isinstance(x_, str)] if e.get('art') == 'wp' and isinstance(k, dict) and isinstance(k.get('folgt'), list) else []
                if e.get('art') == 'wp' and isinstance(k, dict) and isinstance(k.get('am_geraet_aus'), str):   # GERAET_AUS_V1: seit wann jemand anders sie am Geraet ausgeschaltet hat (sonst fehlt das Feld)
                    out[sw]['am_geraet_aus'] = k['am_geraet_aus']
                an_w = {x_: _akku_wert(v_) for x_, v_ in k['angesagt'].items() if x_ in out[sw]['stellt_hier']} if isinstance(k, dict) and isinstance(k.get('angesagt'), dict) else {}
                an_w = {x_: v_ for x_, v_ in an_w.items() if v_ is not None}
                if an_w:   # WERT_ANGESAGT_V1: gleich stellt die App dort einen anderen Wert -- der Schutz der Integration nimmt den alten und den neuen zurueck (sonst fehlt das Feld)
                    out[sw]['angesagt'] = an_w
                if fo_:   # WP_LEISTUNG_V1: Entities, deren Zahl jede Minute folgt; das Feld gibt es nur mit ihnen
                    out[sw]['folgt'] = fo_
                if e.get('art') in ('akku', 'wp') and isinstance(k, dict) and isinstance(k.get('knopf'), list) and k['knopf']:   # KNOPF_V1: was der Schutz der Integration nach dem Zurueckstellen druecken muss (sonst fehlt das Feld)
                    out[sw]['knopf'] = [x_ for x_ in k['knopf'][:8] if isinstance(x_, str) and x_ in (e.get('entities') or [])]
                if GERAETE_FOLGE:   # GERAETE_FOLGE_V1 (V14)
                    out[sw].update(profil=e.get('profil') if isinstance(e.get('profil'), str) else None, folge=geraet_folge(k), meldung=geraet_meldung(k),
                                   ha_regel=[a_ for a_ in (e.get('ha_regel') or []) if isinstance(a_, str)],   # PROFIL_SCHUTZ_FELDER_V1
                                   platzhalter=geraet_platzhalter(A_, e.get('id'), e.get('profil')) if e.get('app') and A_ is not None else ({} if not e.get('profil') else None))
                if PROBE:   # PROBE_V1 (V15): formel, probe, satz
                    out[sw].update(soll=dict(k['soll']) if isinstance(k, dict) and isinstance(k.get('soll'), dict) else None,   # PROBE_V1 (Nachtrag): Regel-Soll des Kanals
                                   formel=geraet_formel(k), probe={'auftrag': pj.get(sw), 'kanal': k.get('probe') if isinstance(k, dict) and isinstance(k.get('probe'), dict) else None},
                                   satz=self.geraet_satz(A_, e.get('id'), k) if e.get('app') else None)
                    if PROBE_KLARTEXT and out[sw]['probe']['kanal'] is not None:   # PROBE_KLARTEXT_V1 (V18): nur mit Feld probe im Kanal
                        out[sw]['probe']['klartext'] = self.geraet_probe_klartext(out[sw]['probe']['kanal'])
                if KLARTEXT_ZUSTAND:   # KLARTEXT_ZUSTAND_V1 (V16): grund_klartext, test, anmeldung, quelle
                    nicht_an = isinstance(k, dict) and str(k.get('status')).startswith(NICHT_ANGEKOMMEN)   # NICHT_ANGEKOMMEN_V1
                    out[sw].update(grund_klartext=self.geraet_klartext(A_, e.get('id'), 'FEHLER: Schreiben: kam nicht an' if nicht_an else k.get('grund') if isinstance(k, dict) else None, self._plan_grund(k) if e.get('art') in ('wp', 'akku') and isinstance(k, dict) else None, k) if e.get('app') else None,
                                   test=self.geraet_test(sw) if STELLWEG_TEST_APP else {'phase': 'keiner', 'stand': None, 'grund': None},
                                   anmeldung=an_.get(sw), quelle='app' if e.get('id') in ov_ids else 'basis', **self.geraet_modus_normal(A_, e.get('id')))
                    ho_ = self.horcht(A_, e.get('id')) if GLEICH and e.get('app') else []
                    if ho_:   # GLEICH_V1: darauf hoert die Integration (nur an Geraeten mit Fernstart, sonst fehlt das Feld)
                        out[sw]['horcht'] = ho_
                    if out[sw]['grund_klartext'] and an_.get(sw):
                        out[sw]['grund_klartext'] += frist_satz(an_[sw], k)   # FRIST_SATZ_V1
                    sw_an = sws.get(sw) if isinstance(sws, dict) else None
                    aus_ = AUTOMATIK_AUS and isinstance(sws, dict) and (sw_an.get('scharf') is False if isinstance(sw_an, dict) else sw in nm_)
                    if (aus_ and out[sw].get('grund_klartext') and str(k.get('status')).startswith(('OK', 'SCHATTEN')) and not k.get('probe') and out[sw]['test'].get('phase') != 'laeuft'
                            and 'empfehlung' not in k):   # AUTOMATIK_AUS_V1: was die Regel gerade wartet, zaehlt nicht, solange hier niemand schaltet
                        out[sw]['grund_klartext'] = AUTOMATIK_AUS_TEXT
                    if wa_ and out[sw]['grund_klartext'] is None:   # WARTET_KLAR_V1: vor dem ersten Lauf des Treibers sagt das Fenster, worauf es wartet
                        out[sw]['grund_klartext'] = AUTOMATIK_AUS_TEXT if aus_ else (plan_lage_lesen(self.home, jetzt) or WARTET_PLAN) if wa_ == WARTET_ERST else WARTET_START
                if START_MELDUNG and isinstance(k, dict) and isinstance(k.get('einmal'), dict) and 'programm' in k['einmal']:   # START_MELDUNG_V1: nur Geraete, deren Programm die App kennt (sonst byte-gleich)
                    out[sw]['einmal'] = {f_: (str(k['einmal'][f_])[:60] if k['einmal'].get(f_) is not None else None) for f_ in ('phase', 'start', 'geplant', 'geplant_ende', 'fertig_bis', 'programm', 'unbereit', 'ohne_lauf')}
                if isinstance(k, dict) and isinstance(k.get('empfehlung'), dict):   # EMPFEHLUNG_PLAN_V1: nur an 'Nur empfehlen' (sonst fehlt das Feld)
                    out[sw]['empfehlung'] = {f_: str(k['empfehlung'].get(f_))[:40] for f_ in ('start', 'ende')}
                if ANMELDUNG_ABLAUF and sw in self.anmeldung_ende:   # ANMELDUNG_ABLAUF_V1: nur nach einem Ablauf (24 h), sonst fehlt das Feld
                    ae_ = self.anmeldung_ende[sw]
                    if jetzt - ae_.get('t', 0) <= ANMELDUNG_ENDE_HALTEN_S and sw not in an_:
                        out[sw]['anmeldung_ende'] = {'um': ae_['um'], 'grund': ae_['grund']}
                if e.get('grund') and isinstance(k, dict):
                    out[sw]['grund'] = '%s (Standort: %s)' % (out[sw]['grund'] or '-', e['grund'][:120])
            except Exception as x:
                out[sw] = {'id': e.get('id'), 'name': e.get('name'), 'status': 'FEHLER: %s' % type(x).__name__, 'wort': GERAET_WORTE[4], 'grund': str(x)[:120],
                           'stufe': None, 'steller': e.get('steller'), 'scharf': False, 'stellt_hier': {}, 'zeuge': None, 'stand': None, 'alter_s': None,
                           'basis': None}
                if GERAETE_FOLGE:   # GERAETE_FOLGE_V1 (V14)
                    out[sw].update(profil=None, folge=None, meldung=None, ha_regel=[], platzhalter=None)
                if PROBE:   # PROBE_V1 (V15)
                    out[sw].update(soll=None, formel=None, probe={'auftrag': pj.get(sw), 'kanal': None}, satz=None)
                if KLARTEXT_ZUSTAND:   # KLARTEXT_ZUSTAND_V1 (V16)
                    out[sw].update(grund_klartext=None, test=self.geraet_test(sw) if STELLWEG_TEST_APP else {'phase': 'keiner', 'stand': None, 'grund': None},
                                   anmeldung=an_.get(sw), quelle='app' if e.get('id') in ov_ids else 'basis', modus=None, normal=None)
        return out

    def _satz_modul(self):   # PROBE_V1: basis/geraet_satz.py wie basis/geraete_tabelle.py geladen (App: das Heim der App, sonst neben motor/)
        if self.satz_mod is not None:
            return self.satz_mod
        try:
            from basis import geraet_satz as GS
        except ImportError:
            w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if w_ not in sys.path:   # PROBE_V1 (ZP KANN 8): nur einmal, nicht je Zustand
                sys.path.append(w_)
            from basis import geraet_satz as GS
        return GS

    def geraet_satz(self, A_, gid, k=None):   # PROBE_V1
        """-> der Regel-Satz des Geraets gid (geraet_satz.satz(geraet) ueber basis.anlage.geraet) oder None (Modul fehlt, wirft, kein Standort). Wirft nie.
        SATZ_WERT_V1 (24.12.2026): haengt ein Wert an einem Regler, nennt der Satz den Stand, mit dem der Treiber zuletzt rechnete (Kanal k, Feld satz_werte); bisher stand dort immer
        die Vorgabe (Waermepumpe: 45 statt 30 Minuten, 50 statt 60 Grad, 15 statt 10 %) oder "einstellbar" (Luefter, Heizkurve)."""
        try:
            if A_ is None or not isinstance(gid, str):
                return None
            g = A_.geraet(gid); w = satz_werte(k)
            r = self._satz_modul().satz(g, w) if w else self._satz_modul().satz(g)
            json.dumps(r)   # nur, was als JSON geht
            return r
        except Exception:   # noqa: BLE001
            return None

    # -- MOTOR_V16 (BAU2B_V1 par. 3): Standort der App, Stellweg-Test in der App, Anmeldung, Klartext
    def _ordner(self):   # STANDORT_APP_V1: ANLAGE_DIR des Motors (ueber basis.anlage) oder None
        b = self._basis_holen()
        try:
            return b[0].ordner() if b is not None else None
        except Exception:   # noqa: BLE001
            return None

    def _pruefe(self, d):   # STANDORT_APP_V1
        """pruefe() an einem Standort-dict -> [Befund]. Eigene Instanz von basis/anlage.py (eigener Cache, ordner() auf einen Wegwerf-Ordner mit dem
        Katalog des Standorts) -- die des Motors und ANLAGE_DIR bleiben unberuehrt (der Zustand liest weiter)."""
        if self.pruefe_fn is not None:
            return [str(x) for x in self.pruefe_fn(d)]
        import importlib.util
        A = self._basis_holen()[0]
        with self.lock:
            if self.pruef_mod is None:
                sp_ = importlib.util.spec_from_file_location('motor_pruef_anlage', A.__file__)
                m_ = importlib.util.module_from_spec(sp_)
                sp_.loader.exec_module(m_)
                self.pruef_mod = m_
            P = self.pruef_mod
            if hasattr(P, 'pruefe_mit'):   # ANLAGE_V23: pruefe() an einem Standort im Speicher (Katalog des Standorts), eigene Instanz
                return [str(x) for x in P.pruefe_mit(d, kat=A.katalog())]
            td = tempfile.mkdtemp(prefix='standort_pruef_')
            try:
                shutil.copyfile(os.path.join(A.ordner(), 'katalog.json'), os.path.join(td, 'katalog.json'))
                with open(os.path.join(td, 'anlage.json'), 'w', encoding='ascii') as f:
                    json.dump(d, f, ensure_ascii=True)
                P.ordner = lambda: td
                P.neu_laden()
                return [str(x) for x in P.pruefe()]
            finally:
                P.neu_laden()
                shutil.rmtree(td, ignore_errors=True)

    def _standort_lage(self):   # STANDORT_APP_V1
        """-> (A, ad, basis dict, basis bytes) oder (None, Grund, code)."""
        b = self._basis_holen()
        if b is None:
            return None, 'Motor kann den Standort nicht lesen (%s)' % self.basis_fehler, 503
        A = b[0]
        if not hasattr(A, 'merge_app'):
            return None, 'basis.anlage kennt merge_app nicht (ANLAGE_V23 fehlt)', 503
        ad = A.ordner()
        p = os.path.join(ad, BASIS_DATEI)
        try:
            if os.path.islink(p) or not os.path.isfile(p):
                raise FileNotFoundError
            with open(p, 'rb') as f:
                roh = f.read()
            d = json.loads(roh.decode('utf-8'))
            if not isinstance(d, dict):
                raise ValueError('kein Objekt')
        except FileNotFoundError:
            return None, ('kein Overlay an diesem Ort: %s fehlt (nur die App ab 0.18.0 legt sie an; der Rechner kennt kein Overlay)' % BASIS_DATEI), 409
        except Exception as x:   # noqa: BLE001
            return None, '%s unlesbar (%s)' % (BASIS_DATEI, type(x).__name__), 409
        return A, ad, d, roh

    def _befunde_neu(self, A, basis, alt, neu):   # STANDORT_APP_V1
        """-> (Befunde, die neu sind, merged_neu, Befunde von merge_app). Neu = weder pruefe(Basis) noch der Stand vorher (merge + pruefe) hat ihn."""
        ob = getattr(A, 'overlay_bytes', None)   # ANLAGE_V23: merge_app bekommt die Bytes, die geschrieben werden (md5 in app_overlay passt)
        m_neu, b_neu = A.merge_app(basis, ob(neu) if ob is not None else neu)
        vorher = set(self._pruefe(basis))
        if alt is not None:
            m_alt, b_alt = A.merge_app(basis, ob(alt) if ob is not None else alt)
            vorher |= set(str(x) for x in b_alt) | set(self._pruefe(m_alt))
        return [str(x) for x in list(b_neu) + self._pruefe(m_neu) if str(x) not in vorher], m_neu, [str(x) for x in b_neu]

    def standort_schreiben(self, body):   # STANDORT_APP_V1 (BAU2B_V1 par. 3)
        """POST /api/v1/standort mit gutem Schluessel -> (code, Antwort)."""
        aktion = body.get('aktion')
        if aktion not in ('geraet_uebernehmen', 'geraet_entfernen', 'ziele', 'einstellungen') + (('rollen',) if ROLLEN_APP else ()) + (('kennwerte',) if KENNWERTE_APP else ()):   # ROLLEN_APP_V1, KENNWERTE_APP_V1
            return 400, {'ok': False, 'fehler': 'aktion: geraet_uebernehmen, geraet_entfernen, ziele, einstellungen%s%s' % (', rollen' if ROLLEN_APP else '', ', kennwerte' if KENNWERTE_APP else '')}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        L = self._standort_lage()
        if L[0] is None:
            return L[2], {'ok': False, 'grund': L[1]}
        A, ad, basis, _roh = L
        ha_ = None
        if aktion == 'einstellungen' and EINSTELLUNG_ROLLE and EINSTELLUNG_DA and isinstance(body.get('werte'), dict) and any(
                v_ is not None and self._einstellung_entity(A, k_) is not None for k_, v_ in body['werte'].items()):
            ha_ = self._ha_entities()   # EINSTELLUNG_DA_V1: einmal je Anfrage, vor motor.lock (ein langsames HA haelt den Motor nicht auf)
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            if UEBERNAHME_APP and getattr(self, 'neustart_noetig', False):   # ZP 20a/2: eine Uebernahme kam zwischen Pruefung und Sperre
                return 409, {'ok': False, 'grund': 'Standort neu \u00fcbernommen oder verworfen -- erst die App neu starten'}
            alt, g_ = overlay_lesen(ad)
            if g_:
                return 409, {'ok': False, 'grund': '%s -- nicht \u00fcberschrieben (erst von Hand pr\u00fcfen)' % g_}
            neu = json.loads(json.dumps(alt)) if alt is not None else {'fassung': OVERLAY_FASSUNG}
            for k_, v_ in (('dinge_dazu', []), ('stellwege', {}), ('ziele', {}), ('einstellungen', {})):
                neu.setdefault(k_, v_)
            sws = scharf_lesen(self.ort)
            basis_ids = {x.get('id') for x in basis.get('dinge') or [] if isinstance(x, dict)}
            gid, weg, ersetzt, bleibt = None, None, False, False
            if aktion in ('geraet_uebernehmen', 'geraet_entfernen'):
                if aktion == 'geraet_uebernehmen':
                    G = body.get('geraet')
                    if not isinstance(G, dict):
                        return 400, {'ok': False, 'fehler': 'geraet (Objekt) fehlt'}
                    if G.get('stellweg') is not None:
                        return 400, {'ok': False, 'fehler': 'nur Ger\u00e4te mit eigenem Stellweg (geraet.stellweg null) -- ein Katalog-Stellweg geh\u00f6rt der Basis'}
                    gid = body.get('id')
                    if gid is None:
                        try:
                            K_ = A.katalog()
                            belegt = basis_ids | set(K_.get('plaetze') or {}) | set(K_.get('eintraege') or {})
                        except Exception:   # noqa: BLE001
                            belegt = set(basis_ids)
                        gid = app_id(G.get('name'), belegt)
                    if not isinstance(gid, str) or not APP_ID.match(gid):
                        return 400, {'ok': False, 'fehler': 'id: a-z, 0-9, _ (1..40 Zeichen)'}
                    da_ = next((x_ for x_ in basis.get('dinge') or [] if isinstance(x_, dict) and x_.get('id') == gid), None)
                    an_ = GERAET_AN and (body.get('an') is True or gid in overlay_ids(neu)) and da_ is not None and hasattr(A, 'geraet_erweiterbar')   # GERAET_AN_V1
                    if gid in basis_ids and not an_:
                        return 400, {'ok': False, 'fehler': 'id %s geh\u00f6rt der Basis -- Ger\u00e4te der Basis \u00e4ndert die Oberfl\u00e4che nicht' % gid}
                    if body.get('an') is True and not an_:   # nie still ein zweites Geraet neben dem gemeinten
                        return 409, {'ok': False, 'grund': 'Das vorhandene Ger\u00e4t gibt es nicht mehr. Bitte noch einmal ausw\u00e4hlen.'}
                    if an_ and A.geraet_erweiterbar(da_):
                        return 400, {'ok': False, 'fehler': 'id %s: %s' % (gid, A.geraet_erweiterbar(da_)), 'grund': 'Dieses Ger\u00e4t stellt die Einrichtung selbst. Bitte dort \u00e4ndern.'}
                    hat_ = an_ and isinstance(da_.get('geraet'), dict)   # die Basis steuert es schon: dieselben Riegel wie beim Ersetzen
                else:
                    gid = body.get('id')
                    if not isinstance(gid, str) or not gid:
                        return 400, {'ok': False, 'fehler': 'id (Text) fehlt'}
                    if gid in basis_ids and not (GERAET_AN and gid in overlay_ids(neu)):   # GERAET_AN_V1: was die App drangehaengt hat, loest sie wieder; das gemessene Ding bleibt
                        return 409, {'ok': False, 'grund': '%s ist ein Ger\u00e4t der Basis -- nicht \u00fcber die Oberfl\u00e4che entfernbar' % gid}
                    hat_ = False
                    if gid not in overlay_ids(neu):
                        return 400, {'ok': False, 'fehler': 'unbekannt: %s ist kein Ger\u00e4t des Overlays' % gid[:40]}
                sw = 'ding_' + gid
                if (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True)):
                    return 409, {'ok': False, 'grund': '%s ist scharf -- erst \u201eScharf aus\u201c, dann %s' % (sw, 'ersetzen' if aktion == 'geraet_uebernehmen' else 'entfernen')}
                da_g = next((x_.get('geraet') for x_ in neu['dinge_dazu'] if isinstance(x_, dict) and x_.get('id') == gid), da_.get('geraet') if hat_ else None)
                if aktion == 'geraet_uebernehmen' and 'vorher' in body:   # NACHEINANDER_V1: zwei offene Assistenten -- der zweite ersetzt nie still, was der erste geschrieben hat
                    if block_md5(da_g) != body['vorher']:
                        return 409, {'ok': False, 'grund': 'Das Ger\u00e4t wurde inzwischen ge\u00e4ndert. Bitte den Assistenten neu \u00f6ffnen.'}
                ersetzt = gid in overlay_ids(neu) or hat_
                bleibt = TEST_BLEIBT and ersetzt and aktion == 'geraet_uebernehmen' and schalt_gleich(da_g, G)
                wie_ = 'ersetzen' if aktion == 'geraet_uebernehmen' else 'entfernen'
                if ersetzt and ENTFERNEN_RUECKZUG:   # ENTFERNEN_RUECKZUG_V1 (S1): erst nach dem Rueckzug des Treibers
                    g_r = self._rueckzug_offen(sw)
                    if g_r:
                        return 409, {'ok': False, 'grund': '%s: %s -- erst nach dem R\u00fcckzug %s' % (sw, g_r, wie_)}
                if ersetzt and ERSETZEN_TEST:   # ERSETZEN_TEST_V1: nie waehrend des eigenen Tests
                    self.tests_ernten()
                    if (self._tests().get(sw) or {}).get('phase') == 'laeuft' or (self._tests().get(sw) or {}).get('offen'):
                        return 409, {'ok': False, 'grund': ('die App stellt %s nach einem abgebrochenen Test noch zur\u00fcck -- erst danach %s' if (self._tests().get(sw) or {}).get('offen')
                                                            else 'der Stellweg-Test von %s l\u00e4uft -- erst nach seinem Ende %s') % (sw, wie_)}
                neu['dinge_dazu'] = [x for x in neu['dinge_dazu'] if not (isinstance(x, dict) and x.get('id') == gid)]
                neu['stellwege'].pop(sw, None)
                if aktion == 'geraet_uebernehmen':
                    tx = body.get('text') if isinstance(body.get('text'), str) else G.get('name')
                    e_ = dict({'id': gid, 'platz': None, 'geraet': G}, **({'an': True} if an_ else {}))
                    if isinstance(tx, str) and tx.strip():
                        e_['text'] = tx.strip()[:120]
                    neu['dinge_dazu'].append(e_)
                    neu['stellwege'][sw] = 'ha_profil'
                else:
                    weg = sw
            elif aktion == 'rollen':   # ROLLEN_APP_V1: je Rolle die Entity (null = zurueck auf die Basis); nie, solange ein scharfer Stellweg sie braucht
                R_ = body.get('rollen')
                if not isinstance(R_, dict) or not (R_ or body.get('leer')) or len(R_) > 40:
                    return 400, {'ok': False, 'fehler': 'rollen (Objekt mit 1..40 Rollen) fehlt'}
                RL_ = body.get('leer', [])   # ROLLE_LEER_V1: diese Rollen haben danach keine Entity mehr, auch wenn die Basis eine nennt
                if not isinstance(RL_, list) or len(RL_) > 40 or not all(isinstance(k_, str) and k_ not in R_ for k_ in RL_):
                    return 400, {'ok': False, 'fehler': 'leer (Liste von Rollen, keine davon zugleich in rollen) hat die falsche Form'}
                try:
                    K_ = A.katalog()
                except Exception as x:   # noqa: BLE001
                    return 500, {'ok': False, 'fehler': 'Katalog nicht lesbar: %s' % str(x)[:120]}
                # ROLLEN_APP_V2 (Zweitpruefer 20.12. MUSS 1+2): ein Messwert speist auch Regeln an fremden Plaetzen (netz.w, pv.*, puffer) -- darum
                # dieselbe Entscheidung wie beim Uebernehmen: solange irgendein Stellweg wirklich stellt (Katalog-Stellweg ohne Eintrag = an), kein Tausch
                if sws is None:
                    return 409, {'ok': False, 'grund': 'Der Schalt-Stand der Ger\u00e4te ist gerade nicht lesbar, nichts ge\u00e4ndert. Bitte gleich noch einmal.'}
                try:
                    an_ = self._aktiv_scharf(A, self._pruef_instanz(A), K_, basis, sws)
                except Exception:   # noqa: BLE001 -- fail-safe: nie tauschen, wenn unklar ist, wer stellt
                    return 409, {'ok': False, 'grund': 'Der Schalt-Stand der Ger\u00e4te ist gerade nicht lesbar, nichts ge\u00e4ndert. Bitte gleich noch einmal.'}
                if an_ and not set(R_) | set(RL_) <= ROLLEN_NUR_PLAN:   # Klartext fuer den Laien: die Namen der Geraete, nie die Kennung des Stellwegs
                    nm_ = self._geraete_namen(K_, basis, an_)
                    return 409, {'ok': False, 'stellweg': an_[0], 'stellwege': an_[:20], 'namen': {g_: self._geraete_namen(K_, basis, [g_])[0] for g_ in an_[:20]},
                                 'grund': 'Diese Ger\u00e4te schalten gerade selbst: %s. Ein neuer Messwert kann ihre Regeln ver\u00e4ndern. Erst dort \u201eAusschalten\u201c, dann tauschen, danach wieder einschalten.' % ', '.join(nm_[:6])}
                for k_, v_ in R_.items():   # SOLL3: genau eine Entity, ohne Zeilenumbruch, nicht zu lang; doppelt in diesem Auftrag nie
                    if v_ is not None and not (isinstance(v_, str) and len(v_) <= 255 and re.fullmatch(r'[a-z_]+\.[a-z0-9_]+', v_)) and not isinstance(v_, list):
                        return 400, {'ok': False, 'befund': 'Rolle %s: keine Entity' % str(k_)[:40], 'grund': 'keine g\u00fcltige Entity -- nichts geschrieben'}
                NF_ = body.get('normierung', {})   # ROLLEN_NORM_V1: die Form je Rolle, deren Entity anders misst (kW, Wh, Hz, Summe, Paar); ohne = die Entity selbst
                if not isinstance(NF_, dict) or set(NF_) - set(R_) or not all(isinstance(f_, dict) and len(json.dumps(f_)) <= 4000 for f_ in NF_.values()):
                    return 400, {'ok': False, 'fehler': 'normierung ({rolle: form}, nur zu den genannten Rollen) hat die falsche Form'}
                if any(f_.get(x_) is not None and not isinstance(f_[x_], list) for f_ in NF_.values() for x_ in ('paar', 'summe')):
                    return 400, {'ok': False, 'fehler': 'normierung: paar und summe sind Listen'}
                hz_ = {}   # AKKU_RICHTUNG_V1 (22.12.2026): Laden und Entladen duerfen die beiden Haelften EINES Werts mit Vorzeichen sein -- genau eine liest das Plus, eine das Minus
                for k_, f_ in NF_.items():
                    qs_ = (f_['quelle'],) if isinstance(f_.get('quelle'), str) else tuple(str(x_) for x_ in f_.get('summe') or ())   # AKKU_MEHRERE_V1: oder ihrer Summe
                    if k_ in ('akku.lade_w', 'akku.entlade_w') and f_.get('nur') in ('plus', 'minus') and qs_ and R_[k_] == qs_[0]:
                        hz_.setdefault(qs_, []).append((f_['nur'], k_))
                zh_ = {k_ for L_ in hz_.values() if sorted(x_[0] for x_ in L_) == ['minus', 'plus'] for n_, k_ in L_ if n_ == 'minus'}
                ein_ = [v_ for k_, v_ in R_.items() if isinstance(v_, str) and k_ not in zh_ and not (isinstance(NF_.get(k_), dict) and NF_[k_].get('reihe'))]
                if len(ein_) != len(set(ein_)):
                    return 400, {'ok': False, 'befund': 'dieselbe Entity zweimal', 'grund': 'dieselbe Entity f\u00fcr zwei Messwerte -- nichts geschrieben'}
                # eine Reihe nach Stunden liest die Tages-Sensoren nur an ihren Attributen, darum duerfen sie zugleich eine andere Rolle haben (ROLLE_LEER_V1)
                q_ = [x_ for k_, v_ in R_.items() if k_ not in zh_ and not (isinstance(NF_.get(k_), dict) and NF_[k_].get('reihe')) for x_ in ([NF_[k_]['quelle']] if isinstance(NF_.get(k_), dict) and isinstance(NF_[k_].get('quelle'), str) else
                                                             list(NF_[k_].get('paar') or NF_[k_].get('summe') or ()) if isinstance(NF_.get(k_), dict) else [v_] if isinstance(v_, str) else [])]
                if len(q_) != len(set(map(str, q_))):   # auch hinter einer Umrechnung nie zweimal derselbe Zaehler
                    return 400, {'ok': False, 'befund': 'dieselbe Entity zweimal', 'grund': 'dieselbe Entity f\u00fcr zwei Messwerte -- nichts geschrieben'}
                neu.setdefault('rollen', {}); neu.setdefault('normierung', {})
                for k_ in RL_:
                    neu['normierung'].pop(k_, None); neu['rollen'][k_] = None
                for k_, v_ in R_.items():
                    neu['normierung'].pop(k_, None)
                    if v_ is None:
                        neu['rollen'].pop(k_, None)
                    else:
                        neu['rollen'][k_] = v_
                        if k_ in NF_:
                            neu['normierung'][k_] = NF_[k_]
                if not neu['normierung']:
                    neu.pop('normierung')
                if not neu['rollen']:
                    neu.pop('rollen')
            elif aktion == 'kennwerte':   # KENNWERTE_APP_V1: {platz: {kennwert: Zahl | null}} -- null = zurueck auf die Basis; Bereich prueft merge_app (Befund = nichts geschrieben)
                KW_ = body.get('kennwerte')
                if not isinstance(KW_, dict) or not KW_ or len(KW_) > 20 or not all(isinstance(p_, str) and isinstance(v_, dict) and v_ and len(v_) <= 20 for p_, v_ in KW_.items()):
                    return 400, {'ok': False, 'fehler': 'kennwerte ({platz: {kennwert: Zahl oder null}}) fehlt'}
                neu.setdefault('kennwerte', {})
                for p_, kv_ in KW_.items():
                    for n_, v_ in kv_.items():
                        if v_ is None:
                            (neu['kennwerte'].get(p_) or {}).pop(n_, None)
                        elif n_ == 'speicher' and isinstance(v_, str) and len(v_) <= 60:   # VERKNUEPFT_V1: wohin ein Erzeuger heizt, als Plaetze mit Komma ('' = ohne Kennwert); welche Wege gehen, prueft merge_app
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                        elif n_ == 'ruhe' and isinstance(v_, list) and len(v_) <= 12 and all(isinstance(x_, list) and len(x_) == 2 and all(isinstance(y_, str) and len(y_) == 5 for y_ in x_) for x_ in v_):   # HAUS_REGELN_V1: Ruhezeiten der Waermepumpe [[von, bis], ...]; ob es Uhrzeiten sind, prueft merge_app
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                        elif isinstance(v_, bool) or not isinstance(v_, (int, float)) or not -1e12 < v_ < 1e12 or not math.isfinite(float(v_)):   # erst der Rahmen, dann float (10**400 wirft OverflowError)
                            return 400, {'ok': False, 'fehler': 'Kennwert %s.%s: %s oder null' % (str(p_)[:30], str(n_)[:40], 'h\u00f6chstens 12 Zeiten [["22:00", "06:00"], ...]' if n_ == 'ruhe' else 'eine Zahl')}
                        else:
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                neu['kennwerte'] = {p_: kv_ for p_, kv_ in neu['kennwerte'].items() if kv_}
                if not neu['kennwerte']:
                    neu.pop('kennwerte')
                if body.get('antworten') is not None:   # VERBRAUCH_FRAGE_V1 (MOTOR_V42): was der Mensch dazu eingetragen hat ({frage.<name>: Text}); die Form prueft merge_app
                    if not isinstance(body['antworten'], dict) or len(body['antworten']) > 20:
                        return 400, {'ok': False, 'fehler': 'antworten ({frage.<name>: Text})'}
                    neu['antworten'] = dict(neu.get('antworten') or {}, **body['antworten'])
            elif aktion == 'ziele':
                Z = body.get('ziele')
                if not isinstance(Z, dict) or not Z:
                    return 400, {'ok': False, 'fehler': 'ziele (Objekt) fehlt'}
                for k_, v_ in Z.items():
                    if v_ is None:
                        neu['ziele'].pop(k_, None)
                    else:
                        neu['ziele'][k_] = v_
            else:
                W = body.get('werte')
                if not isinstance(W, dict) or not W:
                    return 400, {'ok': False, 'fehler': 'werte (Objekt) fehlt'}
                if EINSTELLUNG_ROLLE:   # EINSTELLUNG_ROLLE_V1 (M2): eine Groesse, die HA am Regler fuehrt, bekommt keinen zweiten Wert in der App
                    rb_ = [x_ for x_ in (self._einstellung_am_regler(A, k_, ha_) for k_, v_ in sorted(W.items(), key=lambda kv: str(kv[0])) if v_ is not None) if x_]
                    if rb_:
                        return 400, {'ok': False, 'befunde': rb_[:20], 'befund': '; '.join(rb_[:20])[:1000],
                                     'grund': 'wird in Home Assistant am Regler eingestellt -- nichts geschrieben' if any(HA_UNKLAR not in x_ for x_ in rb_)
                                     else 'Home Assistant gerade nicht erreichbar -- nichts geschrieben'}
                for k_, v_ in W.items():
                    if v_ is None:
                        neu['einstellungen'].pop(k_, None)
                    elif isinstance(v_, bool) or not isinstance(v_, (int, float)) or not math.isfinite(float(v_)):
                        return 400, {'ok': False, 'fehler': 'Einstellung %s: eine Zahl oder null' % str(k_)[:40]}
                    else:
                        neu['einstellungen'][k_] = v_
            um = jetzt_iso(self.uhr())
            neu.update(fassung=OVERLAY_FASSUNG, stand=um, von=von)
            try:
                bef, merged, bef_m = self._befunde_neu(A, basis, alt, neu)
            except Exception as x:   # noqa: BLE001 -- nie schreiben, wenn die Pruefung wirft
                return 500, {'ok': False, 'fehler': 'Pr\u00fcfung gescheitert: %s' % str(x)[:160]}
            if bef:
                return 400, {'ok': False, 'befunde': bef[:20], 'befund': '; '.join(bef[:20])[:1000], 'grund': 'neuer Befund -- nichts geschrieben'}
            if aktion == 'rollen' and SCHALTWEG_NEU:   # SCHALTWEG_NEU_V1: ein Stellglied an einem Stellweg, den hier bisher niemand stellt, naehme ihn ohne Probe in Betrieb
                try:
                    m_alt_ = A.merge_app(basis, A.overlay_bytes(alt) if hasattr(A, 'overlay_bytes') else alt)[0] if alt is not None else basis
                    P_ = self._pruef_instanz(A)
                    with self.lock:
                        s0_, s1_ = P_.steller_mit(m_alt_, kat=K_), P_.steller_mit(merged, kat=K_)
                except Exception as x:   # noqa: BLE001 -- fail-safe: unklar, wer danach stellt -> nichts schreiben
                    return 500, {'ok': False, 'fehler': 'Pr\u00fcfung gescheitert: %s' % str(x)[:160]}
                neu_sw = [n_ for n_, w_ in sorted(s1_.items()) if w_ not in (None, 'niemand') and s0_.get(n_) in (None, 'niemand')]
                if neu_sw:
                    return 400, {'ok': False, 'befund': 'neuer Stellweg %s' % ', '.join(neu_sw)[:200], 'grund': 'Damit k\u00e4me ein neuer Schaltweg dazu (%s). Bitte in der Einrichtung \u00fcber \u201eAlles noch einmal durchgehen\u201c angeben. '
                                 'Dort schaltet er erst, wenn seine Probe bestanden ist.' % ', '.join(self._geraete_namen(K_, merged, neu_sw)[:4])}
            if aktion == 'geraet_uebernehmen' and ersetzt and ERSETZEN_TEST and not bleibt:   # ERSETZEN_TEST_V1 (M3): der alte Test gilt nicht fuer das neue Geraet
                try:
                    self._tests_wegraeumen(sw, von)
                except Exception as x:   # noqa: BLE001 -- nie ein Geraet ersetzen, dessen alter Test noch zaehlt
                    return 500, {'ok': False, 'fehler': 'Berichte der Stellweg-Tests von %s nicht in die Sicherung (%s) -- nichts geschrieben' % (sw, str(x)[:120])}
            sd = os.path.join(ad, SICHERUNG_APP)
            op = os.path.join(ad, OVERLAY_DATEI)
            if alt is not None:
                os.makedirs(sd, exist_ok=True)
                shutil.copyfile(op, os.path.join(sd, 'anlage_app_%s_%s.json' % (time.strftime('%Y%m%d_%H%M%S', time.localtime(self.uhr())),
                                                                                hashlib.md5(open(op, 'rb').read()).hexdigest()[:8])))
                for x_ in sorted(f_ for f_ in os.listdir(sd) if f_.startswith('anlage_app_') and f_.endswith('.json'))[:-SICHERUNG_APP_N]:
                    os.remove(os.path.join(sd, x_))
            if getattr(A, 'overlay_bytes', None) is not None:   # ANLAGE_V23: das Overlay in den Bytes, deren md5 merge_app nennt
                bytes_atomar(op, A.overlay_bytes(neu))
            else:
                schutz_atomar(op, neu)
            schutz_atomar(os.path.join(ad, 'anlage.json'), merged)
            try:
                A.neu_laden()
            except Exception:   # noqa: BLE001
                pass
            self._schutz_log('standort %s%s (von %s)' % (aktion, (' ' + gid) if gid else '', von))
            if weg is not None:
                self._geraet_weg_raeumen(weg, von)
            self.anmeldung_regeln(gesperrt=True)   # REGEL_NEU_V1: vor dem neuen Plan, sonst rechnet er neue Regeln mit der alten Anmeldung
            self._plan_anstossen('standort %s%s' % (aktion, (' ' + gid) if gid else ''))   # PLAN_ANSTOSS_V1
            return 200, {'ok': True, 'aktion': aktion, 'id': gid, 'stellweg': ('ding_' + gid) if gid else None, 'befunde': bef_m[:20],
                         'overlay_md5': hashlib.md5(open(op, 'rb').read()).hexdigest()[:8],
                         **({'test_gilt': True} if bleibt and test_bestanden(self.home, 'ding_' + gid, 'ha_profil', self.uhr())['bestanden_am'] is not None else {})}
        finally:
            os.close(fd)

    # -- MOTOR_V20 UEBERNAHME_APP_V1 (Paket 20a P1): der Entwurf der Einrichtung wird die Basis der App -- ohne Rechner
    def _am_pruefstandort(self):   # UEBERNAHME_APP_V1: Standort der App heisst 'Pruefstandort...' (wie start.py t4_art)
        """Nur in der App (anlage_basis.json da; der Rechner hat keine -> nein). Dort fail-closed (ZP 20a): anlage.json oder Basis heisst so oder
        ist unlesbar -> ja."""
        ad = self._ordner()
        if ad is None or not os.path.lexists(os.path.join(ad, BASIS_DATEI)):
            return False
        for n_ in ('anlage.json', BASIS_DATEI):
            try:
                with open(os.path.join(ad, n_), 'rb') as f:
                    d = json.loads(f.read().decode('utf-8'))
                if not isinstance(d, dict) or str(d.get('standort') or '').startswith('Pruefstandort'):
                    return True
            except (OSError, ValueError, UnicodeDecodeError):
                return True
        return False

    @staticmethod
    def _geraete_namen(K_, basis, an_):   # GERAETE_KLAR_V1: Stellwege -> Namen der Geraete fuer den Laien (nie die Kennung), ohne Doppelte
        nm_ = []
        for g_ in an_:
            sw_t = ((K_.get('stellwege') or {}).get(g_) or {}).get('text') if isinstance((K_.get('stellwege') or {}).get(g_), dict) else None
            sw_t = str(sw_t).split(':', 1)[0] if sw_t else next((str(d_.get('text') or d_.get('id')) for d_ in basis.get('dinge') or [] if isinstance(d_, dict) and 'ding_' + str(d_.get('id')) == g_), 'ein Ger\u00e4t')
            if sw_t[:60] not in nm_:
                nm_.append(sw_t[:60])
        return nm_

    def _aktiv_scharf(self, A, P, KAT, basis, sws):   # UEBERNAHME_APP_V1 (ZP 20a MUSS 2): welche Stellwege stellen heute wirklich?
        """-> [Stellweg] mit Steller ausser niemand, nicht in nicht_scharf der Basis und scharf nach der Regel von /scharf (Katalog-Stellweg mit Test:
        ohne Eintrag an; Geraet: nur Eintrag true). sws None (Datei kaputt) = alle aus."""
        if sws is None:
            return []
        mit = set(self.schutz_stellwege()[0]) - set(self.nur_mit_ja())   # AKKU_EVCC_APP_V1: wer nur mit Eintrag true an ist, stellt ohne Eintrag nicht
        ns = basis.get('nicht_scharf') if isinstance(basis.get('nicht_scharf'), dict) else {}
        with self.lock:
            st = P.steller_mit(basis, kat=KAT)
        out = []
        for n_, w_ in sorted(st.items()):
            if w_ in (None, 'niemand') or n_ in ns:
                continue
            e_ = sws.get(n_)
            an_ = (e_ is None or e_.get('scharf') is True) if n_ in mit else (isinstance(e_, dict) and e_.get('scharf') is True)
            if an_:
                out.append(n_)
        return out

    def _rechner_da(self):   # UEBERNAHME_APP_V1: -> Grund oder None. Mit Rechner gehoert der Standort ihm (nie zwei Schreiber)
        k = os.environ.get('ES_KONFIG') or '/config'
        for n_, t_ in (('anlage.json', 'Standort im Konfigurationsordner (anlage.json)'), ('rechner.json', 'eigener Rechner (rechner.json)'),
                       ('.motor_schluessel', 'Schl\u00fcssel vom Rechner')):
            try:
                if os.path.lexists(os.path.join(k, n_)):
                    return t_
            except (OSError, ValueError):
                return 'Konfigurationsordner nicht lesbar'
        return None

    def _pruef_instanz(self, A):   # UEBERNAHME_APP_V1: dieselbe eigene Instanz wie _pruefe (nie die des Motors)
        import importlib.util
        with self.lock:
            if self.pruef_mod is None:
                sp_ = importlib.util.spec_from_file_location('motor_pruef_anlage', A.__file__)
                m_ = importlib.util.module_from_spec(sp_)
                sp_.loader.exec_module(m_)
                self.pruef_mod = m_
            return self.pruef_mod

    def _overlay_davor(self, A, KAT, basis, alt_d, ov_h, ov_v):   # ZURUECK_GANZ_V1
        """-> (Overlay zum frueheren Stand alt_d, seine Befunde, was nicht mitkommt [(Art, Schluessel)]). ov_h: heute, ov_v: von davor (None: keins bekannt).
        Passt etwas von davor nicht zu dem, was seitdem eingetragen wurde, bleibt nur das weg."""
        bef = lambda o: self._befunde_neu(A, alt_d, None, o)[0] if o is not None else []
        h = richtung_fest(ov_h, A.merge_app(basis, ov_h, KAT)[0], alt_d) if isinstance(ov_h, dict) else ov_h
        ov, weg = overlay_ohne_platz(overlay_zurueck(h, ov_v), alt_d, KAT)
        b = bef(ov)
        if not b or not isinstance(ov_v, dict):
            return ov, b, weg
        kern, _w = overlay_ohne_platz(overlay_zurueck(h, ov_v, False), alt_d, KAT)
        b = bef(kern)
        if b:
            return kern, b, weg
        for art in ('rollen', 'kennwerte', 'antworten', 'ziele'):
            for k in sorted(ov.get(art) or {}):
                for f in sorted(set(ov[art][k]) - set((kern.get(art) or {}).get(k) or ())) if art == 'kennwerte' else [] if k in (kern.get(art) or {}) else [None]:
                    o = copy.deepcopy(kern)
                    if art == 'kennwerte':
                        o.setdefault(art, {}).setdefault(k, {})[f] = ov[art][k][f]
                    else:
                        o.setdefault(art, {})[k] = ov[art][k]
                        if art == 'rollen' and k in (ov.get('normierung') or {}):
                            o.setdefault('normierung', {})[k] = ov['normierung'][k]
                    if bef(o):
                        weg.append((art, k if f is None else k + '.' + f))
                    else:
                        kern = o
        return kern, [], weg

    @staticmethod
    def _weg_namen(KAT, weg):   # ZURUECK_GANZ_V1: [(Art, Schluessel)] -> Namen fuer den Menschen
        E, PL = KAT.get('eintraege') or {}, KAT.get('plaetze') or {}
        n = []
        for art, k in weg:
            e = E.get(k) if art == 'rollen' else ((PL.get(k.split('.')[0]) or {}).get('kennwerte') or {}).get(k.split('.', 1)[-1]) if art == 'kennwerte' else (KAT.get('ziele') or {}).get(k) if art == 'ziele' else None
            if art == 'antworten' or art == 'kennwerte' and k.endswith('.speicher'):
                continue   # die Antwort gehoert zu ihrer Zahl, der Weg der Waerme zum Haus
            n.append(str((e or {}).get('frage') or (e or {}).get('anzeige') or (e or {}).get('text') or k)[:120])
        return sorted(set(n))

    def _ueb_mod(self, A):   # UEBERNAHME_APP_V1: basis/uebernahme.py neben basis/anlage.py (eigene Instanz, einmal)
        import importlib.util
        if getattr(self, 'ueb_mod', None) is None:
            q = os.path.join(os.path.dirname(os.path.abspath(A.__file__)), 'uebernahme.py')
            try:   # die Import-Kette nimmt das Modul ins Paket der App (dewo_baum); gilt nur, wenn es neben dem geladenen anlage.py liegt
                from basis import uebernahme as m_
                if os.path.abspath(m_.__file__) != os.path.abspath(q):
                    raise ImportError('anderes basis')
            except ImportError:
                sp_ = importlib.util.spec_from_file_location('motor_uebernahme', q)
                m_ = importlib.util.module_from_spec(sp_)
                sp_.loader.exec_module(m_)
            self.ueb_mod = m_
        return self.ueb_mod

    def _basis_sichern(self, ad, roh, ov=None):   # UEBERNAHME_APP_V1: die alte Basis in die Sicherung (die letzten SICHERUNG_UEB_N)
        """ov: das Overlay von davor, neben die Basis (ZURUECK_GANZ_V1) -- das Zurueckholen gibt wieder, was das Uebernehmen ihm nimmt."""
        sd = os.path.join(ad, SICHERUNG_UEB)
        os.makedirs(sd, exist_ok=True)
        z = os.path.join(sd, 'anlage_basis_%s_%s.json' % (time.strftime('%Y%m%d_%H%M%S', time.localtime(self.uhr())), hashlib.md5(roh).hexdigest()[:8]))
        if isinstance(ov, dict):
            schutz_atomar(self._ov_neben(z), ov)
        bytes_atomar(z, roh)
        for x_ in sorted(f_ for f_ in os.listdir(sd) if f_.startswith('anlage_basis_') and f_.endswith('.json'))[:-SICHERUNG_UEB_N]:
            os.remove(os.path.join(sd, x_))
        for x_ in [f_ for f_ in os.listdir(sd) if f_.startswith('overlay_') and f_.endswith('.json') and not os.path.lexists(os.path.join(sd, 'anlage_basis_' + f_[8:]))]:
            os.remove(os.path.join(sd, x_))
        return z

    @staticmethod
    def _ov_neben(z):   # ZURUECK_GANZ_V1: .../anlage_basis_<Zeit>_<md5>.json -> .../overlay_<Zeit>_<md5>.json
        return os.path.join(os.path.dirname(z), 'overlay_' + os.path.basename(z)[len('anlage_basis_'):])

    def _overlay_setzen(self, A, ad, ov):   # ROLLEN_APP_V1: das Overlay neu, die alte Fassung (wenn es eine gibt) in die Sicherung
        op_ = os.path.join(ad, OVERLAY_DATEI); sd_ = os.path.join(ad, SICHERUNG_APP)
        if os.path.isfile(op_):
            os.makedirs(sd_, exist_ok=True)
            shutil.copyfile(op_, os.path.join(sd_, 'anlage_app_%s_%s.json' % (time.strftime('%Y%m%d_%H%M%S', time.localtime(self.uhr())), hashlib.md5(open(op_, 'rb').read()).hexdigest()[:8])))
        bytes_atomar(op_, A.overlay_bytes(ov)) if getattr(A, 'overlay_bytes', None) is not None else schutz_atomar(op_, ov)

    def _basis_setzen(self, A, ad, neu_b, alt_ov):   # UEBERNAHME_APP_V1: Basis und anlage.json atomar (mit Overlay: merge_app, sonst Byte fuer Byte die Basis)
        bytes_atomar(os.path.join(ad, BASIS_DATEI), neu_b)
        if alt_ov is not None:
            _bef, merged_u, _bm = self._befunde_neu(A, json.loads(neu_b.decode('utf-8')), None, alt_ov)
            schutz_atomar(os.path.join(ad, 'anlage.json'), merged_u)
        else:
            bytes_atomar(os.path.join(ad, 'anlage.json'), neu_b)
        try:
            A.neu_laden()
        except Exception:   # noqa: BLE001
            pass

    def _zug_mod(self):   # ZUGANG_APP_V1: basis/zugang_app.py neben basis/anlage.py (eigene Instanz, einmal; wie _ueb_mod)
        import importlib.util
        if getattr(self, 'zug_mod', None) is None:
            b = self._basis_holen()
            if b is None:
                return None
            q = os.path.join(os.path.dirname(os.path.abspath(b[0].__file__)), 'zugang_app.py')
            sp_ = importlib.util.spec_from_file_location('motor_zugang_app', q)
            m_ = importlib.util.module_from_spec(sp_)
            sp_.loader.exec_module(m_)
            self.zug_mod = m_
        return self.zug_mod

    def zugang_schreiben(self, body):   # ZUGANG_APP_V1
        """POST /api/v1/zugang {aktion zeigen|setzen|loeschen, name?, wert?, von?} mit gutem Schluessel -> (code, Antwort). Nur in der App (Basis-Datei da),
        nur ohne Rechner. zeigen: je Zugang die Quelle (konfig, app, keine), nie ein Geheimnis. setzen/loeschen: basis/zugang_app.py -- liegt die Datei im
        Konfigurationsordner, aendert die App nichts (409). Gilt nach dem Neustart der App. Die Antwort nennt nie den Wert; das Protokoll nur Name und Aktion."""
        aktion = body.get('aktion'); name = body.get('name')
        if aktion not in ('zeigen', 'setzen', 'loeschen'):
            return 400, {'ok': False, 'fehler': 'aktion: zeigen, setzen oder loeschen'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        ad = self._ordner()
        if ad is None or not os.path.lexists(os.path.join(ad, BASIS_DATEI)):
            return 409, {'ok': False, 'grund': 'nur in der App (hier liest der Rechner seine Zug\u00e4nge selbst)'}
        g_r = self._rechner_da()
        if g_r:
            return 409, {'ok': False, 'grund': 'der Standort geh\u00f6rt dem Rechner (%s) \u2013 dort stehen die Zug\u00e4nge im Konfigurationsordner' % g_r}
        Z = self._zug_mod()
        if Z is None:
            return 503, {'ok': False, 'fehler': 'basis/zugang_app.py nicht ladbar'}
        konfig = os.environ.get('ES_KONFIG') or '/config'; data = os.path.dirname(os.path.abspath(ad))
        if aktion == 'zeigen':
            return 200, {'ok': True, 'aktion': 'zeigen', 'zugaenge': Z.auskunft(konfig, data), 'vorgabe_ohne_rechner': list(Z.SCHREIBER_OHNE_RECHNER),
                         'teile': list(Z.SCHREIBER_NAMEN), 'evcc_abgleich': waechter_lesen(self.home, self.uhr()).get('evcc_abgleich')}   # EVCC_ABGLEICH_V1: Preis und PV in evcc gegen den Plan, vom Waechter
        if name not in Z.DATEIEN:
            return 400, {'ok': False, 'fehler': 'name: evcc, tibber oder schreiber'}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            ok_, g_ = Z.schreiben(konfig, data, name, body.get('wert')) if aktion == 'setzen' else Z.loeschen(konfig, data, name)
        finally:
            os.close(fd)
        if not ok_:
            return (409 if 'Konfigurationsordner' in g_ else 400), {'ok': False, 'grund': g_}
        self._protokoll_zugang(name, aktion, von)
        return 200, {'ok': True, 'aktion': aktion, 'name': name, 'neustart': True, 'zugaenge': Z.auskunft(konfig, data)}

    def _protokoll_zugang(self, name, aktion, von):   # ZUGANG_APP_V1: eine Zeile in ereignisse.log (ohne Wert); scheitert es, laeuft es weiter
        try:
            self._schutz_log('zugang %s %s von %s (gilt nach dem Neustart der App)' % (name, aktion, von))
        except Exception as e:   # noqa: BLE001
            self.fehl('Zugang: Protokoll-Zeile gescheitert: %s' % str(e)[:100])

    def _ueb_fuehrt(self, ad, S, evcc, schreiben, steller=None):   # UEB_FUEHRT_V1
        """Wer hier uebernimmt, hat keinen eigenen Rechner (sonst waere das Uebernehmen schon abgelehnt). Steht noch nirgends, was die App fuehrt, gilt danach
        die Vorgabe ohne Rechner; fehlt die evcc-Adresse, kommt sie aus evcc (die evcc-Integration in Home Assistant, Feld evcc im Auftrag). Was schon da
        ist, bleibt -- auch eine leere Liste. Geraete schaltet das nie: dafuer braucht jedes seinen Schalt-Test. -> {'fuehrt': bool, 'evcc': Adresse oder
        None, 'evcc_fehlt': bool} (evcc_fehlt: das Haus steuert ueber evcc, die App kennt die Adresse nicht). schreiben=False: nur sagen. Wirft nie."""
        aus = {'fuehrt': False, 'evcc': None, 'evcc_fehlt': False}
        try:
            Z = self._zug_mod() if UEB_FUEHRT and ZUGANG_APP else None
            if Z is None:
                return aus
            konfig = os.environ.get('ES_KONFIG') or '/config'; data = os.path.dirname(os.path.abspath(ad))
            if Z.quelle(konfig, data, 'schreiber') is None:
                aus['fuehrt'] = not schreiben or Z.schreiben(konfig, data, 'schreiber', 'ohne_rechner')[0]
            if Z.quelle(konfig, data, 'evcc') is None:
                u = evcc.strip() if isinstance(evcc, str) and not Z.entfernt(data, 'evcc') else None   # EVCC_WEG_V1: was der Mensch entfernt hat, kommt nicht von selbst wieder
                if Z.evcc_url_ok(u) and (not schreiben or Z.schreiben(konfig, data, 'evcc', u)[0]):
                    aus['evcc'] = u
                sw_ = steller if isinstance(steller, dict) else S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}   # steller: wer wirklich stellt, auch nach der Vorgabe des Katalogs (Wallbox: evcc)
                aus['evcc_fehlt'] = aus['evcc'] is None and 'evcc' in sw_.values()
        except Exception as e:   # noqa: BLE001 -- der Standort ist uebernommen; was fehlt, zeigt die Seite Zugaenge der App
            self.fehl('Uebernehmen: was die App fuehrt nicht festgelegt: %s' % type(e).__name__)
        return aus

    def uebernehmen_schreiben(self, body):   # UEBERNAHME_APP_V1 (MOTOR_V20)
        """POST /api/v1/uebernehmen {aktion zeigen|uebernehmen|verwerfen, entwurf?, von?} mit gutem Schluessel -> (code, Antwort). Nur die App (Basis-Datei
        da), nur ohne Rechner (_rechner_da). zeigen: rechnet, schreibt nie. uebernehmen: uebernahme.uebernehmen_app (Regel des Rechners, am Pruefstandort ein
        leerer Standort; jeder Stellweg ohne bestandenen Test nicht scharf) -> pruefe() am Ergebnis leer, sonst 400 und nichts geschrieben -> Sicherung der
        alten Basis -> Marke uebernommen.json -> Basis + anlage.json atomar. verwerfen: die juengste Sicherung zurueck (die aktuelle Basis vorher gesichert),
        die Marke faellt, wenn die alte Basis der Pruefstandort war. Die Antwort nennt Arten und Anzahlen, die Gruende von nicht_scharf und die Befunde."""
        aktion = body.get('aktion')
        if aktion not in ('zeigen', 'uebernehmen', 'verwerfen'):
            return 400, {'ok': False, 'fehler': 'aktion: zeigen, uebernehmen oder verwerfen'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        g_r = self._rechner_da()
        if g_r:
            return 409, {'ok': False, 'grund': 'der Standort geh\u00f6rt dem Rechner (%s) -- dort \u00fcbernimmt einrichtung.py, nie die App' % g_r}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            L = self._standort_lage()   # ZP 20a/2: Basis erst unter motor.lock lesen (kein Wettlauf mit einer zweiten Uebernahme oder /standort)
            if L[0] is None:
                return L[2], {'ok': False, 'grund': L[1]}
            A, ad, basis, roh = L
            alt_ov, g_ov = overlay_lesen(ad)
            if g_ov:
                return 409, {'ok': False, 'grund': '%s -- nicht \u00fcberschrieben (erst von Hand pr\u00fcfen)' % g_ov}
            ov_vor = alt_ov   # ZURUECK_GANZ_V1: wie es vor dem Uebernehmen war
            ov_rollen = ROLLEN_APP and aktion == 'uebernehmen' and isinstance(alt_ov, dict) and 'rollen' in alt_ov   # ROLLEN_APP_V1: der Entwurf traegt sie
            n_rv = len(alt_ov.get('rollen') or {}) if ROLLEN_APP and aktion in ('uebernehmen', 'zeigen') and isinstance(alt_ov, dict) and isinstance(alt_ov.get('rollen'), dict) else 0   # ROLLEN_APP_V2: so viele Tausche gelten danach nicht mehr
            ov_heute = {k_: alt_ov[k_] for k_ in ('fassung', 'rollen', 'normierung') if k_ in alt_ov} if n_rv else None
            if ov_rollen:
                alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ not in ('rollen', 'normierung')}   # ROLLEN_NORM_V1: die Form gehoert zur Rolle
            KAT = A.katalog()
            heute = None
            if ov_heute is not None:   # HEUTE_GILT_V1 (MOTOR_V35): der Entwurf ist aus dem Standort mit den getauschten Sensoren entstanden, also wird er auch gegen ihn gelesen
                heute, b_h = A.merge_app(basis, ov_heute, KAT)
                heute = None if b_h else {k_: v_ for k_, v_ in heute.items() if k_ != 'app_overlay'}
            P = self._pruef_instanz(A)
            scharf_ = self._aktiv_scharf(A, P, KAT, basis, scharf_lesen(self.ort))
            if aktion != 'zeigen' and scharf_:   # GERAETE_KLAR_V1: Namen statt Kennungen; die Stellwege fuer den gefuehrten Weg der Oberflaeche
                return 409, {'ok': False, 'stellwege': scharf_[:20], 'namen': {g_: self._geraete_namen(KAT, basis, [g_])[0] for g_ in scharf_[:20]}, 'grund': 'Diese Ger\u00e4te schalten gerade selbst: %s. Erst ausschalten, dann %s.' % (
                    ', '.join(self._geraete_namen(KAT, basis, scharf_)[:6]), '\u00fcbernehmen' if aktion == 'uebernehmen' else 'zur\u00fcckholen')}
            mk = os.path.join(ad, UEB_MARKE)
            if aktion == 'verwerfen':
                sd = os.path.join(ad, SICHERUNG_UEB)
                try:
                    ls_ = sorted(f_ for f_ in os.listdir(sd) if f_.startswith('anlage_basis_') and f_.endswith('.json'))
                except OSError:
                    ls_ = []
                if not os.path.lexists(mk) or not ls_:
                    return 409, {'ok': False, 'grund': 'nichts zu verwerfen (keine \u00dcbernahme oder keine Sicherung)'}
                q = os.path.join(sd, ls_[-1])
                with open(q, 'rb') as f:
                    alt_b = f.read()
                alt_d = json.loads(alt_b.decode('utf-8'))
                if not isinstance(alt_d, dict):
                    return 409, {'ok': False, 'grund': 'Sicherung kein Standort -- nichts ge\u00e4ndert'}
                with self.lock:
                    b_alt = [str(x) for x in P.pruefe_mit(alt_d, kat=KAT)]
                if b_alt:
                    return 409, {'ok': False, 'grund': 'Der fr\u00fchere Stand passt nicht mehr zu dieser Fassung der App. Es bleibt alles, wie es ist.', 'befunde': b_alt[:20]}
                ov_h, ov_v, weg = alt_ov, None, []
                if ZURUECK_GANZ:   # ZURUECK_GANZ_V1: was unter Konfigurieren vor dem Uebernehmen galt, gehoert zum Stand von davor
                    ov_q = self._ov_neben(q)
                    try:
                        ov_v = json.load(open(ov_q, encoding='utf-8')) if os.path.isfile(ov_q) and not os.path.islink(ov_q) else None
                    except (OSError, ValueError):   # unlesbar: wie eine Sicherung von frueher ohne diese Datei
                        ov_v = None
                try:   # ZP 20a/2: wie beim Uebernehmen -- nie schreiben, wenn das Overlay an der Sicherung einen Befund hat
                    if ZURUECK_GANZ:
                        alt_ov, b_ov, weg = self._overlay_davor(A, KAT, basis, alt_d, ov_h, ov_v)
                    else:
                        b_ov = self._befunde_neu(A, alt_d, None, alt_ov)[0] if alt_ov is not None else []
                except Exception as x:   # noqa: BLE001
                    return 500, {'ok': False, 'fehler': 'Pr\u00fcfung mit dem Overlay gescheitert: %s' % str(x)[:160]}
                if b_ov:
                    return 409, {'ok': False, 'grund': 'Der fr\u00fchere Stand passt nicht zu dem, was seitdem unter Konfigurieren ge\u00e4ndert wurde. Es bleibt alles, wie es ist.', 'befunde': b_ov[:20]}
                UM_, st_h, st_v = self._ueb_mod(A), P.steller_mit(basis, kat=KAT), P.steller_mit(alt_d, kat=KAT)
                g_neu, g_alt = UM_.geraet_wechsel(KAT, basis, alt_d, st_h, st_v, self._evcc_bisher)
                e_h, e_v = UM_.stellen_entities(basis), UM_.stellen_entities(alt_d)
                w_test = sorted(set(g_neu) | set(g_alt) | {k_ for k_ in set(st_h) | set(st_v) | set(e_h) | set(e_v)
                                                           if UM_.ist_pruefstandort(alt_d) or st_h.get(k_) != st_v.get(k_) or e_h.get(k_) != e_v.get(k_)})
                steht_, dort_ = self._rueckzug_namen(KAT, basis, g_alt), self._noch_dort(KAT, basis, g_alt)   # GERAET_PLATZ_V1, GERAET_TOT_V1
                if steht_:
                    return 409, dict(steht_, grund=steht_['grund'] % 'zur\u00fcckholen')
                self.neustart_noetig = True   # ZP 20a/2: Riegel vor dem ersten Schreiben
                bytes_atomar(os.path.join(sd, 'verworfen_%s_%s.json' % (time.strftime('%Y%m%d_%H%M%S', time.localtime(self.uhr())), hashlib.md5(roh).hexdigest()[:8])), roh)
                for x_ in sorted(f_ for f_ in os.listdir(sd) if f_.startswith('verworfen_') and f_.endswith('.json'))[:-SICHERUNG_UEB_N]:
                    os.remove(os.path.join(sd, x_))
                pruef_ = str(alt_d.get('standort') or '').startswith('Pruefstandort')
                if alt_ov != ov_h:
                    self._overlay_setzen(A, ad, alt_ov)
                self._basis_setzen(A, ad, alt_b, alt_ov)
                os.remove(q)   # ZP 20a: erst nach dem Setzen -- ein Absturz davor laesst die Sicherung liegen
                if os.path.lexists(self._ov_neben(q)):
                    os.remove(self._ov_neben(q))
                if pruef_:
                    os.remove(mk)
                self._schutz_log('uebernehmen verworfen (von %s)' % von)
                for k_ in w_test:   # T4_BERICHTE_V1: wie beim Uebernehmen -- der Bericht galt dem anderen Geraet
                    try:
                        self._tests_wegraeumen(k_, von)
                    except Exception as x:   # noqa: BLE001
                        self.fehl('Standort: Berichte von %s nicht weggeraeumt: %s' % (k_, str(x)[:160]))
                self._plan_anstossen('uebernehmen verworfen')
                return 200, {'ok': True, 'aktion': aktion, 'standort': str(alt_d.get('standort') or '')[:80], 'pruefstandort': pruef_,
                             'basis_md5': hashlib.md5(alt_b).hexdigest()[:8], 'handgriff': 'App neu starten', 'nicht_zurueck': self._weg_namen(KAT, weg)[:20], 'noch_dort': dort_}
            SE = body.get('entwurf')
            SE = weg_aus_entwurf(SE, KAT) if WEG_AUS_ENTWURF else SE
            if ZIEL_ENTWURF and isinstance(alt_ov, dict) and isinstance(alt_ov.get('ziele'), dict) and isinstance(SE, dict) and isinstance(SE.get('ziele'), dict):   # ZIEL_ENTWURF_V1
                zl_ = {k_: v_ for k_, v_ in alt_ov['ziele'].items() if k_ in SE['ziele']}
                if zl_:   # verglichen wird mit dem, was heute gilt: so nennt die Liste die Aenderung, die der Mensch sieht
                    heute = dict(basis if heute is None else heute)
                    heute['ziele'] = dict(heute['ziele'] if isinstance(heute.get('ziele'), dict) else {}, **zl_)
                    ov_rollen = ov_rollen or aktion == 'uebernehmen'
                    rest_ = {k_: v_ for k_, v_ in alt_ov['ziele'].items() if k_ not in zl_}
                    alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ != 'ziele'}
                    if rest_:
                        alt_ov['ziele'] = rest_
            UM = self._ueb_mod(A)
            with self.lock:   # ZP 20a MUSS 1: die eigene Pruef-Instanz teilt ihren Zwischenspeicher mit _pruefe (GET-Threads)
                try:
                    S, U = UM.uebernehmen_app(basis, SE, KAT, lambda S_: P.steller_mit(S_, kat=KAT),
                                              lambda e_: UM.bestanden_tests(self.home, self.uhr(), e_), heute, self._evcc_bisher)
                except UM.EntwurfAbgelehnt as x:
                    return 400, {'ok': False, 'grund': 'Entwurf abgelehnt -- nichts ge\u00e4ndert', 'befund': str(x)[:400]}
                except ValueError as x:
                    return 400, {'ok': False, 'grund': 'nicht \u00fcbernehmbar -- nichts ge\u00e4ndert', 'befund': str(x)[:400]}
                bef = [str(x) for x in P.pruefe_mit(S, kat=KAT)]
                stl_ = {k_: v_ for k_, v_ in P.steller_mit(S, kat=KAT).items() if isinstance(v_, str) and v_ != 'niemand'}
                g_neu, g_alt = ([], []) if UM.ist_pruefstandort(basis) else UM.geraet_wechsel(KAT, basis, S, P.steller_mit(basis, kat=KAT), P.steller_mit(S, kat=KAT), self._evcc_bisher)   # GERAET_PLATZ_V1
            ns_ = S.get('nicht_scharf') if isinstance(S.get('nicht_scharf'), dict) else {}
            neu_b = (json.dumps(S, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
            aw = {'aktion': aktion, 'standort': str(S.get('standort') or '')[:80], 'unterschiede': [[a_, n_] for a_, n_ in UM.zaehlen(U)],
                  'nicht_scharf': {k_: str(v_)[:160] for k_, v_ in sorted(ns_.items())}, 'befunde': bef[:20], 'basis_md5': hashlib.md5(neu_b).hexdigest()[:8],
                  'steller': dict(sorted(stl_.items())), 'pruefstandort_vorher': UM.ist_pruefstandort(basis), 'rollen_verworfen': n_rv,   # ROLLEN_APP_V2
                  'noch_dort': self._noch_dort(KAT, basis, g_alt)}   # GERAET_TOT_V1
            if bef:
                return 400, dict(aw, ok=False, befund='; '.join(bef[:20])[:1000], grund='Befund am neuen Standort -- nichts geschrieben')
            steht_ = self._rueckzug_namen(KAT, basis, g_alt) if aktion == 'uebernehmen' else None   # GERAET_PLATZ_V1
            if steht_:
                return 409, dict(aw, **dict(steht_, grund=steht_['grund'] % '\u00fcbernehmen'))
            if KENNWERTE_APP and isinstance(alt_ov, dict) and isinstance(alt_ov.get('kennwerte'), dict):   # KENNWERTE_APP_V1: was der Entwurf nennt, gilt danach (die uebrigen bleiben)
                # Zweitpruefer SOLL 6 / KANN 8: ein Overlay-Wert weicht nur, wenn der Entwurf ihn wirklich neu setzt (anders als die alte Basis oder gleich dem
                # Overlay) oder sein Platz im Entwurf nicht genau ein Ding hat -- eine Vorgabe, die nur wie bisher in der Basis steht, verdraengt nie die Wahl des Menschen
                def _kwm(S_):
                    m_, n_ = {}, {}
                    for d_ in S_.get('dinge') or []:
                        if isinstance(d_, dict) and isinstance(d_.get('platz'), str):
                            n_[d_['platz']] = n_.get(d_['platz'], 0) + 1
                            for k_, v_ in (d_.get('kennwerte') or {}).items() if isinstance(d_.get('kennwerte'), dict) else ():
                                m_[(d_['platz'], k_)] = v_
                    return m_, n_
                neu_kw, neu_n = _kwm(S)
                alt_kw = _kwm(basis)[0]
                kwg_ = SE.get('kennwerte_geaendert') or {}   # KENNWERT_WEG_V1 (MOTOR_V35): was der Mensch im Dialog geaendert hat, verdraengt den Wert der Oberflaeche immer
                weg_ = lambda p_, k_, v_: neu_n.get(p_) != 1 or k_ in (kwg_.get(p_) or ()) or ((p_, k_) in neu_kw and (neu_kw[(p_, k_)] != alt_kw.get((p_, k_)) or neu_kw[(p_, k_)] == v_))
                kw_ = {p_: {k_: v_ for k_, v_ in kv_.items() if not weg_(p_, k_, v_)} for p_, kv_ in alt_ov['kennwerte'].items() if isinstance(kv_, dict)}
                kw_ = {p_: kv_ for p_, kv_ in kw_.items() if kv_}
                aw['kennwerte_verworfen'] = sorted('%s.%s' % (p_, k_) for p_, kv_ in alt_ov['kennwerte'].items() if isinstance(kv_, dict) for k_, v_ in kv_.items() if weg_(p_, k_, v_))
                if kw_ != alt_ov['kennwerte']:
                    ov_rollen = ov_rollen or aktion == 'uebernehmen'
                    alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ != 'kennwerte'}
                    if kw_:
                        alt_ov['kennwerte'] = kw_
            if isinstance(alt_ov, dict) and 'antworten' in alt_ov and isinstance(SE.get('antworten'), dict):   # VERBRAUCH_FRAGE_V1: der Entwurf traegt die Antworten, mit denen er gebaut ist
                ov_rollen = ov_rollen or aktion == 'uebernehmen'
                alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ != 'antworten'}
            if alt_ov is not None:
                try:
                    b_ov, _m, _bm = self._befunde_neu(A, S, None, alt_ov)
                except Exception as x:   # noqa: BLE001 -- nie schreiben, wenn die Pruefung wirft
                    return 500, {'ok': False, 'fehler': 'Pr\u00fcfung mit dem Overlay gescheitert: %s' % str(x)[:160]}
                if b_ov:
                    return 400, dict(aw, ok=False, befund='; '.join(b_ov[:20])[:1000], grund='neuer Befund mit dem Overlay der Oberfl\u00e4che -- nichts geschrieben')
            if aktion == 'zeigen':
                return 200, dict(aw, ok=True, geschrieben=False, nur_zeigen=(not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN, zugang=self._ueb_fuehrt(ad, S, body.get('evcc'), False, stl_))
            if neu_b == roh and not ov_rollen:   # ROLLEN_APP_V1: mit rollen im Overlay gilt danach der Entwurf -- also schreiben
                self._marke_erneuern(mk)
                zg_ = self._ueb_fuehrt(ad, S, body.get('evcc'), True, stl_)   # UEB_FUEHRT_V1: ein Haus, das noch ohne diese Vorgabe uebernommen hat
                if zg_['fuehrt'] or zg_['evcc']:
                    return 200, dict(aw, ok=True, geschrieben=True, zugang=zg_, handgriff='App neu starten')
                return 200, dict(aw, ok=True, geschrieben=False, grund='schon so')
            self.neustart_noetig = True   # ZP 20a/2: Riegel vor dem ersten Schreiben -- bis zum Neustart der App gilt der Pruefstandort-Riegel weiter
            self._basis_sichern(ad, roh, ov_vor)
            vorher = {}
            try:
                vorher = json.load(open(mk, encoding='utf-8')) if os.path.isfile(mk) and not os.path.islink(mk) else {}
            except (OSError, ValueError):
                vorher = {}
            schutz_atomar(mk, {'fassung': UEB_FASSUNG, 'um': jetzt_iso(self.uhr()), 'von': von, 'basis_md5': aw['basis_md5'],
                               'erstes': (vorher.get('erstes') if isinstance(vorher, dict) and vorher.get('erstes') else jetzt_iso(self.uhr()))})
            if ov_rollen:   # ROLLEN_APP_V1: das Overlay ohne rollen (die alte Fassung in die Sicherung), vor der Basis
                self._overlay_setzen(A, ad, alt_ov)
            aw['nur_zeigen'] = bool(aw['pruefstandort_vorher']) and self._erst_zeigen(von)   # NUR_ZEIGEN_V1: vor dem Standort, damit nie etwas dazwischen stellt
            self._basis_setzen(A, ad, neu_b, alt_ov)
            self._schutz_log('uebernehmen %s (von %s)' % (aw['basis_md5'], von))
            for k_ in g_neu:   # GERAET_PLATZ_V1: die Berichte gelten dem alten Geraet
                try:
                    self._tests_wegraeumen(k_, von)
                except Exception as x:   # noqa: BLE001 -- der Standort steht schon, nicht scharf ist er dort auch
                    self.fehl('Standort: Berichte von %s nicht weggeraeumt: %s' % (k_, str(x)[:160]))
            zg_ = self._ueb_fuehrt(ad, S, body.get('evcc'), True, stl_)   # UEB_FUEHRT_V1
            self._plan_anstossen('uebernehmen %s' % aw['basis_md5'])
            return 200, dict(aw, ok=True, geschrieben=True, zugang=zg_, handgriff='App neu starten')
        finally:
            os.close(fd)

    def _erst_zeigen(self, von):   # NUR_ZEIGEN_V1
        """ein neues Haus zeigt zuerst nur, was die App taete; stellen laesst sie ein Admin auf der Seite. Unter motor.lock. Was schon angehalten ist, bleibt es. -> steht der Schalter?"""
        if not NEU_ERST_ZEIGEN:
            return False
        if not_aus_lesen(self.ort) is None:
            self._schaltet_vor = None   # was am Pruefstandort lief, gilt hier nicht
            schutz_atomar(os.path.join(self.ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(self.uhr()), 'von': von, 'art': NUR_ZEIGEN})
            self._schutz_log('%s an (von %s): neues Haus' % (NUR_ZEIGEN, von))
        return (not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN

    def _marke_erneuern(self, mk):   # MOTOR_V35 (HEUTE_BLEIBT_V1): unter motor.lock; wirft nie
        """Derselbe Entwurf noch einmal: am Standort aendert sich nichts, aber die Zeit der Marke -- sonst haelt der Dialog den Entwurf weiter fuer nicht uebernommen.
        Nur eine Marke, die es schon gibt (ohne sie bliebe die Attrappe des Pruefstandorts weg)."""
        try:
            if os.path.isfile(mk) and not os.path.islink(mk):
                m_ = json.load(open(mk, encoding='utf-8'))
                if isinstance(m_, dict) and m_.get('fassung') == UEB_FASSUNG:
                    schutz_atomar(mk, dict(m_, um=jetzt_iso(self.uhr())))
        except Exception as x:   # noqa: BLE001
            self.fehl('Marke der Uebernahme nicht erneuert: %s' % str(x)[:160])

    def _plan_anstossen(self, grund):   # PLAN_ANSTOSS_V1: unter motor.lock; wirft nie
        if not PLAN_ANSTOSS:
            return
        try:
            schutz_atomar(os.path.join(self.ort, PLAN_AUFTRAG_DATEI), {'fassung': PLAN_AUFTRAG_FASSUNG, 'um': jetzt_iso(self.uhr()),
                                                                        'grund': ''.join(c for c in str(grund) if 32 <= ord(c) < 127)[:120]})
        except Exception as x:   # noqa: BLE001
            self.fehl('Plan-Auftrag nicht abgelegt: %s' % str(x)[:160])

    def _geraet_weg_raeumen(self, sw, von):   # STANDORT_APP_V1: unter motor.lock -- Anmeldung weg, Berichte der Stellweg-Tests in die Sicherung (T4)
        try:
            an = anmeldung_lesen(self.ort)
            if sw in an:
                an.pop(sw)
                schutz_atomar(os.path.join(self.ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': an})
            self._tests_wegraeumen(sw, von)
        except Exception as x:   # noqa: BLE001
            self.fehl('Standort: Aufraeumen nach Entfernen von %s gescheitert: %s' % (sw, str(x)[:160]))

    def _tests_wegraeumen(self, sw, von):   # STANDORT_APP_V1 / ERSETZEN_TEST_V1: unter motor.lock. Wirft bei einem Fehler (der Aufrufer entscheidet).
        """die Berichte der Stellweg-Tests von sw (~/einrichtung/stellweg_test) in die Sicherung (ANLAGE_DIR/sicherung_app/tests; T4 und
        test_bestanden zaehlen sie dann nicht mehr), die Test-Phase des Zustands faellt auf keiner. -> Zahl der verschobenen Dateien."""
        q = os.path.join(self.home, 'einrichtung', 'stellweg_test')
        z = os.path.join(self._ordner() or self.ort, SICHERUNG_APP, 'tests')
        n = 0
        for f_ in sorted(os.listdir(q)) if os.path.isdir(q) and not os.path.islink(q) else []:
            if re.match(r'^[A-Za-z0-9_.+-]+_%s_(?:bericht\.json|bericht\.txt|sicherung\.json)\Z' % re.escape(sw), f_):
                os.makedirs(z, exist_ok=True)
                os.replace(os.path.join(q, f_), os.path.join(z, f_))
                n += 1
        if n:
            self._schutz_log('standort %s: %d Datei(en) der Stellweg-Tests in die Sicherung (von %s)' % (sw, n, von))
        if ERSETZEN_TEST and sw in self._tests() and self._tests()[sw].get('phase') != 'laeuft':   # ERSETZEN_TEST_V1: kein "bestanden" mehr im Zustand
            self._tests().pop(sw)
            self._tests_sichern()
        return n

    def _evcc_bisher(self, sw):
        """EVCC_WELCHER_V1: wie der Waermeerzeuger in evcc heisst, den der Treiber an diesem Stellweg zuletzt fuehrte, oder None (nie gelaufen, ohne Namen, unlesbar). Wirft nie."""
        z = _schutz_json(os.path.join(self.steller_home, 'treiber', sw, 'zustand.json'))[0]
        w = z.get('waerme') if isinstance(z, dict) else None
        return ' '.join(w['titel'].split()) or None if isinstance(w, dict) and isinstance(w.get('titel'), str) else None

    def _rueckzug_namen(self, KAT, basis, L):
        """GERAET_PLATZ_V1: der Treiber stellt seinen Wert nur zurueck, solange er das Geraet kennt -> None oder die Antwort dazu; rueckzug sagt dem Dialog, dass das
        ausgeschaltete Geraet aus bleiben soll."""
        N = [self._geraete_namen(KAT, basis, [k_])[0] for k_ in L if ENTFERNEN_RUECKZUG and self._rueckzug_offen(k_)]
        return {'ok': False, 'rueckzug': N, 'grund': 'Die App stellt gerade noch zur\u00fcck, was sie hier eingestellt hat: %s. Bitte in zwei Minuten noch einmal %%s.' % ', '.join(x.replace('%', '%%') for x in N)} if N else None

    def _noch_dort(self, KAT, basis, L):
        """GERAET_TOT_V1 (23.12.2026, Zweitpruefer am echten Treiber): die Stellwege L bekommen ein anderes Geraet, und das bisherige kann gerade niemand lesen -> [{'name', 'entity', 'wert'}],
        was dort hingehoert. Danach stellt es niemand mehr zurueck; sperren hilft nicht, denn ein ausgebautes Geraet kommt nie wieder. Wirft nie."""
        N = []
        for k_ in L:
            try:
                from basis import geraete_tabelle as GT
                k = GT.kanal_lesen(self.steller_home, k_)[0]
                b, ist = ((k or {}).get(x) if isinstance((k or {}).get(x), dict) else {} for x in ('basis', 'ist'))
                N += [{'name': self._geraete_namen(KAT, basis, [k_])[0], 'entity': str(e), 'wert': b[e]} for e in sorted(b) if ist.get(e) in (None, '', 'unknown', 'unavailable')]
            except Exception as x:   # noqa: BLE001 -- nur ein Hinweis
                self.fehl('Grundwerte von %s nicht lesbar: %s' % (k_, str(x)[:160]))
        return N[:10]

    def _rueckzug_offen(self, sw):   # ENTFERNEN_RUECKZUG_V1 (S1): -> Grund, solange ein eigener Wert stehen kann, sonst None. Wirft nie.
        try:
            from basis import geraete_tabelle as GT
            k, g = GT.kanal_lesen(self.steller_home, sw)
        except Exception as x:   # noqa: BLE001
            return 'Kanal nicht pr\u00fcfbar (%s)' % type(x).__name__
        if k is None:
            return None if g == 'fehlt' else 'Kanal unlesbar (%s) -- nicht pr\u00fcfbar, ob ein eigener Wert noch steht' % str(g)[:80]
        sh = k.get('stellt_hier')
        if isinstance(sh, dict) and sh:
            return 'eigener Wert steht noch (%s)' % ', '.join(sorted(str(x_) for x_ in sh))[:120]
        return None

    def _einstellung_am_regler(self, A, id_, ha_=None):   # EINSTELLUNG_ROLLE_V1 (M2): -> Klartext-Befund, wenn HA die Einstellung am Regler fuehrt, sonst None
        # EINSTELLUNG_DA_V1: ha_ = Menge der entity_ids in HA oder None (unklar)
        try:
            e_ = next((x_ for x_ in A.einstellungen() if isinstance(x_, dict) and x_.get('id') == id_), None) if hasattr(A, 'einstellungen') else None
        except Exception:   # noqa: BLE001 -- unbekannte id oder kaputter Katalog: das sagt merge_app/pruefe()
            e_ = None
        if e_ is None:
            return None
        ent_ = self._einstellung_entity(A, id_, e_)
        if ent_ is None and e_.get('nur_rolle') is not True:
            return None
        if EINSTELLUNG_DA and ent_ is not None and e_.get('nur_rolle') is not True:   # EINSTELLUNG_DA_V1: nur eine Entity, die HA kennt, ist eine Quelle
            if ha_ is not None and ent_ not in ha_:
                return None
            if ha_ is None:
                return 'Einstellung %s: ob Home Assistant den Regler (%s) hat, ist %s -- sp\u00e4ter nochmal' % (str(e_.get('text') or id_)[:80], ent_, HA_UNKLAR)
        return 'Einstellung %s wird in Home Assistant am Regler eingestellt%s -- ein Wert der App g\u00e4lte nicht f\u00fcr alle Leser' % (
            str(e_.get('text') or id_)[:80], (' (%s)' % ent_) if ent_ else '')

    @staticmethod
    def _einstellung_entity(A, id_, e_=None):   # EINSTELLUNG_ROLLE_V1: basis.anlage.einstellung_entity(id) oder null. Wirft nie.
        try:
            if hasattr(A, 'einstellung_entity'):
                x_ = A.einstellung_entity(id_)
            else:
                x_ = (e_ or {}).get('entity')
            return x_ if isinstance(x_, str) and x_ else None
        except Exception:   # noqa: BLE001
            return None

    def _ha_entities(self):   # EINSTELLUNG_DA_V1: -> Menge der entity_ids, die HA kennt, oder None (HA nicht erreichbar, Zugang fehlt, Antwort leer/kaputt). Wirft nie.
        try:
            if self.ha_da_leser is not None:
                s_ = self.ha_da_leser()
            else:
                from basis import ha as h_, zugang as z_
                s_ = self._st_mod().HaLeser(self.home, h_, z_, zeit=HA_DA_FRIST_S).rest.zustaende()   # ein Sammel-GET /api/states (REST, kein WebSocket)
        except Exception:   # noqa: BLE001
            return None
        if not isinstance(s_, (set, frozenset, dict, list, tuple)) or not s_:
            return None
        return {x_ for x_ in s_ if isinstance(x_, str)}

    def standort_lesen(self):   # STANDORT_APP_V1: GET /api/v1/standort
        """-> {overlay, befunde, basis_md5, einstellungen: [{id, wert, quelle}], ziele}. Wirft nie (Grund im Feld grund bzw. fehler)."""
        out = {'overlay': None, 'befunde': [], 'basis_md5': None, 'einstellungen': [], 'ziele': {}}
        b = self._basis_holen()
        if b is None:
            out['fehler'] = self.basis_fehler
            return out
        A = b[0]
        try:   # PREIS_ZEITEN_V1: rechnet diese App einen Preis nach Uhrzeit? Ohne das bietet die Integration Tag- und Nachtpreis und Netzentgelt nicht an
            pz_ = hasattr(A._norm._reihe_modul('preis'), 'zonen_fehler')
        except Exception:   # noqa: BLE001 -- sonst eben nicht
            pz_ = False
        out['kann'] = [n_ for n_, da_ in (('fertig_regeln', 'fertig_regeln' in getattr(A, 'EINMAL_V2', ())), ('fs_programm', hasattr(A, 'FS_AKTIONEN_NAMEN')), ('preis_zeiten', pz_),
                                         ('liste_norm', getattr(getattr(A, '_norm', None), 'LISTE_NORM', False) is True), ('evcc_name', _evcc_name_da(A)), ('hausregeln', _hausregeln_da(A)), ('messung_kw', True)) if da_]   # KANN_V1: die Integration fragt nur, was diese App auch tut (sie kann neuer sein als die App)
        try:
            K_ = A.katalog()
            for n_ in sorted(K_.get('ziele') or {}) if isinstance(K_.get('ziele'), dict) else []:
                try:
                    out['ziele'][n_] = A.ziel(n_)
                except Exception:   # noqa: BLE001
                    out['ziele'][n_] = None
        except Exception:   # noqa: BLE001
            pass
        try:
            if hasattr(A, 'einstellungen'):
                L_ = [e_ for e_ in A.einstellungen() if isinstance(e_, dict)]
                out['einstellungen'] = [{'id': e_.get('id'), 'wert': e_.get('wert'), 'quelle': e_.get('quelle')} for e_ in L_]
                if EINSTELLUNG_ROLLE:   # EINSTELLUNG_ROLLE_V1 (M2): entity und nur_rolle je Eintrag
                    for x_, e_ in zip(out['einstellungen'], L_):
                        x_.update(entity=self._einstellung_entity(A, x_['id'], e_), nur_rolle=e_.get('nur_rolle') is True)
                    if EINSTELLUNG_DA:   # EINSTELLUNG_DA_V1: entity_da je Eintrag, HA einmal je Anfrage (nur wenn eine Entity zugeordnet ist)
                        ha_ = self._ha_entities() if any(x_['entity'] for x_ in out['einstellungen']) else None
                        for x_ in out['einstellungen']:
                            x_['entity_da'] = None if x_['entity'] is None or ha_ is None else x_['entity'] in ha_
        except Exception as x:   # noqa: BLE001
            out['fehler'] = 'einstellungen: %s' % str(x)[:120]
        L = self._standort_lage()
        if L[0] is None:
            out['grund'] = L[1]
            return out
        A, ad, basis, roh = L
        out['basis_md5'] = hashlib.md5(roh).hexdigest()[:8]
        mk_, _g = _schutz_json(os.path.join(ad, UEB_MARKE))   # MOTOR_V35: wann zuletzt ein Entwurf uebernommen wurde -- so erkennt der Dialog einen, der noch wartet
        if isinstance(mk_, dict) and isinstance(mk_.get('um'), str):
            out['uebernommen_um'] = mk_['um']
        ov, g_ = overlay_lesen(ad)
        out['overlay'] = ov
        if KENNWERTE_APP:   # KENNWERTE_APP_V1: die Zahlen-Kennwerte, die heute gelten (Basis mit Overlay), je Platz -- fuer "Angaben zum Haus"
            try:
                M_ = A.merge_app(basis, ov)[0] if ov is not None and not g_ and hasattr(A, 'merge_app') else basis
                out['kennwerte'] = {d_['platz']: {k_: v_ for k_, v_ in (d_.get('kennwerte') or {}).items() if isinstance(v_, (int, float, str)) and not isinstance(v_, bool) or k_ == 'ruhe' and isinstance(v_, list)}
                                    for d_ in M_.get('dinge') or [] if isinstance(d_, dict) and isinstance(d_.get('platz'), str) and isinstance(d_.get('kennwerte'), dict)}
                with self.lock:   # KENNWERTE_APP_V1: wer heute je Stellweg des Katalogs stellt -- Neu konfigurieren zeigt es vorgewaehlt (statt der Vorgabe)
                    st_ = self._pruef_instanz(A).steller_mit(M_, kat=A.katalog())
                KS_ = A.katalog().get('stellwege') or {}
                out['steller'] = {n_: w_ for n_, w_ in sorted((st_ or {}).items()) if n_ in KS_ and isinstance(w_, str)}
                out['bausteine'] = {n_: v_ for n_, v_ in sorted((M_.get('bausteine') or {}).items()) if isinstance(v_, bool)} if isinstance(M_.get('bausteine'), dict) else {}
                out['normierung'] = M_['normierung'] if isinstance(M_.get('normierung'), dict) else {}   # ROLLEN_NORM_V1 (MOTOR_V33): die Quellen hinter umgerechneten Werten
                out['rolle_leer'] = getattr(A, 'ROLLE_LEER', False) is True   # ROLLE_LEER_V1: aktion rollen kann eine Rolle leeren
                out['waerme_weg'] = getattr(A, 'VERKNUEPFT', False) is True   # VERKNUEPFT_V1: aktion kennwerte stellt den Weg der Waerme um -- ohne das bietet die Integration die Seite nicht an
                out['fehlt_hier'] = [k_ for k_ in M_.get('fehlt_hier') or [] if isinstance(k_, str)] if isinstance(M_.get('fehlt_hier'), list) else []   # FEHLT_HIER_V1 (MOTOR_V33): was es hier nicht gibt
                out['antworten'] = {k_: v_ for k_, v_ in sorted(M_['antworten'].items()) if isinstance(k_, str) and isinstance(v_, str)} if isinstance(M_.get('antworten'), dict) else {}   # ANTWORTEN_V1 (MOTOR_V33): die Antworten der Einrichtung
                out['nur_gezeigt'] = A.nur_gezeigt_aus(M_, True)   # HAUSBILD_V1 (MOTOR_V37): was die App hier nur zeigt
                out['griffe'] = griffe_heute(M_)   # GRIFFE_HEUTE_V1
                out['geraete_vorlagen'] = sorted({d_['geraet']['vorlage'] for d_ in M_.get('dinge') or [] if isinstance(d_, dict) and isinstance(d_.get('geraet'), dict) and isinstance(d_['geraet'].get('vorlage'), str)})   # URLAUB_ALLE_V1: welche Arten von Geraeten es gibt (Leser optionen.py)
                out['nicht_scharf'] = sorted(n_ for n_ in M_['nicht_scharf'] if isinstance(n_, str)) if isinstance(M_.get('nicht_scharf'), dict) else []   # WIE_HEUTE_V1: wo die App erst nach einer Probe stellt
                out['geraet_heil'] = [n_ for n_ in sorted(KS_) if A._geraet_waechter(n_)]   # WIE_HEUTE_V1: wo sie ueber ein eigenes, heiles Geraet stellt -- das bleibt beim Uebernehmen, auch wenn der Entwurf es nicht nennt
            except Exception as x:   # noqa: BLE001 -- ohne kennwerte (nie {}: "Angaben zum Haus" zeigte sonst alles als leer)
                for k_ in ('kennwerte', 'steller', 'bausteine', 'normierung', 'fehlt_hier', 'antworten', 'nur_gezeigt', 'griffe', 'geraete_vorlagen', 'nicht_scharf', 'geraet_heil'):
                    out.pop(k_, None)
                out['fehler'] = 'kennwerte: %s' % str(x)[:120]
        if GERAET_AN and hasattr(A, 'geraet_erweiterbar'):   # GERAET_AN_V1: die vorhandenen Geraete, an die der Assistent eine Steuerung haengen darf; block = wie die Basis es heute schaltet
            try:
                K_, da_ = A.katalog(), []
                for d_ in basis.get('dinge') or []:
                    if A.geraet_erweiterbar(d_, K_) is None:
                        r_ = d_.get('rollen') if isinstance(d_.get('rollen'), dict) else {}
                        nm_ = next((x_ for x_ in ((d_.get('kennwerte') or {}).get('name') if isinstance(d_.get('kennwerte'), dict) else None, d_.get('text')) if isinstance(x_, str) and x_.strip() and x_ != d_['id']), name_lesbar(d_['id']))
                        app_ = d_['id'] in overlay_ids(ov)
                        da_.append({'id': d_['id'], 'name': nm_.strip()[:60], 'platz': d_.get('platz'), 'w': next((r_[k_] for k_ in ('w', 'el_w') if isinstance(r_.get(k_), str)), None),
                                    'app': app_, 'basis': isinstance(d_.get('geraet'), dict), 'block': json.loads(json.dumps(d_['geraet'])) if isinstance(d_.get('geraet'), dict) and not app_ else None})   # basis: ohne die App schaltet es die Einrichtung
                out['geraete_da'] = da_
            except Exception as x:   # noqa: BLE001 -- ohne die Liste fragt der Assistent nicht nach vorhandenen Geraeten
                out['fehler'] = 'geraete_da: %s' % str(x)[:120]
        if g_:
            out['befunde'] = [g_]
            return out
        if ov is not None:
            try:
                out['befunde'] = self._befunde_neu(A, basis, None, ov)[0][:20]
            except Exception as x:   # noqa: BLE001
                out['befunde'] = ['Pr\u00fcfung gescheitert: %s' % str(x)[:120]]
        return out

    # STELLWEG_TEST_APP_V1
    def _tests(self):
        """-> {stellweg: {phase, stand, grund, pid, start, von}} (einmal aus ~/motor/lauf/test_lauf.json geladen)"""
        if self.tests is None:
            d, _g = _schutz_json(os.path.join(self.lauf, TEST_LAUF_DATEI))
            self.tests = dict((n, e) for n, e in (d.get('stellwege') or {}).items() if isinstance(e, dict)) if isinstance(d, dict) and d.get('fassung') == 'TEST_LAUF_V1' else {}
        return self.tests

    def _tests_sichern(self):
        os.makedirs(self.lauf, exist_ok=True)
        schutz_atomar(os.path.join(self.lauf, TEST_LAUF_DATEI), {'fassung': 'TEST_LAUF_V1', 'stellwege': self._tests()})

    def _test_ende(self, sw, rc):   # STELLWEG_TEST_APP_V1: Ergebnis aus rc und der letzten Zeile mit Grund im Protokoll
        e = self._tests().setdefault(sw, {})
        grund = None
        try:
            with open(os.path.join(self.lauf, 'stellweg_test_%s.log' % sw), encoding='utf-8', errors='replace') as f:
                zeilen = [z.strip() for z in f.read()[-65536:].splitlines() if z.strip()]
            zeilen = [z for z in zeilen if not z.startswith('ANZEIGE ')]   # SCHALT_TEST_V1: die Schritte fuer die Oberflaeche sind kein Grund
            grund = next((z for z in reversed(zeilen) if z.startswith(('KEIN TEST', 'ABBRUCH', 'BEFUND'))), None) or (zeilen[-1] if zeilen else None)
        except OSError:
            pass
        e.update(phase='bestanden' if rc == 0 else 'fehl', stand=jetzt_iso(self.uhr()), grund=None if rc == 0 else (grund or 'rc %s' % rc)[:300], pid=None)
        S = None if rc == 0 else self._sicherung_offen(sw, _iso_zeit(e.get('start')))
        if rc not in (0, 1) or (S is not None and ('gesendet' in S[1] or S[1].get('steller') == 'evcc')):   # RUECKSTELL_V1: nicht bestaetigt zurueckgestellt oder mitten im Lauf
            e['offen'] = True                                                                             # gestorben (rc 1 ist auch jede Ausnahme: dann steht die Sicherung offen)
        self._tests_sichern()
        self._schutz_log('stellweg_test %s %s (rc %s)' % (sw, e['phase'], rc))

    def _rahmen_frei(self):   # GEPRUEFT_AN_V1: je Runde -- den Rahmen stellt die App nach bestandenem Test von selbst (so steht es auch in der Oberflaeche)
        """nimmt dem Rahmen die Sperre "ohne bestandenen Stellweg-Test", sobald sein Test bestanden ist. Nicht beim Ernten: dort haelt der Aufrufer motor.lock
        manchmal selbst. Wirft nie."""
        try:
            n = 'evcc_rahmen'
            if (self._tests().get(n) or {}).get('phase') != 'bestanden' or not self._evcc_rahmen(n) or not self._nur_test_fehlt((self._sperren() or {}).get(n), n) \
                    or self.uhr() - getattr(self, 'rahmen_versuch', 0) < 600:
                return
            self.rahmen_versuch = self.uhr()
            fd = self._schutz_sperre()
            try:
                g_ = 'motor.lock belegt' if fd is None else self._geprueft_frei(n)
            finally:
                if fd is not None:
                    os.close(fd)
            self._schutz_log('%s %s' % (n, 'bleibt gesperrt: %s' % g_ if g_ else 'nach bestandenem Schalt-Test frei'))
        except Exception as x:   # noqa: BLE001
            self.fehl('Standort: der Rahmen ist nach dem Test nicht freigegeben: %s' % str(x)[:160])

    def tests_ernten(self):   # STELLWEG_TEST_APP_V1: je Runde und vor einem Start -- beendete Prozesse auswerten, ueberfaellige beenden. Wirft nie.
        with self.test_sperre:   # SCHALT_TEST_V1: auch die Anzeige fragt (HTTP-Faden) -- ein Ende zaehlt genau einmal
            self._tests_ernten()
            self._tests_zurueck()

    def _tests_ernten(self):
        try:
            for sw, p in list(self.test_prozesse.items()):
                rc = p.poll()
                if rc is None:
                    st = _iso_zeit((self._tests().get(sw) or {}).get('start'))
                    if st is not None and self.uhr() - st > ((self._tests().get(sw) or {}).get('frist_s') or TEST_ZEIT_S):
                        try:
                            p.terminate()   # das Werkzeug stellt bei SIGTERM selbst zurueck (Schritt 5)
                        except OSError:
                            pass
                    continue
                self.test_prozesse.pop(sw, None)
                self._test_ende(sw, rc)
            for sw, e in list(self._tests().items()):   # nach einem Neustart des Motors: Prozess ohne Popen
                if e.get('phase') == 'laeuft' and sw not in self.test_prozesse:
                    if not self._test_lebt(e.get('pid'), sw):
                        e.update(phase='fehl', stand=jetzt_iso(self.uhr()), grund=TEST_UNTERBROCHEN, pid=None, offen=True)
                        self._tests_sichern()
        except Exception as x:   # noqa: BLE001
            self.fehl('Stellweg-Test: Ernten gescheitert: %s' % str(x)[:160])

    def _test_lebt(self, pid, sw):   # nach einem Neustart: laeuft unter dieser Nummer wirklich noch der Test dieses Stellwegs? Im neuen Behaelter traegt sie oft ein anderer.
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            return False
        try:
            os.kill(pid, 0)
        except OSError:
            return False
        try:
            with open('/proc/%d/cmdline' % pid, 'rb') as f:
                z = f.read().split(b'\0')
        except OSError:
            return True
        return sw.encode() in z and (b'--ausfuehren' in z)

    def _sicherung_offen(self, sw, start):
        """-> (Pfad, Inhalt) der juengsten Sicherung dieses Tests, die noch nicht zurueckgestellt ist, oder None"""
        o = os.path.join(self.home, 'einrichtung', 'stellweg_test')
        try:
            L = [os.path.join(o, x) for x in os.listdir(o) if x.endswith('_%s_sicherung.json' % sw)]
            L = [x for x in sorted(L, key=os.path.getmtime, reverse=True) if start is None or os.path.getmtime(x) >= start - 1]
        except OSError:
            return None
        for p in L:
            d, _g = _schutz_json(p)
            if isinstance(d, dict) and d.get('stellweg', sw) != sw:   # nur das Ende des Namens gleich
                continue
            return None if isinstance(d, dict) and d.get('erledigt') else (p, d if isinstance(d, dict) else {})
        return None

    def _tests_zurueck(self):   # RUECKSTELL_V1: ein Test ist mitten im Lauf gestorben oder sein Rueckweg nicht bestaetigt -- sonst bliebe das Geraet an
        """Stellt den Stand von vor dem Test mit dem Werkzeug selbst zurueck (eigener Prozess, Protokoll daneben), je Minute noch einmal, bis es bestaetigt ist. Auch an einem
        eingeschalteten Geraet: sein Treiber hielte das "an" fuer eine Hand; er pausiert, solange das Werkzeug test.json erneuert. Wirft nie."""
        for sw, e in list(self._tests().items()):
            if not e.get('offen'):
                continue
            try:
                p, seit = self.zurueck_prozesse.get(sw) or (None, 0)
                if p is not None:
                    rc = p.poll()
                    if rc is None:
                        if self.uhr() - seit > ZURUECK_ZEIT_S:
                            p.kill()
                        continue
                    self.zurueck_prozesse.pop(sw)
                    if rc in (0, RUECKWEG_NIE):   # RUECKWEG_NIE: die Sicherung ist zu alt oder unlesbar
                        self._zurueck_ende(sw, e, rc == 0)
                        continue
                if self.uhr() - (_iso_zeit(e.get('stand') or e.get('start')) or self.uhr()) > ZURUECK_MAX_S:
                    self._zurueck_ende(sw, e, False)
                    continue
                if self.uhr() - seit < ZURUECK_ALLE_S:
                    self.zurueck_prozesse[sw] = (None, seit)
                    continue
                S = self._sicherung_offen(sw, _iso_zeit(e.get('start')))
                if S is None:   # der Test hatte noch nichts gestellt
                    e.pop('offen')
                    self._tests_sichern()
                    continue
                ev_ = S[1].get('steller') == 'evcc'
                w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                skript = self.test_skript or os.path.join(w_, EVCC_TEST_SKRIPT if ev_ else TEST_SKRIPT)
                env = self._test_umgebung(sw)
                if ev_ and not env.get('EVCC_URL'):
                    env['EVCC_URL'] = self._evcc_adresse() or ''
                P_ = (self.test_starter or _test_starten)([sys.executable, '-B', skript, '--zurueck', S[0], '--ausfuehren', '--treiber-heim', self.steller_home, '--stellweg', sw],
                                                          env, os.path.join(self.lauf, 'stellweg_test_%s_zurueck.log' % sw))
                self.zurueck_prozesse[sw] = (P_, self.uhr())
                self._schutz_log('stellweg_test %s: Stand von vor dem Test wird zurueckgestellt' % sw)
            except Exception as x:   # noqa: BLE001
                self.zurueck_prozesse[sw] = (None, self.uhr())
                self.fehl('Stellweg-Test: Zurueckstellen gescheitert, naechster Versuch gleich: %s' % str(x)[:160])

    def _zurueck_ende(self, sw, e, ok):
        e.pop('offen')
        e['zurueck'] = 'ok' if ok else 'nie'   # die Anzeige sagt es dazu (_schalt_motor)
        self._tests_sichern()
        self._schutz_log('stellweg_test %s: %s' % (sw, 'steht wieder wie vor dem Test' if ok else 'Zurueckstellen aufgegeben, bitte am Geraet nachsehen'))
        if not ok:
            self.fehl('Stellweg-Test %s: der Stand von vor dem Test liess sich nicht zurueckstellen, bitte am Geraet nachsehen' % sw)

    def _evcc_adresse(self):   # dieselbe Quelle und Form wie der Zustand (Umgebung vor ~/.wp_env, nur http://host[:port]) oder None
        try:
            from basis import zugang as z_, treiber_evcc as te_
            u_ = str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip()
            return te_.EvccGeraet(u_).url if u_ else None
        except Exception:   # noqa: BLE001
            return None

    def tests_stoppen(self):   # RUECKSTELL_V1: die App geht aus -- ein laufender Test stellt bei SIGTERM selbst zurueck; was dafuer zu lange braucht, holt der naechste Start nach
        L = [p for p in self.test_prozesse.values() if p.poll() is None]
        for p in L:
            try:
                p.terminate()
            except OSError:
                pass
        t0 = time.monotonic()
        while any(p.poll() is None for p in L) and time.monotonic() - t0 < TEST_STOPP_S:
            time.sleep(0.2)

    def _test_umgebung(self, name):
        port = self.server.server_address[1] if self.server is not None else self.port
        env = dict(os.environ, HOME=self.home, ES_MOTOR_URL='http://127.0.0.1:%d' % port, PYTHONDONTWRITEBYTECODE='1')
        for k_ in ('HASS_URL', 'HASS_TOKEN', 'SUPERVISOR_TOKEN', 'HASSIO_TOKEN'):   # der Zugang nur aus ~/.wp_env (wie der Motor)
            env.pop(k_, None)
        env.pop('ES_STELLT', None)
        if STELLT:   # STELLJOURNAL_V1: was der Test stellt, schreibt er hier mit
            env.update(ES_STELLT=self.lauf, ES_STELLT_NAME=name)
        return env

    def _test_vorschau(self, cmd, env, name):   # ECHT_TEST_V1: was gleich passiert, wie lange, oder warum nicht -- liest nur; laeuft ohne motor.lock, damit die App weiter stellt
        try:
            f = self.vorschau_starter or (lambda c_, e_: subprocess.run(c_, env=e_, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=VORSCHAU_ZEIT_S).stdout.decode('utf-8', 'replace'))
            z = [x for x in f(cmd, env).splitlines() if x.startswith('VORSCHAU ')]
            d = json.loads(z[-1][9:])
            v = {k: d.get(k) if isinstance(d.get(k), t) and (k == 'geht' or not isinstance(d.get(k), bool)) else None for k, t in VORSCHAU_FELDER.items()}
            v['geht'] = v['geht'] is True
            return 200, {'ok': True, 'stellweg': name, 'vorschau': v}
        except Exception as x:   # noqa: BLE001
            return 503, {'ok': False, 'grund': 'Die App kann gerade nicht nachsehen, was der Test tun w\u00fcrde. Bitte gleich noch einmal.', 'fehler': str(x)[:160]}

    def tests_erneuern(self):   # ERNEUERN_APP_V1 (MOTOR_V21, Paket 20b): die App erneuert die Tests ihrer scharfen Geraete selbst. Wirft nie.
        """Je Runde: nur in der App (Steller-Heim != HOME), ohne Not-Aus, ohne laufenden Test, zwischen ERNEUERN_FENSTER Uhr. Je scharfes Geraet mit
        Steller ha_profil, dessen juengster bestandener Test ERNEUERN_AB_TAGE alt ist (oder fehlt), hoechstens ein Versuch je ERNEUERN_ABSTAND_S --
        ueber denselben Weg wie der Knopf (stellweg_test_starten mit erneuern: der Treiber pausiert ueber test.json). Ein Test zugleich."""
        try:
            if os.path.realpath(self.steller_home) == os.path.realpath(self.home):
                return None
            jetzt = self.uhr()
            if not (ERNEUERN_FENSTER[0] <= time.localtime(jetzt).tm_hour < ERNEUERN_FENSTER[1]):
                return None
            if not_aus_lesen(self.ort) is not None or any(p.poll() is None for p in self.test_prozesse.values()) \
                    or any(x.get('phase') == 'laeuft' for x in self._tests().values()):
                return None
            sws = self._mit_rahmen(scharf_lesen(self.ort))
            if not isinstance(sws, dict):
                return None
            T = self._geraete()
            K = [(e.get('stellweg'), 'ha_profil') for e in sorted((T or {}).get('geraete') or [], key=lambda x: str(x.get('stellweg')))
                 if isinstance(e.get('stellweg'), str) and e.get('app') and e.get('steller') == 'ha_profil']
            if ERNEUERN_EVCC_APP and EVCC_WAERME_TEST:   # ERNEUERN_EVCC_APP_V1: auch die Stellwege, die evcc allein stellt (Steller evcc)
                K += [(sw_, 'evcc') for sw_ in sorted(sws) if isinstance(sw_, str) and (self._evcc_allein(sw_) or self._evcc_akku(sw_))]
            if ERNEUERN_EVCC_APP and RAHMEN_TEST_APP:   # RAHMEN_APP_V1: auch der Rahmen (Steller eigen)
                K += [(sw_, 'eigen') for sw_ in sorted(sws) if isinstance(sw_, str) and self._evcc_rahmen(sw_)]
            for sw, steller_ in K:
                if not (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True):
                    continue
                best = _test_best(self.home, sw, steller_, jetzt)
                if best is not None and jetzt - best[0] < ERNEUERN_AB_TAGE * 86400 and not (self._evcc_akku(sw) and self._laden_offen(jetzt)):
                    continue
                vorher = _iso_zeit((self._tests().get(sw) or {}).get('erneuern_versuch'))
                if vorher is not None and jetzt - vorher < ERNEUERN_ABSTAND_S:
                    continue
                code, a_ = self.stellweg_test_starten({'stellweg': sw, 'von': 'Selbst-Erneuerung', 'erneuern': True})
                self._tests().setdefault(sw, {})['erneuern_versuch'] = jetzt_iso(jetzt)
                self._tests_sichern()
                self._schutz_log('stellweg_test %s erneuern: %s %s' % (sw, code, '' if code == 200 else str(a_.get('grund') or a_.get('fehler'))[:120]))
                return sw
        except Exception as x:   # noqa: BLE001
            self.fehl('Stellweg-Test: Erneuern gescheitert: %s' % str(x)[:160])
        return None

    def geraet_test(self, sw):   # STELLWEG_TEST_APP_V1: -> {phase, stand, grund}
        e = self._tests().get(sw)
        if not isinstance(e, dict) or e.get('phase') not in TEST_PHASEN:
            return {'phase': 'keiner', 'stand': None, 'grund': None}
        return {'phase': e['phase'], 'stand': e.get('stand'), 'grund': e.get('grund')}

    def anzeige_modell(self):   # ANZEIGE_MODELL_V1: GET /api/v1/anzeige
        """-> {anzeige: das Modell ANZEIGE_V1 des Standorts, der gerade gilt | None, grund: Klartext | None}, dazu fehler: True, wenn es eins gaebe, es aber
        nicht zu bilden ist (die Integration behaelt dann das letzte). Vor dem Uebernehmen keins: der Pruefstandort der App
        ist erfunden und saehe wie die eigene Anlage aus. Wirft nie."""
        b = self._basis_holen()
        if b is None:
            return {'anzeige': None, 'grund': self.basis_fehler, 'fehler': True}
        if self._am_pruefstandort():
            return {'anzeige': None, 'grund': 'noch keine Anlage \u00fcbernommen'}
        try:
            try:
                from basis import anzeige as AZ
            except ImportError:
                w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if w_ not in sys.path:
                    sys.path.append(w_)
                from basis import anzeige as AZ
            return {'anzeige': AZ.bilden(b[0]), 'grund': None}
        except Exception as x:   # noqa: BLE001
            return {'anzeige': None, 'grund': 'Anzeige-Modell nicht gebildet (%s: %s)' % (type(x).__name__, str(x)[:120]), 'fehler': True}

    def boerse_lesen(self):   # BOERSE_ANZEIGE_V1: GET /api/v1/boersenpreis
        """-> {boerse: der Boersenpreis von heute in ct/kWh, netto, ohne Aufschlag | None, grund: Klartext | None}. Holt hoechstens je BOERSE_GUT_S (nach einem
        Fehlschlag BOERSE_NOCHMAL_S); eine alte Reihe gilt, solange sie jetzt deckt. Wirft nie."""
        try:
            import zoneinfo
            try:
                from basis import boersenpreis as BP
            except ImportError:
                w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if w_ not in sys.path:
                    sys.path.append(w_)
                from basis import boersenpreis as BP
            tz = zoneinfo.ZoneInfo('Europe/Berlin')   # der Handelstag der Zone DE-LU
            if not self.boerse_lock.acquire(timeout=12):   # zwei Anfragen zugleich: ein Abruf; troepfelt der Dienst, wartet niemand ohne Ende
                return {'boerse': None, 'grund': 'Der B\u00f6rsenpreis wird gerade geholt'}
            try:
                b, t = self.boerse, self.uhr()
                jetzt = dt.datetime.fromtimestamp(t, tz)
                if b['um'] is None or not 0 <= t - b['um'] < (BOERSE_NOCHMAL_S if b['grund'] else BOERSE_GUT_S) or not (b['grund'] or BP.heute_lage(b['R'], jetzt, tz)):
                    b.update(um=t, grund=None)
                    try:
                        if self.boerse_hole is not None:
                            d = self.boerse_hole(BP.url(jetzt, tz))
                        else:
                            with urllib.request.urlopen(urllib.request.Request(BP.url(jetzt, tz), headers={'User-Agent': 'energiesteuerung'}), timeout=8) as r:
                                d = json.loads(r.read(4194304).decode('utf-8'))
                        b.update(R=BP.dazu(b['R'], BP.reihe(d), jetzt, tz), stand=jetzt_iso(t))
                        if BP.heute_lage(b['R'], jetzt, tz) is None:   # gueltige Antwort ohne Preis fuer jetzt: wie ein Fehlschlag, sonst fragte jede Anfrage neu
                            b['grund'] = 'F\u00fcr jetzt steht dort kein Preis'
                    except Exception as x:   # noqa: BLE001
                        b['grund'] = str(x)[:120] if isinstance(x, ValueError) and str(x).startswith('Energy-Charts') else 'Energy-Charts gerade nicht erreichbar (%s)' % type(x).__name__
                h = BP.heute_lage(b['R'], jetzt, tz)
            finally:
                self.boerse_lock.release()
            if h is None:
                return {'boerse': None, 'grund': b['grund'] or 'F\u00fcr jetzt steht dort kein Preis'}
            return {'boerse': dict({k: round(v, 3) for k, v in h.items()}, einheit='ct/kWh', quelle=BP.QUELLE, stand=b.get('stand')), 'grund': None}
        except Exception as x:   # noqa: BLE001
            return {'boerse': None, 'grund': 'B\u00f6rsenpreis nicht lesbar (%s)' % type(x).__name__}

    def _pvv_ort_holen(self, t):   # PV_VORSCHAU_V1: self.pvv['ort'] = (Zeit, Breite, Laenge, Zeitzone) aus HA, hoechstens je Stunde -> None oder der Grund. Unter pvv_lock
        c = self.pvv
        if c['ort'] is None or not 0 <= t - c['ort'][0] < PV_VORSCHAU_GUT_S:
            try:
                if self.pvv_ort is not None:
                    K_ = self.pvv_ort()
                else:
                    from basis import ha as h_, zugang as z_
                    u_, tok_ = z_.ha_zugang(pfad=os.path.join(self.home, '.wp_env'))
                    K_ = h_.HA(u_, tok_, timeout=5).konfig()
                c['ort'] = (t, float(K_['latitude']), float(K_['longitude']), str(K_['time_zone']))
                c['om'] = {}   # ein anderer Ort hat anderes Wetter
            except Exception as x:   # noqa: BLE001
                return 'Der Ort aus Home Assistant fehlt (%s)' % type(x).__name__
        return None

    def _pvv_evcc_url(self):   # PV_EVCC_KURVE_V1: die evcc-Adresse wie sie gerade eingetragen ist -- in der App aus der Datei (gilt sofort, nicht erst nach dem Neustart), sonst EVCC_URL
        ad = self._ordner()
        if ad is not None and os.path.lexists(os.path.join(ad, BASIS_DATEI)):
            Z = self._zug_mod()
            if Z is not None:
                try:
                    with open(Z.pfad(os.environ.get('ES_KONFIG') or '/config', os.path.dirname(os.path.abspath(ad)), 'evcc'), encoding='ascii') as f:
                        u = json.loads(f.read(4096)).get('url')
                    if Z.evcc_url_ok(u):
                        return u
                except (OSError, ValueError, AttributeError):
                    pass
        from basis import zugang as z_
        return str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip()

    def _pv_vorschau_evcc(self):   # PV_EVCC_KURVE_V1: GET /api/v1/pv_prognose?quelle=evcc
        """-> {tage: {datum: kWh} fuer heute und morgen, quelle, grund, heute_rest}. heute_rest: die Reihe von evcc beginnt erst jetzt, heute ist nur der Rest.
        Dieselbe Reihe und Rechnung wie sensor.es_pv_evcc im Plan. Der Grund nennt nie die Adresse. Wirft nie."""
        leer = lambda g: {'tage': {}, 'quelle': None, 'grund': g}
        try:
            import zoneinfo
            from basis import evcc_quelle as EQ, pv_quelle as PQ, treiber_evcc as te_
            if self.pvv_evcc is not None:
                S_ = self.pvv_evcc()
            else:
                u = self._pvv_evcc_url()
                if not u:
                    return leer('keine evcc-Adresse eingetragen')
                if not self.pvv_evcc_lock.acquire(timeout=15):
                    return leer('Die Prognose wird gerade geholt')
                try:   # hoechstens ein Abruf je PV_VORSCHAU_NOCHMAL_S und Adresse; gemerkt wird nur der Auszug ohne Zugangsdaten
                    e_ = self.pvv.get('evcc')
                    if e_ is None or e_[1] != u or not 0 <= self.uhr() - e_[0] < PV_VORSCHAU_NOCHMAL_S:
                        try:
                            c_, x_ = te_.http_std('GET', te_.EvccGeraet(u).url + '/api/state', te_.HTTP_TIMEOUT_S)
                            e_ = (self.uhr(), u, EQ.auszug(json.loads(x_)) if c_ == 200 else 'evcc antwortet mit HTTP %s' % c_)
                        except Exception as x:   # noqa: BLE001
                            e_ = (self.uhr(), u, 'evcc nicht erreichbar (%s)' % type(x).__name__)
                        self.pvv['evcc'] = e_
                finally:
                    self.pvv_evcc_lock.release()
                S_ = e_[2]
                if isinstance(S_, str):
                    return leer(S_)
            if not self.pvv_lock.acquire(timeout=15):
                return leer('Die Prognose wird gerade geholt')
            try:
                t = self.uhr()
                g_ = self._pvv_ort_holen(t)
                if g_:
                    return leer(g_)
                tz = zoneinfo.ZoneInfo(self.pvv['ort'][3])
            finally:
                self.pvv_lock.release()
            jetzt = dt.datetime.fromtimestamp(t, tz)
            e = EQ.zustaende(EQ.auszug(S_), jetzt, tz)
            k = PQ.kurve(e['zustaende'].get(EQ.EIDS['pv.prognose_kurve']), tz)
            if k['form'] is None:
                return leer('evcc hat keine Solar-Prognose')
            h, T, rest = jetzt.date(), {}, False
            v = PQ.tag_kwh(k['wh'], 'heute', jetzt, tz, k['deckung'])[0]
            if v is None:
                v, rest = PQ.tag_kwh(k['wh'], 'rest', jetzt, tz, k['deckung'])[0], True
            for d, x in ((h, v), (h + dt.timedelta(days=1), PQ.tag_kwh(k['wh'], 'morgen', jetzt, tz, k['deckung'])[0])):
                if x is not None:
                    T[d.isoformat()] = round(x, 2)
            if h.isoformat() not in T:   # der Plan nimmt eine Kurve nur, wenn sie heute deckt
                return leer('die Solar-Prognose von evcc deckt heute nicht')
            return {'tage': T, 'quelle': 'evcc', 'grund': None, 'heute_rest': rest}
        except Exception as x:   # noqa: BLE001
            return leer('Prognose nicht gelesen (%s)' % type(x).__name__)

    def pv_vorschau(self, frage):   # PV_VORSCHAU_V1: GET /api/v1/pv_prognose
        """frage: {name: Text} aus der Anfrage -> {tage: {datum: kWh}, quelle, grund}. Dieselbe Rechnung wie die eigene Prognose der App (basis/pv_ersatz.py),
        nur mit den Zahlen aus der Anfrage statt aus dem Standort. Wirft nie. quelle=evcc (PV_EVCC_KURVE_V1): die Solar-Prognose von evcc, siehe _pv_vorschau_evcc."""
        if 'quelle' in frage:
            return self._pv_vorschau_evcc() if frage == {'quelle': 'evcc'} else {'tage': {}, 'quelle': None, 'grund': 'quelle: nur evcc, ohne weitere Angaben'}
        leer = lambda g: {'tage': {}, 'quelle': None, 'grund': g}
        try:
            import zoneinfo
            from concurrent.futures import ThreadPoolExecutor
            try:
                from basis import pv_ersatz as PE
            except ImportError:
                w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if w_ not in sys.path:
                    sys.path.append(w_)
                from basis import pv_ersatz as PE
            namen = {'dach%d_%s' % (i, t) for i in range(1, PE.DAECHER + 1) for t in ('kwp', 'neigung_grad', 'richtung_grad')} | {'pv_verlust_pct', 'pv_wr_kw'}
            fremd = sorted(set(frage) - namen)
            if fremd:
                return leer('unbekannt: %s' % str(fremd[0])[:40])
            k = {}
            for n, v in frage.items():
                k[n] = PE._zahl(v)
                if k[n] is None:
                    return leer('%s: keine Zahl' % n)
            D, B = PE.daecher(k)
            if B or not D:
                return leer(B[0] if B else 'keine Modulfl\u00e4che angegeben')
            if not self.pvv_lock.acquire(timeout=15):
                return leer('Die Prognose wird gerade geholt')
            try:
                c, t = self.pvv, self.uhr()
                g_ = self._pvv_ort_holen(t)
                if g_:
                    return leer(g_)
                _t, lat, lon, tzn = c['ort']
                tz = zoneinfo.ZoneInfo(tzn)
                U = {d['nr']: PE.url(lat, lon, d) for d in D}
                c['om'] = {u: e for u, e in c['om'].items() if 0 <= t - e[0] < (PV_VORSCHAU_GUT_S if isinstance(e[1], dict) else PV_VORSCHAU_NOCHMAL_S)}
                offen = sorted(set(U.values()) - set(c['om']))
                c['abrufe'] = [a for a in c['abrufe'] if 0 <= t - a < PV_VORSCHAU_FENSTER_S]
                if len(c['abrufe']) + len(offen) > PV_VORSCHAU_MAX:
                    return leer('Zu viele Anfragen, bitte in ein paar Minuten noch einmal')
                c['abrufe'] += [t] * len(offen)

                def hole(u):
                    try:
                        if self.pvv_hole is not None:
                            return self.pvv_hole(u)
                        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'energiesteuerung'}), timeout=8) as r:
                            return json.loads(r.read(4194304).decode('utf-8'))
                    except Exception as x:   # noqa: BLE001
                        return type(x).__name__
                if offen:
                    with ThreadPoolExecutor(max_workers=PE.DAECHER) as ex:
                        for u, a in zip(offen, ex.map(hole, offen)):
                            c['om'][u] = (t, a)
                ant = {nr: c['om'][u][1] for nr, u in U.items()}
            finally:
                self.pvv_lock.release()
            if not all(isinstance(a, dict) for a in ant.values()):
                return leer('Open-Meteo gerade nicht erreichbar (%s)' % next(a for a in ant.values() if not isinstance(a, dict)))
            T, g = PE.vorschau(ant, k, dt.datetime.fromtimestamp(t, tz), tz)
            return {'tage': T, 'quelle': 'Open-Meteo, CC BY 4.0', 'grund': None} if T else leer(g)
        except Exception as x:   # noqa: BLE001
            return leer('Prognose nicht gerechnet (%s)' % type(x).__name__)

    def _schalt_modul(self):   # SCHALT_TEST_V1: basis/schalt_anzeige.py wie basis/geraete_tabelle.py geladen
        try:
            from basis import schalt_anzeige as ST
        except ImportError:
            w_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if w_ not in sys.path:
                sys.path.append(w_)
            from basis import schalt_anzeige as ST
        return ST

    def _schalt_protokoll(self, pfad):   # SCHALT_TEST_V1: -> (Text, mtime) | (None, None). Das Kettenheim gehoert dem Nutzer kette: nie einem Verweis folgen, nur eine einfache Datei
        try:
            fd = os.open(pfad, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            return None, None
        try:
            with os.fdopen(fd, 'rb') as f:
                st = os.fstat(f.fileno())
                if not stat.S_ISREG(st.st_mode):
                    return None, None
                if st.st_size > SCHALT_TEST_LESEN_B:
                    f.seek(st.st_size - SCHALT_TEST_LESEN_B)
                return f.read(SCHALT_TEST_LESEN_B).decode('utf-8', 'replace'), st.st_mtime
        except OSError:
            return None, None

    def _schalt_eigen(self, sw):   # SCHALT_TEST_V1: der juengste Test, den die App selbst faehrt (hausakku, ladeziel, d2) -> Eintrag | None
        if os.path.realpath(self.steller_home) == os.path.realpath(self.home):
            return None   # am Rechner faehrt sie keinen
        roh, mt = self._schalt_protokoll(os.path.join(self.steller_home, 'einrichtung', 'stellweg_test_%s.log' % sw))
        ST = self._schalt_modul()
        jetzt = self.uhr()
        e = ST.eigen_lesen(roh, dt.datetime.fromtimestamp(jetzt).astimezone()) if roh else None
        if e is None or e.get('stellweg') != sw:
            return None
        t0 = _iso_zeit(e.get('start'))
        if e['ende']:
            phase, grund = ('bestanden', None) if e['rc'] == 0 else ('fehl', e.get('grund'))
        elif t0 is not None and jetzt - t0 <= SCHALT_TEST_EIGEN_S and t0 >= int(self.gestartet):   # vor dem Start der App begonnen: mit ihr beendet
            phase, grund = 'laeuft', None
        else:
            phase, grund = 'fehl', SCHALT_TEST_ABBRUCH
        return {'rot': self._schalt_rot(e['schritte']), 'phase': phase, 'start': e.get('start'), 'stand': e.get('start') if phase == 'laeuft' or mt is None else jetzt_iso(mt), 'grund': grund,
                'kein_test': bool(e.get('kein_test')), 'von': 'App', 'schritte': ST.abschluss(e['schritte'], phase)}

    def _schalt_motor(self, sw):   # SCHALT_TEST_V1: der juengste Test, den der Motor gestartet hat -> Eintrag | None
        e = self._tests().get(sw)
        if not isinstance(e, dict) or e.get('phase') not in ('laeuft', 'bestanden', 'fehl'):
            return None
        ST = self._schalt_modul()
        roh, _mt = self._schalt_protokoll(os.path.join(self.lauf, 'stellweg_test_%s.log' % sw))
        L0 = ST.lesen(roh)
        zr_ = e.get('zurueck')   # RUECKSTELL_V1: was aus dem Zurueckstellen wurde, ersetzt "noch nicht bestaetigt" im Protokoll
        for x in L0 if zr_ in ZURUECK_SATZ else []:
            if x['stand'] == 'fehler' and x['text'].startswith(('Zur\u00fcckstellen', 'Ausschalten gescheitert')):
                x.update(text=ZURUECK_SATZ[zr_], stand='ok' if zr_ == 'ok' else 'fehler')
        L = ST.abschluss(L0, e['phase'])
        grund = e.get('grund') if isinstance(e.get('grund'), str) else None
        noch = '. ' + ZURUECK_SATZ['offen' if e.get('offen') else zr_] if e.get('offen') or zr_ in ZURUECK_SATZ else ''
        return {'rot': self._schalt_rot(L0) or (SCHALT_TEST_ABBRUCH + noch if grund and grund.startswith('Motor neu gestartet') else 'Der Test wurde abgebrochen' + noch if zr_ == 'ok' else None), 'phase': e['phase'], 'start': e.get('start'), 'stand': e.get('stand'), 'grund': grund,
                'kein_test': bool(grund and 'KEIN TEST' in grund), 'von': e.get('von'), 'schritte': L}

    @staticmethod
    def _schalt_rot(L):   # SCHALT_TEST_V1: der Text des Schritts, den das Werkzeug selbst als gescheitert gemeldet hat (nicht: wo es abbrach)
        rot = [x['text'] for x in L if x['stand'] == 'fehler']   # scheitert danach noch das Zurueckstellen, muss das im Grund stehen
        return None if not rot else rot[0] if rot[-1] == rot[0] else '%s. Au\u00dferdem: %s' % (rot[0], rot[-1])

    def _schalt_namen(self):   # SCHALT_TEST_V1: {stellweg: (Name, Steller)} aller Stellwege, die einen Schalt-Test haben koennen
        out = {}
        for x in sorted((self._geraete() or {}).get('geraete') or [], key=lambda x_: str(x_.get('stellweg'))):
            if isinstance(x.get('stellweg'), str) and x.get('app') and x.get('steller') == 'ha_profil':
                out[x['stellweg']] = (x.get('name') if isinstance(x.get('name'), str) and x['name'].strip() else x['stellweg'], 'ha_profil')
        b_ = self._basis_holen()
        for n in sorted((b_[0].katalog().get('stellwege') or {})) if b_ is not None else []:
            if n in out:
                continue
            try:
                st = b_[0].stellweg(n).get('steller')
            except Exception:   # noqa: BLE001 -- der Standort hat ihn nicht
                continue
            if (n in SCHALT_TEST_EIGEN and st == 'eigen') or self._evcc_rahmen(n) or self._evcc_allein(n) or self._evcc_akku(n):
                out[n] = (SCHALT_TEST_NAMEN.get(n, n), st)
        return out

    def _fs_lief_echt(self, sw):   # FS_ECHT_V1: der erste echte Start der Automatik erledigt den Vorbehalt des stillen Tests
        try:
            b = self._basis_holen()
            from basis import treiber_geraet as tg
            i = next(x['id'] for x in (self._geraete() or {}).get('geraete') or [] if x.get('stellweg') == sw)
            with open(os.path.join(self.steller_home, 'treiber', sw, 'zustand.json'), encoding='utf-8') as f:
                return tg.fs_lief_echt(b[0].geraet(i), json.load(f))
        except Exception:   # noqa: BLE001
            return False

    def schalt_tests(self, nur=None):   # SCHALT_TEST_V1
        """-> {stellweg: {name, phase laeuft|bestanden|fehl|keiner, start, stand, grund, kein_test, von, schritte: [{text, stand, um}], gilt_bis, selbst}} (selbst: die App faehrt ihn von allein) --
        der juengste Schalt-Test je Stellweg. grund: Klartext (der rote Schritt), grund_roh: die Zeile des Werkzeugs. Liest nur, wirft nie."""
        out = {}
        try:
            N = self._schalt_namen()
        except Exception:   # noqa: BLE001
            N = {}
        jetzt = self.uhr()
        for sw, (name, steller) in N.items():
            if nur is not None and sw != nur:
                continue
            try:
                K = [k_ for k_ in (self._schalt_motor(sw), self._schalt_eigen(sw) if sw in SCHALT_TEST_EIGEN and steller == 'eigen' else None) if k_ is not None]
                e = max(K, key=lambda k_: (k_['phase'] == 'laeuft', _iso_zeit(k_.get('start')) or 0.0)) if K else \
                    {'phase': 'keiner', 'start': None, 'stand': None, 'grund': None, 'kein_test': False, 'von': None, 'schritte': []}
                if e['phase'] == 'bestanden' and any(s_.get('offen') == self._schalt_modul().OFFEN_START for s_ in e['schritte']) and self._fs_lief_echt(sw):   # FS_ECHT_V1
                    for s_ in e['schritte']:
                        if s_.get('offen') == self._schalt_modul().OFFEN_START:
                            s_.pop('offen')
                            s_.update(text=self._schalt_modul().LIEF_ECHT, stand='ok')
                offen_ = [t_ for t_ in [s_.pop('offen', None) for s_ in e['schritte']] if t_]
                if offen_ and e['phase'] == 'bestanden':   # WIRKUNG_OFFEN_V1: bestanden, aber das hat der Test nicht geprueft
                    e['offen'] = offen_[0]
                e['grund_roh'], rot = e['grund'], e.pop('rot', None)
                if e['phase'] == 'fehl':
                    e['grund'] = rot or self._schalt_modul().text_kurz(e['grund'])
                b_ = test_bestanden(self.home, sw, steller, jetzt)
                if e['phase'] == 'keiner' and b_['gilt_bis']:   # BESTANDEN_GILT_V1: der Test ist bestanden und gilt, nur seine Schritte sind nicht mehr da (Test des Rechners oder aufgeraeumt)
                    e.update(phase='bestanden', stand=b_['bestanden_am'])
                e.update(name=name, gilt_bis=b_['gilt_bis'], stellweg=sw, selbst=sw in SCHALT_TEST_EIGEN and steller == 'eigen')
                out[sw] = e
            except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
                out[sw] = {'stellweg': sw, 'name': name, 'phase': 'keiner', 'start': None, 'stand': None, 'grund': 'nicht lesbar (%s)' % type(x).__name__, 'grund_roh': None,
                           'kein_test': False, 'von': None, 'schritte': [], 'gilt_bis': None, 'selbst': False}
        return out

    def _stellt_roh(self, SJ, ab, fehler=None):
        """-> die Eintraege aller Schreiber des Stelljournals ab `ab` (None: alle), fuer die Seite und den Protokoll-Export; fehler: Liste, was nicht lesbar war"""
        T = os.path.join(self.steller_home, 'treiber')
        try:
            sws = sorted(x for x in os.listdir(T) if not os.path.islink(os.path.join(T, x)))
        except OSError as x:
            sws = []
            if fehler is not None and not isinstance(x, FileNotFoundError):
                fehler.append('treiber nicht lesbar (%s)' % type(x).__name__)
        return SJ.lesen([os.path.join(self.home, 'schreibtor', SJ.DATEI), os.path.join(self.lauf, SJ.DATEI)] + [os.path.join(T, x, SJ.DATEI) for x in sws], ab=ab, fehler=fehler)

    def stellt(self, nur=None):   # STELLJOURNAL_V1
        """-> {vorgaenge: [...], seit, tage} -- was die App gestellt hat (basis/stelljournal.py vorgaenge), die neueste Handlung zuerst. Liest nur, wirft nie."""
        try:
            self._schalt_modul()   # legt basis/ in den Pfad
            from basis import stelljournal as SJ
            ab_ = dt.datetime.fromtimestamp(self.uhr() - SJ.TAGE * 86400).astimezone()
            E = self._stellt_roh(SJ, ab_)
            seit = E[0]['um'] if E else None
            N, ids = dict(STELLT_NAMEN), {}
            for x in (self._geraete() or {}).get('geraete') or []:
                if isinstance(x.get('stellweg'), str):
                    ids[x['stellweg']] = x.get('id')
                    if isinstance(x.get('name'), str) and x['name'].strip():
                        N[x['stellweg']] = x['name']
            A_ = (self._basis_holen() or (None,))[0]
            t_ = self.schalt_tests(nur) if SCHALT_TEST else {}
            V = SJ.vorgaenge([e for e in E if nur is None or e['sw'] == nur], N, t_, klartext=lambda sw, g: self.geraet_klartext(A_, ids.get(sw), g), ab=ab_)
            for v in V:
                v['name'] = N.get(v['sw'], v['name']) if v['art'] == 'test' else v['name']
                v['ding'] = STELLT_DING.get(v['sw']) or ids.get(v['sw'])
            return {'vorgaenge': V, 'seit': seit, 'tage': SJ.TAGE}
        except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
            return {'vorgaenge': [], 'seit': None, 'tage': None, 'fehler': type(x).__name__}

    def _plaene_alt(self):   # BAENDER_V1
        """-> [(Stand s, {q0, wp_el, ohm, auto})] der Plan-Dateien der letzten 28 h; jede Datei wird einmal gelesen. Wirft nie."""
        d_ = os.path.join(self.steller_home, 'verteiler')
        ab_ = 'plan_%s' % dt.datetime.fromtimestamp(self.uhr() - 28 * 3600).strftime('%Y%m%d_%H%M')
        try:
            namen = sorted(n for n in os.listdir(d_) if PLAN_NAME.match(n) and n >= ab_)
        except OSError:
            namen = []
        M = getattr(self, '_plan_merker', None) or {}
        neu = {}
        for n in namen:
            if n in M:
                neu[n] = M[n]
                continue
            try:
                p_ = os.path.join(d_, n)
                if os.path.getsize(p_) > 8 * 1024 * 1024:
                    continue
                with open(p_, encoding='utf-8') as f:
                    P = json.load(f)
                R = P.get('reihen') or {}
                neu[n] = (dt.datetime.fromisoformat(P['stand']).timestamp(),
                          dict({k: R.get(k) for k in ('wp_el', 'ohm', 'auto')}, q0=dt.datetime.fromisoformat(P['zeiten'][0]).timestamp()))
            except Exception:   # noqa: BLE001 -- eine kaputte alte Datei fehlt in der Rueckschau, mehr nicht
                continue
        self._plan_merker = neu
        return list(neu.values())

    def baender(self):   # BAENDER_V1
        """-> {lage, plan, zeilen}: je Geraet, was es tun soll, was der Plan vorsieht und ob etwas nicht stimmt (basis/baender.py). Liest nur, wirft nie."""
        try:
            self._schalt_modul()   # legt basis/ in den Pfad
            from basis import baender as BN
            from basis import stelljournal as SJ
            am = self.anzeige_modell()
            if not am.get('anzeige'):
                return {'zeilen': [], 'lage': None, 'grund': am.get('grund')}
            A_ = self._basis_holen()[0]
            pl = plan_lesen(self.steller_home, self.uhr())
            roh = {}
            q_ = pl.get('quelle')
            if isinstance(q_, str) and PLAN_NAME.match(q_):
                try:
                    with open(os.path.join(self.steller_home, 'verteiler', q_), encoding='utf-8') as f:
                        roh = json.load(f).get('attr') or {}
                except (OSError, ValueError, AttributeError):
                    roh = {}
            T = self._geraete() or {}
            ids = {x['stellweg']: x.get('id') for x in T.get('geraete') or [] if isinstance(x.get('stellweg'), str)}
            D = {}
            for i in ids.values():
                try:
                    D[i] = A_.geraet(i)
                except Exception:   # noqa: BLE001
                    pass
            r = BN.bilden(am['anzeige'], schutz=dict(self.schutz(), anlauf=self.uhr() - self.gestartet < ANLAUF_S), geraete=self.geraete_zustand(), plan=pl, roh=roh, alt=self._plaene_alt(), dinge=D,
                          vorgaenge=self.stellt()['vorgaenge'], jetzt=self.uhr(),
                          grund_text=lambda g, sw: SJ.grund_text(g) if isinstance(g, str) else None)
            json.dumps(r)
            return r
        except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
            return {'zeilen': [], 'lage': None, 'grund': 'nicht lesbar (%s)' % type(x).__name__, 'fehler': type(x).__name__}

    def kosten(self):   # KOSTEN_V1
        """-> basis/nutzen.anzeige(): Kosten je Tag und Vergleich mit ohne Steuerung; gerechnet nur, wenn sich Datei, Tag oder Standort geaendert hat. Liest nur, wirft nie."""
        try:
            A_ = (self._basis_holen() or (None,))[0]
            if A_ is None:
                return {'tage': [], 'summe': None, 'vergleich': False, 'grund': 'kein Standort'}
            from basis import nutzen as NZ
            pf, heute = os.path.join(self.steller_home, NZ.ROH_REL), dt.datetime.fromtimestamp(self.uhr()).date()

            def stand(p):
                try:
                    st = os.stat(p)
                    return st.st_mtime_ns, st.st_size
                except OSError:
                    return None
            schl = tuple(stand(os.path.join(self.steller_home, r)) for r in (NZ.ROH_REL, NZ.TAG_REL, NZ.KAP_REL)) + (heute, self.basis_stand)
            alt = getattr(self, '_kosten_merker', None)
            if alt is None or alt[0] != schl:
                alt = (schl, NZ.anzeige(pf, NZ.angaben(lambda p, n: A_.kennwert(p, n), self.steller_home), heute))
                json.dumps(alt[1], allow_nan=False)
                self._kosten_merker = alt
            return dict(alt[1])
        except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
            return {'tage': [], 'summe': None, 'vergleich': False, 'grund': 'nicht lesbar (%s)' % type(x).__name__, 'fehler': type(x).__name__}

    def _evcc_allein(self, name):   # WAERME_TEST_APP_V1
        """stellt evcc den Stellweg name allein (Steller evcc laut basis.anlage, Katalog stellwege.<name>.allein.evcc)? Wirft nie."""
        try:
            b_ = self._basis_holen()
            if b_ is None:
                return False
            x_ = (b_[0].katalog().get('stellwege') or {}).get(name) or {}
            return (isinstance(x_.get('allein'), dict) and isinstance(x_['allein'].get('evcc'), dict)
                    and b_[0].stellweg(name).get('steller') == 'evcc')
        except Exception:   # noqa: BLE001
            return False

    def _laden_offen(self, jetzt):   # AKKU_EVCC_APP_V1
        """ist jetzt ein Schalt-Test faellig, weil der Hausakku aus dem Netz laden darf, das Laden aber nicht geprueft ist (Auto lud, Akku voll, gescheitert,
        damals nicht erlaubt)? Je vergeblichem Versuch laenger warten: der Test haelt die Steuerung einige Minuten an."""
        try:
            wort, n, mt = _laden_versuche(self.home, jetzt)
            return wort not in ('bestanden', 'kann nicht') and mt is not None and jetzt - mt > LADEN_NACHHOLEN_S[min(n, len(LADEN_NACHHOLEN_S) - 1)] and bool(self._basis_holen()[0].hat('netzladen'))
        except Exception:   # noqa: BLE001
            return False

    def _evcc_akku(self, name):   # AKKU_EVCC_APP_V1
        """ist name der Stellweg hausakku mit Steller evcc (Katalog: test nennt evcc)? Wirft nie."""
        try:
            b_ = self._basis_holen()
            x_ = (b_[0].katalog().get('stellwege') or {}).get(name) if name == 'hausakku' and b_ is not None else None
            return isinstance(x_, dict) and 'evcc' in (x_.get('test') or []) and b_[0].stellweg(name).get('steller') == 'evcc'
        except Exception:   # noqa: BLE001
            return False

    def _evcc_rahmen(self, name):   # RAHMEN_APP_V1
        """ist name der Stellweg evcc_rahmen des Katalogs mit Steller eigen laut basis.anlage? Wirft nie."""
        try:
            b_ = self._basis_holen()
            return (name == 'evcc_rahmen' and b_ is not None and isinstance((b_[0].katalog().get('stellwege') or {}).get(name), dict)
                    and b_[0].stellweg(name).get('steller') == 'eigen')
        except Exception:   # noqa: BLE001
            return False

    def _mit_rahmen(self, sws):   # RAHMEN_STELLT_V1
        """Schalterstand mit dem Rahmen: ohne eigenen Eintrag gilt evcc_rahmen (Steller eigen) als scharf, sobald sein Treiber-Marker liegt -- sonst
        liefe sein Test ohne Pause des Treibers (zwei Schreiber) und die App erneuerte ihn nie. Ein Eintrag von Hand (auch aus) gilt. Wirft nie."""
        n = 'evcc_rahmen'
        if RAHMEN_STELLT and isinstance(sws, dict) and n not in sws and self._evcc_rahmen(n) \
                and os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):   # wie marker und stellt_hier: ein toter Verweis zaehlt nicht
            return dict(sws, **{n: {'scharf': True}})
        return sws

    def _schutz_dauer_s(self, e):   # Mindestlauf und Mindestpause des Geraets verlaengern die Frist des echten Laufs
        try:
            from basis import anlage as A_
            z = (A_.geraet(e['id']) or {}).get('schutz') if e else None
        except Exception:   # noqa: BLE001 -- ohne Standort gilt die uebliche Frist
            z = None
        return 60 * sum(x for x in ((z or {}).get('min_lauf_min'), (z or {}).get('pause_min')) if isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < x <= 1440)

    def stellweg_test_starten(self, body):   # STELLWEG_TEST_APP_V1 (BAU2B_V1 par. 3)
        """POST /api/v1/stellweg_test {stellweg, von?} -> (code, Antwort)."""
        name = body.get('stellweg')
        if not isinstance(name, str) or not name:
            return 400, {'ok': False, 'fehler': 'stellweg (Text) fehlt'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        ev_ = self._evcc_allein(name) if EVCC_WAERME_TEST else False   # WAERME_TEST_APP_V1
        er_ = (not ev_) and RAHMEN_TEST_APP and self._evcc_rahmen(name)   # RAHMEN_APP_V1
        ea_ = EVCC_WAERME_TEST and not (ev_ or er_) and self._evcc_akku(name)   # AKKU_EVCC_APP_V1
        ev_ = ev_ or er_ or ea_
        T = None if ev_ else self._geraete()
        e = next((x for x in (T or {}).get('geraete') or [] if x.get('stellweg') == name and x.get('app') and x.get('steller') == 'ha_profil'), None)
        if e is None and not ev_:
            return 400, {'ok': False, 'fehler': 'unbekannt: %s ist kein Ger\u00e4t mit Steller ha_profil' % name[:40]}
        if os.path.realpath(self.steller_home) == os.path.realpath(self.home):
            return 409, {'ok': False, 'grund': 'der Stellweg-Test \u00fcber den Motor l\u00e4uft nur in der App (hier: werkzeug/stellweg_test_ha.py von Hand)'}
        skript = self.test_skript or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), EVCC_TEST_SKRIPT if ev_ else TEST_SKRIPT)
        if not os.path.isfile(skript):
            return 503, {'ok': False, 'grund': '%s fehlt im Paket' % (EVCC_TEST_SKRIPT if ev_ else TEST_SKRIPT)}
        fd = None if body.get('vorschau') is True else self._schutz_sperre()
        if fd is None and body.get('vorschau') is not True:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            self.tests_ernten()
            if any(p.poll() is None for p in self.test_prozesse.values()) or any(x.get('phase') == 'laeuft' for x in self._tests().values()):
                return 409, {'ok': False, 'grund': 'ein Stellweg-Test l\u00e4uft schon'}
            if (self._tests().get(name) or {}).get('offen'):   # RUECKSTELL_V1
                return 409, {'ok': False, 'grund': 'Der letzte Test ist abgebrochen. Die App stellt das Ger\u00e4t gerade zur\u00fcck, danach geht ein neuer Test.'}
            sws = self._mit_rahmen(scharf_lesen(self.ort))
            ist_scharf = isinstance((sws or {}).get(name), dict) and sws[name].get('scharf') is True
            echt, trotz = body.get('echt') is True, body.get('echt') is True and body.get('trotz') is True   # ECHT_TEST_V1
            erneuern = ERNEUERN_APP and body.get('erneuern') is True and ist_scharf and (not ev_ or ERNEUERN_EVCC_APP)   # ERNEUERN_APP_V1: der Treiber pausiert ueber test.json (ERNEUERN_EVCC_APP_V1: auch der evcc-Treiber)
            if sws is None or (ist_scharf and not erneuern):
                return 409, {'ok': False, 'grund': '%s ist scharf -- erst \u201eScharf aus\u201c, dann testen (der Treiber w\u00fcrde mitschreiben)' % name}
            if (not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN:   # NUR_ZEIGEN_V1
                return 409, {'ok': False, 'nur_zeigen': True, 'grund': 'Die App zeigt gerade nur an. Erst auf \u201eStrom + W\u00e4rme\u201c \u201eAb jetzt stellen\u201c dr\u00fccken, dann testen.'}
            if not_aus_lesen(self.ort) is not None:
                return 409, {'ok': False, 'grund': 'Not-Aus aktiv -- kein Stellweg-Test'}
            teil = self.steller_home
            for t_ in ('treiber', name):   # das Kettenheim gehoert dem Nutzer kette: nie einem Verweis folgen (test.json schreibt das Werkzeug dort)
                teil = os.path.join(teil, t_)
                if os.path.islink(teil) or (os.path.exists(teil) and not os.path.isdir(teil)):
                    return 409, {'ok': False, 'grund': 'Kettenheim: %s ist kein Ordner (Verweis?) -- kein Test' % os.path.relpath(teil, self.steller_home)}
            os.makedirs(self.lauf, exist_ok=True)
            log_ = os.path.join(self.lauf, 'stellweg_test_%s.log' % name)
            cmd = [sys.executable, '-B', skript, '--stellweg', name, '--ausfuehren', '--bericht', os.path.join(self.home, 'einrichtung', 'stellweg_test'),
                   '--treiber-heim', self.steller_home] + (['--erneuern'] if erneuern else [])
            env = self._test_umgebung(name)
            if ev_:   # WAERME_TEST_APP_V1: now -> off am Waerme-Ladepunkt; die Adresse nur in der Umgebung (EVCC_URL wie der Motor), nie auf der Kommandozeile
                cmd = [sys.executable, '-B', skript, '--rahmen-test' if er_ else '--akku-test' if ea_ else '--waerme-test', '--ausfuehren', '--bericht', os.path.join(self.home, 'einrichtung', 'stellweg_test')] + (
                    ['--erneuern', '--treiber-heim', self.steller_home, '--stellweg', name] if erneuern else ['--treiber-heim', self.steller_home, '--stellweg', name] if ea_ else [])   # ERNEUERN_EVCC_APP_V1 (ZP 11: der Name); RAHMEN_APP_V1: --rahmen-test
                u_ = self._evcc_adresse()   # ZP 12
                if not u_:
                    return 409, {'ok': False, 'grund': 'evcc-Adresse fehlt oder unbrauchbar (EVCC_URL) -- kein Test'}
                env['EVCC_URL'] = u_
            if body.get('vorschau') is True:   # ECHT_TEST_V1
                return self._test_vorschau([x_ for x_ in cmd if x_ != '--ausfuehren'] + ['--vorschau'], env, name)
            cmd += (['--echt'] if echt else []) + (['--trotz'] if trotz else [])
            try:
                p = (self.test_starter or _test_starten)(cmd, env, log_)
            except Exception as x:   # noqa: BLE001
                return 500, {'ok': False, 'fehler': 'Test nicht gestartet: %s' % str(x)[:160]}
            with self.test_sperre:   # SCHALT_TEST_V1
                self.test_prozesse[name] = p
                um = jetzt_iso(self.uhr())
                self._tests()[name] = {'phase': 'laeuft', 'stand': um, 'start': um, 'grund': None, 'pid': getattr(p, 'pid', None), 'von': von, **({'echt': True, 'frist_s': ECHT_ZEIT_S + self._schutz_dauer_s(e)} if echt else {})}
                self._tests_sichern()
            self._schutz_log('stellweg_test %s gestartet (von %s)%s%s' % (name, von, ' echt' if echt else '', ', Hausregel fuer diesen Test aufgehoben' if trotz else ''))
            return 200, {'ok': True, 'stellweg': name, 'test': self.geraet_test(name)}
        finally:
            if fd is not None:
                os.close(fd)

    # LERNKARTE_V1
    def lernen_schreiben(self, body):
        """POST /api/v1/lernen {art, name, an, wert?, von?} -> (code, Antwort). Schreibt nur <Steller-Heim>/verteiler/lern_ausnahmen.json; nie eine Messung."""
        an = body.get('an')
        if not isinstance(an, bool):
            return 400, {'ok': False, 'fehler': 'an (true/false) fehlt'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        gesehen = body.get('wert')   # die Zahl auf dem Knopf (kWh im Jahr); eine aeltere Oberflaeche schickt keine
        if gesehen is not None and (isinstance(gesehen, bool) or not isinstance(gesehen, (int, float)) or not 0 <= gesehen <= 1e6):
            return 400, {'ok': False, 'fehler': 'wert ist keine Zahl'}
        from basis import lernkarte as LK
        heim = self.steller_home
        p = os.path.join(heim, LK.AUSNAHME_REL)
        if not os.path.isdir(os.path.dirname(p)):
            return 409, {'ok': False, 'grund': 'Die App plant hier noch nicht, es gibt nichts auszunehmen'}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            t = self.uhr()
            bekannt = set()
            for k in LK.karten(heim, dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()):
                if k['id'] == 'geraete':
                    bekannt = {g['name'] for g in k['geraete']}
            alt = LK.ausnahmen_lesen(heim)
            heute = dt.datetime.fromtimestamp(t).date()
            neu, grund = LK.ausnahme_setzen(alt, body.get('art'), body.get('name'), an, jetzt_iso(t), von, bekannt, heute, LK.vorschlaege(heim, heute) if body.get('art') == 'wert' else None, gesehen)
            if neu is None:
                return 400, {'ok': False, 'grund': grund}
            if {k: neu[k] for k in ('tage', 'geraete', 'werte')} != alt:   # dieselbe Bitte noch einmal: nichts zu schreiben
                if os.path.islink(p) or os.path.isdir(p):
                    return 409, {'ok': False, 'grund': 'lern_ausnahmen.json ist keine einfache Datei'}
                schutz_atomar(p, neu)
                self._schutz_log('lernen %s %s %s (von %s)' % (body['art'], body['name'], ('angenommen' if an else 'zurueck zur Angabe') if body['art'] == 'wert' else 'ausgenommen' if an else 'wieder dabei', von))
                if body['art'] != 'geraet':   # der Planer liest die Tage selbst; ein Geraet braucht erst den Lauf des Lernens (start.py kern_minute)
                    self._plan_anstossen('lernen %s' % body['name'])
            return 200, {'ok': True, 'ausnahmen': {k: neu[k] for k in ('tage', 'geraete', 'werte')}}
        finally:
            os.close(fd)

    # ANMELDUNG_V1
    def _dauer_programm(self, G):   # LAUF_DAUER_V1: ein Geraet, das sein Programm meldet -> die gemessene Laufzeit genau dieses Programms (Treiber); lief es noch nie, die laengere aus Schaetzung und
        # gelerntem Lauf (der stammt vielleicht von einem kurzen Programm). -> (min oder None, Programm, gemessen). Wirft nie.
        try:
            if not LAUF_DAUER or not isinstance(G['schalten'].get('programm'), dict):
                return None, None, False
            from basis import geraete_tabelle as GT
            k = GT.kanal_lesen(self.steller_home, G.get('stellweg') or 'ding_%s' % G['id'])[0]
            f = ((k or {}).get('teile') or {}).get('fernstart') or {}
            gut = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool) and 0 < y <= 1440   # noqa: E731
            if gut(f.get('dauer_min')):
                return float(f['dauer_min']), f.get('programm'), True
            d = G['ziel'].get('dauer_min', 120)
            L = [float(y) for y in (d.get('vorgabe') if isinstance(d, dict) else d, self._dauer_plan(G)) if gut(y)]
            return (max(L) if L else None), f.get('programm'), False
        except Exception:   # noqa: BLE001
            return None, None, False

    def _dauer_gelernt(self, G):
        return self._dauer_programm(G)[0] or self._dauer_plan(G)

    def _dauer_plan(self, G):   # FRIST_WEITER_V1: die gemessene Laufdauer (min) aus dem letzten Plan, wie sie auch der Plan nimmt (vt_09 _gt_gelernt); sonst None. Wirft nie.
        try:
            d_ = os.path.join(self.steller_home, 'verteiler')
            n = max(x for x in os.listdir(d_) if PLAN_NAME.match(x))
            p_ = os.path.join(d_, n)
            if not -300 <= self.uhr() - os.path.getmtime(p_) <= 6 * 3600 or os.path.getsize(p_) > 8 * 1024 * 1024:
                return None
            with open(p_, encoding='utf-8') as f:
                e = json.load(f)['attr']['geraete'].get(G['ziel'].get('profil') or G.get('name'))
            if not isinstance(e, dict) or not e.get('programm') or e.get('fehler') or e.get('gebucht'):
                return None
            x = [e.get('dauer_min'), e.get('energie_kwh')]
            return float(x[0]) if all(isinstance(y, (int, float)) and not isinstance(y, bool) and 0 < y <= 1440 for y in x) else None
        except Exception:   # noqa: BLE001
            return None

    def _frist_weiter(self, G, t, seit=None, dauer=None):   # FRIST_WEITER_V1: ist die Frist der Tageszeit mit der Laufdauer nicht mehr zu schaffen, gilt die naechste. fertig_bis bleibt null: eine Zeit im Popup geht vor, eine verpasste Frist rueckt weiter. -> {frist, frist_statt} oder {}. Wirft nie.
        try:
            from basis.treiber_geraet import frist_uhr, frist_weiter
            z = G['ziel']
            d = z.get('dauer_min', 120)
            r = frist_weiter(z, t if seit is None else seit, dauer or self._dauer_gelernt(G) or float(d.get('vorgabe') if isinstance(d, dict) else d), t)
            if r is None and seit is not None and z.get('fertig_regeln') and frist_uhr(z, None, seit, seit) <= t:
                return {'frist': jetzt_iso(frist_uhr(z, None, seit, t))}   # REGEL_NEU_V1: das Ende ab der Anmeldung ist vorbei -> die naechste festhalten, sonst wandert sie mit der Tageszeit
            return {} if r is None else {'frist': jetzt_iso(r[0]), 'frist_statt': jetzt_iso(r[1])}
        except Exception:   # noqa: BLE001 -- dann wie zuvor: die Frist der Tageszeit
            return {}

    def _frist_luecke(self, G, t, e, m, dauer):   # FRIST_LUECKE_V1: der Kanal m wartet noch, sein spaetester Start ist aber laengst vorbei (App aus, Home Assistant weg) -> die naechste Frist statt eines Starts, der zu spaet fertig wird. Ist auch
        # die Frist selbst schon vorbei, bleibt es beim Treiber (er beendet die Anmeldung, nie ein Start hinterher). -> {frist, frist_statt, frist_ab} oder {}. Wirft nie.
        try:
            from basis import treiber_geraet as TG
            sp, fb = _iso_zeit(m.get('spaetester')), _iso_zeit(m.get('fertig_bis'))
            if not TG.FRIST_LUECKE or m.get('seit') != e.get('seit') or sp is None or fb is None or not sp < t < fb:   # die 15 Minuten Spielraum hat frist_weiter
                return {}
            r = TG.frist_weiter(G['ziel'], _iso_zeit(e['seit']), max(dauer or 0, (fb - sp) / 60.0), t, fb)
            return {} if r is None or jetzt_iso(r[0]) == e.get('frist') else {'frist': jetzt_iso(r[0]), 'frist_statt': jetzt_iso(r[1]), 'frist_ab': jetzt_iso(t)}
        except Exception:   # noqa: BLE001 -- dann wie zuvor
            return {}

    def _anmeldung_dazu(self, G, t):   # was der Motor beim Anmelden ohne feste Zeit mitgibt: FRIST_WEITER_V1 frist/frist_statt, DAUER_GELERNT_V1 dauer_min, REGEL_NEU_V1 regeln. Wirft nie.
        try:
            from basis.treiber_geraet import regeln_text
            d_ = self._dauer_gelernt(G)
            p_ = self._dauer_programm(G)
            return dict(self._frist_weiter(G, t), regeln=regeln_text(G), **(dauer_dazu(p_) if p_[0] else {'dauer_min': d_} if d_ else {}))
        except Exception:   # noqa: BLE001
            return {}

    def anmeldung_regeln(self, gesperrt=False):   # REGEL_NEU_V1: je Runde und gleich beim Uebernehmen (gesperrt: motor.lock ist schon gehalten) -- hat jemand die Fristen je Tageszeit geaendert, waehrend ein Geraet wartet, gelten die neuen: die festgehaltene Frist wird neu gerechnet. -> [stellwege]. Wirft nie.
        try:
            an = {sw: e for sw, e in anmeldung_lesen(self.ort).items() if _iso_zeit(e.get('seit')) is not None}
            if not an:
                return []
            from basis import geraete_tabelle as GT
            from basis.treiber_geraet import regeln_text
            t, neu, alt_, lu_sw = self.uhr(), {}, set(), set()
            for x in (self._geraete() or {}).get('geraete') or []:
                sw = x.get('stellweg')
                if sw not in an or not x.get('app') or x.get('steller') != 'ha_profil':
                    continue
                try:
                    G, k = self._basis_holen()[0].geraet(x['id']), GT.kanal_lesen(self.steller_home, sw)[0]
                    r_, (d_, p_, gem_) = regeln_text(G), self._dauer_programm(G)
                except Exception:   # noqa: BLE001 -- gerade nicht lesbar: es bleibt, wie es ist
                    continue
                if not isinstance((G or {}).get('ziel'), dict) or ((k or {}).get('einmal') or {}).get('phase') != 'wartet':   # im Lauf aendert sich keine Frist
                    continue
                da_ = an[sw].get('dauer_min')
                da_ = float(da_) if isinstance(da_, (int, float)) and not isinstance(da_, bool) and 0 < da_ <= 1440 else None
                dn_ = d_ is not None and (da_ is None or (abs(d_ - da_) >= 1 if gem_ or p_ != an[sw].get('dauer_fuer') else d_ - da_ >= 1))   # LAUF_DAUER_V1: am Geraet umgewaehlt, oder jetzt gemessen; ohne Messung nur laenger, sonst schwankte sie mit dem Alter des Plans
                if an[sw].get('fertig_bis') is not None:   # feste Zeit: die Frist bleibt, nur die Dauer folgt
                    if dn_:
                        neu[sw] = dict(an[sw], **dauer_dazu((d_, p_, gem_)))
                    continue
                lu_ = self._frist_luecke(G, t, an[sw], k['einmal'], d_)
                if lu_:
                    neu[sw] = dict(an[sw], **lu_, **(dauer_dazu((d_, p_, gem_)) if dn_ else {}))
                    lu_sw.add(sw)
                    continue
                if r_ == an[sw].get('regeln') and not dn_:
                    continue
                if 'regeln' not in an[sw]:   # Anmeldung aus einer aelteren Fassung: nur merken, womit sie rechnet
                    alt_.add(sw)
                    neu[sw] = dict(an[sw], regeln=r_)
                    continue
                da_ = d_ if dn_ else da_
                neu[sw] = dict({f: v for f, v in an[sw].items() if f not in ('frist', 'frist_statt')}, regeln=r_, **dict(dauer_dazu((d_, p_, gem_)) if dn_ else {}, **self._frist_weiter(G, t, _iso_zeit(an[sw]['seit']), da_)))
            if not neu:
                return []
            fd = None if gesperrt else self._schutz_sperre()
            if fd is None and not gesperrt:
                return []
            try:
                al = anmeldung_lesen(self.ort)
                neu = {sw: n for sw, n in neu.items() if al.get(sw) == an[sw]}   # inzwischen neu angemeldet oder abgemeldet: nicht anfassen
                if neu:
                    schutz_atomar(os.path.join(self.ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': dict(al, **neu)})
                neu = {sw: n for sw, n in neu.items() if sw not in alt_}
                for sw in neu:
                    self._schutz_log('anmeldung %s: %s (%s)' % (sw, 'spaetester Start ungesehen vergangen -- naechste Frist' if sw in lu_sw else 'Fristen je Tageszeit oder Laufdauer geaendert -- neu gerechnet',
                                                                neu[sw].get('frist') or 'die Regel gilt'))
                if neu and PLAN_ANMELDUNG:
                    self._plan_anstossen('anmeldung %s: neue Fristen oder Laufdauer' % ','.join(sorted(neu)))
                return sorted(neu)
            finally:
                if fd is not None:
                    os.close(fd)
        except Exception as x:   # noqa: BLE001
            self.fehl('Anmeldung: neue Fristen gescheitert: %s' % str(x)[:160])
            return []

    def _erkannt_merken(self, stellwege, t):   # ERKANNT_BLEIBT_V1: "Nicht starten" gilt auch, wenn die App gleich danach neu startet. Wirft nie.
        for sw in stellwege:
            self.erkannt_sperre[sw] = t
        try:
            schutz_atomar(os.path.join(self.ort, ERKANNT_SPERRE_DATEI), {'fassung': 'ERKANNT_SPERRE_V1', 'stellwege': {k: v for k, v in self.erkannt_sperre.items() if -60 <= t - v <= ERKANNT_MAX_S + 60}})
        except Exception as x:   # noqa: BLE001 -- im Speicher gilt sie
            self.fehl('Anmeldung: Abmeldung nicht gemerkt: %s' % str(x)[:160])

    def anmeldung_schreiben(self, body):   # ANMELDUNG_V1 (BAU2B_V1 par. 3)
        """POST /api/v1/anmeldung {stellweg, an, fertig_bis?, von?} -> (code, Antwort)."""
        name, an = body.get('stellweg'), body.get('an')
        if not isinstance(name, str) or not name or not isinstance(an, bool):
            return 400, {'ok': False, 'fehler': 'stellweg (Text) und an (true/false) fehlen'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        T = self._geraete()
        e = next((x for x in (T or {}).get('geraete') or [] if x.get('stellweg') == name and x.get('app') and x.get('steller') == 'ha_profil'), None)
        if e is None:
            return 400, {'ok': False, 'fehler': 'unbekannt: %s ist kein Ger\u00e4t mit Steller ha_profil' % name[:40]}
        fb = body.get('fertig_bis')
        t = self.uhr()
        if an:
            try:
                G = self._basis_holen()[0].geraet(e['id'])
            except Exception as x:   # noqa: BLE001
                return 400, {'ok': False, 'fehler': 'Ger\u00e4t %s nicht lesbar (%s)' % (e.get('id'), str(x)[:80])}
            z_ = G.get('ziel') if isinstance(G.get('ziel'), dict) else {}
            if z_.get('modus') != 'start_planen' and not (ERKANNT and z_.get('modus') == 'fernstart'):   # ERKANNT_V1: auch fernstart (HAUSHALT_START_V1)
                return 409, {'ok': False, 'grund': '%s plant keinen Start (ziel.modus %s) -- Anmelden nur bei \u201eStart planen\u201c' % (name, z_.get('modus'))}
            if fb is not None:
                tf = _iso_zeit(fb)
                if tf is None or not t < tf <= t + ANMELDUNG_MAX_H * 3600:
                    return 400, {'ok': False, 'fehler': 'fertig_bis: Zeit mit Zone (ISO), in der Zukunft, h\u00f6chstens %d h voraus' % ANMELDUNG_MAX_H}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            p = os.path.join(self.ort, ANMELDUNG_DATEI)
            alt = anmeldung_lesen(self.ort)
            if not an:
                self._erkannt_merken([name], t)   # ZP_ERKANNT_V1: nach einer Abmeldung zaehlt nur ein neueres 'erkannt'
                if name not in alt:
                    return 200, {'ok': True, 'stellweg': name, 'anmeldung': None, 'hinweis': 'keine Anmeldung f\u00fcr %s' % name}
                alt.pop(name, None)
            else:
                alt[name] = dict({'seit': jetzt_iso(t), 'fertig_bis': fb, 'von': von}, **(self._anmeldung_dazu(G, t) if fb is None else dauer_dazu(self._dauer_programm(G))))
                self.anmeldung_ende.pop(name, None)   # ANMELDUNG_ABLAUF_V1: eine neue Anmeldung -- der alte Grund gilt nicht mehr
            if os.path.islink(p) or os.path.isdir(p):
                shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
            schutz_atomar(p, {'fassung': ANMELDUNG_FASSUNG, 'stellwege': alt})
            self._schutz_log('anmeldung %s %s (von %s)' % (name, 'an' if an else 'ab', von))
            if PLAN_ANMELDUNG:   # PLAN_ANMELDUNG_V1 (V18): eine wirksame Anmeldung/Abmeldung stoesst den Plan an (unter motor.lock)
                self._plan_anstossen('anmeldung %s %s' % (name, 'an' if an else 'ab'))
            return 200, {'ok': True, 'stellweg': name, 'anmeldung': alt.get(name)}
        finally:
            os.close(fd)

    def anmeldung_aufraeumen(self):   # ANMELDUNG_V1: je Runde -- ein Eintrag geht, sobald der Kanal seines Geraets den Lauf als fertig meldet. Wirft nie.
        try:
            an = anmeldung_lesen(self.ort)
            if not an:
                return []
            from basis import geraete_tabelle as GT
            fertig, ab_ = [], {}
            for sw, e in an.items():
                try:
                    k, _g = GT.kanal_lesen(self.steller_home, sw)
                except Exception:   # noqa: BLE001
                    k = None
                if anmeldung_fertig(e, k):
                    fertig.append(sw)
                elif ANMELDUNG_ABLAUF:   # ANMELDUNG_ABLAUF_V1 (S4): auch ohne "fertig" nie laenger als fertig_bis + 6 h
                    g_ab = anmeldung_abgelaufen(e, self.uhr())
                    if g_ab:
                        fertig.append(sw)
                        ab_[sw] = g_ab
            if not fertig:
                return []
            fd = self._schutz_sperre()
            if fd is None:
                return []
            try:
                an = anmeldung_lesen(self.ort)
                weg = [sw for sw in fertig if sw in an]
                for sw in weg:
                    an.pop(sw)
                if weg:
                    schutz_atomar(os.path.join(self.ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': an})
                    for sw in weg:
                        self._erkannt_merken([sw], self.uhr())   # ZP_ERKANNT_V1: ein altes 'erkannt' im Kanal meldet den fertigen Lauf nie wieder an
                        if sw in ab_:   # ANMELDUNG_ABLAUF_V1
                            self.anmeldung_ende[sw] = {'um': jetzt_iso(self.uhr()), 'grund': ab_[sw], 't': self.uhr()}
                            self._schutz_log('anmeldung %s abgelaufen -- geloescht (%s)' % (sw, ab_[sw]))
                        else:
                            self._schutz_log('anmeldung %s fertig -- geloescht (Kanal einmal.phase fertig)' % sw)
                return weg
            finally:
                os.close(fd)
        except Exception as x:   # noqa: BLE001
            self.fehl('Anmeldung: Aufraeumen gescheitert: %s' % str(x)[:160])
            return []

    def anmeldung_erkannt(self):   # ERKANNT_V1 (HAUSHALT_START_V1): je Runde -- meldet der Kanal eines Geraets (start_planen/fernstart) einmal.phase
        """'erkannt' (der Treiber sah den Start am Stecker bzw. ein startbereites Geraet mit Start-Knopf) und gibt es keine Anmeldung, legt der Motor
        sie an: {seit jetzt, fertig_bis null (ziel.fertig_bis gilt), von 'erkannt'} und stoesst den Plan an. Nur ein frischer Kanal (ERKANNT_KANAL_S) mit
        einem frischen 'erkannt' (ERKANNT_MAX_S). -> [stellwege neu angemeldet]. Wirft nie."""
        if not ERKANNT:
            return []
        try:
            T = self._geraete()
            G = [e for e in (T or {}).get('geraete') or [] if e.get('app') and e.get('steller') == 'ha_profil' and e.get('stellweg')]
            if not G:
                return []
            an = anmeldung_lesen(self.ort)
            from basis import geraete_tabelle as GT
            t = self.uhr()
            neu, fw_, er_ = [], {}, {}
            for e in G:
                sw = e['stellweg']
                if sw in an:
                    continue
                try:
                    k, _g = GT.kanal_lesen(self.steller_home, sw)
                except Exception:   # noqa: BLE001
                    k = None
                ei = (k or {}).get('einmal') if isinstance((k or {}).get('einmal'), dict) else {}
                ts, te_ = _iso_zeit((k or {}).get('stand')), _iso_zeit(ei.get('erkannt'))
                if ei.get('phase') != 'erkannt' or ts is None or te_ is None or t - ts > ERKANNT_KANAL_S or not (t - ERKANNT_MAX_S <= te_ <= t + 60):
                    continue
                if te_ <= self.erkannt_sperre.get(sw, float('-inf')):   # ZP_ERKANNT_V1: jedes 'erkannt' hoechstens einmal, nie aelter als Abmeldung/Ende
                    continue
                try:
                    g_ = self._basis_holen()[0].geraet(e['id'])
                except Exception:   # noqa: BLE001
                    continue
                if ((g_.get('ziel') or {}) if isinstance(g_, dict) else {}).get('modus') not in ('start_planen', 'fernstart'):
                    continue
                fw_[sw], er_[sw] = self._anmeldung_dazu(g_, t), te_
                neu.append(sw)
            if not neu:
                return []
            fd = self._schutz_sperre()
            if fd is None:
                return []
            try:
                an = anmeldung_lesen(self.ort)
                neu = [sw for sw in neu if sw not in an and er_[sw] > self.erkannt_sperre.get(sw, float('-inf'))]   # noch einmal unter der Sperre: ein Abmelden dazwischen gewinnt
                for sw in neu:
                    an[sw] = dict({'seit': jetzt_iso(t), 'fertig_bis': None, 'von': 'erkannt'}, **fw_[sw])
                    self.erkannt_sperre[sw] = t
                    self.anmeldung_ende.pop(sw, None)
                if neu:
                    schutz_atomar(os.path.join(self.ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': an})
                    for sw in neu:
                        self._schutz_log('anmeldung %s an (von erkannt: Kanal einmal.phase erkannt)' % sw)
                    if PLAN_ANMELDUNG:
                        self._plan_anstossen('anmeldung %s an (erkannt)' % ','.join(neu))
                    self._nachsehen(neu)   # GLEICH_V1: der Treiber nimmt die Anmeldung gleich auf
                return neu
            finally:
                os.close(fd)
        except Exception as x:   # noqa: BLE001
            self.fehl('Anmeldung: Erkennen gescheitert: %s' % str(x)[:160])
            return []

    def _nachsehen(self, stellwege):   # GLEICH_V1: den Auftrag fuer start.py ablegen (nur Geraete mit Fernstart). Wirft nie.
        if not GLEICH:
            return
        try:
            A_ = self._basis_holen()[0]
            t = self.uhr()
            self.nachsehen_l = dict({sw: x for sw, x in self.nachsehen_l.items() if 0 <= t - x <= NACHSEHEN_MIT_S}, **{sw: t for sw in stellwege})   # der vorige Auftrag ist vielleicht noch nicht abgeholt
            L = sorted(e['stellweg'] for e in (self._geraete() or {}).get('geraete') or [] if e.get('stellweg') in self.nachsehen_l and self.horcht(A_, e.get('id')))
            if L:
                schutz_atomar(os.path.join(self.ort, NACHSEHEN_DATEI), {'fassung': NACHSEHEN_FASSUNG, 'um': jetzt_iso(t), 'stellwege': L})
                self.wach_bis = t + NACHSEHEN_WACH_S
        except Exception as x:   # noqa: BLE001
            self.fehl('Nachsehen: Auftrag nicht abgelegt: %s' % str(x)[:160])

    def nachsehen_schreiben(self, body):   # GLEICH_V1: POST {stellweg} -> der Treiber sieht gleich nach. Aendert keine Anmeldung und keinen Schalter.
        sw = body.get('stellweg')
        try:
            A_ = self._basis_holen()[0]
            e = next((x for x in (self._geraete() or {}).get('geraete') or [] if isinstance(sw, str) and x.get('stellweg') == sw), None)
            da = e is not None and e.get('app') and e.get('steller') == 'ha_profil' and bool(self.horcht(A_, e.get('id')))
        except Exception as x:   # noqa: BLE001
            return 503, {'ok': False, 'fehler': 'Standort nicht lesbar: %s' % str(x)[:120]}
        if not da:
            return 400, {'ok': False, 'fehler': 'kein Ger\u00e4t mit Fernstart: %s' % str(sw)[:40]}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            t = self.uhr()
            if 0 <= t - self.nachsehen_um.get(sw, float('-inf')) < NACHSEHEN_ABSTAND_S:
                return 200, {'ok': True, 'hinweis': 'schon unterwegs'}
            self.nachsehen_um[sw] = t
            self._nachsehen([sw])
        finally:
            os.close(fd)
        return 200, {'ok': True}

    def horcht(self, A_, gid):   # GLEICH_V1: die Sensoren, deren Wechsel eine Uebernahme ausloesen kann (Status, Programm, Tuer, Fernstart); [] ohne Fernstart. Wirft nie.
        try:
            G = A_.geraet(gid) if A_ is not None and isinstance(gid, str) else None
            s_ = (G or {}).get('schalten') or {}
            if (G.get('ziel') or {}).get('modus') != 'fernstart' or not isinstance(s_.get('status'), dict):
                return []
            L = [s_['status'], s_.get('programm')] + list(s_['status'].get('nur_wenn') or [])
            return sorted({x['entity'] for x in L if isinstance(x, dict) and isinstance(x.get('entity'), str)})
        except Exception:   # noqa: BLE001
            return []

    def _warten(self, warte):   # GLEICH_V1: die Pause bis zur naechsten Runde; nach einem Auftrag schaut er jede Sekunde nach 'erkannt'
        if not GLEICH:
            self.stop.wait(warte)
            return
        ende = time.monotonic() + warte
        while not self.stop.is_set() and time.monotonic() < ende:
            self.stop.wait(max(0.0, min(ende - time.monotonic(), 1.0)))
            if ANMELDUNG and not self.stop.is_set() and self.uhr() < self.wach_bis:
                self.anmeldung_erkannt()

    def geraet_modus_normal(self, A_, gid):   # KLARTEXT_ZUSTAND_V1 (Hauptsitzung 15.12.): ziel.modus und schalten.normal des Geraets (Integrations-Schutz). Wirft nie.
        try:
            G = A_.geraet(gid) if A_ is not None and isinstance(gid, str) else None
        except Exception:   # noqa: BLE001
            G = None
        z_ = G.get('ziel') if isinstance(G, dict) and isinstance(G.get('ziel'), dict) else {}
        s_ = G.get('schalten') if isinstance(G, dict) and isinstance(G.get('schalten'), dict) else {}
        return {'modus': z_.get('modus') if isinstance(z_.get('modus'), str) else None, 'normal': s_.get('normal') if isinstance(s_.get('normal'), str) else None}

    def geraet_probe_klartext(self, kp):   # PROBE_KLARTEXT_V1: probe_klartext(kanal.probe) aus basis/geraet_satz.py, sonst None. Wirft nie.
        try:
            f_ = getattr(self._satz_modul(), 'probe_klartext', None)
            r = f_(kp) if f_ is not None else None
            return str(r)[:300] if r is not None else None
        except Exception:   # noqa: BLE001
            return None

    def _plan_grund(self, k):   # ABSICHT_KLAR_V1 (P1-B35)
        """warum der Plan das will, was der Treiber gerade stellt: der Grund der Absicht im Kanal, uebersetzt wie im Verlauf (basis/stelljournal.py: lieber keiner als
        Rechensprache). Beim Akku der Teil zum Laden oder Entladen, je nach Griff; arbeitet er frei, keiner. Wirft nie."""
        try:
            g, s_ = str(k.get('grund')), k.get('absicht_soll')
            pg = s_.get('grund') if isinstance(s_, dict) else None
            if isinstance(pg, dict):
                w_ = g[18:].split(' -- ')[0].split(', ') if g.startswith('Absicht ab ') else []
                pg = pg.get('entladen') if 'halten' in w_ or 'entladen_grenze' in w_ else pg.get('laden') if {'netzladen', 'nicht_laden', 'laden_grenze'} & set(w_) else None
            if not isinstance(pg, str):
                return None
            from basis import stelljournal
            return stelljournal.grund_text(pg)
        except Exception:   # noqa: BLE001
            return None

    def geraet_klartext(self, A_, gid, grund, plan=None, k=None):   # KLARTEXT_ZUSTAND_V1: grund_klartext(grund, geraet) aus basis/geraet_satz.py, sonst None. Wirft nie.
        try:
            if grund is None or A_ is None or not isinstance(gid, str):
                return None
            f_ = getattr(self._satz_modul(), 'grund_klartext', None)
            if f_ is None:
                return None
            s_ = k.get('absicht_soll') if isinstance(k, dict) else None
            fertig = s_.get('satz') if isinstance(s_, dict) else None   # GEMEINSAM_TEXT_V1: der Satz der gemeinsamen Rechnung
            r = f_(grund, A_.geraet(gid), plan, fertig) if fertig else f_(grund, A_.geraet(gid), plan) if plan else f_(grund, A_.geraet(gid))
            return str(r)[:300] if r is not None else None
        except Exception:   # noqa: BLE001
            return None

    def schutz(self):
        """das Feld schutz des Zustands (Schnittstelle Abschnitt 2). Liest nur."""
        mit, ohne, fehler = self.schutz_stellwege()
        gs = [n_ for n_ in self.geraete_stellwege() if n_ not in mit] if not fehler else []   # GERAETE_ZUSTAND_V1: dazu die Geraete
        gopt = set(self.nur_mit_ja()) if not fehler else set()   # GERAETE_SCHARF_V1: an nur mit Eintrag true
        na = not_aus_lesen(self.ort)
        sws = scharf_lesen(self.ort)
        d = {'not_aus': na, 'schluessel': schluessel_lesen(self.ort) is not None, 'stellwege': {},
             'nicht_im_not_aus': self._nicht_im_not_aus(ohne, fehler)}
        d['nur_zeigen'] = (na or {}).get('art') == NUR_ZEIGEN   # NUR_ZEIGEN_V1: das Feld sagt der Integration auch, dass der Motor den Bereich kennt
        d['bleibt'] = self._regelt_selbst() if d['nur_zeigen'] else []
        d['schaltet'] = self._schaltet(sws, d['nur_zeigen'])
        d['wp_angehalten'] = wp_lesen(self.ort)   # WP_ANHALTEN_V1
        d['wp_haelt'] = self._wp_haelt(sws)   # WP_STEHT_V1
        d['haelt_an'] = self._haelt_bleibt(self._haelt_an(sws), na, sws)
        d['stellt'] = self._stellt(sws, na, d['wp_angehalten'])   # STELLT_ECHT_V1
        r = self.st_ergebnis or {}   # SELBSTTEST_GERAETE_V1
        d['selbsttest'] = {'um': r.get('um'), 'stellwege': {n_: {'status': e_.get('status'), 'merkmale': {k_: (', '.join(str(x_) for x_ in v_) if k_.startswith('evcc.') and isinstance(v_, list) else ('%d Felder' % len(v_) if isinstance(v_, list) else v_)) for k_, v_ in e_['merkmale'].items()} if isinstance(e_.get('merkmale'), dict) else e_.get('merkmale'), 'grund': e_.get('grund')}   # GEN24_FELDER_V1: Namensliste gezaehlt
                                                             for n_, e_ in (r.get('stellwege') or {}).items()}}
        if fehler:
            d['fehler'] = fehler
        N_ = self._sperren() or {}
        for n in mit + gs:   # GERAETE_ZUSTAND_V1: + die Geraete-Stellwege ([] ohne Geraete)
            e = (sws or {}).get(n)
            if sws is None:
                e = {'scharf': False, 'seit': None, 'von': None, 'grund': 'scharf-Datei unlesbar'}
            an = e is None or e.get('scharf') is True
            if n in gopt and e is None:   # GERAETE_SCHARF_V1: ein Geraet ohne Eintrag ist aus
                an, e = False, {'scharf': False, 'seit': None, 'von': None, 'grund': 'noch nie nach Plan geschaltet (Ger\u00e4t: an nur nach Test und von Hand)'}
            if e is None and self._nur_test_fehlt(N_.get(n), n):   # GEPRUEFT_AN_V1: seit dem Uebernehmen noch nie eingeschaltet
                an, e = False, {'scharf': False, 'seit': None, 'von': None, 'grund': 'noch nicht eingeschaltet (erst nach dem Schalt-Test)'}
            try:
                ok_, ag = self.an_pruefen(n, e)
            except Exception as x_:
                ok_, ag = False, 'nicht pruefbar: %s' % str(x_)[:100]
            if TEST_ANZEIGE and an and not ok_ and 'kein bestandener Test' in str(ag):   # TEST_ANZEIGE_V1 (MOTOR_V30): er stellt schon -- kein "erst den Test"
                ag = ('%s l\u00e4uft nach Plan, ein g\u00fcltiger Stellweg-Test fehlt (die App f\u00e4hrt ihn selbst, wo sie es kann). Nach \u201enach Plan '
                      'aus\u201c ginge er erst nach einem bestandenen Test wieder an.' % ANZEIGE.get(n, n))
            st = None
            try:
                sw_, _g = self.basis[1].stellweg_holen(n, None, self.basis[0])
                st = sw_.get('steller') if sw_ else None
            except Exception:
                pass
            mk = os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK'))   # Nachbesserung: ohne Treiber-Marker liest der Manager den alten Weg; MARKER_V1: Steller-Heim
            fg = n in FREIGABE and (FREIGABE[n] == '' or os.path.exists(os.path.join(self.steller_home, FREIGABE[n])))   # MARKER_V1: Steller-Heim
            if n in gopt or (RAHMEN_STELLT and self._evcc_rahmen(n)):   # GERAETE_ZUSTAND_V1: ein Geraet hat keine eigene Freigabe -- es stellt hier, wenn sein Treiber-Marker liegt; RAHMEN_STELLT_V1: der Rahmen (Steller eigen) auch
                fg = True
            d['stellwege'][n] = {'scharf': an, 'seit': None if an else e.get('seit'), 'von': None if an else e.get('von'),
                                 'grund': None if an else e.get('grund'), 'kanal': kanal_kurz(self.steller_home, n),   # MARKER_V1: Steller-Heim
                                 'test': test_bestanden(self.home, n, st, self.uhr()), 'an_moeglich': ok_, 'an_grund': ag,
                                 'marker': mk, 'freigabe': fg, 'sperre_wirkt': mk, 'stellt_hier': bool(mk and fg),   # MARKER_V1: stellt_hier
                                 'steller': st}   # NACH_PLAN_ECHT_V1: niemand = hier stellt nie jemand; null = Standort unlesbar
            if an and self._evcc_rahmen(n):   # RAHMEN_WARTET_V1: eingeschaltet spaetestens seit der letzten Aenderung der scharf-Datei (der Rahmen steht nicht mit eigenem Zeitpunkt darin)
                try:
                    d['stellwege'][n]['an_seit'] = jetzt_iso(os.path.getmtime(os.path.join(self.ort, SCHARF_DATEI)))
                except OSError:
                    d['stellwege'][n]['an_seit'] = None
        return d

    def _schutz_sperre(self):
        """~/motor/motor.lock (flock, hoechstens 10 s) -> fd oder None"""
        os.makedirs(self.ort, exist_ok=True)
        fd = os.open(os.path.join(self.ort, SCHUTZ_LOCK), os.O_RDWR | os.O_CREAT, 0o600)
        ende = time.monotonic() + 10
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            except OSError:
                if time.monotonic() >= ende:
                    os.close(fd)
                    return None
                time.sleep(0.05)

    def _schutz_log(self, text):
        os.makedirs(self.lauf, exist_ok=True)
        with open(self._pfad('ereignisse.log'), 'a', encoding='utf-8') as f:
            f.write('%s SCHUTZ: %s\n' % (jetzt_iso(self.uhr()), ''.join(c for c in text if c.isprintable())))

    def absturz_weiter(self, absturz):   # ABSTURZ_WEITER_V1
        """bei jedem Start: True, wenn es nach einem Absturz ohne Sperre weitergeht -- der ganze Rechner ist seither neu gestartet (Stromausfall), oder es ist der erste binnen
        ABSTURZ_FRIST_S. Eine App, die immer wieder abstuerzt, sperrt beim zweiten Mal (absturz_sperren). Ohne lesbaren Merker zaehlt der Absturz als erster; laesst sich der
        Merker nicht schreiben, wird gesperrt (sonst zaehlte niemand mit). Wirft nie."""
        try:
            try:
                with open(BOOT_ID, encoding='ascii') as f:
                    boot = f.read(80).strip() or None
            except (OSError, ValueError):
                boot = None
            try:
                with open(self._pfad(ABSTURZ_DATEI), encoding='utf-8') as f:
                    a = json.load(f)
            except (OSError, ValueError):
                a = None
            a, j = a if isinstance(a, dict) else {}, self.uhr()
            strom = absturz and boot is not None and isinstance(a.get('boot'), str) and a['boot'] != boot
            um = [t for t in (a.get('um') if isinstance(a.get('um'), list) else []) if type(t) in (int, float) and 0 <= j - t < ABSTURZ_MERKEN_S]
            if absturz and not strom:
                um.append(int(j))
            os.makedirs(self.lauf, exist_ok=True)
            schutz_atomar(self._pfad(ABSTURZ_DATEI), {'boot': boot, 'um': um[-50:]})
            weiter = ABSTURZ_WEITER and (strom or sum(j - t < ABSTURZ_FRIST_S for t in um) < 2)
            if absturz and weiter:
                self._schutz_log('nach Absturz weiter nach Plan (%s)' % ('der Rechner ist neu gestartet' if strom else 'der erste in %d min' % (ABSTURZ_FRIST_S // 60)))
            return weiter
        except Exception as e:
            self.fehl('Schutz: Merker der Abstuerze gescheitert: %s' % str(e)[:200])
            return False

    def absturz_sperren(self):
        """nach einem Absturz: jeder scharfe Stellweg mit Test wird aus (grund 'Motor nach Absturz neu gestartet (HH:MM)', von 'Motor'). Wirft nie."""
        try:
            mit, _o, fehler = self.schutz_stellwege()
            namen = list(SCHUTZ_ERSATZ) if fehler else mit
            gopt = [] if fehler else self.nur_mit_ja()   # GERAETE_SCHARF_V1: Geraete nur mit Eintrag true
            namen = namen + [n_ for n_ in gopt if n_ not in namen]
            fd = self._schutz_sperre()
            if fd is None:
                self.fehl('Schutz: motor.lock belegt -- Absturz-Regel nicht angewandt')
                return
            try:
                sws = scharf_lesen(self.ort)
                if sws is None:
                    self._schutz_log('scharf-Datei unlesbar -- alle Stellwege bleiben aus (nach Absturz)')
                    return
                um = jetzt_iso(self.uhr())
                grund, nz = '%s neu gestartet (%s)' % (ABSTURZ_GRUND, um[11:16]), (not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN
                neu = [n for n in namen if (sws.get(n) or {}).get('scharf', n not in gopt) is True]   # GERAETE_SCHARF_V1: ohne Eintrag ist ein Geraet aus
                if not neu:
                    return
                for n in neu:
                    sws[n] = {'scharf': False, 'seit': um, 'von': 'Motor', 'grund': grund}
                    if not nz and not os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):   # ABSTURZ_STELLEN_V1: stellte auch vorher nichts; in "Nur zeigen" raeumen manche ihren Marker, da weiss man es nicht
                        sws[n]['ohne_freigabe'] = True
                schutz_atomar(os.path.join(self.ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': sws})
                for n in neu:
                    self._schutz_log('scharf %s aus (von Motor; %s)' % (n, grund))
                self.absturz_text = '%s -- %s im Normalzustand, bis ein Admin sie wieder nach Plan schaltet' % (
                    grund, ', '.join(ANZEIGE.get(n, n) for n in neu))
            finally:
                os.close(fd)
        except Exception as e:
            self.fehl('Schutz: Absturz-Regel gescheitert: %s' % str(e)[:200])

    def schreibweg(self, pfad, body):
        """ein POST mit gutem Schluessel -> (code, Antwort). Schreibt unter motor.lock."""
        if UEBERNAHME_APP and pfad == UEBERNEHMEN_PFAD:   # UEBERNAHME_APP_V1 (V20)
            return self.uebernehmen_schreiben(body)
        if UEBERNAHME_APP and pfad != '/api/v1/not_aus' and getattr(self, 'neustart_noetig', False):   # UEBERNAHME_APP_V1 (ZP 20a): bis zum Neustart nur Uebernehmen
            return 409, {'ok': False, 'grund': 'Standort neu \u00fcbernommen oder verworfen -- erst die App neu starten'}
        if UEBERNAHME_APP and pfad != '/api/v1/not_aus' and self._am_pruefstandort():   # UEBERNAHME_APP_V1: am Pruefstandort oeffnet der Schluessel nur das Uebernehmen (Not-Aus geht immer)
            return 409, {'ok': False, 'grund': 'Pr\u00fcfstandort: hier stellt und \u00e4ndert die App nichts -- erst den Entwurf der Einrichtung \u00fcbernehmen'}
        if ZUGANG_APP and pfad == ZUGANG_PFAD:   # ZUGANG_APP_V1 (nach den beiden Riegeln: nicht am Pruefstandort, nicht vor dem Neustart)
            return self.zugang_schreiben(body)
        if PROBE and pfad == PROBE_PFAD:   # PROBE_V1 (V15)
            return self.probe_schreiben(body)
        if STANDORT_APP and pfad == STANDORT_PFAD:   # STANDORT_APP_V1 (V16)
            return self.standort_schreiben(body)
        if STELLWEG_TEST_APP and pfad == STELLWEG_TEST_PFAD:   # STELLWEG_TEST_APP_V1 (V16)
            return self.stellweg_test_starten(body)
        if ANMELDUNG and pfad == ANMELDUNG_PFAD:   # ANMELDUNG_V1 (V16)
            return self.anmeldung_schreiben(body)
        if GLEICH and pfad == NACHSEHEN_PFAD:   # GLEICH_V1
            return self.nachsehen_schreiben(body)
        if LERNEN_POST and pfad == LERNEN_PFAD:   # LERNKARTE_V1
            return self.lernen_schreiben(body)
        von = _von_text(body.get('von'))
        if von is None or len(body.get('von')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von fehlt oder ist l\u00e4nger als %d Zeichen' % VON_MAX}
        bereich = body.get('bereich', 'akku')   # WP_ANHALTEN_V1: ohne Feld akku wie MOTOR_V7
        if bereich not in BEREICHE or (bereich != 'akku' and pfad == '/api/v1/scharf'):
            return 400, {'ok': False, 'fehler': 'bereich unbekannt (akku, wp oder nur_zeigen; scharf nur akku)'}
        if bereich == 'wp':
            return self._wp_schreiben(pfad, von, body.get('rolle'))
        if pfad == '/api/v1/scharf':
            name, wert = body.get('stellweg'), body.get('scharf')
            if not isinstance(name, str) or not isinstance(wert, bool):
                return 400, {'ok': False, 'fehler': 'stellweg (Text) und scharf (true/false) fehlen'}
            mit, _o, fehler = self.schutz_stellwege()
            if fehler:
                return 400, {'ok': False, 'fehler': 'Katalog nicht lesbar: %s' % fehler}
            gopt = self.nur_mit_ja()   # GERAETE_ZUSTAND_V1: die Stellwege der Geraete mit Steller ha_profil ([] ohne Geraete)
            waise = SCHARF_WAISE and wert is False and name not in mit and name not in gopt and name in (scharf_lesen(self.ort) or {})   # SCHARF_WAISE_V1
            if name not in mit and name not in gopt and not waise:
                return 400, {'ok': False, 'fehler': 'unbekannt: %s ist kein Stellweg mit Test' % name[:40]}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            um = jetzt_iso(self.uhr())
            if pfad == '/api/v1/not_aus':
                na = not_aus_lesen(self.ort)
                nz = bereich == NUR_ZEIGEN   # NUR_ZEIGEN_V1: aus 'angehalten' wird 'nur zeigen'; umgekehrt bleibt es beim groesseren
                if na is not None and na['seit'] is not None and (not nz or na.get('art') == NUR_ZEIGEN):
                    return 200, {'ok': True, 'not_aus': na}
                schutz_atomar(os.path.join(self.ort, NOT_AUS_DATEI), dict({'fassung': NOT_AUS_FASSUNG, 'seit': um, 'von': von}, **({'art': NUR_ZEIGEN} if nz else {})))
                self._schutz_log('%s an (von %s)%s' % (NUR_ZEIGEN if nz else 'not_aus', von, '; die alte Datei war unlesbar' if na is not None and na['seit'] is None else ''))
                if nz:   # der Plan soll gleich zeigen, was er taete (sonst erst mit dem naechsten Viertel)
                    self._plan_anstossen(NUR_ZEIGEN)
                return 200, {'ok': True, 'not_aus': not_aus_lesen(self.ort)}
            if pfad == '/api/v1/not_aus_aufheben':
                p, nz = os.path.join(self.ort, NOT_AUS_DATEI), (not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN
                if nz:   # ABSTURZ_STELLEN_V1
                    self._nach_absturz_an(von)
                if os.path.lexists(p):
                    os.remove(p)
                    self._schutz_log('%s aus (von %s)' % (NUR_ZEIGEN if nz else 'not_aus', von))
                    if nz:   # NUR_ZEIGEN_V1: jetzt stellt die App wieder -- nach einem frischen Plan
                        self._plan_anstossen('%s aus' % NUR_ZEIGEN)
                return 200, {'ok': True, 'not_aus': None}
            sws = scharf_lesen(self.ort)
            neu_datei = sws is None
            if neu_datei:   # kaputt = alle aus: neu schreiben, alle Stellwege mit Test aus (nie still an)
                sws = {n: {'scharf': False, 'seit': um, 'von': 'Motor', 'grund': 'scharf-Datei war unlesbar'} for n in mit}
            e = sws.get(name)
            ist_an = (e is None or e.get('scharf') is True) and not (wert is True and self._nur_test_fehlt((self._sperren() or {}).get(name), name))   # GEPRUEFT_AN_V1: gesperrt ist nicht an
            if pfad == '/api/v1/scharf' and name in gopt:   # GERAETE_SCHARF_V1: ein Geraet ist nur mit Eintrag true an
                ist_an = isinstance(e, dict) and e.get('scharf') is True
            if wert is False:
                if not ist_an and not neu_datei:
                    return 200, {'ok': True, 'stellweg': name, 'scharf': False}
                if ist_an:
                    sws[name] = {'scharf': False, 'seit': um, 'von': von, 'grund': 'von Hand aus'}
            else:
                if ist_an and not neu_datei:
                    return 200, {'ok': True, 'stellweg': name, 'scharf': True}
                t_ = self._tests().get(name) or {}   # RUECKSTELL_V1: nie der Treiber neben einem Test, der noch schreibt
                if not ist_an and (t_.get('phase') == 'laeuft' or t_.get('offen')):
                    return 409, {'ok': False, 'grund': 'Der letzte Test ist abgebrochen. Die App stellt das Ger\u00e4t gerade zur\u00fcck. Schalte die Automatik danach ein.'
                                 if t_.get('offen') else 'Der Schalt-Test l\u00e4uft noch. Schalte die Automatik ein, sobald er fertig ist.'}
                if not ist_an:
                    ok_, grund = self.an_pruefen(name, e)
                    if not ok_:
                        if neu_datei:
                            schutz_atomar(os.path.join(self.ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': sws})
                            self._schutz_log('scharf-Datei neu geschrieben, alle aus (war unlesbar; von %s)' % von)
                        return 409, {'ok': False, 'grund': grund}
                    try:   # GEPRUEFT_AN_V1
                        g_ = self._geprueft_frei(name)
                    except Exception as x:   # noqa: BLE001
                        g_ = 'der Standort liess sich nicht freigeben (%s)' % str(x)[:120]
                    if g_:
                        return 409, {'ok': False, 'grund': '%s: %s' % (ANZEIGE.get(name, name), g_)}
                    sws.pop(name, None)
                    if name in gopt:   # GERAETE_SCHARF_V1: an = Eintrag true (Akt des Betreibers)
                        sws[name] = {'scharf': True, 'seit': um, 'von': von, 'grund': 'von Hand an'}
                    if str((e or {}).get('grund') or '').startswith(self._st_mod().GRUND_ANFANG):   # SELBSTTEST_GERAETE_V1
                        self._staende_uebernehmen(name, von)
            schutz_atomar(os.path.join(self.ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': sws})
            if neu_datei:
                self._schutz_log('scharf-Datei neu geschrieben, alle aus (war unlesbar; von %s)' % von)
            self._schutz_log('scharf %s %s (von %s)' % (name, 'an' if wert else 'aus', von))
            if name in gopt:   # PLAN_ANSTOSS_V1: nur Geraete (ein Akku-Stellweg aendert den Plan nicht)
                self._plan_anstossen('scharf %s %s' % (name, 'an' if wert else 'aus'))
            return 200, {'ok': True, 'stellweg': name, 'scharf': wert}
        finally:
            os.close(fd)

    def probe_schreiben(self, body):   # PROBE_V1 (V15, Vertrag PROBE_V1 par. 2)
        """POST /api/v1/probe mit gutem Schluessel -> (code, Antwort). {stellweg, dauer_min, stufe?, delta?, trotz_sperre?, von?} legt den Auftrag an
        (ersetzt einen liegenden), {stellweg, ende: true} loescht ihn. 400: Form/Geraet/Werte; 409: nicht scharf, Not-Aus (ausser WP)."""
        name = body.get('stellweg')
        if not isinstance(name, str) or not name:
            return 400, {'ok': False, 'fehler': 'stellweg (Text) fehlt'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        ende = body.get('ende', False)
        if not isinstance(ende, bool):
            return 400, {'ok': False, 'fehler': 'ende ist true oder fehlt'}
        T = self._geraete()
        e = next((x for x in (T or {}).get('geraete') or [] if x.get('stellweg') == name and x.get('app') and x.get('steller') == 'ha_profil'), None)
        if e is None:
            return 400, {'ok': False, 'fehler': 'unbekannt: %s ist kein Ger\u00e4t mit Steller ha_profil' % name[:40]}
        if not ende:
            try:
                G = self._basis_holen()[0].geraet(e['id'])
            except Exception as x:   # noqa: BLE001
                return 400, {'ok': False, 'fehler': 'Ger\u00e4t %s nicht lesbar (%s)' % (e.get('id'), str(x)[:80])}
            art = probe_art(G)
            if art is None:
                return 400, {'ok': False, 'fehler': 'Ger\u00e4t %s kennt keine Probe (Art)' % e.get('id')}
            dauer, stufe, delta, trotz = body.get('dauer_min'), body.get('stufe'), body.get('delta'), body.get('trotz_sperre', False)
            nk = len((G.get('schalten') or {}).get('stufen') or []) if (G.get('schalten') or {}).get('art') == 'betriebsart' else 1 if (G.get('schalten') or {}).get('art') == 'leistung' else len((G.get('schalten') or {}).get('kontakte') or [])   # BETRIEBSART_V1, LEISTUNG_V1
            if not isinstance(dauer, int) or isinstance(dauer, bool) or not 1 <= dauer <= PROBE_DAUER_MAX_MIN:
                return 400, {'ok': False, 'fehler': 'dauer_min ganze Zahl 1..%d' % PROBE_DAUER_MAX_MIN}
            if stufe is not None and (art != 'schalter' or not isinstance(stufe, int) or isinstance(stufe, bool) or not 1 <= stufe <= nk):
                return 400, {'ok': False, 'fehler': 'stufe nur am Schalter, 1..%d' % nk}
            if delta is not None and (art != 'zahl' or not isinstance(delta, (int, float)) or isinstance(delta, bool) or not math.isfinite(float(delta))
                                      or not 1 <= abs(delta) <= PROBE_DELTA_MAX):
                return 400, {'ok': False, 'fehler': 'delta nur an der Zahl, |delta| 1..%d' % PROBE_DELTA_MAX}
            if not isinstance(trotz, bool):
                return 400, {'ok': False, 'fehler': 'trotz_sperre ist true oder false'}
            sws = scharf_lesen(self.ort)
            if not (isinstance(sws, dict) and isinstance(sws.get(name), dict) and sws[name].get('scharf') is True):
                return 409, {'ok': False, 'grund': '%s ist nicht scharf (scharf.json ohne Eintrag true) -- die Probe w\u00fcrde nichts stellen' % name}
            na = not_aus_lesen(self.ort)
            if na is not None and (art != 'wp' or na.get('art') == NUR_ZEIGEN):   # WP_NOT_AUS_V1: der Not-Aus trifft die WP nicht
                return 409, {'ok': False, 'grund': 'Not-Aus: %s' % na.get('grund')}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            p = os.path.join(self.ort, PROBE_DATEI)
            alt = probe_lesen(self.ort)
            if ende:
                if name not in alt:
                    return 200, {'ok': True, 'stellweg': name, 'probe': None, 'hinweis': 'keine Probe f\u00fcr %s' % name}
                alt.pop(name)
                if os.path.islink(p):
                    os.remove(p)
                schutz_atomar(p, {'fassung': PROBE_FASSUNG, 'stellwege': alt})
                self._schutz_log('probe %s ende (von %s)' % (name, von))
                return 200, {'ok': True, 'stellweg': name, 'probe': None}
            t = self.uhr()
            alt[name] = {'art': art, 'stufe': (nk if stufe is None else stufe) if art == 'schalter' else None,
                         'delta': (PROBE_DELTA_VORGABE if delta is None else delta) if art == 'zahl' else None, 'trotz_sperre': trotz,
                         'seit': jetzt_iso(t), 'bis': jetzt_iso(t + 60 * dauer), 'von': von}
            if os.path.islink(p) or os.path.isdir(p):   # ein Verweis oder Ordner ist kaputt: weg, dann eine echte Datei
                shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
            schutz_atomar(p, {'fassung': PROBE_FASSUNG, 'stellwege': alt})
            self._schutz_log('probe %s %d min%s (von %s)' % (name, dauer, ' trotz Sperre' if trotz else '', von))
            return 200, {'ok': True, 'stellweg': name, 'probe': alt[name]}
        finally:
            os.close(fd)

    def _wp_schreiben(self, pfad, von, rolle):   # WP_ANHALTEN_V1
        """bereich wp der zwei Not-Aus-Pfade -> (code, Antwort). anhalten: Rolle Pflicht; liegt die Datei schon lesbar, bleiben seit/von/rolle (wie der
        Not-Aus); eine kaputte wird neu geschrieben. wieder nach Plan: Datei weg (auch wenn keine da war). Unter motor.lock, atomar, eine SCHUTZ-Zeile."""
        if pfad == '/api/v1/not_aus' and rolle not in WP_ROLLEN:
            return 400, {'ok': False, 'fehler': 'rolle fehlt (Admin oder Nutzer)'}
        h_ = self._wp_haelt(scharf_lesen(self.ort)) if pfad == '/api/v1/not_aus' else None   # WP_STEHT_V1: nie 'angehalten' zeigen, wo sie weiterlaeuft
        if h_ is not None and h_['kann'] is False:
            return 409, {'ok': False, 'grund': h_['warum']}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            p = os.path.join(self.ort, WP_DATEI)
            if pfad == '/api/v1/not_aus':
                w = wp_lesen(self.ort)
                if w is not None and not w['kaputt']:
                    return 200, {'ok': True, 'bereich': 'wp', 'wp_angehalten': w}
                if os.path.isdir(p) and not os.path.islink(p):   # kaputt als Ordner: weg, dann neu (os.replace ersetzt keinen Ordner)
                    shutil.rmtree(p)
                elif os.path.islink(p):   # ein Symlink (auch ein toter) ist kaputt: weg, dann eine echte Datei
                    os.remove(p)
                schutz_atomar(p, {'fassung': WP_FASSUNG, 'seit': jetzt_iso(self.uhr()), 'von': von, 'rolle': rolle})
                self._schutz_log('not_aus wp an (von %s, %s)%s' % (von, rolle, '' if w is None else '; die alte Datei war unlesbar'))
                return 200, {'ok': True, 'bereich': 'wp', 'wp_angehalten': wp_lesen(self.ort)}
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
                self._schutz_log('not_aus wp aus (von %s)' % von)
            elif os.path.lexists(p):
                os.remove(p)
                self._schutz_log('not_aus wp aus (von %s)' % von)
            return 200, {'ok': True, 'bereich': 'wp', 'wp_angehalten': None}
        finally:
            os.close(fd)

    # -- Selbsttest gegen Schnittstellen-Brueche (SELBSTTEST_GERAETE_V1)
    def _st_mod(self):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))) if os.path.dirname(os.path.abspath(__file__)) not in sys.path else None
        import staende as ST
        return ST

    @staticmethod
    def _naechste_uhr(t):
        lt = time.localtime(t)
        for tag in (0, 1, 2):
            z = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday + tag, SELBST_UHR[0], SELBST_UHR[1], 0, 0, 0, -1))
            if z > t:
                return z
        return t + 86400

    def _selbsttest_takt(self, jetzt):
        if self.cfg.get('selbsttest_geraete') is False:
            return
        if self.st_naechster is None:
            self.st_naechster = self.gestartet + SELBST_START_S
        if jetzt < self.st_naechster or (self.st_faden is not None and self.st_faden.is_alive()):
            return
        self.st_naechster = self._naechste_uhr(jetzt)
        self.st_faden = threading.Thread(target=self._selbsttest_sicher, name='selbsttest', daemon=True)
        self.st_faden.start()

    def _selbsttest_sicher(self):
        try:
            self.selbsttest_geraete()
        except Exception as e:
            self.fehl('Selbsttest Geraete: %s' % str(e)[:200])

    def _st_ha_live(self):
        from basis import ha as h_, zugang as z_
        return self._st_mod().HaLeser(self.home, h_, z_)

    def _st_gen24_live(self, pfad):
        """GET http://<Gen24-Host><pfad> ohne Anmeldung (wie byd_fronius_poll), unter ~/gen24.lock -> JSON. GEN24_ADRESSE_V1: der Host kommt aus
        GEN24_HOST, sonst aus der Adresse gen24 des Standorts (basis.gen24.host_aus); fehlt beides -> KeyError (Selbsttest: NICHT PRUEFBAR mit Grund)"""
        from basis import gen24 as g_, zugang as z_
        fh, g = g_.sperre_nehmen(os.path.join(self.home, 'gen24.lock'), 20)
        if fh is None:
            raise self._st_mod().NichtPruefbar(str(g)[:120])
        try:
            host = g_.host_aus(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')))   # GEN24_ADRESSE_V1: keine Adresse im Code
            with urllib.request.urlopen('http://%s%s' % (host, pfad), timeout=15) as r:
                return json.loads(r.read().decode('utf-8', 'replace'))
        finally:
            fh.close()

    def _st_manager(self):   # GERAETE_APP_V1: der Manager, dessen Woerter der Selbsttest sucht -- im Steller-Heim (Rechner: HOME)
        return os.path.join(self.steller_home, 'ecoflow_ost_manager.py')

    def _st_evcc_te(self):   # EVCC_STAND_V1: der Treiber ist die eine Wahrheit fuer URL-Regel, Anfrage, Modusliste und ABBILD
        w = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # der Ordner ueber motor/ (Rechner: HOME; App: PYTHONPATH)
        sys.path.append(w) if w not in sys.path else None
        from basis import treiber_evcc as te_
        return te_

    def _st_evcc_live(self):   # EVCC_STAND_V1
        """GET <EVCC_URL>/api/state (Umgebung vor ~/.wp_env, wie zeitreihe.py; die Regel fuer die Adresse ist die von treiber_evcc.EvccGeraet)
        -> dict. Keine/unbrauchbare Adresse, Netz, HTTP != 200, kein JSON: NichtPruefbar (der Grund nennt nie die Adresse)."""
        ST, te_ = self._st_mod(), self._st_evcc_te()
        from basis import zugang as z_
        u = str(z_.umgebung(pfad=os.path.join(self.home, '.wp_env')).get('EVCC_URL') or '').strip()
        if not u:
            raise ST.NichtPruefbar('evcc-Adresse fehlt (EVCC_URL in der Umgebung oder ~/.wp_env)')
        try:
            g = te_.EvccGeraet(u)
        except ValueError:
            raise ST.NichtPruefbar('evcc-Adresse unbrauchbar (EVCC_URL: http://host[:port] ohne Pfad und Zugang)')
        try:
            c, x = te_.http_std('GET', g.url + '/api/state', te_.HTTP_TIMEOUT_S)
        except Exception as e:
            raise ST.NichtPruefbar('evcc nicht erreichbar (%s)' % type(e).__name__)
        if c != 200:
            raise ST.NichtPruefbar('evcc /api/state HTTP %s' % c)
        try:
            return json.loads(x)
        except ValueError:
            raise ST.NichtPruefbar('evcc /api/state kein JSON')

    def selbsttest_geraete(self, jetzt=None, lernen=False):
        """misst je Stellweg mit Test die Staende (motor/staende.py) und vergleicht sie mit staende.json; UNBEKANNT -> aus. lernen: nur messen.
        -> {um, stellwege: {name: {status, merkmale, grund[, abweichung]}}[, fehler]}"""
        ST = self._st_mod()
        jetzt = self.uhr() if jetzt is None else jetzt
        erg = {'um': jetzt_iso(jetzt), 'stellwege': {}}
        mit, _o, fehler = self.schutz_stellwege()
        if fehler:
            erg['fehler'] = fehler
            if not lernen:
                self.st_ergebnis = erg
            return erg
        a_, t_ = self.basis
        gelernt = ST.lesen(self.ort)
        KS = a_.katalog().get('stellwege') or {}
        merk = {}

        def einmal(schl, f):
            if schl not in merk:
                try:
                    merk[schl] = (True, f())
                except Exception as e_:
                    merk[schl] = (False, e_)
            ok_, w_ = merk[schl]
            if not ok_:
                raise w_
            return w_

        nur_gel = self.cfg.get('selbsttest_nur_gelernte') is True and not lernen   # GERAETE_APP_V1

        def d2():
            mp = self._st_manager()   # GERAETE_APP_V1: im Steller-Heim (Rechner: HOME)
            if self.steller_home != self.home and os.path.islink(mp):
                raise ST.NichtPruefbar('ecoflow_ost_manager.py im Steller-Heim ist ein Verweis -- nicht gelesen')
            h = self.st_ha or self._st_ha_live()
            try:
                return ST.messen_d2(h, a_.ent, ST.manager_woerter(mp))
            finally:
                if self.st_ha is None:
                    h.zu()
        for n in mit:
            e = {'status': 'NICHT PRUEFBAR', 'merkmale': {}, 'grund': ''}
            try:
                sw, _g = t_.stellweg_holen(n, None, a_)
                adapter = (KS.get(n) or {}).get('adapter')
                if (sw or {}).get('steller') == 'evcc':   # EVCC_STAND_V1 (V11: immer NICHT PRUEFBAR 'nicht gebaut')
                    if nur_gel and (gelernt is None or n not in gelernt):   # AKKU_EVCC_APP_V1: in der App misst der Schalt-Test, was der Akku kann -- eine neuere evcc-Fassung schaltet ihn nicht ab
                        raise ST.NichtEingerichtet('nicht gelernt -- an diesem Standort nicht geprueft (selbsttest_nur_gelernte)')
                    te_ = self._st_evcc_te()
                    gem = einmal('evcc', lambda: ST.messen_evcc((self.st_evcc or self._st_evcc_live)(), te_.modes_aus, te_.ABBILD))
                    e['merkmale'] = dict(gem)
                    if lernen:   # lernt nur einen vollstaendigen Stand: Batterie steuerbar, Felder und Modi da (sonst NICHT PRUEFBAR)
                        ab, gr = ST.evcc_urteil(gem, None, (gem.get(ST.EVCC_PRE + 'version'),))
                        if ab:
                            raise ST.NichtPruefbar('nicht lernbar: %s' % gr[len(ST.GRUND_ANFANG):].strip())
                        e['status'] = 'GEMESSEN'
                    else:
                        ab, gr = ST.evcc_urteil(gem, (gelernt or {}).get(n))
                        if ab:
                            e['status'], e['grund'], e['abweichung'] = 'UNBEKANNT', gr[:200], [list(a) for a in ab]
                            self._selbsttest_aus(n, gr[:200])   # (eigene Zeile: die Stelle des Adapter-Wegs steht genau einmal da)
                        else:
                            e['status'] = 'OK'
                    erg['stellwege'][n] = e
                    if not lernen:
                        self.st_folge[n] = 0
                    continue
                if nur_gel:   # GERAETE_APP_V1: nur gelernte und an diesem Standort gelesene Teile -- der Rest schweigt
                    if gelernt is None or n not in gelernt:
                        raise ST.NichtEingerichtet('nicht gelernt -- an diesem Standort nicht geprueft (selbsttest_nur_gelernte)')
                    if adapter == 'd2' and not os.path.isfile(self._st_manager()):
                        raise ST.NichtEingerichtet('ecoflow_ost_manager.py laeuft an diesem Standort nicht')
                    if adapter == 'hausakku' and not os.path.lexists(self._pfad(ST.FELDER_DATEI)):
                        raise ST.NichtEingerichtet('Gen24-Felder: gen24_config_poll laeuft an diesem Standort nicht')
                if adapter == 'd2':
                    gem = einmal('d2', d2)
                elif adapter == 'hausakku':
                    gem = einmal('gen24', lambda: ST.messen_hausakku(self._pfad(ST.FELDER_DATEI), jetzt, self.st_gen24 or self._st_gen24_live, self.cfg.get('gen24_version')))   # GEN24_FELDER_V1
                else:
                    raise ST.NichtPruefbar('kein Selbsttest fuer den Adapter %r' % (adapter,))
                e['merkmale'] = dict(gem)
                if lernen:
                    e['status'] = 'GEMESSEN'
                elif gelernt is None or n not in gelernt:
                    raise ST.NichtPruefbar('nicht gelernt (motor.py --staende-lernen)')
                else:
                    ab = ST.vergleichen(gelernt[n], gem)
                    if ab:
                        e['status'], e['grund'], e['abweichung'] = 'UNBEKANNT', ST.grund(ab[0]), [list(a) for a in ab]
                        self._selbsttest_aus(n, e['grund'])
                    else:
                        e['status'] = 'OK'
            except ST.NichtEingerichtet as x_:   # Merkmal nicht eingerichtet: kein Abschalten, keine WARNUNG
                e['status'], e['grund'] = 'NICHT EINGERICHTET', str(x_)[:200]
            except ST.NichtPruefbar as x_:
                e['grund'] = str(x_)[:200]
            except Exception as x_:
                e['grund'] = 'nicht lesbar: %s: %s' % (type(x_).__name__, str(x_)[:150])
            if not lernen:
                self.st_folge[n] = self.st_folge.get(n, 0) + 1 if e['status'] == 'NICHT PRUEFBAR' else 0
            erg['stellwege'][n] = e
        if not lernen:
            self.st_ergebnis = erg
            try:
                self._schreibe_json(self._pfad(SELBST_DATEI), erg)
            except Exception:
                pass
        return erg

    def _selbsttest_aus(self, name, grund):
        """UNBEKANNT: der Stellweg geht aus (nur, wenn er scharf ist; ein Eintrag von Hand oder vom Absturz bleibt)"""
        fd = self._schutz_sperre()
        if fd is None:
            self.fehl('Schutz: motor.lock belegt -- Selbsttest konnte %s nicht ausschalten' % name)
            return
        try:
            sws = scharf_lesen(self.ort)
            if sws is None or (sws.get(name) or {}).get('scharf', True) is not True:
                return
            um = jetzt_iso(self.uhr())
            sws[name] = {'scharf': False, 'seit': um, 'von': 'Motor', 'grund': grund[:160]}
            schutz_atomar(os.path.join(self.ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': sws})
            self._schutz_log('scharf %s aus (von Motor; %s)' % (name, grund[:160]))
        finally:
            os.close(fd)

    def _st_warnung(self):
        """Grund der WARNUNG des Selbsttests oder '' -- ein Stellweg aus nach einem Update, oder dreimal in Folge nicht pruefbar"""
        try:
            ga = self._st_mod().GRUND_ANFANG
            sws = scharf_lesen(self.ort) or {}
            for n, e in sorted(sws.items()):
                if isinstance(e, dict) and e.get('scharf') is False and str(e.get('grund') or '').startswith(ga):
                    return '%s nach einem Update im Grundzustand: %s' % (ANZEIGE.get(n, n), str(e.get('grund'))[:120])
            for n, k in sorted(self.st_folge.items()):
                if k >= self._st_mod().NICHT_PRUEFBAR_FOLGE:
                    g = ((self.st_ergebnis or {}).get('stellwege') or {}).get(n, {}).get('grund')
                    return 'Selbsttest %s %d-mal in Folge nicht pr\u00fcfbar: %s' % (ANZEIGE.get(n, n), k, str(g)[:120])
        except Exception:
            return ''
        return ''

    def _staende_uebernehmen(self, name, von):
        """nach dem An (Test juenger als das Abschalten): die zuletzt gemessenen Werte gelten als bekannt (staende.json)"""
        ST = self._st_mod()
        e = ((self.st_ergebnis or {}).get('stellwege') or {}).get(name)
        if not e:
            try:
                with open(self._pfad(SELBST_DATEI), encoding='utf-8') as f:
                    e = (json.load(f).get('stellwege') or {}).get(name)
            except (OSError, ValueError, AttributeError):
                e = None
        g = ST.lesen(self.ort) or {}
        if isinstance(e, dict) and e.get('merkmale'):
            g[name] = dict(e['merkmale'])
            self._schutz_log('staende %s uebernommen (%s) (von %s)' % (name, ', '.join('%s=%s' % (k, v) for k, v in sorted(g[name].items()))[:240], von))
        else:
            g.pop(name, None)
            self._schutz_log('staende %s: kein Messwert -- neu lernen (motor.py --staende-lernen) (von %s)' % (name, von))
        ST.schreiben(self.ort, g, jetzt_iso(self.uhr()))

    def _kurz(self, tid):
        for t in self.takte:
            if t['id'] == tid:
                return t['kurz']
        return tid

    def zustand_schreiben(self, extra=None):
        d = self.zustand()
        if extra:
            d.update(extra)
        self._schreibe_json(self._pfad('zustand.json'), ohne_adressen(d) if ADRESSE_RAUS else d)   # ADRESSE_RAUS_V1: die Datei ohne evcc-Adresse
        return d

    def alter(self):
        jetzt = self.uhr()
        je = {}
        with self.lock:
            for u in self.urteile:
                if u['urteil'] in ('gleich', 'extra') and u.get('beleg_um'):
                    je[u['id']] = u
            out = {}
            for t in self.takte:
                u = je.get(t['id'])
                bu = None
                if u:
                    bu = dt.datetime.fromisoformat(u['beleg_um']).timestamp()
                out[t['id']] = {'kurz': t['kurz'], 'letzter_lauf_um': u['beleg_um'] if u else None,
                                'alter_s': round(jetzt - bu, 1) if bu else None, 'quelle': u['quelle'] if u else None}
        return {'je_takt': out}

    # -- Start, Stopp, Absturz
    def start_pruefen(self):
        """vorheriger Lauf ohne sauberes Ende (laeuft true, Prozess weg) -> 'nach Absturz'; Normalzustand vor allem anderen."""
        p = self._pfad('zustand.json')
        try:
            with open(p, encoding='utf-8') as f:
                alt = json.load(f)
        except (OSError, ValueError):
            alt = None
        if alt:
            pid = alt.get('pid')
            lebt = False
            if isinstance(pid, int) and pid != os.getpid():
                lebt = self._ist_motor(pid)
            if lebt:
                raise RuntimeError('ein anderer Motor laeuft noch (pid %s)' % pid)
            grund = 'nach Absturz' if alt.get('laeuft') else 'nach Stopp'
            self.neustart = {'t': self.uhr(), 'um': jetzt_iso(self.uhr()), 'grund': grund}
            weiter = self.absturz_weiter(grund == 'nach Absturz')   # ABSTURZ_WEITER_V1
            if grund == 'nach Absturz':
                self.fehl('Neustart nach Absturz (vorher pid %s, Herzschlag %s)' % (pid, alt.get('herzschlag_um')))
                if not weiter:
                    self.absturz_sperren()   # SCHREIBWEG_V1
        else:
            self.absturz_weiter(False)   # merkt sich nur, welcher Start des Rechners das ist
        self.zaehl_laden()
        self.normalzustand('Start')

    @staticmethod
    def _ist_motor(pid):
        """lebt pid UND ist es ein motor.py --dienst? (eine wiederverwendete pid eines fremden Prozesses zaehlt nicht)"""
        try:
            with open('/proc/%d/cmdline' % pid, 'rb') as f:
                c = f.read().split(b'\0')
        except (OSError, ValueError):
            return False
        return any(x.endswith(b'motor.py') for x in c) and b'--dienst' in c

    def normalzustand(self, wann):
        """Stopp, Absturz, Start: jeder Stellweg auf seinen Normalzustand. Im Leselauf stellt der Motor nichts -- es gibt nichts."""
        os.makedirs(self.lauf, exist_ok=True)
        with open(self._pfad('ereignisse.log'), 'a', encoding='utf-8') as f:
            if self.fuehrt_cfg:   # FUEHRT_V1: laufende Takte laufen zu Ende (eigene Sitzung); neue startet bis zum Neustart niemand
                f.write('%s %s: Normalzustand -- %d laufende Takte laufen zu Ende, der Motor stellt kein Geraet\n'
                        % (jetzt_iso(self.uhr()), wann, sum(len(v) for v in self.prozesse.values())))
            else:
                f.write('%s %s: Normalzustand -- Leselauf, nichts zu stellen\n' % (jetzt_iso(self.uhr()), wann))

    def http_start(self):
        motor = self

        class H(BaseHTTPRequestHandler):
            server_version = 'motor/1'
            timeout = 30      # ein haengender Client haelt seinen Faden hoechstens 30 s
            sys_version = ''

            def log_message(self, *a):
                return

            def _antwort(self, code, d, kopf_nur=False):
                b = json.dumps(d, ensure_ascii=False, sort_keys=True).encode('utf-8')
                self.send_response(code)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(b)))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                if not kopf_nur:
                    self.wfile.write(b)

            def _lan(self):
                try:
                    a = ipaddress.ip_address(self.client_address[0])
                    if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped:
                        a = a.ipv4_mapped
                    return a.is_loopback or a.is_private or a.is_link_local
                except ValueError:
                    return False

            def _get(self, kopf_nur=False):
                if not self._lan():
                    return self._antwort(403, {'fehler': 'nur LAN'}, kopf_nur)
                u = urlparse(self.path)
                basis = {'schnittstelle': SCHNITTSTELLE, 'version': VERSION, 'um': jetzt_iso(motor.uhr())}
                try:
                    if u.path == '/api/v1/gesund':
                        d = dict(basis, ok=True)
                    elif u.path == '/api/v1/zustand':
                        d = motor.zustand()
                        ak_ = (parse_qs(u.query).get('akku') or [None])[0] if AKKU_BASIS_ZUSTAND else None   # AKKU_WAECHTER_V1: nur mit einem Akku-Geraet (basis je Entity)
                        ak_ = ak_ if ak_ == WMELDE_AKKU and any(isinstance(x_, dict) and isinstance(x_.get('basis'), dict) for x_ in (d.get('geraete') or {}).values()) else None
                        wp_ = (parse_qs(u.query).get('wp') or [None])[0] if AKKU_BASIS_ZUSTAND else None   # WP_WAECHTER_V1: nur mit einer Waermepumpe ueber Griffe
                        wp_ = wp_ if wp_ == WMELDE_WP and any(isinstance(x_, dict) and x_.get('art') in ('wp', 'thermostat') and isinstance(x_.get('basis'), dict) for x_ in (d.get('geraete') or {}).values()) else None
                        if WAECHTER_MELDEN and (d.get('evcc_waerme') or d.get('evcc_rahmen') or d.get('geraete') or ak_ or wp_):   # WAECHTER_LAUFZEIT_V1 (Nachpruefer N7: nur, wo die App etwas stellt); GERAET_ANGESAGT_V1: auch jedes andere Geraet
                            motor.waechter_melden((parse_qs(u.query).get('waechter') or [None])[0], (parse_qs(u.query).get('rahmen') or [None])[0], ak_, wp_, (parse_qs(u.query).get('modus') or [None])[0], (parse_qs(u.query).get('preis') or [None])[0])
                    elif u.path == '/api/v1/takte':
                        with motor.lock:
                            d = dict(basis, crontab={k: v for k, v in motor.crontab.items() if k != 'fehler'},
                                     takte=[takt_oeffentlich(t) for t in motor.takte])
                    elif u.path == '/api/v1/laeufe':
                        q = parse_qs(u.query)
                        try:
                            n = max(1, min(2000, int((q.get('n') or ['100'])[0])))
                        except ValueError:
                            return self._antwort(400, dict(basis, fehler='n ist keine Zahl'), kopf_nur)
                        with motor.lock:
                            ls = list(motor.urteile[-n:])
                            for ms in sorted(motor.offen):
                                for t in motor.offen[ms]:
                                    ls.append({'t': jetzt_iso(ms), 'id': t['id'], 'kurz': t['kurz'], 'wuerde': 'starten',
                                               'urteil': 'offen', 'quelle': None, 'beleg_um': None})
                        d = dict(basis, laeufe=ls[-n:])
                    elif u.path == '/api/v1/alter':
                        d = dict(basis, **motor.alter())
                    elif u.path == '/api/v1/mitschnitt':
                        d = dict(basis, **(motor.mitschnitt.zustand() if motor.mitschnitt is not None else {'aktiv': False}))
                    elif u.path == '/api/v1/lernen':   # LERNZUSTAND_V1
                        d = dict(basis, **lernen_lesen(motor.steller_home))   # PLAN_STELLER_HEIM_V1: Steller-Heim (Rechner: = HOME; App: Kettenheim)
                    elif u.path == '/api/v1/plan':   # PLAN_ANZEIGE_V1
                        d = dict(basis, **plan_mit_lage(motor.steller_home, motor.home, motor.uhr(), motor._am_pruefstandort()))   # PLAN_STELLER_HEIM_V1: Steller-Heim (Rechner: = HOME; App: Kettenheim)
                    elif u.path == '/api/v1/marker':   # MARKER_V1: Auskunft (d), liest nur, frisch je Anfrage
                        d = dict(basis, **marker_lesen(motor.steller_home, motor.uhr()))   # MARKER_V1
                    elif SCHALT_TEST and u.path == SCHALT_TEST_PFAD:   # SCHALT_TEST_V1: waehrend eines Tests alle paar Sekunden gefragt -- ohne den ganzen Zustand
                        motor.tests_ernten()   # das Ende steht sofort da, nicht erst mit der naechsten Runde
                        d = dict(basis, tests=motor.schalt_tests((parse_qs(u.query).get('stellweg') or [None])[0]))
                    elif STELLT and u.path == STELLT_PFAD:   # STELLJOURNAL_V1
                        motor.tests_ernten()
                        d = dict(basis, **motor.stellt((parse_qs(u.query).get('stellweg') or [None])[0]))
                    elif BAENDER and u.path == BAENDER_PFAD:   # BAENDER_V1
                        motor.tests_ernten()
                        d = dict(basis, **motor.baender())
                    elif KOSTEN and u.path == KOSTEN_PFAD:   # KOSTEN_V1
                        d = dict(basis, **motor.kosten())
                    elif u.path == '/api/v1/waechter':   # WAECHTER_KANAL_V1
                        d = dict(basis, **waechter_lesen(motor.home, motor.uhr()))
                    elif STANDORT_APP and u.path == STANDORT_PFAD:   # STANDORT_APP_V1 (V16)
                        d = dict(basis, **motor.standort_lesen())
                    elif ANZEIGE_APP and u.path == ANZEIGE_PFAD:   # ANZEIGE_MODELL_V1
                        d = dict(basis, **motor.anzeige_modell())
                    elif BOERSE_ANZEIGE and u.path == BOERSE_PFAD:   # BOERSE_ANZEIGE_V1
                        d = dict(basis, **motor.boerse_lesen())
                    elif PV_VORSCHAU and u.path == PV_VORSCHAU_PFAD:   # PV_VORSCHAU_V1
                        d = dict(basis, **motor.pv_vorschau({n_: v_[-1] for n_, v_ in parse_qs(u.query, keep_blank_values=True).items()}))
                    elif u.path == '/api/v1/stuetze':   # STUETZE_V1
                        code, s_, _i = motor.stuetze_sicher()
                        if code != 200:
                            return self._antwort(code, dict(basis, fehler=s_['fehler']), kopf_nur)
                        d = dict(basis, fassung=s_['fassung'], stand=basis['um'], dateien=s_['dateien'], verweigert=s_['verweigert'])
                    elif u.path == '/api/v1/stuetze/datei':   # STUETZE_V1
                        return self._stuetze_datei(u, basis, kopf_nur)
                    elif PROTOKOLL and u.path == PROTOKOLL_PFAD:   # PROTOKOLL_EXPORT_V1 (V19)
                        return self._protokoll(u, basis, kopf_nur)
                    else:
                        return self._antwort(404, dict(basis, fehler='unbekannt: %s' % u.path), kopf_nur)
                except Exception as e:
                    motor.fehl('HTTP %s: %s' % (u.path, e))
                    return self._antwort(500, dict(basis, fehler=str(e)[:200]), kopf_nur)
                return self._antwort(200, d, kopf_nur)

            def _protokoll(self, u, basis, kopf_nur):   # PROTOKOLL_EXPORT_V1: nur mit Schluessel, einer zugleich
                s = schluessel_lesen(motor.ort)
                if s is None and (not PROTOKOLL_OHNE_SCHLUESSEL or os.path.lexists(os.path.join(motor.ort, SCHLUESSEL_DATEI))):
                    # ohne Kopf nur, wenn wirklich KEINE Schluesseldatei liegt -- eine unlesbare oder falsche ist kein Freibrief (Zweitpruefer e7512a)
                    return self._antwort(503, dict(basis, fehler='kein Schluessel am Motor'), kopf_nur)
                if s is not None:   # mit Schluessel am Motor: nur mit dem Schluessel im Kopf (wie POST)
                    k = self.headers.get(SCHLUESSEL_KOPF) or ''
                    if not hmac.compare_digest(k.encode('utf-8', 'replace'), s.encode('ascii')):
                        return self._antwort(401, dict(basis, fehler='Schluessel falsch'), kopf_nur)
                q = parse_qs(u.query, keep_blank_values=True)
                if set(q) - {'tage'} or len(q.get('tage') or ['7']) != 1:
                    return self._antwort(400, dict(basis, fehler='nur tage'), kopf_nur)
                t_ = (q.get('tage') or ['7'])[0]
                if t_ == 'alles':
                    tage = None
                else:
                    try:
                        tage = int(t_)
                    except ValueError:
                        return self._antwort(400, dict(basis, fehler='tage ist keine Zahl'), kopf_nur)
                    if not 1 <= tage <= PROTOKOLL_TAGE_MAX:
                        return self._antwort(400, dict(basis, fehler='tage 1..%d oder alles' % PROTOKOLL_TAGE_MAX), kopf_nur)
                if not motor.protokoll_sperre.acquire(blocking=False):
                    return self._antwort(429, dict(basis, fehler='ein Export laeuft schon'), kopf_nur)
                try:
                    b, info = motor.protokoll_export(tage, s or '', self.headers.get('X-Protokoll-Namen'))
                finally:
                    motor.protokoll_sperre.release()
                self.send_response(200)
                self.send_header('Content-Type', 'application/gzip')
                self.send_header('Content-Length', str(len(b)))
                self.send_header('X-Protokoll-Info', json.dumps(info, ensure_ascii=True, sort_keys=True, default=str)[:3000])
                self.send_header('X-App-Zeit', '%.3f' % time.time())
                self.send_header('X-Protokoll-Ohne-Schluessel', '1' if s is None else '0')
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                if not kopf_nur:
                    self.wfile.write(b)
                return None

            def _stuetze_datei(self, u, basis, kopf_nur):   # STUETZE_V1: nur ein Pfad, den /api/v1/stuetze in diesem Augenblick listet
                q = parse_qs(u.query, keep_blank_values=True)
                pf = q.get('pfad') or []
                if len(pf) != 1 or set(q) != {'pfad'} or not pf[0]:
                    return self._antwort(400, dict(basis, fehler='genau ein pfad'), kopf_nur)
                code, s_, inhalt = motor.stuetze_sicher(nur=pf[0])
                if code != 200:
                    return self._antwort(code, dict(basis, fehler=s_['fehler']), kopf_nur)
                if inhalt is None:
                    with motor.lock:
                        motor.stuetze_zaehl['abgelehnt'] += 1
                    return self._antwort(404, dict(basis, fehler='nicht gelistet'), kopf_nur)
                with motor.lock:
                    motor.stuetze_zaehl['abrufe'] += 1
                self.send_response(200)
                self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('Content-Length', str(len(inhalt)))
                self.send_header('X-Stuetze-MD5', hashlib.md5(inhalt).hexdigest())   # aus dem gesendeten Inhalt (ein Log kann seit der Liste gewachsen sein)
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                if not kopf_nur:
                    self.wfile.write(inhalt)
                return None

            def do_GET(self):
                self._get()

            def do_HEAD(self):
                self._get(True)

            def _nein(self):
                if not self._lan():
                    return self._antwort(403, {'fehler': 'nur LAN'})
                self._antwort(405, {'fehler': 'nur GET'})

            def _wegwerfen(self, n):   # SCHREIBWEG_V1: einen ungelesenen Body (hoechstens 64 KiB) verwerfen, damit die Antwort ankommt
                try:
                    while n > 0:
                        b = self.rfile.read(min(n, 65536))
                        if not b:
                            break
                        n -= len(b)
                except Exception:
                    pass

            def do_POST(self):   # SCHREIBWEG_V1: genau drei Pfade, nur LAN, nur mit Schluessel
                self.close_connection = True
                if not self._lan():
                    return self._antwort(403, {'fehler': 'nur LAN'})
                u = urlparse(self.path)
                if (u.path not in POST_PFADE and not (PROBE and u.path == PROBE_PFAD) and u.path not in post_v16()) or u.query:   # PROBE_V1: der vierte Pfad nur mit dem Schalter; MOTOR_V16: je Pfad ein Schalter
                    return self._antwort(404, {'fehler': 'unbekannt: %s' % u.path[:80]})
                cl = self.headers.get('Content-Length')
                if cl is None:
                    return self._antwort(411, {'fehler': 'Content-Length fehlt'})
                try:
                    n = int(cl)
                    if n < 0:
                        raise ValueError
                except ValueError:
                    return self._antwort(400, {'fehler': 'Content-Length kaputt'})
                bmax = STANDORT_BODY_MAX if u.path == STANDORT_PFAD else (UEBERNEHMEN_BODY_MAX if u.path == UEBERNEHMEN_PFAD else BODY_MAX)   # STANDORT_APP_V1; UEBERNAHME_APP_V1
                if n > bmax:
                    self._wegwerfen(min(n, 65536))
                    return self._antwort(413, {'fehler': 'Body gr\u00f6\u00dfer als %d Byte' % bmax})
                try:
                    roh = self.rfile.read(n)
                except Exception:
                    return self._antwort(400, {'fehler': 'Body nicht lesbar'})
                s = schluessel_lesen(motor.ort)
                if s is None:
                    return self._antwort(503, {'fehler': 'kein Schluessel am Motor'})
                k = self.headers.get(SCHLUESSEL_KOPF) or ''
                if not hmac.compare_digest(k.encode('utf-8', 'replace'), s.encode('ascii')):
                    return self._antwort(401, {'fehler': 'Schluessel falsch'})
                try:
                    body = json.loads(roh.decode('utf-8'))
                except (UnicodeDecodeError, ValueError):
                    body = None
                if len(roh) != n or not isinstance(body, dict):
                    return self._antwort(400, {'fehler': 'Body ist kein JSON-Objekt'})
                try:
                    code, d = motor.schreibweg(u.path, body)
                except Exception as e:
                    motor.fehl('HTTP POST %s: %s' % (u.path, e))
                    return self._antwort(500, {'fehler': str(e)[:200]})
                return self._antwort(code, dict(d, schnittstelle=SCHNITTSTELLE, version=VERSION, um=jetzt_iso(motor.uhr())))

            do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _nein

        ThreadingHTTPServer.allow_reuse_address = True
        self.server = ThreadingHTTPServer((self.bind, self.port), H)
        self.server.daemon_threads = True
        th = threading.Thread(target=self.server.serve_forever, name='http', daemon=True)
        th.start()
        return self.server.server_address[1]

    def mitschnitt_start(self):
        """MOTOR_V2: der Mitschnitt laeuft in einem eigenen Faden; ohne Schalter in motor.json oder bei Fehlern beim Laden: kein Mitschnitt."""
        if not self.cfg.get('mitschnitt'):
            return False
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import mitschnitt as ms
            self.mitschnitt = ms.Mitschnitt(self.home, grenze_mb=float(self.cfg.get('mitschnitt_grenze_mb', ms.GRENZE_MB)), fehl=self.fehl)
            self.mitschnitt.start()
            return True
        except Exception as e:
            self.fehl('Mitschnitt startet nicht: %s' % e)
            self.mitschnitt = None
            return False

    def dienst(self):
        os.makedirs(self.lauf, exist_ok=True)
        self.start_pruefen()
        alt = {}
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            try:
                alt[s] = signal.signal(s, lambda nr, f: self.stop.set())
            except ValueError:
                pass      # nicht im Hauptfaden (Selbsttest): der Aufrufer setzt self.stop
        self.http_start()
        self.mitschnitt_start()
        self.zustand_schreiben()
        rc = 0
        while not self.stop.is_set():
            try:
                self.runde()
                self.runden_fehler = 0
            except Exception as e:
                self.runden_fehler += 1
                self.fehl('Runde: %s' % traceback.format_exc(limit=3).strip().splitlines()[-1])
                if self.runden_fehler >= RUNDEN_FEHLER_MAX:
                    rc = 1
                    break
            warte = 60 - (self.uhr() % 60) + 2
            self._warten(warte)
        self.normalzustand('Stopp' if rc == 0 else 'Absturz')
        self.tests_stoppen()
        if self.mitschnitt is not None:
            try:
                self.mitschnitt.stopp()
            except Exception as e:
                self.fehl('Mitschnitt-Stopp: %s' % e)
        if self.server:
            self.server.shutdown()
        self.stop.set()
        self.zustand_schreiben({'laeuft': rc != 0, 'status': 'FEHLER' if rc else 'GESTOPPT',
                                'grund': 'beendet nach %d Fehlern in Folge' % self.runden_fehler if rc else 'Dienst gestoppt'})
        for s, h in alt.items():
            signal.signal(s, h)
        return rc


# ---------------------------------------------------------------- Werkzeug-Aufrufe
START_FRIST_S = 180   # STARTET_GERADE_V1 (24.12.2026, app_probe unter Last): so lange darf der erste Umlauf der Hauptschleife dauern, bis sein Fehlen ein Fehler ist
PLAN_LAGE_DATEI, PLAN_LAGE_ALTER_MAX_S = 'plan_lage.json', 900   # PLAN_LAGE_V1 (Paket 46): die App schreibt jede Minute, warum gerade kein Plan entsteht


def plan_lage_lesen(home, jetzt):
    """PLAN_LAGE_V1: der Satz der App (Datei im HOME des Motors) oder None (Rechner, alt, kaputt). Wirft nie."""
    try:
        with open(os.path.join(home, PLAN_LAGE_DATEI), encoding='ascii') as f:
            d = json.loads(f.read(8192))
        if d.get('fassung') == 'PLAN_LAGE_V1' and -60 <= jetzt - float(d['um']) <= PLAN_LAGE_ALTER_MAX_S and isinstance(d.get('grund'), str) and d['grund'].strip():
            return d['grund'].strip()[:300]
    except Exception:   # noqa: BLE001
        pass
    return None


WARTET_ERST = 'wartet auf den ersten Plan'
WARTET_PLAN, WARTET_START = 'Der erste Plan ist noch nicht da. Er kommt meist in wenigen Minuten.', 'Die App f\u00e4ngt gerade an, dieses Ger\u00e4t zu steuern'   # WARTET_KLAR_V1
PLAN_LAGE_LEER = 'Dein Haus ist noch nicht eingerichtet. Das geht in Home Assistant unter Einstellungen, Ger\u00e4te & Dienste, Energiesteuerung, Konfigurieren.'


def plan_mit_lage(home, lage_home, jetzt, leer=False):
    """PLAN_LAGE_V1: plan_lesen; ohne Plan sagt die App in Klartext, warum -- der Grund der Datei bleibt daneben (grund_datei)."""
    d = plan_lesen(home, jetzt)
    g = None if d.get('ok') is True else PLAN_LAGE_LEER if leer else plan_lage_lesen(lage_home, jetzt)   # leer: noch kein Haus uebernommen
    return dict(d, grund=g, grund_datei=d.get('grund')) if g else d


def plan_lesen(home, jetzt):
    """PLAN_ANZEIGE_V1: -> dict fuer /api/v1/plan (ohne schnittstelle/version). Liest nur die Datei von zeitstrahl.py."""
    pfad = os.path.join(home, PLAN_ANZEIGE)
    try:
        with open(pfad, encoding='ascii') as f:
            d = json.load(f)
    except FileNotFoundError:
        return {'ok': False, 'grund': 'Noch kein Plan da. Er wird alle 15 Minuten neu gerechnet.'}
    except (OSError, ValueError) as e:
        return {'ok': False, 'grund': 'Plan der Anzeige nicht lesbar (%s)' % type(e).__name__}
    if not isinstance(d, dict) or d.get('fassung') != PLAN_FASSUNG:
        return {'ok': False, 'grund': 'Plan der Anzeige in unbekannter Form'}
    if d.get('ok') is not True:
        return {'ok': False, 'grund': str(d.get('grund') or 'Plan der Anzeige nicht ok')[:300]}
    try:
        alter = jetzt - dt.datetime.fromisoformat(str(d.get('geschrieben'))).timestamp()
    except (TypeError, ValueError):
        return {'ok': False, 'grund': 'Plan der Anzeige ohne Zeitstempel'}
    if alter > PLAN_ALTER_MAX_S:
        return {'ok': False, 'grund': 'Plan der Anzeige veraltet (geschrieben %s)' % d.get('geschrieben')}
    if not isinstance(d.get('reihen'), list):
        return {'ok': False, 'grund': 'Plan der Anzeige ohne Reihen'}
    return {k: v for k, v in d.items() if k not in ('schnittstelle', 'version')}


# WAECHTER_KANAL_V1 (MOTOR_V6, 01.12.2026, Bauplan S8 Teil 1, Buendel e3312d): die Datei schreibt motor/waechter.py (WAECHTER_V1) je Takt --
#   je Regel des Waechters Befund und Vergleich mit dem YAML-Waechter, Zahlen. Der Motor liest sie nur und reicht sie mit alter_s durch.
WAECHTER_DATEI = os.path.join('motor', 'lauf', 'waechter.json')
WAECHTER_FASSUNG = 'WAECHTER_V1'
WAECHTER_ALTER_MAX_S = 900          # 3 x Takt 5 min
WAECHTER_MAX_BYTES = 2 * 1024 * 1024


def waechter_lesen(home, jetzt):
    """WAECHTER_KANAL_V1: -> dict fuer /api/v1/waechter (ohne schnittstelle/version/um der Datei). Liest nur die Datei von waechter.py."""
    pfad = os.path.join(home, WAECHTER_DATEI)
    try:
        if os.path.getsize(pfad) > WAECHTER_MAX_BYTES:
            return {'ok': False, 'grund': 'Datei des W\u00e4chters zu gro\u00df'}
        with open(pfad, encoding='ascii') as f:
            d = json.load(f)
    except FileNotFoundError:
        return {'ok': False, 'grund': 'noch kein Lauf des W\u00e4chters (Takt alle 5 min)'}
    except (OSError, ValueError) as e:
        return {'ok': False, 'grund': 'Datei des W\u00e4chters nicht lesbar (%s)' % type(e).__name__}
    if not isinstance(d, dict) or d.get('fassung') != WAECHTER_FASSUNG:
        return {'ok': False, 'grund': 'Datei des W\u00e4chters in unbekannter Form'}
    try:
        alter = jetzt - dt.datetime.fromisoformat(str(d.get('gerechnet_um'))).timestamp()
    except (TypeError, ValueError):
        return {'ok': False, 'grund': 'Datei des W\u00e4chters ohne Zeitstempel'}
    if alter > WAECHTER_ALTER_MAX_S:
        return {'ok': False, 'grund': 'W\u00e4chter steht (zuletzt gerechnet %s)' % d.get('gerechnet_um'), 'alter_s': int(alter), 'gerechnet_um': d.get('gerechnet_um')}
    aus = {k: v for k, v in d.items() if k not in ('schnittstelle', 'version', 'um')}
    aus['alter_s'] = int(alter)
    return aus


# STUETZE_V1 (MOTOR_V9, 03.12.2026, Buendel e3512e): der lesende Stuetzen-Weg. Die Liste steht in der Standort-Datei ~/motor/stuetze.json
#   (werkzeug/stuetze_bilden.py leitet sie aus dem Code ab; hier steht kein Dateiname eines Standorts). Der Motor bleibt allgemein: er loest nur
#   pfad/glob auf und laesst durch, was die festen Verbote unten uebersteht -- fail closed.
STUETZE_DATEI, STUETZE_FASSUNG = 'stuetze.json', 'STUETZE_V1'
STUETZE_ARTEN = ('code', 'wert', 'saat', 'marke')
STUETZE_DATEI_MAX = 5 * 1024 * 1024      # je ausgelieferter Datei
STUETZE_SUMME_MAX = 40 * 1024 * 1024     # alle zusammen
STUETZE_N_MAX = 400                      # Dateien in der Liste
STUETZE_LISTE_MAX = 256 * 1024           # die Standort-Datei selbst
STUETZE_ZEILEN_MAX = 100000              # ende_zeilen
STUETZE_LESE_MAX = 64 * 1024 * 1024      # eine Datei ohne ende_zeilen wird nur bis hier gelesen (darueber ist sie ohnehin zu gross)
STUETZE_SCHLUESSEL = ('pfad', 'glob', 'art', 'ende_zeilen', 'letzte')
# feste Verbote (Gross/klein egal), am genannten UND am aufgeloesten Pfad: Geheim-Namen; Marker der Stellwege (als Anfang JEDES Glieds:
# SCHARF_OK.txt, Ordner Z4_OK/ ...); die Dateien des Schreibwegs und des Motors selbst; die Namensmuster, mit denen ein/ein.py (SPIEGEL_NEIN)
# Dateien vom Spiegel ausschliesst -- ausser der Endung .csv (Logs der Manager sind Eingaenge des Plans); Punkt-Dateien/-Ordner eigens.
STUETZE_NAME_NEIN = re.compile(r'token|secret|passw|cred|schluessel|key', re.I)
STUETZE_MARKER_NEIN = ('SCHARF_OK', 'Z4_OK')
STUETZE_FEST_NEIN = ('motor/not_aus.json', 'motor/scharf.json', 'motor/staende.json', 'motor/motor.json', 'motor/stuetze.json')
STUETZE_SPIEGEL_NEIN = re.compile(r'(^|/)(\.[^/]*|wp|archiv|influx\w*|haos_out|__pycache__|node_modules)(/|$)|\.(log|gz|tgz|pkl|sqlite|db|bak\w*)$'
                                  r'|\.bak_|\.vor_|token|secret|passw|cred', re.I)
# der Inhalt: dasselbe Muster wie GEHEIM in ein/ein.py (ein Treffer bleibt draussen, gezaehlt als verweigert)
STUETZE_GEHEIM = re.compile(r'eyJ[\w-]{10,}\.|Bearer\s+[\w.-]{10,}|(TOKEN|PASS(WORD)?|SECRET|API_?KEY)\s*[:=]\s*["\']?[\w./+=-]{6,}'
                            r'|-----BEGIN [A-Z ]*PRIVATE KEY', re.I)
STUETZE_CACHE_S = 5   # so lange gilt eine Auflistung fuer Datei-Abrufe (dieselbe Standort-Datei); Inhalt und Verbote prueft jeder Abruf neu
# Datenschutz (Zweitpruefer e3512e): Gruende und Fehlertexte der Stuetze tragen nie einen Pfad oder Dateinamen -- nur Klasse, Zahl, Nummer des Eintrags.


class StuetzeFehler(Exception):
    """die Standort-Datei ist kaputt oder eine Grenze reisst -> 503 mit Grund (ohne Pfad; nie still gekuerzt)"""


def stuetze_pfad_ok(rel):
    """-> None (erlaubt) oder Grund. Nur die Form und die Namen, kein Dateisystem."""
    if not isinstance(rel, str) or not rel or len(rel) > 400:
        return 'Pfad leer oder zu lang'
    if rel.startswith('/') or '\\' in rel or '\x00' in rel or '//' in rel or rel.endswith('/'):
        return 'Pfad nicht relativ oder nicht in Form'
    teile = rel.split('/')
    if any(t in ('', '.', '..') for t in teile):
        return 'Pfad mit . oder ..'
    if any(t.startswith('.') for t in teile):
        return 'Punkt-Datei oder Punkt-Ordner'
    if STUETZE_NAME_NEIN.search(rel) or STUETZE_SPIEGEL_NEIN.search(rel):
        return 'verbotener Name'
    if any(t.upper().startswith(STUETZE_MARKER_NEIN) for t in teile):
        return 'Marker eines Stellwegs'
    if rel in STUETZE_FEST_NEIN:
        return 'Datei des Schreibwegs oder des Motors'
    return None


def stuetze_glob_ok(muster):
    """-> None oder Grund: ein Glob ist wie ein Pfad, dazu kein '**'."""
    g = stuetze_pfad_ok(muster)
    if g:
        return g
    if '**' in muster:
        return 'Glob mit **'
    return None


def _stuetze_roh(home):
    """-> Bytes der Standort-Datei oder None (fehlt). Wirft StuetzeFehler (ohne Pfad)."""
    p = os.path.join(home, 'motor', STUETZE_DATEI)
    try:
        st = os.lstat(p)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise StuetzeFehler('Standort-Datei unlesbar')
    if not stat.S_ISREG(st.st_mode):
        raise StuetzeFehler('Standort-Datei ist keine regulaere Datei')
    if st.st_size > STUETZE_LISTE_MAX:
        raise StuetzeFehler('Standort-Datei groesser als %d Byte' % STUETZE_LISTE_MAX)
    try:
        with open(p, 'rb') as f:
            return f.read(STUETZE_LISTE_MAX + 1)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise StuetzeFehler('Standort-Datei unlesbar')


def stuetze_liste_lesen(home, roh=None):
    """-> None (keine Datei: der Weg ist aus) oder die Liste der Eintraege. Wirft StuetzeFehler mit Grund (kaputt, fremd, kein Objekt)."""
    roh = _stuetze_roh(home) if roh is None else roh
    if roh is None:
        return None
    try:
        d = json.loads(roh.decode('utf-8'))
    except (ValueError, RecursionError, MemoryError):   # auch 100000-fach geschachtelt: unlesbar, nie HTTP 500
        raise StuetzeFehler('Standort-Datei unlesbar')
    return stuetze_liste_pruefen(d)


def stuetze_liste_pruefen(d):
    """der Inhalt der Standort-Datei -> die Liste der Eintraege; wirft StuetzeFehler mit Grund. Auch fuer werkzeug/stuetze_bilden.py (zeigen)."""
    if not isinstance(d, dict):
        raise StuetzeFehler('Standort-Datei ist kein Objekt')
    if d.get('fassung') != STUETZE_FASSUNG:
        raise StuetzeFehler('Standort-Datei in fremder Fassung')
    E = d.get('eintraege')
    if not isinstance(E, list) or len(E) > STUETZE_N_MAX:
        raise StuetzeFehler('Standort-Datei ohne Liste eintraege (oder mehr als %d)' % STUETZE_N_MAX)
    for i, e in enumerate(E):
        if not isinstance(e, dict) or set(e) - set(STUETZE_SCHLUESSEL):
            raise StuetzeFehler('Eintrag %d kein Objekt oder mit unbekanntem Schluessel' % (i + 1))
        if ('pfad' in e) == ('glob' in e) or not isinstance(e.get('pfad', e.get('glob')), str):
            raise StuetzeFehler('Eintrag %d braucht genau eins von pfad/glob' % (i + 1))
        if e.get('art') not in STUETZE_ARTEN:
            raise StuetzeFehler('Eintrag %d: Art unbekannt' % (i + 1))
        n = e.get('ende_zeilen')
        if n is not None and (type(n) is not int or not 0 <= n <= STUETZE_ZEILEN_MAX or e['art'] == 'marke'):
            raise StuetzeFehler('Eintrag %d: ende_zeilen keine Zahl 0..%d (oder an einer Marke)' % (i + 1, STUETZE_ZEILEN_MAX))
        n = e.get('letzte')
        if n is not None and (type(n) is not int or not 1 <= n <= STUETZE_N_MAX or 'glob' not in e):
            raise StuetzeFehler('Eintrag %d: letzte keine Zahl 1..%d (oder ohne glob)' % (i + 1, STUETZE_N_MAX))
    return E


def _stuetze_ende(fd, groesse, n):
    """Kopfzeile + die letzten n Zeilen (Bytes). Liest vom Ende her in Bloecken; eine Datei mit hoechstens n+1 Zeilen kommt ganz."""
    os.lseek(fd, 0, 0)
    kopf = b''
    while len(kopf) < 65536:
        b = os.read(fd, 1)
        if not b:
            break
        kopf += b
        if b == b'\n':
            break
    if not kopf.endswith(b'\n'):
        return kopf   # eine Zeile ohne Ende (oder Kopf ueber 64 KiB): nur sie
    pos, buf = groesse, b''
    while pos > len(kopf) and buf.count(b'\n') <= n:
        lese = min(65536, pos - len(kopf))
        pos -= lese
        os.lseek(fd, pos, 0)
        buf = os.read(fd, lese) + buf
        if len(buf) > STUETZE_DATEI_MAX + 65536 and buf.count(b'\n') <= n:
            raise StuetzeFehler('ende_zeilen: die letzten Zeilen sind groesser als %d MB' % (STUETZE_DATEI_MAX // 1048576))
    z = buf.splitlines(True)
    if pos > len(kopf) and z:
        z = z[1:]   # die erste ist angeschnitten
    return kopf + b''.join(z[-n:] if n else [])


def _stuetze_oeffnen(rh, rel):
    """-> fd der Datei rh/rel. Rennfest (Zweitpruefer e3512e MUSS-1): Glied fuer Glied hinab mit O_NOFOLLOW|O_DIRECTORY ab dem Ordner rh
    (ein Ordner-Glied, das inzwischen ein Symlink ist, scheitert), die Datei mit O_NOFOLLOW|O_NONBLOCK (eine FIFO blockiert nie); danach muss
    /proc/self/fd/N genau rh/rel sein. Sonst OSError (-> verweigert)."""
    teile = rel.split('/')
    d = os.open(rh, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for t in teile[:-1]:
            n = os.open(t, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=d)
            os.close(d)
            d = n
        fd = os.open(teile[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=d)
    finally:
        os.close(d)
    try:
        echt = os.readlink('/proc/self/fd/%d' % fd)
    except OSError:
        echt = None
    if echt != rh + '/' + rel:
        os.close(fd)
        raise OSError('Pfad beim Oeffnen gewechselt')
    return fd


def _stuetze_inhalt(rh, rel, eintrag):
    """-> (Bytes, mtime) der regulaeren Datei rh/rel (rennfest geoeffnet, fstat); Marke: leer. Wirft OSError/StuetzeFehler."""
    fd = _stuetze_oeffnen(rh, rel)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError('keine regulaere Datei')
        if eintrag['art'] == 'marke':
            return b'', int(st.st_mtime)
        if eintrag.get('ende_zeilen') is not None:
            return _stuetze_ende(fd, st.st_size, eintrag['ende_zeilen']), int(st.st_mtime)
        if st.st_size > STUETZE_DATEI_MAX:
            raise StuetzeFehler('Datei groesser als %d MB' % (STUETZE_DATEI_MAX // 1048576))
        teile, n = [], 0
        while n <= min(st.st_size + 65536, STUETZE_LESE_MAX):
            b = os.read(fd, 1048576)
            if not b:
                break
            teile.append(b)
            n += len(b)
        return b''.join(teile), int(st.st_mtime)
    finally:
        os.close(fd)


def stuetze_eine(rh, rel, e, i):
    """eine Datei rel (Eintrag e, Nummer i ab 1) -> (Bytes, mtime, rel_echt) oder None (verweigert); wirft StuetzeFehler (Grenze, ohne Pfad)."""
    if stuetze_pfad_ok(rel):
        return None
    voll = os.path.join(rh, rel)
    try:
        rp = os.path.realpath(voll)
    except (OSError, ValueError, RuntimeError):
        return None   # im Rennen: verweigert, nie HTTP 500
    rel2 = os.path.relpath(rp, rh).replace(os.sep, '/') if rp.startswith(rh + os.sep) else None
    if rel2 is None or stuetze_pfad_ok(rel2):
        return None   # Symlink aus HOME hinaus oder auf einen verbotenen Namen
    try:
        b, mt = _stuetze_inhalt(rh, rel2, e)
    except (OSError, ValueError):
        return None   # keine regulaere Datei, nicht lesbar, Glied getauscht
    except StuetzeFehler as x:
        raise StuetzeFehler('Eintrag %d: %s' % (i, x))
    if e['art'] != 'marke' and STUETZE_GEHEIM.search(b.decode('utf-8', 'replace')):
        return None   # Geheim-Inhalt: nicht ausgeliefert, nicht gelistet
    if len(b) > STUETZE_DATEI_MAX:
        raise StuetzeFehler('Eintrag %d: 1 Datei ueber der Groessengrenze %d MB' % (i, STUETZE_DATEI_MAX // 1048576))
    return b, mt, rel2


def stuetze_bilden(home, nur=None, eintraege=None, roh=None):
    """STUETZE_V1 -> (code, d, inhalt). code 200 mit d = {fassung, dateien[{pfad, art, bytes, md5, mtime}], verweigert, eintraege, _wo},
    404 (keine Standort-Datei), 503 (kaputt oder Grenze; d['fehler'] = Grund ohne Pfad). inhalt = Bytes der Datei nur (None, wenn nicht gelistet).
    _wo = {pfad: Nummer des Eintrags} (intern, fuer Datei-Abrufe; nie in einer Antwort). md5/bytes = des ausgelieferten Inhalts in diesem
    Augenblick. eintraege: statt der Standort-Datei diese Liste (werkzeug/stuetze_bilden.py zeigt damit, was der Motor liefern wuerde)."""
    try:
        E = stuetze_liste_lesen(home, roh) if eintraege is None else stuetze_liste_pruefen({'fassung': STUETZE_FASSUNG, 'eintraege': eintraege})
    except StuetzeFehler as e:
        return 503, {'fehler': 'Stuetze: %s' % e}, None
    if E is None:
        return 404, {'fehler': 'keine Stuetze'}, None
    dateien, wo, verweigert, summe, inhalt = [], {}, 0, 0, None
    try:
        rh = os.path.realpath(home)
        for i, e in enumerate(E, 1):
            if 'glob' in e:
                if stuetze_glob_ok(e['glob']):
                    verweigert += 1
                    continue
                kand = sorted(os.path.relpath(p, rh).replace(os.sep, '/') for p in globmod.glob(os.path.join(rh, e['glob'])))
                if e.get('letzte'):
                    kand = kand[-e['letzte']:]
            else:
                kand = [e['pfad']]
            for rel in kand:
                if rel in wo:
                    continue
                if not stuetze_pfad_ok(rel) and not os.path.lexists(os.path.join(rh, rel)):
                    continue   # gibt es gerade nicht: nicht gelistet (die App loescht ihre Kopie einer wert-/marke-Datei)
                r = stuetze_eine(rh, rel, e, i)
                if r is None:
                    verweigert += 1
                    continue
                b = r[0]
                wo[rel] = i
                summe += len(b)
                if len(dateien) >= STUETZE_N_MAX:
                    raise StuetzeFehler('mehr als %d Dateien' % STUETZE_N_MAX)
                if summe > STUETZE_SUMME_MAX:
                    raise StuetzeFehler('zusammen mehr als %d MB' % (STUETZE_SUMME_MAX // 1048576))
                dateien.append({'pfad': rel, 'art': e['art'], 'bytes': len(b), 'md5': hashlib.md5(b).hexdigest(), 'mtime': r[1]})
                if nur is not None and rel == nur:
                    inhalt = b
    except StuetzeFehler as x:
        return 503, {'fehler': 'Stuetze: %s' % x}, None
    except (OSError, ValueError, RuntimeError, RecursionError) as x:   # nie HTTP 500, nie ein Pfad im Grund
        return 503, {'fehler': 'Stuetze: Auflistung gescheitert (%s)' % type(x).__name__}, None
    return 200, {'fassung': STUETZE_FASSUNG, 'dateien': dateien, 'verweigert': verweigert, 'eintraege': len(E), '_wo': wo, '_E': E}, inhalt


def http_lies(url, zeit=5):
    with urllib.request.urlopen(url, timeout=zeit) as r:
        return r.status, json.loads(r.read().decode('utf-8'))


def pruefe(home):
    m = Motor(home, laut=True)
    try:
        text = m.crontab_lesen()
    except Exception as e:
        print('CRONTAB FEHL: %s' % e)
        print('PRUEFE FEHL')
        return 1
    if m.fuehrt_cfg:   # FUEHRT_V1: die Takte stehen in der Datei, die Crontab muss leer sein
        n = crontab_jobs(text)
        print('BETRIEB fuehrt . Crontab %d Takt-Zeilen (SOLL 0) . Takt-Liste %s' % (n, m.takte_pfad))
        try:
            text = m.takte_lesen()
        except Exception as e:
            print('TAKT-LISTE FEHL: %s' % e)
            print('PRUEFE FEHL')
            return 1
        if n:
            print('PRUEFE FEHL: Crontab hat Zeilen')
            return 1
    takte, fehler = takte_aus_crontab(text, home)
    print('CRONTAB %d Zeilen, %d Takte, md5 %s' % (len(text.splitlines()), len(takte), md5_text(text)[:8]))
    for f in fehler:
        print('  ' + f)
    jetzt = time.time()
    st = journal_starts(jetzt - 600, jetzt)
    if st is None:
        print('QUELLE journal: nicht lesbar')
    else:
        bek = {norm(t['befehl']) for t in takte}
        print('QUELLE journal: %d Starts in 10 min, davon %d aus dieser Crontab' % (len(st), sum(1 for s in st if norm(s[2]) in bek)))
    sl = m._syslog_live(jetzt - 600)
    print('QUELLE syslog: %s' % ('keine Datei' if sl is None else '%d Starts in 10 min' % len(sl)))
    for t in takte:
        b = ', '.join('%s %s' % (x['art'], x['pfad'].replace(home, '~')) for x in t['belege']) or 'keine Datei'
        n = naechster(t, dt.datetime.now())
        print('  %s %-17s %-28s naechster %s . Beleg: %s' % (t['id'], t['plan'], t['kurz'][:28], n.strftime('%d.%m. %H:%M') if n else '-', b))
    ok = bool(takte) and not fehler
    print('PRUEFE %s' % ('OK' if ok else 'FEHL'))
    return 0 if ok else 1


def gesund(home, warte):
    cfg = Motor(home).cfg
    url = 'http://127.0.0.1:%d/api/v1/zustand' % int(cfg.get('port', PORT_VORGABE))
    ende = time.time() + warte
    i = 0
    while True:
        i += 1
        try:
            code, d = http_lies(url)
            hs = d.get('herzschlag_alter_s')
            print('--- Versuch %d: HTTP %d . status %s . betrieb %s . scharf %s . Herzschlag %s s . Takte %s' % (
                i, code, d.get('status'), d.get('betrieb'), d.get('scharf'), hs, (d.get('crontab') or {}).get('zeilen')))
            if code == 200 and d.get('schnittstelle') == SCHNITTSTELLE and d.get('scharf') is False and hs is not None and hs < 180 \
                    and d.get('status') in ('OK', 'WARNUNG'):
                print('GESUND ok %s' % d.get('version'))
                return 0
        except Exception as e:
            print('--- Versuch %d: %s' % (i, e))
        if time.time() >= ende:
            print('GESUND FEHL')
            return 1
        time.sleep(3)


def nachlauf(home):
    rc = gesund(home, 0)
    if rc:
        print('NACHLAUF FEHL: Motor antwortet nicht')
        return 1
    cfg = Motor(home).cfg
    _c, d = http_lies('http://127.0.0.1:%d/api/v1/zustand' % int(cfg.get('port', PORT_VORGABE)))
    ll = d.get('leselauf') or {}
    print('Betrieb %s . Status %s (%s) . heute: gleich %s . fehlt %s . extra %s . ohne_beleg %s . Quelle %s' % (
        d.get('betrieb'), d.get('status'), d.get('grund'), ll.get('gleich'), ll.get('fehlt'), ll.get('extra'), ll.get('ohne_beleg'), ll.get('quelle')))
    if Motor(home).fuehrt_cfg:   # FUEHRT_V1: der Motor fuehrt, hat gestartet, und keine Warnung
        f = d.get('fuehrt') or {}
        print('fuehrt: gestartet seit Start %s . Crontab-Zeilen %s . laufen %s . haengt %s . zu spaet %s . gescheitert %s . rc nicht 0: %s' % (
            f.get('gestartet_seit_start'), f.get('crontab_zeilen'), f.get('laufen'), f.get('haengt'), f.get('zu_spaet_heute'),
            f.get('gescheitert_heute'), f.get('rc_nicht_0')))
        ok = d.get('betrieb') == 'fuehrt' and d.get('status') == 'OK' and (f.get('gestartet_seit_start') or 0) > 0 and ll.get('quelle') == 'motor'
        print('NACHLAUF %s' % ('OK' if ok else 'FEHL: der Motor fuehrt nicht ohne Warnung'))
        return 0 if ok else 1
    ok = (ll.get('gleich') or 0) > 0
    print('NACHLAUF %s' % ('OK' if ok else 'FEHL: noch kein Urteil gleich'))
    return 0 if ok else 1


def stuetze_pruefen(home, warte):
    """STUETZE_V1: fragt den laufenden Motor (127.0.0.1) bis zu warte Sekunden, bis er DIESE Fassung meldet und /api/v1/stuetze 200 mit
    Dateien und 0 verweigert liefert. Nur Zahlen. -> rc 0/1; letzte Zeile 'STUETZE OK ...' oder 'STUETZE FEHL ...'."""
    base = 'http://127.0.0.1:%d/api/v1/' % int(Motor(home).cfg.get('port', PORT_VORGABE))
    ende = time.time() + warte
    i, letzt = 0, '-'
    while True:
        i += 1
        try:
            _c, g = http_lies(base + 'gesund')
            if g.get('version') != VERSION:
                letzt = 'Motor meldet %s, erwartet %s' % (g.get('version'), VERSION)
            else:
                try:
                    c, d = http_lies(base + 'stuetze', zeit=30)
                except urllib.error.HTTPError as e:
                    c, d = e.code, {}
                    try:
                        d = json.loads(e.read().decode('utf-8'))
                    except Exception:   # noqa: BLE001
                        pass
                if c != 200:
                    letzt = 'GET /api/v1/stuetze HTTP %s (%s)' % (c, str(d.get('fehler'))[:120])
                else:
                    D = d.get('dateien') or []
                    arten = {a: sum(1 for x in D if x.get('art') == a) for a in STUETZE_ARTEN}
                    letzt = '%s . %d Dateien . %d Bytes . verweigert %s . %s' % (d.get('version'), len(D), sum(x.get('bytes', 0) for x in D),
                                                                              d.get('verweigert'), ' '.join('%s %d' % (a, arten[a]) for a in STUETZE_ARTEN))
                    if D and d.get('verweigert') == 0 and d.get('fassung') == STUETZE_FASSUNG:
                        print('--- Versuch %d: %s' % (i, letzt))
                        print('STUETZE OK %s' % letzt)
                        return 0
        except Exception as e:   # noqa: BLE001
            letzt = '%s: %s' % (type(e).__name__, str(e)[:120])
        print('--- Versuch %d: %s' % (i, letzt))
        if time.time() >= ende:
            print('STUETZE FEHL %s' % letzt)
            return 1
        time.sleep(3)


def mitschnitt_pruefen(home, warte):
    cfg = Motor(home).cfg
    url = 'http://127.0.0.1:%d/api/v1/mitschnitt' % int(cfg.get('port', PORT_VORGABE))
    ende = time.time() + warte
    i = 0
    while True:
        i += 1
        try:
            _c, d = http_lies(url)
            rs = d.get('reihen') or []
            print('--- Versuch %d: aktiv %s . %s . Reihen %d . fehlt %d . Platz %s B . Fehler %s' % (
                i, d.get('aktiv'), d.get('verbindung'), len(rs), len(d.get('fehlt') or []), d.get('platz_b'), (d.get('fehler') or {}).get('text')))
            if d.get('aktiv') and str(d.get('verbindung', '')).startswith('verbunden') and rs:
                for r in rs:
                    print('   %-40s %-34s %-4s Punkte heute %5s . letzter Wert %s %s . Alter %s s' % (
                        r.get('rolle'), r.get('entity_id'), r.get('takt'), r.get('punkte_heute'), r.get('letzter_wert'), r.get('letzte_einheit') or '',
                        r.get('alter_s')))
                for f in d.get('fehlt') or []:
                    print('   fehlt: %s' % f)
                null = [r.get('entity_id') for r in rs if not r.get('letzter_um')]
                print('   ohne Punkt seit dem Start: %d%s' % (len(null), (' (' + ', '.join(null) + ') -- gibt es die Entity in HA?') if null else ''))
                print('MITSCHNITT OK %d Reihen' % len(rs))
                return 0
        except Exception as e:
            print('--- Versuch %d: %s' % (i, e))
        if time.time() >= ende:
            print('MITSCHNITT FEHL')
            return 1
        time.sleep(5)


def bilanz(home, tage, heute=None):
    o = os.path.join(home, 'motor', 'lauf', 'leselauf')
    heute = heute or time.strftime('%Y%m%d')
    namen = sorted(f for f in (os.listdir(o) if os.path.isdir(o) else []) if re.match(r'^T_\d{8}\.json$', f) and f[2:10] < heute)
    namen = namen[-tage:]
    anders = 0
    for f in namen:
        with open(os.path.join(o, f), encoding='utf-8') as fh:
            z = json.load(fh)
        a = z.get('fehlt', 0) + z.get('extra', 0)
        anders += a
        print('%s gleich %d . fehlt %d . extra %d . ohne_beleg %d' % (f[2:10], z.get('gleich', 0), z.get('fehlt', 0), z.get('extra', 0), z.get('ohne_beleg', 0)))
        for jid, j in sorted(z.get('je_takt', {}).items()):
            if j.get('fehlt') or j.get('extra') or j.get('ohne_beleg'):
                print('   %s %-28s gleich %d fehlt %d extra %d ohne_beleg %d' % (jid, j.get('kurz'), j['gleich'], j['fehlt'], j['extra'], j['ohne_beleg']))
    if len(namen) < tage:
        print('BILANZ ZU WENIG: %d volle Tage von %d' % (len(namen), tage))
        return 1
    print('BILANZ %s' % ('GLEICH' if anders == 0 else 'ANDERS (%d)' % anders))
    return 0 if anders == 0 else 1


# ---------------------------------------------------------------- FUEHRT_V1: die Crontab abloesen (einmal, aus dem Buendel)
def _lauf_live(cmd, eingabe=None):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120, input=eingabe)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def uebernehmen(home, name, lauf=None, uhr=time.time, schlaf=time.sleep, dropin=DROPIN, zustand=None, warte_s=200):
    """Crontab sichern (~/motor/crontab_vor_NAME.txt) -> Takt-Liste ~/motor/takte.txt, systemd-Drop-in (KillMode=process, Restart=always),
    Dienst neu (startet jetzt nichts: die Crontab hat noch Zeilen), Crontab leeren (in Sekunde 5..40 einer Minute: cron hat die Minute
    schon gestartet, der Motor startet ab der naechsten), warten bis der Motor fuehrt. Ein zweiter Aufruf nach Erfolg tut nichts
    ausser pruefen. -> rc 0 / 1; letzte Zeile UEBERNEHMEN OK / FEHL."""
    lauf = lauf or _lauf_live
    ort = os.path.join(home, 'motor')
    if not re.match(r'^[a-z0-9_]{2,40}$', name or ''):
        print('UEBERNEHMEN FEHL: Name %r' % name)
        return 1
    cfg = Motor(home).cfg
    if str(cfg.get('betrieb')) != 'fuehrt':
        print('UEBERNEHMEN FEHL: motor.json traegt nicht "betrieb": "fuehrt"')
        return 1
    tk = os.path.join(ort, str(cfg.get('takte_datei', 'takte.txt')))
    sich = os.path.join(ort, 'crontab_vor_%s.txt' % name)

    def crontab():
        rc, o = lauf(['crontab', '-l'])
        if rc != 0 and 'no crontab for' in o:
            return ''
        if rc != 0:
            raise RuntimeError('crontab -l rc %s: %s' % (rc, o.strip()[:200]))
        return o

    def schreibe(p, text):
        with open(p + '.neu', 'w', encoding='utf-8') as f:
            f.write(text)
        os.replace(p + '.neu', p)

    try:
        text = crontab()
        n = crontab_jobs(text)
        if n:
            if os.path.isfile(sich) and open(sich, encoding='utf-8').read() != text:
                print('UEBERNEHMEN FEHL: %s gibt es schon mit anderem Inhalt -- nicht ueberschrieben' % sich)
                return 1
            if not os.path.isfile(sich):
                schreibe(sich, text)
            schreibe(tk, text)
            print('1) Crontab gesichert: %s (%d Takte, md5 %s), Takt-Liste %s gleich' % (sich, n, md5_text(text)[:8], tk))
        else:
            try:
                tt = open(tk, encoding='utf-8').read()
            except OSError:
                tt = ''
            if not crontab_jobs(tt):
                print('UEBERNEHMEN FEHL: Crontab leer und keine Takt-Liste -- nichts zu uebernehmen')
                return 1
            print('1) Crontab schon leer, Takt-Liste da (%d Takte) -- nur pruefen' % crontab_jobs(tt))
        alt = open(dropin, encoding='utf-8').read() if os.path.isfile(dropin) else None
        if alt != DROPIN_TEXT:
            os.makedirs(os.path.dirname(dropin), exist_ok=True)
            schreibe(dropin, DROPIN_TEXT)
            for c in (['systemctl', 'daemon-reload'], ['systemctl', 'restart', 'motor']):
                rc, o = lauf(c)
                if rc != 0:
                    print('UEBERNEHMEN FEHL: %s rc %s: %s' % (' '.join(c), rc, o.strip()[:200]))
                    return 1
            print('2) Drop-in %s, Dienst neu gestartet' % dropin)
        else:
            rc, o = lauf(['systemctl', 'restart', 'motor'])
            if rc != 0:
                print('UEBERNEHMEN FEHL: systemctl restart motor rc %s: %s' % (rc, o.strip()[:200]))
                return 1
            print('2) Drop-in steht schon, Dienst neu gestartet')
        if n:
            for _ in range(130):    # Sekunde 5..40 einer Minute abwarten
                sek = uhr() % 60
                if 5 <= sek <= 40:
                    break
                schlaf(0.5)
            leer = os.path.join(ort, 'crontab_leer.txt')
            schreibe(leer, LEER_TEXT)
            rc, o = lauf(['crontab', leer])
            if rc != 0:
                print('UEBERNEHMEN FEHL: crontab %s rc %s: %s' % (leer, rc, o.strip()[:200]))
                return 1
            os.makedirs(os.path.join(ort, 'lauf'), exist_ok=True)
            schreibe(os.path.join(ort, 'lauf', LEER_MARKE), '%.3f\n' % uhr())   # ab hier startet cron keine Minute mehr
            n2 = crontab_jobs(crontab())
            if n2:
                print('UEBERNEHMEN FEHL: Crontab hat nach dem Leeren noch %d Zeilen' % n2)
                return 1
            print('3) Crontab geleert um %s (Sekunde %d)' % (jetzt_iso(uhr()), int(uhr() % 60)))
        zustand = zustand or (lambda: http_lies('http://127.0.0.1:%d/api/v1/zustand' % int(cfg.get('port', PORT_VORGABE)))[1])
        ende = uhr() + warte_s
        d = {}
        while True:
            try:
                d = zustand()
                ll = d.get('leselauf') or {}
                gs = (d.get('fuehrt') or {}).get('gestartet_seit_start') or 0
                if d.get('version') == VERSION and d.get('betrieb') == 'fuehrt' and ll.get('quelle') == 'motor' and gs > 0:
                    print('4) Motor fuehrt: %s (gestartet seit dem Neustart %s)' % (d.get('grund'), gs))
                    print('UEBERNEHMEN OK')
                    return 0
            except Exception as e:
                d = {'fehler': str(e)[:200]}
            if uhr() >= ende:
                break
            schlaf(3)
        print('UEBERNEHMEN FEHL: Motor fuehrt nicht nach %d s (%s)' % (warte_s, {k: d.get(k) for k in ('version', 'betrieb', 'status', 'grund', 'fehler')}))
        return 1
    except Exception as e:
        print('UEBERNEHMEN FEHL: %s' % e)
        return 1


# ---------------------------------------------------------------- Selbsttest
CRONTAB_TEST = """# Kommentar
MAILTO=""
*/5 * * * * /root/wp/bin/python /root/poll_guard.py >> /root/poll_guard.log 2>&1; echo $? > ~/puls/poll_guard
0-59/15 * * * *  ~/wp/bin/python ~/byd_manager.py --scharf --cron >> ~/byd_manager/cron.log 2>&1
7-14,22-29,37-44,52-59 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/takt/takt.py --abweichung >> ~/takt/cron.log 2>&1
27,47 * * * * . ~/.wp_env && ~/wp/bin/python -u -B ~/kaelte_voraus.py --apply > /dev/null 2>> ~/kaelte_voraus.log
40 2 * * * nice -n 10 /root/wp/bin/python -B /root/lernen.py --nacht --cron >> /root/lernen/cron.log 2>&1; echo $? > ~/puls/lernen
* * * * * flock -w 55 ~/takt/ecoflow.lock ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron --live >> ~/ecoflow_ost_manager/cron.log 2>&1; echo $? > ~/puls/ecoflow_live
0 3 1 * 1 /bin/true
@reboot /bin/echo hallo
@daily /usr/bin/ohne_beleg
5/20 1 * * * /bin/schritt
"""


def selbsttest():
    ok = []

    def ck(b, t):
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))

    tmp = tempfile.mkdtemp(prefix='motor_selbsttest_')
    try:
        home = os.path.join(tmp, 'home')
        os.makedirs(os.path.join(home, 'motor'))
        # 1 Felder
        ck(feld('*/15', 0) == {0, 15, 30, 45} and feld('0-59/15', 0) == {0, 15, 30, 45}, 'Feld */15 und 0-59/15')
        ck(feld('7-14,22-29', 0) == set(range(7, 15)) | set(range(22, 30)), 'Feld Liste aus Bereichen')
        ck(feld('5/20', 0) == {5, 25, 45}, 'Feld a/n = a-max/n (vixie)')
        ck(feld('7', 4) == {0} and feld('mon-fri', 4) == {1, 2, 3, 4, 5} and feld('jan,dec', 3) == {1, 12}, 'Wochentag 7 = 0, Namen')
        for falsch in ('60', '*/0', '5-3', 'x'):
            try:
                feld(falsch, 0)
                ck(False, 'Feld %r muss werfen' % falsch)
            except ValueError:
                ck(True, 'Feld %r wirft' % falsch)
        # 2 Zeilen
        takte, fehl = takte_aus_crontab(CRONTAB_TEST + 'kaputt zeile\n', home)
        ck(len(takte) == 10 and len(fehl) == 1 and 'Zeile 13' in fehl[0], 'Crontab: 10 Takte, Kommentar/Umgebung uebersprungen, kaputte Zeile kostet nur sich (%d, %s)' % (len(takte), fehl))
        k = {t['kurz']: t for t in takte}
        ck(set(k) >= {'poll_guard', 'byd_manager', 'takt --abweichung', 'kaelte_voraus', 'lernen --nacht', 'ecoflow_ost_manager --live'}, 'kurz: %s' % sorted(k))
        pg = k['poll_guard']['belege']
        ck(pg == [{'art': 'puls', 'pfad': os.path.join(home, 'puls/poll_guard')}, {'art': 'log', 'pfad': '/root/poll_guard.log'}], 'Belege poll_guard: Puls zuerst, Log, ~ aufgeloest')
        ck(k['kaelte_voraus']['belege'] == [{'art': 'log', 'pfad': os.path.join(home, 'kaelte_voraus.log')}], 'Belege kaelte_voraus: /dev/null nie, 2>> ja')
        ck(k['byd_manager']['befehl'].startswith('~/wp/bin/python') and k['byd_manager']['plan'] == '0-59/15 * * * *', 'Befehl ohne fuehrende Leerzeichen, Plan')
        ck(k['/bin/echo']['nie'] and naechster(k['/bin/echo'], dt.datetime(2026, 11, 24)) is None, '@reboot: nie im Plan')
        # 3 trifft / naechster
        d = dt.datetime
        ab = k['takt --abweichung']
        ck(trifft(ab, d(2026, 11, 24, 10, 7)) and not trifft(ab, d(2026, 11, 24, 10, 15)), 'trifft Liste')
        tr = [t for t in takte if t['befehl'] == '/bin/true'][0]
        ck(trifft(tr, d(2026, 12, 1, 3, 0)) and trifft(tr, d(2026, 11, 30, 3, 0)) and not trifft(tr, d(2026, 11, 29, 3, 0)),
           'Tag im Monat ODER Wochentag, wenn beide gesetzt (1.12. Di, 30.11. Mo, nicht 29.11. So)')
        ln = k['lernen --nacht']
        ck(naechster(ln, d(2026, 11, 24, 2, 40)) == d(2026, 11, 25, 2, 40) and naechster(ln, d(2026, 11, 24, 2, 39)) == d(2026, 11, 24, 2, 40), 'naechster: strikt danach')
        dl = [t for t in takte if t['plan'] == '@daily'][0]
        ck(naechster(dl, d(2026, 11, 24, 5)) == d(2026, 11, 25, 0, 0) and dl['belege'] == [], '@daily, ohne Beleg')
        # 4 Motor mit Journal-Attrappe, Uhr-Attrappe
        uhr = [time.mktime(d(2026, 11, 24, 10, 6, 30).timetuple())]
        journal = []
        mt = {}
        m = Motor(home, crontab=lambda: CRONTAB_TEST, journal=lambda seit, bis=None: [x for x in journal if x[0] >= seit],
                  syslog=lambda seit: None, uhr=lambda: uhr[0], mtime=lambda p: mt.get(p), port=0, bind='127.0.0.1')
        m.start_pruefen()
        ck(m.neustart is None and os.path.isfile(os.path.join(home, 'motor/lauf/ereignisse.log')), 'erster Start: kein Neustart, Normalzustand protokolliert')
        m.runde()
        ck(m.offen == {} and m.quelle is None, 'erste Runde: laufende Minute nicht erwartet; Journal lesbar, aber leer -> noch keine Quelle')
        t0 = time.mktime(d(2026, 11, 24, 10, 7).timetuple())
        bef = {t['kurz']: t['befehl'] for t in takte}
        # 10:07 erwartet: abweichung, ecoflow --live; cron startet abweichung und ecoflow, dazu byd (extra) und fremd
        journal += [(t0 + 0.4, 'root', bef['takt --abweichung']), (t0 + 0.5, 'root', '  ' + bef['ecoflow_ost_manager --live'] + ' '),
                    (t0 + 0.6, 'root', bef['byd_manager']), (t0 + 0.7, 'root', '/usr/sbin/fremd')]
        uhr[0] = t0 + 30
        m.runde()
        ck(sorted(t['id'] for t in m.offen.get(int(t0), [])) == sorted([k['takt --abweichung']['id'], k['ecoflow_ost_manager --live']['id']]), 'wuerde starten 10:07: abweichung + ecoflow live')
        ck(not m.urteile, 'vor T+150 s kein Urteil')
        # 10:08 cron startet nur abweichung (ecoflow live fehlt)
        journal += [(t0 + 60.3, 'root', bef['takt --abweichung'])]
        uhr[0] = t0 + 60 + 160
        aus = m.runde()
        u7 = [u for u in aus if u['t'] == jetzt_iso(t0)]
        ck(sorted((u['kurz'], u['urteil']) for u in u7) == [('byd_manager', 'extra'), ('ecoflow_ost_manager --live', 'gleich'), ('takt --abweichung', 'gleich')],
           '10:07: zwei gleich (Leerraum egal), byd extra, fremder Start nicht gezaehlt: %s' % sorted((u['kurz'], u['urteil']) for u in u7))
        u8 = [u for u in aus if u['t'] == jetzt_iso(t0 + 60)]
        ck(sorted((u['kurz'], u['urteil']) for u in u8) == [('ecoflow_ost_manager --live', 'fehlt'), ('takt --abweichung', 'gleich')], '10:08: ecoflow live fehlt')
        ck(m.extra_fremd == 1, 'fremder Befehl nur gezaehlt')
        z = m.zustand()
        ck(z['status'] == 'WARNUNG' and z['leselauf']['gleich'] == 3 and z['leselauf']['fehlt'] == 1 and z['leselauf']['extra'] == 1 and z['scharf'] is False,
           'Zustand WARNUNG, Zaehler 3/1/1, scharf false')
        lz = open(os.path.join(home, 'motor/lauf/leselauf/L_20261124.jsonl')).read().splitlines()
        ck(len(lz) == 5 and all(json.loads(x)['wuerde'] in ('starten', None) for x in lz), 'Leselauf-Datei: 5 Zeilen "wuerde starten" mit Urteil')
        tj = json.load(open(os.path.join(home, 'motor/lauf/leselauf/T_20261124.json')))
        ck(tj['je_takt'][k['ecoflow_ost_manager --live']['id']]['fehlt'] == 1, 'Tagesbilanz je Takt')
        ck(json.load(open(os.path.join(home, 'motor/lauf/takte.json')))['crontab_md5'] == md5_text(CRONTAB_TEST), 'Takt-Liste als Datei mit md5 der Crontab')
        # 5 HTTP
        port = m.http_start()
        base = 'http://127.0.0.1:%d' % port
        c, g = http_lies(base + '/api/v1/gesund')
        ck(c == 200 and g['ok'] and g['schnittstelle'] == 1, 'GET /gesund')
        c, zz = http_lies(base + '/api/v1/zustand')
        ck(c == 200 and zz['leselauf']['fehlt'] == 1 and zz['betrieb'] == 'leselauf', 'GET /zustand')
        c, tt = http_lies(base + '/api/v1/takte')
        ck(c == 200 and len(tt['takte']) == 10 and all('_m' not in t for t in tt['takte']), 'GET /takte ohne interne Felder')
        c, ll = http_lies(base + '/api/v1/laeufe?n=3')
        ck(c == 200 and len(ll['laeufe']) == 3, 'GET /laeufe?n=3')
        c, al = http_lies(base + '/api/v1/alter')
        ck(c == 200 and al['je_takt'][k['takt --abweichung']['id']]['letzter_lauf_um'] is not None, 'GET /alter')
        # PLAN_ANZEIGE_V1: /api/v1/plan liefert die Datei von zeitstrahl.py aus; fehlt, kaputt, nicht ok, alt -> ok false mit Grund
        c, pl = http_lies(base + '/api/v1/plan')
        ck(c == 200 and pl['schnittstelle'] == 1 and pl['ok'] is False and 'Noch kein Plan' in pl['grund'], 'GET /plan ohne Datei -> ok false, Grund')
        os.makedirs(os.path.join(home, 'zeitstrahl'), exist_ok=True)
        pp = os.path.join(home, PLAN_ANZEIGE)
        def pl_datei(**k_):
            d_ = dict({'schnittstelle': 1, 'fassung': PLAN_FASSUNG, 'ok': True, 'um': '2026-11-24T10:06+01:00', 'geschrieben': jetzt_iso(m.uhr() - 60),
                       'reihen': [{'name': 'pv', 'einheit': 'kW', 'art': 'flaeche', 'punkte': [[1, 2.0]]}], 'absicht': []}, **k_)
            with open(pp, 'w') as f_:
                json.dump(d_, f_)
        pl_datei()
        c, pl = http_lies(base + '/api/v1/plan')
        ck(c == 200 and pl['ok'] is True and pl['schnittstelle'] == 1 and pl['um'] == '2026-11-24T10:06+01:00' and pl['reihen'][0]['punkte'] == [[1, 2.0]],
           'GET /plan -> die Datei mit Schnittstelle 1, um = Plan-Stand')
        pl_datei(geschrieben=jetzt_iso(m.uhr() - PLAN_ALTER_MAX_S - 60))
        ck(http_lies(base + '/api/v1/plan')[1]['ok'] is False, 'GET /plan: Datei aelter als 2 h -> ok false')
        pl_datei(ok=False, grund='Zeitstrahl: FEHLER x')
        ck(http_lies(base + '/api/v1/plan')[1]['grund'] == 'Zeitstrahl: FEHLER x', 'GET /plan: Datei sagt ok false -> ihr Grund')
        pl_datei(fassung='X')
        ck(http_lies(base + '/api/v1/plan')[1]['ok'] is False, 'GET /plan: fremde Fassung -> ok false')
        with open(pp, 'w') as f_:
            f_.write('{kaputt')
        ck('nicht lesbar' in http_lies(base + '/api/v1/plan')[1]['grund'], 'GET /plan: kaputte Datei -> nicht lesbar')
        pl_datei(reihen=None)
        ck(http_lies(base + '/api/v1/plan')[1]['ok'] is False, 'GET /plan: ohne Reihen -> ok false')
        os.unlink(pp)
        # WAECHTER_KANAL_V1: /api/v1/waechter liefert die Datei von waechter.py aus; fehlt, kaputt, fremd, alt, zu gross -> ok false mit Grund
        c, wa = http_lies(base + '/api/v1/waechter')
        ck(c == 200 and wa['schnittstelle'] == 1 and wa['version'] == VERSION and wa['ok'] is False and 'noch kein Lauf' in wa['grund'], 'GET /waechter ohne Datei -> ok false, Grund')
        wp_ = os.path.join(home, WAECHTER_DATEI)

        def wa_datei(**k_):
            d_ = dict({'fassung': WAECHTER_FASSUNG, 'ok': True, 'grund': None, 'gerechnet_um': jetzt_iso(m.uhr() - 120), 'version': 'X', 'um': 'Y',
                       'zahlen': {'regeln': 67, 'anders': 0}, 'regeln': {'sg_ready': {'befund': 'nein', 'vergleich': 'gleich'}}}, **k_)
            with open(wp_, 'w') as f_:
                json.dump(d_, f_)
        wa_datei()
        c, wa = http_lies(base + '/api/v1/waechter')
        ck(c == 200 and wa['ok'] is True and wa['alter_s'] == 120 and wa['zahlen']['regeln'] == 67 and wa['regeln']['sg_ready']['vergleich'] == 'gleich'
           and wa['version'] == VERSION and wa['um'] == jetzt_iso(m.uhr()) and wa['fassung'] == WAECHTER_FASSUNG, 'GET /waechter -> die Datei mit alter_s, version/um des Motors')
        wa_datei(gerechnet_um=jetzt_iso(m.uhr() - WAECHTER_ALTER_MAX_S - 60))
        wa = http_lies(base + '/api/v1/waechter')[1]
        ck(wa['ok'] is False and 'steht' in wa['grund'] and wa['alter_s'] == WAECHTER_ALTER_MAX_S + 60 and 'regeln' not in wa, 'GET /waechter: Datei aelter als 15 min -> ok false, Alter, ohne Inhalt')
        wa_datei(gerechnet_um=jetzt_iso(m.uhr() - WAECHTER_ALTER_MAX_S))
        ck(http_lies(base + '/api/v1/waechter')[1]['ok'] is True, 'GET /waechter: genau 15 min -> noch ok')
        wa_datei(ok=False, grund='HA nicht lesbar (OSError)')
        wa = http_lies(base + '/api/v1/waechter')[1]
        ck(wa['ok'] is False and wa['grund'] == 'HA nicht lesbar (OSError)', 'GET /waechter: Datei sagt ok false -> ihr Grund')
        wa_datei(fassung='WAECHTER_V0')
        ck('unbekannter Form' in http_lies(base + '/api/v1/waechter')[1]['grund'], 'GET /waechter: fremde Fassung -> ok false')
        wa_datei(gerechnet_um='gestern')
        ck('ohne Zeitstempel' in http_lies(base + '/api/v1/waechter')[1]['grund'], 'GET /waechter: ohne echten Zeitstempel -> ok false')
        with open(wp_, 'w') as f_:
            f_.write('{kaputt')
        ck('nicht lesbar' in http_lies(base + '/api/v1/waechter')[1]['grund'], 'GET /waechter: kaputte Datei -> nicht lesbar')
        with open(wp_, 'w') as f_:
            f_.write(' ' * (WAECHTER_MAX_BYTES + 1))
        ck('zu gro' in http_lies(base + '/api/v1/waechter')[1]['grund'], 'GET /waechter: Datei ueber 2 MiB -> ok false')
        try:
            urllib.request.urlopen(urllib.request.Request(base + '/api/v1/waechter', data=b'{}', method='POST'), timeout=5)
            ck(False, 'POST /waechter -> 404')
        except urllib.error.HTTPError as e:
            ck(e.code == 404, 'POST /waechter -> %d (kein Schreibpfad)' % e.code)
        os.unlink(wp_)
        for pfad, soll in (('/api/v1/nix', 404), ('/api/v1/laeufe?n=x', 400)):
            try:
                http_lies(base + pfad)
                ck(False, '%s -> %d' % (pfad, soll))
            except urllib.error.HTTPError as e:
                ck(e.code == soll, '%s -> %d' % (pfad, e.code))
        try:
            urllib.request.urlopen(urllib.request.Request(base + '/api/v1/zustand', data=b'{}', method='POST'), timeout=5)
            ck(False, 'POST auf einen GET-Pfad -> 404')
        except urllib.error.HTTPError as e:
            ck(e.code == 404, 'POST auf einen GET-Pfad -> %d (SCHREIBWEG_V1: nur drei POST-Pfade)' % e.code)
        try:   # SCHREIBWEG_V1: andere Methoden bleiben 405
            urllib.request.urlopen(urllib.request.Request(base + '/api/v1/zustand', data=b'{}', method='PUT'), timeout=5)
            ck(False, 'PUT -> 405')
        except urllib.error.HTTPError as e:
            ck(e.code == 405, 'PUT -> %d' % e.code)
        # LAN-Pruefung
        class F:
            pass
        h = m.server.RequestHandlerClass.__new__(m.server.RequestHandlerClass)
        erg = []
        # BEREINIGT_V1: Beispiel-Adressen (RFC 5737) gelten fuer Python als privat wie ein LAN; oeffentlich bleibt der DNS von Google
        for adr in ('8.8.8.8', '192.0.2.13', '127.0.0.1', '::ffff:8.8.8.8', '198.51.100.3', '2001:4860:4860::8888'):
            h.client_address = (adr, 1)
            erg.append(h._lan())
        ck(erg == [False, True, True, False, True, False], 'nur LAN: %s' % erg)
        m.server.shutdown()
        # 6 Datei-Quelle (ohne Journal)
        home2 = os.path.join(tmp, 'home2')
        os.makedirs(os.path.join(home2, 'motor'))
        uhr2 = [time.mktime(d(2026, 11, 24, 2, 39, 10).timetuple())]
        m2 = Motor(home2, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: None, syslog=lambda s: None, uhr=lambda: uhr2[0],
                   mtime=lambda p: mt.get(p), port=0, bind='127.0.0.1')
        m2.runde()
        ta = time.mktime(d(2026, 11, 24, 2, 40).timetuple())
        uhr2[0] = ta + 20
        m2.runde()
        pl = os.path.join(home2, 'puls/poll_guard')
        mt[pl] = ta + 3                     # poll_guard 02:40 laeuft
        mt[os.path.join(home2, 'puls/lernen')] = ta + 1500   # lernen braucht 25 min
        mt[os.path.join(home2, 'puls/ecoflow_live')] = ta + 4000   # Puls weit hinter dem Fenster -> zaehlt nicht
        uhr2[0] = ta + 5 * 60 + 63
        aus2 = m2.runde()
        pgu = [u for u in aus2 if u['kurz'] == 'poll_guard']
        ck(len(pgu) == 1 and pgu[0]['urteil'] == 'gleich' and pgu[0]['quelle'] == 'puls' and m2.quelle == 'dateien', 'ohne Journal: poll_guard 02:40 gleich ueber Puls')
        ecs = [u for u in aus2 if u['kurz'] == 'ecoflow_ost_manager --live']
        ck(ecs and all(u['urteil'] == 'fehlt' for u in ecs), 'ecoflow live: Puls nur hinter dem Fenster -> fehlt (%d)' % len(ecs))
        ab2 = [u for u in aus2 if u['kurz'] == 'takt --abweichung']
        ck(not ab2 or all(u['urteil'] == 'ohne_beleg' for u in ab2), 'nur Log, still -> ohne_beleg, nie fehlt')
        ck(not [u for u in aus2 if u['kurz'] == 'lernen --nacht'], 'lernen: Fenster bis zum naechsten Start (1 h) noch offen')
        uhr2[0] = ta + 3600 + 63
        aus3 = m2.runde()
        lu = [u for u in aus3 if u['kurz'] == 'lernen --nacht']
        ck(len(lu) == 1 and lu[0]['urteil'] == 'gleich', 'lernen 02:40 gleich ueber Puls nach 25 min')
        # 7 Neustart nach Absturz / nach Stopp
        m2.zustand_schreiben()           # laeuft true, pid = dieser Prozess -> fremde pid simulieren
        zp = os.path.join(home2, 'motor/lauf/zustand.json')
        zd = json.load(open(zp))
        zd['pid'] = 999999999
        json.dump(zd, open(zp, 'w'))
        m3 = Motor(home2, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: None, syslog=lambda s: None, uhr=lambda: uhr2[0], port=0, bind='127.0.0.1')
        m3.start_pruefen()
        ck(m3.neustart and m3.neustart['grund'] == 'nach Absturz' and m3.fehler, 'laeuft=true ohne Prozess -> Neustart nach Absturz, Fehler vermerkt')
        m3.runde()
        ck(m3.zustand()['status'] in ('WARNUNG',) , 'Absturz in der letzten Stunde -> WARNUNG (%s)' % m3.zustand()['status'])
        b_, m3.betrieb = m3.betrieb, 'fuehrt'   # so laeuft er im Haus; sonst steht hier der Vergleich mit cron
        g_, m3.betrieb = m3.zustand()['grund'], b_
        ck(re.fullmatch(r'nach einer Unterbrechung um \d\d:\d\d Uhr neu gestartet', g_) is not None, 'NEUSTART_UHR_V1: so steht es im Zustand des Motors (%s)' % g_)
        ck(unterbrochen_text('2026-12-24T21:31:09+01:00') == 'nach einer Unterbrechung um 21:31 Uhr neu gestartet', 'NEUSTART_UHR_V1: der Satz auf der Seite nennt die Uhrzeit, nicht den rohen Zeitstempel')
        zd['laeuft'] = False
        json.dump(zd, open(zp, 'w'))
        m4 = Motor(home2, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: None, syslog=lambda s: None, uhr=lambda: uhr2[0], port=0, bind='127.0.0.1')
        m4.start_pruefen()
        ck(m4.neustart['grund'] == 'nach Stopp' and not m4.fehler, 'sauber gestoppt -> nach Stopp, kein Fehler')
        zd['pid'] = os.getpid() + 0
        zd['laeuft'] = True
        json.dump(zd, open(zp, 'w'))
        m5 = Motor(home2, crontab=lambda: CRONTAB_TEST, uhr=lambda: uhr2[0], port=0, bind='127.0.0.1')
        try:
            m5.start_pruefen()
            ck(True, 'eigene pid zaehlt nicht als fremder Motor')
        except RuntimeError:
            ck(False, 'eigene pid zaehlt nicht als fremder Motor')
        zd['pid'] = 1      # pid 1 lebt immer, ist aber kein Motor -> wiederverwendete pid, Start erlaubt
        json.dump(zd, open(zp, 'w'))
        try:
            Motor(home2, crontab=lambda: CRONTAB_TEST, uhr=lambda: uhr2[0], port=0, bind='127.0.0.1').start_pruefen()
            ck(True, 'lebende pid ohne motor.py --dienst -> Start erlaubt')
        except RuntimeError:
            ck(False, 'lebende pid ohne motor.py --dienst -> Start erlaubt')
        schein = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)', os.path.join(tmp, 'motor.py'), '--dienst'])
        try:
            for _ in range(200):   # SCHEIN_DA_V1: gleich nach dem Start ist /proc/<pid>/cmdline kurz leer, unter Last war der Selbsttest dann zufaellig rot
                with open('/proc/%d/cmdline' % schein.pid, 'rb') as f_:
                    if b'--dienst' in f_.read():
                        break
                time.sleep(0.01)
            zd['pid'] = schein.pid
            json.dump(zd, open(zp, 'w'))
            Motor(home2, crontab=lambda: CRONTAB_TEST, uhr=lambda: uhr2[0], port=0, bind='127.0.0.1').start_pruefen()
            ck(False, 'lebender motor.py --dienst -> Start verweigert')
        except RuntimeError as e:
            ck('anderer Motor' in str(e), 'lebender motor.py --dienst -> Start verweigert')
        finally:
            schein.kill()
            schein.wait()
        # 8 Crontab unlesbar -> FEHLER, alte Takte bleiben
        def kaputt():
            raise RuntimeError('no crontab for root')
        m2.crontab_lesen = kaputt
        m2.runde()
        z2 = m2.zustand()
        ck(z2['status'] == 'FEHLER' and 'Crontab unlesbar' in z2['grund'] and len(m2.takte) == 10, 'Crontab unlesbar -> FEHLER, Takte bleiben')
        # 9 Herzschlag alt -> FEHLER
        st_ = []   # STARTET_GERADE_V1
        for s_ in (5, 180, 181):
            m4.gestartet = uhr2[0] - s_
            st_.append((m4.zustand()['status'], m4.zustand()['grund']))
        ck(m4.herzschlag is None and st_[:2] == [('OK', 'startet gerade')] * 2 and st_[2][0] == 'FEHLER' and 'Hauptschleife steht' in st_[2][1], 'STARTET_GERADE_V1 ohne Umlauf: 180 s lang startet er, dann FEHLER (%s)' % st_)
        m4.herzschlag = uhr2[0] - 400
        ck(m4.zustand()['status'] == 'FEHLER', 'Herzschlag > 180 s -> FEHLER')
        # 10 syslog-Zeilen
        sl = syslog_starts('2026-11-24T10:07:01.123456+01:00 influxdb CRON[123]: (root) CMD (/bin/x --a)\n'
                           'Nov 24 10:07:01 influxdb CRON[124]: (root) CMD (/bin/y)\nNov 24 10:07:01 influxdb other: nix\n', 2026)
        ck(len(sl) == 2 and sl[0][2] == '/bin/x --a' and sl[1][2] == '/bin/y' and abs(sl[0][0] - sl[1][0] - 0.123456) < 1e-3, 'syslog ISO und klassisch')
        # 11 Journal-JSON
        class R:
            returncode = 0
            stdout = '\n'.join([json.dumps({'MESSAGE': '(root) CMD (/bin/a)', '__REALTIME_TIMESTAMP': '1763975221000000'}),
                                json.dumps({'MESSAGE': list(b'(root) CMD (/bin/b)'), '__REALTIME_TIMESTAMP': '1763975222000000'}),
                                json.dumps({'MESSAGE': 'pam_unix(cron:session): session opened', '__REALTIME_TIMESTAMP': '1763975223000000'}), 'kein json'])
        js = journal_starts(0, lauf=lambda *a, **kw: R())
        ck([x[2] for x in js] == ['/bin/a', '/bin/b'] and js[0][0] == 1763975221.0, 'journal: Text und Bytes, Rauschen ignoriert')
        class R2:
            returncode = 1
            stdout = ''
        ck(journal_starts(0, lauf=lambda *a, **kw: R2()) is None and journal_starts(0, lauf=lambda *a, **kw: (_ for _ in ()).throw(OSError('x'))) is None, 'journal fehlt -> None')
        # 12 Aufraeumen: Vortag gzip, alt weg
        o = os.path.join(home, 'motor/lauf/leselauf')
        open(os.path.join(o, 'L_20261001.jsonl'), 'w').write('{}\n')
        open(os.path.join(o, 'T_20261001.json'), 'w').write('{}')
        m.tag = None
        m.aufraeumen(time.mktime(d(2026, 11, 25, 0, 5).timetuple()))
        da = sorted(os.listdir(o))
        ck('L_20261124.jsonl.gz' in da and 'L_20261124.jsonl' not in da and 'L_20261001.jsonl' not in da and 'T_20261001.json' not in da and 'T_20261124.json' in da,
           'Aufraeumen: Vortag gepackt, > 30 Tage weg: %s' % da)
        # 13 Bilanz
        for tag, f_ in (('20261121', 0), ('20261122', 0), ('20261123', 2)):
            json.dump({'gleich': 100, 'fehlt': f_, 'extra': 0, 'ohne_beleg': 3, 'je_takt': {}}, open(os.path.join(o, 'T_%s.json' % tag), 'w'))
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rb = bilanz(home, 3, heute='20261124')
        ck(rb == 1 and 'BILANZ ANDERS (2)' in buf.getvalue(), 'Bilanz: ein Tag mit fehlt -> ANDERS')
        # 13b Nachbesserungen Zweitpruefer e1612a
        # (1) Neustart mitten am Tag fuehrt die Tagesbilanz weiter
        m9 = Motor(home, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: None, syslog=lambda s: None,
                   uhr=lambda: time.mktime(d(2026, 11, 24, 12, 0).timetuple()), port=0, bind='127.0.0.1')
        m9.start_pruefen()
        ck(m9.zaehl.get('20261124', {}).get('fehlt') == 1 and m9.zaehl['20261124']['gleich'] == 3, 'Neustart: Tagesbilanz aus T_<tag>.json weitergefuehrt')
        # (2) Urteil fuer einen schon gepackten Tag haengt an das gz an
        m9.urteile_schreiben([m9._urteil(time.mktime(d(2026, 11, 24, 23, 59).timetuple()), takte[0], 'gleich', 'journal', 1.0)])
        gzp = os.path.join(o, 'L_20261124.jsonl.gz')
        ck(not os.path.exists(os.path.join(o, 'L_20261124.jsonl')) and gzip.open(gzp).read().count(b'\n') == 6, 'spaetes Urteil: an das gz angehaengt (6 Zeilen)')
        open(os.path.join(o, 'L_20261124.jsonl'), 'w').write('{"x": 1}\n')
        m9.tag = None
        m9.aufraeumen(time.mktime(d(2026, 11, 25, 0, 5).timetuple()))
        ck(gzip.open(gzp).read().count(b'\n') == 7, 'Packen haengt an, ueberschreibt nie (7 Zeilen)')
        # (4) Minutenjob ohne Journal: der Puls wird ueberschrieben, bevor das Fenster zu ist -> gemerkte Schreibzeiten, jede nur einmal
        hm = os.path.join(tmp, 'hm')
        os.makedirs(os.path.join(hm, 'motor'))
        ec_zeile = [z for z in CRONTAB_TEST.splitlines() if '--live' in z][0] + '\n'
        um = [time.mktime(d(2026, 11, 24, 3, 0, 30).timetuple())]
        mtm = {}
        mm = Motor(hm, crontab=lambda: ec_zeile, journal=lambda s_, b=None: None, syslog=lambda s_: None, uhr=lambda: um[0], mtime=lambda p_: mtm.get(p_),
                   port=0, bind='127.0.0.1')
        mm.runde()
        pz = os.path.join(hm, 'puls/ecoflow_live')
        t3 = time.mktime(d(2026, 11, 24, 3, 0).timetuple())
        laeufe_m = {1, 2, 3, 5, 6}    # 03:04 laeuft nicht, ab 03:07 keiner mehr
        urt = []
        for k_ in range(1, 9):
            if k_ - 1 in laeufe_m:
                mtm[pz] = t3 + (k_ - 1) * 60 + 1     # der Lauf der Vorminute schrieb seinen Puls nach 1 s
            um[0] = t3 + k_ * 60 + 2
            urt += [(u['t'][11:16], u['urteil']) for u in mm.runde()]
        bis6 = [x for x in urt if x[0] <= '03:06']
        ck(sorted(bis6) == [('03:01', 'gleich'), ('03:02', 'gleich'), ('03:03', 'gleich'), ('03:04', 'gleich'), ('03:05', 'gleich'), ('03:06', 'fehlt')],
           'Minutenjob ohne Journal: 5 Laeufe fuer 6 Erwartungen -> genau ein fehlt (%s)' % sorted(bis6))
        # (3) gewaehlte Quelle einmal unlesbar -> warten, erst nach 10 Runden Dateien
        hj = os.path.join(tmp, 'hj')
        os.makedirs(os.path.join(hj, 'motor'))
        uj = [time.mktime(d(2026, 11, 24, 10, 0, 30).timetuple())]
        jq = [[(uj[0] + 40, 'root', bef['takt --abweichung'])]]
        mj = Motor(hj, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: jq[0], syslog=lambda s_: None, uhr=lambda: uj[0], port=0, bind='127.0.0.1')
        mj.runde()
        uj[0] += 60
        mj.runde()
        jq[0] = None
        uj[0] += 60
        mj.runde()
        q1 = mj.quelle
        for _ in range(10):
            uj[0] += 60
            mj.runde()
        ck(q1 == 'journal' and mj.quelle == 'dateien' and any('unlesbar' in f['text'] for f in mj.fehler), 'Journal einmal unlesbar -> bleibt, nach 10 Runden Dateien')
        # (5) syslog liefert jede Zeile nur einmal: Starts nach "bis" bleiben im Puffer
        hs = os.path.join(tmp, 'hs')
        os.makedirs(os.path.join(hs, 'motor'))
        us = [time.mktime(d(2026, 11, 24, 10, 6, 30).timetuple())]
        neu_zeilen = []

        def sl_einmal(seit):
            x = list(neu_zeilen)
            del neu_zeilen[:]
            return x
        msl = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: None, syslog=sl_einmal, uhr=lambda: us[0], port=0, bind='127.0.0.1')
        msl.runde()
        t7 = time.mktime(d(2026, 11, 24, 10, 7).timetuple())
        neu_zeilen += [(t7 + 0.3, 'root', bef['takt --abweichung']), (t7 + 0.4, 'root', bef['ecoflow_ost_manager --live'])]
        us[0] = t7 + 20
        msl.runde()
        neu_zeilen += [(t7 + 60.3, 'root', bef['takt --abweichung']), (t7 + 60.4, 'root', bef['ecoflow_ost_manager --live'])]
        us[0] = t7 + 60 + 20
        msl.runde()
        us[0] = t7 + 60 + 160
        a_sl = msl.runde()
        ck(msl.quelle == 'syslog' and sorted(u['urteil'] for u in a_sl) == ['gleich'] * 4, 'syslog: einmal gelieferte Starts gepuffert, 4 x gleich (%s)' % [u['urteil'] for u in a_sl])
        # (6) Plan einer Zeile aendert sich vor dem Urteil: die Erwartung bleibt, kein extra
        ct = [CRONTAB_TEST]
        hc = os.path.join(tmp, 'hc')
        os.makedirs(os.path.join(hc, 'motor'))
        uc = [time.mktime(d(2026, 11, 24, 10, 4, 30).timetuple())]
        jc = []
        mc = Motor(hc, crontab=lambda: ct[0], journal=lambda s_, b=None: list(jc), syslog=lambda s_: None, uhr=lambda: uc[0], port=0, bind='127.0.0.1')
        mc.runde()
        t5 = time.mktime(d(2026, 11, 24, 10, 5).timetuple())
        pgb = bef['poll_guard']
        jc.append((t5 + 0.5, 'root', pgb))
        uc[0] = t5 + 20
        mc.runde()
        ct[0] = CRONTAB_TEST.replace('*/5 * * * * /root/wp/bin/python /root/poll_guard.py', '*/10 * * * * /root/wp/bin/python /root/poll_guard.py')
        uc[0] = t5 + 200
        a_c = [u for u in mc.runde() if u['kurz'] == 'poll_guard']
        ck([u['urteil'] for u in a_c] == ['gleich'], 'Plan geaendert vor dem Urteil: Erwartung bleibt, gleich statt extra (%s)' % [u['urteil'] for u in a_c])
        # 14 Dienst: SIGTERM -> Normalzustand, laeuft false, rc 0
        home3 = os.path.join(tmp, 'home3')
        os.makedirs(os.path.join(home3, 'motor'))
        json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(home3, 'motor/motor.json'), 'w'))
        m6 = Motor(home3, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: [], syslog=lambda s: None)
        ck(m6.port == 0 and m6.bind == '127.0.0.1', 'motor.json: port und bind')
        th = threading.Thread(target=lambda: setattr(m6, 'rc', m6.dienst()))
        th.start()
        for _ in range(50):
            if m6.herzschlag:
                break
            time.sleep(0.1)
        m6.stop.set()
        th.join(10)
        zf = json.load(open(os.path.join(home3, 'motor/lauf/zustand.json')))
        ev = open(os.path.join(home3, 'motor/lauf/ereignisse.log')).read()
        ck(not th.is_alive() and m6.rc == 0 and zf['laeuft'] is False and zf['status'] == 'GESTOPPT' and 'Stopp: Normalzustand' in ev,
           'Stopp: Normalzustand, laeuft false, GESTOPPT, rc 0')
        # 15 Runde mit Ausnahme: fuenf in Folge -> rc 1
        home4 = os.path.join(tmp, 'home4')
        os.makedirs(os.path.join(home4, 'motor'))
        json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(home4, 'motor/motor.json'), 'w'))
        m7 = Motor(home4, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: [], syslog=lambda s: None)
        m7.runde = lambda: (_ for _ in ()).throw(ValueError('kaputt'))
        runden7 = []
        m7._warten = lambda s: (runden7.append(1), m7.stop.set() if len(runden7) > 20 else None)
        rc7 = m7.dienst()
        zf7 = json.load(open(os.path.join(home4, 'motor/lauf/zustand.json')))
        ck(rc7 == 1 and len(runden7) == 4 and zf7['laeuft'] is True and zf7['status'] == 'FEHLER' and len(m7.fehler) >= 5, 'fuenf Runden mit Ausnahme -> rc 1, laeuft bleibt true (= Absturz beim naechsten Start)')
        # 16 MOTOR_V2: Mitschnitt -- Selbsttest des Moduls, Start nur mit Schalter, ein kaputtes Modul kostet nur den Mitschnitt
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mitschnitt as ms
        ms.selbsttest(ck, tmp)
        home5 = os.path.join(tmp, 'home5')
        os.makedirs(os.path.join(home5, 'motor'))
        m8 = Motor(home5, crontab=lambda: CRONTAB_TEST, journal=lambda s, b=None: [], syslog=lambda s: None, port=0, bind='127.0.0.1')
        ck(m8.mitschnitt_start() is False and m8.mitschnitt is None and m8.zustand()['mitschnitt'] == {'aktiv': False}, 'ohne Schalter kein Mitschnitt')
        m8.cfg['mitschnitt'] = True
        alt_ms = ms.Mitschnitt
        ms.Mitschnitt = lambda *a, **kw: (_ for _ in ()).throw(ImportError('kaputt'))
        try:
            ck(m8.mitschnitt_start() is False and m8.mitschnitt is None and any('Mitschnitt startet nicht' in f['text'] for f in m8.fehler),
               'kaputter Mitschnitt: Motor laeuft weiter, Fehler vermerkt')
        finally:
            ms.Mitschnitt = alt_ms
        m8.mitschnitt = ms.Mitschnitt(home5, anlage=ms._Anlage([], {'haus.grundlast_kw': 'sensor.l'}, {}), uhr=time.time, zugang=lambda: ('http://x', 'k'))
        m8.mitschnitt.getrennt_seit = time.time() - 700
        m8.herzschlag = time.time()
        m8.crontab['md5'] = 'x'
        zs = m8.zustand()
        ck(zs['status'] == 'WARNUNG' and 'ohne Verbindung' in zs['grund'] and zs['mitschnitt']['aktiv'] is True, 'Mitschnitt > 10 min getrennt -> WARNUNG im Motor')
        selbsttest_fuehrt(ck, tmp, d)
        selbsttest_schreibweg(ck, tmp)   # SCHREIBWEG_V1
        selbsttest_staende(ck, tmp)   # SELBSTTEST_GERAETE_V1, LERNZUSTAND_V1
        selbsttest_evcc_stand(ck, tmp)   # EVCC_STAND_V1
        selbsttest_geraete_app(ck, tmp)   # GERAETE_APP_V1
        selbsttest_gen24_felder(ck, tmp)   # GEN24_FELDER_V1
        selbsttest_stuetze(ck, tmp)   # STUETZE_V1
        selbsttest_marker(ck, tmp)   # MARKER_V1
        selbsttest_geraete_zustand(ck, tmp)   # GERAETE_ZUSTAND_V1, GERAETE_SCHARF_V1 (MOTOR_V13)
        selbsttest_probe(ck, tmp)   # PROBE_V1 (MOTOR_V15)
        selbsttest_v16(ck, tmp)   # MOTOR_V16: STANDORT_APP_V1, STELLWEG_TEST_APP_V1, ANMELDUNG_V1, KLARTEXT_ZUSTAND_V1, Gleich-Probe
        selbsttest_uebernahme(ck, tmp)   # MOTOR_V20: UEBERNAHME_APP_V1
        selbsttest_zugang(ck, tmp)   # ZUGANG_APP_V1
    except Exception:
        ck(False, 'Ausnahme im Selbsttest: %s' % traceback.format_exc(limit=4).strip().replace(chr(10), ' | ')[-600:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n = sum(ok)
    print('SELBSTTEST %d ok / %d FEHL' % (n, len(ok) - n))
    return 0 if all(ok) else 1


def selbsttest_fuehrt(ck, tmp, d):
    """17 FUEHRT_V1 -- der Motor startet die Takte (Attrappen fuer Start, Crontab, Uhr; ein echter Start mit /bin/sh)."""
    hf = os.path.join(tmp, 'hf')
    os.makedirs(os.path.join(hf, 'motor'))
    json.dump({'port': 0, 'bind': '127.0.0.1', 'betrieb': 'fuehrt'}, open(os.path.join(hf, 'motor/motor.json'), 'w'))
    open(os.path.join(hf, 'motor/takte.txt'), 'w').write(CRONTAB_TEST)

    class P:                       # Attrappe eines Prozesses
        def __init__(self, t):
            self.t, self.rc = t, None

        def poll(self):
            return self.rc
    gest = []

    def starter(t, home):
        p = P(t)
        gest.append(p)
        return p
    ct = ['']
    uf = [time.mktime(d(2026, 11, 29, 10, 6, 30).timetuple())]
    mf = Motor(hf, crontab=lambda: ct[0], journal=lambda s_, b=None: [], syslog=lambda s_: None, uhr=lambda: uf[0], port=0, bind='127.0.0.1',
               starter=starter)
    mf.start_pruefen()
    mf.runde()
    ck(mf.betrieb == 'fuehrt' and len(mf.takte) == 10 and not gest and mf.crontab['quelle'] == 'motor/takte.txt',
       'fuehrt: Takte aus ~/motor/takte.txt, Crontab leer, laufende Minute nicht gestartet (%s, %d)' % (mf.betrieb, len(gest)))
    t7 = time.mktime(d(2026, 11, 29, 10, 7).timetuple())
    uf[0] = t7 + 2
    a7 = mf.runde()
    k7 = sorted(p.t['kurz'] for p in gest)
    ck(k7 == ['ecoflow_ost_manager --live', 'takt --abweichung'] and sorted(u['urteil'] for u in a7) == ['gleich', 'gleich'] and all(u['quelle'] == 'motor' for u in a7),
       '10:07 gestartet: abweichung + ecoflow live, Urteil gleich, Quelle motor (%s)' % k7)
    z = mf.zustand()
    ck(z['betrieb'] == 'fuehrt' and z['status'] == 'OK' and z['leselauf']['quelle'] == 'motor' and z['leselauf']['gleich'] == 2 and z['scharf'] is False
       and z['fuehrt']['laufen'] == 2 and z['fuehrt']['crontab_zeilen'] == 0, 'Zustand fuehrt OK, 2 laufen, scharf false (%s)' % z['grund'])
    # 10:08: ecoflow live laeuft noch -> ausgelassen; abweichung fertig -> neu gestartet
    for p in gest:
        if p.t['kurz'] == 'takt --abweichung':
            p.rc = 0
    uf[0] = t7 + 62
    a8 = mf.runde()
    u8 = sorted((u['kurz'], u['urteil'], u['quelle']) for u in a8)
    ck(u8 == [('ecoflow_ost_manager --live', 'fehlt', 'motor: laeuft noch'), ('takt --abweichung', 'gleich', 'motor')],
       '10:08: laeuft noch -> ausgelassen (fehlt), fertiger Takt startet wieder (%s)' % u8)
    ck(mf.zustand()['status'] == 'OK', 'einmal ausgelassen: noch keine Warnung')
    for k_ in (2, 3):
        for p in gest:
            if p.t['kurz'] == 'takt --abweichung':
                p.rc = 0
        uf[0] = t7 + k_ * 60 + 2
        mf.runde()
    z = mf.zustand()
    ck(z['status'] == 'WARNUNG' and 'ecoflow_ost_manager --live' in z['grund'] and z['fuehrt']['haengt'] == ['ecoflow_ost_manager --live'],
       'dreimal in Folge laeuft noch -> WARNUNG haengt (%s)' % z['grund'])
    for p in gest:
        p.rc = 0 if p.t['kurz'] != 'ecoflow_ost_manager --live' else 3
    uf[0] = t7 + 4 * 60 + 2
    mf.runde()
    z = mf.zustand()
    ck(z['status'] == 'OK' and not z['fuehrt']['haengt'] and z['fuehrt']['rc_nicht_0'] == ['ecoflow_ost_manager --live rc 3'],
       'wieder gestartet -> Warnung weg; rc nicht 0 nur angezeigt (%s)' % z['fuehrt']['rc_nicht_0'])
    # Runde kommt spaet: Minute > 120 s alt wird nicht mehr gestartet
    n0 = len(gest)
    for p in gest:
        p.rc = 0
    uf[0] = t7 + 7 * 60 + 30         # 10:14:30, letzte Runde 10:11:02 -> 10:12 (150 s alt) zu spaet, 10:13, 10:14 starten
    a_s = mf.runde()
    sp = sorted((u['t'][11:16], u['quelle']) for u in a_s if u['kurz'] == 'ecoflow_ost_manager --live')
    ck(sp == [('10:12', 'motor: zu spaet'), ('10:13', 'motor'), ('10:14', 'motor: laeuft noch')] and mf.zustand()['status'] == 'WARNUNG',
       'Runde spaet: 10:12 (150 s) nicht mehr gestartet, 10:13 ja, 10:14 laeuft der von 10:13 noch, WARNUNG (%s)' % sp)
    # Crontab hat wieder Zeilen -> der Motor startet nichts, vergleicht wie im Leselauf
    ct[0] = CRONTAB_TEST
    n1 = len(gest)
    for p in gest:
        p.rc = 0
    uf[0] = t7 + 8 * 60 + 2
    mf.runde()
    z = mf.zustand()
    ck(len(gest) == n1 and mf.betrieb == 'leselauf' and z['status'] == 'WARNUNG' and 'Crontab hat 10 Zeilen' in z['grund'] and z['betrieb'] == 'leselauf'
       and mf.offen, 'Crontab mit Zeilen -> nichts gestartet, Leselauf mit Erwartungen, WARNUNG (%s)' % z['grund'])
    ct[0] = '# nur Kommentar\nMAILTO=""\n'
    uf[0] = t7 + 9 * 60 + 2
    mf.runde()
    ck(len(gest) == n1 and mf.betrieb == 'fuehrt' and mf.fuehrt_ab == uf[0], 'Crontab wieder leer (nur Kommentar und Umgebung) -> der Motor fuehrt; die laufende Minute gehoert cron')
    for p in gest:
        p.rc = 0
    uf[0] = t7 + 9 * 60 + 32
    uf[0] = t7 + 9 * 60 + 62
    mf.runde()
    ck(len(gest) > n1, '... ab der naechsten Minute startet der Motor wieder')
    # Crontab unlesbar: der letzte Stand gilt; nie gelesen -> nichts starten, FEHLER
    def kaputt():
        raise RuntimeError('crontab: kaputt')
    mf.crontab_lesen = kaputt
    for p in gest:
        p.rc = 0
    n2 = len(gest)
    uf[0] = t7 + 11 * 60 + 2
    mf.runde()
    ck(len(gest) > n2 and mf.betrieb == 'fuehrt' and mf.cron_fehler, 'Crontab einmal unlesbar: der letzte Stand (leer) gilt, der Motor startet weiter')
    hn = os.path.join(tmp, 'hn')
    os.makedirs(os.path.join(hn, 'motor'))
    json.dump({'port': 0, 'bind': '127.0.0.1', 'betrieb': 'fuehrt'}, open(os.path.join(hn, 'motor/motor.json'), 'w'))
    open(os.path.join(hn, 'motor/takte.txt'), 'w').write(CRONTAB_TEST)
    gn = []
    un = [time.mktime(d(2026, 11, 29, 10, 6, 30).timetuple())]
    mn = Motor(hn, crontab=kaputt, uhr=lambda: un[0], journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
               starter=lambda t, h: gn.append(t) or P(t))
    mn.runde()
    un[0] = t7 + 2
    mn.runde()
    zn = mn.zustand()
    ck(not gn and mn.betrieb == 'leselauf' and zn['status'] == 'FEHLER' and 'startet nichts' in zn['grund'], 'Crontab nie gelesen -> nichts gestartet, FEHLER (%s)' % zn['grund'])
    # Takt-Liste unlesbar -> FEHLER, nichts gestartet
    mn.crontab_lesen = lambda: ''
    mn.takte_lesen = lambda: (_ for _ in ()).throw(OSError('weg'))
    un[0] = t7 + 62
    mn.runde()
    ck(not gn and mn.zustand()['status'] == 'FEHLER' and mn.betrieb == 'leselauf', 'Takt-Liste unlesbar -> FEHLER, nichts gestartet')
    # ohne fuehrt in motor.json: wie V2 (Crontab fuehrt, Leselauf), auch bei leerer Crontab
    hl = os.path.join(tmp, 'hl')
    os.makedirs(os.path.join(hl, 'motor'))
    gl = []
    ul = [t7 - 28]
    ml = Motor(hl, crontab=lambda: '', uhr=lambda: ul[0], journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
               starter=lambda t, h: gl.append(t) or P(t))
    ml.runde()
    ul[0] = t7 + 62
    ml.runde()
    ck(not gl and ml.betrieb == 'leselauf' and 'fuehrt' not in ml.zustand(), 'ohne "betrieb": "fuehrt" startet der Motor nie (wie V2)')
    # % und Umgebungszeilen wie cron
    ck(prozent('echo a\\%b%zeile1%zeile2') == ('echo a%b', 'zeile1\nzeile2\n') and prozent('/bin/x --y') == ('/bin/x --y', None), '%% wie cron')
    tz, _f = takte_aus_crontab('A=1\n* * * * * /bin/a\nB="zwei"\n* * * * * /bin/b\n', hf)
    ck(tz[0]['env'] == {'A': '1'} and tz[1]['env'] == {'A': '1', 'B': 'zwei'} and crontab_jobs('A=1\n# x\n\n') == 0 and crontab_jobs('kaputt\n') == 1,
       'Umgebungszeilen gelten fuer die Zeilen danach; Zaehlen ohne Kommentar/Umgebung, kaputte Zeile zaehlt')
    loc = os.path.join(tmp, 'locale')
    open(loc, 'w').write('# x\nLANG="de_DE.UTF-8"\nFOO=bar\n')
    os.environ['MOTOR_PROBE_UMGEBUNG'] = 'aus dem Motor'
    try:
        ev = cron_umgebung(hf, {'B': 'zwei'}, dateien=(loc,))
    finally:
        del os.environ['MOTOR_PROBE_UMGEBUNG']
    ck(ev.get('LANG') == 'de_DE.UTF-8' and 'FOO' not in ev and ev['HOME'] == hf and ev['SHELL'] == '/bin/sh' and ev['PATH'] == '/usr/bin:/bin' and ev['B'] == 'zwei'
       and 'MOTOR_PROBE_UMGEBUNG' not in ev, 'Umgebung wie cron: HOME, SHELL, PATH, Sprache, Zeilen der Liste; nichts aus dem Motor')
    # echter Start: /bin/sh im Heimordner, Umgebung, Eingabe, eigene Sitzung, Ausgabe verworfen
    aus = os.path.join(tmp, 'aus.txt')
    p = starte_takt({'befehl': 'pwd > %s; echo "$HOME $SHELL $PATH $X" >> %s; cat >> %s; ps -o sid= -p $$ >> %s; echo laut%%eingabe' % (aus, aus, aus, aus),
                     'env': {'X': 'x1'}}, hf)
    rc = p.wait(20)
    zl = open(aus).read().split('\n')
    ck(rc == 0 and zl[0] == hf and zl[1] == '%s /bin/sh /usr/bin:/bin x1' % hf and zl[2] == 'eingabe' and int(zl[3].strip() or 0) == p.pid,
       'echter Start: Heimordner, Umgebung, Eingabe nach %%, eigene Sitzung (%s)' % zl[:4])
    # uebernehmen mit Attrappen: sichern, Drop-in, neu starten, leeren in Sekunde 5..40, warten bis fuehrt
    hu = os.path.join(tmp, 'hu')
    os.makedirs(os.path.join(hu, 'motor'))
    json.dump({'port': 0, 'bind': '127.0.0.1', 'betrieb': 'fuehrt'}, open(os.path.join(hu, 'motor/motor.json'), 'w'))
    st = {'ct': CRONTAB_TEST, 'cmds': []}

    def lauf(cmd, eingabe=None):
        st['cmds'].append(' '.join(cmd))
        if cmd == ['crontab', '-l']:
            return (0, st['ct']) if st['ct'] is not None else (1, 'no crontab for root')
        if cmd[0] == 'crontab':
            st['ct'] = open(cmd[1]).read()
            st['um'] = uu[0]
            return 0, ''
        return 0, ''
    uu = [time.mktime(d(2026, 11, 29, 10, 6, 52).timetuple())]

    def schlaf(x):
        uu[0] += x
    zs = [{'version': VERSION, 'betrieb': 'leselauf', 'leselauf': {'quelle': 'journal', 'gleich': 0}}]

    def zust():
        if st['ct'] is not None and crontab_jobs(st['ct']) == 0 and uu[0] > st.get('um', 1e18) + 70:
            return {'version': VERSION, 'betrieb': 'fuehrt', 'grund': 'x', 'leselauf': {'quelle': 'motor', 'gleich': 4}, 'fuehrt': {'gestartet_seit_start': 4}}
        return zs[0]
    di = os.path.join(tmp, 'dropin', 'fuehrt.conf')
    import io
    import contextlib
    b1 = io.StringIO()
    with contextlib.redirect_stdout(b1):
        r1 = uebernehmen(hu, 'e2912b', lauf=lauf, uhr=lambda: uu[0], schlaf=schlaf, dropin=di, zustand=zust)
    sek = int(st.get('um', 0) % 60)
    ck(r1 == 0 and 'UEBERNEHMEN OK' in b1.getvalue() and open(os.path.join(hu, 'motor/crontab_vor_e2912b.txt')).read() == CRONTAB_TEST
       and open(os.path.join(hu, 'motor/takte.txt')).read() == CRONTAB_TEST and open(di).read() == DROPIN_TEXT and crontab_jobs(st['ct']) == 0
       and 5 <= sek <= 40 and st['cmds'].index('systemctl restart motor') < st['cmds'].index('crontab %s' % os.path.join(hu, 'motor/crontab_leer.txt')),
       'uebernehmen: gesichert, Takt-Liste = Crontab, Drop-in, Neustart vor dem Leeren, geleert in Sekunde %d, Motor fuehrt' % sek)
    b2 = io.StringIO()
    with contextlib.redirect_stdout(b2):
        r2 = uebernehmen(hu, 'e2912b', lauf=lauf, uhr=lambda: uu[0], schlaf=schlaf, dropin=di, zustand=zust)
    ck(r2 == 0 and 'nur pruefen' in b2.getvalue() and open(os.path.join(hu, 'motor/crontab_vor_e2912b.txt')).read() == CRONTAB_TEST,
       'uebernehmen zweimal: nur pruefen, die Sicherung bleibt die echte Crontab')
    st['ct'] = CRONTAB_TEST.replace('*/5 * * * * /root', '*/10 * * * * /root')
    b3 = io.StringIO()
    with contextlib.redirect_stdout(b3):
        r3 = uebernehmen(hu, 'e2912b', lauf=lauf, uhr=lambda: uu[0], schlaf=schlaf, dropin=di, zustand=zust)
    ck(r3 == 1 and 'anderem Inhalt' in b3.getvalue(), 'uebernehmen: Sicherung mit anderem Inhalt wird nie ueberschrieben')
    json.dump({'port': 0, 'betrieb': 'leselauf'}, open(os.path.join(hu, 'motor/motor.json'), 'w'))
    b4 = io.StringIO()
    with contextlib.redirect_stdout(b4):
        r4 = uebernehmen(hu, 'e2912b', lauf=lauf, uhr=lambda: uu[0], schlaf=schlaf, dropin=di, zustand=zust)
    ck(r4 == 1 and 'nicht "betrieb": "fuehrt"' in b4.getvalue(), 'uebernehmen ohne fuehrt in motor.json: verweigert')
    json.dump({'port': 0, 'betrieb': 'fuehrt'}, open(os.path.join(hu, 'motor/motor.json'), 'w'))
    st['ct'] = CRONTAB_TEST
    hz = os.path.join(tmp, 'hz')
    os.makedirs(os.path.join(hz, 'motor'))
    json.dump({'port': 0, 'betrieb': 'fuehrt'}, open(os.path.join(hz, 'motor/motor.json'), 'w'))
    b5 = io.StringIO()
    with contextlib.redirect_stdout(b5):
        r5 = uebernehmen(hz, 'e2912b', lauf=lauf, uhr=lambda: uu[0], schlaf=schlaf, dropin=os.path.join(tmp, 'd5.conf'), zustand=lambda: zs[0], warte_s=20)
    ck(r5 == 1 and 'fuehrt nicht nach 20 s' in b5.getvalue(), 'uebernehmen: Motor fuehrt nicht -> FEHL (der Rueckbau von ein stellt die Crontab her)')
    ck(os.path.isfile(os.path.join(hz, 'motor/lauf', LEER_MARKE)) and abs(float(open(os.path.join(hz, 'motor/lauf', LEER_MARKE)).read()) - st['um']) < 1,
       'uebernehmen: Marke mit dem Augenblick des Leerens')
    selbsttest_wechsel(ck, tmp, d, P)


def selbsttest_wechsel(ck, tmp, d, P):
    """17b (Zweitpruefer e2912b): Wechsel cron -> Motor ohne Doppelstart, Zeitumstellung wie vixie-cron, gescheiterter Start, Zaehler seit Start."""
    def neu(name, ct, uhr, starter, takte=CRONTAB_TEST):
        h = os.path.join(tmp, name)
        os.makedirs(os.path.join(h, 'motor/lauf'))
        json.dump({'port': 0, 'bind': '127.0.0.1', 'betrieb': 'fuehrt'}, open(os.path.join(h, 'motor/motor.json'), 'w'))
        open(os.path.join(h, 'motor/takte.txt'), 'w').write(takte)
        return h, Motor(h, crontab=lambda: ct[0], journal=lambda s_, b=None: [], syslog=lambda s_: None, uhr=lambda: uhr[0], port=0, bind='127.0.0.1',
                        starter=starter)
    # (a) mit Marke: geleert 10:06:05, Runde 10:06:06 -> 10:06 gehoert cron, 10:07 startet der Motor
    g = []
    ct, u = [CRONTAB_TEST], [time.mktime(d(2026, 11, 29, 10, 5, 2).timetuple())]
    h, m = neu('hw1', ct, u, lambda t, hm: g.append((u[0], t['kurz'])) or P(t))
    m.runde()
    t6 = time.mktime(d(2026, 11, 29, 10, 6).timetuple())
    ct[0] = '# leer\n'
    open(os.path.join(h, 'motor/lauf', LEER_MARKE), 'w').write('%.3f\n' % (t6 + 5))
    u[0] = t6 + 6
    m.runde()
    n6 = len(g)
    u[0] = t6 + 62
    m.runde()
    ck(n6 == 0 and len(g) > 0 and all(x[0] >= t6 + 62 for x in g) and m.fuehrt_ab == t6 + 5,
       'Wechsel mit Marke: die Minute des Leerens startet der Motor nicht (cron hatte sie), die naechste schon (%d, %d)' % (n6, len(g)))
    # (b) ohne Marke, Runde 75 s spaet: weder 10:06 noch 10:07 doppelt
    g2 = []
    ct2, u2 = [CRONTAB_TEST], [time.mktime(d(2026, 11, 29, 10, 5, 2).timetuple())]
    h2, m2 = neu('hw2', ct2, u2, lambda t, hm: g2.append(t['kurz']) or P(t))
    m2.runde()
    ct2[0] = ''
    u2[0] = t6 + 60 + 15          # 10:07:15, die Runde von 10:06:02 fiel aus
    m2.runde()
    ck(not g2 and m2.betrieb == 'fuehrt' and m2.fuehrt_ab == u2[0], 'Wechsel ohne Marke, Runde spaet: 10:06 und 10:07 startet der Motor nicht (gehoeren cron)')
    u2[0] = t6 + 120 + 2
    m2.runde()
    ck(g2 and 'takt --abweichung' in g2, '... 10:08 startet der Motor (%s)' % sorted(set(g2)))
    # (c) Zeitumstellung: feste Takte einmal je Wanduhr-Minute, uebersprungene im Fruehjahr sofort; * folgt der echten Zeit
    def dst(name, a, b):
        gs = []
        tk = '40 2 * * * /bin/fest\n*/30 * * * * /bin/stern\n'
        ct3, u3 = [''], [a]
        h3, m3 = neu(name, ct3, u3, lambda t, hm: gs.append((time.strftime('%H:%M %Z', time.localtime(u3[0])), t['kurz'])) or P(t), takte=tk)
        for p_ in m3.prozesse.values():
            pass
        m3.runde()
        while u3[0] < b:
            u3[0] += 60
            for ps in m3.prozesse.values():
                for p_, _t in ps:
                    p_.rc = 0
            m3.runde()
        return gs
    alt_tz = os.environ.get('TZ')
    os.environ['TZ'] = 'Europe/Berlin'
    time.tzset()
    try:
        fr = dst('hd1', time.mktime((2027, 3, 28, 1, 0, 2, 0, 0, -1)), time.mktime((2027, 3, 28, 4, 1, 2, 0, 0, -1)))
        he = dst('hd2', time.mktime((2027, 10, 31, 1, 0, 2, 0, 0, -1)), time.mktime((2027, 10, 31, 4, 1, 2, 0, 0, -1)))
    finally:
        if alt_tz is None:
            del os.environ['TZ']
        else:
            os.environ['TZ'] = alt_tz
        time.tzset()
    ffest = [x for x in fr if x[1] == '/bin/fest']
    hfest = [x for x in he if x[1] == '/bin/fest']
    hstern = [x for x in he if x[1] == '/bin/stern']
    ck(len(ffest) == 1 and ffest[0][0].startswith('03:00') and len(hfest) == 1 and len(hstern) == 8,
       'Zeitumstellung: fest 02:40 im Fruehjahr einmal um 03:00 %s, im Herbst einmal %s; */30 im Herbst nach echter Zeit 8 Starts (%d)' % (ffest, hfest, len(hstern)))
    # (d) gescheiterter Start -> WARNUNG; Zaehler seit Start statt Tageszahl
    u4 = [time.mktime(d(2026, 11, 29, 10, 6, 30).timetuple())]
    h4, m4 = neu('hsf', [''], u4, lambda t, hm: (_ for _ in ()).throw(OSError('kein sh')))
    m4.zaehl['20261129'] = {'gleich': 2500, 'fehlt': 0, 'extra': 0, 'ohne_beleg': 0, 'je_takt': {}, 'abweichungen': []}
    m4.runde()
    z4 = m4.zustand()
    ck(z4['status'] == 'OK' and z4['leselauf']['gleich'] == 2500 and z4['fuehrt']['gestartet_seit_start'] == 0,
       'nach Neustart: Tageszahl aus der Datei, gestartet seit Start 0 (das prueft die Abnahme)')
    u4[0] = time.mktime(d(2026, 11, 29, 10, 7, 2).timetuple())
    m4.runde()
    z4 = m4.zustand()
    ck(z4['status'] == 'WARNUNG' and 'gescheitert' in z4['grund'] and z4['fuehrt']['gescheitert_heute'] == 2, 'Start scheitert -> WARNUNG (%s)' % z4['grund'])


def _st_roh(url, methode='GET', daten=None):   # STUETZE_V1: -> (code, Kopf-dict, Bytes); ein HTTP-Fehler ist eine Antwort
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=daten, method=methode), timeout=30) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def selbsttest_stuetze(ck, tmp):
    """STUETZE_V1 (MOTOR_V9): der lesende Stuetzen-Weg an einem Wegwerf-HOME -- ohne Datei 404, Verzeichnis = Abruf = Datei, jede Verbotsklasse
    einzeln, Grenzen, ende_zeilen, letzte, kaputte Standort-Datei 503, Zustand, kein Schreibpfad"""
    from urllib.parse import quote
    hs = os.path.join(tmp, 'hs_stuetze')
    draussen = os.path.join(tmp, 'draussen_stuetze')
    os.makedirs(os.path.join(hs, 'motor'))
    os.makedirs(draussen)
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(_AnlageAttrappe(os.path.join(hs, 'anlage')), _TreiberAttrappe))
    base = 'http://127.0.0.1:%d/api/v1/' % m.http_start()
    SJ = os.path.join(hs, 'motor', STUETZE_DATEI)

    def schreibe(rel, b):
        p_ = os.path.join(hs, rel)
        os.makedirs(os.path.dirname(p_), exist_ok=True)
        with open(p_, 'wb') as f_:
            f_.write(b)
        return b

    def liste(E, fassung=STUETZE_FASSUNG):
        with open(SJ, 'w') as f_:
            json.dump({'fassung': fassung, 'eintraege': E}, f_)

    def verz():
        c_, h_, b_ = _st_roh(base + 'stuetze')
        return c_, json.loads(b_.decode('utf-8'))

    def hole(rel):
        return _st_roh(base + 'stuetze/datei?pfad=' + quote(rel, safe=''))

    try:
        # ohne Standort-Datei: der Weg ist aus
        c, d = verz()
        ck(c == 404 and d['fehler'] == 'keine Stuetze' and d['schnittstelle'] == 1, 'Stuetze ohne ~/motor/stuetze.json -> 404 keine Stuetze')
        schreibe('a.py', b'print(1)\n')
        ck(hole('a.py')[0] == 404, 'Stuetze ohne Standort-Datei: Abruf -> 404')
        zs = m.zustand()['stuetze']
        ck(zs['an'] is False and zs['eintraege'] == 0 and 'keine Standort-Datei' in zs['grund'], 'Zustand stuetze ohne Datei: an false, Grund')
        # Verzeichnis und Abruf
        T = {'a.py': schreibe('a.py', b'# code a\nprint(1)\n'), 'teile/v9/x1.py': schreibe('teile/v9/x1.py', b'X = 1\n'),
             'teile/v9/x2.py': schreibe('teile/v9/x2.py', b'X = 2\n')}
        schreibe('teile/v9/notiz.md', b'kein code\n')
        log = b'ts,wert\n' + b''.join(b'2026-12-03T10:%02d:00,%d\n' % (i, i) for i in range(10))
        schreibe('mgr/log.csv', log)
        for i in range(5):
            schreibe('v/plan_2026120%d_1006.json' % (i + 1), json.dumps({'i': i}).encode())
        schreibe('mgr/LEISTUNG_OK', b'')
        E0 = [{'pfad': 'a.py', 'art': 'code'}, {'glob': 'teile/v9/*.py', 'art': 'code'}, {'pfad': 'mgr/log.csv', 'art': 'wert', 'ende_zeilen': 3},
              {'glob': 'v/plan_*.json', 'art': 'saat', 'letzte': 2}, {'pfad': 'mgr/LEISTUNG_OK', 'art': 'marke'}, {'pfad': 'gibt_es_nicht.json', 'art': 'wert'}]
        liste(E0)
        c, d = verz()
        soll_log = b'ts,wert\n' + b''.join(b'2026-12-03T10:%02d:00,%d\n' % (i, i) for i in (7, 8, 9))
        soll = dict(T, **{'mgr/log.csv': soll_log, 'v/plan_20261204_1006.json': json.dumps({'i': 3}).encode(),
                          'v/plan_20261205_1006.json': json.dumps({'i': 4}).encode(), 'mgr/LEISTUNG_OK': b''})
        P = {x['pfad']: x for x in d.get('dateien', [])}
        ck(c == 200 and d['fassung'] == STUETZE_FASSUNG and d['verweigert'] == 0 and d['schnittstelle'] == 1 and set(P) == set(soll)
           and dt.datetime.fromisoformat(d['stand']).tzinfo is not None, 'Stuetze: Verzeichnis listet genau die Dateien der Liste (%s)' % sorted(P))
        ck(all(P[k]['bytes'] == len(v) and P[k]['md5'] == hashlib.md5(v).hexdigest() for k, v in soll.items()), 'Stuetze: bytes/md5 im Verzeichnis = Inhalt')
        ab = {k: hole(k) for k in soll}
        ck(all(r[0] == 200 and r[2] == soll[k] and r[1].get('X-Stuetze-MD5') == P[k]['md5'] and r[1].get('Content-Type') == 'application/octet-stream'
               for k, r in ab.items()), 'Stuetze: Abruf = Datei byte-genau, X-Stuetze-MD5 = Verzeichnis, octet-stream')
        ck(ab['mgr/log.csv'][2] == soll_log, 'Stuetze: ende_zeilen 3 -> Kopfzeile + die letzten 3 Zeilen')
        ck('v/plan_20261203_1006.json' not in P and 'v/plan_20261205_1006.json' in P, 'Stuetze: letzte 2 -> die 2 nach Namen letzten')
        ck(P['mgr/LEISTUNG_OK']['bytes'] == 0 and P['mgr/LEISTUNG_OK']['art'] == 'marke', 'Stuetze: Marke -> nur die Existenz (0 Byte)')
        ck('gibt_es_nicht.json' not in P and 'teile/v9/notiz.md' not in P, 'Stuetze: fehlende Datei nicht gelistet, Glob nimmt nur sein Muster')
        ck(all(isinstance(P[k]['mtime'], int) for k in P), 'Stuetze: mtime je Datei (ganze Sekunden)')
        ck(hole('teile/v9/notiz.md')[0] == 404 and hole('v/plan_20261201_1006.json')[0] == 404, 'Stuetze: nicht gelistet (da, aber nicht in der Liste / hinter letzte) -> 404')
        ck(_st_roh(base + 'stuetze/datei')[0] == 400 and _st_roh(base + 'stuetze/datei?pfad=a.py&pfad=a.py')[0] == 400, 'Stuetze: Abruf ohne/mit doppeltem pfad -> 400')
        c, h, b = _st_roh(base + 'stuetze/datei?pfad=a.py', 'HEAD')
        ck(c == 200 and b == b'' and h.get('Content-Length') == str(len(T['a.py'])), 'Stuetze: HEAD -> nur Kopf')
        zs = m.zustand()['stuetze']
        ck(zs['an'] is True and zs['eintraege'] == 6 and zs['dateien'] == len(soll) and zs['verweigert'] == 0 and zs['grund'] is None and zs['abrufe'] >= len(soll),
           'Zustand stuetze: an, eintraege 6, dateien %s, verweigert 0' % zs['dateien'])
        # waechst das Log zwischen Verzeichnis und Abruf: Kopf aus dem gesendeten Inhalt
        with open(os.path.join(hs, 'mgr/log.csv'), 'ab') as f_:
            f_.write(b'2026-12-03T10:10:00,10\n')
        c, h, b = hole('mgr/log.csv')
        ck(c == 200 and h.get('X-Stuetze-MD5') == hashlib.md5(b).hexdigest() != P['mgr/log.csv']['md5'] and b.endswith(b',10\n'),
           'Stuetze: Log gewachsen -> X-Stuetze-MD5 aus dem gesendeten Inhalt (die App sieht md5 anders)')
        # jede Verbotsklasse einzeln: nicht gelistet, Abruf 404, verweigert +1
        schreibe('geheim_inhalt.json', ('{"x": "TOK' + 'EN = abcdefgh12"}').encode())
        with open(os.path.join(draussen, 'f.py'), 'w') as f_:
            f_.write('X = 1\n')
        os.symlink(os.path.join(draussen, 'f.py'), os.path.join(hs, 'raus.py'))
        schreibe('.ssh/id', b'x\n')
        os.symlink(os.path.join(hs, '.ssh', 'id'), os.path.join(hs, 'zu_punkt.py'))
        os.makedirs(os.path.join(hs, 'ordner.json'))
        os.mkfifo(os.path.join(hs, 'fifo.json'))
        for n_ in ('.wp_env', 'mein_token.json', 'schluessel.txt', 'api_key.json', 'pass' + 'wort.json', 'cred.json', 'b/SCHARF_OK', 'b/Z4_OK', 'x.log',
                   'wp/x.py', '__pycache__/x.py', 'archiv/a.json', 'influxdb/a.json', 'a.json.bak', 'a.bak_1'):
            schreibe(n_, b'1\n')
        FAELLE = (('Symlink aus HOME hinaus', {'pfad': 'raus.py', 'art': 'code'}, 'raus.py'),
                  ('Symlink auf eine Punkt-Datei in HOME', {'pfad': 'zu_punkt.py', 'art': 'code'}, 'zu_punkt.py'),
                  ('.. im Pfad', {'pfad': 'teile/../a.py', 'art': 'code'}, 'teile/../a.py'),
                  ('absoluter Pfad', {'pfad': os.path.join(hs, 'a.py'), 'art': 'code'}, os.path.join(hs, 'a.py')),
                  ('Punkt-Datei .wp_env', {'pfad': '.wp_env', 'art': 'wert'}, '.wp_env'),
                  ('Punkt-Ordner', {'pfad': '.ssh/id', 'art': 'wert'}, '.ssh/id'),
                  ('Geheim-Name token', {'pfad': 'mein_token.json', 'art': 'wert'}, 'mein_token.json'),
                  ('Geheim-Name schluessel', {'pfad': 'schluessel.txt', 'art': 'wert'}, 'schluessel.txt'),
                  ('Geheim-Name key', {'pfad': 'api_key.json', 'art': 'wert'}, 'api_key.json'),
                  ('Geheim-Name passw', {'pfad': 'pass' + 'wort.json', 'art': 'wert'}, 'pass' + 'wort.json'),
                  ('Geheim-Name cred', {'pfad': 'cred.json', 'art': 'wert'}, 'cred.json'),
                  ('Geheim-Inhalt', {'pfad': 'geheim_inhalt.json', 'art': 'wert'}, 'geheim_inhalt.json'),
                  ('Marker SCHARF_OK', {'pfad': 'b/SCHARF_OK', 'art': 'marke'}, 'b/SCHARF_OK'),
                  ('Marker Z4_OK', {'pfad': 'b/Z4_OK', 'art': 'marke'}, 'b/Z4_OK'),
                  ('Spiegel-Muster .log', {'pfad': 'x.log', 'art': 'wert'}, 'x.log'),
                  ('Spiegel-Muster wp/', {'pfad': 'wp/x.py', 'art': 'code'}, 'wp/x.py'),
                  ('Spiegel-Muster __pycache__', {'pfad': '__pycache__/x.py', 'art': 'code'}, '__pycache__/x.py'),
                  ('Spiegel-Muster archiv/', {'pfad': 'archiv/a.json', 'art': 'wert'}, 'archiv/a.json'),
                  ('Spiegel-Muster influx', {'pfad': 'influxdb/a.json', 'art': 'wert'}, 'influxdb/a.json'),
                  ('Spiegel-Muster .bak', {'pfad': 'a.json.bak', 'art': 'wert'}, 'a.json.bak'),
                  ('Spiegel-Muster .bak_', {'pfad': 'a.bak_1', 'art': 'wert'}, 'a.bak_1'),
                  ('Ordner statt Datei', {'pfad': 'ordner.json', 'art': 'wert'}, 'ordner.json'),
                  ('FIFO statt Datei (blockiert nie)', {'pfad': 'fifo.json', 'art': 'wert'}, 'fifo.json'),
                  ('Glob mit ..', {'glob': 'teile/../*.py', 'art': 'code'}, 'a.py'),
                  ('Glob mit **', {'glob': '**/*.py', 'art': 'code'}, 'teile/v9/x1.py'))
        for name, e_, rel in FAELLE:
            liste([{'pfad': 'mgr/log.csv', 'art': 'wert'}, e_])
            c, d = verz()
            ck(c == 200 and [x['pfad'] for x in d['dateien']] == ['mgr/log.csv'] and d['verweigert'] == 1 and hole(rel)[0] == 404,
               'Stuetze verboten: %s -> nicht gelistet, verweigert 1, Abruf 404' % name)
        liste([{'pfad': 'mgr/log.csv', 'art': 'wert'}, {'glob': 'teile/v9/*.py', 'art': 'code'}])
        ck(hole('a.py')[0] == 404, 'Stuetze: eine Datei, die es gibt, aber nicht gelistet ist -> 404')
        # Grenzen: darueber 503 mit Grund, nie still gekuerzt
        schreibe('gross.json', b'x' * (STUETZE_DATEI_MAX + 1))
        liste([{'pfad': 'a.py', 'art': 'code'}, {'pfad': 'gross.json', 'art': 'wert'}])
        c, d = verz()
        ck(c == 503 and d['fehler'] == 'Stuetze: Eintrag 2: Datei groesser als 5 MB' and hole('a.py')[0] == 503,
           'Stuetze: Datei ueber 5 MB -> 503 mit Grund "Eintrag 2" ohne Namen (auch der Abruf)')
        gl = b'ts,w\n' + b'2026-12-03T10:00:00,1\n' * 300000
        schreibe('gross_log.csv', gl)
        liste([{'pfad': 'gross_log.csv', 'art': 'wert', 'ende_zeilen': 50}])
        c, d = verz()
        ck(c == 200 and len(gl) > STUETZE_DATEI_MAX and d['dateien'][0]['bytes'] == len(b'ts,w\n') + 50 * len(b'2026-12-03T10:00:00,1\n'),
           'Stuetze: grosses Log mit ende_zeilen 50 -> Kopf + 50 Zeilen')
        for i in range(9):
            schreibe('summe/s%d.json' % i, b'y' * (STUETZE_DATEI_MAX - 1000))
        liste([{'glob': 'summe/*.json', 'art': 'wert'}])
        c, d = verz()
        ck(c == 503 and 'zusammen mehr als' in d['fehler'], 'Stuetze: Summe ueber 40 MB -> 503')
        shutil.rmtree(os.path.join(hs, 'summe'))
        for i in range(STUETZE_N_MAX + 1):
            schreibe('viele/v%03d.json' % i, b'1')
        liste([{'glob': 'viele/*.json', 'art': 'saat'}])
        c, d = verz()
        ck(c == 503 and 'mehr als %d Dateien' % STUETZE_N_MAX in d['fehler'], 'Stuetze: mehr als 400 Dateien -> 503')
        liste([{'glob': 'viele/*.json', 'art': 'saat', 'letzte': STUETZE_N_MAX}])
        c, d = verz()
        ck(c == 200 and len(d['dateien']) == STUETZE_N_MAX, 'Stuetze: genau 400 Dateien (letzte 400) -> 200')
        # kaputte Standort-Datei -> 503 mit Grund, im Zustand sichtbar
        for name, text in (('kaputt', '{kaputt'), ('fremde Fassung', json.dumps({'fassung': 'STUETZE_V0', 'eintraege': []})), ('kein Objekt', '[]'),
                           ('ohne eintraege', json.dumps({'fassung': STUETZE_FASSUNG})),
                           ('unbekannte Art', json.dumps({'fassung': STUETZE_FASSUNG, 'eintraege': [{'pfad': 'a.py', 'art': 'alles'}]})),
                           ('unbekannter Schluessel', json.dumps({'fassung': STUETZE_FASSUNG, 'eintraege': [{'pfad': 'a.py', 'art': 'code', 'x': 1}]})),
                           ('pfad und glob', json.dumps({'fassung': STUETZE_FASSUNG, 'eintraege': [{'pfad': 'a.py', 'glob': '*.py', 'art': 'code'}]})),
                           ('ende_zeilen keine Zahl', json.dumps({'fassung': STUETZE_FASSUNG, 'eintraege': [{'pfad': 'a.py', 'art': 'code', 'ende_zeilen': '5'}]})),
                           ('letzte ohne glob', json.dumps({'fassung': STUETZE_FASSUNG, 'eintraege': [{'pfad': 'a.py', 'art': 'code', 'letzte': 2}]}))):
            with open(SJ, 'w') as f_:
                f_.write(text)
            c, d = verz()
            zs = m.zustand()['stuetze']
            ck(c == 503 and d['fehler'].startswith('Stuetze: ') and hole('a.py')[0] == 503 and zs['an'] is False and zs['grund'] == d['fehler'],
               'Standort-Datei %s -> 503 mit Grund, Zustand an false mit demselben Grund' % name)
        ck(any('Stuetze: ' in str(f_.get('text')) for f_ in m.fehler), 'Stuetze: ein 503-Grund steht in fehler')
        os.unlink(SJ)
        ck(verz()[0] == 404 and m.zustand()['stuetze']['an'] is False, 'Standort-Datei geloescht -> wieder 404 (Rueckweg: der Weg ist aus)')
        # kein Schreibpfad: POST 404 (nicht in POST_PFADE), PUT/DELETE 405
        liste(E0)
        ck(_st_roh(base + 'stuetze', 'POST', b'{}')[0] == 404 and _st_roh(base + 'stuetze/datei?pfad=a.py', 'POST', b'{}')[0] == 404,
           'POST /stuetze und /stuetze/datei -> 404 (es bleibt bei drei Schreibpfaden)')
        ck(_st_roh(base + 'stuetze', 'PUT', b'{}')[0] == 405 and _st_roh(base + 'stuetze/datei?pfad=a.py', 'DELETE')[0] == 405, 'PUT/DELETE /stuetze -> 405')
        ck(POST_PFADE == ('/api/v1/not_aus', '/api/v1/not_aus_aufheben', '/api/v1/scharf'), 'POST_PFADE unveraendert: genau drei')
        # der Zustand liest keine gelistete Datei (nur die Standort-Datei): ein entfernter Inhalt aendert ihn nicht
        n0 = m.zustand()['stuetze']['dateien']
        os.unlink(os.path.join(hs, 'a.py'))
        ck(m.zustand()['stuetze']['dateien'] == n0, 'Zustand stuetze: Zahlen der letzten Auflistung (liest keine Dateien)')
        selbsttest_stuetze_2(ck, tmp, m, hs, draussen, base, schreibe, liste, verz, hole)
    finally:
        if m.server:
            m.server.shutdown()


def selbsttest_stuetze_2(ck, tmp, m, hs, draussen, base, schreibe, liste, verz, hole):
    """STUETZE_V1 Nachbau (Zweitpruefer e3512e): Ordner-Tausch-Rennen, feste Verbote, keine 500, kein Pfad in Gruenden und Fehlertexten"""
    rh = os.path.realpath(hs)
    # deterministisch: ein Ordner-Glied ist beim Oeffnen ein Symlink (nach draussen bzw. in HOME) -> verweigert
    os.makedirs(os.path.join(draussen, 'dd'))
    with open(os.path.join(draussen, 'dd', 'f.py'), 'w') as f_:
        f_.write('FREMD = 1\n')
    os.symlink(os.path.join(draussen, 'dd'), os.path.join(hs, 'glied_raus'))
    os.symlink(os.path.join(hs, 'teile'), os.path.join(hs, 'glied_innen'))
    for rel_, name_ in (('glied_raus/f.py', 'nach draussen'), ('glied_innen/v9/x1.py', 'in HOME')):
        try:
            _stuetze_inhalt(rh, rel_, {'art': 'code'})
            ck(False, 'Stuetze rennfest: Ordner-Glied als Symlink (%s) beim Oeffnen -> verweigert' % name_)
        except OSError:
            ck(True, 'Stuetze rennfest: Ordner-Glied als Symlink (%s) beim Oeffnen -> verweigert' % name_)
    # Rennen: ein Faden tauscht 2 s lang einen echten Ordner gegen einen Symlink nach draussen; Verzeichnis und Abrufe holen nie Fremdes
    os.makedirs(os.path.join(draussen, 'r'))
    with open(os.path.join(draussen, 'r', 'x.json'), 'w') as f_:
        f_.write('{"fremd": 1}')
    ro = os.path.join(hs, 'renn')
    os.makedirs(ro)
    eigen = b'{"eigen": 1}'
    with open(os.path.join(ro, 'x.json'), 'wb') as f_:
        f_.write(eigen)
    liste([{'pfad': 'renn/x.json', 'art': 'wert'}])
    halt = threading.Event()

    def tausch():
        while not halt.is_set():
            try:
                os.rename(ro, ro + '_weg')
                os.symlink(os.path.join(draussen, 'r'), ro)
                time.sleep(0.0005)
                os.unlink(ro)
                os.rename(ro + '_weg', ro)
            except OSError:
                pass
    th = threading.Thread(target=tausch, daemon=True)
    th.start()
    fremd_md5, fremd_ab, n_ab, n_v = 0, 0, 0, 0
    md5_f = hashlib.md5(b'{"fremd": 1}').hexdigest()
    ende = time.time() + 2.0
    while time.time() < ende:
        c_, d_, _i = stuetze_bilden(hs)
        n_v += 1
        fremd_md5 += sum(1 for x in (d_.get('dateien') or []) if x.get('md5') == md5_f)
        r_ = stuetze_eine(rh, 'renn/x.json', {'art': 'wert'}, 1)
        n_ab += 1
        fremd_ab += 1 if (r_ and r_[0] != eigen) else 0
    halt.set()
    th.join(5)
    if os.path.islink(ro):
        os.unlink(ro)
    if os.path.isdir(ro + '_weg'):
        os.rename(ro + '_weg', ro)
    ck(fremd_md5 == 0 and fremd_ab == 0 and n_v > 20, 'Stuetze Rennen 2 s (Ordner <-> Symlink nach draussen): %d Verzeichnisse, %d Abrufe, fremd 0/0 (%d/%d)'
       % (n_v, n_ab, fremd_md5, fremd_ab))
    # feste Verbote, auch wenn die Standort-Datei sie nennt
    for n_ in ('b/SCHARF_OK.txt', 'SCHARF_OK_alt', 'Z4_OK/x.json', 'motor/not_aus.json', 'motor/scharf.json', 'motor/staende.json', 'motor/motor.json'):
        schreibe(n_, b'1\n')
    for n_ in ('b/SCHARF_OK.txt', 'SCHARF_OK_alt', 'Z4_OK/x.json', 'motor/not_aus.json', 'motor/scharf.json', 'motor/staende.json', 'motor/motor.json',
               'motor/stuetze.json'):
        liste([{'pfad': n_, 'art': 'wert'}])
        c_, d_ = verz()
        ck(c_ == 200 and d_['dateien'] == [] and d_['verweigert'] == 1, 'Stuetze festes Verbot: %s -> verweigert' % n_)
    schreibe('motor/wp_anhalten.json', b'{}')
    liste([{'pfad': 'motor/wp_anhalten.json', 'art': 'wert'}])
    ck([x['pfad'] for x in verz()[1]['dateien']] == ['motor/wp_anhalten.json'], 'Stuetze: motor/wp_anhalten.json bleibt lieferbar (der Plan braucht sie)')
    # nie HTTP 500: 100000-fach geschachteltes JSON, realpath wirft
    with open(os.path.join(hs, 'motor', STUETZE_DATEI), 'w') as f_:
        f_.write('[' * 100000 + ']' * 100000)
    c_, d_ = verz()
    ck(c_ == 503 and d_['fehler'] == 'Stuetze: Standort-Datei unlesbar' and hole('a.py')[0] == 503, 'Standort-Datei 100000-fach geschachtelt -> 503 unlesbar, kein 500')
    liste([{'pfad': 'teile/v9/x1.py', 'art': 'code'}])
    alt_rp = os.path.realpath

    def wirft(p_, *a_, **k_):
        if 'x1.py' in str(p_):
            raise OSError('im Rennen')
        return alt_rp(p_, *a_, **k_)
    os.path.realpath = wirft
    try:
        c_, d_ = verz()
        c2_ = hole('teile/v9/x1.py')[0]
    finally:
        os.path.realpath = alt_rp
    ck(c_ == 200 and d_['verweigert'] == 1 and c2_ == 404, 'realpath wirft im Rennen -> verweigert, Abruf 404, kein 500')
    # Datenschutz: ein auffaelliger Dateiname steht in keiner Antwort ausser dem Verzeichnis (und dem Abruf-Parameter)
    nm = 'zzauffaellig_qwx'
    schreibe(nm + '_gross.json', b'x' * (STUETZE_DATEI_MAX + 1))
    schreibe(nm + '_geheim.json', ('{"a": "TOK' + 'EN = abcdefgh12"}').encode())
    schreibe(nm + '.json', b'{}')
    texte = []
    for E_ in ([{'pfad': nm + '.json', 'art': 'wert'}, {'pfad': nm + '_gross.json', 'art': 'wert'}],
               [{'pfad': nm + '.json', 'art': 'wert'}, {'pfad': nm + '_geheim.json', 'art': 'wert'}],
               [{'pfad': nm + '.json', 'art': 'wert', 'ende_zeilen': 'x'}]):
        liste(E_)
        c_, d_ = verz()
        texte.append(json.dumps({k: v for k, v in d_.items() if k != 'dateien'}))
        texte.append(json.dumps(m.zustand()))
        texte.append(json.dumps(_st_roh(base + 'stuetze/datei?pfad=' + nm + '_gross.json')[2].decode('utf-8', 'replace')))
    ck(not any(nm in t_ for t_ in texte) and any('Eintrag 2' in t_ for t_ in texte), 'Datenschutz: kein Dateiname des Standorts in Gruenden, Zustand und fehler')
    os.unlink(os.path.join(hs, 'motor', STUETZE_DATEI))


class _AnlageAttrappe:   # SCHREIBWEG_V1: basis.anlage fuer den Selbsttest
    def __init__(s, o):
        s.o = o
        s.K = {'stellwege': {'hausakku': {'test': ['eigen', 'evcc'], 'adapter': 'hausakku'}, 'ladeziel': {'test': ['eigen'], 'adapter': 'hausakku'},
                             'd2': {'test': ['eigen'], 'adapter': 'd2'},
                             'auto': {'test': []}, 'sg_ready': {'test': []}, 'heizkurve': {'test': []}, 'heizkurve_ng': {}}}
        s.N, s.steller, s.geladen = {}, {'hausakku': 'eigen', 'ladeziel': 'eigen', 'd2': 'eigen', 'auto': 'evcc', 'sg_ready': 'eigen',
                                          'heizkurve': 'eigen', 'heizkurve_ng': 'niemand'}, 0

    def ordner(s):
        return s.o

    def neu_laden(s):
        s.geladen += 1

    def katalog(s):
        return s.K

    def nicht_scharf(s):
        if s.N is None:
            raise ValueError('anlage: nicht_scharf kaputt')
        return dict(s.N)

    def stellweg(s, n):
        return {'name': n, 'platz': n, 'steller': s.steller[n], 'normal': {'wort': 'frei', 'zusatz': {}}, 'schutz': []}

    E = {'d2.modus': 'select.d2_modus', 'd2.last_w': 'number.d2_abgabe', 'd2.ladegrenze': 'number.d2_ladegrenze'}   # SELBSTTEST_GERAETE_V1

    def ent(s, rolle):
        return s.E[rolle]


class _TreiberAttrappe:   # SCHREIBWEG_V1: basis.treiber.stellweg_holen fuer den Selbsttest
    @staticmethod
    def stellweg_holen(name, gereicht=None, anlage_mod=None):
        return anlage_mod.stellweg(name), 'Steller'


class _AnlageGeraete(_AnlageAttrappe):   # GERAETE_ZUSTAND_V1: Steller der Geraete-Stellwege aus anlage.json stellwege (wie es basis.anlage liefern soll)
    def stellweg(s, n):
        sw = (json.load(open(os.path.join(s.o, 'anlage.json'))).get('stellwege') or {}) if os.path.isfile(os.path.join(s.o, 'anlage.json')) else {}
        if n in sw:
            return {'name': n, 'platz': None, 'steller': sw[n], 'normal': {'wort': 'aus', 'zusatz': {}}, 'schutz': []}
        if n.startswith('ding_'):
            raise KeyError(n)
        return _AnlageAttrappe.stellweg(s, n)


def selbsttest_geraete_zustand(ck, tmp):   # GERAETE_ZUSTAND_V1, GERAETE_SCHARF_V1
    """MOTOR_V13: Feld geraete im Zustand (nur mit Geraeten), Wort aus dem Kanal, stellt_hier aus dem letzten Kanal (RUECKZUG_V1 ohne Marker, STELLT_HIER_ALT_V1 jedes Alter), scharf an nur mit
    Test und als Eintrag true (opt-in), aus schreibt false, Absturz-Regel nur fuer Eintrag true, schutz.stellwege mit den Geraeten."""
    import http.client
    import secrets
    hs = os.path.join(tmp, 'hs_geraete')
    ort, an = os.path.join(hs, 'motor'), os.path.join(hs, 'anlage')
    os.makedirs(ort)
    os.makedirs(an)
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    j = [float(int(time.time()))]   # Uhr fest ab dem Start des Falls (die Test-Dateien tragen die echte mtime)
    A = _AnlageGeraete(an)
    alt_env = os.environ.pop(MARKER_UMGEBUNG, None)
    try:
        m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
                  basis=(A, _TreiberAttrappe), uhr=lambda: j[0])
        m.herzschlag = j[0]
        z0 = m.zustand()
        ck('geraete' not in z0 and m.geraete_stellwege() == [], 'GERAETE_ZUSTAND_V1 ohne Geraete am Standort: kein Feld geraete (Zustand wie V12)')
        mit0 = sorted(m.schutz()['stellwege'])
        G_L = {'fassung': 'GERAET_V1', 'name': 'Luefter', 'ha_regel': ['automation.luefter'],
               'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.m_luefter'}], 'normal': 'aus', 'profil': None}}
        G_W = {'fassung': 'GERAET_V1', 'name': 'WP', 'stellweg': 'sg_ready', 'ha_regel': ['automation.wp'],
               'schalten': {'art': 'schalter', 'kontakte': [{'id': 'sg4', 'entity': 'switch.m_sg4'}], 'normal': 'aus', 'profil': 'p'}}
        json.dump({'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'waermepumpe', 'geraet': G_W}],
                   'stellwege': {'ding_luefter': 'ha_profil', 'sg_ready': 'eigen'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        ck(m.geraete_stellwege() == ['ding_luefter'], 'Geraete-Stellwege mit Steller ha_profil: nur ding_luefter (WP eigen)')
        z = m.zustand()
        g = (z.get('geraete') or {}).get('ding_luefter') or {}
        ck(sorted(z.get('geraete') or {}) == ['ding_luefter'] and sorted(g) == sorted(['id', 'name', 'status', 'wort', 'grund', 'stufe', 'steller',
           'scharf', 'stellt_hier', 'zeuge', 'stand', 'alter_s', 'basis', 'profil', 'folge', 'meldung', 'ha_regel', 'platzhalter', 'wartet']
                                                                     + (['soll', 'formel', 'probe', 'satz'] if PROBE else [])
                                                                     + (['grund_klartext', 'test', 'anmeldung', 'quelle', 'modus', 'normal'] if KLARTEXT_ZUSTAND else [])), 'Feld geraete je Stellweg mit den Feldern des Vertrags (%s)' % sorted(g))
        ck(g.get('profil') is None and g.get('folge') is None and g.get('meldung') is None and g.get('ha_regel') == ['automation.luefter'] and g.get('platzhalter') == {},
           'GERAETE_FOLGE_V1: Luefter ohne Profil und ohne Kanal -> profil, folge, meldung null; ha_regel aus dem Geraet; platzhalter {} (ohne Profil)')
        # WERT_ANGESAGT_V1: der angesagte Wert steht neben dem alten in stellt_hier; das Feld nur, solange es einen gibt, und nur fuer Entities, die gerade auf einem Wert von uns stehen
        from basis import geraete_tabelle as GT_
        g_alt, k_alt = m._geraete, GT_.kanal_lesen
        try:
            m._geraete = lambda: {'geraete': [{'id': 'akku', 'name': 'Akku', 'stellweg': 'hausakku', 'steller': GT_.STELLER_APP, 'app': True, 'art': 'akku', 'entities': ['number.a', 'select.b'], 'grund': None}]}
            r_ = []
            for an_ in ({'select.b': 'laden', 'number.fremd': 5, 'number.a': [1]}, {'number.a': 70}, {}, None, 'x'):
                GT_.kanal_lesen = lambda h_, sw_, an_=an_: ({'status': 'OK', 'stand': jetzt_iso(j[0]), 'basis': {}, 'stellt_hier': {'select.b': 'halten', 'number.a': 40.0}, 'angesagt': an_}, None)
                r_.append((m.zustand().get('geraete') or {}).get('hausakku', {}).get('angesagt', 'kein Feld'))
        finally:
            m._geraete, GT_.kanal_lesen = g_alt, k_alt
        ck(r_ == [{'select.b': 'laden'}, {'number.a': 70.0}, 'kein Feld', 'kein Feld', 'kein Feld'], 'WERT_ANGESAGT_V1: der angesagte Wert im Zustand (%s)' % r_)
        # KNOPF_V1: der Schutz der Integration braucht den Knopf -- nur eigene Entities, das Feld nur, wenn es einen gibt
        from basis import geraete_tabelle as GT_
        g_alt, k_alt = m._geraete, GT_.kanal_lesen
        try:
            m._geraete = lambda: {'geraete': [{'id': 'akku', 'name': 'Akku', 'stellweg': 'hausakku', 'steller': GT_.STELLER_APP, 'app': True, 'art': 'akku', 'entities': ['number.a', 'button.b'], 'grund': None}]}
            r_ = []
            for kn_ in (['button.b', 'button.fremd', 5], [], None, 'button.b'):
                GT_.kanal_lesen = lambda h_, sw_, kn_=kn_: ({'status': 'OK', 'stand': jetzt_iso(j[0]), 'basis': {}, 'knopf': kn_}, None)
                r_.append(m.geraete_zustand()['hausakku'].get('knopf', 'fehlt'))
            r_aus = []   # GERAET_AUS_V1
            for a_, ar_ in (('2026-12-23T12:00:00+01:00', 'wp'), (None, 'wp'), (5, 'wp'), ('2026-12-23T12:00:00+01:00', 'akku')):
                m._geraete = lambda ar_=ar_: {'geraete': [{'id': 'wp', 'name': 'WP', 'stellweg': 'sg_ready', 'steller': GT_.STELLER_APP, 'app': True, 'art': ar_, 'entities': [], 'grund': None}]}
                GT_.kanal_lesen = lambda h_, sw_, a_=a_: ({'status': 'OK: steht auf frei', 'wort': 'aus' if isinstance(a_, str) else 'l\u00e4uft', 'stufe': 1, 'stand': jetzt_iso(j[0]), 'basis': {}, 'am_geraet_aus': a_}, None)
                z_ = m.geraete_zustand()['sg_ready']
                r_aus.append((z_['wort'], z_.get('am_geraet_aus', 'fehlt')))
        finally:
            m._geraete, GT_.kanal_lesen = g_alt, k_alt
        ck(r_aus == [('aus', '2026-12-23T12:00:00+01:00'), ('l\u00e4uft', 'fehlt'), ('l\u00e4uft', 'fehlt'), ('aus', 'fehlt')], 'GERAET_AUS_V1: am Geraet ausgeschaltet steht im Zustand, seit wann, sonst kein Feld (%s)' % r_aus)
        ck(r_ == [['button.b'], 'fehlt', 'fehlt', 'fehlt'], 'KNOPF_V1 Zustand nennt den eigenen Knopf des Akkus, sonst kein Feld (%s)' % r_)
        # ABSICHT_KLAR_V1 (P1-B35): im Fenster steht, warum der Plan das will
        class _AK(object):
            def geraet(s_, gid):
                return {}
        ak_ = {'laden': 'Laden wartet: Platz 3.1 kWh', 'entladen': 'GRENZE 0 W: 0.21 kWh fuer spaetere Viertel (+4.10 ct/kWh'}
        kl_ = lambda g_, a_: (lambda k_: m.geraet_klartext(_AK(), 'x', g_, m._plan_grund(k_)))({'grund': g_, 'absicht_soll': {'grund': a_}})
        gs_ = [(lambda k_: m.geraet_klartext(_AK(), 'x', g_, m._plan_grund(k_), k_))({'grund': g_, 'absicht_soll': {'grund': ak_, 'satz': 'Der Akku spart bis 17 Uhr Strom auf.'}}) for g_ in ('Absicht ab 14:00: halten', 'Normalzustand')]
        ck(gs_ == ['Der Akku spart bis 17 Uhr Strom auf', 'Die App greift gerade nicht ein'], 'GEMEINSAM_TEXT_V1 der Satz der gemeinsamen Rechnung ersetzt den alten Grund, sonst nichts (%s)' % gs_)
        r_ = [kl_('Absicht ab 14:00: halten', ak_), kl_('Absicht ab 14:00: nicht_laden', ak_), kl_('Absicht ab 14:00: frei', ak_), kl_('Absicht ab 14:00: sperren', 'Puffer voll'),
              kl_('Absicht ab 14:00: anheben', 'Haus braucht W\u00e4rme \u00b7 WP aus dem Netz (31,5 ct/kWh)'), kl_('Absicht ab 14:00: sperren', 'x_y >= 3'), kl_('Absicht ab 14:00: sperren', None)]
        ck(r_ == ['H\u00e4lt den Strom f\u00fcr sp\u00e4ter zur\u00fcck: 0,21 kWh sind f\u00fcr teurere Stunden eingeplant (4,1 ct mehr je kWh)',
                  'L\u00e4dt gerade nicht, der Platz bleibt f\u00fcr sp\u00e4ter frei: Der Akku h\u00e4lt Platz f\u00fcr Sonnenstrom, der sonst nichts einbringt', 'Der Akku arbeitet von selbst', 'Angehalten: Puffer voll',
                  'W\u00e4rme angehoben: Haus braucht W\u00e4rme', 'Angehalten', 'Angehalten'] and m._plan_grund(None) is None, 'ABSICHT_KLAR_V1 Grund des Plans in Klartext, nie Rechensprache (%s)' % r_)
        # PROFIL_SCHUTZ_FELDER_V1: geraet_platzhalter an einer Attrappe von basis.anlage
        class _AP(object):
            def katalog(s_):
                return {'geraete_profile': {'p': {'ein': [{'entity': '$kontakt'}], 'aus': [{'entity': '$fremd_aus'}, {'bestaetige': {'entity': '$rolle:wp.sg'}}],
                                                  'halten': {'aus': [{'entity': '$kontakt:sg4', 'wert': {'message': "{{ states('$rolle:wp.st') }}"}}]}}}}

            def geraet(s_, i):
                return {'schalten': {'kontakte': [{'id': 'x', 'entity': 'switch.m_x'}, {'id': 'sg4', 'entity': 'switch.m_sg4'}]}}

            def ent(s_, k_):
                if k_ == 'wp.fehlt':
                    raise KeyError(k_)
                return {'wp.sg': 'sensor.m_sg', 'wp.st': 'number.m_st'}.get(k_, 'Liste')
        ck(geraet_platzhalter(_AP(), 'waermepumpe', 'p') == {'$kontakt': 'switch.m_x', '$kontakt:sg4': 'switch.m_sg4', '$rolle:wp.sg': 'sensor.m_sg', '$rolle:wp.st': 'number.m_st'}
           and geraet_platzhalter(_AP(), 'waermepumpe', None) == {}, 'PROFIL_SCHUTZ_FELDER_V1: Platzhalter des Katalog-Profils aufgeloest (auch im Text), $fremd_aus nicht; ohne Profil {}')

        class _AP2(_AP):
            def katalog(s_):
                return {'geraete_profile': {'p': {'ein': [{'entity': '$rolle:wp.fehlt'}], 'aus': [], 'halten': {}}, 'q': {'ein': [{'entity': '$rolle:wp.liste'}]}}}
        ck(geraet_platzhalter(_AP2(), 'w', 'p') is None and geraet_platzhalter(_AP2(), 'w', 'q') is None and geraet_platzhalter(_AP2(), 'w', 'x') is None,
           'PROFIL_SCHUTZ_FELDER_V1: nicht aufloesbar, keine einzelne Entity, Profil unbekannt -> null')
        # BASIS_ZUSTAND_V1: basis nur fuer Zahl-Geraete -- aus dem Kanal, sonst basis.json der Ablage, sonst None
        bh = os.path.join(tmp, 'heim_basis')
        bo = os.path.join(bh, 'treiber', 'heizkurve')
        os.makedirs(bo)
        EZ = {'art': 'zahl', 'entities': ['input_number.m_hk'], 'stellweg': 'heizkurve'}
        ck(geraet_basis(EZ, {'basis': {'input_number.m_hk': 30}}, bh) == 30.0 and geraet_basis(EZ, {'basis': 12}, bh) == 12.0,
           'basis aus dem Kanal ({entity: zahl} bzw. Zahl)')
        ck(geraet_basis(EZ, {'basis': {}}, bh) is None and geraet_basis(EZ, {'basis': True}, bh) is None, 'basis: Kanal leer/bool, keine Ablage -> None')
        json.dump({'basis': 25, 'geschrieben': 60}, open(os.path.join(bo, 'basis.json'), 'w'))
        ck(geraet_basis(EZ, {'basis': {}}, bh) == 25.0, 'basis: Kanal ohne Basis -> basis.json der Ablage (25)')
        ck(geraet_basis(dict(EZ, art='schalter'), {'basis': {'input_number.m_hk': 30}}, bh) is None, 'basis: Schalter -> None')
        EA = dict(EZ, art='akku', entities=['number.m_ent', 'select.m_modus'])
        ck(geraet_basis(EA, {'basis': {'number.m_ent': 5000, 'select.m_modus': 'auto', 'number.fremd': 1, }}, bh) == {'number.m_ent': 5000.0, 'select.m_modus': 'auto'}
           and geraet_basis(EA, {'basis': {'number.m_ent': True, 'select.m_modus': 'a\nb'}}, bh) == {}, 'basis: Akku -> je eigene Entity ihr Grundwert, fremde/kaputte weg (AKKU_BASIS_ZUSTAND_V1)')
        ck(geraet_basis(EA, {'basis': 12}, bh) == {} and isinstance(geraet_basis(EA, {'basis': 12}, bh), dict), 'basis: Akku, Kanal ohne Ablage -> {} (AKKU_LEER_V1: das Geraet ist da, nichts gemerkt)')
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'number.m_ent': 4000}}, open(os.path.join(bo, 'akku_basis.json'), 'w'))
        ck(geraet_basis(EA, {}, bh) == {'number.m_ent': 4000.0}, 'basis: Akku, Kanal ohne basis -> akku_basis.json der Ablage')
        EW_ = dict(EZ, art='wp', entities=['climate.m_wp', 'number.m_ent'])
        ck(geraet_basis(EW_, {'basis': {'climate.m_wp': 21, 'number.fremd': 1}}, bh) == {'climate.m_wp': 21.0} and geraet_basis(EW_, {}, bh) == {'number.m_ent': 4000.0},
           'basis: Waermepumpe ueber Griffe wie der Akku -- je eigene Entity, sonst akku_basis.json (WP_WAECHTER_V1)')
        ck(geraet_basis(dict(EW_, art='thermostat'), {'basis': {'climate.m_wp': 21}}, bh) == {'climate.m_wp': 21.0}, 'basis: Thermostat -> Grundwert der Soll-Temperatur (STROMHEIZUNG_V1)')
        ck(geraet_basis(EW_, {'basis': {'climate.m_wp': 21, 'climate.m_wp@modus': 'heat', 'climate.fremd@modus': 'heat', 'number.m_ent@modus': 'x'}}, bh) == {'climate.m_wp': 21.0, 'climate.m_wp@modus': 'heat'},
           'basis: die Betriebsart steht neben der Soll-Temperatur, nur an der eigenen climate-Entity (GRIFF_MODUS_V1)')
        os.remove(os.path.join(bo, 'akku_basis.json'))
        ck(geraet_basis(dict(EZ, art='betriebsart', normal='eco'), {}, bh) == 'eco' and geraet_basis(dict(EZ, art='betriebsart', normal=None), {}, bh) is None, 'basis: Betriebsart -> Name der Normal-Betriebsart (BETRIEBSART_V1)')
        ck(geraet_basis(dict(EZ, art='leistung'), {}, bh) == 0.0, 'basis: Leistungssteller -> 0 (LEISTUNG_V1)')
        os.remove(os.path.join(bo, 'basis.json'))
        json.dump({'basis': 25}, open(os.path.join(bh, 'ziel.json'), 'w'))
        os.symlink(os.path.join(bh, 'ziel.json'), os.path.join(bo, 'basis.json'))
        ck(geraet_basis(EZ, {}, bh) is None, 'basis: basis.json als Verweis -> None')
        ck(g.get('basis') is None, 'basis im Zustand: Schalter-Geraet -> null')
        ck(g.get('wort') == 'Fehler' and g.get('status') == 'FEHLER: Kanal fehlt' and g.get('scharf') is False and g.get('stellt_hier') == {}
           and g.get('steller') == 'ha_profil' and g.get('id') == 'luefter', 'ohne Kanal: Fehler, nicht scharf, stellt nicht hier')
        # ERSTER_PLAN_WARTET_V1
        gk_, aa_ = [], AUTOMATIK_AUS
        aus_ = m.zustand()['geraete']['ding_luefter'].get('grund_klartext')
        globals()['AUTOMATIK_AUS'] = False   # wie ein eingeschaltetes Geraet
        gw_ = lambda: (lambda z_: (gk_.append(z_.get('grund_klartext')), (z_['wort'], z_['status'], z_.get('wartet')))[1])(m.zustand()['geraete']['ding_luefter'])
        F_, t0_, pa_ = ('Fehler', 'FEHLER: Kanal fehlt'), j[0], os.path.join(m.steller_home, 'verteiler', 'absicht.json')
        war_ = os.path.exists(pa_)
        if war_:
            os.rename(pa_, pa_ + '.weg')
        r_ = [gw_()]
        pl_ = os.path.join(m.home, PLAN_LAGE_DATEI)
        j[0] = t0_ + 7200
        json.dump({'fassung': 'PLAN_LAGE_V1', 'um': j[0], 'grund': 'Der erste Plan kommt gegen 10:10 Uhr.'}, open(pl_, 'w'))
        r_.append(gw_())
        os.remove(pl_)
        os.makedirs(os.path.dirname(pa_), exist_ok=True); open(pa_, 'w').write('{}')
        r_.append(gw_())
        for s_ in (300, 301):
            j[0] = t0_ + 7200 + s_
            r_.append(gw_())
        os.remove(pa_)
        if war_:
            os.rename(pa_ + '.weg', pa_)
        j[0] = t0_
        ck(r_ == [F_ + (x_,) for x_ in ('wartet auf den ersten Plan', 'wartet auf den ersten Plan', 'startet gerade', 'startet gerade', None)], 'ERSTER_PLAN_WARTET_V1: ohne Plan wartet, danach 5 min startet, dann Fehler (%s)' % r_)
        globals()['AUTOMATIK_AUS'] = aa_
        ck(gk_ == ([WARTET_PLAN, 'Der erste Plan kommt gegen 10:10 Uhr.', WARTET_START, WARTET_START, None] if KLARTEXT_ZUSTAND else [None] * 5) and aus_ == (AUTOMATIK_AUS_TEXT if KLARTEXT_ZUSTAND and aa_ else gk_[0]), 'WARTET_KLAR_V1: das Fenster sagt, worauf es wartet, mit Uhrzeit, wenn die App sie kennt (%s)' % gk_)
        ck(m._kanal_wartet('ding_luefter', 'nicht lesbar (OSError)') is None and m._kanal_wartet('ding_luefter', None) is None, 'ERSTER_PLAN_WARTET_V1: ein kaputter Kanal ist nie nur Warten')
        kd = os.path.join(hs, 'treiber', 'ding_luefter')
        os.makedirs(kd)

        def kanal(**k_):
            d_ = {'status': 'OK', 'stand': jetzt_iso(j[0] - 30), 'grund': 'Plan gern', 'stufe': 1}
            d_.update(k_)
            json.dump(d_, open(os.path.join(kd, 'kanal.json'), 'w'))

        def gz():
            return m.zustand()['geraete']['ding_luefter']
        kanal()
        g = gz()
        ck(g['wort'] == 'l\u00e4uft' and g['alter_s'] == 30.0 and g['stufe'] == 1 and g['grund'] == 'Plan gern' and g['status'] == 'OK', 'Kanal frisch, Stufe 1 -> laeuft, Alter 30 s')
        kanal(stufe=0, wort='wartet auf Sonne', zeuge={'gleich': False, 'seit': jetzt_iso(j[0] - 600)})
        g = gz()
        ck(g['wort'] == 'wartet auf Sonne' and g['zeuge'] == {'gleich': False, 'seit': jetzt_iso(j[0] - 600)}, 'Wort des Kanals gewinnt, Zeuge durchgereicht')
        kanal(stufe=0)
        ck(gz()['wort'] == 'aus', 'Stufe 0 ohne Wort -> aus')
        kanal(wort='Quatsch')
        ck(gz()['wort'] == 'l\u00e4uft', 'unbekanntes Wort zaehlt nicht (Stufe 1 -> laeuft)')
        kanal(status='FEHLER: Lesetor tot')
        ck(gz()['wort'] == 'Fehler', 'Status FEHLER -> Fehler')
        kanal(stand=jetzt_iso(j[0] - 301))
        ck(gz()['wort'] == 'Fehler' and gz()['alter_s'] == 301.0, 'Kanal aelter als 300 s -> Fehler')
        SH = {'switch.m_luefter': 'on'}
        kanal(stellt_hier=SH)
        ck(gz()['stellt_hier'] == SH, 'RUECKZUG_V1: stellt_hier ohne Treiber-Marker, Kanal frisch: die Werte des Kanals (der Integrations-Schutz sieht sie)')
        open(os.path.join(kd, 'SCHARF_OK'), 'w').close()
        ck(gz()['stellt_hier'] == SH, 'stellt_hier mit Marker und frischem Kanal: die Werte des Kanals ({entity: wert})')
        ck(m.schutz()['haelt_an'] == [], 'HAELT_AN_V1: Geraet mit Marker, aber nie eingeschaltet: nichts anzuhalten (%s)' % m.schutz()['haelt_an'])
        an_alt = open(os.path.join(an, 'anlage.json')).read()   # HAELT_AN_V1: jetzt stellen Luefter und Waermepumpe
        json.dump(dict(json.loads(an_alt), stellwege={'ding_luefter': 'ha_profil', 'sg_ready': 'ha_profil'}), open(os.path.join(an, 'anlage.json'), 'w'))
        os.makedirs(os.path.join(hs, 'treiber', 'sg_ready'), exist_ok=True)
        open(os.path.join(hs, 'treiber', 'sg_ready', 'SCHARF_OK'), 'w').close()
        json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': {n_: {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T', 'grund': 't'} for n_ in ('ding_luefter', 'sg_ready')}},
                  open(os.path.join(ort, SCHARF_DATEI), 'w'))
        soll_ = [{'name': 'ding_luefter', 'wort': 'L\u00fcfter'}]
        ck(m.schutz()['haelt_an'] == soll_, 'HAELT_AN_V1: der Luefter ja, die Waermepumpe nie (eigener Knopf) %s' % m.schutz()['haelt_an'])
        def wo_():
            m._basis_holen()[0].neu_laden()   # zwei Schreiber in derselben Sekunde: der Motor sieht nur die mtime
            return None if m.schutz()['stellt'] is None else sorted(x_['name'] for x_ in m.schutz()['stellt'])   # STELLT_ECHT_V1
        an_jetzt, sc_ = open(os.path.join(an, 'anlage.json')).read(), open(os.path.join(ort, SCHARF_DATEI)).read()
        na_ = lambda an_: json.dump({'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T'}, open(os.path.join(ort, NOT_AUS_DATEI), 'w')) if an_ else os.remove(os.path.join(ort, NOT_AUS_DATEI))
        ck(wo_() == ['ding_luefter'], 'STELLT_ECHT_V1: ein vom Standort gesperrtes Geraet (Profil nicht aufloesbar) stellt nicht (%s)' % wo_())
        gt_ = m._geraete
        m._geraete = lambda: {'geraete': [dict(e_, app=True) for e_ in gt_()['geraete']]}   # die Attrappe der basis loest kein Profil auf
        ck(wo_() == ['ding_luefter', 'sg_ready'], 'STELLT_ECHT_V1: Luefter und Waermepumpe stellen (%s)' % wo_())
        na_(True)
        A1_ = m._basis_holen()[0]
        g0_, gs_ = m._geraete, m._geraete()
        m._geraete = lambda: gs_   # die Tabelle steht, solange geraet() die Attrappe ist
        A1_.geraet = lambda i_: {'schalten': {'art': 'schalter', 'profil': None}, 'ziel': {'art': 'zeit'}}
        ck(wo_() == [], 'STELLT_ECHT_V1: ein einfacher Schalter am Stellweg der Waermepumpe haelt im Not-Aus an (%s)' % wo_())
        A1_.geraet = lambda i_: {'schalten': {'profil': 'p'}, 'ziel': {'art': 'speicher', 'regel': 'stiebel_wpm_sg4_v1'}}
        ck(wo_() == ['sg_ready'], 'STELLT_ECHT_V1: im Not-Aus bleibt die Waermepumpe ueber Home Assistant (%s)' % wo_())
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(m.uhr()), 'von': 'Jo', 'art': NUR_ZEIGEN})
        ck(wo_() == [], 'NUR_ZEIGEN_V1: dann stellt die App nichts, auch nicht die Waermepumpe ueber Home Assistant (%s)' % wo_())
        m_ = os.path.join(hs, 'treiber', 'ding_luefter', 'SCHARF_OK'); os.rename(m_, m_ + '.weg')
        m._schaltet_vor = None
        ck(m.schutz()['schaltet'] is None, 'NUR_ZEIGEN_V1: nach einem Neustart mitten darin raet sie nicht (%s)' % m.schutz()['schaltet'])
        na_(False); os.rename(m_ + '.weg', m_); m.schutz(); os.rename(m_, m_ + '.weg')
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(m.uhr()), 'von': 'Jo', 'art': NUR_ZEIGEN})
        z_ = m.schutz()
        ck(z_['nur_zeigen'] and [x_['wort'] for x_ in z_['schaltet']] == ['W\u00e4rmepumpe', 'L\u00fcfter'], 'NUR_ZEIGEN_V1: schaltet nennt, was sie danach stellt, auch ohne Marker (%s)' % z_['schaltet'])
        sw0_ = A1_.stellweg; A1_.stellweg = lambda n_: dict(sw0_(n_), steller='eigen') if n_ == 'sg_ready' else sw0_(n_); FREIGABE['sg_ready'] = 'fehlt/SCHARF_OK'
        w_ = [x_['wort'] for x_ in m.schutz()['schaltet']]
        del FREIGABE['sg_ready'], A1_.stellweg
        ck(w_ == ['W\u00e4rmepumpe', 'L\u00fcfter'], 'NUR_ZEIGEN_V1: auch wenn sein Manager die eigene Freigabe schon weggeraeumt hat (%s)' % w_)
        ck(z_['bleibt'][-1:] == ['eigene Automationen in Home Assistant'], 'NUR_ZEIGEN_V1: bleibt nennt, was die App nicht abschalten kann (%s)' % z_['bleibt'])
        os.rename(m_ + '.weg', m_)
        A1_.dinge = lambda: [{'platz': 'hausakku'}]
        wp_e = os.path.join(m.home, '.wp_env'); alt_e = open(wp_e).read() if os.path.exists(wp_e) else None
        open(wp_e, 'w').write('EVCC_URL=http://h:7070\n')
        ck(m._regelt_selbst() == ['evcc mit seinen eigenen Einstellungen', 'der Wechselrichter mit dem Hausakku', 'eigene Automationen in Home Assistant'],
           'NUR_ZEIGEN_V1: evcc und Wechselrichter kommen dazu (%s)' % m._regelt_selbst())
        os.remove(wp_e) if alt_e is None else open(wp_e, 'w').write(alt_e)
        del A1_.dinge, A1_.geraet
        m._geraete = g0_
        na_(False)
        ck(m.schutz()['bleibt'] == [], 'NUR_ZEIGEN_V1: stellt die App, steht bleibt leer')
        for ohne_ in ({'stellweg': 'sg_ready', 'wp': None}, {'stellweg': 'ding_luefter', 'wp': {'kaputt': True}}):
            r_ = m._stellt(scharf_lesen(ort), None, ohne_['wp'])
            ck([x_['wort'] for x_ in r_ if x_['name'] == 'sg_ready'] == ['W\u00e4rmepumpe' + ('' if ohne_['wp'] is None else ' (angehalten)')], 'STELLT_ECHT_V1: die angehaltene Waermepumpe bleibt in der Liste, ihr Treiber schreibt weiter (%s)' % r_)
        open(os.path.join(ort, SCHARF_DATEI), 'w').write('{kaputt')
        ck(wo_() == [], 'STELLT_ECHT_V1: scharf-Datei kaputt -> alle Treiber aus, nichts stellt (%s)' % wo_())
        os.remove(os.path.join(ort, SCHARF_DATEI))
        ck(wo_() == [], 'STELLT_ECHT_V1: Geraete ohne Eintrag stellen nicht (%s)' % wo_())
        json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': {}}, open(os.path.join(ort, SCHARF_DATEI), 'w'))
        dn_ = json.loads(an_jetzt)
        json.dump(dict(dn_, stellwege={'ding_luefter': 'ha_profil', 'sg_ready': 'evcc'}), open(os.path.join(an, 'anlage.json'), 'w'))
        ck(wo_() == ['sg_ready'], 'STELLT_ECHT_V1: Waermepumpe ueber evcc mit Marker stellt (%s)' % wo_())
        na_(True)
        ck(wo_() == [], 'STELLT_ECHT_V1: der Not-Aus haelt die Waermepumpe ueber evcc an (%s)' % wo_())
        na_(False)
        A0_ = m._basis_holen()[0]
        ns_, ka_ = A0_.nicht_scharf, A0_.katalog
        A0_.nicht_scharf = lambda: {'sg_ready': 'Test'}
        ck(wo_() == [], 'STELLT_ECHT_V1: nicht_scharf stellt nie, auch mit altem Marker (%s)' % wo_())
        A0_.nicht_scharf = ns_
        A0_.katalog = lambda: dict(ka_(), stellwege=dict(ka_()['stellwege'], evcc_rahmen={'steller': ['evcc', 'eigen', 'niemand'], 'normal': {'wort': 'aus', 'zusatz': {}}}))
        for st_, soll_r in (('evcc', []), ('eigen', ['evcc_rahmen'])):
            os.makedirs(os.path.join(hs, 'treiber', 'evcc_rahmen'), exist_ok=True); open(os.path.join(hs, 'treiber', 'evcc_rahmen', 'SCHARF_OK'), 'w').close()
            json.dump(dict(dn_, stellwege={'evcc_rahmen': st_, 'sg_ready': 'niemand'}), open(os.path.join(an, 'anlage.json'), 'w'))
            ck(wo_() == soll_r, 'STELLT_ECHT_V1: Rahmen mit Steller %s -> %s (%s)' % (st_, soll_r, wo_()))
        os.remove(os.path.join(hs, 'treiber', 'evcc_rahmen', 'SCHARF_OK')); os.rmdir(os.path.join(hs, 'treiber', 'evcc_rahmen'))
        A0_.katalog, m._geraete = ka_, gt_
        open(os.path.join(an, 'anlage.json'), 'w').write(an_jetzt); open(os.path.join(ort, SCHARF_DATEI), 'w').write(sc_)
        m._basis_holen()[0].neu_laden(); m.schutz()   # so sah er den Standort zuletzt vor dem Not-Aus
        json.dump({'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T'}, open(os.path.join(ort, NOT_AUS_DATEI), 'w'))
        ck(m.schutz()['not_aus'] is not None and m.schutz()['haelt_an'] == soll_, 'HAELT_AN_V1: angehalten nennt er dieselben')
        m_ = os.path.join(hs, 'treiber', 'ding_luefter', 'SCHARF_OK')   # HAELT_BLEIBT_V1: der Treiber raeumt im Not-Aus seinen Marker
        os.remove(m_)
        ck(m.schutz()['haelt_an'] == soll_ and m._haelt_an(scharf_lesen(ort)) == [], 'HAELT_BLEIBT_V1: ohne Marker bleibt er im Not-Aus in der Liste (%s)' % m.schutz()['haelt_an'])
        json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T', 'grund': 't'}}}, open(os.path.join(ort, SCHARF_DATEI), 'w'))
        ck(m.schutz()['haelt_an'] == [], 'HAELT_BLEIBT_V1: im Not-Aus ausgeschaltet, dann fehlt er (%s)' % m.schutz()['haelt_an'])
        open(os.path.join(ort, SCHARF_DATEI), 'w').write(sc_)
        json.dump(dict(dn_, stellwege={'ding_luefter': 'niemand'}), open(os.path.join(an, 'anlage.json'), 'w')); m._basis_holen()[0].neu_laden()
        ck(m.schutz()['haelt_an'] == [], 'HAELT_BLEIBT_V1: im Not-Aus abgemeldet, dann fehlt er (%s)' % m.schutz()['haelt_an'])
        open(os.path.join(an, 'anlage.json'), 'w').write(an_jetzt); m._basis_holen()[0].neu_laden()
        os.rename(os.path.join(ort, NOT_AUS_DATEI), os.path.join(ort, NOT_AUS_DATEI) + '.weg')
        ck(m.schutz()['haelt_an'] == [], 'HAELT_BLEIBT_V1: nach dem Not-Aus zaehlt wieder der Marker (%s)' % m.schutz()['haelt_an'])
        os.rename(os.path.join(ort, NOT_AUS_DATEI) + '.weg', os.path.join(ort, NOT_AUS_DATEI))
        open(m_, 'w').close()
        for p_ in (os.path.join(ort, NOT_AUS_DATEI), os.path.join(ort, SCHARF_DATEI), os.path.join(hs, 'treiber', 'sg_ready', 'SCHARF_OK')):
            os.remove(p_)
        os.rmdir(os.path.join(hs, 'treiber', 'sg_ready'))
        with open(os.path.join(an, 'anlage.json'), 'w') as f_:
            f_.write(an_alt)
        kanal()
        ck(gz()['stellt_hier'] == {}, 'Kanal ohne stellt_hier: {}')
        kanal(stellt_hier=True)
        ck(gz()['stellt_hier'] == {}, 'stellt_hier kein Objekt: {}')
        kanal(stellt_hier=[['switch.m_luefter', 'on']])
        ck(gz()['stellt_hier'] == {}, 'stellt_hier als Liste von Paaren: {} (nur ein Objekt zaehlt)')
        kanal(stellt_hier=SH, stand=jetzt_iso(j[0] - 4000))
        ck(gz()['stellt_hier'] == SH and gz()['alter_s'] == 4000.0 and gz()['wort'] == 'Fehler',
           'STELLT_HIER_ALT_V1: Kanal alt (4000 s) -- stellt_hier trotzdem aus dem letzten Kanal, mit alter_s (die Integration stellt ab 600 s zurueck)')
        kanal(stellt_hier={}, stand=jetzt_iso(j[0] - 4000))
        ck(gz()['stellt_hier'] == {}, 'STELLT_HIER_ALT_V1: Kanal sagt leer -> {}')
        # GERAETE_FOLGE_V1 (V14): folge und meldung aus dem Kanal
        kanal(folge={'art': 'aus', 'schritt': 3, 'warte_bis': 5, 'grund': 'hart'}, meldung={'text': 'ISG hat SG-Ready 1 nicht bestaetigt', 'um': jetzt_iso(j[0] - 40)})
        g = gz()
        ck(g['folge'] == {'art': 'aus', 'schritt': 3} and g['meldung'] == {'text': 'ISG hat SG-Ready 1 nicht bestaetigt', 'um': jetzt_iso(j[0] - 40)},
           'GERAETE_FOLGE_V1: folge {art, schritt} und meldung {text, um} aus dem Kanal (%s %s)' % (g['folge'], g['meldung']))
        kanal(folge={'art': 7, 'schritt': True}, meldung={'text': 'x' * 900, 'zeit': 1765600000})
        g = gz()
        ck(g['folge'] == {'art': None, 'schritt': None} and len(g['meldung']['text']) == MELDUNG_TEXT_MAX and g['meldung']['um'] == 1765600000,
           'GERAETE_FOLGE_V1: Art kein Text/Schritt bool -> null; Text gekuerzt; Zeit aus zeit')
        for kaputt_ in ({'folge': None, 'meldung': None}, {'folge': 'ein', 'meldung': 'Text'}, {'folge': [1], 'meldung': {'text': '  '}}, {}):
            kanal(**kaputt_)
            ck(gz()['folge'] is None and gz()['meldung'] is None and gz()['status'] == 'OK', 'GERAETE_FOLGE_V1: folge/meldung fehlt oder kaputt (%s) -> null, der Eintrag bleibt heil' % (kaputt_,))
        json.dump({'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'waermepumpe', 'geraet': G_W}],
                   'stellwege': {'ding_luefter': 'ha_profil', 'sg_ready': 'ha_profil'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        gw_ = (m.zustand().get('geraete') or {}).get('sg_ready') or {}
        ck(gw_.get('profil') == 'p' and gw_.get('folge') is None and gw_.get('wort') == 'Fehler', 'GERAETE_FOLGE_V1: WP mit Profil p -> profil p (aus dem Geraet), ohne Kanal folge null %s' % {k_: gw_.get(k_) for k_ in ('profil', 'wort', 'grund')})
        json.dump({'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'waermepumpe', 'geraet': G_W}],
                   'stellwege': {'ding_luefter': 'ha_profil', 'sg_ready': 'eigen'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        os.remove(os.path.join(kd, 'SCHARF_OK'))
        # Schutz und Schreibweg
        sc = m.schutz()['stellwege']
        ck(sorted(sc) == sorted(mit0 + ['ding_luefter']) and sc['ding_luefter']['scharf'] is False and sc['ding_luefter']['an_moeglich'] is False,
           'schutz.stellwege: dazu ding_luefter, ohne Eintrag aus (opt-in), ohne Test nicht an_moeglich')
        port = m.http_start()

        def post(body):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
            b = json.dumps(body).encode()
            c.request('POST', '/api/v1/scharf', body=b, headers={SCHLUESSEL_KOPF: S, 'Content-Length': str(len(b))})
            r = c.getresponse()
            out = (r.status, json.loads(r.read().decode('utf-8')))
            c.close()
            return out
        S = secrets.token_hex(32)
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
            f.write(S + '\n')
        scp = os.path.join(ort, SCHARF_DATEI)
        st, a_ = post({'stellweg': 'ding_luefter', 'scharf': True, 'von': 'Admin'})
        ck(st == 409 and not os.path.exists(scp), 'an ohne bestandenen Test -> 409, nichts geschrieben (%s)' % st)
        ck(post({'stellweg': 'ding_gibtsnicht', 'scharf': True, 'von': 'Admin'})[0] == 400 and post({'stellweg': 'sg_ready', 'scharf': True, 'von': 'Admin'})[0] == 400,
           'kein Geraet bzw. Geraet ohne ha_profil (und ohne Katalog-Test) -> 400')
        td_ = os.path.join(hs, 'einrichtung', 'stellweg_test')
        os.makedirs(td_)
        json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'ding_luefter', 'steller': 'eigen', 'ergebnis': 'bestanden'}, open(os.path.join(td_, 'a_ding_luefter_bericht.json'), 'w'))
        ck(post({'stellweg': 'ding_luefter', 'scharf': True, 'von': 'Admin'})[0] == 409, 'Test fuer einen anderen Steller -> 409')
        json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'ding_luefter', 'steller': 'ha_profil', 'ergebnis': 'bestanden', 'geprueft_am': jetzt_iso()},
                  open(os.path.join(td_, 'b_ding_luefter_bericht.json'), 'w'))
        st, a_ = post({'stellweg': 'ding_luefter', 'scharf': True, 'von': 'Admin'})
        e_ = (json.load(open(scp)).get('stellwege') or {}).get('ding_luefter') if os.path.exists(scp) else None
        ck(st == 200 and isinstance(e_, dict) and e_.get('scharf') is True and e_.get('von') == 'Admin', 'an mit Test -> 200, Eintrag scharf true (%s, %s)' % (st, e_))
        ck(m.zustand()['geraete']['ding_luefter']['scharf'] is True and m.schutz()['stellwege']['ding_luefter']['scharf'] is True, 'Zustand und Schutz: scharf')
        r2_ = post({'stellweg': 'ding_luefter', 'scharf': True, 'von': 'Admin'})
        ck(r2_[0] == 200 and r2_[1].get('scharf') is True and json.load(open(scp))['stellwege']['ding_luefter'] == e_, 'an zweimal: 200, Eintrag unveraendert (%s)' % (r2_,))
        m.absturz_sperren()
        e_ = json.load(open(scp))['stellwege']
        ck(e_['ding_luefter']['scharf'] is False and e_['ding_luefter']['von'] == 'Motor', 'Absturz-Regel: Geraet mit Eintrag true -> false')
        ck(post({'stellweg': 'ding_luefter', 'scharf': True, 'von': 'Admin'})[0] == 200, 'nach dem Absturz wieder an (Rueckweg der eigenen Pause)')
        st, a_ = post({'stellweg': 'ding_luefter', 'scharf': False, 'von': 'Admin'})
        e_ = json.load(open(scp))['stellwege']['ding_luefter']
        ck(st == 200 and e_['scharf'] is False and m.zustand()['geraete']['ding_luefter']['scharf'] is False, 'aus -> Eintrag false, Zustand nicht scharf')
        os.remove(scp)
        m.absturz_sperren()
        ck('ding_luefter' not in (json.load(open(scp)).get('stellwege') or {} if os.path.exists(scp) else {}), 'Absturz-Regel: ein nie geschaltetes Geraet bekommt keinen Eintrag')
        G_K = dict(G_L, schalten=dict(G_L['schalten'], kontakte=[{'id': 'luefter', 'entity': 'light.m_luefter'}]))
        json.dump({'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_K}, {'id': 'waermepumpe', 'geraet': G_W}],
                   'stellwege': {'ding_luefter': 'ha_profil', 'sg_ready': 'eigen'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        kanal(stellt_hier=SH)
        g = m.zustand()['geraete']['ding_luefter']
        ck(g['wort'] == 'Fehler' and 'gesperrt -- Standort' in str(g['status']) and 'kein Schalter' in str(g['grund']) and g['stellt_hier'] == {} and 'ding_luefter' not in m.geraete_stellwege(),
           'Geraet mit ha_profil, vom Standort gesperrt (Kontakt kein Schalter): Fehler mit Grund, nie das Wort des alten Kanals (%s)' % g)
        json.dump({'standort': 'Test', 'dinge': [], 'stellwege': {}}, open(os.path.join(an, 'anlage.json'), 'w'))
        ck('geraete' not in m.zustand() and sorted(m.schutz()['stellwege']) == mit0, 'Standort ohne Geraete: Zustand und Schutz wie V12')
        m.server.shutdown()
    finally:
        if alt_env is not None:
            os.environ[MARKER_UMGEBUNG] = alt_env


class _AnlageProbe(_AnlageGeraete):   # PROBE_V1: dazu geraet(id) und profil(id) wie basis.anlage (ANLAGE_V21)
    def _dinge(s):
        return json.load(open(os.path.join(s.o, 'anlage.json'))).get('dinge') or []

    def geraet(s, i):
        for x in s._dinge():
            if x.get('id') == i and isinstance(x.get('geraet'), dict):
                return dict(x['geraet'], id=i)
        raise KeyError(i)

    def profil(s, i):
        k = ((s.geraet(i).get('schalten') or {}).get('kontakte') or [{}])[0].get('entity')
        return {'ein': [{'dienst': 'switch.turn_on', 'entity': k}], 'aus': [{'dienst': 'switch.turn_off', 'entity': k}], 'halten': {'ein': [], 'aus': []}}


def selbsttest_probe(ck, tmp):   # PROBE_V1 (MOTOR_V15)
    """POST /api/v1/probe (Schluessel wie scharf, nicht scharf 409, Not-Aus 409 ausser WP, dauer/stufe/delta/trotz_sperre 400, ende), Zustand formel/probe/satz,
    Schalter PROBE = False -> 404 und die Felder fehlen."""
    import http.client
    import secrets
    import types
    global PROBE
    hs = os.path.join(tmp, 'hs_probe')
    ort, an = os.path.join(hs, 'motor'), os.path.join(hs, 'anlage')
    os.makedirs(ort)
    os.makedirs(an)
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    j = [float(int(time.time()))]
    A = _AnlageProbe(an)
    alt_env = os.environ.pop(MARKER_UMGEBUNG, None)
    G_L = {'fassung': 'GERAET_V1', 'name': 'Luefter', 'ha_regel': ['automation.p_luefter'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.p_luefter'}], 'normal': 'aus', 'profil': None}}
    G_B = {'fassung': 'GERAET_V1', 'name': 'Bad', 'ha_regel': ['automation.p_bad'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'oben', 'entity': 'switch.p_oben'}, {'id': 'unten', 'entity': 'switch.p_unten'}], 'normal': 'aus', 'profil': None}}
    G_H = {'fassung': 'GERAET_V1', 'name': 'Kurve', 'stellweg': 'heizkurve', 'ha_regel': ['automation.p_hk'],
           'schalten': {'art': 'zahl', 'entity': 'input_number.p_hk', 'bereich': [-100, 100], 'normal': 'basis', 'profil': None}}
    G_W = {'fassung': 'GERAET_V1', 'name': 'WP', 'stellweg': 'sg_ready', 'ha_regel': ['automation.p_wp'], 'ziel': {'art': 'speicher', 'regel': 'stiebel_wpm_sg4_v1'},
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'sg4', 'entity': 'switch.p_sg4'}], 'normal': 'aus', 'profil': 'p'}}
    G_E = {'fassung': 'GERAET_V1', 'name': 'Empf', 'ha_regel': [], 'schalten': {'art': 'empfehlung', 'normal': 'aus', 'profil': None}}
    json.dump({'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'bad', 'geraet': G_B}, {'id': 'haus', 'geraet': G_H},
                                             {'id': 'waermepumpe', 'geraet': G_W}, {'id': 'empf', 'geraet': G_E}],
               'stellwege': {'ding_luefter': 'ha_profil', 'ding_bad': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'ha_profil', 'ding_empf': 'ha_profil'}},
              open(os.path.join(an, 'anlage.json'), 'w'))
    m = None
    try:
        m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
                  basis=(A, _TreiberAttrappe), uhr=lambda: j[0])
        m.herzschlag = j[0]
        ck(sorted(m.geraete_stellwege()) == ['ding_bad', 'ding_empf', 'ding_luefter', 'heizkurve', 'sg_ready'], 'PROBE_V1 Testlage: fuenf Geraete mit ha_profil (%s)' % m.geraete_stellwege())
        port = m.http_start()
        S = secrets.token_hex(32)
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
            f.write(S + '\n')

        def post(pfad, body, kopf=True, schl=None):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
            b = json.dumps(body).encode()
            h_ = {'Content-Length': str(len(b))}
            if kopf:
                h_[SCHLUESSEL_KOPF] = S if schl is None else schl
            c.request('POST', pfad, body=b, headers=h_)
            r = c.getresponse()
            out = (r.status, json.loads(r.read().decode('utf-8')))
            c.close()
            return out

        def pr(**b):
            return post(PROBE_PFAD, b)
        pp = os.path.join(ort, PROBE_DATEI)

        def datei():
            return json.load(open(pp)) if os.path.exists(pp) else None
        # Schluessel wie scharf
        for wie, kw in (('ohne Schluessel', {'kopf': False}), ('falscher Schluessel', {'schl': '0' * 64})):
            a_ = post(PROBE_PFAD, {'stellweg': 'ding_luefter', 'dauer_min': 3}, **kw)
            b_ = post('/api/v1/scharf', {'stellweg': 'ding_luefter', 'scharf': True, 'von': 'T'}, **kw)
            ck(a_[0] == b_[0] and a_[0] in (401, 403) and datei() is None, 'PROBE_V1 POST probe %s -> %s wie scharf (%s), nichts geschrieben' % (wie, a_[0], b_[0]))
        st, a_ = pr(stellweg='ding_luefter', dauer_min=3)
        ck(st == 409 and datei() is None, 'PROBE_V1 nicht scharf (kein Eintrag) -> 409, nichts geschrieben (%s %s)' % (st, a_))
        sc = os.path.join(ort, SCHARF_DATEI)
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {n_: {'scharf': n_ != 'ding_bad', 'seit': jetzt_iso(j[0]), 'von': 'T'}
                                                                     for n_ in ('ding_luefter', 'ding_bad', 'heizkurve', 'sg_ready', 'ding_empf')}})
        ck(pr(stellweg='ding_bad', dauer_min=3)[0] == 409 and datei() is None, 'PROBE_V1 scharf.json Eintrag false -> 409')
        for d_ in (0, 61, '5', True, 2.5, None):
            ck(pr(stellweg='ding_luefter', dauer_min=d_)[0] == 400 and datei() is None, 'PROBE_V1 dauer_min %r -> 400' % (d_,))
        for wie, b in (('stufe 2 bei einem Kontakt', {'stufe': 2}), ('stufe 0', {'stufe': 0}), ('delta am Schalter', {'delta': 10}),
                       ('trotz_sperre kein Bool', {'trotz_sperre': 'ja'}), ('ende kein Bool', {'ende': 'ja'}), ('von zu lang', {'von': 'x' * 80})):
            ck(pr(stellweg='ding_luefter', dauer_min=3, **b)[0] == 400 and datei() is None, 'PROBE_V1 %s -> 400' % wie)
        for wie, n_ in (('unbekannter Stellweg', 'ding_gibtsnicht'), ('Empfehlung kennt keine Probe', 'ding_empf'), ('kein Text', 7)):
            ck(pr(stellweg=n_, dauer_min=3)[0] == 400 and datei() is None, 'PROBE_V1 %s -> 400' % wie)
        st, a_ = pr(stellweg='ding_luefter', dauer_min=3, von='Werkzeug')
        d = datei() or {}
        e_ = (d.get('stellwege') or {}).get('ding_luefter') or {}
        ck(st == 200 and d.get('fassung') == PROBE_FASSUNG and e_.get('art') == 'schalter' and e_.get('stufe') == 1 and e_.get('delta') is None
           and e_.get('trotz_sperre') is False and e_.get('von') == 'Werkzeug' and e_.get('seit') == jetzt_iso(j[0]) and e_.get('bis') == jetzt_iso(j[0] + 180)
           and a_.get('probe') == e_, 'PROBE_V1 Schalter 3 min -> 200, Eintrag art schalter, stufe alle, seit/bis 3 min (%s)' % e_)
        st, a_ = pr(stellweg='ding_luefter', dauer_min=5, trotz_sperre=True)
        e_ = datei()['stellwege']['ding_luefter']
        ck(st == 200 and e_['bis'] == jetzt_iso(j[0] + 300) and e_['trotz_sperre'] is True and e_['von'] == 'App', 'PROBE_V1 zweite Probe ersetzt die erste (5 min, trotz_sperre)')
        st, a_ = pr(stellweg='heizkurve', dauer_min=4)
        e_ = datei()['stellwege'].get('heizkurve') or {}
        ck(st == 200 and e_.get('art') == 'zahl' and e_.get('delta') == PROBE_DELTA_VORGABE and e_.get('stufe') is None and 'ding_luefter' in datei()['stellwege'],
           'PROBE_V1 Zahl: delta Vorgabe 10, der andere Auftrag bleibt (%s)' % e_)
        for d_ in (0, 51, -51, '10', True):
            ck(pr(stellweg='heizkurve', dauer_min=4, delta=d_)[0] == 400, 'PROBE_V1 Zahl delta %r -> 400' % (d_,))
        ck(pr(stellweg='heizkurve', dauer_min=4, stufe=1)[0] == 400, 'PROBE_V1 stufe an der Zahl -> 400')
        ck(pr(stellweg='heizkurve', dauer_min=4, delta=-20)[0] == 200 and datei()['stellwege']['heizkurve']['delta'] == -20, 'PROBE_V1 Zahl delta -20 -> 200')
        ck(probe_art(dict(G_W, ziel={'art': 'speicher', 'regel': 'unbekannt_v9'})) is None and probe_art(G_W) == 'wp' and probe_art(G_H) == 'zahl' and probe_art({'schalten': {'art': 'leistung'}}) == 'schalter'
           and probe_art(G_E) is None and probe_art({'schalten': {'art': 'betriebsart', 'stufen': [{'id': 'a', 'wert': 'x'}]}}) == 'schalter', 'PROBE_V1 Art: WP nur mit bekannter Regel, Empfehlung keine, Betriebsart wie Schalter')
        ck(pr(stellweg='ding_bad', dauer_min=3)[0] == 409, 'PROBE_V1 zwei Kontakte, nicht scharf -> 409 (Reihenfolge: Werte vor scharf egal, scharf gilt)')
        st, a_ = pr(stellweg='sg_ready', dauer_min=50)
        ck(st == 200 and datei()['stellwege']['sg_ready']['art'] == 'wp' and datei()['stellwege']['sg_ready']['stufe'] is None, 'PROBE_V1 WP -> art wp, 50 min')
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T'})
        ck(pr(stellweg='ding_luefter', dauer_min=3)[0] == 409 and pr(stellweg='sg_ready', dauer_min=50)[0] == 200,
           'PROBE_V1 Not-Aus: Schalter -> 409, WP -> 200 (WP_NOT_AUS_V1)')
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T', 'art': NUR_ZEIGEN})
        ck(pr(stellweg='sg_ready', dauer_min=50)[0] == 409, 'NUR_ZEIGEN_V1 Probe: auch die WP -> 409')
        os.remove(os.path.join(ort, NOT_AUS_DATEI))
        # Zustand: probe, formel, satz
        kd = os.path.join(hs, 'treiber', 'sg_ready')
        os.makedirs(kd)
        kp = {'art': 'wp', 'phase': 'laeuft', 'grund': 'Test'}
        json.dump({'status': 'OK', 'stand': jetzt_iso(j[0] - 20), 'stufe': 1, 'probe': kp, 'soll': {'sg4': 'on'},
                   'formel': {'start': {'an': True, 'teile': {}}, 'stopp': [False, {}], 'freigabe': {'wert': 'on'}}}, open(os.path.join(kd, 'kanal.json'), 'w'))
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id'), 'regeln': ['a']})
        G_ = m.zustand()['geraete']
        gw = G_['sg_ready']
        ck(gw.get('formel') == {'start': True, 'stop': False, 'freigabe': None}, 'PROBE_V1 formel aus dem Kanal (an / Liste / wert, stopp als stop) (%s)' % gw.get('formel'))
        ck(gw.get('probe') == {'auftrag': datei()['stellwege']['sg_ready'], 'kanal': kp, 'klartext': None}, 'PROBE_V1 probe {auftrag, kanal} (V18: klartext null ohne probe_klartext)')
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id'), 'regeln': ['a']}, probe_klartext=lambda p_: 'K:%s' % p_.get('phase'))
        G2_ = m.zustand()['geraete']
        ck(G2_['sg_ready']['probe'].get('klartext') == 'K:laeuft' and 'klartext' not in G2_['ding_luefter']['probe'],
           'PROBE_KLARTEXT_V1 klartext aus probe_klartext(kanal.probe); ohne Feld probe im Kanal kein Schluessel (%s)' % G2_['sg_ready']['probe'])
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id'), 'regeln': ['a']}, probe_klartext=lambda p_: 1 / 0)
        ck(m.zustand()['geraete']['sg_ready']['probe'].get('klartext') is None, 'PROBE_KLARTEXT_V1 wirft probe_klartext -> null')
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id'), 'regeln': ['a']})
        ck(gw.get('soll') == {'sg4': 'on'} and G_['ding_luefter'].get('soll') is None, 'PROBE_V1 soll aus dem Kanal durchgereicht (dict), ohne Kanal null')
        json.dump({'status': 'OK', 'stand': jetzt_iso(j[0] - 20), 'stufe': 1, 'soll': 'on'}, open(os.path.join(kd, 'kanal.json'), 'w'))
        ck(m.zustand()['geraete']['sg_ready'].get('soll') is None, 'PROBE_V1 soll kein Objekt -> null')
        json.dump({'status': 'OK', 'stand': jetzt_iso(j[0] - 20), 'stufe': 1, 'probe': kp, 'soll': {'sg4': 'on'},
                   'formel': {'start': {'an': True, 'teile': {}}, 'stopp': [False, {}], 'freigabe': {'wert': None}}}, open(os.path.join(kd, 'kanal.json'), 'w'))
        ck(gw.get('satz') == {'id': 'waermepumpe', 'regeln': ['a']} and G_['ding_luefter'].get('satz') == {'id': 'luefter', 'regeln': ['a']},
           'PROBE_V1 satz aus geraet_satz.satz(geraet) des Standorts')
        k_w = {'satz_werte': {'input_number.t_ziel': {'state': '60.0'}, 'input_number.t_lauf': {'state': '30.0'}, 'input_number.t_reserve': {'state': '10'}}}
        ck(satz_werte(k_w) == k_w['satz_werte'] and satz_werte({'satz_werte': {'a.b': 5, 'c.d': {'state': '1'}}}) == {'c.d': {'state': '1'}}
           and all(satz_werte(a_) == {} for a_ in (None, {}, {'satz_werte': None}, {'satz_werte': [1]}, 'x')), 'SATZ_WERT_V1 die eingestellten Werte aus dem Kanal, sonst nichts')
        g_w = {'name': 'WP', 'ziel': {'art': 'speicher', 'w': {'puffer_ziel_temp': {'entity': 'input_number.t_ziel', 'vorgabe': 50}, 'akku_reserve': {'entity': 'input_number.t_reserve', 'vorgabe': 15}}},
               'schutz': {'min_lauf_min': {'entity': 'input_number.t_lauf', 'vorgabe': 45}}}
        A_w = types.SimpleNamespace(geraet=lambda i_: g_w); sm_ = m.satz_mod; m.satz_mod = None   # der echte Satz
        s1_, s2_, s3_ = m.geraet_satz(A_w, 'x', k_w) or '', m.geraet_satz(A_w, 'x', {'formel': None}) or '', m.geraet_satz(A_w, 'x') or ''
        ck(all(x_ in s1_ for x_ in ('bis 60 ', 'mindestens 30 Minuten', '(mindestens 10 %)')) and all(x_ in s2_ for x_ in ('bis 50 ', 'mindestens 45 Minuten', '(mindestens 15 %)')) and s2_ == s3_,
           'SATZ_WERT_V1 der Satz nennt die eingestellten Werte, ohne das Feld die Vorgaben (%s)' % s1_)
        m.satz_mod = sm_
        ck(G_['ding_luefter'].get('formel') is None and G_['ding_luefter'].get('probe') == {'auftrag': datei()['stellwege']['ding_luefter'], 'kanal': None},
           'PROBE_V1 ohne Kanal: formel null, probe.kanal null, auftrag aus probe.json')

        def wirft(g_):
            raise ValueError('kaputt')
        m.satz_mod = types.SimpleNamespace(satz=wirft)
        ck(m.zustand()['geraete']['sg_ready'].get('satz') is None, 'PROBE_V1 satz wirft -> null')
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'x': object()})
        ck(m.zustand()['geraete']['sg_ready'].get('satz') is None, 'PROBE_V1 satz nicht als JSON -> null')
        m.satz_mod = None
        m._satz_modul = lambda: (_ for _ in ()).throw(ImportError('basis.geraet_satz fehlt'))
        ck(m.zustand()['geraete']['sg_ready'].get('satz') is None, 'PROBE_V1 Modul fehlt -> null')
        del m._satz_modul
        import basis as _b0   # ZP KANN 8: Modul fehlt (Import scheitert) -> null, sys.path waechst nicht je Zustand
        alt0_m, alt0_a = sys.modules.get('basis.geraet_satz', 0), getattr(_b0, 'geraet_satz', 0)
        sys.modules['basis.geraet_satz'] = None
        if alt0_a != 0:
            delattr(_b0, 'geraet_satz')
        try:
            m.zustand()
            n_p = len(sys.path)
            m.zustand()
            m.zustand()
            ck(len(sys.path) == n_p and m.zustand()['geraete']['sg_ready'].get('satz') is None, 'PROBE_V1 ZP KANN 8: Modul fehlt -> null, sys.path waechst nicht')
        finally:
            if alt0_m == 0:
                sys.modules.pop('basis.geraet_satz', None)
            else:
                sys.modules['basis.geraet_satz'] = alt0_m
            if alt0_a != 0:
                _b0.geraet_satz = alt0_a
        import basis as _b
        fake = types.ModuleType('basis.geraet_satz')
        fake.satz = lambda g_: {'geladen': True}
        alt_mod, alt_attr = sys.modules.get('basis.geraet_satz'), getattr(_b, 'geraet_satz', None)
        sys.modules['basis.geraet_satz'] = fake
        _b.geraet_satz = fake
        try:
            ck(m.zustand()['geraete']['sg_ready'].get('satz') == {'geladen': True}, 'PROBE_V1 satz: Import ueber basis wie geraete_tabelle')
        finally:
            if alt_mod is None:
                sys.modules.pop('basis.geraet_satz', None)
            else:
                sys.modules['basis.geraet_satz'] = alt_mod
            if alt_attr is None:
                delattr(_b, 'geraet_satz')
            else:
                _b.geraet_satz = alt_attr
        # ende
        st, a_ = pr(stellweg='ding_luefter', ende=True)
        ck(st == 200 and 'ding_luefter' not in datei()['stellwege'] and 'heizkurve' in datei()['stellwege'], 'PROBE_V1 ende -> 200, nur dieser Eintrag weg')
        st, a_ = pr(stellweg='ding_luefter', ende=True)
        ck(st == 200 and a_.get('hinweis') and a_.get('probe') is None, 'PROBE_V1 ende ohne Eintrag -> 200 mit Hinweis')
        ck(pr(stellweg='ding_bad', ende=True)[0] == 200, 'PROBE_V1 ende geht auch ohne scharf')
        json.dump({'fassung': 'PROBE_V0', 'stellwege': {'heizkurve': {'art': 'zahl'}}}, open(pp, 'w'))
        ck(m.zustand()['geraete']['heizkurve']['probe']['auftrag'] is None, 'PROBE_V1 fremde Fassung von probe.json: kein Auftrag')
        open(pp, 'w').write('{kaputt')
        ck(m.zustand()['geraete']['heizkurve']['probe']['auftrag'] is None and pr(stellweg='heizkurve', dauer_min=4)[0] == 200
           and datei()['stellwege']['heizkurve']['art'] == 'zahl', 'PROBE_V1 kaputte probe.json: kein Auftrag; neue Probe schreibt sie neu')
        lg = open(os.path.join(ort, 'lauf', 'ereignisse.log')).read()
        ck('SCHUTZ: probe heizkurve 4 min' in lg and 'SCHUTZ: probe ding_luefter ende' in lg and S not in lg, 'PROBE_V1 SCHUTZ-Zeilen im Log, nie der Schluessel')
        # Rueckweg: PROBE = False -> 404, Felder fehlen
        PROBE = False
        try:
            st, a_ = pr(stellweg='heizkurve', dauer_min=4)
            g_ = m.zustand()['geraete']['heizkurve']
        finally:
            PROBE = True
        ck(st == 404 and not any(k_ in g_ for k_ in ('soll', 'formel', 'probe', 'satz')), 'PROBE_V1 Schalter aus: POST probe 404, Felder formel/probe/satz fehlen (%s)' % st)
        ck(POST_PFADE == ('/api/v1/not_aus', '/api/v1/not_aus_aufheben', '/api/v1/scharf'), 'PROBE_V1 POST_PFADE bleibt bei drei (der vierte Pfad haengt am Schalter)')
    finally:
        if m is not None and m.server is not None:
            m.server.shutdown()
        if alt_env is not None:
            os.environ[MARKER_UMGEBUNG] = alt_env


def selbsttest_v16_zp(ck, m, A, j, hs, an, kh, ort, sw_s, kd_s, et, sd, pa, po, BASIS, G_S, post, get, lesen):   # MOTOR_V16 Nachbesserung ZP
    global ERSETZEN_TEST, EINSTELLUNG_ROLLE, ENTFERNEN_RUECKZUG, STANDORT_LAGE_ZUSTAND, ANMELDUNG_ABLAUF, EINSTELLUNG_DA
    pk = os.path.join(kd_s, 'kanal.json')

    def kanal_s(**kw):
        json.dump(dict({'status': 'OK', 'stand': jetzt_iso(j[0]), 'stufe': 0}, **kw), open(pk, 'w'))
    kanal_s()
    # M3 ERSETZEN_TEST_V1: Ersetzen (andere Entity) verwirft den bestandenen Test -> Scharf geht nicht ohne neuen Test
    G_S2 = json.loads(json.dumps(G_S))
    G_S2['schalten']['kontakte'][0]['entity'] = 'switch.v_spuel_neu'
    bf = '20261215_120000_%s_bericht.json' % sw_s
    json.dump({'fassung': TEST_FASSUNG, 'stellweg': sw_s, 'steller': 'ha_profil', 'ergebnis': 'bestanden', 'geprueft_am': jetzt_iso(j[0])}, open(os.path.join(et, bf), 'w'))
    m._tests()[sw_s] = {'phase': 'bestanden', 'stand': jetzt_iso(j[0]), 'grund': None, 'pid': None}
    pf_ = os.path.join(ort, PLAN_AUFTRAG_DATEI)   # PLAN_ANSTOSS_V1
    if os.path.exists(pf_):
        os.remove(pf_)
    st_v, a_v = post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': True, 'von': 'T'})
    pa_ = json.load(open(pf_)) if os.path.isfile(pf_) else {}
    ck(st_v == 200 and pa_.get('grund') == 'scharf %s an' % sw_s, 'PLAN_ANSTOSS_V1 Einschalten eines Geraets -> Auftrag (%s)' % pa_)
    os.remove(pf_) if os.path.exists(pf_) else None
    st_w, _w = post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': True, 'von': 'T'})
    ck(st_w == 200 and not os.path.exists(pf_), 'PLAN_ANSTOSS_V1 Einschalten, schon an -> kein neuer Auftrag')
    post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': False, 'von': 'T'})
    ck(st_v == 200 and test_bestanden(hs, sw_s, 'ha_profil', j[0])['bestanden_am'] is not None and m.geraet_test(sw_s)['phase'] == 'bestanden',
       'ERSETZEN_TEST_V1 Vorbedingung: Test bestanden, Scharf an geht (%s %s)' % (st_v, a_v.get('grund') or a_v.get('fehler')))
    # TEST_BLEIBT_V1: nur der Rang und die Uhrzeit -> der Test gilt weiter, Einschalten geht sofort
    G_P = json.loads(json.dumps(G_S))
    G_P.update(rang=(G_S.get('rang') or 0) + 1, ziel=dict(G_S['ziel'], fertig_bis='19:00'))
    r_g = [post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': g_, 'id': 'spuel_maschine', 'von': 'Admin'}) for g_ in (G_P, G_S)]
    r_s = post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': True, 'von': 'T'})
    post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': False, 'von': 'T'})
    ck([(x_[0], x_[1].get('test_gilt')) for x_ in r_g] == [(200, True)] * 2 and r_s[0] == 200 and os.path.exists(os.path.join(et, bf)) and m.geraet_test(sw_s)['phase'] == 'bestanden',
       'TEST_BLEIBT_V1 nur Rang und Uhrzeit geaendert -> der bestandene Test gilt weiter (%s, scharf %s)' % ([x_[0] for x_ in r_g], r_s[0]))
    ck([schalt_gleich(G_S, x_) for x_ in (dict(G_S), dict(G_S, name='x', rang=1, woraus={}, ziel=dict(G_S['ziel'], fertig_bis='1:00', fertig_regeln=[{'ab': '06:00', 'bis': '12:00'}], kwh=2)), dict(G_S, ziel=dict(G_S['ziel'], modus='fernstart')), dict(G_S, schalten={}), dict(G_S, leistung={}), dict(G_S, ziel={}), dict(G_S, schutz={}), dict(G_S, neu=1), None)]
       == [True, True] + [False] * 7 and not schalt_gleich(None, None), 'TEST_BLEIBT_V1 schalt_gleich: jedes andere Feld verlangt einen neuen Test')
    st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S2, 'von': 'Admin'})
    if SCHARF_WAISE:   # SCHARF_WAISE_V1: ein eingeschaltetes Geraet, das der Standort nicht mehr kennt
        w_ = scharf_lesen(ort) or {}
        sd_ = os.path.join(ort, SCHARF_DATEI)
        json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': dict(w_, ding_weg={'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T', 'grund': 'x'})}, open(sd_, 'w'))
        r_w = [post('/api/v1/scharf', {'stellweg': n_, 'scharf': s_, 'von': 'T'})[0] for n_, s_ in (('ding_weg', True), ('ding_weg', False), ('ding_nie', False))]
        ck(r_w == [400, 200, 400] and scharf_lesen(ort)['ding_weg']['scharf'] is False, 'SCHARF_WAISE_V1 ausschalten geht, einschalten nie, Unbekanntes nie (%s)' % r_w)
        json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': w_}, open(sd_, 'w'))
    st2, a2 = post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': True, 'von': 'T'})
    ck(st == 200 and 'test_gilt' not in a_ and test_bestanden(hs, sw_s, 'ha_profil', j[0])['bestanden_am'] is None and not os.path.exists(os.path.join(et, bf))
       and os.path.exists(os.path.join(sd, 'tests', bf)) and m.geraet_test(sw_s)['phase'] == 'keiner' and st2 != 200 and m.zustand()['geraete'][sw_s]['scharf'] is False,
       'ERSETZEN_TEST_V1 Ersetzen -> Bericht in die Sicherung, Test-Phase keiner, Scharf an danach abgelehnt (%s / scharf %s %s)' % (st, st2, a2.get('grund')))
    post('/api/v1/scharf', {'stellweg': sw_s, 'scharf': False, 'von': 'T'})
    m._tests()[sw_s] = {'phase': 'laeuft', 'stand': jetzt_iso(j[0]), 'start': jetzt_iso(j[0]), 'grund': None, 'pid': os.getpid()}
    m._test_lebt = lambda pid, sw: pid == os.getpid()
    v_o, v_a = lesen(po), lesen(pa)
    r1 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S})
    r2 = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})
    ck(r1[0] == 409 and r2[0] == 409 and 'Test' in str(r1[1].get('grund')) and lesen(po) == v_o and lesen(pa) == v_a,
       'ERSETZEN_TEST_V1 Ersetzen/Entfernen waehrend des eigenen Tests -> 409, nichts geschrieben (%s %s)' % (r1[0], r2[0]))
    m._tests().pop(sw_s, None)
    # S1 ENTFERNEN_RUECKZUG_V1: eigener Wert steht noch -> 409
    kanal_s(stellt_hier={'switch.v_spuel_neu': 'off'})
    r1 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S})
    r2 = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})
    ck(r1[0] == 409 and r2[0] == 409 and 'R\u00fcckzug' in str(r1[1].get('grund')) and 'switch.v_spuel_neu' in str(r2[1].get('grund')) and lesen(po) == v_o and lesen(pa) == v_a,
       'ENTFERNEN_RUECKZUG_V1 stellt_hier nicht leer -> Ersetzen und Entfernen 409, nichts geschrieben (%s)' % r2[1].get('grund'))
    open(pk, 'w').write('{kaputt')
    r2 = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})
    ck(r2[0] == 409 and 'unlesbar' in str(r2[1].get('grund')) and lesen(po) == v_o, 'ENTFERNEN_RUECKZUG_V1 Kanal unlesbar -> 409 (%s)' % r2[1].get('grund'))
    os.remove(pk)
    ck(m._rueckzug_offen(sw_s) is None, 'ENTFERNEN_RUECKZUG_V1 Kanal fehlt -> frei')
    kanal_s(stellt_hier={})
    ck(post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S2})[0] == 200, 'ENTFERNEN_RUECKZUG_V1 stellt_hier leer -> Ersetzen 200')
    # M2 EINSTELLUNG_ROLLE_V1: GET mit entity und nur_rolle; POST fuer eine Einstellung am Regler -> 400
    A.EIN = [{'id': 'puffer_max_c', 'text': 'Puffer h\u00f6chstens'}, {'id': 'holz_reserve_k', 'text': 'Holz-Reserve', 'rolle': 'regler.holz_reserve_k'},
             {'id': 'akku_reserve_pct', 'text': 'Akku-Reserve', 'rolle': None, 'nur_rolle': True}]
    A.EIN_ENT = {'holz_reserve_k': 'input_number.v_holz'}
    try:
        e_ = get(STANDORT_PFAD)[1].get('einstellungen')
        ck([(x_.get('id'), x_.get('entity'), x_.get('nur_rolle')) for x_ in e_ or []] == [('puffer_max_c', None, False), ('holz_reserve_k', 'input_number.v_holz', False), ('akku_reserve_pct', None, True)]
           and all(sorted(x_) == ['entity', 'entity_da', 'id', 'nur_rolle', 'quelle', 'wert'] for x_ in e_), 'EINSTELLUNG_ROLLE_V1 GET einstellungen je Eintrag {id, wert, quelle, entity, nur_rolle, entity_da} (%s)' % e_)
        ck([x_.get('entity_da') for x_ in e_] == [None, True, None], 'EINSTELLUNG_DA_V1 GET entity_da: Entity in HA -> true, ohne Entity -> null (%s)' % e_)
        v_o, v_a = lesen(po), lesen(pa)
        for w_ in ({'holz_reserve_k': 5}, {'akku_reserve_pct': 20}, {'puffer_max_c': 70, 'holz_reserve_k': 5}):
            st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': w_})
            ck(st == 400 and 'wird in Home Assistant am Regler eingestellt' in str(a_.get('befund')) and a_.get('befunde') and a_.get('ok') is False
               and lesen(po) == v_o and lesen(pa) == v_a, 'EINSTELLUNG_ROLLE_V1 %s -> 400 mit Klartext-Befund, nichts geschrieben (%s)' % (w_, a_.get('befund')))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': None, 'puffer_max_c': 70}})
        ck(st == 200 and json.load(open(po))['einstellungen'] == {'puffer_max_c': 70}, 'EINSTELLUNG_ROLLE_V1 null fuer eine Einstellung am Regler (Wert weg) und eine ohne Regler -> 200 (%s)' % a_)
        EINSTELLUNG_ROLLE = False
        try:
            e0_ = get(STANDORT_PFAD)[1].get('einstellungen')
            st0 = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': 5}})[0]
        finally:
            EINSTELLUNG_ROLLE = True
        ck(st0 == 200 and all(sorted(x_) == ['id', 'quelle', 'wert'] for x_ in e0_), 'EINSTELLUNG_ROLLE_V1 Schalter aus: GET ohne entity/nur_rolle, POST wie vorher (%s)' % st0)
        post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': None}})
        # EINSTELLUNG_DA_V1: eine Rolle zaehlt nur als Quelle, wenn HA ihre Entity kennt
        HA_DA = m.ha_da
        HA_DA['n'] = 0
        e_ = get(STANDORT_PFAD)[1].get('einstellungen')
        ck(HA_DA['n'] == 1, 'EINSTELLUNG_DA_V1 GET liest HA genau einmal je Anfrage (%d)' % HA_DA['n'])
        HA_DA['ids'] = {'sensor.anderes'}   # fremder Standort: der Regler fehlt in HA
        e_ = get(STANDORT_PFAD)[1].get('einstellungen')
        ck([(x_.get('id'), x_.get('entity'), x_.get('entity_da')) for x_ in e_] == [('puffer_max_c', None, None), ('holz_reserve_k', 'input_number.v_holz', False), ('akku_reserve_pct', None, None)],
           'EINSTELLUNG_DA_V1 GET Entity fehlt in HA -> entity_da false (%s)' % e_)
        HA_DA['n'] = 0
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': 5, 'puffer_max_c': 71}})
        ck(st == 200 and json.load(open(po))['einstellungen'] == {'holz_reserve_k': 5, 'puffer_max_c': 71} and HA_DA['n'] == 1
           and [(x_['id'], x_['quelle'], x_['wert']) for x_ in get(STANDORT_PFAD)[1]['einstellungen']][:2] == [('puffer_max_c', 'app', 71), ('holz_reserve_k', 'app', 5)],
           'EINSTELLUNG_DA_V1 POST Zahl fuer eine Rolle, deren Entity HA nicht kennt -> 200, App-Wert, HA einmal gelesen (%s %s %d)' % (st, a_, HA_DA['n']))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'akku_reserve_pct': 20}})
        ck(st == 400 and 'am Regler eingestellt' in str(a_.get('befund')), 'EINSTELLUNG_DA_V1 nur_rolle ohne Entity -> weiter 400 (%s)' % st)
        A.EIN_ENT['akku_reserve_pct'] = 'input_number.v_akku'   # nur_rolle mit zugeordneter Entity, die HA nicht kennt
        v_o, v_a = lesen(po), lesen(pa)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'akku_reserve_pct': 20}})
        ck(st == 400 and 'am Regler eingestellt' in str(a_.get('befund')) and lesen(po) == v_o and lesen(pa) == v_a,
           'EINSTELLUNG_DA_V1 nur_rolle mit fehlender Entity -> 400, nichts geschrieben (%s)' % st)
        del A.EIN_ENT['akku_reserve_pct']
        HA_DA['n'] = 0
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': None}})
        ck(st == 200 and HA_DA['n'] == 0 and json.load(open(po))['einstellungen'] == {'puffer_max_c': 71}, 'EINSTELLUNG_DA_V1 null fragt HA nicht (%s %d)' % (st, HA_DA['n']))
        for was_, ids_, tot_ in (('HA nicht erreichbar', {'sensor.anderes'}, True), ('HA-Liste leer', set(), False)):
            HA_DA['ids'], HA_DA['tot'] = ids_, tot_
            e_ = get(STANDORT_PFAD)[1].get('einstellungen')
            v_o, v_a = lesen(po), lesen(pa)
            st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': 5}})
            ck([x_.get('entity_da') for x_ in e_] == [None, None, None] and st == 400 and 'unklar' in str(a_.get('befund')) and 'nicht erreichbar' in str(a_.get('grund'))
               and lesen(po) == v_o and lesen(pa) == v_a, 'EINSTELLUNG_DA_V1 %s -> entity_da null, POST 400 (lieber ablehnen), nichts geschrieben (%s %s)' % (was_, st, a_.get('befund')))
        HA_DA['ids'], HA_DA['tot'] = {'sensor.anderes'}, False
        EINSTELLUNG_DA = False
        try:
            e0_ = get(STANDORT_PFAD)[1].get('einstellungen')
            st0, a0_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'holz_reserve_k': 5}})
        finally:
            EINSTELLUNG_DA = True
        ck(st0 == 400 and all('entity_da' not in x_ for x_ in e0_) and 'am Regler eingestellt' in str(a0_.get('befund')) and HA_UNKLAR not in str(a0_.get('befund')),
           'EINSTELLUNG_DA_V1 Schalter aus: GET ohne entity_da, Rolle mit Entity -> 400 wie vorher (%s %s)' % (st0, a0_.get('befund')))
        HA_DA['n'] = 0
        A.EIN_ENT = {}
        get(STANDORT_PFAD)
        ck(HA_DA['n'] == 0, 'EINSTELLUNG_DA_V1 ohne zugeordnete Entity fragt GET HA nicht')
        # EINSTELLUNG_DA_V1 Lage 'fremder Standort ohne Regler' mit dem Katalog des Referenzstandorts (12 Einstellungen der Gruppe eigen, eine nur_rolle): 11 als App-Wert
        kp_ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'anlage', 'katalog.json')
        if os.path.isfile(kp_):   # die feste Liste unten = der Katalog des Baums (in den Mutanten-Kopien fehlt er -- dann nur die Liste)
            K_ = json.load(open(kp_, encoding='utf-8'))
            ck([(x_['id'], K_['eintraege'][x_['rolle']]['eid'] if x_.get('rolle') else None, x_.get('nur_rolle') is True) for x_ in K_['einstellungen']] == KATALOG_EIN_REFERENZ,
               'EINSTELLUNG_DA_V1 die Liste des Selbsttests = Katalog des Referenzstandorts (anlage/katalog.json)')
        post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': None}})
        A.EIN = [{'id': i_, 'text': 'T ' + i_, 'nur_rolle': n_} for i_, _e, n_ in KATALOG_EIN_REFERENZ]
        A.EIN_ENT = {i_: e_ for i_, e_, _n in KATALOG_EIN_REFERENZ}
        HA_DA['ids'] = {'sensor.anderes'}
        e_ = get(STANDORT_PFAD)[1].get('einstellungen')
        frei_ = sorted(i_ for i_, _e, n_ in KATALOG_EIN_REFERENZ if not n_)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {i_: 10 for i_ in frei_}})
        e2_ = get(STANDORT_PFAD)[1].get('einstellungen')
        st2, a2_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'akku_reserve_pct': 20}})
        ck(len(e_) == len(KATALOG_EIN_REFERENZ) == 17 and len(frei_) == 16 and all(x_['entity_da'] is (False if x_['entity'] else None) for x_ in e_) and st == 200 and sorted(json.load(open(po))['einstellungen']) == frei_
           and sorted(x_['id'] for x_ in e2_ if x_['quelle'] == 'app') == frei_ and st2 == 400,
           'EINSTELLUNG_DA_V1 fremder Standort ohne Regler: 16 Einstellungen (V18: Katalog V38; 20d: Holzpreis; 20c: evcc-Reserve; V59: Hausanschluss) als App-Wert angenommen, nur_rolle 400 (%s %s %s)' % (st, a_.get('befund'), st2))
        post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {i_: None for i_ in frei_}})
        A.EIN, A.EIN_ENT = _AnlageStandort.EIN, {}
        post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': None}})
        HA_DA['ids'] = {'input_number.v_holz', 'sensor.anderes'}
    finally:
        A.EIN, A.EIN_ENT = _AnlageStandort.EIN, {}
    # S3 STANDORT_LAGE_ZUSTAND_V1: standort_lage nur mit Overlay; angewandt gemessen; grund aus standort_lage.json
    md = hashlib.md5(open(po, 'rb').read()).hexdigest()[:8]
    d_ = json.load(open(pa))
    d_['app_overlay'] = {'stand': None, 'md5': md}
    json.dump(d_, open(pa, 'w'))
    ck(m.zustand().get('standort_lage') == {'overlay': True, 'angewandt': True, 'grund': None}, 'STANDORT_LAGE_ZUSTAND_V1 anlage.json traegt das md5 des Overlays -> angewandt, grund null (%s)' % m.zustand().get('standort_lage'))
    json.dump(BASIS, open(pa, 'w'))
    pl = os.path.join(an, LAGE_DATEI)
    json.dump({'fassung': LAGE_FASSUNG, 'overlay': True, 'angewandt': False, 'grund': 'T4 mit Overlay: Probe', 'md5': md, 'stand': jetzt_iso(j[0])}, open(pl, 'w'))
    ck(m.zustand().get('standort_lage') == {'overlay': True, 'angewandt': False, 'grund': 'T4 mit Overlay: Probe'}, 'STANDORT_LAGE_ZUSTAND_V1 anlage.json = Basis -> nicht angewandt, grund aus standort_lage.json')
    json.dump({'fassung': LAGE_FASSUNG, 'overlay': True, 'angewandt': False, 'grund': 'T4 mit Overlay: alt', 'md5': '00000000', 'stand': jetzt_iso(j[0])}, open(pl, 'w'))
    sl_ = m.zustand().get('standort_lage') or {}
    ck(sl_.get('angewandt') is False and 'Grund unbekannt' in str(sl_.get('grund')), 'STANDORT_LAGE_ZUSTAND_V1 standort_lage.json meint ein anderes Overlay -> eigener Grund (%s)' % sl_.get('grund'))
    d_['app_overlay'] = {'stand': None, 'md5': 'ffffffff'}
    json.dump(d_, open(pa, 'w'))
    sl_ = m.zustand().get('standort_lage') or {}
    ck(sl_.get('angewandt') is False and 'anderes Overlay' in str(sl_.get('grund')), 'STANDORT_LAGE_ZUSTAND_V1 anlage.json mit fremdem md5 -> nicht angewandt (%s)' % sl_.get('grund'))
    STANDORT_LAGE_ZUSTAND = False
    try:
        z0_ = m.zustand()
    finally:
        STANDORT_LAGE_ZUSTAND = True
    ck('standort_lage' not in z0_, 'STANDORT_LAGE_ZUSTAND_V1 Schalter aus -> Feld fehlt')
    ov_ = lesen(po)
    os.remove(po)
    ck('standort_lage' not in m.zustand(), 'STANDORT_LAGE_ZUSTAND_V1 ohne Overlay -> Feld fehlt')
    open(po, 'wb').write(ov_)
    os.remove(pl)
    # S4 ANMELDUNG_ABLAUF_V1: die Anmeldung laeuft fertig_bis + 6 h ab (ohne fertig_bis seit + 30 h), Grund im Zustand
    kanal_s(einmal={'phase': 'laeuft', 'start': None, 'fertig_bis': None})
    st, a_ = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, 'fertig_bis': jetzt_iso(j[0] + 3600)})
    j[0] += 3600 + ANMELDUNG_ABLAUF_H * 3600 - 10
    kanal_s(einmal={'phase': 'laeuft', 'start': None, 'fertig_bis': None})
    ck(st == 200 and m.anmeldung_aufraeumen() == [] and sw_s in anmeldung_lesen(ort) and 'anmeldung_ende' not in m.zustand()['geraete'][sw_s],
       'ANMELDUNG_ABLAUF_V1 vor fertig_bis + 6 h: bleibt, kein Feld anmeldung_ende')
    j[0] += 20
    w_ = m.anmeldung_aufraeumen()
    ae_ = m.zustand()['geraete'][sw_s].get('anmeldung_ende') or {}
    ck(w_ == [sw_s] and sw_s not in anmeldung_lesen(ort) and m.zustand()['geraete'][sw_s]['anmeldung'] is None and 'abgelaufen' in str(ae_.get('grund'))
       and ae_.get('um') == jetzt_iso(j[0]) and 'SCHUTZ: anmeldung %s abgelaufen' % sw_s in open(os.path.join(ort, 'lauf', 'ereignisse.log')).read(),
       'ANMELDUNG_ABLAUF_V1 fertig_bis + 6 h vorbei, nie fertig -> geloescht, Grund im Zustand und im Log (%s)' % ae_)
    st, a_ = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})
    st2, a2 = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
    ck(st == 200 and st2 == 200 and 'anmeldung_ende' not in m.zustand()['geraete'][sw_s], 'ANMELDUNG_ABLAUF_V1 neue Anmeldung -> der alte Grund faellt weg (auch nach Abmelden)')
    post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})
    j[0] += (ANMELDUNG_OHNE_BIS_H + ANMELDUNG_ABLAUF_H) * 3600 - 10
    kanal_s(einmal={'phase': 'laeuft', 'start': None, 'fertig_bis': None})
    ck(m.anmeldung_aufraeumen() == [] and sw_s in anmeldung_lesen(ort), 'ANMELDUNG_ABLAUF_V1 ohne fertig_bis: vor seit + 30 h bleibt')
    j[0] += 20
    ck(m.anmeldung_aufraeumen() == [sw_s] and sw_s not in anmeldung_lesen(ort) and 'seit + 24 h' in str((m.zustand()['geraete'][sw_s].get('anmeldung_ende') or {}).get('grund')),
       'ANMELDUNG_ABLAUF_V1 ohne fertig_bis: nach seit + 30 h geloescht')
    j[0] += ANMELDUNG_ENDE_HALTEN_S + 10
    kanal_s()
    ck('anmeldung_ende' not in m.zustand()['geraete'][sw_s], 'ANMELDUNG_ABLAUF_V1 der Grund steht 24 h')
    ck(anmeldung_abgelaufen({'seit': 'x'}, j[0]) and anmeldung_abgelaufen(None, j[0]) and anmeldung_abgelaufen({'seit': jetzt_iso(j[0]), 'fertig_bis': None}, j[0]) is None,
       'ANMELDUNG_ABLAUF_V1 ohne lesbare Zeit -> sofort; frische Anmeldung -> nicht')
    ANMELDUNG_ABLAUF = False
    try:
        schutz_atomar(os.path.join(ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {sw_s: {'seit': jetzt_iso(j[0] - 90 * 3600), 'fertig_bis': None, 'von': 'T'}}})
        w0_ = m.anmeldung_aufraeumen()
    finally:
        ANMELDUNG_ABLAUF = True
    ck(w0_ == [] and sw_s in anmeldung_lesen(ort), 'ANMELDUNG_ABLAUF_V1 Schalter aus -> kein Ablauf (wie vorher)')
    os.remove(os.path.join(ort, ANMELDUNG_DATEI))


class _AnlageStandort(_AnlageProbe):   # MOTOR_V16: dazu merge_app (Attrappe nach der Vertrags-Signatur BAU2B_V1 par. 1) und ziel()
    K_ZIELE = {'optimierung': {'werte': ['kosten', 'netz'], 'vorgabe': 'kosten'}}
    EIN = [{'id': 'puffer_max_c', 'text': 'x'}]   # Nachbesserung ZP (EINSTELLUNG_ROLLE_V1): Katalogfelder je Einstellung
    EIN_ENT = {}   # EINSTELLUNG_ROLLE_V1: id -> Entity der Rolle

    def einstellung_entity(s, id_):
        if id_ not in [x_['id'] for x_ in s.EIN]:
            raise KeyError(id_)
        return s.EIN_ENT.get(id_)

    def katalog(s):
        return dict(s.K, ziele=s.K_ZIELE, plaetze={'netz': {}}, eintraege={})

    def ziel(s, n):
        return (json.load(open(os.path.join(s.o, 'anlage.json'))).get('ziele') or {}).get(n, s.K_ZIELE[n]['vorgabe'])

    @staticmethod
    def geraet_erweiterbar(d, kat=None):   # GERAET_AN_V1
        return None if d.get('art') == 'verbraucher' and (d.get('geraet') or {}).get('stellweg') is None else 'kein Geraet'

    @staticmethod
    def merge_app(basis, overlay):
        m = json.loads(json.dumps(basis))
        if overlay is None:
            return m, []
        bef = []
        ids = {d.get('id') for d in m.get('dinge') or []}
        for d in overlay.get('dinge_dazu') or []:
            z_ = next((x for x in m.get('dinge') or [] if x.get('id') == d.get('id')), None) if d.get('an') else None   # GERAET_AN_V1
            if z_ is not None:
                z_['geraet'] = d['geraet']
                continue
            if d.get('id') in ids:
                bef.append('Overlay: %s schon in der Basis' % d.get('id'))
                continue
            m.setdefault('dinge', []).append(d)
        for k_, v_ in (overlay.get('stellwege') or {}).items():
            m.setdefault('stellwege', {}).setdefault(k_, v_)
        for k_, v_ in (overlay.get('ziele') or {}).items():
            if v_ not in _AnlageStandort.K_ZIELE.get(k_, {}).get('werte', []):
                bef.append('Overlay: Ziel %s=%s nicht im Katalog' % (k_, v_))
                continue
            m.setdefault('ziele', {})[k_] = v_
        ei = {}
        for k_, v_ in (overlay.get('einstellungen') or {}).items():
            if not 0 <= v_ <= 100:
                bef.append('Overlay: Einstellung %s ausser Bereich' % k_)
                continue
            ei[k_] = v_
        m['einstellungen'] = ei
        m['app_overlay'] = {'stand': overlay.get('stand'), 'md5': 'x'}
        return m, bef

    def einstellungen(s, lesen=None):
        e_ = json.load(open(os.path.join(s.o, 'anlage.json'))).get('einstellungen') or {}
        return [dict(x_, wert=e_.get(x_['id'], 80), quelle='app' if x_['id'] in e_ else 'vorgabe', entity=s.EIN_ENT.get(x_['id'])) for x_ in s.EIN]


def selbsttest_uebernahme(ck, tmp):   # MOTOR_V20 UEBERNAHME_APP_V1: mit dem echten basis/anlage.py, basis/uebernahme.py und dem Katalog neben motor/
    import http.client
    import importlib.util
    import secrets
    global ZURUECK_GANZ, UEBERNAHME_APP, ROLLEN_APP, KENNWERTE_APP, SCHALTWEG_NEU, ANZEIGE_APP, BOERSE_ANZEIGE, PV_VORSCHAU
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qa, qu, qk = (os.path.join(root, 'basis', 'anlage.py'), os.path.join(root, 'basis', 'uebernahme.py'), os.path.join(root, 'anlage', 'katalog.json'))
    if not all(os.path.isfile(x_) for x_ in (qa, qu, qk)):
        ck(False, 'UEBERNAHME_APP_V1: basis/anlage.py, basis/uebernahme.py oder anlage/katalog.json fehlt neben motor/')
        return
    hs = os.path.join(tmp, 'hs_ueb')
    ort, an, kf = os.path.join(hs, 'motor'), os.path.join(hs, 'anlage'), os.path.join(tmp, 'konfig_ueb')
    for d_ in (ort, an, kf):
        os.makedirs(d_)
    shutil.copyfile(qk, os.path.join(an, 'katalog.json'))
    KAT = json.load(open(qk, encoding='utf-8'))
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    alt_env = {k_: os.environ.get(k_) for k_ in ('ANLAGE_DIR', 'ES_KONFIG', MARKER_UMGEBUNG)}
    os.environ['ANLAGE_DIR'], os.environ['ES_KONFIG'] = an, kf
    os.environ.pop(MARKER_UMGEBUNG, None)
    sp_ = importlib.util.spec_from_file_location('motor_selbst_anlage', qa)
    A = importlib.util.module_from_spec(sp_)
    sp_.loader.exec_module(A)
    netz = lambda pre, kw=True: {'id': 'netz', 'art': 'quelle', 'platz': 'netz', 'text': 'Netz', 'kennwerte': {'bezug_ct_kwh': 30} if kw else {}, 'rollen': {'w': 'sensor.%s_netz_w' % pre}}
    dose = {'id': 'dose', 'art': 'verbraucher', 'platz': None, 'text': 'Steckdose', 'kennwerte': {}, 'rollen': {'w': 'sensor.dose_w'},
            'stellweg': {'art': 'entity', 'entity': 'switch.dose', 'woerter': {'aus': 'off', 'an': 'on'}, 'normal': {'wort': 'aus', 'text': 'aus'}, 'ablauf_s': 300,
                         'integration': 'test', 'geraet': 'g1'}}
    BZ = {b_: False for b_ in KAT.get('bausteine') or {}}
    P = {'version': 'T', 'standort': 'Pruefstandort der App (Attrappe)', 'dinge': [netz('pruef')], 'bausteine': BZ, 'nicht_scharf': {n_: 'Attrappe' for n_ in KAT.get('stellwege') or {}}}
    SE = {'entwurf': True, 'standort': 'Haus Test', 'dinge': [netz('haus'), dose], 'bausteine': dict(BZ), 'ziele': {}, 'stellwege': {'ding_dose': 'ha_profil'},
          'stellen_sperre': {'integrationen': [], 'geraete': []}}
    pa, pb, mk = os.path.join(an, 'anlage.json'), os.path.join(an, BASIS_DATEI), os.path.join(an, UEB_MARKE)
    PB = (json.dumps(P, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
    open(pa, 'wb').write(PB)
    j = [float(int(time.time()))]
    m = None
    try:
        m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
                  basis=(A, _TreiberAttrappe), uhr=lambda: j[0])
        m.herzschlag = j[0]
        port = m.http_start()
        S = secrets.token_hex(32)
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
            f.write(S + '\n')

        def post(pfad, body, kopf=True):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
            b = json.dumps(body).encode()
            h_ = {'Content-Length': str(len(b))}
            if kopf:
                h_[SCHLUESSEL_KOPF] = S
            c.request('POST', pfad, body=b, headers=h_)
            r = c.getresponse()
            out = (r.status, json.loads(r.read().decode('utf-8')))
            c.close()
            return out
        lesen = lambda p_: open(p_, 'rb').read() if os.path.exists(p_) else None

        def modell():   # ANZEIGE_MODELL_V1: GET /api/v1/anzeige -> (Status, Antwort, {Ding: {Feld: Entity}})
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
            c.request('GET', ANZEIGE_PFAD)
            r_ = c.getresponse(); d_ = json.loads(r_.read().decode('utf-8')); c.close()
            return r_.status, d_, {x_['id']: {f_: w_.get('entity_id') for f_, w_ in x_['rollen'].items()} for x_ in (d_.get('anzeige') or {}).get('dinge') or []}
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE})
        ck(st == 409 and lesen(pb) is None and lesen(pa) == PB, 'UEBERNAHME_APP_V1 ohne anlage_basis.json (Rechner) -> 409, nichts geschrieben (%s %s)' % (st, a_.get('grund')))
        open(pb, 'wb').write(PB)
        st, a_, _d = modell()
        ck(st == 200 and a_.get('anzeige') is None and '\u00fcbernommen' in str(a_.get('grund')), 'ANZEIGE_MODELL_V1 am Pruefstandort: kein Modell, mit Grund (nie eine erfundene Anlage) (%s %s)' % (st, a_))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'ziele', 'ziele': {'optimierung': 'netz'}})
        ck(st == 409 and 'Pr\u00fcfstandort' in str(a_.get('grund')) and not os.path.exists(os.path.join(an, OVERLAY_DATEI)), 'UEBERNAHME_APP_V1 am Pruefstandort: anderer POST -> 409 (%s %s)' % (st, a_))
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE}, kopf=False)
        ck(st == 401 and lesen(pb) == PB, 'UEBERNAHME_APP_V1 ohne Schluessel -> 401, nichts geschrieben')
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zaubern'})
        ck(st == 400 and lesen(pb) == PB, 'UEBERNAHME_APP_V1 aktion unbekannt -> 400')
        zg_ = lambda n_: lesen(os.path.join(hs, 'zugang', n_))   # UEB_FUEHRT_V1
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': SE, 'evcc': ' http://192.0.2.77:7070 '})
        ck(st == 200 and a_.get('zugang') == {'fuehrt': True, 'evcc': 'http://192.0.2.77:7070', 'evcc_fehlt': False} and not os.path.lexists(os.path.join(hs, 'zugang')),
           'UEB_FUEHRT_V1 zeigen: sagt, was dazukommt, schreibt nichts (%s)' % a_.get('zugang'))
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': SE})
        ck(st == 200 and a_.get('geschrieben') is False and a_.get('nicht_scharf', {}).get('ding_dose', '').startswith('ohne bestandenen Stellweg-Test') and a_.get('befunde') == []
           and a_.get('standort') == 'Haus Test' and a_.get('pruefstandort_vorher') is True and lesen(pb) == PB and lesen(pa) == PB and not os.path.exists(mk),
           'UEBERNAHME_APP_V1 zeigen -> 200, nicht scharf mit Grund, nichts geschrieben (%s %s)' % (st, {k_: a_.get(k_) for k_ in ('geschrieben', 'nicht_scharf', 'befunde', 'grund')}))
        for wie, e_ in (('ohne Marke', dict(SE, entwurf=False)), ('ohne Entwurf', None), ('Befund am Ergebnis', dict(SE, dinge=[netz('haus', False), dose]))):
            st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': e_})
            ck(st == 400 and lesen(pb) == PB and lesen(pa) == PB and not os.path.exists(mk) and not os.path.isdir(os.path.join(an, SICHERUNG_UEB)),
               'UEBERNAHME_APP_V1 %s -> 400, nichts geschrieben (%s %s)' % (wie, st, a_.get('befund') or a_.get('grund')))
        for n_ in ('anlage.json', 'rechner.json', '.motor_schluessel'):
            open(os.path.join(kf, n_), 'w').write('{}')
            st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE})
            os.remove(os.path.join(kf, n_))
            ck(st == 409 and 'Rechner' in str(a_.get('grund')) and lesen(pb) == PB, 'UEBERNAHME_APP_V1 mit %s im Konfigurationsordner -> 409 Rechner, nichts geschrieben (%s)' % (n_, st))
        schutz_atomar(os.path.join(ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': {'scharf': True}}})
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': SE})
        os.remove(os.path.join(ort, SCHARF_DATEI))
        ck(st == 200 and lesen(pb) == PB, 'UEBERNAHME_APP_V1 am Pruefstandort ist ein Eintrag scharf wirkungslos (nicht_scharf) -> kein Riegel (%s %s)' % (st, a_.get('grund')))
        ck(post(STANDORT_PFAD, {'aktion': 'zaubern'})[0] == 409 and post('/api/v1/not_aus', {'von': 'Probe'})[0] == 200 and post('/api/v1/not_aus_aufheben', {'von': 'Probe'})[0] == 409,
           'UEBERNAHME_APP_V1 am Pruefstandort: Not-Aus geht immer, Aufheben und die anderen nicht')
        os.remove(os.path.join(ort, NOT_AUS_DATEI)) if os.path.exists(os.path.join(ort, NOT_AUS_DATEI)) else None
        open(pa, 'w').write('kaputt')
        st_k = post(STANDORT_PFAD, {'aktion': 'zaubern'})[0]
        open(pa, 'wb').write(PB)
        ck(st_k == 409, 'UEBERNAHME_APP_V1 anlage.json der App unlesbar -> wie Pruefstandort (fail-closed) (%s)' % st_k)
        Sa = json.loads(json.dumps(SE)); Sa.pop('entwurf'); Sa['nicht_scharf'] = {n_: 'x' for n_ in KAT.get('stellwege') or {}}
        Sab = (json.dumps(Sa, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
        open(pb, 'wb').write(Sab); open(pa, 'wb').write(Sab)
        schutz_atomar(os.path.join(ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_dose': {'scharf': True}}})
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': dict(SE, standort='Haus Neu')})
        os.remove(os.path.join(ort, SCHARF_DATEI))
        ck(st == 409 and 'ding_dose' not in str(a_.get('grund')) and 'Steckdose' in str(a_.get('grund')) and a_.get('stellwege') == ['ding_dose'] and lesen(pb) == Sab and not os.path.exists(mk), 'UEBERNAHME_APP_V1 GERAETE_KLAR_V1 ein Geraet stellt (Steller, nicht in nicht_scharf, scharf true) -> 409, nichts geschrieben (%s %s)' % (st, a_.get('grund')))
        mit_ = sorted(m.schutz_stellwege()[0])   # ZP 20a/2 (Mutanten lebten): die Regel von _aktiv_scharf an festen Stellern pruefen
        class _P:
            def __init__(s_, d_):
                s_.d_ = d_
            def steller_mit(s_, b_, kat=None):
                return dict(s_.d_)
        if mit_:
            k1 = mit_[0]
            ck(m._aktiv_scharf(None, _P({k1: 'app'}), KAT, {}, {}) == [k1], 'UEBERNAHME_APP_V1 Katalog-Stellweg ohne Eintrag in scharf.json gilt als an')
            ck(m._aktiv_scharf(None, _P({k1: 'app'}), KAT, {'nicht_scharf': {k1: 'x'}}, {k1: {'scharf': True}}) == [], 'UEBERNAHME_APP_V1 nicht_scharf der Basis zaehlt nie als stellend')
            ck(m._aktiv_scharf(None, _P({k1: 'niemand', 'g_x': 'app'}), KAT, {}, {'g_x': {'scharf': False}}) == [], 'UEBERNAHME_APP_V1 niemand stellt nicht, Geraet nur mit true')
            m.nur_mit_ja = lambda: [k1]
            ck([m._aktiv_scharf(None, _P({k1: 'evcc'}), KAT, {}, e_) for e_ in ({}, {k1: {'scharf': True}})] == [[], [k1]], 'AKKU_EVCC_APP_V1 nie eingeschaltet (Hausakku ueber evcc): sperrt weder Uebernehmen noch Aendern')
            del m.nur_mit_ja
            ck(m._aktiv_scharf(None, _P({k1: 'app'}), KAT, {}, None) == [], 'UEBERNAHME_APP_V1 scharf.json kaputt -> alle aus')
        else:
            ck(False, 'UEBERNAHME_APP_V1 Selbsttest braucht einen Katalog-Stellweg mit Test')
        open(pb, 'wb').write(PB); open(pa, 'wb').write(PB)
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE, 'von': 'Admin', 'evcc': 'http://192.0.2.77:7070'})
        nz_ = (not_aus_lesen(ort) or {}).get('art')
        os.remove(os.path.join(ort, NOT_AUS_DATEI)) if nz_ else None
        ck(nz_ is None and a_.get('nur_zeigen') is False if not a_.get('pruefstandort_vorher') else nz_ == NUR_ZEIGEN and a_.get('nur_zeigen') is True, 'NUR_ZEIGEN_V1: nur ein neues Haus zeigt zuerst nur (vorher Pruefstandort: %s, %s)' % (a_.get('pruefstandort_vorher'), nz_))
        nb = lesen(pb)
        from basis import zugang_app as ZA_
        vor_ = lambda: json.loads((zg_('schreiber.json') or b'{}').decode('ascii')).get('an')
        ck(a_.get('zugang') == {'fuehrt': True, 'evcc': 'http://192.0.2.77:7070', 'evcc_fehlt': False} and sorted(vor_() or []) == sorted(ZA_.SCHREIBER_OHNE_RECHNER)
           and json.loads((zg_('evcc.json') or b'{}').decode('ascii')) == {'url': 'http://192.0.2.77:7070'}, 'UEB_FUEHRT_V1 nach dem Uebernehmen plant, lernt und passt die App selbst auf, die evcc-Adresse steht (%s)' % (vor_(),))
        Sn = json.loads(nb.decode('utf-8')) if nb else {}
        sd = os.path.join(an, SICHERUNG_UEB)
        sl = sorted(os.listdir(sd)) if os.path.isdir(sd) else []
        mk_ = json.load(open(mk)) if os.path.exists(mk) else {}
        ck(st == 200 and a_.get('geschrieben') is True and a_.get('handgriff') == 'App neu starten' and Sn.get('standort') == 'Haus Test' and lesen(pa) == nb
           and Sn.get('nicht_scharf', {}).get('ding_dose') and Sn.get('stellwege') == {'ding_dose': 'ha_profil'} and A.pruefe_mit(Sn, kat=KAT) == []
           and len(sl) == 1 and lesen(os.path.join(sd, sl[0])) == PB and mk_.get('fassung') == UEB_FASSUNG and mk_.get('von') == 'Admin' and mk_.get('basis_md5') == hashlib.md5(nb).hexdigest()[:8],
           'UEBERNAHME_APP_V1 uebernehmen -> 200, Basis = anlage.json = neuer Standort, alte Basis in der Sicherung, Marke (%s %s)' % (st, {k_: a_.get(k_) for k_ in ('geschrieben', 'grund', 'befund')}))
        st_n = post(STANDORT_PFAD, {'aktion': 'zaubern'})
        st_d = m.standort_schreiben({'aktion': 'ziele', 'ziele': {}})   # ZP 20a/2: an der Pruefung des Schreibwegs vorbei (Wettlauf) -- der Riegel greift unter der Sperre
        ck(st_d[0] == 409 and 'neu starten' in str(st_d[1].get('grund')) and lesen(pb) == nb, 'UEBERNAHME_APP_V1 /standort nach der Sperre: Riegel greift auch ohne Schreibweg (%s)' % (st_d,))
        m.neustart_noetig = False   # wie ein Neustart
        ck(st_n[0] == 409 and 'neu starten' in str(st_n[1].get('grund')) and not m._am_pruefstandort() and post(STANDORT_PFAD, {'aktion': 'zaubern'})[0] == 400,
           'UEBERNAHME_APP_V1 nach dem Uebernehmen: bis zum Neustart 409, danach kein Pruefstandort mehr, die anderen Pfade wie bisher (%s)' % (st_n,))
        # GEPRUEFT_AN_V1: Uebernehmen -> Schalt-Test bestanden -> Einschalten, ohne zweites Uebernehmen
        def an9_(sw_='ding_dose', **kw):   # -> (Status, Grund, noch gesperrt, Eintrag scharf)
            q_ = os.path.join(m.home, 'einrichtung', 'stellweg_test', 'gepr_bericht.json')
            os.makedirs(os.path.dirname(q_), exist_ok=True)
            json.dump(dict({'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': sw_, 'steller': 'ha_profil', 'entity': _ue.stellen_entities(Sn)[sw_]}, **kw), open(q_, 'w'))
            os.utime(q_, (j[0], j[0]))
            try:
                s_, r_ = post('/api/v1/scharf', {'stellweg': sw_, 'scharf': True, 'von': 'Admin'})
            finally:
                os.unlink(q_)
            return s_, r_.get('grund') or r_.get('fehler'), sw_ in (json.loads(lesen(pb)).get('nicht_scharf') or {}), ((scharf_lesen(ort) or {}).get(sw_) or {}).get('scharf')
        _ue, m.geraete_stellwege = m._ueb_mod(A), lambda: ['ding_dose']   # der Entwurf hier hat kein Steuer-Profil
        g9a_ = [an9_(ergebnis='gescheitert'), an9_(entity='switch.andere')]
        ck([(x_[0],) + x_[2:] for x_ in g9a_] == [(409, True, None)] * 2 and lesen(pb) == nb and lesen(pa) == nb, 'GEPRUEFT_AN_V1 ohne bestandenen Test oder mit dem Test eines anderen Geraets bleibt es aus (%s)' % (g9a_,))
        g9b_ = an9_()
        ck((g9b_[0],) + g9b_[2:] == (200, False, True) and lesen(pa) == lesen(pb) and dict(Sn, nicht_scharf=None) == dict(json.loads(lesen(pb)), nicht_scharf=None),
           'GEPRUEFT_AN_V1 nach bestandenem Test: ein Klick schaltet ein, sonst aendert sich am Standort nichts (%s)' % (g9b_,))
        for q_, b_ in ((pb, nb), (pa, nb)):
            open(q_, 'wb').write(b_)
        os.unlink(os.path.join(ort, SCHARF_DATEI)) if g9b_[0] == 200 else None
        del m.geraete_stellwege
        # ein Stellweg, der ohne Eintrag als an gilt: gesperrt ist er aus, Einschalten hebt die Sperre auf
        ruf_ = []
        m._sperren, m.an_pruefen, m._geprueft_frei = lambda: {'ladeziel': OHNE_TEST_ANFANG + ' (Steller x)'}, lambda *a__: (True, ''), lambda n_: ruf_.append(n_)
        z9_ = m.schutz()['stellwege']
        s9_ = post('/api/v1/scharf', {'stellweg': 'ladeziel', 'scharf': True, 'von': 'Admin'})[0]
        s9b_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'})[0]
        ck((z9_['ladeziel']['scharf'], z9_['hausakku']['scharf'], s9_, s9b_, ruf_) == (False, True, 200, 200, ['ladeziel']), 'GEPRUEFT_AN_V1 ohne Eintrag gesperrt: zeigt aus, Einschalten gibt frei (%s)' % ((s9_, s9b_, ruf_),))
        del m._geprueft_frei
        # der Rahmen: nach bestandenem Test ohne Klick, in der Runde
        ruf_[:] = []
        m._geprueft_frei, er9_, m._evcc_rahmen = lambda n_: ruf_.append(n_), m._evcc_rahmen, lambda n_: n_ == 'evcc_rahmen'
        for ph_, sp_ in (('fehl', OHNE_TEST_ANFANG), ('bestanden', 'zweiter Schreiber'), ('bestanden', OHNE_TEST_ANFANG)):
            m._sperren = lambda sp_=sp_: {'evcc_rahmen': sp_}
            m._tests()['evcc_rahmen'] = {'phase': ph_}
            m._rahmen_frei()
        m._rahmen_frei()   # nicht je Runde wieder
        ck(ruf_ == ['evcc_rahmen'], 'GEPRUEFT_AN_V1 der Rahmen ist nach bestandenem Test von selbst frei, sonst nie (%s)' % ruf_)
        m._tests().pop('evcc_rahmen')
        m._evcc_rahmen = er9_
        # "gibt es keinen Stellweg-Test" gilt nur, solange der Katalog keinen hat
        bh_ = m._basis_holen()
        kt_ = lambda t__: (type('B', (), {'stellweg': staticmethod(lambda n_: {'steller': 'ha_profil'}), 'katalog': staticmethod(lambda: {'stellwege': {'sg_ready': {'test': t__}}})}), None)   # noqa: E731
        m._standort_lage, r9_ = lambda: (1,), []
        for t9_ in (['evcc'], ['evcc', 'ha_profil']):
            m._basis_holen = lambda t9_=t9_: kt_(t9_)
            r9_.append(m._nur_test_fehlt(_ue.KEIN_TEST_GRUND % 'x', 'sg_ready'))
        del m._basis_holen, m._standort_lage
        ck(r9_ == [False, True] and bh_ is not None, 'GEPRUEFT_AN_V1 kein Stellweg-Test: seit der Katalog einen hat, geht Einschalten nach dem Test (%s)' % r9_)
        ck((m._basis_holen()[0].katalog().get('stellwege') or {}).get('sg_ready', {}).get('test') in (None, ['evcc', 'ha_profil']), 'WP_TEST_V1 der Katalog nennt den Schalt-Test der Waermepumpe ueber Home Assistant')
        del m._sperren, m.an_pruefen, m._geprueft_frei
        if os.path.exists(os.path.join(ort, SCHARF_DATEI)):
            os.unlink(os.path.join(ort, SCHARF_DATEI))
        A.neu_laden()
        schutz_atomar(mk, dict(mk_, um='2020-01-01T00:00:00+01:00'))
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE})
        ck(st == 200 and a_.get('geschrieben') is False and a_.get('grund') == 'schon so' and len(os.listdir(sd)) == 1, 'UEBERNAHME_APP_V1 derselbe Entwurf noch einmal -> schon so, keine neue Sicherung (%s %s)' % (st, a_.get('grund')))
        ZA_.schreiben(kf, hs, 'schreiber', [])
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE, 'evcc': 'http://192.0.2.78:7070'})
        ck(a_.get('geschrieben') is False and vor_() == [] and b'192.0.2.77' in zg_('evcc.json'), 'UEB_FUEHRT_V1 was schon eingetragen ist, bleibt -- auch eine leere Liste (%s)' % (vor_(),))
        ZA_.loeschen(kf, hs, 'schreiber'); ZA_.loeschen(kf, hs, 'evcc')
        ck(m._ueb_fuehrt(an, {'stellwege': {'auto': 'evcc'}}, 'http://192.0.2.78:7070', True) == {'fuehrt': True, 'evcc': None, 'evcc_fehlt': True} and zg_('evcc.json') is None,
           'EVCC_WEG_V1 die entfernte evcc-Adresse kommt beim naechsten Uebernehmen nicht wieder, gesagt wird es')
        ZA_.loeschen(kf, hs, 'schreiber'); os.unlink(os.path.join(hs, 'zugang', ZA_.EVCC_WEG))
        ck([m._ueb_fuehrt(an, {}, None, False, st_)['evcc_fehlt'] for st_ in ({'auto': 'evcc'}, {'hausakku': 'eigen'}, {})] == [True, False, False] and a_.get('steller') == {'ding_dose': 'ha_profil'},
           'UEB_FUEHRT_V1 evcc steht nur in der Vorgabe des Katalogs: die fehlende Adresse wird trotzdem gesagt, die Antwort nennt, wer stellt (%s)' % (a_.get('steller'),))
        ck([m._ueb_fuehrt(an, {'stellwege': {'auto': s_}}, u_, False) for s_, u_ in (('evcc', None), ('evcc', 'https://x/y'), ('niemand', None))]
           == [{'fuehrt': True, 'evcc': None, 'evcc_fehlt': f_} for f_ in (True, True, False)], 'UEB_FUEHRT_V1 steuert evcc und die Adresse fehlt oder ist keine: gesagt')
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE})
        ck(st == 200 and a_.get('geschrieben') is True and a_.get('zugang', {}).get('fuehrt') and vor_() and len(os.listdir(sd)) == 1, 'UEB_FUEHRT_V1 schon uebernommen, aber die App fuehrt noch nichts: das holt es nach (%s)' % (a_.get('zugang'),))
        shutil.rmtree(os.path.join(hs, 'zugang'))
        mk_2 = json.load(open(mk))
        ck(mk_2['um'] >= mk_['um'] and {k_: v_ for k_, v_ in mk_2.items() if k_ != 'um'} == {k_: v_ for k_, v_ in mk_.items() if k_ != 'um'}, 'UEBERNAHME_APP_V1 schon so: nur die Zeit der Marke ist neu (%s -> %s)' % (mk_['um'], mk_2['um']))
        st, a_, d_ = modell()
        ck(st == 200 and a_.get('grund') is None and a_['anzeige']['version'] == 'ANZEIGE_V1' and d_ == {'netz': {'w': 'sensor.haus_netz_w'}, 'dose': {'w': 'sensor.dose_w'}}
           and {'von': 'netz', 'nach': 'hausnetz', 'seite': 'strom', 'feld': 'w', 'beide_richtungen': True} in a_['anzeige']['kanten'],
           'ANZEIGE_MODELL_V1 nach dem Uebernehmen: das Modell des eigenen Hauses, ohne Schluessel lesbar (%s %s)' % (st, d_ or a_))
        ANZEIGE_APP = False
        st = modell()[0]; ANZEIGE_APP = True
        ck(st == 404, 'ANZEIGE_MODELL_V1 Schalter aus -> 404 wie MOTOR_V33 (%s)' % st)
        from basis import anzeige as AZ_
        bi_, AZ_.bilden = AZ_.bilden, lambda *_a: {}['weg']
        try:
            st, a_, _d = modell()
        finally:
            AZ_.bilden = bi_
        ck(st == 200 and a_.get('anzeige') is None and a_.get('fehler') is True and 'nicht gebildet' in str(a_.get('grund')) and 'fehler' not in modell()[1], 'ANZEIGE_MODELL_V1 nicht zu bilden -> fehler, nie als kein Modell (%s %s)' % (st, a_))
        # GERAET_PLATZ_V1: ein anderes Geraet an der Waermepumpe
        v9_, sd9_ = {p_: lesen(p_) for p_ in (pa, pb, mk)}, set(os.listdir(sd))
        ge9_ = lambda n_: {'fassung': 'GERAET_V1', 'vorlage': 'waermepumpe_integration', 'schalten': {'griffe': {'anheben': [{'entity': 'climate.wp', 'plus': n_}]}}}
        e9_ = lambda n_, st_='ha_profil': dict(SE, fehlt_hier=(SE.get('fehlt_hier') or []) + ['wp.sg4'], ziele=dict(SE.get('ziele') or {}, netz_fuer_wp='nach_preis'), stellwege=dict(SE['stellwege'], sg_ready=st_), dinge=SE['dinge'] + [
            {'id': 'waermepumpe', 'art': 'waermeerzeuger', 'platz': 'waermepumpe', 'text': 'WP', 'kennwerte': {}, 'rollen': {'laeuft': 'binary_sensor.wp'}, 'geraet': ge9_(n_)}])
        sd_t, kd9_ = os.path.join(hs, 'einrichtung', 'stellweg_test'), os.path.join(m.steller_home, 'treiber', 'sg_ready')
        os.makedirs(sd_t, exist_ok=True); os.makedirs(kd9_, exist_ok=True)
        be9_ = os.path.join(sd_t, '20261222_sg_ready_bericht.json')

        def ueb9_(e_, stellt=None, **kw):   # -> (Status, Grund, nicht scharf, Bericht da)
            m.neustart_noetig = False
            j[0] += 1   # die Sicherungen tragen die Sekunde im Namen: in derselben Sekunde entschiede die Pruefsumme, welche die letzte ist
            json.dump(dict({'fassung': 'GERAETE_KANAL_V1', 'stand': jetzt_iso(j[0]), 'stellt_hier': stellt or {}}, **kw), open(os.path.join(kd9_, 'kanal.json'), 'w'))
            json.dump({'fassung': 'STELLWEG_TEST_V1', 'ergebnis': 'bestanden', 'stellweg': 'sg_ready', 'steller': 'evcc' if e_['stellwege']['sg_ready'] == 'evcc' else 'ha_profil'}, open(be9_, 'w'))
            v_ = lesen(pb); s_, r_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': e_})
            dort9_.append(r_.get('noch_dort'))
            return s_, r_.get('grund'), 'sg_ready' in (json.loads(lesen(pb)).get('nicht_scharf') or {}), os.path.exists(be9_), lesen(pb) != v_

        def ein9_():   # wie nach bestandenem Test: nicht mehr gesperrt; der Mensch hat es zum Uebernehmen ausgeschaltet
            b_ = json.loads(lesen(pb)); (b_.get('nicht_scharf') or {}).pop('sg_ready', None)
            open(pb, 'w', encoding='utf-8').write(json.dumps(b_, ensure_ascii=False, indent=1) + '\n')
            schutz_atomar(os.path.join(ort, SCHARF_DATEI), {'fassung': SCHARF_FASSUNG, 'stellwege': {'sg_ready': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T', 'grund': 'aus'}}})
        dort9_ = []
        r9_ = [ueb9_(e9_(3))]; ein9_()
        r9_ += [ueb9_(e9_(3)), ueb9_(e9_(2), {'climate.wp': 24}), ueb9_(e9_(3, 'niemand'), {'climate.wp': 24}), ueb9_(e9_(2))]
        ck([(x_[0],) + x_[2:] for x_ in r9_] == [(200, True, False, True), (200, False, True, False), (409, False, True, False), (409, False, True, False), (200, True, False, True)]
           and all('zwei Minuten' in str(r9_[i_][1]) and 'W\u00e4rmepumpe' in r9_[i_][1] for i_ in (2, 3)),
           'GERAET_PLATZ_V1 ein anderes Geraet: erst nach dem Rueckzug, dann ungeprueft und der alte Bericht weg; dasselbe: nichts davon (%s)' % (r9_,))
        tot9_ = {'basis': {'climate.wp': 21.0, 'climate.wp2': 20.0}, 'ist': {'climate.wp': 'unavailable', 'climate.wp2': 'heat'}}
        ein9_(); dort9_ = []; ueb9_(e9_(2), **tot9_); ein9_(); ueb9_(e9_(4), **tot9_); ein9_(); ueb9_(e9_(2), basis={'climate.wp': 21.0}, ist=None)
        ck(dort9_ == [[], [{'name': 'W\u00e4rmepumpe', 'entity': 'climate.wp', 'wert': 21.0}], [{'name': 'W\u00e4rmepumpe', 'entity': 'climate.wp', 'wert': 21.0}]],
           'GERAET_TOT_V1 anderes Geraet, das bisherige ist gerade nicht lesbar: die Antwort nennt, was dort hingehoert; dasselbe Geraet oder ein lesbares: nichts (%s)' % dort9_)

        def zur9_(stellt=None, **kw):   # "Vorheriger Stand zurueck" -> (Status, Antwort, Standort veraendert)
            m.neustart_noetig = False
            json.dump(dict({'fassung': 'GERAETE_KANAL_V1', 'stand': jetzt_iso(j[0]), 'stellt_hier': stellt or {}}, **kw), open(os.path.join(kd9_, 'kanal.json'), 'w'))
            v_ = lesen(pb); s_, r_ = post(UEBERNEHMEN_PFAD, {'aktion': 'verwerfen'})
            return s_, r_, lesen(pb) != v_
        z9_ = [zur9_({'climate.wp': 24}), zur9_(**tot9_)]
        ck([x_[0] for x_ in z9_] == [409, 200] and not z9_[0][2] and z9_[1][2] and 'noch einmal zur\u00fcckholen' in z9_[0][1]['grund'] and z9_[0][1].get('rueckzug') == ['W\u00e4rmepumpe']
           and [x_['entity'] for x_ in z9_[1][1].get('noch_dort') or ()] == ['climate.wp'],
           'GERAET_PLATZ_V1 vorheriger Stand zurueck: auch erst nach dem Rueckzug (%s)' % (z9_,))
        # EVCC_WELCHER_V1: das laufende Haus ohne Wahl bekommt den Namen dazu -- derselbe Eintrag behaelt Test und Freigabe, ein anderer nicht
        auto9_ = {'id': 'auto', 'art': 'stromspeicher', 'platz': 'auto', 'text': 'Auto', 'kennwerte': {}, 'rollen': dict({'laedt': 'binary_sensor.lp_l', 'verbunden': 'binary_sensor.lp_v', 'betriebsart': 'select.lp_m', 'laden_aus_hausakku_ab': 'select.lp_p'},
                  **{x_: 'sensor.lp_%s' % x_ for x_ in ('hausakku_w', 'rest_dauer', 'rest_kwh', 'lade_kw')})}

        def n9_(name_):   # evcc schaltet die Waermepumpe, mit oder ohne gewaehlten Namen
            e_ = json.loads(json.dumps(e9_(3, 'evcc'))); e_['bausteine']['auto'] = True
            next(d_ for d_ in e_['dinge'] if d_.get('platz') == 'netz').setdefault('kennwerte', {})['bezug_ct_kwh'] = 30.0
            wp_ = e_['dinge'][-1]; wp_.pop('geraet'); wp_['kennwerte'] = {'evcc_name': name_} if name_ else {}
            e_['dinge'].append(auto9_)
            return e_
        w9_ = []
        for titel_, name_ in (('Heizung', 'Heizung'), ('Heizung', 'Therme'), (None, 'Heizung')):
            ein9_(); ueb9_(n9_(None)); ein9_()
            json.dump({'waerme': {'nr': 2, 'titel': titel_}} if titel_ else {}, open(os.path.join(kd9_, 'zustand.json'), 'w'))
            w9_.append(ueb9_(n9_(name_)))
        os.remove(os.path.join(kd9_, 'zustand.json'))
        ck([(x_[0],) + x_[2:] for x_ in w9_] == [(200, False, True, True), (200, True, False, True), (200, True, False, True)] and m._evcc_bisher('sg_ready') is None,
           'EVCC_WELCHER_V1 der Name kommt dazu: derselbe Eintrag behaelt Test und Freigabe, ein anderer nicht (%s)' % (w9_,))
        alt9_ = [{'id': 'solarthermie', 'name': 'Solarthermie', 'nach': ['warmwasser'], 'von': [], 'haelt': False, 'klasse': 'quelle', 'strom': False, 'grund': 'die App plant sie nur mit geplantem Heizwasser-Beh\u00e4lter'}]   # so steht es am Standort von Paket 43
        b9_ = json.loads(lesen(pb)); b9_['nur_gezeigt'] = alt9_; open(pb, 'w', encoding='utf-8').write(json.dumps(b9_)); A.neu_laden()
        ng9_ = m.standort_lesen().get('nur_gezeigt')
        ck(ng9_ == alt9_ and A.nur_gezeigt_aus(b9_)[0]['grund'] == 'ohne Pufferspeicher kann die App sie nicht planen',
           'WORT_V2: die Auskunft gibt die Woerter, wie sie am Standort stehen (die Integration von Paket 43 vergleicht sie woertlich), die Seite zeigt die heutigen (%s)' % ng9_)
        for p_, b_ in v9_.items():
            open(p_, 'wb').write(b_)
        for x_ in set(os.listdir(sd)) - sd9_:
            os.remove(os.path.join(sd, x_))
        shutil.rmtree(sd_t); shutil.rmtree(kd9_); os.unlink(os.path.join(ort, SCHARF_DATEI)); m.neustart_noetig = False; A.neu_laden()
        # BOERSE_ANZEIGE_V1 (MOTOR_V37): der Boersenpreis fuer die Einrichtung
        geholt_, uhr_v, t0_ = [], m.uhr, dt.datetime.fromisoformat('2026-12-22T09:20:00+01:00').timestamp()
        jz_, kaputt_ = [t0_], [False]

        def hole_(u_):
            geholt_.append(u_)
            if kaputt_[0]:
                raise OSError('weg')
            a0_ = dt.datetime.fromisoformat('2026-12-22T00:00:00+01:00')
            return {'bidding_zone': 'DE-LU', 'unit': 'EUR / MWh', 'license': 'CC BY 4.0', 'interval_minutes': 60, 'data': [
                {'timestamp': (a0_ + dt.timedelta(hours=i_)).isoformat(), 'values': {'day_ahead_price': 100.0 + 10 * i_}} for i_ in range(24)]}

        def boerse_():
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
            c.request('GET', BOERSE_PFAD)
            r_ = c.getresponse(); d_ = json.loads(r_.read().decode('utf-8')); c.close()
            return r_.status, d_.get('boerse'), d_.get('grund')
        try:
            m.uhr, m.boerse_hole = (lambda: jz_[0]), hole_
            kaputt_[0] = True
            f1_, f2_ = boerse_(), boerse_()
            ck(f1_[0] == 200 and f1_[1] is None and 'nicht erreichbar' in str(f1_[2]) and f2_ == f1_ and len(geholt_) == 1, 'BOERSE_ANZEIGE_V1 Dienst weg -> Grund, nicht gleich noch einmal gefragt (%s %d)' % (f1_, len(geholt_)))
            kaputt_[0] = False; jz_[0] += 61
            f1_ = boerse_(); jz_[0] += 1800; boerse_()
            ck(f1_[1] is not None and (f1_[1]['jetzt'], f1_[1]['mittel'], f1_[1]['von'], f1_[1]['bis'], f1_[1]['einheit']) == (19.0, 21.5, 10.0, 33.0, 'ct/kWh') and 'CC BY 4.0' in f1_[1]['quelle'] and len(geholt_) == 2,
               'BOERSE_ANZEIGE_V1 Preis von heute netto, eine Stunde lang ohne neuen Abruf (%s %d)' % (f1_, len(geholt_)))
            jz_[0] += 3600; kaputt_[0] = True
            f1_ = boerse_()
            ck(f1_[1] is not None and f1_[1]['jetzt'] == 20.0 and f1_[2] is None and len(geholt_) == 3, 'BOERSE_ANZEIGE_V1 Dienst danach weg: die Reihe von heute gilt weiter (%s %d)' % (f1_, len(geholt_)))
            jz_[0] += 86400
            f1_ = boerse_()
            ck(f1_[1] is None and f1_[2], 'BOERSE_ANZEIGE_V1 am naechsten Tag nie der Preis von gestern (%s)' % (f1_,))
            jz_[0] += 61; kaputt_[0] = False; n_ = len(geholt_)   # der Dienst antwortet, hat aber nur den alten Tag
            f1_, f2_ = boerse_(), boerse_()
            ck(f1_[1] is None and 'kein Preis' in str(f1_[2]) and f2_ == f1_ and len(geholt_) == n_ + 1, 'BOERSE_ANZEIGE_V1 Antwort ohne Preis fuer jetzt: Grund, ein Abruf fuer zwei Anfragen (%s %d)' % (f1_, len(geholt_) - n_))
            BOERSE_ANZEIGE = False
            st = boerse_()[0]
            ck(st == 404, 'BOERSE_ANZEIGE_V1 Schalter aus -> 404 wie MOTOR_V35 (%s)' % st)
        finally:
            BOERSE_ANZEIGE = True
            m.uhr, m.boerse_hole = uhr_v, None
        # PV_VORSCHAU_V1 (MOTOR_V38): heute und morgen aus eingegebenen Modulflaechen
        geholt_, uhr_v, t0_ = [], m.uhr, dt.datetime.fromisoformat('2026-06-21T09:20:00+02:00').timestamp()
        jz_, kaputt_ = [t0_], [False]

        def om_(u_):
            geholt_.append(u_)
            if kaputt_[0]:
                raise OSError('weg')
            a0_ = dt.datetime.fromisoformat('2026-06-21T00:00:00+00:00').timestamp()
            return {'hourly': {'time': [a0_ + 3600 * i_ for i_ in range(192)], 'global_tilted_irradiance': [500.0 if 9 <= i_ % 24 < 13 else 0.0 for i_ in range(192)],
                               'temperature_2m': [10.0] * 192}}

        def pvv_(q_):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
            c.request('GET', PV_VORSCHAU_PFAD + '?' + q_)
            r_ = c.getresponse(); d_ = json.loads(r_.read().decode('utf-8')); c.close()
            return r_.status, d_.get('tage'), d_.get('grund'), d_
        d1_, d2_ = 'dach1_kwp=10&dach1_neigung_grad=30&dach1_richtung_grad=180', '&dach2_kwp=5&dach2_neigung_grad=30&dach2_richtung_grad=90'
        try:
            m.uhr, m.pvv_hole, m.pvv_ort = (lambda: jz_[0]), om_, (lambda: {'latitude': 50.123456, 'longitude': 10.987654, 'time_zone': 'Europe/Berlin'})
            v1_ = pvv_(d1_)   # 4 h x 500 W/m2 x 10 kWp x 0,86 bei Zelle 25 C
            ck(v1_[0] == 200 and v1_[1] == {'2026-06-21': 17.2, '2026-06-22': 17.2} and v1_[2] is None and 'CC BY 4.0' in str(v1_[3].get('quelle')) and '50.12' not in json.dumps(v1_[3]),
               'PV_VORSCHAU_V1 heute und morgen in kWh, der Ort steht nicht in der Antwort (%s)' % (v1_[:3],))
            v2_ = pvv_(d1_.replace('kwp=10', 'kwp=20')); n1_ = len(geholt_); v3_ = pvv_(d1_ + d2_)
            ck(v2_[1] == {'2026-06-21': 34.4, '2026-06-22': 34.4} and n1_ == 1 and v3_[1] == {'2026-06-21': 25.8, '2026-06-22': 25.8} and len(geholt_) == 2 and 'azimuth=-90.0' in geholt_[1],
               'PV_VORSCHAU_V1 andere Leistung ohne neuen Abruf, zweite Flaeche dazu: ein Abruf (%s %s %d)' % (v2_[1], v3_[1], len(geholt_)))
            for q_, g_ in (('', 'keine Modul'), ('dach1_kwp=10', 'Neigung'), (d1_ + '&dach1_kwp=x', 'keine Zahl'), (d1_ + '&latitude=1', 'unbekannt'), (d1_.replace('=30', '=95'), 'Neigung')):
                w_ = pvv_(q_)
                ck(w_[0] == 200 and w_[1] == {} and g_ in str(w_[2]) and len(geholt_) == 2, 'PV_VORSCHAU_V1 %s -> Grund, kein Abruf (%s)' % (q_ or 'leer', w_[2]))
            jz_[0] += 3700; kaputt_[0] = True
            w_, x_ = pvv_(d1_), pvv_(d1_); n1_ = len(geholt_); kaputt_[0] = False; jz_[0] += 21; y_ = pvv_(d1_)
            ck(w_[1] == {} and 'nicht erreichbar' in str(w_[2]) and x_[:3] == w_[:3] and n1_ == 3 and y_[1] == v1_[1], 'PV_VORSCHAU_V1 Dienst weg: Grund, nicht gleich noch einmal, danach wieder (%s %d)' % (w_[:3], n1_))
            for i_ in range(PV_VORSCHAU_MAX + 5):
                w_ = pvv_(d1_.replace('=30', '=%d' % (i_ + 31)) if i_ < 59 else d1_.replace('=180', '=%d' % i_))
            ck('Zu viele' in str(w_[2]) and len(geholt_) == 3 + PV_VORSCHAU_MAX - 1 and pvv_(d1_)[1] == v1_[1], 'PV_VORSCHAU_V1 hoechstens %d Abrufe je Fenster, Bekanntes geht weiter (%s %d)' % (PV_VORSCHAU_MAX, w_[2], len(geholt_)))
            # PV_EVCC_KURVE_V1: quelle=evcc
            a0_ = dt.datetime.fromisoformat('2026-06-21T00:00:00+02:00').timestamp()
            jz_[0] = t0_
            pk_ = lambda ab, bis: [[a0_ + 900 * i_, 2000.0 if 40 <= i_ % 96 < 60 else 0.0] for i_ in range(ab, bis)]
            ev_ = lambda ts_: {'forecast': {'solar': {'timeseries': ts_}}, 'influx': {'token': 'GEHEIM'}}
            m.pvv_evcc = lambda: ev_(pk_(0, 288))
            w_ = pvv_('quelle=evcc')
            ck(w_[0] == 200 and w_[1] == {'2026-06-21': 10.0, '2026-06-22': 10.0} and w_[3].get('heute_rest') is False and w_[3]['quelle'] == 'evcc' and 'GEHEIM' not in json.dumps(w_[3]), 'PV_EVCC_KURVE_V1 evcc: heute und morgen (%s)' % (w_[1:],))
            jz_[0] = a0_ + 900 * 50; m.pvv_evcc = lambda: ev_(pk_(50, 288))
            w_ = pvv_('quelle=evcc')
            ck(w_[1] == {'2026-06-21': 4.75, '2026-06-22': 10.0} and w_[3].get('heute_rest') is True, 'PV_EVCC_KURVE_V1 evcc ab jetzt: der Rest von heute, gekennzeichnet (%s)' % (w_[1:],))
            for f_, g_ in ((lambda: {'forecast': {}}, 'keine Solar'), (lambda: {}['weg'], 'nicht gelesen'), (lambda: ev_(pk_(96, 288)), 'deckt heute nicht')):
                m.pvv_evcc = f_; w_ = pvv_('quelle=evcc')
                ck(w_[0] == 200 and w_[1] == {} and g_ in str(w_[2]), 'PV_EVCC_KURVE_V1 evcc: %s (%s)' % (g_, w_[2]))
            m.pvv_evcc = None
            ck(pvv_('quelle=evcc')[2] == 'keine evcc-Adresse eingetragen' and 'nur evcc' in str(pvv_('quelle=evcc&' + d1_)[2]) and 'nur evcc' in str(pvv_('quelle=x')[2]), 'PV_EVCC_KURVE_V1 ohne Adresse / falsche Frage: Grund (%s)' % pvv_('quelle=evcc')[2])
            from basis import treiber_evcc as te_
            hs_, um_, rufe_ = te_.http_std, m._pvv_evcc_url, []
            try:
                m._pvv_evcc_url = lambda: 'http://192.0.2.77:7070'
                te_.http_std = lambda me_, u_, z_: rufe_.append(u_) or (200, json.dumps(ev_(pk_(50, 288))))
                v_, w_ = pvv_('quelle=evcc'), pvv_('quelle=evcc'); jz_[0] += 21; te_.http_std = lambda *_a: rufe_.append('x') or (_ for _ in ()).throw(OSError('192.0.2.77'))
                x_ = pvv_('quelle=evcc')
                ck(v_[1] and w_[1] == v_[1] and rufe_ == ['http://192.0.2.77:7070/api/state', 'x'] and x_[1] == {} and 'nicht erreichbar' in str(x_[2]) and '192.0' not in json.dumps([v_, x_]) and 'GEHEIM' not in repr(m.pvv),
                   'PV_EVCC_KURVE_V1 evcc wird hoechstens alle %d s gefragt; die Adresse steht nie in der Antwort (%s %s)' % (PV_VORSCHAU_NOCHMAL_S, rufe_, x_[2]))
            finally:
                te_.http_std, m._pvv_evcc_url = hs_, um_
            m.pvv_ort = lambda: {}['weg']; jz_[0] = t0_ + 90000
            ck('Ort' in str(pvv_(d1_)[2]), 'PV_VORSCHAU_V1 ohne Ort aus HA: Grund')
            PV_VORSCHAU = False
            ck(pvv_(d1_)[0] == 404, 'PV_VORSCHAU_V1 Schalter aus -> 404')
        finally:
            PV_VORSCHAU = True
            m.uhr, m.pvv_hole, m.pvv_ort, m.pvv_evcc = uhr_v, None, None, None
        # ROLLEN_APP_V1 (MOTOR_V25): eine Rolle einzeln tauschen, ohne Neustart; Uebernehmen nimmt rollen aus dem Overlay
        opf = os.path.join(an, OVERLAY_DATEI)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.tausch_netz_w'}})
        ga_ = json.load(open(pa, encoding='utf-8'))
        ck(st == 200 and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['rollen']['w'] == 'sensor.tausch_netz_w' and lesen(pb) == nb
           and json.load(open(opf, encoding='utf-8')).get('rollen') == {'netz.w': 'sensor.tausch_netz_w'} and m.neustart_noetig is False,
           'ROLLEN_APP_V1 rollen -> 200, anlage.json mit der neuen Entity, Basis unveraendert, kein Neustart (%s %s)' % (st, a_))
        ck(modell()[2].get('netz') == {'w': 'sensor.tausch_netz_w'}, 'ANZEIGE_MODELL_V1 nach dem Tausch traegt das Modell die neue Entity (Overlay)')
        for b_, c_, w_ in (({'aktion': 'rollen', 'rollen': {'netz.w': 'kein punkt'}}, 400, 'Befund'), ({'aktion': 'rollen', 'rollen': {'gibt.es_nicht': 'sensor.a'}}, 400, 'Befund'),
                           ({'aktion': 'rollen', 'rollen': {}}, 400, 'fehlt'), ({'aktion': 'rollen', 'rollen': ['netz.w']}, 400, 'fehlt')):
            vo_ = lesen(opf); st, a_ = post(STANDORT_PFAD, b_)
            ck(st == c_ and lesen(opf) == vo_ and lesen(pb) == nb, 'ROLLEN_APP_V1 %s -> %d, nichts geschrieben (%s %s)' % (b_['rollen'], c_, st, str(a_)[:120]))
        alt_sl_, alt_as_ = scharf_lesen, m._aktiv_scharf
        try:
            globals()['scharf_lesen'] = lambda o_: {}
            m._aktiv_scharf = lambda *a_: ['ding_netz', 'heizkurve']   # ein Stellweg an einem FREMDEN Platz sperrt auch (MUSS 2)
            st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_w'}})
            g_ = str(a_.get('grund'))
            ck(st == 409 and 'Ausschalten' in g_ and 'Netz' in g_ and '--' not in g_ and 'ding_' not in g_ and a_.get('stellwege') == ['ding_netz', 'heizkurve']
               and sorted((a_.get('namen') or {})) == ['ding_netz', 'heizkurve'] and all(isinstance(v_, str) and v_ and 'ding_' not in v_ for v_ in (a_.get('namen') or {}).values())
               and json.load(open(opf, encoding='utf-8')).get('rollen') == {'netz.w': 'sensor.tausch_netz_w'},
               'ROLLEN_APP_V2 irgendein stellender Stellweg -> 409 mit Klartext-Namen, nichts geschrieben (%s %s)' % (st, a_))
            # ROLLE_LEER_V1 (MOTOR_V40): die Solar-Prognose wechselt ihre Quelle als Ganzes, auch waehrend Geraete schalten; was mit ihr nichts zu tun hat, nie
            Pv_ = json.loads(lesen(pb).decode('utf-8')); altpb_, altpa_, altop_ = lesen(pb), lesen(pa), lesen(opf)
            Pv_['dinge'] = [d_ for d_ in Pv_['dinge'] if d_.get('platz') != 'pv'] + [{'id': 'pv', 'art': 'quelle', 'platz': 'pv', 'text': 'PV', 'kennwerte': {'dach1_kwp': 9.0, 'dach1_neigung_grad': 30, 'dach1_richtung_grad': 180},
                                                                                     'rollen': {'w': 'sensor.w_pv', 'prognose_heute_kwh': 'sensor.w_pheute', 'prognose_morgen_kwh': 'sensor.w_pmorgen'}}]
            try:
                open(pb, 'wb').write((json.dumps(Pv_, ensure_ascii=False, indent=1) + '\n').encode('utf-8')); os.remove(opf) if os.path.exists(opf) else None
                rpv_ = lambda: next(d_ for d_ in json.load(open(pa, encoding='utf-8'))['dinge'] if d_.get('id') == 'pv')['rollen']
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'pv.prognose_kurve': 'sensor.es_pv_ersatz'}, 'leer': ['pv.prognose_heute_kwh', 'pv.prognose_rest_kwh', 'pv.prognose_morgen_kwh']})
                ck(st == 200 and rpv_() == {'w': 'sensor.w_pv', 'prognose_kurve': 'sensor.es_pv_ersatz'}, 'ROLLE_LEER_V1 die Prognose der App, Heute und Morgen leer, obwohl Geraete schalten -> 200 (%s %s)' % (st, str(a_)[:200]))
                f_ = {'summe': ['sensor.w_pheute', 'sensor.w_pmorgen'], 'reihe': 'pv'}
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'pv.prognose_kurve': 'sensor.w_pheute', 'pv.prognose_heute_kwh': 'sensor.w_pheute', 'pv.prognose_morgen_kwh': None}, 'normierung': {'pv.prognose_kurve': f_}})
                ck(st == 200 and rpv_().get('prognose_kurve') == 'sensor.es_norm_pv_prognose_kurve' and rpv_().get('prognose_morgen_kwh') == 'sensor.w_pmorgen' and rpv_().get('prognose_heute_kwh') == 'sensor.w_pheute',
                   'ROLLE_LEER_V1 die Kurve aus den Tages-Sensoren, die zugleich Heute sind; null gilt weiter als zurueck auf die Basis -> 200 (%s %s %s)' % (st, str(a_)[:200], rpv_()))
                vl_ = lesen(opf)
                for b_, w_, c_ in (({'rollen': {'pv.prognose_heute_kwh': 'sensor.a'}, 'leer': ['netz.w']}, 'fremde Rolle leeren, waehrend Geraete schalten', 409),
                                   ({'rollen': {'pv.prognose_heute_kwh': 'sensor.a'}, 'leer': ['pv.prognose_heute_kwh']}, 'dieselbe Rolle leer und gesetzt', 400),
                                   ({'rollen': {'pv.prognose_heute_kwh': 'sensor.a'}, 'leer': 'pv.prognose_rest_kwh'}, 'leer keine Liste', 400), ({'rollen': {'pv.prognose_heute_kwh': 'sensor.a'}, 'leer': [7]}, 'leer mit Zahl', 400)):
                    st, a_ = post(STANDORT_PFAD, dict({'aktion': 'rollen'}, **b_))
                    ck(st == c_ and lesen(opf) == vl_, 'ROLLE_LEER_V1 %s -> %d, nichts geschrieben (%s %s)' % (w_, c_, st, str(a_)[:120]))
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {}, 'leer': ['pv.prognose_kurve']})
                ck(st == 200 and 'prognose_kurve' not in rpv_() and rpv_().get('prognose_heute_kwh') == 'sensor.w_pheute' and m.standort_lesen().get('rolle_leer') is True,
                   'ROLLE_LEER_V1 nur leeren, ohne neue Entity -> 200, auch die Umrechnung ist weg; GET standort nennt, dass die App es kann (%s %s)' % (st, str(a_)[:160]))
                vl_ = lesen(opf)
                m._aktiv_scharf = lambda *a_: []
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'pv.prognose_heute_kwh': 'sensor.a'}, 'leer': ['netz.w']})
                ck(st == 400 and lesen(opf) == vl_ and 'netz.w' in str(a_.get('befund')), 'ROLLE_LEER_V1 ein Messwert, den die Anlage braucht -> 400 mit Befund, nichts geschrieben (%s %s)' % (st, str(a_)[:200]))
            finally:
                open(pb, 'wb').write(altpb_); open(pa, 'wb').write(altpa_)
                open(opf, 'wb').write(altop_) if altop_ is not None else (os.remove(opf) if os.path.exists(opf) else None)
                A.neu_laden()
            m._aktiv_scharf = lambda *a_: (_ for _ in ()).throw(RuntimeError('x'))
            ck(post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_w'}})[0] == 409, 'ROLLEN_APP_V2 Pruefung wirft -> 409 (fail-safe)')
            m._aktiv_scharf = alt_as_
            globals()['scharf_lesen'] = lambda o_: None
            ck(post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_w'}})[0] == 409, 'ROLLEN_APP_V1 Schalt-Stand unlesbar -> 409')
            globals()['scharf_lesen'] = lambda o_: {}
            m._aktiv_scharf = lambda *a_: []
            vo_ = lesen(opf)
            for r_, w_ in (({'netz.w': 'sensor.a\n'}, 'Zeilenumbruch'), ({'netz.w': 'sensor.' + 'a' * 260}, 'zu lang'),
                           ({'netz.w': 'sensor.d_w', 'akku.w': 'sensor.d_w'}, 'zweimal im Auftrag')):
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': r_})
                ck(st == 400 and lesen(opf) == vo_, 'ROLLEN_APP_V2 %s -> 400, nichts geschrieben (%s %s)' % (w_, st, str(a_)[:120]))
            ad_ = [(d_.get('id'), f_, w_) for d_ in json.load(open(pa, encoding='utf-8'))['dinge'] for f_, w_ in (d_.get('rollen') or {}).items()
                   if isinstance(w_, str) and d_.get('id') != 'netz']
            # ROLLEN_NORM_V1: die Form geht mit der Entity, ohne Form faellt die alte weg; fremde Rolle oder keine Form -> 400
            st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_kw'}, 'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw'}}})
            ga_ = json.load(open(pa, encoding='utf-8'))
            ck(st == 200 and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['rollen']['w'] == 'sensor.es_norm_netz_w' and ga_.get('normierung') == {'netz.w': {'quelle': 'sensor.zwei_kw'}}
               and json.load(open(opf, encoding='utf-8')).get('normierung') == {'netz.w': {'quelle': 'sensor.zwei_kw'}} and lesen(pb) == nb, 'ROLLEN_NORM_V1 kW-Sensor mit Form -> 200, die Anlage liest die umgerechnete Entity (%s %s)' % (st, str(a_)[:160]))
            vn_ = lesen(opf)
            for n_, w_ in (({'pv.w': {'quelle': 'sensor.zwei_kw'}}, 'fremde Rolle'), (['netz.w'], 'Liste'), ({'netz.w': 'x'}, 'keine Form'), ({'netz.w': {'quelle': 'sensor.anders'}}, 'andere Entity'), ({'netz.w': {'paar': 7}}, 'paar keine Liste')):
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_kw'}, 'normierung': n_})
                ck(st == 400 and lesen(opf) == vn_, 'ROLLEN_NORM_V1 %s -> 400, nichts geschrieben (%s %s)' % (w_, st, str(a_)[:120]))
            st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.tausch_netz_w'}})
            ga_ = json.load(open(pa, encoding='utf-8'))
            ck(st == 200 and 'normierung' not in json.load(open(opf, encoding='utf-8')) and not ga_.get('normierung') and lesen(opf) == vo_, 'ROLLEN_NORM_V1 zurueck auf einen W-Sensor -> die Form ist weg (%s %s)' % (st, str(a_)[:160]))
            # SCHALTWEG_NEU_V1 (Zweitpruefer 21.12.2026): dieselbe Entity auch hinter zwei Formen nie doppelt; ein Stellglied, das einen Schaltweg erst schafft, kommt nicht am Test vorbei
            st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_w', 'akku.w': 'sensor.drei_w'}, 'normierung': {'netz.w': {'paar': ['sensor.zwei_w', 'sensor.drei_w']}}})
            ck(st == 400 and lesen(opf) == vo_ and a_.get('befund') == 'dieselbe Entity zweimal', 'SCHALTWEG_NEU_V1 dieselbe Entity hinter einer Form und einzeln -> 400, nichts geschrieben (%s %s)' % (st, str(a_)[:120]))
            hf_ = lambda a_, b_, q_='sensor.vz_w': {'aktion': 'rollen', 'rollen': {'akku.lade_w': 'sensor.vz_w', 'akku.entlade_w': q_}, 'normierung': {'akku.lade_w': {'quelle': 'sensor.vz_w', 'nur': a_}, 'akku.entlade_w': {'quelle': q_, 'nur': b_}}}
            for n_, b_ in (('zweimal das Plus', hf_('plus', 'plus')), ('zweimal das Minus', hf_('minus', 'minus')), ('eine Haelfte und das Ganze', {'aktion': 'rollen', 'rollen': {'akku.lade_w': 'sensor.vz_w', 'netz.w': 'sensor.vz_w'}, 'normierung': {'akku.lade_w': {'quelle': 'sensor.vz_w', 'nur': 'minus'}}}),
                           ('beide Haelften und dazu das Ganze', dict(hf_('plus', 'minus'), rollen={'akku.lade_w': 'sensor.vz_w', 'akku.entlade_w': 'sensor.vz_w', 'netz.w': 'sensor.vz_w'}))):
                st, a_ = post(STANDORT_PFAD, b_)
                ck(st == 400 and lesen(opf) == vo_ and a_.get('befund') == 'dieselbe Entity zweimal', 'AKKU_RICHTUNG_V1 %s -> 400, nichts geschrieben (%s %s)' % (n_, st, str(a_)[:120]))
            for x_ in ('plus', 'minus'):
                st, a_ = post(STANDORT_PFAD, hf_(x_, {'plus': 'minus', 'minus': 'plus'}[x_]))
                ck(a_.get('befund') != 'dieselbe Entity zweimal', 'AKKU_RICHTUNG_V1 Laden aus dem %s, Entladen aus der anderen Haelfte -> keine doppelte Entity (%s %s)' % (x_, st, str(a_)[:160]))
            sf_ = lambda s2_, b_: {'aktion': 'rollen', 'rollen': {'akku.lade_w': 'sensor.vz_w', 'akku.entlade_w': 'sensor.vz_w'}, 'normierung': {'akku.lade_w': {'summe': ['sensor.vz_w', 'sensor.vz2_w'], 'nur': 'plus'}, 'akku.entlade_w': {'summe': s2_, 'nur': b_}}}   # AKKU_MEHRERE_V1
            for s2_, b_, doppelt_ in ((['sensor.vz_w', 'sensor.vz2_w'], 'minus', False), (['sensor.vz_w', 'sensor.vz2_w'], 'plus', True), (['sensor.vz_w', 'sensor.vz3_w'], 'minus', True)):
                st, a_ = post(STANDORT_PFAD, sf_(s2_, b_))
                ck((a_.get('befund') == 'dieselbe Entity zweimal') == doppelt_, 'AKKU_MEHRERE_V1 beide Haelften einer Summe %s %s -> %s (%s %s)' % (s2_, b_, 'doppelt' if doppelt_ else 'geht', st, str(a_)[:160]))
            open(opf, 'wb').write(vo_); A.neu_laden()
            alt_a_, alt_b_ = lesen(pa), lesen(pb)
            Sw_ = json.loads(alt_b_.decode('utf-8'))
            Sw_['dinge'] += [{'id': 'haus', 'art': 'waermespeicher', 'platz': 'haus', 'text': 'Haus', 'kennwerte': {}, 'rollen': {'raum_c': 'sensor.w_raum'}},
                             {'id': 'waermepumpe', 'art': 'waermeerzeuger', 'platz': 'waermepumpe', 'text': 'WP', 'kennwerte': {'speicher': 'haus'}, 'rollen': {'laeuft': 'binary_sensor.w_an'}}]
            Sw_['fehlt_hier'] = ['haus.mittel_c', 'hk.kurve_a', 'hk.kurve_b', 'hk.mischer_soll_c', 'hk.schieber', 'hk.vorlauf_max_c', 'wp.sg4']
            for n_ in ('sg_ready', 'heizkurve'):   # in der Basis steht fuer sie kein Merker: der Mensch hatte sie nicht
                (Sw_.get('nicht_scharf') or {}).pop(n_, None)
            Swb_ = (json.dumps(Sw_, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
            try:
                open(pb, 'wb').write(Swb_)
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'haus.eg_c': 'sensor.w_raum2'}})
                ck(st == 200, 'SCHALTWEG_NEU_V1 ein Messwert an diesem Standort geht (%s %s)' % (st, str(a_)[:200]))
                ck((m.standort_lesen().get('kennwerte') or {}).get('waermepumpe') == {'speicher': 'haus'}, 'KENNWERT_WEG_V1 GET standort nennt auch Kennwerte in Worten (%s)' % m.standort_lesen().get('kennwerte'))
                ck('evcc_name' in (m.standort_lesen().get('kann') or ()) and _evcc_name_da(None) is False, 'EVCC_WELCHER_V1 GET standort: diese App kennt den Namen der Waermepumpe in evcc')
                wg_ = lambda: next(d_ for d_ in json.load(open(pa, encoding='utf-8'))['dinge'] if d_.get('id') == 'waermepumpe').get('kennwerte')   # VERKNUEPFT_V1: der Weg der Waerme aus der App, ohne Neustart; null = wie die Basis
                for v_, w_, s_ in (('', {}, 200), ('puffer', {}, 400), ('haus', {'speicher': 'haus'}, 200), ('', {}, 200), (None, {'speicher': 'haus'}, 200)):
                    st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'waermepumpe': {'speicher': v_}}})
                    ck(st == s_ and wg_() == w_ and m.neustart_noetig is False, 'VERKNUEPFT_V1 waermepumpe.speicher %r -> %s, %s (%s %s)' % (v_, s_, w_, st, str(a_)[:160]))
                for v_, w_, s_ in (([['22:00', '06:00']], [['22:00', '06:00']], 200), ('22-6', None, 400), ([['ab:cd', '99:99']], None, 400), ([['06:00', '05:00']], None, 400), ([['01:00', '02:00']] * 13, None, 400), ([], None, 200)):   # HAUS_REGELN_V1: Ruhezeiten; eine leere Liste nimmt sie weg
                    rv_ = wg_().get('ruhe'); st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'waermepumpe': {'ruhe': v_}}})
                    ck(st == s_ and wg_().get('ruhe') == (w_ if s_ == 200 else rv_) and ((m.standort_lesen().get('kennwerte') or {}).get('waermepumpe') or {}).get('ruhe') == wg_().get('ruhe'), 'HAUS_REGELN_V1 waermepumpe.ruhe %r -> %s (%s %s)' % (str(v_)[:40], s_, st, str(a_)[:200]))
                vs_, va_ = lesen(opf), lesen(pa)
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'wp.sg4': 'switch.w_kontakt'}})
                ck(st == 400 and str(a_.get('befund')).startswith('neuer Stellweg sg_ready') and 'noch einmal durchgehen' in str(a_.get('grund')) and 'sg_ready' not in str(a_.get('grund')) and lesen(opf) == vs_ and lesen(pa) == va_,
                   'SCHALTWEG_NEU_V1 der Kontakt der Waermepumpe, die hier niemand stellt -> 400 mit Weg im Klartext, nichts geschrieben (%s %s)' % (st, str(a_)[:240]))
                SCHALTWEG_NEU = False
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'wp.sg4': 'switch.w_kontakt'}})
                SCHALTWEG_NEU = True
                ck(st == 200, 'SCHALTWEG_NEU_V1 Rueckweg: Schalter aus -> wie bisher (%s %s)' % (st, str(a_)[:160]))
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'wp.sg4': 'switch.w_kontakt2'}})
                ck(st == 200 and next(d_ for d_ in json.load(open(pa, encoding='utf-8'))['dinge'] if d_.get('id') == 'waermepumpe')['rollen'].get('freigabe') == 'switch.w_kontakt2',
                   'SCHALTWEG_NEU_V1 am bestehenden Schaltweg laesst sich der Kontakt tauschen (%s %s)' % (st, str(a_)[:160]))
            finally:
                SCHALTWEG_NEU = True
                open(pb, 'wb').write(alt_b_); open(pa, 'wb').write(alt_a_)
                open(opf, 'wb').write(vo_) if vo_ is not None else (os.remove(opf) if os.path.exists(opf) else None)
                A.neu_laden()
            if ad_:
                st, a_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': ad_[0][2]}})
                ck(st == 400 and lesen(opf) == vo_ and 'dieselbe Entity' in str(a_.get('befund')), 'ROLLEN_APP_V2 Entity eines anderen Messwerts -> 400 (Befund von merge_app) (%s %s)' % (st, str(a_)[:120]))
            else:
                ck(False, 'ROLLEN_APP_V2 Testanlage ohne zweite Rolle')
        finally:
            globals()['scharf_lesen'] = alt_sl_
            m._aktiv_scharf = alt_as_
        ROLLEN_APP = False
        try:
            ck(post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_w'}})[0] == 400, 'ROLLEN_APP_V1 Schalter aus -> aktion unbekannt (400)')
        finally:
            ROLLEN_APP = True
        # KENNWERTE_APP_V1 (MOTOR_V31): ein Kennwert einzeln, ohne Neustart; Bereich hart; Uebernehmen nimmt nur, was der Entwurf nennt
        vo_ = lesen(opf)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'netz': {'bezug_ct_kwh': 33, 'einspeisung_ct_kwh': 8}}})
        ga_ = json.load(open(pa, encoding='utf-8')); gl_ = m.standort_lesen()
        ck(isinstance(gl_.get('steller'), dict) and all(isinstance(v_, str) for v_ in gl_['steller'].values()), 'KENNWERTE_APP_V1 GET standort steller je Stellweg des Katalogs (%s)' % gl_.get('steller'))
        ck(st == 200 and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['kennwerte'].get('bezug_ct_kwh') == 33 and lesen(pb) == nb
           and json.load(open(opf, encoding='utf-8')).get('kennwerte') == {'netz': {'bezug_ct_kwh': 33, 'einspeisung_ct_kwh': 8}} and m.neustart_noetig is False
           and (gl_.get('kennwerte') or {}).get('netz', {}).get('bezug_ct_kwh') == 33,
           'KENNWERTE_APP_V1 kennwerte -> 200, anlage.json und GET standort mit dem neuen Wert, Basis unveraendert (%s %s %s)' % (st, str(a_)[:160], gl_.get('kennwerte')))
        vo_ = lesen(opf)
        for b_, w_ in (({'netz': {'bezug_ct_kwh': 999}}, 'ausserhalb'), ({'netz': {'bezug_ct_kwh': True}}, 'bool'), ({'netz': {'gibt_es_nicht': 1}}, 'fremd'),
                       ({'kein_platz': {'bezug_ct_kwh': 30}}, 'Platz ohne Ding'), ({}, 'leer'), ({'netz': {}}, 'leer am Platz'),
                       ({'netz': {'bezug_ct_kwh': 10 ** 400}}, 'riesige Ganzzahl'), ({'netz': {'bezug_ct_kwh': '33'}}, 'Text'), ({'netz': {'speicher': 'puffer'}}, 'Weg der Waerme am falschen Platz'),
                       ({'netz': {'speicher': 'x' * 61}}, 'langer Text')):
            st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': b_})
            ck(st == 400 and lesen(opf) == vo_ and lesen(pb) == nb, 'KENNWERTE_APP_V1 %s -> 400, nichts geschrieben (%s %s)' % (w_, st, str(a_)[:120]))
        # VERBRAUCH_FRAGE_V1 (MOTOR_V42): die Antwort zu einem Kennwert steht im Overlay und in GET standort; eine falsche Form schreibt nichts
        st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'netz': {'bezug_ct_kwh': 33}}, 'antworten': {'frage.heizverbrauch': '{"kwh": 33}'}})
        ck(st == 200 and json.load(open(opf, encoding='utf-8')).get('antworten') == {'frage.heizverbrauch': '{"kwh": 33}'} and lesen(pb) == nb
           and (m.standort_lesen().get('antworten') or {}).get('frage.heizverbrauch') == '{"kwh": 33}', 'VERBRAUCH_FRAGE_V1 die Antwort zum Kennwert -> Overlay und GET standort (%s %s)' % (st, str(a_)[:160]))
        vo3_ = lesen(opf)
        for w_ in ([1], {'pv': 'ja'}, {'frage.x': 1}, {'frage.x': 'x' * 401}, {'frage.%d' % i_: 'x' for i_ in range(21)}):
            st, a_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'netz': {'bezug_ct_kwh': 32}}, 'antworten': w_})
            ck(st == 400 and lesen(opf) == vo3_, 'VERBRAUCH_FRAGE_V1 antworten %s -> 400, nichts geschrieben (%s %s)' % (str(w_)[:40], st, str(a_)[:120]))
        KENNWERTE_APP = False
        try:
            ck(post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'netz': {'bezug_ct_kwh': 31}}})[0] == 400, 'KENNWERTE_APP_V1 Schalter aus -> aktion unbekannt (400)')
        finally:
            KENNWERTE_APP = True
        vo2_ = lesen(opf)
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': SE})   # Zweitpruefer SOLL 6: der Entwurf nennt bezug wie die alte Basis (30) -> der Wert aus dem Overlay (33) bleibt
        ck(st == 200 and a_.get('kennwerte_verworfen') == [] and lesen(opf) == vo2_,
           'KENNWERTE_APP_V1 Uebernehmen (zeigen) -> Entwurf gleich der alten Basis verdraengt den Wert aus dem Overlay nicht (%s %s)' % (st, str(a_)[:200]))
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': dict(SE, kennwerte_geaendert={'netz': ['bezug_ct_kwh', 'einspeisung_ct_kwh']})})
        ck(st == 200 and a_.get('kennwerte_verworfen') == ['netz.bezug_ct_kwh', 'netz.einspeisung_ct_kwh'] and lesen(opf) == vo2_,
           'KENNWERT_WEG_V1 was der Mensch im Dialog geaendert oder geleert hat, verdraengt den Wert der Oberflaeche immer (%s %s)' % (st, str(a_)[:200]))
        for w_ in ([1], {'netz': 'x'}, {'netz': [1]}):
            st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': dict(SE, kennwerte_geaendert=w_)})
            ck(st == 400 and lesen(opf) == vo2_, 'KENNWERT_WEG_V1 kennwerte_geaendert %r -> 400 (%s %s)' % (w_, st, str(a_)[:120]))
        # WEG_AUS_ENTWURF_V1 am Weg des Uebernehmens: ein Weg der Waerme aus der Oberflaeche weicht, sobald der Entwurf die Antworten zum Haus traegt -- ohne sie bleibt er
        SEw_ = json.loads(json.dumps(SE))
        SEw_['dinge'].append({'id': 'puffer', 'art': 'waermespeicher', 'platz': 'puffer', 'text': 'Puffer', 'kennwerte': {'volumen_l': 800}, 'rollen': {n_ + '_c': 'sensor.puffer_' + n_ for n_ in ('oben', 'mitte', 'unten')}})
        ow_ = json.loads(vo2_)
        with open(opf, 'w', encoding='utf-8') as f_:
            json.dump(dict(ow_, kennwerte=dict(ow_['kennwerte'], puffer={'speicher': ''})), f_)
        weg2_ = [post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': dict(SEw_, antworten=w_)}) for w_ in ({'frage.x': 'ja'}, {'hb.boiler_wer': 'holz'})]
        ck([(s_, 'puffer.speicher' in (x_.get('kennwerte_verworfen') or [])) for s_, x_ in weg2_] == [(200, False), (200, True)],
           'WEG_AUS_ENTWURF_V1 am Weg des Uebernehmens: der Weg der Waerme aus der Oberflaeche weicht nur einem Entwurf mit Antworten zum Haus (%s)' % str([(s_, x_.get('kennwerte_verworfen'), x_.get('befund')) for s_, x_ in weg2_])[:300])
        with open(opf, 'wb') as f_:
            f_.write(vo2_)
        # ZIEL_ENTWURF_V1: unter Konfigurieren 'netz' gewaehlt; der Entwurf nennt 'kosten' -> die Liste nennt es, und danach gilt es. Was er nicht nennt, bleibt
        with open(opf, 'w', encoding='utf-8') as f_:
            json.dump(dict(json.loads(vo2_), ziele={'optimierung': 'netz', 'preis_prognose': 'wiederholen'}), f_)
        vo2_ = lesen(opf)
        zz_ = [dict(post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': dict(SE, ziele=z_)})[1].get('unterschiede') or []).get('Ziel anders') for z_ in ({'optimierung': 'kosten'}, {'optimierung': 'netz'}, {})]
        ck(zz_ == [1, None, None] and lesen(opf) == vo2_, 'ZIEL_ENTWURF_V1 die Liste vergleicht mit dem Ziel, das heute gilt (%s)' % zz_)
        SE31 = json.loads(json.dumps(SE)); SE31['ziele'] = {'optimierung': 'kosten'}; next(d_ for d_ in SE31['dinge'] if d_.get('id') == 'netz')['kennwerte']['bezug_ct_kwh'] = 31
        SE31['antworten'] = {'frage.heizverbrauch': '{"kwh": 31}'}
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': SE31})
        ga_ = json.load(open(pa, encoding='utf-8'))
        ck(st == 200 and json.load(open(opf, encoding='utf-8')).get('kennwerte') == {'netz': {'einspeisung_ct_kwh': 8}} and a_.get('kennwerte_verworfen') == ['netz.bezug_ct_kwh']
           and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['kennwerte'].get('bezug_ct_kwh') == 31
           and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['kennwerte'].get('einspeisung_ct_kwh') == 8,
           'KENNWERTE_APP_V1 Uebernehmen -> der Entwurf setzt bezug neu (31 gilt), einspeisung bleibt aus dem Overlay (%s %s)' % (st, str(a_)[:200]))
        ck(json.load(open(opf, encoding='utf-8')).get('ziele') == {'preis_prognose': 'wiederholen'} and ga_.get('ziele') == {'optimierung': 'kosten', 'preis_prognose': 'wiederholen'},
           'ZIEL_ENTWURF_V1 Uebernehmen -> es gilt das Ziel des Entwurfs, ein nicht genanntes bleibt (%s)' % ga_.get('ziele'))
        ck('antworten' not in json.load(open(opf, encoding='utf-8')) and (ga_.get('antworten') or {}).get('frage.heizverbrauch') == '{"kwh": 31}', 'VERBRAUCH_FRAGE_V1 Uebernehmen -> es gelten die Antworten des Entwurfs')
        ck(st == 200 and a_.get('geschrieben') is True and 'rollen' not in json.load(open(opf, encoding='utf-8'))
           and next(d_ for d_ in ga_['dinge'] if d_.get('id') == 'netz')['rollen']['w'] == 'sensor.haus_netz_w'
           and a_.get('rollen_verworfen') == 1,
           'ROLLEN_APP_V1 Uebernehmen -> rollen aus dem Overlay, es gilt der Entwurf, rollen_verworfen 1 (%s %s)' % (st, {k_: a_.get(k_) for k_ in ('geschrieben', 'grund', 'befund', 'rollen_verworfen')}))
        m.neustart_noetig = False   # wie ein Neustart
        nb = lesen(pb)
        # ZURUECK_GANZ_V1: dieses Uebernehmen zurueckholen -> was es dem Overlay nahm (Sensor, Preis, Antwort), steht wieder da; was seitdem eingetragen wurde, bleibt
        merk_ = an + '_zurueck_ganz'; ov0_ = json.loads(vo2_.decode('utf-8'))
        shutil.copytree(an, merk_, symlinks=True)
        zu_ = lambda: (setattr(m, 'neustart_noetig', False), post(UEBERNEHMEN_PFAD, {'aktion': 'verwerfen'}), json.load(open(opf, encoding='utf-8')) if os.path.exists(opf) else None, setattr(m, 'neustart_noetig', False))[1:3]
        def alt_():
            shutil.rmtree(an); shutil.copytree(merk_, an, symlinks=True); m.neustart_noetig = False
        ohne_ = lambda o_: {k_: v_ for k_, v_ in (o_ or {}).items() if k_ not in ('stand', 'von')}
        (st, a_), o_ = zu_()
        ck(st == 200 and ohne_(o_) == ohne_(ov0_) and set(ov0_) >= {'rollen', 'kennwerte', 'antworten', 'ziele'} and not [f_ for f_ in os.listdir(sd) if f_.startswith('overlay_')]
           and json.load(open(pa, encoding='utf-8')) == A.merge_app(json.loads(lesen(pb).decode('utf-8')), lesen(opf))[0],
           'ZURUECK_GANZ_V1 Zurueck -> Sensor, Preis und Antwort wie vor dem Uebernehmen (%s %s)' % (st, str(a_)[:160]))
        alt_()
        s1_ = post(STANDORT_PFAD, {'aktion': 'kennwerte', 'kennwerte': {'netz': {'bezug_ct_kwh': 29}}, 'antworten': {'frage.heizverbrauch': '{"kwh": 29}'}})[0]
        (st, a_), o_ = zu_()
        ck((s1_, st) == (200, 200) and o_['kennwerte'] == {'netz': {'bezug_ct_kwh': 29, 'einspeisung_ct_kwh': 8}} and o_['antworten'] == {'frage.heizverbrauch': '{"kwh": 29}'} and o_.get('rollen') == ov0_['rollen'],
           'ZURUECK_GANZ_V1 seitdem Eingetragenes bleibt, der Rest kommt wieder (%s %s %s)' % (s1_, st, o_))
        alt_()
        of_ = sorted(f_ for f_ in os.listdir(sd) if f_.startswith('overlay_'))
        ck(len(of_) == 1 and os.path.lexists(os.path.join(sd, 'anlage_basis_' + of_[0][8:])), 'ZURUECK_GANZ_V1 das Overlay liegt neben seiner Basis (%s)' % sorted(os.listdir(sd)))
        for w_, t_ in (('unlesbar', b'{'), ('gilt heute zum Teil nicht mehr', json.dumps(dict(ov0_, rollen={'netz.w': 'sensor.x', 'gibt.es_nicht': 'sensor.y'})).encode())):
            alt_(); open(os.path.join(sd, of_[0]), 'wb').write(t_)
            vh_ = json.load(open(opf, encoding='utf-8'))
            (st, a_), o_ = zu_()
            ck(st == 200 and lesen(pb) != nb and ohne_(o_) == (ohne_(vh_) if w_ == 'unlesbar' else dict(ohne_(ov0_), rollen={'netz.w': 'sensor.x'})) and a_.get('nicht_zurueck') == ([] if w_ == 'unlesbar' else ['gibt.es_nicht']),
               'ZURUECK_GANZ_V1 das Overlay von damals %s -> der Weg zurueck geht trotzdem, nur was nicht passt, bleibt weg (%s %s | %s)' % (w_, st, str(a_)[:160], o_))
        ZURUECK_GANZ = False
        alt_(); vh_ = json.load(open(opf, encoding='utf-8'))
        (st, a_), o_ = zu_()
        ZURUECK_GANZ = True
        ck(st == 200 and o_ == vh_, 'ZURUECK_GANZ_V1 Schalter aus -> das Overlay bleibt (%s)' % st)
        alt_(); shutil.rmtree(merk_)
        # rein: der Weg der Waerme und die Antworten zum Haus gelten nur mit ihrer Basis
        ov_ = lambda sp_, wer_, **k_: dict({'fassung': 'X', 'kennwerte': {p_: {'speicher': w_} for p_, w_ in sp_.items()}, 'antworten': {'hb.boiler_wer': wer_}}, **k_)
        h_ = ov_({'puffer': '', 'holzkessel': 'warmwasser,puffer'}, 'holz', kennwerte={'puffer': {'speicher': '', 'volumen_l': 900}, 'holzkessel': {'speicher': 'warmwasser,puffer'}})
        ck(overlay_zurueck(h_, None) == {'fassung': 'X', 'kennwerte': {'puffer': {'volumen_l': 900}}} and overlay_zurueck(None, None) is None
           and overlay_zurueck(h_, ov_({'waermepumpe': 'warmwasser,puffer'}, 'wp')) == {'fassung': 'X', 'kennwerte': {'puffer': {'volumen_l': 900}, 'waermepumpe': {'speicher': 'warmwasser,puffer'}}, 'antworten': {'hb.boiler_wer': 'wp'}}
           and overlay_zurueck(None, ov_({'puffer': ''}, 'holz')) == ov_({'puffer': ''}, 'holz') and h_['kennwerte']['puffer'] == {'speicher': '', 'volumen_l': 900},
           'ZURUECK_GANZ_V1 der Weg der Waerme von heute faellt, der von davor kommt wieder, der Rest bleibt')
        g_ = lambda **k_: {'id': 'g', 'platz': 'hausakku', 'geraet': dict({'schalten': {'griffe': {'entladen_max': {'entity': 'number.x'}}, 'nennleistung_w': 5000}}, **k_)}
        MG_ = {'dinge': [g_(), {'id': 'wp', 'platz': 'wp', 'geraet': {'schalten': {'klemme': 'switch.sg'}}}, {'id': 'pv', 'platz': 'pv'}, dict(g_(), platz=None), 7]}; aus_ = griffe_heute(MG_)
        ck(aus_ == {'hausakku': g_()['geraet']} and aus_['hausakku'] is not MG_['dinge'][0]['geraet'] and [griffe_heute(x_) for x_ in (None, {}, {'dinge': None}, {'dinge': [g_(schalten=None), g_(schalten={'griffe': 'x'})]})] == [{}] * 4,
           'GRIFFE_HEUTE_V1: nur Geraete mit Griffen, je Platz, als Kopie; wirft nie %s' % aus_)
        Kz_ = {'plaetze': {'puffer': {'kennwerte': {'speicher': {}, 'volumen_l': {}}}, 'pv': {'kennwerte': {'dach1_kwp': {}}}, 'haus': {}}}; hb_ = {'hb.boiler_wer': 'holz'}
        ck(weg_aus_entwurf({'antworten': hb_, 'kennwerte_geaendert': {'pv': ['x'], 'puffer': ['volumen_l']}}, Kz_)['kennwerte_geaendert'] == {'pv': ['x'], 'puffer': ['speicher', 'volumen_l']}
           and weg_aus_entwurf({'antworten': hb_}, Kz_)['kennwerte_geaendert'] == {'puffer': ['speicher']} and all(weg_aus_entwurf(x_, Kz_) is x_ for x_ in (
               None, [1], {}, {'antworten': {'pv': 'ja'}}, {'antworten': hb_, 'kennwerte_geaendert': [1]}, {'antworten': hb_, 'kennwerte_geaendert': {'pv': 'x'}}, {'antworten': hb_, 'kennwerte_geaendert': {'pv': [1]}})),
           'WEG_AUS_ENTWURF_V1 mit Antworten zum Haus zaehlt speicher ueberall als geaendert, sonst bleibt der Entwurf, wie er ist')
        # HEUTE_GILT_V1: Basis gedreht -> Sensor getauscht mit "Plus ist Bezug" -> Neu konfigurieren mit demselben Sensor: das Nein bleibt ein Nein
        merk_ = an + '_heute_gilt'
        shutil.copytree(an, merk_, symlinks=True)
        SEk = json.loads(json.dumps(SE31)); next(d_ for d_ in SEk['dinge'] if d_.get('id') == 'netz')['rollen']['w'] = 'sensor.es_norm_netz_w'
        for wie_, vor_, tausch_, erw_ in (('Nein beim Tausch', {'quelle': 'sensor.zwei_kw', 'umkehren': True}, {'quelle': 'sensor.zwei_kw', 'umkehren': False}, {'quelle': 'sensor.zwei_kw'}),
                                          ('Ja beim Tausch', {'quelle': 'sensor.zwei_kw'}, {'quelle': 'sensor.zwei_kw', 'umkehren': True}, {'quelle': 'sensor.zwei_kw', 'umkehren': True}),
                                          ('kein Tausch', {'quelle': 'sensor.zwei_kw', 'umkehren': True}, None, {'quelle': 'sensor.zwei_kw', 'umkehren': True})):
            os.path.exists(opf) and os.remove(opf)
            m.neustart_noetig = False
            st1_, a1_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': dict(SEk, normierung={'netz.w': vor_})})
            m.neustart_noetig = False
            st2_, a2_ = post(STANDORT_PFAD, {'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.zwei_kw'}, 'normierung': {'netz.w': tausch_}}) if tausch_ else (200, None)
            st3_, a3_ = post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': dict(SEk, normierung={'netz.w': {'quelle': 'sensor.zwei_kw'}})})
            gb_, ga_ = json.load(open(pb, encoding='utf-8')), json.load(open(pa, encoding='utf-8'))
            ck((st1_, st2_, st3_) == (200, 200, 200) and gb_.get('normierung') == {'netz.w': erw_} and ga_.get('normierung') == {'netz.w': erw_} and 'app_overlay' not in gb_,
               'HEUTE_GILT_V1 %s -> nach dem Uebernehmen %s (%s %s %s | %s %s)' % (wie_, erw_, st1_, st2_, st3_, gb_.get('normierung'), str([x_ for x_ in (a1_, a2_, a3_) if not (x_ or {}).get('ok')])[:200]))
        # ZURUECK_GANZ_V1: der fruehere Stand las die Rolle andersherum -- ein seitdem eingetragener Sensor behaelt sein Vorzeichen
        for wie_, vor_, nach_, tausch_, erw_ in (
                ('frueher gedreht, Sensor in kW', {'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw', 'umkehren': True}}}, {'normierung': {'netz.w': {'quelle': 'sensor.vier_kw'}}}, {'quelle': 'sensor.drei_kw'}, {'quelle': 'sensor.drei_kw', 'umkehren': False}),
                ('heute gedreht, Sensor in kW', {'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw'}}}, {'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw', 'umkehren': True}}}, {'quelle': 'sensor.drei_kw'}, {'quelle': 'sensor.drei_kw', 'umkehren': True}),
                ('beide gleich', {'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw', 'umkehren': True}}}, {'standort': 'X', 'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw', 'umkehren': True}}}, {'quelle': 'sensor.drei_kw'}, {'quelle': 'sensor.drei_kw', 'umkehren': True}),
                ('Sensor in W ohne Form', {'normierung': {'netz.w': {'quelle': 'sensor.zwei_kw', 'umkehren': True}}}, {'normierung': {'netz.w': {'quelle': 'sensor.vier_kw'}}}, None, {'quelle': 'sensor.drei_kw', 'umkehren': False})):
            os.path.exists(opf) and os.remove(opf)
            erg_ = []
            for b_ in (dict(SEk, **vor_), dict(SEk, **nach_)):
                m.neustart_noetig = False; j[0] += 1
                erg_.append(post(UEBERNEHMEN_PFAD, {'aktion': 'uebernehmen', 'entwurf': b_}))
            m.neustart_noetig = False; j[0] += 1
            erg_.append(post(STANDORT_PFAD, dict({'aktion': 'rollen', 'rollen': {'netz.w': 'sensor.drei_kw'}}, **({'normierung': {'netz.w': tausch_}} if tausch_ else {}))))
            erg_.append(post(UEBERNEHMEN_PFAD, {'aktion': 'verwerfen'}))
            ga_ = json.load(open(pa, encoding='utf-8'))
            ck([x_[0] for x_ in erg_] == [200] * 4 and ga_.get('normierung') == {'netz.w': erw_}, 'ZURUECK_GANZ_V1 Richtung, %s -> %s (%s | %s)' % (wie_, erw_, ga_.get('normierung'), str([x_ for x_ in erg_ if not x_[1].get('ok')])[:300]))
        Kp_ = {'eintraege': {'a.w': {'platz': 'a'}, 'b.w': {'platz': 'b'}}, 'plaetze': {'a': {}, 'b': {}}}
        ob_ = {'rollen': {'a.w': 'sensor.a', 'b.w': 'sensor.b'}, 'normierung': {'b.w': {'quelle': 'sensor.b'}}, 'kennwerte': {'a': {'x': 1}, 'b': {'y': 2, 'z': 3}}, 'ziele': {'k': 1}}
        ck(overlay_ohne_platz(ob_, {'dinge': [{'platz': 'a'}]}, Kp_) == ({'rollen': {'a.w': 'sensor.a'}, 'kennwerte': {'a': {'x': 1}}, 'ziele': {'k': 1}}, [('rollen', 'b.w'), ('kennwerte', 'b.y'), ('kennwerte', 'b.z')])
           and overlay_ohne_platz(ob_, {'dinge': [{'platz': 'a'}, {'platz': 'b'}]}, Kp_) == (ob_, []) and overlay_ohne_platz(None, {}, Kp_) == (None, []) and overlay_ohne_platz(ob_, {'dinge': [{'platz': 'b'}] * 2}, Kp_)[0] == {'ziele': {'k': 1}},
           'ZURUECK_GANZ_V1 ohne seinen Teil faellt ein Sensor samt Form und Angaben, alles andere bleibt')
        shutil.rmtree(an); shutil.copytree(merk_, an, symlinks=True); shutil.rmtree(merk_)
        m.neustart_noetig = False
        os.remove(opf); shutil.rmtree(os.path.join(an, SICHERUNG_APP), ignore_errors=True)   # ROLLEN_APP_V1: das Overlay dieses Tests weg (verwerfen unten prueft Byte fuer Byte ohne Overlay)
        for f_ in [sorted(f_ for f_ in os.listdir(sd) if f_.startswith('anlage_basis_'))[-1]] + [f_ for f_ in os.listdir(sd) if f_.startswith('overlay_')]:
            os.remove(os.path.join(sd, f_))   # die Sicherung dieses Uebernehmens weg: verwerfen unten prueft den Weg zurueck zum Pruefstandort
        j[0] += 5
        be_ = os.path.join(m.home, 'einrichtung', 'stellweg_test', '20260101_120000_ding_dose_bericht.json')
        os.makedirs(os.path.dirname(be_), exist_ok=True)
        open(be_, 'w').write('{}')
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'verwerfen'})
        ck(not os.path.exists(be_), 'T4_BERICHTE_V1 vorheriger Stand zurueck: der Bericht eines Geraets, das es dort nicht gibt, zaehlt nicht mehr')
        ck(st == 200 and a_.get('pruefstandort') is True and lesen(pb) == PB and lesen(pa) == PB and not os.path.exists(mk) and len(os.listdir(sd)) == 1
           and sorted(os.listdir(sd))[0].startswith('verworfen_') and lesen(os.path.join(sd, sorted(os.listdir(sd))[0])) == nb and m.neustart_noetig is True,
           'UEBERNAHME_APP_V1 verwerfen -> Pruefstandort zurueck, Marke weg, die verworfene Basis als verworfen_ gesichert, Riegel bis Neustart (%s %s)' % (st, a_))
        st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'verwerfen'})
        ck(st == 409 and lesen(pb) == PB, 'UEBERNAHME_APP_V1 verwerfen ohne Marke -> 409 (%s)' % st)
        UEBERNAHME_APP = False
        try:
            st, a_ = post(UEBERNEHMEN_PFAD, {'aktion': 'zeigen', 'entwurf': SE})
            ck(st == 404, 'UEBERNAHME_APP_V1 Schalter aus -> 404 (%s)' % st)
        finally:
            UEBERNAHME_APP = True
    finally:
        if m is not None and getattr(m, 'server', None) is not None:
            m.server.shutdown()
            m.server.server_close()
        for k_, v_ in alt_env.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_


def selbsttest_zugang(ck, tmp):   # ZUGANG_APP_V1: mit dem echten basis/anlage.py und basis/zugang_app.py neben motor/
    import http.client
    import importlib.util
    import secrets
    import stat as stat_
    global ZUGANG_APP
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qa, qz, qk = (os.path.join(root, 'basis', 'anlage.py'), os.path.join(root, 'basis', 'zugang_app.py'), os.path.join(root, 'anlage', 'katalog.json'))
    if not all(os.path.isfile(x_) for x_ in (qa, qz, qk)):
        ck(False, 'ZUGANG_APP_V1: basis/anlage.py, basis/zugang_app.py oder anlage/katalog.json fehlt neben motor/')
        return
    hs = os.path.join(tmp, 'hs_zug')
    ort, an, kf = os.path.join(hs, 'motor'), os.path.join(hs, 'anlage'), os.path.join(tmp, 'konfig_zug')
    for d_ in (ort, an, kf):
        os.makedirs(d_)
    shutil.copyfile(qk, os.path.join(an, 'katalog.json'))
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    alt_env = {k_: os.environ.get(k_) for k_ in ('ANLAGE_DIR', 'ES_KONFIG', MARKER_UMGEBUNG)}
    os.environ['ANLAGE_DIR'], os.environ['ES_KONFIG'] = an, kf
    os.environ.pop(MARKER_UMGEBUNG, None)
    sp_ = importlib.util.spec_from_file_location('motor_selbst_anlage_zug', qa)
    A = importlib.util.module_from_spec(sp_)
    sp_.loader.exec_module(A)
    P = {'version': 'T', 'standort': 'Haus Test', 'dinge': [{'id': 'netz', 'art': 'quelle', 'platz': 'netz', 'text': 'Netz', 'kennwerte': {'bezug_ct_kwh': 30},
                                                            'rollen': {'w': 'sensor.haus_netz_w'}}], 'bausteine': {}}
    pa, pb = os.path.join(an, 'anlage.json'), os.path.join(an, BASIS_DATEI)
    PB = (json.dumps(P, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
    open(pa, 'wb').write(PB)
    zd = os.path.join(hs, 'zugang')
    tok = 'Ab1-' + secrets.token_hex(18)
    m = None
    try:
        m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
                  basis=(A, _TreiberAttrappe))
        port = m.http_start()
        S = secrets.token_hex(32)
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
            f.write(S + '\n')

        def post(body, kopf=True, pfad=ZUGANG_PFAD):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
            b = json.dumps(body).encode()
            h_ = {'Content-Length': str(len(b))}
            if kopf:
                h_[SCHLUESSEL_KOPF] = S
            c.request('POST', pfad, body=b, headers=h_)
            r = c.getresponse()
            roh = r.read().decode('utf-8')
            c.close()
            return r.status, json.loads(roh), roh
        st, a_, _r = post({'aktion': 'setzen', 'name': 'evcc', 'wert': 'http://evcc:7070'})
        ck(st == 409 and not os.path.exists(zd), 'ZUGANG_APP_V1 ohne anlage_basis.json (Rechner) -> 409, nichts geschrieben (%s %s)' % (st, a_.get('grund')))
        open(pb, 'wb').write(PB)
        st, a_, _r = post({'aktion': 'setzen', 'name': 'evcc', 'wert': 'http://evcc:7070'}, kopf=False)
        ck(st == 401 and not os.path.exists(zd), 'ZUGANG_APP_V1 ohne Schluessel -> 401, nichts geschrieben')
        for b_ in ({'aktion': 'zaubern'}, {'aktion': 'setzen', 'name': 'mqtt', 'wert': 'x'}, {'aktion': 'setzen', 'name': 'evcc', 'wert': 'https://evcc:7070'},
                   {'aktion': 'setzen', 'name': 'tibber', 'wert': 'kurz'}, {'aktion': 'setzen', 'name': 'schreiber', 'wert': {'an': ['zaubern']}}):
            st, a_, r_ = post(b_)
            ck(st == 400 and not os.path.exists(os.path.join(zd, 'evcc.json')) and 'kurz' not in r_, 'ZUGANG_APP_V1 %s -> 400, nichts geschrieben (%s)' % (b_.get('name') or b_['aktion'], st))
        st, a_, r_ = post({'aktion': 'zeigen'})
        ck(st == 200 and a_.get('zugaenge') == {'evcc': {'quelle': None}, 'tibber': {'quelle': None}, 'schreiber': {'quelle': None}} and 'geraete' in a_.get('teile', []),
           'ZUGANG_APP_V1 zeigen leer -> 200, alle Quellen keine (%s %s)' % (st, a_.get('zugaenge')))
        ea_ = {'stand': 'x', 'preis': {'art': 'zeit'}}; aw_ = []   # EVCC_ABGLEICH_V1
        os.makedirs(os.path.join(hs, 'motor', 'lauf'), exist_ok=True)
        for alt_ in (60, 1000):
            json.dump({'fassung': WAECHTER_FASSUNG, 'gerechnet_um': jetzt_iso(m.uhr() - alt_), 'evcc_abgleich': ea_}, open(os.path.join(hs, WAECHTER_DATEI), 'w'))
            aw_.append(post({'aktion': 'zeigen'})[1].get('evcc_abgleich'))
        os.remove(os.path.join(hs, WAECHTER_DATEI))
        ck(aw_ == [ea_, None] and a_.get('evcc_abgleich', 0) is None, 'EVCC_ABGLEICH_V1 zeigen reicht den Vergleich des Waechters durch, nur wenn er laeuft (%s)' % aw_)
        st, a_, r_ = post({'aktion': 'setzen', 'name': 'tibber', 'wert': tok, 'von': 'Admin'})
        pt = os.path.join(zd, 'tibber.json')
        ok_m = os.path.exists(pt) and stat_.S_IMODE(os.stat(pt).st_mode) == 0o600 and stat_.S_IMODE(os.stat(zd).st_mode) == 0o700
        ck(st == 200 and a_.get('neustart') is True and tok not in r_ and json.load(open(pt)) == {'token': tok} and ok_m and a_['zugaenge']['tibber'] == {'quelle': 'app'},
           'ZUGANG_APP_V1 tibber setzen -> 200, Datei 0600 im Ordner 0700, Antwort ohne Token (%s)' % st)
        log_ = ''
        for w_, _d, fs_ in os.walk(hs):
            for f_ in fs_:
                if f_.endswith('.log'):
                    log_ += open(os.path.join(w_, f_), encoding='utf-8', errors='replace').read()
        ck('zugang tibber setzen von Admin' in log_ and tok not in log_, 'ZUGANG_APP_V1 Protokoll: Name und Aktion, nie der Wert')
        st, a_, r_ = post({'aktion': 'setzen', 'name': 'evcc', 'wert': {'url': 'http://192.0.2.20:7070'}})
        st2, a2, r2 = post({'aktion': 'setzen', 'name': 'schreiber', 'wert': {'fassung': 'SCHREIBER_V1', 'an': ['tibber', 'verteiler']}})
        st3, a3, r3 = post({'aktion': 'zeigen'})
        ck(st == 200 and st2 == 200 and st3 == 200 and a3['zugaenge']['evcc'] == {'quelle': 'app', 'url': 'http://192.0.2.20:7070'}
           and a3['zugaenge']['schreiber'] == {'quelle': 'app', 'an': ['tibber', 'verteiler']} and tok not in r3,
           'ZUGANG_APP_V1 evcc und schreiber setzen, zeigen nennt Adresse und Liste, nie den Token (%s %s %s %s)' % (st, st2, st3, a3.get('zugaenge')))
        vorher = open(pt, 'rb').read()
        open(os.path.join(kf, 'tibber.json'), 'w').write('{}')
        st, a_, r_ = post({'aktion': 'setzen', 'name': 'tibber', 'wert': 'Zz9-' + secrets.token_hex(18)})
        st2, a2, r2 = post({'aktion': 'loeschen', 'name': 'tibber'})
        st3, a3, r3 = post({'aktion': 'zeigen'})
        os.remove(os.path.join(kf, 'tibber.json'))
        ck(st == 409 and st2 == 409 and open(pt, 'rb').read() == vorher and a3['zugaenge']['tibber'] == {'quelle': 'konfig'},
           'ZUGANG_APP_V1 Datei im Konfigurationsordner gewinnt -> setzen/loeschen 409, App-Datei unveraendert (%s %s)' % (st, st2))
        open(os.path.join(kf, 'rechner.json'), 'w').write('{}')
        st, a_, r_ = post({'aktion': 'loeschen', 'name': 'evcc'})
        os.remove(os.path.join(kf, 'rechner.json'))
        ck(st == 409 and 'Rechner' in str(a_.get('grund')) and os.path.exists(os.path.join(zd, 'evcc.json')), 'ZUGANG_APP_V1 mit Rechner -> 409, nichts geloescht (%s)' % st)
        st, a_, r_ = post({'aktion': 'loeschen', 'name': 'evcc'})
        ck(st == 200 and not os.path.exists(os.path.join(zd, 'evcc.json')) and a_['zugaenge']['evcc'] == {'quelle': None, 'entfernt': True}, 'ZUGANG_APP_V1 loeschen -> 200, Datei weg (%s)' % st)
        P2 = dict(P, standort='Pruefstandort der App (Attrappe)')
        open(pa, 'wb').write((json.dumps(P2) + '\n').encode('utf-8'))
        st, a_, r_ = post({'aktion': 'setzen', 'name': 'evcc', 'wert': 'http://evcc:7070'})
        open(pa, 'wb').write(PB)
        ck(st == 409 and 'Pr\u00fcfstandort' in str(a_.get('grund')) and not os.path.exists(os.path.join(zd, 'evcc.json')), 'ZUGANG_APP_V1 am Pruefstandort -> 409 (%s)' % st)
        m.neustart_noetig = True
        st, a_, r_ = post({'aktion': 'zeigen'})
        m.neustart_noetig = False
        ck(st == 409 and 'neu starten' in str(a_.get('grund')), 'ZUGANG_APP_V1 vor dem Neustart nach Uebernehmen -> 409 (%s)' % st)
        ZUGANG_APP = False
        try:
            st, a_, r_ = post({'aktion': 'zeigen'})
            ck(st == 404, 'ZUGANG_APP_V1 Schalter aus -> 404 (%s)' % st)
        finally:
            ZUGANG_APP = True
    finally:
        if m is not None and getattr(m, 'server', None) is not None:
            m.server.shutdown()
            m.server.server_close()
        for k_, v_ in alt_env.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_


def selbsttest_schalt_test(ck, tmp, m, j, kh, post, get, rc_, starter):   # SCHALT_TEST_V1 (MOTOR_V32)
    global SCHALT_TEST, STELLT, BAENDER, KOSTEN
    ST = m._schalt_modul()
    q = SCHALT_TEST_PFAD + '?stellweg=ding_luefter'
    log, umg = {}, []

    def erzaehlt(cmd, env, log_):
        p_ = starter(cmd, env, log_)
        log['p'] = log_
        umg.append((cmd, dict(env)))
        with open(log_, 'w') as f:
            a_ = ST.Anzeige(aus=lambda z: f.write(z + '\n'), um=lambda: jetzt_iso(j[0]))
            f.write('STELLWEG-TEST ding_luefter\n')
            a_.plan([('1', 'Heutigen Stand merken'), ('2', 'Kurz einschalten'), ('3', 'Wieder ausschalten')])
            a_.los('1')
            a_.fertig('1', True, 'Heutiger Stand: aus')
            a_.los('2')
            a_.sieht('Kurz einschalten: es meldet \u201eaus\u201c')
        return p_
    alt_st = m.test_starter
    m.test_starter = erzaehlt
    try:
        rc_[0] = None
        c0, d0 = get(q)
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'von': 'Admin'})
        c1, d1 = get(q)
        e = (d1.get('tests') or {}).get('ding_luefter') or {}
        ck(c0 == 200 and c1 == 200 and list(d1['tests']) == ['ding_luefter'] and e.get('phase') == 'laeuft' and [x['stand'] for x in e['schritte']] == ['ok', 'laeuft', 'offen']
           and 'es meldet' in e['schritte'][1]['text'] and e.get('von') == 'Admin' and e.get('grund') is None and e.get('name') and _iso_zeit(e.get('start')) is not None,
           'SCHALT_TEST_V1 waehrend des Tests: Schritte live mit Wert, ohne Schluessel lesbar (%s)' % e)
        with open(log['p'], 'a') as f:
            f.write('ABBRUCH: switch.test_x nicht zurueckgelesen\n')
            a_ = ST.Anzeige(aus=lambda z: f.write(z + '\n'), um=lambda: jetzt_iso(j[0]))
            a_.fertig('2', False, 'Eingeschaltet, das Ger\u00e4t meldet \u201eaus\u201c')
        rc_[0] = 1
        e = get(q)[1]['tests']['ding_luefter']
        ck(e['phase'] == 'fehl' and e['grund'] == 'Eingeschaltet, das Ger\u00e4t meldet \u201eaus\u201c' and e['grund_roh'].startswith('ABBRUCH') and e['kein_test'] is False
           and [x['stand'] for x in e['schritte']] == ['ok', 'fehler', 'entfallen'] and m.geraet_test('ding_luefter')['grund'].startswith('ABBRUCH'),
           'SCHALT_TEST_V1 gescheitert: sofort beim Fragen geerntet, der Grund ist der rote Schritt, die Zeile des Werkzeugs bleibt daneben (%s)' % e)
        rc_[0] = None
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
        with open(log['p'], 'w') as f:
            f.write('KEIN TEST: Entity nicht lesbar\n')
            a_ = ST.Anzeige(aus=lambda z: f.write(z + '\n'))
            a_.plan([('vor', 'Pr\u00fcfen')])
            a_.los('vor')
            a_.scheitert('Das Ger\u00e4t ist gerade nicht erreichbar')
        rc_[0] = 1
        e = get(SCHALT_TEST_PFAD)[1]['tests']['ding_luefter']
        ck(e['phase'] == 'fehl' and e['kein_test'] is True and e['grund'] == 'Das Ger\u00e4t ist gerade nicht erreichbar' and e['grund_roh'] == 'KEIN TEST: Entity nicht lesbar',
           'SCHALT_TEST_V1 kein Test: als solcher gekennzeichnet, der Grund nie eine ANZEIGE-Zeile (%s)' % e)
        rc_[0] = None
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
        with open(log['p'], 'a') as f:
            f.write('Traceback: Absturz\n')
            a_ = ST.Anzeige(aus=lambda z: f.write(z + '\n'))
            a_.fertig('6', True, 'Steuerung wieder frei')
        rc_[0] = 1
        e = get(q)[1]['tests']['ding_luefter']
        ck(e['grund_roh'] == 'Traceback: Absturz' and m.geraet_test('ding_luefter')['grund'] == 'Traceback: Absturz', 'SCHALT_TEST_V1 Absturz: der Grund ist die letzte Zeile des Werkzeugs, nie eine ANZEIGE-Zeile (%s)' % e['grund_roh'])
        OF = []
        for p_ in (0, 1):   # WIRKUNG_OFFEN_V1
            rc_[0] = None
            post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
            with open(log['p'], 'a') as f:
                ST.Anzeige(aus=lambda z: f.write(z + '\n')).fertig('3', None, 'nicht gepr\u00fcft', offen='Nur gesendet.')
            rc_[0] = p_
            OF.append(get(q)[1]['tests']['ding_luefter'])
        ck([e.get('offen') for e in OF] == ['Nur gesendet.', None] and [e['phase'] for e in OF] == ['bestanden', 'fehl'] and not any('offen' in s_ for e in OF for s_ in e['schritte']),
           'WIRKUNG_OFFEN_V1 was der Test nicht geprueft hat, steht am bestandenen Test, nicht am gescheiterten (%s)' % OF)
        EC = []   # FS_ECHT_V1
        le_ = m._fs_lief_echt
        for lief_, satz_ in ((False, ST.OFFEN_START), (True, ST.OFFEN_START), (True, 'Nur gesendet.')):
            rc_[0] = None
            post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
            with open(log['p'], 'a') as f:
                ST.Anzeige(aus=lambda z: f.write(z + '\n')).fertig('3', None, 'Der erste echte Start steht noch aus', offen=satz_)
            rc_[0] = 0
            m._fs_lief_echt = lambda sw_, l_=lief_: l_
            e = get(q)[1]['tests']['ding_luefter']
            EC.append((e.get('offen'), sum(1 for s_ in e['schritte'] if s_['text'] == ST.LIEF_ECHT and s_['stand'] == 'ok')))
        m._fs_lief_echt = le_
        from basis import treiber_geraet as TG_
        zp_ = os.path.join(m.steller_home, 'treiber', 'ding_luefter', 'zustand.json')
        os.makedirs(os.path.dirname(zp_), exist_ok=True)
        vor_ = open(zp_).read() if os.path.exists(zp_) else None
        g_ = m._basis_holen()[0].geraet(next(x['id'] for x in m._geraete()['geraete'] if x.get('stellweg') == 'ding_luefter'))
        W_ = []
        for z_ in ({}, {'g_echt': {'um': 1.0, 'marke': 'x'}}, {'g_echt': {'um': 1.0, 'marke': TG_.fs_echt_marke(g_)}}):
            with open(zp_, 'w') as f:
                json.dump(z_, f)
            W_.append(m._fs_lief_echt('ding_luefter'))
        os.unlink(zp_) if vor_ is None else open(zp_, 'w').write(vor_)
        ck(EC == [(ST.OFFEN_START, 0), (None, 1), ('Nur gesendet.', 0)] and W_ == [False, False, True] and m._fs_lief_echt('gibt_es_nicht') is False,
           'FS_ECHT_V1 hat die App das Geraet seitdem selbst gestartet, ist der Vorbehalt des stillen Tests erledigt, ein anderer Vorbehalt bleibt (%s %s)' % (EC, W_))
        rc_[0] = None
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
        m._tests()['ding_luefter']['pid'] = 2 ** 22 + 12346
        m.test_prozesse = {}   # der Motor ist neu gestartet, den Prozess gibt es nicht mehr
        e = get(q)[1]['tests']['ding_luefter']
        ck(e['phase'] == 'fehl' and e['grund'] == SCHALT_TEST_ABBRUCH and [x['stand'] for x in e['schritte']] == ['ok', 'fehler', 'entfallen'],
           'SCHALT_TEST_V1 Neustart mitten im Test: der Schritt ist rot, der Grund sagt warum (%s)' % e['grund'])
        rc_[0] = 1
        z = m.zustand()
        ck((z.get('schalt_tests') or {}).get('ding_luefter', {}).get('grund') == e['grund'] and all(x.get('name') and x.get('phase') in TEST_PHASEN for x in z['schalt_tests'].values())
           and z['schalt_tests']['ding_luefter']['selbst'] is False,
           'SCHALT_TEST_V1 steht auch im Zustand, jeder Stellweg mit Namen und Phase (%s)' % sorted(z['schalt_tests']))
        SCHALT_TEST = False
        try:
            ck(get(q)[0] == 404 and 'schalt_tests' not in m.zustand(), 'SCHALT_TEST_V1 Schalter aus: Pfad 404, Feld fehlt (wie V31)')
        finally:
            SCHALT_TEST = True
        # STELLJOURNAL_V1: drei Schreiber (Tor, Treiber im Kettenheim, Test des Motors) -> eine Liste
        from basis import stelljournal as SJ
        ck(any((c_[1] or {}).get('ES_STELLT') == m.lauf and (c_[1] or {}).get('ES_STELLT_NAME') == 'ding_luefter' for c_ in umg), 'STELLJOURNAL_V1 der Test des Motors bekommt den Ordner fuer sein Journal')
        uhr_ = lambda ab: (lambda: dt.datetime.fromtimestamp(j[0] - ab).astimezone())
        for o_ in (os.path.join(m.home, 'schreibtor'), os.path.join(kh, 'treiber', 'evcc_rahmen')):
            os.makedirs(o_, exist_ok=True)
        SJ.Journal(os.path.join(m.home, 'schreibtor'), uhr=uhr_(8 * 86400)).eintrag('d2', 'ha', 'number.alt', 'd2.last_w', 1, 2)
        SJ.Journal(os.path.join(m.home, 'schreibtor'), uhr=uhr_(3600)).eintrag('d2', 'ha', 'number.w', 'd2.last_w', '800', 400, grund='liefert')
        SJ.Journal(os.path.join(kh, 'treiber', 'evcc_rahmen'), uhr=uhr_(1800)).eintrag('evcc_rahmen', 'evcc', 'residualPower', 'residual', 0, 500)
        SJ.Journal(m.lauf, uhr=lambda: dt.datetime.fromtimestamp(_iso_zeit(e['start']) + 1).astimezone()).eintrag('ding_luefter', 'ha', 'switch.l', 'kontakt', 'off', 'off', test=True)
        c_, d_ = get(STELLT_PFAD)
        V_ = {v_['sw']: v_ for v_ in d_.get('vorgaenge') or [] if v_['technik']}
        ck(c_ == 200 and set(V_) == {'d2', 'evcc_rahmen', 'ding_luefter'} and V_['d2']['satz'] == 'gibt 400 W ab (vorher 800 W)' and V_['d2']['name'] == 'Zusatzakku' and V_['d2']['ding'] == 'zusatzakku' and V_['ding_luefter']['ding'] and V_['d2']['grund'] == 'Liefert'
           and V_['ding_luefter']['art'] == 'test' and V_['ding_luefter']['ergebnis'] == 'fehl' and V_['ding_luefter']['name'] != 'ding_luefter' and d_['seit'] and d_['tage'] == 7,
           'STELLJOURNAL_V1 GET stellt: alle drei Quellen, nur die letzten Tage, Namen, Ergebnis des Tests (%s)' % d_)
        ck([v_['sw'] for v_ in get(STELLT_PFAD + '?stellweg=d2')[1]['vorgaenge']] == ['d2'], 'STELLJOURNAL_V1 GET stellt: nur ein Stellweg')
        STELLT = False
        try:
            ck(get(STELLT_PFAD)[0] == 404, 'STELLJOURNAL_V1 Schalter aus: Pfad 404')
        finally:
            STELLT = True
        # BAENDER_V1: je Geraet eine Zeile aus Anlagenmodell, Schutz, Plan und Journal; ohne Modell ein Grund, nie ein Fehler
        alt_a = m.anzeige_modell
        try:
            m.anzeige_modell = lambda: {'anzeige': None, 'grund': 'kein Standort'}
            c_, d_ = get(BAENDER_PFAD)
            ck(c_ == 200 and d_['zeilen'] == [] and d_['lage'] is None and d_['grund'] == 'kein Standort', 'BAENDER_V1 ohne Anlagenmodell: 200 mit Grund (%s)' % d_)
            m.anzeige_modell = lambda: {'anzeige': {'dinge': [{'id': 'zusatzakku', 'platz': 'zusatzakku', 'art': 'akku', 'rollen': {}}, {'id': 'waermepumpe', 'platz': 'waermepumpe', 'art': 'erzeuger', 'rollen': {}}]}}
            c_, d_ = get(BAENDER_PFAD)
            ck(c_ == 200 and not d_.get('fehler') and [z_['id'] for z_ in d_['zeilen']][:1] == ['zusatzakku'] and d_['lage']['art'] in ('ok', 'hinsehen', 'fehler', 'hand') and d_['lage']['text']
               and d_['stand'], 'BAENDER_V1 GET baender: Zeilen und Lage (%s)' % str(d_)[:400])
        finally:
            m.anzeige_modell = alt_a
        BAENDER = False
        try:
            ck(get(BAENDER_PFAD)[0] == 404, 'BAENDER_V1 Schalter aus: Pfad 404')
        finally:
            BAENDER = True
        # KOSTEN_V1: was der Strom gekostet hat; neu gerechnet nur, wenn sich die Datei aendert
        c_, d_ = get(KOSTEN_PFAD)
        ck(c_ == 200 and d_['tage'] == [] and d_['vergleich'] is False and d_['grund'], 'KOSTEN_V1 ohne Datei: 200 mit Grund (%s)' % d_)
        from basis import nutzen as NZ
        kp_, ha_ = os.path.join(m.steller_home, NZ.ROH_REL), dt.datetime.fromtimestamp(m.uhr()).replace(hour=0, minute=0, second=0, microsecond=0)
        os.makedirs(os.path.dirname(kp_), exist_ok=True)

        def ko_(tage):
            with open(kp_, 'w') as f:
                f.write(','.join(NZ.KOPF_ROH) + '\n')
                for i_ in range(96 * tage):
                    f.write('%s,30.0,8.0,0.1,0.0,0.0,0.0,0.1,0.0,0.0,,,W\n' % (ha_ - dt.timedelta(days=tage) + dt.timedelta(minutes=15 * i_)).isoformat())
        try:
            ko_(8)
            c_, d_ = get(KOSTEN_PFAD)
            ck(c_ == 200 and not d_.get('fehler') and len(d_['tage']) == 8 and d_['tage'][0]['ist'] == 2.88 and d_['vergleich'] is True and d_['summe']['m'] == 8, 'KOSTEN_V1 GET kosten: Tage und Summe (%s)' % str(d_)[:400])
            g_ = m._kosten_merker
            get(KOSTEN_PFAD)
            ck(m._kosten_merker is g_, 'KOSTEN_V1 dieselbe Datei: nicht noch einmal gerechnet')
            ck(m.kosten().get('fehlt') == [] and m.kosten().get('min_pct', 0) is None, 'KOSTEN_V1 ohne Hausakku keine Untergrenze')
            ko_(3)
            ck(len(get(KOSTEN_PFAD)[1]['tage']) == 3, 'KOSTEN_V1 neue Datei: neu gerechnet')
            kt_ = os.path.join(m.steller_home, NZ.TAG_REL)   # KOSTEN_JAHR_V1
            try:
                x_ = NZ.rechnen(NZ.ordnen(NZ.roh_lesen(kp_)))[0]
                v_ = [(ha_.date() - dt.timedelta(days=i_)).isoformat() for i_ in range(100, 60, -1)]
                NZ.tage_schreiben(kt_, {t_: dict(x_, d=t_, rechnung='1') for t_ in v_})
                d_ = get(KOSTEN_PFAD)[1]
                ck(d_['jahr']['n'] == 43 and d_['jahr']['ist'] == round(43 * 2.88, 2) and len(d_['tage']) == 3 and sum(z_['n'] for z_ in d_['monate']) == 43,
                   'KOSTEN_JAHR_V1 alte Tage aus der Tagesdatei, neu gerechnet, sobald sie da ist (%s)' % str(d_.get('monate'))[:300])
            finally:
                if os.path.exists(kt_):
                    os.remove(kt_)
            pa_ = os.path.join(m.steller_home, NZ.KAP_REL)   # die Groesse des Hausakkus: die Angabe des Standorts, sonst die des Lernkerns
            al_, wa_ = NZ.anzeige, open(pa_, 'rb').read() if os.path.exists(pa_) else None
            try:
                NZ.anzeige, ge_ = (lambda pf, akku=None, heute=None: ge_.append(akku) or al_(pf, akku, heute)), []
                for t_ in ('{"parameter": {"entlade_faktor": {"kap_kwh": 19.68}}}', '{}'):
                    with open(pa_, 'w') as f:
                        f.write(t_)
                    m.kosten()
                try:
                    kw_ = m._basis_holen()[0].kennwert('hausakku', 'kap_kwh')
                except Exception:   # noqa: BLE001 -- der Standort des Tests nennt keine
                    kw_ = None
                ck([a_['kap_kwh'] for a_ in ge_] == ([kw_] * 2 if kw_ else [19.68, None]), 'KOSTEN_V1 ohne Angabe gilt die Groesse des Lernkerns, und eine neue zaehlt sofort (%s)' % ge_)
            finally:
                NZ.anzeige = al_
                if wa_ is None:
                    os.remove(pa_)
                else:
                    with open(pa_, 'wb') as f:
                        f.write(wa_)
            KOSTEN = False
            ck(get(KOSTEN_PFAD)[0] == 404, 'KOSTEN_V1 Schalter aus: Pfad 404')
        finally:
            KOSTEN = True
            os.remove(kp_)
        # die Tests, die die App selbst faehrt: aus dem Protokoll im Kettenheim
        alt_n = m._schalt_namen
        m._schalt_namen = lambda: {'hausakku': ('Hausakku', 'eigen')}
        ep = os.path.join(kh, 'einrichtung', 'stellweg_test_hausakku.log')
        os.makedirs(os.path.dirname(ep), exist_ok=True)
        lt = time.localtime(j[0])
        kopf = '== STELLWEG_TEST_V1 (Werkzeug STELLWEG_TEST_V2) %s Stellweg hausakku, AUSFUEHREN\n' % time.strftime('%d.%m. %H:%M:%S', lt)
        i = ST.BEISPIEL_EIGEN.rindex('== STELLWEG_TEST_V1')
        rest = ST.BEISPIEL_EIGEN[i:].split('\n', 1)[1]
        halb = rest[:rest.index('SCHRITT 4')]
        try:
            e = m.schalt_tests()
            ck(e['hausakku']['phase'] == 'keiner' and e['hausakku']['selbst'] is True, 'SCHALT_TEST_V1 eigener Test: ohne Protokoll keiner; selbst nennt, wen die App von allein testet')
            bd_ = os.path.join(m.home, 'einrichtung', 'stellweg_test'); bf_ = os.path.join(bd_, 'gilt_bericht.json')
            os.makedirs(bd_, exist_ok=True)
            json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'hausakku', 'steller': 'eigen', 'ergebnis': 'bestanden', 'geprueft_am': '2026-12-01T10:00:00+01:00'}, open(bf_, 'w'))
            os.utime(bf_, (j[0] - 86400, j[0] - 86400))
            e = m.schalt_tests()['hausakku']
            ck(e['phase'] == 'bestanden' and e['stand'] == '2026-12-01T10:00:00+01:00' and e['gilt_bis'] and e['schritte'] == [] and e['grund'] is None, 'BESTANDEN_GILT_V1 nur der Bericht ist da: bestanden mit Datum, nie \u201enoch keiner\u201c (%s)' % e)
            os.utime(bf_, (j[0] - 40 * 86400, j[0] - 40 * 86400))
            ck(m.schalt_tests()['hausakku']['phase'] == 'keiner', 'BESTANDEN_GILT_V1 abgelaufener Bericht: noch keiner')
            os.remove(bf_)
            open(ep, 'w').write('alt\n' * 40000 + kopf + halb)
            e = m.schalt_tests()['hausakku']
            ck(e['phase'] == 'laeuft' and [x['stand'] for x in e['schritte']][:5] == ['ok', 'ok', 'ok', 'ok', 'laeuft'] and e['von'] == 'App' and e['name'] == 'Hausakku',
               'SCHALT_TEST_V1 eigener Test laeuft: aus dem Ende des Protokolls (%s)' % [x['stand'] for x in e['schritte']])
            g_, m.gestartet = m.gestartet, j[0] + 60   # die App startet mitten im Test neu: er ist mit ihr zu Ende
            e = m.schalt_tests()['hausakku']
            m.gestartet = g_
            ck(e['phase'] == 'fehl' and e['grund'] == SCHALT_TEST_ABBRUCH, 'SCHALT_TEST_V1 eigener Test, App neu gestartet: sofort abgebrochen, nicht erst nach der Frist (%s)' % e['phase'])
            R_ = lambda *z: m._schalt_rot([{'text': t_, 'stand': st_} for t_, st_ in z])   # noqa: E731
            ck(R_(('A', 'fehler'), ('B', 'ok'), ('C', 'fehler')) == 'A. Au\u00dferdem: C' and R_(('A', 'ok'), ('C', 'fehler')) == 'C' and R_(('A', 'ok')) is None,
               'SCHALT_TEST_V1 Grund: scheitert nach dem ersten roten Schritt noch das Zurueckstellen, stehen beide da')
            j[0] += SCHALT_TEST_EIGEN_S + 1
            e = m.schalt_tests()['hausakku']
            ck(e['phase'] == 'fehl' and e['grund'] == SCHALT_TEST_ABBRUCH and [x['stand'] for x in e['schritte']][4] == 'fehler' and 'laeuft' not in [x['stand'] for x in e['schritte']], 'SCHALT_TEST_V1 eigener Test ohne Ende: nach %d s abgebrochen (%s)' % (SCHALT_TEST_EIGEN_S, e['grund']))
            j[0] -= SCHALT_TEST_EIGEN_S + 1
            open(ep, 'w').write(kopf + rest)
            e = m.schalt_tests()['hausakku']
            ck(e['phase'] == 'bestanden' and e['grund'] is None and all(x['stand'] == 'ok' for x in e['schritte']) and any('623 W' in x['text'] for x in e['schritte']),
               'SCHALT_TEST_V1 eigener Test bestanden: die gemessene Wirkung steht da (%s)' % [x['text'] for x in e['schritte']][4:5])
            os.rename(ep, ep + '.x')
            os.symlink(ep + '.x', ep)
            ck(m.schalt_tests()['hausakku']['phase'] == 'keiner', 'SCHALT_TEST_V1 Protokoll im Kettenheim ein Verweis -> nie gelesen')
            os.remove(ep)
            alt_h, alt_s = m.home, m.steller_home
            os.rename(ep + '.x', ep)
            m.home = m.steller_home
            ck(m._schalt_eigen('hausakku') is None and os.path.isfile(ep), 'SCHALT_TEST_V1 am Rechner kein eigener Test')
            m.home, m.steller_home = alt_h, alt_s
        finally:
            m._schalt_namen = alt_n
    finally:
        m.test_starter = alt_st
        rc_[0] = 1
        m.tests_ernten()


def selbsttest_v16(ck, tmp):   # MOTOR_V16 (BAU2B_V1 par. 3): Gleich-Probe, Standort, Stellweg-Test, Anmeldung, Klartext; je Schalter aus -> 404 / Feld fehlt
    import http.client
    import secrets
    import types
    global STANDORT_APP, STELLWEG_TEST_APP, ANMELDUNG, KLARTEXT_ZUSTAND, ERSETZEN_TEST, EINSTELLUNG_ROLLE, ENTFERNEN_RUECKZUG, STANDORT_LAGE_ZUSTAND, ANMELDUNG_ABLAUF
    global PLAN_ANSTOSS   # PLAN_ANSTOSS_V1
    hs = os.path.join(tmp, 'hs_v16')
    ort, an = os.path.join(hs, 'motor'), os.path.join(hs, 'anlage')
    kh = os.path.join(tmp, 'kh_v16')   # Kettenheim (Steller-Heim)
    for d_ in (ort, an, kh):
        os.makedirs(d_)
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    j = [float(int(time.time()))]
    A = _AnlageStandort(an)
    alt_env = os.environ.pop(MARKER_UMGEBUNG, None)
    G_L = {'fassung': 'GERAET_V1', 'name': 'Luefter', 'ha_regel': ['automation.v_luefter'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.v_luefter'}], 'normal': 'aus', 'profil': None}}
    G_H = {'fassung': 'GERAET_V1', 'name': 'Kurve', 'stellweg': 'heizkurve', 'ha_regel': ['automation.v_hk'],
           'schalten': {'art': 'zahl', 'entity': 'input_number.v_hk', 'bereich': [-100, 100], 'normal': 'basis', 'profil': None}}
    G_S = {'fassung': 'GERAET_V1', 'name': 'Sp\u00fcl Maschine', 'ha_regel': [], 'ziel': {'art': 'einmal', 'modus': 'start_planen', 'fertig_bis': '18:00'},
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'stecker', 'entity': 'switch.v_spuel'}], 'normal': 'aus', 'profil': None}}
    BASIS = {'standort': 'Test', 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'haus', 'geraet': G_H}],
             'stellwege': {'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil'}}
    pa, pb, po = os.path.join(an, 'anlage.json'), os.path.join(an, BASIS_DATEI), os.path.join(an, OVERLAY_DATEI)
    with open(pa, 'w') as f:
        json.dump(BASIS, f)
    m = None
    try:
        m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
                  basis=(A, _TreiberAttrappe), uhr=lambda: j[0])
        m.herzschlag = j[0]
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id')}, grund_klartext=lambda g_, G_: 'Klartext %s (%s)' % (g_, G_.get('name')))
        m.pruefe_fn = lambda d: ['Geraet %s kaputt' % x.get('id') for x in d.get('dinge') or [] if (x.get('geraet') or {}).get('kaputt')]
        m.ha_da = HA_DA = {'n': 0, 'ids': {'input_number.v_holz', 'sensor.anderes'}, 'tot': False}   # EINSTELLUNG_DA_V1: HA-Attrappe (Sammel-GET)

        def ha_da_():
            HA_DA['n'] += 1
            if HA_DA['tot']:
                raise OSError('HA antwortet nicht')
            return {k_: {'state': '1'} for k_ in HA_DA['ids']}
        m.ha_da_leser = ha_da_
        port = m.http_start()
        S = secrets.token_hex(32)
        with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
            f.write(S + '\n')

        def post(pfad, body, kopf=True, roh=None):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=20)
            b = roh if roh is not None else json.dumps(body).encode()
            h_ = {'Content-Length': str(len(b))}
            if kopf:
                h_[SCHLUESSEL_KOPF] = S
            c.request('POST', pfad, body=b, headers=h_)
            r = c.getresponse()
            out = (r.status, json.loads(r.read().decode('utf-8')))
            c.close()
            return out

        def get(pfad):
            c = http.client.HTTPConnection('127.0.0.1', port, timeout=20)
            c.request('GET', pfad)
            r = c.getresponse()
            out = (r.status, json.loads(r.read().decode('utf-8')))
            c.close()
            return out

        def lesen(p_):
            return open(p_, 'rb').read() if os.path.exists(p_) else None
        kd = os.path.join(kh, 'treiber', 'ding_luefter')
        os.makedirs(kd)
        json.dump({'status': 'OK', 'stand': jetzt_iso(j[0] - 20), 'stufe': 0, 'grund': 'wartet auf Sonne', 'soll': {'luefter': 'off'}}, open(os.path.join(kd, 'kanal.json'), 'w'))
        m.steller_home = kh
        # (1) Gleich-Probe: ohne Overlay, Anmeldung und Test ist der Zustand ohne die vier neuen Felder der von V15 (alle vier Schalter aus)
        z1 = m.zustand()
        g1 = z1.get('geraete') or {}
        ck(sorted(g1) == ['ding_luefter', 'heizkurve'] and g1['ding_luefter'].get('grund_klartext') == AUTOMATIK_AUS_TEXT
           and g1['ding_luefter'].get('quelle') == 'basis' and g1['ding_luefter'].get('anmeldung') is None
           and g1['ding_luefter'].get('test') == {'phase': 'keiner', 'stand': None, 'grund': None} and g1['heizkurve'].get('grund_klartext') in (AUTOMATIK_AUS_TEXT, WARTET_PLAN, WARTET_START),
           'KLARTEXT_ZUSTAND_V1 je Geraet grund_klartext (aus dem Grund des Kanals), quelle basis, anmeldung null, test keiner (%s)' % {k_: g1.get('ding_luefter', {}).get(k_) for k_ in ('grund_klartext', 'quelle', 'test')})
        sp_, kj_ = os.path.join(m.ort, SCHARF_DATEI), os.path.join(kd, 'kanal.json')   # AUTOMATIK_AUS_V1
        s0_ = open(sp_, 'rb').read() if os.path.exists(sp_) else None
        k0_, r_ = json.load(open(kj_)), []
        for an_, dazu in ((True, {}), (False, {}), (False, {'status': 'FEHLER: Geraet nicht lesbar: x'}), (False, {'probe': {'phase': 'laeuft'}}), (None, {}), ('kaputt', {}),
                          (False, {'status': 'OK: steht auf frei (Absicht)'}), (None, {'status': 'SCHATTEN: wuerde Schalter an schreiben (ohne Marker)'}), (True, {'status': 'OK: steht auf frei (Absicht)'})):   # so schreibt es der Treiber
            if an_ is None:
                os.path.exists(sp_) and os.remove(sp_)
            else:
                open(sp_, 'w').write('{' if an_ == 'kaputt' else json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': an_, 'seit': jetzt_iso(j[0] - 60), 'von': 'Test', 'grund': None}}}))
            json.dump(dict(k0_, **dazu), open(kj_, 'w'))
            r_.append(m.zustand()['geraete']['ding_luefter']['grund_klartext'])
        os.path.exists(sp_) and os.remove(sp_)
        if s0_ is not None:
            open(sp_, 'wb').write(s0_)
        json.dump(k0_, open(kj_, 'w'))
        kl_ = 'Klartext wartet auf Sonne (Luefter)'
        ck(r_ == [kl_, AUTOMATIK_AUS_TEXT, kl_, kl_, AUTOMATIK_AUS_TEXT, kl_, AUTOMATIK_AUS_TEXT, AUTOMATIK_AUS_TEXT, kl_], 'AUTOMATIK_AUS_V1: ist die Automatik aus oder nie eingeschaltet, sagt der Satz das statt des Grundes der Regel; Fehler, Probe und eine unlesbare Datei nicht (%s)' % r_)
        r_ = []
        for st_ in ('FEHLER: Zuruecklesen: select.x steht auf auto', 'FEHLER: Schreiben: HTTP 500', 'FEHLER: Geraet nicht lesbar: x'):
            json.dump({'status': st_, 'stand': jetzt_iso(j[0] - 20), 'stufe': 0, 'grund': 'Absicht ab 14:00: sperren', 'soll': {'luefter': 'off'}}, open(os.path.join(kd, 'kanal.json'), 'w'))
            r_.append(m.zustand()['geraete']['ding_luefter']['grund_klartext'])
        json.dump({'status': 'OK', 'stand': jetzt_iso(j[0] - 20), 'stufe': 0, 'grund': 'wartet auf Sonne', 'soll': {'luefter': 'off'}}, open(os.path.join(kd, 'kanal.json'), 'w'))
        ck(r_ == ['Klartext FEHLER: Schreiben: kam nicht an (Luefter)'] * 2 + ['Klartext Absicht ab 14:00: sperren (Luefter)'],
           'NICHT_ANGEKOMMEN_V1 kam der Befehl nicht an, steht das da, nicht das Gewollte (%s)' % r_)
        STANDORT_APP = STELLWEG_TEST_APP = ANMELDUNG = KLARTEXT_ZUSTAND = False
        ERSETZEN_TEST = EINSTELLUNG_ROLLE = ENTFERNEN_RUECKZUG = STANDORT_LAGE_ZUSTAND = ANMELDUNG_ABLAUF = False   # Nachbesserung ZP: ohne Overlay gleich
        try:
            z0 = m.zustand()
        finally:
            STANDORT_APP = STELLWEG_TEST_APP = ANMELDUNG = KLARTEXT_ZUSTAND = True
            ERSETZEN_TEST = EINSTELLUNG_ROLLE = ENTFERNEN_RUECKZUG = STANDORT_LAGE_ZUSTAND = ANMELDUNG_ABLAUF = True
        neu4 = ('grund_klartext', 'test', 'anmeldung', 'quelle', 'modus', 'normal')
        z1p = dict(z1, geraete={n_: {k_: v_ for k_, v_ in e_.items() if k_ not in neu4} for n_, e_ in g1.items()})
        b1, b0 = json.dumps(z1p, sort_keys=True, ensure_ascii=False).encode(), json.dumps(z0, sort_keys=True, ensure_ascii=False).encode()
        ck(b1 == b0 and all(k_ not in e_ for e_ in z0['geraete'].values() for k_ in neu4),
           'GLEICH_V15: Zustand ohne die vier neuen Felder Byte fuer Byte wie mit allen vier Schaltern aus (= V15; %d/%d Bytes)' % (len(b1), len(b0)))
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id')})
        ck(m.zustand()['geraete']['ding_luefter']['grund_klartext'] is None, 'KLARTEXT_ZUSTAND_V1 ohne grund_klartext im Modul -> null')
        m.satz_mod = types.SimpleNamespace(satz=lambda g_: {'id': g_.get('id')}, grund_klartext=lambda g_, G_: 'Klartext %s (%s)' % (g_, G_.get('name')))
        # (2) Standort: ohne Basis-Datei (Rechner) 409, nichts geschrieben
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S})
        ck(st == 409 and lesen(po) is None and json.load(open(pa)) == BASIS, 'STANDORT_APP_V1 ohne anlage_basis.json -> 409, nichts geschrieben (%s %s)' % (st, a_.get('grund')))
        with open(pb, 'w') as f:
            json.dump(BASIS, f)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S}, kopf=False)
        ck(st == 401 and lesen(po) is None, 'STANDORT_APP_V1 ohne Schluessel -> 401, nichts geschrieben')
        for wie, b in (('aktion unbekannt', {'aktion': 'zaubern'}), ('geraet fehlt', {'aktion': 'geraet_uebernehmen'}),
                       ('Katalog-Stellweg', {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, stellweg='heizkurve')}),
                       ('id der Basis', {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'luefter'}),
                       ('id kaputt', {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'A b'}),
                       ('Einstellung kein Wert', {'aktion': 'einstellungen', 'werte': {'puffer_max_c': True}}),
                       ('ziele leer', {'aktion': 'ziele', 'ziele': {}})):
            st, a_ = post(STANDORT_PFAD, b)
            ck(st == 400 and lesen(po) is None, 'STANDORT_APP_V1 %s -> 400, nichts geschrieben (%s)' % (wie, st))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'luefter'})
        ck(st == 400 and 'Basis' in str(a_.get('fehler')) and not a_.get('befunde'), 'STANDORT_APP_V1 id der Basis -> 400 vor jeder Pruefung (nie ersetzt)')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'von': 'Admin'})
        ov = json.load(open(po)) if lesen(po) else {}
        A_m = json.load(open(pa))
        ck(st == 200 and a_.get('id') == 'spuel_maschine' and a_.get('stellweg') == 'ding_spuel_maschine' and ov.get('fassung') == OVERLAY_FASSUNG
           and [x['id'] for x in ov.get('dinge_dazu') or []] == ['spuel_maschine'] and ov['dinge_dazu'][0].get('platz', 0) is None
           and ov.get('stellwege') == {'ding_spuel_maschine': 'ha_profil'} and ov.get('von') == 'Admin' and ov.get('stand') == jetzt_iso(j[0])
           and A_m == A.merge_app(BASIS, ov)[0] and not os.path.isdir(os.path.join(an, SICHERUNG_APP)),
           'STANDORT_APP_V1 geraet_uebernehmen -> 200, id aus dem Namen (Umlaut wie der Assistent), Overlay + anlage.json = merge_app, ohne altes Overlay keine Sicherung (%s %s)' % (st, a_))
        pf_ = os.path.join(ort, PLAN_AUFTRAG_DATEI)   # PLAN_ANSTOSS_V1
        pa_ = json.load(open(pf_)) if os.path.isfile(pf_) else {}
        ck(pa_.get('fassung') == PLAN_AUFTRAG_FASSUNG and pa_.get('um') == jetzt_iso(j[0]) and pa_.get('grund') == 'standort geraet_uebernehmen spuel_maschine'
           and oct(os.stat(pf_).st_mode & 0o777) == '0o644', 'PLAN_ANSTOSS_V1 Uebernehmen -> plan_auftrag.json mit Fassung, Zeit, Grund, 644 (%s)' % pa_)
        os.remove(pf_)
        st_x, a_x = post('/api/v1/scharf', {'stellweg': 'ding_spuel_maschine', 'scharf': True, 'von': 'T'})
        st_y, a_y = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'A b'})
        ck(st_x == 409 and st_y == 400 and not os.path.exists(pf_), 'PLAN_ANSTOSS_V1 abgelehnt (Scharf ohne Test, Uebernehmen mit kaputter id) -> kein Auftrag (%s %s)' % (st_x, st_y))
        PLAN_ANSTOSS = False
        try:
            m._plan_anstossen('probe')
            ck(not os.path.exists(pf_), 'PLAN_ANSTOSS_V1 Schalter aus -> kein Auftrag (wie V16)')
        finally:
            PLAN_ANSTOSS = True
        m._plan_anstossen('probe')
        ck(os.path.isfile(pf_), 'PLAN_ANSTOSS_V1 Schalter an -> Auftrag (Gegenstueck)')
        os.remove(pf_)
        z = m.zustand()['geraete']
        ck(z.get('ding_spuel_maschine', {}).get('quelle') == 'app' and z['ding_luefter']['quelle'] == 'basis', 'KLARTEXT_ZUSTAND_V1 quelle app fuer das Geraet des Overlays')
        ck(z['ding_spuel_maschine'].get('modus') == 'start_planen' and z['ding_spuel_maschine'].get('normal') == 'aus' and z['ding_luefter'].get('modus') is None
           and z['heizkurve'].get('normal') == 'basis', 'KLARTEXT_ZUSTAND_V1 modus (ziel.modus) und normal (schalten.normal) je Geraet')
        ck(get(STANDORT_PFAD)[1].get('schnittstelle') == SCHNITTSTELLE, 'STANDORT_APP_V1 GET standort mit schnittstelle')
        st, a_ = get(STANDORT_PFAD)
        ck(st == 200 and a_.get('overlay') == ov and a_.get('befunde') == [] and a_.get('basis_md5') == hashlib.md5(open(pb, 'rb').read()).hexdigest()[:8]
           and a_.get('ziele') == {'optimierung': 'kosten'} and a_.get('einstellungen') == [{'id': 'puffer_max_c', 'wert': 80, 'quelle': 'vorgabe', 'entity': None, 'nur_rolle': False, 'entity_da': None}],
           'STANDORT_APP_V1 GET standort {overlay, befunde, basis_md5, einstellungen, ziele} (%s)' % {k_: a_.get(k_) for k_ in ('befunde', 'basis_md5', 'ziele')})
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_L})
        ck(st == 200 and a_.get('id') == 'luefter_2', 'STANDORT_APP_V1 Name einer Basis-id -> naechste freie id (luefter_2)')
        # neuer Befund -> 400, nichts geschrieben
        v_o, v_a = lesen(po), lesen(pa)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, kaputt=True), 'id': 'neu_kaputt'})
        ck(st == 400 and a_.get('befunde') == ['Geraet neu_kaputt kaputt'] and a_.get('befund') == 'Geraet neu_kaputt kaputt' and lesen(po) == v_o and lesen(pa) == v_a,
           'STANDORT_APP_V1 neuer Befund (pruefe) -> 400 mit Befund, Overlay und anlage.json unveraendert (%s %s)' % (st, a_.get('befunde')))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'ziele', 'ziele': {'optimierung': 'billig'}})
        ck(st == 400 and 'nicht im Katalog' in str(a_.get('befunde')) and lesen(po) == v_o and lesen(pa) == v_a, 'STANDORT_APP_V1 neuer Befund (merge_app) -> 400, nichts geschrieben')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': 500}})
        ck(st == 400 and lesen(po) == v_o, 'STANDORT_APP_V1 Einstellung ausser Bereich -> 400, nichts geschrieben')
        # ersetzen: nur nicht scharf
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, name='Sp\u00fcl Maschine', ha_regel=['automation.v_spuel'])})
        sd = os.path.join(an, SICHERUNG_APP)
        ov = json.load(open(po))
        ck(st == 200 and [x['id'] for x in ov['dinge_dazu']] == ['luefter_2', 'spuel_maschine'] and ov['dinge_dazu'][1]['geraet']['ha_regel'] == ['automation.v_spuel']
           and len([f_ for f_ in os.listdir(sd) if f_.startswith('anlage_app_')]) == 2, 'STANDORT_APP_V1 dieselbe id nicht scharf -> ersetzt; Sicherung des alten Overlays')
        sc = os.path.join(ort, SCHARF_DATEI)
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_spuel_maschine': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
        v_o, v_a = lesen(po), lesen(pa)
        for wie, b in (('ersetzen', {'aktion': 'geraet_uebernehmen', 'geraet': G_S}), ('entfernen', {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})):
            st, a_ = post(STANDORT_PFAD, b)
            ck(st == 409 and 'scharf' in str(a_.get('grund')) and lesen(po) == v_o and lesen(pa) == v_a, 'STANDORT_APP_V1 %s eines scharfen Geraets -> 409, nichts geschrieben (%s)' % (wie, st))
        with open(sc, 'w') as f:
            f.write('{kaputt')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})
        ck(st == 409 and lesen(po) == v_o, 'STANDORT_APP_V1 scharf-Datei unlesbar -> wie scharf (409)')
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_spuel_maschine': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
        ck(post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'luefter'})[0] == 409 and post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'gibtsnicht'})[0] == 400
           and lesen(po) == v_o, 'STANDORT_APP_V1 entfernen: Basis-Geraet 409, unbekannt 400')
        # ziele, einstellungen
        st, a_ = post(STANDORT_PFAD, {'aktion': 'ziele', 'ziele': {'optimierung': 'netz'}})
        ck(st == 200 and json.load(open(po))['ziele'] == {'optimierung': 'netz'} and json.load(open(pa))['ziele'] == {'optimierung': 'netz'}
           and get(STANDORT_PFAD)[1].get('ziele') == {'optimierung': 'netz'}, 'STANDORT_APP_V1 ziele -> Overlay und anlage.json')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': 70}})
        ck(st == 200 and json.load(open(pa))['einstellungen'] == {'puffer_max_c': 70}
           and get(STANDORT_PFAD)[1]['einstellungen'] == [{'id': 'puffer_max_c', 'wert': 70, 'quelle': 'app', 'entity': None, 'nur_rolle': False, 'entity_da': None}], 'STANDORT_APP_V1 einstellungen -> anlage.json, Quelle app')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': None}})
        ck(st == 200 and json.load(open(po))['einstellungen'] == {}, 'STANDORT_APP_V1 einstellungen null -> Wert weg')
        # entfernen: Anmeldung und Berichte der Tests gehen mit
        et = os.path.join(hs, 'einrichtung', 'stellweg_test')
        os.makedirs(et)
        for f_ in ('20261215_101010_ding_spuel_maschine_bericht.json', '20261215_101010_ding_spuel_maschine_sicherung.json', '20261215_101010_ding_luefter_bericht.json'):
            open(os.path.join(et, f_), 'w').write('{}')
        schutz_atomar(os.path.join(ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'ding_spuel_maschine': {'seit': jetzt_iso(j[0])}}})
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'spuel_maschine'})
        ov = json.load(open(po))
        ck(st == 200 and [x['id'] for x in ov['dinge_dazu']] == ['luefter_2'] and 'ding_spuel_maschine' not in ov['stellwege']
           and sorted(os.listdir(et)) == ['20261215_101010_ding_luefter_bericht.json'] and len(os.listdir(os.path.join(sd, 'tests'))) == 2
           and anmeldung_lesen(ort) == {} and 'ding_spuel_maschine' not in m.zustand()['geraete'],
           'STANDORT_APP_V1 geraet_entfernen -> aus Overlay und Zustand; Anmeldung weg; Berichte seiner Tests in die Sicherung (T4), fremde bleiben')
        for i_ in range(12):
            post(STANDORT_PFAD, {'aktion': 'einstellungen', 'werte': {'puffer_max_c': 60 + i_}})
            j[0] += 1
        ck(len([f_ for f_ in os.listdir(sd) if f_.startswith('anlage_app_')]) == SICHERUNG_APP_N, 'STANDORT_APP_V1 Sicherung: hoechstens die letzten 10')
        with open(po, 'w') as f:
            f.write('{kaputt')
        v_a = lesen(pa)
        st, a_ = post(STANDORT_PFAD, {'aktion': 'ziele', 'ziele': {'optimierung': 'kosten'}})
        ck(st == 409 and lesen(po) == b'{kaputt' and lesen(pa) == v_a and get(STANDORT_PFAD)[1]['befunde'], 'STANDORT_APP_V1 Overlay unlesbar -> 409, nie still ersetzt; GET nennt den Befund')
        os.remove(po)
        # GERAET_AN_V1 (MOTOR_V37): eine Steuerung an ein vorhandenes, gemessenes Geraet haengen -- nie ein zweiter Eintrag, das Ding bleibt beim Entfernen
        B_AN = json.loads(json.dumps(BASIS))
        B_AN['dinge'][0]['art'] = 'verbraucher'
        B_AN['dinge'].append({'id': 'dose', 'art': 'verbraucher', 'platz': None, 'text': 'Dose', 'rollen': {'w': 'sensor.v_dose_w'}, 'kennwerte': {'name': 'Dosenkocher'}})
        with open(pb, 'w') as f:
            json.dump(B_AN, f)
        dn = lambda: {x_['id']: x_ for x_ in json.load(open(pa))['dinge']}
        L_ = {x_['id']: x_ for x_ in get(STANDORT_PFAD)[1].get('geraete_da') or []}
        ck([name_lesbar(x_) for x_ in ('aquarium_leistung', 'shellyplug_a1b2_power', 'leistung', 'pool')] == ['Aquarium', 'Shellyplug a1b2', 'Leistung', 'Pool'], 'NAME_LESBAR_V1 Kennung -> Name')
        ck(sorted(L_) == ['dose', 'luefter'] and L_['dose'] == {'id': 'dose', 'name': 'Dosenkocher', 'platz': None, 'w': 'sensor.v_dose_w', 'app': False, 'basis': False, 'block': None}
           and L_['luefter']['block'] == B_AN['dinge'][0]['geraet'] and L_['luefter']['app'] is False and L_['luefter']['basis'] is True, 'GERAET_AN_V1 GET standort: geraete_da nennt gemessene Geraete und die eigenen der Basis (Block), nie das Haus (%s)' % sorted(L_))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'dose'})
        st2, a2 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'weg_ist_es', 'an': True})
        st3, a3 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'haus', 'an': True})
        ck((st, st2, st3) == (400, 409, 400) and lesen(po) is None, 'GERAET_AN_V1 ohne an 400, an ein verschwundenes 409, an das Haus 400 -- nichts geschrieben (%s %s %s)' % (st, st2, st3))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': 'dose', 'an': True})
        ov = json.load(open(po)) if lesen(po) else {}
        ck(st == 200 and a_.get('stellweg') == 'ding_dose' and [(x_['id'], x_.get('an')) for x_ in ov.get('dinge_dazu') or []] == [('dose', True)] and len(dn()) == 3
           and dn()['dose']['rollen'] == {'w': 'sensor.v_dose_w'} and dn()['dose']['geraet']['name'] == G_S['name'] and 'geraet' not in {x_['id']: x_ for x_ in json.load(open(pb))['dinge']}['dose'],
           'GERAET_AN_V1 an das vorhandene Ding: kein zweites, Messung bleibt, die Basis unveraendert (%s %s)' % (st, a_))
        ck({x_['id']: (x_['app'], x_['block']) for x_ in get(STANDORT_PFAD)[1]['geraete_da']}['dose'] == (True, None), 'GERAET_AN_V1 geraete_da: schon gesteuert (app)')
        v_o = lesen(po)
        for wie_, vh_ in (('es war noch ohne Steuerung', None), ('es war ein anderer Block', block_md5(dict(G_S, rang=99)))):
            st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, rang=8), 'id': 'dose', 'an': True, 'vorher': vh_})
            ck(st == 409 and 'inzwischen' in str(a_.get('grund')) and lesen(po) == v_o, 'NACHEINANDER_V1 der zweite Assistent (%s) ersetzt nichts still -> 409 (%s)' % (wie_, st))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, rang=6), 'id': 'dose', 'an': True, 'vorher': block_md5(json.loads(json.dumps(G_S)))})
        st2, a2 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(B_AN['dinge'][0]['geraet']), 'id': 'luefter', 'an': True, 'vorher': None})
        ck(st == 200 and st2 == 409, 'NACHEINANDER_V1 derselbe Stand wie beim Oeffnen -> uebernommen; ein Geraet, das die Basis schon steuert, ist nie "neu" (%s %s)' % (st, st2))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, rang=7), 'id': 'dose'})
        ck(st == 200 and [(x_['id'], x_.get('an'), x_['geraet'].get('rang')) for x_ in json.load(open(po))['dinge_dazu']] == [('dose', True, 7)], 'GERAET_AN_V1 Werte aendern ohne an: haengt weiter am Ding (%s)' % st)
        for w_ in ('ding_dose', 'ding_luefter'):
            schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {w_: {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
            v_o = lesen(po); st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S, 'id': w_[5:], 'an': True})
            ck(st == 409 and 'scharf' in str(a_.get('grund')) and lesen(po) == v_o, 'GERAET_AN_V1 %s ist scharf -> 409, nichts geschrieben' % w_)
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {}})
        open(os.path.join(et, '20261222_101010_ding_luefter_bericht.json'), 'w').write('{}')
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_L, rang=3), 'id': 'luefter', 'an': True})
        bl_ = [f_ for f_ in os.listdir(et) if 'ding_luefter' in f_]   # TEST_BLEIBT_V1: nur der Rang -> der Test bleibt, auch an einem Geraet der Basis
        st2, a2 = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_L, rang=3, leistung={'art': 'fest', 'w': [40]}), 'id': 'luefter'})
        ck(st == 200 and '20261222_101010_ding_luefter_bericht.json' in bl_ and st2 == 200 and dn()['luefter']['geraet']['rang'] == 3 and not [f_ for f_ in os.listdir(et) if 'ding_luefter' in f_], 'GERAET_AN_V1 ein Geraet der Basis mit eigenem Schaltweg: Werte ersetzt, der alte Schalt-Test zaehlt nur, solange er gleich schaltet (%s %s %s %s)' % (st, len(bl_), st2, a2.get('befund')))
        st, a_ = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'luefter'})
        st2, a2 = post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'dose'})
        ck(st == st2 == 200 and dn()['luefter']['geraet'] == B_AN['dinge'][0]['geraet'] and dn()['dose'] == B_AN['dinge'][-1] and json.load(open(po))['dinge_dazu'] == [], 'GERAET_AN_V1 Entfernen: das gemessene Geraet bleibt, die Basis gilt wieder (%s %s)' % (st, st2))
        with open(pb, 'w') as f:
            json.dump(BASIS, f)
        os.remove(po)
        big = {'aktion': 'geraet_uebernehmen', 'geraet': dict(G_S, name='Gross', hinweis='x' * 6000)}
        st, a_ = post(STANDORT_PFAD, big)
        st2, _a2 = post('/api/v1/scharf', {'stellweg': 'ding_luefter', 'scharf': False, 'von': 'x' * 6000})
        ck(st == 200 and st2 == 413, 'STANDORT_APP_V1 Body bis 32 KiB nur am Standort-Pfad (6 kB: standort 200, scharf 413)')
        ck(post(STANDORT_PFAD, {'aktion': 'geraet_entfernen', 'id': 'gross'})[0] == 200, 'STANDORT_APP_V1 entfernen (nicht scharf, ohne Eintrag in scharf.json) -> 200')
        lg = open(os.path.join(ort, 'lauf', 'ereignisse.log')).read()
        ck('SCHUTZ: standort geraet_uebernehmen spuel_maschine (von Admin)' in lg and 'SCHUTZ: standort geraet_entfernen spuel_maschine' in lg and S not in lg,
           'STANDORT_APP_V1 SCHUTZ-Zeilen im Log, nie der Schluessel')
        # (3) Anmeldung: nur start_planen
        post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S})
        sw_s = 'ding_spuel_maschine'
        pan = os.path.join(ort, ANMELDUNG_DATEI)
        if os.path.exists(pan):
            os.remove(pan)
        st, a_ = post(ANMELDUNG_PFAD, {'stellweg': 'ding_luefter', 'an': True})
        ck(st == 409 and lesen(pan) is None, 'ANMELDUNG_V1 Geraet ohne modus start_planen -> 409, nichts geschrieben (%s)' % st)
        for wie, b in (('an fehlt', {'stellweg': sw_s}), ('unbekannt', {'stellweg': 'ding_nix', 'an': True}),
                       ('fertig_bis ohne Zone', {'stellweg': sw_s, 'an': True, 'fertig_bis': '2026-12-15T18:00:00'}),
                       ('fertig_bis vorbei', {'stellweg': sw_s, 'an': True, 'fertig_bis': jetzt_iso(j[0] - 60)}),
                       ('fertig_bis zu weit', {'stellweg': sw_s, 'an': True, 'fertig_bis': jetzt_iso(j[0] + 49 * 3600)})):
            ck(post(ANMELDUNG_PFAD, b)[0] == 400 and lesen(pan) is None, 'ANMELDUNG_V1 %s -> 400' % wie)
        ck(post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True}, kopf=False)[0] == 401 and lesen(pan) is None, 'ANMELDUNG_V1 ohne Schluessel -> 401')
        st, a_ = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, 'fertig_bis': jetzt_iso(j[0] + 3600), 'von': 'Nutzer'})
        e_ = anmeldung_lesen(ort).get(sw_s)
        ck(st == 200 and json.load(open(pan)).get('fassung') == ANMELDUNG_FASSUNG and e_ == {'seit': jetzt_iso(j[0]), 'fertig_bis': jetzt_iso(j[0] + 3600), 'von': 'Nutzer'}
           and m.zustand()['geraete'][sw_s]['anmeldung'] == e_, 'ANMELDUNG_V1 an -> Eintrag {seit, fertig_bis, von}, im Zustand (%s)' % e_)
        kd_s = os.path.join(kh, 'treiber', sw_s)
        os.makedirs(kd_s)

        def kanal(ph, start=None, stand=None):
            json.dump({'status': 'OK', 'stand': stand or jetzt_iso(j[0]), 'stufe': 1, 'einmal': {'phase': ph, 'start': start, 'fertig_bis': None}},
                      open(os.path.join(kd_s, 'kanal.json'), 'w'))
        kanal('fertig', start=jetzt_iso(j[0] - 3600))
        ck(m.anmeldung_aufraeumen() == [] and sw_s in anmeldung_lesen(ort), 'ANMELDUNG_V1 fertig eines frueheren Laufs (start vor seit) loescht nicht')
        kanal('fertig', stand=jetzt_iso(j[0] + 60))
        ck(m.anmeldung_aufraeumen() == [] and sw_s in anmeldung_lesen(ort), 'ANMELDUNG_V1 fertig ohne start, Kanal < 120 s nach seit: bleibt')
        kanal('laeuft', start=jetzt_iso(j[0] + 10))
        ck(m.anmeldung_aufraeumen() == [] and sw_s in anmeldung_lesen(ort), 'ANMELDUNG_V1 laeuft: bleibt')
        kanal('fertig', start=jetzt_iso(j[0] + 10))
        ck(m.anmeldung_aufraeumen() == [sw_s] and anmeldung_lesen(ort) == {} and 'SCHUTZ: anmeldung %s fertig' % sw_s in open(os.path.join(ort, 'lauf', 'ereignisse.log')).read(),
           'ANMELDUNG_V1 Kanal einmal.phase fertig (dieser Lauf) -> Eintrag geloescht')
        pf_a = os.path.join(ort, PLAN_AUFTRAG_DATEI)   # PLAN_ANMELDUNG_V1 (V18)
        os.remove(pf_a) if os.path.exists(pf_a) else None
        st, a_ = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})
        ck(st == 200 and anmeldung_lesen(ort)[sw_s]['fertig_bis'] is None, 'ANMELDUNG_V1 ohne fertig_bis -> null (der Treiber nimmt ziel.fertig_bis)')
        pa_a = json.load(open(pf_a)) if os.path.isfile(pf_a) else {}
        ck(pa_a.get('fassung') == PLAN_AUFTRAG_FASSUNG and pa_a.get('grund') == 'anmeldung %s an' % sw_s, 'PLAN_ANMELDUNG_V1 Anmelden -> Plan-Auftrag (%s)' % pa_a)
        os.remove(pf_a) if os.path.exists(pf_a) else None
        st, a_ = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        pa_b = json.load(open(pf_a)) if os.path.isfile(pf_a) else {}
        os.remove(pf_a) if os.path.exists(pf_a) else None
        st2, a2 = post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        ck(st == 200 and anmeldung_lesen(ort) == {} and st2 == 200 and a2.get('hinweis'), 'ANMELDUNG_V1 ab -> weg; ab ohne Eintrag -> 200 mit Hinweis')
        ck(pa_b.get('grund') == 'anmeldung %s ab' % sw_s and not os.path.exists(pf_a), 'PLAN_ANMELDUNG_V1 Abmelden -> Auftrag; ab ohne Eintrag -> kein Auftrag (%s)' % pa_b)
        st, a_ = post(ANMELDUNG_PFAD, {'stellweg': 'ding_unbekannt', 'an': True})
        ck(st == 400 and not os.path.exists(pf_a), 'PLAN_ANMELDUNG_V1 abgelehnte Anmeldung -> kein Auftrag')
        # ERKANNT_V1 (V27, HAUSHALT_START_V1): Kanal einmal.phase erkannt -> der Motor meldet an (nur frisch, nur ohne Eintrag)
        def kanal_e(erk, stand=None, ph='erkannt'):
            json.dump({'status': 'OK', 'stand': stand or jetzt_iso(j[0]), 'stufe': 0,
                       'einmal': {'phase': ph, 'start': None, 'fertig_bis': None, 'erkannt': erk}}, open(os.path.join(kd_s, 'kanal.json'), 'w'))
        kanal_e(jetzt_iso(j[0] - 30), stand=jetzt_iso(j[0] - ERKANNT_KANAL_S - 5))
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ERKANNT_V1 Kanal zu alt -> keine Anmeldung')
        kanal_e(jetzt_iso(j[0] - ERKANNT_MAX_S - 5))
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ERKANNT_V1 erkannt zu alt -> keine Anmeldung')
        kanal_e(jetzt_iso(j[0] - 30), ph='wartet')
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ERKANNT_V1 phase wartet -> keine Anmeldung')
        kanal_e(jetzt_iso(j[0] - 30))
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ZP_ERKANNT_V1 erkannt aelter als die letzte Abmeldung -> keine Anmeldung')
        m.erkannt_sperre.pop(sw_s, None)
        w_e = m.anmeldung_erkannt()
        e_e = anmeldung_lesen(ort).get(sw_s) or {}
        pa_e = json.load(open(pf_a)) if os.path.isfile(pf_a) else {}
        ck(w_e == [sw_s] and e_e == {'seit': jetzt_iso(j[0]), 'fertig_bis': None, 'von': 'erkannt', 'regeln': ''} and 'erkannt' in str(pa_e.get('grund'))
           and 'SCHUTZ: anmeldung %s an (von erkannt' % sw_s in open(os.path.join(ort, 'lauf', 'ereignisse.log')).read(),
           'ERKANNT_V1 frisch erkannt -> Anmeldung {seit, fertig_bis null, von erkannt}, Plan-Auftrag, Log (%s)' % e_e)
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort).get(sw_s) == e_e, 'ERKANNT_V1 Eintrag liegt -> nicht noch einmal')
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ZP_ERKANNT_V1 nach Abmeldung: dasselbe erkannt (Kanal noch nicht neu) meldet nie wieder an')
        sp0_, m.erkannt_sperre = m.erkannt_sperre, erkannt_sperre_lesen(ort)   # wie beim Start der App
        ck(m.erkannt_sperre.get(sw_s) == j[0] and m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'ERKANNT_BLEIBT_V1 abgemeldet, App startet neu: dasselbe erkannt meldet nicht wieder an (%s)' % m.erkannt_sperre)
        m.erkannt_sperre = sp0_
        pe_ = os.path.join(ort, ERKANNT_SPERRE_DATEI)
        kap_ = []
        for x_ in ('{', '[]', '{"stellwege": 3}', '{"stellwege": {"a": "x", "b": true, "c": 5, "d": 99999999999}}'):
            open(pe_, 'w').write(x_)
            kap_.append(erkannt_sperre_lesen(ort))
        os.remove(pe_)
        ck(kap_ == [{}, {}, {}, {'c': 5.0}] and erkannt_sperre_lesen(ort) == {}, 'ERKANNT_BLEIBT_V1 fehlende oder kaputte Datei: leer (%s)' % kap_)
        j[0] += 100
        kanal_e(jetzt_iso(j[0] - 10))
        ck(m.anmeldung_erkannt() == [sw_s], 'ZP_ERKANNT_V1 ein neueres erkannt meldet wieder an')
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        j[0] -= 100
        os.remove(pf_a) if os.path.exists(pf_a) else None
        # GLEICH_V1: nachsehen -> Auftrag fuer den Treiber, die Uebernahme noch in derselben Minute
        pn_, k0_, ho_alt = os.path.join(ort, NACHSEHEN_DATEI), open(os.path.join(kd_s, 'kanal.json')).read(), Motor.horcht
        os.remove(pn_) if os.path.exists(pn_) else None
        ck(post(NACHSEHEN_PFAD, {'stellweg': sw_s})[0] == 400 and post(NACHSEHEN_PFAD, {})[0] == 400 and not os.path.exists(pn_) and 'horcht' not in m.zustand()['geraete'][sw_s],
           'GLEICH_V1 ohne Fernstart (Stecker), ohne stellweg -> 400, kein Auftrag, kein Feld horcht')
        class A_fs(object):   # noqa: N801
            G = {'ziel': {'modus': 'fernstart'}, 'schalten': {'status': {'entity': 'sensor.s', 'nur_wenn': [{'entity': 'binary_sensor.t', 'zustand': 'off'}]}, 'programm': {'entity': 'sensor.p'}}}

            def geraet(self, _i):
                return self.G
        ho1_, A_fs.G = m.horcht(A_fs(), 'x'), dict(A_fs.G, ziel={'modus': 'start_planen'})
        ck(ho1_ == ['binary_sensor.t', 'sensor.p', 'sensor.s'] and m.horcht(A_fs(), 'x') == [] and m.horcht(None, 'x') == [] and ho_alt(m, type('B', (), {'geraet': lambda s_, i_: None})(), 'x') == [],
           'GLEICH_V1 horcht: Status, Programm, Tuer; am Stecker und ohne Geraet leer')
        Motor.horcht = lambda s_, A_, gid: ['sensor.s'] if gid == 'spuel_maschine' else []
        try:
            ck(post(NACHSEHEN_PFAD, {'stellweg': sw_s}, kopf=False)[0] == 401 and not os.path.exists(pn_), 'GLEICH_V1 ohne Schluessel -> 401')
            r1_, d1_ = post(NACHSEHEN_PFAD, {'stellweg': sw_s}), json.load(open(pn_))
            os.remove(pn_)
            r2_ = post(NACHSEHEN_PFAD, {'stellweg': sw_s})
            ck(r1_[0] == 200 and d1_ == {'fassung': NACHSEHEN_FASSUNG, 'um': jetzt_iso(j[0]), 'stellwege': [sw_s]} and r2_[1].get('hinweis') and not os.path.exists(pn_) and anmeldung_lesen(ort) == {}
               and m.zustand()['geraete'][sw_s].get('horcht') == ['sensor.s'], 'GLEICH_V1 Auftrag abgelegt, ein zweiter binnen %d s nicht, keine Anmeldung (%s)' % (NACHSEHEN_ABSTAND_S, d1_))
            m.erkannt_sperre.pop(sw_s, None)
            kanal_e(jetzt_iso(j[0] - 1))
            wach_ = m.wach_bis
            m.wach_bis = j[0] - 1
            m._warten(0.05)
            nein_ = anmeldung_lesen(ort)
            m.wach_bis = wach_
            m._warten(0.05)
            ck(wach_ == j[0] + NACHSEHEN_WACH_S and nein_ == {} and (anmeldung_lesen(ort).get(sw_s) or {}).get('von') == 'erkannt' and os.path.exists(pn_) and json.load(open(pn_))['stellwege'] == [sw_s],
               'GLEICH_V1 die Pause meldet nur kurz nach einem Auftrag an und schickt den Treiber gleich noch einmal los')
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
            j[0] += 200
            kanal_e(jetzt_iso(j[0] - 1))
            sp_alt = m._schutz_sperre
            m._schutz_sperre = lambda: (m.erkannt_sperre.__setitem__(sw_s, j[0]), sp_alt())[1]   # abgemeldet, waehrend er auf die Sperre wartete
            ck(m.anmeldung_erkannt() == [] and anmeldung_lesen(ort) == {}, 'GLEICH_V1 ein Abmelden im letzten Augenblick gewinnt')
            m._schutz_sperre = sp_alt
            m.nachsehen_l = {sw_s: j[0] - 1, 'weg': j[0] - 1}
            m._nachsehen(['fremd'])
            zwei_ = json.load(open(pn_))['stellwege']
            os.remove(pn_)
            m.nachsehen_l = {sw_s: j[0] - NACHSEHEN_MIT_S - 1}
            m._nachsehen(['fremd'])
            ck(zwei_ == [sw_s] and not os.path.exists(pn_), 'GLEICH_V1 zwei Geraete kurz nacheinander: der zweite Auftrag nimmt das erste mit, nach %d s nicht mehr' % NACHSEHEN_MIT_S)
            j[0] -= 200
        finally:
            m.__dict__.pop('_schutz_sperre', None)
            Motor.horcht = ho_alt
            open(os.path.join(kd_s, 'kanal.json'), 'w').write(k0_)
            os.remove(pn_) if os.path.exists(pn_) else None
            m.erkannt_sperre[sw_s] = j[0]
        # FRIST_WEITER_V1: die Frist der Tageszeit ist nicht mehr zu schaffen -> die naechste, in der Anmeldung festgehalten
        t17_ = dt.datetime.fromtimestamp(j[0]).replace(hour=17, minute=0, second=0, microsecond=0).timestamp()
        zR_ = {'modus': 'start_planen', 'fertig_regeln': [{'ab': '06:00', 'bis': '12:00'}, {'ab': '12:00', 'bis': '18:00'}, {'ab': '18:00', 'bis': '06:00'}]}
        fw_ = lambda z_, t_=t17_: [(x_ or '')[11:16] for x_ in map(m._frist_weiter({'name': 'Sp\u00fcler', 'ziel': dict(zR_, **z_)}, t_).get, ('frist', 'frist_statt'))]   # noqa: E731
        ck([fw_({'dauer_min': 120}), fw_({'dauer_min': {'entity': 'x', 'vorgabe': 120}}), fw_({}), fw_({'dauer_min': 45}), fw_({'dauer_min': 'kaputt'})] == [['06:00', '18:00']] * 3 + [['', '']] * 2,
           'FRIST_WEITER_V1 17:00 mit 2 h -> bis 06:00 statt 18:00; mit 45 min bleibt 18:00; kaputte Dauer: wie zuvor')
        vd_ = os.path.join(m.steller_home, 'verteiler')
        os.makedirs(vd_, exist_ok=True)
        pl_ = os.path.join(vd_, 'plan_%s.json' % dt.datetime.fromtimestamp(j[0]).strftime('%Y%m%d_%H%M'))
        def plan_(**k_):
            json.dump({'attr': {'geraete': {'Sp\u00fcler': dict({'programm': 'gelernt', 'dauer_min': 45.0, 'energie_kwh': 0.8}, **k_)}}}, open(pl_, 'w'))
            os.utime(pl_, (j[0], j[0]))
        erg_ = []
        for k_ in ({}, {'gebucht': True}, {'fehler': 'x'}, {'dauer_min': 200}, {'dauer_min': True}, {'energie_kwh': None}):
            plan_(**k_)
            erg_.append(fw_({'dauer_min': 120})[0])
        plan_()
        os.utime(pl_, (j[0] - 7 * 3600,) * 2)
        erg_.append(fw_({'dauer_min': 120})[0])
        os.remove(pl_)
        ck(erg_ == [''] + ['06:00'] * 6, 'FRIST_WEITER_V1 die gemessene Laufdauer geht vor die geschaetzte; gebucht, Fehler, alter Plan: die geschaetzte (%s)' % erg_)
        alt_fw_ = m._frist_weiter
        m._frist_weiter = lambda G_, t_: {'frist': jetzt_iso(t_ + 46800), 'frist_statt': jetzt_iso(t_ + 3600)}
        soll_ = m._frist_weiter(None, j[0])
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})
        a1_ = anmeldung_lesen(ort)[sw_s]
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        fest_ = jetzt_iso(j[0] + 1800)
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, 'fertig_bis': fest_})
        a2_ = anmeldung_lesen(ort)[sw_s]
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        j[0] += 200
        kanal_e(jetzt_iso(j[0] - 10))
        m.anmeldung_erkannt()
        a3_ = anmeldung_lesen(ort).get(sw_s) or {}
        post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        j[0] -= 200
        m._frist_weiter = alt_fw_
        os.remove(pf_a) if os.path.exists(pf_a) else None
        ck({k_: a1_.get(k_) for k_ in soll_} == soll_ and a3_.get('von') == 'erkannt' and a3_.get('frist_statt') and a3_['frist'] == jetzt_iso(j[0] + 47000) and a1_['fertig_bis'] is None and a3_['fertig_bis'] is None
           and a2_ == {'seit': a2_['seit'], 'fertig_bis': fest_, 'von': a2_['von']}, 'FRIST_WEITER_V1 erkannt und von Hand ohne Zeit: weiter; eine gesetzte Zeit bleibt unveraendert (%s %s %s)' % (a1_, a2_, a3_))
        # REGEL_NEU_V1, DAUER_GELERNT_V1, FRIST_SATZ_V1: an der ganzen Anmeldung, Regeln relativ zur Uhr des Tests
        hm_ = lambda h_: dt.datetime.fromtimestamp(j[0] + h_ * 3600).strftime('%H:%M')   # noqa: E731
        rg_ = lambda *b_: [{'ab': hm_(-1), 'bis': hm_(b_[0])}, {'ab': hm_(b_[0]), 'bis': hm_(b_[1])}]   # noqa: E731
        alt_d_, zt_ = m._dauer_gelernt, {'modus': 'start_planen', 'dauer_min': 120, 'fertig_regeln': rg_(1, 13)}
        ba_ = m._basis_holen()
        alt_g_ = ba_[0].geraet
        ba_[0].geraet = lambda i_, *a_, **k_: dict(alt_g_(i_, *a_, **k_), ziel=dict(zt_))
        m._dauer_gelernt = lambda G_: 150.0
        std_ = lambda x_: None if x_ is None else round((_iso_zeit(x_) - j[0]) / 3600.0)   # noqa: E731
        lies_ = lambda: (lambda e_: (std_(e_.get('frist')), std_(e_.get('frist_statt')), e_.get('regeln')))(anmeldung_lesen(ort)[sw_s])   # noqa: E731
        try:
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})
            e0_, r_ = anmeldung_lesen(ort)[sw_s], [lies_()]
            kanal_e(None, ph='wartet')
            g0_ = [m.anmeldung_regeln()]   # nichts geaendert
            zt_['fertig_regeln'] = rg_(1, 11)
            kanal_e(None, ph='laeuft')
            g0_.append(m.anmeldung_regeln())   # im Lauf bleibt die Frist
            kanal_e(None, ph='wartet')
            os.remove(pf_a) if os.path.exists(pf_a) else None
            g0_ += [m.anmeldung_regeln(), m.anmeldung_regeln()]
            pa_ = os.path.exists(pf_a)
            r_.append(lies_())
            zt_['fertig_regeln'] = rg_(5, 11)   # jetzt wieder zu schaffen; das Uebernehmen rechnet selbst, noch vor dem Plan
            g1_ = post(STANDORT_PFAD, {'aktion': 'geraet_uebernehmen', 'geraet': G_S})
            r_.append(lies_())
            zt_.pop('fertig_regeln')
            m.anmeldung_regeln()
            r_.append(lies_())
            e9_ = anmeldung_lesen(ort)[sw_s]
            zt_['fertig_regeln'] = rg_(1, 13)   # eine Anmeldung aus Paket 45/46 ohne regeln: nur gemerkt, nicht neu gerechnet
            schutz_atomar(os.path.join(ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {sw_s: {f_: v_ for f_, v_ in e9_.items() if f_ != 'regeln'}}})
            alt2_ = [m.anmeldung_regeln(), 'da' if lies_()[2] and lies_()[0] is None else lies_(), m.anmeldung_regeln()]
            schutz_atomar(os.path.join(ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {sw_s: dict(e9_, seit=jetzt_iso(j[0] - 5 * 3600), regeln='x')}})
            zt_['fertig_regeln'] = [{'ab': hm_(-6), 'bis': hm_(-1)}, {'ab': hm_(-1), 'bis': hm_(11)}]   # das Ende ab der Anmeldung ist vorbei -> die laufende Frist wird festgehalten
            m.anmeldung_regeln()
            vorbei_ = lies_()[:2]
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
            zt_['fertig_regeln'] = rg_(1, 13)
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, 'fertig_bis': jetzt_iso(j[0] + 7200)})
            g0_.append(m.anmeldung_regeln())   # feste Zeit: nie angefasst
            ef_ = anmeldung_lesen(ort)[sw_s]
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        finally:
            ba_[0].geraet, m._dauer_gelernt = alt_g_, alt_d_
            os.remove(pf_a) if os.path.exists(pf_a) else None
        ck([x_[:2] for x_ in r_] == [(13, 1), (11, 1), (None, None), (None, None)] and r_[3][2] == '' and g0_ == [[], [], [sw_s], [], []] and pa_ and alt2_ == [[], 'da', []] and vorbei_ == (11, None) and g1_[0] == 200,
           'REGEL_NEU_V1 geaenderte Fristregeln gelten fuer das wartende Geraet, einmal, mit neuem Plan; im Lauf und mit fester Zeit nie (%s %s %s %s %s)' % (r_, g0_, alt2_, vorbei_, g1_[0]))
        ck(e0_['dauer_min'] == 150.0 and e9_ == {'seit': e0_['seit'], 'fertig_bis': None, 'von': e0_['von'], 'dauer_min': 150.0, 'regeln': ''} and sorted(ef_) == ['fertig_bis', 'seit', 'von'],
           'DAUER_GELERNT_V1 die Anmeldung traegt die gemessene Laufdauer, mit fester Zeit unveraendert (%s %s)' % (e0_, ef_))
        # FRIST_LUECKE_V1: der Kanal wartet noch, sein spaetester Start ist vorbei (App war aus) -> die naechste Frist, einmal
        zt_ = {'modus': 'start_planen', 'dauer_min': 120, 'fertig_regeln': rg_(5, 17)}
        ba_[0].geraet = lambda i_, *a_, **k_: dict(alt_g_(i_, *a_, **k_), ziel=dict(zt_))
        m._dauer_plan, lu_, j0_ = (lambda G_: None), [], j[0]
        def luecke_(h_, sp_=3.0, fb_=5.0, ph_='wartet', fest_=None, seit_=None, fr_=True):
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, **({'fertig_bis': jetzt_iso(j[0] + fest_ * 3600)} if fest_ else {})})
            os.remove(pf_a) if os.path.exists(pf_a) else None
            e_ = anmeldung_lesen(ort)[sw_s]
            em_ = {'phase': ph_, 'start': None, 'fertig_bis': jetzt_iso(j[0] + fb_ * 3600), 'seit': seit_ or e_['seit']}
            json.dump({'status': 'OK', 'stand': jetzt_iso(j[0]), 'einmal': dict(em_, spaetester=jetzt_iso(j[0] + sp_ * 3600)) if fr_ else em_}, open(os.path.join(kd_s, 'kanal.json'), 'w'))
            j[0] += h_ * 3600
            r_ = [m.anmeldung_regeln()]
            n_, plan_da = anmeldung_lesen(ort)[sw_s], os.path.exists(pf_a)
            j[0] += 60
            r_.append(m.anmeldung_regeln())   # der Kanal ist noch der alte: kein zweites Mal
            gleich_ = anmeldung_lesen(ort)[sw_s] == n_
            j[0] = j0_
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
            return r_ == [[sw_s], []] and gleich_ and plan_da and n_['seit'] == e_['seit'] and (std_(n_.get('frist')), std_(n_.get('frist_statt'))) == (17, 5) and _iso_zeit(n_['frist_ab']) == j0_ + h_ * 3600, r_ == [[], []] and n_ == e_
        try:
            lu_ = [luecke_(3.5), luecke_(4.9), luecke_(2.9), luecke_(3.2), luecke_(5.5), luecke_(3.5, ph_='laeuft'), luecke_(3.5, fest_=5.0), luecke_(3.5, seit_=jetzt_iso(j[0] - 90000)), luecke_(3.5, fr_=False)]
            zt_['fertig_regeln'] = [{'ab': hm_(-1), 'bis': hm_(5)}]
            lu_.append(luecke_(3.5))   # nur eine Uhrzeit: wie zuvor
        finally:
            j[0], ba_[0].geraet = j0_, alt_g_
            del m._dauer_plan
            os.remove(pf_a) if os.path.exists(pf_a) else None
            os.remove(os.path.join(kd_s, 'kanal.json'))
        ck([x_[0] for x_ in lu_] == [True] * 2 + [False] * 8 and all(x_[1] for x_ in lu_[2:]),
           'FRIST_LUECKE_V1 App ueber den spaetesten Start weg -> die naechste Frist, einmal, mit neuem Plan; nicht vorher, nicht bis 15 min danach, nicht nach der Frist, im Lauf, mit fester Zeit, fremder Anmeldung oder nur einer Uhrzeit (%s)' % lu_)
        # LAUF_DAUER_V1: die Laufzeit des gewaehlten Programms, vom Anmelden bis zum Umwaehlen
        zp_ = {'modus': 'fernstart', 'dauer_min': 120, 'fertig_regeln': rg_(3, 13)}
        ba_[0].geraet = lambda i_, *a_, **k_: (lambda g_: dict(g_, ziel=dict(zp_), schalten=dict(g_['schalten'], programm={'entity': 'sensor.p'})))(alt_g_(i_, *a_, **k_))
        m._dauer_plan, ld_ = (lambda G_: 81.0), []

        def kanal_p(d_, ph='wartet', pr_='p'):
            json.dump({'status': 'OK', 'stand': jetzt_iso(j[0]), 'einmal': {'phase': ph, 'start': None, 'fertig_bis': None}, 'teile': {'fernstart': {'programm': pr_, 'dauer_min': d_}}}, open(os.path.join(kd_s, 'kanal.json'), 'w'))
        nimm_ = lambda: ld_.append((anmeldung_lesen(ort)[sw_s].get('dauer_min'), std_(anmeldung_lesen(ort)[sw_s].get('frist'))))   # noqa: E731
        try:
            kanal_p(133.0)
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True}); nimm_()
            os.remove(pf_a) if os.path.exists(pf_a) else None
            lr_ = [m.anmeldung_regeln()]
            kanal_p(240.0); lr_.append(m.anmeldung_regeln()); nimm_(); lp_ = os.path.exists(pf_a)
            kanal_p(None, pr_='neu'); lr_.append(m.anmeldung_regeln()); nimm_()
            fl_ = []
            for x_ in (150.0, None, 150.0, None):   # der gelernte Lauf kommt und geht mit dem Alter des Plans
                m._dauer_plan = lambda G_, x_=x_: x_
                fl_.append((len(m.anmeldung_regeln()), anmeldung_lesen(ort)[sw_s]['dauer_min']))
            m._dauer_plan = lambda G_: 81.0
            kanal_p(300.0, ph='laeuft'); lr_.append(m.anmeldung_regeln()); nimm_()
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
            kanal_p(133.0)
            lf_ = jetzt_iso(j[0] + 36000)
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True, 'fertig_bis': lf_}); nimm_()
            kanal_p(200.0); lr_.append(m.anmeldung_regeln()); nimm_()
            lf_ = anmeldung_lesen(ort)[sw_s]['fertig_bis'] == lf_ and 'frist' not in anmeldung_lesen(ort)[sw_s]
            post(ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': False})
        finally:
            ba_[0].geraet = alt_g_
            del m._dauer_plan
            os.remove(pf_a) if os.path.exists(pf_a) else None
            os.remove(os.path.join(kd_s, 'kanal.json'))
        ck(ld_ == [(133.0, None), (240.0, 13), (120.0, None), (150.0, None), (133.0, None), (200.0, None)] and lr_ == [[], [sw_s], [sw_s], [], [sw_s]] and lp_ and lf_ and fl_ == [(1, 150.0), (0, 150.0), (0, 150.0), (0, 150.0)],
           'LAUF_DAUER_V1 die Anmeldung folgt der Laufzeit des gewaehlten Programms, die Frist rueckt mit; nie gelaufen: die laengere aus Schaetzung (120) und gelerntem Lauf (81); im Lauf nichts, feste Zeit bleibt; ohne Messung schwankt sie nicht (%s %s %s)' % (ld_, lr_, fl_))
        fa_, fk_ = {'frist': '2026-12-24T06:00:00+01:00', 'frist_statt': '2026-12-23T18:00:00+01:00'}, {'einmal': {'phase': 'wartet', 'fertig_bis': '2026-12-24T06:00:00+01:00'}}
        ck([frist_satz(a_, k_) for a_, k_ in ((fa_, fk_), (fa_, {'einmal': dict(fk_['einmal'], phase='laeuft')}), (fa_, {'einmal': dict(fk_['einmal'], fertig_bis='2026-12-24T08:00:00+01:00')}), ({}, fk_), (fa_, None))]
           == ['; bis %s Uhr war nicht mehr zu schaffen, darum bis %s Uhr' % tuple(dt.datetime.fromtimestamp(_iso_zeit(fa_[x_])).strftime('%H:%M') for x_ in ('frist_statt', 'frist'))] + [''] * 4,
           'FRIST_SATZ_V1 nur solange auf genau diese Frist gewartet wird; nicht im Lauf, nicht mit einer Zeit aus dem Popup')
        ka_, ke_ = open(os.path.join(kd_s, 'kanal.json')).read() if os.path.isfile(os.path.join(kd_s, 'kanal.json')) else None, []
        for em_ in ({'start': '2026-12-24T03:45:00+01:00', 'ende': '2026-12-24T05:45:00+01:00', 'fremd': 1}, None):
            json.dump({'status': 'SCHATTEN: x', 'stand': jetzt_iso(j[0]), 'stufe': 0, 'soll': {}, 'grund': 'Empfehlung: beste Startzeit 03:45, fertig bis 18:00', 'empfehlung': em_}, open(os.path.join(kd_s, 'kanal.json'), 'w'))
            ke_.append(m.zustand()['geraete'][sw_s])
        ck(ke_[0]['empfehlung'] == {'start': '2026-12-24T03:45:00+01:00', 'ende': '2026-12-24T05:45:00+01:00'} and 'empfehlung' not in ke_[1] and ke_[0]['wort'] != 'Fehler'
           and 'beste Startzeit 03:45' in ke_[0]['grund_klartext'], 'EMPFEHLUNG_PLAN_V1 Startzeit im Zustand, der Grund am Geraet (%s)' % ke_[0])
        os.remove(os.path.join(kd_s, 'kanal.json')) if ka_ is None else open(os.path.join(kd_s, 'kanal.json'), 'w').write(ka_)
        # (4) Stellweg-Test in der App
        starts = []

        class _P:
            def __init__(s, rc):
                s.rc, s.pid = rc, 4242

            def poll(s):
                return s.rc[0]

            def terminate(s):
                s.rc[0] = -15
        rc_ = [None]

        def starter(cmd, env, log_):
            starts.append((cmd, env))
            open(log_, 'w').write('STELLWEG-TEST ...\nKEIN TEST: Entity nicht lesbar\nERGEBNIS FEHLER\n')
            return _P(rc_)
        m.test_starter = starter
        m.test_skript = os.path.join(tmp, 'v16_werkzeug.py')
        open(m.test_skript, 'w').write('# Attrappe\n')
        m.steller_home = hs
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})[0] == 409 and not starts, 'STELLWEG_TEST_APP_V1 Steller-Heim = HOME (Rechner) -> 409, kein Start')
        m.steller_home = kh
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})[0] == 409 and not starts, 'STELLWEG_TEST_APP_V1 scharf -> 409, kein Start')
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T'})
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})[0] == 409 and not starts, 'STELLWEG_TEST_APP_V1 Not-Aus -> 409')
        os.remove(os.path.join(ort, NOT_AUS_DATEI))
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_gibtsnicht'})[0] == 400 and post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'}, kopf=False)[0] == 401
           and not starts, 'STELLWEG_TEST_APP_V1 unbekannt 400, ohne Schluessel 401')
        os.rename(kd, kd + '_x')
        os.symlink(kd + '_x', kd)
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})[0] == 409 and not starts, 'STELLWEG_TEST_APP_V1 treiber/<sw> im Kettenheim ein Verweis -> 409')
        os.remove(kd)
        os.rename(kd + '_x', kd)
        st, a_ = post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'von': 'Admin'})
        c_, e_ = starts[-1] if starts else ([], {})
        ck(st == 200 and len(starts) == 1 and c_[3:] == ['--stellweg', 'ding_luefter', '--ausfuehren', '--bericht', os.path.join(hs, 'einrichtung', 'stellweg_test'), '--treiber-heim', kh]
           and e_.get('HOME') == hs and e_.get('ES_MOTOR_URL') == 'http://127.0.0.1:%d' % port and 'HASS_TOKEN' not in e_
           and a_.get('test', {}).get('phase') == 'laeuft' and m.zustand()['geraete']['ding_luefter']['test']['phase'] == 'laeuft',
           'STELLWEG_TEST_APP_V1 Start: Werkzeug mit --stellweg --ausfuehren --bericht ~/einrichtung/stellweg_test --treiber-heim <Kettenheim>, Motor ueber 127.0.0.1, Zustand laeuft (%s)' % c_[3:])
        ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'heizkurve'})[0] == 409 and len(starts) == 1, 'STELLWEG_TEST_APP_V1 ein Test laeuft -> 409')
        rc_[0] = 1
        t_ = m.zustand()['geraete']['ding_luefter']['test']
        ck(t_['phase'] == 'fehl' and t_['grund'] == 'KEIN TEST: Entity nicht lesbar', 'STELLWEG_TEST_APP_V1 Ende rc 1 -> fehl mit Grund aus dem Protokoll (%s)' % t_)
        rc_[0] = None
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
        rc_[0] = 0
        m.runde()
        t_ = m.geraet_test('ding_luefter')
        ck(t_['phase'] == 'bestanden' and t_['grund'] is None and len(starts) == 2, 'STELLWEG_TEST_APP_V1 Ende rc 0 -> bestanden (je Runde geerntet)')
        rc_[0] = None
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})
        j[0] += TEST_ZEIT_S + 5
        m.tests_ernten()
        m.tests_ernten()
        ck(m.geraet_test('ding_luefter')['phase'] == 'fehl', 'STELLWEG_TEST_APP_V1 ueberfaellig -> beendet (SIGTERM), danach fehl')
        # ECHT_TEST_V1: Frage davor, echter Lauf, Hausregel, laengere Frist, Zurueckstellen nach einem Neustart
        vo_ = []

        def vorschau_(cmd, env, aus=[None]):
            vo_.append((cmd, env))
            return 'x\nVORSCHAU ' + json.dumps({'geht': False, 'was': None, 'dauer_min': True, 'grund': 'zu kalt', 'ab': '2026-12-24T11:00:00+01:00', 'trotz': 'einmal Netzstrom', 'mehr': 1}) + '\n'
        m.vorschau_starter, n0_ = vorschau_, len(starts)
        st, a_ = post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'vorschau': True, 'echt': True})
        ck(st == 200 and a_.get('vorschau') == {'geht': False, 'was': None, 'dauer_min': None, 'grund': 'zu kalt', 'ab': '2026-12-24T11:00:00+01:00', 'trotz': 'einmal Netzstrom'} and len(starts) == n0_
           and vo_[0][0][3:] == ['--stellweg', 'ding_luefter', '--bericht', os.path.join(hs, 'einrichtung', 'stellweg_test'), '--treiber-heim', kh, '--vorschau'] and 'HASS_TOKEN' not in vo_[0][1]
           and m.geraet_test('ding_luefter')['phase'] == 'fehl', 'ECHT_TEST_V1 Frage davor: liest nur, startet nichts (%s %s)' % (st, a_))
        m.vorschau_starter = lambda c_, e_: 'kaputt'
        st, a_ = post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'vorschau': True})
        ck(st == 503 and len(starts) == n0_, 'ECHT_TEST_V1 Frage davor ohne Antwort -> 503 (%s)' % a_)
        rc_[0] = None
        zz_ = []
        for b_ in ({'echt': True}, {'echt': True, 'trotz': True}, {'trotz': True}, {'echt': 'ja'}):
            post(STELLWEG_TEST_PFAD, dict({'stellweg': 'ding_luefter'}, **b_))
            zz_.append([x_ for x_ in starts[-1][0] if x_ in ('--echt', '--trotz')])
            j[0] += TEST_ZEIT_S + 5
            m.tests_ernten()
            zz_[-1].append(rc_[0] is None)
            rc_[0] = 0
            m.tests_ernten()
            rc_[0] = None
        ck(zz_ == [['--echt', True], ['--echt', '--trotz', True], [False], [False]], 'ECHT_TEST_V1 --echt und --trotz nur ausdruecklich; nur der echte Lauf darf laenger dauern (%s)' % zz_)
        post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'echt': True})
        od_ = os.path.join(hs, 'einrichtung', 'stellweg_test')
        os.makedirs(od_, exist_ok=True)
        zu_ = []
        sp_ = os.path.join(od_, '20261212_120000_ding_luefter_sicherung.json')
        for fall_ in ('echt', 'erledigt', 'scharf', 'still', 'Sicherung alt', 'fremde Nummer', 'evcc'):   # RUECKSTELL_V1
            tl = json.load(open(os.path.join(ort, 'lauf', TEST_LAUF_DATEI)))
            tl['stellwege']['ding_luefter'].update(phase='laeuft', pid=os.getpid() if fall_ == 'fremde Nummer' else 2 ** 22 + 12345, echt=fall_ != 'still', start=jetzt_iso(j[0]))
            tl['stellwege']['ding_luefter'].pop('offen', None)
            schutz_atomar(os.path.join(ort, 'lauf', TEST_LAUF_DATEI), tl)
            schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': fall_ == 'scharf', 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
            schutz_atomar(sp_, {'erledigt': 'Test'} if fall_ == 'erledigt' else {'steller': 'evcc'} if fall_ == 'evcc' else {})
            os.utime(sp_, (j[0] + (-999 if fall_ == 'Sicherung alt' else 5),) * 2)
            m.tests, m.test_prozesse, m.zurueck_prozesse, n0_ = None, {}, {}, len(starts)
            rc_[0] = None
            alt_e = (m.test_skript, m._evcc_adresse)
            if fall_ == 'evcc':   # das Werkzeug des Stellers, der getestet hat, mit seiner Adresse
                m.test_skript, m._evcc_adresse = None, lambda: 'http://127.0.0.1:7070'
            m.runde()   # wie im Dienst: ohne dass jemand die Seite oeffnet
            z_ = [starts[-1][0][3:5] == ['--zurueck', sp_] and '--ausfuehren' in starts[-1][0]] if len(starts) == n0_ + 1 else [None]
            m.test_skript, m._evcc_adresse = alt_e
            if fall_ == 'evcc':
                z_ += [os.path.basename(starts[-1][0][2]), starts[-1][1].get('EVCC_URL')]
            if fall_ == 'echt':
                z_.append(post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'})[0])
                a_ = post('/api/v1/scharf', {'stellweg': 'ding_luefter', 'scharf': True, 'von': 'T'})
                z_.append((a_[0], str(a_[1].get('grund'))[:27]))
                for rc2_ in (2, 3, 1, None, 0):   # HA noch weg, Mindestlauf, Ausnahme im Werkzeug, laeuft noch, bestaetigt
                    rc_[0] = rc2_
                    m.tests_ernten()
                    j[0] += ZURUECK_ALLE_S + 1
                    m.tests_ernten()
                    z_.append(len(starts) - n0_)
                z_.append(bool(m._tests()['ding_luefter'].get('offen')))
            rc_[0] = 0
            m.tests_ernten()
            zu_.append(z_)
            os.remove(sp_)
        schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
        ck(zu_ == [[True, 409, (409, 'Der letzte Test ist abgebro'), 2, 3, 4, 4, 4, False], [None], [True], [True], [None], [True], [True, 'treiber_evcc.py', 'http://127.0.0.1:7070']],
           'RUECKSTELL_V1 Neustart mitten im Test: zuruecksetzen, je Minute noch einmal, bis es bestaetigt ist; so lange kein neuer Test und kein Einschalten (%s)' % zu_)
        zu_ = []
        for fall_, d_, rc2_, warte_ in (('Ausnahme im Test', {'gesendet': {}}, 1, 0), ('sauber beendet', {'gesendet': {}, 'erledigt': 'Test'}, 1, 0), ('nichts gestellt', None, 1, 0),
                                        ('fremder Stellweg', {'gesendet': {}, 'stellweg': 'ding_ding_luefter'}, 1, 0), ('gibt auf', {'gesendet': {}}, RUECKWEG_NIE, 0),
                                        ('nach einem Tag', {'gesendet': {}}, 2, ZURUECK_MAX_S + 60)):
            m.tests, m.test_prozesse, m.zurueck_prozesse = {'ding_luefter': {'phase': 'laeuft', 'start': jetzt_iso(j[0]), 'stand': jetzt_iso(j[0])}}, {'ding_luefter': _P([1])}, {}
            if d_ is not None:
                schutz_atomar(sp_, d_)
                os.utime(sp_, (j[0] + 5,) * 2)
            n0_, rc_[0] = len(starts), rc2_
            m.tests_ernten()
            z_ = [bool(m.tests['ding_luefter'].get('offen')), len(starts) - n0_]
            if fall_ in ('gibt auf', 'nach einem Tag'):
                j[0] += warte_
                m.tests_ernten()
                z_ += [bool(m.tests['ding_luefter'].get('offen')), m.tests['ding_luefter'].get('zurueck') == 'nie']
            zu_.append(z_)
            if d_ is not None:
                os.remove(sp_)
        ck(zu_ == [[True, 1], [False, 0], [False, 0], [False, 0], [True, 1, False, True], [True, 1, False, True]],
           'RUECKSTELL_V1 der Test endet mit 1 und offener Sicherung -> zurueckstellen; aufgegeben wird nur mit rc 4 oder nach einem Tag, mit Grund (%s)' % zu_)
        zu_, lg_ = [], os.path.join(m.lauf, 'stellweg_test_ding_luefter.log')
        alt_l = open(lg_, encoding='utf-8').read()
        for zeilen_, gr_ in (([{'fertig': '7', 'ok': False, 'text': 'Kein Strom', 'um': 'x'}, {'fertig': '5', 'ok': False, 'text': 'Zur\u00fcckstellen noch nicht best\u00e4tigt', 'um': 'x'}], 'ABBRUCH'), ([], TEST_UNTERBROCHEN),
                             ([{'fertig': '5', 'ok': False, 'text': 'Zur\u00fcckstellen noch nicht best\u00e4tigt', 'um': 'x'}], 'BEFUND')):
            with open(lg_, 'w', encoding='utf-8') as f_:
                f_.write(''.join('ANZEIGE %s\n' % json.dumps(z_) for z_ in [{'plan': [['7', 'An'], ['5', 'Aus']]}] + zeilen_))
            for st_ in ({'offen': True}, {'zurueck': 'ok'}, {'zurueck': 'nie'}):
                m.tests = {'ding_luefter': dict({'phase': 'fehl', 'start': jetzt_iso(j[0]), 'stand': jetzt_iso(j[0]), 'grund': gr_}, **st_)}
                zu_.append(m._schalt_motor('ding_luefter')['rot'])
        with open(lg_, 'w', encoding='utf-8') as f_:
            f_.write(alt_l)
        ck(zu_ == ['Kein Strom. Au\u00dferdem: Zur\u00fcckstellen noch nicht best\u00e4tigt', 'Kein Strom', 'Kein Strom. Au\u00dferdem: ' + ZURUECK_SATZ['nie']]
           + [SCHALT_TEST_ABBRUCH + '. ' + ZURUECK_SATZ[k_] for k_ in ('offen', 'ok', 'nie')]
           + ['Zur\u00fcckstellen noch nicht best\u00e4tigt', 'Der Test wurde abgebrochen. ' + ZURUECK_SATZ['ok'], ZURUECK_SATZ['nie']], 'RUECKSTELL_V1 die Anzeige sagt, was aus dem Zurueckstellen wurde (%s)' % zu_)
        kind_ = subprocess.Popen([sys.executable, '-c', 'import signal, sys, time\nsignal.signal(signal.SIGTERM, lambda *a: sys.exit(7))\nprint(1, flush=True)\ntime.sleep(60)'], stdout=subprocess.PIPE)
        kind_.stdout.readline()
        m.test_prozesse = {'ding_luefter': kind_}
        m.tests_stoppen()
        rk_ = kind_.poll()
        kind_.kill()
        kind_.wait()
        ck(rk_ == 7, 'RUECKSTELL_V1 die App geht aus: der laufende Test bekommt SIGTERM und darf zurueckstellen (%s)' % rk_)
        from basis import anlage as A1_
        alt_g, A1_.geraet = A1_.geraet, lambda i_: {'schutz': {'min_lauf_min': 90, 'pause_min': 30, 'x': True}} if i_ == 'hk' else None
        try:
            fs_ = [m._schutz_dauer_s({'id': 'hk'}), m._schutz_dauer_s({'id': 'x'}), m._schutz_dauer_s(None)]
        finally:
            A1_.geraet = alt_g
        ck(fs_ == [7200, 0, 0], 'RUECKSTELL_V1 Mindestlauf und Mindestpause verlaengern die Frist des Tests (%s)' % fs_)
        tl = json.load(open(os.path.join(ort, 'lauf', TEST_LAUF_DATEI)))
        tl['stellwege']['ding_luefter'].update(phase='laeuft', pid=2 ** 22 + 12345, echt=False)
        schutz_atomar(os.path.join(ort, 'lauf', TEST_LAUF_DATEI), tl)
        m.tests, m.test_prozesse = None, {}
        m.tests_ernten()
        ck(m.geraet_test('ding_luefter')['phase'] == 'fehl' and 'neu gestartet' in str(m.geraet_test('ding_luefter')['grund']),
           'STELLWEG_TEST_APP_V1 nach Neustart des Motors: laufender Test ohne Prozess -> fehl')
        selbsttest_schalt_test(ck, tmp, m, j, kh, post, get, rc_, starter)   # SCHALT_TEST_V1
        # (4b) ERNEUERN_APP_V1 (MOTOR_V21): die App erneuert den Test eines scharfen Geraets selbst; der Knopf darf es mit erneuern
        rc_[0] = 0
        m.tests_ernten()
        j0_ = j[0]
        lt_ = time.localtime(j[0])
        j[0] = time.mktime((lt_.tm_year, lt_.tm_mon, lt_.tm_mday, 12, 0, 0, 0, 0, -1))
        sch_an = {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}}
        sch_aus = {'fassung': SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': jetzt_iso(j[0]), 'von': 'T'}}}
        schutz_atomar(sc, sch_an)
        td_ = os.path.join(hs, 'einrichtung', 'stellweg_test')
        os.makedirs(td_, exist_ok=True)
        bq_ = os.path.join(td_, '20261201_000000_ding_luefter_bericht.json')
        schutz_atomar(bq_, {'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': 'ding_luefter', 'steller': 'ha_profil', 'geprueft_am': jetzt_iso(j[0])})
        os.utime(bq_, (j[0] - 5 * 86400, j[0] - 5 * 86400))
        n0_ = len(starts)
        ck(m.tests_erneuern() is None and len(starts) == n0_, 'ERNEUERN_APP_V1 Test 5 Tage alt -> nichts')
        os.utime(bq_, (j[0] - 22 * 86400, j[0] - 22 * 86400))
        j[0] += 6 * 3600
        ck(m.tests_erneuern() is None and len(starts) == n0_, 'ERNEUERN_APP_V1 18 Uhr (ausserhalb des Fensters) -> nichts')
        j[0] -= 6 * 3600
        m.steller_home = hs
        ck(m.tests_erneuern() is None and len(starts) == n0_, 'ERNEUERN_APP_V1 Rechner (Steller-Heim = HOME) -> nichts')
        m.steller_home = kh
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': jetzt_iso(j[0]), 'von': 'T'})
        ck(m.tests_erneuern() is None and len(starts) == n0_, 'ERNEUERN_APP_V1 Not-Aus -> nichts')
        os.remove(os.path.join(ort, NOT_AUS_DATEI))
        schutz_atomar(sc, sch_aus)
        ck(m.tests_erneuern() is None and len(starts) == n0_, 'ERNEUERN_APP_V1 nicht scharf -> nichts (das testet der Knopf)')
        schutz_atomar(sc, sch_an)
        r_ = m.tests_erneuern()
        ck(r_ == 'ding_luefter' and len(starts) == n0_ + 1 and starts[-1][0][-1] == '--erneuern' and m.geraet_test('ding_luefter')['phase'] == 'laeuft',
           'ERNEUERN_APP_V1 22 Tage alt, scharf, 12 Uhr -> Test mit --erneuern gestartet (%s)' % (starts[-1][0][3:] if starts else None))
        ck(m.tests_erneuern() is None and len(starts) == n0_ + 1, 'ERNEUERN_APP_V1 ein Test laeuft -> kein zweiter')
        rc_[0] = 0
        m.tests_ernten()
        j[0] += 600
        ck(m.tests_erneuern() is None and len(starts) == n0_ + 1, 'ERNEUERN_APP_V1 naechster Versuch erst nach ERNEUERN_ABSTAND_S')
        j[0] += ERNEUERN_ABSTAND_S
        os.remove(bq_)
        ck(m.tests_erneuern() == 'ding_luefter' and len(starts) == n0_ + 2, 'ERNEUERN_APP_V1 scharf ohne gueltigen Test -> erneuern (der Weg zurueck)')
        rc_[0] = 0
        m.tests_ernten()
        st_e, _a = post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'erneuern': True})
        ck(st_e == 200 and starts[-1][0][-1] == '--erneuern', 'ERNEUERN_APP_V1 Knopf mit erneuern am scharfen Geraet -> 200, --erneuern')
        rc_[0] = 0
        m.tests_ernten()
        vo_.clear()
        m.vorschau_starter, n0_ = vorschau_, len(starts)
        st_f = [post(STELLWEG_TEST_PFAD, dict({'stellweg': 'ding_luefter', 'vorschau': True}, **b_))[0] for b_ in ({'erneuern': True}, {})]
        ck(st_f == [200, 409] and len(starts) == n0_ and len(vo_) == 1 and vo_[0][0][-2:] == ['--erneuern', '--vorschau'] and '--ausfuehren' not in vo_[0][0],
           'FRAGE_SCHARF_V1 die Frage vor dem Test geht auch am eingeschalteten Geraet, mit erneuern und ohne Start (%s)' % st_f)
        schutz_atomar(sc, sch_aus)
        st_e, _a = post(STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter', 'erneuern': True})
        ck(st_e == 200 and '--erneuern' not in starts[-1][0], 'ERNEUERN_APP_V1 erneuern am nicht scharfen Geraet -> normaler Test ohne --erneuern')
        rc_[0] = 0
        m.tests_ernten()
        j[0] = j0_
        # (5b) WAERME_TEST_APP_V1: Stellweg, den evcc allein stellt -> Werkzeug basis/treiber_evcc.py --waerme-test, Adresse nur in der Umgebung
        ea_, eu_ = m._evcc_allein, os.environ.pop('EVCC_URL', None)
        m._evcc_allein = lambda n_: n_ == 'sg_ready'
        try:
            rc_[0] = None
            n0_ = len(starts)
            st_w = post(STELLWEG_TEST_PFAD, {'stellweg': 'sg_ready'})
            ck(st_w[0] == 409 and len(starts) == n0_ and 'EVCC_URL' in str(st_w[1]), 'WAERME_TEST_APP_V1 ohne EVCC_URL -> 409, kein Start (%s)' % (st_w,))
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070'
            st_w = post(STELLWEG_TEST_PFAD, {'stellweg': 'sg_ready', 'erneuern': True})
            c_, e_ = starts[-1] if len(starts) > n0_ else ([], {})
            ck(st_w[0] == 200 and c_[3:] == ['--waerme-test', '--ausfuehren', '--bericht', os.path.join(hs, 'einrichtung', 'stellweg_test')]
               and not any('192.0.2.77' in str(x_) for x_ in c_) and e_.get('EVCC_URL') == 'http://192.0.2.77:7070',
               'WAERME_TEST_APP_V1 Start: --waerme-test --ausfuehren --bericht, die Adresse nur in der Umgebung, kein --erneuern (%s)' % (c_[3:],))
            rc_[0] = 0   # ERNEUERN_EVCC_APP_V1: scharf, 12 Uhr, kein Test mit Steller evcc -> die App erneuert ihn selbst (test.json im Kettenheim)
            m.tests_ernten()
            rc_[0] = None
            j[0] = time.mktime((lt_.tm_year, lt_.tm_mon, lt_.tm_mday, 12, 0, 0, 0, 0, -1))
            schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'sg_ready': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
            r_e = m.tests_erneuern()
            c_, e_ = starts[-1]
            ck(r_e == 'sg_ready' and c_[3:5] == ['--waerme-test', '--ausfuehren'] and c_[-5:] == ['--erneuern', '--treiber-heim', kh, '--stellweg', 'sg_ready'] and e_.get('EVCC_URL') == 'http://192.0.2.77:7070',
               'ERNEUERN_EVCC_APP_V1 evcc-Stellweg scharf ohne Test -> --waerme-test --erneuern --treiber-heim (%s)' % (c_[3:],))
            rc_[0] = 0
            m.tests_ernten()
            schutz_atomar(sc, sch_aus)
            j[0] = j0_
            m._evcc_allein = lambda n_: False
            # AKKU_EVCC_APP_V1: der Hausakku mit Steller evcc -> --akku-test, Erneuern ebenso mit Sperre
            ek_, m._evcc_akku = m._evcc_akku, lambda n_: n_ == 'hausakku'
            try:
                rc_[0] = None
                st_w = post(STELLWEG_TEST_PFAD, {'stellweg': 'hausakku'})
                c_, e_ = starts[-1]
                ck(st_w[0] == 200 and c_[3:] == ['--akku-test', '--ausfuehren', '--bericht', os.path.join(hs, 'einrichtung', 'stellweg_test'), '--treiber-heim', kh, '--stellweg', 'hausakku']
                   and not any('192.0.2.77' in str(x_) for x_ in c_) and e_.get('EVCC_URL') == 'http://192.0.2.77:7070', 'AKKU_EVCC_APP_V1 Start: --akku-test, die Adresse nur in der Umgebung (%s, %s)' % (st_w, c_[3:]))
                rc_[0] = 0
                m.tests_ernten()
                rc_[0] = None
                j[0] = time.mktime((lt_.tm_year, lt_.tm_mon, lt_.tm_mday, 12, 0, 0, 0, 0, -1))
                schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
                r_e = m.tests_erneuern()
                c_ = starts[-1][0]
                ck(r_e == 'hausakku' and c_[3] == '--akku-test' and c_[-5:] == ['--erneuern', '--treiber-heim', kh, '--stellweg', 'hausakku'], 'AKKU_EVCC_APP_V1 scharf ohne Test -> --akku-test --erneuern (%s)' % (c_[3:],))
                rc_[0] = 0
                m.tests_ernten()
                # nur mit Eintrag true an; ein Test ohne Laden wird nachgeholt
                ck('hausakku' in m.nur_mit_ja(), 'AKKU_EVCC_APP_V1 der Hausakku ueber evcc ist nur mit Eintrag true an (%s)' % m.nur_mit_ja())
                ek2_, m._basis_holen = m._basis_holen, lambda: (type('B', (), {'hat': staticmethod(lambda n_: n_ == 'netzladen')}), None)
                try:
                    bo_ = os.path.join(hs, 'einrichtung', 'stellweg_test')
                    os.makedirs(bo_, exist_ok=True)

                    def lo_(*V):   # V: (Stunden her, laden) -> faellig?
                        for i_, (h_, w_) in enumerate(V):
                            q_ = os.path.join(bo_, 'lo%d_hausakku_bericht.json' % i_)
                            json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'hausakku', 'steller': 'evcc', 'ergebnis': 'gescheitert' if w_ == 'gescheitert' else 'bestanden', 'laden': w_}, open(q_, 'w'))
                            os.utime(q_, (j[0] - h_ * 3600, j[0] - h_ * 3600))
                        try:
                            return m._laden_offen(j[0])
                        finally:
                            for i_ in range(len(V)):
                                os.unlink(os.path.join(bo_, 'lo%d_hausakku_bericht.json' % i_))
                    au_ = 'uebersprungen: das Auto laedt'
                    ck([lo_((4, w_)) for w_ in ('bestanden', 'kann nicht', au_, 'nicht erlaubt', None)] == [False, False, True, True, True] and lo_((2, au_)) is False and lo_() is False,
                       'AKKU_EVCC_APP_V1 das Laden wird nachgeholt, wo der Test es nicht probiert hat')
                    ck(lo_((120, 'bestanden'), (24, au_)) is False and lo_((120, 'bestanden'), (24, 'gescheitert')) is True
                       and lo_((99, 'gescheitert'), (98, 'gescheitert'), (97, 'gescheitert'), (50, 'bestanden'), (4, 'gescheitert')) is True, 'AKKU_EVCC_APP_V1 laengst geprueft: nicht nachholen; danach gescheitert: ja')
                    ck(lo_((40, au_), (20, au_)) is False and lo_((50, au_), (25, au_)) is True and lo_((99, au_), (60, au_), (30, au_)) is False, 'AKKU_EVCC_APP_V1 je vergeblichem Versuch laenger warten')
                    m._basis_holen = lambda: (type('B', (), {'hat': staticmethod(lambda n_: False)}), None)
                    ck(lo_((4, au_)) is False, 'AKKU_EVCC_APP_V1 ohne erlaubtes Netzladen kein Nachholen')
                finally:
                    m._basis_holen = ek2_
                schutz_atomar(sc, sch_aus)
                j[0] = j0_
            finally:
                m._evcc_akku = ek_
            ck('hausakku' not in m.nur_mit_ja(), 'AKKU_EVCC_APP_V1 mit eigenem Treiber bleibt der Hausakku ohne Eintrag an')
            n1_ = len(starts)
            rc_[0] = 0
            m.tests_ernten()
            rc_[0] = None
            ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'sg_ready'})[0] == 400 and len(starts) == n1_, 'WAERME_TEST_APP_V1 Steller nicht evcc -> 400 wie bisher')
        finally:
            m._evcc_allein = ea_
            os.environ.pop('EVCC_URL', None)
            if eu_ is not None:
                os.environ['EVCC_URL'] = eu_
            rc_[0] = 0
            m.tests_ernten()
        # (5b2) RAHMEN_APP_V1: Stellweg evcc_rahmen mit Steller eigen -> basis/treiber_evcc.py --rahmen-test, Adresse nur in der Umgebung, Erneuern wie die Waerme
        er0_, ea0_, eu_ = m._evcc_rahmen, m._evcc_allein, os.environ.pop('EVCC_URL', None)
        m._evcc_rahmen = lambda n_: n_ == 'evcc_rahmen'
        m._evcc_allein = lambda n_: False
        try:
            rc_[0] = None
            n0_ = len(starts)
            st_w = post(STELLWEG_TEST_PFAD, {'stellweg': 'evcc_rahmen'})
            ck(st_w[0] == 409 and len(starts) == n0_, 'RAHMEN_APP_V1 ohne EVCC_URL -> 409, kein Start (%s)' % (st_w,))
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070'
            st_w = post(STELLWEG_TEST_PFAD, {'stellweg': 'evcc_rahmen'})
            c_, e_ = starts[-1] if len(starts) > n0_ else ([], {})
            ck(st_w[0] == 200 and c_[3:] == ['--rahmen-test', '--ausfuehren', '--bericht', os.path.join(hs, 'einrichtung', 'stellweg_test')]
               and not any('192.0.2.77' in str(x_) for x_ in c_) and e_.get('EVCC_URL') == 'http://192.0.2.77:7070',
               'RAHMEN_APP_V1 Start: --rahmen-test --ausfuehren --bericht, Adresse nur in der Umgebung (%s)' % (c_[3:],))
            rc_[0] = 0
            m.tests_ernten()
            rc_[0] = None
            j[0] = time.mktime((lt_.tm_year, lt_.tm_mon, lt_.tm_mday, 12, 0, 0, 0, 0, -1))
            schutz_atomar(sc, {'fassung': SCHARF_FASSUNG, 'stellwege': {'evcc_rahmen': {'scharf': True, 'seit': jetzt_iso(j[0]), 'von': 'T'}}})
            r_e = m.tests_erneuern()
            c_, e_ = starts[-1]
            ck(r_e == 'evcc_rahmen' and c_[3:5] == ['--rahmen-test', '--ausfuehren'] and c_[-5:] == ['--erneuern', '--treiber-heim', kh, '--stellweg', 'evcc_rahmen'],
               'RAHMEN_APP_V1 Rahmen scharf ohne Test -> --rahmen-test --erneuern --treiber-heim (%s)' % (c_[3:],))
            rc_[0] = 0
            m.tests_ernten()
            schutz_atomar(sc, sch_aus)
            # RAHMEN_STELLT_V1: ohne Eintrag in scharf.json, aber mit Treiber-Marker gilt der Rahmen als scharf (Echtfall 21.12.2026 20:26)
            mp_ = os.path.join(m.steller_home, 'treiber', 'evcc_rahmen', 'SCHARF_OK')
            m._tests().pop('evcc_rahmen', None)
            n2_ = len(starts)
            ck(m.tests_erneuern() is None and len(starts) == n2_ and m._mit_rahmen({}) == {}, 'RAHMEN_STELLT_V1 ohne Marker -> nicht scharf, kein Erneuern')
            os.makedirs(os.path.dirname(mp_), exist_ok=True)
            os.symlink(mp_ + '_fehlt', mp_)
            ck(m._mit_rahmen({}) == {}, 'RAHMEN_STELLT_V1 Marker ist ein toter Verweis -> nicht scharf (wie stellt_hier)')
            os.remove(mp_)
            open(mp_, 'w').close()
            ck(m._mit_rahmen({'evcc_rahmen': {'scharf': False}}) == {'evcc_rahmen': {'scharf': False}} and m._mit_rahmen(None) is None, 'RAHMEN_STELLT_V1 ein Eintrag von Hand gilt, None bleibt None')
            ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'evcc_rahmen'})[0] == 409 and len(starts) == n2_, 'RAHMEN_STELLT_V1 Marker da, ohne erneuern -> 409 (nie zwei Schreiber)')
            rc_[0] = None
            r_e = m.tests_erneuern()
            ck(r_e is None or (r_e == 'evcc_rahmen' and '--erneuern' in starts[-1][0]), 'RAHMEN_STELLT_V1 Erneuern nur mit Pause (%s)' % r_e)
            if r_e is None:
                j[0] = time.mktime((lt_.tm_year, lt_.tm_mon, lt_.tm_mday, 12, 0, 0, 0, 0, -1))
                r_e = m.tests_erneuern()
                ck(r_e == 'evcc_rahmen' and '--erneuern' in starts[-1][0], 'RAHMEN_STELLT_V1 Marker da, kein Eintrag -> erneuert mit Pause (%s)' % r_e)
            rc_[0] = 0
            m.tests_ernten()
            os.remove(mp_)
            j[0] = j0_
            m._evcc_rahmen = lambda n_: False
            n1_ = len(starts)
            ck(post(STELLWEG_TEST_PFAD, {'stellweg': 'evcc_rahmen'})[0] == 400 and len(starts) == n1_, 'RAHMEN_APP_V1 Steller nicht eigen -> 400 wie bisher')
        finally:
            m._evcc_rahmen, m._evcc_allein = er0_, ea0_
            os.environ.pop('EVCC_URL', None)
            if eu_ is not None:
                os.environ['EVCC_URL'] = eu_
            rc_[0] = 0
            m.tests_ernten()
        # (5c) EVCC_WAERME_ZUSTAND_V1: Feld evcc_waerme nur mit einem Stellweg, den evcc allein stellt
        class _AE:
            st = 'evcc'

            @staticmethod
            def katalog():
                return {'stellwege': {'sg_ready': {'allein': {'evcc': {}}}, 'hausakku': {}}}

            @classmethod
            def stellweg(c, n_):
                return {'steller': c.st}
        bh_, eu_ = m._basis_holen, os.environ.pop('EVCC_URL', None)
        m._basis_holen = lambda: (_AE, None)
        try:
            os.makedirs(os.path.join(m.steller_home, 'treiber', 'sg_ready'), exist_ok=True)
            json.dump({'waerme': {'nr': 3, 'titel': 'WP'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070'
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('wir') is False, 'WAERME_WAECHTER_V1 ohne unser now -> wir False')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'wir': 'now'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('wir') is True, 'WAERME_WAECHTER_V1 unser now -> wir True')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'gesendet': 'now'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('wir') is True, 'WAERME_WAECHTER_V1 gesendet now -> wir True')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'wir': 'now', 'seit': 1700000000.5}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('seit') == 1700000000.5, 'WAERME_NOCHMAL_V1 seit des Laufs aus dem Treiber')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'gesendet': 'now', 'gesendet_seit': 1700000001}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('seit') == 1700000001, 'WAERME_NOCHMAL_V1 seit nach verlorener Antwort: gesendet_seit')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'wir': None, 'angesagt': {'seit': 1700000002, 'zuletzt': 1700000002}}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ev_ = (m.zustand().get('evcc_waerme') or {}).get('sg_ready') or {}
            ck(ev_.get('wir') is True and ev_.get('seit') == 1700000002, 'START_ANGESAGT_V1 der angesagte Start zaehlt schon als unserer (%s)' % ev_)
            open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w').write('{kaputt')
            ev_ = (m.zustand().get('evcc_waerme') or {}).get('sg_ready') or {}
            ck('wir' in ev_ and ev_['wir'] is None and ev_.get('nr') is None, 'WAERME_NOCHMAL_V1 Zustand des Treibers unlesbar -> wir None (unbekannt, %s)' % ev_)
            os.remove(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('wir') is False, 'WAERME_NOCHMAL_V1 Zustand fehlt (Treiber lief nie) -> wir False')
            json.dump({'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'sg_ready', 'gesendet': 'now', 'bis': 'x'}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'test.json'), 'w'))
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('wir') is True, 'Nachpruefer N5: Test mit gesendet now -> wir True (der Waechter deckt es)')
            os.remove(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'test.json'))
            json.dump({'waerme': {'nr': 3, 'titel': 'WP'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            json.dump({'stand': jetzt_iso(m.uhr() - 42)}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'kanal.json'), 'w'))
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070'
            ew_ = m.zustand().get('evcc_waerme') or {}
            ck(list(ew_) == ['sg_ready'] and ew_['sg_ready']['url'] == 'http://192.0.2.77:7070' and ew_['sg_ready']['nr'] == 3
               and 41 <= (ew_['sg_ready']['alter_s'] or 0) <= 44, 'EVCC_WAERME_ZUSTAND_V1 Feld evcc_waerme: url, nr aus dem Treiber, Alter des Kanals (%s)' % ew_)
            m.zustand_schreiben()   # ADRESSE_RAUS_V1: die Datei ohne Adresse, die Antwort mit
            zf_ = json.load(open(m._pfad('zustand.json')))
            ck(zf_.get('evcc_waerme', {}).get('sg_ready', {}).get('nr') == 3 and 'url' not in zf_['evcc_waerme']['sg_ready'] and '192.0.2.77' not in json.dumps(zf_)
               and ohne_adressen({'a': 1}) == {'a': 1} and m.zustand()['evcc_waerme']['sg_ready']['url'] == 'http://192.0.2.77:7070',
               'ADRESSE_RAUS_V1: zustand.json ohne evcc-Adresse (nr bleibt), /api/v1/zustand mit')
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070/pfad?x=1'
            ck((m.zustand().get('evcc_waerme') or {}).get('sg_ready', {}).get('url') is None, 'EVCC_WAERME_ZUSTAND_V1 Adresse mit Pfad -> url None')
            wp_ = os.path.join(m.steller_home, 'treiber', 'waechter.json')
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1') is True and json.load(open(wp_)).get('fassung') == 'WAERME_WAECHTER_V1' and oct(os.stat(wp_).st_mode & 0o777) == '0o644'
               and m.waechter_melden('WAERME_WAECHTER_V1') is False, 'WAECHTER_LAUFZEIT_V1 waechter.json geschrieben, 0644, hoechstens je 60 s')
            m._waechter_t = None
            os.remove(wp_)
            ck(m.waechter_melden('WAERME_WAECHTER_V9') is False and m.waechter_melden(None) is False and not os.path.exists(wp_),
               'WAECHTER_LAUFZEIT_V1 fremde oder fehlende Fassung -> nichts')
            os.symlink('/dev/null', wp_)
            ck(m.waechter_melden('WAERME_WAECHTER_V1') is False and os.path.islink(wp_), 'WAECHTER_LAUFZEIT_V1 nie ueber einen Verweis')
            os.remove(wp_)
            ziel_ = os.path.join(m.steller_home, 'treiber', 'ziel_n7')
            os.symlink(ziel_, wp_ + '.neu')
            ck(m.waechter_melden('WAERME_WAECHTER_V1') is True and not os.path.lexists(ziel_) and not os.path.islink(wp_), 'Nachpruefer N7: .neu als Verweis -> weg, nie hindurch')
            os.remove(wp_)
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1', None, 'AKKU_SCHUTZ_V1') is True and json.load(open(wp_)).get('akku') == 'AKKU_SCHUTZ_V1',
               'AKKU_WAECHTER_V1 Meldung mit akku -> waechter.json traegt akku')
            os.remove(wp_)
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1', None, 'AKKU_SCHUTZ_V9') is True and 'akku' not in json.load(open(wp_)),
               'AKKU_WAECHTER_V1 fremde akku-Fassung -> ohne Feld akku')
            os.remove(wp_)
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1', None, None, 'WP_SCHUTZ_V1') is True and json.load(open(wp_)).get('wp') == 'WP_SCHUTZ_V1'
               and 'akku' not in json.load(open(wp_)), 'WP_WAECHTER_V1 Meldung mit wp -> waechter.json traegt wp (nicht akku)')
            os.remove(wp_)
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1', None, None, 'WP_SCHUTZ_V9') is True and 'wp' not in json.load(open(wp_)),
               'WP_WAECHTER_V1 fremde wp-Fassung -> ohne Feld wp')
            for wp__, mo__, soll_ in (('WP_SCHUTZ_V1', 'MODUS_SCHUTZ_V1', 'MODUS_SCHUTZ_V1'), ('WP_SCHUTZ_V1', None, None), ('WP_SCHUTZ_V1', 'MODUS_SCHUTZ_V9', None), (None, 'MODUS_SCHUTZ_V1', None)):
                os.remove(wp_)
                m._waechter_t = None
                m.waechter_melden('WAERME_WAECHTER_V1', None, None, wp__, mo__)
                ck(json.load(open(wp_)).get('modus') == soll_, 'GRIFF_MODUS_V1 waechter.json traegt modus nur mit wp und der eigenen Fassung (%s, %s)' % (wp__, mo__))
            os.remove(wp_)
            m._waechter_t = None
            ck(m._evcc_akku('hausakku') is False and m._evcc_akku('sg_ready') is False, 'AKKU_EVCC_APP_V1 _evcc_akku: ohne test evcc im Katalog nein')
            ck(m._evcc_allein('sg_ready') is True and m._evcc_allein('hausakku') is False, 'WAERME_TEST_APP_V1 _evcc_allein: allein.evcc + Steller evcc ja, ohne allein nein')
            _AE.st = 'eigen'
            ck(m._evcc_rahmen('evcc_rahmen') is False, 'RAHMEN_APP_V1 _evcc_rahmen: ohne evcc_rahmen im Katalog nein')
            _AE.st = 'evcc'
            _AE.st = 'eigen'
            ck('evcc_waerme' not in m.zustand(), 'EVCC_WAERME_ZUSTAND_V1 Steller nicht evcc -> kein Feld (byte-gleich)')
            json.dump({'waerme': {'nr': 3, 'titel': 'WP', 'wir': 'now'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ev_ = (m.zustand().get('evcc_waerme') or {}).get('sg_ready') or {}
            ck(ev_.get('verwaist') is True and ev_.get('wir') is True and ev_.get('alter_s') is None and ev_.get('nr') == 3,
               'WAERME_WAECHTER_V1 ZP 3: Steller gewechselt, unser now steht noch -> Feld verwaist (der Waechter nimmt es zurueck) (%s)' % ev_)
            json.dump({'waerme': {'nr': 3, 'titel': 'WP'}}, open(os.path.join(m.steller_home, 'treiber', 'sg_ready', 'zustand.json'), 'w'))
            ck(m._evcc_allein('sg_ready') is False, 'WAERME_TEST_APP_V1 _evcc_allein: Steller nicht evcc -> nein')
        finally:
            m._basis_holen = bh_
            os.environ.pop('EVCC_URL', None)
            if eu_ is not None:
                os.environ['EVCC_URL'] = eu_
        # (5d) RAHMEN_WAECHTER_V1: Feld evcc_rahmen nur mit Steller eigen am Stellweg evcc_rahmen (oder noch unserem Wert), Meldung rahmen in waechter.json
        class _AR:
            st = 'eigen'

            @staticmethod
            def katalog():
                return {'stellwege': {'evcc_rahmen': {}, 'hausakku': {}}}

            @classmethod
            def stellweg(c, n_):
                return {'steller': c.st}
        bh_, eu_ = m._basis_holen, os.environ.pop('EVCC_URL', None)
        m._basis_holen = lambda: (_AR, None)
        rd_ = os.path.join(m.steller_home, 'treiber', 'evcc_rahmen')
        rz_ = os.path.join(rd_, 'zustand.json')
        try:
            os.makedirs(rd_, exist_ok=True)
            if os.path.exists(rz_):
                os.remove(rz_)
            os.environ['EVCC_URL'] = 'http://192.0.2.77:7070'
            er_ = (m.zustand().get('evcc_rahmen') or {}).get('evcc_rahmen') or {}
            ck(er_.get('wir') is False and er_.get('url') == 'http://192.0.2.77:7070', 'RAHMEN_WAECHTER_V1 Treiber lief nie -> wir False, Feld da (%s)' % er_)
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}, 'wir_seit': 1700000000.5}}, open(rz_, 'w'))
            er_ = m.zustand()['evcc_rahmen']['evcc_rahmen']
            ck(er_['wir'] == {'residual': [2800.0, 300.0], 'prio': [30.0, 20.0]} and er_['seit'] == 1700000000.5, 'RAHMEN_WAECHTER_V1 unser Rahmen -> [unser, mensch] je Feld, seit (%s)' % er_)
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 20.0}, 'wir_seit': 5.0}}, open(rz_, 'w'))
            ck(m.zustand()['evcc_rahmen']['evcc_rahmen']['wir'] == {'residual': [2800.0, 300.0]}, 'RAHMEN_WAECHTER_V1 nur das Feld, das von uns abweicht')
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}, 'wir_seit': 5.0,
                                  'gesendet': {'residual': 3800.0, 'prio': 30.0}, 'gesendet_seit': 9.0}}, open(rz_, 'w'))
            er_ = m.zustand()['evcc_rahmen']['evcc_rahmen']
            ck(er_['wir'] == {'residual': [2800.0, 300.0, 3800.0], 'prio': [30.0, 20.0]} and er_['seit'] == 9.0, 'RAHMEN_WAECHTER_V1 Antwort verloren -> wir und gesendet zaehlen, Lauf das juengere (%s)' % er_)
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}, 'wir_seit': 5.0,
                                  'gesendet': {'residual': 300.0, 'prio': 20.0}, 'gesendet_seit': 9.0}}, open(rz_, 'w'))
            er_ = m.zustand()['evcc_rahmen']['evcc_rahmen']
            ck(er_['wir'] == {'residual': [2800.0, 300.0], 'prio': [30.0, 20.0]}, 'Zweitpruefer 1: Zuruecksetzen gescheitert (gesendet = Mensch) -> unser wir bleibt gemeldet (%s)' % er_)
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': None}}, open(rz_, 'w'))
            ck(m.zustand()['evcc_rahmen']['evcc_rahmen']['wir'] is False, 'RAHMEN_WAECHTER_V1 nichts von uns -> wir False')
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': None, 'preis': {'1': {'mensch': None, 'wir': 0.25, 'seit': 7.0, 'gesendet': [None], 'gesendet_seit': 8.0}, '3': {'mensch': 0.2, 'gesendet': [0.27], 'gesendet_seit': 9.5}}}}, open(rz_, 'w'))
            er_ = m.zustand()['evcc_rahmen']['evcc_rahmen']
            ck(er_['wir'] == {'grenze_1': [0.25, None], 'grenze_3': [0.27, 0.2]} and er_['seit'] == 9.5, 'PREISGRENZE_V1 unsere Preisgrenzen je Ladepunkt, auch ohne Antwort (%s)' % er_)
            json.dump({'rahmen': {'mensch': {'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}}}, open(rz_, 'w'))
            ck(m.zustand()['evcc_rahmen']['evcc_rahmen']['wir'] is None, 'RAHMEN_WAECHTER_V1 Wert des Menschen fehlt -> wir None (nie senden)')
            open(rz_, 'w').write('{kaputt')
            ck(m.zustand()['evcc_rahmen']['evcc_rahmen']['wir'] is None, 'RAHMEN_WAECHTER_V1 Zustand unlesbar -> wir None')
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}, 'wir_seit': 5.0}}, open(rz_, 'w'))
            m.zustand_schreiben()
            zf_ = json.load(open(m._pfad('zustand.json')))
            ck('url' not in zf_['evcc_rahmen']['evcc_rahmen'] and '192.0.2.77' not in json.dumps(zf_), 'RAHMEN_WAECHTER_V1 ADRESSE_RAUS: zustand.json ohne Adresse')
            wp_ = os.path.join(m.steller_home, 'treiber', 'waechter.json')
            echt_, da_ = m.zustand, []
            for z_ in ({'geraete': {'ding_luefter': {'art': None}}}, {'geraete': {}}):   # GERAET_ANGESAGT_V1
                m._waechter_t = None
                m.zustand = lambda z_=z_: dict(z_)
                da_.append((get('/api/v1/zustand?waechter=WAERME_WAECHTER_V1')[0], os.path.exists(wp_)))
                if os.path.exists(wp_):
                    os.remove(wp_)
            m.zustand = echt_
            ck(da_ == [(200, True), (200, False)], 'GERAET_ANGESAGT_V1 auch im Haus mit nur einem Schalter meldet sich der Schutz; ohne Geraet nicht (%s)' % da_)
            m._waechter_t, m._waechter_mit = None, set()
            r_ = [m.waechter_melden('WAERME_WAECHTER_V1'), m.waechter_melden('WAERME_WAECHTER_V1', None, 'AKKU_SCHUTZ_V1'), json.load(open(wp_)).get('akku'), m.waechter_melden('WAERME_WAECHTER_V1', None, 'AKKU_SCHUTZ_V1'), m.waechter_melden('WAERME_WAECHTER_V1')]
            ck(r_ == [True, True, 'AKKU_SCHUTZ_V1', False, False], 'GERAET_ANGESAGT_V1 kommt der Akku-Schutz dazu, steht er gleich da, sonst hoechstens je 60 s (%s)' % r_)
            m._waechter_t = None
            get('/api/v1/zustand?waechter=WAERME_WAECHTER_V1&rahmen=RAHMEN_WAECHTER_V1&preis=PREIS_WAECHTER_V1')
            ck(json.load(open(wp_)).get('preis') == 'PREIS_WAECHTER_V1', 'PREISGRENZE_V1 Abfrage mit preis -> waechter.json traegt preis')
            m._waechter_t = None
            st_r = get('/api/v1/zustand?waechter=WAERME_WAECHTER_V1&rahmen=RAHMEN_WAECHTER_V1')[0]
            ck('preis' not in json.load(open(wp_)), 'PREISGRENZE_V1 Abfrage ohne preis (alte Integration) -> kein preis')
            ck(st_r == 200 and json.load(open(wp_)).get('rahmen') == 'RAHMEN_WAECHTER_V1', 'RAHMEN_WAECHTER_V1 Abfrage mit rahmen -> waechter.json traegt rahmen (nur evcc_rahmen, kein evcc_waerme)')
            m._waechter_t = None
            get('/api/v1/zustand?waechter=WAERME_WAECHTER_V1')
            ck('rahmen' not in json.load(open(wp_)), 'RAHMEN_WAECHTER_V1 Abfrage ohne rahmen (alte Integration) -> kein rahmen')
            m._waechter_t = None
            ck(m.waechter_melden('WAERME_WAECHTER_V1', 'RAHMEN_WAECHTER_V9') is True and 'rahmen' not in json.load(open(wp_)), 'RAHMEN_WAECHTER_V1 fremde Rahmen-Fassung -> kein rahmen')
            os.remove(wp_)
            m._waechter_t = None
            _AR.st = 'evcc'
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': None}}, open(rz_, 'w'))
            ck('evcc_rahmen' not in m.zustand(), 'RAHMEN_WAECHTER_V1 Steller evcc, nichts von uns -> kein Feld (byte-gleich)')
            ck(m._evcc_rahmen('evcc_rahmen') is False, 'RAHMEN_APP_V1 _evcc_rahmen: Steller evcc -> nein')
            _AR.st = 'eigen'
            ck(m._evcc_rahmen('evcc_rahmen') is True and m._evcc_rahmen('hausakku') is False, 'RAHMEN_APP_V1 _evcc_rahmen: Steller eigen ja, anderer Name nein')
            _AR.st = 'evcc'
            json.dump({'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 20.0}, 'wir_seit': 5.0}}, open(rz_, 'w'))
            er_ = m.zustand()['evcc_rahmen']['evcc_rahmen']
            ck(er_.get('verwaist') is True and er_['alter_s'] is None and er_['wir'] == {'residual': [2800.0, 300.0]}, 'RAHMEN_WAECHTER_V1 Steller gewechselt, unser Wert steht -> verwaist (%s)' % er_)
            m._basis_holen = lambda: (type('_K', (), {'katalog': staticmethod(lambda: {'stellwege': {}})}), None)
            ck('evcc_rahmen' not in m.zustand(), 'RAHMEN_WAECHTER_V1 ohne Stellweg evcc_rahmen im Katalog -> kein Feld')
        finally:
            m._basis_holen = bh_
            if os.path.exists(rz_):
                os.remove(rz_)
            os.environ.pop('EVCC_URL', None)
            if eu_ is not None:
                os.environ['EVCC_URL'] = eu_
        # (6) Nachbesserung nach der Zweitpruefung: M3 Ersetzen verwirft den Test, S1 Rueckzug, M2 Einstellungen am Regler, S3 Lage, S4 Ablauf
        selbsttest_v16_zp(ck, m, A, j, hs, an, kh, ort, sw_s, kd_s, et, sd, pa, po, BASIS, G_S, post, get, lesen)
        # (5) Schalter aus -> 404 bzw. Feld fehlt
        for nm_, pf_, b_ in (('STANDORT_APP', STANDORT_PFAD, {'aktion': 'ziele', 'ziele': {'optimierung': 'netz'}}), ('STELLWEG_TEST_APP', STELLWEG_TEST_PFAD, {'stellweg': 'ding_luefter'}),
                             ('ANMELDUNG', ANMELDUNG_PFAD, {'stellweg': sw_s, 'an': True})):
            globals()[nm_] = False
            try:
                st = post(pf_, b_)[0]
                stg = get(STANDORT_PFAD)[0] if nm_ == 'STANDORT_APP' else 404
            finally:
                globals()[nm_] = True
            ck(st == 404 and stg == 404, 'MOTOR_V16 Schalter %s aus -> POST %s 404' % (nm_, pf_))
        KLARTEXT_ZUSTAND = False
        try:
            g_ = m.zustand()['geraete']['ding_luefter']
        finally:
            KLARTEXT_ZUSTAND = True
        ck(not any(k_ in g_ for k_ in neu4), 'KLARTEXT_ZUSTAND_V1 Schalter aus: die vier Felder fehlen')
        ck(POST_PFADE == ('/api/v1/not_aus', '/api/v1/not_aus_aufheben', '/api/v1/scharf') and post_v16() == (STANDORT_PFAD, STELLWEG_TEST_PFAD, ANMELDUNG_PFAD, UEBERNEHMEN_PFAD, ZUGANG_PFAD, LERNEN_PFAD, NACHSEHEN_PFAD),
           'MOTOR_V16 POST_PFADE bleibt bei drei; die neuen Pfade haengen je an ihrem Schalter (V20: dazu uebernehmen; ZUGANG_APP_V1: zugang)')
        ck(app_id('Sp\u00fclmaschine K\u00fcche', set()) == 'spuelmaschine_kueche' and app_id('', set()) == 'geraet' and app_id('a', {'a'}) == 'a_2',
           'STANDORT_APP_V1 id wie der Assistent (Umlaute ae/oe/ue, leer -> geraet, belegt -> _2)')
    finally:
        if m is not None and m.server is not None:
            m.server.shutdown()
        if alt_env is not None:
            os.environ[MARKER_UMGEBUNG] = alt_env


MUTANTEN = [
    ("                if lu_:\n", "                if False:\n", 'FRIST_LUECKE_V1 der Motor rueckt nie weiter'),
    ("not sp < t < fb:   # die", "not sp < t:   # die", 'FRIST_LUECKE_V1 auch nach der Frist'),
    ("or m.get('seit') != e.get('seit') or sp is None", "or sp is None", 'FRIST_LUECKE_V1 der Kanal einer anderen Anmeldung'),
    ("            return {} if r is None or jetzt_iso(r[0]) == e.get('frist') else {'frist'", "            return {} if r is None else {'frist'", 'FRIST_LUECKE_V1 jede Runde neu'),
    (" if gem_ or p_ != an[sw].get('dauer_fuer') else d_ - da_ >= 1))", "))", 'LAUF_DAUER_V1: ohne Messung schwankt die Dauer mit dem Plan'),
    ("            if gut(f.get('dauer_min')):\n", "            if False:\n", 'LAUF_DAUER_V1: die gemessene Laufzeit des Programms zaehlt nicht'),
    ("            return (max(L) if L else None), f", "            return (min(L) if L else None), f", 'LAUF_DAUER_V1: nie gelaufen -> die kuerzere'),
    ("                if r_ == an[sw].get('regeln') and not dn_:", "                if r_ == an[sw].get('regeln'):", 'LAUF_DAUER_V1: umgewaehlt, die Dauer bleibt'),
    ("                    if dn_:\n", "                    if False:\n", 'LAUF_DAUER_V1: feste Zeit, umgewaehlt, die Dauer bleibt'),
    ("            strom = absturz and boot is not None and isinstance(a.get('boot'), str) and a['boot'] != boot", "            strom = False", 'ABSTURZ_WEITER_V1: ein Stromausfall zaehlt als Absturz der App'),
    ("(strom or sum(j - t < ABSTURZ_FRIST_S for t in um) < 2)", "(strom or True)", 'ABSTURZ_WEITER_V1: der zweite Absturz sperrt nicht'),
    ("(strom or sum(j - t < ABSTURZ_FRIST_S for t in um) < 2)", "strom", 'ABSTURZ_WEITER_V1: schon der erste Absturz sperrt'),
    ("sum(j - t < ABSTURZ_FRIST_S for t in um) < 2", "len(um) < 2", 'ABSTURZ_WEITER_V1: ein alter Absturz zaehlt mit'),
    ("and 0 <= j - t < ABSTURZ_MERKEN_S]", "and 0 <= j - t < ABSTURZ_FRIST_S]", 'ABSTURZ_OFT_V1: vergisst nach einer Stunde'),
    ("            sws = {n: {'scharf': True} if _absturz_aus(e) and not e.get('ohne_freigabe') else e", "            sws = {n: {'scharf': True} if _absturz_aus(e) else e", 'ABSTURZ_STELLEN_V1: die Frage nennt, was nie freigegeben war'),
    ("if not nz and not os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):", "if not os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):", 'ABSTURZ_STELLEN_V1: in Nur zeigen gilt ein geraeumter Marker als nie freigegeben'),
    ("Merker der Abstuerze gescheitert: %s' % str(e)[:200])\n            return False", "Merker der Abstuerze gescheitert: %s' % str(e)[:200])\n            return True", 'ABSTURZ_WEITER_V1: ohne Merker geht es ungezaehlt weiter'),
    ("            aus[d['platz']] = json.loads(json.dumps(g))", "            aus[d['platz']] = g", 'GRIFFE_HEUTE_V1: keine Kopie'),
    (" and isinstance(sch.get('griffe'), dict):\n            aus[", ":\n            aus[", 'GRIFFE_HEUTE_V1: auch ein Kontakt gilt als Griff'),
    ("                if not_aus is not None and not (wp and self._wp_not_aus_frei(A_, g, st)):", "                if (wp and wp_an is not None) or (not_aus is not None and not (wp and self._wp_not_aus_frei(A_, g, st))):", 'STELLT_ECHT_V1: angehaltene Waermepumpe fehlt'),
    ("        if st != 'ha_profil':\n            return False\n", "", 'STELLT_ECHT_V1: Not-Aus und Waermepumpe ueber evcc'),
    ("        return ist_wp(A_.geraet(g.get('id')))\n", "        return True\n", 'STELLT_ECHT_V1: Not-Aus und Schalter ohne Profil'),
    ("                if not_aus is not None and not (wp and self._wp_not_aus_frei(A_, g, st)):", "                if not_aus is not None:", 'STELLT_ECHT_V1: Not-Aus laesst die Waermepumpe ueber HA'),
    ("                    an = st == 'ha_profil' and bool(g.get('app')) and isinstance", "                    an = isinstance", 'STELLT_ECHT_V1: gesperrtes Geraet'),
    ("                if n == 'evcc_rahmen' and st != 'eigen':", "                if False:", 'STELLT_ECHT_V1: Rahmen nur mit Steller eigen'),
    ("                if st == 'eigen' and FREIGABE.get(n) and not", "                if False and not", 'STELLT_ECHT_V1: Freigabe des Managers'),
    ("            SE = weg_aus_entwurf(SE, KAT) if WEG_AUS_ENTWURF else SE\n", "", 'WEG_AUS_ENTWURF_V1: im Weg des Uebernehmens nicht gerufen'),
    ("sorted(set(G.get(p) or ()) | {'speicher'})", "['speicher']", 'WEG_AUS_ENTWURF_V1: was der Mensch sonst geaendert hat, geht verloren'),
    ("and not Z.entfernt(data, 'evcc') else None", "else None", 'EVCC_WEG_V1: die entfernte evcc-Adresse kommt wieder'),
    ("                zh_ = {k_ for L_ in hz_.values() if sorted(x_[0] for x_ in L_) == ['minus', 'plus'] for n_, k_ in L_ if n_ == 'minus'}", "                zh_ = set()", 'AKKU_RICHTUNG_V1: Laden und Entladen aus einem Wert abgelehnt'),
    ("if sorted(x_[0] for x_ in L_) == ['minus', 'plus'] for n_, k_ in L_ if n_ == 'minus'}", "for n_, k_ in L_}", 'AKKU_RICHTUNG_V1: jede Haelfte zaehlt als Paar'),
    ("                        alt_ov, b_ov, weg = self._overlay_davor(A, KAT, basis, alt_d, ov_h, ov_v)\n", "                        b_ov = self._befunde_neu(A, alt_d, None, alt_ov)[0] if alt_ov is not None else []\n", 'ZURUECK_GANZ_V1: das Overlay bleibt beim Zurueckholen'),
    ("        if not b or not isinstance(ov_v, dict):\n            return ov, b, weg", "        if True:\n            return ov, b, weg", 'ZURUECK_GANZ_V1: ein veralteter Eintrag sperrt den Weg zurueck'),
    ("                    if bef(o):\n                        weg.append(", "                    if True:\n                        weg.append(", 'ZURUECK_GANZ_V1: passt eines nicht, bleibt alles von davor weg'),
    ("        if p and n.get(p) != 1:\n            weg.append(('rollen', k)); del ro[k]", "        if False:\n            weg.append(('rollen', k)); del ro[k]", 'ZURUECK_GANZ_V1: ein Sensor ohne seinen Teil bleibt im Overlay'),
    ("        h = richtung_fest(ov_h, A.merge_app(basis, ov_h, KAT)[0], alt_d) if isinstance(ov_h, dict) else ov_h", "        h = ov_h", 'ZURUECK_GANZ_V1: der fruehere Stand dreht einen seitdem eingetragenen Sensor'),
    ("and um(heute, k) != um(frueher, k) and (f is None or", "and um(heute, k) != um(frueher, k) and (", 'ZURUECK_GANZ_V1: ein Sensor ohne Form wird gedreht'),
    ("            if k == 'speicher' or alles and k not in kw.get(p, {}):", "            if k == 'speicher' or alles:", 'ZURUECK_GANZ_V1: verdraengt, was seitdem eingetragen wurde'),
    ("{k: w for k, w in kv.items() if k != 'speicher'} if isinstance(kv, dict) else kv for p, kv in D(H, 'kennwerte')", "dict(kv) if isinstance(kv, dict) else kv for p, kv in D(H, 'kennwerte')", 'ZURUECK_GANZ_V1: der Weg der Waerme von heute bleibt an der alten Basis'),
    ("            self._basis_sichern(ad, roh, ov_vor)", "            self._basis_sichern(ad, roh)", 'ZURUECK_GANZ_V1: das Overlay von davor nicht gesichert'),
    ("                if os.path.lexists(self._ov_neben(q)):\n                    os.remove(self._ov_neben(q))\n", "", 'ZURUECK_GANZ_V1: das gesicherte Overlay bleibt liegen'),
    ("elif n_ == 'speicher' and isinstance(v_, str) and len(v_) <= 60:", "elif False:", 'VERKNUEPFT_V1: Weg der Waerme abgelehnt'),
    ("                    neu['antworten'] = dict(neu.get('antworten') or {}, **body['antworten'])", "                    pass", 'VERBRAUCH_FRAGE_V1: was der Mensch eingetragen hat, geht verloren'),
    ("                    if not isinstance(body['antworten'], dict) or len(body['antworten']) > 20:", "                    if False:", 'VERBRAUCH_FRAGE_V1: Antworten jeder Form'),
    ("alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ != 'antworten'}", "pass", 'VERBRAUCH_FRAGE_V1: die alte Antwort ueberlebt das Uebernehmen'),
    ("                self._marke_erneuern(mk)\n", "", 'UEBERNAHME_APP_V1 schon so: der Dialog haelt den Entwurf weiter fuer offen'),
    (" or k_ in (kwg_.get(p_) or ()) or ", " or ", 'KENNWERT_WEG_V1: Wert der Oberflaeche ueberlebt die Aenderung im Dialog'),
    ("if k_ in SE['ziele']}\n                if zl_:", "if k_ in SE['ziele']}\n                if False:", 'ZIEL_ENTWURF_V1: die fruehere Wahl unter Konfigurieren gilt still weiter'),
    ("        neu['ziele'] = dict(D(V, 'ziele'), **D(H, 'ziele'))   # ZIEL_ENTWURF_V1\n", "", 'ZIEL_ENTWURF_V1: der Weg zurueck verliert das Ziel von davor'),
    ("                    if rest_:\n                        alt_ov['ziele'] = rest_\n", "", 'ZIEL_ENTWURF_V1: ein Ziel, das der Entwurf nicht nennt, geht verloren'),
    ("                    heute['ziele'] = dict(heute['ziele'] if isinstance(heute.get('ziele'), dict) else {}, **zl_)\n", "", 'ZIEL_ENTWURF_V1: die Liste verschweigt die Aenderung'),
    ("lambda e_: UM.bestanden_tests(self.home, self.uhr(), e_), heute, self", "lambda e_: UM.bestanden_tests(self.home, self.uhr(), e_), None, self", 'HEUTE_GILT_V1: gegen die nackte Basis gelesen'),
    ("for k_, v_ in heute.items() if k_ != 'app_overlay'}", "for k_, v_ in heute.items()}", 'HEUTE_GILT_V1: die Marke des Overlays in der Basis'),
    ("for k_ in ('fassung', 'rollen', 'normierung') if k_ in alt_ov} if n_rv", "for k_ in ('fassung', 'rollen') if k_ in alt_ov} if n_rv", 'HEUTE_GILT_V1: die Form des getauschten Sensors fehlt'),
    ("if isinstance(v_, (int, float, str)) and not isinstance(v_, bool) or k_ == 'ruhe'", "if isinstance(v_, (int, float)) and not isinstance(v_, bool) or k_ == 'ruhe'", 'KENNWERT_WEG_V1: Kennwerte in Worten fehlen in GET standort'),
    ("E = self._stellt_roh(SJ, ab_)", "E = self._stellt_roh(SJ, None)", 'STELLJOURNAL_V1: nur die letzten Tage'),
    ("            if alt is None or alt[0] != schl:\n", "            if alt is None:\n", 'KOSTEN_V1: eine neue Datei wird neu gerechnet'),
    ("            env.update(ES_STELLT=self.lauf, ES_STELLT_NAME=name)", "            pass", 'STELLJOURNAL_V1: der Test des Motors schreibt mit'),
    ("            zeilen = [z for z in zeilen if not z.startswith('ANZEIGE ')]", "            pass", 'SCHALT_TEST_V1: Grund ohne ANZEIGE-Zeilen'),
    ("os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)\n        except OSError:\n            return None, None", "os.O_RDONLY | os.O_NONBLOCK)\n        except OSError:\n            return None, None", 'SCHALT_TEST_V1: kein Verweis im Kettenheim'),
    ("                    f.seek(st.st_size - SCHALT_TEST_LESEN_B)", "                    pass", 'SCHALT_TEST_V1: das Ende des Protokolls'),
    ("        elif t0 is not None and jetzt - t0 <= SCHALT_TEST_EIGEN_S and t0 >= int(self.gestartet):", "        elif t0 >= int(self.gestartet):", 'SCHALT_TEST_V1: eigener Test ohne Ende'),
    (" and t0 >= int(self.gestartet):   # vor dem Start", ":   # vor dem Start", 'SCHALT_TEST_V1: eigener Test vor dem Neustart der App'),
    ("rot[0] if rot[-1] == rot[0] else", "rot[0] if True else", 'SCHALT_TEST_V1: Zurueckstellen gescheitert fehlt im Grund'),
    ("            return None   # am Rechner faehrt sie keinen", "            pass", 'SCHALT_TEST_V1: am Rechner kein eigener Test'),
    ("'kein_test': bool(grund and 'KEIN TEST' in grund)", "'kein_test': False", 'SCHALT_TEST_V1: kein Test ist kein Fehlschlag'),
    ("self._schalt_rot(L0) or (SCHALT", "None or (SCHALT", 'SCHALT_TEST_V1: der Grund ist der rote Schritt'),
    ("                if self.uhr() - seit < ZURUECK_ALLE_S:\n", "                if seit:\n", 'RUECKSTELL_V1: nur ein Versuch'),
    ("        if STELLWEG_TEST_APP:   # STELLWEG_TEST_APP_V1 (V16); RUECKSTELL_V1", "        if STELLWEG_TEST_APP and self.test_prozesse:   # STELLWEG_TEST_APP_V1 (V16); RUECKSTELL_V1", 'RUECKSTELL_V1: nach dem Neustart erst, wenn jemand die Seite oeffnet'),
    ("        return sw.encode() in z and (b'--ausfuehren' in z)", "        return True", 'RUECKSTELL_V1: ein fremder Prozess mit derselben Nummer gilt als der Test'),
    ("                    if rc in (0, RUECKWEG_NIE):", "                    if rc is not None:", 'RUECKSTELL_V1: unbestaetigt gilt als zurueckgestellt'),
    ("or self.uhr()) > ZURUECK_MAX_S:", "or self.uhr()) > 1e12:", 'RUECKSTELL_V1: versucht es ewig'),
    ("        for x in L0 if zr_ in ZURUECK_SATZ else []:", "        for x in []:", 'RUECKSTELL_V1: noch nicht bestaetigt bleibt fuer immer stehen'),
    ("        if rc not in (0, 1) or (S is not None and", "        if rc not in (0, 1) or (False and", 'RUECKSTELL_V1: der Test stirbt an einer Ausnahme'),
    ("d.get('stellweg', sw) != sw:", "False:", 'RUECKSTELL_V1: die Sicherung eines anderen Geraets'),
    ("return None if isinstance(d, dict) and d.get('erledigt') else", "return", 'RUECKSTELL_V1: ein erledigter Test wird noch einmal zurueckgestellt'),
    ("                if not ist_an and (t_.get('phase') == 'laeuft' or t_.get('offen')):", "                if False:", 'RUECKSTELL_V1: Einschalten, waehrend der Test noch schreibt'),
    ("                p.terminate()\n            except OSError:\n                pass\n        t0 = time.monotonic()", "                pass\n            except OSError:\n                pass\n        t0 = time.monotonic()", 'RUECKSTELL_V1: beim Beenden der App laeuft der Test weiter'),
    ("EVCC_TEST_SKRIPT if ev_ else TEST_SKRIPT)\n                env = ", "TEST_SKRIPT)\n                env = ", 'RUECKSTELL_V1: der Rueckweg von evcc mit dem falschen Werkzeug'),
    ("return 60 * sum(x for x in ((z or {}).get('min_lauf_min'),", "return 0 * sum(x for x in ((z or {}).get('min_lauf_min'),", 'RUECKSTELL_V1: Frist ohne Mindestlauf'),
    ("(SCHALT_TEST_ABBRUCH + noch if grund and grund.startswith('Motor neu gestartet') else 'Der", "(None if grund and grund.startswith('Motor neu gestartet') else 'Der", 'SCHALT_TEST_V1: Neustart mitten im Test'),
    ("                        motor.tests_ernten()   # das Ende steht sofort da", "                        pass   # das Ende steht sofort da", 'SCHALT_TEST_V1: beim Fragen ernten'),
    ("elif SCHALT_TEST and u.path", "elif u.path", 'SCHALT_TEST_V1: Schalter aus -> 404'),
    ("d.get('evcc_rahmen') or d.get('geraete') or ak_ or wp_):", "d.get('evcc_rahmen') or ak_ or wp_):", 'GERAET_ANGESAGT_V1: im Haus mit nur einem Schalter meldet sich der Schutz nicht'),
    (" and mit_ <= getattr(self, '_waechter_mit', set()):", ":", 'GERAET_ANGESAGT_V1: der Akku-Schutz kommt bis zu einer Minute spaeter an'),
    ("if not wir and isinstance(zw_.get('angesagt'), dict):", "if False:", 'START_ANGESAGT_V1: der angesagte Start kommt nicht an'),
    ("if ANMELDUNG and not self.stop.is_set() and self.uhr() < self.wach_bis:", "if False:", 'GLEICH_V1: erst zur naechsten Runde'),
    ("if ANMELDUNG and not self.stop.is_set() and self.uhr() < self.wach_bis:", "if True:", 'GLEICH_V1: schaut immer jede Sekunde'),
    ("                    self._nachsehen(neu)   # GLEICH_V1", "                    pass   # GLEICH_V1", 'GLEICH_V1: nach der Anmeldung kein zweiter Blick'),
    ("                self._erkannt_merken([name], t)", "                self.erkannt_sperre[name] = t", 'ERKANNT_BLEIBT_V1: die Abmeldung ueberlebt den Neustart nicht'),
    (" and er_[sw] > self.erkannt_sperre.get(sw, float('-inf'))]", "]", 'GLEICH_V1: Abmelden im letzten Augenblick verliert'),
    ("if 0 <= t - self.nachsehen_um.get(sw, float('-inf')) < NACHSEHEN_ABSTAND_S:", "if False:", 'GLEICH_V1: ohne Abstand'),
    ("!= 'fernstart' or not isinstance(s_.get('status'), dict)", "== 'x' or not isinstance(s_.get('status'), dict)", 'GLEICH_V1: horcht auch ohne Fernstart'),
    (" and self._fs_lief_echt(sw):   # FS_ECHT_V1", ":   # FS_ECHT_V1", 'FS_ECHT_V1: Vorbehalt weg, ohne dass es lief'),
    ("                            s_.pop('offen')\n", "                            pass\n", 'FS_ECHT_V1: Vorbehalt bleibt nach dem echten Start'),
    ("if offen_ and e['phase'] == 'bestanden':", "if offen_:", 'WIRKUNG_OFFEN_V1: auch am gescheiterten Test'),
    ("e['offen'] = offen_[0]", "pass", 'WIRKUNG_OFFEN_V1: der Vorbehalt kommt nicht an'),
    ("            if t_:\n                d['schalt_tests'] = t_", "            if False:\n                d['schalt_tests'] = t_", 'SCHALT_TEST_V1: im Zustand'),
    ("                if e['phase'] == 'keiner' and b_['gilt_bis']:", "                if False:", 'BESTANDEN_GILT_V1: geltender Test ohne Schritte'),
    ("            if nur is not None and sw != nur:", "            if False:", 'SCHALT_TEST_V1: nur der gefragte Stellweg'),
    ("                and os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):   # wie marker", "                and os.path.lexists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')):   # wie marker", 'RAHMEN_STELLT_V1: toter Verweis zaehlt nicht'),
    ("        if RAHMEN_STELLT and isinstance(sws, dict) and n not in sws and self._evcc_rahmen(n) \\\n", "        if False and isinstance(sws, dict) and n not in sws and self._evcc_rahmen(n) \\\n", 'RAHMEN_STELLT_V1: Marker zaehlt als scharf'),
    ("isinstance(sws, dict) and n not in sws and self._evcc_rahmen(n)", "isinstance(sws, dict) and self._evcc_rahmen(n)", 'RAHMEN_STELLT_V1: ein Eintrag von Hand gilt'),
    # SCHALTWEG_NEU_V1 (MOTOR_V33)
    ("                if neu_sw:\n", "                if False:\n", 'SCHALTWEG_NEU_V1: ein neuer Schaltweg geht nur ueber Neu konfigurieren'),
    ("if w_ not in (None, 'niemand') and s0_.get(n_) in (None, 'niemand')]", "if w_ not in (None, 'niemand')]", 'SCHALTWEG_NEU_V1: am bestehenden Schaltweg geht der Tausch'),
    ("                if len(q_) != len(set(map(str, q_))):", "                if False:", 'SCHALTWEG_NEU_V1: dieselbe Entity hinter einer Form'),
    # GERAETE_ZUSTAND_V1 / GERAETE_SCHARF_V1 (MOTOR_V13): je Regel kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("**({'akku': WMELDE_AKKU} if AKKU_BASIS_ZUSTAND and akku_ == WMELDE_AKKU else {})", "**({'akku': WMELDE_AKKU} if AKKU_BASIS_ZUSTAND else {})", 'AKKU_WAECHTER_V1: akku nur mit der Meldung der Integration'),
    ("        r = {x: _akku_wert(b.get(x)) for x in ents if x in b}", "        r = {x: _akku_wert(b.get(x)) for x in b}", 'AKKU_BASIS_ZUSTAND_V1: nur die Entities des Geraets'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if e.get('art') in ('akku', 'wp'):   # AKKU_BASIS_ZUSTAND_V1", 'STROMHEIZUNG_V1: Thermostat traegt basis'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if False:   # AKKU_BASIS_ZUSTAND_V1", 'AKKU_BASIS_ZUSTAND_V1: Akku-Geraet traegt basis je Entity'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if e.get('art') == 'akku':   # AKKU_BASIS_ZUSTAND_V1", 'WP_WAECHTER_V1: Waermepumpe ueber Griffe traegt basis je Entity'),
    ("wp_ == WMELDE_WP and modus_ == WMELDE_MODUS else {}", "modus_ == WMELDE_MODUS else {}", 'GRIFF_MODUS_V1: modus nur mit wp'),
    ("wp_ == WMELDE_WP and modus_ == WMELDE_MODUS else {}", "wp_ == WMELDE_WP else {}", 'GRIFF_MODUS_V1: modus nur mit der eigenen Fassung'),
    ("        ents = ents + [x + '@modus' for x in ents if x.split('.', 1)[0] in ('climate', 'water_heater')]", "        ents = ents + [x + '@modus' for x in ents]", 'GRIFF_MODUS_V1: Betriebsart nur an climate und water_heater'),
    ("if isinstance(x_, str) and x_ in (e.get('entities') or [])]\n                if GERAETE_FOLGE", "if isinstance(x_, str)]\n                if GERAETE_FOLGE", 'KNOPF_V1: nur der eigene Knopf'),
    ("        ents = ents + [x + '@modus' for x in ents if x.split('.', 1)[0] in ('climate', 'water_heater')]", "        ents = list(ents)", 'GRIFF_MODUS_V1: Grundwert der Betriebsart im Zustand'),
    ("**({'wp': WMELDE_WP} if AKKU_BASIS_ZUSTAND and wp_ == WMELDE_WP else {})", "**({'wp': WMELDE_WP} if AKKU_BASIS_ZUSTAND else {})", 'WP_WAECHTER_V1: wp nur mit der Meldung der Integration'),
    ("    if isinstance(x, str) and 1 <= len(x) <= 255 and not any(ord(c) < 32 or ord(c) == 127 for c in x):", "    if isinstance(x, str):", 'AKKU_BASIS_ZUSTAND_V1: Text ohne Steuerzeichen'),
    ("d.get('fassung') == 'AKKU_BASIS_V1' and isinstance(d.get('basis'), dict) else None", "isinstance(d.get('basis'), dict) and False else None", 'AKKU_BASIS_ZUSTAND_V1: Ablage akku_basis.json'),
    ("        if e.get('art') == 'leistung':   # LEISTUNG_V1", "        if False:   # LEISTUNG_V1", 'LEISTUNG_V1: Schutz stellt auf 0'),
    ("        if e.get('art') != 'zahl':\n            return None", "        if False:\n            return None", 'BASIS_ZUSTAND_V1: basis nur fuer Zahl-Geraete'),
    ("            if not (ERNEUERN_FENSTER[0] <= time.localtime(jetzt).tm_hour < ERNEUERN_FENSTER[1]):", "            if False:", 'V21: Erneuern nur im Fenster'),
    ("jetzt - best[0] < ERNEUERN_AB_TAGE * 86400 and not", "jetzt - best[0] < 0 and not", 'V21: Erneuern erst ab 21 Tagen'),
    ("                if vorher is not None and jetzt - vorher < ERNEUERN_ABSTAND_S:\n                    continue", "                if False:\n                    continue", 'V21: hoechstens ein Versuch je Stunde'),
    ("                if not (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True):\n                    continue", "                if False:\n                    continue", 'V21: Erneuern nur scharfe Geraete'),
    ("            if os.path.realpath(self.steller_home) == os.path.realpath(self.home):\n                return None\n            jetzt", "            if False:\n                return None\n            jetzt", 'V21: Erneuern nur in der App'),
    ("            if not_aus_lesen(self.ort) is not None or any(p.poll() is None", "            if any(p.poll() is None", 'V21: Erneuern nie bei Not-Aus'),
    ("            erneuern = ERNEUERN_APP and body.get('erneuern') is True and ist_scharf", "            erneuern = ERNEUERN_APP and ist_scharf", 'V21: erneuern nur auf Wunsch'),
    ("] + (['--erneuern'] if erneuern else [])", "]", 'V21: --erneuern an das Werkzeug'),
    ("        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))", "        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK)", 'BASIS_ZUSTAND_V1: basis.json nie ueber einen Verweis'),
    ("                ist_an = isinstance(e, dict) and e.get('scharf') is True\n", "                pass\n", 'Geraet an nur mit Eintrag true (opt-in)'),
    ("            if name not in mit and name not in gopt and not waise:", "            if name not in mit and not waise:", 'POST scharf nimmt Geraete-Stellwege an'),
    ("                           'stellt_hier': dict(k['stellt_hier']) if isinstance(k, dict) and isinstance(k.get('stellt_hier'), dict) else {},   # RUECKZUG_V1, STELLT_HIER_ALT_V1", "                           'stellt_hier': dict(k['stellt_hier']) if alter is not None and alter <= GERAET_KANAL_ALT_S and isinstance(k, dict) and isinstance(k.get('stellt_hier'), dict) else {},   # RUECKZUG_V1, STELLT_HIER_ALT_V1", 'STELLT_HIER_ALT_V1: stellt_hier auch aus altem Kanal'),
    ("                           'stellt_hier': dict(k['stellt_hier']) if isinstance(k, dict) and isinstance(k.get('stellt_hier'), dict) else {},   # RUECKZUG_V1, STELLT_HIER_ALT_V1", "                           'stellt_hier': dict(k['stellt_hier']) if isinstance(k, dict) and k.get('stellt_hier') is not None else {},   # RUECKZUG_V1, STELLT_HIER_ALT_V1", 'stellt_hier nur als Objekt'),
    ("    if not isinstance(k, dict) or alter is None or not -60 <= alter <= GERAET_KANAL_ALT_S or", "    if not isinstance(k, dict) or alter is None or", 'alter Kanal ist Fehler'),
    ("            if g_:\n                d['geraete'] = g_", "            if True:\n                d['geraete'] = g_", 'ohne Geraete kein Feld (byte-gleich V12)'),
    ("                neu = [n for n in namen if (sws.get(n) or {}).get('scharf', n not in gopt) is True]", "                neu = [n for n in namen if (sws.get(n) or {}).get('scharf', True) is True]", 'Absturz-Regel nur fuer Eintrag true'),
    ("    a, sc = f.get('art'), f.get('schritt')\n    return {'art': str(a)[:40] if isinstance(a, str) else None, 'schritt': sc if isinstance(sc, int) and not isinstance(sc, bool) else None}",
     "    a, sc = f.get('art'), f.get('schritt')\n    return {'art': str(a)[:40] if isinstance(a, str) else None, 'schritt': sc}", 'V14: Schritt nur ganze Zahl'),
    ("    if not isinstance(f, dict):\n        return None\n    a, sc", "    if not f:\n        return None\n    a, sc", 'V14: folge nur ein Objekt'),
    ("    if not isinstance(m, dict) or not isinstance(m.get('text'), str) or not m['text'].strip():", "    if not isinstance(m, dict):", 'V14: meldung nur mit Text'),
    ("    um = m.get('um', m.get('zeit'))", "    um = m.get('um')", 'V14: Zeit der Meldung auch aus zeit'),
    ("    return {'text': m['text'][:MELDUNG_TEXT_MAX],", "    return {'text': m['text'],", 'V14: Text gekuerzt'),
    ("out[sw].update(profil=e.get('profil') if isinstance(e.get('profil'), str) else None, folge=", "out[sw].update(profil=None, folge=", 'V14: profil aus dem Geraet'),
    ("            if not isinstance(e, str) or not re.match(r'^[a-z_]+\\.[a-z0-9_]+$', e):\n                return None", "            if not isinstance(e, str):\n                return None", 'V14: Platzhalter nur einzelne Entity'),
    ("                k = next((k for k in K if m == '$kontakt' or k.get('id') == m[9:]), None)", "                k = K[0] if K else None", 'V14: $kontakt:<id> den genannten Kontakt'),
    # PROBE_V1 (MOTOR_V15)
    ("                if (u.path not in POST_PFADE and not (PROBE and u.path == PROBE_PFAD) and u.path not in post_v16()) or u.query:", "                if (u.path not in POST_PFADE and not (u.path == PROBE_PFAD) and u.path not in post_v16()) or u.query:", 'V15: PROBE = False -> 404'),
    ("            if not (isinstance(sws, dict) and isinstance(sws.get(name), dict) and sws[name].get('scharf') is True):\n                return 409", "            if False:\n                return 409", 'V15: Probe nur scharf'),
    ("            if na is not None and (art != 'wp' or na.get('art') == NUR_ZEIGEN):", "            if na is not None and False:", 'V15: Not-Aus 409 (ausser WP)'),
    ("FREIGABE.get(n) and not alles and not", "FREIGABE.get(n) and not", 'NUR_ZEIGEN_V1: die Frage verschweigt, was seine Freigabe geraeumt hat'),
    ("                if nz:   # ABSTURZ_STELLEN_V1", "                if False:", 'ABSTURZ_STELLEN_V1: nach Ab jetzt stellen bleibt alles aus'),
    ("                if nz:   # ABSTURZ_STELLEN_V1", "                if True:", 'ABSTURZ_STELLEN_V1: auch der gewoehnliche Not-Aus hebt die Sperre auf'),
    ("sorted(x for x, e in sws.items() if _absturz_aus(e))", "sorted(x for x, e in sws.items())", 'ABSTURZ_STELLEN_V1: auch von Hand Ausgeschaltetes'),
    ("grund = 'ein Schalt-Test ist noch offen' if t_.get('phase') == 'laeuft' or t_.get('offen') else (self", "grund = '' if False else (self", 'ABSTURZ_STELLEN_V1: neben dem Schalt-Test'),
    ("(self.an_pruefen(n, sws[n])[1] or self._geprueft_frei(n))", "''", 'ABSTURZ_STELLEN_V1: ohne die Pruefung'),
    ("            if n in gopt:   # GERAETE_SCHARF_V1\n                sws[n] = {", "            if False:\n                sws[n] = {", 'ABSTURZ_STELLEN_V1: das Geraet ohne Eintrag'),
    ("        if nz and sws:   # ABSTURZ_STELLEN_V1", "        if False:   #", 'ABSTURZ_STELLEN_V1: die Frage verschweigt es'),
    ("            if na is not None and (art != 'wp' or na.get('art') == NUR_ZEIGEN):", "            if na is not None and art != 'wp':", 'NUR_ZEIGEN_V1: die Probe startet die WP trotzdem'),
    ("not 1 <= dauer <= PROBE_DAUER_MAX_MIN:", "not 1 <= dauer:", 'V15: dauer_min hoechstens 60'),
    ("not isinstance(stufe, int) or isinstance(stufe, bool) or not 1 <= stufe <= nk):", "not isinstance(stufe, int) or isinstance(stufe, bool) or not 1 <= stufe):", 'V15: stufe hoechstens Kontakte'),
    ("                                      or not 1 <= abs(delta) <= PROBE_DELTA_MAX):", "                                      or not 1 <= abs(delta)):", 'V15: |delta| hoechstens 50'),
    ("            if not isinstance(trotz, bool):\n                return 400", "            if False:\n                return 400", 'V15: trotz_sperre Bool'),
    ("'delta': (PROBE_DELTA_VORGABE if delta is None else delta) if art == 'zahl' else None", "'delta': delta if art == 'zahl' else None", 'V15: delta Vorgabe 10'),
    ("'stufe': (nk if stufe is None else stufe) if art == 'schalter' else None", "'stufe': stufe if art == 'schalter' else None", 'V15: stufe Vorgabe alle'),
    ("'bis': jetzt_iso(t + 60 * dauer)", "'bis': jetzt_iso(t + 60 * PROBE_DAUER_MAX_MIN)", 'V15: bis = seit + dauer'),
    ("                alt.pop(name)\n", "                pass\n", 'V15: ende loescht den Eintrag'),
    ("        return 'wp' if z.get('art') == 'speicher' and z.get('regel') in PROBE_WP_REGELN else None", "        return 'wp'", 'V15: WP nur mit bekannter Regel'),
    ("    return sch.get('art') if sch.get('art') in ('schalter', 'zahl') else None", "    return sch.get('art')", 'V15: Empfehlung kennt keine Probe'),
    ("        return v if isinstance(v, bool) else None\n    return {'start'", "        return v\n    return {'start'", 'V15: formel nur Bool'),
    ("'stop': b_(f.get('stop', f.get('stopp')))", "'stop': b_(f.get('stop'))", 'V15: formel stopp als stop'),
    ("next((v[x] for x in ('wert', 'an', 'ergebnis') if x in v), None)\n        elif isinstance(v, (list, tuple)) and v:\n            v = v[0]\n        return v if isinstance(v, bool) else None\n    return",
     "next((v[x] for x in ('wert', 'an', 'ergebnis') if x in v), None)\n        return v if isinstance(v, bool) else None\n    return", 'V15: formel als Liste'),
    ("else self._satz_modul().satz(g)\n            json.dumps(r)", "else self._satz_modul().satz(g)", 'V15: satz nur als JSON'),
    ("g = A_.geraet(gid); w = satz_werte(k)", "g = A_.geraet(gid); w = {}", 'SATZ_WERT_V1: der Satz nennt immer die Vorgabe'),
    ("for e, x in w.items() if isinstance(e, str) and isinstance(x, dict))", "for e, x in w.items())", 'SATZ_WERT_V1: auch ein krummes Feld'),
    ("        if h_ is not None and h_['kann'] is False:", "        if False:", 'WP_STEHT_V1: wo es nicht geht, zeigt sie trotzdem angehalten'),
    ("            if not sp:\n                f_ = ", "            if False:\n                f_ = ", 'WP_STEHT_V1: ohne Griff sperren angeblich anhaltbar'),
    ("            if st == 'evcc':\n                return nein(", "            if False:\n                return nein(", 'WP_STEHT_V1: ueber evcc angeblich anhaltbar'),
    ("                if str(k.get('status')).startswith('OK: steht auf gesperrt'):", "                if False:", 'WP_STEHT_V1: schon von Hand aus gilt als nicht angehalten'),
    ("                elif 'nur mit dem Waechter' in str(", "                elif 'nie' == str(", 'WP_STEHT_V1: fehlender Schutz ohne Grund'),
    ("<= self.uhr() - dt.datetime.fromisoformat(str(k.get('stand'))).timestamp() <= 600", "<= 0", 'WP_STEHT_V1: ein alter Kanal gilt als frisch'),
    ("'kanal': k.get('probe') if isinstance(k, dict) and isinstance(k.get('probe'), dict) else None}", "'kanal': None}", 'V15: probe.kanal aus dem Kanal'),
    ("                    out[sw].update(soll=dict(k['soll']) if isinstance(k, dict) and isinstance(k.get('soll'), dict) else None,", "                    out[sw].update(soll=None,", 'V15 Nachtrag: soll aus dem Kanal'),
    ("                    out[sw].update(soll=dict(k['soll']) if isinstance(k, dict) and isinstance(k.get('soll'), dict) else None,", "                    out[sw].update(soll=k.get('soll') if isinstance(k, dict) else None,", 'V15 Nachtrag: soll nur als Objekt'),
    ("            if w_ not in sys.path:   # PROBE_V1 (ZP KANN 8)", "            if True:   # PROBE_V1 (ZP KANN 8)", 'V15 ZP KANN 8: sys.path nur einmal'),
    ("        sws = d.get('stellwege') if isinstance(d, dict) and d.get('fassung') == PROBE_FASSUNG else None", "        sws = d.get('stellwege') if isinstance(d, dict) else None", 'V15: probe.json nur eigene Fassung'),
    # MOTOR_V16 (BAU2B_V1 par. 7: nur schreibende Stellen -- Overlay-Schreiben, scharf bei Ersetzen/Entfernen, Anmeldung, Test-Start) und die Gleich-Probe
    ("            if bef:\n                return 400, {'ok': False, 'befunde': bef[:20]", "            if False:\n                return 400, {'ok': False, 'befunde': bef[:20]", 'V16: neuer Befund -> nichts geschrieben'),
    ("        vorher = set(self._pruefe(basis))\n", "        vorher = set(self._pruefe(basis)) | set(self._pruefe(m_neu))\n", 'V16: Befund von pruefe() am Ergebnis zaehlt'),
    ("            vorher |= set(str(x) for x in b_alt) | set(self._pruefe(m_alt))", "            vorher |= set(str(x) for x in b_alt) | set(self._pruefe(m_alt)) | set(str(x) for x in A.merge_app(basis, neu)[1])", 'V16: Befund von merge_app zaehlt'),
    ("                if (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True)):", "                if False:", 'V16: Ersetzen/Entfernen nur nicht scharf'),
    ("                if (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True)):", "                if gid in overlay_ids(neu) and ((isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True)):", 'V16: scharf-Datei unlesbar = scharf'),
    ("            if g_:\n                return 409, {'ok': False, 'grund': '%s -- nicht \\u00fcberschrieben", "            if False:\n                return 409, {'ok': False, 'grund': '%s -- nicht \\u00fcberschrieben", 'V16: Overlay unlesbar -> nie still ersetzt'),
    ("                    if gid in basis_ids and not an_:\n                        return 400", "                    if False:\n                        return 400", 'V16: nie eine id der Basis'),
    ("                    if body.get('an') is True and not an_:", "                    if False:", 'V37: an ein verschwundenes Geraet -> nie still ein neues'),
    ("                    if an_ and A.geraet_erweiterbar(da_):", "                    if False:", 'V37: nur an Geraete, nie an das Haus'),
    ("                    hat_ = an_ and isinstance(da_.get('geraet'), dict)", "                    hat_ = False", 'V37: ein scharfes Geraet der Basis wird nie ersetzt'),
    ("**({'an': True} if an_ else {}))", "**({'an': True} if body.get('an') is True else {}))", 'V37: Werte aendern loest nie vom Ding'),
    ("                    if block_md5(da_g) != body['vorher']:", "                    if False:", 'V41: der zweite offene Assistent ersetzt nie still'),
    (", da_.get('geraet') if hat_ else None)", ", None)", 'V41: auch ein Geraet, das die Basis steuert, hatte schon einen Block'),
    ("    while len(w) > 1 and w[-1] in ('w', 'leistung', 'power', 'watt', 'verbrauch'):", "    while False:", 'V41: der Name nennt keine Messgroesse'),
    ("                    if gid in basis_ids and not (GERAET_AN and gid in overlay_ids(neu)):", "                    if gid in basis_ids:", 'V37: was drangehaengt ist, laesst sich loesen'),
    ("'app': app_, 'basis'", "'app': False, 'basis'", 'V37: schon gesteuert steht dran'),
    ("            schutz_atomar(os.path.join(ad, 'anlage.json'), merged)", "            pass", 'V16: anlage.json = merge_app(Basis, Overlay)'),
    ("                for x_ in sorted(f_ for f_ in os.listdir(sd) if f_.startswith('anlage_app_') and f_.endswith('.json'))[:-SICHERUNG_APP_N]:", "                for x_ in []:", 'V16: Sicherung hoechstens 10'),
    ("            if re.match(r'^[A-Za-z0-9_.+-]+_%s_(?:bericht\\.json|bericht\\.txt|sicherung\\.json)\\Z' % re.escape(sw), f_):", "            if False:", 'V16: Berichte eines entfernten Geraets in die Sicherung (T4)'),
    ("            if z_.get('modus') != 'start_planen' and not (ERKANNT and z_.get('modus') == 'fernstart'):", "            if False:", 'V16: Anmeldung nur start_planen'),
    ("                if tf is None or not t < tf <= t + ANMELDUNG_MAX_H * 3600:", "                if tf is None:", 'V16: fertig_bis in der Zukunft, hoechstens 48 h'),
    ("        return st >= seit\n", "        return True\n", 'V16: fertig eines frueheren Laufs loescht nicht'),
    ("    return sd is not None and sd >= seit + ANMELDUNG_FERTIG_NACH_S", "    return sd is not None", 'V16: fertig ohne start erst nach 120 s'),
    ("            if sws is None or (ist_scharf and not erneuern):", "            if False:", 'V16: Test-Start nur nicht scharf'),
    ("            if not_aus_lesen(self.ort) is not None:\n                return 409, {'ok': False, 'grund': 'Not-Aus aktiv -- kein Stellweg-Test'}", "            if False:\n                return 409, {'ok': False, 'grund': 'Not-Aus aktiv -- kein Stellweg-Test'}", 'V16: Test-Start nicht im Not-Aus'),
    ("            if any(p.poll() is None for p in self.test_prozesse.values()) or any(x.get('phase') == 'laeuft' for x in self._tests().values()):", "            if False:", 'V16: ein Test zur Zeit'),
    ("                if os.path.islink(teil) or (os.path.exists(teil) and not os.path.isdir(teil)):", "                if False:", 'V16: Kettenheim nie ueber einen Verweis'),
    ("        if os.path.realpath(self.steller_home) == os.path.realpath(self.home):\n            return 409", "        if False:\n            return 409", 'V16: Test ueber den Motor nur in der App'),
    ("NICHT_ANGEKOMMEN = ('FEHLER: Schreiben: ', 'FEHLER: Zuruecklesen: ')", "NICHT_ANGEKOMMEN = ('FEHLER: Schreiben: ',)", 'NICHT_ANGEKOMMEN_V1: Auswahl steht noch wie vorher, Satz sagt Angehalten'),
    ("'FEHLER: Schreiben: kam nicht an' if nicht_an else ", "", 'NICHT_ANGEKOMMEN_V1: Satz zeigt immer das Gewollte'),
    ("(sw_an.get('scharf') is False if isinstance(sw_an, dict) else sw in nm_)", "(isinstance(sw_an, dict) and sw_an.get('scharf') is False)", 'AUTOMATIK_AUS_V1: nie eingeschaltet sagt weiter Nicht angemeldet'),
    ("(sw_an.get('scharf') is False if isinstance(sw_an, dict) else sw in nm_)", "True", 'AUTOMATIK_AUS_V1: auch eingeschaltet Automatik aus'),
    ("hs_alter is None and jetzt - self.gestartet <= START_FRIST_S:", "False:", 'STARTET_GERADE_V1: gleich nach dem Start ein Fehler'),
    ("hs_alter is None and jetzt - self.gestartet <= START_FRIST_S:", "hs_alter is None:", 'STARTET_GERADE_V1: startet fuer immer'),
    ("                    if wa_ and out[sw]['grund_klartext'] is None:", "                    if False:", 'WARTET_KLAR_V1: vor dem ersten Lauf ohne Satz'),
    ("AUTOMATIK_AUS_TEXT if aus_ else (plan_lage_lesen(self.home, jetzt) or WARTET_PLAN)", "(plan_lage_lesen(self.home, jetzt) or WARTET_PLAN)", 'WARTET_KLAR_V1: wartet auf den Plan, obwohl die Automatik aus ist'),
    ("(plan_lage_lesen(self.home, jetzt) or WARTET_PLAN)", "WARTET_PLAN", 'WARTET_KLAR_V1: ohne die Uhrzeit der App'),
    ("str(k.get('status')).startswith(('OK', 'SCHATTEN')) and not k.get('probe') and", "", 'AUTOMATIK_AUS_V1: verdeckt Fehler und Probe'),
    ("str(k.get('status')).startswith(('OK', 'SCHATTEN')) and not k.get('probe') and", "str(k.get('status')) == 'OK' and not k.get('probe') and", 'AUTOMATIK_AUS_V1: der Treiber schreibt nie nur OK, der Satz kommt am echten Geraet nie'),
    ("str(k.get('status')).startswith(('OK', 'SCHATTEN')) and not k.get('probe') and", "str(k.get('status')).startswith('OK') and not k.get('probe') and", 'AUTOMATIK_AUS_V1: steht das Geraet anders als geplant, bleibt der Grund der Regel'),
    ("out[sw].update(grund_klartext=self.geraet_klartext(", "out[sw].update(stufe=9, grund_klartext=self.geraet_klartext(", 'V16: Gleich-Probe -- die neuen Felder aendern keine alten'),
    ("                if (u.path not in POST_PFADE and not (PROBE and u.path == PROBE_PFAD) and u.path not in post_v16()) or u.query:", "                if (u.path not in POST_PFADE and not (PROBE and u.path == PROBE_PFAD) and u.path not in (STANDORT_PFAD, STELLWEG_TEST_PFAD, ANMELDUNG_PFAD)) or u.query:", 'V16: Schalter aus -> 404'),
    ("        return {'modus': z_.get('modus') if isinstance(z_.get('modus'), str) else None, 'normal': s_.get('normal') if isinstance(s_.get('normal'), str) else None}", "        return {'modus': None, 'normal': s_.get('normal') if isinstance(s_.get('normal'), str) else None}", 'V16: modus aus ziel.modus'),
    ("        return {'modus': z_.get('modus') if isinstance(z_.get('modus'), str) else None, 'normal': s_.get('normal') if isinstance(s_.get('normal'), str) else None}", "        return {'modus': z_.get('modus') if isinstance(z_.get('modus'), str) else None, 'normal': None}", 'V16: normal aus schalten.normal'),
    # MOTOR_V16 Nachbesserung ZP: ERSETZEN_TEST_V1, ENTFERNEN_RUECKZUG_V1, EINSTELLUNG_ROLLE_V1, STANDORT_LAGE_ZUSTAND_V1, ANMELDUNG_ABLAUF_V1
    ("            if aktion == 'geraet_uebernehmen' and ersetzt and ERSETZEN_TEST and not bleibt:", "            if False:", 'ZP M3: Ersetzen verwirft die Berichte des Tests'),
    ("PLAN_FELDER = ('name', 'rang', 'woraus')", "PLAN_FELDER = ('name', 'rang', 'woraus', 'schalten')", 'TEST_BLEIBT_V1: ein anderer Schalter braucht einen neuen Test'),
    ("PLAN_ZIEL = ('fertig_bis', ", "PLAN_ZIEL = ('modus', 'fertig_bis', ", 'TEST_BLEIBT_V1: ein anderer Modus braucht einen neuen Test'),
    ("PLAN_ZIEL = ('fertig_bis', ", "PLAN_ZIEL = (", 'TEST_BLEIBT_V1: die Uhrzeit nimmt den Test nicht weg'),
    ("PLAN_ZIEL = ('fertig_bis', 'fertig_regeln', ", "PLAN_ZIEL = ('fertig_bis', ", 'TEST_BLEIBT_V1: die Uhrzeit je Tageszeit nimmt den Test nicht weg'),
    ("    return block_md5(ohne(a)) == block_md5(ohne(b))", "    return block_md5(a) == block_md5(b)", 'TEST_BLEIBT_V1: der Rang nimmt den Test nicht weg'),
    ("                bleibt = TEST_BLEIBT and ersetzt", "                bleibt = False and ersetzt", 'TEST_BLEIBT_V1: der Test gilt weiter'),
    ("            if Z.quelle(konfig, data, 'schreiber') is None:", "            if False:", 'V41: ein fremdes Haus plant nach dem Uebernehmen'),
    ("            if Z.quelle(konfig, data, 'schreiber') is None:", "            if True:", 'V41: eine leere Liste bleibt leer'),
    ("            if Z.quelle(konfig, data, 'evcc') is None:", "            if True:", 'V41: eine eingetragene evcc-Adresse bleibt'),
    ("                aus['fuehrt'] = not schreiben or Z", "                aus['fuehrt'] = Z", 'V41: zeigen schreibt nie'),
    ("                if zg_['fuehrt'] or zg_['evcc']:", "                if False:", 'V41: ein schon uebernommenes Haus bekommt es nachgeholt'),
    ("        if UEBERNAHME_APP and pfad != '/api/v1/not_aus' and self._am_pruefstandort():", "        if False:", 'V20: am Pruefstandort nur Uebernehmen'),
    ("        if self._am_pruefstandort():\n            return {'anzeige': None", "        if False:\n            return {'anzeige': None", 'V34: der Pruefstandort hat kein Anzeige-Modell'),
    ("            return {'anzeige': AZ.bilden(b[0]), 'grund': None}", "            return {'anzeige': AZ.bilden(self.basis[0]) if self.basis_stand is None else {}, 'grund': None}", 'V34: das Modell des Standorts, nicht leer'),
    ("str(x)[:120]), 'fehler': True}", "str(x)[:120])}", 'V34: ein Fehler am Modell heisst fehler'),
    ("for x_ in ('paar', 'summe')):", "for x_ in ()):", 'V34: paar und summe sind Listen'),
    ("elif ANZEIGE_APP and u.path == ANZEIGE_PFAD:", "elif u.path == ANZEIGE_PFAD:", 'V34: Schalter aus -> 404'),
    ("elif PV_VORSCHAU and u.path == PV_VORSCHAU_PFAD:", "elif u.path == PV_VORSCHAU_PFAD:", 'V38: Schalter aus -> 404'),
    ("if len(c['abrufe']) + len(offen) > PV_VORSCHAU_MAX:", "if False:", 'V38: Grenze der Abrufe'),
    ("offen = sorted(set(U.values()) - set(c['om']))", "offen = sorted(set(U.values()))", 'V38: Antworten werden behalten'),
    ("elif BOERSE_ANZEIGE and u.path == BOERSE_PFAD:", "elif u.path == BOERSE_PFAD:", 'V36: Schalter aus -> 404'),
    ("< (BOERSE_NOCHMAL_S if b['grund'] else BOERSE_GUT_S) or", "< 0 or", 'V36: der Dienst wird nicht je Anfrage gefragt'),
    (r"(hier liest der Rechner seine Zug\u00e4nge selbst)'}" "\n        g_r = self._rechner_da()\n", r"(hier liest der Rechner seine Zug\u00e4nge selbst)'}" "\n        g_r = None\n", 'V20: Zugaenge mit Rechner verweigert'),
    ("        g_r = self._rechner_da()\n        if g_r:\n            return 409, {'ok': False, 'grund': 'der Standort geh" r"\u00f6rt dem Rechner (%s) -- dort", "        g_r = None\n        if g_r:\n            return 409, {'ok': False, 'grund': 'der Standort geh" r"\u00f6rt dem Rechner (%s) -- dort", 'V20: Uebernehmen mit Rechner verweigert'),
    ("            if aktion != 'zeigen' and scharf_:", "            if False:", 'V20: nie bei scharfem Stellweg'),
    ("            if bef:\n                return 400, dict(aw, ok=False, befund=", "            if False:\n                return 400, dict(aw, ok=False, befund=", 'V20: Befund am Ergebnis -> nichts geschrieben'),
    ("            if aktion == 'zeigen':\n                return 200, dict(aw, ok=True, geschrieben=False, nur_zeigen=", "            if False:\n                return 200, dict(aw, ok=True, geschrieben=False, nur_zeigen=", 'V20: zeigen schreibt nie'),
    ("            self._basis_sichern(ad, roh, ov_vor)\n            vorher = {}", "            vorher = {}", 'V20: Sicherung vor dem Uebernehmen'),
    ("            if (name, st) not in UM.bestanden_tests(self.home, self.uhr(), UM.stellen_entities(A.standort())):", "            if False:", 'GEPRUEFT_AN_V1: der Test eines anderen Geraets zaehlt nicht'),
    ("            ns.pop(name, None)\n", "", 'GEPRUEFT_AN_V1: die Sperre faellt'),
    ("in ('bestanden', 'kann nicht'):\n            break", "in ():\n            break", 'AKKU_EVCC_APP_V1: Versuche zaehlen erst seit dem letzten Erfolg'),
    ("            if UEBERNAHME_APP and getattr(self, 'neustart_noetig', False):   # ZP 20a/2", "            if False:   # ZP 20a/2", 'V20: Riegel unter der Sperre von /standort'),
    ("            self.neustart_noetig = True   # ZP 20a/2: Riegel vor dem ersten Schreiben -- bis", "            pass   # ZP 20a/2: Riegel vor dem ersten Schreiben -- bis", 'V20: Riegel bis zum Neustart'),
    ("            an_ = (e_ is None or e_.get('scharf') is True) if n_ in mit else", "            an_ = (e_ is not None and e_.get('scharf') is True) if n_ in mit else", 'V20: Katalog-Stellweg ohne Eintrag gilt als an'),
    ("            if w_ in (None, 'niemand') or n_ in ns:\n                continue\n            e_ = sws", "            if w_ in (None, 'niemand'):\n                continue\n            e_ = sws", 'V20: nicht_scharf zaehlt nicht als stellend'),
    ("            except (OSError, ValueError, UnicodeDecodeError):\n                return True\n        return False", "            except (OSError, ValueError, UnicodeDecodeError):\n                return False\n        return False", 'V20: fail-closed bei unlesbarem Standort'),
    ("                if pruef_:\n                    os.remove(mk)", "                if False:\n                    os.remove(mk)", 'V20: verwerfen zum Pruefstandort nimmt die Marke'),
    ("        bytes_atomar(os.path.join(ad, BASIS_DATEI), neu_b)\n", "        pass\n", 'V20: die Basis wird geschrieben'),
    ("            self._plan_anstossen('standort %s%s' % (aktion, (' ' + gid) if gid else ''))   # PLAN_ANSTOSS_V1", "            pass", 'V17: Plan-Auftrag nach Standort'),
    ("                self._plan_anstossen('scharf %s %s' % (name, 'an' if wert else 'aus'))", "                pass", 'V17: Plan-Auftrag nach Scharf'),
    ("        if not PLAN_ANSTOSS:\n            return\n", "        if False:\n            return\n", 'V17: Schalter PLAN_ANSTOSS wirkt'),
    ("                self._plan_anstossen('anmeldung %s %s' % (name, 'an' if an else 'ab'))", "                pass", 'V18: Plan-Auftrag nach Anmeldung'),
    ("                        out[sw]['probe']['klartext'] = self.geraet_probe_klartext(out[sw]['probe']['kanal'])", "                        pass", 'V18: Klartext der Probe im Zustand'),
    ("            self._tests().pop(sw)\n            self._tests_sichern()", "            pass", 'ZP M3: Test-Phase faellt auf keiner'),
    ("                    if (self._tests().get(sw) or {}).get('phase') == 'laeuft' or (self._tests().get(sw) or {}).get('offen'):", "                    if False:", 'ZP M3: nie waehrend des eigenen Tests'),
    ("                    if g_r:\n", "                    if False:\n", 'ZP S1: Rueckzug offen -> 409'),
    ("            steht_ = self._rueckzug_namen(KAT, basis, g_alt) if aktion == 'uebernehmen' else None", "            steht_ = None", 'GERAET_PLATZ_V1: gewechselt, waehrend der eigene Wert noch steht'),
    ("                if steht_:\n                    return 409, dict(steht_, grund=steht_['grund'] % 'zur\\u00fcckholen')", "                if False:\n                    return 409", 'GERAET_PLATZ_V1: zurueckgeholt, waehrend der eigene Wert noch steht'),
    ("                  'noch_dort': self._noch_dort(KAT, basis, g_alt)}", "                  'noch_dort': []}", 'GERAET_TOT_V1: das ausgefallene Geraet verschwiegen'),
    (" if ist.get(e) in (None, '', 'unknown', 'unavailable')]\n            except", "]\n            except", 'GERAET_TOT_V1: auch ein lesbares Geraet gemeldet'),
    ("A.nur_gezeigt_aus(M_, True)", "A.nur_gezeigt_aus(M_)", 'WORT_V2: neue Woerter an die Integration von Paket 43'),
    ("e_), heute, self._evcc_bisher)", "e_), heute)", 'EVCC_WELCHER_V1: der Name kostet das laufende Haus seinen Schalt-Test'),
    ("P.steller_mit(S, kat=KAT), self._evcc_bisher)", "P.steller_mit(S, kat=KAT))", 'EVCC_WELCHER_V1: der Name nimmt dem laufenden Haus den Bericht'),
    ("('evcc_name', _evcc_name_da(A)), ", "", 'EVCC_WELCHER_V1: die Integration erfaehrt nicht, dass diese App den Namen kennt'),
    ("            for k_ in g_neu:   # GERAET_PLATZ_V1", "            for k_ in []:   # GERAET_PLATZ_V1", 'GERAET_PLATZ_V1: der Bericht des alten Geraets bleibt gueltig'),
    ("            return None if g == 'fehlt' else", "            return None if True else", 'ZP S1: Kanal unlesbar sperrt'),
    ("        if isinstance(sh, dict) and sh:", "        if False:", 'ZP S1: stellt_hier nicht leer sperrt'),
    ("                    if rb_:\n", "                    if False:\n", 'ZP M2: Einstellung am Regler -> 400'),
    ("        if ent_ is None and e_.get('nur_rolle') is not True:", "        if ent_ is None:", 'ZP M2: nur_rolle sperrt'),
    ("        if ent_ is None and e_.get('nur_rolle') is not True:", "        if e_.get('nur_rolle') is not True:", 'ZP M2: Entity sperrt'),
    (" for k_, v_ in sorted(W.items(), key=lambda kv: str(kv[0])) if v_ is not None)", " for k_, v_ in sorted(W.items(), key=lambda kv: str(kv[0])))", 'ZP M2: null geht immer'),
    ("x_.update(entity=self._einstellung_entity(A, x_['id'], e_), nur_rolle=e_.get('nur_rolle') is True)", "x_.update(entity=None, nur_rolle=False)", 'ZP M2: GET entity und nur_rolle'),
    ("'angewandt': md is not None and am == md,", "'angewandt': md is not None,", 'ZP S3: angewandt gemessen'),
    ("waise = SCHARF_WAISE and wert is False and", "waise = SCHARF_WAISE and", 'SCHARF_WAISE_V1: ein unbekanntes Geraet laesst sich einschalten'),
    ("            if L_ is not None:\n                d['standort_lage'] = L_", "            if True:\n                d['standort_lage'] = L_", 'ZP S3: ohne Overlay kein Feld (Gleich)'),
    ("and L.get('md5') == md and", "and", 'ZP S3: Grund nur fuer dieses Overlay'),
    ("                    g_ab = anmeldung_abgelaufen(e, self.uhr())", "                    g_ab = None", 'ZP S4: Ablauf'),
    ("    bis = (fb if fb is not None else seit + ANMELDUNG_OHNE_BIS_H * 3600) + ANMELDUNG_ABLAUF_H * 3600", "    bis = (fb if fb is not None else seit + ANMELDUNG_OHNE_BIS_H * 3600)", 'ZP S4: plus 6 h'),
    ("(fb if fb is not None else seit + ANMELDUNG_OHNE_BIS_H * 3600)", "(fb if fb is not None else seit)", 'ZP S4: ohne fertig_bis seit + 24 h'),
    ("                        out[sw]['anmeldung_ende'] = {'um': ae_['um'], 'grund': ae_['grund']}", "                        pass", 'ZP S4: Grund im Zustand'),
    ("                self.anmeldung_ende.pop(name, None)", "                pass", 'ZP S4: neue Anmeldung loescht den Grund'),
    ("jetzt - ae_.get('t', 0) <= ANMELDUNG_ENDE_HALTEN_S and ", "", 'ZP S4: Grund nur 24 h'),
    # MOTOR_V16 Nachbesserung 2: EINSTELLUNG_DA_V1
    ("            if ha_ is not None and ent_ not in ha_:\n                return None", "            if False:\n                return None", 'DA: Rolle ohne Entity in HA zaehlt wieder als Quelle'),
    ("            if ha_ is not None and ent_ not in ha_:\n                return None", "            if ent_ not in (ha_ or ()):\n                return None", 'DA: HA unklar -> App-Wert'),
    ("        if EINSTELLUNG_DA and ent_ is not None and e_.get('nur_rolle') is not True:", "        if EINSTELLUNG_DA and ent_ is not None:", 'DA: nur_rolle mit fehlender Entity schreibt'),
    ("        if EINSTELLUNG_DA and ent_ is not None and e_.get('nur_rolle') is not True:", "        if ent_ is not None and e_.get('nur_rolle') is not True:", 'DA: Schalter aus wirkt nicht'),
    ("(set, frozenset, dict, list, tuple)) or not s_:", "(set, frozenset, dict, list, tuple)):", 'DA: leere HA-Liste gilt als Antwort'),
    ("x_['entity_da'] = None if x_['entity'] is None or ha_ is None else x_['entity'] in ha_", "x_['entity_da'] = True", 'DA: GET entity_da'),
    (", 'evcc_abgleich': waechter_lesen(self.home, self.uhr()).get('evcc_abgleich')}", "}", 'EVCC_ABGLEICH_V1: der Vergleich mit evcc kommt nicht an der Oberflaeche an'),
    ("ha_ = self._ha_entities() if any(x_['entity'] for x_ in out['einstellungen']) else None", "ha_ = self._ha_entities() if True else None", 'DA: GET fragt HA ohne Entity'),
]


def mutanten(nur=None, zugleich=4):   # MOTOR_V13
    """je Mutant motor/ und basis/ in einen Wegwerf-Ordner (motor.py laedt basis/geraete_tabelle.py), --selbsttest muss rot sein. nur: --nur TEXT."""
    from concurrent.futures import ThreadPoolExecutor
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def einer(m_):
        alt, neu, was = m_
        if kopf.count(alt) != 1:
            return False, 'FEHL Mutant nicht eindeutig: %s' % was
        td = tempfile.mkdtemp(prefix='mut_motor_')
        try:
            for o_ in ('motor', 'basis'):
                shutil.copytree(os.path.join(wurzel, o_), os.path.join(td, o_), ignore=shutil.ignore_patterns('__pycache__', 'lauf', 'pruef', '*.json'))
            if os.path.isfile(os.path.join(wurzel, 'anlage', 'katalog.json')):   # UEBERNAHME_APP_V1: der Selbsttest liest den Katalog neben motor/
                os.makedirs(os.path.join(td, 'anlage'))
                shutil.copyfile(os.path.join(wurzel, 'anlage', 'katalog.json'), os.path.join(td, 'anlage', 'katalog.json'))
            with open(os.path.join(td, 'motor', 'motor.py'), 'w', encoding='ascii') as f:
                f.write(src.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'motor', 'motor.py'), '--selbsttest'], capture_output=True, text=True, timeout=900)
        finally:
            shutil.rmtree(td, ignore_errors=True)
        b = r.returncode != 0
        return b, '%s %s' % ('rot ' if b else 'LEBT', was)
    L = [m_ for m_ in MUTANTEN if nur is None or nur in m_[2]]
    rot = 0
    with ThreadPoolExecutor(zugleich) as ex:
        for b, text in ex.map(einer, L):
            print('  ' + text, flush=True)
            rot += bool(b)
    print('MUTANTEN %s: %d rot / %d leben' % (VERSION, rot, len(L) - rot))
    return 0 if L and rot == len(L) else 1


def selbsttest_marker(ck, tmp):   # MARKER_V1
    """MARKER_V1: GET /api/v1/marker -- da/weg, Freigabe, test.json gueltig/abgelaufen/zu weit/unlesbar/fremd, Verweis, Steller-Heim aus der Umgebung."""
    hm = os.path.join(tmp, 'mk_home')   # MARKER_V1
    sh = os.path.join(tmp, 'mk_kette')   # MARKER_V1
    os.makedirs(os.path.join(hm, 'motor'))   # MARKER_V1
    j = 1764900000.0   # MARKER_V1: feste Uhr
    alt = os.environ.get(MARKER_UMGEBUNG)   # MARKER_V1
    try:   # MARKER_V1
        os.environ[MARKER_UMGEBUNG] = 'relativ/pfad'   # MARKER_V1
        ck(steller_heim(hm) == hm, 'MARKER_V1 Umgebung relativ -> HOME')   # MARKER_V1
        os.environ[MARKER_UMGEBUNG] = sh   # MARKER_V1
        ck(steller_heim(hm) == sh, 'MARKER_V1 Umgebung absolut -> Steller-Heim')   # MARKER_V1
        m = Motor(hm, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, uhr=lambda: j, port=0, bind='127.0.0.1')   # MARKER_V1
        ck(m.steller_home == sh, 'MARKER_V1 Motor nimmt das Steller-Heim aus MOTOR_STELLER_HOME')   # MARKER_V1
        p = m.http_start()   # MARKER_V1
        try:   # MARKER_V1
            def hole():   # MARKER_V1
                c_, d_ = http_lies('http://127.0.0.1:%d/api/v1/marker' % p)   # MARKER_V1
                return c_, d_   # MARKER_V1
            c, d = hole()   # MARKER_V1
            S = d.get('stellwege') or {}   # MARKER_V1
            ck(c == 200 and d['schnittstelle'] == 1 and d['version'] == VERSION and d['fassung'] == 'MARKER_V1' and sorted(S) == ['d2', 'hausakku', 'ladeziel']
               and all(S[n_]['hindernis'] is False and S[n_]['marker'] is False for n_ in S) and S['ladeziel']['freigabe'] is None
               and S['d2']['freigabe'] is False and S['d2']['test'] == {'liegt': False, 'gilt': False, 'bis': None, 'grund': None},
               'MARKER_V1 leer: 200, drei Stellwege, kein Hindernis, Ladeziel ohne eigene Freigabe (%s)' % S.get('d2'))   # MARKER_V1
            pm = os.path.join(sh, 'treiber', 'd2', 'SCHARF_OK')   # MARKER_V1
            os.makedirs(os.path.dirname(pm)); open(pm, 'w').close()   # MARKER_V1
            os.utime(pm, (j - 60, j - 60))   # MARKER_V1
            S = hole()[1]['stellwege']   # MARKER_V1
            ck(S['d2']['marker'] is True and S['d2']['hindernis'] is True and S['d2']['marker_seit'] == jetzt_iso(j - 60) and 'Marker da' in S['d2']['grund']
               and S['hausakku']['hindernis'] is False, 'MARKER_V1 Marker da -> da, mit Zeit, Hindernis (%s)' % S['d2']['grund'])   # MARKER_V1
            os.remove(pm)   # MARKER_V1
            ck(hole()[1]['stellwege']['d2']['hindernis'] is False, 'MARKER_V1 Marker weg -> weg')   # MARKER_V1
            os.symlink(os.path.join(sh, 'gibt_es_nicht'), pm)   # MARKER_V1
            ck(hole()[1]['stellwege']['d2']['marker'] is True, 'MARKER_V1 toter Verweis als Marker zaehlt (lexists)')   # MARKER_V1
            os.remove(pm)   # MARKER_V1
            pf = os.path.join(sh, 'ecoflow_ost_manager', 'SCHARF_OK')   # MARKER_V1
            os.makedirs(pf)   # MARKER_V1: auch als Ordner
            S = hole()[1]['stellwege']   # MARKER_V1
            ck(S['d2']['freigabe'] is True and S['d2']['hindernis'] is True and 'Freigabe da' in S['d2']['grund'], 'MARKER_V1 Freigabe (Ordner) da -> Hindernis')   # MARKER_V1
            os.rmdir(pf)   # MARKER_V1
            pt = os.path.join(sh, 'treiber', 'd2', 'test.json')   # MARKER_V1
            def leg(o, roh=None):   # MARKER_V1
                with open(pt, 'w') as f_:   # MARKER_V1
                    f_.write(roh if roh is not None else json.dumps(o))   # MARKER_V1
            def t(min_, **k):   # MARKER_V1
                o = {'fassung': TEST_FASSUNG, 'stellweg': 'd2', 'bis': dt.datetime.fromtimestamp(j + min_ * 60, dt.timezone.utc).isoformat()}   # MARKER_V1
                o.update(k); return o   # MARKER_V1
            leg(t(10)); T = hole()[1]['stellwege']['d2']   # MARKER_V1
            ck(T['test']['liegt'] and T['test']['gilt'] and T['hindernis'] and T['test']['grund'].startswith('Stellweg-Test laeuft bis'), 'MARKER_V1 test.json gueltig (10 min) -> Hindernis (%s)' % T['test'])   # MARKER_V1
            leg(t(15)); ck(hole()[1]['stellwege']['d2']['test']['gilt'] is True, 'MARKER_V1 test.json genau 15 min voraus -> gilt')   # MARKER_V1
            leg(t(16)); T = hole()[1]['stellwege']['d2']   # MARKER_V1
            ck(T['test']['liegt'] and not T['test']['gilt'] and not T['hindernis'] and 'voraus' in T['test']['grund'], 'MARKER_V1 test.json 16 min voraus -> gilt nicht, kein Hindernis')   # MARKER_V1
            leg(t(-1)); T = hole()[1]['stellwege']['d2']   # MARKER_V1
            ck(not T['test']['gilt'] and not T['hindernis'] and T['test']['grund'] == 'abgelaufen', 'MARKER_V1 test.json abgelaufen -> kein Hindernis')   # MARKER_V1
            leg(t(5, stellweg='hausakku')); ck(hole()[1]['stellwege']['d2']['test']['grund'] == 'falscher Stellweg', 'MARKER_V1 test.json falscher Stellweg')   # MARKER_V1
            leg(t(5, fassung='X')); ck(hole()[1]['stellwege']['d2']['hindernis'] is False, 'MARKER_V1 test.json fremde Fassung -> kein Hindernis')   # MARKER_V1
            leg(t(5, bis='2026-12-07T10:00:00')); ck(hole()[1]['stellwege']['d2']['test']['grund'] == 'bis ohne Zeitzone', 'MARKER_V1 bis ohne Zone')   # MARKER_V1
            leg(None, '{kaputt'); T = hole()[1]['stellwege']['d2']   # MARKER_V1
            ck(T['test']['liegt'] and T['hindernis'] and T['test']['grund'].startswith('unlesbar'), 'MARKER_V1 test.json unlesbar -> Hindernis (wie da)')   # MARKER_V1
            os.remove(pt)   # MARKER_V1
            os.makedirs(os.path.join(sh, 'treiber', 'hausakku', 'test.json'))   # MARKER_V1: Ordner statt Datei
            T = hole()[1]['stellwege']['hausakku']   # MARKER_V1
            ck(T['hindernis'] is True and T['test']['grund'].startswith('unlesbar'), 'MARKER_V1 test.json als Ordner -> unlesbar, Hindernis, kein 500')   # MARKER_V1
            ck(hole()[1]['stellwege']['d2']['hindernis'] is False, 'MARKER_V1 d2 danach wieder frei')   # MARKER_V1
            ck(not os.path.exists(os.path.join(hm, 'treiber')), 'MARKER_V1 liest nur das Steller-Heim, legt nichts an')   # MARKER_V1
            selbsttest_plan_heim(ck, m, p, hm, sh, j)   # PLAN_STELLER_HEIM_V1
        finally:   # MARKER_V1
            m.server.shutdown()   # MARKER_V1
    finally:   # MARKER_V1
        if alt is None:   # MARKER_V1
            os.environ.pop(MARKER_UMGEBUNG, None)   # MARKER_V1
        else:   # MARKER_V1
            os.environ[MARKER_UMGEBUNG] = alt   # MARKER_V1


def selbsttest_plan_heim(ck, m, port, hm, sh, j):   # PLAN_STELLER_HEIM_V1
    """PLAN_STELLER_HEIM_V1 (MOTOR_V11): /api/v1/plan und /api/v1/lernen lesen im Steller-Heim (App: Kettenheim), nie im HOME des Motors; mit
    steller_home == HOME (Rechner) dieselben Antworten wie V10. m laeuft mit HOME hm und Steller-Heim sh, feste Uhr j."""
    def hole(pfad):   # PLAN_STELLER_HEIM_V1
        return http_lies('http://127.0.0.1:%d%s' % (port, pfad))   # PLAN_STELLER_HEIM_V1

    def plan_leg(wurzel, um):   # PLAN_STELLER_HEIM_V1: eine gueltige Plan-Datei mit Kennung um
        os.makedirs(os.path.join(wurzel, 'zeitstrahl'), exist_ok=True)   # PLAN_STELLER_HEIM_V1
        with open(os.path.join(wurzel, PLAN_ANZEIGE), 'w') as f_:   # PLAN_STELLER_HEIM_V1
            json.dump({'schnittstelle': 1, 'fassung': PLAN_FASSUNG, 'ok': True, 'um': um, 'geschrieben': jetzt_iso(j - 60),
                       'reihen': [{'name': 'pv', 'einheit': 'kW', 'art': 'flaeche', 'punkte': [[1, 2.0]]}], 'absicht': []}, f_)   # PLAN_STELLER_HEIM_V1

    def lernen_leg(wurzel, name, lauf):   # PLAN_STELLER_HEIM_V1: Lernzustand mit einem Lerner name und letzter Zeile lauf
        os.makedirs(os.path.join(wurzel, 'modell'), exist_ok=True)   # PLAN_STELLER_HEIM_V1
        os.makedirs(os.path.join(wurzel, 'lernen'), exist_ok=True)   # PLAN_STELLER_HEIM_V1
        with open(os.path.join(wurzel, 'modell', 'parameter.json'), 'w') as f_:   # PLAN_STELLER_HEIM_V1
            json.dump({'stand': '2026-12-09T09:41:02+01:00', 'parameter': {name: {'status': 'OK', 'n': 3, 'text': name}}}, f_)   # PLAN_STELLER_HEIM_V1
        with open(os.path.join(wurzel, 'lernen', 'status.txt'), 'w') as f_:   # PLAN_STELLER_HEIM_V1
            f_.write(lauf + '\n')   # PLAN_STELLER_HEIM_V1
    plan_leg(hm, 'HOME')   # PLAN_STELLER_HEIM_V1
    lernen_leg(hm, 'lerner_home', 'LAUF HOME')   # PLAN_STELLER_HEIM_V1
    c, pl = hole('/api/v1/plan')   # PLAN_STELLER_HEIM_V1
    ck(c == 200 and pl['ok'] is False and 'Noch kein Plan' in pl['grund'], 'PLAN_STELLER_HEIM_V1 Plan nur im HOME des Motors -> im Steller-Heim keiner (ok false, Grund)')   # PLAN_STELLER_HEIM_V1
    ohne_ = pl['grund']   # PLAN_LAGE_V1: der Satz der App (im HOME des Motors) ersetzt den Grund, solange kein Plan da ist
    lg_ = lambda **k_: json.dump(dict({'fassung': 'PLAN_LAGE_V1', 'um': j - 60, 'grund': 'Der erste Plan kommt gegen 10:10 Uhr.'}, **k_), open(os.path.join(hm, PLAN_LAGE_DATEI), 'w'))
    lg_()
    c, pl = hole('/api/v1/plan')
    ck(c == 200 and pl['ok'] is False and pl['grund'] == 'Der erste Plan kommt gegen 10:10 Uhr.' and pl['grund_datei'] == ohne_, 'PLAN_LAGE_V1 ohne Plan sagt die App den Grund')
    for k_ in ({'um': j - 901}, {'um': j + 61}, {'um': 'x'}, {'fassung': 'V0'}, {'grund': ' '}, {'grund': None}):
        lg_(**k_)
        ck(hole('/api/v1/plan')[1]['grund'] == ohne_, 'PLAN_LAGE_V1 alt, fremd oder leer gilt nicht %s' % k_)
    lg_()
    c, ln = hole('/api/v1/lernen')   # PLAN_STELLER_HEIM_V1
    ck(c == 200 and ln['status'] == 'FEHLER' and ln['lerner'] == [] and 'fehlt' in ln['grund'], 'PLAN_STELLER_HEIM_V1 Lernzustand nur im HOME -> im Steller-Heim fehlt er (FEHLER, Grund)')   # PLAN_STELLER_HEIM_V1
    plan_leg(sh, 'KETTE')   # PLAN_STELLER_HEIM_V1
    lernen_leg(sh, 'lerner_kette', 'LAUF KETTE')   # PLAN_STELLER_HEIM_V1
    c, pl = hole('/api/v1/plan')   # PLAN_STELLER_HEIM_V1
    ck('grund' not in pl, 'PLAN_LAGE_V1 mit Plan kein Grund')
    ck(plan_mit_lage(os.path.join(hm, 'leer_'), hm, j, True)['grund'] == PLAN_LAGE_LEER and 'grund' not in plan_mit_lage(hm, hm, j, True), 'PLAN_LAGE_V1 noch kein Haus eingerichtet: der Satz sagt, wo es weitergeht')
    os.remove(os.path.join(hm, PLAN_LAGE_DATEI))
    ck(c == 200 and pl['ok'] is True and pl['um'] == 'KETTE' and pl['schnittstelle'] == 1 and pl['version'] == VERSION, 'PLAN_STELLER_HEIM_V1 GET /plan liest den Plan des Steller-Heims')   # PLAN_STELLER_HEIM_V1
    c, ln = hole('/api/v1/lernen')   # PLAN_STELLER_HEIM_V1
    ck(c == 200 and ln['status'] == 'OK' and ln['lauf'] == 'LAUF KETTE' and [x_['name'] for x_ in ln['lerner']] == ['lerner_kette'],
       'PLAN_STELLER_HEIM_V1 GET /lernen liest den Lernzustand des Steller-Heims')   # PLAN_STELLER_HEIM_V1
    alt = m.steller_home   # PLAN_STELLER_HEIM_V1
    m.steller_home = hm   # PLAN_STELLER_HEIM_V1: Rechner -- ohne Umgebung ist das Steller-Heim das HOME
    try:   # PLAN_STELLER_HEIM_V1
        c, pl = hole('/api/v1/plan')   # PLAN_STELLER_HEIM_V1
        c2, ln = hole('/api/v1/lernen')   # PLAN_STELLER_HEIM_V1
        ck(c == 200 and c2 == 200 and pl['ok'] is True and pl['um'] == 'HOME' and ln['lauf'] == 'LAUF HOME' and [x_['name'] for x_ in ln['lerner']] == ['lerner_home'],
           'PLAN_STELLER_HEIM_V1 Steller-Heim = HOME (Rechner): Plan und Lernzustand aus dem HOME wie V10')   # PLAN_STELLER_HEIM_V1
        ck(pl == dict({'schnittstelle': SCHNITTSTELLE, 'version': VERSION}, **plan_lesen(hm, j)) and ln == dict({'schnittstelle': SCHNITTSTELLE, 'version': VERSION, 'um': ln.get('um')}, **lernen_lesen(hm)),
           'PLAN_STELLER_HEIM_V1 Steller-Heim = HOME: Antworten = plan_lesen(HOME) bzw. lernen_lesen(HOME), dieselben Funktionen wie V10')   # PLAN_STELLER_HEIM_V1
    finally:   # PLAN_STELLER_HEIM_V1
        m.steller_home = alt   # PLAN_STELLER_HEIM_V1


def selbsttest_schreibweg(ck, tmp):
    """18 SCHREIBWEG_V1 -- drei POST-Pfade mit Schluessel (zur Laufzeit erzeugt), Not-Aus, scharf je Stellweg, Absturz-Regel, Zustand schutz"""
    import http.client
    import secrets
    hs = os.path.join(tmp, 'hs_schutz')
    ort = os.path.join(hs, 'motor')
    os.makedirs(ort)
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    A = _AnlageAttrappe(os.path.join(hs, 'anlage'))
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(A, _TreiberAttrappe))
    port = m.http_start()
    antworten = []

    def post(pfad, body=None, kopf=None, roh=None, ohne_cl=False):
        c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
        b = roh if roh is not None else json.dumps(body if body is not None else {}).encode()
        c.putrequest('POST', pfad)
        if kopf is not None:
            c.putheader(SCHLUESSEL_KOPF, kopf)
        if not ohne_cl:
            c.putheader('Content-Length', str(len(b)))
        c.endheaders()
        try:
            if not ohne_cl:
                c.send(b)
            r = c.getresponse()
            txt = r.read().decode('utf-8')
            antworten.append(txt)
            return r.status, json.loads(txt)
        finally:
            c.close()
    sp = os.path.join(ort, SCHLUESSEL_DATEI)
    S = secrets.token_hex(32)
    st, a_ = post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S)
    ck(st == 503 and a_.get('fehler') == 'kein Schluessel am Motor', 'POST ohne Schluessel-Datei -> 503 (%s)' % st)
    with open(sp, 'w') as f:
        f.write('kurz\n')
    ck(post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf='kurz')[0] == 503, 'Schluessel-Datei in falscher Form -> 503')
    with open(sp, 'w') as f:
        f.write(S + '\n')
    os.chmod(sp, 0o600)
    st, a_ = post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=secrets.token_hex(32))
    ck(st == 401 and a_ == {'fehler': 'Schluessel falsch'}, 'falscher Schluessel -> 401, sagt nicht was falsch ist')
    ck(post('/api/v1/not_aus', {'von': 'Nutzer'})[0] == 401, 'ohne Kopf -> 401')
    ck(post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S[:63])[0] == 401 and post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S + 'x')[0] == 401
       and post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S.upper())[0] == 401, 'Kopf zu kurz / zu lang / anders geschrieben -> 401')
    ck(post('/api/v1/nix', {'von': 'x'}, kopf=S)[0] == 404 and post('/api/v1/zustand', {'von': 'x'}, kopf=S)[0] == 404
       and post('/api/v1/not_aus?x=1', {'von': 'x'}, kopf=S)[0] == 404, 'andere POST-Pfade (auch mit Anfrage) -> 404')
    st, a_ = post('/api/v1/not_aus', roh=b'{"von": "' + b'x' * 5000 + b'"}', kopf=S)
    ck(st == 413, 'Body ueber 4096 Byte -> 413 (%s)' % st)
    ck(post('/api/v1/not_aus', roh=b'', kopf=S, ohne_cl=True)[0] == 411, 'ohne Content-Length -> 411')
    ck(post('/api/v1/not_aus', roh=b'[1]', kopf=S)[0] == 400 and post('/api/v1/not_aus', roh=b'{kaputt', kopf=S)[0] == 400,
       'Body kein JSON-Objekt -> 400')
    ck(post('/api/v1/not_aus', {'von': ''}, kopf=S)[0] == 400 and post('/api/v1/not_aus', {'von': 'x' * 61}, kopf=S)[0] == 400
       and post('/api/v1/not_aus', {}, kopf=S)[0] == 400, 'von leer / ueber 60 Zeichen / fehlt -> 400')
    ck(not os.path.exists(os.path.join(ort, NOT_AUS_DATEI)), 'bis hier keine Not-Aus-Datei')
    H = m.server.RequestHandlerClass
    alt_lan = H._lan
    H._lan = lambda self_: False
    try:
        ck(post('/api/v1/not_aus', {'von': 'x'}, kopf=S)[0] == 403, 'POST nicht aus dem LAN -> 403')
    finally:
        H._lan = alt_lan
    # Not-Aus an / aus, idempotent
    st, a_ = post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S)
    na = json.load(open(os.path.join(ort, NOT_AUS_DATEI)))
    ck(st == 200 and a_['ok'] is True and a_['not_aus']['von'] == 'Nutzer' and na['fassung'] == NOT_AUS_FASSUNG and na['von'] == 'Nutzer'
       and schutz_hhmm(na['seit']) and (os.stat(os.path.join(ort, NOT_AUS_DATEI)).st_mode & 0o777) == 0o644, 'Not-Aus an: Datei NOT_AUS_V1, 644, Antwort ok')
    seit = na['seit']
    time.sleep(1.1)
    st, a_ = post('/api/v1/not_aus', {'von': 'Jemand'}, kopf=S)
    ck(st == 200 and json.load(open(os.path.join(ort, NOT_AUS_DATEI)))['seit'] == seit and a_['not_aus']['von'] == 'Nutzer', 'Not-Aus zweimal: seit und von bleiben')
    z = m.zustand()
    ck(z['schutz']['not_aus']['seit'] == seit and z['status'] == z['status'] and 'schutz' in z, 'Zustand schutz.not_aus')
    st, a_ = post('/api/v1/not_aus_aufheben', {'von': 'Admin'}, kopf=S)
    ck(st == 200 and a_['not_aus'] is None and not os.path.exists(os.path.join(ort, NOT_AUS_DATEI)), 'Not-Aus aufheben: Datei weg')
    ck(post('/api/v1/not_aus_aufheben', {'von': 'Admin'}, kopf=S)[0] == 200, 'aufheben zweimal: 200')
    with open(os.path.join(ort, NOT_AUS_DATEI), 'w') as f:
        f.write('{kaputt')
    ck(m.schutz()['not_aus'] == {'seit': None, 'von': None, 'grund': 'Not-Aus-Datei unlesbar', 'art': NUR_ZEIGEN} and m.schutz()['nur_zeigen'] is True, 'kaputte Not-Aus-Datei: aktiv, unlesbar')
    st, a_ = post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S)
    ck(st == 200 and a_['not_aus']['seit'] is not None, 'Not-Aus ueber eine kaputte Datei: neu geschrieben')
    post('/api/v1/not_aus_aufheben', {'von': 'Admin'}, kopf=S)
    selbsttest_wp(ck, m, ort, post, S)   # WP_ANHALTEN_V1
    selbsttest_nur_zeigen(ck, m, ort, post, S)   # NUR_ZEIGEN_V1
    # scharf aus / an
    scp = os.path.join(ort, SCHARF_DATEI)
    ck(post('/api/v1/scharf', {'stellweg': 'sg_ready', 'scharf': False, 'von': 'A'}, kopf=S)[0] == 400
       and post('/api/v1/scharf', {'stellweg': 'gibt_es', 'scharf': False, 'von': 'A'}, kopf=S)[0] == 400
       and post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': 'nein', 'von': 'A'}, kopf=S)[0] == 400, 'Stellweg ohne Test / unbekannt / scharf kein bool -> 400')
    zs0 = m.zustand()['schutz']['stellwege']['hausakku']   # TEST_ANZEIGE_V1
    ck(zs0['scharf'] is True and zs0['an_moeglich'] is False and str(zs0['an_grund']).startswith('Hausakku l\u00e4uft nach Plan') and 'erst den Test' not in zs0['an_grund'],
       'TEST_ANZEIGE_V1: stellt schon, ohne Test -> an_grund sagt "laeuft nach Plan" (%s)' % zs0['an_grund'])
    st, a_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': False, 'von': 'Admin'}, kopf=S)
    sd = json.load(open(scp))
    zs1 = m.zustand()['schutz']['stellwege']['hausakku']
    ck(zs1['scharf'] is False and 'erst den Test laufen lassen' in str(zs1['an_grund']), 'TEST_ANZEIGE_V1: aus, ohne Test -> an_grund wie bisher (%s)' % zs1['an_grund'])
    ck(st == 200 and sd['fassung'] == SCHARF_FASSUNG and sd['stellwege']['hausakku']['scharf'] is False and sd['stellwege']['hausakku']['von'] == 'Admin'
       and list(sd['stellwege']) == ['hausakku'], 'scharf aus geht immer (ohne Test): Eintrag in scharf.json')
    s1 = sd['stellwege']['hausakku']['seit']
    time.sleep(1.1)
    post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': False, 'von': 'Anderer'}, kopf=S)
    ck(json.load(open(scp))['stellwege']['hausakku']['seit'] == s1, 'aus zweimal: seit bleibt')
    st, a_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)
    ck(st == 409 and a_['ok'] is False and 'Hausakku' in a_['grund'] and 'Test' in a_['grund'] and 'hausakku' in json.load(open(scp))['stellwege'],
       'an ohne Test -> 409 mit Klartext, Eintrag bleibt (%s)' % a_.get('grund'))
    tdir = os.path.join(hs, 'einrichtung', 'stellweg_test')
    os.makedirs(tdir)
    tp = os.path.join(tdir, '20261201_100000_hausakku_bericht.json')

    def test_datei(alter_s, **k):
        B = dict({'fassung': TEST_FASSUNG, 'stellweg': 'hausakku', 'steller': 'eigen', 'ergebnis': 'bestanden', 'geprueft_am': '2026-12-01T10:00:00+01:00'}, **k)
        json.dump(B, open(tp, 'w'))
        os.utime(tp, (time.time() - alter_s, time.time() - alter_s))
    for text, alter, k in (('31 Tage alt', 31 * 86400, {}), ('steller anders (evcc)', 60, {'steller': 'evcc'}), ('ergebnis OK statt bestanden', 60, {'ergebnis': 'OK'}),
                           ('fremde Fassung', 60, {'fassung': 'STELLWEG_TEST_V0'}), ('anderer Stellweg', 60, {'stellweg': 'd2'}), ('mtime 10 min in der Zukunft', -600, {})):
        test_datei(alter, **k)
        ck(post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)[0] == 409, 'an mit Test %s -> 409' % text)
    test_datei(29 * 86400)
    zs = m.zustand()['schutz']['stellwege']['hausakku']
    ck(zs['scharf'] is False and zs['an_moeglich'] is True and zs['an_grund'] == '' and zs['test']['bestanden_am'] == '2026-12-01T10:00:00+01:00' and zs['test']['gilt_bis'],
       'Zustand: aus, an moeglich, Test 29 Tage alt gilt')
    A.N = {'hausakku': 'zweiter Schreiber'}
    st, a_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)
    ck(st == 409 and 'zweiter Schreiber' in a_['grund'], 'an, aber nicht_scharf im Standort -> 409 (%s)' % a_.get('grund'))
    A.N = None
    ck(post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)[0] == 409, 'an, nicht_scharf unlesbar -> 409')
    A.N = {}
    st, a_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)
    ck(st == 200 and json.load(open(scp))['stellwege'] == {}, 'an mit Test (29 Tage): Eintrag weg (%s)' % a_)
    ck(post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)[0] == 200, 'an zweimal: 200')
    A.steller['hausakku'] = 'evcc'
    post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': False, 'von': 'Admin'}, kopf=S)
    ck(post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)[0] == 409, 'heutiger Steller evcc, Test fuer eigen -> 409')
    A.steller['hausakku'] = 'eigen'
    with open(scp, 'w') as f:
        f.write('{kaputt')
    zk = m.schutz()['stellwege']
    ck(all(zk[n]['scharf'] is False and zk[n]['grund'] == 'scharf-Datei unlesbar' for n in ('hausakku', 'ladeziel', 'd2')), 'kaputte scharf-Datei: alle aus im Zustand')
    st, a_ = post('/api/v1/scharf', {'stellweg': 'ladeziel', 'scharf': True, 'von': 'Admin'}, kopf=S)
    sd = json.load(open(scp))['stellwege']
    ck(st == 409 and sorted(sd) == ['d2', 'hausakku', 'ladeziel'] and all(e['scharf'] is False for e in sd.values()),
       'an ueber eine kaputte Datei (ladeziel ohne Test): neu geschrieben, alle aus, 409')
    st, a_ = post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': True, 'von': 'Admin'}, kopf=S)
    sd = json.load(open(scp))['stellwege']
    ck(st == 200 and sorted(sd) == ['d2', 'ladeziel'], 'danach hausakku an (Test da): die anderen bleiben aus')
    os.remove(scp)
    # Zustand schutz: Form, Kanal, nicht_im_not_aus
    os.makedirs(os.path.join(hs, 'treiber', 'hausakku'))
    json.dump({'status': 'OK: x', 'stand': '2026-12-01T10:01:00+01:00', 'betrieb': 'scharf'}, open(os.path.join(hs, 'treiber', 'hausakku', 'kanal.json'), 'w'))
    os.makedirs(os.path.join(hs, 'verteiler'))
    json.dump({'stellwege': {'hausakku': {}, 'sg_ready': {}, 'heizkurve': {}, 'd2': {}}}, open(os.path.join(hs, 'verteiler', 'absicht.json'), 'w'))
    zs = m.zustand()['schutz']
    ck(set(zs) == {'nur_zeigen', 'not_aus', 'schluessel', 'stellwege', 'nicht_im_not_aus', 'selbsttest', 'wp_angehalten', 'wp_haelt', 'haelt_an', 'stellt', 'bleibt', 'schaltet'} and zs['bleibt'] == [] and zs['schaltet'] == [] and zs['stellt'] == [] and zs['haelt_an'] == [] and zs['wp_angehalten'] is None and zs['schluessel'] is True and list(zs['stellwege']) == ['hausakku', 'ladeziel', 'd2']
       and set(zs['stellwege']['d2']) == {'scharf', 'seit', 'von', 'grund', 'kanal', 'test', 'an_moeglich', 'an_grund', 'marker', 'freigabe', 'sperre_wirkt', 'stellt_hier', 'steller'}
       and zs['stellwege']['hausakku']['kanal'] == {'status': 'OK: x', 'stand': '2026-12-01T10:01:00+01:00', 'betrieb': 'scharf'}
       and zs['stellwege']['ladeziel']['kanal'] == {'status': None, 'stand': None, 'betrieb': None} and zs['nicht_im_not_aus'] == ['sg_ready', 'heizkurve'],
       'Zustand schutz: Form, Kanal, nicht_im_not_aus aus Katalog und Absicht (%s)' % zs.get('nicht_im_not_aus'))
    zw = {n_: (z_['marker'], z_['freigabe'], z_['sperre_wirkt']) for n_, z_ in zs['stellwege'].items()}
    ck(zw == {'hausakku': (False, False, False), 'ladeziel': (False, True, False), 'd2': (False, False, False)},
       'Zustand: ohne Marker -- sperre_wirkt false; Ladeziel ohne eigene Freigabe (%s)' % zw)
    for p_ in ('treiber/hausakku/SCHARF_OK', 'byd_manager/SCHARF_OK', 'ecoflow_ost_manager/SCHARF_OK'):
        os.makedirs(os.path.dirname(os.path.join(hs, p_)), exist_ok=True)
        open(os.path.join(hs, p_), 'w').close()
    zw = {n_: (z_['marker'], z_['freigabe'], z_['sperre_wirkt']) for n_, z_ in m.schutz()['stellwege'].items()}
    ck(zw == {'hausakku': (True, True, True), 'ladeziel': (False, True, False), 'd2': (False, True, False)},
       'Zustand: Hausakku mit Marker wirkt; Zusatzakku mit Freigabe, ohne Marker wirkt nicht (%s)' % zw)
    ck(m.schutz()['haelt_an'] == [{'name': 'hausakku', 'wort': 'Hausakku'}], 'HAELT_AN_V1: nur, was hier wirklich stellt (Marker) %s' % m.schutz()['haelt_an'])
    ck(m.schutz()['stellt'] == [{'name': 'hausakku', 'wort': 'Hausakku'}], 'STELLT_ECHT_V1: Hausakku mit Marker und Freigabe stellt %s' % m.schutz()['stellt'])
    os.remove(os.path.join(hs, 'byd_manager/SCHARF_OK'))
    ck(m.schutz()['stellt'] == [], 'STELLT_ECHT_V1: ohne die Freigabe des Managers stellt er nicht %s' % m.schutz()['stellt'])
    open(os.path.join(hs, 'byd_manager/SCHARF_OK'), 'w').close()
    zh = {n_: z_['stellt_hier'] for n_, z_ in m.schutz()['stellwege'].items()}   # MARKER_V1
    ck(zh == {'hausakku': True, 'ladeziel': False, 'd2': False}, 'MARKER_V1 stellt_hier: Hausakku (Marker+Freigabe) ja, Zusatzakku nur Freigabe nein (%s)' % zh)   # MARKER_V1
    sh_ = os.path.join(tmp, 'steller_heim_x')   # MARKER_V1: ein anderes Steller-Heim (App: Kettenheim) -- dort liegt nichts
    m.steller_home = sh_   # MARKER_V1
    zh = {n_: (z_['marker'], z_['stellt_hier']) for n_, z_ in m.schutz()['stellwege'].items()}   # MARKER_V1
    ck(zh == {'hausakku': (False, False), 'ladeziel': (False, False), 'd2': (False, False)}, 'MARKER_V1 Steller-Heim leer: kein Marker, stellt nirgends (%s)' % zh)   # MARKER_V1
    for p_ in ('treiber/d2/SCHARF_OK', 'ecoflow_ost_manager/SCHARF_OK'):   # MARKER_V1
        os.makedirs(os.path.dirname(os.path.join(sh_, p_)), exist_ok=True); open(os.path.join(sh_, p_), 'w').close()   # MARKER_V1
    zh = {n_: z_['stellt_hier'] for n_, z_ in m.schutz()['stellwege'].items()}   # MARKER_V1
    ck(zh == {'hausakku': False, 'ladeziel': False, 'd2': True}, 'MARKER_V1 Steller-Heim mit d2-Marker und -Freigabe: d2 stellt hier (%s)' % zh)   # MARKER_V1
    m.steller_home = hs   # MARKER_V1
    os.symlink(os.path.join(ort, 'gibt_es_nicht.json'), os.path.join(ort, NOT_AUS_DATEI))
    ck(m.schutz()['not_aus'] == {'seit': None, 'von': None, 'grund': 'Not-Aus-Datei unlesbar', 'art': NUR_ZEIGEN} and m.schutz()['nur_zeigen'] is True, 'Not-Aus-Datei toter Symlink: aktiv, unlesbar')
    os.remove(os.path.join(ort, NOT_AUS_DATEI))
    os.symlink(os.path.join(ort, 'gibt_es_nicht.json'), os.path.join(ort, SCHARF_DATEI))
    ck(scharf_lesen(ort) is None, 'scharf-Datei toter Symlink: alle aus')
    os.remove(os.path.join(ort, SCHARF_DATEI))
    os.remove(os.path.join(hs, 'verteiler', 'absicht.json'))
    nn = m.schutz()['nicht_im_not_aus']
    ck(nn == ['auto', 'sg_ready', 'heizkurve'], 'ohne Absicht: die Stellwege ohne Test mit einem Steller hier (%s)' % nn)
    # ohne basis: leere Liste, Fehler im Zustand, kein Absturz
    m2 = Motor(os.path.join(tmp, 'hs_ohne'), crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1')
    z2 = m2.zustand()
    ck(z2['schutz']['stellwege'] == {} and 'basis' in z2['schutz']['fehler'] and z2['schutz']['nicht_im_not_aus'] == list(NICHT_IM_NOT_AUS_FEST)
       and z2['status'] in ('OK', 'FEHLER') and sum(1 for f_ in m2.fehler if 'basis' in f_['text']) == 1, 'ohne basis: leere Liste, schutz.fehler, ein Eintrag in fehler')
    m2.zustand()
    ck(sum(1 for f_ in m2.fehler if 'basis' in f_['text']) == 1, 'ohne basis: der Fehler steht nur einmal in fehler')
    # Absturz-Regel und Rueckweg (c)
    m.server.shutdown()
    post_alt = json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': {'scharf': False, 'seit': '2026-12-01T09:00:00+01:00', 'von': 'Admin', 'grund': 'von Hand aus'}}})
    with open(scp, 'w') as f:
        f.write(post_alt)
    zp = os.path.join(ort, 'lauf', 'zustand.json')
    os.makedirs(os.path.dirname(zp), exist_ok=True)
    json.dump({'pid': 999999999, 'laeuft': False}, open(zp, 'w'))
    m3 = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe))
    m3.start_pruefen()
    ck(m3.neustart['grund'] == 'nach Stopp' and open(scp).read() == post_alt, 'sauberer Stopp und Start: scharf.json unveraendert')
    # ABSTURZ_WEITER_V1: Stromausfall oder ein einzelner Absturz -> weiter nach Plan; der zweite binnen einer Stunde sperrt
    ab_, boot_ = os.path.join(ort, 'lauf', ABSTURZ_DATEI), open(BOOT_ID).read().strip()

    def nach_absturz(vor):   # vor: Inhalt des Merkers vor diesem Start (None: es gibt keinen)
        os.path.isdir(ab_) and os.rmdir(ab_)
        os.path.exists(ab_) and os.remove(ab_)
        if vor is not None:
            open(ab_, 'w').write(vor if isinstance(vor, str) else json.dumps(vor))
        json.dump({'pid': 999999999, 'laeuft': True}, open(zp, 'w'))
        x = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe))
        x.start_pruefen()
        return x
    j_ = time.time()
    for vor, was in ((None, 'der erste Absturz'), ('{', 'Merker halb geschrieben'), ({'boot': boot_, 'um': [j_ - ABSTURZ_FRIST_S - 5]}, 'der vorige ist ueber eine Stunde her'),
                     ({'boot': 'anderer-start', 'um': [j_ - 9, j_ - 5]}, 'der Rechner ist neu gestartet (Stromausfall), zum dritten Mal in einer Minute')):
        x_ = nach_absturz(vor)
        ck(x_.neustart['grund'] == 'nach Absturz' and open(scp).read() == post_alt and x_.absturz_text is None and json.load(open(ab_))['boot'] == boot_
           and len(json.load(open(ab_))['um']) == (2 if 'dritten' in was or 'Stunde' in was else 1), 'Absturz, %s: alles bleibt nach Plan' % was)
    ck(json.load(open(ab_))['um'] == [j_ - 9, j_ - 5], 'ein Stromausfall zaehlt nicht als Absturz der App')
    os.remove(ab_)
    os.mkdir(ab_)   # der Merker laesst sich nicht schreiben: dann zaehlt niemand mit
    json.dump({'pid': 999999999, 'laeuft': True}, open(zp, 'w'))
    m_ = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe))
    m_.start_pruefen()
    ck(m_.absturz_text is not None and open(scp).read() != post_alt, 'Absturz, der Merker laesst sich nicht schreiben: gesperrt wie beim zweiten')
    open(scp, 'w').write(post_alt)
    m4 = nach_absturz({'boot': boot_, 'um': [j_ - 1500]})
    sd = json.load(open(scp))['stellwege']
    ck(m4.neustart['grund'] == 'nach Absturz' and sorted(sd) == ['d2', 'hausakku', 'ladeziel'] and sd['hausakku']['grund'].startswith('Motor nach Absturz neu gestartet (')
       and sd['hausakku']['von'] == 'Motor' and sd['ladeziel']['grund'] == sd['hausakku']['grund'] and sd['d2']['grund'] == 'von Hand aus',
       'der zweite Absturz binnen einer Stunde: scharfe Stellwege aus mit Grund Motor nach Absturz, ein von Hand ausgeschalteter bleibt wie er ist')
    m4.herzschlag = m4.uhr()
    m4.crontab['md5'] = 'x'
    z4 = m4.zustand()
    ck(z4['status'] == 'WARNUNG' and z4['grund'].startswith('Motor nach Absturz neu gestartet (') and 'Hausakku, Ladeziel' in z4['grund'],
       'Absturz: WARNUNG mit diesem Grund (%s)' % z4['grund'])
    m4.neustart['t'] -= 3700
    ck(m4.zustand()['status'] != 'WARNUNG' or 'Absturz' not in m4.zustand()['grund'], 'nach 1 h keine Absturz-WARNUNG mehr')
    port4 = m4.http_start()
    port = port4
    ck(m4.zustand()['schutz']['stellwege']['ladeziel']['an_moeglich'] is True, 'Zustand: ladeziel nach dem Absturz an moeglich (ohne Test, Rueckweg c)')
    st, a_ = post('/api/v1/scharf', {'stellweg': 'ladeziel', 'scharf': True, 'von': 'Admin'}, kopf=S)
    ck(st == 200 and 'ladeziel' not in json.load(open(scp))['stellwege'], 'Rueckweg (c): ladeziel ohne Test wieder an')
    st, a_ = post('/api/v1/scharf', {'stellweg': 'd2', 'scharf': True, 'von': 'Admin'}, kopf=S)
    ck(st == 409, 'd2 (von Hand aus, ohne Test) bleibt aus -> 409')
    A.N = {'ladeziel': 'x'}
    post('/api/v1/scharf', {'stellweg': 'ladeziel', 'scharf': False, 'von': 'Admin'}, kopf=S)
    m4.server.shutdown()
    json.dump({'pid': 999999999, 'laeuft': True}, open(zp, 'w'))
    with open(scp, 'w') as f:
        f.write(json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': False, 'seit': '2026-12-01T09:00:00+01:00', 'von': 'Motor',
                                                                                  'grund': 'Motor nach Absturz neu gestartet (09:00)'}}}))
    m5 = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe))
    m5.start_pruefen()
    port = m5.http_start()
    ck(post('/api/v1/scharf', {'stellweg': 'ladeziel', 'scharf': True, 'von': 'Admin'}, kopf=S)[0] == 409, 'Rueckweg (c) nur ohne nicht_scharf (ladeziel steht darin) -> 409')
    A.N = {}
    m5.server.shutdown()
    # ABSTURZ_STELLEN_V1
    def aufheben_(art, **mehr):
        sw_ = {'hausakku': dict(AB_), 'd2': {'scharf': False, 'seit': AB_['seit'], 'von': 'Admin', 'grund': 'von Hand aus'}, 'ladeziel': dict(AB_)}
        schutz_atomar(scp, {'fassung': SCHARF_FASSUNG, 'stellwege': sw_})
        schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), dict({'fassung': NOT_AUS_FASSUNG, 'seit': AB_['seit'], 'von': 'Jo'}, **({'art': art} if art else {})))
        m6 = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe))
        m6.absturz_text = 'Motor nach Absturz'
        m6._tests().update(mehr)
        return m6.schreibweg('/api/v1/not_aus_aufheben', {'von': 'Admin', 'bereich': NUR_ZEIGEN})[0], sorted(scharf_lesen(ort)), m6
    AB_ = {'scharf': False, 'seit': '2026-12-01T09:00:00+01:00', 'von': 'Motor', 'grund': 'Motor nach Absturz neu gestartet (09:00)'}
    st, w_, m6 = aufheben_(NUR_ZEIGEN)
    ck(st == 200 and w_ == ['d2'] and m6.absturz_text is None and not os.path.exists(os.path.join(ort, NOT_AUS_DATEI)), 'ABSTURZ_STELLEN_V1: "Ab jetzt stellen" hebt die Sperre nach dem Absturz auf, von Hand Ausgeschaltetes bleibt aus (%s)' % w_)
    schutz_atomar(scp, {'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': dict(AB_, von='Admin', grund='von Hand aus')}})
    an_ = m6.an_pruefen('hausakku', scharf_lesen(ort)['hausakku'])[0]
    m6._nach_absturz_an('Admin')
    ck(an_ is True and scharf_lesen(ort)['hausakku']['grund'] == 'von Hand aus', 'ABSTURZ_STELLEN_V1: von Hand aus bleibt aus, auch mit bestandenem Test (%s)' % an_)
    m6.nur_mit_ja = lambda: ['hausakku']
    schutz_atomar(scp, {'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': dict(AB_)}})
    m6._nach_absturz_an('Admin')
    ck(scharf_lesen(ort)['hausakku'].get('scharf') is True and scharf_lesen(ort)['hausakku']['von'] == 'Admin', 'ABSTURZ_STELLEN_V1: ein Geraet, das nur mit Eintrag stellt, bekommt ihn')
    ck(aufheben_(None)[1] == ['d2', 'hausakku', 'ladeziel'], 'ABSTURZ_STELLEN_V1: der gewoehnliche Not-Aus hebt die Sperre nicht auf')
    ck(aufheben_(NUR_ZEIGEN, hausakku={'phase': 'laeuft'})[1] == ['d2', 'hausakku'], 'ABSTURZ_STELLEN_V1: nie neben einem Schalt-Test')
    A.N = {'ladeziel': 'x'}
    ck(aufheben_(NUR_ZEIGEN)[1] == ['d2', 'ladeziel'], 'ABSTURZ_STELLEN_V1: was der Standort sperrt, bleibt aus')
    A.N = {}
    m6._stellt = lambda sws_, *_a, alles=False: [{'name': n_, 'wort': n_} for n_, e_ in sorted(sws_.items()) if e_.get('scharf')]
    sw_ = {'hausakku': dict(AB_), 'd2': dict(AB_, grund='von Hand aus')}
    ck(m6._schaltet({'ladeziel': dict(AB_, ohne_freigabe=True)}, True) == [], 'ABSTURZ_STELLEN_V1: was nie freigegeben war, nennt die Frage nicht')
    frei_ = os.path.join(m6.steller_home, 'treiber', 'hausakku', 'SCHARF_OK'); weg_ = not os.path.exists(frei_)
    if weg_:
        os.makedirs(os.path.dirname(frei_), exist_ok=True); open(frei_, 'w').close()
    for art_ in (None, NUR_ZEIGEN):
        for p_ in (scp, os.path.join(ort, NOT_AUS_DATEI)):
            if os.path.exists(p_):
                os.remove(p_)
        if art_:
            schutz_atomar(os.path.join(ort, NOT_AUS_DATEI), {'fassung': NOT_AUS_FASSUNG, 'seit': AB_['seit'], 'von': 'Jo', 'art': art_})
        m6.nur_mit_ja = lambda: []; m6.absturz_sperren(); d_ = scharf_lesen(ort)
        ck(d_['hausakku']['scharf'] is False and 'ohne_freigabe' not in d_['hausakku'] and d_['ladeziel'].get('ohne_freigabe') is (None if art_ else True), 'ABSTURZ_STELLEN_V1: die Sperre merkt sich, was nie freigegeben war, in Nur zeigen raet sie nicht (%s: %s)' % (art_, d_))
    os.remove(os.path.join(ort, NOT_AUS_DATEI))
    if weg_:
        os.remove(frei_)
    ck([x_['name'] for x_ in m6._schaltet(sw_, True)] == ['hausakku'] and m6._schaltet(sw_, False) == [], 'ABSTURZ_STELLEN_V1: die Frage davor nennt es, sonst nicht')
    os.remove(scp)
    # nie der Schluessel
    ev = open(os.path.join(ort, 'lauf', 'ereignisse.log'), encoding='utf-8').read()
    alles = ev + ''.join(antworten) + json.dumps(m5.zustand()) + open(zp).read()
    ck(S not in alles and S[:16] not in alles and 'SCHUTZ: not_aus an (von Nutzer)' in ev and 'SCHUTZ: scharf hausakku aus (von Admin)' in ev
       and 'SCHUTZ: scharf ladeziel an (von Admin)' in ev and 'SCHUTZ: not_aus aus (von Admin)' in ev,
       'ereignisse.log: je Aenderung eine Zeile SCHUTZ; der Schluessel steht nie in Log, Antwort oder Zustand')
    ck(not [f_ for f_ in os.listdir(ort) if f_.endswith('.neu')], 'keine Reste vom atomaren Schreiben')


def selbsttest_nur_zeigen(ck, m, ort, post, S):   # NUR_ZEIGEN_V1
    """bereich nur_zeigen an den zwei Not-Aus-Pfaden: eine Datei mit dem Not-Aus, art darin, Plan-Auftrag, die WP zaehlt mit, Aufheben ueber beide Bereiche."""
    na, auf = os.path.join(ort, NOT_AUS_DATEI), os.path.join(ort, PLAN_AUFTRAG_DATEI)
    lies = lambda: json.load(open(na))   # noqa: E731
    for x in (na, auf):
        if os.path.exists(x):
            os.remove(x)
    ck(m.schutz()['nur_zeigen'] is False, 'NUR_ZEIGEN aus: Feld da und false')
    ck(post('/api/v1/scharf', {'von': 'Jo', 'bereich': 'nur_zeigen', 'stellweg': 'hausakku', 'scharf': False}, kopf=S)[0] == 400, 'NUR_ZEIGEN nie an /scharf')
    post('/api/v1/not_aus', {'von': 'Jo'}, kopf=S)
    ck('art' not in lies() and m.schutz()['nur_zeigen'] is False and not os.path.exists(auf), 'der gewoehnliche Not-Aus traegt kein art, der Plan laeuft wie bisher')
    st, a_ = post('/api/v1/not_aus', {'von': 'Ka', 'bereich': 'nur_zeigen'}, kopf=S)
    ck(st == 200 and lies() == {'fassung': NOT_AUS_FASSUNG, 'seit': lies()['seit'], 'von': 'Ka', 'art': 'nur_zeigen'} and a_['not_aus']['art'] == 'nur_zeigen' and m.schutz()['nur_zeigen'] is True,
       'NUR_ZEIGEN aus dem Not-Aus heraus: dieselbe Datei mit art')
    ck(os.path.exists(auf), 'NUR_ZEIGEN: der Plan rechnet gleich neu')
    vor = lies()
    ck(post('/api/v1/not_aus', {'von': 'Jo'}, kopf=S)[0] == 200 and post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'nur_zeigen'}, kopf=S)[0] == 200 and lies() == vor, 'NUR_ZEIGEN bleibt, auch wenn jemand noch anhaelt')
    from basis import treiber as T
    h_ = os.path.dirname(ort)
    ck(T.sperre_lesen(h_)['not_aus'] == not_aus_lesen(ort), 'NUR_ZEIGEN: Treiber und Motor lesen dasselbe')
    ck(T.nur_zeigen_wp(T.sperre_lesen(h_), h_) == not_aus_lesen(ort)['grund'], 'NUR_ZEIGEN trifft auch die Waermepumpe')
    post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Admin'}, kopf=S)
    if os.path.exists(os.path.join(ort, WP_DATEI)):
        ck(T.nur_zeigen_wp(T.sperre_lesen(h_), h_) is None, 'eigens angehalten bleibt die Waermepumpe angehalten')
        post('/api/v1/not_aus_aufheben', {'von': 'Jo', 'bereich': 'wp'}, kopf=S)
    os.remove(auf)
    ck(post('/api/v1/not_aus_aufheben', {'von': 'Ka', 'bereich': 'nur_zeigen'}, kopf=S)[0] == 200 and not os.path.exists(na) and os.path.exists(auf) and m.schutz()['nur_zeigen'] is False, 'NUR_ZEIGEN aus: Datei weg, Plan-Auftrag')
    ev = open(os.path.join(ort, 'lauf', 'ereignisse.log'), encoding='utf-8').read()
    ck('SCHUTZ: nur_zeigen an (von Ka)' in ev and 'SCHUTZ: nur_zeigen aus (von Ka)' in ev, 'NUR_ZEIGEN: beide Zeilen im Protokoll')


def selbsttest_wp(ck, m, ort, post, S):   # WP_ANHALTEN_V1
    """bereich wp an den zwei Not-Aus-Pfaden: Rolle Pflicht, Datei WP_ANHALTEN_V1, idempotent, kaputt = angehalten und wird neu geschrieben,
    der Akku-Not-Aus bleibt unberuehrt (und umgekehrt), scharf nimmt kein wp, ein unbekannter Bereich ist 400"""
    wp = os.path.join(ort, WP_DATEI)
    na = os.path.join(ort, NOT_AUS_DATEI)
    ck(m.schutz()['wp_angehalten'] is None, 'WP: ohne Datei -> schutz.wp_angehalten null')
    ck(post('/api/v1/not_aus', {'von': 'Nutzer', 'bereich': 'wp'}, kopf=S)[0] == 400 and post('/api/v1/not_aus', {'von': 'Nutzer', 'bereich': 'wp', 'rolle': 'Gast'}, kopf=S)[0] == 400
       and not os.path.exists(wp), 'WP anhalten ohne Rolle / mit unbekannter Rolle -> 400, keine Datei')
    ck(post('/api/v1/not_aus', {'von': 'Nutzer', 'bereich': 'heizstab'}, kopf=S)[0] == 400 and post('/api/v1/not_aus', {'von': 'Nutzer', 'bereich': None}, kopf=S)[0] == 400
       and post('/api/v1/scharf', {'stellweg': 'hausakku', 'scharf': False, 'von': 'A', 'bereich': 'wp'}, kopf=S)[0] == 400
       and not os.path.exists(wp) and not os.path.exists(na) and not os.path.exists(os.path.join(ort, SCHARF_DATEI)),
       'bereich unbekannt / null / wp an /scharf -> 400, nichts geschrieben')
    st, a_ = post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Nutzer'}, kopf=S)
    d = json.load(open(wp))
    ck(st == 200 and a_['ok'] is True and a_['bereich'] == 'wp' and a_['wp_angehalten']['rolle'] == 'Nutzer' and a_['wp_angehalten']['kaputt'] is False
       and d['fassung'] == WP_FASSUNG and d['von'] == 'Jo' and d['rolle'] == 'Nutzer' and schutz_hhmm(d['seit']) and (os.stat(wp).st_mode & 0o777) == 0o644
       and not os.path.exists(na), 'WP anhalten: Datei WP_ANHALTEN_V1, 644, Antwort ok; kein Akku-Not-Aus')
    seit = d['seit']
    time.sleep(1.1)
    st, a_ = post('/api/v1/not_aus', {'von': 'Ka', 'bereich': 'wp', 'rolle': 'Admin'}, kopf=S)
    ck(st == 200 and json.load(open(wp)) == d and a_['wp_angehalten']['von'] == 'Jo', 'WP anhalten zweimal: seit, von und Rolle bleiben')
    zs = m.zustand()['schutz']
    ck(zs['wp_angehalten'] == {'seit': seit, 'von': 'Jo', 'rolle': 'Nutzer', 'grund': 'Waermepumpe angehalten (seit %s, von Nutzer)' % schutz_hhmm(seit), 'kaputt': False}
       and zs['not_aus'] is None, 'Zustand schutz.wp_angehalten (seit, von, rolle, grund), Akku-Not-Aus null')
    st, a_ = post('/api/v1/not_aus', {'von': 'Nutzer'}, kopf=S)
    ck(st == 200 and os.path.exists(na) and json.load(open(wp)) == d, 'Akku-Not-Aus ohne bereich: nur not_aus.json, die WP-Datei bleibt')
    st, a_ = post('/api/v1/not_aus_aufheben', {'von': 'Admin', 'bereich': 'wp'}, kopf=S)
    ck(st == 200 and a_['wp_angehalten'] is None and not os.path.exists(wp) and os.path.exists(na), 'WP wieder nach Plan: nur die WP-Datei weg, der Akku-Not-Aus bleibt')
    ck(post('/api/v1/not_aus_aufheben', {'von': 'Admin', 'bereich': 'wp'}, kopf=S)[0] == 200, 'WP wieder nach Plan zweimal: 200')
    st, a_ = post('/api/v1/not_aus_aufheben', {'von': 'Admin', 'bereich': 'akku'}, kopf=S)
    ck(st == 200 and not os.path.exists(na), 'bereich akku ausdruecklich = ohne Feld')
    for text, inhalt in (('kaputt', '{x'), ('fremde Fassung', json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Admin'})),
                         ('ohne Rolle', json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x'}))):
        with open(wp, 'w') as f:
            f.write(inhalt)
        ck(m.schutz()['wp_angehalten'] == {'seit': None, 'von': None, 'rolle': None, 'grund': 'Waermepumpe angehalten (Datei unlesbar)', 'kaputt': True},
           'WP-Datei %s: angehalten, kaputt' % text)
    st, a_ = post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Admin'}, kopf=S)
    ck(st == 200 and a_['wp_angehalten']['kaputt'] is False and a_['wp_angehalten']['rolle'] == 'Admin', 'WP anhalten ueber eine kaputte Datei: neu geschrieben')
    os.remove(wp)
    os.makedirs(wp)
    ck(m.schutz()['wp_angehalten']['kaputt'] is True, 'WP-Datei ist ein Ordner: angehalten, kaputt')
    st, a_ = post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Nutzer'}, kopf=S)
    ck(st == 200 and os.path.isfile(wp) and a_['wp_angehalten']['kaputt'] is False, 'WP anhalten ueber einen Ordner: Ordner weg, Datei neu')
    os.remove(wp)
    os.symlink(os.path.join(ort, 'gibt_es_nicht.json'), wp)
    ck(m.schutz()['wp_angehalten']['kaputt'] is True, 'WP-Datei toter Symlink: angehalten, kaputt')
    st, a_ = post('/api/v1/not_aus_aufheben', {'von': 'Admin', 'bereich': 'wp'}, kopf=S)
    ck(st == 200 and not os.path.lexists(wp) and m.schutz()['wp_angehalten'] is None, 'WP wieder nach Plan nimmt auch einen toten Symlink weg')
    # --- WP_STEHT_V1: kann die App sie hier anhalten, und steht sie? ---
    class A5:
        st, z, rel, sch, da = 'ha_profil', 'grundbedarf', None, {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.t', 'plus': 3}]}}, True
        dinge = lambda s: [{'platz': 'waermepumpe'}] if s.da else []
        stellweg = lambda s, n: {'platz': 'waermepumpe', 'steller': s.st}
        ziel = lambda s, n: s.z
        geraet = lambda s, i: {'schalten': s.sch, 'ziel': s.zg}
        standort = lambda s: {'antworten': {'frage.wp_relais': s.rel}} if s.rel else {}
        zg = {'art': 'absicht'}
    alt5 = m._basis_holen, m._geraete, m.steller_home
    sh5 = os.path.join(ort, 'sh5'); os.makedirs(os.path.join(sh5, 'treiber', 'sg_ready')); open(os.path.join(sh5, 'treiber', 'sg_ready', 'SCHARF_OK'), 'w').close()
    m._geraete, m.steller_home = lambda: {'geraete': [{'id': 'wp', 'stellweg': 'sg_ready', 'art': 'wp'}]}, sh5

    def h5(scharf=True, kanal=None, **k):
        a5 = A5()
        for n5, w5 in k.items():
            setattr(a5, n5, w5)
        m._basis_holen = lambda: (a5,)
        with open(os.path.join(sh5, 'treiber', 'sg_ready', 'kanal.json'), 'w') as f5:
            json.dump(kanal or {}, f5)
        return m._wp_haelt({'sg_ready': {'scharf': scharf}})
    aus5 = dict(A5.sch, griffe=dict(A5.sch['griffe'], sperren=[{'entity': 'climate.t', 'wert': 'off'}])); tief5 = dict(A5.sch, griffe={'sperren': [{'entity': 'climate.t', 'plus': -5}]})
    kan5 = lambda steht, status='OK', vor=0: {'stand': jetzt_iso(m.uhr() - vor), 'status': status, 'sperre_steht': steht}
    r5 = [h5(), h5(st='evcc'), h5(st='niemand'), h5(sch={'art': 'schalter'}), h5(sch=aus5, scharf=False)]
    ck(all(x5['kann'] is False and x5['warum'] for x5 in r5) and len({x5['warum'] for x5 in r5}) == 5, 'WP_STEHT_V1: ohne Griff sperren, ueber evcc, ohne Steller, am Kontakt, Automatik aus -> nein, je mit Grund')
    ck('Feld \u201eSperren\u201c' in h5()['warum'] and 'Feld \u201eZweites Relais, das sie sperrt\u201c' in h5(rel='ja')['warum'], 'WP_STEHT_V1: das Feld heisst wie auf der Seite, am Relais-Haus anders')
    r5 = h5(); st, a_ = post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Nutzer'}, kopf=S); st5, a5_ = post('/api/v1/not_aus', {'von': 'Jo', 'bereich': 'wp', 'rolle': 'Nutzer'}, kopf=S)
    ck(st == st5 == 409 and a5_['ok'] is False and a5_['grund'] == r5['warum'] and not os.path.lexists(wp), 'WP_STEHT_V1: wo es nicht geht, sagt der Motor nein, keine Datei')
    r5 = [h5(sch=aus5), h5(sch=tief5), h5(st='eigen'), h5(sch={'art': 'schalter'}, z='nie'), h5(sch={'art': 'schalter', 'profil': 'x'}, zg={'art': 'speicher', 'regel': 'stiebel_wpm_sg4_v1'})]
    ck([(x5['kann'], x5['wie'], x5['steht']) for x5 in r5] == [(True, 'aus', None), (True, 'tiefer', None)] + [(True, 'aus', None)] * 3, 'WP_STEHT_V1: mit Griff sperren, eigener Treiber, Kontakt mit Ziel nie, WP mit eigener Regel -> ja (%s)' % r5)
    r5 = [h5(sch=aus5, kanal=x5) for x5 in (kan5(True), kan5(False), kan5(False, 'ABGELEHNT: Mindestlauf bis 10:30'), kan5(True, vor=700))]
    ck([(x5['steht'], x5['wartet']) for x5 in r5] == [(True, False), (False, False), (False, True), (None, False)], 'WP_STEHT_V1: ob sie steht, sagt der Treiber; ein alter Kanal sagt nichts')
    r5 = [h5(sch=aus5, kanal=x5) for x5 in (kan5(False, 'OK: steht auf gesperrt (Absicht)'), kan5(False, 'OK: steht auf normal (Absicht)'), kan5(False, 'OK: Normalzustand -- sperren nicht stellbar: Waermepumpe nur mit dem Waechter in Home Assistant: x'))]
    ck([(x5['steht'], bool(x5['warum'])) for x5 in r5] == [(True, False), (False, False), (False, True)], 'WP_STEHT_V1: schon von Hand aus zaehlt als steht; fehlt der Schutz in Home Assistant, steht das da (%s)' % r5)
    ck(h5(da=False) is None, 'WP_STEHT_V1: ohne Waermepumpe None')
    m._basis_holen, m._geraete, m.steller_home = alt5
    ev = open(os.path.join(ort, 'lauf', 'ereignisse.log'), encoding='utf-8').read()
    ck('SCHUTZ: not_aus wp an (von Jo, Nutzer)' in ev and 'SCHUTZ: not_aus wp aus (von Admin)' in ev and 'SCHUTZ: not_aus wp an (von Jo, Admin); die alte Datei war unlesbar' in ev,
       'ereignisse.log: WP an/aus je eine SCHUTZ-Zeile')


def staende_lernen(home, m=None):   # SELBSTTEST_GERAETE_V1
    """--staende-lernen: misst je Stellweg mit Test (wie der Selbsttest) und schreibt die Werte nach ~/motor/staende.json; nicht Gemessenes bleibt,
    wie es war. Letzte Zeile 'STAENDE OK (n von m gelernt)' rc 0, wenn nichts an einem Lesefehler scheiterte (NICHT EINGERICHTET zaehlt nicht),
    sonst 'STAENDE FEHL ...' rc 1."""
    m = m or Motor(home, laut=True)
    ST = m._st_mod()
    erg = m.selbsttest_geraete(lernen=True)
    if erg.get('fehler'):
        print('STAENDE FEHL %s' % erg['fehler'])
        return 1
    g = ST.lesen(m.ort) or {}
    n_ok, schlecht = 0, []
    for n, e in sorted(erg['stellwege'].items()):
        if e['status'] == 'GEMESSEN':
            g[n] = dict(e['merkmale'])
            n_ok += 1
            print('LERNEN %s: %s' % (n, ' . '.join('%s=%s' % (k, v) for k, v in sorted(e['merkmale'].items()))))
        else:
            print('LERNEN %s: %s (%s)' % (n, e['status'], e['grund']))
            if e['status'] != 'NICHT EINGERICHTET' and 'nicht gebaut' not in e['grund']:
                schlecht.append(n)
    os.makedirs(m.ort, exist_ok=True)
    ST.schreiben(m.ort, g, jetzt_iso(m.uhr()))
    if schlecht:
        print('STAENDE FEHL (%d von %d gelernt; nicht lesbar: %s)' % (n_ok, len(erg['stellwege']), ', '.join(schlecht)))
        return 1
    print('STAENDE OK (%d von %d gelernt)' % (n_ok, len(erg['stellwege'])))
    return 0


def gen24_felder(home, pfad, m=None):   # SELBSTTEST_GERAETE_V1: zum Messen des Firmware-Felds (lesend, unter ~/gen24.lock)
    m = m or Motor(home)
    ST = m._st_mod()
    if m._basis_holen() is None and m.st_gen24 is None:
        print('GEN24-FELDER FEHL %s' % m.basis_fehler)
        return 1
    try:
        j = (m.st_gen24 or m._st_gen24_live)(pfad)
    except Exception as e:
        print('GEN24-FELDER FEHL %s: %s' % (type(e).__name__, str(e)[:160]))
        return 1
    k = ST.kandidaten(j)
    for p, v in k:
        print('FELD %s = %s' % (p, str(v)[:80]))
    print('GEN24-FELDER %d Kandidaten in %s (eintragen: motor.json "gen24_version": {"pfad": "%s", "feld": "<FELD>"})' % (len(k), pfad, pfad))
    return 0


class _HaAttrappe:   # SELBSTTEST_GERAETE_V1: HA-Leser fuer den Selbsttest
    def __init__(s):
        s.tot, s.version, s.platform, s.einheit, s.optionen, s.zst = False, '1.2.3', 'ecoflow_cloud', 'W', ['Prioritize power storage', 'Prioritize power supply', 'X'], 'an'
        s.fehlt, s.reg_weg, s.man_weg = set(), False, False   # Nachbesserung: Lesefehler einzeln (Entity fehlt, Registry/Manifest nicht gefunden)

    def _t(s):
        if s.tot:
            raise OSError('HA antwortet nicht')

    def zustand(s, eid):
        s._t()
        if eid in s.fehlt:
            return None
        if eid == 'select.d2_modus':
            return {'state': s.zst, 'attributes': {'options': list(s.optionen)} if s.optionen is not None else {}}
        return {'state': '800', 'attributes': {'unit_of_measurement': s.einheit if eid == 'number.d2_abgabe' else '%'}}

    def registry(s, eid):
        s._t()
        return None if s.reg_weg else {'platform': s.platform, 'entity_id': eid}

    def manifest(s, d):
        s._t()
        return None if s.man_weg else {'domain': d, 'version': s.version}

    def zu(s):
        pass


FELDER_TEST = {'batteries': ['BAT_M0_SOC_MAX', 'BAT_M0_SOC_MIN', 'BAT_M0_SOC_MODE', 'HYB_BACKUP_RESERVED', 'HYB_EM_MODE', 'HYB_EVU_CHARGEFROMGRID'],
               'timeofuse': ['timeofuse[]', 'timeofuse[].Active', 'timeofuse[].Power', 'timeofuse[].ScheduleType', 'timeofuse[].TimeTable',
                             'timeofuse[].TimeTable.End', 'timeofuse[].TimeTable.Start', 'timeofuse[].Weekdays', 'timeofuse[].Weekdays.Mon']}   # GEN24_FELDER_V1
FELDER_TEST_M = {'gen24.felder.batteries': FELDER_TEST['batteries'], 'gen24.felder.timeofuse': FELDER_TEST['timeofuse']}   # GEN24_FELDER_V1


def _felder_datei(ort, t, teile=None, roh=None, um=None):   # GEN24_FELDER_V1: die Datei, wie gen24_config_poll.py V3 sie schreibt
    p = os.path.join(ort, 'lauf', 'gen24_felder.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if roh is not None:
        open(p, 'w').write(roh)
        return p
    tl = FELDER_TEST if teile is None else teile
    json.dump({'fassung': 'GEN24_FELDER_V1', 'um': jetzt_iso(t) if um is None else um, 'von': 'GEN24_CONFIG_POLL_V3',
               'pfade': {k: (v if isinstance(v, dict) else {'pfad': '/api/config/' + k, 'http': 200, 'felder': list(v)}) for k, v in tl.items()}},
              open(p, 'w'))
    return p


def selbsttest_gen24_felder(ck, tmp):   # GEN24_FELDER_V1
    """GEN24_FELDER_V1 -- adapter hausakku ueber die Feldnamen-Datei von gen24_config_poll.py: lernen, gleich, Werte anders (Felder gleich), Feld
    dazu, Feld weg, uebernehmen, Datei alt/fehlt/kaputt/Zukunft/ohne Zone/Fassung, Teil nicht gelesen, leere Liste, Grund kurz, schutz gezaehlt,
    ohne gen24_version nie eine Anfrage am Gen24"""
    import io
    import contextlib
    hs = os.path.join(tmp, 'hs_felder')
    ort = os.path.join(hs, 'motor')
    os.makedirs(ort)
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    with open(os.path.join(hs, 'ecoflow_ost_manager.py'), 'w') as f:
        f.write("MODES = {'laden': 'Prioritize power storage', 'entladen': 'Prioritize power supply'}\nFAILSAFE = 'Prioritize power storage'\n")
    A = _AnlageAttrappe(os.path.join(hs, 'anlage'))
    H = _HaAttrappe()
    G = {'fragen': 0}

    def gen24(pfad):
        G['fragen'] += 1
        raise OSError('Gen24 darf hier nie gefragt werden')
    uhr = [time.time()]
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(A, _TreiberAttrappe), st_ha=H, st_gen24=gen24, uhr=lambda: uhr[0])
    ST = m._st_mod()
    scp = os.path.join(ort, SCHARF_DATEI)
    fp = _felder_datei(ort, uhr[0])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = staende_lernen(hs, m)
    gl = ST.lesen(ort)
    ck(rc == 0 and gl['hausakku'] == gl['ladeziel'] == FELDER_TEST_M and 'LERNEN hausakku: gen24.felder.batteries=' in buf.getvalue(),
       'Felder: --staende-lernen nimmt die Namenslisten aus der Datei (%s)' % buf.getvalue().strip()[-50:].replace(chr(10), ' '))

    def lage():   # -> (status hausakku, status ladeziel, grund hausakku, Stellwege in scharf.json oder None); raeumt scharf.json weg
        e_ = m.selbsttest_geraete()
        sd = json.load(open(scp))['stellwege'] if os.path.exists(scp) else None
        if sd is not None:
            os.remove(scp)
        return e_['stellwege']['hausakku']['status'], e_['stellwege']['ladeziel']['status'], e_['stellwege']['hausakku']['grund'], sd

    def setze(n, **kw):   # gelernter Stand je Stellweg
        g_ = ST.lesen(ort)
        g_[n] = dict(FELDER_TEST_M, **kw)
        ST.schreiben(ort, g_, jetzt_iso(uhr[0]))
    r = lage()
    ck(r[:2] == ('OK', 'OK') and r[3] is None, 'Felder: gleich -> OK, nichts aus (%s)' % (r[:3],))
    uhr[0] += 3600
    _felder_datei(ort, uhr[0], teile={'batteries': list(reversed(FELDER_TEST['batteries'])), 'timeofuse': FELDER_TEST['timeofuse']})
    r = lage()
    ck(r[:2] == ('OK', 'OK') and r[3] is None, 'Felder: neue Datei eine Stunde spaeter, andere Reihenfolge (Werte geaendert, Felder gleich) -> OK')
    _felder_datei(ort, uhr[0], teile=dict(FELDER_TEST, batteries=FELDER_TEST['batteries'] + ['HYB_NEU_X']))
    r = lage()
    ck(r[0] == r[1] == 'UNBEKANNT' and r[2] == 'Selbsttest: gen24.felder.batteries dazu: HYB_NEU_X (unbekannt)' and r[3] is not None
       and r[3]['hausakku']['grund'] == r[2] and r[3]['ladeziel']['von'] == 'Motor' and 'd2' not in r[3],
       'Felder: ein Feld dazu -> Hausakku und Ladeziel aus, der Grund nennt das Feld (%s)' % r[2])
    _felder_datei(ort, uhr[0], teile=dict(FELDER_TEST, timeofuse=[x for x in FELDER_TEST['timeofuse'] if x != 'timeofuse[].Power']))
    r = lage()
    ck(r[0] == r[1] == 'UNBEKANNT' and r[2] == 'Selbsttest: gen24.felder.timeofuse weg: timeofuse[].Power (unbekannt)' and r[3] is not None,
       'Felder: ein Feld weg -> aus (%s)' % r[2])
    _felder_datei(ort, uhr[0], teile={'batteries': FELDER_TEST['batteries'][1:] + ['BAT_NEU'], 'timeofuse': FELDER_TEST['timeofuse']})
    r = lage()
    ck(r[0] == 'UNBEKANNT' and r[2] == 'Selbsttest: gen24.felder.batteries dazu: BAT_NEU; weg: BAT_M0_SOC_MAX (unbekannt)', 'Felder: umbenannt -> dazu und weg (%s)' % r[2])
    _felder_datei(ort, uhr[0], teile=dict(FELDER_TEST, batteries=FELDER_TEST['batteries'] + ['HYB_NEUES_FELD_%02d' % i for i in range(30)]))
    r = lage()
    ck(r[0] == 'UNBEKANNT' and len(r[2]) <= 160 and r[2].endswith(' +28 (unbekannt)') and r[3]['hausakku']['grund'] == r[2],
       'Felder: 30 dazu -> Grund hoechstens 160 Zeichen, die uebrigen gezaehlt (%d: %s)' % (len(r[2]), r[2][-40:]))
    m.selbsttest_geraete()   # wieder UNBEKANNT mit 30 dazu; an nach einem Test: die gemessenen Listen gelten
    m._staende_uebernehmen('hausakku', 'Admin')
    if os.path.exists(scp):
        os.remove(scp)
    ck(len(ST.lesen(ort)['hausakku']['gen24.felder.batteries']) == 36 and lage()[0] == 'OK',
       'Felder: uebernehmen nach dem An -> die neue Liste in staende.json, danach OK')
    setze('hausakku')
    _felder_datei(ort, uhr[0] - 27 * 3600)
    r = lage()
    ck(r[0] == r[1] == 'NICHT PRUEFBAR' and '27 h alt' in r[2] and r[3] is None, 'Felder: Datei 27 h alt -> nicht pruefbar, nichts aus (%s)' % r[2])
    _felder_datei(ort, uhr[0] - 25 * 3600)
    ck(lage()[:2] == ('OK', 'OK'), 'Felder: Datei 25 h alt -> noch OK (Grenze 26 h)')
    for text, kw, soll in (('Datei kaputt', dict(roh='{'), 'Datei unlesbar'),
                           ('falsche Fassung', dict(roh=json.dumps({'fassung': 'X', 'um': jetzt_iso(uhr[0]), 'pfade': {}})), 'Fassung'),
                           ('Zeitstempel in der Zukunft', dict(um=jetzt_iso(uhr[0] + 3600)), 'Zukunft'),
                           ('Zeitstempel ohne Zone', dict(um='2026-12-01T06:20:00'), 'Zeitstempel'),
                           ('Zeitfenster nicht gelesen', dict(teile=dict(FELDER_TEST, timeofuse={'http': 500, 'fehler': 'HTTP 500'})), 'timeofuse nicht gelesen (HTTP 500)'),
                           ('Fehler mit alter Liste', dict(teile=dict(FELDER_TEST, timeofuse={'fehler': 'ConnectionError', 'felder': FELDER_TEST['timeofuse']})), 'nicht gelesen'),
                           ('Teil ohne Felder', dict(teile=dict(FELDER_TEST, batteries={'http': 200, 'felder': []})), 'batteries nicht gelesen (ohne Felder)'),
                           ('Teil fehlt', dict(teile={'batteries': FELDER_TEST['batteries']}), 'timeofuse fehlt'),
                           ('Datei fehlt', None, 'Datei fehlt')):
        if kw is None:
            os.remove(fp)
        else:
            _felder_datei(ort, uhr[0], **kw)
        r = lage()
        ck(r[0] == r[1] == 'NICHT PRUEFBAR' and soll in r[2] and r[3] is None, 'Felder: %s -> nicht pruefbar, nichts aus (%s)' % (text, r[2]))
    _felder_datei(ort, uhr[0], teile=dict(FELDER_TEST, timeofuse=['timeofuse[leer]']))
    ck(lage()[:2] == ('OK', 'OK'), 'Felder: Zeitfenster-Liste heute leer -> OK (die Elementnamen sind nicht sichtbar)')
    _felder_datei(ort, uhr[0], teile={'batteries': FELDER_TEST['batteries'] + ['HYB_NEU_X'], 'timeofuse': ['timeofuse[leer]']})
    r = lage()
    ck(r[0] == 'UNBEKANNT' and 'dazu: HYB_NEU_X' in r[2], 'Felder: Liste leer und ein Feld dazu -> die leere Liste verdeckt nur ihre Elemente (%s)' % r[2])
    setze('hausakku', **{'gen24.felder.timeofuse': ['timeofuse[leer]']})
    _felder_datei(ort, uhr[0])
    ck(lage()[:2] == ('OK', 'OK'), 'Felder: gelernt mit leerer Liste, heute voll -> OK')
    setze('hausakku')
    ck(ST.felder_diff(['a', 'l[]', 'l[].x', 'l[].t[leer]'], ['a', 'l[]', 'l[].y', 'l[].t[]', 'l[].t[].z']) == (['l[].y'], ['l[].x'])
       and ST.felder_diff(['a'], ['a', 'b[leer]']) == (['b[]'], []), 'Felder: felder_diff verschachtelt (leere innere Liste, [leer] = [])')
    m.selbsttest_geraete()
    sm = m.schutz()['selbsttest']['stellwege']['hausakku']['merkmale']
    ck(sm == {'gen24.felder.batteries': '6 Felder', 'gen24.felder.timeofuse': '9 Felder'} and m.st_ergebnis['stellwege']['hausakku']['merkmale'] == FELDER_TEST_M
       and m.schutz()['selbsttest']['stellwege']['d2']['merkmale']['integration'] == 'ecoflow_cloud',
       'Felder: schutz.selbsttest zaehlt die Namen (%s), das Ergebnis traegt die Listen' % sm)
    m.cfg = dict(m.cfg, gen24_version={'pfad': 7})
    r = lage()
    ck(r[0] == 'NICHT PRUEFBAR' and 'gen24_version unlesbar' in r[2] and r[3] is None, 'Felder: gen24_version-Eintrag kaputt -> nicht pruefbar (verdeckt nichts still) (%s)' % r[2])
    m.cfg = dict(m.cfg, gen24_version=None)
    ck(G['fragen'] == 0, 'Felder: ohne gen24_version nie eine Anfrage am Gen24 (%d)' % G['fragen'])
    alt_mh = ST.messen_hausakku   # der Motor behandelt NICHT EINGERICHTET weiter still (heute wirft es kein Adapter -- gestellt)
    ST.messen_hausakku = lambda *a_: (_ for _ in ()).throw(ST.NichtEingerichtet('gestellt: nicht eingerichtet'))
    try:
        m.st_folge = {}
        for i in range(3):
            r = lage()
    finally:
        ST.messen_hausakku = alt_mh
    ck(r[0] == 'NICHT EINGERICHTET' and r[2] == 'gestellt: nicht eingerichtet' and r[3] is None and m.st_folge.get('hausakku') == 0 and m._st_warnung() == '',
       'Felder: eine Messung NICHT EINGERICHTET (dreimal) -> still: kein Abschalten, keine WARNUNG (%s)' % (r[:3],))


def _evcc_motor(tmp, name, ST=None):   # EVCC_STAND_V1: Motor mit Attrappen; hausakku mit Steller evcc, ladeziel eigen (Gen24-Felder gut)
    hs = os.path.join(tmp, name)
    ort = os.path.join(hs, 'motor')
    os.makedirs(ort)
    _felder_datei(ort, time.time())
    json.dump({'port': 0, 'bind': '127.0.0.1'}, open(os.path.join(ort, 'motor.json'), 'w'))
    with open(os.path.join(hs, 'ecoflow_ost_manager.py'), 'w') as f:
        f.write("MODES = {'laden': 'Prioritize power storage', 'entladen': 'Prioritize power supply'}\nFAILSAFE = 'Prioritize power storage'\n")
    A = _AnlageAttrappe(os.path.join(hs, 'anlage'))
    A.steller['hausakku'] = 'evcc'
    EV = {'st': None, 'tot': False, 'fragen': 0}

    def evcc():
        EV['fragen'] += 1
        if EV['tot']:
            raise OSError('evcc antwortet nicht')
        return json.loads(json.dumps(EV['st']))
    uhr = [time.time()]
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(A, _TreiberAttrappe), st_ha=_HaAttrappe(), st_gen24=lambda p_: {}, st_evcc=evcc, uhr=lambda: uhr[0])
    if ST is not None:
        m._st_mod = lambda: ST
    return m, A, EV, uhr, ort


def _evcc_lagen(tmp, name, ST=None, mut=None):   # EVCC_STAND_V1: die Proben (i)-(iv) am Motor bis 'aus' -> [(probe, ok)]
    m, A, EV, uhr, ort = _evcc_motor(tmp, name, ST)
    if mut is not None:
        mut(m)
    S = m._st_mod()
    scp = os.path.join(ort, SCHARF_DATEI)
    aus = lambda: (scharf_lesen(ort) or {}).get('hausakku', {}).get('scharf') is False
    sw_ = lambda k: (scharf_lesen(ort) or {}).get('hausakku', {}).get(k)   # wirft nie: ein Mutant soll an der Probe rot werden

    def weg():
        if os.path.exists(scp):
            os.remove(scp)
    r = []

    def lauf(st, lernen=False):
        EV['st'] = st
        e = m.selbsttest_geraete(lernen=lernen)
        return e['stellwege']['hausakku'], e['stellwege']['ladeziel']['status']
    e, lz = lauf(S.evcc_attrappe())
    r.append(('(i) gepruefte Fassung nach dem Start -> OK ohne gelernten Stand, nichts aus; Ladeziel (eigen) wie bisher (nicht gelernt)',
              e['status'] == 'OK' and not os.path.exists(scp) and lz == 'NICHT PRUEFBAR' and e['merkmale'].get('evcc.version') == '0.319.0'))
    e, lz = lauf(S.evcc_attrappe('0.320.0', modi=S.MODI_0320))
    r.append(('(i) gepruefte Fassung 0.320.0 (halten = holddischarge) -> OK ohne gelernten Stand, nichts aus', e['status'] == 'OK' and not os.path.exists(scp)))
    e, lz = lauf(S.evcc_attrappe('0.321.0'))
    r.append(('(ii) 0.321.0 ohne gelernten Stand -> UNBEKANNT, Stellweg aus mit Grund, Ladeziel nicht', e['status'] == 'UNBEKANNT' and aus()
              and sw_('grund') == 'Selbsttest: evcc 0.321.0 nicht geprueft' and 'ladeziel' not in (scharf_lesen(ort) or {})))
    m.herzschlag, m.crontab['md5'] = uhr[0], 'x'
    z = m.zustand()
    r.append(('(ii) WARNUNG nennt den Grund', z['status'] == 'WARNUNG' and 'evcc 0.321.0 nicht geprueft' in z['grund']))
    weg()
    e, _lz = lauf(S.evcc_attrappe(modi=('normal', 'charge')))
    r.append(('(iii) Modus hold fehlt -> UNBEKANNT, aus', e['status'] == 'UNBEKANNT' and aus() and 'Modus fehlt: halten' in e['grund']))
    weg()
    e, _lz = lauf(S.evcc_attrappe(ohne=('optimizer',)))
    r.append(('(iii) Feld optimizer fehlt -> UNBEKANNT, aus', e['status'] == 'UNBEKANNT' and aus() and 'Feld fehlt: optimizer' in e['grund']))
    weg()
    m.st_folge = {}
    EV['tot'] = True
    for _i in range(3):
        e, _lz = lauf(S.evcc_attrappe())
    EV['tot'] = False
    r.append(('evcc nicht erreichbar (dreimal) -> NICHT PRUEFBAR, nie aus, WARNUNG', e['status'] == 'NICHT PRUEFBAR' and not os.path.exists(scp)
              and m.st_folge.get('hausakku') == 3 and 'in Folge nicht pr' in m._st_warnung()))
    e, _lz = lauf(S.evcc_attrappe(batterie=False))
    r.append(('evcc startet (keine Batterie in /api/state), Fassung bekannt -> NICHT PRUEFBAR, nicht aus', e['status'] == 'NICHT PRUEFBAR'
              and not os.path.exists(scp) and m.st_folge.get('hausakku') == 4))
    e, _lz = lauf({})
    e2_, _lz = lauf(S.evcc_attrappe('0.321.0', ohne=('batteryMode', 'interval')))
    r.append(('VOLLSTAENDIG_V1 leere Antwort und 0.321.0 ohne batteryMode/interval (evcc startet): NICHT PRUEFBAR, nicht aus', e['status'] == 'NICHT PRUEFBAR'
              and e2_['status'] == 'NICHT PRUEFBAR' and 'unvollstaendig' in e2_['grund'] and not os.path.exists(scp)))
    e, _lz = lauf(S.evcc_attrappe())
    r.append(('danach OK, Folge 0', e['status'] == 'OK' and m.st_folge.get('hausakku') == 0))
    # (iv) aus wegen 0.321.0, Stellweg-Test (Steller evcc) juenger als das Abschalten -> an, Stand gelernt -> OK
    e, _lz = lauf(S.evcc_attrappe('0.321.0'))
    seit = sw_('seit') or jetzt_iso(uhr[0])
    tdir = os.path.join(m.home, 'einrichtung', 'stellweg_test')
    os.makedirs(tdir, exist_ok=True)
    tp = os.path.join(tdir, 't_hausakku.json')
    json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'hausakku', 'steller': 'evcc', 'ergebnis': 'bestanden'}, open(tp, 'w'))
    t_ = dt.datetime.fromisoformat(seit).timestamp() + 5
    os.utime(tp, (t_, t_))
    ok_, g_ = m.an_pruefen('hausakku', (scharf_lesen(ort) or {}).get('hausakku'))
    m._staende_uebernehmen('hausakku', 'Admin') if ok_ else None
    gl = (S.lesen(ort) or {}).get('hausakku') or {}
    weg()
    e, _lz = lauf(S.evcc_attrappe('0.321.0'))
    r.append(('(iv) nach bestandenem Test (juenger als das Abschalten) gelernt -> 0.321.0 OK', ok_ and gl.get('evcc.version') == '0.321.0'
              and e['status'] == 'OK' and not os.path.exists(scp)))
    e, _lz = lauf(S.evcc_attrappe('0.321.0', ext='unknown'))
    e2, _lz = lauf(S.evcc_attrappe('0.321.0'))
    r.append(('(iv) gelernt: mit und ohne batteryModeExternal (Neustart) OK', e['status'] == e2['status'] == 'OK' and not os.path.exists(scp)))
    e, _lz = lauf(S.evcc_attrappe('0.321.0', modi=('normal', 'hold')))
    r.append(('(iv) gelernt, Modusliste anders -> UNBEKANNT', e['status'] == 'UNBEKANNT' and aus()))
    weg()
    e, _lz = lauf(S.evcc_attrappe('0.321.1'))
    r.append(('(iv) gelernt 0.321.0, heute 0.321.1 -> UNBEKANNT', e['status'] == 'UNBEKANNT' and e['grund'] == 'Selbsttest: evcc 0.321.1 nicht geprueft'))
    weg()
    return r


def selbsttest_evcc_stand(ck, tmp):   # EVCC_STAND_V1
    """EVCC_STAND_V1 -- (i) gepruefte Fassung OK, (ii) 0.321.0 ohne gelernten Stand -> UNBEKANNT -> aus, (iii) Modus/Feld fehlt -> UNBEKANNT,
    (iv) nach bestandenem Test gelernt -> OK; nicht erreichbar/evcc startet -> NICHT PRUEFBAR; Lernen; der Live-Leser an einem Wegwerf-Server
    (127.0.0.1); Mutanten von staende.py (Vergleich aus, Liste leer, Modus-Pruefung aus, ...) muessen rot werden."""
    import http.server
    import threading as th_
    import io
    import contextlib
    for t_, b_ in _evcc_lagen(tmp, 'ev_echt'):
        ck(b_, 'evcc: %s' % t_)
    # Lernen (--staende-lernen): 0.321.0 vollstaendig -> gelernt; ohne Batterie -> nicht lernbar
    m, A, EV, uhr, ort = _evcc_motor(tmp, 'ev_lernen')
    S = m._st_mod()
    EV['st'] = S.evcc_attrappe('0.321.0')
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = staende_lernen(m.home, m)
    gl = (S.lesen(ort) or {}).get('hausakku') or {}
    ck(rc == 0 and gl.get('evcc.version') == '0.321.0' and gl.get('evcc.modi') == ['charge', 'hold', 'holdcharge', 'normal']
       and 'LERNEN hausakku: evcc.' in buf.getvalue(), 'evcc: --staende-lernen lernt den Stand (%s)' % buf.getvalue().strip()[-60:].replace(chr(10), ' '))
    EV['st'] = S.evcc_attrappe('0.321.0', batterie=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = staende_lernen(m.home, m)
    ck(rc == 1 and 'LERNEN hausakku: NICHT PRUEFBAR' in buf.getvalue() and (S.lesen(ort) or {}).get('hausakku', {}).get('evcc.version') == '0.321.0',
       'evcc: --staende-lernen ohne Batterie -> nicht lernbar, der alte Stand bleibt')
    sch = m.schutz()['selbsttest']['stellwege']
    m.selbsttest_geraete()
    sch = m.schutz()['selbsttest']['stellwege']['hausakku']
    ck(sch['merkmale'].get('evcc.modi') is None and sch['status'] == 'NICHT PRUEFBAR', 'evcc: schutz.selbsttest zeigt den Lauf (%s)' % sch.get('grund'))
    EV['st'] = S.evcc_attrappe()
    m.selbsttest_geraete()
    sch = m.schutz()['selbsttest']['stellwege']['hausakku']
    ck(sch['status'] == 'OK' and sch['merkmale'].get('evcc.modi') == 'charge, hold, holdcharge, normal', 'evcc: schutz.selbsttest zeigt die Modi als Text (%s)' % sch['merkmale'].get('evcc.modi'))
    # Live-Leser: EVCC_URL (Umgebung vor ~/.wp_env), Anfrage wie treiber_evcc, an einem Wegwerf-Server auf 127.0.0.1
    ANT = {'code': 200, 'body': json.dumps(S.evcc_attrappe()).encode()}

    class H_(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            s.send_response(ANT['code'] if s.path == '/api/state' else 404)
            s.send_header('Content-Type', 'application/json')
            s.end_headers()
            s.wfile.write(ANT['body'] if s.path == '/api/state' else b'{}')

        def log_message(s, *a):
            pass
    srv = http.server.HTTPServer(('127.0.0.1', 0), H_)
    th_.Thread(target=srv.serve_forever, daemon=True).start()
    ml, A2, _EV, _u, ort2 = _evcc_motor(tmp, 'ev_live')
    ml.st_evcc = None
    alt = os.environ.pop('EVCC_URL', None)
    wpe = os.path.join(ml.home, '.wp_env')
    try:
        lagen = []
        for text, inhalt, code, body, soll, im_grund in (
                ('Adresse aus ~/.wp_env', 'EVCC_URL=http://127.0.0.1:%d\n' % srv.server_address[1], 200, None, 'OK', ''),
                ('keine Adresse', 'HASS_URL=http://192.0.2.1:8123\n', 200, None, 'NICHT PRUEFBAR', 'evcc-Adresse fehlt'),
                ('Adresse mit Pfad', 'EVCC_URL=http://127.0.0.1:%d/api\n' % srv.server_address[1], 200, None, 'NICHT PRUEFBAR', 'evcc-Adresse unbrauchbar'),
                ('HTTP 500', 'EVCC_URL=http://127.0.0.1:%d\n' % srv.server_address[1], 500, None, 'NICHT PRUEFBAR', 'HTTP 500'),
                ('kein JSON', 'EVCC_URL=http://127.0.0.1:%d\n' % srv.server_address[1], 200, b'<html>', 'NICHT PRUEFBAR', 'kein JSON'),
                ('nicht erreichbar', 'EVCC_URL=http://127.0.0.1:1\n', 200, None, 'NICHT PRUEFBAR', 'evcc nicht erreichbar'),
                ('0.321.0 live', 'EVCC_URL=http://127.0.0.1:%d\n' % srv.server_address[1], 200, json.dumps(S.evcc_attrappe('0.321.0')).encode(), 'UNBEKANNT', 'evcc 0.321.0 nicht geprueft')):
            with open(wpe, 'w') as f:
                f.write(inhalt)
            ANT['code'], ANT['body'] = code, body if body is not None else json.dumps(S.evcc_attrappe()).encode()
            e = ml.selbsttest_geraete()['stellwege']['hausakku']
            lagen.append((text, e['status'] == soll and im_grund in e['grund'] and '127.0.0.1' not in e['grund'], e['status'], e['grund'][:50]))
        ck(all(x[1] for x in lagen), 'evcc: Live-Leser an %d Lagen (Adresse, Pfad, HTTP, JSON, Netz, Fassung), der Grund nennt nie die Adresse %s'
           % (len(lagen), [x for x in lagen if not x[1]][:2]))
        os.environ['EVCC_URL'] = 'http://127.0.0.1:%d' % srv.server_address[1]
        with open(wpe, 'w') as f:
            f.write('EVCC_URL=http://127.0.0.1:1\n')
        ANT['code'], ANT['body'] = 200, json.dumps(S.evcc_attrappe()).encode()
        ck(ml.selbsttest_geraete()['stellwege']['hausakku']['status'] == 'OK', 'evcc: EVCC_URL der Umgebung geht vor ~/.wp_env')
    finally:
        os.environ.pop('EVCC_URL', None)
        os.environ.update({'EVCC_URL': alt} if alt is not None else {})
        srv.shutdown()
    # Mutanten: die Schutzpruefung ausgeschaltet -> mindestens eine Probe am Motor rot
    rot = []
    for name, _a, _n in S.MUTANTEN:
        try:
            r_ = [t_ for t_, b_ in _evcc_lagen(tmp, 'ev_mut_%d' % len(rot), S.mutant_laden(name)) if not b_]
        except Exception as x_:
            r_ = ['wirft %s' % type(x_).__name__]
        rot.append((name, r_[0][:60] if r_ else None))
    for name, mu in (('UNBEKANNT schaltet nicht ab', lambda m_: setattr(m_, '_selbsttest_aus', lambda *a_: None)),
                     ('Steller evcc nicht erkannt (Adapter-Weg)', lambda m_: setattr(m_, '_st_evcc_te', lambda: (_ for _ in ()).throw(ImportError('aus'))))):
        try:
            r_ = [t_ for t_, b_ in _evcc_lagen(tmp, 'ev_mut_%d' % len(rot), None, mu) if not b_]
        except Exception as x_:
            r_ = ['wirft %s' % type(x_).__name__]
        rot.append((name, r_[0][:60] if r_ else None))
    ck(all(x[1] for x in rot) and len(rot) == len(S.MUTANTEN) + 2, 'evcc: Mutanten am Motor %d rot / %d %s' % (sum(1 for x in rot if x[1]), len(rot), rot))
    # Referenzstandort: kein Stellweg mit Steller evcc -> keine Anfrage an evcc
    m3, A3, EV3, _u3, _o3 = _evcc_motor(tmp, 'ev_ref')
    A3.steller['hausakku'] = 'eigen'
    m3.selbsttest_geraete()
    ck(EV3['fragen'] == 0, 'evcc: ohne Steller evcc fragt der Selbsttest evcc nie')


def _geraete_app_lagen(tmp, name, mut=None):   # GERAETE_APP_V1: der Motor der App (selbsttest_nur_gelernte, eigenes Steller-Heim) -> [(probe, ok)]
    hs = os.path.join(tmp, name)
    sh = os.path.join(tmp, name + '_kette')
    ort = os.path.join(hs, 'motor')
    os.makedirs(ort)
    os.makedirs(sh)
    json.dump({'port': 0, 'bind': '127.0.0.1', 'selbsttest_geraete': True, 'selbsttest_nur_gelernte': True}, open(os.path.join(ort, 'motor.json'), 'w'))
    W = "MODES = {'laden': 'Prioritize power storage', 'entladen': 'Prioritize power supply'}\nFAILSAFE = 'Prioritize power storage'\n"
    A = _AnlageAttrappe(os.path.join(hs, 'anlage'))
    H = _HaAttrappe()
    H.optionen = ['Prioritize power storage', 'Prioritize power supply']
    uhr = [time.time()]
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(A, _TreiberAttrappe), st_ha=H, st_gen24=lambda p_: {}, uhr=lambda: uhr[0])
    m.steller_home = sh
    if mut is not None:
        mut(m)
    ST = m._st_mod()
    r = []

    def lauf():
        e = m.selbsttest_geraete()
        return {n_: e['stellwege'][n_]['status'] for n_ in ('d2', 'hausakku', 'ladeziel')}, e
    m.st_folge = {}
    for _i in range(3):
        st0, _e = lauf()
    r.append(('ohne staende.json: alle NICHT EINGERICHTET, dreimal ohne WARNUNG, nichts aus', set(st0.values()) == {'NICHT EINGERICHTET'}
              and m._st_warnung() == '' and not os.path.exists(os.path.join(ort, SCHARF_DATEI))))
    ST.schreiben(ort, {'d2': {'integration': 'ecoflow_cloud', 'integration_version': '1.2.3', 'modus.optionen': 'alle Woerter da',
                              'abgabe.einheit': 'W', 'ladegrenze.einheit': '%'}, 'hausakku': dict(FELDER_TEST_M), 'ladeziel': dict(FELDER_TEST_M)}, jetzt_iso(uhr[0]))
    st1, e1 = lauf()
    r.append(('gelernt, aber Manager und Feldnamen-Datei an diesem Standort nicht da: NICHT EINGERICHTET (still)', set(st1.values()) == {'NICHT EINGERICHTET'}
              and 'ecoflow_ost_manager.py laeuft' in e1['stellwege']['d2']['grund'] and 'gen24_config_poll laeuft' in e1['stellwege']['hausakku']['grund']))
    open(os.path.join(hs, 'ecoflow_ost_manager.py'), 'w').write(W)   # im HOME -- in der App nicht der Ort des Managers
    st1b, _e = lauf()
    r.append(('Manager nur im HOME (nicht im Steller-Heim): d2 bleibt NICHT EINGERICHTET', st1b['d2'] == 'NICHT EINGERICHTET'))
    open(os.path.join(sh, 'ecoflow_ost_manager.py'), 'w').write(W)
    _felder_datei(ort, time.time())
    m.st_folge = {}
    for _i in range(3):
        st2, _e = lauf()
    r.append(('Manager im Steller-Heim, Feldnamen da: d2, hausakku, ladeziel OK, keine WARNUNG', set(st2.values()) == {'OK'} and m._st_warnung() == ''))
    H.version = '1.2.4'
    st3, e3 = lauf()
    sd = scharf_lesen(ort) or {}
    r.append(('d2 Version anders: UNBEKANNT -> aus (Schutz wirkt in der App)', st3['d2'] == 'UNBEKANNT' and (sd.get('d2') or {}).get('scharf') is False))
    H.version = '1.2.3'
    if os.path.exists(os.path.join(ort, SCHARF_DATEI)):
        os.remove(os.path.join(ort, SCHARF_DATEI))
    _felder_datei(ort, time.time() - 27 * 3600)
    st4, _e = lauf()
    r.append(('Feldnamen-Datei 27 h alt (Poll laeuft nicht mehr): NICHT PRUEFBAR, nicht still', st4['hausakku'] == 'NICHT PRUEFBAR'))
    _felder_datei(ort, time.time())
    os.remove(os.path.join(sh, 'ecoflow_ost_manager.py'))
    os.symlink(os.path.join(hs, 'ecoflow_ost_manager.py'), os.path.join(sh, 'ecoflow_ost_manager.py'))
    st5, e5 = lauf()
    r.append(('Manager im Steller-Heim ist ein Verweis: nicht gelesen (NICHT PRUEFBAR)', st5['d2'] == 'NICHT PRUEFBAR' and 'Verweis' in e5['stellwege']['d2']['grund']))
    return r


def selbsttest_geraete_app(ck, tmp):   # GERAETE_APP_V1
    """GERAETE_APP_V1 -- Motor der App: nur gelernte, an diesem Standort gelesene Teile; Rechner (ohne den Schluessel) wie V11 (selbsttest_staende);
    Mutanten (Schluessel ueberhoert, Manager aus dem HOME) muessen rot werden."""
    for t_, b_ in _geraete_app_lagen(tmp, 'ga_echt'):
        ck(b_, 'GERAETE_APP: %s' % t_)
    rot = []
    for name, mu in (('selbsttest_nur_gelernte ueberhoert', lambda m_: setattr(m_, 'cfg', dict(m_.cfg, selbsttest_nur_gelernte=False))),
                     ('Manager aus dem HOME statt dem Steller-Heim', lambda m_: setattr(m_, '_st_manager', lambda: os.path.join(m_.home, 'ecoflow_ost_manager.py')))):
        try:
            r_ = [t_ for t_, b_ in _geraete_app_lagen(tmp, 'ga_mut_%d' % len(rot), mu) if not b_]
        except Exception as x_:
            r_ = ['wirft %s' % type(x_).__name__]
        rot.append((name, r_[0][:60] if r_ else None))
    ck(all(x[1] for x in rot), 'GERAETE_APP: Mutanten am Motor %d rot / %d %s' % (sum(1 for x in rot if x[1]), len(rot), rot))


def selbsttest_staende(ck, tmp):
    """19 SELBSTTEST_GERAETE_V1 und LERNZUSTAND_V1 -- Lernen, OK, Version gefaelscht, Feld umbenannt, Optionsliste ohne Wort, nicht pruefbar
    (kein Abschalten, dreimal WARNUNG), wieder an nur mit juengerem Test (Werte uebernommen), Takt, /api/v1/lernen"""
    import http.client
    import io
    import contextlib
    hs = os.path.join(tmp, 'hs_staende')
    ort = os.path.join(hs, 'motor')
    os.makedirs(ort)
    _felder_datei(ort, time.time())   # GEN24_FELDER_V1: die Feldnamen-Datei von gen24_config_poll (gut, frisch)
    json.dump({'port': 0, 'bind': '127.0.0.1', 'gen24_version': {'pfad': '/components/readable', 'feld': 'Body.Data.0.attributes.sw'}},
              open(os.path.join(ort, 'motor.json'), 'w'))
    with open(os.path.join(hs, 'ecoflow_ost_manager.py'), 'w') as f:
        f.write("MODES = {'laden': 'Prioritize power storage', 'entladen': 'Prioritize power supply'}\nFAILSAFE = 'Prioritize power storage'\n"
                "VERT_AUFTRAG = {'supply': 'Prioritize power supply', 'storage': 'Prioritize power storage'}\nANDERES = {'x': 'nicht gebraucht'}\n")
    A = _AnlageAttrappe(os.path.join(hs, 'anlage'))
    H = _HaAttrappe()
    G = {'fw': '1.30.7-1', 'tot': False, 'fragen': 0}

    def gen24(pfad):
        G['fragen'] += 1
        if G['tot']:
            raise OSError('Gen24 antwortet nicht')
        return {'Body': {'Data': {'0': {'attributes': {'sw': G['fw']} if G['fw'] is not None else {'sw_neu': '2.0'}}}}}
    uhr = [time.time()]
    m = Motor(hs, crontab=lambda: CRONTAB_TEST, journal=lambda s_, b=None: [], syslog=lambda s_: None, port=0, bind='127.0.0.1',
              basis=(A, _TreiberAttrappe), st_ha=H, st_gen24=gen24, uhr=lambda: uhr[0])
    scp = os.path.join(ort, SCHARF_DATEI)
    ST = m._st_mod()
    ck(ST.manager_woerter(os.path.join(hs, 'ecoflow_ost_manager.py')) == ['Prioritize power storage', 'Prioritize power supply'],
       'Options-Woerter aus dem Manager (MODES, VERT_AUFTRAG, FAILSAFE; Schluessel und andere Namen nicht)')
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = staende_lernen(hs, m)
    gl = ST.lesen(ort)
    ck(rc == 0 and buf.getvalue().strip().splitlines()[-1] == 'STAENDE OK (3 von 3 gelernt)' and gl['d2'] == {
        'integration': 'ecoflow_cloud', 'integration_version': '1.2.3', 'modus.optionen': 'alle Woerter da',
        'abgabe.einheit': 'W', 'ladegrenze.einheit': '%'} and gl['hausakku'] == gl['ladeziel'] == dict(FELDER_TEST_M, **{'gen24.firmware': '1.30.7-1'})   # GEN24_FELDER_V1
       and 'LERNEN d2: abgabe.einheit=W' in buf.getvalue() and G['fragen'] == 1, '--staende-lernen: staende.json mit den Werten, Ausgabe nennt sie, Gen24 einmal gefragt (%s)' % buf.getvalue().strip()[-60:].replace(chr(10), ' '))
    e = m.selbsttest_geraete()
    ck(all(e['stellwege'][n]['status'] == 'OK' for n in ('hausakku', 'ladeziel', 'd2')) and not os.path.exists(scp) and m._st_warnung() == '',
       'Selbsttest: alles bekannt -> OK, nichts aus, keine WARNUNG')
    ck(m.schutz()['selbsttest']['stellwege']['d2']['status'] == 'OK' and m.schutz()['selbsttest']['um'] == e['um'], 'Zustand schutz.selbsttest')
    H.version = '1.2.4'
    e = m.selbsttest_geraete()
    sd = json.load(open(scp))['stellwege']
    ck(e['stellwege']['d2']['status'] == 'UNBEKANNT' and sd['d2']['grund'] == 'Selbsttest: integration_version 1.2.3 -> 1.2.4 (unbekannt)'
       and sd['d2']['von'] == 'Motor' and 'hausakku' not in sd and e['stellwege']['hausakku']['status'] == 'OK',
       'Version gefaelscht -> d2 aus mit Grund, die anderen bleiben (%s)' % sd.get('d2', {}).get('grund'))
    m.herzschlag, m.crontab['md5'] = uhr[0], 'x'
    z = m.zustand()
    ck(z['status'] == 'WARNUNG' and z['grund'].startswith('Zusatzakku nach einem Update im Grundzustand: Selbsttest: integration_version'), 'WARNUNG (%s)' % z['grund'])
    G['fw'] = None
    e = m.selbsttest_geraete()
    sd = json.load(open(scp))['stellwege']
    ck(e['stellwege']['hausakku']['status'] == 'UNBEKANNT' and sd['hausakku']['grund'] == 'Selbsttest: gen24.firmware 1.30.7-1 -> fehlt (unbekannt)'
       and sd['ladeziel']['grund'] == sd['hausakku']['grund'], 'Feld umbenannt -> Hausakku und Ladeziel aus')
    os.remove(scp)
    G['fw'] = '1.30.7-1'
    H.version, H.optionen = '1.2.3', ['Prioritize power storage']
    e = m.selbsttest_geraete()
    ck(e['stellwege']['d2']['status'] == 'UNBEKANNT' and json.load(open(scp))['stellwege']['d2']['grund'] ==
       'Selbsttest: modus.optionen alle Woerter da -> fehlt: Prioritize power supply (unbekannt)', 'Optionsliste ohne ein gebrauchtes Wort -> aus')
    os.remove(scp)
    H.optionen = ['Prioritize power storage', 'Prioritize power supply']
    H.einheit = 'kW'
    ck(m.selbsttest_geraete()['stellwege']['d2']['status'] == 'UNBEKANNT', 'Einheit W -> kW -> unbekannt')
    os.remove(scp)
    H.einheit = 'W'
    m.st_folge = {}
    H.tot, G['tot'] = True, True
    for i in range(3):
        e = m.selbsttest_geraete()
    ck(all(e['stellwege'][n]['status'] == 'NICHT PRUEFBAR' for n in ('hausakku', 'ladeziel', 'd2')) and not os.path.exists(scp)
       and m.st_folge == {'hausakku': 3, 'ladeziel': 3, 'd2': 3} and 'in Folge nicht pr' in m._st_warnung(),
       'nicht pruefbar (HA und Gen24 tot) -> nie aus; dreimal in Folge -> WARNUNG (%s)' % m._st_warnung()[:60])
    H.tot, G['tot'] = False, False
    H.zst = 'unavailable'
    ck(m.selbsttest_geraete()['stellwege']['d2']['status'] == 'NICHT PRUEFBAR' and not os.path.exists(scp), 'Stellglied unavailable -> nicht pruefbar')
    H.zst = 'an'
    lagen_np = []   # Nachbesserung (Zweitpruefer e3212c): jeder Lesefehler ist NICHT PRUEFBAR, nie UNBEKANNT
    for text, an_, aus_ in (('Entity fehlt in diesem Lauf', lambda: H.fehlt.add('number.d2_abgabe'), lambda: H.fehlt.clear()),
                            ('Registry kennt die Entity nicht', lambda: setattr(H, 'reg_weg', True), lambda: setattr(H, 'reg_weg', False)),
                            ('manifest/get ohne Antwort', lambda: setattr(H, 'man_weg', True), lambda: setattr(H, 'man_weg', False)),
                            ('Betriebsart ohne Optionsliste', lambda: setattr(H, 'optionen', None), lambda: setattr(H, 'optionen', ['Prioritize power storage', 'Prioritize power supply'])),
                            ('Rolle am Standort nicht lesbar', lambda: A.E.pop('d2.last_w'), lambda: A.E.update({'d2.last_w': 'number.d2_abgabe'}))):
        an_()
        try:
            e = m.selbsttest_geraete()
        finally:
            aus_()
        lagen_np.append((text, e['stellwege']['d2']['status'], os.path.exists(scp)))
    ck(all(x[1] == 'NICHT PRUEFBAR' and not x[2] for x in lagen_np), 'Lesefehler (Entity fehlt, Registry, Manifest, ohne Optionsliste, Rolle) -> nicht pruefbar, nie aus %s'
       % [x for x in lagen_np if x[1] != 'NICHT PRUEFBAR' or x[2]])
    ck(m.selbsttest_geraete()['stellwege']['d2']['status'] == 'OK', 'danach wieder OK')
    H.zst = 'an'
    m.cfg = dict(m.cfg, gen24_version=None)
    g_ = ST.lesen(ort)   # GEN24_FELDER_V1: ohne Eintrag gelernt = nur die Feldnamen (vorher: NICHT EINGERICHTET)
    g_['hausakku'] = g_['ladeziel'] = dict(FELDER_TEST_M)   # GEN24_FELDER_V1
    ST.schreiben(ort, g_, jetzt_iso(uhr[0]))   # GEN24_FELDER_V1
    fr0 = G['fragen']   # GEN24_FELDER_V1
    e = m.selbsttest_geraete()
    for i in range(3):
        e = m.selbsttest_geraete()
    ck(e['stellwege']['hausakku']['status'] == 'OK' and e['stellwege']['hausakku']['merkmale'] == FELDER_TEST_M and G['fragen'] == fr0   # GEN24_FELDER_V1
       and m.st_folge['d2'] == 0 and m.st_folge['hausakku'] == 0 and m._st_warnung() == '' and not os.path.exists(scp)
       and m.schutz()['selbsttest']['stellwege']['ladeziel']['status'] == 'OK',   # GEN24_FELDER_V1
       'ohne gen24_version (dreimal): nur die Feldnamen aus der Datei -> OK, keine Anfrage am Gen24, kein Abschalten, keine WARNUNG (GEN24_FELDER_V1)')
    g_['hausakku'] = g_['ladeziel'] = dict(FELDER_TEST_M, **{'gen24.firmware': '1.30.7-1'})   # GEN24_FELDER_V1
    ST.schreiben(ort, g_, jetzt_iso(uhr[0]))   # GEN24_FELDER_V1
    m.cfg = dict(m.cfg, gen24_version={'pfad': '/components/readable', 'feld': 'Body.Data.0.attributes.sw'})
    A.steller['hausakku'] = 'evcc'   # EVCC_STAND_V1: ohne Adresse (keine Attrappe, kein EVCC_URL) -> nicht pruefbar, nichts aus
    _ev_alt = os.environ.pop('EVCC_URL', None)
    try:
        e_ = m.selbsttest_geraete()['stellwege']['hausakku']
    finally:
        os.environ.update({'EVCC_URL': _ev_alt} if _ev_alt is not None else {})
    ck(e_['status'] == 'NICHT PRUEFBAR' and 'evcc-Adresse fehlt' in e_['grund'] and not os.path.exists(scp), 'Steller evcc ohne Adresse -> nicht pruefbar (%s)' % e_['grund'][:60])
    A.steller['hausakku'] = 'eigen'
    json.dump({'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': {'scharf': False, 'seit': jetzt_iso(uhr[0]), 'von': 'Admin', 'grund': 'von Hand aus'}}}, open(scp, 'w'))
    H.version = '9.9'
    m.selbsttest_geraete()
    ck(json.load(open(scp))['stellwege']['d2']['grund'] == 'von Hand aus', 'ein von Hand ausgeschalteter Stellweg behaelt seinen Eintrag')
    os.remove(scp)
    # wieder an: nur mit einem Test, der juenger ist als das Abschalten; dann gelten die neuen Werte
    uhr[0] = time.time()
    m.selbsttest_geraete()
    seit = json.load(open(scp))['stellwege']['d2']['seit']
    with open(os.path.join(ort, SCHLUESSEL_DATEI), 'w') as f:
        import secrets
        S = secrets.token_hex(32)
        f.write(S + '\n')
    port = m.http_start()

    def post(body):
        c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
        b = json.dumps(body).encode()
        c.request('POST', '/api/v1/scharf', body=b, headers={SCHLUESSEL_KOPF: S, 'Content-Length': str(len(b))})
        r = c.getresponse()
        a = json.loads(r.read().decode())
        c.close()
        return r.status, a
    tdir = os.path.join(hs, 'einrichtung', 'stellweg_test')
    os.makedirs(tdir)
    tp = os.path.join(tdir, 't_d2.json')
    json.dump({'fassung': TEST_FASSUNG, 'stellweg': 'd2', 'steller': 'eigen', 'ergebnis': 'bestanden'}, open(tp, 'w'))
    st_alt = dt.datetime.fromisoformat(seit).timestamp() - 60
    os.utime(tp, (st_alt, st_alt))
    s1, a1 = post({'stellweg': 'd2', 'scharf': True, 'von': 'Admin'})
    ck(s1 == 409 and 'nach dem Update' in a1.get('grund', ''), 'an mit einem Test, der aelter ist als das Abschalten -> 409 (%s)' % a1.get('grund', '')[:60])
    st_neu = dt.datetime.fromisoformat(seit).timestamp() + 5
    os.utime(tp, (st_neu, st_neu))
    s2, a2 = post({'stellweg': 'd2', 'scharf': True, 'von': 'Admin'})
    ev = open(os.path.join(ort, 'lauf', 'ereignisse.log')).read()
    ck(s2 == 200 and 'd2' not in json.load(open(scp))['stellwege'] and ST.lesen(ort)['d2']['integration_version'] == '9.9'
       and 'SCHUTZ: staende d2 uebernommen (' in ev and ST.lesen(ort)['hausakku'] == dict(FELDER_TEST_M, **{'gen24.firmware': '1.30.7-1'}),   # GEN24_FELDER_V1
       'an mit juengerem Test -> an, die neuen Werte in staende.json, eine Zeile im Log')
    ck(m.selbsttest_geraete()['stellwege']['d2']['status'] == 'OK', 'danach: Selbsttest OK mit den neuen Werten')
    m.server.shutdown()
    # Takt: 5 min nach dem Start, dann 03:17
    m2 = Motor(hs, crontab=lambda: CRONTAB_TEST, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe), st_ha=H, st_gen24=gen24, uhr=lambda: uhr[0])
    m2.gestartet = uhr[0]
    m2._selbsttest_takt(uhr[0] + 299)
    ck(m2.st_faden is None, 'Takt: vor 5 min kein Selbsttest')
    m2._selbsttest_takt(uhr[0] + 301)
    m2.st_faden.join(20)
    lt = time.localtime(m2.st_naechster)
    ck(m2.st_ergebnis is not None and (lt.tm_hour, lt.tm_min) == SELBST_UHR and 0 < m2.st_naechster - (uhr[0] + 301) <= 86400 + 3600,
       'Takt: nach 5 min der erste (eigener Faden), der naechste um 03:17')
    m3 = Motor(hs, crontab=lambda: CRONTAB_TEST, port=0, bind='127.0.0.1', basis=(A, _TreiberAttrappe), st_ha=H, st_gen24=gen24)
    m3.cfg['selbsttest_geraete'] = False
    m3._selbsttest_takt(m3.gestartet + 9999)
    ck(m3.st_faden is None, 'motor.json selbsttest_geraete false -> kein Selbsttest')
    # LERNZUSTAND_V1
    hl = os.path.join(tmp, 'hs_lernen')
    os.makedirs(os.path.join(hl, 'modell'))
    os.makedirs(os.path.join(hl, 'lernen'))
    ll = lernen_lesen(hl)
    ck(ll['status'] == 'FEHLER' and 'modell/parameter.json fehlt' in ll['grund'] and 'lernen/status.txt fehlt' in ll['grund'] and ll['lerner'] == [],
       'Lernen: Dateien fehlen -> FEHLER mit Grund')
    json.dump({'stand': '2026-12-01T09:25:02+01:00', 'parameter': {
        'entlade_faktor': {'status': 'OK', 'n': 14, 'text': 'Entladefaktor 0.85'},
        'haus_kw_k': {'status': 'ZU WENIG: 3 gueltige Faelle (mind. 5)', 'n': 3, 'quelle': 'Tagesbilanz', 'text': 'Hauskreis'},
        'puffer_morgen': {'status': 'OK (nicht gewertet: x)', 'n': 14}, 'aus_x': {'status': 'AUS: Sommer'}, 'kaputt_x': {'status': 'FEHLER: y'}, 'leer': 5}},
        open(os.path.join(hl, 'modell', 'parameter.json'), 'w'))
    open(os.path.join(hl, 'lernen', 'status.txt'), 'w').write('alt\n2026-12-01T02:40:02+01:00 LERNEN_V6 OK . tabelle OK\n\n')
    ll = lernen_lesen(hl)
    L = {x_['name']: x_ for x_ in ll['lerner']}
    ck(ll['status'] == 'OK' and ll['lauf'] == '2026-12-01T02:40:02+01:00 LERNEN_V6 OK . tabelle OK' and L['entlade_faktor']['status'] == 'OK'
       and (L['haus_kw_k']['status'], L['haus_kw_k']['n'], L['haus_kw_k']['n_min'], L['haus_kw_k']['quelle']) == ('LERNT', 3, 5, 'Tagesbilanz')
       and L['puffer_morgen']['status'] == 'OK' and L['aus_x']['status'] == 'AUS' and L['kaputt_x']['status'] == 'FEHLER' and L['leer']['status'] == 'FEHLER'
       and L['entlade_faktor']['stand'] == '2026-12-01T09:25:02+01:00', 'Lernen: OK, LERNT 3 von 5, AUS, FEHLER, letzte Zeile des Lernlaufs')
    m4 = Motor(hl, crontab=lambda: CRONTAB_TEST, port=0, bind='127.0.0.1')
    p4 = m4.http_start()
    c, d = http_lies('http://127.0.0.1:%d/api/v1/lernen' % p4)
    m4.server.shutdown()
    ck(c == 200 and d['schnittstelle'] == 1 and d['version'] == VERSION and len(d['lerner']) == 6, 'GET /api/v1/lernen')
    # LERNKARTE_V1
    ck(d['karten'] == [] and d['ausnehmen'] is True and d['ausnahmen'] == {'tage': {}, 'geraete': {}, 'werte': {}}, 'Lernkarte: ohne Werte keine Karten')
    P4 = lambda **b: m4.lernen_schreiben(b)
    g4 = time.strftime('%Y-%m-%d', time.localtime(m4.uhr() - 86400))
    ck(P4(art='tag', name=g4, an=True)[0] == 409, 'Lernkarte: ohne Planer nichts auszunehmen')
    os.makedirs(os.path.join(hl, 'verteiler'))
    json.dump({'stand': '2026-12-01T09:25:02+01:00', 'parameter': {'haushalt': {'status': 'OK', 'geraete': {'Ofen': {'status': 'OK', 'letztes': '2026-12-01T09:25+01:00'}}}}}, open(os.path.join(hl, 'modell', 'parameter.json'), 'w'))
    p4a = os.path.join(hl, 'verteiler', 'lern_ausnahmen.json')
    auf4 = []
    m4._plan_anstossen = lambda w: auf4.append(w)
    c1, a1 = P4(art='tag', name=g4, an=True, von='Nutzer')
    c2, a2 = P4(art='geraet', name='Ofen', an=True)
    ck((c1, c2) == (200, 200) and list(a2['ausnahmen']['tage']) == [g4] and list(a2['ausnahmen']['geraete']) == ['Ofen'] and lernen_lesen(hl)['ausnahmen'] == a2['ausnahmen'] and len(auf4) == 1
       and stat.S_IMODE(os.stat(p4a).st_mode) == 0o644, 'Lernkarte: Tag und Geraet ausgenommen, der Tag stoesst den Plan an, die Datei ist fuer die Kette lesbar')
    mt4 = os.stat(p4a).st_mtime_ns
    ck(P4(art='geraet', name='Ofen', an=True)[0] == 200 and os.stat(p4a).st_mtime_ns == mt4, 'Lernkarte: dieselbe Bitte schreibt nichts')
    ck(all(P4(**b)[0] == 400 for b in ({'art': 'tag', 'name': '2099-01-01', 'an': True}, {'art': 'geraet', 'name': 'X', 'an': True}, {'art': 'tag', 'name': g4}, {'art': 'x', 'name': 'y', 'an': True},
                                       {'art': 'tag', 'name': [1], 'an': True}, {'art': 'tag', 'name': g4, 'an': True, 'von': 'x' * 999})) and os.stat(p4a).st_mtime_ns == mt4, 'Lernkarte: Falsches wird abgelehnt')
    ck(P4(art='tag', name=g4, an=False)[1]['ausnahmen']['tage'] == {} and P4(art='geraet', name='Ofen', an=False)[1]['ausnahmen'] == {'tage': {}, 'geraete': {}, 'werte': {}}, 'Lernkarte: beides zurueckgenommen')
    ck(P4(art='wert', name='heizbedarf', an=True) == (400, {'ok': False, 'grund': 'Es gibt gerade keinen Vorschlag'}) and P4(art='lernen', name='heizbedarf', an=True)[1]['ausnahmen']['werte']['heizbedarf'].keys() == {'aus'}
       and P4(art='lernen', name='heizbedarf', an=False)[1]['ausnahmen']['werte'] == {} and [P4(art='lernen', name=n_, an=an_)[0] for n_ in ('puffer', 'alles') for an_ in (True, False)] + [P4(art='lernen', name='verbrauch', an=True)[0], P4(art='wert', name='puffer', an=True)[0]] == [200, 200, 200, 200, 400, 400],
       'Lernkarte: nicht lernen und wieder, ohne Vorschlag kein Ja; anhalten geht bei jedem Lernwert und ganz')


def main(argv=None):
    a = argparse.ArgumentParser(description='Motor (Leselauf / fuehrt)')
    g = a.add_mutually_exclusive_group(required=True)
    for x in ('--dienst', '--pruefe', '--gesund', '--mitschnitt', '--nachlauf', '--bilanz', '--selbsttest', '--stuetze', '--mutanten'):   # --mutanten: MOTOR_V13
        g.add_argument(x, action='store_true')
    g.add_argument('--uebernehmen', metavar='NAME')
    g.add_argument('--staende-lernen', action='store_true')   # SELBSTTEST_GERAETE_V1
    g.add_argument('--gen24-felder', nargs='?', const='/components/readable', metavar='PFAD')   # SELBSTTEST_GERAETE_V1
    a.add_argument('--warte', type=int, default=0)
    a.add_argument('--tage', type=int, default=3)
    a.add_argument('--nur', metavar='TEXT')   # --mutanten: nur Mutanten, deren Name TEXT enthaelt
    o = a.parse_args(argv)
    home = os.path.expanduser('~')
    if o.selbsttest:
        return selbsttest()
    if o.mutanten:   # MOTOR_V13
        return mutanten(o.nur)
    if o.pruefe:
        return pruefe(home)
    if o.gesund:
        return gesund(home, o.warte)
    if o.mitschnitt:
        return mitschnitt_pruefen(home, o.warte)
    if o.stuetze:   # STUETZE_V1
        return stuetze_pruefen(home, o.warte)
    if o.nachlauf:
        return nachlauf(home)
    if o.bilanz:
        return bilanz(home, o.tage)
    if o.uebernehmen:
        return uebernehmen(home, o.uebernehmen)
    if o.staende_lernen:   # SELBSTTEST_GERAETE_V1
        return staende_lernen(home)
    if o.gen24_felder:   # SELBSTTEST_GERAETE_V1
        return gen24_felder(home, o.gen24_felder)
    return Motor(home).dienst()


if __name__ == '__main__':
    sys.exit(main())
