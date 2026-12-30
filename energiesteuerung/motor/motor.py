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
                    ohne Test durch). TEST_BLEIBT_V1: ausser es aendern sich nur PLAN_FELDER (Name, Rang, woraus, wasser) -- dann schaltet er nichts anders, der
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

VERSION = 'MOTOR_V64'   # V64 (Paket 70, 30.12.2026): ANLERNEN_V1. V63 (Paket 69, 30.12.2026): RUECKBLICK_GANZ_V1. V62 (Paket 68, 29.12.2026): REGLER_UMZUG_V2, WAS_FEHLT_V1. V61 (Paket 67, 29.12.2026): /api/v1/pv_rueckblick (PV_RUECKBLICK_V1), Ladepunkte waehlen, HEIZPAUSE_V1, NICHT_LADEN_V1. V60 (Paket 66, 28.12.2026): /api/v1/fahrtag (FAHRTAG_V1), evcc_geraet (KEIN_AUTO_V1). V59 (Paket 65, 27.12.2026): GET standort nennt umkehren (HINWEIS_KLAR_V1), kann kessel_ww, passende Integration, Stunden je Tag. V58 (Paket 64, 27.12.2026): AUTOS_V1 (Name und Ladestand je Auto in /api/v1/plan). V57 (Paket 63, 27.12.2026): Hybrid-Wechselrichter, Felder leeren, Elektroheizung im Betrieb aendern, gespart mit Geraeten und Autos. V56 (Paket 62, 26.12.2026): Schnee und Messwert je Modulflaeche, Ersparnis der App (MITAPP). V55 (Paket 61, 26.12.2026): PV_WR_V1 (kann pv_wr, Vorschau je Wechselrichter). V54 (Paket 60, 26.12.2026): RUHE_AUSFALL_V1 (gewohnt "off": faellt die App aus, laedt das Geraet). V53 (Paket 54, 25.12.2026): UEB_KLARTEXT_V1 (jede Aenderung beim Uebernehmen einzeln), WIEDER_AN_V1 (sagt, dass uebernommen, aber noch nicht neu gestartet ist), NEUSTART_SAGEN_V1, DACH_NAME_V1. V52 (Paket 53, 25.12.2026): FEST_V1 (GET standort sagt, wenn der Standort dem Rechner gehoert), ZUGANG_APP_V1 (Export schwaerzt die Zugaenge der App), EVCC_FENSTER_V1 (Fenster der Waermepumpe ueber evcc), ERSTER_PLAN_WARTET_V1, GLEICH_KNOPF_V1 (jetzt starten und Anmelden wirken gleich), LADEZIEL_KOSTEN_V1, ZIEL_OFFEN_V1, UMBENANNT_V1 (umbenannte Sensoren), START_ZEITEN_V1, TAG_ZEITEN_V1, LADEN_SPAET_V1 (Hausakku laedt gleichmaessig und spaet), ZELLART_V1. V51 (Paket 52, 24.12.2026): PREISGRENZE_V1 (Rahmen fuer die Autos in evcc), GEM_FRIST_V1 (alle Stufen des gemeinsamen Plans teilen sich 40 s). V50 (Paket 51, 24.12.2026): FRIST_LUECKE_V1 (naechste Frist nach einem Ausfall der App), WERT_ANGESAGT_V1, STARTET_GERADE_V1 und WARTET_KLAR_V1 (nach dem Start kein Fehler, sondern worauf er wartet), ZIEL_ENTWURF_V1 (das Ziel aus Neu einrichten gilt). V49 (Paket 50, 24.12.2026): GEMEINSAM_TEXT_V1 (der Satz der gemeinsamen Rechnung steht auf der Kachel), SATZ_WERT_V1 (der Regel-Satz nennt die eingestellten Werte). V48 (Paket 49, 24.12.2026): NUR_ZEIGEN_V1 (ein Schalter fuers ganze Haus), ECHT_TEST_V1 und RUECKSTELL_V1 (der Schalt-Test schaltet echt und stellt nach einem Absturz zurueck), EINRICHTUNG_GILT_V1, WEG_ZURUECK_V1, ABSTURZ_STELLEN_V1, MOTOR_NEUSTART_V1 (Neustart jederzeit). V47 (Paket 48, 24.12.2026): AUTOMATIK_AUS_V1 (ist die Automatik eines Geraets aus, sagt der Klartext das statt des Grundes der Regel), FRIST_WEITER_V1 (die Anmeldung haelt die naechste zu schaffende Frist fest), GLEICH_V1 (POST nachsehen: der Treiber sieht gleich nach dem Tuerschliessen nach), EVCC_WELCHER_V1. V46 (Paket 47, 24.12.2026): WIRKUNG_OFFEN_V1 (der Schalt-Test sagt, dass nur der Befehl geprueft ist), START_ANGESAGT_V1, der Grund beim Anhalten nennt das Feld wie die Seite. V45 (Paket 46, 24.12.2026): KOSTEN_JAHR_V1 (GET /api/v1/kosten mit monate und jahr), PLAN_LAGE_V1 (ohne Plan der Satz der App), WP_STEHT_V1, WEITERGABE_V1 (Protokoll ohne Namen, mit Stelljournalen). V44 (Paket 45, 23.12.2026): STROMHEIZUNG_V1 (Heizung mit Thermostat), KOSTEN_V1 (GET /api/v1/kosten), Verbindung zum Ohmpilot, Auskunft kann. V43 (Paket 44, 23.12.2026): WAERME_WEG_V1, UEB_RUECK_V2, FERNSTART_TOR_V1, angenommene Tageszahl mit Wert. V42 (Paket 43, 22.12.2026): STELLJOURNAL_V1 (GET /api/v1/stellt), BAENDER_V1 (GET /api/v1/baender), LERNKARTE_V1 (GET und POST /api/v1/lernen). V41 (UEB_FUEHRT_V1, 22.12.2026): beim Uebernehmen legt die App fest, dass sie plant, lernt und aufpasst (bisher blieb ein fremdes Haus ohne Plan, bis jemand unter Zugaenge den Haken fand), und nimmt die evcc-Adresse aus der evcc-Integration; (NACHEINANDER_V1, NAME_LESBAR_V1, 22.12.2026): geraet_uebernehmen nimmt vorher (Kennung des Blocks, von dem der Assistent ausging) -- hat sich das Geraet seither geaendert, 409 statt still ersetzen; Geraete ohne Namen heissen nicht mehr wie ihre Kennung. V40 (ROLLE_LEER_V1, 22.12.2026): aktion rollen nimmt leer [rollen] (Entity der Basis weg) und wechselt die Solar-Prognose, ohne dass Geraete vorher aus muessen -- nur der Plan liest sie. V39 (PV_EVCC_KURVE_V1, 22.12.2026): GET /api/v1/pv_prognose?quelle=evcc -- die Solar-Prognose von evcc. V38 (PV_VORSCHAU_V1, 22.12.2026): GET /api/v1/pv_prognose?dach1_kwp=.. -- heute und morgen in kWh aus eingegebenen Modulflaechen. V37 (BOERSE_ANZEIGE_V1, 22.12.2026): GET /api/v1/boersenpreis -- der Boersenpreis von heute fuer die Einrichtung. V36 (HAELT_AN_V1, 22.12.2026): schutz.haelt_an nennt, was der Not-Aus an diesem Standort wirklich anhaelt. V35 (KENNWERT_WEG_V1, 22.12.2026): GET standort nennt auch Kennwerte in Worten (speicher), Uebernehmen liest kennwerte_geaendert und vergleicht mit dem, was nach einem Sensor-Tausch heute gilt (HEUTE_GILT_V1). V34 (ANZEIGE_MODELL_V1, 22.12.2026): GET anzeige -- das Anzeige-Modell des heutigen Standorts (Anlagenbild, Zeitstrahl, "Anlage aendern" an jedem Standort) . V33 (FEHLT_HIER_V1, ANTWORTEN_V1, ROLLEN_NORM_V1, 21.12.2026): GET standort nennt fehlt_hier, antworten und normierung (Neu konfigurieren zeigt sie wieder), POST rollen nimmt normierung (ein getauschter Sensor in kW wird umgerechnet); SCHALTWEG_NEU_V1: ein neuer Schaltweg nur ueber Neu konfigurieren. V32 (SCHALT_TEST_V1, 22.12.2026, Paket 39): GET schalt_test und zustand.schalt_tests -- was ein Schalt-Test gerade tut, Schritt fuer Schritt in Klartext . V31 (KENNWERTE_APP_V1, 21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): POST standort aktion kennwerte, GET standort kennwerte, Uebernehmen nimmt Kennwerte, die der Entwurf nennt, aus dem Overlay; GERAETE_KLAR_V1: 409 nennt Geraete im Klartext und die Stellwege. V30 (Paket 34): TEST_ANZEIGE_V1 (an_grund eines schon stellenden Stellwegs ohne Test sagt, dass er stellt) . V29: V29 (Paket 29): AKKU_BASIS_ZUSTAND_V1/AKKU_LEER_V1 (Hausakku ueber HA) + WP_WAECHTER_V1 (WP ueber Hersteller-Integration) . V28: V28 (Paket 28, Zusammenfuehrung) = beide V27: ERKANNT_V1 (V27, 20.12.2026, HAUSHALT_START_V1: erkannter Start -> Anmeldung; Anmelden auch bei modus fernstart) . ROLLEN_APP_V2 (V27, bau/E7: aktion rollen -- eine Rolle einzeln tauschen, nur solange kein Stellweg stellt; Uebernehmen nimmt rollen aus dem Overlay); RAHMEN_TEST_APP (V26, Paket 25: Stellweg-Test auch fuer evcc_rahmen mit Steller eigen); EVCC_RAHMEN_ZUSTAND/RAHMEN_WAECHTER_V1 (V25, Paket 24: Feld evcc_rahmen fuer den Rahmen-Waechter, waechter.json rahmen); BETRIEBSART_V1, ADRESSE_RAUS_V1 (V24, Paket 24: Probe/Grundzustand fuer Geraete mit Betriebsarten; zustand.json und Export ohne evcc-Adresse); WAERME_TEST_APP_V1, EVCC_WAERME_ZUSTAND_V1 (V23, Paket 22: Stellweg-Test und Zustand fuer einen Stellweg, den evcc allein stellt); ZUGANG_APP_V1 (V22, Paket 20c: POST /api/v1/zugang, Zugaenge der App ohne Datei); ERNEUERN_APP_V1 (V21); UEBERNAHME_APP_V1 (V20); PROTOKOLL_EXPORT_V1 (V19); PLAN_ANMELDUNG_V1, PROBE_KLARTEXT_V1 (V18); PLAN_ANSTOSS_V1 (V17); STANDORT_APP_V1, STELLWEG_TEST_APP_V1, ANMELDUNG_V1, KLARTEXT_ZUSTAND_V1 (V16); PROBE_V1 (V15); GERAETE_FOLGE_V1 (V14); GERAETE_ZUSTAND_V1, GERAETE_SCHARF_V1 (V12: EVCC_STAND_V1, GERAETE_APP_V1; V11: PLAN_STELLER_HEIM_V1; V10: MARKER_V1; V9: STUETZE_V1; V8: WP_ANHALTEN_V1; V7: GEN24_FELDER_V1; V6: e3312d WAECHTER_KANAL_V1; V5: SELBSTTEST_GERAETE_V1, LERNZUSTAND_V1; V4: SCHREIBWEG_V1; V3: FUEHRT_V1)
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
HAELT_WORT = dict(ANZEIGE, auto='Wallbox', evcc_rahmen='Autoladen abstimmen')   # HAELT_AN_V1; ein Geraet heisst wie am Standort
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
PV_SCHNEE_ALT_S = 3 * 3600   # PV_SCHNEE_V1: so alt darf der Schneestand der Modulflaechen sein
UMBENANNT = True   # UMBENANNT_V1 (24.12.2026): aktion umbenannt -- ein Messwert heisst in Home Assistant anders, der Standort zieht nach. Rueckweg: sed -i 's/^UMBENANNT = True/UMBENANNT = False/' motor/motor.py
KENNWERTE_APP = True   # KENNWERTE_APP_V1 (MOTOR_V31): aktion kennwerte, GET kennwerte -- Rueckweg sed -i 's/^KENNWERTE_APP = True/KENNWERTE_APP = False/' motor/motor.py
SCHALTWEG_NEU = True   # SCHALTWEG_NEU_V1 (MOTOR_V33, Zweitpruefer 21.12.2026). Rueckweg: sed -i 's/^SCHALTWEG_NEU = True/SCHALTWEG_NEU = False/' motor/motor.py
# ROLLE_LEER_V1 (MOTOR_V40): diese Rollen liest nur die Rechenkette (zeitreihe.py, lernen.py), keine Regel eines Stellwegs -- ein anderer Wert wirkt wie anderes Wetter, darum ohne Ausschalten
KENNWERT_NIE_LEER = ('netz.bezug_ct_kwh', 'hausakku.kap_kwh')   # KENNWERT_LEER_V1: ohne sie gibt es keinen Plan (wie ANGABEN_HART der Einrichtung)
ROLLEN_NUR_PLAN = frozenset(('pv.prognose_kurve', 'pv.prognose_heute_kwh', 'pv.prognose_rest_kwh', 'pv.prognose_morgen_kwh', 'pv.prognose_heute_daecher_kwh', 'pv.prognose_morgen_daecher_kwh'))
ROLLEN_APP = True   # ROLLEN_APP_V1 (MOTOR_V25, Betreiber 20.12.: nach der Einrichtung einzeln aendern): POST /api/v1/standort aktion rollen; beim Uebernehmen faellt rollen aus dem Overlay (der Entwurf traegt sie). Rueckweg: sed -i 's/^ROLLEN_APP = True/ROLLEN_APP = False/' motor/motor.py
ERSETZEN_TEST = True   # ERSETZEN_TEST_V1 (MOTOR_V16, ZP M3). Rueckweg: sed -i 's/^ERSETZEN_TEST = True/ERSETZEN_TEST = False/' motor/motor.py
TEST_BLEIBT = True   # TEST_BLEIBT_V1 (22.12.2026): aendert sich nur, wann das Geraet laufen soll, gilt der bestandene Test weiter. Rueckweg: sed -i 's/^TEST_BLEIBT = True/TEST_BLEIBT = False/' motor/motor.py
WERTE_IM_BETRIEB = True   # WERTE_IM_BETRIEB_V1 (27.12.2026): Werte aendern, ohne das Geraet vorher auszuschalten. Rueckweg: False
PLAN_FELDER = ('name', 'rang', 'woraus', 'wasser')   # WARMWASSER_PLAN_V1: wasser sagt nur, wann geladen wird. TEST_BLEIBT_V1: diese Felder sagen, wann und mit welchem Strom das Geraet dran ist (Plan, Freigabe im Betrieb); der Schalt-Test liest schalten und leistung
PLAN_ZIEL = ('fertig_bis', 'fertig_regeln', 'start_zeiten', 'dauer_min', 'kwh', 'alle_tage', 'budget_kwh_tag')   # TEST_BLEIBT_V1: dasselbe im ziel -- wann und wie viel, nicht womit
# ZIEL_OFFEN_V1 (24.12.2026): woher die Waermepumpe ihre Waerme holt, hat der Mensch hier nie gesagt -- dann nennt GET standort null, nicht die Vorgabe des Katalogs
# (Erdreich). Die Leistungszahl rechnet ohne Angabe wie mit Luft (3,4), die Quellentemperatur bleibt fest; die Seite "Ziele" zeigte trotzdem Erdreich angekreuzt und speicherte es
# deshalb nicht, und "Einen Teil hinzufuegen" trug es still als Angabe ein.
ZIEL_OFFEN = True   # Rueckweg: False
ZIEL_OHNE_VORGABE = ('wp_quelle',)
EINSTELLUNG_ROLLE = True   # EINSTELLUNG_ROLLE_V1 (MOTOR_V16, ZP M2). Rueckweg: sed -i 's/^EINSTELLUNG_ROLLE = True/EINSTELLUNG_ROLLE = False/' motor/motor.py
ENTFERNEN_RUECKZUG = True   # ENTFERNEN_RUECKZUG_V1 (MOTOR_V16, ZP S1). Rueckweg: sed -i 's/^ENTFERNEN_RUECKZUG = True/ENTFERNEN_RUECKZUG = False/' motor/motor.py
EVCC_FENSTER = True   # EVCC_FENSTER_V1 (Paket 53): evcc_waerme traegt je Stellweg fenster {id, name, wort, grund, grund_klartext, ...}, daraus macht die Integration das Fenster der Waermepumpe, die evcc stellt. Nicht im Feld geraete: Schutz, Schalter und Probe dort gelten nur, was ueber Home Assistant gestellt wird. Rueckweg: sed -i 's/^EVCC_FENSTER = True/EVCC_FENSTER = False/' motor/motor.py
EVCC_WAERME_ZUSTAND = True   # EVCC_WAERME_ZUSTAND_V1 (Thread B): Feld evcc_waerme {stellweg: {url, nr, stand, alter_s}} fuer den Waechter in Home Assistant -- nur mit einem Stellweg, den evcc allein stellt (sonst byte-gleich). Rueckweg: sed -i 's/^EVCC_WAERME_ZUSTAND = True/EVCC_WAERME_ZUSTAND = False/' motor/motor.py
WAECHTER_MELDEN = True   # WAECHTER_LAUFZEIT_V1 (Paket 24): fragt die Integration den Zustand mit ?waechter=WAERME_WAECHTER_V1, legt der Motor <Steller-Heim>/treiber/waechter.json {fassung, stand} ab (hoechstens je 60 s, nie ueber einen Verweis) -- daran sieht der evcc-Treiber, dass der Waechter in Home Assistant laeuft. Rueckweg: sed -i 's/^WAECHTER_MELDEN = True/WAECHTER_MELDEN = False/' motor/motor.py (dann sendet der Treiber kein now mehr)
WMELDE_FASSUNGEN = ('WAERME_WAECHTER_V1',)
EVCC_RAHMEN_ZUSTAND = True   # RAHMEN_WAECHTER_V1 (Thread B, nach Paket 23): Feld evcc_rahmen {stellweg: {url, wir, seit, stand, alter_s}} fuer den Waechter in Home Assistant -- nur mit Steller eigen am Stellweg evcc_rahmen oder noch unserem Wert in evcc (sonst byte-gleich); fragt die Integration mit rahmen=RAHMEN_WAECHTER_V1, traegt waechter.json rahmen. Rueckweg: sed -i 's/^EVCC_RAHMEN_ZUSTAND = True/EVCC_RAHMEN_ZUSTAND = False/' motor/motor.py (dann hebt der Treiber den Rahmen nie)
WMELDE_RAHMEN = 'RAHMEN_WAECHTER_V1'
WMELDE_PLAN = 'PLAN_WAECHTER_V1'   # FAHRPLAN_V1: die Integration schaltet auch ausgesetzte Ladeplaene in evcc wieder ein -- erst dann setzt basis/treiber_evcc.py einen aus
WMELDE_PREIS = 'PREIS_WAECHTER_V1'   # PREISGRENZE_V1: die Integration nimmt auch die Preisgrenze je Ladepunkt zurueck -- erst dann setzt basis/treiber_evcc.py eine
LADEN_STEHT_TEXT = 'Umgestellt wird h\u00f6chstens jede halbe Stunde, das schont das Ger\u00e4t'   # LADEGRENZE_HALT_V1 (basis/akku_ha.py RUHIG_HALT_S)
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
MELDET = True   # GERAET_MELDET_V1 (26.12.2026): was ein Geraet mit Fernstart schon vor dem Start meldet (Restzeit, Programm, Einstellungen): die Integration nennt die Entities (POST /api/v1/nachsehen {stellweg, meldet}),
#   der Motor legt sie in <Motor-Ordner>/meldet.json ab, der Treiber liest sie dort. Die Anmeldung traegt dann Dauer und Verbrauch dieses Laufs. Rueckweg: sed -i 's/^MELDET = True/MELDET = False/' motor/motor.py
MELDET_DATEI, MELDET_FASSUNG = 'meldet.json', 'MELDET_V1'   # Leser basis/treiber_geraet.py meldet_lesen
MELDET_FELDER = ('programm', 'restzeit', 'temperatur', 'schleudern', 'trocken', 'prognose', 'smartgrid', 'start', 'ende')
SMARTSTART = True   # SMARTSTART_V1 (26.12.2026): wartet ein Geraet mit SmartStart auf das Signal der App, gilt als Frist das Ende, das am Geraet eingestellt ist (Kanal teile.fernstart.smart, Treiber fs_smart). Rueckweg: sed -i 's/^SMARTSTART = True/SMARTSTART = False/' motor/motor.py (die Fristen der App)
SMART_RAND_S, SMART_NEU_S = 600, 300   # so lange, bevor es selbst startete, ist die App spaetestens dran (nie beide zugleich); erst ab so viel Unterschied zaehlt ein anderes Ende (die Meldung schwankt um Minuten)
FRIST_WAHL = True   # FRIST_WAHL_V1 (26.12.2026): aus der Nachricht eine andere Frist waehlen, LAENGE_V1: am Stecker sagen, ob der Lauf kurz, normal oder lang ist. Rueckweg: sed -i 's/^FRIST_WAHL = True/FRIST_WAHL = False/' motor/motor.py
LAENGEN = {'kurz': (0.33, 0.15), 'normal': (0.67, 0.5), 'lang': (0.9, 0.85)}   # LAENGE_V1: so weit hinten in den gemessenen Laeufen des Geraets (Dauer: oberes Ende des Drittels, damit es zur Frist reicht; Verbrauch: Mitte), bis der Mensch Laeufe so genannt hat (wie treiber_geraet LAENGEN)
GELERNT_DATEI = 'verbraucher_gelernt.json'   # LAENGE_V1: modell.py PROFILE_V1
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
FAHRTAG_PFAD = '/api/v1/fahrtag'            # FAHRTAG_V1 (27.12.2026, doku BAU_2026-12-113): POST {autos: {Kennung in evcc: {tage: {Datum: ja|nein}, um?}}, anpassen} -- die Integration sagt alle fuenf Minuten, an welchen
                                            # Tagen ein Auto gebraucht wird; der Plan liest ~/motor/fahrtag.json. Weder Auto noch Fahrtag steht in einem Protokoll
FAHRTAG = True                              # Rueckweg: sed -i 's/^FAHRTAG = True/FAHRTAG = False/' motor/motor.py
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
UEB_KLARTEXT = True   # UEB_KLARTEXT_V1: die Antwort auf zeigen und uebernehmen nennt jede Aenderung einzeln (alt, neu). Rueckweg: sed -i 's/^UEB_KLARTEXT = True/UEB_KLARTEXT = False/' motor/motor.py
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
REGLER_UMZUG = True   # REGLER_UMZUG_V1 (28.12.2026): ein Haus, dessen Vorgaben noch an Reglern in Home Assistant stehen, bekommt sie einmal als Angaben in die App; danach gilt hier allein die App. Rueckweg: sed -i 's/^REGLER_UMZUG = True/REGLER_UMZUG = False/' motor/motor.py (uebernommene Werte bleiben, sie sind dieselben)
REGLER_UMZUG_DATEI, REGLER_UMZUG_FASSUNG = 'regler_umzug.json', 'REGLER_UMZUG_V1'   # im Standort-Ordner der App, Leser und Schreiber: dieser Motor
REGLER_UMZUG_EINST = ('wp_start_eur', 'estrich_raum_max_c', 'holz_raum_min_c', 'holz_bruecke_max_h', 'holz_nachlegen_ab_h', 'holz_nachlegen_bis_h', 'holz_reserve_k')   # nur Einstellungen, die niemand in Home Assistant selbst liest (die Urlaub-Regler und die Akku-Reserve lesen Vorlagen dort)
REGLER_UMZUG_KENNWERT = (('waermepumpe', ('regler.wp_puffer_ziel_temp',)), ('puffer', ('regler.wp_puffer_start_kwh', 'regler.wp_puffer_stopp_kwh')))   # je Platz alle oder keiner (PUFFER_RAHMEN_V1). Groesse und Wirkungsgrad des Akkus nicht: die misst die App laufend nach
REGLER_KENNWERT = {'puffer_ziel_temp': ('waermepumpe', 'ziel_c'), 'puffer_start_kwh': ('puffer', 'start_kwh'), 'puffer_stopp_kwh': ('puffer', 'stopp_kwh')}   # REGLER_UMZUG_V2: geraet.ziel.w -> der Kennwert, der dem Regler vorgeht (basis/treiber_geraet.py WP_REGLER)
REGLER_UMZUG_GEDULD = 1440   # Runden (Minuten), so lange wartet der Umzug auf einen unlesbaren Regler
REGLER_UMZUG_TAKT = 5   # Versuche alle so viele Runden (Minuten), bis Home Assistant gestartet ist und die Regler lesbar sind
HA_DA_FRIST_S = 4                           # EINSTELLUNG_DA_V1: Frist des Sammel-GET an HA (die Integration wartet 10 s auf den Motor)
HA_UNKLAR = 'gerade unklar (Home Assistant nicht erreichbar)'   # EINSTELLUNG_DA_V1: Wortlaut im Befund, wenn HA nicht antwortet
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
MITAPP_ZEIGEN = True   # MIT_APP_V1 (Nutzer 26.12.2026): 'haette gespart' auf der Seite. False: es wird weiter gerechnet (start.py MITAPP), aber nichts gezeigt
KOSTEN_PFAD = '/api/v1/kosten'   # lesend, ohne Schluessel (wie stellt)
PV_RUECKBLICK = True   # PV_RUECKBLICK_V1 (Nutzer 28.12.2026): GET /api/v1/pv_rueckblick?von=S&bis=S {stunden: [[Beginn s seit 1970, kWh]], ab} -- was der Plan 24 Stunden vorher an
#   Sonnenstrom erwartet hatte, je Stunde. Rueckweg: sed -i 's/^PV_RUECKBLICK = True/PV_RUECKBLICK = False/' motor/motor.py -- dann ist der Pfad 404.
PV_RUECKBLICK_PFAD = '/api/v1/pv_rueckblick'   # lesend, ohne Schluessel (wie kosten)
PV_RUECKBLICK_MAX_S = 26 * 3600   # ein Kalendertag, auch der mit 25 Stunden
PV_RUECKBLICK_VORLAUF = 96   # Viertel: 24 Stunden vorher (lernen.py VORLAEUFE)
STELLT_NAMEN = {'hausakku': 'Hausakku', 'ladeziel': 'Hausakku', 'd2': 'Zusatzakku', 'evcc_rahmen': 'Autoladen (evcc)', 'sg_ready': 'W\u00e4rmepumpe', 'auto': 'Auto',
                'heizkurve': 'Heizung', 'heizkurve_ng': 'Heizung Nebengeb\u00e4ude'}   # Geraete am Standort tragen ihren eigenen Namen
STELLT_DING = {'hausakku': 'hausakku', 'ladeziel': 'hausakku', 'd2': 'zusatzakku', 'sg_ready': 'waermepumpe', 'heizkurve': 'haus', 'heizkurve_ng': 'nebengebaeude',
               'auto': 'auto', 'evcc_rahmen': 'auto'}   # an welcher Kachel des Anlagenbildes es steht; ein Geraet an seiner eigenen
SCHALT_TEST_LESEN_B = 65536                # vom Protokoll eines Tests hoechstens das Ende
SCHALT_TEST_EIGEN = ('hausakku', 'ladeziel', 'd2')   # die App testet sie selbst (start.py TEST_EIGEN_V1); Protokoll im Kettenheim einrichtung/stellweg_test_<sw>.log
SCHALT_TEST_EIGEN_S = 16 * 60              # laenger laeuft ein eigener Test nie (start.py TEST_EIGEN_ZEIT_S 900): danach gilt er als abgebrochen
SCHALT_TEST_ABBRUCH = 'Der Test wurde abgebrochen (die App hat zwischendurch neu gestartet)'
SCHALT_TEST_NAMEN = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel des Hausakkus', 'd2': 'Zusatzakku', 'evcc_rahmen': 'Autoladen abstimmen', 'sg_ready': 'W\u00e4rmepumpe'}
RAHMEN_STELLT = True   # RAHMEN_STELLT_V1 (MOTOR_V31, Paket 38): stellt_hier des Stellwegs evcc_rahmen (Steller eigen) = Treiber-Marker, wie bei Geraeten -- vorher immer nein, obwohl die App stellte. Rueckweg: sed -i 's/^RAHMEN_STELLT = True/RAHMEN_STELLT = False/' motor/motor.py
EVCC_TEST_SKRIPT = os.path.join('basis', 'treiber_evcc.py')   # WAERME_TEST_APP_V1: neben motor/ (App: /app/basis)


def _integration_passt():
    """MITZIEHEN_V1: die Fassung der Integration, die zu dieser App gehoert (vorgabe/integration.json neben motor/, schreibt dewo_baum.py); ohne Datei None."""
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vorgabe', 'integration.json'), encoding='ascii') as f:
            v = json.load(f)['integration']
        return v if isinstance(v, str) and re.fullmatch(r'\d+\.\d+\.\d+', v) else None
    except Exception:   # noqa: BLE001
        return None


INTEGRATION_PASST = _integration_passt()   # MITZIEHEN_V1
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
    """ADRESSE_RAUS_V1: Kopie des Zustands ohne url in evcc_waerme und evcc_rahmen (RAHMEN_WAECHTER_V1) je Stellweg, ohne Namen und Fahrzeiten der Autos (FAHRPLAN_V1). Rein."""
    auto = lambda w: {k: v for k, v in w.items() if not str(k).startswith('fahrplan_')} if isinstance(w, dict) else w
    if not isinstance(d, dict) or not any(isinstance(d.get(f_), dict) for f_ in ('evcc_waerme', 'evcc_rahmen')):
        return d
    d = dict(d)
    for f_ in ('evcc_waerme', 'evcc_rahmen'):
        if isinstance(d.get(f_), dict):
            d[f_] = {k: ({k2: auto(v2) if k2 == 'wir' else v2 for k2, v2 in v.items() if k2 != 'url'} if isinstance(v, dict) else v) for k, v in d[f_].items()}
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
                                    (UEBERNEHMEN_PFAD, UEBERNAHME_APP), (ZUGANG_PFAD, ZUGANG_APP), (LERNEN_PFAD, LERNEN_POST), (NACHSEHEN_PFAD, GLEICH), (FAHRTAG_PFAD, FAHRTAG)) if an_)   # LERNKARTE_V1; UEBERNAHME_APP_V1; ZUGANG_APP_V1


ZURUECK_SATZ = {'offen': 'Sie stellt das Ger\u00e4t gerade auf den Stand von vorher zur\u00fcck', 'ok': 'Das Ger\u00e4t steht wieder wie vorher',   # RUECKSTELL_V1
                'nie': 'Zur\u00fcckstellen gescheitert, bitte am Ger\u00e4t nachsehen'}
TEST_UNTERBROCHEN = 'Motor neu gestartet w\u00e4hrend des Tests'


def _zahl_oder(x):   # GERAET_MELDET_V1
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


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

KONTAKT_ZIEL = ('soll', 'plus_k', 'hysterese_k', 'fuehler', 'quelle', 'ziel', 'gefaelle_min_k', 'hoechstens')   # WERTE_IM_BETRIEB_V1: ein Schalter kennt nur an und aus. Womit und wie warm
KONTAKT_SCHUTZ = ('min_lauf_min', 'pause_min', 'starts_tag', 'zeitfenster')   # geheizt wird und wie oft, prueft sein Schalt-Test nicht; bei einem Sollwert ist die Temperatur selbst der Stellwert


def schalt_gleich(a, b):
    """TEST_BLEIBT_V1 (rein): zwei Bloecke geraet, die gleich schalten -- sie unterscheiden sich hoechstens in PLAN_FELDER und PLAN_ZIEL, an einem Schalter auch in KONTAKT_ZIEL und KONTAKT_SCHUTZ. Jedes andere Feld, auch ein unbekanntes: nein."""
    if not isinstance(a, dict) or not isinstance(b, dict):
        return False
    kontakt = all(isinstance(g.get('schalten'), dict) and g['schalten'].get('art') == 'schalter' and not g.get('wasser') for g in (a, b))   # WERTE_IM_BETRIEB_V1
    weg = {'ziel': PLAN_ZIEL + (KONTAKT_ZIEL if kontakt else ()), 'schutz': KONTAKT_SCHUTZ if kontakt else ()}
    if kontakt:   # nach der Raumtemperatur, nur mit Ueberschuss oder beides: der Schalter ist derselbe, auch wenn die Regel dahinter wechselt
        a, b = [dict(g, schalten=dict(g['schalten'], kontakte=[{x: y for x, y in k.items() if x != 'ziel'} if isinstance(k, dict) else k for k in g['schalten'].get('kontakte') or []]),
                     **({'ziel': dict(g['ziel'], art='temperatur_halten')} if isinstance(g.get('ziel'), dict) and g['ziel'].get('art') == 'ueberschuss' else {})) for g in (a, b)]
    ohne = lambda g: {k: {x: y for x, y in v.items() if x not in weg.get(k, ())} if k in weg and isinstance(v, dict) else v for k, v in g.items() if k not in PLAN_FELDER + (('waerme', 'fassung') if kontakt else ())}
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


def meldet_lesen(ort):   # GERAET_MELDET_V1 -> {stellweg: {feld: Entity}}; {} ohne. Wirft nie.
    try:
        d, _g = _schutz_json(os.path.join(ort, MELDET_DATEI))
        return dict((n, e) for n, e in d['stellwege'].items() if isinstance(e, dict)) if d.get('fassung') == MELDET_FASSUNG else {}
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


def ausfall_gilt(sws, sw, not_aus):   # RUHE_AUSFALL_V1
    """scharf.json (None: unlesbar), Stellweg, Not-Aus -> True, solange kein Mensch die Automatik aus hat: sie ist an, oder der Motor hat sie nach Abstuerzen selbst gesperrt. Rein."""
    if not_aus is not None:
        return False
    if not isinstance(sws, dict):
        return True
    e = sws.get(sw)
    return isinstance(e, dict) and (e.get('scharf') is True or e.get('von') == 'Motor')


def geraet_wort(k, alter):   # GERAETE_ZUSTAND_V1
    """Kanal (dict oder None) + Alter in s -> ein Wort aus GERAET_WORTE. Fehler: kein/alter Kanal oder Status FEHLER; sonst das Wort des Kanals,
    sonst aus der Stufe (> 0 laeuft, sonst aus)."""
    if not isinstance(k, dict) or alter is None or not -60 <= alter <= GERAET_KANAL_ALT_S or str(k.get('status') or '').startswith('FEHLER'):
        return GERAET_WORTE[4]
    if k.get('wort') in GERAET_WORTE:
        return k['wort']
    st = k.get('stufe')
    return GERAET_WORTE[0] if isinstance(st, int) and not isinstance(st, bool) and st > 0 else GERAET_WORTE[3]


UNLESBAR_S = 600   # UNLESBAR_SEIT_V1: wie basis/baender.py


def unlesbar_vorher(k, jetzt):   # UNLESBAR_SEIT_V1
    """Kanal eines Geraets, dessen Werte Home Assistant seit hoechstens UNLESBAR_S nicht hat (Neustart) -> (Wort, Grund) von davor, sonst None. Rein."""
    v = k.get('vorher') if isinstance(k, dict) else None
    if not isinstance(v, dict) or not isinstance(k.get('unlesbar_seit'), str) or not str(k.get('status')).startswith('FEHLER: Geraet nicht lesbar'):
        return None
    try:
        a = jetzt - dt.datetime.fromisoformat(k['unlesbar_seit']).timestamp()
    except ValueError:
        return None
    return (geraet_wort(dict(v, status='OK'), 0), v['grund'][:300] if isinstance(v.get('grund'), str) else None) if -60 <= a < UNLESBAR_S else None


def evcc_fenster(k, alter, wir, lauf_bis=None):   # EVCC_FENSTER_V1
    """Kanal des evcc-Treibers der Waermepumpe, sein Alter in s, ob dort unser now steht (None = unbekannt), Ende des Mindestlaufs 'HH:MM' -> (Wort aus GERAET_WORTE, Grund
    in der Sprache von basis/geraet_satz.py, stellt die App hier). Das Wort sagt, was in evcc steht, nicht, was der Plan will: im Mindestlauf laeuft sie, obwohl er sie nicht mehr
    braucht. evcc kennt nur an und aus; aus heisst, sie regelt selbst (die Integration macht aus 'aus' an art wp 'regelt selbst'). Rein."""
    w = geraet_wort(k, alter)
    if not isinstance(k, dict):
        return w, None, False
    st, soll = str(k.get('status') or ''), k.get('soll') if isinstance(k.get('soll'), dict) else {}
    scharf = k.get('betrieb') == 'scharf'
    roh = k['ist'].get('roh') if isinstance(k.get('ist'), dict) else None
    modus = roh['modus'] if isinstance(roh, dict) and 'modus' in roh else 'now' if wir else None   # im Schalt-Test liest der Treiber evcc nicht: dann zaehlt, ob dort unser now steht
    gesetzt = re.search(r' -> (now|off)\b', str((k.get('schreiben') or {}).get('text'))) if k.get('geschrieben') is True else None
    if gesetzt:   # was wirklich hinausging: nach einem Wechsel des Waermeerzeugers geht erst der alte aus, obwohl der Plan anheben will
        modus = gesetzt.group(1)
    if w != GERAET_WORTE[4]:
        w = GERAET_WORTE[0] if modus == 'now' else GERAET_WORTE[3]
    fehl = re.match(r'(?:FEHLER|STOPP): (?!TEST)(?:Geraet nicht lesbar: |zweiter Schreiber: )?(?:RuntimeError: )?(.*?)(?: -- (?:nichts geschrieben|stellt nicht(?: mehr)?))?$', st, re.S)
    if fehl:
        return w, 'evcc: ' + fehl.group(1), scharf
    q, wort = str(soll.get('quelle') or ''), soll.get('wort')
    if not st.startswith('OK'):   # PAUSE, ABGELEHNT, STOPP: TEST, SCHATTEN, BEENDET
        return w, 'Normalzustand' if st.startswith('BEENDET') else st, scharf
    if modus == 'now':
        if wir is False or (wort != 'frei' and lauf_bis is None):
            return w, 'PAUSE: Handvorrang -- in evcc eingeschaltet', scharf
        return w, 'Absicht ab %s: anheben' % str(soll.get('ab'))[11:16] if wort == 'frei' else 'ABGELEHNT: Mindestlauf: %s erst ab %s' % (wort, lauf_bis), scharf
    if q == 'Absicht':
        if gesetzt and wort == 'frei':
            return w, 'Normalzustand', scharf
        return w, {'frei': 'PAUSE: Handvorrang -- in evcc ausgeschaltet', 'gesperrt': 'gesperrt ohne Griff sperren -- evcc kann sie nur einschalten'}.get(wort, 'Normalzustand (Absicht)'), scharf
    g = str(soll.get('grund') or '')
    if g.startswith('Schutz totmann'):   # nicht der Plan fehlt, sondern der Waechter der Integration
        g, q = 'nicht stellbar: nur mit dem Waechter in Home Assistant', ''
    return w, g if g.startswith('Stellweg ') or not q.startswith('Normalzustand') else q, scharf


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


def schreibt_heute(M, A):
    """SCHREIBT_V1 (28.12.2026): was die App hier in Home Assistant stellt, egal auf welchem Weg (Kontakt, Entity, Griff, Profil, Stellweg am Ding) -> {entity: Name des Teils}. Die
    Einrichtung nimmt davon nichts als Handschalter an. Rein, wirft nie; die Einrichtung ohne dieses Feld kennt nur geraete_da und griffe."""
    aus = {}
    for d in M.get('dinge') or [] if isinstance(M, dict) else []:
        g = d.get('geraet') if isinstance(d, dict) else None
        L = [x[0] for x in A._schreib_entities(g)] if isinstance(g, dict) else []
        sw = d.get('stellweg') if isinstance(d, dict) else None
        L += [sw['entity']] if isinstance(sw, dict) and isinstance(sw.get('entity'), str) else []
        for e in L:
            aus.setdefault(e, str((g or {}).get('name') or d.get('text') or d.get('id') or '')[:60])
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
            if st.startswith(('OK', 'PRUEFEN')):   # PRUEFEN: gelernt, nur lag die Nacht neben dem Plan (puffer_morgen) -- kein Fehler des Lernens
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
            **({'unlesbar_seit': k['unlesbar_seit']} if isinstance(k.get('unlesbar_seit'), str) else {}),   # UNLESBAR_SEIT_V1
            'betrieb': k.get('betrieb') if isinstance(k.get('betrieb'), str) else None}


# ---------------------------------------------------------------- der Motor
def _evcc_name_da(A):
    """EVCC_WELCHER_V1: kennt der Katalog dieser App den Namen der Waermepumpe in evcc? Wirft nie."""
    try:
        return 'evcc_name' in A.katalog()['plaetze']['waermepumpe']['kennwerte']
    except Exception:   # noqa: BLE001
        return False


ZEIT_KENNWERTE = ('ruhe', 'heizpause')   # HAUS_REGELN_V1, HEIZPAUSE_V1: Kennwerte aus Zeitfenstern


def _heizpause_da(A):
    """HEIZPAUSE_V1: kennt der Katalog dieser App die Heizpause des Hauses? Wirft nie."""
    try:
        return 'heizpause' in A.katalog()['plaetze']['haus']['kennwerte']
    except Exception:   # noqa: BLE001
        return False


def _hausregeln_da(A):
    """HAUS_REGELN_V1: kennt der Katalog dieser App die Wunschtemperatur des Hauses? Wirft nie."""
    try:
        return 'raum_soll_c' in A.katalog()['plaetze']['haus']['kennwerte']
    except Exception:   # noqa: BLE001
        return False


def _heizkurve_selbst_da(A):
    """BASIS_HAUS_V1: kennt der Katalog dieser App die Frage nach dem Nachstellen der Heizkurve? Wirft nie."""
    try:
        return 'heizkurve_selbst' in A.katalog()['ziele']
    except Exception:   # noqa: BLE001
        return False


def _akku_schonen_da(A):
    """LADEN_SPAET_V1, ZELLART_V1: kennt der Katalog dieser App die beiden Fragen zum Hausakku? Wirft nie."""
    try:
        return {'akku_laden', 'akku_zellart'} <= set(A.katalog()['ziele'])
    except Exception:   # noqa: BLE001
        return False


def _akku_stufen_da(A):
    """AKKU_STARK_V1: kennt der Katalog dieser App die dritte Stufe "stark schonen"? Wirft nie."""
    try:
        return 'stark_schonend' in A.katalog()['ziele']['akku_laden']['werte']
    except Exception:   # noqa: BLE001
        return False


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
        self.umzug_leser, self.umzug_fertig, self.umzug_faden, self.umzug_runde, self.umzug_lesbar, self.umzug_grund = None, False, None, 0, 0, None   # REGLER_UMZUG_V1; umzug_leser: Attrappe im Selbsttest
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
        for o in (os.environ.get('ES_KONFIG') or '/config', self.home, self.ort, os.path.join(self.home, 'anlage'), os.path.join(self.home, 'zugang'),
                  os.path.join(os.path.dirname(os.path.abspath(self._ordner() or self.home)), 'zugang')):   # ZUGANG_APP_V1: die Zugaenge der App, wo es keinen Rechner gibt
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
            elif self.absturz_text and self.neustart and jetzt - self.neustart['t'] < 3600:   # NEUSTART_STILL_V1: geht es nach einer Unterbrechung nach Plan weiter, gibt es nichts zu sagen
                status, grund = 'WARNUNG', self.absturz_text
            elif self._st_warnung():   # SELBSTTEST_GERAETE_V1
                status, grund = 'WARNUNG', self._st_warnung()
            d = {'schnittstelle': SCHNITTSTELLE, 'version': VERSION, 'um': jetzt_iso(jetzt), 'pid': os.getpid(),
                 'betrieb': self.betrieb, 'scharf': False, 'status': status, 'grund': grund,
                 'neustart_noetig': bool(getattr(self, 'neustart_noetig', False)),   # NEUSTART_SAGEN_V1: uebernommen, gilt erst nach dem Neustart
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
        if INTEGRATION_PASST:   # MITZIEHEN_V1: nur im Paket der App
            d['integration_passt'] = INTEGRATION_PASST
        if STANDORT_LAGE_ZUSTAND:   # STANDORT_LAGE_ZUSTAND_V1 (S3): nur mit Overlay (sonst byte-gleich)
            L_ = self.standort_lage_zustand()
            if L_ is not None:
                d['standort_lage'] = L_
        return d

    def waechter_melden(self, *a_):   # der Motor antwortet mehreren zugleich; zwei Schreiber derselben Datei .neu machten sie unlesbar
        with self.waechter_sperre:
            return self._waechter_melden(*a_)

    def _waechter_melden(self, fassung, rahmen_=None, akku_=None, wp_=None, modus_=None, preis_=None, plan_=None):   # WP_WAECHTER_V1: wp_ = WMELDE_WP -> Feld wp   # WAECHTER_LAUFZEIT_V1; RAHMEN_WAECHTER_V1: rahmen_ = WMELDE_RAHMEN -> Feld rahmen; AKKU_WAECHTER_V1: akku_ = WMELDE_AKKU -> Feld akku
        """Die Integration meldet ihren Waechter (Fassung aus WMELDE_FASSUNGEN) -> <Steller-Heim>/treiber/waechter.json {fassung, stand}, hoechstens je
        WMELDE_TAKT_S; nur wenn der Ordner treiber da ist, nie ueber einen Verweis. Wirft nie. -> True wenn geschrieben."""
        try:
            if fassung not in WMELDE_FASSUNGEN:
                return False
            t = self.uhr()
            mit_ = {x_ for x_ in (rahmen_, akku_, wp_, modus_, preis_, plan_) if x_ in (WMELDE_RAHMEN, WMELDE_AKKU, WMELDE_WP, WMELDE_MODUS, WMELDE_PREIS, WMELDE_PLAN)}   # GERAET_ANGESAGT_V1: kommt ein Schutz dazu (der Grundwert des Akkus steht erst jetzt im Bericht), wird gleich geschrieben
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
                                        **({'plan': WMELDE_PLAN} if EVCC_RAHMEN_ZUSTAND and rahmen_ == WMELDE_RAHMEN and plan_ == WMELDE_PLAN else {}),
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
            elif EVCC_FENSTER:   # EVCC_FENSTER_V1
                try:
                    out[sw]['fenster'] = self._evcc_fenster(b_[0], sw, x_, k, _g, alter, wir, seit)
                except Exception as e:   # noqa: BLE001 -- der Waechter braucht den Rest des Feldes
                    self.fehl('Fenster von %s ueber evcc: %s' % (sw, type(e).__name__))
        return out

    def _evcc_fenster(self, A_, sw, x_, k, kg, alter, wir, seit):   # EVCC_FENSTER_V1
        """-> der Eintrag des Fensters, Felder wie in geraete_zustand (dieselbe id wie ueber Home Assistant: beim Wechsel des Wegs bleibt der Sensor derselbe)"""
        from basis import treiber_evcc as te_
        bis = dt.datetime.fromtimestamp(seit + te_.WAERME_MIN_LAUF_S).strftime('%H:%M') if wir and seit is not None else None
        w, g, scharf = evcc_fenster(k, alter, wir, bis)
        gid = next((d['id'] for d in A_.dinge() if d.get('platz') == x_.get('platz')), None)
        if STELLWEG_TEST_APP and self.test_prozesse:
            self.tests_ernten()
        te = self.geraet_test(sw) if STELLWEG_TEST_APP else {'phase': 'keiner', 'stand': None, 'grund': None}
        kt = None
        if g is not None:
            if te['phase'] == 'laeuft':   # vor dem Einschalten kennt der Treiber den Test nicht: er sieht nur, dass sie an ist
                kt = 'Der Schalt-Test l\u00e4uft'
            elif not scharf and str(k.get('status')).startswith(('OK', 'SCHATTEN')):
                kt = AUTOMATIK_AUS_TEXT
            else:
                kt = self._satz_modul().grund_klartext(g, None, self._plan_grund({'grund': g, 'absicht_soll': k.get('soll')}))
        e = {'id': gid, 'name': 'W\u00e4rmepumpe', 'art': 'wp', 'steller': 'evcc', 'wort': w, 'grund': kt, 'grund_klartext': kt, 'scharf': scharf, 'stellt_hier': wir is True,
             'stand': k.get('stand') if isinstance(k, dict) else None, 'alter_s': alter, 'test': dict(te, grund=None)}   # grund ohne den rohen Text des Treibers: er kann die Adresse von evcc nennen
        wa_ = self._kanal_wartet(sw, kg)
        if wa_:   # wie ERSTER_PLAN_WARTET_V1 und WARTET_KLAR_V1
            e.update(wartet=wa_, grund_klartext=(plan_lage_lesen(self.home, self.uhr()) or WARTET_PLAN) if wa_ == WARTET_ERST else WARTET_START)
        return e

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
        from basis import zugang as z_, treiber_evcc as te_, geraete_tabelle as GT, fahrplan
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
            fp_ = fahrplan.waechter_felder(zr_.get('plaene'))   # FAHRPLAN_V1: fahrplan_<Auto>: die Zeilen der Wochenplaene, die die App ausgesetzt hat oder gleich aussetzt
            if fp_ and wir is not None:
                wir = dict(wir or {}, **fp_)
                seit = max([x_ for x_ in [seit] + [a_.get('seit') for v_ in zr_['plaene'].values() for a_ in (v_.get('aus') or {}).values()] if ok_(x_)], default=None)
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
        j = self.uhr()   # einmal: zweimal gelesen war der Beginn juenger als jetzt, und das Fenster zeigte beim ersten Mal Fehler
        return 'startet gerade' if 0 <= j - ab.setdefault(sw, j) <= GERAET_KANAL_ALT_S else None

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
            me_ = meldet_lesen(self.ort) if MELDET else {}   # GERAET_MELDET_V1
            try:
                ov_ids = overlay_ids(overlay_lesen(A_.ordner())[0]) if A_ is not None else set()
            except Exception:   # noqa: BLE001
                ov_ids = set()
            if STELLWEG_TEST_APP and self.test_prozesse:
                self.tests_ernten()
        nm_ = set(self.nur_mit_ja()) if AUTOMATIK_AUS else set()
        na_ = not_aus_lesen(self.ort)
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
                if isinstance(k, dict) and isinstance(k.get('unlesbar_seit'), str):   # UNLESBAR_SEIT_V1
                    out[sw]['unlesbar_seit'] = k['unlesbar_seit']
                if e.get('art') == 'wp' and isinstance(k, dict) and isinstance(k.get('am_geraet_aus'), str):   # GERAET_AUS_V1: seit wann jemand anders sie am Geraet ausgeschaltet hat (sonst fehlt das Feld)
                    out[sw]['am_geraet_aus'] = k['am_geraet_aus']
                an_w = {x_: _akku_wert(v_) for x_, v_ in k['angesagt'].items() if x_ in out[sw]['stellt_hier']} if isinstance(k, dict) and isinstance(k.get('angesagt'), dict) else {}
                an_w = {x_: v_ for x_, v_ in an_w.items() if v_ is not None}
                if an_w:   # WERT_ANGESAGT_V1: gleich stellt die App dort einen anderen Wert -- der Schutz der Integration nimmt den alten und den neuen zurueck (sonst fehlt das Feld)
                    out[sw]['angesagt'] = an_w
                af_ = k.get('ausfall') if isinstance(k, dict) and e.get('art') == 'betriebsart' and isinstance(k.get('ausfall'), dict) else {}
                if af_.get('entity') in (e.get('entities') or []) and all(isinstance(af_.get(x_), str) and af_[x_] for x_ in ('normal', 'soll')) and ausfall_gilt(sws, sw, na_):   # RUHE_AUSFALL_V1: "off" heizt nicht -- faellt die App aus, stellt die Integration von dort und von jeder anderen Stufe auf soll
                    w_, ag_ = out[sw]['stellt_hier'].get(af_['entity']), (out[sw].get('angesagt') or {}).get(af_['entity'])
                    w_ = next((x_ for x_ in (ag_, w_) if isinstance(x_, str) and x_ not in (af_['soll'], af_['normal'])), af_['normal'])   # auch eine Stufe, die sie erst angesagt hat
                    out[sw].update(stellt_hier={af_['entity']: w_}, basis=af_['soll'], angesagt={af_['entity']: af_['normal']})
                    if type(af_.get('seit')) in (int, float):   # die App lebt, fuehrt das Geraet aber nicht mehr: nach derselben Frist wie ein alter Kanal greift die Integration ein
                        out[sw]['ausfall_s'] = round(jetzt - af_['seit'], 1)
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
                    out[sw]['einmal'] = {f_: (str(k['einmal'][f_])[:60] if k['einmal'].get(f_) is not None else None) for f_ in ('phase', 'start', 'geplant', 'geplant_ende', 'fertig_bis', 'programm', 'unbereit', 'ohne_lauf') + (('selbst',) if k['einmal'].get('selbst') else ())}   # selbst: SMARTSTART_V1
                if MELDET and KLARTEXT_ZUSTAND and out[sw].get('horcht') and me_.get(sw):   # GERAET_MELDET_V1: die Integration sieht, was der Motor schon weiss
                    out[sw]['meldet'] = me_[sw]
                if FRIST_WAHL and KLARTEXT_ZUSTAND and isinstance(an_.get(sw), dict) and isinstance(k, dict) and (k.get('einmal') or {}).get('phase') == 'wartet':   # FRIST_WAHL_V1, LAENGE_V1
                    try:
                        G_ = A_.geraet(e.get('id'))
                        wz_, wl_ = self._fristen(G_, an_[sw], k, jetzt), [a_ for a_ in LAENGEN if a_ in self._laengen(G_)] if an_[sw].get('von') == 'erkannt' else []
                    except Exception:   # noqa: BLE001
                        wz_, wl_ = [], []
                    if wz_:
                        out[sw]['fristen'] = wz_
                    if len(wl_) == len(LAENGEN):
                        out[sw]['laengen'] = wl_
                if isinstance(k, dict) and isinstance(k.get('empfehlung'), dict):   # EMPFEHLUNG_PLAN_V1: nur an 'Nur empfehlen' (sonst fehlt das Feld)
                    out[sw]['empfehlung'] = {f_: str(k['empfehlung'].get(f_))[:40] for f_ in ('start', 'ende')}
                if ANMELDUNG_ABLAUF and sw in self.anmeldung_ende:   # ANMELDUNG_ABLAUF_V1: nur nach einem Ablauf (24 h), sonst fehlt das Feld
                    ae_ = self.anmeldung_ende[sw]
                    if jetzt - ae_.get('t', 0) <= ANMELDUNG_ENDE_HALTEN_S and sw not in an_:
                        out[sw]['anmeldung_ende'] = {'um': ae_['um'], 'grund': ae_['grund']}
                vo_ = unlesbar_vorher(k, jetzt)
                if vo_:   # UNLESBAR_SEIT_V1: gleich nach einem Neustart kein Fehler am Geraet; das Fenster zeigt, was es davor tat, und sagt warum
                    out[sw].update(wort=vo_[0], grund=vo_[1])
                    if KLARTEXT_ZUSTAND:
                        out[sw]['grund_klartext'] = 'Gerade kommen keine Werte von diesem Ger\u00e4t, die App liest es gleich wieder'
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

    def _umbenannt(self, body):   # UMBENANNT_V1
        """aktion umbenannt {namen: {alt: neu}, von?} -> 200 {ok, getauscht: {alt: neu}, offen: {alt: stellt | belegt}}. Der Messwert bleibt derselbe, nur sein Name ist neu -- darum geht es auch,
        waehrend Geraete schalten (anders als aktion rollen). Basis und Overlay in einem Zug, vorher gesichert; bringt der neue Name einen Befund, bleibt alles."""
        N_ = body.get('namen')
        if not isinstance(N_, dict) or not 1 <= len(N_) <= 500 or not all(isinstance(x_, str) and len(x_) <= 255 and re.fullmatch(r'[a-z_]+\.[a-z0-9_]+', x_) for p_ in N_.items() for x_ in p_):
            return 400, {'ok': False, 'fehler': 'namen ({alt: neu}, 1..500 Entities) fehlt'}
        von = _von_text(body.get('von')) if body.get('von') is not None else 'App'
        if von is None or len(str(body.get('von') or '')) > VON_MAX:
            return 400, {'ok': False, 'fehler': 'von ist kein Text oder l\u00e4nger als %d Zeichen' % VON_MAX}
        rechner = self._rechner_da()
        if rechner:
            return 409, {'ok': False, 'grund': 'der Standort geh\u00f6rt dem Rechner (%s) -- dort \u00e4ndern' % rechner}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            if getattr(self, 'neustart_noetig', False):
                return 409, {'ok': False, 'grund': 'Standort neu \u00fcbernommen oder verworfen -- erst die App neu starten'}
            L = self._standort_lage()
            if L[0] is None:
                return L[2], {'ok': False, 'grund': L[1]}
            A, ad, basis, roh = L
            ov, kaputt = overlay_lesen(ad)
            if kaputt:
                return 409, {'ok': False, 'grund': '%s -- nicht \u00fcberschrieben (erst von Hand pr\u00fcfen)' % kaputt}
            gut, offen = A.umbenannt_plan(A.namen_im_standort([basis, ov], True), N_)
            aw = {'ok': True, 'aktion': 'umbenannt', 'getauscht': gut, 'offen': offen}
            if not gut:
                return 200, aw
            b2, o2 = A.umbenannt(basis, gut), A.umbenannt(ov, gut) if ov is not None else None
            try:
                bef = lambda b_, o_: set(self._pruefe(b_)) | (set() if o_ is None else set(self._befunde_neu(A, b_, None, o_)[0]))   # beide Male ganz: ein alter Befund nennt den alten Namen
                neu_ = sorted(bef(b2, o2) - {re.sub(r'[a-z_]+\.[a-z0-9_]+', lambda m_: gut.get(m_.group(0), m_.group(0)), x_) for x_ in bef(basis, ov)})
            except Exception as x:   # noqa: BLE001 -- nie schreiben, wenn die Pruefung wirft
                return 500, {'ok': False, 'fehler': 'Pr\u00fcfung gescheitert: %s' % str(x)[:160]}
            if neu_:
                return 400, {'ok': False, 'befunde': neu_[:20], 'befund': '; '.join(neu_[:20])[:1000], 'grund': 'neuer Befund -- nichts geschrieben'}
            sd = os.path.join(ad, SICHERUNG_APP)
            os.makedirs(sd, exist_ok=True)
            bytes_atomar(os.path.join(sd, 'umbenannt_%s_%s.json' % (time.strftime('%Y%m%d_%H%M%S', time.localtime(self.uhr())), hashlib.md5(roh).hexdigest()[:8])), roh)   # das Overlay sichert _overlay_setzen
            for x_ in sorted(f_ for f_ in os.listdir(sd) if f_.startswith('umbenannt_') and f_.endswith('.json'))[:-SICHERUNG_APP_N]:
                os.remove(os.path.join(sd, x_))
            if o2 != ov:
                self._overlay_setzen(A, ad, o2)   # bricht es danach ab, nennt die Basis noch den alten Namen; ist der neue schon da, gilt er als belegt, und die Benachrichtigung nennt beide
            self._basis_setzen(A, ad, (json.dumps(b2, ensure_ascii=False, indent=1) + '\n').encode('utf-8') if b2 != basis else roh, o2)
            self._schutz_log('standort umbenannt %d (von %s)' % (len(gut), von))
            self._plan_anstossen('standort umbenannt')
            return 200, aw
        finally:
            os.close(fd)

    def standort_schreiben(self, body, umzug=False):   # STANDORT_APP_V1 (BAU2B_V1 par. 3); umzug: nur _regler_umzug (REGLER_UMZUG_V1), nie von aussen
        """POST /api/v1/standort mit gutem Schluessel -> (code, Antwort)."""
        aktion = body.get('aktion')
        if aktion == 'umbenannt' and UMBENANNT:
            return self._umbenannt(body)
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
            gid, weg, ersetzt, bleibt, im_betrieb = None, None, False, False, False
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
                da_g = next((x_.get('geraet') for x_ in neu['dinge_dazu'] if isinstance(x_, dict) and x_.get('id') == gid), da_.get('geraet') if hat_ else None)
                stellt_ = (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True))
                im_betrieb = WERTE_IM_BETRIEB and stellt_ and sws is not None and TEST_BLEIBT and aktion == 'geraet_uebernehmen' and schalt_gleich(da_g, G)   # WERTE_IM_BETRIEB_V1: derselbe Schalter, der Treiber liest den Block jede Minute neu -- er stellt ohne Pause weiter
                if stellt_ and not im_betrieb:
                    return 409, {'ok': False, 'grund': '%s ist scharf -- erst \u201eScharf aus\u201c, dann %s' % (sw, 'ersetzen' if aktion == 'geraet_uebernehmen' else 'entfernen')}
                if aktion == 'geraet_uebernehmen' and 'vorher' in body:   # NACHEINANDER_V1: zwei offene Assistenten -- der zweite ersetzt nie still, was der erste geschrieben hat
                    if block_md5(da_g) != body['vorher']:
                        return 409, {'ok': False, 'grund': 'Das Ger\u00e4t wurde inzwischen ge\u00e4ndert. Bitte den Assistenten neu \u00f6ffnen.'}
                ersetzt = gid in overlay_ids(neu) or hat_
                bleibt = TEST_BLEIBT and ersetzt and aktion == 'geraet_uebernehmen' and schalt_gleich(da_g, G)
                wie_ = 'ersetzen' if aktion == 'geraet_uebernehmen' else 'entfernen'
                if ersetzt and ENTFERNEN_RUECKZUG and not im_betrieb:   # ENTFERNEN_RUECKZUG_V1 (S1): erst nach dem Rueckzug des Treibers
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
                if not isinstance(KW_, dict) or not (KW_ or body.get('leer')) or len(KW_) > 20 or not all(isinstance(p_, str) and isinstance(v_, dict) and v_ and len(v_) <= 60 for p_, v_ in KW_.items()):
                    return 400, {'ok': False, 'fehler': 'kennwerte ({platz: {kennwert: Zahl oder null}}) fehlt'}
                KL_ = body.get('leer', [])   # KENNWERT_LEER_V1: ['platz.kennwert'] -- danach leer, auch wenn die Basis einen Wert nennt
                if not isinstance(KL_, list) or len(KL_) > 60 or KL_ and getattr(A, 'KENNWERT_LEER', False) is not True or not all(isinstance(k_, str) and re.fullmatch(r'[a-z0-9_]{1,40}\.[a-z0-9_]{1,60}', k_) and k_.split('.')[1] != 'speicher'
                                                                                         and k_.split('.')[1] not in KW_.get(k_.split('.')[0], ()) for k_ in KL_):
                    return 400, {'ok': False, 'fehler': 'leer (Liste "platz.kennwert", keiner davon zugleich in kennwerte) hat die falsche Form'}
                if KL_:   # nur, was die Einrichtung als freiwillige Angabe kennt: eine Zahl mit Bereich, ein Name oder ein Messwert an der PV; ohne Groesse des Akkus oder Strompreis gibt es keinen Plan
                    try:
                        KP_ = A.katalog()['plaetze']
                    except Exception as x:   # noqa: BLE001
                        return 500, {'ok': False, 'fehler': 'Katalog nicht lesbar: %s' % str(x)[:120]}
                    nie_ = [k_ for k_ in KL_ if k_ in KENNWERT_NIE_LEER or not (((KP_.get(k_.split('.')[0]) or {}).get('kennwerte') or {}).get(k_.split('.')[1]) or {}).get('bereich') and not re.fullmatch(r'pv\.(dach|wr)\d+_(name|mess)', k_)]
                    if nie_:
                        return 400, {'ok': False, 'befund': '%s: l\u00e4sst sich nicht leeren' % ', '.join(nie_[:5]), 'grund': 'die App braucht diese Angabe -- nichts geschrieben'}
                neu.setdefault('kennwerte', {})
                for p_, kv_ in KW_.items():
                    for n_, v_ in kv_.items():
                        if v_ is None:
                            (neu['kennwerte'].get(p_) or {}).pop(n_, None)
                        elif n_ == 'speicher' and isinstance(v_, str) and len(v_) <= 60:   # VERKNUEPFT_V1: wohin ein Erzeuger heizt, als Plaetze mit Komma ('' = ohne Kennwert); welche Wege gehen, prueft merge_app
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                        elif p_ == 'pv' and isinstance(v_, str) and re.match(r'(dach|wr)\d+_name\Z', n_) and len(v_) <= 40 or p_ == 'pv' and isinstance(v_, str) and re.match(r'(dach|wr)\d+_mess\Z', n_) and len(v_) <= 255:   # DACH_NAME_V1, PV_WR_V1, PV_SCHNEE_V1: wie Flaeche und Wechselrichter heissen, welcher Messwert dazugehoert ('' = nichts)
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                        elif n_ in ZEIT_KENNWERTE and isinstance(v_, list) and len(v_) <= 12 and all(isinstance(x_, list) and len(x_) == 2 and all(isinstance(y_, str) and len(y_) == 5 for y_ in x_) for x_ in v_):   # HAUS_REGELN_V1: Ruhezeiten der Waermepumpe [[von, bis], ...]; ob es Uhrzeiten sind, prueft merge_app
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                        elif isinstance(v_, bool) or not isinstance(v_, (int, float)) or not -1e12 < v_ < 1e12 or not math.isfinite(float(v_)):   # erst der Rahmen, dann float (10**400 wirft OverflowError)
                            return 400, {'ok': False, 'fehler': 'Kennwert %s.%s: %s oder null' % (str(p_)[:30], str(n_)[:40], 'h\u00f6chstens 12 Zeiten [["22:00", "06:00"], ...]' if n_ in ZEIT_KENNWERTE else 'eine Zahl')}
                        else:
                            neu['kennwerte'].setdefault(p_, {})[n_] = v_
                for k_ in KL_:
                    neu['kennwerte'].setdefault(k_.split('.')[0], {})[k_.split('.')[1]] = None
                neu['kennwerte'] = {p_: kv_ for p_, kv_ in neu['kennwerte'].items() if kv_}
                fehlt_ = self._umgezogen_leer(ad, basis, alt, neu)
                if fehlt_:   # REGLER_UMZUG_V2: sonst gaelte wieder der alte Regler in Home Assistant
                    return 400, {'ok': False, 'befund': '%s: l\u00e4sst sich nicht leeren' % kennwert_frage(A.katalog(), fehlt_), 'grund': 'die App braucht diese Angabe -- nichts geschrieben'}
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
                uz_ = self._umgezogen(ad)   # REGLER_UMZUG_V1
                if EINSTELLUNG_ROLLE and not umzug:   # EINSTELLUNG_ROLLE_V1 (M2): eine Groesse, die HA am Regler fuehrt, bekommt keinen zweiten Wert in der App
                    rb_ = [x_ for x_ in (self._einstellung_am_regler(A, k_, ha_) for k_, v_ in sorted(W.items(), key=lambda kv: str(kv[0])) if v_ is not None and k_ not in uz_) if x_]
                    if rb_:
                        return 400, {'ok': False, 'befunde': rb_[:20], 'befund': '; '.join(rb_[:20])[:1000],
                                     'grund': 'wird in Home Assistant am Regler eingestellt -- nichts geschrieben' if any(HA_UNKLAR not in x_ for x_ in rb_)
                                     else 'Home Assistant gerade nicht erreichbar -- nichts geschrieben'}
                for k_, v_ in W.items():
                    if v_ is None and k_ in uz_:   # REGLER_UMZUG_V1: zurueck heisst die Vorgabe, nicht der alte Regler
                        neu['einstellungen'][k_] = next(e_['vorgabe'] for e_ in A.einstellungen() if e_.get('id') == k_)
                    elif v_ is None:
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
                         **({'test_gilt': True} if bleibt and test_bestanden(self.home, 'ding_' + gid, 'ha_profil', self.uhr())['bestanden_am'] is not None else {}),
                         **({'im_betrieb': True} if im_betrieb else {})}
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
            if ov_rollen or ROLLEN_APP and aktion == 'zeigen' and isinstance(alt_ov, dict) and 'rollen' in alt_ov:   # VON_VORN_V1: zeigen rechnet wie uebernehmen -- faellt der Platz eines getauschten Sensors weg, lehnte sonst schon die Vorschau ab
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
            if isinstance(SE, dict) and SE.get('von_vorn') is True and isinstance(alt_ov, dict) and isinstance(alt_ov.get('kennwerte'), dict):   # VON_VORN_V1: welcher Eintrag in evcc gemeint war, kann auch unter Konfigurieren gewaehlt sein
                en_ = {p_: kv_['evcc_name'] for p_, kv_ in alt_ov['kennwerte'].items() if isinstance(kv_, dict) and isinstance(kv_.get('evcc_name'), str) and kv_['evcc_name']}
                if en_:
                    heute = dict(basis if heute is None else heute)
                    heute['dinge'] = [dict(d_, kennwerte=dict(d_.get('kennwerte') or {}, evcc_name=en_[d_['platz']])) if isinstance(d_, dict) and d_.get('platz') in en_ else d_ for d_ in heute.get('dinge') or []]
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
                if SE.get('von_vorn') is True and not UM.ist_pruefstandort(basis):   # VON_VORN_V1: der Bericht galt dem gewaehlten Eintrag in evcc, jetzt ist keiner gewaehlt
                    g_neu = sorted(set(g_neu) | set(UM.name_weg(KAT, basis if heute is None else heute, S, P.steller_mit(S, kat=KAT))))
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
                vv_ = SE.get('von_vorn') is True and not aw['pruefstandort_vorher']   # VON_VORN_V1: leer begonnen -- was frueher unter Konfigurieren stand, gilt nur noch fuer die Geraete im Haushalt
                weg_ = lambda p_, k_, v_: vv_ and ((KAT.get('plaetze') or {}).get(p_) or {}).get('art') != 'verbraucher' or neu_n.get(p_) != 1 or k_ in (kwg_.get(p_) or ()) or ((p_, k_) in neu_kw and (neu_kw[(p_, k_)] != alt_kw.get((p_, k_)) or neu_kw[(p_, k_)] == v_))
                kw_ = {p_: {k_: v_ for k_, v_ in kv_.items() if not weg_(p_, k_, v_)} for p_, kv_ in alt_ov['kennwerte'].items() if isinstance(kv_, dict)}
                kw_ = {p_: kv_ for p_, kv_ in kw_.items() if kv_}
                aw['kennwerte_verworfen'] = sorted('%s.%s' % (p_, k_) for p_, kv_ in alt_ov['kennwerte'].items() if isinstance(kv_, dict) for k_, v_ in kv_.items() if weg_(p_, k_, v_))
                if kw_ != alt_ov['kennwerte']:
                    ov_rollen = ov_rollen or aktion == 'uebernehmen'
                    alt_ov = {k_: v_ for k_, v_ in alt_ov.items() if k_ != 'kennwerte'}
                    if kw_:
                        alt_ov['kennwerte'] = kw_
            halt_ = {} if UM.ist_pruefstandort(basis) else {x_: kennwert_gilt(ov_vor, basis, *x_) for x_ in sorted(regler_kennwerte(S)) if kennwert_gilt(alt_ov, S, *x_) is None}   # REGLER_UMZUG_V2: der
            halt_ = {x_: w_ for x_, w_ in halt_.items() if w_ is not None and any(isinstance(d_, dict) and d_.get('platz') == x_[0] for d_ in S.get('dinge') or [])}   # Entwurf behaelt die Regel, die diesen Wert braucht, und nennt keinen
            if halt_:
                leer_ = ['%s.%s' % x_ for x_ in halt_ if x_[1] in ((SE.get('kennwerte_geaendert') or {}).get(x_[0]) or ())]
                if leer_:   # der Mensch hat das Feld geleert: dieselbe Antwort wie unter Konfigurieren, nie still
                    return 400, dict(aw, ok=False, befund='%s: l\u00e4sst sich nicht leeren' % kennwert_frage(KAT, leer_), grund='die App braucht diese Angabe -- nichts geschrieben')
                ov_rollen = ov_rollen or aktion == 'uebernehmen'
                alt_ov = json.loads(json.dumps(alt_ov)) if isinstance(alt_ov, dict) else {'fassung': OVERLAY_FASSUNG, 'dinge_dazu': [], 'stellwege': {}, 'ziele': {}, 'einstellungen': {}}
                for (p_, k_), w_ in halt_.items():
                    alt_ov.setdefault('kennwerte', {}).setdefault(p_, {})[k_] = w_
                aw['kennwerte_behalten'] = sorted('%s.%s' % x_ for x_ in halt_)
                if alt_ov == ov_vor:
                    ov_rollen = False   # verworfen und zurueckgelegt: nichts zu schreiben
                if 'kennwerte_verworfen' in aw:
                    aw['kennwerte_verworfen'] = [x_ for x_ in aw['kennwerte_verworfen'] if x_ not in aw['kennwerte_behalten']]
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
            if UEB_KLARTEXT:   # UEB_KLARTEXT_V1
                try:
                    pr_ = UM.ist_pruefstandort(basis)
                    vor_ = None if pr_ else A.merge_app(basis, ov_vor, KAT)[0]
                    nach_ = A.merge_app(S, alt_ov, KAT)[0]
                    with self.lock:
                        aw['einzeln'] = UM.einzeln(KAT, vor_, nach_, {} if pr_ else P.steller_mit(vor_, kat=KAT), P.steller_mit(nach_, kat=KAT))
                except Exception as x:   # noqa: BLE001 -- ohne die Liste gilt die Zaehlung
                    self.fehl('Standort: Aenderungen nicht einzeln zu nennen: %s' % str(x)[:160])
            if aktion == 'zeigen':
                return 200, dict(aw, ok=True, geschrieben=False, schalten={g_: self._geraete_namen(KAT, basis, [g_])[0] for g_ in scharf_[:20]}, nur_zeigen=(not_aus_lesen(self.ort) or {}).get('art') == NUR_ZEIGEN, zugang=self._ueb_fuehrt(ad, S, body.get('evcc'), False, stl_))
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

    def _von_vorn_da(self, A):   # VON_VORN_V1: baut diese App einen leer begonnenen Entwurf auch leer auf?
        try:
            return hasattr(self._ueb_mod(A), 'von_vorn')
        except Exception:   # noqa: BLE001 -- sonst eben nicht
            return False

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
        if isinstance(k.get('ausfall'), dict) and k.get('betrieb') != 'scharf' and isinstance(sh, dict) and set(sh.values()) <= {k['ausfall'].get('soll')}:   # RUHE_AUSFALL_V1: gesperrt laesst die App sie laden, da kommt kein Rueckzug mehr
            return None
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

    @staticmethod
    def _umgezogen_leer(ad, basis, alt, neu):
        """REGLER_UMZUG_V2 (29.12.2026) -> die Kennwerte ('platz.name'), die mit neu keinen Wert mehr haetten und die von einem Regler in Home Assistant in die App gezogen sind
        (Merker) oder an denen die Regel der Waermepumpe haengt (regler_kennwerte; der Merker nennt nicht, was schon vor dem Umzug in der App stand)."""
        m_ = _schutz_json(os.path.join(ad, REGLER_UMZUG_DATEI))[0] if REGLER_UMZUG and ad else None
        L_ = m_.get('kennwerte') if isinstance(m_, dict) and m_.get('fassung') == REGLER_UMZUG_FASSUNG else None
        return [k_ for k_ in sorted({x_ for x_ in (L_ if isinstance(L_, list) else ()) if isinstance(x_, str)} | {'%s.%s' % x_ for x_ in regler_kennwerte(basis)}) if k_.count('.') == 1
                and kennwert_gilt(alt, basis, *k_.split('.')) is not None and kennwert_gilt(neu, basis, *k_.split('.')) is None]

    @staticmethod
    def _umgezogen(ad):
        """REGLER_UMZUG_V1 -> die Einstellungen, die von einem Regler in Home Assistant in die App gezogen sind. Wirft nie."""
        m_ = _schutz_json(os.path.join(ad, REGLER_UMZUG_DATEI))[0] if REGLER_UMZUG and ad else None
        L_ = m_.get('einstellungen') if isinstance(m_, dict) and m_.get('fassung') == REGLER_UMZUG_FASSUNG else None
        return {x_ for x_ in L_ if x_ in REGLER_UMZUG_EINST} if isinstance(L_, list) else set()

    def _umzug_zustaende(self):
        """REGLER_UMZUG_V1 -> {entity_id: Zustand} oder None, solange Home Assistant nicht fertig gestartet ist (sonst gaelte ein Regler, der noch laedt, als nicht vorhanden)."""
        if self.umzug_leser is not None:
            return self.umzug_leser()
        from basis import ha as h_, zugang as z_
        r_ = self._st_mod().HaLeser(self.home, h_, z_).rest
        if (r_.json('/api/config') or {}).get('state') != 'RUNNING':
            return None
        return r_.zustaende() or None

    def _regler_umzug(self):
        """REGLER_UMZUG_V1: einmal je Standort die Werte der alten Regler als Angaben des Hauses uebernehmen. Was die App schon weiss, bleibt; ein Regler, den es nicht gibt, bleibt aus.
        -> True, wenn nichts mehr zu tun ist (erledigt, oder dieser Motor hat hier keinen Standort der App), False: spaeter noch einmal. Wirft nie."""
        try:
            self.umzug_grund = None
            L = self._standort_lage()
            if not REGLER_UMZUG or L[0] is None:
                return not REGLER_UMZUG
            A, ad = L[0], L[1]
            pf = os.path.join(ad, REGLER_UMZUG_DATEI)
            if os.path.lexists(pf):
                return True
            if self._am_pruefstandort() or getattr(self, 'neustart_noetig', False):
                return False
            ov, g_ = overlay_lesen(ad)
            Z = None if g_ else self._umzug_zustaende()
            if Z is None:
                self.umzug_grund = g_ or 'Home Assistant ist nicht bereit'
                return False
            self.umzug_lesbar += 1
            nicht = []   # Regler, deren Wert nicht passt oder dauerhaft fehlt

            def zahl(eid):   # -> Zahl oder None (den Regler gibt es nicht); ValueError: gerade unlesbar
                if not isinstance(eid, str) or eid not in Z:
                    return None
                try:
                    w_ = float(Z[eid]['state'])
                except (TypeError, ValueError):
                    w_ = math.nan
                if not math.isfinite(w_):
                    if self.umzug_lesbar * REGLER_UMZUG_TAKT >= REGLER_UMZUG_GEDULD:   # ein toter Regler haelt die anderen nicht ewig auf
                        nicht.append(eid)
                        return None
                    raise ValueError('%s ist nicht lesbar' % eid)
                return int(w_) if w_ == int(w_) else w_

            W, KW, da_ = {}, {}, []   # da_: steht schon in der App (auch vom letzten Anlauf)
            for e_ in A.einstellungen():
                if e_.get('id') in REGLER_UMZUG_EINST:
                    w_ = zahl(self._einstellung_entity(A, e_['id'], e_))
                    if e_['id'] in ((ov or {}).get('einstellungen') or {}):
                        da_ += [e_['id']] if w_ is not None else []
                    elif w_ is not None and e_['bereich'][0] <= w_ <= e_['bereich'][1]:
                        W[e_['id']] = w_
                    elif w_ is not None:   # galt schon bisher nicht
                        nicht.append(self._einstellung_entity(A, e_['id'], e_))
            for platz, R_ in REGLER_UMZUG_KENNWERT:
                if not any(d_.get('platz') == platz for d_ in A.dinge()) or any(A.regler_angabe(r_) is not None for r_ in R_):   # das Geraet fehlt, oder das Haus nennt den Wert schon selbst
                    continue
                w_ = [zahl(A.ent(r_)) for r_ in R_]
                if None not in w_:
                    KW[platz] = {A.REGLER_ANGABE[r_][1]: x_ for r_, x_ in zip(R_, w_)}
            fertig = {'fassung': REGLER_UMZUG_FASSUNG, 'um': jetzt_iso(self.uhr()), 'einstellungen': da_, 'kennwerte': [], 'nicht': nicht}
            for body, wo, namen in [({'aktion': 'einstellungen', 'werte': W}, 'einstellungen', sorted(W))] * bool(W) + [
                    ({'aktion': 'kennwerte', 'kennwerte': {p_: k_}}, 'kennwerte', ['%s.%s' % (p_, n_) for n_ in sorted(k_)]) for p_, k_ in sorted(KW.items())]:
                code, a_ = self.standort_schreiben(dict(body, von='Umzug der Regler'), umzug=True)
                if code == 200:
                    fertig[wo] += namen
                elif code == 400:   # die Pruefung des Standorts lehnt ab: der Regler gilt weiter wie bisher
                    fertig['nicht'] += namen
                    self.fehl('Werte aus Home Assistant nicht \u00fcbernommen (%s): %s' % (', '.join(namen), str(a_.get('befund') or a_.get('fehler') or a_.get('grund'))[:160]))
                else:   # belegt oder gerade nicht lesbar: beim naechsten Mal, was schon steht, bleibt
                    self.umzug_grund = 'der Standort l\u00e4sst sich nicht schreiben (%s)' % str(a_.get('fehler') or a_.get('grund') or code)[:120]
                    return False
            schutz_atomar(pf, fertig)
            if nicht:
                self.fehl('Nicht aus Home Assistant \u00fcbernommen, weil unlesbar oder au\u00dferhalb des erlaubten Bereichs: %s' % ', '.join(nicht))
            self._schutz_log('Umzug der Regler: %s' % (', '.join(fertig['einstellungen'] + fertig['kennwerte']) or 'keine'))
            return True
        except Exception as x:   # noqa: BLE001 -- der Betrieb geht mit den Reglern weiter
            self.umzug_grund = '%s: %s' % (type(x).__name__, str(x)[:120])
            return False

    def _umzug_takt(self):
        """REGLER_UMZUG_V1: im Hintergrund, die Runde wartet nie auf Home Assistant."""
        if self.umzug_fertig or self.umzug_faden is not None and self.umzug_faden.is_alive():
            return
        self.umzug_runde += 1
        if self.umzug_runde == REGLER_UMZUG_GEDULD + 2 * REGLER_UMZUG_TAKT and self.umzug_grund:   # nach einem Tag einmal sagen, woran es haengt; bis dahin und danach gelten die Regler wie bisher
            self.fehl('Die Vorgaben aus Home Assistant sind noch nicht in der App: %s' % self.umzug_grund)
        if self.umzug_runde % REGLER_UMZUG_TAKT == 1:
            self.umzug_faden = threading.Thread(target=lambda: setattr(self, 'umzug_fertig', self._regler_umzug()), name='regler_umzug', daemon=True)
            self.umzug_faden.start()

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

    def _pv_schnee(self, ad):   # PV_SCHNEE_V1: was die App zum Schnee je Modulflaeche weiss (start.py schreibt es je Stunde neben den Standort) -> {'stand', 'flaechen'} oder None. Wirft nie.
        try:
            d, _g = _schutz_json(os.path.join(os.path.dirname(ad), 'pv_schnee.json'))
            s_ = d['sicht']
            return s_ if 0 <= self.uhr() - dt.datetime.fromisoformat(s_['stand']).timestamp() <= PV_SCHNEE_ALT_S and isinstance(s_['flaechen'], list) else None
        except Exception:   # noqa: BLE001 -- kein Schneestand ist kein Fehler
            return None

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
                                         ('liste_norm', getattr(getattr(A, '_norm', None), 'LISTE_NORM', False) is True), ('evcc_name', _evcc_name_da(A)), ('hausregeln', _hausregeln_da(A)), ('heizpause', _heizpause_da(A)), ('dach_name', getattr(A, 'DACH_NAME', False) is True), ('pv_wr', getattr(A, 'PV_WR', False) is True), ('dach_mess', getattr(A, 'DACH_MESS', False) is True), ('wr_akku', getattr(A, 'WR_AKKU', False) is True), ('kessel_ww', getattr(A, 'KESSEL_WW', False) is True), ('kennwert_leer', getattr(A, 'KENNWERT_LEER', False) is True), ('heizkurve_selbst', _heizkurve_selbst_da(A)), ('akku_schonen', _akku_schonen_da(A)), ('akku_stufen', _akku_stufen_da(A)), ('evcc_sperrt_laden', self._evcc_sperrt_laden()), ('messung_kw', True), ('start_zeiten', 'start_zeiten' in getattr(A, 'EINMAL_V2', ())), ('wasser', getattr(A, 'WASSER', False) is True and hasattr(A, 'WASSER_VORLAGEN')), ('umbenannt', UMBENANNT and hasattr(A, 'umbenannt_plan')), ('von_vorn', self._von_vorn_da(A)), ('elektroheizung', hasattr(A, 'DRAUSSEN_C')), ('im_betrieb', WERTE_IM_BETRIEB and TEST_BLEIBT)) if da_]   # KANN_V1: die Integration fragt nur, was diese App auch tut (sie kann neuer sein als die App)
        try:
            K_ = A.katalog()
            for n_ in sorted(K_.get('ziele') or {}) if isinstance(K_.get('ziele'), dict) else []:
                try:
                    offen_ = ZIEL_OFFEN and n_ in ZIEL_OHNE_VORGABE and n_ not in (A.standort().get('ziele') or {})   # ZIEL_OFFEN_V1
                    out['ziele'][n_] = None if offen_ else A.ziel(n_)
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
                    uz_ = self._umgezogen(A.ordner() if hasattr(A, 'ordner') else None)
                    for x_ in out['einstellungen']:
                        if x_['id'] in uz_ and x_['quelle'] == 'app':   # REGLER_UMZUG_V1: gehoert der App, der alte Regler zaehlt nicht mehr
                            x_['entity'] = None
                    if EINSTELLUNG_DA:   # EINSTELLUNG_DA_V1: entity_da je Eintrag, HA einmal je Anfrage (nur wenn eine Entity zugeordnet ist)
                        ha_ = self._ha_entities() if any(x_['entity'] for x_ in out['einstellungen']) else None
                        for x_ in out['einstellungen']:
                            x_['entity_da'] = None if x_['entity'] is None or ha_ is None else x_['entity'] in ha_
        except Exception as x:   # noqa: BLE001
            out['fehler'] = 'einstellungen: %s' % str(x)[:120]
        if self._rechner_da():   # FEST_V1 (25.12.2026): hier uebernimmt die App keinen Entwurf (uebernehmen sagte 409) -- der Dialog sagt es vorher
            out['fest'] = True
        L = self._standort_lage()
        if L[0] is None:
            out['grund'] = L[1]
            return out
        A, ad, basis, roh = L
        out['basis_md5'] = hashlib.md5(roh).hexdigest()[:8]
        mk_, _g = _schutz_json(os.path.join(ad, UEB_MARKE))   # MOTOR_V35: wann zuletzt ein Entwurf uebernommen wurde -- so erkennt der Dialog einen, der noch wartet
        if isinstance(mk_, dict) and isinstance(mk_.get('um'), str):
            out['uebernommen_um'] = mk_['um']
        if getattr(self, 'neustart_noetig', False):   # WIEDER_AN_V1: uebernommen, aber noch nicht neu gestartet
            out['neustart'] = True
        out['pv_schnee'] = self._pv_schnee(ad)   # PV_SCHNEE_V1
        ov, g_ = overlay_lesen(ad)
        out['overlay'] = ov
        if KENNWERTE_APP:   # KENNWERTE_APP_V1: die Zahlen-Kennwerte, die heute gelten (Basis mit Overlay), je Platz -- fuer "Angaben zum Haus"
            try:
                M_ = A.merge_app(basis, ov)[0] if ov is not None and not g_ and hasattr(A, 'merge_app') else basis
                out['kennwerte'] = {d_['platz']: {k_: v_ for k_, v_ in (d_.get('kennwerte') or {}).items() if isinstance(v_, (int, float, str)) and not isinstance(v_, bool) or k_ in ZEIT_KENNWERTE and isinstance(v_, list)}
                                    for d_ in M_.get('dinge') or [] if isinstance(d_, dict) and isinstance(d_.get('platz'), str) and isinstance(d_.get('kennwerte'), dict)}
                with self.lock:   # KENNWERTE_APP_V1: wer heute je Stellweg des Katalogs stellt -- Neu konfigurieren zeigt es vorgewaehlt (statt der Vorgabe)
                    st_ = self._pruef_instanz(A).steller_mit(M_, kat=A.katalog())
                KS_ = A.katalog().get('stellwege') or {}
                out['steller'] = {n_: w_ for n_, w_ in sorted((st_ or {}).items()) if n_ in KS_ and isinstance(w_, str)}
                out['bausteine'] = {n_: v_ for n_, v_ in sorted((M_.get('bausteine') or {}).items()) if isinstance(v_, bool)} if isinstance(M_.get('bausteine'), dict) else {}
                out['normierung'] = M_['normierung'] if isinstance(M_.get('normierung'), dict) else {}   # ROLLEN_NORM_V1 (MOTOR_V33): die Quellen hinter umgerechneten Werten
                out['umkehren'] = [x_ for x_ in M_['umkehren'] if isinstance(x_, str)] if isinstance(M_.get('umkehren'), list) else []   # HINWEIS_KLAR_V1: was hier schon gedreht ist, fragt die Einrichtung nicht noch einmal
                out['ohne_vorlage'] = [x_ for x_ in M_['ohne_vorlage'] if isinstance(x_, str)][:200] if isinstance(M_.get('ohne_vorlage'), list) else []   # KENNWERT_LEER_V1: welche Vorlage der Plan hier nicht hat -- dann braucht eine geleerte Zahl ihre Annahme
                out['rolle_leer'] = getattr(A, 'ROLLE_LEER', False) is True   # ROLLE_LEER_V1: aktion rollen kann eine Rolle leeren
                out['waerme_weg'] = getattr(A, 'VERKNUEPFT', False) is True   # VERKNUEPFT_V1: aktion kennwerte stellt den Weg der Waerme um -- ohne das bietet die Integration die Seite nicht an
                out['fehlt_hier'] = [k_ for k_ in M_.get('fehlt_hier') or [] if isinstance(k_, str)] if isinstance(M_.get('fehlt_hier'), list) else []   # FEHLT_HIER_V1 (MOTOR_V33): was es hier nicht gibt
                out['antworten'] = {k_: v_ for k_, v_ in sorted(M_['antworten'].items()) if isinstance(k_, str) and isinstance(v_, str)} if isinstance(M_.get('antworten'), dict) else {}   # ANTWORTEN_V1 (MOTOR_V33): die Antworten der Einrichtung
                out['nur_gezeigt'] = A.nur_gezeigt_aus(M_, True)   # HAUSBILD_V1 (MOTOR_V37): was die App hier nur zeigt
                out['griffe'] = griffe_heute(M_)   # GRIFFE_HEUTE_V1
                out['schreibt'] = schreibt_heute(M_, A)   # SCHREIBT_V1
                out['geraete_vorlagen'] = sorted({d_['geraet']['vorlage'] for d_ in M_.get('dinge') or [] if isinstance(d_, dict) and isinstance(d_.get('geraet'), dict) and isinstance(d_['geraet'].get('vorlage'), str)})   # URLAUB_ALLE_V1: welche Arten von Geraeten es gibt (Leser optionen.py)
                out['von_hand'] = any(isinstance(d_, dict) and isinstance(d_.get('geraet'), dict) and ((d_['geraet'].get('schalten') or {}).get('art'), (d_['geraet'].get('ziel') or {}).get('art')) == ('empfehlung', 'einmal') for d_ in M_.get('dinge') or [])   # TAG_ZEITEN_V1: gibt es ein Haushaltsgeraet, das ein Mensch nach dem Rat der App startet (Leser optionen.py)
                out['nicht_scharf'] = sorted(n_ for n_ in M_['nicht_scharf'] if isinstance(n_, str)) if isinstance(M_.get('nicht_scharf'), dict) else []   # WIE_HEUTE_V1: wo die App erst nach einer Probe stellt
                out['geraet_heil'] = [n_ for n_ in sorted(KS_) if A._geraet_waechter(n_)]   # WIE_HEUTE_V1: wo sie ueber ein eigenes, heiles Geraet stellt -- das bleibt beim Uebernehmen, auch wenn der Entwurf es nicht nennt
            except Exception as x:   # noqa: BLE001 -- ohne kennwerte (nie {}: "Angaben zum Haus" zeigte sonst alles als leer)
                for k_ in ('kennwerte', 'steller', 'bausteine', 'normierung', 'fehlt_hier', 'antworten', 'nur_gezeigt', 'griffe', 'schreibt', 'geraete_vorlagen', 'von_hand', 'nicht_scharf', 'geraet_heil'):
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
        if UMBENANNT and hasattr(A, 'umbenannt_plan') and not g_ and not self._rechner_da():   # UMBENANNT_V1: was der Standort nennt -- die Integration merkt sich dazu die feste Kennung
            out['entities'] = sorted(x_ for x_ in A.namen_im_standort([basis, ov], True) if not A._ist_norm(x_))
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
                if not (float(K_['latitude']) or float(K_['longitude'])):   # ORT_ZEIGEN_V1: 0/0 heisst in Home Assistant 'nicht eingetragen'
                    return 'In Home Assistant ist kein Ort eingetragen'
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
                return leer('evcc nennt seine Solar-Prognose in einer Form, die die App noch nicht kennt' if EQ.solar_fremd(S_, tz) else 'evcc hat keine Solar-Prognose')   # SOLAR_FORM_V1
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
            namen = {'dach%d_%s' % (i, t) for i in range(1, PE.DAECHER + 1) for t in ('kwp', 'neigung_grad', 'richtung_grad', 'wr')} | {'wr%d_kw' % i for i in range(1, PE.DAECHER + 1)} | {'pv_verlust_pct', 'pv_wr_kw'}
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

    def _ruhe_gelernt(self, sw):   # ANLERNEN_V1: kann die App an diesem Stecker 'aus' und 'startbereit' unterscheiden? True | False | None (betrifft es nicht)
        try:
            b = self._basis_holen()
            from basis import treiber_geraet as tg
            g = b[0].geraet(next(x['id'] for x in (self._geraete() or {}).get('geraete') or [] if x.get('stellweg') == sw))
            try:
                with open(os.path.join(self.steller_home, 'treiber', sw, 'zustand.json'), encoding='utf-8') as f:
                    z = json.load(f)
            except FileNotFoundError:
                z = {}
            return tg.ruhe_gelernt(g, z)
        except Exception:   # noqa: BLE001
            return None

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
                if e['phase'] == 'bestanden' and e['schritte']:   # ANLERNEN_V1
                    ge_ = self._ruhe_gelernt(sw)
                    if ge_ is False:
                        e.setdefault('offen', self._schalt_modul().OFFEN_LERNEN)
                    elif ge_:
                        e['schritte'].append({'text': self._schalt_modul().GELERNT, 'stand': 'ok', 'um': None})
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

    def tag_quellen(self):   # TAG_STUNDEN_V1
        """-> {geraete, dazu}: die Zaehler, mit denen die Karte "Was die App gelernt hat" einen Tag aufteilt (basis/lernkarte.py). Liest nur, wirft nie."""
        try:
            A_ = (self._basis_holen() or (None,))[0]
            from basis import lernkarte as LK
            return LK.tag_quellen(A_, self.steller_home)
        except Exception:   # noqa: BLE001 -- ohne sie zeigt die Seite den Tag ohne Geraete
            return {'geraete': [], 'dazu': []}

    def was_fehlt(self, karten):   # WAS_FEHLT_V1
        """-> basis/lernkarte.fehlt() oder None. Liest nur, wirft nie."""
        try:
            A_ = (self._basis_holen() or (None,))[0]
            from basis import lernkarte as LK
            return LK.fehlt(A_, self.steller_home, karten, dt.datetime.now(dt.timezone.utc).astimezone())
        except Exception:   # noqa: BLE001 -- ohne sie fehlt der Seite nur diese Zeile
            return None

    def kosten(self):   # KOSTEN_V1
        """-> basis/nutzen.anzeige(): Kosten je Tag und Vergleich mit ohne Steuerung, dazu 'ladeziel' und 'mitapp' (basis/mitapp.anzeige()); gerechnet nur, wenn sich Datei, Tag oder Standort geaendert hat. Liest nur, wirft nie."""
        try:
            A_ = (self._basis_holen() or (None,))[0]
            if A_ is None:
                return {'tage': [], 'summe': None, 'vergleich': False, 'grund': 'kein Standort'}
            from basis import ladeziel as LZ, mitapp as MA, nutzen as NZ   # LADEZIEL_KOSTEN_V1, MIT_APP_V1
            pf, heute = os.path.join(self.steller_home, NZ.ROH_REL), dt.datetime.fromtimestamp(self.uhr()).date()

            def stand(p):
                try:
                    st = os.stat(p)
                    return st.st_mtime_ns, st.st_size
                except OSError:
                    return None
            stellt = (not_aus_lesen(self.ort) or {}).get('art') != NUR_ZEIGEN and any(os.path.exists(os.path.join(self.steller_home, 'treiber', n, 'SCHARF_OK')) for n in MA.STELLWEGE)   # MIT_APP_V1
            schl = tuple(stand(os.path.join(self.steller_home, r)) for r in (NZ.ROH_REL, NZ.TAG_REL, NZ.KAP_REL, NZ.GESTELLT_REL, LZ.REL, MA.TAG_REL)) + (heute, self.basis_stand, stellt)
            alt = getattr(self, '_kosten_merker', None)
            if alt is None or alt[0] != schl:
                alt = (schl, NZ.anzeige(pf, NZ.angaben(lambda p, n: A_.kennwert(p, n), self.steller_home), heute))
                alt[1]['ladeziel'] = LZ.anzeige(os.path.join(self.steller_home, LZ.REL), heute, LZ.titel(os.path.join(self.steller_home, 'verteiler', 'fahrten.json')))
                try:   # ein Fehler hier nimmt nur die Ersparnis mit, nicht die Kosten
                    alt[1]['mitapp'] = MA.anzeige(os.path.join(self.steller_home, MA.TAG_REL), heute, stellt) if MITAPP_ZEIGEN else None
                    json.dumps(alt[1]['mitapp'], allow_nan=False)
                except Exception:   # noqa: BLE001
                    alt[1]['mitapp'] = None
                json.dumps(alt[1], allow_nan=False)
                self._kosten_merker = alt
            return dict(alt[1])
        except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
            return {'tage': [], 'summe': None, 'vergleich': False, 'grund': 'nicht lesbar (%s)' % type(x).__name__, 'fehler': type(x).__name__}

    def pv_rueckblick(self, q):   # PV_RUECKBLICK_V1
        """-> pv_rueckblick() fuer von..bis der Frage; dieselbe Frage in derselben Viertelstunde wird nicht neu gelesen. Falsche Frage: grund. Wirft nie."""
        try:
            von, bis = int(float(q.get('von'))), int(float(q.get('bis')))
        except (TypeError, ValueError, OverflowError):
            return {'stunden': [], 'ab': None, 'grund': 'von und bis fehlen'}
        if not 0 < bis - von <= PV_RUECKBLICK_MAX_S or not 0 < von < 4e9:
            return {'stunden': [], 'ab': None, 'grund': 'hoechstens ein Tag'}
        try:
            schl = (von, bis, int(self.uhr() // 900))
            m = getattr(self, '_rueckblick_merker', None)
            if m is None or m[0] != schl:
                m = self._rueckblick_merker = (schl, dict(pv_rueckblick(self.steller_home, von, bis), akku_halten=self._akku_tag(von, bis)))
            return dict(m[1])
        except Exception as x:   # noqa: BLE001 -- eine Anzeige ist nie ein Grund fuer einen Fehler des Motors
            return {'stunden': [], 'ab': None, 'grund': 'nicht lesbar (%s)' % type(x).__name__, 'fehler': type(x).__name__}

    def _akku_tag(self, von, bis):   # RUECKBLICK_GANZ_V1
        """-> wann der Hausakku an diesem Tag gesperrt war (basis/akku_protokoll.py tag), None ohne Aufzeichnung fuer den Tag, False an einem Haus ohne dieses Protokoll (Akku ueber Home Assistant oder evcc: was gestellt wurde, steht im Stelljournal). Wirft nie: die Vorhersage kommt trotzdem."""
        try:
            self._schalt_modul()   # legt basis/ in den Pfad
            from basis import akku_protokoll
            p_ = os.path.join(self.steller_home, 'byd_manager', 'log.csv')
            return akku_protokoll.tag(p_, von, bis) if os.path.exists(p_) else False
        except Exception:   # noqa: BLE001
            return None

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

    def _evcc_sperrt_laden(self):   # NICHT_LADEN_V1
        """stellt evcc den Hausakku und kann er dort das Laden sperren (Kanal des Treibers, hoechstens eine Stunde alt)? Danach richtet sich die Frage, wie er aus der Sonne laden soll. Wirft nie."""
        try:
            if not self._evcc_akku('hausakku'):
                return False
            with open(os.path.join(self.steller_home, 'treiber', 'hausakku', 'kanal.json'), encoding='utf-8') as f:
                k = json.load(f)
            return k.get('treiber') == 'evcc' and 'nicht_laden' in k['faehigkeiten']['woerter'] and -300 <= self.uhr() - dt.datetime.fromisoformat(k['stand']).timestamp() <= 3600
        except Exception:   # noqa: BLE001 -- ohne Bericht: nein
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
        if body.get('art') == 'evcc':   # KEIN_AUTO_V1
            return self.evcc_geraet_schreiben(body, an, von)
        if body.get('art') == 'evcc_ladepunkte':   # LADEPUNKT_WAHL_V1
            return self.evcc_ladepunkte_schreiben(body, von) if an else (400, {'ok': False, 'fehler': 'an ist hier immer true, aus nennt die Ladepunkte'})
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

    def evcc_geraet_schreiben(self, body, an, von):   # KEIN_AUTO_V1
        """{art evcc, name Kennung in evcc, titel, an} -> (code, Antwort): an true = dieses Fahrzeug in evcc ist kein Auto. Schreibt nur <Steller-Heim>/verteiler/evcc_geraete.json."""
        from basis import evcc_geraete as EG
        p = os.path.join(self.steller_home, EG.REL)
        if not os.path.isdir(os.path.dirname(p)):
            return 409, {'ok': False, 'grund': 'Die App plant hier noch nicht'}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            alt = EG.lesen(p)
            neu, grund = EG.setzen(alt, body.get('name'), body.get('titel'), an, jetzt_iso(self.uhr()), von)
            if neu is None:
                return 400, {'ok': False, 'grund': grund}
            if set(neu) != set(alt):
                if os.path.islink(p) or os.path.isdir(p):
                    return 409, {'ok': False, 'grund': 'evcc_geraete.json ist keine einfache Datei'}
                schutz_atomar(p, {'fassung': EG.FASSUNG, 'geraete': neu, 'ladepunkte_aus': EG.gespeichert(p)})
                pf = os.path.join(self.steller_home, 'verteiler', 'fahrten.json')   # was der Verteiler als Fahrten eines Autos gelernt hat, waren keine; sonst hielte er ihm Sonne frei
                try:
                    with open(pf, encoding='utf-8') as f:
                        fa = json.load(f)
                    if an and fa['autos'].pop(body['name'], None) is not None:
                        schutz_atomar(pf, fa)
                except (OSError, ValueError, KeyError, TypeError, AttributeError):
                    pass
                self._schutz_log('ein Fahrzeug in evcc %s (von %s)' % ('ist kein Auto' if an else 'ist wieder ein Auto', von))   # nie Name oder Kennung: das Protokoll wird weitergegeben
                self._plan_anstossen('Autos in evcc geaendert')
            return 200, {'ok': True, 'geraete': sorted(neu)}
        finally:
            os.close(fd)

    def evcc_ladepunkte_schreiben(self, body, von):   # LADEPUNKT_WAHL_V1
        """{art evcc_ladepunkte, aus [Titel], an} -> (code, Antwort): diese Ladepunkte aus evcc zeigt und plant die App nicht, alle anderen schon. Schreibt nur evcc_geraete.json."""
        from basis import evcc_geraete as EG
        p = os.path.join(self.steller_home, EG.REL)
        if not EG.LADEPUNKT_WAHL or not os.path.isdir(os.path.dirname(p)):
            return 409, {'ok': False, 'grund': 'Die App plant hier noch nicht'}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            neu, grund = EG.setzen_aus(body.get('aus'), (autos_anzeige(self.steller_home) or {}).get('ladepunkte') or [])
            if neu is None:
                return 400, {'ok': False, 'grund': grund}
            if neu != sorted(EG.gespeichert(p)):
                if os.path.islink(p) or os.path.isdir(p):
                    return 409, {'ok': False, 'grund': 'evcc_geraete.json ist keine einfache Datei'}
                schutz_atomar(p, {'fassung': EG.FASSUNG, 'geraete': EG.lesen(p), 'ladepunkte_aus': neu})
                self._schutz_log('Ladepunkte aus evcc: %d abgewaehlt (von %s)' % (len(neu), von))   # nie ein Titel: das Protokoll wird weitergegeben
                self._plan_anstossen('Ladepunkte in evcc geaendert')
            return 200, {'ok': True, 'aus': neu}
        finally:
            os.close(fd)

    # ANMELDUNG_V1
    def _dauer_programm(self, G):   # LAUF_DAUER_V1: ein Geraet, das sein Programm meldet -> die gemessene Laufzeit genau dieses Programms (Treiber); lief es noch nie, die laengere aus Schaetzung und
        # gelerntem Lauf (der stammt vielleicht von einem kurzen Programm). -> (min oder None, Programm, gemessen). Wirft nie.
        try:
            if not LAUF_DAUER or G['schalten'].get('art') != 'fernstart' and not isinstance(G['schalten'].get('programm'), dict):
                return None, None, False
            from basis import geraete_tabelle as GT
            k = GT.kanal_lesen(self.steller_home, G.get('stellweg') or 'ding_%s' % G['id'])[0]
            f = ((k or {}).get('teile') or {}).get('fernstart') or {}
            if not isinstance(G['schalten'].get('programm'), dict) and not f.get('dauer_von'):   # GERAET_MELDET_V1: ohne eigenes Programm zaehlt nur, was es selbst meldet
                return None, None, False
            gut = lambda y: isinstance(y, (int, float)) and not isinstance(y, bool) and 0 < y <= 1440   # noqa: E731
            if gut(f.get('dauer_min')):
                return float(f['dauer_min']), f.get('programm'), True
            d = G['ziel'].get('dauer_min', 120)
            L = [float(y) for y in (d.get('vorgabe') if isinstance(d, dict) else d, self._dauer_plan(G)) if gut(y)]
            return (max(L) if L else None), f.get('programm'), False
        except Exception:   # noqa: BLE001
            return None, None, False

    def _laengen(self, G):   # LAENGE_V1: {kurz|normal|lang: (min, kwh oder None)} fuer ein Geraet am Stecker mit erkanntem Start: Laeufe, die der Mensch so nannte (Treiber), sonst aus allen gemessenen; {} ohne. Wirft nie.
        try:
            z = G['ziel']
            if not FRIST_WAHL or z.get('modus') != 'start_planen' or z.get('start_erkennen') is not True:
                return {}
            zahl = lambda y, a, b: isinstance(y, (int, float)) and not isinstance(y, bool) and a <= y <= b   # noqa: E731
            r = {}
            try:
                with open(os.path.join(self.steller_home, GELERNT_DATEI), encoding='utf-8') as f:
                    L = json.load(f)['geraete'][z.get('profil') or G.get('name')]['programme']['gelernt']['laeufe']
                L = [x for x in L if zahl(x[1], 0.02, 12) and zahl(x[2], 10, 720)]
                if len(L) >= 3:
                    m, w = sorted(x[2] for x in L), sorted(x[1] for x in L)
                    r = {a: (float(m[int(q * (len(L) - 1))]), round(float(w[int(k * (len(L) - 1))]), 3)) for a, (q, k) in LAENGEN.items()}
            except Exception:   # noqa: BLE001 -- noch nichts gemessen
                pass
            from basis import geraete_tabelle as GT
            k = GT.kanal_lesen(self.steller_home, G.get('stellweg') or 'ding_%s' % G['id'])[0]
            for a, x in (((k or {}).get('teile') or {}).get('laengen') or {}).items():
                if a in LAENGEN and zahl(x[0], 10, 720):
                    r[a] = (float(x[0]), float(x[1]) if zahl(x[1], 0.02, 12) else (r.get(a) or (0, None))[1])
            return r
        except Exception:   # noqa: BLE001
            return {}

    def _lauf_angabe(self, G, e):   # GERAET_MELDET_V1, LAENGE_V1: (min, wofuer, gemessen) und was die Anmeldung e zu genau diesem Lauf noch traegt ({dauer_von, kwh}). Wirft nie.
        d = self._dauer_programm(G)
        try:
            W = lambda k: {'kwh': round(float(k), 3)} if isinstance(k, (int, float)) and not isinstance(k, bool) and 0 < k <= 20 else {}   # noqa: E731
            if MELDET and d[2]:
                from basis import geraete_tabelle as GT
                k = GT.kanal_lesen(self.steller_home, G.get('stellweg') or 'ding_%s' % G['id'])[0]
                f = ((k or {}).get('teile') or {}).get('fernstart') or {}
                return d, dict({'dauer_von': 'geraet'} if f.get('dauer_von') == 'geraet' else {}, **W(f.get('kwh')))
            if e.get('von') == 'erkannt':
                L = self._laengen(G)
                a = e.get('laenge') if e.get('laenge') in LAENGEN else None
                x = L.get(a or 'lang')   # ohne Antwort: ein langer Lauf, damit er rechtzeitig fertig wird
                if x:
                    return (x[0], a or 'lang', True), dict({'dauer_von': 'laenge'}, **(W(x[1]) if a else {}))
        except Exception:   # noqa: BLE001 -- dann wie ohne
            pass
        return d, {}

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
            from basis.treiber_geraet import frist_uhr, frist_weiter, regeln_von
            z = G['ziel']
            d = z.get('dauer_min', 120)
            r = frist_weiter(z, t if seit is None else seit, dauer or self._dauer_gelernt(G) or float(d.get('vorgabe') if isinstance(d, dict) else d), t)
            if r is None and seit is not None and regeln_von(z) and frist_uhr(z, None, seit, seit) <= t:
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
            d = max(dauer or 0, (fb - sp) / 60.0)
            if TG.start_zeiten(G['ziel']):   # START_ZEITEN_V1: der spaeteste Start liegt dort am Ende der Startzeit, nicht eine Laufdauer vor der Frist
                v = G['ziel'].get('dauer_min', 120)
                d = dauer or e.get('dauer_min') or float(v.get('vorgabe') if isinstance(v, dict) else v)
            r = TG.frist_weiter(G['ziel'], _iso_zeit(e['seit']), d, t, fb)
            return {} if r is None or jetzt_iso(r[0]) == e.get('frist') else {'frist': jetzt_iso(r[0]), 'frist_statt': jetzt_iso(r[1]), 'frist_ab': jetzt_iso(t)}
        except Exception:   # noqa: BLE001 -- dann wie zuvor
            return {}

    def _anmeldung_dazu(self, G, t, von=None):   # was der Motor beim Anmelden ohne feste Zeit mitgibt: FRIST_WEITER_V1 frist/frist_statt, DAUER_GELERNT_V1 dauer_min, REGEL_NEU_V1 regeln. Wirft nie.
        try:
            from basis.treiber_geraet import regeln_text
            d_ = self._dauer_gelernt(G)
            p_, m_ = self._lauf_angabe(G, {'von': von})
            return dict(self._smart_frist(G, t, p_[0] or d_) or (self._frist_weiter(G, t, dauer=p_[0]) if m_.get('dauer_von') else self._frist_weiter(G, t)), regeln=regeln_text(G), **dict(dauer_dazu(p_) if p_[0] else {'dauer_min': d_} if d_ else {}, **m_))
        except Exception:   # noqa: BLE001
            return {}

    def _smart_frist(self, G, t, dauer):   # SMARTSTART_V1: es wartet auf SmartStart -> {frist, frist_wahl, smart}: der Mensch hat das Ende am Geraet gewaehlt. {} ohne, oder wenn es nicht (mehr) zu schaffen ist. Wirft nie.
        try:
            from basis import geraete_tabelle as GT
            from basis.treiber_geraet import regeln_von
            k = GT.kanal_lesen(self.steller_home, G.get('stellweg') or 'ding_%s' % G['id'])[0]
            b = _iso_zeit((((k or {}).get('teile') or {}).get('fernstart') or {}).get('smart', {}).get('ende')) if SMARTSTART else None
            d = G['ziel'].get('dauer_min', 120)
            f = {} if b is None or not regeln_von(G['ziel']) else {'frist': jetzt_iso(b - SMART_RAND_S), 'frist_wahl': True}   # ohne Regeln je Tageszeit gilt die feste Uhrzeit
            return dict(f, smart=f['frist']) if f and self._wahl_bleibt(f, t, dauer or float(d.get('vorgabe') if isinstance(d, dict) else d)) else {}
        except Exception:   # noqa: BLE001 -- dann die Fristen der App
            return {}

    @staticmethod
    def _wahl_bleibt(e, t, dauer):   # FRIST_WAHL_V1: hat der Mensch diese Frist gewaehlt, und ist sie noch zu schaffen?
        f = _iso_zeit(e.get('frist')) if FRIST_WAHL and e.get('frist_wahl') else None
        return f is not None and t + (dauer or 0.0) * 60.0 <= f + 900

    def _fristen(self, G, e, k, t):   # FRIST_WAHL_V1 -> [{bis, ct}]: was die Nachricht zur Wahl stellt (hoechstens zwei); ct = so viel weniger kostet der Strom laut Plan (None: er sagt es nicht). [] ohne. Wirft nie.
        try:
            m = (k or {}).get('einmal') or {}
            if not FRIST_WAHL or e.get('von') != 'erkannt' or e.get('fertig_bis') is not None or m.get('phase') != 'wartet':
                return []
            from basis.treiber_geraet import fristen_wahl
            d = G['ziel'].get('dauer_min', 120)
            L = fristen_wahl(G['ziel'], t, _zahl_oder(e.get('dauer_min')) or self._dauer_gelernt(G) or float(d.get('vorgabe') if isinstance(d, dict) else d), _iso_zeit(e.get('frist')) or _iso_zeit(m.get('fertig_bis')))   # eben gewaehlt: der Kanal ist noch der alte
            sb_ = _iso_zeit(e.get('smart') or self._smart_frist(G, t, None).get('smart'))   # SMARTSTART_V1: spaeter startet es laengst selbst
            L = [x for x in L if sb_ is None or x <= sb_]
            ct = {round(_iso_zeit(x[0]) or 0): _zahl_oder(x[1]) for x in m.get('fristen') or [] if isinstance(x, list) and len(x) == 2}
            return [{'bis': jetzt_iso(x), 'ct': ct.get(round(x))} for x in L[:2]]
        except Exception:   # noqa: BLE001
            return []

    def _anmeldung_wahl(self, name, eid, body):   # FRIST_WAHL_V1, LAENGE_V1: POST /api/v1/anmeldung {stellweg, an true, seit, frist | laenge} aus der Nachricht: aendert genau diese Anmeldung, solange sie wartet. Startet nichts.
        from basis import geraete_tabelle as GT
        t, fr, la = self.uhr(), body.get('frist'), body.get('laenge')
        if (fr is None) == (la is None) or la is not None and la not in LAENGEN:
            return 400, {'ok': False, 'fehler': 'frist (Zeit) oder laenge (kurz, normal, lang)'}
        zu = (409, {'ok': False, 'zu_spaet': True, 'grund': 'dieser Start wartet nicht mehr'})
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            al = anmeldung_lesen(self.ort)
            e, G, k = al.get(name), self._basis_holen()[0].geraet(eid), GT.kanal_lesen(self.steller_home, name)[0]
            if e is None or e.get('seit') != body.get('seit') or e.get('von') != 'erkannt' or e.get('fertig_bis') is not None or ((k or {}).get('einmal') or {}).get('phase') != 'wartet' or k['einmal'].get('gesendet') or (k.get('geschrieben') and 'on' in (k.get('soll') or {}).values()):   # der Startbefehl ist schon hinaus (gerade eben: nur 'geschrieben')
                return zu
            if fr is not None:
                f = _iso_zeit(fr)
                if f is None or not any(abs(f - _iso_zeit(x['bis'])) < 60 for x in self._fristen(G, e, k, t)):
                    return 409, {'ok': False, 'zu_spaet': True, 'grund': 'diese Zeit ist nicht mehr zu schaffen'}
                n = dict({a: b for a, b in e.items() if a not in ('frist_statt', 'smart')}, **({'smart_war': e['smart']} if e.get('smart') else {}), frist=jetzt_iso(f), frist_wahl=True, frist_ab=jetzt_iso(t))
            else:
                if not self._laengen(G).get(la):
                    return 409, {'ok': False, 'grund': 'f\u00fcr dieses Ger\u00e4t sind noch keine L\u00e4ufe gemessen'}
                p, m = self._lauf_angabe(G, dict(e, laenge=la))
                n = dict({a: b for a, b in e.items() if a not in ('dauer_von', 'kwh', 'frist_ab')}, laenge=la, frist_ab=jetzt_iso(t), **dict(dauer_dazu(p), **m))
                if not self._wahl_bleibt(n, t, p[0]):
                    n = dict({a: b for a, b in n.items() if a not in ('frist', 'frist_statt', 'frist_wahl')}, **self._frist_weiter(G, t, _iso_zeit(e['seit']), p[0]))
            schutz_atomar(os.path.join(self.ort, ANMELDUNG_DATEI), {'fassung': ANMELDUNG_FASSUNG, 'stellwege': dict(al, **{name: n})})
            self._schutz_log('anmeldung %s: %s gewaehlt (Handy)' % (name, 'fertig bis %s' % n['frist'] if fr is not None else 'Lauf %s' % la))
            if PLAN_ANMELDUNG:
                self._plan_anstossen('anmeldung %s: %s gewaehlt' % (name, 'Frist' if fr is not None else 'Laenge'))
            self._nachsehen([name])
            return 200, {'ok': True, 'stellweg': name, 'anmeldung': n}
        except Exception as x:   # noqa: BLE001
            return 503, {'ok': False, 'fehler': 'Ger\u00e4t nicht lesbar: %s' % str(x)[:120]}
        finally:
            os.close(fd)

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
                    r_, ((d_, p_, gem_), me_) = regeln_text(G), self._lauf_angabe(G, an[sw])
                except Exception:   # noqa: BLE001 -- gerade nicht lesbar: es bleibt, wie es ist
                    continue
                if not isinstance((G or {}).get('ziel'), dict) or ((k or {}).get('einmal') or {}).get('phase') != 'wartet':   # im Lauf aendert sich keine Frist
                    continue
                da_ = an[sw].get('dauer_min')
                da_ = float(da_) if isinstance(da_, (int, float)) and not isinstance(da_, bool) and 0 < da_ <= 1440 else None
                dn_ = d_ is not None and (da_ is None or (abs(d_ - da_) >= 1 if gem_ or p_ != an[sw].get('dauer_fuer') else d_ - da_ >= 1))   # LAUF_DAUER_V1: am Geraet umgewaehlt, oder jetzt gemessen; ohne Messung nur laenger, sonst schwankte sie mit dem Alter des Plans
                if an[sw].get('dauer_von') == 'geraet' and not me_.get('dauer_von'):   # GERAET_MELDET_V1: es meldet sie gerade nicht. Dasselbe Programm: was es sagte, gilt; ein anderes: wieder die Schaetzung, auch ohne eigenen Programmsensor
                    p_ = p_ or (((k or {}).get('teile') or {}).get('fernstart') or {}).get('programm')
                    if p_ in (None, an[sw].get('dauer_fuer')):
                        d_, me_ = None, {}
                        dn_ = False
                    elif d_ is None:
                        sch_ = G['ziel'].get('dauer_min', 120)
                        d_ = float(_zahl_oder(sch_.get('vorgabe') if isinstance(sch_, dict) else sch_) or 120.0)
                dn_ = dn_ or d_ is not None and (me_.get('dauer_von') != an[sw].get('dauer_von') or abs((me_.get('kwh') or 0.0) - (_zahl_oder(an[sw].get('kwh')) or 0.0)) >= 0.05)   # GERAET_MELDET_V1: andere Einstellung am Geraet
                ohne_ = {f: v for f, v in an[sw].items() if not (dn_ and f in ('dauer_von', 'kwh'))}
                da_neu = dict(dauer_dazu((d_, p_, gem_)), **me_) if dn_ else {}
                if an[sw].get('fertig_bis') is not None:   # feste Zeit: die Frist bleibt, nur die Dauer folgt
                    if dn_:
                        neu[sw] = dict(ohne_, **da_neu)
                    continue
                lu_ = self._frist_luecke(G, t, an[sw], k['einmal'], d_)
                if lu_:
                    neu[sw] = dict(ohne_, **lu_, **da_neu)
                    lu_sw.add(sw)
                    continue
                sw_ = an[sw].get('smart') or an[sw].get('smart_war')
                sm_ = self._smart_frist(G, t, d_ or da_) if sw_ or not an[sw].get('frist_wahl') else {}   # SMARTSTART_V1: am Geraet neu eingestellt, oder erst jetzt gemeldet; auf dem Handy gewaehlt geht vor, bis es am Geraet wieder jemand aendert
                if sm_ and abs(_iso_zeit(sm_['smart']) - (_iso_zeit(sw_) or 0.0)) >= SMART_NEU_S:
                    neu[sw] = dict({f: v for f, v in ohne_.items() if f not in ('frist_statt', 'smart_war')}, regeln=r_, frist_ab=jetzt_iso(t), **dict(da_neu, **sm_))
                    continue
                if r_ == an[sw].get('regeln') and not dn_:
                    continue
                if 'regeln' not in an[sw]:   # Anmeldung aus einer aelteren Fassung: nur merken, womit sie rechnet
                    alt_.add(sw)
                    neu[sw] = dict(an[sw], regeln=r_)
                    continue
                da_ = d_ if dn_ else da_
                if self._wahl_bleibt(an[sw], t, da_):   # FRIST_WAHL_V1: die gewaehlte Frist gilt, solange sie zu schaffen ist
                    neu[sw] = dict(ohne_, regeln=r_, **da_neu)
                    continue
                neu[sw] = dict({f: v for f, v in ohne_.items() if f not in ('frist', 'frist_statt', 'frist_wahl')}, regeln=r_, **dict(da_neu, **self._frist_weiter(G, t, _iso_zeit(an[sw]['seit']), da_)))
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

    def fahrtag_schreiben(self, body):   # FAHRTAG_V1
        """POST /api/v1/fahrtag -> (code, Antwort). Ein neuer Inhalt stoesst den Plan an, sonst wird nur der Stand jung."""
        from basis import fahrplan as fp
        f = fp.pruefe_signal(body.get('autos')) or (None if isinstance(body.get('anpassen'), bool) else 'anpassen fehlt')
        if f:
            return 400, {'ok': False, 'fehler': f}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            p = os.path.join(self.ort, fp.DATEI)
            alt = {} if os.path.islink(p) else fp.lesen(p)
            jung = dt.datetime.fromtimestamp(self.uhr()).astimezone()
            neu = {'fassung': fp.DATEI_FASSUNG, 'stand': jetzt_iso(self.uhr()), 'anpassen': body['anpassen'], 'autos': {k: {x: a[x] for x in ('tage', 'um') if a.get(x)} for k, a in body['autos'].items() if a.get('tage')}}
            gleich = (fp.tage(alt, jung), fp.anpassen(alt)) == (fp.tage(neu, jung), neu['anpassen'])
            if os.path.islink(p):
                os.remove(p)
            schutz_atomar(p, neu)
            if not gleich:
                self._plan_anstossen('Fahrtage')
            return 200, {'ok': True, 'neu': not gleich}
        except OSError as x:
            return 503, {'ok': False, 'fehler': 'nicht gespeichert (%s)' % type(x).__name__}
        finally:
            os.close(fd)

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
        if an and ('frist' in body or 'laenge' in body):   # auch ausgeschaltet nie als gewoehnliches Anmelden
            return self._anmeldung_wahl(name, e['id'], body) if FRIST_WAHL else (409, {'ok': False, 'grund': 'das geht gerade nicht'})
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
            if an:
                self._nachsehen([name])   # GLEICH_KNOPF_V1: 'jetzt starten' wirkt gleich, nicht erst zur naechsten Minute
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
                fw_[sw], er_[sw] = self._anmeldung_dazu(g_, t, 'erkannt'), te_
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

    def _nachsehen(self, stellwege):   # GLEICH_V1: den Auftrag fuer start.py ablegen (GLEICH_KNOPF_V1: auch fuer Geraete am Stecker). Wirft nie.
        if not GLEICH:
            return
        try:
            t = self.uhr()
            self.nachsehen_l = dict({sw: x for sw, x in self.nachsehen_l.items() if 0 <= t - x <= NACHSEHEN_MIT_S}, **{sw: t for sw in stellwege})   # der vorige Auftrag ist vielleicht noch nicht abgeholt
            L = sorted(e['stellweg'] for e in (self._geraete() or {}).get('geraete') or [] if e.get('stellweg') in self.nachsehen_l and e.get('app') and e.get('steller') == 'ha_profil')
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
        if MELDET and 'meldet' in body:   # GERAET_MELDET_V1: nur merken, welche Entity was ist
            m_ = body['meldet']
            if not isinstance(m_, dict) or not all(f_ in MELDET_FELDER and isinstance(x_, str) and re.match(r'^%s\.[a-z0-9_]{1,200}\Z' % ('binary_sensor' if f_ == 'smartgrid' else 'sensor'), x_) for f_, x_ in m_.items()):
                return 400, {'ok': False, 'fehler': 'meldet: {%s: Entity}' % '|'.join(MELDET_FELDER)}
        fd = self._schutz_sperre()
        if fd is None:
            return 503, {'ok': False, 'fehler': 'Motor belegt (motor.lock)'}
        try:
            if MELDET and 'meldet' in body:
                schutz_atomar(os.path.join(self.ort, MELDET_DATEI), {'fassung': MELDET_FASSUNG, 'stellwege': dict(meldet_lesen(self.ort), **{sw: body['meldet']})})
                return 200, {'ok': True, 'meldet': body['meldet']}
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
            if g.startswith('Absicht ab ') and (k.get('teile') or {}).get('laden_steht') and not {'halten', 'entladen_grenze'} & set(k['teile'].get('griffe') or ()):   # LADEGRENZE_HALT_V1: der Plan will schon etwas anderes, sein Grund passt nicht zu dem, was steht
                return LADEN_STEHT_TEXT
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
            fertig = s_.get('satz') if isinstance(s_, dict) and plan != LADEN_STEHT_TEXT else None   # GEMEINSAM_TEXT_V1: der Satz der gemeinsamen Rechnung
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
        if FAHRTAG and pfad == FAHRTAG_PFAD:
            return self.fahrtag_schreiben(body)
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
                if name in gopt and isinstance(e, dict) and e.get('scharf') is False and e.get('von') == 'Motor' and not neu_datei:   # RUHE_AUSFALL_V1: die App hatte sich selbst gesperrt, jetzt will es ein Mensch
                    ist_an = True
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
                            motor.waechter_melden((parse_qs(u.query).get('waechter') or [None])[0], (parse_qs(u.query).get('rahmen') or [None])[0], ak_, wp_, (parse_qs(u.query).get('modus') or [None])[0], (parse_qs(u.query).get('preis') or [None])[0], (parse_qs(u.query).get('plan') or [None])[0])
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
                        d = dict(basis, **lernen_lesen(motor.steller_home), tag=motor.tag_quellen())   # PLAN_STELLER_HEIM_V1: Steller-Heim (Rechner: = HOME; App: Kettenheim); TAG_STUNDEN_V1
                        d['fehlt'] = motor.was_fehlt(d.get('karten'))   # WAS_FEHLT_V1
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
                    elif PV_RUECKBLICK and u.path == PV_RUECKBLICK_PFAD:   # PV_RUECKBLICK_V1
                        d = dict(basis, **motor.pv_rueckblick({n_: v_[-1] for n_, v_ in parse_qs(u.query).items()}))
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
                self._umzug_takt()   # REGLER_UMZUG_V1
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


def pv_rueckblick(home, von, bis):
    """PV_RUECKBLICK_V1: was der Plan 24 Stunden vorher an Sonnenstrom erwartet hatte -> {stunden: [[Beginn (s seit 1970), kWh]], ab: Beginn der aeltesten Vorhersage oder None}.
    Quelle: lernen/stunde.csv des Lernkerns (App: Kernheim, Rechner: HOME; Vorlauf 96, jede Nacht um den Vortag laenger); fuer Stunden, die dort noch fehlen, die Plaene selbst
    (der Verteiler behaelt rund zwei Tage). Eine Stunde ohne Vorhersage fehlt in der Liste, sie ist nie 0. Liest nur; eine kaputte Zeile oder Datei zaehlt wie eine fehlende."""
    S, ab = {}, None
    for o in (os.path.join(home, 'kern', 'lernen'), os.path.join(home, 'lernen')):
        try:
            with open(os.path.join(o, 'stunde.csv'), encoding='ascii', errors='replace') as f:
                kopf = f.readline().strip().split(',')
                i_s, i_v, i_p = (kopf.index(n) for n in ('stunde', 'vorlauf', 'pv_plan'))
                for z in f:
                    w = z.rstrip('\n').split(',')
                    try:
                        if int(w[i_v]) != PV_RUECKBLICK_VORLAUF or not w[i_p]:
                            continue
                        t, v = int(dt.datetime.fromisoformat(w[i_s]).timestamp()), float(w[i_p])
                    except (ValueError, IndexError):
                        continue
                    if not 0 <= v < 1e4:   # auch nan
                        continue
                    ab = t if ab is None else min(ab, t)
                    if von <= t < bis:
                        S[t] = v
            break
        except (OSError, ValueError):
            S, ab = {}, None
    ort = int(dt.datetime.fromtimestamp(von).astimezone().utcoffset().total_seconds())
    fehlt = [t for t in range(von + -(von + ort) % 3600, bis, 3600) if t not in S]   # volle Ortsstunden: es gibt Orte mit halben Stunden
    if fehlt:
        P = {}   # Viertel, in dem ein Plan beginnt -> die juengste Datei dazu
        try:
            namen = sorted(os.listdir(os.path.join(home, 'verteiler')))
        except OSError:
            namen = []
        for n in namen:
            if re.fullmatch(r'plan_\d{8}_\d{4}\.json', n):
                try:
                    P[int(dt.datetime.strptime(n[5:18], '%Y%m%d_%H%M').timestamp()) // 900 * 900] = n
                except ValueError:
                    pass
        for t in fehlt:
            n = P.get(t - PV_RUECKBLICK_VORLAUF * 900)
            try:
                with open(os.path.join(home, 'verteiler', n or ''), encoding='utf-8') as f:
                    d = json.load(f)
                w = [float(x) for x in d['reihen']['pv'][PV_RUECKBLICK_VORLAUF:PV_RUECKBLICK_VORLAUF + 4]]
                if int(dt.datetime.fromisoformat(d['zeiten'][PV_RUECKBLICK_VORLAUF]).timestamp()) == t and len(w) == 4 and all(0 <= x < 1e4 for x in w):
                    S[t] = round(sum(w), 4)
                    ab = t if ab is None else min(ab, t)
            except (OSError, ValueError, KeyError, IndexError, TypeError):
                pass
    return {'stunden': [[t, S[t]] for t in sorted(S)], 'ab': ab}


def plan_mit_lage(home, lage_home, jetzt, leer=False):
    """PLAN_LAGE_V1: plan_lesen; ohne Plan sagt die App in Klartext, warum -- der Grund der Datei bleibt daneben (grund_datei)."""
    d = plan_lesen(home, jetzt)
    g = None if d.get('ok') is True else PLAN_LAGE_LEER if leer else plan_lage_lesen(lage_home, jetzt)   # leer: noch kein Haus uebernommen
    d = dict(d, grund=g, grund_datei=d.get('grund')) if g else d
    a = autos_anzeige(home)
    return dict(d, autos=ladeplan_dazu(a, home, jetzt)) if a else d


def ladeplan_dazu(a, home, jetzt):
    """FAHRPLAN_V1: je Auto, was die App gerade an seinen Ladeplaenen in evcc geaendert hat: ladeplan {aus, einmal: {soc, um}, hand}. Nur fuer die Seite. Wirft nie."""
    try:
        with open(os.path.join(home, 'treiber', 'evcc_rahmen', 'zustand.json'), encoding='utf-8') as f:
            Z = json.loads(f.read(262144))['rahmen'].get('plaene') or {}
        def je(z):
            e = z.get('einmal') or {}
            x = {'aus': any(v.get('steht') is True for v in (z.get('aus') or {}).values()), 'hand': (z.get('hand_bis') or 0) > jetzt}
            return dict(x, einmal={'soc': e['soc'], 'um': e['time']}) if e.get('steht') is True else x
        return dict(a, autos=[dict(x, ladeplan=je(Z[x['id']])) if x.get('id') in Z else x for x in a['autos']])
    except Exception:   # noqa: BLE001
        return a


def autos_anzeige(home):
    """AUTOS_V1: -> {stand, autos: [...]} aus grundlast.py (App: Kernheim, Rechner: HOME) oder None. Name und Ladestand je Auto, auch ohne Plan. Liest nur, wirft nie."""
    for o in (os.path.join(home, 'kern', 'grundlast'), os.path.join(home, 'grundlast')):
        try:
            with open(os.path.join(o, 'autos.json'), encoding='ascii') as f:
                d = json.load(f)
            if time.time() - dt.datetime.fromisoformat(d['stand']).timestamp() > 86400:   # die Liste wird nicht mehr geschrieben (evcc entfernt, anderer Zaehler): nie fuer immer
                continue
            if isinstance(d['autos'], list) and all(isinstance(a, dict) for a in d['autos']):
                from basis import evcc_geraete as EG
                G = EG.lesen(os.path.join(home, EG.REL)) if EG.KEIN_AUTO else {}   # KEIN_AUTO_V1: sie fehlen unter den Autos, die Einrichtung kennt sie weiter
                A = [a for a in d['autos'] if a.get('id') not in G or a.get('kein_auto') is True][:12]
                weg = EG.lesen_aus(os.path.join(home, EG.REL))   # LADEPUNKT_WAHL_V1: die Wahl von eben, auch bevor die Grundlast evcc wieder gelesen hat
                T = [x.get('titel') for x in d.get('ladepunkte') or () if isinstance(x, dict)]
                P = [dict(x, aus=x['titel'] in weg and T.count(x['titel']) == 1) for x in d.get('ladepunkte') or () if isinstance(x, dict) and isinstance(x.get('titel'), str)] if EG.LADEPUNKT_WAHL else []
                P = P if len(P) > 1 else []
                if P and all(x['aus'] for x in P):   # evcc_geraete.anwenden zeigt dann alle
                    P = [dict(x, aus=False) for x in P]
                return dict({'stand': d['stand'], 'autos': A}, **({'geraete': [{'id': k, 'name': str(v.get('name') or k)} for k, v in G.items()]} if G else {}), **({'ladepunkte': P} if P else {})) if A or G or P else None
        except (OSError, ValueError, KeyError, TypeError):
            pass
    return None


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


def kennwert_gilt(ov, standort, platz, name):   # REGLER_UMZUG_V2
    """-> der Kennwert, der mit dem Overlay ov ueber dem Standort gilt, oder None"""
    kv_ = ((ov or {}).get('kennwerte') or {}).get(platz)
    if isinstance(kv_, dict) and name in kv_:
        return kv_[name]
    return next((d_['kennwerte'][name] for d_ in standort.get('dinge') or [] if isinstance(d_, dict) and d_.get('platz') == platz and isinstance(d_.get('kennwerte'), dict) and name in d_['kennwerte']), None)


def kennwert_frage(kat, namen):   # REGLER_UMZUG_V2: ['platz.kennwert'] -> die Fragen, wie sie in der Einrichtung stehen
    f_ = lambda p_, k_: (((kat.get('plaetze') or {}).get(p_) or {}).get('kennwerte') or {}).get(k_)   # noqa: E731
    return ', '.join('\u201e%s\u201c' % (e_.get('anzeige') or e_.get('text') or n_) if isinstance(e_, dict) else n_ for n_, e_ in ((x_, f_(*x_.split('.', 1))) for x_ in namen))


def regler_kennwerte(standort):
    """REGLER_UMZUG_V2 -> {(platz, kennwert)}, an denen die Regel eines Geraets haengt: ihr geraet.ziel.w liest dafuer einen Regler in Home Assistant."""
    r = set()
    for d_ in (standort.get('dinge') if isinstance(standort, dict) else None) or []:
        g_ = d_.get('geraet') if isinstance(d_, dict) else None
        z_ = g_.get('ziel') if isinstance(g_, dict) else None
        w_ = z_.get('w') if isinstance(z_, dict) else None
        r |= {REGLER_KENNWERT[k_] for k_, v_ in (w_.items() if isinstance(w_, dict) else ()) if k_ in REGLER_KENNWERT and isinstance(v_, dict) and v_.get('entity')}
    return r


MUTANTEN = [
    ("            if halt_:\n", "            if False:\n", 'REGLER_UMZUG_V2: Uebernehmen nimmt den Wert weg, an dem die Regel haengt'),
    (" | {'%s.%s' % x_ for x_ in regler_kennwerte(basis)}", "", 'REGLER_UMZUG_V2: ohne Merker kein Schutz'),
    ("                fehlt_ = self._umgezogen_leer(ad, basis, alt, neu)", "                fehlt_ = []", 'REGLER_UMZUG_V2: ein geleerter Wert holt den alten Regler zurueck'),
    ("re.match(r'^%s\\.[a-z0-9_]{1,200}\\Z' % ('binary_sensor' if f_ == 'smartgrid' else 'sensor'), x_) for f_", "True for f_", 'GERAET_MELDET_V1: jede Entity wird angenommen'),
    ("self._smart_frist(G, t, p_[0] or d_) or (", "(", 'SMARTSTART_V1: beim Anmelden zaehlt das Ende am Geraet nicht'),
    ("jetzt_iso(b - SMART_RAND_S)", "jetzt_iso(b)", 'SMARTSTART_V1: App und Geraet starten zugleich'),
    ("(_iso_zeit(sw_) or 0.0)) >= SMART_NEU_S", "(_iso_zeit(sw_) or 0.0)) >= 1", 'SMARTSTART_V1: jede Schwankung rechnet neu'),
    ("{'smart_war': e['smart']} if e.get('smart') else {}", "{}", 'SMARTSTART_V1: nach der Wahl auf dem Handy zaehlt ein neues Ende am Geraet nicht mehr'),
    ("sw_ = an[sw].get('smart') or an[sw].get('smart_war')", "sw_ = an[sw].get('smart') or 'x'", 'SMARTSTART_V1: die Wahl auf dem Handy haelt nicht'),
    ("if a not in ('frist_statt', 'smart')}", "if a != 'frist_statt'}", 'SMARTSTART_V1: nach der Wahl auf dem Handy bleibt die alte Marke'),
    ("            L = [x for x in L if sb_ is None or x <= sb_]\n", "", 'SMARTSTART_V1: eine Zeit zur Wahl, vor der es laengst selbst startet'),
    ("if f and self._wahl_bleibt(f, t, dauer or", "if f or self._wahl_bleibt(f, t, dauer or", 'SMARTSTART_V1: ein Ende, das nicht zu schaffen ist'),
    ("(('selbst',) if k['einmal'].get('selbst') else ())", "()", 'SMARTSTART_V1: der Zustand nennt den eigenen Start nicht'),
    ("                    out[sw]['meldet'] = me_[sw]", "                    pass", 'GERAET_MELDET_V1: der Zustand nennt die Sensoren nicht'),
    ("abs((me_.get('kwh') or 0.0) - (_zahl_oder(an[sw].get('kwh')) or 0.0)) >= 0.05", "False", 'GERAET_MELDET_V1: anderer Verbrauch bleibt liegen'),
    ("if not (dn_ and f in ('dauer_von', 'kwh'))}", "}", 'GERAET_MELDET_V1: der Verbrauch des alten Programms bleibt'),
    ("                    if p_ in (None, an[sw].get('dauer_fuer')):", "                    if False:", 'GERAET_MELDET_V1: eine Luecke in der Meldung verkuerzt die Dauer'),
    ("                    elif d_ is None:\n", "                    elif False:\n", 'GERAET_MELDET_V1: ohne eigenen Programmsensor bleibt die Dauer des alten Programms'),
    ("                if self._wahl_bleibt(an[sw], t, da_):", "                if False:", 'FRIST_WAHL_V1: umgewaehlt vergisst die gewaehlte Frist'),
    ("        return f is not None and t + (dauer or 0.0) * 60.0 <= f + 900", "        return f is not None", 'FRIST_WAHL_V1: die Frist bleibt, auch wenn sie nicht zu schaffen ist'),
    ("if e is None or e.get('seit') != body.get('seit') or", "if e is None or", 'FRIST_WAHL_V1: eine alte Nachricht aendert die neue Anmeldung'),
    ("((k or {}).get('einmal') or {}).get('phase') != 'wartet' or k['einmal'].get('gesendet') or (k.get('geschrieben') and", "False or (k.get('geschrieben') and", 'FRIST_WAHL_V1: Wahl im Lauf'),
    (" or k['einmal'].get('gesendet') or (k.get(", " or (k.get(", 'FRIST_WAHL_V1: Wahl, obwohl der Startbefehl schon hinaus ist'),
    ("(k.get('geschrieben') and 'on' in (k.get('soll') or {}).values()):", "False:", 'FRIST_WAHL_V1: Wahl in der Minute des Startbefehls'),
    ("if f is None or not any(abs(f - _iso_zeit(x['bis'])) < 60 for x in self._fristen(G, e, k, t)):", "if f is None:", 'FRIST_WAHL_V1: jede Zeit wird angenommen'),
    ("frist=jetzt_iso(f), frist_wahl=True, frist_ab=jetzt_iso(t))", "frist=jetzt_iso(f), frist_wahl=True)", 'FRIST_WAHL_V1: der alte Plan gilt fuer die neue Frist weiter'),
    ("self._plan_anstossen('anmeldung %s: %s gewaehlt'", "str('anmeldung %s: %s gewaehlt'", 'FRIST_WAHL_V1: kein neuer Plan'),
    ("                x = L.get(a or 'lang')", "                x = L.get(a or 'kurz')", 'LAENGE_V1: ohne Antwort ein kurzer Lauf'),
    ("                if len(L) >= 3:", "                if False:", 'LAENGE_V1: die gemessenen Laeufe zaehlen nicht'),
    ("                    r[a] = (float(x[0]), float(x[1]) if", "                    r[a] = r.get(a) or (float(x[0]), float(x[1]) if", 'LAENGE_V1: was der Mensch so nannte, zaehlt nicht'),
    ("ab.setdefault(sw, j)", "ab.setdefault(sw, self.uhr())", 'ERSTER_PLAN_WARTET_V1: beim ersten Mal kurz Fehler'),
    ("roh['modus'] if isinstance(roh, dict) and 'modus' in roh else", "roh.get('modus') if isinstance(roh, dict) else", 'EVCC_FENSTER_V1: im Schalt-Test steht aus, obwohl evcc an ist'),
    ("        modus = gesetzt.group(1)\n", "        modus = 'now' if soll.get('wort') == 'frei' else 'off'\n", 'EVCC_FENSTER_V1: nach dem Wechsel des Waermeerzeugers steht laeuft, obwohl er ausging'),
    ("    if gesetzt:   #", "    if False:   #", 'EVCC_FENSTER_V1: das Wort hinkt einen Lauf hinterher'),
    ("        w = GERAET_WORTE[0] if modus == 'now' else GERAET_WORTE[3]\n", "        w = GERAET_WORTE[0] if soll.get('wort') == 'frei' else GERAET_WORTE[3]\n", 'EVCC_FENSTER_V1: das Wort sagt, was der Plan will, nicht was in evcc steht'),
    ("        if wir is False or (wort", "        if (wort", 'EVCC_FENSTER_V1: von Hand an gilt als Plan'),
    ("            if te['phase'] == 'laeuft':", "            if False:", 'EVCC_FENSTER_V1: im Schalt-Test steht Automatik aus'),
    ("    if g.startswith('Schutz totmann'):", "    if False:", 'EVCC_FENSTER_V1: ohne Waechter steht da kein aktueller Plan'),
    ("            elif EVCC_FENSTER:   #", "            if EVCC_FENSTER:   #", 'EVCC_FENSTER_V1: Fenster, obwohl evcc sie nicht mehr stellt'),
    ("'grund': kt, 'grund_klartext': kt,", "'grund': str((k or {}).get('status')), 'grund_klartext': kt,", 'EVCC_FENSTER_V1: Adresse von evcc im Fenster'),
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
    ("elif self.absturz_text and self.neustart and", "elif self.neustart and self.neustart['grund'] == 'nach Absturz' and", 'NEUSTART_STILL_V1: Warnung ohne Folge'),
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
    ("g_neu = sorted(set(g_neu) | set(UM.name_weg(", "g_neu = sorted(set(g_neu) & set(UM.name_weg(", 'VON_VORN_V1: der Schalt-Test des frueher gewaehlten Eintrags in evcc gilt weiter'),
    ("vv_ = SE.get('von_vorn') is True and not", "vv_ = False and not", 'VON_VORN_V1: eine alte Zahl aus der Oberflaeche ueberlebt den Neubeginn'),
    (" or k_ in (kwg_.get(p_) or ()) or ", " or ", 'KENNWERT_WEG_V1: Wert der Oberflaeche ueberlebt die Aenderung im Dialog'),
    ("if k_ in SE['ziele']}\n                if zl_:", "if k_ in SE['ziele']}\n                if False:", 'ZIEL_ENTWURF_V1: die fruehere Wahl unter Konfigurieren gilt still weiter'),
    ("None if offen_ else A.ziel(n_)", "A.ziel(n_)", 'ZIEL_OFFEN_V1: die Vorgabe des Katalogs steht als Angabe da'),
    ("        neu['ziele'] = dict(D(V, 'ziele'), **D(H, 'ziele'))   # ZIEL_ENTWURF_V1\n", "", 'ZIEL_ENTWURF_V1: der Weg zurueck verliert das Ziel von davor'),
    ("                    if rest_:\n                        alt_ov['ziele'] = rest_\n", "", 'ZIEL_ENTWURF_V1: ein Ziel, das der Entwurf nicht nennt, geht verloren'),
    ("                    heute['ziele'] = dict(heute['ziele'] if isinstance(heute.get('ziele'), dict) else {}, **zl_)\n", "", 'ZIEL_ENTWURF_V1: die Liste verschweigt die Aenderung'),
    ("lambda e_: UM.bestanden_tests(self.home, self.uhr(), e_), heute, self", "lambda e_: UM.bestanden_tests(self.home, self.uhr(), e_), None, self", 'HEUTE_GILT_V1: gegen die nackte Basis gelesen'),
    ("for k_, v_ in heute.items() if k_ != 'app_overlay'}", "for k_, v_ in heute.items()}", 'HEUTE_GILT_V1: die Marke des Overlays in der Basis'),
    ("for k_ in ('fassung', 'rollen', 'normierung') if k_ in alt_ov} if n_rv", "for k_ in ('fassung', 'rollen') if k_ in alt_ov} if n_rv", 'HEUTE_GILT_V1: die Form des getauschten Sensors fehlt'),
    ("if isinstance(v_, (int, float, str)) and not isinstance(v_, bool) or k_ in ZEIT", "if isinstance(v_, (int, float)) and not isinstance(v_, bool) or k_ in ZEIT", 'KENNWERT_WEG_V1: Kennwerte in Worten fehlen in GET standort'),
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
    ("                self._nachsehen([name])   # GLEICH_KNOPF_V1", "                pass   # GLEICH_KNOPF_V1", 'GLEICH_KNOPF_V1: jetzt starten wartet auf die naechste Minute'),
    ("            if an:\n                self._nachsehen(", "            if True:\n                self._nachsehen(", 'GLEICH_KNOPF_V1: auch das Abmelden'),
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
    ("os.path.join(self.home, 'zugang'),\n                  os.path.join(os.path.dirname(os.path.abspath(self._ordner() or self.home)), 'zugang')):", "self.home):", 'ZUGANG_APP_V1: Export schwaerzt die Zugaenge der App'),
    # GERAETE_ZUSTAND_V1 / GERAETE_SCHARF_V1 (MOTOR_V13): je Regel kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("**({'akku': WMELDE_AKKU} if AKKU_BASIS_ZUSTAND and akku_ == WMELDE_AKKU else {})", "**({'akku': WMELDE_AKKU} if AKKU_BASIS_ZUSTAND else {})", 'AKKU_WAECHTER_V1: akku nur mit der Meldung der Integration'),
    ("        r = {x: _akku_wert(b.get(x)) for x in ents if x in b}", "        r = {x: _akku_wert(b.get(x)) for x in b}", 'AKKU_BASIS_ZUSTAND_V1: nur die Entities des Geraets'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if e.get('art') in ('akku', 'wp'):   # AKKU_BASIS_ZUSTAND_V1", 'STROMHEIZUNG_V1: Thermostat traegt basis'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if False:   # AKKU_BASIS_ZUSTAND_V1", 'AKKU_BASIS_ZUSTAND_V1: Akku-Geraet traegt basis je Entity'),
    ("        if e.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_BASIS_ZUSTAND_V1", "        if e.get('art') == 'akku':   # AKKU_BASIS_ZUSTAND_V1", 'WP_WAECHTER_V1: Waermepumpe ueber Griffe traegt basis je Entity'),
    ("for x_ in (ag_, w_) if isinstance(x_, str)", "for x_ in () if isinstance(x_, str)", 'RUHE_AUSFALL_V1: die zweite Stufe bleibt stehen'),
    ("for x_ in (ag_, w_) if isinstance(x_, str)", "for x_ in (w_,) if isinstance(x_, str)", 'RUHE_AUSFALL_V1: die angesagte Stufe bleibt stehen'),
    (" and ausfall_gilt(sws, sw, na_):", ":", 'RUHE_AUSFALL_V1: schaltet gegen den Menschen ein'),
    ("(e.get('scharf') is True or e.get('von') == 'Motor')", "(e.get('scharf') is True)", 'RUHE_AUSFALL_V1: die eigene Sperre laesst das Wasser kalt'),
    ("    if not_aus is not None:\n        return False\n    if not isinstance(sws, dict):", "    if not isinstance(sws, dict):", 'RUHE_AUSFALL_V1: Not-Aus'),
    ("e.get('von') == 'Motor' and not neu_datei:", "False:", 'RUHE_AUSFALL_V1: das Aus eines Menschen gilt in der Sperre nicht'),
    (" and isinstance(sh, dict) and set(sh.values()) <= {k['ausfall'].get('soll')}:", ":", 'RUHE_AUSFALL_V1: Entfernen laesst den Heizstab an'),
    ("                        out[sw]['ausfall_s'] = round(jetzt - af_['seit'], 1)", "                        pass", 'RUHE_AUSFALL_V1: die Integration merkt die eigene Sperre nicht'),
    ("                if af_.get('entity') in (e.get('entities') or []) and all(", "                if all(", 'RUHE_AUSFALL_V1: fremde Entity'),
    ("k.get('ausfall') if isinstance(k, dict) and e.get('art') == 'betriebsart' and", "k.get('ausfall') if isinstance(k, dict) and", 'RUHE_AUSFALL_V1: an jeder Art'),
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
    ("if -60 <= a < UNLESBAR_S else None", "", 'UNLESBAR_SEIT_V1 ein stummes Geraet faellt nie auf'),
    ("                if vo_:   # UNLESBAR_SEIT_V1", "                if False:   # UNLESBAR_SEIT_V1", 'UNLESBAR_SEIT_V1 Fehler gleich nach dem Neustart'),
    ("                    out[sw].update(soll=dict(k['soll']) if isinstance(k, dict) and isinstance(k.get('soll'), dict) else None,", "                    out[sw].update(soll=None,", 'V15 Nachtrag: soll aus dem Kanal'),
    ("                    out[sw].update(soll=dict(k['soll']) if isinstance(k, dict) and isinstance(k.get('soll'), dict) else None,", "                    out[sw].update(soll=k.get('soll') if isinstance(k, dict) else None,", 'V15 Nachtrag: soll nur als Objekt'),
    ("            if w_ not in sys.path:   # PROBE_V1 (ZP KANN 8)", "            if True:   # PROBE_V1 (ZP KANN 8)", 'V15 ZP KANN 8: sys.path nur einmal'),
    ("        sws = d.get('stellwege') if isinstance(d, dict) and d.get('fassung') == PROBE_FASSUNG else None", "        sws = d.get('stellwege') if isinstance(d, dict) else None", 'V15: probe.json nur eigene Fassung'),
    # MOTOR_V16 (BAU2B_V1 par. 7: nur schreibende Stellen -- Overlay-Schreiben, scharf bei Ersetzen/Entfernen, Anmeldung, Test-Start) und die Gleich-Probe
    ("            if bef:\n                return 400, {'ok': False, 'befunde': bef[:20]", "            if False:\n                return 400, {'ok': False, 'befunde': bef[:20]", 'V16: neuer Befund -> nichts geschrieben'),
    ("        vorher = set(self._pruefe(basis))\n", "        vorher = set(self._pruefe(basis)) | set(self._pruefe(m_neu))\n", 'V16: Befund von pruefe() am Ergebnis zaehlt'),
    ("            vorher |= set(str(x) for x in b_alt) | set(self._pruefe(m_alt))", "            vorher |= set(str(x) for x in b_alt) | set(self._pruefe(m_alt)) | set(str(x) for x in A.merge_app(basis, neu)[1])", 'V16: Befund von merge_app zaehlt'),
    ("                stellt_ = (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True))", "                stellt_ = False", 'V16: Ersetzen/Entfernen nur nicht scharf'),
    ("                stellt_ = (gid in overlay_ids(neu) or hat_) and (sws is None or (isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True))", "                stellt_ = gid in overlay_ids(neu) and ((isinstance(sws.get(sw), dict) and sws[sw].get('scharf') is True))", 'V16: scharf-Datei unlesbar = scharf'),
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
    ("            if o2 != ov:\n                self._overlay_setzen(",
     "            if False:\n                self._overlay_setzen(", 'UMBENANNT_V1: das Overlay behaelt den alten Namen'),
    ("lambda m_: gut.get(m_.group(0), m_.group(0)), x_)",
     "lambda m_: m_.group(0), x_)", 'UMBENANNT_V1: ein alter Befund gilt als neu'),
    ("            if neu_:\n                return 400,",
     "            if False:\n                return 400,", 'UMBENANNT_V1: schreibt trotz Befund'),
    ("            return 409, {'ok': False, 'grund': 'der Standort geh\\u00f6rt dem Rechner (%s) -- dort \\u00e4ndern' % rechner}",
     "            pass", 'UMBENANNT_V1: zwei Schreiber'),
    ("            if aktion == 'geraet_uebernehmen' and ersetzt and ERSETZEN_TEST and not bleibt:", "            if False:", 'ZP M3: Ersetzen verwirft die Berichte des Tests'),
    ("PLAN_FELDER = ('name', 'rang', 'woraus', 'wasser')", "PLAN_FELDER = ('name', 'rang', 'woraus', 'wasser', 'schalten')", 'TEST_BLEIBT_V1: ein anderer Schalter braucht einen neuen Test'),
    ("                if stellt_ and not im_betrieb:", "                if stellt_:", 'WERTE_IM_BETRIEB_V1: nur ausgeschaltet'),
    ("and sws is not None and TEST_BLEIBT and aktion", "and TEST_BLEIBT and aktion", 'WERTE_IM_BETRIEB_V1: unlesbarer Schalt-Stand'),
    ("aktion == 'geraet_uebernehmen' and schalt_gleich(da_g, G)   # WERTE", "aktion == 'geraet_uebernehmen'   # WERTE", 'WERTE_IM_BETRIEB_V1: anderer Schalter im Betrieb'),
    ("g['ziel'].get('art') == 'ueberschuss' else {}))", "False else {}))", 'WERTE_IM_BETRIEB_V1: Raum oder nur draussen gilt als anderer Schalter'),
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
    ("            out['fest'] = True\n", "            pass\n", 'FEST_V1: GET standort sagt nicht, dass der Rechner den Standort hat'),
    (r"(hier liest der Rechner seine Zug\u00e4nge selbst)'}" "\n        g_r = self._rechner_da()\n", r"(hier liest der Rechner seine Zug\u00e4nge selbst)'}" "\n        g_r = None\n", 'V20: Zugaenge mit Rechner verweigert'),
    ("        g_r = self._rechner_da()\n        if g_r:\n            return 409, {'ok': False, 'grund': 'der Standort geh" r"\u00f6rt dem Rechner (%s) -- dort", "        g_r = None\n        if g_r:\n            return 409, {'ok': False, 'grund': 'der Standort geh" r"\u00f6rt dem Rechner (%s) -- dort", 'V20: Uebernehmen mit Rechner verweigert'),
    ("            if aktion != 'zeigen' and scharf_:", "            if False:", 'V20: nie bei scharfem Stellweg'),
    ("            if bef:\n                return 400, dict(aw, ok=False, befund=", "            if False:\n                return 400, dict(aw, ok=False, befund=", 'V20: Befund am Ergebnis -> nichts geschrieben'),
    ("            if aktion == 'zeigen':\n                return 200, dict(aw, ok=True, geschrieben=False, schalten=", "            if False:\n                return 200, dict(aw, ok=True, geschrieben=False, schalten=", 'V20: zeigen schreibt nie'),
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
    ("if v_ is not None and k_ not in uz_) if x_]", "if k_ not in uz_) if x_]", 'ZP M2: null geht immer'),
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
                shutil.copytree(os.path.join(wurzel, o_), os.path.join(td, o_), ignore=shutil.ignore_patterns('__pycache__', 'lauf', '*.json'))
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
    if einer((kopf[:200], kopf[:200], 'Kopie ohne Aenderung'))[0]:   # sonst ist jeder Mutant rot, nur weil der Kopie etwas fehlt
        print('FEHL Kopie ohne Aenderung nicht gruen')
        print('MUTANTEN %s: 0 rot / %d leben' % (VERSION, len(L)))
        return 1
    rot = 0
    with ThreadPoolExecutor(zugleich) as ex:
        for b, text in ex.map(einer, L):
            print('  ' + text, flush=True)
            rot += bool(b)
    print('MUTANTEN %s: %d rot / %d leben' % (VERSION, rot, len(L) - rot))
    return 0 if L and rot == len(L) else 1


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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in ../basis/pruef/motor_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selbsttest', 'CRONTAB_TEST', '_TreiberAttrappe', 'selbsttest_staende', 'selbsttest_gen24_felder'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'motor', name)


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
        return __getattr__('selbsttest')()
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
