# -*- coding: ascii -*-
"""start.py -- Startskript der App "DEWO Energiesteuerung" (APP_START_V79, 30.12.2026, App 0.69.0, Paket 70: Preisvorhersage gilt immer (NUR_AUSFALL_V1, PREIS_ART_V1), Warmwasser aus Strom in Kachel und Bild (WW_STROM_V1, NAME_GANZ_V1), ruhiger Wasserfuehler (FUEHLER_RUHIG_V1), Ladegrenze des Hausakkus (AKKU_LADEGRENZE_V1), haette gespart genauer und auf kleinen Rechnern fertig (FUEHLER_NULL_V1, MITGEHEN_V1, SPRUNG_V1, MITAPP_NACH_V1), schneller Start der Skripte (VORAB_V1), Selbsttests ausgelagert (PRUEFTEIL_V1); Plan V183, Anlage V56, Schwelle Integration 1.66.0. Davor APP_START_V78, 30.12.2026, App 0.68.1, Eiliger Fix: Diagramm ohne Schleier, Sicherheit als Streifen. Davor APP_START_V77, 30.12.2026, App 0.68.0, Paket 69: Autoladen ohne feste Aufschlaege (GA_OHNE_AUFSCHLAG_V1), Rueckblick zeigt den ganzen Tag (RUECKBLICK_GANZ_V1), Warmwasser und Elektroheizung als eigene Kategorie (STROM_WAERME_V1), Satz der Waermepumpe mit dem Ladeziel des Hauses (SATZ_ANGABE_V1); Plan V182, Anlage V56, Schwelle Integration 1.65.0. Davor APP_START_V76, 29.12.2026, App 0.67.0, Paket 68: Waermepumpe (GEMEINSAM_WAERME) und Elektroheizungen im gemeinsamen Plan (FAHRPLAN_V1, SPEICHER_VERLAUF_V1), Sicherheit des Plans (PLAN_SICHER_V1), Quelle beim Warmwasser (WW_QUELLE_V1), was dem Plan fehlt (WAS_FEHLT_V1), Kacheln am Handy (AUFRUECKEN_V1), Schalt-Test am Heizstab des Wechselrichters (FREIGABE_TEST_V1), Waermepumpe mit den Werten der App (WP_ANGABE_TREIBER_V1); Plan V181, Anlage V56, Schwelle Integration 1.64.0. Davor APP_START_V75, 29.12.2026, App 0.66.0, Paket 67: Warmwasser im gemeinsamen Plan (GEMEINSAM_WASSER), Heizstab freigeben und sperren (HEIZSTAB_FREIGABE_V1), Ladepunkte abwaehlen (LADEPUNKT_WAHL_V1), Nicht laden ueber evcc, schneller Rechenkern (KERN_SCHNELL_V1); Plan V180, Anlage V56, Schwelle Integration 1.63.0. Davor APP_START_V74, 28.12.2026, App 0.65.0, Paket 66: Das ist kein Auto (KEIN_AUTO_V1), Laden nach Fahrtagen (FAHRTAG_V1, FAHRPLAN_V1, ERWARTET_V1, LADE_KW_V1); Plan V179, Anlage V57, Schwelle Integration 1.62.0. Davor APP_START_V73, 28.12.2026, App 0.64.1, Eiliger Fix: SmartStart am Geschirrspueler startet wirklich. Davor APP_START_V72, 27.12.2026, App 0.64.0, Paket 65: Tageswerte und Verlauf je Kachel (HEUTE_V1, KURVE_LANG_V1, PLAN_KACHEL_V1), Autos laedt nur evcc (AUTO_EVCC_V1, AUTO_FUEHRT_EVCC_V1), Heizkessel meldet Heizen oder Warmwasser (LADEWEG_V2), Einrichtung klarer (HINWEIS_KLAR_V1, OFFEN_GENANNT_V1, GLEICHE_NAMEN_V1, FLAECHE_SUMME_V1, SMARTSTART_V1); Plan V178, Anlage V56, Schwelle Integration 1.61.0. Davor APP_START_V71, 27.12.2026, App 0.63.0, Paket 64: Geschirrspueler ueber SmartStart (SMART_PROGRAMM_V1), Kessel vollstaendig einrichtbar (KESSEL_V1), Zaehler der Heiz- und Warmwassergeraete (ABZUG_AB_V1), Verbrauch aus den letzten 21 Tagen (VORGESCHICHTE_V1), Startbefehl ohne Bestaetigung (START_OHNE_ANTWORT_V1), Messwerte je Flaeche fuer den Schnee (PV_WORT_V1), PV-Kachel mit den eingerichteten Flaechen (PV_FLAECHEN_ZEIGEN_V1), Seite kompakter (SEITE_KOMPAKT_V1, AUTOS_V1, WW_KACHEL_V1, LADEWEG_V1, SEITE_NEU_V1); Plan V177, Anlage V54, Schwelle Integration 1.60.0. Davor APP_START_V70, 27.12.2026, App 0.62.0, Paket 63: Einrichtung in Gruppen, Elektroheizung an jedem Haus (DRAUSSEN_V1), Hybrid-Wechselrichter (WR_AKKU), Neustart ohne Umstellen (NEUSTART_ABSICHT_V1), gespart mit Geraeten und Autos (GESTELLT); Plan V176, Anlage V54, Schwelle Integration 1.59.0. Davor APP_START_V69, 26.12.2026, App 0.61.0, Paket 62: Schnee und Messwert je Modulflaeche (PV_SCHNEE), Ersparnis der App (MITAPP), Miele SmartStart (SMARTSTART_V1), Einrichtung am Handy ohne Rand (RAND_V1); Plan V175, Anlage V53, Schwelle Integration 1.58.0. Davor APP_START_V68, 26.12.2026, App 0.60.0, Paket 61: jede PV-Flaeche mit ihrem Wechselrichter auf einer Seite (PV_JE_FLAECHE_V1), Prognose je Wechselrichter begrenzt (PV_WR_V1); Plan V174, Anlage V52, Schwelle Integration 1.57.0. Davor APP_START_V67, 26.12.2026, App 0.59.0, Paket 60: gewohnte Betriebsart 'off' an der Warmwasser-Waermepumpe erlaubt, faellt die App aus, stellt Home Assistant auf Laden (RUHE_AUSFALL_V1); Plan V173, Anlage V51, Schwelle Integration 1.56.0. Davor APP_START_V66, 26.12.2026, App 0.58.0, Paket 59: Zahnrad der Kachel fuehrt zu ihren Einstellungen (ZAHNRAD_ZIEL_V1), Himmelsrichtung fest (RICHTUNG_FEST_V1), Protokoll schneller (PROTOKOLL_FLINK_V1); Plan V173, Anlage V51, Schwelle Integration 1.55.0. Davor APP_START_V65, 26.12.2026, App 0.57.0, Paket 57 und 58: Hausakku im Sommer mittig statt voll (AKKU_MITTE_V1), die App ueberwacht Hausakku, Ladeziel, Zusatzakku, Notabschaltung und Speicherplatz selbst (ZEUGE_APP_V1), Warmwasser vorausplanen; Plan V173, Anlage V50, Schwelle Integration 1.54.0. Davor APP_START_V64, 25.12.2026, App 0.56.0, Paket 55: die Waermepumpe wartet auf die Sonne statt kurz davor aus dem Netz zu beginnen (LAUF_NIMMT_V1), Holz rechtzeitig vor zu kaltem Duschwasser (HOLZ_FRUEH_V1), Schatten je Stunde still gelernt (PV_SCHATTEN_V1), schneller auf kleinen Rechnern (RECHENKERN_SCHNELL_V1, PLAN_FRIST_V1); Einrichtung zuerst mit den Pflichtfeldern (PFLICHT_ZUERST_V1), Preiskurve (PREIS_BILD_V1), Warmwasser-Waermepumpe klar abgefragt und im Bild (BWWP_DA_V1), fehlende Angaben am Teil (ANGABE_FEHLT_V1), seltene Meldungen in Klartext, nach Absturzsperre nichts von selbst ein (SPERRE_WARTET_V1); Plan V172, Anlage V50, Schwelle Integration 1.53.0. Davor APP_START_V63, 25.12.2026, App 0.55.0, Paket 54: Einrichtung mit Startseite und Zustand je Teil (TEILE_V1), nach dem Uebernehmen startet die App selbst neu und schaltet wieder ein, was vorher lief (WIEDER_AN_V1), verstaendliche Meldungen (MELDUNG_KLAR_V1), Duschwasser vor der Sonne statt Holz im Juni (WW_FRUEH_V1), ruhiger Hausakku nach Lastspitzen (NACHLAUF_KURZ_V1); Plan V171, Anlage V50, Schwelle Integration 1.52.0. Davor APP_START_V62, 25.12.2026, App 0.54.0, Paket 53: Hausakku laedt gleichmaessig und spaet (LADEN_SPAET_V1), Zeitumstellung im Plan (ECHTE_ZEIT_V1), kurze Aussetzer von Home Assistant (AUSSETZER_V1), kuehlende Waermepumpe und Waermepumpe hinter eigenem Zaehler (WP_KUEHLT_V1, KASKADE_V1), Akkus von Sofar und Sungrow (DRUCK_LESEN_V1, GERAET_RUECKFALL_V1), Kosten eines Ladeziels (LADEZIEL_KOSTEN_V1), Umzug eines Hauses vom Rechner in die App (UMZUG_APP_V1, schlaeft ohne Ordner umzug); Plan V170, Anlage V49, Schwelle Integration 1.51.0. Davor APP_START_V61, 24.12.2026, App 0.53.0, Paket 52: der ganze Plan rechnet gemeinsam: Haushaltsgeraete (GEMEINSAM_GERAETE_V1) und Autos (GEMEINSAM_AUTO_V1) mit den Akkus, Preisgrenze fuer evcc (PREISGRENZE_V1), Grenze am Hausanschluss fuer alle (ANSCHLUSS_AKKU_V1), Urlaub mit Wunschtemperatur (URLAUB_WUNSCH_V1); Plan V169, Anlage V48, Schwelle Integration 1.50.0. Davor APP_START_V60, 24.12.2026, App 0.52.0, Paket 51: erster Plan gleich nach dem Uebernehmen (ERST_PLAN_V1), Verbindung zur Waermepumpe in Klartext (ISG_KLAR_V1), Protokoll-Export bleibt lesbar (JSON_LESBAR_V1), ein neuer Wert wird erst angesagt (WERT_ANGESAGT_V1), naechste Frist nach einem Ausfall (FRIST_LUECKE_V1), Hausakku ueber evcc ohne Wallbox (EVCC_AKKU_ALLEIN_V1); Plan V168, Anlage V48, Schwelle Integration 1.49.0. Davor APP_START_V59, 24.12.2026, App 0.51.0, Paket 50: Hausakku und Zusatzakku in einer Rechnung ueber sieben Tage (GEMEINSAM_V1), Platz im Akku vor wechselhaften Tagen (PV_STREUUNG_V1, ab Werk aus), je Akku ein Satz mit dem Grund (GEMEINSAM_TEXT_V1), Hinweis bei fehlendem Rechenpaket (RECHENPAKET_V1), starke Waermepumpe am kleinen Puffer faengt frueh genug an (LADEZIEL_LAUF_V1), Name DEWO Energiesteuerung mit Icons, Schalter der App erklaert und optional (OPTIONEN_LEISE_V1); Plan V168, Anlage V47, Schwelle Integration 1.48.0. Davor APP_START_V58, 24.12.2026, App 0.50.0, Paket 49: ein Schalter Nur zeigen fuer das ganze Haus (NUR_ZEIGEN_V1), Schalt-Test schaltet echt (ECHT_TEST_V1), Rueckstellen nach einem Absturz (RUECKSTELL_V1), Laufzeit je Programm gemessen (LAUF_DAUER_V1), beschaedigte Einrichtung heilt sich (ANLAGE_HEILT_V1, SCHLUESSEL_HEILT_V1), volle Speicherkarte (PLATZ_WARTET_V1), Aenderungen, die nicht gelten, werden gemeldet (EINRICHTUNG_GILT_V1), Hausregeln auf einer Seite: Wunschtemperatur, untere Grenze, Mindestlauf, Pause und Ruhezeiten der Waermepumpe (HAUS_WUNSCH_V1, HAUS_REGELN_V1, RUHE_V1), Neustart jederzeit, auch wenn ein Haushaltsgeraet wartet (GERAET_ZU_ENDE_V1, MOTOR_NEUSTART_V1), kein Netzstrom fuer die Waermepumpe (NETZ_NIE_V1), Grenze am Hausanschluss (ANSCHLUSS_LAST_V1); Plan V167, Anlage V47. Davor APP_START_V57, 24.12.2026, App 0.49.0, Paket 48: Boiler ohne Fuehler kuehlt im Plan ab (WW_OHNE_FUEHLER_V1), Warmwasser zur Ankunft nach dem Urlaub (URLAUB_PREIS_V1), Leistung der Waermepumpe gegen die Messung (WP_GEGENPROBE_V1), Kachel sagt Automatik aus (AUTOMATIK_AUS_V1), unerreichbare Frist nimmt die naechste (FRIST_WEITER_V1), neue Fristregeln gelten auch fuer ein wartendes Geraet (REGEL_NEU_V1), am Geraet ausgeschaltete Waermepumpe faellt aus dem Plan (WP_GERAET_AUS_V1), neuer Solarzaehler wartet auf die erste Sonne (PV_ERSTER_WERT_V1), alles Eingeplante im Zeitplan (GEPLANT_V1), Uebernahme gleich nach dem Tuerschliessen (GLEICH_V1), Ladeziel nach dem Vorlauf (LADEZIEL_VORLAUF_V1), Urlaub an jedem Haus (URLAUB_ALLE_V1), Geraete bei Ueberschuss laufen und teilen (UEBERSCHUSS_V1), Elektroheizungen schalten ab dem ersten Lauf (ERSTER_LAUF_V1), viele Geraete im Plan (ABSICHT_GROSS_V1), Pflichtlauf und Legionellen schalten (FRIST_AN_V1), Waermepumpe in evcc nach ihrem Namen (EVCC_WELCHER_V1); Plan V166, Anlage V46. Davor APP_START_V56, 24.12.2026, App 0.48.0, Paket 47: Puffer mit nur einem Fuehler oben (NUR_OBEN_V1), Boiler und Puffer an einer Waermepumpe (WW_SCHULD_V1), gemessene Ladeleistung (LADE_GEMESSEN_V1), Holz-Zeit ohne laues Wasser (SCHICHT_LAU_V1), Hausakku nach der Netzladung frei (HALTEN_NACH_LADEN_V1), Grenze fuer gelernte Geraeteprofile (GELERNT_GRENZE_V1), kurzes Aus des Verdichters (KURZ_AUS_V1), eigene Sperre wiedererkannt (EIGEN_KANAL_V1), Schalt-Test sagt, was er nicht prueft (WIRKUNG_OFFEN_V1), Start ueber evcc angesagt (START_ANGESAGT_V1), evcc folgt nicht (EVCC_KANAL_STOPP_V1), mehrere Wallboxen (WEITERE_LADEPUNKTE_V1); Plan V165, Anlage V45. Davor APP_START_V55, 24.12.2026, App 0.47.0, Paket 46: Hausakku kauft guenstig nach, wo Netzstrom erlaubt ist (NACHKAUF_V1), der gute Teil einer Netzladung bleibt (NETZLADEN_RUHE_V2), Waechter meldet zu lange Pausen der Waermepumpe (WAERME_FEHLT_V1), Stromkosten je Monat (KOSTEN_JAHR_V1), Nachtspeicher rechnet mit dem Bedarf der naechsten 24 h, Plan auch ohne MQTT-Broker (MELDEWEG_V1, PLAN_LAGE_V1) und ohne Ladestand des Hausakkus (AKKU_BLIND_V1), Hausakku laedt, sobald die Sonne reicht (LADEN_FREI_V1), Meldung Laden fehlt (LADEN_FEHLT_V1), Waermepumpe anhalten haelt sie an (WP_STEHT_V1), Protokoll ohne Namen (WEITERGABE_V1), angesagte Holz-Zeit bleibt ruhig (HOLZ_HALTEN_V1), Hausakku ueber evcc laden und halten (EVCC_NETZLADEN_V1), Waermepumpe ueber Relais oder evcc (SG_RELAIS_V1, WP_EVCC_V1); Plan V164; Motor V45, Anlage V45, Waechter V18, Schreibtor V14, Treiber V16, Tabelle V11. Davor APP_START_V54, 23.12.2026, App 0.46.0, Paket 45: Hausakku und Waermepumpe ueber Home Assistant fuer mehr Geraete, Waermepumpe mit einstellbarer Leistung (WP_LEISTUNG_V1), elektrische Heizungen im Plan (STROMHEIZUNG_V1), Ohmpilot direkt, Grenze am Hausanschluss, Preis nach Uhrzeit und Grenze der Einspeisung (PREIS_ZEITEN_V1), Tageskosten (KOSTEN_V1), Lernen anhalten, Haushaltsgeraete anderer Marken; Plan V163; Motor V44, Anlage V44, Katalog V59, TREIBER_GERAET_V15. Davor APP_START_V53, 23.12.2026, App 0.45.0, Paket 44: Fernstart durch die ganze App (FERNSTART_TOR_V1: ein Startknopf wird genau einmal gedrueckt; Journal nennt es 'gestartet'), Geschirrspueler wecken und mit dem gewaehlten Programm starten (START_AKTION_V1), Waechter fuer jedes Haus (WAECHTER_V16), Heizbedarf aus den eigenen Tagen (Heizlerner), Solar-Prognose mit letztem Stand (PV_LETZTE_V1), wer den Boiler heizt einzeln aenderbar (WAERME_WEG_V1), Plan V161; Motor V43, Anlage V43, Katalog V57, TREIBER_GERAET_V14. Davor APP_START_V52, 22.12.2026, App 0.44.0, Paket 43: Zeitstrahl klar lesbar (ZEITSTRAHL_V18), je Geraet zuletzt, jetzt und geplant (BAENDER_V1, STELLJOURNAL_V1), was die App gelernt hat samt Ausnehmen (LERNKARTE_V1), ein neues Haus lernt von selbst (LERNT_SELBST_V1), Preisvorhersage (PREIS_PROGNOSE_V1), PV-Faktor der App (PV_FAKTOR_APP_V1), Autos ohne steuerbare Wallbox und Holz-Zeitpunkt ohne Sprung (Verteiler V160), Heizstrom ohne Zaehler nicht doppelt (GRUNDLAST_V10), Verbrauch der Heizung aus der Rechnung (VERBRAUCH_FRAGE_V1), Stufen des Heizstabs nur der Reihe nach (STUFE_FOLGE_V1); Motor V42, Anlage V42, Katalog V57. Davor APP_START_V51, 22.12.2026, App 0.43.0, Paket 42: Fragen zum Haus und Bild des Hauses (HAUSBILD_V1), Geraet hinzufuegen in drei Seiten, Solar-Prognose nach Wahl (PV_WAHL_V1), Boersenpreis aus der App (BOERSE_APP_V1), Plan-Regeln fuer fremde Haeuser (Verteiler V157), Dashboard aus dem Energieschema (ANZEIGE_MODELL_V2), Neustart wartet laufende Stellweg-Tests ab (TEST_LAEUFT_V1); Motor V41, Anlage V41, Katalog V56; davor APP_START_V50, App 0.42.0, Paket 41: Plan ohne die Hilfswerte des Referenzstandorts (Verteiler V156), eigene PV-Prognose aus den Modulflaechen (PV_ERSATZ_V2), wer schaltet was (SCHALT_TEILE_V1), Richtung der Zaehler (RICHTUNG_V1), Stellweg-Tests der App zaehlen beim Bau des Standorts (TEST_APP_V1, TEST_SCHLECHT_V1); Motor V35, Anlage V38, Katalog V54; davor APP_START_V49, App 0.41.0, Paket 40: Heizstab mit Schalter oder stufenlos (HEIZSTAB_V1, LEISTUNG_V1), Einrichtung an fremden Haeusern (FEHLT_HIER_V1, FREMD_NAMEN_V1, NORM_UEBERNEHMEN_V1), Anzeige-Modell aus der App (ANZEIGE_MODELL_V1); Motor V34, Anlage V36, Katalog V51; davor APP_START_V48, App 0.40.0, Paket 39: Schalt-Test Schritt fuer Schritt sichtbar (SCHALT_TEST_V1, Motor V32); kurzer Neustart (WAECHTER_ANTRITT_V1); Kern steht nicht mehr, wenn der Motor nebenher schreibt (KERN_AUSSEN_V2); davor APP_START_V47, 21.12.2026, App 0.39.0, Paket 38: Alles aus der Ersteinrichtung auch unter Konfigurieren (KENNWERTE_APP_V1, Motor V31, Anlage V34, Einrichtung V25); davor APP_START_V46, 21.12.2026, App 0.38.3, Paket 37: Wartungsfassung: Standort neu (Holzkessel laedt Warmwasser vor dem Puffer), Integration 1.35.1 mit Rahmen-Test unter Geraete; davor APP_START_V45, 21.12.2026, App 0.38.2, Paket 36: Berichtsordner der App-eigenen Stellweg-Tests sperrt die Kette nicht mehr (TEST_EIGEN_HEIM_V1); davor APP_START_V44, 21.12.2026, App 0.38.1, Paket 35: evcc-Rahmen am Standort: Standort der App mit evcc_rahmen Steller eigen (RAHMEN_SCHARF_V1); davor APP_START_V43, 21.12.2026, App 0.38.0, Paket 34: Stellweg-Tests von d2, Hausakku und Ladeziel faehrt die App selbst und erneuert sie (TEST_EIGEN_V1); Haushalt-Popup (Verteiler V153) und Warmwasser wirkt (V154); davor APP_START_V42, 21.12.2026, App 0.37.0, Paket 32: Befunde der Generalprobe: Heizkurven-Frage (HK_FRAGE_V1), kuerzerer Abschluss (ABSCHLUSS_KURZ_V1); davor APP_START_V41, 21.12.2026, App 0.36.0, Paket 31: Korrekturen aus dem Echtlauf am zweiten Standort (NEUSTART_V1, PREIS_WAHL_V1, WAERME_ZUERST_V1); davor APP_START_V40, 21.12.2026, App 0.35.0, Paket 30: Einrichtung fragt Hausakku und Waermepumpe ueber die Hersteller-Integration (GRIFFE_EINRICHTUNG_V1); davor APP_START_V39, 20.12.2026, App 0.34.0, Paket 29: Hausakku ueber HA-Entities (AKKU_HA_V1), Waermepumpe ueber Hersteller-Integration (WP_HA_V1), Verteiler V152, Motor V29, Katalog V48; davor APP_START_V38, 20.12.2026, App 0.33.0, Paket 28: Einrichtung mit Pflichtfeldern und Pruefung, Normierung der Eingaenge, Preis und PV-Prognose aus jeder Quelle, Haushaltsgeraete starten (Verteiler V151, Motor V28, Katalog V47); davor APP_START_V37, 20.12.2026, App 0.32.0, Paket 27: Warmwasser Stufe 2 (Verteiler V150 WP_WW_V1, Weitblick, Zeitstrahl V15), Katalog V45; davor APP_START_V36, 20.12.2026, App 0.31.0, Paket 26: Warmwasser als eigener Speicher im Plan (Verteiler V149, Katalog V44); davor APP_START_V35, 20.12.2026, App 0.30.0, Paket 25: Rahmen fuer evcc im Lauf der App (EVCC_RAHMEN_APP_V1), Motor V26; davor APP_START_V34, 20.12.2026, App 0.29.0, Paket 24: Rahmen-Waechter fuer evcc, Motor V25; davor APP_START_V33, 20.12.2026, App 0.28.0, Paket 23: Geraete mit Betriebsarten, Akku-Vorzeichen aus dem Verlauf, Lerner-Quelle, Waechter fuer Waerme ueber evcc, Motor V24; davor APP_START_V32, 20.12.2026, App 0.27.0, Paket 22: EVCC_WAERME_APP_V1 -- Stellwege, die evcc allein stellt, laufen im Minutenlauf mit eigenem Treiber; Kette mit Verteiler V148 (Quelle) und Motor V23; davor APP_START_V31, 20.12.2026, App 0.26.0, Paket 21: Marke der neuen Kette -- Verteiler V147 mit Aufgabe mit Frist, lernen V8, treiber_evcc Waerme -- ohne Aenderung am Startskript; davor APP_START_V30, 19.12.2026, App 0.25.0, Paket 20c: WAECHTER_OHNE_TABELLE_V1 (Umgebung ES_RECHNER
fuer den Waechter V13) und Zugaenge ohne Datei (konfig_datei, ZUGANG_APP_V1); sonst Marke der Fassung. Vorher APP_START_V29, 19.12.2026, App 0.24.0, Paket 20b: Marke der Fassung -- Motor V21
ERNEUERN_APP_V1 und Werkzeug ERNEUERN_V1 erneuern den Schalt-Test eines eingeschalteten Geraets; start.py selbst unveraendert. Vorher APP_START_V28, 19.12.2026, App 0.23.0, Paket 20a P1; Schalter UEBERNAHME_APP unten,
Rueckweg sed auf False -- dann wie V27):
  UEBERNAHME_APP_V1  Uebernehmen ohne Rechner (Motor V20 POST /api/v1/uebernehmen schreibt die Basis und legt /data/anlage/uebernommen.json):
                     (a) standort(): liegt die Marke und kein KONFIG/anlage.json, ueberschreibt die Option pruefstandort die Basis nicht mehr --
                     ein uebernommener Standort hat Vorrang (Rueckweg an der Oberflaeche: "Uebernahme verwerfen"); (b) EIGEN_SCHLUESSEL_V1 auch
                     am Pruefstandort ohne Rechner: der Schluessel oeffnet dort nur das Uebernehmen (Motor V20: jeder andere POST 409), T4 laesst
                     ihn gelten; der Pruefstandort bleibt ganz nicht scharf (T4 unveraendert). Mit Rechner wie V27.
Vorher APP_START_V27 (19.12.2026, App 0.22.1, YAML-Abbau: nur die Marke der App -- Waechter V12,
basis.anlage V24, Geraete-Tabelle V4; sonst wie V26). Vorher APP_START_V26 (19.12.2026, App 0.22.0, Paket 19 P2; Schalter PROTOKOLL unten,
Rueckweg sed auf False -- dann wie V25):
  PROTOKOLL_V1       Das Protokoll der App (basis/protokoll.py Schreiber, Ordner /data/protokoll): jede Zeile mit Zeit, Quelle und Lauf-ID --
                     zentral hier, kein Skript wird umgebaut. log() schreibt zusaetzlich in die Quelle app (bzw. lesetor/schreibtor/motor);
                     skript() reicht die Ausgabe des Skripts ueber eine Pipe weiter (TEE_V1): das Log des Skripts bekommt dieselben Zeilen wie
                     vorher, das Protokoll jede Zeile mit Zeit, Quelle = Name des Skripts und Lauf-ID (<kette.JJJJMMTTTHHMM/>name.<Zeit>.<n>),
                     dazu je Lauf die Marken LAUF start / LAUF ende rc dauer; der Waechter-Lauf und die Ausgabe des Motors ebenso. Kuerzt ein
                     Log ueber LOG_MAX_B, steht oben eine Zeile GEKUERZT (vorher still) und eine Marke im Protokoll. Pflege alle 10 min:
                     Tage gz, 100 MB / 30 Tage, aelteste zuerst, jede Kuerzung eine Zeile. Marken START/STOPP der App. Faellt das Modul aus,
                     laeuft alles wie V25 (Protokoll aus, Grund im Log).
Vorher APP_START_V25, 18.12.2026, App 0.21.0, Paket 18 / Nacht 62): start.py selbst unveraendert, die
Fassung ist die Marke des Pakets -- neu ist der Code der Kette: Verteiler V143 (neun seit Oktober fest gebaute Schalter und ihre toten Zweige weg,
OPT_UNTER_V1 schnellere Suche; an 260 Eingaengen Byte fuer Byte wie V142), Waechter V11 (LADESCHALTER_KURZ_V1). Rueckweg: die App 0.20.0 (Repository auf
den vorigen Commit, neu einrichten) und ein --zurueck des Buendels.
Vorher APP_START_V24 (17.12.2026, App 0.20.0, Paket 17; Rueckweg: Schalter PLAN_GUT unten auf False --
dann wie V23):
  GUTER_PLAN_V1      Ein Auftrag des Motors (PLAN_NACH_GERAET_V1) gilt erst als erledigt, wenn ein Lauf des verteilers, der NACH dem Ablegen begann,
                     MELDETE und mit rc 0 endete (vt_gut: Beginn des letzten solchen Laufs) -- vorher erledigte ihn jeder Lauf, der begann (vt_start),
                     auch einer im Schatten, mit rc != 0 (Plan nicht OK, Absicht ohne Stellwege) oder einer, der vor dem Skript abbrach (Lesetor,
                     Abgleich); und ein Lauf aus dem Auftrag erledigte ihn schon vor seinem Ende. Befund 17.12. 13:04 (Durchlauf nach dem HA-Neustart
                     12:55, Einschalten um Minute 4/5): das Geraet stand erst nach 1034 s in der Absicht -- genau mit dem Plan 13:22; der Plan des
                     Viertels um 13:07 brachte es nicht in die Absicht und erledigte den Auftrag trotzdem (gemessen nur am Code; das Log der App liegt
                     nicht im Eingang). Jetzt: ein schlechter Lauf (auch der des Viertels) laesst den Auftrag liegen -- ausserhalb der Fenster 7..9 laeuft
                     die Kette dann noch einmal; hoechstens PLAN_GERAET_VERSUCHE Laeufe je Auftrag aus dem Auftrag selbst, danach gilt er als erledigt
                     (Auskunft melden.plan_nach_geraet.ohne_plan, Log 'PLAN NACH GERAET'), damit ein dauerhaft schlechter Plan nicht jede Minute rechnet.
                     Widerlegt, wenn das Log der App fuer 13:07 einen meldenden verteiler-Lauf mit rc 0 zeigt, dessen Absicht den Stellweg nennt -- dann
                     liegt der Verzug zwischen Absicht und HA (Lesen der Absicht im Durchlauf), nicht im Auftrag.
Vorher APP_START_V23, 17.12.2026, App 0.19.0, Bau 3 Nacht: start.py selbst unveraendert, die Fassung
ist die Marke des Pakets -- neu ist der Code der Kette: Treiber V6 (Selbsttest wartet die Mindestpause ab, Klartext je Phase, eine Puffer-Decke), Motor V18
(Plan nach Anmelden, Klartext der Probe), Verteiler V141 (Speicher-Schutz, Absicht der Geraete ueber zwei Viertel). Vorher APP_START_V22, 16.12.2026, App 0.18.2, Bau 3; Entscheidung des Betreibers 16.12.: ein neues Geraet
soll sofort wirken; Rueckweg: Schalter PLAN_NACH_GERAET unten auf False -- dann wie V21):
  PLAN_NACH_GERAET_V1  Liegt im Ordner des Motors der App (/data/motor) ein Auftrag plan_auftrag.json (PLAN_AUFTRAG_V1; schreibt motor.py MOTOR_V17
                     PLAN_ANSTOSS_V1 nach Uebernehmen, Entfernen, Zielen, Einstellungen und nach Ein-/Ausschalten eines Geraets), rechnet die App die
                     ganze Kette sofort (kette_ganz: zeitreihe, waermefelder, verteiler, zeitstrahl), damit der Plan das Geraet kennt -- vorher fehlte
                     sein Stellweg bis zu 15 min in der Absicht, der Treiber stellte es nicht und der Selbsttest wurde abgelehnt (Durchlauf 16.12.
                     11:23). Im Faden der Kette wie ABWEICHUNG_APP_V1: nur wenn der verteiler meldet, nie in den Fenstern 7..9 des Viertels (dort
                     laeuft die Kette ohnehin; ein Lauf beginnt nur, wenn bis Minute 7 noch PLAN_GERAET_VORLAUF_S bleiben), nie wartend auf die
                     Sperre, die Lage des verteilers (melde_frei) nur unter der Sperre, hoechstens ein Versuch je PLAN_GERAET_ABSTAND_S. Erledigt ist ein Auftrag,
                     sobald ein Lauf des verteilers NACH dem Ablegen begann (Zeit der Datei) -- auch der des Viertels; ein Auftrag aelter als
                     PLAN_AUFTRAG_ALTER_S gilt nicht mehr. Die Datei bleibt liegen (Eigentuemer der Motor). Auskunft schreiber: melden.plan_nach_geraet.
Vorher APP_START_V20 (15.12.2026, App 0.18.0, Paket 13 / Bau 2b Strang B, Vertrag
ein/claude/BAU2B_V1.md par. 0 E1, par. 1, par. 3; Rueckweg: Schalter MERGE_APP unten auf False -- dann wie V19: anlage.json = Kopie der Quelle):
  MERGE_APP_V1       Standort-Aenderungen der Oberflaeche sind ein Overlay in der App: ANLAGE_DIR/anlage_app.json (ANLAGE_APP_V1, Eigentuemer der
                     Motor der App, POST /api/v1/standort). Die Quelle (Option pruefstandort: die Attrappe; sonst KONFIG/anlage.json; sonst die in
                     /data) wird nach ANLAGE_DIR/anlage_basis.json kopiert (die Basis), anlage.json = merge_app(Basis, Overlay) aus basis/anlage.py
                     (eigene Instanz, ordner() auf einen Wegwerf-Ordner). Ohne Overlay ist anlage.json Byte fuer Byte die Basis (wie heute); mit
                     Overlay schreibt start.py denselben Text wie der Motor (json ascii, indent 1, sortiert, Zeilenende). Fail-safe: Overlay
                     unlesbar, merge_app fehlt oder wirft, pruefe() am Ergebnis hat einen Befund, den die Basis allein nicht hat -> anlage.json = Basis,
                     das Overlay bleibt liegen, Grund im Log. Verweigert T4 den Start mit Overlay, prueft start.py noch einmal ohne es (das Overlay
                     kostet den Start nie). Kein Leser haelt den Standort ueber einen Lauf hinaus: Motor (mtime), Schreibtor (stat), Treiber, Kette,
                     Kern und Waechter (je Lauf ein Prozess), geraete_lage (je Lauf); die zwei Caches der Rollen-eids (rollen_eids, leser_ziel_eids)
                     gelten ab V20 je Stand von anlage.json (md5) -- ein App-Neustart ist nach einer Aenderung nie noetig. Widerlegt: ein Leser
                     haelt den Standort doch (dann meldet die Integration "App neu starten" und dieser Kopf nennt ihn).
  STANDORT_LAGE_V1   (Nachbesserung nach der Zweitpruefung Paket 13, S3): das Ergebnis jedes Mischens steht -- nur mit Overlay -- in
                     ANLAGE_DIR/standort_lage.json {fassung STANDORT_LAGE_V1, overlay, angewandt, grund, md5 (md5-8 des Overlays, null unlesbar),
                     stand}; ohne Overlay ist die Datei weg. Der Motor (MOTOR_V16 STANDORT_LAGE_ZUSTAND_V1) zeigt daraus GET /api/v1/zustand
                     standort_lage (Fehlerkanal statt nur Log: Overlay unlesbar, neuer Befund, merge wirft, T4-Grund). Schalter STANDORT_LAGE_DATEI
                     (False: keine Datei, wie V20 -- der Motor nennt dann nur "Grund unbekannt").
  TESTS_VERWORFEN_V1 (Nachbesserung Paket 13, zu M3): einen Bericht aus dem Konfigurationsordner uebernimmt die App nicht, wenn eine Datei
                     desselben Namens unter ANLAGE_DIR/sicherung_app/tests liegt -- dorthin schiebt der Motor die Berichte eines ersetzten oder
                     entfernten Geraets (sonst kaeme der alte Test mit dem naechsten Lauf zurueck und galte fuer die neue Entity). Schalter
                     TESTS_VERWORFEN (False: wie V20).
  ANMELDUNG_KETTE_V1  der Schritt verteiler der Kette bekommt TREIBER_MOTOR_ORDNER=/data/motor (vt_09 liest dort anmeldung.json wie der Treiber;
                     nur dieser Schritt -- die Manager lesen not_aus/scharf weiter wie bisher). Der Verteiler bis V139 liest den Ordner nicht (wp_anhalten mit HOME).
Vorher APP_START_V16 (12./13.12.2026, App 0.15.0, Bau 1 Geraetekern Strang D1, Vertrag
ein/claude/GERAET_V1.md par. 0, 4-6; Rueckweg: Schalter GERAETE_TREIBER unten auf False -- dann wie V15):
  GERAETE_TREIBER_V1 Die App fuehrt den Geraete-Treiber: ein Lauf 'geraete' = basis/treiber_geraet.py --alle --scharf --einmal (Code des Pakets
                     bzw. der Stuetze im Kettenheim, Nutzer kette) je Minute im Faden des Stellers direkt nach d2 (vor Gruppe, Leser, Kern), eigener
                     Prozess mit Zeitlimit GERAETE_ZEIT_S, wartet hoechstens GERAETE_WARTE_S auf die eine Sperre (sonst faellt die Minute aus, gezaehlt)
                     -- der Steller-Faden haengt nie an ihm. --einmal: ein Durchgang je Prozess wie d2 --live (ein Dauerprozess des Nutzers widerspricht
                     NUTZER_RESTE_V1: nach jedem Schritt endet jeder Prozess des Nutzers). Scharf (--scharf) nur, wenn der Treiber die Marke
                     EINMAL_OHNE_BEENDEN_V1 traegt (mit --einmal kein geordnetes Beenden am normalen Ende -- sonst stellte er jede Minute den
                     Normalzustand); ohne die Marke laeuft er ohne --scharf (Schatten, Kanal), Grund in der Auskunft. Frisch vor JEDEM Lauf, sonst kein Lauf und alle Geraete-Marker weg: (a) eigener Standort
                     (nie am Pruefstandort), (b) Schreiber 'geraete' in schreiber.json an, (c) kein Rechner (weder Option stuetze_von noch
                     rechner.json -- Geraete stellt die App erst nach U5), (d) Stuetze/Paket ohne Fehler und basis/treiber_geraet.py als
                     einfache Datei im Kettenheim, (e) Lesetor lebt, Schreibtor ab V5 (GERAETE_GLIEDER_V1) lebt, Schluessel des Motors liegt,
                     (f) der Standort hat mindestens ein Geraet mit Steller ha_profil (basis/geraete_tabelle.py mit basis.anlage). Je Geraet mit
                     Steller ha_profil, ohne nicht_scharf und mit bestandenem Stellweg-Test (/data/einrichtung/stellweg_test/*_<stellweg>_
                     bericht.json, Fassung STELLWEG_TEST_V1, steller ha_profil, ergebnis bestanden, hoechstens 30 Tage -- wie motor.py
                     test_bestanden; GERAETE_TEST_KONFIG_V1: dorthin uebernimmt die App jeden Lauf die Berichte, die der Betreiber in
                     <Konfigurationsordner>/stellweg_test/ legt -- nur solche Dateien, gepruefte Form, mtime der Quelle) legt die App den Treiber-Marker treiber/<stellweg>/SCHARF_OK im Kettenheim an (abgeleitet wie die Freigaben
                     von d2: weg, sobald eine Bedingung fehlt, beim Start vor T4, am Faden- und App-Ende); die anderen laufen im Schatten
                     (der Treiber schreibt seinen Kanal immer -- der Fehlerkanal, den Motor und Waechter lesen). TREIBER_MOTOR_ORDNER=/data/motor:
                     der Treiber liest Zustand, Not-Aus und scharf.json des Motors der App selbst (Rahmen SPERRE_V1, MOTOR_STOPP_V1, GERAETE_SCHARF_V1
                     -- ein Geraet ist nur mit "scharf true" des Betreibers nach Plan, sonst stellt er nur seine eigenen Werte zurueck); keine Kopie. Die
                     scharf-Datei des Schreibtors nennt genau die Stellwege mit Marker (bis = Zeitlimit + 30 s), nur solange der Lauf laeuft.
                     Umgebung wie die Manager: HASS_URL = Lesetor (liest Fuehler und automation.* der ha_regel), SCHREIB_URL = Schreibtor (nur
                     die Glieder der Geraete), ES_IN_APP=1, kein MQTT, kein ES_SCHATTEN. Auskunft stellwege.geraete (nur mit Geraeten oder
                     Schalter an). T4 (GERAETE_T4_V1): am eigenen Standort darf ein Geraete-Stellweg mit Steller ha_profil in nicht_scharf
                     fehlen, dann ist auch der Schluessel des Motors erlaubt, und Berichte von Stellweg-Tests dieser Stellwege (nur die Dateien
                     *_<stellweg>_bericht.json|bericht.txt|sicherung.json in /data/einrichtung/stellweg_test) zaehlen nicht als Hindernis.
                     Ohne Geraete am Standort und ohne Schalter: alles wie V15 (kein Lauf, keine Anfrage, keine neue Auskunft).
  RUECKZUG_V1 (Zweitpruefung M1, Entscheidung der Hauptsitzung): faellt der Marker weg (Test aelter als 30 Tage, Schalter aus, nicht_scharf,
                     Schluessel, Code ...), blieben eigene An-Werte stehen. Darum ruft die App den Treiber JEDE Minute mit --alle --einmal --rueckzug
                     (eigene Nicht-Normal-Werte einmal zurueck auf normal, auch ohne --scharf), sobald der Lauf technisch moeglich ist: eigener
                     Standort mit einem Geraet mit Steller ha_profil, kein Rechner, die App stoppt nicht, Treiber im Kettenheim, Lesetor und Schreibtor
                     ab V5 leben -- auch mit Schalter aus (das Schreibtor bleibt dafuer an: leser_braucht_tor). --scharf und Marker nur, wenn (a)-(f)
                     erfuellt sind UND der Treiber die Marken EINMAL_OHNE_BEENDEN_V1 und RUECKZUG_V1 traegt; ohne RUECKZUG_V1 im Treiber wie vorher
                     (Schalter an: Schatten ohne --rueckzug, sonst kein Lauf). Das Schreibtor bekommt --geraete-heim (Kettenheim: Basis des Treibers
                     fuer den Rueckzug einer Zahl) und laesst ohne scharf nur den Rueckzug auf den Normalwert durch (schreibtor.py RUECKZUG_V1).
vorher APP_START_V15 (11.12.2026, App 0.14.0, Paket 5 Q2, EVCC_MOTOR_V1: die evcc-Adresse aus
evcc.json -- dieselbe Quelle und Pruefung wie das Lesetor (evcc_lage) -- geht als EVCC_URL an den Motor der App (motor/motor.py MOTOR_V12 EVCC_STAND_V1
liest sie fuer den Selbsttest der Geraete, Steller evcc); ohne gueltige evcc.json kein EVCC_URL, und eines aus der Umgebung der App faellt immer weg
(keine zweite Quelle); der Waechter bekommt es nie. Schalter EVCC_MOTOR. Dazu GERAETE_APP_V1 (Schalter GERAETE_APP): liegt im Konfigurationsordner
eine staende.json (Fassung STAENDE_V1, gelernte Staende), faehrt der Motor der App am EIGENEN Standort den Geraete-Selbsttest (motor.json
selbsttest_geraete und selbsttest_nur_gelernte true, gesetzt vor T4; die Datei geht EINMAL nach /data/motor/staende.json, eine dort liegende -- auch
eine vom Motor nach einem bestandenen Stellweg-Test gelernte -- wird nie ueberschrieben); ohne Datei, am Pruefstandort oder mit Schalter aus: beide
false wie V14 (T4 verlangt das dann wie bisher). Nach jedem Lauf gen24_config_poll der Gruppe legt die App ~/motor/lauf/gen24_felder.json des
Kettenheims (HEIM_FD_V1, nie einem Verweis folgend) nach /data/motor/lauf/, wo der Motor liest; laeuft der Poll nicht (Gruppe nicht scharf), nimmt
sie die Kopie weg (der Motor schweigt dann: nur gelernte, an diesem Standort gelesene Teile). Auskunft kette_status.geraete {an, grund, selbsttest}.
GERAETE_AUS_V1 (Zweitpruefung 2, Entscheidung der Hauptsitzung): in 0.14.0 steht der Schalter GERAETE_APP auf False -- eine Schutzfunktion, die
Stellwege abschalten kann, wird erst scharf, wenn es einen gebauten Weg zurueck gibt (Stellweg-Test in der App, der lernt). Mit False ruft die App
geraete_app() und felder_ablegen() nie, schreibt nichts Neues nach /data/motor (motor.json nur wie V14 aus der Vorgabe), und T4 verlangt
selbsttest_geraete false wie V14 -- 0.13.0 startet danach am selben /data;
vorher APP_START_V14, 10.12.2026, App 0.13.0, Auftrag A7/U4; vorher APP_START_V13, 10.12.2026, App 0.12.0, Vertrag SCHNITT_49 Abschnitt 1; vorher APP_START_V12, 10.12.2026, App 0.11.0, Vertrag SCHNITT_48; vorher APP_START_V11, 09.12.2026, Buendel e5412c, Vertrag SCHNITT_47; vorher APP_START_V10, 08.12.2026 Nacht, RESTPLAN P5 N3/N5, Buendel e5312b; vorher APP_START_V9 07.12.2026 Nacht, RESTPLAN P4-A2, Buendel e4812d,
APP_START_V8
e4512a, APP_START_V7, 07.12.2026, RESTPLAN P3 A3, Buendel e4412d; vorher APP_START_V6
04.12.2026, S9-Rest, Buendel e3712d; vorher APP_START_V5 e3612c,
APP_START_V4 e3512f, APP_START_V3 e3412d, APP_START_V2 DEWO_V1 01.12.2026, APP_START_V1 Stufe 1). Rueckweg: ein --zurueck e3712d (Vorlage),
je Teil ein Schalter unten (KETTE_NUTZER, ZUGANG_FD, EVCC_APP), Schatten aus: ab V14 heisst eine leere Option stuetze_von 'eigener Code' (KETTE_EIGEN_CODE_V1)
-- ganz aus nur mit dem Schalter KETTE_EIGEN_CODE = False (dann leere Option = kein Schatten wie bis V13) oder am Pruefstandort; App 0.5.0 aus dem Teil-Backup.
Neu in V14 (10.12.2026, App 0.13.0, Auftrag A7/U4, Entscheidung des Betreibers 10.12.: Weg C -- der Code der Kette ist Teil des oeffentlichen Pakets;
Rueckweg: ein --zurueck e5812b, oder Schalter KETTE_EIGEN_CODE unten auf False -- dann ohne stuetze_von kein Schatten, wie V13):
  KETTE_EIGEN_CODE_V1 Ohne Option stuetze_von rechnet der Planer am eigenen Standort (nie am Pruefstandort) mit dem Code der Kette aus dem eigenen
                     Paket (/app/kette, die code-Eintraege der Stuetze, dewo_baum V4) statt "ohne Schatten": eigen_abgleichen() legt ihn ins
                     Kettenheim wie der Abgleich der Stuetze (dieselben Pfad-Regeln, BUCHFUEHRUNG_V1, atomar je Datei). Lesetor, Kette, Kern,
                     Leser, Waechter und Steller laufen damit. Mit stuetze_von wie V13 (der Code kommt vom Rechner). Ohne kette/ im Paket: aus.
  EIGEN_QUELLE_V1    Was ohne Stuetze nicht mehr vom Rechner kommt: verbraucher_profile.json aus dem Konfigurationsordner (gemessene Datei des
                     Standorts; fehlt sie dort, bleibt der Stand im Kettenheim), die Marke ecoflow_ost_manager/LEISTUNG_OK nur, wenn
                     <Konfigurationsordner>/marken.json {"fassung": "MARKEN_V1", "an": [...]} sie nennt (sonst weg -- des Betreibers Akt),
                     motor/wp_anhalten.json nur noch ueber die Bruecke vom Motor der App (WP_BRUECKE_V1; die Kopie des Rechners geht weg).
                     Jeder andere Wert der Stuetze bleibt als eigener Stand der App liegen (die eigenen Schreiber fuehren ihn fort, EIGEN_V1).
  ETA_KONFIG_V1      <Konfigurationsordner>/eta.json {"url": "http://host[:port]"} -> ETA_URL nur in der Umgebung von waermefelder (mit und
                     ohne stuetze_von; ab A7 steht die Adresse des Kessels nicht mehr im Code). Fehlt sie: der Kessel ist nicht lesbar (Weg wie
                     'Geraet nicht erreichbar'). Nie ausgegeben; der Status traegt nur an/Grund.
  OHNE_RECHNER_V1    Ohne stuetze_von gibt es keinen Rechner: die Pruefung (d) "der Rechner stellt nicht" der Steller (d2, Gruppe) gilt als
                     erfuellt (wie schon bei Lesern, Kette, Kern und Waechter); eine erste Uebernahme der Gruppen-Zustaende vom Rechner gibt es
                     dann nicht (verweigert mit Grund), eine schon erledigte gilt weiter. Dass der Rechner nichts mehr stellt, sichert die
                     Vorbedingung der Uebergabe U4 und danach U5 (Takte des Rechners aus).
  OHNE_RECHNER_V3    (Zweitpruefer) Die Laufzeitsperre bleibt bis U5: ohne stuetze_von fragt die App den Rechner aus rechner.json im
                     Konfigurationsordner (C2 ohne-stuetze legt sie ab) weiter wie V13 nach Marker und Takten; Ablehnung, Timeout, gemischte
                     Antworten und eine kaputte rechner.json zaehlen wie ein Marker. Frei ohne Rechner nur ohne rechner.json -- die entfernt
                     erst U5 (e5812d) nach dem Stopp seines Motors; der Rueckweg von U5 legt sie zuerst zurueck. Grund in der Auskunft.
Neu in V13 (10.12.2026, App 0.12.0, Paket 3 Teil 3a, Vertrag SCHNITT_49 Abschnitt 1, Uebergabe U-W; Rueckweg: ein --zurueck e5612a, oder Schalter
WAECHTER_MELDET unten auf False -- dann wie V12, der Waechter rechnet nur):
  WAECHTER_MELDET_APP_V1  Schreiber 'waechter' (neunter Name in schreiber.json): der Waechter des Motors (motor/waechter.py V4, Takt wie V3 zu den
                     Minuten 1-59/5, Zeitgrenze 240 s, eigener Faden) schreibt den Systemcheck-Sensor aus der App, sobald er frei ist -- dieselbe
                     Antritts-Regel wie die Leser, frisch vor JEDEM Lauf: Schalter an, Pruefstandort nie, motor/waechter.py der App kennt den
                     Marker (WAECHTER_V4), Ziel namen.systemcheck in /data/motor/waechter_namen.json (Fassung WAECHTER_NAMEN_V1; sonst Hindernis
                     gesperrt), das Schreibtor (ab V4, --waechter-namen) lebt und kennt genau dieses Ziel, nur mit stuetze_von: der Motor des Rechners
                     fuehrt keinen Takt, der waechter.py startet (WAECHTER_TAKT_RE; waechter_tag.py zaehlt nicht; unbekannt zaehlt wie ein Takt).
                     Weder Stuetze noch Kettenheim noch Lesetor: der Waechter laeuft mit dem Code der App und liest HA selbst. Frei -> vor dem Lauf
                     der Eintrag 'waechter' in der Schreiber-Datei des Schreibtors (bis = jetzt + 240 + 30 s), dann der Marker
                     /data/motor/waechter_meldet.json (atomar, WAECHTER_MELDET_V2, meldet true) und ZUSTAND_URL = Schreibtor NUR in der Umgebung dieses
                     Laufs; nach dem Lauf beide weg. Nicht frei -> Marker weg (auch ein Verweis; ein Ordner gilt nie als Marker), keine ZUSTAND_URL;
                     laesst sich ein gueltiger Marker nicht entfernen, faellt der Lauf aus (nie zwei Schreiber). Beim Start des Fadens ist der
                     Marker weg. Die Schreiber-Datei kennt dafuer zwei Teile: den Lauf unter der einen Sperre (wie V11, hoechstens einer) und den
                     Waechter (eigener Faden) -- jeder Teil traegt und entfernt nur seinen Eintrag. Auskunft schreiber: waechter wie jeder Schreiber,
                     lauf {letzt, warum, rc, dauer_s, fehler, meldet, gesendet (aus /data/motor/lauf/waechter.json)} nach JEDEM Lauf, auch lesend.
                     Fehler werfen nie aus dem Faden des Waechters.
  MARKER_APP_V2      (Zweitpruefer 3a SOLL 1) der Marker der App hat die Fassung WAECHTER_MELDET_V2, und jeder Lauf des Waechters der App hat
                     ES_IN_APP=1 in der Umgebung: motor/waechter.py ab V5 (MELDE_MARKER_V2, im selben Paket) schreibt in der App nur mit Marker
                     V2 UND ZUSTAND_URL -- ein aelterer Waechter (V4, App 0.11.0 nach einem Rueckweg) ehrt einen liegengebliebenen Marker der App
                     nie, und der der App schreibt nie am Schreibtor vorbei. Als gueltig (zu entfernen) zaehlt jeder Marker V1 oder V2. Bei
                     SIGTERM/SIGINT/SIGHUP ist der Marker ZUERST weg (weiter(), vor dem Warten auf den Motor), am Ende von dienst() noch einmal.
Neu in V12 (10.12.2026, App 0.11.0, Auftrag BAU_2026-12-48 P2-1/P2-2, Vertrag SCHNITT_48; Rueckweg: Schalter MELDEN unten auf False -- dann wie V11):
  KETTE_MELDET_V1    Schreiber 'verteiler' (die Kette: zeitreihe, waermefelder, verteiler) und 'modell' (der Kern: modell, lernen, grundlast) in
                     schreiber.json. Frei (frisch vor jedem Lauf, wie LESER_V1; Regel d: kein Takt des Rechners startet takt.py, zeitreihe.py,
                     waermefelder.py, verteiler.py bzw. modell.py, lernen.py, grundlast.py; dazu Hindernis zugang ohne Broker) -> der Schritt
                     meldet: Umgebung der Kette (ES_SCHATTEN=1 bleibt) + ES_MELDET=1, ES_IN_APP=1, ZUSTAND_URL/SCHREIB_URL = Schreibtor; die
                     Zulieferer dazu MQTT_* vom Supervisor; der verteiler mit der Schreiber-Datei 'verteiler' fuer die Dauer des Schritts.
  GRUNDLAST_ZUERST_V1  vor der ersten Zeitreihe nach einem Start der App rechnet und meldet die Grundlast einmal (grundlast_vorab), sonst
                     faellt der erste Planlauf aus, wenn die App in Minute 5 bis 14 eines Viertels startet.
  KERN_MELDET_V1     Ist 'modell' frei: modell meldet ueber das Schreibtor (Schreiber-Datei 'modell'), grundlast ueber MQTT (Lage der Minute),
                     lernen rechnet wie im Schatten; nach modell und lernen mit rc 0 gehen ihre Dateien aus dem Kernheim ins Kettenheim.
  EIGEN_V1           /data/kette_eigen.json: Dateien, die die App selbst fortschreibt (EIGEN_DATEIEN) -- die Stuetze holt sie nie und loescht sie
                     nie. Eingetragen beim Freiwerden des Schreibers, ausgetragen, wenn der Rechner den Takt wieder fuehrt.
  ABWEICHUNG_APP_V1  Minute % 15 in 10..13 ab Sekunde 50: takt.py --abweichung (8 s, liest nur) entscheidet wie auf dem Rechner und legt einen
                     Auftrag ab; die App faehrt dann die ganze Kette. ~/takt/kette_status.txt im Format von takt.py nach jeder Kette (Nachholen).
                     NACHHOLEN_V1 auch fuer verteiler, zeitstrahl (ganze Kette) und modell (naechster Kern-Slot).
  WP_BRUECKE_V1      'WP anhalten' des Motors der App (/data/motor/wp_anhalten.json) gilt fuer den Planer der App: vor jedem Abgleich ins Kettenheim
                     (eigen, die Stuetze ueberschreibt sie nicht); ohne sie verwaltet die Stuetze die Datei wie bisher (Regel ODER).
  RAND_KERN_V1       SOLL Nachpruefer e5412c: in der Kern-Minute endet ein Leser 2 s vor dem spaetesten Kern-Start; die Meldung nennt diese Sekunde.
Neu in V11 (09.12.2026, Buendel e5412c, Auftrag BAU_2026-12-47 A2, Vertrag SCHNITT_47 Abschnitte 1, 3, 3a-3c; Rueckweg: ein --zurueck e5412c,
oder Schalter LESER unten auf False -- dann wie V10):
  LESER_V1           Die App faehrt die Laeufe der Leser (LESER_JOBS, Faden des Stellers nach d2, Gruppe und Anmeldeprobe, VOR dem Kern, unter der
                     einen Sperre): kaelte_voraus.py --apply (Minute 27 und 47, 40 s), tibber_peak_poll.py --apply (Minute 4, 40 s), poll_guard.py
                     (Minute % 5 == 1, 30 s), deckel_zeuge.py --apply (Minute % 15 == 12, 20 s), wp_laeufe.py --apply --cron (Minute % 15 == 13,
                     40 s); zeitstrahl bleibt Schritt der Kette. Schalter: <Konfigurationsordner>/schreiber.json {"fassung": "SCHREIBER_V1", "an":
                     [...]} (fehlt oder falsche Form: nichts an). Ein Lauf startet nur, wenn frisch alle gelten: (a) Schalter an, (b) Lesetor und
                     Schreibtor leben, (c) das Skript liegt im Kettenheim, (d) nur mit stuetze_von: der Motor des Rechners fuehrt keinen Takt fuer
                     das Skript (GET /api/v1/takte und /api/v1/zustand wie lage_rechner_gruppe; unbekannt zaehlt wie ein Takt; eine Abfrage je
                     Minute fuer alle). Sonst laeuft der Job nicht (kein Schatten). Vor dem Lauf schreibt die App die Schreiber-Datei des Schreibtors
                     (/data/schreibtor/schreiber.json, --schreiber-datei) NUR fuer diesen Schreiber (bis = jetzt + Zeitlimit + 30 s); nach dem Lauf,
                     beim Start, bei Stopp und bei jedem Abbruch ist sie weg. Umgebung: wie die Kette ohne ES_SCHATTEN, dazu ZUSTAND_URL und
                     SCHREIB_URL = Schreibtor, ES_IN_APP=1; nur tibber TIBBER_TOKEN aus <Konfigurationsordner>/tibber.json ({"token"}, 0600, fuer den
                     Nutzer verschlossen; nie auf die Platte, in ein Log oder eine Auskunft); kein MQTT_*. deckel_zeuge schreibt an Stellglieder
                     des Stellwegs ladeziel: nur, wenn das Ladeziel in der App scharf ist, mit dessen scharf-Datei (wie gruppe_lauf). Ist zeitstrahl
                     frei, laeuft NUR dieser Schritt der Kette schreibend (sonst im Schatten). Zeitbudget wie der Kern: ein Lauf endet vor Sekunde 50
                     seiner Minute (Zeitlimit = min(Limit, Rest), unter 10 s Rest faellt er aus, gezaehlt) und wird binnen 3 Minuten nachgeholt
                     (ausser poll_guard). Vor dem ersten Lauf eines frei gewordenen Schreibers werden Ablagen des Lesetors fuer seine eids entfernt
                     (Lesetor neu). Das Schreibtor laeuft auch ohne eingerichteten Stellweg, solange ein Schreiber an ist. Auskunft /data/schreiber.json
                     (APP_SCHREIBER_V1, Lesetor-Datei schreiber): je Schreiber an, schreibt, hindernisse (schalter, lesetor, schreibtor, code, zugang,
                     rechner_takt, rechner_unbekannt, stuetze, gesperrt), grund, seit, rechner, lauf, ausgelassen, ziele, tor; dazu rollen (app,
                     rechner, niemand); beim Start, nach jedem Lauf, bei jeder Aenderung und mindestens alle 5 Minuten.
  ANTRITT_V1         Wird ein Schreiber frei, laeuft er in der naechsten Minute mit Budget sofort (warum 'Antritt'); ohne rc 0 wird der Antritt
                     wiederholt (warum 'Antritt 2' ... 'Antritt 6'), fruehestens 2 Minuten nach dem letzten Versuch, hoechstens 6 Versuche je
                     Freiwerden, nie in den Minuten der Kette; ein Lauf mit rc 0 (auch im Takt) beendet ihn. Auskunft je Schreiber
                     antritt {versuche, fertig}.
  Nacharbeit Zweitpruefer e5412c (SOLL 1-6):
  FRISCH_VOR_START_V1  unmittelbar vor jedem Leser-Lauf und vor dem schreibenden Schritt zeitstrahl die Takte des Rechners frisch (der Merkwert
                     von 60 s gilt nur fuer Auskunft und Antritt-Erkennung).
  BUDGET_VOR_START_V1  das Budget wird nach der Vorbereitung mit frischer Uhr neu gerechnet, abzueglich 5 s Gnade (LESER_GNADE_S); vor JEDEM Job
                     der Minute wird geprueft, ob die Minute des Stellers noch laeuft -- sonst laeuft kein weiterer Leser.
  WAECHTER_ANTRITT_V1 (21.12.2026) der Waechter meldet nach dem Start, sobald seine Lage frei ist, nicht erst im naechsten 5-min-Takt.
  START_KETTE_V1     (21.12.2026) die Kette laeuft einmal gleich nach dem Start, wenn die Minute % 15 in START_KETTE_MINUTEN liegt (nur echte App
                     oder ES_KETTE_START=1): Abgleich, Plan und Stellen nach rund 1 min statt bis zu 5 min spaeter in Minute 7; Schalter START_KETTE.
  ERST_PLAN_V1       (24.12.2026) ist seit dem Uebernehmen noch kein Plan entstanden, laeuft die Kette auch in den Minuten 8 bis 13 sofort und, wenn
                     sie scheitert, nach einer Minute noch einmal; vorher kam der erste Plan bis zu 14 min spaeter. Schalter ERST_PLAN.
  KERN_SLOT_FREI_V1  in Minute % 15 == KERN_SLOT kein Antritt und kein Nachholen; ein Takt dort endet vor KERN_START_BIS_S (der Kern kann starten).
  TOR_FASSUNG_V1     --schreiber-datei nur, wenn basis/schreibtor.py VERSION = 'SCHREIBTOR_V3' oder hoeher traegt; sonst startet das Tor wie in
                     V10 und jeder Schreiber hat das Hindernis schreibtor ("Schreibtor im Abbild aelter als V3").
  SCHALTER_LEER_V1   ist nichts an, setzt leser_minute nur das Hindernis schalter -- ohne Anfrage an Lesetor, Schreibtor oder Rechner.
  (Probe-Luecken: eigene Lagen fuer das Fenster der Kette und die frische Lage in leser_lauf.)
  NACHHOLEN_V1       Ersatz fuer rest_wiederkehr.py: je freiem Schreiber mit Zustands-Zielen einmal je Minute GET /api/states/<erste eid> ueber das
                     Lesetor; 404 und /api/config state RUNNING -> Lauf im naechsten freien Slot (warum 'Nachholen'), hoechstens einmal je 5 Minuten.
                     Ohne Option stuetze_von laeuft kein Schatten und damit kein Leser (der Code kommt aus der Stuetze); (d) entfaellt nur in der Lage.
Neu in V10 (Auftrag BAU_2026-12-46 N3 und N5; Rueckweg: ein --zurueck e5312b, oder je Teil der Schalter KERN unten auf False):
  KERN_SCHATTEN_V1   Der Kern -- modell.py, lernen.py, grundlast.py -- rechnet in der App im Schatten, mit eigenem Heim: /data/kette/kern ist das
                     HOME der drei Skripte (Kernheim; nie aus der Stuetze, NIE_OBEN). Der Code kommt ueber die Stuetze ins Kettenheim (KERN_CODE,
                     stuetze_bilden V6); was der Kern unter ~ schreibt (modell/parameter.json, modell/lernen.json, lernen/*.csv,
                     grundlast/schatten.json, Logs), liegt im Kernheim -- der Planer liest weiter die Werte des Rechners aus der Stuetze. Lesende
                     Verweise im Kernheim: verteiler, verteiler.py, wp_laeufe, basis -> Kettenheim, anlage -> Standort der App; nach jedem Tageslauf
                     prueft die App, dass sich ausserhalb des Kernheims keine Datei geaendert hat (sonst: Kern gesperrt bis zum Neustart, mit Grund).
                     KERN_AUSSEN_V2 (21.12.2026, Paket 39): ohne die Dateien, die der Motor nebenher schreibt (KERN_AUSSEN_NEBEN). Befund 21.12. 21:41: seit
                     der evcc-Rahmen laeuft, legt der Motor alle 60 s treiber/waechter.json ab; fiel das in den Lauf von modell, galt es als Werk des
                     Kerns -- modell, lernen und grundlast standen bis zum naechsten Neustart der App.
                     Umgebung wie die Kette (HASS_URL = Lesetor, ES_SCHATTEN=1), kein MQTT_*, kein SCHREIB_URL: der Kern stellt und veroeffentlicht
                     nichts. modell.py POSTet seinen Sensor ans Lesetor -- die Ablage waere ein Overlay fuer eine Entity, die der Rechner schreibt
                     (Sperre K): nach jedem Tageslauf werden die neuen Ablage-Dateien entfernt und das Lesetor neu gestartet, noch unter der Sperre;
                     scheitert das, laeuft auch die Kette nicht, bis es gelingt (Merker /data/kern_ablage.json). grundlast.py (V6) schreibt im
                     Schatten nur ~/grundlast/schatten.json.
                     Mitschnitt des Kerns (~/motor/lauf/mitschnitt im Kernheim): je Tag der App ein Verweis auf ihren Mitschnitt (/data/motor/lauf/
                     mitschnitt/<Tag>, den die App dabei nie aendert), dazu die Vorfuellung aus dem Kern-Paket.
                     Kern-Paket: <Konfigurationsordner>/kern_paket.tar (KERN_PAKET_V1, auf dem Rechner mit werkzeug/kern_paket.py --bauen gebaut:
                     MANIFEST.json, mitschnitt/<JJJJMMTT>/<entity_id>.jsonl.gz, saat/modell/*, saat/lernen/*). Die App liest es EINMAL beim Start
                     (erst ganz pruefen, dann schreiben; nie ein Auspacken auf die Platte): die Saat ins leere Kernheim, Mitschnitt-Tage nur, wenn
                     sie abgeschlossen, hoechstens 60 Tage alt und kein eigener Tag der App sind. Vermerk /data/kern_paket.json
                     (KERN_PAKET_VERMERK_V1 {kennung, erzeugt_um, eingelesen_um, fertig, mitschnitt, saat, uebersprungen}). Gibt es einen Rechner
                     (stuetze_von oder rechner.json), laufen modell und lernen ohne eingelesenes Paket nicht (Grund im Status); grundlast braucht es nicht.
                     LERNT_SELBST_V1 (22.12.2026): ohne Rechner und ohne Paket -- jedes neue Haus -- beginnt der Kern leer (Vermerk mit eigen true, nichts
                     uebernommen, vorhandenes Gelerntes bleibt); modell laeuft das erste Mal im naechsten Slot statt erst 09:41. Vorher liefen modell und
                     lernen an einem neuen Haus nie, denn das Paket baut nur das Werkzeug des Referenzstandorts.
                     Takte (KERN_JOBS, Faden des Stellers, nach d2 und der Gruppe, unter der einen Sperre): modell.py --cron 09:41, lernen.py
                     --nacht --cron 02:56 (je 16 min nach dem Rechner, ausserhalb der Fenster der Kette; einmal je Tag, bis 30 min nachgeholt;
                     Zeitlimit 300 s), grundlast.py --cron jede Minute (Zeitlimit 40 s; haelt ein anderes Skript die Sperre, faellt die Minute aus).
                     Der Kern laeuft nur, wenn der letzte Abgleich der Stuetze ohne Fehler war, KERN_CODE im Kettenheim liegt und das Lesetor lebt.
                     Auskunft ueber das Lesetor (:8772/lesetor/datei/<Name>): kern_status (KERN_STATUS_V1: heim, gesperrt, paket, laeufe, laeuft,
                     kopien, takte, ruecksetzen), kern_parameter, kern_lernen, kern_grundlast (Kopien der Ergebnisse nach /data/<Name>.json).
                     Am Pruefstandort und mit STELLEN = False: kein Kern; ohne Option stuetze_von seit KETTE_EIGEN_CODE_V1 mit dem Code der App. ES_KERN_SOFORT=1 (nur Proben).
                     TOR_EIN_FADEN_V1: das Lesetor wird nur noch unter der einen Sperre verwaltet (die Wache des Ketten-Fadens laesst eine Runde
                     aus, solange ein Skript laeuft) -- der Faden des Stellers startet es nach einem Tageslauf des Kerns neu.
  RUECKSETZEN_V1     Kein Einmal-Vermerk ohne Ruecksetzweg: <Konfigurationsordner>/ruecksetzen.json {"fassung": "RUECKSETZEN_V1", "kennung":
                     "<1..40 Zeichen A-Za-z0-9_->", "was": ["kern_paket", "gruppe_uebernahme"]} wird beim Start des Schattens je kennung EINMAL
                     ausgefuehrt (erledigt: /data/ruecksetzen_erledigt.json; fuer einen zweiten Auftrag eine neue kennung). kern_paket: Kernheim,
                     Vermerk, Kopien weg -- derselbe Start liest ein vorhandenes Paket neu. gruppe_uebernahme: /data/gruppe_uebernahme.json weg, aber
                     nur, wenn der Rechner die Gruppe nachweislich haelt (Marker oder Takt der Gruppe dort); sonst verweigert mit Grund. Ergebnis in
                     kern_status.ruecksetzen und stellwege.gruppe.ruecksetzen.
  ANMELDEPROBE_V1    Solange das Schreibtor ein Gen24-Ziel hat: zur Minute % 15 == 13 eine lesende Anmeldung am Wechselrichter ueber das Schreibtor
                     (GET /gen24/api/commands/Login, dort immer erlaubt), Ergebnis stellwege.gruppe.anmeldeprobe {um, ok, status, grund}. Nach
                     einer Ablehnung (401) keine weitere Probe bis zum Neustart des Schreibtors.
  NETZLADEN_BEDINGT_V1  byd_manager/NETZLADEN_OK wird nur noch abgeleitet, wenn der Standort der App den Baustein netzladen mit true erklaert
                     (anlage.json "bausteine"; wie basis.anlage.hat); sonst liegt die Freigabe nie. Auskunft stellwege.gruppe.netzladen.
  LAEUFT_V1          stellwege.gruppe.laeuft nennt den Lauf der Gruppe, der gerade laeuft {lauf, skript, seit, zeitlimit_s, stellwege} (sonst null);
                     die Auskunft wird dafuer unmittelbar vor dem Start des Skripts geschrieben.
Neu in V9 (GRUPPE_GEN24_V1, Rueckweg: Schalter GRUPPE unten auf False, oder ein --zurueck e4812d; Auftrag BAU_2026-12-43 N3, Schnitt Chronik P4 F1-F5):
  Die Gen24-Gruppe (die eingerichteten Stellwege mit Adapter hausakku, die das Schreibtor kennt: hausakku, ladeziel) kann in der App gestellt
  werden -- je Lauf frisch, je Stellweg (a) nicht in nicht_scharf, (b) Steller eigen, (c) Motor der App nach Plan fuer ihn (Schluessel, kein
  Not-Aus), (d) nur mit stuetze_von: der Rechner stellt KEINEN Stellweg der Gruppe -- MARKER_V1 hausakku UND ladeziel ohne Hindernis UND keiner
  seiner Takte (GET /api/v1/takte) startet ein Skript der Gruppe (deckel_manager stellt ohne Marke, Chronik P4 F1); alles andere zaehlt wie ein
  Marker. Dazu: Gen24-Zugang aus dem Konfigurationsordner (gen24.json {"host", "user", "passwort"}, Sperre H; fehlt er oder ist er fuer den
  Nutzer kette lesbar: die Gruppe ist nicht stellbar, mit Grund), Lesetor, Schreibtor mit Ziel /gen24 (Passwort nur ueber eine Pipe, --gen24-fd),
  der Code der Gruppe aus der Stuetze, flock mit -w im Abbild (deckel_manager), die Zustaende einmal uebernommen (GRUPPE_ZUSTAENDE ueber die
  Stuetze beim ersten scharfen Lauf, /data/gruppe_uebernahme.json; byd_manager laeuft nie ohne byd_manager/gen24_original.json -- Save-once).
  Takte wie ~/motor/takte.txt des Rechners (GRUPPE_JOBS, Faden des Stellers, nach d2): byd_manager --scharf --cron zu den Minuten 0-59/15 und
  nach dem Verteiler der App-Kette, deckel_manager --cron */5, 06:15 byd_fronius_poll, 06:20 gen24_config_poll, 06:25 gen24_backup_set --read
  (die Polls unter flock -w 120 ~/gen24.lock wie dort), auto_wecker --cron jede Minute; eine ~/gen24.lock im Kettenheim fuer alle, und alle
  Skripte des Nutzers laufen ohnehin nacheinander (Sperre der App). Umgebung: HASS_URL = Lesetor, SCHREIB_URL und GEN24_TOR = Schreibtor
  (basis/ha.py SCHREIB_URL_HA_V1, basis/gen24.py GEN24_TOR_V1), MQTT_* nur fuer die Manager. Abgeleitete Freigaben je Stellweg (GRUPPE_ABGELEITET,
  Chronik P4 F3) liegen nur, solange der Stellweg scharf ist; die scharf-Datei des Schreibtors nur waehrend eines Laufs und nur mit den scharfen
  Stellwegen. Auskunft stellwege (APP_STELLWEGE_V1) traegt hausakku und ladeziel, dazu 'gruppe'. Am Referenzstandort stellt 0.8.0 nichts, solange der
  Rechner einen Marker der Gruppe hat oder einen ihrer Takte fuehrt ((d)).
Neu in V7 (STELLEN_V1, Rueckweg: Schalter STELLEN unten auf False, oder ein --zurueck e4412d; Vertrag der Nacht 06./07.12. Abschnitte 1, 2, 5):
  Der Zusatzakku (Stellweg d2) kann in der App gestellt werden -- je Lauf frisch, nur wenn ALLE gelten: (a) d2 nicht in nicht_scharf des
  App-Standorts, (b) Steller eigen (basis.anlage.stellweg), (c) der Motor der App hat seinen Schluessel (sonst wirkt der Not-Aus der Seite nicht)
  und laut ~/motor/not_aus.json und scharf.json ist d2 nach Plan (gelesen wie basis.treiber.sperre_lesen), (d) nur mit stuetze_von: der Motor
  des Rechners sagt frisch GET /api/v1/marker (MARKER_V1) d2 ohne Hindernis (Marker, Freigabe, laufender Stellweg-Test) -- alles andere zaehlt
  wie ein Marker (fail-safe). Dazu: Lesetor lebt, die Stuetze lieferte ecoflow_ost_manager.py, das Schreibtor lebt. Dann legt die App die
  abgeleiteten Freigaben im Kettenheim an (ABGELEITET), schreibt die scharf-Datei des Schreibtors (bis hoechstens SCHARF_BIS_S voraus) und
  laesst ecoflow_ost_manager.py wie die Takte des Rechners laufen: --scharf --cron zu den Minuten 1-59/15, --scharf --cron --live jede Minute
  (Sekunde 5; eine Sperre fuer Kette und Manager -- nie zwei Skripte des Nutzers zugleich, nie Live und 15-min zugleich; wartet hoechstens
  MANAGER_WARTE_S, sonst faellt diese Minute aus und steht im Status). Umgebung des Managers: HASS_URL = Lesetor, SCHREIB_URL = Schreibtor
  (Dienste nur dort, ecoflow_ost_manager v3.23 SCHREIB_URL_V1), MQTT_* aus dem Supervisor (services: mqtt) NUR fuer diesen Lauf. Fehlt eines:
  Freigaben und scharf-Datei weg VOR jedem Lauf, kein Manager-Lauf. Auskunft /data/stellwege.json (APP_STELLWEGE_V1) ueber das Lesetor
  (GET :8772/lesetor/datei/stellwege). Der Motor bekommt MOTOR_STELLER_HOME=/data/kette (MARKER_V1 der App sieht die abgeleiteten Freigaben).
  APP_T4_V5: am eigenen Standort darf d2 in nicht_scharf fehlen, wenn sein Steller eigen ist; dann ist auch der Schluessel des Motors erlaubt;
  Marker zaehlen nur, wenn sie nicht genau die abgeleiteten Freigaben im Kettenheim sind (die raeumt die App beim Start und Ende weg).
  ZP_V1 (Zweitpruefer e4412d): (c) und (d) noch einmal unmittelbar vor dem Start des Managers (Fenster je Lauf in der Auskunft, fenster_s); die
  scharf-Datei liegt nur, solange der Manager laeuft; eine ausgefallene Minute raeumt; in der Minute des 15-min-Laufs laeuft Live danach ohne
  --cron (kein 40-s-Schlaf); dienst() raeumt Reste eines Absturzes vor T4 (immer); eine kaputte scharf.json oder Not-Aus-Datei ist ein Fehler, keine Sperre.
Neu in V6 (Vertrag S9R Abschnitt 2): KETTE_NUTZER_V1 Skripte unter dem Nutzer kette (Probe beim Start, sonst kein Schatten; Kettenheim gehoert ihm,
  root liest und schreibt dort nur ueber HEIM_FD_V1); ZUGANG_FD_V1 das Lesetor (V3) bekommt den Zugang ueber eine Pipe; EVCC_APP_V2 evcc.json im
  Konfigurationsordner -> Tor mit --evcc-datei (EVCC_DATEI_V1, 0600 root; der Verteiler liest evcc unter 127.0.0.1:7070 wie auf dem Rechner).
  HA_CONFIG_WEG_V1: kein Konfigurationsordner von HA mehr (Map und MESSUNG B4 weg); NUTZER_RESTE_V1: nach jedem Schritt alle Prozesse des Nutzers beendet.
Neu in V5:
  KETTE_SCHATTEN_V2  im Schatten rechnen dazu die zwei Zulieferer des Planers in der App: je Viertel in der Reihenfolge der Kette des Rechners
                     (takt.py) zeitreihe.py --cron (Zeitlimit 40 s), waermefelder.py -u --publish --kette (25 s), verteiler.py --apply --cron
                     (90 s), zeitstrahl.py --apply --cron (60 s). Fenster je Viertel (Minute % 15, ab..bis): zeitreihe 7..8, waermefelder 7..9,
                     verteiler 7..9, zeitstrahl 9..10 -- die Kette beginnt wie in V4 eine Minute nach der des Rechners (:06). Ein gescheiterter
                     Schritt haelt die folgenden nicht auf (der Verteiler rechnet dann mit dem letzten Stand), steht aber im Status (rc, dauer_s,
                     fehler); ist das Fenster eines Schritts vorbei, weil der davor ueberzog, steht er mit "Fenster verpasst" im Status, nie
                     nachgeholt. Umgebung der Skripte dazu ES_SCHATTEN=1 (die Zulieferer schreiben dann ueber das Lesetor statt ueber MQTT).
                     Fehlerweg: liefert die Stuetze zeitreihe.py ODER waermefelder.py nicht (Rechner noch auf stuetze_bilden V1), laufen beide
                     nicht -- die App rechnet wie V4 (nur Verteiler und Zeitstrahl, 48-h-Reihe und Waermeplan vom Rechner) und sagt es im
                     Status (zulieferer.an false, grund) und einmal im Protokoll; kein Abbruch. Status KETTE_SCHATTEN_V2 mit zyklus
                     {begonnen, fertig} (Zaehler der Ketten-Durchgaenge). Ohne Option und am Pruefstandort: wie V4.
  ABLAGE_WEG_V2      (Nacharbeit e3612c) das Lesetor (LESETOR_V2) liefert eine Ablage als Zustand (Overlay) und liest sie beim Start wieder ein.
                     In JEDEM Lauf im Fehlerweg (Zulieferer aus, auch nach einem Wechsel an -> aus und beim App-Start) gilt das Tor, nicht eine
                     Liste: die eids der Rollen aus.zeitreihe_plan_48h/aus.waermeplan_48h (basis.anlage.ent im Kettenheim, wie die Zulieferer;
                     nicht bestimmbar -> kein Lauf), dazu gueltige Namen aus /data/kette_zulieferer_ablage.json (je Zulieferer-Schritt gemerkt).
                     Liegt eine Ablage-Datei davon oder zeigt die Auskunft eine im Overlay: Dateien entfernen, Tor neu, Auskunft fragen -- erst
                     ohne diese eids im Overlay "GET liefert wieder den Zustand von Home Assistant" und Liste weg, sonst kein Lauf (Status, Liste
                     bleibt, naechster Lauf erneut). Unlesbare/fremde Liste: ignoriert, Hinweis in zulieferer.hinweis.
Neu in V4:
  KETTE_SCHATTEN_V1  der Planer (verteiler.py, zeitstrahl.py) rechnet im Schatten mit -- NUR am eigenen Standort (nie am Pruefstandort, auch nicht
                     mit gesetzter Option) und nur mit der Option stuetze_von (host:port des Motors auf dem Rechner des Standorts, im eigenen Netz;
                     leer = aus, die App ist dann wie 0.3.0). Der Kettencode kommt zur Laufzeit vom Rechner (GET /api/v1/stuetze, STUETZE_V1), nie aus
                     dem Repository; die App prueft jede Datei selbst (Pfad relativ, ohne '..', ohne Punkt, nie Marker/Schluessel/Stellweg-Test, md5,
                     Groesse) und rechnet nur, wenn ALLE code-Dateien mit richtiger md5 liegen. Kettenheim /data/kette (HOME der Skripte), Standort
                     ueber ANLAGE_DIR=/data/anlage und den Verweis /data/kette/anlage -> /data/anlage. HA nur ueber das Lesetor (basis/lesetor.py,
                     eigener Prozess, 127.0.0.1:8771; Schreibversuche abgelegt, nie weitergereicht); die Skripte sehen nur HASS_URL=Tor und einen
                     Platzhalter, nie den Zugang der App. Takt 7-59/15 Verteiler (90 s), 9-59/15 Zeitstrahl (60 s), vor jedem Lauf die Stuetze
                     abgleichen; Status /data/kette_status.json. Der Motor der App, /data/motor, T4, Discovery, Waechter-Takt: wie V3.
  PLAN_EIGEN_V1      die Auskunft verteiler_plan liefert nur einen Plan, den die App SELBST gerechnet hat: nach jedem Verteiler-Lauf mit rc 0 die
                     neu geschriebene plan_*.json (nie ein Saat-Name aus /data/kette_saat.json) als Kopie /data/kette_plan.json; kette_status.json
                     traegt plan_datei/plan_md5 dieses Laufs (sonst null). Lesetor-Startfehler (rc 2): Neustart erst nach wachsender Pause (10 s x3
                     bis 600 s), Grund in lesetor.startfehler. Motor und Skripte ohne SUPERVISOR_TOKEN und HASSIO_TOKEN (der Supervisor setzt beide).
  APP_T4_V4          dazu: stuetze_von nur host:port (Host privates IPv4-Netz RFC 1918 oder Name ohne Schema/Pfad/Zugang; Port 1-65535) --
                     sonst verweigert NUR der Schatten (die App laeuft wie 0.3.0 und meldet den Grund im Protokoll und im Status).
Neu in V21 (Paket 14, App 0.18.1):
  EIGEN_SCHLUESSEL_V1 ein eigener Standort OHNE Rechner (im Konfigurationsordner weder .motor_schluessel noch rechner.json; der
                     Pruefstandort bleibt ohne Schluessel -- dort rechnet und stellt die App nie) bekommt den
                     Schluessel des Schreibwegs von der App selbst: /data/motor/eigen.schluessel (64 Hex aus secrets, 0600, einmal angelegt,
                     nicht in der Sicherung: *.schluessel) -> /data/motor/.schluessel; T4 laesst genau diesen Schluessel gelten; die Discovery
                     traegt ihn im Feld schluessel (nur dann; der Supervisor gibt Discovery-Meldungen nur an Home Assistant), die Integration
                     legt daraus /config/energiesteuerung/.motor_schluessel an. Mit Rechner (Referenzstandort) unveraendert SCHLUESSEL_APP_V1:
                     die Discovery traegt keinen Schluessel. Rueckweg: Schalter EIGEN_SCHLUESSEL (sed, siehe Konstante).
Neu in V8 (e4512a, RESTPLAN P3 C):
  SCHLUESSEL_APP_V1  der Schluessel des App-Motors (/data/motor/.schluessel) ist abgeleitet wie die Freigaben: bei jedem Start vor T4 kopiert
                     die App /config/.motor_schluessel (Konfigurationsordner, nur lesend; dorthin legt ihn schluessel_anlegen.py --app, derselbe
                     Schluessel wie Rechner-Motor und Integration) nach /data/motor/.schluessel (0600, atomar) -- nur wenn d2 in der App eingerichtet
                     ist (APP_T4_V5); sonst ist /data/motor/.schluessel weg. Form 64 Hex + Zeilenende, sonst kein Schluessel. Nie ausgegeben.
                     Rueckweg: schluessel_anlegen.py --app-weg <Kennung> auf dem Rechner und die App neu starten (ZP K8; der Schalter
                     SCHLUESSEL_APP gilt nur im Quelltext, eine gebaute App aendert man nicht von Hand).
Neu in V3 (e3412d):
  EIGEN_STANDORT_V1  ohne Option pruefstandort nimmt die App den Standort aus ihrem Konfigurationsordner (map addon_config, in der App /config,
                     nur lesend): /config/anlage.json -> /data/anlage/anlage.json bei jedem Start (atomar); /config/waechter_namen.json ->
                     /data/motor/waechter_namen.json (die Standort-Tabelle des Waechters). Beide Dateien gehoeren dem Standort, nie dem Repository.
  APP_T4_V3          T4 kennt zwei Arten: der Pruefstandort aus Attrappen (wie V1/V2) und ein eigener Standort -- der nur im LESELAUF:
                     motor.json (wirksam: Vorgabe + /data) "betrieb" leselauf, "selbsttest_geraete" false (der Motor fragt nie ein Geraet,
                     auch den Gen24 nicht), Mitschnitt-Grenze hoechstens 300 MB, keine Geraeteadresse im Standort (adressen leer, keine
                     IP und keine URL im Text). Fuer beide: jeder Stellweg in nicht_scharf mit Grund (am eigenen Standort ausser denen, die dort
                     niemand stellt: T4_NIEMAND_V1), kein SCHARF_OK, kein Stellweg-Test, kein
                     Schluessel des Schreibwegs (/data/motor/.schluessel -- ohne ihn antwortet jeder POST des Motors 503).
  DISCOVERY_OPTION_V1 Option discovery (Vorgabe an): aus -> die App meldet sich nicht bei der Integration (kein "entdeckt" in HA).
  WAECHTER_TAKT_V1   eigener Standort mit Standort-Tabelle: der Waechter des Motors (motor/waechter.py --cron, lesend: ein GET /api/states)
                     laeuft wie auf dem Rechner zu den Minuten 1-59/5 (dazu einmal beim Start), timeout 240 s, ueber den Verweis
                     /data/motor/waechter.py -> Code der App (er findet seine Tabelle neben sich und schreibt /data/motor/lauf/waechter.json,
                     die der Motor unter GET /api/v1/waechter ausliefert). Kein Motor-Code geaendert.

Die App traegt den Motor (motor/, basis/) als DIESELBEN Dateien wie der Rechner, auf dem er bisher laeuft (eine Wahrheit). Dieses Skript
passt nur die Umgebung an, nie den Motor:
  HOME=/data (alles, was der Motor unter ~ liest und schreibt, liegt in /data und kommt mit in die Sicherung der App),
  ~/basis -> Verweis auf den Code der App (der Motor laedt ~/basis), ANLAGE_DIR=/data/anlage,
  ~/.wp_env mit dem Zugang ueber den Supervisor-Proxy (0600; bei jedem Start neu; von der Sicherung ausgenommen, config.yaml backup_exclude),
  ~/motor/motor.json: fehlende Schluessel aus der Vorgabe der App (vorhandene bleiben -- /data ist die Wahrheit),
  keine Crontab: der Motor findet als `crontab` den Ordner ohne_cron/ (Antwort wie cron ohne Crontab) -> Leselauf ohne Takte, Status OK.
  Was es in der App nicht gibt (Crontab, Journal, systemd, das Fuehren der Takte, der Geraete-Selbsttest) meldet der Motor als "nicht da",
  nicht als Fehler: Leselauf, 0 Takte, Quelle Dateien, selbsttest_geraete false in der Vorgabe.
Reihenfolge: Optionen -> Standort (/data/anlage: Katalog der App immer aktuell; mit Option pruefstandort der Pruefstandort der App) ->
T4-Pruefung VOR dem Motorstart (sonst VERWEIGERT, rc 1) -> Umgebung -> Messung B3 (nur lesen) -> Motor -> nach dem ersten
Lebenszeichen Discovery an den Supervisor -> Zustand des Motors bei jeder Aenderung ins Protokoll. SIGTERM/SIGINT gehen an den Motor;
er hat 50 s fuer seinen sauberen Stopp.

T4 Pruefstandort (wie V1): 'standort' beginnt mit 'Pruefstandort', jede Entity heisst <domain>.pruef_..., keine Adresse ausser
Beispiel/Loopback. T4 eigener Standort: siehe APP_T4_V3. Gemeinsam: siehe APP_T4_V3.

Aufrufe:  start.py                       der Dienst (CMD der App)
          start.py --t4 ANLAGE_DIR [DATA_DIR] [--stuetze-von HOST:PORT]   nur die T4-Pruefung; vorletzte Zeile 'ART pruefstandort|eigen',
                                         letzte 'T4 OK' (rc 0) oder 'T4 VERWEIGERT' (rc 1); motor.json wirksam = Vorgabe der App +
                                         DATA_DIR/motor/motor.json; mit --stuetze-von davor eine Zeile 'SCHATTEN an|aus: Grund' (V4, aendert rc nicht)
Umgebung (nur fuer Proben ausserhalb der App): ES_DATA (/data), ES_APP (Ordner dieser Datei), ES_SUPERVISOR (http://supervisor),
ES_PY (Interpreter des Motors, Vorgabe dieser), ES_WARTE_GESUND (60), ES_KONFIG (/config, der Konfigurationsordner der App);
V4: ES_TOR_PORT (8771), ES_AUSKUNFT_PORT (8772), ES_AUSKUNFT_BIND (0.0.0.0), ES_KETTE_SOFORT (1 = ein Lauf gleich nach dem Start),
ES_KETTE_TAKT_S (Sekunden zwischen erzwungenen Laeufen statt der Minuten 7/9), ES_KETTE_ZEIT_S (Zeitlimit aller Schritte); nur Proben.
V6: ES_KETTE_NUTZER (kette; Proben: nobody, '-' = wie 0.5.0), ES_EVCC_PORT (7070); nur Proben.
"""
import errno
import hashlib
import ipaddress
import datetime
import json
import os
import pwd
import re
import shutil
import signal
import socket
import stat
import subprocess
import sys
import select     # PROTOKOLL_V1 (TEE_V1)
import tempfile   # MERGE_APP_V1
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

VERSION = 'APP_START_V79'   # V79 Paket 70: Preisvorhersage gilt immer (NUR_AUSFALL_V1, PREIS_ART_V1), Warmwasser aus Strom in Kachel und Bild (WW_STROM_V1, NAME_GANZ_V1), ruhiger Wasserfuehler (FUEHLER_RUHIG_V1), Ladegrenze des Hausakkus (AKKU_LADEGRENZE_V1), haette gespart genauer und auf kleinen Rechnern fertig (FUEHLER_NULL_V1, MITGEHEN_V1, SPRUNG_V1, MITAPP_NACH_V1), schneller Start der Skripte (VORAB_V1), Selbsttests ausgelagert (PRUEFTEIL_V1); Plan V183, Anlage V56, Schwelle Integration 1.66.0 (App 0.69.0); V78 Eiliger Fix (App 0.68.1): Diagramm ohne Schleier, Sicherheit als Streifen; V77 Paket 69: Autoladen ohne feste Aufschlaege (GA_OHNE_AUFSCHLAG_V1), Rueckblick zeigt den ganzen Tag (RUECKBLICK_GANZ_V1), Warmwasser und Elektroheizung als eigene Kategorie (STROM_WAERME_V1), Satz der Waermepumpe mit dem Ladeziel des Hauses (SATZ_ANGABE_V1); Plan V182, Anlage V56, Schwelle Integration 1.65.0 (App 0.68.0); V76 Paket 68: Waermepumpe (GEMEINSAM_WAERME) und Elektroheizungen im gemeinsamen Plan (FAHRPLAN_V1, SPEICHER_VERLAUF_V1), Sicherheit des Plans (PLAN_SICHER_V1), Quelle beim Warmwasser (WW_QUELLE_V1), was dem Plan fehlt (WAS_FEHLT_V1), Kacheln am Handy (AUFRUECKEN_V1), Schalt-Test am Heizstab des Wechselrichters (FREIGABE_TEST_V1), Waermepumpe mit den Werten der App (WP_ANGABE_TREIBER_V1); Plan V181, Anlage V56, Schwelle Integration 1.64.0 (App 0.67.0); V75 Paket 67: Warmwasser im gemeinsamen Plan (GEMEINSAM_WASSER), Heizstab freigeben und sperren (HEIZSTAB_FREIGABE_V1), Ladepunkte abwaehlen (LADEPUNKT_WAHL_V1), Nicht laden ueber evcc, schneller Rechenkern (KERN_SCHNELL_V1); Plan V180, Anlage V56, Schwelle Integration 1.63.0 (App 0.66.0); V74 Paket 66: Das ist kein Auto (KEIN_AUTO_V1), Laden nach Fahrtagen (FAHRTAG_V1, FAHRPLAN_V1, ERWARTET_V1, LADE_KW_V1); Plan V179, Anlage V57, Schwelle Integration 1.62.0 (App 0.65.0); V73 Eiliger Fix (App 0.64.1): SmartStart am Geschirrspueler startet wirklich; V72 Paket 65: Tageswerte und Verlauf je Kachel (HEUTE_V1, KURVE_LANG_V1, PLAN_KACHEL_V1), Autos laedt nur evcc (AUTO_EVCC_V1, AUTO_FUEHRT_EVCC_V1), Heizkessel meldet Heizen oder Warmwasser (LADEWEG_V2), Einrichtung klarer (HINWEIS_KLAR_V1, OFFEN_GENANNT_V1, GLEICHE_NAMEN_V1, FLAECHE_SUMME_V1, SMARTSTART_V1); Plan V178, Anlage V56, Schwelle Integration 1.61.0 (App 0.64.0); V71 Paket 64: Geschirrspueler ueber SmartStart (SMART_PROGRAMM_V1), Kessel vollstaendig einrichtbar (KESSEL_V1), Zaehler der Heiz- und Warmwassergeraete (ABZUG_AB_V1), Verbrauch aus den letzten 21 Tagen (VORGESCHICHTE_V1), Startbefehl ohne Bestaetigung (START_OHNE_ANTWORT_V1), Messwerte je Flaeche fuer den Schnee (PV_WORT_V1), PV-Kachel mit den eingerichteten Flaechen (PV_FLAECHEN_ZEIGEN_V1), Seite kompakter (SEITE_KOMPAKT_V1, AUTOS_V1, WW_KACHEL_V1, LADEWEG_V1, SEITE_NEU_V1); Plan V177, Anlage V54, Schwelle Integration 1.60.0 (App 0.63.0); V70 Paket 63: Einrichtung in Gruppen, Elektroheizung an jedem Haus (DRAUSSEN_V1), Hybrid-Wechselrichter (WR_AKKU), Neustart ohne Umstellen (NEUSTART_ABSICHT_V1), gespart mit Geraeten und Autos (GESTELLT); Plan V176, Anlage V54, Schwelle Integration 1.59.0 (App 0.62.0); V69 Paket 62: Schnee und Messwert je Modulflaeche (PV_SCHNEE), Ersparnis der App (MITAPP), Miele SmartStart (SMARTSTART_V1), Einrichtung am Handy ohne Rand (RAND_V1); Plan V175, Anlage V53, Schwelle Integration 1.58.0 (App 0.61.0); V68 Paket 61: jede PV-Flaeche mit ihrem Wechselrichter auf einer Seite (PV_JE_FLAECHE_V1), Prognose je Wechselrichter begrenzt (PV_WR_V1); Plan V174, Anlage V52, Schwelle Integration 1.57.0 (App 0.60.0); V67 Paket 60: gewohnte Betriebsart "off" an der Warmwasser-Waermepumpe erlaubt, faellt die App aus, stellt Home Assistant auf Laden (RUHE_AUSFALL_V1); Plan V173, Anlage V51, Schwelle Integration 1.56.0 (App 0.59.0); V66 Paket 59: Zahnrad der Kachel fuehrt zu ihren Einstellungen (ZAHNRAD_ZIEL_V1), Himmelsrichtung fest (RICHTUNG_FEST_V1), Protokoll schneller (PROTOKOLL_FLINK_V1); Plan V173, Anlage V51, Schwelle Integration 1.55.0 (App 0.58.0); V65 Paket 57 und 58: Hausakku im Sommer mittig statt voll (AKKU_MITTE_V1), die App ueberwacht Hausakku, Ladeziel, Zusatzakku, Notabschaltung und Speicherplatz selbst (ZEUGE_APP_V1), Warmwasser vorausplanen; Plan V173, Anlage V50, Schwelle Integration 1.54.0 (App 0.57.0); V64 Paket 55 (App 0.56.0: die Waermepumpe wartet auf die Sonne statt kurz davor aus dem Netz zu beginnen (LAUF_NIMMT_V1), Holz rechtzeitig vor zu kaltem Duschwasser (HOLZ_FRUEH_V1), Schatten je Stunde still gelernt (PV_SCHATTEN_V1), schneller auf kleinen Rechnern (RECHENKERN_SCHNELL_V1, PLAN_FRIST_V1); Einrichtung zuerst mit den Pflichtfeldern (PFLICHT_ZUERST_V1), Preiskurve (PREIS_BILD_V1), Warmwasser-Waermepumpe klar abgefragt und im Bild (BWWP_DA_V1), fehlende Angaben am Teil (ANGABE_FEHLT_V1), seltene Meldungen in Klartext, nach Absturzsperre nichts von selbst ein (SPERRE_WARTET_V1); Plan V172, Anlage V50, Schwelle Integration 1.53.0); V63 Paket 54 (App 0.55.0: Einrichtung mit Startseite und Zustand je Teil (TEILE_V1), nach dem Uebernehmen startet die App selbst neu und schaltet wieder ein, was vorher lief (WIEDER_AN_V1), verstaendliche Meldungen (MELDUNG_KLAR_V1), Duschwasser vor der Sonne statt Holz im Juni (WW_FRUEH_V1), ruhiger Hausakku nach Lastspitzen (NACHLAUF_KURZ_V1); Plan V171, Anlage V50, Schwelle Integration 1.52.0); V62 Paket 53 (App 0.54.0: Hausakku laedt gleichmaessig und spaet (LADEN_SPAET_V1), Zeitumstellung im Plan (ECHTE_ZEIT_V1), kurze Aussetzer von Home Assistant (AUSSETZER_V1), kuehlende Waermepumpe und Waermepumpe hinter eigenem Zaehler (WP_KUEHLT_V1, KASKADE_V1), Akkus von Sofar und Sungrow (DRUCK_LESEN_V1, GERAET_RUECKFALL_V1), Kosten eines Ladeziels (LADEZIEL_KOSTEN_V1), Umzug eines Hauses vom Rechner in die App (UMZUG_APP_V1, schlaeft ohne Ordner umzug); Plan V170, Anlage V49, Schwelle Integration 1.51.0); V61 Paket 52 (App 0.53.0: der ganze Plan rechnet gemeinsam: Haushaltsgeraete (GEMEINSAM_GERAETE_V1) und Autos (GEMEINSAM_AUTO_V1) mit den Akkus, Preisgrenze fuer evcc (PREISGRENZE_V1), Grenze am Hausanschluss fuer alle (ANSCHLUSS_AKKU_V1), Urlaub mit Wunschtemperatur (URLAUB_WUNSCH_V1); Plan V169, Anlage V48, Schwelle Integration 1.50.0); V60 Paket 51 (App 0.52.0: erster Plan gleich nach dem Uebernehmen (ERST_PLAN_V1), Verbindung zur Waermepumpe in Klartext (ISG_KLAR_V1), Protokoll-Export bleibt lesbar (JSON_LESBAR_V1), ein neuer Wert wird erst angesagt (WERT_ANGESAGT_V1), naechste Frist nach einem Ausfall (FRIST_LUECKE_V1), Hausakku ueber evcc ohne Wallbox (EVCC_AKKU_ALLEIN_V1); Plan V168, Anlage V48, Schwelle Integration 1.49.0); V59 Paket 50 (App 0.51.0: Hausakku und Zusatzakku in einer Rechnung ueber sieben Tage (GEMEINSAM_V1), Platz im Akku vor wechselhaften Tagen (PV_STREUUNG_V1, ab Werk aus), je Akku ein Satz mit dem Grund (GEMEINSAM_TEXT_V1), Hinweis bei fehlendem Rechenpaket (RECHENPAKET_V1), starke Waermepumpe am kleinen Puffer faengt frueh genug an (LADEZIEL_LAUF_V1), Name DEWO Energiesteuerung mit Icons, Schalter der App erklaert und optional (OPTIONEN_LEISE_V1); Plan V168, Anlage V47, Schwelle Integration 1.48.0); V58 Paket 49 (App 0.50.0: ein Schalter Nur zeigen fuer das ganze Haus (NUR_ZEIGEN_V1), Schalt-Test schaltet echt (ECHT_TEST_V1), Rueckstellen nach einem Absturz (RUECKSTELL_V1), Laufzeit je Programm gemessen (LAUF_DAUER_V1), beschaedigte Einrichtung heilt sich (ANLAGE_HEILT_V1, SCHLUESSEL_HEILT_V1), volle Speicherkarte (PLATZ_WARTET_V1), Aenderungen, die nicht gelten, werden gemeldet (EINRICHTUNG_GILT_V1), Hausregeln auf einer Seite: Wunschtemperatur, untere Grenze, Mindestlauf, Pause und Ruhezeiten der Waermepumpe (HAUS_WUNSCH_V1, HAUS_REGELN_V1, RUHE_V1), Neustart jederzeit, auch wenn ein Haushaltsgeraet wartet (GERAET_ZU_ENDE_V1, MOTOR_NEUSTART_V1), kein Netzstrom fuer die Waermepumpe (NETZ_NIE_V1), Grenze am Hausanschluss (ANSCHLUSS_LAST_V1); Plan V167, Anlage V47); V57 Paket 48 (App 0.49.0: Boiler ohne Fuehler kuehlt im Plan ab (WW_OHNE_FUEHLER_V1), Warmwasser zur Ankunft nach dem Urlaub (URLAUB_PREIS_V1), Leistung der Waermepumpe gegen die Messung (WP_GEGENPROBE_V1), Kachel sagt Automatik aus (AUTOMATIK_AUS_V1), unerreichbare Frist nimmt die naechste (FRIST_WEITER_V1), neue Fristregeln gelten auch fuer ein wartendes Geraet (REGEL_NEU_V1), am Geraet ausgeschaltete Waermepumpe faellt aus dem Plan (WP_GERAET_AUS_V1), neuer Solarzaehler wartet auf die erste Sonne (PV_ERSTER_WERT_V1), alles Eingeplante im Zeitplan (GEPLANT_V1), Uebernahme gleich nach dem Tuerschliessen (GLEICH_V1), Ladeziel nach dem Vorlauf (LADEZIEL_VORLAUF_V1), Urlaub an jedem Haus (URLAUB_ALLE_V1), Geraete bei Ueberschuss laufen und teilen (UEBERSCHUSS_V1), Elektroheizungen schalten ab dem ersten Lauf (ERSTER_LAUF_V1), viele Geraete im Plan (ABSICHT_GROSS_V1), Pflichtlauf und Legionellen schalten (FRIST_AN_V1), Waermepumpe in evcc nach ihrem Namen (EVCC_WELCHER_V1); Plan V166, Anlage V46); V56 Paket 47 (App 0.48.0: Puffer mit nur einem Fuehler oben (NUR_OBEN_V1), Boiler und Puffer an einer Waermepumpe (WW_SCHULD_V1), gemessene Ladeleistung (LADE_GEMESSEN_V1), Holz-Zeit ohne laues Wasser (SCHICHT_LAU_V1), Hausakku nach der Netzladung frei (HALTEN_NACH_LADEN_V1), Grenze fuer gelernte Geraeteprofile (GELERNT_GRENZE_V1), kurzes Aus des Verdichters (KURZ_AUS_V1), eigene Sperre wiedererkannt (EIGEN_KANAL_V1), Schalt-Test sagt, was er nicht prueft (WIRKUNG_OFFEN_V1), Start ueber evcc angesagt (START_ANGESAGT_V1), evcc folgt nicht (EVCC_KANAL_STOPP_V1), mehrere Wallboxen (WEITERE_LADEPUNKTE_V1); Plan V165, Anlage V45); V55 Paket 46 (App 0.47.0: Hausakku kauft guenstig nach, wo Netzstrom erlaubt ist (NACHKAUF_V1), der gute Teil einer Netzladung bleibt (NETZLADEN_RUHE_V2), Waechter meldet zu lange Pausen der Waermepumpe (WAERME_FEHLT_V1), Stromkosten je Monat (KOSTEN_JAHR_V1), Nachtspeicher rechnet mit dem Bedarf der naechsten 24 h, Plan auch ohne MQTT-Broker (MELDEWEG_V1, PLAN_LAGE_V1) und ohne Ladestand des Hausakkus (AKKU_BLIND_V1), Hausakku laedt, sobald die Sonne reicht (LADEN_FREI_V1), Meldung Laden fehlt (LADEN_FEHLT_V1), Waermepumpe anhalten haelt sie an (WP_STEHT_V1), Protokoll ohne Namen (WEITERGABE_V1), angesagte Holz-Zeit bleibt ruhig (HOLZ_HALTEN_V1), Hausakku ueber evcc laden und halten (EVCC_NETZLADEN_V1), Waermepumpe ueber Relais oder evcc (SG_RELAIS_V1, WP_EVCC_V1); Plan V164; Motor V45, Anlage V45, Waechter V18, Schreibtor V14, Treiber V16, Tabelle V11); V54 Paket 45 (App 0.46.0: Hausakku und Waermepumpe ueber Home Assistant fuer mehr Geraete, Waermepumpe mit einstellbarer Leistung (WP_LEISTUNG_V1), elektrische Heizungen im Plan (STROMHEIZUNG_V1), Ohmpilot direkt, Grenze am Hausanschluss, Preis nach Uhrzeit und Grenze der Einspeisung (PREIS_ZEITEN_V1), Tageskosten (KOSTEN_V1), Lernen anhalten, Haushaltsgeraete anderer Marken; Plan V163; Motor V44, Anlage V44, Katalog V59, TREIBER_GERAET_V15); V53 Paket 44 (App 0.45.0: Fernstart durch die ganze App (FERNSTART_TOR_V1: ein Startknopf wird genau einmal gedrueckt; Journal nennt es "gestartet"), Geschirrspueler wecken und mit dem gewaehlten Programm starten (START_AKTION_V1), Waechter fuer jedes Haus (WAECHTER_V16), Heizbedarf aus den eigenen Tagen (Heizlerner), Solar-Prognose mit letztem Stand (PV_LETZTE_V1), wer den Boiler heizt einzeln aenderbar (WAERME_WEG_V1), Plan V161; Motor V43, Anlage V43, Katalog V57, TREIBER_GERAET_V14); V52 Paket 43 (App 0.44.0: Zeitstrahl klar lesbar (ZEITSTRAHL_V18), je Geraet zuletzt, jetzt und geplant (BAENDER_V1, STELLJOURNAL_V1), was die App gelernt hat samt Ausnehmen (LERNKARTE_V1), ein neues Haus lernt von selbst (LERNT_SELBST_V1), Preisvorhersage (PREIS_PROGNOSE_V1), PV-Faktor der App (PV_FAKTOR_APP_V1), Autos ohne steuerbare Wallbox und Holz-Zeitpunkt ohne Sprung (Verteiler V160), Heizstrom ohne Zaehler nicht doppelt (GRUNDLAST_V10), Verbrauch der Heizung aus der Rechnung (VERBRAUCH_FRAGE_V1), Stufen des Heizstabs nur der Reihe nach (STUFE_FOLGE_V1); Motor V42, Anlage V42, Katalog V57); V51 Paket 42 (App 0.43.0: Fragen zum Haus und Bild des Hauses (HAUSBILD_V1), Geraet hinzufuegen in drei Seiten, Solar-Prognose nach Wahl (PV_WAHL_V1), Boersenpreis aus der App (BOERSE_APP_V1), Plan-Regeln fuer fremde Haeuser (Verteiler V157), Dashboard aus dem Energieschema (ANZEIGE_MODELL_V2), Neustart wartet laufende Stellweg-Tests ab (TEST_LAEUFT_V1); Motor V41, Anlage V41, Katalog V56); V50 Paket 41 (App 0.42.0: Plan ohne die Hilfswerte des Referenzstandorts (Verteiler V156), eigene PV-Prognose aus den Modulflaechen (PV_ERSATZ_V2), wer schaltet was (SCHALT_TEILE_V1), Richtung der Zaehler (RICHTUNG_V1), Stellweg-Tests der App zaehlen beim Bau des Standorts (TEST_APP_V1, TEST_SCHLECHT_V1); Motor V35, Anlage V38, Katalog V54); V49 Paket 40 (App 0.41.0: Heizstab mit Schalter oder stufenlos (HEIZSTAB_V1, LEISTUNG_V1), Einrichtung an fremden Haeusern (FEHLT_HIER_V1, FREMD_NAMEN_V1, NORM_UEBERNEHMEN_V1), Anzeige-Modell aus der App (ANZEIGE_MODELL_V1); Motor V34, Anlage V36, Katalog V51); V48 Paket 39 (App 0.40.0: Schalt-Test Schritt fuer Schritt sichtbar (SCHALT_TEST_V1, Motor V32); kurzer Neustart (WAECHTER_ANTRITT_V1); KERN_AUSSEN_V2); V47 Paket 38 (App 0.39.0: Alles aus der Ersteinrichtung auch unter Konfigurieren (KENNWERTE_APP_V1, Motor V31, Anlage V34, Einrichtung V25)); V46 Paket 37 (App 0.38.3: Wartungsfassung: Standort neu (Holzkessel laedt Warmwasser vor dem Puffer), Integration 1.35.1 mit Rahmen-Test unter Geraete); V45 Paket 36 (App 0.38.2: Berichtsordner der App-eigenen Stellweg-Tests sperrt die Kette nicht mehr (TEST_EIGEN_HEIM_V1)); V44 Paket 35 (App 0.38.1: evcc-Rahmen am Standort: Standort der App mit evcc_rahmen Steller eigen (RAHMEN_SCHARF_V1)); V43 Paket 34 (App 0.38.0: Stellweg-Tests von d2, Hausakku und Ladeziel faehrt die App selbst und erneuert sie (TEST_EIGEN_V1); Haushalt-Popup (Verteiler V153) und Warmwasser wirkt (V154)); V42 Paket 32 (App 0.37.0: Befunde der Generalprobe: Heizkurven-Frage (HK_FRAGE_V1), kuerzerer Abschluss (ABSCHLUSS_KURZ_V1)); V41 Paket 31 (App 0.36.0: Korrekturen aus dem Echtlauf am zweiten Standort (NEUSTART_V1, PREIS_WAHL_V1, WAERME_ZUERST_V1)); V40 Paket 30 (App 0.35.0: Einrichtung fragt Hausakku und Waermepumpe ueber die Hersteller-Integration (GRIFFE_EINRICHTUNG_V1)); V39 Paket 29 (App 0.34.0: Hausakku ueber HA-Entities (AKKU_HA_V1), Waermepumpe ueber Hersteller-Integration (WP_HA_V1), Verteiler V152, Motor V29, Katalog V48); V38 Paket 28 (App 0.33.0: Einrichtung mit Pflichtfeldern und Pruefung, Normierung der Eingaenge, Preis und PV-Prognose aus jeder Quelle, Haushaltsgeraete starten (Verteiler V151, Motor V28, Katalog V47)); V37 Paket 27 (App 0.32.0: Warmwasser Stufe 2 (Verteiler V150 WP_WW_V1, Weitblick, Zeitstrahl V15), Katalog V45); V36 Paket 26 (App 0.31.0: Verteiler V149 WW_SPEICHER_V1, Katalog V44); V35 Paket 25 (App 0.30.0: Rahmen fuer evcc im Lauf der App, Motor V26); V34 Paket 24 (App 0.29.0: Rahmen-Waechter evcc, Motor V25); V33 Paket 23 (App 0.28.0: Betriebsarten, Motor V24, Katalog V43); V32 Paket 22 (App 0.27.0: EVCC_WAERME_APP_V1, Verteiler V148 QUELLE_V1, Motor V23); V31 Paket 21 (App 0.26.0: Frist, Hilfe, Waerme ueber evcc, lernen V8); V30 Paket 20c (App 0.25.0: B evcc, C Einstellungen/Zugaenge, D Weitblick, E Waechter ohne Rechner); V29 Marke der App 0.24.0 (Paket 20b: Schalt-Test erneuert sich selbst, Motor V21); V28 UEBERNAHME_APP_V1 (Paket 20a, App 0.23.0); V27 Marke der App 0.22.1 (YAML-Abbau: Waechter V12, ANLAGE_V24); V26 PROTOKOLL_V1 (Paket 19, App 0.22.0); V25 Marke der App 0.21.0 (Paket 18, Verteiler V143, Waechter V11); V24 GUTER_PLAN_V1 (Paket 17, App 0.20.0): ein Auftrag des Motors gilt erst durch einen meldenden verteiler-Lauf mit rc 0 als erledigt; V23 (Bau 3 Nacht, App 0.19.0): Marke des Pakets (Code der Kette neu, start.py unveraendert); V22 PLAN_NACH_GERAET_V1 (Bau 3, App 0.18.2): nach Uebernehmen/Einschalten eines Geraets sofort ein Plan; V21 EIGEN_SCHLUESSEL_V1 (Paket 14, App 0.18.1): am Standort ohne Rechner legt die App den Schluessel des Schreibwegs selbst an und gibt ihn mit der Discovery an die Integration; V20 MERGE_APP_V1 (Paket 13 / Bau 2b, App 0.18.0): Standort = merge_app(Basis, Overlay der Oberflaeche); V19 T4_PROFIL_V1 (Paket 8, App 0.16.1): T4, Tor-Bedarf und Marker der App lesen die Geraete-Tabelle mit basis.anlage -- ein Geraet mit Profil (die WP) war ohne sie kein Geraet der App, C2 verweigerte den Standort (Echtfall 13.12. 17:38); V18 WP_GERAET_V1 (Paket 8, App 0.16.0): die App fuehrt die Waermepumpe ueber den Geraete-Treiber (Code der Kette: treiber_geraet V3, wp_regel V1, schreibtor V6, motor V14) -- start.py selbst unveraendert, die Fassung ist die Marke des Pakets; V17 LOG_ENDE_V1 (Paket 7, App 0.15.1); V16 GERAETE_TREIBER_V1, GERAETE_T4_V1 (Bau 1, D1); V15 EVCC_MOTOR_V1, GERAETE_APP_V1 (Paket 5 Q2); V14 KETTE_EIGEN_CODE_V1, EIGEN_QUELLE_V1, ETA_KONFIG_V1, OHNE_RECHNER_V1, STARTWERTE_KONFIG_V1, KONFIG_RAEUMEN_V1, OHNE_RECHNER_V3 (A7/U4); V13 WAECHTER_MELDET_APP_V1 (Paket 3 Teil 3a, SCHNITT_49); V12 MELDEN_APP_V1: KETTE_MELDET_V1, KERN_MELDET_V1, EIGEN_V1, ABWEICHUNG_APP_V1, WP_BRUECKE_V1, RAND_KERN_V1 (Paket 2, SCHNITT_48); V11 LESER_V1 mit ANTRITT_V1 und NACHHOLEN_V1 (e5412c); V10 KERN_SCHATTEN_V1 mit ZEITBUDGET_V1 und KERN_GRENZE_V1, RUECKSETZEN_V1 (VERMERK_ZUERST_V1), ANMELDEPROBE_V1, NETZLADEN_BEDINGT_V1 (e5312b); V9 GRUPPE_GEN24_V1 (e4812d); V8 SCHLUESSEL_APP_V1 (e4512a); V7 STELLEN_V1 (e4412d); V6 S9-Rest (e3712d): KETTE_NUTZER_V1, ZUGANG_FD_V1, EVCC_APP_V2, HEIM_FD_V1; V5 (e3612c): KETTE_SCHATTEN_V2; V4 (e3512f): KETTE_SCHATTEN_V1, APP_T4_V4; V3 (e3412d): EIGEN_STANDORT_V1, APP_T4_V3, DISCOVERY_OPTION_V1, WAECHTER_TAKT_V1
APP = os.environ.get('ES_APP') or os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('ES_DATA') or '/data'
KONFIG = os.environ.get('ES_KONFIG') or '/config'   # EIGEN_STANDORT_V1: map addon_config (nur lesend) -- hier legt der Standort seine Dateien ab
GRENZE_MB_MAX = 300           # APP_T4_V3: der Mitschnitt darf die Platte des Geraets nicht fuellen
WAECHTER_TAKT_MIN, WAECHTER_VERSATZ, WAECHTER_ZEIT_S = 5, 1, 240   # WAECHTER_TAKT_V1: wie die Takt-Liste des Rechners (1-59/5, timeout 240)
WAECHTER_ANTRITT = True   # WAECHTER_ANTRITT_V1. Rueckweg: sed -i 's/^WAECHTER_ANTRITT = True/WAECHTER_ANTRITT = False/' start.py
WAECHTER_ANTRITT_S, WAECHTER_ANTRITT_ALLE_S, WAECHTER_ANTRITT_MAX = 360, 15, 2   # MAX: Laeufe, falls einer trotz freier Lage nicht meldet
SUP = (os.environ.get('ES_SUPERVISOR') or 'http://supervisor').rstrip('/')
PY = os.environ.get('ES_PY') or sys.executable
PORT_VORGABE = 8770
STOPP_S = 50
SERVICE = 'energiesteuerung'
OHNE_CRON = 'ohne_cron'   # DEWO_V1: Ordner mit `crontab` (Antwort wie cron ohne Crontab), steht im PATH des Motors vorn
BEISPIEL_NETZE = [ipaddress.ip_network(n) for n in ('127.0.0.0/8', '192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24', '0.0.0.0/32', '::1/128', '2001:db8::/32')]
BEISPIEL_NAMEN = ('.example', '.invalid', '.test', '.localhost', '.example.com', '.example.net', '.example.org')
EID_PRUEF = re.compile(r'^[a-z_]+\.pruef_[a-z0-9_]+\Z')
EID_IRGEND = re.compile(r'\b(?:sensor|binary_sensor|switch|number|select|input_number|input_boolean|input_select|input_text|input_datetime|button|'
                        r'climate|water_heater|light|cover|fan|counter|timer|automation|script|weather|device_tracker|person|zone|sun|update)\.[a-z0-9_]+')
IPV4 = re.compile(r'(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])')


PROTOKOLL = True   # PROTOKOLL_V1 (APP_START_V26). Rueckweg: sed -i 's/^PROTOKOLL = True/PROTOKOLL = False/' start.py
PROT_ORDNER = os.path.join(DATA, 'protokoll')
PROT_PFLEGE_S = 600
_PROT = [None]           # der Schreiber (basis.protokoll.Schreiber) | False = aus
_LAUF = threading.local()   # .id = Lauf-ID des laufenden Fadens (Kette)
_LAUF_N = [0]


def prot():
    """PROTOKOLL_V1: der eine Schreiber oder None (Schalter aus, Modul fehlt). Wirft nie."""
    if not PROTOKOLL:
        return None
    if _PROT[0] is None:
        try:
            if APP not in sys.path:
                sys.path.insert(0, APP)
            from basis import protokoll as P_
            _PROT[0] = P_.Schreiber(PROT_ORDNER)
        except Exception as x:   # noqa: BLE001
            _PROT[0] = False
            print('[energiesteuerung] PROTOKOLL aus: %s' % str(x)[:200], flush=True)
    return _PROT[0] or None


def lauf_id(quelle):
    """PROTOKOLL_V1: <Eltern-ID/>quelle.<JJJJMMTTTHHMMSS>.<n> -- eindeutig im Prozess."""
    _LAUF_N[0] += 1
    e = getattr(_LAUF, 'id', None)
    return '%s%s.%s.%d' % (e + '/' if e else '', quelle.replace('/', '_'), time.strftime('%Y%m%dT%H%M%S'), _LAUF_N[0])


def log(text, quelle='app'):
    print('[energiesteuerung] %s' % text, flush=True)
    p_ = prot()
    if p_ is not None:
        p_.zeile(quelle, text, getattr(_LAUF, 'id', '-'))


class _Tee:
    """TEE_V1: liest die Ausgabe eines Kindes aus einer Pipe und schreibt jede Zeile unveraendert in die Log-Datei f (Text) und mit Zeit, Quelle
    und Lauf-ID ins Protokoll. Faden mit select (nie blockierend ohne Frist); ende() wartet kurz auf den Rest und schliesst die Pipe."""

    def __init__(self, r_fd, f, quelle, lid, echo=False):
        self.r_fd, self.f, self.quelle, self.lid, self.echo = r_fd, f, quelle, lid, echo
        self.stopp = threading.Event()
        self.th = threading.Thread(target=self._lauf, name='tee_' + quelle[:20], daemon=True)
        self.th.start()

    def _zeile(self, b, nl):
        t = b.decode('utf-8', 'replace')
        if self.f is not None:
            try:
                self.f.write(t + ('\n' if nl else ''))
                self.f.flush()
            except (OSError, ValueError):
                pass
        if self.echo:
            try:
                sys.stdout.write(t + '\n')
                sys.stdout.flush()
            except (OSError, ValueError):
                pass
        p_ = prot()
        if p_ is not None:
            p_.zeile(self.quelle, t, self.lid)

    def _lauf(self):
        rest = b''
        try:
            while True:
                try:
                    rl, _w, _x = select.select([self.r_fd], [], [], 0 if self.stopp.is_set() else 0.5)
                except (OSError, ValueError):
                    break
                if not rl:
                    if self.stopp.is_set():
                        break
                    continue
                try:
                    b = os.read(self.r_fd, 65536)
                except OSError:
                    break
                if not b:
                    break
                rest += b
                *zz, rest = rest.split(b'\n')
                for z in zz:
                    try:
                        self._zeile(z, True)
                    except Exception:   # noqa: BLE001 -- eine Zeile kostet nie den Faden
                        pass
            if rest:
                self._zeile(rest, False)
        except Exception:   # noqa: BLE001
            pass
        finally:
            try:
                os.close(self.r_fd)
            except OSError:
                pass

    def ende(self, warte=2.0):
        self.th.join(warte)
        self.stopp.set()
        self.th.join(warte)


# ---------------------------------------------------------------- T4
def _ip_beispiel(s):
    try:
        a = ipaddress.ip_address(s)
    except ValueError:
        return None
    return any(a in n for n in BEISPIEL_NETZE if n.version == a.version)


def _host_beispiel(h):
    h = (h or '').lower().rstrip('.')
    if not h:
        return False
    b = _ip_beispiel(h)
    if b is not None:
        return b
    return h == 'localhost' or h in ('example.com', 'example.net', 'example.org') or h.endswith(BEISPIEL_NAMEN)


def _entities(d):
    out = []
    for x in d.get('dinge') or []:
        for v in ((x or {}).get('rollen') or {}).values():
            out += v if isinstance(v, list) else [v]
    for v in (d.get('zuordnung') or {}).values():
        out += v if isinstance(v, list) else [v]
    return [e for e in out if e is not None]


def motor_cfg_wirksam(data_dir):
    """APP_T4_V3: motor.json, wie motor_json() sie beim Start bildet -- die Vorgabe der App, darueber was in data_dir/motor/motor.json steht
    (vorhandene Schluessel gewinnen; eine kaputte Datei ersetzt motor_json() durch die Vorgabe). Schreibt nichts."""
    try:
        v = json.load(open(os.path.join(APP, 'vorgabe', 'motor.json'), encoding='utf-8'))
        v = v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        v = {}
    try:
        d = json.load(open(os.path.join(data_dir, 'motor', 'motor.json'), encoding='utf-8'))
        d = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        d = {}
    return dict(v, **d)


def staende_lage():
    """GERAETE_APP_V1: KONFIG/staende.json -> (Bytes oder None, Grund). Gueltig: einfache Datei (kein Verweis), hoechstens STAENDE_MAX Bytes,
    JSON-Objekt mit fassung STAENDE_V1 und mindestens einem Stellweg. Der Grund nennt nur Stellweg-Namen und Zahlen."""
    p = os.path.join(KONFIG, STAENDE_KONFIG)
    if not os.path.lexists(p):
        return None, 'staende.json fehlt im Konfigurationsordner -- Geraete-Selbsttest aus'
    try:
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, 'rb') as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return None, 'staende.json keine einfache Datei -- Geraete-Selbsttest aus'
            b = f.read(STAENDE_MAX + 1)
        if len(b) > STAENDE_MAX:
            return None, 'staende.json groesser %d B -- Geraete-Selbsttest aus' % STAENDE_MAX
        d = json.loads(b.decode('utf-8'))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, 'staende.json unlesbar (%s) -- Geraete-Selbsttest aus' % type(x).__name__
    sw = d.get('stellwege') if isinstance(d, dict) else None
    if not isinstance(d, dict) or d.get('fassung') != 'STAENDE_V1' or not isinstance(sw, dict) or not sw or not all(isinstance(v, dict) for v in sw.values()):
        return None, 'staende.json ohne Fassung STAENDE_V1 oder ohne Stellwege -- Geraete-Selbsttest aus'
    return b, 'staende.json mit %d Stellwegen (%s)' % (len(sw), ', '.join(sorted(str(k)[:20] for k in sw)[:6]))


def geraete_app(ad):
    """GERAETE_APP_V1: vor T4. Eigener Standort + gueltige staende.json -> /data/motor/motor.json "selbsttest_geraete" und "selbsttest_nur_gelernte"
    true, staende.json EINMAL nach /data/motor (O_EXCL: eine liegende -- auch eine gelernte -- bleibt); sonst beide false (wie V14). -> Logzeile"""
    try:
        d = json.load(open(os.path.join(ad, 'anlage.json'), encoding='utf-8'))
        art = t4_art(d) if isinstance(d, dict) else None
    except (OSError, ValueError):
        art = None
    if not GERAETE_APP:
        b, g = None, 'Schalter GERAETE_APP aus'
    elif art != 'eigen':
        b, g = None, 'Pruefstandort: nie' if art == 'pruefstandort' else 'Standort nicht lesbar'
    else:
        b, g = staende_lage()
    an = b is not None
    z = os.path.join(DATA, 'motor', 'motor.json')
    try:
        m = json.load(open(z, encoding='utf-8'))
        m = m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        m = {}
    if m.get('selbsttest_geraete') is not an or m.get('selbsttest_nur_gelernte') is not an:
        m['selbsttest_geraete'], m['selbsttest_nur_gelernte'] = an, an
        os.makedirs(os.path.dirname(z), exist_ok=True)
        with open(z + '.neu', 'w', encoding='ascii') as f:
            f.write(json.dumps(m, ensure_ascii=True, indent=1, sort_keys=True) + '\n')
        os.replace(z + '.neu', z)
    abgelegt = ''
    if an:
        try:
            fd = os.open(STAENDE_MOTOR, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o644)
            with os.fdopen(fd, 'wb') as f:
                f.write(b)
                f.flush()
                os.fsync(f.fileno())
            abgelegt = '; einmal nach /data/motor/staende.json abgelegt (md5 %s)' % hashlib.md5(b).hexdigest()[:8]
        except FileExistsError:
            abgelegt = '; /data/motor/staende.json liegt schon (gelernt oder frueher abgelegt) -- nicht ueberschrieben'
    GERAETE_LAGE.update(an=an, grund=g + abgelegt)
    return 'GERAETE %s: %s%s' % ('an' if an else 'aus', g, abgelegt)


def felder_ablegen(lief):
    """GERAETE_APP_V1: nach einem Lauf gen24_config_poll (lief True) die Feldnamen-Datei des Kettenheims nach /data/motor/lauf (atomar, HEIM_FD_V1);
    lief False (Gruppe nicht scharf, kein Poll) -> die Kopie weg. -> Text (nie ein Inhalt)"""
    if not lief:
        if os.path.lexists(FELDER_MOTOR):
            os.remove(FELDER_MOTOR)
            return 'Gen24-Felder: kein Poll -- Kopie des Motors weg'
        return ''
    try:
        b = _heim_lesen(FELDER_REL)[:STAENDE_MAX + 1]
        if len(b) > STAENDE_MAX or not isinstance(json.loads(b.decode('utf-8')), dict):
            raise ValueError('zu gross oder kein Objekt')
    except Exception as x:   # noqa: BLE001 -- fehlt/Verweis/kaputt: die alte Kopie bleibt (der Motor sieht ihr Alter)
        return 'Gen24-Felder: nicht uebernommen (%s)' % type(x).__name__
    os.makedirs(os.path.dirname(FELDER_MOTOR), exist_ok=True)
    with open(FELDER_MOTOR + '.neu', 'wb') as f:
        f.write(b)
    os.replace(FELDER_MOTOR + '.neu', FELDER_MOTOR)
    return 'Gen24-Felder: fuer den Selbsttest des Motors uebernommen'


def geraete_auskunft():
    """GERAETE_APP_V1: {an, grund, selbsttest: {um, stellwege: {name: status}}} -- das Ergebnis des Motors, nur Status und Zeit"""
    try:
        with open(SELBST_MOTOR, encoding='utf-8') as f:
            e = json.loads(f.read(262144))
        st = {'um': e.get('um'), 'stellwege': {str(n)[:20]: (v or {}).get('status') for n, v in (e.get('stellwege') or {}).items()}}
    except Exception:   # noqa: BLE001
        st = None
    return dict(GERAETE_LAGE, selbsttest=st)


def t4_art(d):
    """APP_T4_V3: 'pruefstandort' (Attrappen) oder 'eigen' (der Standort eines Hauses)."""
    return 'pruefstandort' if str((d or {}).get('standort') or '').startswith('Pruefstandort') else 'eigen'


def t4_lage(anlage_dir, data_dir, cfg=None):
    """APP_T4_V3 -> (art, Gruende). Leer = Start erlaubt. Nennt nie einen gefundenen Wert, nur Schluessel und Zahlen."""
    g = []
    pa, pk = os.path.join(anlage_dir, 'anlage.json'), os.path.join(anlage_dir, 'katalog.json')
    try:
        text = open(pa, encoding='utf-8').read()
        d = json.loads(text)
    except (OSError, ValueError) as x:
        return None, ['anlage.json fehlt oder ist kein JSON (%s)' % type(x).__name__]
    try:
        k = json.load(open(pk, encoding='utf-8'))
    except (OSError, ValueError) as x:
        return None, ['katalog.json fehlt oder ist kein JSON (%s)' % type(x).__name__]
    if not isinstance(d, dict):
        return None, ['anlage.json ist kein Objekt']
    art = t4_art(d)
    adr = d.get('adressen') or {}
    ips = [i for i in IPV4.findall(text) if _ip_beispiel(i) is not True]
    if art == 'pruefstandort':
        E = _entities(d)
        schlecht = [e for e in E if not (isinstance(e, str) and EID_PRUEF.match(e))]
        if schlecht:
            g.append('%d Entities ohne Praefix pruef_ in dinge/zuordnung' % len(schlecht))
        fremd = sorted({m for m in EID_IRGEND.findall(text) if not EID_PRUEF.match(m)})
        if fremd:
            g.append('%d Entity-Kennungen ohne Praefix pruef_ im Text von anlage.json' % len(fremd))
        if not isinstance(adr, dict):
            g.append('adressen ist kein Objekt')
        else:
            n = 0
            for _name, url in adr.items():
                try:
                    h = urlsplit(str(url)).hostname
                except ValueError:
                    h = None
                if not _host_beispiel(h):
                    n += 1
            if n:
                g.append('%d Adressen, die keine Beispiel- oder Loopback-Adresse sind' % n)
        if ips:
            g.append('%d IP-Adressen im Text von anlage.json, die keine Beispiel- oder Loopback-Adresse sind' % len(ips))
    c = motor_cfg_wirksam(data_dir) if cfg is None else cfg   # APP_T4_V3 (Zweitpruefer e3412d KANN-4): Leselauf und kein Geraete-Selbsttest fuer BEIDE Arten
    if str(c.get('betrieb', 'leselauf')) != 'leselauf':
        g.append('nur im Leselauf: motor.json "betrieb" ist nicht leselauf')
    geraete_ok = GERAETE_APP and art == 'eigen' and staende_lage()[0] is not None   # GERAETE_APP_V1: nur am eigenen Standort mit staende.json
    if c.get('selbsttest_geraete') is not False and not geraete_ok:
        g.append('nur ohne Geraete-Selbsttest: motor.json "selbsttest_geraete" ist nicht false')
    elif c.get('selbsttest_geraete') is not False and c.get('selbsttest_nur_gelernte') is not True:   # GERAETE_APP_V1: in der App nie ungelernte Teile
        g.append('Geraete-Selbsttest nur mit motor.json "selbsttest_nur_gelernte" true')
    if art != 'pruefstandort':   # APP_T4_V3: eigener Standort -- dazu ohne Geraeteadresse, Mitschnitt begrenzt
        if c.get('mitschnitt'):
            gr = c.get('mitschnitt_grenze_mb', GRENZE_MB_MAX)
            if isinstance(gr, bool) or not isinstance(gr, (int, float)) or not 0 < gr <= GRENZE_MB_MAX:
                g.append('Mitschnitt-Grenze motor.json "mitschnitt_grenze_mb" nicht zwischen 0 und %d MB' % GRENZE_MB_MAX)
        if adr:
            g.append('eigener Standort im Leselauf ohne Geraeteadresse: %d Eintraege in adressen' % (len(adr) if isinstance(adr, dict) else 1))
        if ips:
            g.append('%d IP-Adressen im Text von anlage.json (eigener Standort: keine Geraeteadresse)' % len(ips))
        if '://' in text:
            g.append('%d URLs im Text von anlage.json (eigener Standort: keine Geraeteadresse)' % text.count('://'))
    SW = sorted((k.get('stellwege') or {}) if isinstance(k, dict) else {})
    NS = t4_nicht_scharf(d, anlage_dir)
    niem = t4_niemand(anlage_dir, SW) if art == 'eigen' else []   # T4_NIEMAND_V1: was hier niemand stellt, braucht keinen Grund
    eingerichtet = STELLEN and art == 'eigen' and t4_eingerichtet(d, k)   # APP_T4_V5: d2 darf in der App stellen (Steller eigen)
    g_ein = t4_gruppe(d, k) if (STELLEN and GRUPPE and art == 'eigen') else []   # GRUPPE_GEN24_V1: eingerichtete Stellwege der Gruppe
    g_ger = t4_geraete(anlage_dir, d) if art == 'eigen' else []   # GERAETE_T4_V1: Geraete-Stellwege mit Steller ha_profil
    if not isinstance(NS, dict):
        g.append('nicht_scharf fehlt (jeder Stellweg muss nicht scharf sein)')
    else:
        offen = [s for s in SW if not (isinstance(NS.get(s), str) and NS[s].strip()) and s not in g_ein and not (eingerichtet and s == STELLWEG_APP)]
        offen = [s for s in offen if s not in g_ger]   # GERAETE_T4_V1: ein Geraete-Stellweg mit Steller ha_profil darf fehlen
        offen = [s for s in offen if s not in niem]
        if offen:
            g.append('nicht_scharf: %d von %d Stellwegen ohne Eintrag mit Grund (%s)' % (len(offen), len(SW), ', '.join(offen)))
    if not SW:
        g.append('Katalog ohne stellwege')
    ohne_r = T4_BERICHTE and eigen_schluessel_lage(d)[0] or umgezogen(data_dir)   # T4_BERICHTE_V1; UMZUG_APP_V1: auch nach dem Rueckweg
    marker, tests = 0, 0
    for w, dirs, files in os.walk(data_dir):
        marker += sum(1 for f in files + dirs if f == 'SCHARF_OK'   # Zweitpruefer e3412d KANN-3: auch als Ordner/Verweis (motor.py: os.path.exists)
                      and not (STELLEN and f in files and abgeleitet_rel(os.path.join(w, f), os.path.join(data_dir, 'kette'))))   # APP_T4_V5: nur fremde Marker
        if os.path.basename(w) == 'stellweg_test' and (files or dirs) and not (ohne_r and t4_berichte(w, files, dirs, data_dir, SW)) and not t4_geraete_tests(w, files, dirs, data_dir, g_ger,   # GERAETE_T4_V1
                                                                                               list(g_ein) + ([STELLWEG_APP] if eingerichtet else [])):   # TEST_EIGEN_V1
            tests += 1
    if marker:
        g.append('%d Marker-Dateien SCHARF_OK unter %s' % (marker, data_dir))
    if tests:
        g.append('Stellweg-Test unter %s vorhanden' % data_dir)
    eingerichtet = eingerichtet or bool(g_ger)   # GERAETE_T4_V1: ein Geraet mit Steller ha_profil erlaubt den Schluessel wie d2 (nach dieser Zeile liest T4 eingerichtet nicht mehr)
    if (os.path.lexists(os.path.join(data_dir, 'motor', '.schluessel')) and not (eingerichtet or g_ein)
            and not ((art == 'eigen' or (UEBERNAHME_APP and art == 'pruefstandort')) and eigen_schluessel_t4(d, data_dir))):   # UEBERNAHME_APP_V1   # EIGEN_SCHLUESSEL_V1: der eigene Schluessel am Standort ohne Rechner   # APP_T4_V3; V5/GRUPPE_GEN24_V1: erlaubt, wenn d2 oder die Gruppe in der App stellen darf
        g.append('Schluessel des Schreibwegs unter %s/motor vorhanden' % data_dir)
    return art, g


def t4_nicht_scharf(d, anlage_dir):
    """T4_NIEMAND_V1: der Eintrag nicht_scharf des Standorts d. Hat die App den Standort selbst uebernommen (Marke uebernommen.json), heisst ein
    fehlender Eintrag {}: so schreibt ihn das Uebernehmen (basis/uebernahme.py), wenn kein Stellweg einen Grund hat, und so liest ihn basis.anlage.
    Sonst der Wert selbst (None, kaputt) -- streng: app_standort.py schreibt ihn immer."""
    if not isinstance(d, dict):
        return None
    if 'nicht_scharf' not in d and t4_art(d) == 'eigen' and os.path.lexists(os.path.join(anlage_dir, UEB_MARKE)):
        return {}
    return d.get('nicht_scharf')


def t4_niemand(anlage_dir, SW):
    """T4_NIEMAND_V1 (Gesamtpruefung P7-A1, 23.12.2026): -> die Stellwege aus SW, die an diesem Standort laut basis.anlage niemand stellt. Das Uebernehmen
    gibt ihnen keinen Grund in nicht_scharf; bis APP_START_V53 startete die App deshalb an keinem fremden Haus. Ein Steller, der sich nicht lesen
    laesst, ist nicht dabei (der Stellweg braucht dann weiter seinen Grund)."""
    out = []
    try:
        os.environ['ANLAGE_DIR'] = anlage_dir
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import anlage as a_
        a_.neu_laden()
        for s_ in SW:
            try:
                if a_.stellweg(s_).get('steller') == 'niemand':
                    out.append(s_)
            except (KeyError, ValueError, TypeError, AttributeError):
                continue
    except Exception:   # noqa: BLE001 -- ohne basis.anlage zaehlt keiner
        return []
    return out


def abgeleitet_rel(pfad, kette):
    """APP_T4_V5 / STELLEN_V1: ist pfad genau eine der abgeleiteten Freigaben im Kettenheim kette (eine einfache Datei, kein Verweis)?"""
    try:
        rel = os.path.relpath(pfad, kette).replace(os.sep, '/')
        if GERAETE_TREIBER and _GERAETE_MARKER.match(rel) and rel not in ABGELEITET_ALLE:   # GERAETE_T4_V1: ein Treiber-Marker eines Geraets
            return rel in geraete_marker_rels(os.path.join(os.path.dirname(kette), 'anlage'), kette) and stat.S_ISREG(os.lstat(pfad).st_mode)
        return rel in ABGELEITET_ALLE and stat.S_ISREG(os.lstat(pfad).st_mode)   # GRUPPE_GEN24_V1: auch die der Gruppe
    except (OSError, ValueError):
        return False


def t4_eingerichtet(d, k):
    """APP_T4_V5: d2 ist im Standort-Text als Stellweg der App eingerichtet -- nicht in nicht_scharf und Steller eigen (Eintrag stellwege.d2,
    sonst die Vorgabe des Katalogs). Die Laufzeit prueft es noch einmal mit basis.anlage.stellweg (STELLEN_V1 (b))."""
    try:
        ns = d.get('nicht_scharf')
        if isinstance(ns, dict) and STELLWEG_APP in ns:
            return False
        sw = d.get('stellwege') if isinstance(d.get('stellwege'), dict) else {}
        st_ = sw[STELLWEG_APP] if STELLWEG_APP in sw else ((k.get('stellwege') or {}).get(STELLWEG_APP) or {}).get('vorgabe')
        return st_ == 'eigen'
    except (AttributeError, TypeError):
        return False


def t4_gruppe(d, k):
    """GRUPPE_GEN24_V1: -> Liste der Stellwege der Gruppe, die im Standort-Text eingerichtet sind -- Adapter GRUPPE_ADAPTER im Katalog, vom Schreibtor
    gekannt (GRUPPE_KENNT), nicht in nicht_scharf, Steller eigen (Eintrag stellwege.<s>, sonst die Vorgabe des Katalogs). Die Laufzeit prueft es je
    Lauf noch einmal mit basis.anlage.stellweg."""
    out = []
    try:
        ns = d.get('nicht_scharf')
        sw = d.get('stellwege') if isinstance(d.get('stellwege'), dict) else {}
        for s_, e_ in sorted((k.get('stellwege') or {}).items()):
            if s_ not in GRUPPE_KENNT or not isinstance(e_, dict) or e_.get('adapter') != GRUPPE_ADAPTER:
                continue
            if isinstance(ns, dict) and s_ in ns:
                continue
            if (sw[s_] if s_ in sw else e_.get('vorgabe')) == 'eigen':
                out.append(s_)
    except (AttributeError, TypeError):
        return []
    return out


def t4_pruefen(anlage_dir, data_dir, cfg=None):
    """-> Liste der Gruende (leer = Start erlaubt); wie V2 aufrufbar (T4-Probe des Referenzstandorts)."""
    return t4_lage(anlage_dir, data_dir, cfg)[1]


def pruefe_basis(anlage_dir):
    """basis.anlage.pruefe() am Standort (nur Bericht, kein Startgrund): -> (n Befunde, erster) oder (None, Fehler)."""
    try:
        os.environ['ANLAGE_DIR'] = anlage_dir
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import anlage as a
        a.neu_laden()
        f = a.pruefe()
        return len(f), (f[0] if f else '')
    except Exception as x:   # noqa: BLE001 -- nur Bericht
        return None, '%s: %s' % (type(x).__name__, str(x)[:160])


# ---------------------------------------------------------------- Standort der App (MERGE_APP_V1, APP_START_V20)
UEBERNAHME_APP = True   # UEBERNAHME_APP_V1 (APP_START_V28). Rueckweg: sed -i 's/^UEBERNAHME_APP = True/UEBERNAHME_APP = False/' start.py
UEB_MARKE = 'uebernommen.json'   # UEBERNAHME_APP_V1: wie motor.py UEB_MARKE (im Standort-Ordner)
MERGE_APP = True   # MERGE_APP_V1 (APP_START_V20). Rueckweg: sed -i 's/^MERGE_APP = True/MERGE_APP = False/' start.py
ANMELDUNG_KETTE = True   # ANMELDUNG_KETTE_V1 (APP_START_V20). Rueckweg: sed -i 's/^ANMELDUNG_KETTE = True/ANMELDUNG_KETTE = False/' start.py (der Planer leitet den Ordner dann aus ANLAGE_DIR ab)
BASIS_DATEI = 'anlage_basis.json'                         # MERGE_APP_V1: die Basis (Kopie der Quelle), wie motor.py BASIS_DATEI
ANLAGE_HEILT = True                                       # ANLAGE_HEILT_V1 (P1-C44): Basis und Overlay nach Stromausfall oder voller Karte aus der Kopie. Rueckweg: False
OVERLAY_DATEI, OVERLAY_FASSUNG = 'anlage_app.json', 'ANLAGE_APP_V1'   # MERGE_APP_V1: wie motor.py (Eigentuemer: der Motor der App)
OVERLAY_MAX = 256 * 1024                                  # MERGE_APP_V1: wie motor.py
STANDORT_LAGE = {'overlay': False, 'angewandt': False, 'grund': None, 'befunde': [], 'md5': None}   # MERGE_APP_V1: Ergebnis des letzten Mischens
STANDORT_LAGE_DATEI = True   # STANDORT_LAGE_V1. Rueckweg: sed -i 's/^STANDORT_LAGE_DATEI = True/STANDORT_LAGE_DATEI = False/' start.py
LAGE_DATEI, LAGE_FASSUNG = 'standort_lage.json', 'STANDORT_LAGE_V1'   # STANDORT_LAGE_V1: im Standort-Ordner, Leser motor.py (wie dort)
_ANLAGE_PRUEF = [None]                                    # MERGE_APP_V1: eigene Instanz von basis/anlage.py (nie die der Laeufe)


def standort_text(d):
    """MERGE_APP_V1: der Text von anlage.json mit Overlay -- derselbe wie motor.py schutz_atomar (ascii, indent 1, sortiert, Zeilenende)."""
    return (json.dumps(d, ensure_ascii=True, indent=1, sort_keys=True) + '\n').encode('ascii')


def standort_stand(ad=None):
    """MERGE_APP_V1: md5 von ANLAGE_DIR/anlage.json (oder None) -- der Schluessel der Rollen-Caches. Wirft nie."""
    try:
        with open(os.path.join(ad or os.path.join(DATA, 'anlage'), 'anlage.json'), 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    except OSError:
        return None


def overlay_lesen_app(ad):
    """MERGE_APP_V1: -> (overlay | None, Grund) wie motor.py overlay_lesen: ('', fehlt) | Grund (Verweis, zu gross, kein JSON, fremde Fassung, Form)."""
    p = os.path.join(ad, OVERLAY_DATEI)
    try:
        if os.path.islink(p):
            return None, '%s ist ein Verweis' % OVERLAY_DATEI
        try:
            st_ = os.stat(p)
        except FileNotFoundError:
            return None, ''
        if not stat.S_ISREG(st_.st_mode) or st_.st_size > OVERLAY_MAX:
            return None, '%s ist keine Datei bis %d Bytes' % (OVERLAY_DATEI, OVERLAY_MAX)
        with open(p, 'rb') as f:
            d = json.loads(f.read(OVERLAY_MAX + 1).decode('utf-8'))
    except Exception as x:   # noqa: BLE001
        return None, '%s unlesbar (%s)' % (OVERLAY_DATEI, type(x).__name__)
    if not isinstance(d, dict) or d.get('fassung') != OVERLAY_FASSUNG:
        return None, '%s: Fassung nicht %s' % (OVERLAY_DATEI, OVERLAY_FASSUNG)
    for k_, t_ in (('dinge_dazu', list), ('stellwege', dict), ('ziele', dict), ('einstellungen', dict)):
        if k_ in d and not isinstance(d[k_], t_):
            return None, '%s: %s hat die falsche Form' % (OVERLAY_DATEI, k_)
    return d, ''


def anlage_heilen(ad):
    """ANLAGE_HEILT_V1 (P1-C44): Basis und Overlay einmal je Start -> heil: eine Kopie daneben (.gut); leer oder halb (Stromausfall, volle Karte): die juengste heile Kopie zurueck,
    beim Overlay auch aus der Sicherung (Stand vor der letzten Aenderung). Ohne das sind nachtraeglich angelegte Geraete weg, oder die App startet nicht mehr. Fehlt die Datei,
    fehlt sie mit Absicht (verworfen). -> [Zeile fuers Log]; wirft nie."""
    def lies(p):
        try:
            with open(p, 'rb') as f:
                b = f.read()
            return b if isinstance(json.loads(b.decode('utf-8')), dict) else None
        except (OSError, ValueError):   # UnicodeDecodeError ist ein ValueError
            return None

    aus = []
    for n in (BASIS_DATEI, OVERLAY_DATEI):
        p, sd = os.path.join(ad, n), os.path.join(ad, 'sicherung_app')
        gut = p + '.gut'
        try:
            if not os.path.lexists(p):
                if os.path.lexists(gut):
                    os.unlink(gut)
                continue
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            b = lies(p)
            if b is not None:
                _bytes_atomar(gut, b)
                continue
            K = [gut] + ([os.path.join(sd, x) for x in os.listdir(sd) if x.startswith('anlage_app_') and x.endswith('.json')] if n == OVERLAY_DATEI and os.path.isdir(sd) else [])
            K = sorted((os.stat(q).st_mtime_ns, q) for q in K if os.path.isfile(q) and lies(q) is not None)
            if K:
                _bytes_atomar(p, lies(K[-1][1]))
                aus.append('Standort: %s war beschaedigt, zurueck aus %s' % (n, os.path.basename(K[-1][1])))
            else:
                aus.append('Standort: %s ist beschaedigt, keine heile Kopie' % n)
        except OSError as x:   # etwa voller Speicher: der Start geht weiter wie bisher
            aus.append('Standort: %s nicht gesichert (%s)' % (n, type(x).__name__))
            try:
                os.unlink(gut + '.neu')
            except OSError:
                pass
    return aus


def daten_ist_basis(ad):
    """MERGE_APP_V1: ist ANLAGE_DIR/anlage.json ein Standort, den nicht das Mischen geschrieben hat (kein Schluessel app_overlay -- merge_app setzt ihn
    nur mit Overlay)? Dann ist er die Basis (der Nutzer hat ihn in /data abgelegt, wie bis 0.17). Unlesbar: nein (die alte Basis bleibt). Wirft nie."""
    try:
        with open(os.path.join(ad, 'anlage.json'), 'rb') as f:
            d = json.loads(f.read().decode('utf-8'))
        return isinstance(d, dict) and 'app_overlay' not in d
    except (OSError, ValueError, UnicodeDecodeError):
        return False


def _bytes_atomar(ziel, b):
    """MERGE_APP_V1: ziel = b (Temp-Datei + os.replace, 644) wie _kopie_atomar -> True, wenn sich etwas geaendert hat."""
    try:
        if open(ziel, 'rb').read() == b:
            return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel + '.neu', 'wb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())   # ANLAGE_HEILT_V1: erst auf der Karte, dann der Name
    os.chmod(ziel + '.neu', 0o644)
    os.replace(ziel + '.neu', ziel)
    return True


def _anlage_pruef():
    """MERGE_APP_V1: eine eigene Instanz von APP/basis/anlage.py (eigener Cache; ordner() setzt mischen auf einen Wegwerf-Ordner)."""
    if _ANLAGE_PRUEF[0] is None:
        import importlib.util
        sp_ = importlib.util.spec_from_file_location('start_pruef_anlage', os.path.join(APP, 'basis', 'anlage.py'))
        m_ = importlib.util.module_from_spec(sp_)
        sp_.loader.exec_module(m_)
        _ANLAGE_PRUEF[0] = m_
    return _ANLAGE_PRUEF[0]


def _pruefe_an(P, d, katalog_pfad):
    """MERGE_APP_V1: pruefe() der Instanz P an einem Standort-dict (Wegwerf-Ordner mit dem Katalog) -> [Befund]"""
    if hasattr(P, 'pruefe_mit'):   # ANLAGE_V23: im Speicher, mit dem Katalog des Standorts
        with open(katalog_pfad, encoding='utf-8') as f:
            return [str(x) for x in P.pruefe_mit(d, kat=json.load(f))]
    td = tempfile.mkdtemp(prefix='standort_pruef_')
    try:
        shutil.copyfile(katalog_pfad, os.path.join(td, 'katalog.json'))
        with open(os.path.join(td, 'anlage.json'), 'w', encoding='ascii') as f:
            json.dump(d, f, ensure_ascii=True)
        P.ordner = lambda: td
        P.neu_laden()
        return [str(x) for x in P.pruefe()]
    finally:
        P.neu_laden()
        shutil.rmtree(td, ignore_errors=True)


def standort_mischen(ad, ohne_overlay=None):
    """MERGE_APP_V1: anlage.json = merge_app(Basis, Overlay) bzw. Byte fuer Byte die Basis (ohne Overlay, oder fail-safe mit Grund). ohne_overlay: ein
    Grund, das Overlay jetzt nicht anzuwenden (T4). -> Zeile fuers Log; Ergebnis in STANDORT_LAGE. Wirft nur, wenn die Basis fehlt."""
    pb, pa = os.path.join(ad, BASIS_DATEI), os.path.join(ad, 'anlage.json')
    roh = open(pb, 'rb').read()
    L = {'overlay': False, 'angewandt': False, 'grund': None, 'befunde': [], 'md5': None}
    ov, g = overlay_lesen_app(ad)
    L['overlay'] = ov is not None or bool(g)
    text, grund = roh, g or ohne_overlay
    if ov is not None and not ohne_overlay:
        try:
            P = _anlage_pruef()
            if not hasattr(P, 'merge_app'):
                raise ValueError('basis/anlage.py ohne merge_app (ANLAGE_V23)')
            basis = json.loads(roh.decode('utf-8'))
            with open(os.path.join(ad, OVERLAY_DATEI), 'rb') as f:   # ANLAGE_V23: die Bytes der Datei (md5 in app_overlay = md5 der Datei)
                ovb = f.read(OVERLAY_MAX + 1)
            with open(os.path.join(ad, 'katalog.json'), encoding='utf-8') as f:
                kat_ = json.load(f)
            merged, bef = P.merge_app(basis, ovb, kat=kat_) if hasattr(P, 'pruefe_mit') else P.merge_app(basis, ov)
            kp = os.path.join(ad, 'katalog.json')
            vorher = set(_pruefe_an(P, basis, kp))
            neu = [x for x in _pruefe_an(P, merged, kp) if x not in vorher]
            L['befunde'] = [str(x) for x in bef][:20]
            if neu:
                grund = 'neuer Befund am Standort mit Overlay: %s' % '; '.join(neu[:3])[:300]
            else:
                text, grund = standort_text(merged), None
                L['angewandt'] = True
        except Exception as x:   # noqa: BLE001 -- fail-safe: die Basis
            grund = 'Mischen gescheitert (%s: %s)' % (type(x).__name__, str(x)[:160])
    try:
        L['md5'] = hashlib.md5(open(os.path.join(ad, OVERLAY_DATEI), 'rb').read()).hexdigest()[:8] if L['overlay'] else None
    except OSError:
        L['md5'] = None
    L['grund'] = grund
    _bytes_atomar(pa, text)
    STANDORT_LAGE.clear()
    STANDORT_LAGE.update(L)
    if STANDORT_LAGE_DATEI:   # STANDORT_LAGE_V1: der Fehlerkanal fuer den Motor -- nur mit Overlay, sonst keine Datei
        lage_schreiben(ad, L)
    if not L['overlay']:
        return 'Standort: ohne Overlay der Oberflaeche -- anlage.json = Basis'
    if L['angewandt']:
        return 'Standort: Overlay der Oberflaeche (%s) angewandt%s' % (L['md5'], (' -- merge_app: %s' % '; '.join(L['befunde'][:3])) if L['befunde'] else '')
    return 'Standort: Overlay der Oberflaeche (%s) NICHT angewandt -- %s; anlage.json = Basis, das Overlay bleibt liegen' % (L['md5'], grund)


def lage_schreiben(ad, L):
    """STANDORT_LAGE_V1: ANLAGE_DIR/standort_lage.json = das Ergebnis des Mischens (nur mit Overlay; ohne Overlay weg). Wirft nie (Grund ins Log)."""
    p = os.path.join(ad, LAGE_DATEI)
    try:
        if not L.get('overlay'):
            if os.path.lexists(p):
                os.remove(p)
            return
        d = {'fassung': LAGE_FASSUNG, 'overlay': True, 'angewandt': bool(L.get('angewandt')), 'grund': L.get('grund') or None,
             'md5': L.get('md5'), 'stand': jetzt_iso()}
        if os.path.islink(p) or os.path.isdir(p):
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
        _bytes_atomar(p, (json.dumps(d, ensure_ascii=True, sort_keys=True) + '\n').encode('ascii'))
    except Exception as x:   # noqa: BLE001
        log('Standort: %s nicht geschrieben (%s: %s)' % (LAGE_DATEI, type(x).__name__, str(x)[:120]))


# ---------------------------------------------------------------- Vorbereitung
def optionen():
    p = os.environ.get('ES_OPTIONEN') or os.path.join(DATA, 'options.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _kopie_atomar(quelle, ziel):
    """DEWO_V1: ziel = quelle (Temp-Datei + os.replace, 644). -> True, wenn sich etwas geaendert hat."""
    neu = open(quelle, 'rb').read()
    try:
        if open(ziel, 'rb').read() == neu:
            return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel + '.neu', 'wb') as f:
        f.write(neu)
    os.chmod(ziel + '.neu', 0o644)
    os.replace(ziel + '.neu', ziel)
    return True


PRUEF_SELBST = os.path.join(DATA, 'pruefstandort_selbst')   # PRUEF_SELBST_V1: der Pruefstandort in /data kam von der App (nicht aus einer Sicherung)


def pruef_selbst(ad, zb, ueb):
    """PRUEF_SELBST_V1 (P7-B3): gibt es gar keinen Standort, geht die App von selbst in den Pruefstandort (nur Attrappen, schaltet nie), statt den
    Start zu verweigern. Nur an einem wirklich leeren Haus: liegt noch etwas von einem Standort (uebernommen, Einstellungen der App, gemischte
    Fassung) ohne seine Basis, ist das ein Schaden -- dann weiter VERWEIGERT. Bei spaeteren Starts bleibt die selbst geschriebene Attrappe aktuell
    (sie folgt dem Katalog), bis ein Standort uebernommen ist. -> bool. Wirft nie."""
    if ueb or os.path.isfile(os.path.join(KONFIG, 'anlage.json')):
        return False
    if os.path.isfile(zb):
        if not os.path.isfile(PRUEF_SELBST):
            return False
        try:
            with open(zb, 'rb') as f:
                return t4_art(json.loads(f.read().decode('utf-8'))) == 'pruefstandort'
        except (OSError, ValueError, UnicodeDecodeError, AttributeError):
            return False
    return not any(os.path.lexists(os.path.join(ad, n)) for n in (UEB_MARKE, OVERLAY_DATEI, 'anlage.json'))


UMZUG_APP = True   # UMZUG_APP_V1 (25.12.2026, Paket 53). Rueckweg: sed -i 's/^UMZUG_APP = True/UMZUG_APP = False/' start.py
UMZUG_DIR, UMZUG_DATEI, UMZUG_FASSUNG = 'umzug', 'umzug.json', 'UMZUG_V1'   # im Konfigurationsordner; umzug.json {"fassung", "kennung"}
UMZUG_ERLEDIGT = os.path.join(DATA, 'umzug_erledigt.json')   # je Kennung einmal (der Konfigurationsordner ist nur lesbar)
UMZUG_ZUGANG = ('evcc', 'tibber', 'schreiber')
UMZUG_MAX = 4 * 1024 * 1024
UMZUG_LAGE = {'offen': False}   # ein Umzug dieses Starts blieb stecken: die App legt keinen neuen Schluessel an


def umgezogen(data_dir):
    """War dieses Haus schon einmal in die App umgezogen? Dann liegen nach dem Rueckweg Berichte ihrer Schalt-Tests da, auch zu Stellwegen, die der Rechner nicht
    eingerichtet hat -- sie duerfen den Start nicht verweigern (ein Bericht gibt nichts frei)."""
    return UMZUG_APP and T4_BERICHTE and os.path.isfile(os.path.join(data_dir, os.path.basename(UMZUG_ERLEDIGT)))


def _umzug_lies(o, name):
    """-> Bytes der Datei im Ordner umzug oder None (fehlt). Verweis, Ordner oder zu gross: ValueError."""
    p = os.path.join(o, name)
    try:
        st_ = os.lstat(p)
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(st_.st_mode) or st_.st_size > UMZUG_MAX:
        raise ValueError('%s ist keine brauchbare Datei' % name)
    with open(p, 'rb') as f:
        return f.read()


def _umzug_ablegen(ziel, b, modus):
    """b atomar nach ziel, Rechte vor dem Inhalt."""
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    try:
        os.unlink(ziel + '.neu')
    except FileNotFoundError:
        pass
    fd = os.open(ziel + '.neu', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.fchmod(fd, modus)
    with os.fdopen(fd, 'wb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.replace(ziel + '.neu', ziel)


def umzug_erben(ad):
    """UMZUG_APP_V1: ein Standort mit eigenem Rechner zieht ganz in die App. Der Rechner legt anlage.json, .motor_schluessel, evcc.json, tibber.json und
    schreiber.json aus dem Konfigurationsordner in dessen Unterordner umzug und schreibt umzug.json dazu. Die App uebernimmt sie beim naechsten Start
    einmal je Kennung: den Standort als Basis (die Aenderungen der Oberflaeche bleiben darueber), denselben Schluessel als eigenen, die Zugaenge unter
    DATA/zugang. Danach ist sie ein Haus ohne Rechner. Erst alles pruefen, dann schreiben; ein Befund laesst alles liegen, wie es ist: der Start geht
    mit dem bisherigen Standort und Schluessel weiter, die Zugaenge fehlen, bis das Werkzeug zurueckschiebt (es prueft dasselbe vorher). Liegt oben noch ein Zeichen des Rechners, geschieht nichts (Rueckweg: die Dateien zurueck nach oben, App neu starten).
    -> Zeilen fuers Protokoll, nie ein Wert. Wirft nie."""
    UMZUG_LAGE['offen'] = False
    z = _umzug_erben(ad)
    UMZUG_LAGE['offen'] = any(x.startswith('UMZUG FEHL') for x in z)
    return z


def _umzug_erben(ad):
    o = os.path.join(KONFIG, UMZUG_DIR)
    try:
        if not UMZUG_APP or not os.path.lexists(os.path.join(o, UMZUG_DATEI)):
            return []
        if os.path.islink(o) or any(os.path.lexists(os.path.join(KONFIG, n_)) for n_ in ('anlage.json', 'rechner.json', '.motor_schluessel')):
            return ['UMZUG wartet: im Konfigurationsordner liegen noch Dateien des Rechners -- er gilt weiter']
        m = json.loads(_umzug_lies(o, UMZUG_DATEI).decode('ascii'))
        ken = m.get('kennung') if isinstance(m, dict) and m.get('fassung') == UMZUG_FASSUNG else None
        if not isinstance(ken, str) or not re.fullmatch(r'[A-Za-z0-9_-]{4,40}', ken):
            return ['UMZUG FEHL: umzug.json hat nicht die erwartete Form -- nichts uebernommen']
        try:
            with open(UMZUG_ERLEDIGT, encoding='ascii') as f:
                if json.load(f).get('kennung') == ken:
                    return []
        except (OSError, ValueError, AttributeError):
            pass
        b = _umzug_lies(o, 'anlage.json')
        d = json.loads(b.decode('utf-8')) if b is not None else None
        if not isinstance(d, dict) or t4_art(d) != 'eigen' or 'app_overlay' in d or d.get('entwurf'):
            return ['UMZUG FEHL: kein eigener Standort im Ordner umzug -- nichts uebernommen']
        if os.path.lexists(os.path.join(o, 'rechner.json')):   # dort stellt der Rechner noch Geraete selbst: nie zwei Schreiber
            return ['UMZUG FEHL: rechner.json im Ordner umzug, der Rechner stellt noch -- nichts uebernommen']
        s = _umzug_lies(o, '.motor_schluessel')
        if s is None or not SCHLUESSEL_FORM.match(s):
            return ['UMZUG FEHL: kein brauchbarer Schluessel im Ordner umzug -- nichts uebernommen']
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import zugang_app as Z_
        zug = {}
        for n_ in UMZUG_ZUGANG:
            if os.path.lexists(os.path.join(KONFIG, Z_.DATEIEN[n_])):   # oben geht vor: bleibt dort
                continue
            zb_ = _umzug_lies(o, Z_.DATEIEN[n_])
            if zb_ is None:
                continue
            zug[n_], g_ = Z_.pruefe(n_, json.loads(zb_.decode('ascii')))
            if g_:
                return ['UMZUG FEHL: Zugang %s nicht brauchbar -- nichts uebernommen' % n_]
        zd = Z_.ordner(DATA)
        if os.path.lexists(zd) and not Z_.ordner_ok(DATA):
            return ['UMZUG FEHL: Ordner der Zugaenge unter /data ist kein Ordner -- nichts uebernommen']
        for n_, w_ in sorted(zug.items()):
            ok_, g_ = Z_.schreiben(KONFIG, DATA, n_, w_)
            if not ok_:
                return ['UMZUG FEHL: Zugang %s nicht abgelegt -- der naechste Start versucht es wieder' % n_]
        _umzug_ablegen(os.path.join(DATA, 'motor', EIGEN_SCHLUESSEL_DATEI), s, 0o600)
        _umzug_ablegen(os.path.join(ad, UEB_MARKE), (json.dumps({'fassung': 'UEBERNAHME_APP_V1', 'von': 'Umzug vom Rechner', 'um': jetzt_iso()}) + '\n').encode('ascii'), 0o644)
        for n_ in ((BASIS_DATEI,) if MERGE_APP else ()) + ('anlage.json',):   # beide: ohne Overlay gilt sonst die liegende anlage.json als Basis (daten_ist_basis)
            _umzug_ablegen(os.path.join(ad, n_), b, 0o644)
        _umzug_ablegen(UMZUG_ERLEDIGT, (json.dumps({'fassung': UMZUG_FASSUNG, 'kennung': ken, 'um': jetzt_iso()}) + '\n').encode('ascii'), 0o644)
        return ['UMZUG OK %s: Standort, Schluessel und Zugaenge (%s) gehoeren jetzt der App' % (ken, ', '.join(sorted(zug)) or 'keine')]
    except Exception as x:   # noqa: BLE001 -- der Start geht wie sonst weiter
        return ['UMZUG FEHL (%s) -- der naechste Start versucht es wieder' % type(x).__name__]


def standort(o, ad):
    """DEWO_V1: /data/anlage vorbereiten. -> None (weiter) oder Grund (VERWEIGERT). Der Katalog ist Teil der App (dieselbe Datei wie der Motor
    sie kennt) und wird bei jedem Start aktuell gehalten; der Standort (anlage.json) gehoert dem Nutzer -- mit der Option pruefstandort
    ist er der Pruefstandort der App und wird dann ebenfalls aktuell gehalten (die Attrappe folgt dem Katalog: jeder Stellweg nicht scharf).
    EIGEN_STANDORT_V1: ohne die Option kommt er aus dem Konfigurationsordner der App (KONFIG/anlage.json, dazu KONFIG/waechter_namen.json),
    sonst bleibt der in /data; ohne beides von selbst der Pruefstandort (pruef_selbst), an einem beschaedigten Standort VERWEIGERT."""
    for x_ in anlage_heilen(ad) if MERGE_APP and ANLAGE_HEILT else []:   # ANLAGE_HEILT_V1
        log(x_)
    zb = os.path.join(ad, BASIS_DATEI if MERGE_APP else 'anlage.json')   # MERGE_APP_V1: die Quelle wird die Basis; anlage.json = merge_app(Basis, Overlay)
    if MERGE_APP and o.get('pruefstandort') is not True and not os.path.isfile(os.path.join(KONFIG, 'anlage.json')) and daten_ist_basis(ad):
        _kopie_atomar(os.path.join(ad, 'anlage.json'), zb)   # MERGE_APP_V1: ohne Konfigurationsordner ist ein Standort in /data ohne app_overlay die Basis (wie V19)
    ueb_ = UEBERNAHME_APP and os.path.lexists(os.path.join(ad, UEB_MARKE)) and os.path.isfile(zb) and not os.path.isfile(os.path.join(KONFIG, 'anlage.json'))
    if o.get('pruefstandort') is True and ueb_:   # UEBERNAHME_APP_V1: ein uebernommener Standort hat Vorrang vor der Option
        log('Standort: uebernommen (Marke %s) -- die Option pruefstandort ueberschreibt ihn nicht (Rueckweg: Uebernahme verwerfen)' % UEB_MARKE)
        o['pruefstandort'] = False   # fuer den ganzen Lauf: Planer, Kern und Schreiber sehen einen eigenen Standort (die Art sagt t4_art)
    elif o.get('pruefstandort') is True:
        if _kopie_atomar(os.path.join(APP, 'pruefstandort_attrappe', 'anlage.json'), zb):
            log('Pruefstandort der App nach %s geschrieben (Option pruefstandort)' % ad)
        _bytes_atomar(PRUEF_SELBST, b'1')
    elif pruef_selbst(ad, zb, ueb_):   # PRUEF_SELBST_V1
        if _kopie_atomar(os.path.join(APP, 'pruefstandort_attrappe', 'anlage.json'), zb):
            log('Noch kein Standort: die App startet mit ihrem Pruefstandort (Attrappen, sie schaltet nichts). Weiter in Home Assistant: '
                'DEWO Energiesteuerung einrichten und uebernehmen')
        _bytes_atomar(PRUEF_SELBST, b'1')
        o['pruefstandort'] = True   # nur fuer diesen Lauf, wie mit der Option
    else:
        if os.path.isfile(os.path.join(KONFIG, 'anlage.json')):
            if _kopie_atomar(os.path.join(KONFIG, 'anlage.json'), zb):
                log('Standort aus dem Konfigurationsordner der App nach %s geschrieben' % ad)
            else:
                log('Standort aus dem Konfigurationsordner der App: unveraendert')
        if os.path.isfile(os.path.join(KONFIG, 'waechter_namen.json')):
            if _kopie_atomar(os.path.join(KONFIG, 'waechter_namen.json'), os.path.join(DATA, 'motor', 'waechter_namen.json')):
                log('Standort-Tabelle des Waechters aus dem Konfigurationsordner der App geschrieben')
        if not os.path.isfile(zb):
            return ('kein Standort unter %s -- anlage.json in den Konfigurationsordner der App legen (in der App %s) oder Option '
                    'pruefstandort: true' % (ad, KONFIG))
    if _kopie_atomar(os.path.join(APP, 'anlage', 'katalog.json'), os.path.join(ad, 'katalog.json')):
        log('Katalog der App nach %s geschrieben' % ad)
    if MERGE_APP:   # MERGE_APP_V1: nach dem Katalog (pruefe() liest ihn)
        log(standort_mischen(ad))
    return None


def env_schreiben(tk):
    p = os.path.join(DATA, '.wp_env')
    fd = os.open(p + '.neu', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        f.write('HASS_URL=%s/core\n' % SUP)
        f.write('HASS_' + 'TOKEN=' + tk + '\n')
    os.chmod(p + '.neu', 0o600)
    os.replace(p + '.neu', p)


def basis_verweis():
    """DEWO_V1: der Motor laedt ~/basis (prueft ~/basis/anlage.py) -- in der App ist das der Code der App, nie eine Kopie."""
    z, q = os.path.join(DATA, 'basis'), os.path.join(APP, 'basis')
    if os.path.islink(z) and os.readlink(z) == q:
        return
    if os.path.islink(z) or os.path.isfile(z):
        os.remove(z)
    elif os.path.isdir(z):
        shutil.rmtree(z)
    os.symlink(q, z)
    log('~/basis verweist auf den Code der App')


def motor_json():
    """/data/motor/motor.json: fehlende Schluessel aus der Vorgabe der App, vorhandene bleiben (/data ist die Wahrheit). -> port"""
    z = os.path.join(DATA, 'motor', 'motor.json')
    v = json.load(open(os.path.join(APP, 'vorgabe', 'motor.json'), encoding='utf-8'))
    try:
        d = json.load(open(z, encoding='utf-8'))
        if not isinstance(d, dict):
            raise ValueError('kein Objekt')
        alt = True
    except (OSError, ValueError):
        d, alt = {}, False
    neu = sorted(k for k in v if k not in d)
    if neu or not alt:
        for k in neu:
            d[k] = v[k]
        os.makedirs(os.path.dirname(z), exist_ok=True)
        with open(z + '.neu', 'w', encoding='ascii') as f:
            f.write(json.dumps(d, ensure_ascii=True, indent=1, sort_keys=True) + '\n')
        os.replace(z + '.neu', z)
        log('motor.json %s (Schluessel aus der Vorgabe der App: %s)' % ('ergaenzt' if alt else 'angelegt', ', '.join(neu)))
    try:
        return int(d.get('port', PORT_VORGABE))
    except (ValueError, TypeError):
        return PORT_VORGABE


def messung_b3(ziele):
    """B3: je Ziel host:port (Option lan_probe, mehrere mit Komma) ein TCP-Connect -- nichts gesendet."""
    if not ziele:
        log('MESSUNG B3 aus (Option lan_probe leer)')
        return
    for i, ziel in enumerate(z.strip() for z in ziele.split(',') if z.strip()):
        try:
            h, p = ziel.rsplit(':', 1)
            p = int(p)
        except ValueError:
            log('MESSUNG B3 Ziel %d ungueltig (erwartet host:port)' % (i + 1))
            continue
        t0 = time.time()
        try:
            with socket.create_connection((h, p), timeout=3):
                log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: verbunden (%.0f ms)' % (i + 1, (time.time() - t0) * 1000))
        except socket.timeout:
            log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: Zeitablauf 3 s' % (i + 1))
        except OSError as x:
            log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: %s' % (i + 1, type(x).__name__))


def http_json(url, daten=None, tk=None, zeit=10):
    kopf = {'Content-Type': 'application/json'}
    if tk:
        kopf['Authorization'] = 'Bearer ' + tk
    req = urllib.request.Request(url, data=None if daten is None else json.dumps(daten).encode(), headers=kopf, method='GET' if daten is None else 'POST')
    with _OHNE_PROXY.open(req, timeout=zeit) as r:   # OHNE_UMWEG_V1 (V4): Supervisor und Motor -- ohne Proxy, ohne Umleitung
        return r.status, json.loads(r.read().decode('utf-8') or '{}')


def discovery(tk, port, version):
    host = socket.gethostname()
    cfg = {'host': host, 'port': port, 'schnittstelle': 1, 'version': version, 'app': VERSION}
    mit = ''
    if EIGEN_SCHLUESSEL and EIGEN_LAGE.get('an'):   # EIGEN_SCHLUESSEL_V1: nur der eigene Schluessel (Standort ohne Rechner), nie der des Rechners
        try:
            with open(os.path.join(DATA, 'motor', EIGEN_SCHLUESSEL_DATEI), 'rb') as f:
                b = f.read(200)
            if SCHLUESSEL_FORM.match(b):
                cfg['schluessel'] = b.decode('ascii').strip()
                mit = ' . mit dem Schluessel des Schreibwegs'
        except OSError:
            mit = ' . ohne Schluessel (eigener nicht lesbar)'
    if not tk:
        log('DISCOVERY nicht gesendet: kein Token der App')
        return
    try:
        code, d = http_json(SUP + '/discovery', {'service': SERVICE, 'config': cfg}, tk)
        log('DISCOVERY gesendet: host %s port %d%s -> HTTP %s %s' % (host, port, mit, code, (d.get('result') if isinstance(d, dict) else '?')))
    except urllib.error.HTTPError as x:
        log('DISCOVERY abgelehnt: HTTP %s' % x.code)
    except Exception as x:   # noqa: BLE001
        log('DISCOVERY fehlgeschlagen: %s' % type(x).__name__)


OPTIONEN_STANDARD = {'pruefstandort': False, 'discovery': True, 'lan_probe': '', 'stuetze_von': ''}   # OPTIONEN_AUFGERAEUMT_V1


def optionen_aufraeumen(tk):
    """OPTIONEN_AUFGERAEUMT_V1: Home Assistant zeigt im Reiter "Konfiguration" jede gespeicherte Option als Schalter, auch wenn sie nur den Standard
    wiederholt (aus frueheren Fassungen). Solche Eintraege nimmt die App heraus; alles Abweichende bleibt. Gelesen wird beim Supervisor selbst
    (nicht options.json), damit nichts Neueres ueberschrieben wird. Am laufenden Betrieb aendert sich nichts: ohne Eintrag gilt derselbe Wert."""
    if not tk:
        return
    try:
        code, d = http_json(SUP + '/addons/self/info', tk=tk)
        o = d['data']['options']
        weg = sorted(k for k, v in OPTIONEN_STANDARD.items() if k in o and o[k] == v and type(o[k]) is type(v))
        if not weg:
            return
        code, d = http_json(SUP + '/addons/self/options', {'options': {k: v for k, v in o.items() if k not in weg}}, tk)
        log('OPTIONEN aufgeraeumt (%s stand auf dem Standard) -> HTTP %s' % (', '.join(weg), code))
    except Exception as x:   # noqa: BLE001 -- nur Kosmetik, nie ein Grund zum Halten
        log('OPTIONEN nicht aufgeraeumt: %s' % type(x).__name__)


HINFUEHREN = True   # HINFUEHREN_V1 (Betreiber 20.12.: Reihenfolge App/Integration egal, die App fuehrt hin): laeuft die Integration nicht, legt die App in HA
# EINE Meldung mit dem Link zur Integration (HACS) an und nimmt sie weg, sobald sie laeuft. Nur mit Option discovery an (aus: in HA aendert sich nichts);
# nur wenn HA sicher antwortet (/api/config ohne energiesteuerung) -- im Zweifel nichts. Rueckweg: HINFUEHREN = False.
HINF_ID = 'dewo_integration_fehlt'
HINF_TAKT_S = 300
HINF_LINK = 'https://my.home-assistant.io/redirect/hacs_repository/?owner=danielaussieb&repository=dewo&category=integration'
HINF_TITEL = 'DEWO Energiesteuerung: Integration einrichten'
HINF_TEXT = ('Die App l\u00e4uft. F\u00fcr die Seite \u201eStrom + W\u00e4rme\u201c und die Einrichtung braucht Home Assistant noch die Integration.\n\n'
             '1. [Integration im Marketplace \u00f6ffnen](%s) \u2192 Herunterladen \u2192 Home Assistant neu starten.\n'
             '2. Einstellungen \u2192 Ger\u00e4te & Dienste: \u201eEnergiesteuerung gefunden\u201c best\u00e4tigen.\n\n'
             'Diese Meldung verschwindet von selbst, sobald die Integration l\u00e4uft.' % HINF_LINK)


def integration_laeuft(tk):
    """HINFUEHREN_V1: True/False aus der Liste der geladenen Integrationen von HA (GET /core/api/config, components); None, wenn HA nicht sicher antwortet."""
    try:
        code, d = http_json(SUP + '/core/api/config', tk=tk, zeit=10)
    except Exception:   # noqa: BLE001
        return None
    k = d.get('components') if code == 200 and isinstance(d, dict) else None
    return (SERVICE in k) if isinstance(k, list) and k else None


def hinfuehren(tk, stopp, takt_s=None):
    """HINFUEHREN_V1: je HINF_TAKT_S fragen; fehlt die Integration -> einmal die Meldung (feste notification_id: nie zwei; nach einer Luecke von HA neu, ein Neustart
    loescht sie), laeuft sie -> Meldung weg, Ende.
    Wirft nie; schreibt in HA nur diese eine Meldung."""
    gezeigt = None
    while not stopp.is_set():
        lage = integration_laeuft(tk)
        try:
            if lage is False and not gezeigt:
                http_json(SUP + '/core/api/services/persistent_notification/create', {'notification_id': HINF_ID, 'title': HINF_TITEL, 'message': HINF_TEXT}, tk)
                gezeigt = True
                log('HINFUEHREN Integration laeuft nicht -- Meldung mit Link zur Integration in Home Assistant angelegt')
            elif lage is True:
                http_json(SUP + '/core/api/services/persistent_notification/dismiss', {'notification_id': HINF_ID}, tk)
                log('HINFUEHREN Integration laeuft%s' % (' -- Meldung weg' if gezeigt else ''))
                return
            elif lage is None:   # HA antwortet nicht (z. B. Neustart nach Schritt 2): die Meldung kann weg sein -> beim naechsten "fehlt" neu
                gezeigt = None
        except Exception as x:   # noqa: BLE001
            log('HINFUEHREN Meldung nicht gesetzt: %s' % type(x).__name__)
        stopp.wait(takt_s or HINF_TAKT_S)


def motor_umgebung(ad, evcc=False):
    """DEWO_V1: die Umgebung des Motors -- HOME=/data, Code der App im PYTHONPATH, ohne_cron/ vorn im PATH, kein Token in der Umgebung.
    EVCC_MOTOR_V1: evcc=True (nur der Motor selbst, nie der Waechter) -> EVCC_URL aus evcc.json (evcc_lage, wie das Lesetor), sonst keines."""
    env = dict(os.environ, HOME=DATA, ANLAGE_DIR=ad, PYTHONPATH=APP, PYTHONDONTWRITEBYTECODE='1', MOTOR_STELLER_HOME=KETTE,   # STELLEN_V1 (MARKER_V1)
               PATH=os.path.join(APP, OHNE_CRON) + os.pathsep + (os.environ.get('PATH') or '/usr/local/bin:/usr/bin:/bin'))
    for k in ('SUPERVISOR_TOKEN', 'HASSIO_TOKEN', 'HASS_URL', 'HASS_TOKEN'):   # der Motor liest den Zugang nur aus ~/.wp_env der App (basis/zugang.py: die
        env.pop(k, None)                                     # Umgebung gewinnt -- ein HASS_* von aussen haette Vorrang vor der Datei)
    env['ES_ABLAGE'] = LT_ABLAGE   # APP_QUELLEN_V1 (basis/ha.py): Motor und Waechter lesen HA direkt -- was die App selbst holt (Boersenpreis, eigene Prognose), steht nur in dieser Ablage
    if EVCC_MOTOR:   # EVCC_MOTOR_V1: eine Quelle -- ein EVCC_URL aus der Umgebung der App faellt weg (der Motor liest die Umgebung vor ~/.wp_env)
        env.pop('EVCC_URL', None)
        u_ = evcc_lage()[0] if evcc else None
        if u_:
            env['EVCC_URL'] = u_
    return env


# ---------------------------------------------------------------- Waechter (WAECHTER_TAKT_V1)
def waechter_verweis():
    """/data/motor/waechter.py -> Code der App. Der Waechter findet seine Standort-Tabelle neben dem Pfad, mit dem er gestartet wird
    (abspath, nicht realpath), und laedt basis aus dem Ordner darueber (/data/basis -> Code der App) -- wie ~/motor/ auf dem Rechner."""
    z, q = os.path.join(DATA, 'motor', 'waechter.py'), os.path.join(APP, 'motor', 'waechter.py')
    if os.path.islink(z) and os.readlink(z) == q:
        return z
    if os.path.lexists(z):
        os.remove(z)
    os.symlink(q, z)
    return z


def waechter_lauf(env):
    """ein Lauf wie der Takt des Rechners -> (rc, letzte Zeile). Ausgabe nach /data/motor/lauf/waechter.log (ueberschrieben)."""
    lp = os.path.join(DATA, 'motor', 'lauf', 'waechter.log')
    os.makedirs(os.path.dirname(lp), exist_ok=True)
    p_ = prot()   # PROTOKOLL_V1 (TEE_V1)
    lid = lauf_id('waechter') if p_ is not None else '-'
    t0 = time.time()
    with open(lp, 'w', encoding='utf-8') as f:
        if p_ is None:
            try:
                rc = subprocess.run([PY, '-B', os.path.join(DATA, 'motor', 'waechter.py'), '--cron'], env=env, cwd=DATA, stdout=f,
                                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=WAECHTER_ZEIT_S).returncode
            except subprocess.TimeoutExpired:
                rc = 'Zeit %d s' % WAECHTER_ZEIT_S
        else:
            p_.marke('waechter', 'LAUF %s start --cron' % lid, lid)
            r_fd, w_fd = os.pipe()
            try:
                k_ = subprocess.Popen([PY, '-B', os.path.join(DATA, 'motor', 'waechter.py'), '--cron'], env=env, cwd=DATA, stdout=w_fd,
                                      stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            except BaseException:
                os.close(r_fd)
                raise
            finally:
                os.close(w_fd)
            tee = _Tee(r_fd, f, 'waechter', lid)
            try:
                rc = k_.wait(timeout=WAECHTER_ZEIT_S)
            except subprocess.TimeoutExpired:
                k_.kill()
                k_.wait()
                rc = 'Zeit %d s' % WAECHTER_ZEIT_S
            tee.ende()
            p_.marke('waechter', 'LAUF %s ende rc=%s dauer=%.1f' % (lid, str(rc).replace(' ', '_'), time.time() - t0), lid)
    try:
        z = [x for x in open(lp, encoding='utf-8', errors='replace').read().splitlines() if x.strip()]
    except OSError:
        z = []
    return rc, (z[-1][:200] if z else '-')


def waechter_vorbereiten(s):
    """WAECHTER_MELDET_APP_V1: vor JEDEM Lauf. s = der Schatten (oder None). -> (Zusatz der Umgebung oder None = kein Lauf, meldet, Grund).
    Frei: Eintrag 'waechter' in der Schreiber-Datei bis Lauf-Ende, Marker, ZUSTAND_URL = Schreibtor. Nicht frei: Eintrag und Marker weg, keine
    ZUSTAND_URL; liegt danach noch ein gueltiger Marker, kein Lauf (nie zwei Schreiber). Wirft nie."""
    meldet, grund = False, 'ohne Schatten (Option stuetze_von leer oder Schatten aus) meldet der Waechter nie'
    try:
        if not WAECHTER_MELDET:
            grund = 'WAECHTER_MELDET aus (start.py) -- der Waechter rechnet nur'
        elif s is not None:
            meldet, grund = s.waechter_frei()
        if meldet:
            if not schreiber_neben(WAECHTER, WAECHTER_ZEIT_S + LESER_BIS_PLUS_S):
                raise OSError('Schreiber-Datei')
            waechter_marker_setzen()
            if not waechter_marker_gilt((WAECHTER_MARKER_FASSUNG,)):
                raise OSError('Marker gilt nicht')
            return {'ZUSTAND_URL': 'http://127.0.0.1:%d' % SCHREIBTOR_PORT}, True, None
    except Exception as x:   # noqa: BLE001 -- fail-safe: dann rechnet der Lauf nur
        meldet, grund = False, 'Marker oder Schreiber-Datei nicht geschrieben (%s: %s) -- der Lauf rechnet nur' % (type(x).__name__, str(x)[:60])
    schreiber_neben(WAECHTER, None)
    if not waechter_marker_weg():
        return None, False, '%s laesst sich nicht entfernen -- kein Lauf (nie zwei Schreiber); %s' % (WAECHTER_MARKER, grund)
    return {}, False, grund


def waechter_ein_lauf(env, s, warum, erster):
    """WAECHTER_MELDET_APP_V1: ein Lauf des Waechters mit Vorbereitung, Lauf, Aufraeumen (Eintrag und Marker weg) und Vermerk. Wirft nie."""
    try:
        zusatz, meldet, grund = waechter_vorbereiten(s)
        if zusatz is None:
            log('WAECHTER kein Lauf: %s' % grund)
            if s is not None:
                s.waechter_vermerk(warum, None, 0.0, False, grund)
            return
        env_ = dict(env)
        env_.pop('ZUSTAND_URL', None)   # nie aus der Umgebung der App geerbt: ZUSTAND_URL nur in einem Lauf, der meldet
        env_['ES_IN_APP'] = '1'   # MARKER_APP_V2: waechter.py ab V5 schreibt in der App nur mit Marker V2 und ZUSTAND_URL
        env_.update(zusatz)
        t0 = time.time()
        try:
            rc, z = waechter_lauf(env_)
        finally:
            if meldet:
                schreiber_neben(WAECHTER, None)
                waechter_marker_weg()
        if erster or rc != 0 or ' FEHL' in z or meldet != _WAECHTER_ZULETZT[0]:
            log('WAECHTER rc %s . %s . %s' % (rc, z, 'meldet aus der App' if meldet else 'rechnet nur (%s)' % (grund or '-')[:160]))
        _WAECHTER_ZULETZT[0] = meldet
        if s is not None:
            s.waechter_vermerk(warum, rc, time.time() - t0, meldet, grund)
    except Exception as x:   # noqa: BLE001 -- nie aus dem Faden
        log('WAECHTER Lauf gescheitert (%s)' % type(x).__name__)


_WAECHTER_ZULETZT = [None]   # WAECHTER_MELDET_APP_V1: meldete der letzte Lauf? (ins Protokoll nur bei einem Wechsel)


def waechter_antritt_faellig(s, seit, um, jetzt, n):
    """WAECHTER_ANTRITT_V1: der Lauf beim Start rechnet nur, weil der Code noch nicht abgeglichen ist. Ist die Lage danach frei, meldet der Waechter
    gleich, nicht erst im naechsten Takt (gemessen 21.12.: 3 min spaeter als die acht anderen Schreiber). Nur bis zum ersten Lauf, der meldet, und
    nur in den ersten WAECHTER_ANTRITT_S nach dem Start; gefragt wird je WAECHTER_ANTRITT_ALLE_S, gelaufen (n) hoechstens WAECHTER_ANTRITT_MAX mal."""
    return bool(WAECHTER_ANTRITT and n < WAECHTER_ANTRITT_MAX and s is not None and not _WAECHTER_ZULETZT[0] and 0 <= jetzt - seit < WAECHTER_ANTRITT_S and jetzt - um >= WAECHTER_ANTRITT_ALLE_S)


def waechter_takt(stopp, env, kind, sch=None):
    """einmal beim Start, dann zu den Minuten WAECHTER_VERSATZ, +WAECHTER_TAKT_MIN, ... (1-59/5); ins Protokoll nur der erste Lauf und Fehler.
    V13 WAECHTER_MELDET_APP_V1: sch = Liste mit dem Schatten (wird nach dem Start des Fadens gefuellt); vor jedem Lauf waechter_vorbereiten."""
    erster, letzte = True, None
    seit = um = time.time()
    antritte = 0
    waechter_marker_weg()   # V13: nie ein Marker aus einem frueheren Lauf (Absturz, Rueckweg)
    while not stopp.is_set() and kind.poll() is None:
        jetzt = time.time()
        m = int(jetzt // 60)
        if erster or (time.localtime(jetzt).tm_min % WAECHTER_TAKT_MIN == WAECHTER_VERSATZ and m != letzte):
            letzte = m
            waechter_ein_lauf(env, sch[0] if sch else None, 'Start' if erster else 'Takt', erster)
            erster, um = False, time.time()
        elif waechter_antritt_faellig(sch[0] if sch else None, seit, um, jetzt, antritte):
            um = time.time()
            if sch[0].waechter_frei()[0]:
                antritte += 1
                waechter_ein_lauf(env, sch[0], 'Antritt', False)
        stopp.wait(5)


# ---------------------------------------------------------------- Schatten (KETTE_SCHATTEN_V1, APP_T4_V4)
KETTE = os.path.join(DATA, 'kette')                     # HOME der Planungs-Skripte (Kettenheim)
KETTE_STATUS = os.path.join(DATA, 'kette_status.json')  # Status je Lauf (das Lesetor liefert ihn als Datei kette_status aus)
KETTE_PLAN = os.path.join(DATA, 'kette_plan.json')      # PLAN_EIGEN_V1: Kopie des letzten Plans, den die App SELBST gerechnet hat (Auskunft verteiler_plan)
KETTE_SAAT = os.path.join(DATA, 'kette_saat.json')      # PLAN_EIGEN_V1: Namen der Saat-Dateien aus der Stuetze (nie ein eigener Plan)
TOR_MIN_ZUGANG = 32                                     # das Lesetor startet mit einem kuerzeren Zugang nicht (rc 2)
KETTE_STAND = os.path.join(DATA, 'kette_stuetze.json')  # was die Stuetze geliefert hat (ausserhalb des Kettenheims: nie von dort ueberschreibbar)
LT_ABLAGE = os.path.join(DATA, 'lesetor', 'ablage')
TOR_PORT = int(os.environ.get('ES_TOR_PORT') or 8771)
AUSKUNFT_PORT = int(os.environ.get('ES_AUSKUNFT_PORT') or 8772)
AUSKUNFT_BIND = os.environ.get('ES_AUSKUNFT_BIND') or '0.0.0.0'
# KETTE_SCHATTEN_V2: (Name, Fenster ab, bis (Minute % 15, bis ausschliesslich), Zeitlimit s, Log, Modus des Logs, Optionen des Interpreters, Argumente)
# -- Reihenfolge, Argumente und Log-Modus wie takt.py schritte() (zeitreihe, waermefelder, verteiler); zeitstrahl wie V4.
# PLAN_FRIST_V1 (Paket 54): der Plan darf bis 150 s rechnen (frueher 90, zu knapp fuer Home Assistant Green und Raspberry Pi 4). Waehrend er rechnet, haelt die Kette
# die Sperre, und kein Geraet wird nachgestellt; jeder Auftrag an ein Geraet gilt 300 s. 150 s Plan + Warten auf die naechste Minute + Lauf des Treibers bleiben darunter.
# Dieselbe Zahl bekommt der Planer als ES_PLAN_FRIST_S und teilt sich die Zeit selbst ein (vt_01 plan_frist).
KETTE_SCHRITTE = (('zeitreihe', 7, 8, 40, 'zeitreihe/cron.log', 'a', (), ('--cron',)),
                  ('waermefelder', 7, 9, 25, 'waermefelder.log', 'w', ('-u',), ('--publish', '--kette')),
                  ('verteiler', 7, 9, 150, 'verteiler/cron.log', 'a', (), ('--apply', '--cron')),
                  ('zeitstrahl', 9, 12, 60, 'zeitstrahl.log', 'a', (), ('--apply', '--cron')))
KETTE_PLATZ_S = 0.3
KETTE_GANZ_S = 190   # PLAN_FRIST_V1: kette_ganz haelt die Sperre am Stueck, dazwischen stellt niemand; so lange darf sie das (der Plan bekommt, was die Schritte davor uebrig lassen)


def kette_ganz_grenze(schritt, vorbei_s):
    """PLAN_FRIST_V1, rein: der Schritt mit seinem Zeitlimit in einer Kette am Stueck, die seit vorbei_s laeuft -- zusammen hoechstens KETTE_GANZ_S (und 5 s)."""
    rest = KETTE_GANZ_S - vorbei_s
    z = {'verteiler': max(60, rest - 15), 'zeitstrahl': max(20, rest)}.get(schritt[0], schritt[3])
    return schritt[:3] + (int(min(schritt[3], z)),) + schritt[4:]


ZULIEFERER = ('zeitreihe', 'waermefelder')   # KETTE_SCHATTEN_V2: laufen nur, wenn die Stuetze BEIDE als code liefert
KETTE_ZL_ABLAGE = os.path.join(DATA, 'kette_zulieferer_ablage.json')   # ABLAGE_WEG_V1: eids, die die Zulieferer im Lesetor abgelegt haben
EID_ABLAGE = re.compile(r'^[a-z_]+\.[a-z0-9_]+\Z')
EIGEN_ABLAGE = re.compile(r'^sensor\.(es_[a-z0-9_]+|pv_faktor_7_tage)\Z')   # EIGEN_ABLAGE_V1 (22.12.2026, Zweitpruefer Paket 43): was die App selbst ins Lesetor legt
                     # (Preisvorhersage, Boersenpreis, eigene PV-Prognose, PV-Faktor, evcc) -- aus eigenen Faeden, auch mitten in einem Lauf des Kerns. Das ist keine
                     # Ablage des Kerns und keine eines Zulieferers: sonst sperrte grundlast den Kern bis zum Neustart, und nach modell war die Vorhersage weg.
ROLLEN_ZULIEFERER = ('aus.zeitreihe_plan_48h', 'aus.waermeplan_48h')   # ABLAGE_WEG_V2: die Rollen, unter denen die Zulieferer ablegen (schatten_rest)
_ROLLEN_CODE = 'import json, sys\nfrom basis import anlage\nprint(json.dumps([anlage.ent(k) for k in sys.argv[1:]]))\n'
_LESER_ROLLEN_CODE = ('import json, sys\nfrom basis import anlage\nout = {}\nfor k in sys.argv[1:]:\n    try:\n        out[k] = anlage.ent(k)\n'
                      '    except Exception:\n        out[k] = None\nprint(json.dumps(out))\n')   # LESER_V1: eine Rolle, die am Standort fehlt, ist None

_ZEIT_PROBE = float(os.environ.get('ES_KETTE_ZEIT_S') or 0)   # nur Proben: ein kuerzeres Zeitlimit fuer alle Schritte
if _ZEIT_PROBE > 0:
    KETTE_SCHRITTE = tuple(s_[:3] + (_ZEIT_PROBE,) + s_[4:] for s_ in KETTE_SCHRITTE)
STUETZE_ZEIT_S = 15
STUETZE_ABRUF_S = float(os.environ.get('ES_STUETZE_ABRUF_S') or 30)      # FRIST_V1: Gesamtfrist je Abruf (ES_: nur Proben)
STUETZE_ABGLEICH_S = float(os.environ.get('ES_STUETZE_ABGLEICH_S') or 120)   # FRIST_V1: Gesamtfrist je Abgleich
TOR_NEUSTART_S = 10
TOR_PAUSE_MAX_S = 600   # Startfehler des Lesetors (rc 2): Pause waechst x3 bis hierher, nie ein Neustart im Sekundentakt
STUETZE_DATEI_MAX = 5 * 1024 * 1024
STUETZE_SUMME_MAX = 40 * 1024 * 1024
STUETZE_N_MAX = 400   # wie der Motor (STUETZE_V1)
STUETZE_LISTE_MAX = 2 * 1024 * 1024
HEIM_MAX_MB = 500                                       # Kettenheim groesser -> kein Lauf (die Platte des Geraets fuellt sich nicht still)
LOG_MAX_B, LOG_REST_B = 1024 * 1024, 256 * 1024
ARTEN = ('code', 'wert', 'saat', 'marke')
NIE_TEIL = {'SCHARF_OK', 'Z4_OK', '__pycache__'}   # Marker: T4 zaehlt sie unter /data (Start-Hindernis der App) -- die Stuetze liefert keine
AUSLASSEN_TEIL = {'stellweg_test'}   # Berichte der Stellweg-Tests: T4 verweigert den Start, wenn unter /data einer liegt -> nie abgelegt, nur gezaehlt
NIE_OBEN = {'anlage', 'kette_status.json', 'kern'}   # anlage/ = Verweis auf den Standort der App (/data/anlage) -- nie aus der Stuetze
NIE_WORT_S = re.compile(r'token|secret|passw|cred|schluessel|key', re.I)   # wie die Verbote des Motors (STUETZE_V1)
# wortgleich aus motor/motor.py STUETZE_V1 (MOTOR_V9): Marker als ANFANG jedes Glieds, feste Dateien, Spiegel-Muster
STUETZE_MARKER_NEIN = ('SCHARF_OK', 'Z4_OK')
STUETZE_FEST_NEIN = ('motor/not_aus.json', 'motor/scharf.json', 'motor/staende.json', 'motor/motor.json', 'motor/stuetze.json')
STUETZE_SPIEGEL_NEIN = re.compile(r'(^|/)(\.[^/]*|wp|archiv|influx\w*|haos_out|__pycache__|node_modules)(/|$)|\.(log|gz|tgz|pkl|sqlite|db|bak\w*)$'
                                  r'|\.bak_|\.vor_|token|secret|passw|cred', re.I)
PFAD_ZEICHEN = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.+-]{0,127}\Z')
HOST_NAME = re.compile(r'^(?=.{1,253}\Z)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z')
PRIVAT = [ipaddress.IPv4Network((a_ << 24 | b_ << 16, p_)) for a_, b_, p_ in ((10, 0, 8), (172, 16, 12), (192, 168, 16))]   # RFC 1918 (ohne Adress-Text)
MD5_LEER = hashlib.md5(b'').hexdigest()
class _KeinUmweg(urllib.request.HTTPRedirectHandler):
    """OHNE_UMWEG_V1: eine Umleitung (301/302/303/307/308) wird nie befolgt -- sie ist ein Fehler (kein Lauf, Grund im Status)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, 'Umleitung nicht erlaubt', headers, fp)


_OHNE_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}), _KeinUmweg)   # nie ueber einen Proxy, nie einer Umleitung nach

# ---------------------------------------------------------------- V6 (Vertrag S9R Abschnitt 2)
KETTE_NUTZER = True   # KETTE_NUTZER_V1: Planungs-Skripte unter dem Nutzer kette. Rueckweg: sed -i 's/^KETTE_NUTZER = True/KETTE_NUTZER = False/' start.py
NORM_APP = True   # NORM_APP_V1 (20.12.2026, doku BAU_2026-12-70): Norm-Entities im Lesetor. Rueckweg: sed -i 's/^NORM_APP = True/NORM_APP = False/' start.py
ZUGANG_FD = True      # ZUGANG_FD_V1: Zugang des Lesetors ueber eine Pipe. Rueckweg: sed -i 's/^ZUGANG_FD = True/ZUGANG_FD = False/' start.py
EVCC_APP = True       # EVCC_APP_V2: evcc.json -> Lesetor --evcc. Rueckweg: sed -i 's/^EVCC_APP = True/EVCC_APP = False/' start.py
EVCC_MOTOR = True     # EVCC_MOTOR_V1: evcc.json -> EVCC_URL des Motors. Rueckweg: sed -i 's/^EVCC_MOTOR = True/EVCC_MOTOR = False/' start.py
GERAETE_APP = False   # GERAETE_APP_V1, GERAETE_AUS_V1: in 0.14.0 aus (kein Weg zurueck nach einem Abschalten in der App); an erst mit Stellweg-Test in der App
STAENDE_KONFIG = 'staende.json'                                # GERAETE_APP_V1: im Konfigurationsordner (vom Betreiber oder BLOCK_C2 einmal abgelegt)
STAENDE_MOTOR = os.path.join(DATA, 'motor', 'staende.json')    # GERAETE_APP_V1: hier liest und lernt der Motor der App (HOME=/data)
STAENDE_MAX = 262144                                           # GERAETE_APP_V1: Bytes
FELDER_REL = 'motor/lauf/gen24_felder.json'                    # GERAETE_APP_V1: schreibt gen24_config_poll im Kettenheim (HOME des Nutzers)
FELDER_MOTOR = os.path.join(DATA, 'motor', 'lauf', 'gen24_felder.json')   # GERAETE_APP_V1: dort liest der Motor
TEST_MOTOR = os.path.join(DATA, 'motor', 'lauf', 'test_lauf.json')   # TEST_LAEUFT_V1: die Schalt-Tests, die der Motor startet (nur gelesen)
SELBST_MOTOR = os.path.join(DATA, 'motor', 'lauf', 'selbsttest.json')     # GERAETE_APP_V1: Ergebnis des Motors (nur gelesen)
GERAETE_LAGE = {'an': None, 'grund': 'noch nicht bestimmt'}   # GERAETE_APP_V1: Entscheidung beim Start (Auskunft)
NUTZER_NAME = os.environ.get('ES_KETTE_NUTZER') or 'kette'   # Dockerfile: adduser -D -H -s /sbin/nologin -u 1000 kette (ES_: nur Proben)
EVCC_PORT = int(os.environ.get('ES_EVCC_PORT') or 7070)       # der Verteiler fragt evcc unter dem Host aus HASS_URL, Port 7070 (vt_03)
EVCC_DATEI = os.path.join(DATA, 'lesetor', 'evcc.json')       # EVCC_DATEI_V1: die URL fuer das Tor (0600 root), ausserhalb des Kettenheims
EVCC_URL = re.compile(r'^http://([A-Za-z0-9.-]{1,253})(?::([0-9]{1,5}))?\Z')
_O_HEIM = os.O_NOFOLLOW | os.O_CLOEXEC | getattr(os, 'O_NONBLOCK', 0)
STELLEN = True   # STELLEN_V1 (APP_START_V7): der Zusatzakku kann in der App gestellt werden. Rueckweg: sed -i 's/^STELLEN = True/STELLEN = False/' start.py
SCHLUESSEL_APP = True   # SCHLUESSEL_APP_V1 (APP_START_V8). Rueckweg: sed -i 's/^SCHLUESSEL_APP = True/SCHLUESSEL_APP = False/' start.py
SCHLUESSEL_FORM = re.compile(rb'^[0-9a-f]{64}\n\Z')   # SCHLUESSEL_APP_V1: wie schluessel_anlegen.py FORM
EIGEN_SCHLUESSEL = True   # EIGEN_SCHLUESSEL_V1 (APP_START_V21). Rueckweg: sed -i 's/^EIGEN_SCHLUESSEL = True/EIGEN_SCHLUESSEL = False/' start.py
EIGEN_SCHLUESSEL_DATEI = 'eigen.schluessel'   # EIGEN_SCHLUESSEL_V1: unter DATA/motor, 0600; *.schluessel steht in backup_exclude
EIGEN_LAGE = {'an': False}   # EIGEN_SCHLUESSEL_V1: der Schluessel dieses Starts ist der eigene der App (Discovery gibt ihn an die Integration)
STELLWEG_APP = 'd2'                                     # STELLEN_V1: der eine Stellweg, den die App stellen kann (das Schreibtor kennt nur seine Glieder)
MANAGER_APP = 'ecoflow_ost_manager'                     # STELLEN_V1: sein Manager (Code der Stuetze, Kettenheim)
ABGELEITET = ('treiber/d2/SCHARF_OK', 'ecoflow_ost_manager/SCHARF_OK', 'ecoflow_ost_manager/VERTEILER_OK',   # STELLEN_V1: die Freigaben, die
              'ecoflow_ost_manager/LADEGRENZE_OK', 'ecoflow_ost_manager/LIVE_OK')   # der Manager liest (LEISTUNG_OK ist eine Marke der Stuetze)
SCHREIBTOR_PORT = int(os.environ.get('ES_SCHREIBTOR_PORT') or 8773)
SCHREIBTOR_DIR = os.path.join(DATA, 'schreibtor')        # STELLEN_V1: root 0700 -- scharf-Datei und Fehlerkanal des Tors, nie im Kettenheim
SCHREIBTOR_SCHARF = os.path.join(SCHREIBTOR_DIR, 'scharf.json')
STELLWEGE_DATEI = os.path.join(DATA, 'stellwege.json')  # STELLEN_V1: Auskunft APP_STELLWEGE_V1 (Lesetor --datei stellwege)
SCHARF_BIS_S = 120.0                                    # STELLEN_V1: bis der scharf-Datei (<= schreibtor.BIS_MAX_S 1800); jeder Lauf erneuert sie
MARKER_ZEIT_S = 5.0                                     # STELLEN_V1: Zeitlimit der Auskunft (d)
MANAGER_ZEIT_S = 55                                     # STELLEN_V1: wie flock -w 55 auf dem Rechner
MANAGER_WARTE_S = float(os.environ.get('ES_MANAGER_WARTE_S') or 50)   # STELLEN_V1: so lange wartet ein Manager-Lauf auf die Sperre (ES_: nur Proben)
MANAGER_SEKUNDE = 5                                     # STELLEN_V1: der Manager laeuft in Sekunde 5 der Minute (der Motor rechnet bei 0..2)
MANAGER_ARGUMENTE = {'cron': ('--scharf', '--cron'), 'live': ('--scharf', '--cron', '--live'),   # STELLEN_V1: = ~/motor/takte.txt des Rechners
                     'live_nach_cron': ('--scharf', '--live')}   # ZP_V1 (SOLL-3): in der Minute des 15-min-Laufs laeuft Live gleich danach -- ohne --cron
# schlaeft der Manager nicht 40 s (TAKT_V1 wartet dort nur auf den 15-min-Lauf, den die App schon nacheinander faehrt); einziger Unterschied: Ausgabe ins Log
MQTT_NEU_S = 600                                        # STELLEN_V1: der Zugang des Brokers wird hoechstens alle 10 min neu gefragt
_PROBE_CODE = ('import json, sys\nout = {}\na = sys.argv[1:]\nfor i in range(0, len(a) - 1, 2):\n    n, p = a[i], a[i + 1]\n    try:\n'
               '        b = open(p, "rb").read(1 << 16)\n        out[n] = ("evcc-URL" if b"\\x00--evcc\\x00" in b"\\x00" + b else "ohne evcc-URL") if n == "cmdline_tor" else "lesbar"\n'
               '    except Exception as x:\n        out[n] = type(x).__name__\nprint(json.dumps(out))\n')


GRUPPE = True   # GRUPPE_GEN24_V1 (APP_START_V9): die Gen24-Gruppe kann in der App gestellt werden. Rueckweg: sed -i 's/^GRUPPE = True/GRUPPE = False/' start.py
GRUPPE_ADAPTER = 'hausakku'                              # GRUPPE_GEN24_V1: Gruppe = die eingerichteten Stellwege mit diesem Adapter (Katalog) ...
GRUPPE_KENNT = ('hausakku', 'ladeziel')                  # ... soweit das Schreibtor ihre Felder kennt (schreibtor.GEN24_FELDER); jeder andere stellt nie
GRUPPE_ABGELEITET = {'hausakku': ('treiber/hausakku/SCHARF_OK', 'byd_manager/SCHARF_OK', 'byd_manager/VIERTEL_OK', 'byd_manager/AUTO_DECKEL_OK',
                                  'byd_manager/ENTLADE_OK', 'byd_manager/HAUS5_OK', 'byd_manager/VERTEILER_OK', 'byd_manager/NETZLADEN_OK'),
                     'ladeziel': ('treiber/ladeziel/SCHARF_OK', 'deckel_politik/Z4_OK')}   # GRUPPE_GEN24_V1: Marker und Teil-Freigaben (Chronik P4 F3)
ABGELEITET_ALLE = ABGELEITET + (tuple(r for s_ in GRUPPE_KENNT for r in GRUPPE_ABGELEITET[s_]) if GRUPPE else ())
# GRUPPE_GEN24_V1: Lauf -> (Skript, braucht ('gruppe' = einer der Gruppe scharf), Argumente, Zeitlimit s, Log, flock vor dem Interpreter, MQTT)
GRUPPE_JOBS = {'byd': ('byd_manager', ('hausakku',), ('--scharf', '--cron'), 180, 'byd_manager/cron.log', False, True),
               'deckel': ('deckel_manager', ('ladeziel',), ('--cron',), 170, 'deckel_manager/cron.log', False, True),
               'wecker': ('auto_wecker', ('hausakku',), ('--cron',), 250, 'auto_wecker/cron.log', False, True),
               'poll_byd': ('byd_fronius_poll', 'gruppe', ('--apply',), 150, 'byd_poll.log', True, False),
               'poll_config': ('gen24_config_poll', 'gruppe', ('--apply',), 150, 'gen24_poll.log', True, False),
               'poll_backup': ('gen24_backup_set', 'gruppe', ('--read',), 150, 'deckel_manager/backup_read.log', True, False)}
GRUPPE_CODE = ('byd_manager.py', 'deckel_manager.py', 'auto_wecker.py', 'gen24_soc_set.py', 'gen24_backup_set.py', 'gen24_config_poll.py',
               'byd_fronius_poll.py', 'basis/gen24.py')   # GRUPPE_GEN24_V1: ohne diese Dateien aus der Stuetze stellt die Gruppe nicht
GRUPPE_SKRIPT_RE = re.compile(r'(?:^|[/\s])(?:byd_manager|deckel_manager|auto_wecker|gen24_soc_set|gen24_backup_set|gen24_config_poll|byd_fronius_poll)\.py\b')
GRUPPE_ZUSTAENDE = ('deckel_politik/state.json', 'deckel_manager/state.json', 'byd_manager/gen24_original.json', 'byd_manager/tou_letzt.json',
                    'byd_manager/schreibfehler.json')   # GRUPPE_GEN24_V1: einmal ueber die Stuetze beim ersten scharfen Lauf (Chronik P4 F2)
GRUPPE_UEBERNAHME = os.path.join(DATA, 'gruppe_uebernahme.json')   # GRUPPE_GEN24_V1: ausserhalb des Kettenheims (nie von dort ueberschreibbar)
GRUPPE_ORIGINAL = 'byd_manager/gen24_original.json'      # GRUPPE_GEN24_V1: Save-once -- byd_manager laeuft nie ohne sie (er legte sie sonst frisch an)
GEN24_KONFIG = 'gen24.json'                              # GRUPPE_GEN24_V1: im Konfigurationsordner der App (0600), wie evcc.json
GEN24_USER = re.compile(r'^[A-Za-z0-9_.-]{1,40}\Z')
GEN24_HOST = re.compile(r'^([A-Za-z0-9.-]{1,200})(?::([0-9]{1,5}))?\Z')   # ZP S5: wie schreibtor._GEN24_HOST (200), sonst Tor rc 2
GRUPPE_BIS_PLUS_S = 30                                   # GRUPPE_GEN24_V1: scharf-Datei bis = Zeitlimit des Laufs + 30 s (<= 1800)
TAKTE_ZEIT_S = 5.0                                       # GRUPPE_GEN24_V1: Zeitlimit GET /api/v1/takte des Rechners
_GEN24_PROBE = [None]                                    # GRUPPE_GEN24_V1: Ergebnis der Probe als Nutzer an gen24.json (PermissionError = verschlossen)


# ---------------------------------------------------------------- V10 KERN_SCHATTEN_V1 (Auftrag BAU_2026-12-46 N3 und N5)
KERN = True   # KERN_SCHATTEN_V1 (APP_START_V10): modell, lernen, grundlast rechnen in der App im Schatten. Rueckweg: sed -i 's/^KERN = True/KERN = False/' start.py
KERN_REL = 'kern'                                        # Kernheim = Unterordner des Kettenheims, HOME der drei Skripte; nie aus der Stuetze (NIE_OBEN)
KERN_CODE = ('modell.py', 'lernen.py', 'grundlast.py', 'basis/reihen.py')   # ohne diese Dateien aus der Stuetze (stuetze_bilden V6) laeuft der Kern nicht
# Lauf -> (Skript, Argumente wie ~/motor/takte.txt des Rechners, Zeitlimit s, Log, (Stunde, Minute) oder None = jede Minute). Der Rechner rechnet
# modell 09:25 und lernen 02:40; die App je 16 min spaeter und ausserhalb der Fenster der Kette (Minute % 15 = 11).
KERN_JOBS = {'modell': ('modell', ('--cron',), 300, 'kern/modell/cron.log', (9, 41)),
             'lernen': ('lernen', ('--nacht', '--cron'), 300, 'kern/lernen/cron.log', (2, 56)),
             'mitapp': ('basis/mitapp', ('--cron', '--sek', '40'), 140, 'kern/modell/mitapp.log', (10, 11)),   # MIT_APP_V1
             'grundlast': ('grundlast', ('--cron',), 40, 'kern/grundlast/cron.log', None)}
MITAPP = True   # MIT_APP_V1 (26.12.2026): was der Strom mit der App gekostet haette, fuer Haeuser, in denen sie nur zeigt. Rueckweg: sed -i 's/^MITAPP = True/MITAPP = False/' start.py
MITAPP_REL = 'modell/mitapp.json'   # MITAPP_NACH_V1: ein Tag braucht am kleinen Rechner bis zu 20 Plaetze (je 40 s im Viertel): solange Tage offen sind, laeuft er auf jedem bis Mitternacht, sonst kaeme er nie nach
KERN_FENSTER_MIN = 30                                    # so lange nach der Soll-Minute wird ein Tageslauf noch nachgeholt (einmal je Tag)
# ZEITBUDGET_V1 (Nacharbeit Zweitpruefer, MUSS 1 und 2): der Kern laeuft im Faden des Stellers unter der einen Sperre -- er darf dem Steller keine
# Takt-Minute nehmen. grundlast endet mit Reserve vor Sekunde KERN_GL_ENDE_S IHRER Minute (sonst faellt sie aus, nie der Steller); ein Tageslauf
# startet nur in Minute % 15 == KERN_SLOT bis Sekunde KERN_START_BIS_S und endet KERN_SLOT_ENDE_S vor dem naechsten Viertel: nach der Kette
# (Minute 7 bis 9), vor byd (% 15 == 0) und d2-cron (% 15 == 1); in die Minuten 12 bis 14 fallen nur Minutenlaeufe. Im schlechtesten Fall
# fehlen dem Zusatzakku drei Minuten-Laeufe (--live), dem Wecker drei Minuten und die Anmeldeprobe der Minute 13, zweimal am Tag (mitapp: siehe MITAPP_REL); laeuft der
# Kern unter 50 s, fehlt nichts. Die Reserve von 60 s traegt die Nacharbeit (SIGTERM-Gnade, Reste beenden, ein Neustart des Lesetors): die Takte
# alle 5 und 15 Minuten fallen dadurch nicht aus -- haengt das Lesetor beim Neustart, kann byd zur Minute 0 sich verspaeten.
# grundlast laeuft nicht in den Minuten der Kette (% 15 in 7..9): die Sperre gehoert dort dem Planer.
KERN_SLOT, KERN_START_BIS_S, KERN_SLOT_ENDE_S, KERN_GNADE_S = 11, 25, 60, 10
KERN_GL_ENDE_S, KERN_GL_MIN_S = 50, 8
KERN_MAX_MB = 400                                        # KERN_GRENZE_V1: das Kernheim zaehlt NICHT zur Grenze des Kettenheims (sonst stoppte ein grosses Paket die Kette); eigene Grenze -> nur der Kern ruht
KERN_MB = [0.0]                                          # zuletzt gemessene Groesse des Kernheims (heim_pruefen, je Lauf der Kette)
KERN_WARTE_S = 20.0                                      # so lange wartet ein Tageslauf auf die Sperre (sonst der naechste Slot im Fenster); grundlast wartet nie
KERN_ORDNER = ('tmp', 'modell', 'lernen', 'grundlast', 'motor/lauf/mitschnitt')
KERN_VERWEISE = (('verteiler', '../verteiler'), ('verteiler.py', '../verteiler.py'), ('wp_laeufe', '../wp_laeufe'), ('basis', '../basis'),
                 ('anlage', os.path.join(DATA, 'anlage')))   # nur lesend gebraucht; ob der Kern dort schreibt, prueft kern_aussen nach jedem Tageslauf
KERN_MS = KERN_REL + '/motor/lauf/mitschnitt'            # Mitschnitt des Kerns: je eigenem Tag ein Verweis auf den Mitschnitt der App, dazu die Vorfuellung
MS_APP = os.path.join(DATA, 'motor', 'lauf', 'mitschnitt')
MS_TAGE = 60                                             # wie motor/mitschnitt.py: aeltere Tage fallen
KERN_PAKET = 'kern_paket.tar'                            # im Konfigurationsordner der App (werkzeug/kern_paket.py --bauen auf dem Rechner)
LERNT_SELBST = True   # LERNT_SELBST_V1: ohne Rechner und ohne Kern-Paket beginnt der Kern leer. Rueckweg: sed -i 's/^LERNT_SELBST = True/LERNT_SELBST = False/' start.py
APP_STARTS_TAGE, APP_STARTS_MAX = 14, 100                # APP_START_LERN_V1: modell laeuft taeglich und sammelt selbst; das Journal haelt je nach Haus einen Tag bis Wochen
KERN_ERSTER_VERSUCHE = 3                                 # LERNT_SELBST_V1: so viele Slots versucht die App den ersten Lauf von modell, dann erst wieder der Tageslauf
KERN_VERMERK = os.path.join(DATA, 'kern_paket.json')     # KERN_PAKET_VERMERK_V1, ausserhalb des Kettenheims; Ruecksetzweg: ruecksetzen.json
KERN_STATUS = os.path.join(DATA, 'kern_status.json')     # Auskunft kern_status (KERN_STATUS_V1)
KERN_AUSSEN_NEBEN = re.compile(r'verteiler/(?:lern_ausnahmen\.json|\.lern_ausnahmen\.json\.[^/]+\.neu)\Z|treiber/(?:waechter\.json(?:\.neu)?|sperre_[^/]+\.lock|prozess_[^/]+\.lock|[^/]+/(?:prozess\.lock|test\.json|\.test\.json\.[^/]+\.tmp))\Z')
                                                         # KERN_AUSSEN_V2: was der Motor und seine Schalt-Tests im Kettenheim nebenher schreiben (ohne die eine Sperre) -- nie ein Werk des Kerns
LERN_VERSUCHE = 3   # LERN_AUSNAHME_V1: so viele Slots versucht die App es je Aenderung, dann erst wieder der Tageslauf
LERN_AUSNAHMEN = 'verteiler/lern_ausnahmen.json'         # LERN_AUSNAHME_V1: schreibt der Motor (POST /api/v1/lernen), liest modell.py
KERN_MERKER = os.path.join(DATA, 'kern_ablage.json')     # Stand der Ablage des Lesetors vor einem Tageslauf (Rest nach einem Absturz)
KERN_KOPIEN = (('kern_parameter', 'kern/modell/parameter.json'), ('kern_lernen', 'kern/modell/lernen.json'),
               ('kern_grundlast', 'kern/grundlast/schatten.json'))   # Auskunft-Name -> Datei im Kernheim (Kopie nach /data/<Name>.json)
KERN_KOPIE_MAX = 2 * 1024 * 1024
PAKET_FASSUNG = 'KERN_PAKET_V1'                          # dieselben Regeln wie werkzeug/kern_paket.py (manifest_pruefen, paket_lesen)
PAKET_GLIED_MAX, PAKET_SUMME_MAX, PAKET_N_MAX, PAKET_MANIFEST_MAX, PAKET_ALT_MAX_S = 8 * 1048576, 200 * 1048576, 4000, 2 * 1048576, 36 * 3600
PAKET_PFAD_M = re.compile(r'mitschnitt/(20[0-9]{6})/([a-z_]+\.[a-z0-9_]+)\.jsonl\.gz\Z')
PAKET_PFAD_S = re.compile(r'saat/(modell|lernen)/([a-z0-9_]{1,60}\.(?:csv|json|txt))\Z')
TAG_RE = re.compile(r'20[0-9]{6}\Z')
RUECKSETZEN = 'ruecksetzen.json'                         # RUECKSETZEN_V1 im Konfigurationsordner: {"fassung", "kennung", "was": [...]}
RUECKSETZEN_ERLEDIGT = os.path.join(DATA, 'ruecksetzen_erledigt.json')   # je kennung einmal (der Konfigurationsordner ist nur lesbar)
RUECKSETZEN_WAS = ('kern_paket', 'gruppe_uebernahme')
RUECKSETZEN_KENNUNG = re.compile(r'^[A-Za-z0-9_-]{1,40}\Z')
NETZLADEN_REL = 'byd_manager/NETZLADEN_OK'               # NETZLADEN_BEDINGT_V1: nur mit dem Baustein netzladen des Standorts abgeleitet
PROBE_MINUTE, PROBE_ZEIT_S = 13, 20.0                    # ANMELDEPROBE_V1: Minute % 15 (kein Takt der Gruppe ausser dem Wecker), Zeitlimit


# ---------------------------------------------------------------- V11 LESER_V1 (Auftrag BAU_2026-12-47 A2, Vertrag SCHNITT_47 Abschnitte 1, 3, 3a-3c)
LESER = True   # LESER_V1 (APP_START_V11): die Laeufe der Leser in der App. Rueckweg: sed -i 's/^LESER = True/LESER = False/' start.py
SCHREIBER_KONFIG = 'schreiber.json'                      # LESER_V1: Schalter im Konfigurationsordner {"fassung": "SCHREIBER_V1", "an": [...]}
SCHREIBER_FASSUNG = 'SCHREIBER_V1'
SCHREIBER_NAMEN = ('kaelte_voraus', 'tibber', 'poll_guard', 'deckel_zeuge', 'wp_laeufe', 'zeitstrahl', 'verteiler', 'modell', 'waechter')   # LESER_V1: SCHNITT_47 3c; V12: + verteiler (die Kette), modell (der Kern), SCHNITT_48; V13: + waechter, SCHNITT_49
TIBBER_KONFIG = 'tibber.json'                            # LESER_V1: {"token": "..."} (0600 root) -- nur als TIBBER_TOKEN in die Umgebung des Tibber-Laufs
TIBBER_TOKEN_FORM = re.compile(r'^[!#-\[\]-~]{20,200}\Z')   # LESER_V1 (3c): ASCII 33..126 ohne Anfuehrungszeichen (34) und Backslash (92)
KONFIG_DATEI_MAX = 4096
SCHREIBTOR_SCHREIBER = os.path.join(SCHREIBTOR_DIR, 'schreiber.json')   # LESER_V1: Schreiber-Datei des Schreibtors (--schreiber-datei), nur waehrend eines Laufs
SCHREIBER_STATUS = os.path.join(DATA, 'schreiber.json')  # LESER_V1: Auskunft APP_SCHREIBER_V1 (Lesetor --datei schreiber)
# TAKT_WORT_V1 (Zweitpruefer e5412d SOLL 4): EINE Wort-Regel fuer 'dieser Takt startet dieses Skript' -- woertlich wie rest_wiederkehr.py und
# werkzeug/leser_uebergabe.py auf dem Rechner: davor Zeilenanfang oder / Leerraum ' ", danach Zeilenende oder Leerraum ; & | ) < > ' "
TAKT_WORT = r"""(?:^|[/\s'"])%s(?=$|[\s;&|)<>'"])"""
# LESER_V1: Schreiber -> (Skript, Argumente wie ~/motor/takte.txt des Rechners, Zeitlimit s, Log, Regex auf das Feld befehl der Takte des Rechners)
LESER_JOBS = {'kaelte_voraus': ('kaelte_voraus', ('--apply',), 40, 'kaelte_voraus.log', re.compile(TAKT_WORT % r'kaelte_voraus\.py')),
              'tibber': ('tibber_peak_poll', ('--apply',), 40, 'tibber_peak_poll.log', re.compile(TAKT_WORT % r'tibber_peak_poll\.py')),
              'poll_guard': ('poll_guard', (), 30, 'poll_guard.log', re.compile(TAKT_WORT % r'poll_guard\.py')),
              'deckel_zeuge': ('deckel_zeuge', ('--apply',), 20, 'deckel_zeuge.log', re.compile(TAKT_WORT % r'deckel_zeuge\.py')),
              'wp_laeufe': ('wp_laeufe', ('--apply', '--cron'), 40, 'wp_laeufe/cron.log', re.compile(TAKT_WORT % r'wp_laeufe\.py'))}
LESER_ZEITSTRAHL_RE = re.compile(TAKT_WORT % r'zeitstrahl\.py')   # LESER_V1: zeitstrahl ist Schritt der Kette, kein eigener Job (3a)
# LESER_V1: Ziele je Schreiber (wie schreibtor.ZUSTAENDE und LESER_DIENSTE, am Code gemessen); 'z' = Zustand (POST /api/states), 'd' = Dienst
LESER_ZIELE = {'kaelte_voraus': (('rolle', 'aus.kaelte_voraus', 'z'),),
               'tibber': (('rolle', 'preis.tibber', 'z'),),
               'poll_guard': (), 'deckel_zeuge': (),   # poll_guard: reload_config_entry (Regel D); deckel_zeuge: Stellglieder des Stellwegs ladeziel
               'wp_laeufe': (('rolle', 'aus.wp_letzter_lauf', 'z'),),
               'zeitstrahl': (('rolle', 'aus.zeitstrahl', 'z'),),
               # KETTE_MELDET_V1 / KERN_MELDET_V1 (V12, SCHNITT_48): 'z' ueber das Schreibtor, 'm' ueber MQTT (die Zulieferer und grundlast melden per Discovery)
               'verteiler': (('rolle', 'aus.verteiler', 'z'), ('rolle', 'aus.verteiler_woche', 'z'), ('rolle', 'aus.absicht', 'z'),
                             ('rolle', 'aus.zeitreihe_plan_48h', 'm'), ('rolle', 'aus.waermeplan_48h', 'm')),
               'modell': (('rolle', 'aus.modell', 'z'), ('rolle', 'haus.grundlast_kw', 'm'), ('rolle', 'aus.hausverbrauch_bus', 'm'),
                          ('rolle', 'aus.wp_aufnahme', 'm')),
               'waechter': (('wnamen', 'systemcheck', 'z'),)}   # WAECHTER_MELDET_APP_V1 (V13): Art 'wnamen' -- namen.<Schluessel> der Standort-Tabelle des Waechters
LESER_LADEZIEL = 'ladeziel'                              # LESER_V1: deckel_zeuge schreibt an Stellglieder dieses Stellwegs (scharf-Datei wie gruppe_lauf)
LESER_ENDE_S, LESER_MIN_S = 50, 10                       # LESER_V1 (3a): ein Lauf endet vor Sekunde 50 seiner Minute; unter 10 s Rest faellt er aus
LESER_GNADE_S = 5                                        # BUDGET_VOR_START_V1: SIGTERM-Gnade von beende_kind (5 s) geht vom Budget ab
_TOR_FASSUNG = re.compile(r"^VERSION = 'SCHREIBTOR_V([0-9]+)'", re.M)   # TOR_FASSUNG_V1
LESER_NACHHOLEN_MIN = 3                                  # LESER_V1 (3a): ein ausgefallener Lauf wird in den naechsten 3 Minuten nachgeholt (ausser poll_guard)
LESER_BIS_PLUS_S = 30                                    # LESER_V1: Schreiber-Datei bis = jetzt + Zeitlimit + 30 s
LESER_TAKTE_MERKEN_S = 60.0                              # LESER_V1 (d): hoechstens eine Abfrage der Takte des Rechners je Minute fuer alle Schreiber
NACHHOLEN_ABSTAND_S = 300.0                              # NACHHOLEN_V1: hoechstens einmal je 5 Minuten je Schreiber
PREIS_ZUERST_S = 150.0                                   # PREIS_ZUERST_V1: so lange wartet die nachgeholte Kette nach einem Neustart von HA hoechstens auf die Preise
NEUSTART_NACHLAUF_S, NEUSTART_NACHLAUF_AB_S, NEUSTART_NACHLAUF_MAX = 600.0, 75.0, 9   # NEUSTART_ABSICHT_V1: so lange nach dem Start von HA, mit diesem Abstand und so oft laeuft eine gescheiterte Kette gleich noch einmal
MOTOR_URL = ['']                                         # NEUSTART_ABSICHT_V1: Adresse des Motors dieser App
PREIS_NACHLAUF_S = 900.0                                 # PREIS_ZUERST_V1: hoechstens einmal je Viertelstunde rechnet die Kette wegen neuer Preise noch einmal
LESER_AUSKUNFT_S = 300.0                                 # LESER_V1: die Auskunft mindestens alle 5 Minuten
ANTRITT_MAX, ANTRITT_ABSTAND_S = 6, 120.0               # ANTRITT_V1 (Nacharbeit): ohne rc 0 wiederholt, fruehestens 2 min nach dem letzten Versuch, hoechstens 6 je Freiwerden
START_KETTE = True   # START_KETTE_V1 (21.12.2026, Einspielen schneller): die Kette einmal gleich nach dem Start statt erst in Minute 7 des Viertels. Rueckweg: sed -i 's/^START_KETTE = True/START_KETTE = False/' start.py
START_KETTE_MINUTEN = (0, 1, 2, 3, 4, 10, 11, 12, 13)   # START_KETTE_V1: Minute % 15 beim Start -- vor dem Fenster der Kette (7-10); nicht 14: die Laeufe der Minute 0 fielen aus.
#                      START_SPAET_V1 (24.12.2026): auch gleich nach dem Fenster. Sonst stellte die App nach einem Update in Minute 10 bis 13 bis zu 12 min lang nichts, und nach 5 min gingen alle laufenden Geraete in den Normalzustand. Rueckweg (0, 1, 2, 3, 4)
ERST_PLAN = True   # ERST_PLAN_V1 (24.12.2026): nach dem Uebernehmen kommt der erste Plan gleich, nicht erst im naechsten Viertel. Rueckweg: sed -i 's/^ERST_PLAN = True/ERST_PLAN = False/' start.py
ERST_MINUTEN = (0, 1, 2, 3, 4, 8, 9, 10, 11, 12, 13)   # ERST_PLAN_V1: 5 bis 7 gehoeren der regulaeren Kette (sie kommt gleich), nach 14 kommt 0 (die Laeufe der Minute 0 bleiben)
ERST_VERSUCHE, ERST_ABSTAND_S = 4, 60.0   # ERST_PLAN_V1: so oft je Start der App, mit so viel Pause (Home Assistant liefert kurz nach dem Start noch nicht alles)
START_KETTE_NICHT = (6, 7, 8, 9, 14)   # START_KETTE_V1: in diesen Minuten % 15 beginnt kein Schritt der Startkette -- die regulaere Kette (ab 7) und die Laeufe der Minute 0 bleiben puenktlich
_TIBBER_PROBE = [None]                                   # LESER_V1: Ergebnis der Probe als Nutzer an tibber.json (PermissionError = verschlossen)

# ---------------------------------------------------------------- V12 MELDEN_APP_V1 (Auftrag BAU_2026-12-48 P2-1/P2-2, Vertrag SCHNITT_48 Abschnitte 1, 5)
# Die Kette (zeitreihe, waermefelder, verteiler; zeitstrahl wie V11) und der Kern (modell, lernen, grundlast) MELDEN aus der App, sobald ihr Schreiber
# frei ist (wie die Leser: Schalter in schreiber.json, der Motor des Rechners fuehrt keinen ihrer Takte -- frisch vor jedem Lauf). Sie rechnen dabei
# weiter mit ihren Schatten-Weichen (ES_SCHATTEN=1: Preise aus HA, Prognose aus den Plan-Dateien, kein ~/.wp_env); ES_MELDET=1 schaltet nur den
# Ausgabeweg: MQTT (Zulieferer, grundlast; Zugang vom Supervisor wie die Manager) bzw. POST ueber das Schreibtor (verteiler, modell).
MELDEN = True   # Rueckweg: sed -i 's/^MELDEN = True/MELDEN = False/' start.py (die Kette und der Kern rechnen dann wieder nur im Schatten, wie V11)
# KETTE_MELDET_V1: Schreiber -> Skript fuer die Pruefung (c) des Codes und Regex auf das Feld befehl der Takte des Rechners (Regel d): die Kette
# meldet nur, wenn KEIN Takt des Rechners takt.py oder eines ihrer Skripte startet; der Kern nur, wenn keiner modell, lernen oder grundlast startet.
MELDE_SKRIPT = {'zeitstrahl': 'zeitstrahl', 'verteiler': 'verteiler', 'modell': 'modell'}
MELDE_TAKT_RE = {'verteiler': re.compile(TAKT_WORT % r'(?:takt|zeitreihe|waermefelder|verteiler)\.py'),
                 'modell': re.compile(TAKT_WORT % r'(?:modell|lernen|grundlast)\.py')}
MELDE_MQTT = ('verteiler', 'modell')                     # melden Sensoren ueber den Broker oder, ohne ihn, durch das Schreibtor (MELDEWEG_V1); Hindernis zugang nur, solange keiner der Wege feststeht
# MELDEWEG_V1 (V55, Paket 46): ein Haus ohne MQTT-Broker plant genauso. Fuenf Sensoren (Zeitreihe, Waermeplan, Grundlast, Verbrauch am Bus, Aufnahme der
# Waermepumpe) gehen dann nicht ueber MQTT, sondern wie die uebrigen Zustaende durch das Schreibtor nach HA. Der Weg wird EINMAL gewaehlt und bleibt:
#   'tor'   der Supervisor nennt keinen brauchbaren Broker (oder HA hat keine Integration mqtt) UND keine der fuenf Entities gehoert schon jemand anderem;
#           bleibt auch, wenn spaeter ein Broker dazukommt -- sonst legte HA dieselben Sensoren neben den vorhandenen ein zweites Mal an (Endung _2)
#   'mqtt'  Broker da und Integration mqtt laeuft (wie bisher). Ist der Broker voruebergehend weg, bleibt der Weg: die Entities stehen dann noch
#           in HA. Erst wenn auch sie weg sind (MQTT entfernt), MELDEWEG_RUHE_S lang, gilt 'tor'
# Unklar (Supervisor oder HA antwortet nicht, HA startet noch) -> kein Weg, der Grund steht in der Auskunft; nie geraten.
MELDEWEG_DATEI = os.path.join(DATA, 'meldeweg.json')
MELDEWEG_ROLLEN = ('haus.grundlast_kw', 'aus.hausverbrauch_bus', 'aus.wp_aufnahme', 'aus.zeitreihe_plan_48h', 'aus.waermeplan_48h')
MELDEWEG_RUHE_S, MELDEWEG_FRAGEN_S = 600.0, 20.0
MELDEWEG_PRUEFEN_S = 600.0   # so oft sieht der Weg tor nach, ob die Sensoren inzwischen MQTT gehoeren
MQTT_KEINER, MQTT_TLS = 'MQTT: der Supervisor nennt keinen Broker', 'MQTT: Broker nur mit TLS -- der Manager meldet ohne MQTT'
# EIGEN_V1: Dateien, die die App selbst fortschreibt, sobald ihr Schreiber frei ist -- die Stuetze holt sie dann nie und loescht sie nie (sonst
# ueberschriebe der alte Stand des Rechners den eigenen). Eingetragen beim Freiwerden, ausgetragen nur, wenn der Rechner den Takt wieder fuehrt.
KETTE_EIGEN = os.path.join(DATA, 'kette_eigen.json')    # ausserhalb des Kettenheims: {rel: Schreiber}
EIGEN_DATEIEN = {'verteiler': ('zeitreihe/lastprofil.json', 'waermefelder_eta.json'),
                 'modell': ('modell/parameter.json', 'modell/lernen.json', 'modell/buchung.csv', 'modell/urlaub.csv', 'verbraucher_gelernt.json'),
                 'wp_laeufe': ('wp_laeufe/laeufe.csv', 'wp_laeufe/energie.csv')}
KERN_DAZU = ('modell/heizbedarf.csv', 'modell/zeugnis.csv', 'modell/kosten.csv', 'modell/kosten_tage.csv', 'modell/ladeziel.json', MITAPP_REL, 'modell/gestellt.json')   # HEIZ_LERNER_V1, ZEUGNIS_V1, KOSTEN_V1, KOSTEN_JAHR_V1, LADEZIEL_KOSTEN_V1: geht mit ins Kettenheim, steht aber nicht in kette_eigen.json (der Rechner hat sie nie; eine aeltere App hielte die Datei sonst fuer fremd)
KERN_ANZEIGE = ('lernen/status.txt',)                    # KERN_MELDET_V1: liest der Motor der App fuer /api/v1/lernen (Steller-Heim) -- nach jedem lernen mit rc 0
                                                         # ins Kettenheim, auch im Schatten (nur Anzeige; kein Planer liest sie)
MOTOR_WP = os.path.join(DATA, 'motor', 'wp_anhalten.json')   # WP_BRUECKE_V1: die Sperre, die der Motor der App schreibt (HOME=/data)
WP_BRUECKE_REL = 'motor/wp_anhalten.json'                # ... und wo der Planer sie liest (Kettenheim)
WP_BRUECKE_MERKER = os.path.join(DATA, 'wp_bruecke.json')   # md5 der zuletzt gebrachten Kopie (ausserhalb des Kettenheims)
WP_BRUECKE_MAX = 65536
KERN_UEBERGABE_MAX = 5 * 1024 * 1024                     # KERN_MELDET_V1: groesste Datei, die aus dem Kernheim ins Kettenheim geht (wie STUETZE_DATEI_MAX)
GL_VORAB_S, GL_DA_S = 20, 5.0                             # GRUNDLAST_ZUERST_V1: Zeitlimit des Laufs vor der Kette, Warten auf den Sensor in HA
GL_LAGE_S = 60.0                                         # KERN_MELDET_V1 (Zweitpruefer SOLL 3, Nachpruefung SOLL 2): grundlast meldet nur, wenn die Lage UND die Takte
                                                         # des Rechners darin hoechstens so alt sind (eine Lage dieser Minute)
GL_TAKTE_S = 75.0                                        # ... die Takte des Rechners: gemerkt bis LESER_TAKTE_MERKEN_S (60 s) + Rand (sonst fiele jede zweite Minute aus)
# ABWEICHUNG_APP_V1: der Ereignis-Lauf des Rechners (takt.py --abweichung) in der App -- dieselbe Entscheidung (takt.py V2.8 APP_AUFTRAG_V1 legt nur
# einen Auftrag ab), die App faehrt danach die Kette. Minute % 15 in 10..13 (nach der Kette 7..9; endet vor dem naechsten Viertel), ab Sekunde 50
# (die Steller laufen in Sekunde 0..50), hoechstens einmal je Minute, nie wartend auf die Sperre.
ABW_MINUTEN, ABW_SEKUNDE, ABW_ZEIT_S = (10, 11, 12, 13), 50, 8
ABW_AUFTRAG = 'takt/kette_auftrag.json'                  # schreibt takt.py (Nutzer), liest und entfernt die App
ABW_STATUS = 'takt/kette_status.txt'                     # schreibt die App im Format von takt.py kette() (nachholen() liest ihn)
ABW_AUFTRAG_MAX = 4096
# PLAN_NACH_GERAET_V1 (APP_START_V22): der Auftrag des Motors der App nach einer Aenderung am Standort oder am Ein/Aus eines Geraets
PLAN_NACH_GERAET = True   # Rueckweg: sed -i 's/^PLAN_NACH_GERAET = True/PLAN_NACH_GERAET = False/' start.py (dann wie V21: der naechste Plan kommt mit dem Viertel)
PLAN_AUFTRAG_DATEI, PLAN_AUFTRAG_FASSUNG = 'plan_auftrag.json', 'PLAN_AUFTRAG_V1'   # im Ordner GERAETE_MOTOR_ORDNER; Schreiber motor.py PLAN_ANSTOSS_V1
PLAN_AUFTRAG_MAX = 4096
PLAN_AUFTRAG_ALTER_S = 1800     # ein aelterer Auftrag gilt nicht mehr (der Plan des Viertels lief laengst)
PLAN_GERAET_ABSTAND_S = 60      # hoechstens ein Lauf der Kette aus Auftraegen je Minute (mehrere Aenderungen nacheinander -> ein Plan)
PLAN_GERAET_FENSTER = (7, 8, 9)   # Minute % 15: dort laeuft die Kette des Viertels
PLAN_GERAET_VORLAUF_S = 215     # ZP SOLL 3: die ganze Kette braucht bis zu KETTE_GANZ_S und den Manager danach -- ein Lauf beginnt nur, wenn er vor Minute 7 fertig ist
PLAN_GUT = True   # GUTER_PLAN_V1 (APP_START_V24). Rueckweg: sed -i 's/^PLAN_GUT = True/PLAN_GUT = False/' start.py (dann wie V23: jeder begonnene verteiler erledigt)
PLAN_GERAET_VERSUCHE = 2        # GUTER_PLAN_V1: so viele Laeufe der Kette aus einem Auftrag, wenn keiner einen guten Plan bringt -- danach erledigt

# ---------------------------------------------------------------- V14 KETTE_EIGEN_CODE_V1 (A7/U4: der Code der Kette im eigenen Paket)
KETTE_EIGEN_CODE = True   # Rueckweg: sed -i 's/^KETTE_EIGEN_CODE = True/KETTE_EIGEN_CODE = False/' start.py (ohne stuetze_von dann kein Schatten, wie V13)
APP_KETTE = os.path.join(APP, 'kette')                  # der Code der Kette im Abbild (Dockerfile V10: COPY kette /app/kette)
PAKET_QUELLE = 'paket'                                  # stuetze.von / stuetze.quelle im Status, wenn der Code aus dem Paket kommt
KONFIG_WERTE = {'verbraucher_profile.json': 'verbraucher_profile.json'}   # EIGEN_QUELLE_V1: Kettenheim <- Konfigurationsordner (nur ohne Stuetze)
KONFIG_IMMER = {'modell/startwerte.json': 'startwerte.json'}   # STARTWERTE_KONFIG_V1: Kettenheim <- Konfigurationsordner, mit UND ohne Stuetze (die Startwerte
#   des Haushalts, modell STARTWERTE_STANDORT_V1; nie im Paket, nie von der Stuetze). Fehlt sie: modell lernt ohne Startwerte, der Status nennt es.
# KONFIG_RAEUMEN_V1 (A7, Zweitpruefer MUSS 1): zurueck zur Stuetze (Rueckweg U4) raeumt stuetze_abgleichen, was der Konfigurationsordner
#   gab (stand['konfig']): eine Marke aus marken.json geht, wenn die Stuetze sie nicht nennt; nennt sie sie, gehoert sie ab dann der Stuetze.
KONFIG_WERT_MAX = 1024 * 1024
MARKEN_DATEI = 'marken.json'                            # EIGEN_QUELLE_V1: {"fassung": "MARKEN_V1", "an": [...]} im Konfigurationsordner
MARKEN_FASSUNG = 'MARKEN_V1'
MARKEN_ERLAUBT = ('ecoflow_ost_manager/LEISTUNG_OK',)   # EIGEN_QUELLE_V1: nur diese Marken setzt der Konfigurationsordner (des Betreibers Akt)
ETA_DATEI = 'eta.json'                                  # ETA_KONFIG_V1: {"url": "http://host[:port]"} -> ETA_URL fuer waermefelder
ETA_SCHRITTE = ('waermefelder',)                        # ETA_KONFIG_V1: nur diese Skripte bekommen ETA_URL

# ---------------------------------------------------------------- V13 WAECHTER_MELDET_APP_V1 (Paket 3 Teil 3a, Vertrag SCHNITT_49 Abschnitt 1, Uebergabe U-W)
WAECHTER_OHNE_TABELLE = True   # WAECHTER_OHNE_TABELLE_V1 (Paket P2). Rueckweg: sed -i 's/^WAECHTER_OHNE_TABELLE = True/WAECHTER_OHNE_TABELLE = False/' start.py (ohne Tabelle kein Waechter, wie vorher)
WAECHTER_MELDET = True   # Rueckweg: sed -i 's/^WAECHTER_MELDET = True/WAECHTER_MELDET = False/' start.py (der Waechter rechnet dann wieder nur, wie V12)
WAECHTER = 'waechter'                                    # Name des Schreibers in schreiber.json
WAECHTER_TAKT_RE = re.compile(TAKT_WORT % r'waechter\.py')   # Regel d: ein Takt des Rechners startet motor/waechter.py (waechter_tag.py zaehlt nicht)
WAECHTER_MARKER = os.path.join(DATA, 'motor', 'waechter_meldet.json')   # MELDE_MARKER_V1 von motor/waechter.py V4: neben dem Verweis /data/motor/waechter.py
WAECHTER_MARKER_FASSUNG = 'WAECHTER_MELDET_V2'   # MARKER_APP_V2: nur die App schreibt V2 (der Rechner hat V1)
WAECHTER_MARKER_GILT = ('WAECHTER_MELDET_V1', 'WAECHTER_MELDET_V2')   # jede Fassung, die irgendein Waechter ehrt -- weg heisst: keine davon
WAECHTER_NAMEN = os.path.join(DATA, 'motor', 'waechter_namen.json')   # EIGEN_STANDORT_V1: die Standort-Tabelle des Waechters (Ziel namen.systemcheck)
WAECHTER_NAMEN_FASSUNG = 'WAECHTER_NAMEN_V1'
WAECHTER_CODE_KENNUNG = "MELDE_FASSUNG_APP = 'WAECHTER_MELDET_V2'"   # MARKER_APP_V2: motor/waechter.py ab V5 (MELDE_MARKER_V2) kennt den Marker der App
WAECHTER_LAUF_JSON = os.path.join(DATA, 'motor', 'lauf', 'waechter.json')   # Ergebnis des Laufs (Feld gesendet {ok, grund}: hat er den Sensor geschrieben?)

# ---- GERAETE_TREIBER_V1 (APP_START_V16): der Geraete-Treiber in der App
GERAETE_TREIBER = True   # Rueckweg: sed -i 's/^GERAETE_TREIBER = True/GERAETE_TREIBER = False/' start.py (kein Lauf, keine Marker, T4 wie V15)
GERAETE = 'geraete'                                      # Name des Schreibers in schreiber.json (neben SCHREIBER_NAMEN, kein Leser)
GERAETE_SKRIPT = 'basis/treiber_geraet'                  # im Kettenheim (Code des Pakets kette/ bzw. der Stuetze), Strang B
GERAETE_ARGUMENTE = ('--alle', '--einmal', '--rueckzug', '--scharf')   # GERAET_V1 par. 4: alle Geraete, ein Durchgang je Prozess, RUECKZUG_V1, scharf hinter der Dreifach-Sperre
GERAETE_MARKE_EINMAL = 'EINMAL_OHNE_BEENDEN_V1'          # ohne diese Marke im Treiber: ohne --scharf (Schatten) -- sein Beenden stellte sonst jede Minute zurueck
GERAETE_MARKE_RUECKZUG = 'RUECKZUG_V1'                   # RUECKZUG_V1: nur mit dieser Marke --rueckzug (der Treiber kennt es) und --scharf
MOTOR_KOMMT_S = 180                                      # MOTOR_KOMMT_V1: so lange wartet der Geraete-Treiber nach dem Start der App auf ihren Motor
GERAETE_MOTOR_ORDNER = os.path.join(DATA, 'motor')       # TREIBER_MOTOR_ORDNER des Treibers: Zustand, not_aus.json, scharf.json des Motors der App
GLEICH = True   # GLEICH_V1 (23.12.2026): legt der Motor <Motor-Ordner>/nachsehen.json ab (ein Geraet mit Fernstart hat sich geaendert oder ist eben angemeldet), laeuft der
#   Treiber fuer genau dieses Geraet gleich statt erst zur naechsten Minute. Rueckweg: sed -i 's/^GLEICH = True/GLEICH = False/' start.py
GLEICH_DATEI, GLEICH_FASSUNG = 'nachsehen.json', 'NACHSEHEN_V1'   # Schreiber motor.py _nachsehen
GLEICH_ALTER_S = 60          # aelter: der Lauf der Minute hat es laengst gesehen
GLEICH_PAUSE_S = 2.0         # Abstand zweier solcher Laeufe
GLEICH_VOR_TAKT_S = 4        # so kurz vor dem Lauf der Minute wartet er auf ihn
GLEICH_WARTE_S = 1.0         # so lange auf die Sperre der Skripte; sonst gleich noch einmal
GERAETE_ZEIT_S = 25                                      # Zeitlimit je Lauf (GERAET_V1: > 20 s je Takt widerlegt den einen Takt)
GERAETE_WARTE_S = float(os.environ.get('ES_GERAETE_WARTE_S') or 50)   # so lange wartet ein Lauf auf die Sperre (ES_: nur Proben); PLAN_FRIST_V1: fast die ganze Minute, damit er gleich nach dem Plan stellt
GERAETE_BIS_PLUS_S = 30                                  # scharf-Datei bis = Zeitlimit + 30 s
GERAETE_LOG = 'treiber/geraete.log'                      # im Kettenheim
GERAETE_STELLER = 'ha_profil'
EVCC_WAERME_APP = True   # EVCC_WAERME_APP_V1 (Thread B, 19.12.2026, Waerme ueber evcc): Stellwege, die evcc allein stellt (Katalog allein.evcc, heute sg_ready),
                         # laufen im Geraete-Lauf mit basis/treiber_evcc.py --einmal --rueckzug [--scharf] -- Marker, Tests, T4 und Rueckzug wie ein Geraet.
                         # Rueckweg: sed -i 's/^EVCC_WAERME_APP = True/EVCC_WAERME_APP = False/' start.py (kein evcc-Lauf; der Waechter in HA nimmt ein stehendes now zurueck)
EVCC_WAERME_STELLER = 'evcc'
EVCC_WAERME_SKRIPT = 'basis/treiber_evcc'                # im Kettenheim (Code des Pakets bzw. der Stuetze)
EVCC_WAERME_LOG = 'treiber/evcc_waerme.log'              # im Kettenheim
EVCC_WAERME_MARKEN = ('EINMAL_OHNE_BEENDEN_V1', 'RUECKZUG_V1', 'EVCC_WAERME_V1')   # ohne alle drei im Treiber: kein --scharf (nur Rueckzug bzw. Schatten)
EVCC_RAHMEN_APP = True   # EVCC_RAHMEN_APP_V1 (Thread B, nach Paket 24): der Stellweg evcc_rahmen mit Steller eigen laeuft im selben evcc-Lauf (Marker, Test mit
                         # Steller eigen, T4, Rueckzug wie die Waerme). Rueckweg: sed -i 's/^EVCC_RAHMEN_APP = True/EVCC_RAHMEN_APP = False/' start.py
                         # (kein Rahmen-Lauf; der Waechter in HA nimmt einen stehenden Rahmen zurueck)
EVCC_RAHMEN_STELLWEG, EVCC_RAHMEN_STELLER = 'evcc_rahmen', 'eigen'
EVCC_RAHMEN_MARKEN = ('\nRAHMEN_APP = True', 'RAHMEN_WAECHTER_V1')   # dazu fuer den Rahmen: --einmal ohne Beenden (der Schalter selbst, Zweitpruefer 5: nach dem
                                                                      # Rueckweg RAHMEN_APP = False im Treiber nie --scharf), Rahmen nur mit Waechter in HA
AKKU_EVCC_APP = True   # AKKU_EVCC_APP_V1 (23.12.2026, Paket 46): der Hausakku mit Steller evcc -- bis dahin startete die App den Treiber dafuer nie, auch das Halten
                       # stand nur im Plan. Ein Modus verfaellt in evcc nach 60 s; ein Lauf je Minute reicht deshalb nicht: scharf (Marker, Test mit Steller evcc,
                       # Lage frei) laeuft der Treiber als Dauerlauf und erneuert ihn, sonst wie die anderen je Minute --einmal im Schatten.
                       # Rueckweg: sed -i 's/^AKKU_EVCC_APP = True/AKKU_EVCC_APP = False/' start.py (kein Lauf; ein stehender Modus verfaellt in evcc)
AKKU_EVCC_STELLWEG = 'hausakku'
AKKU_EVCC_MARKEN = ("\nAKKU_APP = 'AKKU_EVCC_APP_V1'",)
AKKU_EVCC_LOG = 'treiber/evcc_akku.log'                  # im Kettenheim
AKKU_EVCC_TAKT_S = 10                                    # der Treiber erneuert dann nach 20 s (evcc laesst den Modus nach 60 s fallen)
AKKU_EVCC_ENDE_S = 12                                    # so lange darf er zum Zuruecknehmen brauchen (je Anfrage an evcc 8 s), dann SIGKILL
AKKU_EVCC_FRISCH_S = 180                                 # aelter ist sein Kanal nie, solange er lebt; sonst Neustart
_DAUER_PIDS = set()   # NUTZER_RESTE_V1 nimmt genau diese Prozesse aus: der Dauerlauf, den die App selbst haelt und beendet
# Der Dauerlauf laeuft mit euid = Nutzer der Kette (seine Dateien gehoeren ihm), aber ruid und suid einer sonst unbenutzten uid: so trifft ihn kill(-1) als
# Nutzer der Kette nicht. setresuid erst hier im Starter -- execve setzte suid sonst wieder auf euid. argv: uid gid fremd Skript Argumente...
# Aufruf mit -I -S aus /: bis dahin ist er root und darf nichts laden, was dem Nutzer der Kette gehoert (sitecustomize ueber PYTHONPATH, Arbeitsordner).
_DAUER_STARTER = ('import os,sys\n'
                  'u,g,f=[int(x) for x in sys.argv[1:4]]\n'
                  'os.setgroups([]);os.setresgid(g,g,g);os.umask(0o022);os.setresuid(f,u,f)\n'
                  'assert os.getresuid()==(f,u,f) and 0 not in (u,f)\n'
                  'sys.argv=sys.argv[4:]\n'
                  'os.chdir(os.environ["HOME"])\n'
                  'import runpy,site\n'
                  'sys.path[:0]=[os.path.dirname(sys.argv[0]),os.environ["PYTHONPATH"]]\n'
                  'site.main()\n'
                  'runpy.run_path(sys.argv[0],run_name="__main__")\n')
GERAETE_TEST_ORDNER = os.path.join(DATA, 'einrichtung', 'stellweg_test')   # wie motor.py test_bestanden (HOME des Motors der App = /data)
GERAETE_TEST_TAGE, GERAETE_TEST_VOR_S = 30, 300          # wie motor.py TEST_TAGE, TEST_VOR_S
TOR_GERAETE_AB = 5                                       # schreibtor.py ab V5 (GERAETE_GLIEDER_V1) kennt die Glieder der Geraete
_GERAETE_MARKER = re.compile(r'^treiber/([a-z0-9_]{1,60})/SCHARF_OK\Z')
GERAETE_MERKER = 'geraete_marker.json'                   # unter /data (ausserhalb des Kettenheims): welche Marker die App angelegt hat
GERAETE_TEST_KONFIG = 'stellweg_test'                    # GERAETE_TEST_KONFIG_V1: Berichte der Geraete-Tests im Konfigurationsordner (dorthin legt sie der Betreiber)
TEST_EIGEN = True   # TEST_EIGEN_V1 (APP_START_V43, Paket 34): die App faehrt den Stellweg-Test von d2, hausakku und ladeziel (Steller eigen) selbst und erneuert ihn.
                    # Rueckweg: sed -i 's/^TEST_EIGEN = True/TEST_EIGEN = False/' start.py (kein Test der App; T4 nimmt die Berichte dann nicht mehr hin)
TEST_EIGEN_SKRIPT = 'werkzeug/stellweg_test'             # im Kettenheim (code der Stuetze, STUETZE_BILDEN_V13)
TEST_EIGEN_ORDNER_REL = 'einrichtung/stellweg_test'      # Berichte des Werkzeugs im Kettenheim (BERICHT_VORGABE = ~/einrichtung/stellweg_test)
TEST_EIGEN_HEIM = True                                   # TEST_EIGEN_HEIM_V1 (APP_START_V45): heim_pruefen laesst genau diesen Ordner zu (seit 21.12. 18:11 sperrte er jede Kette)
TEST_EIGEN_AB_TAGE = 21                                  # ab diesem Alter des juengsten bestandenen Tests (oder ohne einen) faehrt die App ihn neu; er gilt 30 Tage
T4_BERICHTE = True   # T4_BERICHTE_V1 (23.12.2026): am Haus ohne Rechner sperren Berichte des Schalt-Tests den Start nie -- bis dahin startete die App nicht mehr, sobald ein Geraet
                     # geprueft, aber noch nicht eingeschaltet war. Rueckweg: sed -i 's/^T4_BERICHTE = True/T4_BERICHTE = False/' start.py
TEST_EIGEN_FENSTER = {'d2': (10, 16), 'ladeziel': (10, 16), 'hausakku': (17, 22)}   # Ortsstunden [ab, bis); Hausakku: die Wirkungsprobe braucht Entladung > 200 W
TEST_EIGEN_MINUTE = 11                                   # nur zu Minute % 15 == 11: nach der Kette (Fenster 7-10). Der Test laeuft 3-14 min im Faden des
                                                         # Stellers und haelt die Kettensperre: Manager-Laeufe dieser Minuten entfallen (die Manager stehen
                                                         # waehrend des Tests ohnehin still, test.json), die Kette des naechsten Viertels wartet auf die Sperre
TEST_EIGEN_ABSTAND_S = 3600                              # hoechstens ein Versuch je Stellweg und Stunde
TEST_EIGEN_FEHL_S = 4 * 3600                             # nach einem nicht bestandenen Test erst wieder nach 4 h (Zweitpruefer 7: der Test haelt den Steller an)
TEST_EIGEN_ZEIT_S = 900                                  # Zeitlimit des Werkzeugs: Gesamtfrist 600 s + Zurueckstellen 240 s < test.json bis (15 min)
TEST_EIGEN_MAX_B = 262144
TESTS_VERWORFEN = True   # TESTS_VERWORFEN_V1 (APP_START_V20 Nachbesserung). Rueckweg: sed -i 's/^TESTS_VERWORFEN = True/TESTS_VERWORFEN = False/' start.py
TOR_WNAMEN_AB = 4                                        # schreibtor.py ab V4 (WNAMEN_V1) kennt das Ziel 'wnamen' (--waechter-namen)


def leser_faellig(lt):
    """LESER_V1 (3a, rein): die Schreiber, deren Takt in dieser Minute liegt (Reihenfolge wie LESER_JOBS)."""
    m_ = lt.tm_min
    out = []
    if m_ in (27, 47):
        out.append('kaelte_voraus')
    if m_ == 4:
        out.append('tibber')
    if m_ % 5 == 1:
        out.append('poll_guard')
    if m_ % 15 == 12:
        out.append('deckel_zeuge')
    if m_ % 15 == 13:
        out.append('wp_laeufe')
    return out


def leser_ende(lt):
    """KERN_SLOT_FREI_V1 (V12 mit RAND_KERN_V1, SOLL Nachpruefer e5412c): Sekunde, vor der ein Leser in dieser Minute endet -- in der Minute des
    Kern-Tageslaufs (Minute % 15 == KERN_SLOT) KERN_START_BIS_S - 2 (zwei Sekunden Rand zum spaetesten Start des Kerns), sonst LESER_ENDE_S."""
    return (KERN_START_BIS_S - 2) if (KERN and lt.tm_min % 15 == KERN_SLOT) else LESER_ENDE_S


def leser_budget(name, lt):
    """LESER_V1 (3a, rein, wie kern_budget): Zeitlimit in s fuer einen Lauf, der JETZT (lt) startet -- min(Limit, Rest bis Sekunde 50 abzueglich
    der Gnade fuer beende_kind) -- oder None (der Rest reicht nicht: der Lauf faellt aus, nie nimmt ein Leser dem Steller eine Minute).
    KERN_SLOT_FREI_V1: in der Minute des Kern-Tageslaufs (Minute % 15 == KERN_SLOT) endet ein Leser so, dass der Kern bis KERN_START_BIS_S starten kann."""
    z = min(LESER_JOBS[name][2], leser_ende(lt) - lt.tm_sec - LESER_GNADE_S)   # BUDGET_VOR_START_V1: Gnade wie KERN_GNADE_S beim Kern
    return int(z) if z >= LESER_MIN_S else None


ZUGANG_APP = True   # ZUGANG_APP_V1 (Paket 20d, PAKET20 P1.7). Rueckweg: sed -i 's/^ZUGANG_APP = True/ZUGANG_APP = False/' start.py (dann nur der Konfigurationsordner wie 0.23.0)
ZUGANG_DIR = os.path.join(DATA, 'zugang')   # ZUGANG_APP_V1: hier legt der Motor ab, was die Oberflaeche setzt (0700 root, Dateien 0600; basis/zugang_app.py)


def konfig_datei(name):
    """ZUGANG_APP_V1: der Pfad einer Zugangsdatei (evcc.json, tibber.json, schreiber.json) -- im Konfigurationsordner, wenn dort etwas dieses Namens
    liegt (er geht immer vor: Referenzstandort, eigener Rechner); sonst unter DATA/zugang, wenn die Oberflaeche ihn gesetzt hat; sonst der Konfigurationsordner
    (der Leser meldet dann 'fehlt'). Dieselbe Regel wie basis/zugang_app.py pfad() (Gate ein/claude/zugang_gleich.py)."""
    k = os.path.join(KONFIG, name)
    if not ZUGANG_APP or os.path.lexists(k):
        return k
    try:   # mit Rechner (wie motor.py _rechner_da) gelten nur die Dateien im Konfigurationsordner; der Ordner der App nur als echter Ordner
        if any(os.path.lexists(os.path.join(KONFIG, n_)) for n_ in ('anlage.json', 'rechner.json', '.motor_schluessel')) \
                or not os.path.isdir(ZUGANG_DIR) or os.path.islink(ZUGANG_DIR):
            return k
    except (OSError, ValueError):
        return k
    z = os.path.join(ZUGANG_DIR, name)
    return z if os.path.lexists(z) else k


def schalter_lesen(konfig=None, mit=()):
    """LESER_V1 (3c): KONFIG/schreiber.json -> (datei da, Liste der Namen an, Grund oder None). Jede Abweichung von der Form: nichts an.
    GERAETE_TREIBER_V1: der Name geraete ist erlaubt; in der Liste steht er nur mit mit=(GERAETE,) (die Leser sehen ihn nie)."""
    p = os.path.join(konfig, SCHREIBER_KONFIG) if konfig else konfig_datei(SCHREIBER_KONFIG)   # ZUGANG_APP_V1
    try:
        st_ = os.lstat(p)
    except FileNotFoundError:
        return False, [], None
    except OSError as x:
        return True, [], '%s nicht lesbar (%s) -- nichts an' % (SCHREIBER_KONFIG, type(x).__name__)
    if not stat.S_ISREG(st_.st_mode) or st_.st_size > KONFIG_DATEI_MAX:
        return True, [], '%s ist keine Datei bis %d Bytes -- nichts an' % (SCHREIBER_KONFIG, KONFIG_DATEI_MAX)
    try:
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(KONFIG_DATEI_MAX + 1))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return True, [], '%s unlesbar (%s) -- nichts an' % (SCHREIBER_KONFIG, type(x).__name__)
    if not isinstance(d, dict) or set(d) != {'fassung', 'an'}:
        return True, [], '%s: erwartet genau {"fassung", "an"} -- nichts an' % SCHREIBER_KONFIG
    if d.get('fassung') != SCHREIBER_FASSUNG:
        return True, [], '%s: Fassung nicht %s -- nichts an' % (SCHREIBER_KONFIG, SCHREIBER_FASSUNG)
    an = d.get('an')
    if not isinstance(an, list) or not all(isinstance(n_, str) for n_ in an):
        return True, [], '%s: "an" ist keine Liste von Namen -- nichts an' % SCHREIBER_KONFIG
    fremd = [n_ for n_ in an if n_ not in SCHREIBER_NAMEN + ((GERAETE,) if GERAETE_TREIBER else ())]   # GERAETE_TREIBER_V1: + geraete
    if fremd:
        return True, [], ('%s: unbekannter Name %s -- nichts an' % (SCHREIBER_KONFIG, ''.join(c for c in fremd[0] if c.isalnum() or c == '_')[:40]))
    if len(set(an)) != len(an):
        return True, [], '%s: ein Name doppelt -- nichts an' % SCHREIBER_KONFIG
    return True, [n_ for n_ in SCHREIBER_NAMEN + tuple(mit) if n_ in an], None


def geraete_schalter(konfig=None):
    """GERAETE_TREIBER_V1: ist der Schreiber geraete in schreiber.json an? -> (bool, Grund oder None). Dieselbe Form-Pruefung wie die Leser."""
    if not GERAETE_TREIBER:
        return False, 'GERAETE_TREIBER aus (start.py)'
    da, an, g = schalter_lesen(konfig, mit=(GERAETE,))
    if GERAETE in an:
        return True, None
    return False, g or ('nicht an in %s' % SCHREIBER_KONFIG if da else '%s fehlt im Konfigurationsordner' % SCHREIBER_KONFIG)


def geraete_tab(ad, mit_anlage=True):
    """GERAETE_TREIBER_V1: die Geraete des Standorts ad (basis/geraete_tabelle.py; mit_anlage: basis.anlage als Gegenprobe des Stellers) -> Tabelle
    oder None (nicht lesbar). Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import geraete_tabelle as gt_
        if not mit_anlage:
            return gt_.tabelle(ad, None)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_
        a_.neu_laden()
        return gt_.tabelle(ad, a_)
    except Exception:   # noqa: BLE001
        return None


EVCC_QUELLE = True   # EVCC_QUELLE_APP_V1 (Paket nach 22, Thread B Rest 5): je EVCC_QUELLE_TAKT_S holt die App ueber das Lesetor (nur GET /api/state) die
                     # PV-Prognose und die Preisreihe aus evcc (basis/evcc_quelle.py, nur die Felder ohne Zugangsdaten) und legt sie als Overlay ins Lesetor
                     # (POST /api/states/<eid> mit Verfall) -- der Verteiler und die Einrichtung lesen sie wie HA-Entities. Nur mit evcc am Lesetor.
                     # Rueckweg: sed -i 's/^EVCC_QUELLE = True/EVCC_QUELLE = False/' start.py (die Overlays verfallen nach EVCC_QUELLE_VERFALL_S)
EVCC_QUELLE_TAKT_S = 300
EVCC_QUELLE_VERFALL_S = 3600


def evcc_quelle_lauf(hole, lege, jetzt, tz):
    """EVCC_QUELLE_APP_V1: hole() -> /api/state von evcc (dict) oder wirft; lege(eid, koerper) -> HTTP-Status des Lesetors. jetzt: aware datetime,
    tz: tzinfo. -> {'n', 'eids', 'gruende', 'fehler'}: nur die Zustaende aus basis.evcc_quelle (nie ein Feld mit Zugangsdaten). Wirft nie."""
    out = {'n': 0, 'eids': [], 'gruende': [], 'fehler': None}
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import evcc_quelle as eq_
        st = hole()
        r = eq_.zustaende(eq_.auszug(st), jetzt, tz)
        out['gruende'] = [str(g)[:120] for g in (r.get('gruende') or [])][:10]
        for eid, z in sorted((r.get('zustaende') or {}).items()):
            if eid not in eq_.EIDS.values() or not isinstance(z, dict):
                continue
            c = lege(eid, {'state': z.get('state'), 'attributes': z.get('attributes') or {}})
            if c in (200, 201):
                out['n'] += 1
                out['eids'].append(eid)
            else:
                out['gruende'].append('%s: Lesetor HTTP %s' % (eid, c))
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return out


PV_ERSATZ_APP = True   # PV_ERSATZ_APP_V1 (20.12.2026, Luecke F2/F3, BAU_2026-12-70_PREIS_PV): steht am Ding pv mindestens ein Dach (Kennwert dach1_kwp ..),
                       # holt die App je PV_ERSATZ_TAKT_S je Dach die Strahlung von Open-Meteo (basis/pv_ersatz.py) und legt die eigene Prognose als
                       # Overlay sensor.es_pv_ersatz ins Lesetor (Attribut wh_period, 8 Tage). Gelesen von zeitreihe.py (Stufe 4 und Auffuellen hinter dem
                       # Horizont eines Dienstes) und ueber Normierungen reihe pv/pv_tag. Ohne Dach: nichts (Referenzstandort zeichengleich).
                       # Rueckweg: sed -i 's/^PV_ERSATZ_APP = True/PV_ERSATZ_APP = False/' start.py (das Overlay verfaellt nach PV_ERSATZ_VERFALL_S)
PV_ERSATZ_TAKT_S = 3600
PV_ERSATZ_NOCHMAL_S = 600
PV_ERSATZ_VERFALL_S = 4 * 3600
PV_ERSATZ_KENNWERTE = tuple('dach%d_%s' % (i_, k_) for i_ in (1, 2, 3, 4, 5, 6) for k_ in ('kwp', 'neigung_grad', 'richtung_grad', 'wr')) + tuple('wr%d_kw' % i_ for i_ in (1, 2, 3, 4, 5, 6)) + ('pv_verlust_pct', 'pv_wr_kw')   # PV_WR_V1: dach<n>_wr, wr<k>_kw


def pv_ersatz_kennwerte(ad, namen=PV_ERSATZ_KENNWERTE):
    """PV_ERSATZ_APP_V1: die Kennwerte des Dings pv (nur namen, gesetzte) aus basis.anlage -> dict; ohne Ding/Katalog/Fehler {}. Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_
        a_.neu_laden()
        out = {}
        for n_ in namen:
            try:
                v_ = a_.kennwert('pv', n_)
            except KeyError:
                W_ = [d_['kennwerte'][n_] for d_ in a_.dinge() if d_['platz'] == 'pv' and n_ in d_['kennwerte']]   # PV_WORT_V1 (27.12.2026): kennwert() liest nur Zahlen, der Messwert einer Flaeche ist ein Name
                v_ = W_[0] if len(W_) == 1 and isinstance(W_[0], str) and W_[0].strip() else None
            except Exception as x_:   # noqa: BLE001   ein kaputter Kennwert ist ein Grund in der Auskunft, nie still weg
                out.setdefault('_unlesbar', []).append('%s: %s' % (n_, type(x_).__name__))
                continue
            if v_ is not None:
                out[n_] = v_
        return out
    except Exception as x:   # noqa: BLE001
        return {'_unlesbar': ['anlage: %s' % type(x).__name__]}


def pv_ersatz_lauf(kennwerte, hole_ort, hole_om, lege, jetzt, tz, merke=None):
    """PV_ERSATZ_APP_V1: hole_ort() -> (lat, lon) aus HA /api/config (wirft); hole_om(url) -> dict (wirft); lege(eid, koerper) -> HTTP-Status.
    merke(schluessel, antworten) (PV_SCHNEE_V1): dann holt dieselbe Abfrage Schnee und die letzten Tage mit, und die ganzen Antworten gehen dorthin; die Prognose rechnet ohne sie.
    -> {'n', 'eids', 'gruende', 'fehler', 'daecher'}. Ohne Dach: nichts geholt, nichts gelegt. Wirft nie."""
    out = {'n': 0, 'eids': [], 'gruende': [], 'fehler': None, 'daecher': 0}
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import pv_ersatz as pe_
        D, B = pe_.daecher(kennwerte)
        out['daecher'] = len(D)
        if not D and not B:
            return out
        if B:
            out['gruende'] = B[:3]
            return out
        lat, lon = hole_ort()
        ant = {}
        for d_ in D:
            try:
                ant[d_['nr']] = hole_om(pe_.url(lat, lon, d_, merke is not None))
            except Exception as x_:   # noqa: BLE001
                ant[d_['nr']] = x_
        if merke is not None:
            if all(isinstance(a_, dict) for a_ in ant.values()):
                merke(D, ant)
            ant = {n_: pe_.ohne_vortage(a_) for n_, a_ in ant.items()}
        z = pe_.zustand(ant, kennwerte, jetzt, tz)
        if z['state'] == 'unavailable':
            out['gruende'].append(str(z['attributes'].get('grund'))[:120])
            return out
        c = lege(pe_.EID, z)
        if c in (200, 201):
            out['n'], out['eids'] = 1, [pe_.EID]
        else:
            out['gruende'].append('%s: Lesetor HTTP %s' % (pe_.EID, c))
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return out


PV_SCHNEE_APP = True   # PV_SCHNEE_APP_V1 (26.12.2026, Nutzer 11:38: wie lange der Schnee liegt, ist je Flaeche sehr unterschiedlich): je Modulflaeche ein eigener Schneestand aus dem Wetter
                       # der eigenen Prognose und, wo es ihn gibt, aus ihrem Messwert (basis/pv_schnee.py), als Overlay sensor.es_pv_schnee ins Lesetor; der Verteiler nimmt ihn statt der
                       # einen Schneedecke des Waermeplans. Ohne eingetragene Flaechen: nichts. Stand: DATA/pv_schnee.json (je Stunde geschrieben).
                       # Rueckweg: sed -i 's/^PV_SCHNEE_APP = True/PV_SCHNEE_APP = False/' start.py (das Overlay verfaellt nach PV_SCHNEE_VERFALL_S, dann gilt wieder die eine Decke)
PV_SCHNEE_TAKT_S = 300
PV_SCHNEE_VERFALL_S = 3600
PV_SCHNEE_WETTER_ALT_S = 48 * 3600   # wie vt_10 SCHNEE_VORRAT_H
PV_SCHNEE_KENNWERTE = PV_ERSATZ_KENNWERTE + tuple('%s%d_mess' % (a_, i_) for a_ in ('dach', 'wr') for i_ in (1, 2, 3, 4, 5, 6)) + tuple('wr%d_akku' % i_ for i_ in (1, 2, 3, 4, 5, 6))   # HYBRID_PV_V1


def pv_schnee_akku(ad):
    """PV_SCHNEE_APP_V1: hat das Haus einen Hausakku? -> False, (Entity Laden, Entity Entladen) oder True, wenn eine davon fehlt. Im Zweifel True (dann zaehlt der Ausgang eines
    Hybrid-Wechselrichters nicht, HYBRID_PV_V1). Wirft nie."""
    try:
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_
        a_.neu_laden()
        if not a_.hat_platz('hausakku'):
            return False
        try:
            return (a_.ent('akku.lade_w'), a_.ent('akku.entlade_w'))
        except LookupError:   # RolleFehlt: niemand misst es
            return True
    except Exception:   # noqa: BLE001
        return True


def pv_schnee_lauf(st, pfad, kennwerte, wetter, akku, hole, lege, jetzt, tz):
    """PV_SCHNEE_APP_V1: st = der Stand im Speicher (dict) oder None (dann aus pfad). wetter = (Flaechen, Antworten, unix) aus pv_ersatz_lauf oder None. Misst immer, legt nur mit frischem
    Wetter zu genau diesen Flaechen ab. -> (st, {'n', 'zustand', 'flaechen', 'gemessen', 'grund', 'fehler'}). Wirft nie."""
    out = {'n': 0, 'zustand': None, 'flaechen': None, 'gemessen': None, 'grund': None, 'fehler': None}
    try:
        from basis import pv_ersatz as pe_, pv_schnee as ps_
        if st is None:
            try:
                with open(pfad, encoding='utf-8') as fh:
                    st = json.load(fh)
            except (OSError, ValueError):   # fehlt oder kaputt: von vorn
                st = {}
            if not isinstance(st, dict) or not isinstance(st.get('mess', {}), dict):
                st = {}
        D, _b = pe_.daecher(kennwerte)
        vor_ = (st.get('module'), st.get('bis'))
        ps_.messen(st, ps_.gruppen(kennwerte, D, akku), hole, jetzt)
        if not wetter or ps_.schluessel(wetter[0]) != ps_.schluessel(D) or not 0 <= jetzt.timestamp() - wetter[2] <= PV_SCHNEE_WETTER_ALT_S:
            out['grund'] = 'kein frisches Wetter'
            return st, out
        z = ps_.zustand(st, wetter[1], kennwerte, jetzt, tz, akku)
        out.update(zustand=z['state'], flaechen=z['attributes'].get('flaechen'), gemessen=z['attributes'].get('gemessen'), grund=z['attributes'].get('grund'))
        if z['state'] == 'unavailable':
            return st, out
        st['sicht'] = {'stand': jetzt.isoformat(timespec='seconds'), 'flaechen': z['attributes']['flaechen']}   # liest der Motor (GET standort) fuer die PV-Seite
        if (st.get('module'), st.get('bis')) != vor_:
            try:
                with open(pfad + '.neu', 'w', encoding='utf-8') as fh:
                    json.dump(st, fh, sort_keys=True)
                os.replace(pfad + '.neu', pfad)
            except OSError as x_:   # Platte voll: der Stand im Speicher gilt trotzdem
                out['fehler'] = 'Stand nicht schreibbar: %s' % type(x_).__name__
        c = lege(ps_.EID, z)
        if c in (200, 201):
            out['n'] = 1
        else:
            out['fehler'] = 'Lesetor HTTP %s' % c
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return st if isinstance(st, dict) else {}, out


PV_FAKTOR_APP = True   # PV_FAKTOR_APP_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV): fehlt am Standort die HA-Vorlage pv.faktor_7t (anlage.json ohne_vorlage), fuehrt die App den
                       # 7-Tage-Faktor der PV-Prognose selbst (basis/pv_faktor.py) und legt ihn als Overlay sensor.pv_faktor_7_tage ins Lesetor; der Verteiler liest ihn wie am
                       # Referenzstandort. Dort lebt die Vorlage: kein Aufruf. Stand: DATA/pv_faktor.json.
                       # Rueckweg: sed -i 's/^PV_FAKTOR_APP = True/PV_FAKTOR_APP = False/' start.py (das Overlay verfaellt nach PV_FAKTOR_VERFALL_S)
PV_FAKTOR_TAKT_S = 300      # wie die Vorlage (alle 5 min ein frischer Stand)
PV_FAKTOR_VERFALL_S = 3600
PV_SCHATTEN_APP = True   # PV_SCHATTEN_V1 (25.12.2026, Nutzer 11:01): aus denselben Tagen lernt die App, zu welcher Stunde ein Schatten auf den Modulen liegt (basis/pv_schatten.py), und legt
                         # sensor.es_pv_schatten ins Lesetor; der Verteiler nimmt ihn nur im Zustand an. Auch dort, wo die Vorlage des Faktors lebt. Stand: DATA/pv_schatten.json.
                         # Rueckweg: sed -i 's/^PV_SCHATTEN_APP = True/PV_SCHATTEN_APP = False/' start.py (das Overlay verfaellt nach PV_FAKTOR_VERFALL_S)


def pv_faktor_standort(ad):
    """PV_FAKTOR_APP_V1: -> {'plan': eid, 'ist': eid, 'kennung', 'vorlage'} oder None (keine PV oder keine Tagesmessung). vorlage: die HA-Vorlage des Faktors lebt hier --
    dann legt die App keinen eigenen, lernt aus denselben Tagen aber den Schatten (PV_SCHATTEN_V1). Ein kaputter Standort -> None. Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_, pv_faktor as pf_
        a_.neu_laden()
        vorlage_ = 'pv.faktor_7t' not in a_.ohne_vorlage()
        if (vorlage_ and not PV_SCHATTEN_APP) or not a_.hat_platz('pv'):
            return None
        with open(os.path.join(ad, 'anlage.json'), encoding='utf-8') as fh:
            s_ = json.load(fh)
        so_ = {'plan': a_.ent('aus.zeitreihe_plan_48h'), 'ist': a_.ent('pv.heute_kwh'), 'kennung': pf_.schluessel(s_), 'akku': a_.hat_platz('hausakku'), 'vorlage': vorlage_}
        for k_, r_ in (('pv_w', 'pv.w'), ('netz_w', 'netz.w')) + ((('soc', 'akku.soc'),) if so_['akku'] else ()):   # PV_ABGEREGELT_V1: daran ist zu sehen, ob der
            try:                                                                                                    # Wechselrichter abregelt; fehlt eine, zaehlt alles
                so_[k_] = a_.ent(r_)
            except Exception:   # noqa: BLE001
                pass
        return so_
    except Exception:   # noqa: BLE001
        return None


def pv_schatten_lauf(stand, pfad, lege, jetzt, tz, out):
    """PV_SCHATTEN_V1: stand = der frische Stand von basis/pv_faktor.py. Setzt out['schatten'] = {'zustand', 'tage', 'geprueft_tage', 'fehler_ohne_kwh', 'fehler_mit_kwh', 'stunden', 'fehler'}.
    Wirft nie: ein Fehler hier kostet nie den 7-Tage-Faktor."""
    s_ = out['schatten'] = {'zustand': None, 'fehler': None}
    try:
        from basis import pv_schatten as ps_
        try:
            with open(pfad, encoding='utf-8') as fh:
                alt_ = json.load(fh)
        except (OSError, ValueError):   # fehlt oder kaputt: von vorn
            alt_ = None
        neu_ = ps_.nachziehen(alt_, stand, jetzt.astimezone(tz).date(), tz)
        if neu_ != alt_:
            try:
                with open(pfad + '.neu', 'w', encoding='utf-8') as fh:
                    json.dump(neu_, fh, sort_keys=True)
                os.replace(pfad + '.neu', pfad)
            except OSError as x_:
                s_['fehler'] = 'Stand nicht schreibbar: %s' % type(x_).__name__
        z_ = ps_.zustand(neu_, jetzt, tz)
        s_.update({k_: z_['attributes'].get(k_) for k_ in ('tage', 'geprueft_tage', 'fehler_ohne_kwh', 'fehler_mit_kwh', 'stunden')}, zustand=z_['state'])
        st_ = lege(ps_.EID, z_)
        if st_ not in (200, 201):
            s_['fehler'] = 'Lesetor HTTP %s' % st_
    except Exception as x:   # noqa: BLE001
        s_['fehler'] = type(x).__name__


def pv_faktor_lauf(standort, pfad, hole, lege, jetzt, tz):
    """PV_FAKTOR_APP_V1: hole(eid) -> Zustand (dict) oder None (wirft); lege(eid, koerper) -> HTTP-Status. Liest und schreibt den Stand in pfad.
    -> {'n', 'status', 'faktor', 'fehler'}. Wirft nie."""
    out = {'n': 0, 'status': None, 'faktor': None, 'fehler': None}
    try:
        from basis import pv_faktor as pf_
        try:
            with open(pfad, encoding='utf-8') as fh:
                alt_ = json.load(fh)
        except (OSError, ValueError):   # fehlt oder kaputt: von vorn
            alt_ = None
        w_ = {}
        for k_ in ('plan', 'ist', 'pv_w', 'netz_w', 'soc'):
            if k_ not in standort:
                continue
            try:
                w_[k_] = hole(standort[k_])
            except Exception as x_:   # noqa: BLE001   eine tote Quelle: dieser Aufruf lernt daraus nichts
                w_[k_] = None
                out['fehler'] = '%s: %s' % (k_, type(x_).__name__)
        neu_ = pf_.nachziehen(alt_ if isinstance(alt_, dict) else None, standort['kennung'], w_['plan'], w_['ist'], jetzt, tz,
                                {'pv': w_.get('pv_w'), 'netz': w_.get('netz_w'), 'soc': w_.get('soc'), 'akku': bool(standort.get('akku'))} if 'netz_w' in standort and 'pv_w' in standort else None)
        if neu_ != alt_:
            try:
                with open(pfad + '.neu', 'w', encoding='utf-8') as fh:
                    json.dump(neu_, fh, sort_keys=True)
                os.replace(pfad + '.neu', pfad)
            except OSError as x_:   # Platte voll: der Faktor von jetzt gilt trotzdem
                out['fehler'] = 'Stand nicht schreibbar: %s' % type(x_).__name__
        if PV_SCHATTEN_APP:
            pv_schatten_lauf(neu_, os.path.join(os.path.dirname(pfad), 'pv_schatten.json'), lege, jetzt, tz, out)
        if standort.get('vorlage'):   # den Faktor legt hier die Vorlage
            out['status'] = 'Vorlage in Home Assistant'
            return out
        z_ = pf_.zustand(neu_, jetzt, tz)
        out.update(status=z_['attributes']['status'], faktor=float(z_['state']))
        st_ = lege(pf_.EID, z_)
        if st_ in (200, 201):
            out['n'] = 1
        else:
            out['fehler'] = 'Lesetor HTTP %s' % st_
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return out


PREIS_PROGNOSE_APP = True   # PREIS_PROGNOSE_APP_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 6): hinter den bekannten Preisen eine Vorhersage statt der Wiederholung des
                            # letzten Tags. Nur mit dynamischem Tarif (Rolle preis.tibber) und dem Ziel preis_prognose = epex_predictor (Vorgabe). Die App holt sie vom EPEX
                            # Predictor (basis/preis_prognose.py), nach aussen gehen nur Preiszone, Tag und Stundenzahl. Der Vergleich mit den echten Preisen laeuft mit,
                            # schaltet aber nichts um: die Wiederholung gilt nur, wenn es keine Vorhersage gibt (NUR_AUSFALL_V1). Rueckweg: sed -i 's/^PREIS_PROGNOSE_APP = True/PREIS_PROGNOSE_APP = False/' start.py (das Overlay verfaellt)
PREIS_PROGNOSE_TAKT_S = 300         # neu legen und vergleichen (ohne Netz)
PREIS_PROGNOSE_HOLEN_S = 3 * 3600   # so oft rechnet der Dienst mit neuem Wetter; hoechstens 8 Abrufe am Tag
PREIS_PROGNOSE_NOCHMAL_S = 1800     # nach einem Fehlschlag
PREIS_PROGNOSE_PASST_NICHT_S = 12 * 3600   # der Preis des Hauses folgt der Boerse nicht: nur zweimal am Tag nachsehen
PREIS_PROGNOSE_VERFALL_S = 3600


def preis_prognose_standort(ad):
    """PREIS_PROGNOSE_APP_V1: -> die Preis-Entity dieses Standorts (Rolle preis.tibber) oder None (fester Tarif, abgewaehlt, kaputter Standort). Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_
        from basis import preis_prognose as pp_
        a_.neu_laden()
        return a_.ent('preis.tibber') if a_.ziel(pp_.ZIEL) == pp_.AN else None
    except Exception:   # noqa: BLE001
        return None


def preis_prognose_lauf(eid, pfad, hole_zustand, hole_land, hole, lege, jetzt, tz, mem=None):
    """PREIS_PROGNOSE_APP_V1: hole_zustand(eid) -> Zustand (wirft), hole_land() -> Land aus HA (wirft), hole(url) -> dict (wirft), lege(eid, koerper) -> HTTP-Status.
    Der Stand (letzte Antwort, Vergleich) liegt in pfad und uebersteht einen Neustart; mem (dict) haelt ihn, falls pfad nicht schreibbar ist: der Dienst wird nie
    oefter gefragt. -> {'n', 'gilt', 'grund', 'vergleich', 'abruf', 'fehler'}. Wirft nie."""
    out = {'n': 0, 'gilt': None, 'grund': None, 'vergleich': None, 'abruf': None, 'fehler': None}
    try:
        from basis import preis_prognose as pp_
        mem = {} if mem is None else mem
        try:
            with open(pfad, encoding='utf-8') as fh:
                alt_ = json.load(fh)
            alt_ = alt_ if isinstance(alt_, dict) and alt_.get('fassung') == pp_.FASSUNG else {}
        except (OSError, ValueError):   # fehlt oder kaputt: von vorn
            alt_ = {}
        alt_ = mem.get('stand') or alt_
        neu_ = dict(alt_, fassung=pp_.FASSUNG)

        def merke():
            if neu_ != mem.get('stand'):
                mem['stand'] = dict(neu_)
                try:
                    with open(pfad + '.neu', 'w', encoding='utf-8') as fh:
                        json.dump(neu_, fh)
                    os.replace(pfad + '.neu', pfad)
                except OSError as x_:   # Platte voll: die Vorhersage von jetzt gilt trotzdem
                    out['fehler'] = 'Stand nicht schreibbar: %s' % type(x_).__name__
        zh_ = hole_zustand(eid); zo_ = pp_.zonen(zh_)   # ZONEN_V1: Preis nach Uhrzeit, z. B. zeitvariables Netzentgelt
        E_ = pp_.echte(zh_, jetzt, tz)   # zuerst der Preis des Hauses: ohne ihn wird nicht geholt
        grund_, land_ = None if E_ else 'Dein Strompreis ist gerade nicht lesbar', None
        try:
            land_ = hole_land()
            neu_['zone'] = pp_.zone(land_)
            if neu_['zone'] is None:
                grund_ = 'Keine Vorhersage f\u00fcr dieses Land (%s)' % str(land_)[:8]
        except Exception:   # noqa: BLE001   Home Assistant antwortet nicht: die Zone von vorher
            if not neu_.get('zone'):
                grund_ = 'Land unbekannt, Home Assistant antwortet nicht'
        kenn_ = '%s|%s' % (neu_.get('zone'), eid) + ('|' + json.dumps(zo_, sort_keys=True) if zo_ else '')
        if neu_.get('zone') != alt_.get('zone'):
            for k_ in ('antwort', 'abruf', 'geholt', 'versuch'):
                neu_.pop(k_, None)
        if neu_.get('kennung') != kenn_:   # andere Zone oder andere Preis-Entity: die Umrechnung gilt nicht mehr
            for k_ in ('umrechnung', 'passt_nicht'):
                neu_.pop(k_, None)
            neu_['kennung'] = kenn_
        um_ = jetzt.timestamp()

        def alter_(k_):
            w_ = neu_.get(k_)
            return um_ - w_ if isinstance(w_, (int, float)) and 0 <= um_ - w_ else 1e12
        if grund_ is None and alter_('geholt') >= (PREIS_PROGNOSE_PASST_NICHT_S if neu_.get('passt_nicht') else PREIS_PROGNOSE_HOLEN_S) and alter_('versuch') >= PREIS_PROGNOSE_NOCHMAL_S:
            neu_['versuch'] = um_
            try:
                a_ = hole(pp_.url(neu_['zone'], jetzt, tz))
                pp_.reihe(a_)   # wirft, wenn sie nicht taugt: dann gilt die alte weiter
                neu_.update(antwort={'s': a_['s'], 't': a_['t']}, abruf=jetzt.astimezone(tz).isoformat(timespec='seconds'), geholt=um_, versuch=None)
                neu_.pop('passt_nicht', None)
            except Exception as x_:   # noqa: BLE001
                out['fehler'] = ('Abruf: %s: %s' % (type(x_).__name__, x_))[:120]
            merke()   # gleich: was danach auch geschieht, der Abruf zaehlt
        V_, u_ = {}, None
        if grund_ is None:
            try:
                R_ = pp_.reihe(neu_['antwort']) if neu_.get('antwort') and not pp_.zu_alt(neu_.get('abruf'), jetzt) else None
            except ValueError:   # der gemerkte Stand ist kaputt
                R_ = None
            if R_ is None:   # beim naechsten Lauf neu holen (die Sperre nach einem Fehlschlag gilt weiter)
                neu_.pop('antwort', None); neu_.pop('geholt', None)
                grund_ = 'Der Vorhersage-Dienst antwortet nicht'
            elif neu_.get('passt_nicht'):
                grund_ = pp_.NICHT_GENAU
            else:
                ab_ = datetime.datetime.fromisoformat(neu_['abruf']).timestamp()
                Eo_ = pp_.mit_zonen(E_, zo_, tz, -1)
                u_ = pp_.umrechnen(R_, Eo_, ab_, neu_.get('umrechnung'))
                if 'grund' in u_:
                    grund_ = u_['grund']
                    if grund_ == pp_.NICHT_GENAU:   # Zeitzonen-Tarif u. ae.: seltener fragen
                        neu_['passt_nicht'] = True
                        neu_.pop('umrechnung', None)
                else:
                    neu_['umrechnung'] = u_
                    V_ = pp_.mit_zonen(pp_.dahinter(R_, Eo_, u_), zo_, tz)
        neu_['vergleich'] = pp_.nachziehen(neu_.get('vergleich'), kenn_, E_, V_, tz, datetime.datetime.fromisoformat(neu_['abruf']).timestamp() if V_ else None)
        merke()
        ur_ = pp_.urteil(neu_['vergleich'])
        z_ = pp_.zustand(V_, u_, ur_, neu_.get('abruf'), jetzt, tz, grund_)
        out.update(gilt=z_['state'] == 'gilt', grund=z_['attributes']['grund'], vergleich=ur_, abruf=neu_.get('abruf'))
        st_ = lege(pp_.EID, z_)
        if st_ in (200, 201):
            out['n'] = 1
        else:
            out['fehler'] = 'Lesetor HTTP %s' % st_
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return out


BOERSENPREIS_APP = True   # BOERSENPREIS_APP_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV): nennt die Normierung des Standorts sensor.es_boersenpreis als Quelle (dynamischer
                          # Tarif ohne Preisquelle in Home Assistant), holt die App den Boersenpreis von Energy-Charts (basis/boersenpreis.py) und legt ihn als
                          # Overlay ins Lesetor. Ohne diese Normierung: kein Abruf (Referenzstandort zeichengleich).
                          # Rueckweg: sed -i 's/^BOERSENPREIS_APP = True/BOERSENPREIS_APP = False/' start.py
BOERSENPREIS_TAKT_S = 3600        # Preise stehen einen Tag vorher fest: steht morgen schon da, wird bis Mitternacht nur neu gelegt, nicht geholt
BOERSENPREIS_NOCHMAL_S = 600      # nach einem Fehlschlag (Energy-Charts erlaubt 2 Abfragen je Minute)
BOERSENPREIS_VERFALL_S = 4 * 3600


def boersenpreis_normierung(ad):
    """BOERSENPREIS_APP_V1: die Normierung des Standorts ad (dict) oder {}; ein kaputter Standort -> {} (den Befund nennt pruefe()). Wirft nie."""
    try:
        with open(os.path.join(ad, 'anlage.json'), encoding='utf-8') as f:
            A_ = json.load(f)
        n_ = A_.get('normierung')
        n_ = n_ if isinstance(n_, dict) else {}
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import boersenpreis as bp_
        if bp_.fuer_einspeisung(A_):   # EINSPEISE_WERT_V1: der Plan braucht die Viertel mit negativem Preis auch bei festem Tarif
            n_ = dict(n_, _einspeisung={'quelle': bp_.EID})
        return n_
    except Exception:   # noqa: BLE001
        return {}


def boersenpreis_lauf(normierung, alt, hole_land, hole, lege, jetzt, tz):
    """BOERSENPREIS_APP_V1: alt = {'R', 'abruf'} vom letzten guten Abruf oder None. hole_land() -> Land aus HA (wirft), hole(url) -> dict (wirft),
    lege(eid, koerper) -> HTTP-Status. Scheitert der Abruf, gilt die alte Reihe weiter, solange sie die Zeit jetzt deckt (Preise aendern sich nicht mehr).
    -> {'n', 'eids', 'gruende', 'fehler', 'geholt', 'speicher'}. Ohne passende Normierung nichts. Wirft nie."""
    out = {'n': 0, 'eids': [], 'gruende': [], 'fehler': None, 'geholt': False, 'speicher': alt}
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import boersenpreis as bp_
        if not bp_.gewollt(normierung):
            return out
        if not (alt and bp_.deckt_morgen(alt['R'], jetzt, tz) and bp_.deckt_rest(alt['R'], jetzt, tz)):
            try:
                g_ = bp_.land_fehler(hole_land())
                if g_:
                    out['gruende'].append(g_)
                    return out
                alt = {'R': bp_.dazu((alt or {}).get('R'), bp_.reihe(hole(bp_.url(jetzt, tz))), jetzt, tz), 'abruf': jetzt.astimezone(tz).isoformat(timespec='seconds')}
                out['speicher'], out['geholt'] = alt, True
            except Exception as x_:   # noqa: BLE001
                out['gruende'].append(('%s: %s' % (type(x_).__name__, x_))[:120])
        z = bp_.zustand((alt or {}).get('R'), jetzt, tz, (alt or {}).get('abruf'))
        if z['state'] == 'unavailable':
            out['gruende'].append(str(z['attributes'].get('grund'))[:120])
            return out
        if not bp_.deckt_rest(alt['R'], jetzt, tz):
            out['gruende'].append('Boersenpreis: Viertel von heute fehlen')
        c = lege(bp_.EID, z)
        if c in (200, 201):
            out['n'], out['eids'] = 1, [bp_.EID]
        else:
            out['gruende'].append('%s: Lesetor HTTP %s' % (bp_.EID, c))
    except Exception as x:   # noqa: BLE001
        out['fehler'] = type(x).__name__
    return out


def evcc_steller(sw):
    """EVCC_RAHMEN_APP_V1: der Steller, mit dem ein evcc-Stellweg der App getestet und gefuehrt wird. Rein."""
    return EVCC_RAHMEN_STELLER if sw == EVCC_RAHMEN_STELLWEG else EVCC_WAERME_STELLER


def evcc_waerme_stellwege(ad):
    """EVCC_WAERME_APP_V1: die Stellwege des Standorts ad, die evcc allein stellt (Katalog stellwege.<sw>.allein.evcc und Steller evcc laut
    basis.anlage) -> {stellweg: nicht_scharf-Grund bzw. Befund von pruefe() an diesem Stellweg, oder None}. Ohne Schalter, ohne evcc oder bei einem Fehler: {}. Wirft nie."""
    if not (GERAETE_TREIBER and EVCC_WAERME_APP):
        return {}
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_
        a_.neu_laden()
        K = a_.katalog().get('stellwege') or {}
        ns = a_.nicht_scharf()
        out, bef = {}, None
        for n_, x_ in sorted(K.items()):
            if isinstance(x_, dict) and isinstance(x_.get('allein'), dict) and isinstance(x_['allein'].get(EVCC_WAERME_STELLER), dict):
                if a_.stellweg(n_).get('steller') == EVCC_WAERME_STELLER:
                    bef = a_.pruefe() if bef is None else bef   # ALLEIN_V1: ein Befund am Stellweg (z. B. Ziel netz_fuer_wp nie) sperrt wie nicht_scharf
                    b_ = [x for x in bef if x.startswith('Stellweg %s:' % n_)]
                    out[n_] = (ns.get(n_) if isinstance(ns, dict) else None) or (b_[0][:200] if b_ else None)
        if EVCC_RAHMEN_APP and isinstance(K.get(EVCC_RAHMEN_STELLWEG), dict) and a_.stellweg(EVCC_RAHMEN_STELLWEG).get('steller') == EVCC_RAHMEN_STELLER:   # EVCC_RAHMEN_APP_V1
            bef = a_.pruefe() if bef is None else bef
            b_ = [x for x in bef if x.startswith('Stellweg %s:' % EVCC_RAHMEN_STELLWEG)]
            out[EVCC_RAHMEN_STELLWEG] = (ns.get(EVCC_RAHMEN_STELLWEG) if isinstance(ns, dict) else None) or (b_[0][:200] if len(b_) else None)
        if AKKU_EVCC_APP and isinstance(K.get(AKKU_EVCC_STELLWEG), dict) and a_.stellweg(AKKU_EVCC_STELLWEG).get('steller') == EVCC_WAERME_STELLER:   # AKKU_EVCC_APP_V1
            bef = a_.pruefe() if bef is None else bef
            b_ = [x for x in bef if x.startswith('Stellweg %s:' % AKKU_EVCC_STELLWEG)]
            out[AKKU_EVCC_STELLWEG] = (ns.get(AKKU_EVCC_STELLWEG) if isinstance(ns, dict) else None) or (b_[0][:200] if len(b_) else None)
        return out
    except Exception:   # noqa: BLE001
        return {}


def geraet_test_bestanden(sw, ordner=None, jetzt=None, steller=None):
    """GERAETE_TREIBER_V1: der juengste bestandene Stellweg-Test des Stellwegs sw fuer den Steller ha_profil (wie motor.py test_bestanden: Fassung
    STELLWEG_TEST_V1, ergebnis bestanden, mtime -300 s .. 30 Tage; nur einfache Dateien) -> iso der mtime oder None. Wirft nie."""
    ordner = ordner or GERAETE_TEST_ORDNER
    jetzt = time.time() if jetzt is None else jetzt
    best = None
    try:
        namen = sorted(os.listdir(ordner))
    except OSError:
        return None
    for n_ in namen:
        if not n_.endswith('.json'):
            continue
        q = os.path.join(ordner, n_)
        try:
            st_ = os.lstat(q)
            if not stat.S_ISREG(st_.st_mode) or st_.st_size > 262144:
                continue
            with open(q, 'rb') as f:
                B = json.loads(f.read(262145).decode('utf-8'))
        except (OSError, ValueError, UnicodeDecodeError):
            continue
        if (isinstance(B, dict) and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('ergebnis') == 'bestanden' and B.get('stellweg') == sw
                and B.get('steller') == (steller or GERAETE_STELLER) and -GERAETE_TEST_VOR_S <= jetzt - st_.st_mtime <= GERAETE_TEST_TAGE * 86400):   # EVCC_WAERME_APP_V1: steller
            best = st_.st_mtime if best is None or st_.st_mtime > best else best
    return datetime.datetime.fromtimestamp(best).astimezone().isoformat(timespec='seconds') if best is not None else None


def motor_eintrag_an(sw, ordner=None):
    """AKKU_EVCC_APP_V1: hat der Betreiber den Stellweg sw eingeschaltet (scharf.json des Motors, Eintrag true)? Fehlt oder unlesbar: nein. Wirft nie."""
    try:
        with open(os.path.join(ordner or GERAETE_MOTOR_ORDNER, 'scharf.json'), 'rb') as f:
            e = json.loads(f.read(262145).decode('utf-8'))['stellwege'].get(sw)
        return isinstance(e, dict) and e.get('scharf') is True
    except Exception:   # noqa: BLE001
        return False


def treiber_ordner_fremd(uid):
    """AKKU_EVCC_APP_V1: gehoert treiber/ oder ein Ordner darin nicht dem Nutzer der Kette (eben erst als root angelegt)?"""
    w = os.path.join(KETTE, 'treiber')
    return any(os.lstat(p).st_uid != uid for p in [w] + [os.path.join(w, n) for n in os.listdir(w)] if not os.path.islink(p) and os.path.isdir(p))


def akku_laden_geprueft(ordner=None, jetzt=None):
    """AKKU_EVCC_APP_V1: sagt der juengste Schalt-Test des Hausakkus ueber evcc, der etwas darueber sagt, dass er aus dem Netz laedt? Wirft nie."""
    ordner, jetzt, best = ordner or GERAETE_TEST_ORDNER, time.time() if jetzt is None else jetzt, (None, None)
    try:
        for n_ in os.listdir(ordner):
            q = os.path.join(ordner, n_)
            try:
                st_ = os.lstat(q)
                if not n_.endswith('.json') or not stat.S_ISREG(st_.st_mode) or not -GERAETE_TEST_VOR_S <= jetzt - st_.st_mtime <= GERAETE_TEST_TAGE * 86400:
                    continue
                with open(q, 'rb') as f:
                    B = json.loads(f.read(262145).decode('utf-8'))
                if (B.get('fassung'), B.get('stellweg'), B.get('steller')) == ('STELLWEG_TEST_V1', AKKU_EVCC_STELLWEG, 'evcc') and B.get('laden') in ('bestanden', 'gescheitert', 'kann nicht') \
                        and (best[0] is None or st_.st_mtime > best[0]):
                    best = (st_.st_mtime, B['laden'])
            except Exception:   # noqa: BLE001
                continue
    except OSError:
        pass
    return best[1] == 'bestanden'


def geraete_merker(kette=None):
    """GERAETE_TREIBER_V1: die Marker, die die App fuer Geraete angelegt hat (<data>/geraete_marker.json, ausserhalb des Kettenheims; vor dem
    Anlegen geschrieben) -> Menge der rels. Fehlt oder fremd: leer. Wirft nie."""
    try:
        with open(os.path.join(os.path.dirname(kette or KETTE), GERAETE_MERKER), encoding='ascii') as f:
            d = json.loads(f.read(65536))
        if isinstance(d, dict) and d.get('fassung') == 'GERAETE_MARKER_V1' and isinstance(d.get('rels'), list):
            return {r_ for r_ in d['rels'] if isinstance(r_, str) and _GERAETE_MARKER.match(r_)}
    except (OSError, ValueError, UnicodeDecodeError):
        pass
    return set()


def geraete_merker_setzen(rels, kette=None):
    """GERAETE_TREIBER_V1: den Merker atomar schreiben (leer: Datei weg)."""
    p = os.path.join(os.path.dirname(kette or KETTE), GERAETE_MERKER)
    if not rels:
        if os.path.lexists(p):
            os.remove(p)
        return
    _atomar_json(p, {'fassung': 'GERAETE_MARKER_V1', 'rels': sorted(rels)})


def geraete_tests_holen(stellwege, konfig=None, ziel=None):
    """GERAETE_TEST_KONFIG_V1: bestandene Stellweg-Tests der Geraete-Stellwege aus <Konfigurationsordner>/stellweg_test/ (nur
    <stempel>_<stellweg>_bericht.json, einfache Datei bis 256 kB, Fassung STELLWEG_TEST_V1, dieser Stellweg, Steller ha_profil, ergebnis bestanden)
    nach /data/einrichtung/stellweg_test (atomar, mtime der Quelle) -- dort lesen der Motor (POST /api/v1/scharf) und der Lauf (Marker). Der
    Konfigurationsordner ist fuer die App nur lesbar; der Betreiber legt den Bericht dorthin (werkzeug/stellweg_test_ha.py). -> Zahl der neuen. Wirft nie."""
    q, z = os.path.join(konfig or KONFIG, GERAETE_TEST_KONFIG), ziel or GERAETE_TEST_ORDNER
    if not stellwege:
        return 0
    try:
        namen = sorted(os.listdir(q))
    except OSError:
        return 0
    muster = re.compile(r'^[A-Za-z0-9_.+-]{1,80}_(%s)_bericht\.json\Z' % '|'.join(re.escape(x) for x in sorted(stellwege)))
    n = 0
    for f in namen:
        m = muster.match(f)
        if not m:
            continue
        if TESTS_VERWORFEN and os.path.lexists(os.path.join(DATA, 'anlage', 'sicherung_app', 'tests', f)):   # TESTS_VERWORFEN_V1: der Motor hat ihn verworfen
            continue
        try:
            st_ = os.lstat(os.path.join(q, f))
            if not stat.S_ISREG(st_.st_mode) or st_.st_size > 262144:
                continue
            with open(os.path.join(q, f), 'rb') as fh:
                b = fh.read(262145)
            B = json.loads(b.decode('utf-8'))
            if not (isinstance(B, dict) and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('stellweg') == m.group(1) and (B.get('steller') in (GERAETE_STELLER, EVCC_WAERME_STELLER)
                                                                                                                        or (EVCC_RAHMEN_APP and m.group(1) == EVCC_RAHMEN_STELLWEG and B.get('steller') == EVCC_RAHMEN_STELLER))   # EVCC_WAERME_APP_V1; EVCC_RAHMEN_APP_V1
                    and B.get('ergebnis') == 'bestanden'):
                continue
            zp = os.path.join(z, f)
            try:
                zs = os.lstat(zp)
                if stat.S_ISREG(zs.st_mode) and int(zs.st_mtime) == int(st_.st_mtime) and open(zp, 'rb').read(262145) == b:
                    continue
            except OSError:
                pass
            os.makedirs(z, exist_ok=True)
            with open(zp + '.neu', 'wb') as fh:
                fh.write(b)
            os.utime(zp + '.neu', (st_.st_mtime, st_.st_mtime))
            os.replace(zp + '.neu', zp)
            n += 1
        except (OSError, ValueError, UnicodeDecodeError):
            continue
    return n


def test_eigen_best(sw, jetzt=None, ordner=None):
    """TEST_EIGEN_V1: mtime des juengsten bestandenen Tests von sw mit Steller eigen in /data/einrichtung/stellweg_test (Vertrag wie motor.py
    _test_best: Fassung STELLWEG_TEST_V1, ergebnis bestanden, mtime -300 s .. 30 Tage) -> float oder None. Wirft nie."""
    z, jetzt = ordner or GERAETE_TEST_ORDNER, time.time() if jetzt is None else jetzt
    best = None
    try:
        namen = sorted(os.listdir(z))
    except OSError:
        return None
    for f in namen:
        if not f.endswith('_%s_bericht.json' % sw):
            continue
        try:
            st_ = os.lstat(os.path.join(z, f))
            if not stat.S_ISREG(st_.st_mode) or st_.st_size > TEST_EIGEN_MAX_B:
                continue
            with open(os.path.join(z, f), 'rb') as fh:
                B = json.loads(fh.read(TEST_EIGEN_MAX_B + 1).decode('utf-8'))
        except (OSError, ValueError, UnicodeDecodeError):
            continue
        if (isinstance(B, dict) and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('stellweg') == sw and B.get('steller') == 'eigen'
                and B.get('ergebnis') == 'bestanden' and -GERAETE_TEST_VOR_S <= jetzt - st_.st_mtime <= GERAETE_TEST_TAGE * 86400):
            best = st_.st_mtime if best is None or st_.st_mtime > best else best
    return best


def test_eigen_schlecht(sw, jetzt=None):
    """TEST_SCHLECHT_V1 (22.12.2026): mtime des juengsten NICHT bestandenen Tests von sw mit Steller eigen im Kettenheim -> float oder None. self.te
    vergisst ihn beim Neustart; app_standort (TEST_APP_V1) laesst einen aelteren bestandenen Test dann nicht gelten. Wirft nie."""
    jetzt, schlecht = time.time() if jetzt is None else jetzt, None
    try:
        namen = os.listdir(os.path.join(KETTE, TEST_EIGEN_ORDNER_REL))
    except OSError:
        return None
    for f in sorted(namen):
        if not re.match(r'^[0-9]{8}_[0-9]{6}_%s_bericht\.json\Z' % re.escape(sw), f):
            continue
        try:
            with os.fdopen(_heim_datei_fd(TEST_EIGEN_ORDNER_REL + '/' + f), 'rb') as fh:
                mt = os.fstat(fh.fileno()).st_mtime
                B = json.loads(fh.read(TEST_EIGEN_MAX_B + 1).decode('utf-8'))
        except Exception:   # noqa: BLE001
            continue
        if (isinstance(B, dict) and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('stellweg') == sw and B.get('steller') == 'eigen'
                and isinstance(B.get('ergebnis'), str) and B['ergebnis'] != 'bestanden' and mt - jetzt <= GERAETE_TEST_VOR_S):
            schlecht = mt if schlecht is None or mt > schlecht else schlecht
    return schlecht


def test_laeuft(eigen=None, jetzt=None):
    """TEST_LAEUFT_V1 (22.12.2026): laeuft gerade ein Stellweg-Test? -> {stellweg, von app|motor, bis} (bei mehreren der mit dem spaetesten Ende) oder None.
    eigen: der Test der App selbst (Schatten.tl); dazu jede gueltige treiber/<stellweg>/test.json im Kettenheim (Vertrag TEST_SPERRE_V1) und jeder
    Schalt-Test, den der Motor gestartet hat (sein test_lauf.json, phase laeuft; der erste Test ueber evcc schreibt keine test.json). Nach bis gilt nichts mehr -- ein liegen gebliebener Eintrag haelt nie laenger als ein Test. Wirft nie."""
    jetzt = time.time() if jetzt is None else jetzt
    L = []
    def nimm(sw, von, bis):
        b = datetime.datetime.fromisoformat(bis)
        if b.tzinfo is not None and 0 < b.timestamp() - jetzt <= TEST_EIGEN_ZEIT_S:
            L.append((b.timestamp(), {'stellweg': sw, 'von': von, 'bis': bis}))
    try:
        if eigen:
            nimm(eigen['stellweg'], 'app', eigen['bis'])
    except Exception:   # noqa: BLE001
        pass
    try:
        namen = sorted(os.listdir(os.path.join(KETTE, 'treiber')))
    except OSError:
        namen = []
    for sw in namen:
        try:
            t = json.loads(_heim_lesen('treiber/%s/test.json' % sw)[:65536].decode('utf-8'))
            if t.get('fassung') == 'STELLWEG_TEST_V1' and t.get('stellweg') == sw:
                nimm(sw, 'motor', t['bis'])
        except Exception:   # noqa: BLE001 -- keine oder keine lesbare Test-Datei
            continue
    try:
        with open(TEST_MOTOR, 'rb') as f:
            T = json.loads(f.read(TEST_EIGEN_MAX_B).decode('utf-8'))
        T = T['stellwege'] if T.get('fassung') == 'TEST_LAUF_V1' else {}
    except Exception:   # noqa: BLE001 -- noch nie ein Test
        T = {}
    for sw, e in (T.items() if isinstance(T, dict) else ()):
        try:
            if e.get('phase') == 'laeuft':
                nimm(sw, 'motor', (datetime.datetime.fromisoformat(e['start']) + datetime.timedelta(seconds=TEST_EIGEN_ZEIT_S)).isoformat(timespec='seconds'))
        except Exception:   # noqa: BLE001
            continue
    return max(L, key=lambda x: x[0])[1] if L else None


def test_eigen_faellig(sw, lt, jetzt, versuch=None, best=None, abstand=None):
    """TEST_EIGEN_V1 (rein): ist der Test von sw jetzt dran? Minute % 15 == TEST_EIGEN_MINUTE, Ortsstunde im Fenster, kein Versuch in der letzten
    Stunde, der juengste bestandene Test fehlt oder ist mindestens TEST_EIGEN_AB_TAGE alt. -> (bool, Grund)"""
    f_ = TEST_EIGEN_FENSTER.get(sw)
    if f_ is None:
        return False, 'kein Test der App fuer %s' % sw
    if lt.tm_min % 15 != TEST_EIGEN_MINUTE:
        return False, 'nicht die Minute'
    if not f_[0] <= lt.tm_hour < f_[1]:
        return False, 'ausserhalb %d-%d Uhr' % f_
    if versuch is not None and jetzt - versuch < (TEST_EIGEN_ABSTAND_S if abstand is None else abstand):
        return False, 'letzter Versuch vor %.0f min' % ((jetzt - versuch) / 60.0)
    if best is not None and jetzt - best < TEST_EIGEN_AB_TAGE * 86400:
        return False, 'bestanden vor %.0f Tagen' % ((jetzt - best) / 86400.0)
    return True, 'kein bestandener Test' if best is None else 'Test %.0f Tage alt' % ((jetzt - best) / 86400.0)


def test_eigen_kein_test(sw):
    """TEST_EIGEN_V1 (APP_START_V48, Paket 39): meldete der juengste Lauf des Werkzeugs KEIN TEST (eine Vorbedingung fehlte, nichts gestellt)? -> Grund
    oder None. Dann gilt der kurze Abstand (TEST_EIGEN_ABSTAND_S) statt der Pause nach einem Fehlschlag: das Fenster des Tages reicht sonst nicht. Wirft nie."""
    try:
        with os.fdopen(_heim_datei_fd('einrichtung/stellweg_test_%s.log' % sw), 'rb') as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - 16384))
            z = f.read(16384).decode('utf-8', 'replace').splitlines()
        k = max([i for i, x in enumerate(z) if x.startswith('== STELLWEG_TEST_V')] or [0])
        g = next((x.split(': ', 1)[-1] for x in z[k:] if re.match(r'STELLWEG_TEST_V[0-9]+ KEIN TEST ', x)), None)
        return ''.join(c for c in g if c.isprintable())[:200] if g is not None else None
    except Exception:   # noqa: BLE001
        return None


def test_eigen_holen(sw, ziel=None, kette=None, seit=None):
    """TEST_EIGEN_V1: die bestandenen Berichte von sw (Steller eigen) aus dem Kettenheim (TEST_EIGEN_ORDNER_REL, nur <stempel>_<sw>_bericht.json,
    einfache Datei bis 256 kB, Fassung STELLWEG_TEST_V1, ergebnis bestanden) nach /data/einrichtung/stellweg_test (atomar, mtime der Quelle) --
    dort liest sie der Motor (test_bestanden). Nie einem Verweis folgen (auch kein Elternglied), nie blockieren (FIFO). seit: nur Berichte mit
    mtime >= seit (dieser Lauf; Zweitpruefer 3: ein alter oder fremd abgelegter Bericht zaehlt nicht). -> Zahl der neuen. Wirft nie."""
    z = ziel or GERAETE_TEST_ORDNER
    q = os.path.join(kette or KETTE, TEST_EIGEN_ORDNER_REL)
    muster = re.compile(r'^[0-9]{8}_[0-9]{6}_%s_bericht\.json\Z' % re.escape(sw))
    try:
        if os.path.islink(q) or not os.path.isdir(q) or os.path.realpath(q) != os.path.join(os.path.realpath(kette or KETTE), TEST_EIGEN_ORDNER_REL):
            return 0
        namen = sorted(os.listdir(q))
    except OSError:
        return 0
    n = 0
    try:   # ein Rest eines abgebrochenen Schreibens in /data haelt sonst T4 an (Zweitpruefer 4)
        for f in os.listdir(z):
            if muster.match(f[:-4]) and f.endswith('.neu') and stat.S_ISREG(os.lstat(os.path.join(z, f)).st_mode):
                os.remove(os.path.join(z, f))
    except OSError:
        pass
    for f in namen:
        if not muster.match(f):
            continue
        try:
            fd = os.open(os.path.join(q, f), os.O_RDONLY | _O_HEIM)   # O_NOFOLLOW, O_NONBLOCK (Zweitpruefer 1: ein FIFO blockiert nie)
            with os.fdopen(fd, 'rb') as fh:
                st_ = os.fstat(fh.fileno())
                if not stat.S_ISREG(st_.st_mode) or st_.st_size > TEST_EIGEN_MAX_B or st_.st_nlink != 1 or (seit is not None and st_.st_mtime < seit):
                    continue
                b = fh.read(TEST_EIGEN_MAX_B + 1)
            B = json.loads(b.decode('utf-8'))
            if not (isinstance(B, dict) and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('stellweg') == sw and B.get('steller') == 'eigen'
                    and B.get('ergebnis') == 'bestanden'):
                continue
            zp = os.path.join(z, f)
            try:
                zs = os.lstat(zp)
                if stat.S_ISREG(zs.st_mode) and int(zs.st_mtime) == int(st_.st_mtime) and open(zp, 'rb').read(TEST_EIGEN_MAX_B + 1) == b:
                    continue
            except OSError:
                pass
            os.makedirs(z, exist_ok=True)
            with open(zp + '.neu', 'wb') as fh:
                fh.write(b)
            os.utime(zp + '.neu', (st_.st_mtime, st_.st_mtime))
            os.replace(zp + '.neu', zp)
            n += 1
        except (OSError, ValueError, UnicodeDecodeError):
            continue
    return n


def geraete_tor_noetig(ad=None):
    """RUECKZUG_V1: braucht der Rueckzug das Schreibtor (eigener Standort mit einem Geraet mit Steller ha_profil -- auch mit Schalter aus)? Wirft nie."""
    if not GERAETE_TREIBER:
        return False
    try:
        ad = ad or os.path.join(DATA, 'anlage')
        with open(os.path.join(ad, 'anlage.json'), encoding='utf-8') as f:
            if t4_art(json.loads(f.read())) != 'eigen':
                return False
        T = geraete_tab(ad)   # T4_PROFIL_V1 (Paket 8, 0.16.1): ein Geraet mit Profil (WP) loest nur mit basis.anlage auf
        return any(e.get('app') for e in (T or {}).get('geraete') or [])
    except Exception:   # noqa: BLE001
        return False


def geraete_marker_rels(ad=None, kette=None):
    """GERAETE_TREIBER_V1: die Treiber-Marker, die von der App stammen koennen -- treiber/<stellweg>/SCHARF_OK je Geraet mit Steller ha_profil
    (woertlich im Standort) und jeder Name im Merker (die App legte ihn an; auch nach einer Aenderung des Standorts) -- nie die von d2 und der
    Gruppe. Ein anderer Marker bleibt fremd (T4)."""
    ad, kette = ad or os.path.join(os.path.dirname(kette or KETTE), 'anlage'), kette or KETTE
    T = geraete_tab(ad) if GERAETE_TREIBER else None   # T4_PROFIL_V1
    rels = {'treiber/%s/SCHARF_OK' % e['stellweg'] for e in (T or {}).get('geraete') or [] if e.get('app') and e.get('stellweg')}
    rels |= {'treiber/%s/SCHARF_OK' % s_ for s_ in evcc_waerme_stellwege(ad)}   # EVCC_WAERME_APP_V1
    rels |= geraete_merker(kette)
    eigen = {r_.split('/')[1] for r_ in ABGELEITET_ALLE if r_.startswith('treiber/')} | {STELLWEG_APP} | set(GRUPPE_KENNT)
    return sorted(r_ for r_ in rels if _GERAETE_MARKER.match(r_) and _GERAETE_MARKER.match(r_).group(1) not in eigen)


def t4_geraete(anlage_dir, d):
    """GERAETE_T4_V1: -> die Geraete-Stellwege mit Steller ha_profil (woertlich im Standort-Text), die nicht in nicht_scharf stehen. Die Laufzeit
    prueft je Lauf noch einmal mit basis.anlage (geraete_tab)."""
    if not (GERAETE_TREIBER and STELLEN):
        return []
    T = geraete_tab(anlage_dir)   # T4_PROFIL_V1 (Echtfall 13.12. 17:38: ohne basis.anlage war die WP kein Geraet der App -> T4 verweigert)
    ns = d.get('nicht_scharf') if isinstance(d.get('nicht_scharf'), dict) else {}
    ev = [s_ for s_ in evcc_waerme_stellwege(anlage_dir) if s_ not in ns]   # EVCC_WAERME_APP_V1: ein Stellweg, den evcc allein stellt, zaehlt wie ein Geraet
    return sorted({e['stellweg'] for e in (T or {}).get('geraete') or [] if e.get('app') and e['stellweg'] not in ns} | set(ev))


def t4_berichte(w, files, dirs, data_dir, SW):
    """T4_BERICHTE_V1: liegt im Ordner der Schalt-Tests (der App oder der Kette) nur, was ein Schalt-Test an einem Stellweg des Katalogs oder an einem Geraet
    hinterlaesst? Am Haus ohne Rechner prueft der Mensch, bevor er einschaltet, und kann danach zuruecknehmen: dann steht der Stellweg in nicht_scharf und sein Bericht
    liegt da. Ein Bericht allein gibt nichts frei -- das tun nur nicht_scharf, der Schalter und der Marker. Wirft nie."""
    try:
        ke_ = os.path.realpath(w) == os.path.realpath(os.path.join(data_dir, 'kette', TEST_EIGEN_ORDNER_REL))
        if dirs or not (ke_ or os.path.realpath(w) == os.path.realpath(os.path.join(data_dir, 'einrichtung', 'stellweg_test'))):
            return False
        namen = [re.escape(x) for x in TEST_EIGEN_FENSTER] if ke_ else [re.escape(x) for x in SW] + ['ding_[a-z0-9_]+']   # im Kettenheim legt nur der eigene Test Berichte ab
        muster = re.compile(r'^[A-Za-z0-9_.+-]+_(?:%s)_(?:bericht\.json|bericht\.txt|sicherung\.json|ausgabe\.txt)(?:\.neu|\.[A-Za-z0-9_]+\.tmp)?\Z' % '|'.join(namen))   # .neu, .tmp: Rest eines Schreibens, das ein Stromausfall abbrach
        return all(muster.match(f) and stat.S_ISREG(os.lstat(os.path.join(w, f)).st_mode) for f in files)
    except (OSError, TypeError):
        return False


def t4_geraete_tests(w, files, dirs, data_dir, g_ger, g_eigen=()):
    """GERAETE_T4_V1: liegt im Ordner w nur, was Stellweg-Tests der Geraete-Stellwege g_ger hinterlassen (in data_dir/einrichtung/stellweg_test,
    einfache Dateien *_<stellweg>_bericht.json|bericht.txt|sicherung.json)? -> bool. TEST_EIGEN_V1: dazu die Tests der App an d2/hausakku/ladeziel
    (g_eigen, nur die eingerichteten) -- in data_dir/einrichtung/stellweg_test und im Kettenheim (data_dir/kette/einrichtung/stellweg_test, dort auch
    *_ausgabe.txt des Werkzeugs)."""
    ke_ = os.path.realpath(w) == os.path.realpath(os.path.join(data_dir, 'kette', TEST_EIGEN_ORDNER_REL)) if TEST_EIGEN else False
    g_ger = list(g_ger) + ([s_ for s_ in g_eigen if s_ in TEST_EIGEN_FENSTER] if TEST_EIGEN else [])
    if ke_:
        g_ger = [s_ for s_ in g_eigen if s_ in TEST_EIGEN_FENSTER]
    if not g_ger or dirs or not (ke_ or os.path.realpath(w) == os.path.realpath(os.path.join(data_dir, 'einrichtung', 'stellweg_test'))):
        return False
    if ke_:
        muster = re.compile(r'^[0-9]{8}_[0-9]{6}_(?:%s)_(?:bericht\.json|bericht\.txt|sicherung\.json|ausgabe\.txt)(?:\.neu)?\Z' % '|'.join(re.escape(x) for x in g_ger))   # .neu: Rest eines abgebrochenen Schreibens (Zweitpruefer 4)
        try:
            return all(muster.match(f) and stat.S_ISREG(os.lstat(os.path.join(w, f)).st_mode) for f in files)
        except OSError:
            return False
    muster = re.compile(r'^[A-Za-z0-9_.+-]+_(?:%s)_(?:bericht\.json|bericht\.txt|sicherung\.json)\Z' % '|'.join(re.escape(x) for x in g_ger))
    try:
        return all(muster.match(f) and stat.S_ISREG(os.lstat(os.path.join(w, f)).st_mode) for f in files)
    except OSError:
        return False


def tibber_lage(konfig=None):
    """LESER_V1 (3c, wie gen24_lage): KONFIG/tibber.json = {"token": "..."} -> (token oder None, Grund oder None). Regulaere Datei bis 4096 Bytes,
    fuer Gruppe und andere nicht lesbar (Modus & 0o077 == 0), genau ein Schluessel token, 20..200 Zeichen ASCII 33..126 ohne " und \\.
    Nie ein Wert im Grund."""
    p = os.path.join(konfig, TIBBER_KONFIG) if konfig else konfig_datei(TIBBER_KONFIG)   # ZUGANG_APP_V1
    try:
        st_ = os.lstat(p)
    except FileNotFoundError:
        return None, '%s fehlt im Konfigurationsordner der App -- tibber schreibt nicht' % TIBBER_KONFIG
    except OSError as x:
        return None, '%s nicht lesbar (%s) -- tibber schreibt nicht' % (TIBBER_KONFIG, type(x).__name__)
    if not stat.S_ISREG(st_.st_mode) or st_.st_size > KONFIG_DATEI_MAX:
        return None, '%s ist keine Datei bis %d Bytes (Verweis?) -- tibber schreibt nicht' % (TIBBER_KONFIG, KONFIG_DATEI_MAX)
    if st_.st_mode & 0o077:
        return None, '%s ist fuer andere lesbar -- Rechte 0600 setzen; tibber schreibt nicht' % TIBBER_KONFIG
    try:
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(KONFIG_DATEI_MAX + 1))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, '%s unlesbar (%s) -- tibber schreibt nicht' % (TIBBER_KONFIG, type(x).__name__)
    if not isinstance(d, dict) or set(d) != {'token'} or not isinstance(d['token'], str) or not TIBBER_TOKEN_FORM.match(d['token']):
        return None, '%s ungueltig (erwartet genau {"token": 20..200 Zeichen ASCII ohne Anfuehrungszeichen und Backslash}) -- tibber schreibt nicht' % TIBBER_KONFIG
    return d['token'], None


def lage_rechner_leser(host, port):
    """LESER_V1 (d), frisch: GET /api/v1/takte und /api/v1/zustand wie lage_rechner_gruppe (ohne Marker) -> (gelesen, {takte: {Schreiber: n},
    gesamt, quelle, grund, um}). Nicht gelesen = alles Unbekannte zaehlt wie ein Takt (hindernis rechner_unbekannt)."""
    info = {'takte': None, 'gesamt': None, 'quelle': None, 'grund': None, 'um': jetzt_iso()}
    try:
        with _OHNE_PROXY.open('http://%s:%d/api/v1/takte' % (host, port), timeout=TAKTE_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('HTTP %s' % r.status)
            t = json.loads(r.read(1048576).decode('utf-8'))
        if not isinstance(t, dict) or t.get('schnittstelle') != 1 or not isinstance(t.get('takte'), list) \
                or not all(isinstance(x_, dict) and isinstance(x_.get('befehl'), str) for x_ in t['takte']):
            raise ValueError('keine Takt-Auskunft')
        c_ = t.get('crontab') if isinstance(t.get('crontab'), dict) else {}
        if not isinstance(c_.get('gelesen_um'), str) or not isinstance(c_.get('md5'), str):
            raise ValueError('Takte noch nicht gelesen')
        with _OHNE_PROXY.open('http://%s:%d/api/v1/zustand' % (host, port), timeout=TAKTE_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('Zustand HTTP %s' % r.status)
            z = json.loads(r.read(1048576).decode('utf-8'))
        zc = z.get('crontab') if isinstance(z, dict) and isinstance(z.get('crontab'), dict) else {}
        zf = z.get('fuehrt') if isinstance(z, dict) and isinstance(z.get('fuehrt'), dict) else {}
        if not (zc.get('quelle') == 'crontab -l' or (z.get('betrieb') == 'fuehrt' and zf.get('crontab_zeilen') == 0 and not zf.get('crontab_fehler'))):
            raise ValueError('cron koennte Takte starten, die die Liste nicht nennt')
        info['takte'] = {n_: sum(1 for x_ in t['takte'] if LESER_JOBS[n_][4].search(x_['befehl'])) for n_ in LESER_JOBS}
        info['takte']['zeitstrahl'] = sum(1 for x_ in t['takte'] if LESER_ZEITSTRAHL_RE.search(x_['befehl']))
        for n_, re_ in MELDE_TAKT_RE.items():   # KETTE_MELDET_V1 / KERN_MELDET_V1 (V12): die Kette und der Kern
            info['takte'][n_] = sum(1 for x_ in t['takte'] if re_.search(x_['befehl']))
        info['takte'][WAECHTER] = sum(1 for x_ in t['takte'] if WAECHTER_TAKT_RE.search(x_['befehl']))   # WAECHTER_MELDET_APP_V1 (V13)
        info['gesamt'], info['quelle'] = len(t['takte']), str(zc.get('quelle'))[:40]
        return True, info
    except urllib.error.HTTPError as x:
        info['grund'] = 'Takte des Rechners unbekannt (HTTP %s) -- zaehlt wie ein Takt' % x.code
    except Exception as x:   # noqa: BLE001
        info['grund'] = 'Takte des Rechners unbekannt (%s) -- zaehlt wie ein Takt' % (str(x)[:80] if isinstance(x, ValueError) else type(x).__name__)
    return False, info


def tor_fassung_ok():
    """TOR_FASSUNG_V1: traegt basis/schreibtor.py im Abbild VERSION = 'SCHREIBTOR_V3' oder hoeher (--schreiber-datei, ZUSTAND_V1)? Wirft nie."""
    try:
        with open(os.path.join(APP, 'basis', 'schreibtor.py'), encoding='ascii', errors='replace') as f:
            m = _TOR_FASSUNG.search(f.read(1 << 20))
        return m is not None and int(m.group(1)) >= 3
    except OSError:
        return False


def eigen_lesen():
    """EIGEN_V1: /data/kette_eigen.json -> {rel: Schreiber}. Fehlt sie: {}. Unlesbar oder fremd: {} und ein Grund (die Stuetze liefert dann wieder alles --
    der alte Stand des Rechners statt des eigenen: schlechter, nie gefaehrlich; der Grund steht im Protokoll). -> (dict, Grund oder None). Wirft nie."""
    try:
        with open(KETTE_EIGEN, encoding='ascii') as f:
            d = json.loads(f.read(65536))
    except FileNotFoundError:
        return {}, None
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return {}, '%s unlesbar (%s)' % (os.path.basename(KETTE_EIGEN), type(x).__name__)
    erlaubt = {r_: n_ for n_, L_ in EIGEN_DATEIEN.items() for r_ in L_}
    if not isinstance(d, dict) or any(erlaubt.get(k_) != v_ for k_, v_ in d.items()):
        return {}, '%s in fremder Form' % os.path.basename(KETTE_EIGEN)
    return dict(d), None


def eigen_setzen(name, an):
    """EIGEN_V1: die Dateien des Schreibers name ein- (an) oder austragen; schreibt nur bei einer Aenderung (atomar). Wirft nie."""
    try:
        d, g_ = eigen_lesen()
        neu = dict(d)
        for r_ in EIGEN_DATEIEN[name]:
            if an:
                neu[r_] = name
            else:
                neu.pop(r_, None)
        if neu != d or g_:
            _atomar_json(KETTE_EIGEN, neu)
            log('EIGEN %s: %d Datei(en) %s%s' % (name, len(EIGEN_DATEIEN[name]), 'eigen -- die Stuetze holt sie nicht mehr' if an else
                                                'wieder vom Rechner (er fuehrt den Takt)', (' (vorher %s)' % g_) if g_ else ''))
    except Exception as x:   # noqa: BLE001
        log('EIGEN %s nicht gesetzt (%s)' % (name, type(x).__name__))


_SCHREIBER_SPERRE = threading.Lock()                     # WAECHTER_MELDET_APP_V1: die Schreiber-Datei hat zwei Teile (zwei Faeden)
_SCHREIBER_HAUPT = {}                                    # ... der Lauf unter der einen Sperre der App (hoechstens einer, wie V11)
_SCHREIBER_NEBEN = {}                                    # ... der Waechter (eigener Faden, nie unter der Sperre der App)


def _schreiber_datei_bilden():
    """WAECHTER_MELDET_APP_V1, unter _SCHREIBER_SPERRE: die Schreiber-Datei genau aus den zwei Teilen (atomar, 0600 root) -- beide leer: weg.
    -> True, wenn sie danach dem Stand entspricht; wirft OSError beim Schreiben."""
    d = {'fassung': 1, 'schreiber': dict(_SCHREIBER_HAUPT, **_SCHREIBER_NEBEN)}
    if not d['schreiber']:
        try:
            os.unlink(SCHREIBTOR_SCHREIBER)
        except FileNotFoundError:
            pass
        return not os.path.lexists(SCHREIBTOR_SCHREIBER)
    os.makedirs(SCHREIBTOR_DIR, mode=0o700, exist_ok=True)
    try:
        os.unlink(SCHREIBTOR_SCHREIBER + '.neu')
    except FileNotFoundError:
        pass
    fd = os.open(SCHREIBTOR_SCHREIBER + '.neu', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        f.write(json.dumps(d, ensure_ascii=True) + '\n')
    os.replace(SCHREIBTOR_SCHREIBER + '.neu', SCHREIBTOR_SCHREIBER)
    return True


def _schreiber_notweg():
    """unter _SCHREIBER_SPERRE: scheitert das Bilden, ist die Datei ganz weg (fail-closed: dann schreibt keiner) -> True, wenn sie nicht da ist."""
    try:
        os.unlink(SCHREIBTOR_SCHREIBER)
    except FileNotFoundError:
        pass
    except OSError:
        return False
    return not os.path.lexists(SCHREIBTOR_SCHREIBER)


def schreiber_datei_schreiben(name, bis_s):
    """LESER_V1: die Schreiber-Datei des Schreibtors NUR fuer diesen Schreiber (Fassung 1, bis = jetzt + bis_s, <= 1800), atomar, 0600 root.
    V13: der Teil des Laufs unter der einen Sperre -- ein laufender Waechter (Teil NEBEN) behaelt seinen Eintrag."""
    os.makedirs(SCHREIBTOR_DIR, mode=0o700, exist_ok=True)
    d = {'fassung': 1, 'schreiber': {name: {'an': True, 'bis': time.time() + min(float(bis_s), 1800.0), 'grund': 'Lauf der App'}}}
    with _SCHREIBER_SPERRE:
        _SCHREIBER_HAUPT.clear()
        _SCHREIBER_HAUPT.update(d['schreiber'])
        try:
            _schreiber_datei_bilden()
        except BaseException:
            _SCHREIBER_HAUPT.clear()
            _schreiber_notweg()
            raise


def schreiber_datei_weg():
    """LESER_V1: die Schreiber-Datei des Schreibtors weg -> True, wenn sie nicht (mehr) da ist. Wirft nie.
    V13: weg ist der Teil des Laufs unter der einen Sperre; ein laufender Waechter behaelt seinen Eintrag (True, wenn nur er noch drin steht)."""
    with _SCHREIBER_SPERRE:
        _SCHREIBER_HAUPT.clear()
        try:
            return _schreiber_datei_bilden()
        except Exception:   # noqa: BLE001
            _SCHREIBER_NEBEN.clear()
            return _schreiber_notweg()


def schreiber_neben(name, bis_s=None):
    """WAECHTER_MELDET_APP_V1: den Eintrag des Waechters (Teil NEBEN) setzen (bis = jetzt + bis_s, <= 1800) oder entfernen (bis_s None).
    -> True, wenn die Datei danach dem Stand entspricht. Scheitert das Schreiben, ist die Datei ganz weg (fail-closed). Wirft nie."""
    with _SCHREIBER_SPERRE:
        if bis_s is None:
            _SCHREIBER_NEBEN.pop(name, None)
        else:
            _SCHREIBER_NEBEN[name] = {'an': True, 'bis': time.time() + min(float(bis_s), 1800.0), 'grund': 'Lauf der App (Waechter)'}
        try:
            return _schreiber_datei_bilden()
        except Exception:   # noqa: BLE001
            _SCHREIBER_NEBEN.pop(name, None)
            _SCHREIBER_HAUPT.clear()
            _schreiber_notweg()
            return False


def tor_fassung():
    """WAECHTER_MELDET_APP_V1: Nummer der Fassung von basis/schreibtor.py im Abbild (VERSION = 'SCHREIBTOR_V<n>') oder 0. Wirft nie."""
    try:
        with open(os.path.join(APP, 'basis', 'schreibtor.py'), encoding='ascii', errors='replace') as f:
            m = _TOR_FASSUNG.search(f.read(1 << 20))
        return int(m.group(1)) if m is not None else 0
    except (OSError, ValueError):
        return 0


def waechter_ziel(schl='systemcheck'):
    """WAECHTER_MELDET_APP_V1: namen.<schl> der Standort-Tabelle des Waechters (/data/motor/waechter_namen.json, WAECHTER_NAMEN_V1; wie
    motor/waechter.py Lage.n) -> (entity_id, None) oder (None, Grund). Nur ein sensor.* (wie das Schreibtor, ZUSTAND_SENSOR_V1). Wirft nie."""
    try:
        with open(WAECHTER_NAMEN, encoding='utf-8') as f:
            d = json.loads(f.read(1 << 20))
    except FileNotFoundError:
        return None, 'Standort-Tabelle des Waechters fehlt (waechter_namen.json im Konfigurationsordner der App)'
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, 'Standort-Tabelle des Waechters unlesbar (%s)' % type(x).__name__
    if not isinstance(d, dict) or d.get('fassung') != WAECHTER_NAMEN_FASSUNG or not isinstance(d.get('namen'), dict):
        return None, 'Standort-Tabelle des Waechters nicht in der Fassung %s' % WAECHTER_NAMEN_FASSUNG
    e = d['namen'].get(schl)
    if not isinstance(e, str) or not EID_ABLAGE.match(e) or not e.startswith('sensor.'):
        return None, 'Standort-Tabelle des Waechters ohne namen.%s (ein sensor.*)' % schl
    return e, None


def waechter_marker_gilt(fassungen=WAECHTER_MARKER_GILT):
    """WAECHTER_MELDET_APP_V1: gilt der Marker fuer motor/waechter.py (dieselbe Regel wie dessen meldet_frei: lesbar, Objekt, Fassung, meldet
    genau true -- einem Verweis folgt er)? MARKER_APP_V2: Vorgabe jede Fassung, die ein Waechter ehrt (V1 oder V2). Wirft nie."""
    try:
        with open(WAECHTER_MARKER, encoding='utf-8') as f:
            d = json.loads(f.read(65536))
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    return isinstance(d, dict) and d.get('fassung') in fassungen and d.get('meldet') is True


def waechter_marker_setzen():
    """WAECHTER_MELDET_APP_V1: den Marker atomar anlegen (ersetzt auch einen Verweis, nie sein Ziel). Wirft bei einem Fehler."""
    os.makedirs(os.path.dirname(WAECHTER_MARKER), exist_ok=True)
    neu = WAECHTER_MARKER + '.neu'
    try:
        os.unlink(neu)
    except FileNotFoundError:
        pass
    fd = os.open(neu, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        f.write(json.dumps({'fassung': WAECHTER_MARKER_FASSUNG, 'meldet': True, 'hinweis': 'gesetzt von start.py %s nur fuer einen Lauf, in dem der '
                                                                                      'Schreiber waechter der App frei ist' % VERSION}, ensure_ascii=True) + '\n')
    os.replace(neu, WAECHTER_MARKER)


def waechter_marker_weg():
    """WAECHTER_MELDET_APP_V1: den Marker entfernen (ein Verweis: nur der Verweis; ein leerer Ordner: weg) -> True, wenn danach kein gueltiger
    Marker liegt (ein Ordner oder eine kaputte Datei gelten nie). Wirft nie."""
    try:
        if os.path.isdir(WAECHTER_MARKER) and not os.path.islink(WAECHTER_MARKER):
            os.rmdir(WAECHTER_MARKER)
        else:
            os.unlink(WAECHTER_MARKER)
    except FileNotFoundError:
        pass
    except OSError:
        pass
    return not waechter_marker_gilt()


def waechter_gesendet():
    """WAECHTER_MELDET_APP_V1: Feld gesendet {ok, grund} des letzten Laufs aus /data/motor/lauf/waechter.json (oder None). Wirft nie."""
    try:
        with open(WAECHTER_LAUF_JSON, encoding='utf-8') as f:
            g_ = json.loads(f.read(8 << 20)).get('gesendet')
        return {'ok': g_.get('ok') is True, 'grund': (str(g_.get('grund'))[:160] if g_.get('grund') is not None else None)} if isinstance(g_, dict) else None
    except Exception:   # noqa: BLE001
        return None


def kern_budget(job, lt):
    """ZEITBUDGET_V1 (rein): Zeitlimit in s fuer einen Lauf, der JETZT (lt = echte Ortszeit) startet -- oder None: jetzt nicht starten.
    grundlast: Rest der Minute bis KERN_GL_ENDE_S abzueglich KERN_GNADE_S (SIGTERM-Gnade, Aufraeumen), hoechstens das Zeitlimit des Jobs.
    Tageslauf: nur im Slot; Rest des Viertels abzueglich Warten auf die Sperre, Reserve und Gnade."""
    grenze = KERN_JOBS[job][2]
    if KERN_JOBS[job][4] is None:
        if lt.tm_min % 15 in (7, 8, 9):   # Fenster der Kette: kein Lauf, der dem Planer die Sperre zwischen zwei Schritten nimmt
            return None
        z = min(grenze, KERN_GL_ENDE_S - KERN_GNADE_S - lt.tm_sec)
        return int(z) if z >= KERN_GL_MIN_S else None
    if lt.tm_min % 15 != KERN_SLOT or lt.tm_sec > KERN_START_BIS_S:
        return None
    z = min(grenze, (15 - KERN_SLOT) * 60 - lt.tm_sec - KERN_WARTE_S - KERN_SLOT_ENDE_S - KERN_GNADE_S)
    return int(z) if z >= 60 else None


def kern_mb():
    """KERN_GRENZE_V1: Groesse des Kernheims in MB (echte Dateien; Verweise zaehlen nicht). Wirft nie."""
    n = 0
    try:
        for w, _d, files in os.walk(os.path.join(KETTE, KERN_REL)):
            for f in files:
                try:
                    n += os.lstat(os.path.join(w, f)).st_size
                except OSError:
                    pass
    except OSError:
        pass
    return round(n / 1048576.0, 1)


def netzladen_grund(ad=None):
    """NETZLADEN_BEDINGT_V1: None, wenn der Standort der App den Baustein netzladen mit true erklaert -- sonst der Grund in einem Satz (Datei fehlt,
    unlesbar, Baustein fehlt oder nicht true). Wirft nie."""
    p = os.path.join(ad or os.path.join(DATA, 'anlage'), 'anlage.json')
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        return 'Standort der App fehlt (anlage.json)'
    except (OSError, ValueError) as x:
        return 'Standort der App nicht lesbar (%s)' % type(x).__name__
    b = d.get('bausteine') if isinstance(d, dict) else None
    if not isinstance(b, dict) or 'netzladen' not in b:
        return 'der Standort der App nennt den Baustein netzladen nicht'
    return None if b['netzladen'] is True else 'der Standort der App erklaert den Baustein netzladen nicht mit true'


def netzladen_erklaert(ad=None):
    """NETZLADEN_BEDINGT_V1: erklaert der Standort der App den Baustein netzladen mit true (wie basis.anlage.hat: nur ein echtes true)? Wirft nie."""
    return netzladen_grund(ad) is None


def kern_manifest_pruefen(M, jetzt=None):
    """KERN_PAKET_V1: das Manifest eines Pakets -> {pfad: (bytes, md5)}; wirft SchattenFehler. Wie werkzeug/kern_paket.py manifest_pruefen."""
    if not isinstance(M, dict) or M.get('fassung') != PAKET_FASSUNG:
        raise SchattenFehler('Manifest nicht %s' % PAKET_FASSUNG)
    D = M.get('dateien')
    if not isinstance(D, list) or not D or len(D) > PAKET_N_MAX:
        raise SchattenFehler('Manifest ohne Liste dateien (oder mehr als %d)' % PAKET_N_MAX)
    es = M.get('erzeugt_s')
    if isinstance(es, bool) or not isinstance(es, int):
        raise SchattenFehler('Manifest ohne erzeugt_s')
    jetzt = time.time() if jetzt is None else jetzt
    if es - jetzt > 600:
        raise SchattenFehler('Paket aus der Zukunft (Uhr?)')
    if jetzt - es > PAKET_ALT_MAX_S:
        raise SchattenFehler('Paket aelter als %d h -- neu packen' % (PAKET_ALT_MAX_S // 3600))
    out, summe, teile = {}, 0, []
    for i, d in enumerate(D, 1):
        if not isinstance(d, dict) or set(d) != {'pfad', 'bytes', 'md5'}:
            raise SchattenFehler('Manifest: Eintrag %d kein {pfad, bytes, md5}' % i)
        p, n, m = d['pfad'], d['bytes'], d['md5']
        if not isinstance(p, str) or not (PAKET_PFAD_M.match(p) or PAKET_PFAD_S.match(p)):
            raise SchattenFehler('Manifest: Pfad von Eintrag %d nicht in der erlaubten Form' % i)
        if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= PAKET_GLIED_MAX:
            raise SchattenFehler('Manifest: Groesse von Eintrag %d unzulaessig' % i)
        if not isinstance(m, str) or not re.fullmatch(r'[0-9a-f]{32}', m):
            raise SchattenFehler('Manifest: md5 von Eintrag %d unzulaessig' % i)
        if p in out:
            raise SchattenFehler('Manifest: Pfad doppelt (Eintrag %d)' % i)
        out[p] = (n, m)
        summe += n
        teile.append('%s:%s' % (p, m))
    if summe > PAKET_SUMME_MAX:
        raise SchattenFehler('Manifest: zusammen mehr als %d MB' % (PAKET_SUMME_MAX // 1048576))
    if M.get('kennung') != hashlib.md5('\n'.join(sorted(teile)).encode('utf-8')).hexdigest()[:12]:
        raise SchattenFehler('Manifest: kennung passt nicht zu den Dateien')
    return out


def kern_paket_lesen(pfad, jetzt=None, je_glied=None):
    """KERN_PAKET_V1: ein Paket lesen -- Manifest zuerst, dann jedes Glied in Form, Groesse und md5 gegen das Manifest; nichts fehlt, nichts ist
    mehr. Nie ein Auspacken auf die Platte (kein extract): je_glied(pfad, bytes) je geprueftem Glied. -> Manifest. Wirft SchattenFehler."""
    import tarfile
    try:
        fd = os.open(pfad, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError as x:
        raise SchattenFehler('Paket nicht lesbar (%s)' % type(x).__name__)
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > PAKET_SUMME_MAX + 8 * 1048576:
            raise SchattenFehler('Paket keine einfache Datei oder zu gross')
        try:
            with tarfile.open(fileobj=f, mode='r:') as tf:
                erst = tf.next()
                if erst is None or erst.name != 'MANIFEST.json' or not erst.isreg() or erst.size > PAKET_MANIFEST_MAX:
                    raise SchattenFehler('erstes Glied ist nicht MANIFEST.json')
                try:
                    M = json.loads(tf.extractfile(erst).read(PAKET_MANIFEST_MAX + 1).decode('ascii'))
                except (ValueError, UnicodeDecodeError):
                    raise SchattenFehler('MANIFEST.json kein JSON')
                soll = kern_manifest_pruefen(M, jetzt)
                gesehen = set()
                while True:
                    ti = tf.next()
                    if ti is None:
                        break
                    if not ti.isreg() or ti.name not in soll or ti.name in gesehen:
                        raise SchattenFehler('Glied nicht im Manifest, doppelt oder keine einfache Datei')
                    n, m = soll[ti.name]
                    if ti.size != n:
                        raise SchattenFehler('Groesse eines Glieds passt nicht zum Manifest')
                    b = tf.extractfile(ti).read(n + 1)
                    if len(b) != n or hashlib.md5(b).hexdigest() != m:
                        raise SchattenFehler('md5 eines Glieds passt nicht zum Manifest')
                    gesehen.add(ti.name)
                    if je_glied is not None:
                        je_glied(ti.name, b)
                if gesehen != set(soll):
                    raise SchattenFehler('%d Glieder des Manifests fehlen im Paket' % (len(soll) - len(gesehen)))
        except tarfile.TarError as x:
            raise SchattenFehler('Paket kaputt (%s)' % type(x).__name__)
    return M


def kern_vermerk_lesen():
    """-> (Vermerk|None, Grund|None): None, None = kein Vermerk; ein fremder oder unlesbarer Vermerk ist ein Grund (nie still ein zweites Einlesen)."""
    try:
        with open(KERN_VERMERK, encoding='ascii') as f:
            v = json.loads(f.read(4 * 1048576))
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, 'kern_paket.json unlesbar (%s) -- kein Einlesen; Ruecksetzweg: ruecksetzen.json mit kern_paket' % type(x).__name__
    if not isinstance(v, dict) or v.get('fassung') != 'KERN_PAKET_VERMERK_V1' or not isinstance(v.get('fertig'), bool):
        return None, 'kern_paket.json fremd -- kein Einlesen; Ruecksetzweg: ruecksetzen.json mit kern_paket'
    return v, None


def kern_saat_da():
    """liegt im Kernheim schon Zustand der Lerner (irgendeine Datei in kern/modell oder kern/lernen ausser den Logs)?"""
    for o in ('modell', 'lernen'):
        try:
            dfd = _heim_ordner_fd(KERN_REL + '/' + o)
        except (OSError, SchattenFehler):
            continue
        try:
            if any(not x.startswith('cron.log') for x in os.listdir(dfd)):
                return True
        finally:
            os.close(dfd)
    return False


def kern_leeren():
    """das Kernheim samt Vorfuellung entfernen (rmtree folgt keinem Verweis); die Logs gehen mit."""
    k = os.path.join(KETTE, KERN_REL)
    if os.path.islink(k) or os.path.isfile(k):
        os.unlink(k)
    elif os.path.isdir(k):
        shutil.rmtree(k)


def kern_heim(ids):
    """KERN_SCHATTEN_V1: das Kernheim anlegen -- Ordner (KERN_ORDNER) und die lesenden Verweise ins Kettenheim (KERN_VERWEISE), alles per dir_fd
    ohne einem Verweis zu folgen; danach gehoert es dem Nutzer. -> None oder Grund. Wirft nie."""
    try:
        for o in KERN_ORDNER:
            os.close(_heim_ordner_fd(KERN_REL + '/' + o, anlegen=True))
        dfd = _heim_ordner_fd(KERN_REL)
        try:
            for name, ziel in KERN_VERWEISE:
                try:
                    st = os.stat(name, dir_fd=dfd, follow_symlinks=False)
                except FileNotFoundError:
                    st = None
                if st is not None and stat.S_ISLNK(st.st_mode) and os.readlink(name, dir_fd=dfd) == ziel:
                    continue
                if st is not None:
                    if stat.S_ISDIR(st.st_mode):
                        return 'Kernheim: %s ist ein Ordner statt eines Verweises -- kein Lauf' % name
                    os.unlink(name, dir_fd=dfd)
                os.symlink(ziel, name, dir_fd=dfd)
        finally:
            os.close(dfd)
        if ids:
            heim_dem_nutzer(ids)
        return None
    except (OSError, SchattenFehler) as x:
        return 'Kernheim nicht angelegt (%s) -- kein Lauf' % (str(x)[:120] if isinstance(x, SchattenFehler) else type(x).__name__)


def ms_tage_app():
    """die Tage (JJJJMMTT), die der Mitschnitt der App selbst hat (echte Ordner)"""
    out = set()
    try:
        for x in os.listdir(MS_APP):
            if TAG_RE.match(x) and stat.S_ISDIR(os.lstat(os.path.join(MS_APP, x)).st_mode):
                out.add(x)
    except OSError:
        pass
    return out


def kern_mitschnitt(ids, jetzt=None):
    """KERN_SCHATTEN_V1: der Mitschnitt, den der Kern liest (kern/motor/lauf/mitschnitt) -- je Tag der App ein Verweis auf ihren Ordner (die App
    schreibt dort nie), Verweise ohne Ziel weg, vorgefuellte Tage aelter als MS_TAGE weg (wie der Motor). Der Mitschnitt der App selbst wird nie
    angefasst. -> {eigen, vorgefuellt}. Wirft OSError/SchattenFehler."""
    eigen = ms_tage_app()
    alt = time.strftime('%Y%m%d', time.localtime((time.time() if jetzt is None else jetzt) - MS_TAGE * 86400))
    dfd = _heim_ordner_fd(KERN_MS, anlegen=True)
    try:
        da, vor = set(), 0
        for x in sorted(os.listdir(dfd)):
            st = os.stat(x, dir_fd=dfd, follow_symlinks=False)
            if stat.S_ISLNK(st.st_mode):
                if x in eigen and os.readlink(x, dir_fd=dfd) == os.path.join(MS_APP, x):
                    da.add(x)
                else:
                    os.unlink(x, dir_fd=dfd)
            elif stat.S_ISDIR(st.st_mode) and TAG_RE.match(x):
                if x < alt:
                    tfd = os.open(x, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dfd)
                    try:
                        for y in os.listdir(tfd):
                            os.unlink(y, dir_fd=tfd)
                    finally:
                        os.close(tfd)
                    os.rmdir(x, dir_fd=dfd)
                else:
                    da.add(x)
                    vor += 1
        for x in sorted(eigen - da):
            os.symlink(os.path.join(MS_APP, x), x, dir_fd=dfd)
            if ids:
                os.chown(x, ids[0], ids[1], dir_fd=dfd, follow_symlinks=False)
    finally:
        os.close(dfd)
    return {'eigen': len(eigen), 'vorgefuellt': vor}


def kern_mitschnitt_lesbar(ids):
    """darf der Nutzer den Mitschnitt der App lesen (o+x auf dem Weg, o+rx am Ordner)? -> None oder Grund; ohne Nutzer (Proben als root) None."""
    if not ids:
        return None
    try:
        for p, bits in ((DATA, 0o001), (os.path.join(DATA, 'motor'), 0o001), (os.path.join(DATA, 'motor', 'lauf'), 0o001), (MS_APP, 0o005)):
            if stat.S_IMODE(os.stat(p).st_mode) & bits != bits:
                return 'Mitschnitt der App fuer den Nutzer nicht lesbar (Rechte von %s) -- kein Lauf' % os.path.relpath(p, DATA)
    except OSError as x:
        return 'Mitschnitt der App nicht da (%s) -- kein Lauf' % type(x).__name__
    return None


START_OHNE_ANTWORT = True   # START_OHNE_ANTWORT_V1; Rueckweg: False, dann zaehlt nur ein bestaetigter Startbefehl


def kern_app_starts(ad, jetzt=None, offen=False):
    """APP_START_LERN_V1 (22.12.2026, Paket 44): was die App in den letzten APP_STARTS_TAGE Tagen an Haushaltsgeraeten (ziel.art einmal) selbst gestartet hat --
    {Messung: [ISO]} aus dem Stelljournal des Schreibtors, ohne Schalt-Tests und gescheiterte Befehle. modell.py nimmt diese Laeufe aus der ueblichen Uhrzeit.
    offen: statt dessen die Startbefehle ohne Bestaetigung (Home Assistant meldete einen Fehler oder antwortete nicht; abgewiesene nicht). Echtfall 27.12.2026: HTTP 500, das Geraet
    lief trotzdem an. Ob es lief, belegt erst die Messung (modell.py starts_belegt).
    Nichts da oder ein Fehler: {} (dann lernt modell wie vorher). Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        os.environ['ANLAGE_DIR'] = ad
        from basis import anlage as a_, stelljournal as sj_
        a_.neu_laden()
        M = {}
        for d_ in a_.dinge():
            if not isinstance(d_.get('geraet'), dict):
                continue
            try:
                g_ = a_.geraet(d_['id'])
            except (KeyError, ValueError):   # ein kaputtes Geraet: die anderen zaehlen
                continue
            if (g_.get('ziel') or {}).get('art') == 'einmal':
                w_ = (d_.get('rollen') or {}).get('w')
                M[g_.get('stellweg')] = sorted({x for x in ((g_.get('leistung') or {}).get('messung'), w_) if isinstance(x, str)})
        if not M:
            return {}
        ab_ = (jetzt or datetime.datetime.now(datetime.timezone.utc)) - datetime.timedelta(days=APP_STARTS_TAGE)
        out = {}
        for e_ in sj_.lesen([os.path.join(SCHREIBTOR_DIR, sj_.DATEI)], ab=ab_):
            da_ = e_.get('ok') is False and e_.get('feld') == 'start' and not str(e_.get('fehler')).startswith('HTTP 4') if offen else e_.get('ok') is True
            if e_.get('sw') in M and da_ and e_.get('test') is not True and e_.get('gesetzt') in ('on', None):   # None: der Start-Knopf (press)
                for m_ in M[e_['sw']]:
                    out.setdefault(m_, []).append(e_['um'])
        return {k_: v_[-APP_STARTS_MAX:] for k_, v_ in out.items()}
    except Exception:   # noqa: BLE001
        return {}


APP_STELLT_TAGE = 6   # modell.py holt zwei Tage nach und sieht davon zwei zurueck (KO folgt_t)
APP_STELLT_PLATZ = {'hausakku': 'hausakku', 'ladeziel': 'hausakku', 'sg_ready': 'waermepumpe'}   # Stellweg -> Platz (anlage/katalog.json stellwege)


def kern_app_stellt(jetzt=None):
    """KOSTEN_V1 (23.12.2026, Paket 45): an welchen der letzten Tage (Ortszeit) die App den Hausakku und die Waermepumpe wirklich gestellt hat -- {Platz: [JJJJ-MM-TT]} aus dem
    Stelljournal des Schreibtors und der Treiber, ohne Schalt-Tests und gescheiterte Befehle. Ein Befehl wirkt weiter, auch wenn tagelang keiner folgt: ist der Stellweg freigegeben
    (SCHARF_OK), zaehlt jeder Tag seit dem ersten. modell.py schreibt es an den Tag: nur dort vergleicht die App mit ohne Steuerung (basis/nutzen.py). Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import stelljournal as sj_
        T_ = os.path.join(KETTE, 'treiber')
        pf_ = [os.path.join(SCHREIBTOR_DIR, sj_.DATEI)] + [os.path.join(T_, x, sj_.DATEI) for x in APP_STELLT_PLATZ if not os.path.islink(T_) and not os.path.islink(os.path.join(T_, x))]
        heute_ = (jetzt or datetime.datetime.now(datetime.timezone.utc)).astimezone().date()
        T7_, je_, out = [heute_ - datetime.timedelta(days=i_) for i_ in range(APP_STELLT_TAGE, -1, -1)], {}, {}
        for e_ in sj_.lesen(pf_):
            if e_.get('test') is not True and e_.get('ok') is True and e_.get('sw') in APP_STELLT_PLATZ:
                je_.setdefault(e_['sw'], set()).add(e_['_t'].astimezone().date())
        for sw_, tage_ in je_.items():
            frei_ = os.path.exists(os.path.join(T_, sw_, 'SCHARF_OK'))
            out.setdefault(APP_STELLT_PLATZ[sw_], set()).update(t_.isoformat() for t_ in T7_ if t_ in tage_ or frei_ and t_ >= min(tage_))
        return {k_: sorted(v_) for k_, v_ in out.items() if v_}
    except Exception:   # noqa: BLE001
        return {}


def kern_selbst(ids):
    """LERNT_SELBST_V1 (22.12.2026): ein Standort ohne Rechner und ohne Kern-Paket -- es gibt nichts zu uebernehmen, der Kern faengt von sich aus an.
    Schreibt nur den Vermerk (eigen true, keine Saat, kein Mitschnitt); was im Kernheim liegt, bleibt, wie es ist. -> wie kern_einlesen."""
    try:
        g = kern_heim(ids)
        if g:
            raise SchattenFehler(g)
        kopf = {'fassung': 'KERN_PAKET_VERMERK_V1', 'kennung': None, 'erzeugt_um': None, 'eingelesen_um': jetzt_iso()}
        _atomar_json(KERN_VERMERK, dict(kopf, fertig=True, eigen=True, mitschnitt={}, saat={}, uebersprungen={}))
        return {'fertig': True, 'grund': None, 'kennung': None, 'erzeugt_um': None, 'eingelesen_um': kopf['eingelesen_um'], 'n_mitschnitt': 0, 'n_saat': 0,
                'uebersprungen': {}, 'eigen': True, 'neu': True}
    except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein; der naechste Start versucht es wieder
        return {'fertig': False, 'grund': 'Lernen nicht begonnen: %s -- modell und lernen laufen nicht' % (str(x)[:160] if isinstance(x, SchattenFehler) else type(x).__name__)}


def kern_einlesen(ids, jetzt=None, rechner=True):
    """KERN_SCHATTEN_V1: das Kern-Paket (KONFIG/kern_paket.tar) EINMAL einlesen -- die Saat der Lerner ins leere Kernheim, den Mitschnitt des
    Rechners als Vorfuellung in den Mitschnitt des Kerns (nur abgeschlossene Tage der letzten MS_TAGE Tage, fuer die die App keinen eigenen Ordner
    hat). Vermerk KERN_VERMERK (vor dem Schreiben mit fertig false; ein abgebrochenes Einlesen wird beim naechsten Start verworfen und
    wiederholt). Ruecksetzweg: ruecksetzen.json mit kern_paket. -> {fertig, grund, kennung, ...}. Wirft nie.
    rechner (LERNT_SELBST_V1): gibt es an diesem Standort einen Rechner, der ein Paket liefert? Ohne ihn und ohne Paket beginnt der Kern leer (kern_selbst)."""
    v, g = kern_vermerk_lesen()
    if g:
        return {'fertig': False, 'grund': g}
    if v is not None and v['fertig']:
        spaet = v.get('eigen') is True and os.path.lexists(os.path.join(KONFIG, KERN_PAKET))   # LERNT_SELBST_V1: nie still uebergehen
        return {'fertig': True, 'grund': None, 'kennung': v.get('kennung'), 'erzeugt_um': v.get('erzeugt_um'), 'eingelesen_um': v.get('eingelesen_um'),
                'n_mitschnitt': len(v.get('mitschnitt') or {}), 'n_saat': len(v.get('saat') or {}), 'uebersprungen': v.get('uebersprungen'),
                **({'eigen': True} if v.get('eigen') is True else {}),
                **({'hinweis': '%s liegt da, wird aber nicht eingelesen: die App lernt schon selbst. Weg: ruecksetzen.json mit kern_paket' % KERN_PAKET} if spaet else {})}
    p = os.path.join(KONFIG, KERN_PAKET)
    if not os.path.lexists(p):
        if LERNT_SELBST and not rechner and v is None:
            return kern_selbst(ids)
        return {'fertig': False, 'grund': ('Einlesen abgebrochen und ' if v is not None else '') + 'kein Kern-Paket (%s im Konfigurationsordner der App) -- '
                'modell und lernen laufen nicht' % KERN_PAKET}
    try:
        jetzt = time.time() if jetzt is None else jetzt
        M = kern_paket_lesen(p, jetzt)   # erster Durchgang: nur pruefen -- von einem kaputten Paket kommt nichts auf die Platte
        summe = sum(int(d_.get('bytes') or 0) for d_ in (M.get('dateien') or []) if isinstance(d_, dict)) / 1048576.0
        if kern_mb() + summe > KERN_MAX_MB:   # KERN_GRENZE_V1
            raise SchattenFehler('Kern-Paket zu gross: %.0f MB zum Kernheim von %.0f MB, Grenze %d MB (kern_paket.py --bauen --tage N)' % (summe, kern_mb(), KERN_MAX_MB))
        if v is not None:
            kern_leeren()                # Rest eines abgebrochenen Einlesens
        elif kern_saat_da():
            raise SchattenFehler('Kernheim nicht leer, aber kein Vermerk -- erst zuruecksetzen (ruecksetzen.json mit kern_paket)')
        g = kern_heim(None)
        if g:
            raise SchattenFehler(g)
        heute = time.strftime('%Y%m%d', time.localtime(jetzt))
        alt = time.strftime('%Y%m%d', time.localtime(jetzt - MS_TAGE * 86400))
        eigen = ms_tage_app()
        ms, saat, ueb = {}, {}, {'eigener_tag': 0, 'nicht_abgeschlossen': 0, 'zu_alt': 0}
        kopf = {'fassung': 'KERN_PAKET_VERMERK_V1', 'kennung': M.get('kennung'), 'erzeugt_um': str(M.get('erzeugt_um'))[:40], 'eingelesen_um': jetzt_iso()}
        _atomar_json(KERN_VERMERK, dict(kopf, fertig=False))

        def glied(name, b):
            m = PAKET_PFAD_M.match(name)
            if m:
                tag = m.group(1)
                w = 'nicht_abgeschlossen' if tag >= heute else 'zu_alt' if tag < alt else 'eigener_tag' if tag in eigen else None
                if w:
                    ueb[w] += 1
                    return
                rel = '%s/%s/%s.jsonl.gz' % (KERN_MS, tag, m.group(2))
                ms[rel] = hashlib.md5(b).hexdigest()
            else:
                s = PAKET_PFAD_S.match(name)
                rel = '%s/%s/%s' % (KERN_REL, s.group(1), s.group(2))
                saat[rel] = hashlib.md5(b).hexdigest()
            _schreiben(rel, b, True)
        kern_paket_lesen(p, jetzt, glied)
        if ids:
            heim_dem_nutzer(ids)
        _atomar_json(KERN_VERMERK, dict(kopf, fertig=True, mitschnitt=ms, saat=saat, uebersprungen=ueb))
        return {'fertig': True, 'grund': None, 'kennung': kopf['kennung'], 'erzeugt_um': kopf['erzeugt_um'], 'eingelesen_um': kopf['eingelesen_um'],
                'n_mitschnitt': len(ms), 'n_saat': len(saat), 'uebersprungen': ueb, 'neu': True}
    except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein
        return {'fertig': False, 'grund': 'Kern-Paket nicht eingelesen: %s -- modell und lernen laufen nicht' % (
            str(x)[:160] if isinstance(x, SchattenFehler) else type(x).__name__)}


def kern_aussen():
    """{rel: (Groesse, mtime_ns)} aller Dateien des Kettenheims AUSSERHALB des Kernheims (ohne tmp/ und Logs) -- der Kern darf dort nichts aendern.
    KERN_AUSSEN_V2: ohne die Dateien, die der Motor nebenher schreibt (KERN_AUSSEN_NEBEN: die Meldung des Waechters alle 60 s, Schalt-Tests)"""
    out = {}
    for w, ds, fs, dfd in os.fwalk(KETTE):
        if w == KETTE:
            ds[:] = [d for d in ds if d not in (KERN_REL, 'tmp')]
        for f in fs:
            if f.endswith(('.log', '.fehler', '.timeout')):
                continue
            try:
                rel = os.path.relpath(os.path.join(w, f), KETTE)
                if KERN_AUSSEN_NEBEN.match(rel):
                    continue
                s_ = os.stat(f, dir_fd=dfd, follow_symlinks=False)
                out[rel] = (s_.st_size, s_.st_mtime_ns)
            except OSError:
                pass
    return out


def ruecksetzen_lesen():
    """RUECKSETZEN_V1: KONFIG/ruecksetzen.json -> (Auftrag|None, Grund|None). Form: {"fassung": "RUECKSETZEN_V1", "kennung": "<1..40 Zeichen
    A-Za-z0-9_->", "was": ["kern_paket" und/oder "gruppe_uebernahme"]} -- genau diese Schluessel."""
    try:
        fd = os.open(os.path.join(KONFIG, RUECKSETZEN), os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | getattr(os, 'O_NONBLOCK', 0))
    except FileNotFoundError:
        return None, None
    except OSError as x:
        return None, 'ruecksetzen.json nicht lesbar (%s)' % type(x).__name__
    with os.fdopen(fd, 'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None, 'ruecksetzen.json ist keine einfache Datei'
        b = f.read(4097)
    try:
        d = json.loads(b.decode('ascii'))
    except (ValueError, UnicodeDecodeError):
        return None, 'ruecksetzen.json kein JSON (ASCII, hoechstens 4096 B)'
    w = d.get('was') if isinstance(d, dict) else None
    if not isinstance(d, dict) or set(d) != {'fassung', 'kennung', 'was'} or d['fassung'] != 'RUECKSETZEN_V1' or not isinstance(d['kennung'], str) \
            or not RUECKSETZEN_KENNUNG.match(d['kennung']) or not isinstance(w, list) or not w or len(set(map(str, w))) != len(w) \
            or not all(x in RUECKSETZEN_WAS for x in w):
        return None, 'ruecksetzen.json ungueltig (erwartet {"fassung": "RUECKSETZEN_V1", "kennung": "...", "was": [%s]})' % ', '.join(
            '"%s"' % x for x in RUECKSETZEN_WAS)
    return d, None


def ruecksetzen_erledigt():
    """-> {kennung: {um, ergebnis}} der erledigten Auftraege; None, wenn die Datei da, aber unlesbar oder fremd ist (dann kein Ruecksetzen)."""
    try:
        with open(RUECKSETZEN_ERLEDIGT, encoding='ascii') as f:
            d = json.loads(f.read(1048576))
        e = d.get('erledigt') if isinstance(d, dict) and d.get('fassung') == 'RUECKSETZEN_ERLEDIGT_V1' else None
        return {k: v for k, v in e.items() if isinstance(v, dict)} if isinstance(e, dict) else None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def nutzer_bestimmen():
    """KETTE_NUTZER_V1 -> (ids (uid, gid) oder None, Status {name, uid, probe}, Sperrgrund oder None). Nur als root wechseln die Skripte den
    Nutzer; nicht root (Pruefstand, Proben): wie 0.5.0."""
    if os.geteuid() != 0:
        return None, {'name': None, 'uid': os.geteuid(), 'probe': 'nicht root -- wie 0.5.0'}, None
    if NUTZER_NAME == '-':
        return None, {'name': None, 'uid': 0, 'probe': 'aus (nur Proben: ES_KETTE_NUTZER=-) -- wie 0.5.0'}, None
    m_ = re.fullmatch(r'([1-9][0-9]{2,8}):([1-9][0-9]{2,8})', NUTZER_NAME)   # nur Proben: eine eigene uid:gid je Probe (parallel laufende Proben
    if m_:                                                                  # beenden so nie die Prozesse der anderen, NUTZER_RESTE_V1)
        return (int(m_.group(1)), int(m_.group(2))), {'name': NUTZER_NAME, 'uid': int(m_.group(1)), 'probe': 'noch nicht (nach dem Start des Lesetors)',
                                                      'befund': None, 'reste_beendet': 0}, None
    try:
        pw = pwd.getpwnam(NUTZER_NAME)
    except KeyError:
        g = 'Nutzer %s fehlt im Abbild (Dockerfile adduser) -- der Schatten laeuft nicht' % NUTZER_NAME
        return None, {'name': NUTZER_NAME, 'uid': None, 'probe': g}, g
    if pw.pw_uid == 0 or pw.pw_gid == 0:   # Nacharbeit e3712d: nie ein Nutzer mit uid/gid 0 (NUTZER_RESTE_V1 beendete sonst alles)
        g = 'Nutzer %s hat uid oder gid 0 -- der Schatten laeuft nicht' % NUTZER_NAME
        return None, {'name': NUTZER_NAME, 'uid': pw.pw_uid, 'probe': g}, g
    return (pw.pw_uid, pw.pw_gid), {'name': NUTZER_NAME, 'uid': pw.pw_uid, 'probe': 'noch nicht (nach dem Start des Lesetors)', 'befund': None,
                                    'reste_beendet': 0}, None


def _prozesse_von(uid):
    """NUTZER_RESTE_V1: pids aller Prozesse mit dieser uid (eine der vier uids in /proc/<pid>/status), ohne Zombies"""
    out = []
    for x in os.listdir('/proc'):
        if not x.isdigit():
            continue
        try:
            with open('/proc/%s/status' % x) as f:
                st_ = dict(z.split(':', 1) for z in f.read().splitlines() if ':' in z)
        except (OSError, ValueError):
            continue
        if st_.get('State', '').strip().startswith('Z'):
            continue
        if int(x) in _DAUER_PIDS:   # AKKU_EVCC_APP_V1
            continue
        if uid in [int(v) for v in st_.get('Uid', '').split()[:4] if v.isdigit()]:
            out.append(int(x))
    return out


def nutzer_reste_beenden(uid, gid=None):
    """NUTZER_RESTE_V1: alle Prozesse des Nutzers beenden -- ein Skript kann sich mit setsid aus der Prozessgruppe loesen (Daemon, Port des Tors)
    oder als Gabel-Kette jedem /proc-Durchgang entkommen. Darum zuerst ein Kind, das selbst zu diesem Nutzer wird und kill(-1, SIGKILL) ruft
    (trifft genau alle Prozesse dieser uid ausser sich selbst, kein PID-Wiederverwendungsfenster) -- nur wenn getresuid() danach (u, u, u) ist,
    u != 0 und u != uid dieses Prozesses, sonst _exit(2) ohne kill. Danach Durchgaenge durch /proc als Nachsehen. -> (beendet, uebrig)"""
    eigen = os.getuid()
    if uid == 0 or uid == eigen:   # nie root und nie der eigene Nutzer (beendete die App selbst); nutzer_bestimmen sperrt uid 0 schon
        return 0, 0
    gid = uid if gid is None else gid
    vorher = set(_prozesse_von(uid))
    pid = os.fork()
    if pid == 0:   # Kind: nur Systemaufrufe, dann _exit
        try:
            os.setgroups([])
            os.setresgid(gid, gid, gid)
            os.setresuid(uid, uid, uid)
            if os.getresuid() != (uid, uid, uid) or uid == 0 or uid == eigen:
                os._exit(2)
            os.kill(-1, signal.SIGKILL)
        except BaseException:   # noqa: BLE001
            os._exit(3)
        os._exit(0)
    ende = time.time() + 5
    while True:
        try:
            if os.waitpid(pid, os.WNOHANG)[0]:
                break
        except ChildProcessError:
            break
        if time.time() > ende:
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except OSError:
                pass
            break
        time.sleep(0.02)
    weg, rest = set(), []
    for _r in range(5):   # Nachsehen
        rest = _prozesse_von(uid)
        if not rest:
            break
        for p_ in rest:
            try:
                os.kill(p_, signal.SIGKILL)
                weg.add(p_)
            except OSError:
                pass
        time.sleep(0.1)
    return len(vorher | weg), len(rest)


def nutzer_kw(ids):
    """Popen-Argumente fuer einen Prozess unter dem Nutzer (ohne Zusatzgruppen); ids None -> {} (wie 0.5.0)"""
    return {'user': ids[0], 'group': ids[1], 'extra_groups': [], 'umask': 0o022} if ids else {}


def nutzer_probe(ids, tor_pid):
    """KETTE_NUTZER_V1: als der Nutzer die Wege zum echten Zugang versuchen -- /proc/1/environ, /proc/<start.py>/environ (wenn nicht PID 1),
    /proc/<Tor>/environ, /data/.wp_env; EVCC_DATEI_V1: die evcc-Datei des Tors (wenn da), die Kommandozeile des Tors (nie --evcc URL).
    -> (Grund oder None, Befund oder None). Grund: der Schatten laeuft nicht. Befund (laeuft weiter, wird gemeldet): evcc.json im
    Konfigurationsordner der App ist fuer den Nutzer lesbar (read_only gemountet -- die App kann die Rechte dort nicht aendern)."""
    ziele = [('proc_1', '/proc/1/environ')]
    if os.getpid() != 1:
        ziele.append(('proc_app', '/proc/%d/environ' % os.getpid()))
    ziele += [('proc_tor', '/proc/%d/environ' % tor_pid), ('wp_env', os.path.join(DATA, '.wp_env'))]
    if os.path.lexists(EVCC_DATEI):
        ziele.append(('evcc_datei', EVCC_DATEI))
    alle = ziele + [('cmdline_tor', '/proc/%d/cmdline' % tor_pid)]
    if os.path.lexists(konfig_datei('evcc.json')):   # ZUGANG_APP_V1: auch die Datei der Oberflaeche (unter DATA/zugang, 0700 root -- verschlossen)
        alle.append(('evcc_konfig', konfig_datei('evcc.json')))
    _GEN24_PROBE[0] = None   # GRUPPE_GEN24_V1: jede Probe neu
    if GRUPPE and os.path.lexists(os.path.join(KONFIG, GEN24_KONFIG)):
        alle.append(('gen24_konfig', os.path.join(KONFIG, GEN24_KONFIG)))
    _TIBBER_PROBE[0] = None   # LESER_V1: tibber.json wie gen24.json -- nur PermissionError ist verschlossen
    if LESER and os.path.lexists(konfig_datei(TIBBER_KONFIG)):   # ZUGANG_APP_V1
        alle.append(('tibber_konfig', konfig_datei(TIBBER_KONFIG)))
    try:
        r = subprocess.run([PY, '-I', '-B', '-c', _PROBE_CODE] + [x for z in alle for x in z], cwd='/', env={'PATH': pfad_ohne_influx(), 'LANG': 'C.UTF-8'},
                           capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL, **nutzer_kw(ids))
        d = json.loads((r.stdout.strip().splitlines() or ['{}'])[-1])
        d = d if isinstance(d, dict) else {}
    except Exception as x:   # noqa: BLE001
        return 'Probe als %s nicht ausfuehrbar (%s)' % (NUTZER_NAME, type(x).__name__), None
    offen = [n for n, _p in ziele if d.get(n) != 'PermissionError']
    if 'gen24_konfig' in d:   # GRUPPE_GEN24_V1: nur PermissionError ist verschlossen; alles andere sperrt die Gruppe (gruppe_lage)
        _GEN24_PROBE[0] = str(d['gen24_konfig'])[:40]
    if 'tibber_konfig' in d:   # LESER_V1
        _TIBBER_PROBE[0] = str(d['tibber_konfig'])[:40]
    if d.get('cmdline_tor') != 'ohne evcc-URL':
        offen.append('cmdline_tor')
    befund = None
    if 'evcc_konfig' in d and d['evcc_konfig'] != 'PermissionError':
        befund = 'evcc.json im Konfigurationsordner ist fuer %s lesbar (%s) -- Rechte dort 0600 setzen (Block der App, Schritt 4)' % (
            NUTZER_NAME, str(d['evcc_konfig'])[:20])
    if offen:
        return 'Probe als %s: %s nicht verschlossen (%s)' % (NUTZER_NAME, ', '.join(offen), ', '.join(str(d.get(n, '-'))[:40] for n in offen)), befund
    return None, befund


def evcc_datei(u):
    """EVCC_DATEI_V1: die URL fuer das Tor als eigene Datei 0600 (Eigentuemer start.py, also root) ausserhalb des Kettenheims -- nie auf der
    Kommandozeile (/proc/<Tor>/cmdline ist fuer jeden lesbar). u None -> Datei weg. Atomar (O_EXCL|O_NOFOLLOW, os.replace)."""
    if u is None:
        if os.path.lexists(EVCC_DATEI):
            os.remove(EVCC_DATEI)
        return
    os.makedirs(os.path.dirname(EVCC_DATEI), exist_ok=True)
    t_ = EVCC_DATEI + '.neu'
    if os.path.lexists(t_):
        os.remove(t_)
    fd = os.open(t_, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        os.fchmod(f.fileno(), 0o600)
        f.write(json.dumps({'url': u}) + '\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(t_, EVCC_DATEI)


def evcc_lage():
    """EVCC_APP_V2: KONFIG/evcc.json = {"url": "http://host[:port]"} -> (url oder None, Grund oder None). Nie ein Wert im Grund."""
    p = konfig_datei('evcc.json')   # ZUGANG_APP_V1
    if not os.path.isfile(p):
        return None, 'evcc.json fehlt im Konfigurationsordner der App -- Lesetor ohne --evcc'
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.read(4096))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, 'evcc.json unlesbar (%s) -- Lesetor ohne --evcc' % type(x).__name__
    u = d.get('url') if isinstance(d, dict) else None
    m = EVCC_URL.match(u) if isinstance(u, str) else None
    h = m.group(1) if m else ''
    try:
        ip_ = ipaddress.IPv4Address(h)
    except ValueError:
        ip_ = None
    if not m or (ip_ is None and (not HOST_NAME.match(h) or re.fullmatch(r'[0-9.]+', h))) or (m.group(2) and not 1 <= int(m.group(2)) <= 65535):
        return None, 'evcc.json ungueltig (erwartet {"url": "http://host[:port]"} ohne Pfad und Zugangsdaten) -- Lesetor ohne --evcc'
    return u, None


def _heim_ordner_fd(rel_ordner, anlegen=False):
    """HEIM_FD_V1 (KETTE_NUTZER_V1): fd des Ordners rel_ordner im Kettenheim, Glied fuer Glied per dir_fd mit O_NOFOLLOW -- root folgt im
    Kettenheim (es gehoert dem Nutzer) nie einem Verweis. anlegen: fehlende Ordner 0755. Wirft OSError oder SchattenFehler."""
    dfd = os.open(KETTE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        for t in [x for x in rel_ordner.split('/') if x]:
            if t in ('.', '..'):
                raise SchattenFehler('Pfad mit ..')
            neu = False
            if anlegen:
                try:
                    os.mkdir(t, 0o755, dir_fd=dfd)
                    neu = True
                except FileExistsError:
                    pass
            n = os.open(t, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dfd)
            try:
                if neu:   # ORDNER_NUTZER_V1: was root hier neu anlegt, gehoert gleich wie der Ordner darueber -- sonst durfte die Kette bis zum naechsten Abgleich nicht hineinschreiben
                    o_, u_ = os.fstat(dfd), os.fstat(n)
                    if (u_.st_uid, u_.st_gid) != (o_.st_uid, o_.st_gid):
                        os.fchown(n, o_.st_uid, o_.st_gid)
            except BaseException:
                os.close(n)
                raise
            os.close(dfd)
            dfd = n
        return dfd
    except BaseException:
        os.close(dfd)
        raise


def _heim_datei_fd(rel, flags=os.O_RDONLY, anlegen=False):
    """HEIM_FD_V1: Datei rel im Kettenheim oeffnen, ohne einem Verweis zu folgen (auch nicht im letzten Glied); nur eine regulaere Datei mit
    genau einem Namen (st_nlink 1 -- kein harter Verweis auf eine Datei ausserhalb). Nie O_TRUNC hier: kuerzen erst nach der Pruefung. -> fd"""
    d_, _s, name = rel.rpartition('/')
    dfd = _heim_ordner_fd(d_, anlegen)
    try:
        fd = os.open(name, flags | _O_HEIM, 0o644, dir_fd=dfd)
    finally:
        os.close(dfd)
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        os.close(fd)
        raise SchattenFehler('keine einfache Datei im Kettenheim (%s)' % rel[:80])
    os.set_blocking(fd, True)
    return fd


def _heim_lesen(rel):
    fd = _heim_datei_fd(rel)
    with os.fdopen(fd, 'rb') as f:
        return f.read()


LOG_ENDE_N, LOG_ENDE_B, LOG_ENDE_MAX = 12, 200, 16384   # LOG_ENDE_V1: hoechstens so viele Zeilen, je so viele Zeichen, aus dem Ende der Datei
_LOG_ENDE_GEHEIM = re.compile(r'(?i)(token|bearer|passw|secret|kennwort|authorization|api[_-]?key|schluessel|eyJ[A-Za-z0-9_-]{16,}|://[^/\s]*:[^/\s]*@)')


def log_ende(rel, lesen=None):
    """LOG_ENDE_V1 (APP_START_V17): die letzten Zeilen eines Protokolls im Kettenheim fuer das Log der App (nur dorthin -- nie in Status, Auskunft
    oder Kanal; KETTE_SCHATTEN_V2 bleibt). Zeilen mit einem Wort wie Token, Passwort, Schluessel, einem JWT oder Zugang in einer Adresse entfallen
    ganz; Nicht-ASCII und Steuerzeichen werden ersetzt. Gelesen nur das Ende (LOG_ENDE_MAX Bytes). -> Liste (wirft nie)"""
    try:
        if lesen is not None:
            roh = lesen(rel)[-LOG_ENDE_MAX:]
        else:
            fd = _heim_datei_fd(rel)
            with os.fdopen(fd, 'rb') as f:
                f.seek(max(0, os.fstat(f.fileno()).st_size - LOG_ENDE_MAX))
                roh = f.read(LOG_ENDE_MAX)
        roh = roh.decode('utf-8', 'replace')
    except Exception as x:   # noqa: BLE001
        return ['(Protokoll %s nicht lesbar: %s)' % (rel[:60], type(x).__name__)]
    aus = []
    for z in [z for z in roh.splitlines() if z.strip()][-LOG_ENDE_N:]:
        z = ''.join(c if 32 <= ord(c) < 127 else '?' for c in z)
        aus.append('(Zeile ausgelassen: moegliches Geheimnis)' if _LOG_ENDE_GEHEIM.search(z) else z[:LOG_ENDE_B])
    return aus or ['(Protokoll %s leer)' % rel[:60]]


def _heim_weg(rel):
    """HEIM_FD_V1: einen Namen im Kettenheim entfernen, der keine einfache Datei ist (Verweis, harter Verweis) -- unlink folgt nie. -> bool"""
    d_, _s, name = rel.rpartition('/')
    try:
        dfd = _heim_ordner_fd(d_)
    except (OSError, SchattenFehler):
        return False
    try:
        st = os.stat(name, dir_fd=dfd, follow_symlinks=False)
        if stat.S_ISDIR(st.st_mode):
            return False
        os.unlink(name, dir_fd=dfd)
        return True
    except OSError:
        return False
    finally:
        os.close(dfd)


def heim_dem_nutzer(ids):
    """KETTE_NUTZER_V1: nach jedem Abgleich gehoert das Kettenheim (mit TMPDIR tmp/) dem Nutzer -- fwalk mit dir_fd, chown ohne Verweis zu folgen.
    Eine Datei mit mehreren Namen (harter Verweis) -> SchattenFehler (root gaebe sonst eine fremde Datei her)."""
    uid, gid = ids
    os.close(_heim_ordner_fd('tmp', anlegen=True))
    st = os.stat(KETTE, follow_symlinks=False)
    if (st.st_uid, st.st_gid) != (uid, gid):
        os.chown(KETTE, uid, gid, follow_symlinks=False)
    for _w, ds, fs, dfd in os.fwalk(KETTE):
        for n in ds + fs:
            try:
                s_ = os.stat(n, dir_fd=dfd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            if stat.S_ISREG(s_.st_mode) and s_.st_nlink != 1:
                raise SchattenFehler('Kettenheim: Datei mit mehreren Namen (harter Verweis) -- kein Lauf')
            if (s_.st_uid, s_.st_gid) != (uid, gid):
                os.chown(n, uid, gid, dir_fd=dfd, follow_symlinks=False)


def data_verschliessen():
    """KETTE_NUTZER_V1: /data fuer den Nutzer nicht lesbar (0711: nur durchgehen -- ins Kettenheim und zum Standort /data/anlage)"""
    m = stat.S_IMODE(os.stat(DATA).st_mode)
    neu = (m & 0o700) | 0o011
    if m != neu:
        os.chmod(DATA, neu)


def jetzt_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


class SchattenFehler(Exception):
    """Grund, warum kein Lauf stattfindet (ein Satz, ohne Inhalt einer Datei, ohne Zugang)."""


def stuetze_von_pruefen(s):
    """APP_T4_V4: Option stuetze_von -> (host, port, None) oder (None, None, Grund). Leer -> (None, None, None) = aus."""
    s = str(s or '').strip()
    if not s:
        return None, None, None
    if '://' in s or '/' in s or '@' in s or '?' in s or '#' in s or any(c.isspace() for c in s):
        return None, None, 'stuetze_von: nur host:port, ohne Schema, Pfad oder Zugangsdaten'
    h, sep, p = s.rpartition(':')
    if not sep or not h or not p.isdigit() or not 1 <= int(p) <= 65535 or len(p) > 5:
        return None, None, 'stuetze_von: host:port mit Port 1-65535'
    try:
        a = ipaddress.ip_address(h)
    except ValueError:
        a = None
    if a is not None:
        if a.version != 4 or not any(a in n for n in PRIVAT):
            return None, None, 'stuetze_von: IP-Adresse nicht aus einem privaten IPv4-Netz (RFC 1918)'
    elif (re.fullmatch(r'[0-9.]+', h) or not HOST_NAME.match(h) or h.lower() == 'localhost' or h.lower().endswith('.localhost')
          or any(re.fullmatch(r'\d+|0x[0-9a-f]*', x, re.I) for x in h.split('.'))):   # S2: 0x7f.1, reine Zahl, Oktett mit fuehrender Null
        return None, None, 'stuetze_von: Host ist weder eine private IPv4-Adresse noch ein gueltiger Name'
    return h, int(p), None


def schatten_lage(o, art):
    """-> (an, host, port, Satz). Der Schatten laeuft NUR am eigenen Standort mit gueltiger Option; sonst ist die App wie 0.3.0."""
    roh = str(o.get('stuetze_von') or '').strip()
    if not roh:
        if not KETTE_EIGEN_CODE or o.get('pruefstandort') is True or art != 'eigen':   # KETTE_EIGEN_CODE_V1: der Pruefstandort rechnet nie
            return False, None, None, 'aus (Option stuetze_von leer)'
        if not os.path.isfile(os.path.join(APP_KETTE, 'verteiler.py')) or os.path.islink(APP_KETTE):   # KETTE_EIGEN_CODE_V1
            return False, None, None, 'aus: Option stuetze_von leer und kein Code der Kette im Paket (kette/ fehlt)'
        return True, None, None, 'an: eigener Code der Kette aus dem Paket (Option stuetze_von leer, KETTE_EIGEN_CODE_V1)'
    if o.get('pruefstandort') is True or art != 'eigen':
        return False, None, None, 'aus: am Pruefstandort rechnet der Planer nie (Option stuetze_von wird nicht beachtet)'
    h, p, g = stuetze_von_pruefen(roh)
    if g:
        return False, None, None, 'VERWEIGERT (T4): %s -- die App laeuft ohne Schatten' % g
    return True, h, p, 'an: Stuetze von %s:%d' % (h, p)


def pfad_pruefen(p):
    """Pfad aus dem Verzeichnis der Stuetze -> None (gut) oder Grund. Die App vertraut dem Rechner nicht blind."""
    if not isinstance(p, str) or not p or len(p) > 255:
        return 'Pfad leer oder zu lang'
    if p.startswith('/') or '\\' in p or '//' in p or p.endswith('/'):
        return 'Pfad nicht relativ oder mit leerem Teil'
    teile = p.split('/')
    for t in teile:
        if t in ('.', '..'):
            return 'Pfad mit ..'
        if t.startswith('.'):
            return 'Punkt-Datei oder -Ordner'
        if not PFAD_ZEICHEN.match(t):
            return 'Zeichen im Pfad nicht erlaubt'
        if t in NIE_TEIL:
            return 'Name %s nie im Kettenheim' % t
    if teile[0] in NIE_OBEN:
        return 'Name %s nie aus der Stuetze' % teile[0]
    if NIE_WORT_S.search(p) or STUETZE_SPIEGEL_NEIN.search(p):
        return 'Schluessel-Name oder verbotenes Muster'
    if any(t.upper().startswith(STUETZE_MARKER_NEIN) for t in teile):   # wie der Motor: SCHARF_OK.txt, Z4_OK_alt/ ...
        return 'Marker eines Stellwegs (Name beginnt mit SCHARF_OK/Z4_OK)'
    if p in STUETZE_FEST_NEIN:
        return 'Datei des Schreibwegs oder des Motors'
    if teile[-1].endswith(('.pyc', '.neu')):
        return 'Endung nicht erlaubt'
    return None


def _hole(url, grenze, frist):
    """ein Abruf ohne Proxy und ohne Umleitung; FRIST_V1: hoechstens STUETZE_ABRUF_S je Abruf und nie ueber die Frist des Abgleichs."""
    ende = min(time.time() + STUETZE_ABRUF_S, frist)
    rq = urllib.request.Request(url, headers={'Accept': 'application/json, application/octet-stream'})
    with _OHNE_PROXY.open(rq, timeout=max(1.0, min(STUETZE_ZEIT_S, ende - time.time()))) as r:
        teile, n = [], 0
        while True:
            if time.time() > ende:
                raise SchattenFehler('Stuetze: Abruf ueber %d s bzw. Abgleich ueber %d s -- abgebrochen' % (STUETZE_ABRUF_S, STUETZE_ABGLEICH_S))
            blk = r.read1(65536)
            if not blk:
                break
            teile.append(blk)
            n += len(blk)
            if n > grenze:
                raise SchattenFehler('Antwort groesser %d B' % grenze)
        return r.status, dict((k.lower(), v) for k, v in r.headers.items()), b''.join(teile)


def _env_json(name):
    try:
        d = json.loads(os.environ.get(name) or '{}')
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def aufloesen(host):
    """-> Liste der IPv4-Adressen des Hosts. ES_AUFLOESUNG (nur Proben, wie ES_SUPERVISOR) ersetzt die Namensaufloesung."""
    fest = _env_json('ES_AUFLOESUNG').get(host)
    if isinstance(fest, list):
        return [str(x) for x in fest]
    try:
        ipaddress.IPv4Address(host)
        return [host]
    except ValueError:
        pass
    try:
        return sorted({x[4][0] for x in socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)})
    except (OSError, UnicodeError):
        return []


def adresse_pruefen(host):
    """ZIEL_GEPRUEFT_V1 (S2): vor JEDEM Abgleich den Host aufloesen; ALLE Adressen muessen privates IPv4 sein (RFC 1918), nie die eigene
    Adresse der App, nie Supervisor/Home Assistant und nicht deren internes Netz (/23 um den Supervisor). -> die eine Adresse, mit der verbunden
    wird (kein zweites Aufloesen). Wirft SchattenFehler."""
    A = aufloesen(host)
    if not A:
        raise SchattenFehler('Stuetze: Host nicht aufloesbar')
    fremd = set()
    for n in ('supervisor', 'homeassistant'):
        fremd |= set(aufloesen(n))
    eigen = set(aufloesen(socket.gethostname()))
    netze = []
    for x in fremd:
        try:
            netze.append(ipaddress.IPv4Network((int(ipaddress.IPv4Address(x)) & 0xFFFFFE00, 23)))
        except ValueError:
            pass
    for x in A:
        try:
            a = ipaddress.IPv4Address(x)
        except ValueError:
            raise SchattenFehler('Stuetze: Host loest nicht auf IPv4 auf')
        if not any(a in n for n in PRIVAT) or a.is_loopback or a.is_link_local:
            raise SchattenFehler('Stuetze: Host loest auf eine Adresse ausserhalb der privaten Netze auf')
        if x in eigen or x in fremd or any(a in n for n in netze):
            raise SchattenFehler('Stuetze: Host ist die App selbst, der Supervisor oder Home Assistant')
    return sorted(A)[0]


def _sicher_ordner(rel_ordner, basis_echt):
    """Ordner unter KETTE anlegen; kein Teil darf ein Verweis sein (ausser /data/kette/basis, solange der Code der App gilt -> dann Fehler)."""
    d = KETTE
    for t in [x for x in rel_ordner.split('/') if x]:
        d = os.path.join(d, t)
        if os.path.islink(d):
            if d == os.path.join(KETTE, 'basis') and basis_echt:
                os.remove(d)
            else:
                raise SchattenFehler('Verweis im Pfad unter dem Kettenheim')
        if os.path.lexists(d) and not os.path.isdir(d):
            raise SchattenFehler('Datei statt Ordner im Pfad unter dem Kettenheim')
    os.close(_heim_ordner_fd(rel_ordner, anlegen=True))   # HEIM_FD_V1: anlegen per dir_fd, nie ueber einen Verweis
    if not (os.path.realpath(d) + '/').startswith(os.path.realpath(KETTE) + '/'):
        raise SchattenFehler('Pfad fuehrt aus dem Kettenheim')
    return d


def _ziel(rel):
    z = os.path.join(KETTE, *rel.split('/'))
    if not (os.path.realpath(os.path.dirname(z)) + '/').startswith(os.path.realpath(KETTE) + '/') or os.path.islink(z) or os.path.isdir(z):
        raise SchattenFehler('Ziel kein einfacher Pfad im Kettenheim')
    return z


def _md5_lokal(rel):
    try:
        _ziel(rel)
        fd = _heim_datei_fd(rel)   # HEIM_FD_V1: nie ueber einen Verweis
    except (OSError, SchattenFehler):
        return None
    h = hashlib.md5()
    with os.fdopen(fd, 'rb') as f:
        for blk in iter(lambda: f.read(65536), b''):
            h.update(blk)
    return h.hexdigest()


def _schreiben(rel, b, basis_echt, mtime=None):
    _sicher_ordner(os.path.dirname(rel), basis_echt)
    _ziel(rel)
    dfd = _heim_ordner_fd(os.path.dirname(rel))   # HEIM_FD_V1: Ordner per dir_fd, Temp-Datei O_EXCL|O_NOFOLLOW, Tausch im selben Ordner
    try:
        tmp = '.%s.stuetze_neu' % os.path.basename(rel)
        try:
            os.unlink(tmp, dir_fd=dfd)
        except FileNotFoundError:
            pass
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o644, dir_fd=dfd)
        with os.fdopen(fd, 'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
            os.fchmod(f.fileno(), 0o644)
            if mtime is not None:   # mtime aus dem Verzeichnis: zeitstrahl waehlt den juengsten Plan nach mtime (Abholzeit waere falsch)
                os.utime(f.fileno(), (mtime, mtime))
        os.replace(tmp, os.path.basename(rel), src_dir_fd=dfd, dst_dir_fd=dfd)
    finally:
        os.close(dfd)


def _loeschen(rel):
    try:
        _ziel(rel)
        dfd = _heim_ordner_fd(os.path.dirname(rel))   # HEIM_FD_V1
    except (OSError, SchattenFehler):
        return False
    try:
        if not stat.S_ISREG(os.stat(os.path.basename(rel), dir_fd=dfd, follow_symlinks=False).st_mode):
            return False
        os.unlink(os.path.basename(rel), dir_fd=dfd)
        return True
    except FileNotFoundError:
        return False
    finally:
        os.close(dfd)


def verweise_heim(basis_echt):
    """/data/kette/anlage -> /data/anlage (Standort der App; zeitstrahl liest ~/anlage/katalog.json); /data/kette/basis -> Code der App,
    solange die Stuetze kein basis/ liefert (sonst ein echter Ordner aus der Stuetze)."""
    os.makedirs(KETTE, exist_ok=True)
    for name, q, soll in (('anlage', os.path.join(DATA, 'anlage'), True), ('basis', os.path.join(APP, 'basis'), not basis_echt)):
        z = os.path.join(KETTE, name)
        if not soll:
            if os.path.islink(z):
                os.remove(z)
            continue
        if os.path.islink(z) and os.readlink(z) == q:
            continue
        if os.path.islink(z) or os.path.isfile(z):
            os.remove(z)
        elif os.path.isdir(z):
            shutil.rmtree(z)
        os.symlink(q, z)


def _atomar_json(p, d):
    with open(p + '.neu', 'w', encoding='ascii') as f:
        f.write(json.dumps(d, ensure_ascii=True, sort_keys=True, indent=1) + '\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(p + '.neu', p)


def code_md5(dateien):
    """md5 ueber '\n'.join(sorted('<pfad>:<md5>')) aller code-Dateien, UTF-8, ohne Zeilenende am Schluss -- dieselbe Rechnung wie
    werkzeug/s9_vergleich.py V2 auf dem Rechner (SCHNITTSTELLE.md Abschnitt 11)."""
    return hashlib.md5('\n'.join(sorted('%s:%s' % (d['pfad'], d['md5']) for d in dateien if d['art'] == 'code')).encode('utf-8')).hexdigest()


def _stand_lesen():
    try:
        s = json.load(open(KETTE_STAND, encoding='ascii'))
        s = s if isinstance(s, dict) else {}
    except (OSError, ValueError):
        s = {}
    s['geliefert'] = s.get('geliefert') if isinstance(s.get('geliefert'), dict) else {}
    return s


def reste_raeumen():
    """REST_RAEUMEN_V1 (S3): Reste eines abgebrochenen Schreibens (*.stuetze_neu im Kettenheim, *.neu der App-Dateien) weg; nur Dateien."""
    for p in (KETTE_STATUS, KETTE_STAND, KETTE_SAAT, KETTE_PLAN):
        if os.path.isfile(p + '.neu') and not os.path.islink(p + '.neu'):
            os.remove(p + '.neu')
    for _w, _d, fs, dfd in os.fwalk(KETTE):   # HEIM_FD_V1: fwalk mit dir_fd, unlink folgt nie
        for f in fs:
            if f.startswith('.') and f.endswith('.stuetze_neu'):
                try:
                    if stat.S_IFMT(os.stat(f, dir_fd=dfd, follow_symlinks=False).st_mode) in (stat.S_IFREG, stat.S_IFLNK):
                        os.unlink(f, dir_fd=dfd)
                except FileNotFoundError:
                    pass


def stuetze_abgleichen(host, port, eigen=None):
    """Verzeichnis holen, jede Angabe selbst pruefen, Dateien je Art abgleichen (atomar je Datei). -> Info fuer den Status.
    Wirft SchattenFehler(Grund): dann kein Lauf.
    BUCHFUEHRUNG_V1 (MUSS 2): /data/kette_stuetze.json 'geliefert' traegt JEDE Datei, die die Stuetze je geliefert hat -- ergaenzt (atomar) BEVOR
    die Datei geschrieben wird, ein Eintrag geht nur mit dem Loeschen der Datei weg. Jeder Abgleich loescht zuerst, was das aktuelle Verzeichnis
    nicht mehr nennt (code, wert, marke) -- auch nach einem gescheiterten oder per SIGKILL abgebrochenen Abgleich. saat: geholt, solange
    'saat_fertig' fehlt; das setzt erst der erste VOLLSTAENDIG erfolgreiche Abgleich.
    EIGEN_V1 (V12): eigen = Pfade, die die App selbst fortschreibt -- eine wert-Datei darunter wird nie geholt und nie geloescht (fehlt sie im
    Verzeichnis, geht nur ihr Eintrag aus 'geliefert')."""
    eigen = frozenset(eigen or ())
    frist = time.time() + STUETZE_ABGLEICH_S
    ip = adresse_pruefen(host)
    ziel = _env_json('ES_VERBINDE').get(ip, ip)   # nur Proben: die gepruefte Adresse auf eine Attrappe abbilden
    basis_url = 'http://%s:%d/api/v1/stuetze' % (ziel, port)
    reste_raeumen()
    try:
        st, _k, b = _hole(basis_url, STUETZE_LISTE_MAX, frist)
        d = json.loads(b.decode('utf-8'))
    except urllib.error.HTTPError as x:
        raise SchattenFehler('Stuetze antwortet HTTP %s%s' % (x.code, ' (Umleitung -- nie befolgt)' if 300 <= x.code < 400 else ''))
    except SchattenFehler:
        raise
    except (OSError, ValueError, UnicodeDecodeError) as x:
        raise SchattenFehler('Stuetze nicht erreichbar (%s)' % type(x).__name__)
    if not isinstance(d, dict) or d.get('schnittstelle') != 1 or d.get('fassung') != 'STUETZE_V1' or not isinstance(d.get('dateien'), list):
        raise SchattenFehler('Stuetze: Verzeichnis nicht STUETZE_V1')
    L = d['dateien']
    v_ = d.get('verweigert', 0)
    if isinstance(v_, bool) or not isinstance(v_, int) or v_ != 0:   # der Rechner hielt Treffer auf: sonst rechnete die App womoeglich mit fehlendem Code
        raise SchattenFehler('Stuetze: %s Treffer verweigert -- kein Lauf' % (v_ if isinstance(v_, int) else '?'))
    if len(L) > STUETZE_N_MAX:
        raise SchattenFehler('Stuetze: mehr als %d Dateien' % STUETZE_N_MAX)
    gesehen, summe = set(), 0
    for e in L:
        if not isinstance(e, dict):
            raise SchattenFehler('Stuetze: Eintrag kein Objekt')
        g = pfad_pruefen(e.get('pfad'))
        if g:
            raise SchattenFehler('Stuetze: %s (Eintrag %d)' % (g, L.index(e) + 1))
        if e.get('art') not in ARTEN:
            raise SchattenFehler('Stuetze: Art unbekannt (Eintrag %d)' % (L.index(e) + 1))
        n = e.get('bytes')
        if isinstance(n, bool) or not isinstance(n, int) or n < 0 or n > STUETZE_DATEI_MAX:
            raise SchattenFehler('Stuetze: Groesse unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if not isinstance(e.get('md5'), str) or not re.fullmatch(r'[0-9a-f]{32}', e['md5']):
            raise SchattenFehler('Stuetze: md5 unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if e['art'] == 'marke' and (n != 0 or e['md5'] != MD5_LEER):
            raise SchattenFehler('Stuetze: Marke nicht leer (Eintrag %d)' % (L.index(e) + 1))
        mt = e.get('mtime')
        if mt is not None and (isinstance(mt, bool) or not isinstance(mt, (int, float)) or not 0 <= mt < 4102444800):
            raise SchattenFehler('Stuetze: mtime unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if e['pfad'] in gesehen:
            raise SchattenFehler('Stuetze: Pfad doppelt')
        gesehen.add(e['pfad'])
        summe += n
    aus = [e for e in L if any(x in AUSLASSEN_TEIL for x in e['pfad'].split('/'))]
    L = [e for e in L if e not in aus]   # nur die Anzeige des Zeitstrahls (Test-Berichte) fehlt dann in der App; gezaehlt im Status
    if summe > STUETZE_SUMME_MAX:
        raise SchattenFehler('Stuetze: zusammen mehr als %d MB' % (STUETZE_SUMME_MAX // 1048576))
    code = [e for e in L if e['art'] == 'code']
    for name in ('verteiler.py', 'zeitstrahl.py'):
        if not any(e['pfad'] == name for e in code):
            raise SchattenFehler('Stuetze: code ohne %s' % name)
    stand = _stand_lesen()
    G = stand['geliefert']
    jetzt_da = {e['pfad'] for e in L}
    weg = 0
    for rel in sorted(G):   # BUCHFUEHRUNG_V1: zuerst loeschen, was nicht mehr genannt ist (nie ein Eintrag ohne Loeschen verloren)
        if G[rel] in ('code', 'wert', 'marke') and rel not in jetzt_da:
            if G[rel] == 'wert' and rel in eigen:   # EIGEN_V1: die App schreibt sie selbst fort -- nie loeschen
                pass
            elif isinstance(rel, str) and '..' not in rel.split('/') and not rel.startswith('/'):
                weg += 1 if _loeschen(rel) else 0
            del G[rel]
            _atomar_json(KETTE_STAND, stand)
    Q = stand.get('konfig') if isinstance(stand.get('konfig'), dict) else {}   # KONFIG_RAEUMEN_V1: was der Konfigurationsordner ohne Stuetze gab
    marken_jetzt = {e['pfad'] for e in L if e['art'] == 'marke'}
    for rel in sorted(Q):
        if rel in KONFIG_IMMER:
            continue   # STARTWERTE_KONFIG_V1: bleibt Sache des Konfigurationsordners
        if rel in MARKEN_ERLAUBT:
            if rel in marken_jetzt:
                G[rel] = 'marke'   # die Stuetze nennt sie: ab jetzt ihre -- zieht der Rechner sie zurueck, geht sie
            elif isinstance(rel, str) and '..' not in rel.split('/') and not rel.startswith('/'):
                weg += 1 if _loeschen(rel) else 0   # die Stuetze nennt sie nicht: die Freigabe aus marken.json gilt nicht mehr
        del Q[rel]
        _atomar_json(KETTE_STAND, stand)
    basis_echt = any(e['pfad'].startswith('basis/') for e in code)
    verweise_heim(basis_echt)
    geholt = 0
    saat_fertig = stand.get('saat_fertig') is True

    def buchen(rel, art):
        if art != 'saat' and G.get(rel) != art:
            G[rel] = art
            _atomar_json(KETTE_STAND, stand)
    for e in L:
        rel, art = e['pfad'], e['art']
        if art == 'marke':
            if _md5_lokal(rel) != MD5_LEER:
                buchen(rel, art)
                _schreiben(rel, b'', basis_echt, e.get('mtime'))
            continue
        if art == 'saat' and (saat_fertig or _md5_lokal(rel) is not None):
            continue   # eigener Zustand des Planers: nur bis zum ersten vollstaendigen Abgleich geholt, danach schreibt die App ihn fort
        if art == 'wert' and rel in eigen:
            continue   # EIGEN_V1: die App schreibt diese Datei selbst fort -- der Stand des Rechners ueberschreibt sie nie
        if art in ('code', 'wert') and _md5_lokal(rel) == e['md5']:
            buchen(rel, art)
            continue
        try:
            st, kopf, b = _hole(basis_url + '/datei?' + urllib.parse.urlencode({'pfad': rel}), STUETZE_DATEI_MAX, frist)
        except urllib.error.HTTPError as x:
            raise SchattenFehler('Stuetze: Datei HTTP %s (%s)%s' % (x.code, art, ' (Umleitung -- nie befolgt)' if 300 <= x.code < 400 else ''))
        except SchattenFehler:
            raise
        except OSError as x:
            raise SchattenFehler('Stuetze: Datei nicht lesbar (%s)' % type(x).__name__)
        m = hashlib.md5(b).hexdigest()
        if m != e['md5'] or len(b) != e['bytes'] or kopf.get('x-stuetze-md5', m) != m:
            raise SchattenFehler('Stuetze: md5 oder Groesse falsch (%s, Eintrag %d)' % (art, L.index(e) + 1))
        buchen(rel, art)
        _schreiben(rel, b, basis_echt, e.get('mtime'))
        geholt += 1
        if art == 'saat':   # PLAN_EIGEN_V1: Saat-Namen merken -- ein Saat-Plan des Rechners ist nie der Plan der App
            try:
                alt_s = json.load(open(KETTE_SAAT, encoding='ascii'))
                alt_s = alt_s if isinstance(alt_s, list) else []
            except (OSError, ValueError):
                alt_s = []
            _atomar_json(KETTE_SAAT, sorted(set(alt_s) | {rel}))
    falsch = [e['pfad'] for e in code if _md5_lokal(e['pfad']) != e['md5']]
    if falsch:
        raise SchattenFehler('Code unvollstaendig: %d von %d code-Dateien ohne richtige md5' % (len(falsch), len(code)))
    stand.update(fassung='KETTE_STAND_V2', saat_fertig=True)
    _atomar_json(KETTE_STAND, stand)
    return {'von': '%s:%d' % (host, port), 'adresse': ip, 'stand': d.get('stand'), 'code_md5': code_md5(L), 'n_code': len(code),
            'n_eigen': sum(1 for e in L if e['art'] == 'wert' and e['pfad'] in eigen),   # EIGEN_V1
            'n_wert': sum(1 for e in L if e['art'] == 'wert'), 'n_marke': sum(1 for e in L if e['art'] == 'marke'),
            'n_saat': sum(1 for e in L if e['art'] == 'saat'), 'geholt': geholt, 'geloescht': weg, 'ausgelassen': len(aus),
            'fehler': None, 'quelle': 'stuetze',   # KETTE_EIGEN_CODE_V1: woher der Code kam
            'zulieferer_fehlen': [n + '.py' for n in ZULIEFERER if not any(e['pfad'] == n + '.py' for e in code)]}   # KETTE_SCHATTEN_V2


def paket_verzeichnis():
    """KETTE_EIGEN_CODE_V1: der Code der Kette im Paket (APP_KETTE) in der Form des Verzeichnisses der Stuetze (nur art code) -> Liste. Je Pfad
    dieselben Pruefungen wie bei der Stuetze (pfad_pruefen), nur .py, nur einfache Dateien bis STUETZE_DATEI_MAX, kein Verweis; verteiler.py und
    zeitstrahl.py muessen da sein. Wirft SchattenFehler."""
    if os.path.islink(APP_KETTE) or not os.path.isdir(APP_KETTE):
        raise SchattenFehler('Paket ohne Code der Kette (kette/ fehlt im Abbild)')
    L, summe = [], 0
    for w, dirs, files in os.walk(APP_KETTE):
        dirs[:] = sorted(d_ for d_ in dirs if d_ != '__pycache__')
        if any(os.path.islink(os.path.join(w, d_)) for d_ in dirs):
            raise SchattenFehler('Paket: Verweis im Code der Kette')
        for f in sorted(files):
            p = os.path.join(w, f)
            rel = os.path.relpath(p, APP_KETTE).replace(os.sep, '/')
            g = pfad_pruefen(rel) or (None if f.endswith('.py') else 'kein Python')
            if g:
                raise SchattenFehler('Paket: %s (%s)' % (g, rel[:80]))
            st_ = os.lstat(p)
            if not stat.S_ISREG(st_.st_mode) or st_.st_size > STUETZE_DATEI_MAX:
                raise SchattenFehler('Paket: %s ist keine einfache Datei bis %d MB' % (rel[:80], STUETZE_DATEI_MAX // 1048576))
            with open(p, 'rb') as fh:
                b = fh.read(STUETZE_DATEI_MAX + 1)
            summe += len(b)
            L.append({'pfad': rel, 'art': 'code', 'bytes': len(b), 'md5': hashlib.md5(b).hexdigest()})
    if len(L) > STUETZE_N_MAX or summe > STUETZE_SUMME_MAX:
        raise SchattenFehler('Paket: mehr als %d Dateien oder %d MB im Code der Kette' % (STUETZE_N_MAX, STUETZE_SUMME_MAX // 1048576))
    for name in ('verteiler.py', 'zeitstrahl.py'):
        if not any(e['pfad'] == name for e in L):
            raise SchattenFehler('Paket: code ohne %s' % name)
    return L


def konfig_quellen(namen=None):
    """EIGEN_QUELLE_V1 (nur ohne Stuetze): -> ({rel im Kettenheim: bytes}, [Hinweise]) aus dem Konfigurationsordner: KONFIG_WERTE (gueltiges
    JSON-Objekt, einfache Datei bis KONFIG_WERT_MAX) und die Marken aus marken.json (Fassung MARKEN_V1; nur MARKEN_ERLAUBT, leer). Unbrauchbar ->
    nicht genommen, ein Hinweis ohne Wert. Wirft nie."""
    q, h = {}, []
    for rel, name in sorted((dict(KONFIG_WERTE, **KONFIG_IMMER) if namen is None else namen).items()):   # STARTWERTE_KONFIG_V1: namen = nur diese, ohne Marken
        p = os.path.join(KONFIG, name)
        if not os.path.lexists(p):
            continue
        try:
            if os.path.islink(p) or not os.path.isfile(p) or os.path.getsize(p) > KONFIG_WERT_MAX:
                raise OSError('keine einfache Datei bis %d kB' % (KONFIG_WERT_MAX // 1024))
            with open(p, 'rb') as f:
                b = f.read(KONFIG_WERT_MAX + 1)
            if not isinstance(json.loads(b.decode('utf-8')), dict):
                raise ValueError('kein JSON-Objekt')
            q[rel] = b
        except (OSError, ValueError, UnicodeDecodeError) as x:
            h.append('%s im Konfigurationsordner unbrauchbar (%s) -- der Stand im Kettenheim bleibt' % (name, type(x).__name__))
    if namen is not None:   # STARTWERTE_KONFIG_V1
        return q, h
    p = os.path.join(KONFIG, MARKEN_DATEI)
    if os.path.lexists(p):
        try:
            with open(p, encoding='utf-8') as f:
                d = json.loads(f.read(4096))
            an = d.get('an') if isinstance(d, dict) and d.get('fassung') == MARKEN_FASSUNG else None
            if not isinstance(an, list) or not all(isinstance(x_, str) for x_ in an):
                raise ValueError('nicht MARKEN_V1')
            n_fremd = sum(1 for x_ in an if x_ not in MARKEN_ERLAUBT)
            if n_fremd:
                h.append('marken.json nennt %d unbekannte Marke(n) -- nicht gesetzt' % n_fremd)
            for x_ in an:
                if x_ in MARKEN_ERLAUBT:
                    q[x_] = b''
        except (OSError, ValueError, UnicodeDecodeError) as x:
            h.append('marken.json unbrauchbar (%s) -- keine Marke' % type(x).__name__)
    return q, h


def eigen_abgleichen(eigen=None):
    """KETTE_EIGEN_CODE_V1: der Abgleich ohne Stuetze. Code aus dem Paket, Werte und Marken aus dem Konfigurationsordner (EIGEN_QUELLE_V1),
    Buchfuehrung wie stuetze_abgleichen (BUCHFUEHRUNG_V1: gebucht, bevor geschrieben). Was die Stuetze frueher geliefert hat ('geliefert'): code,
    den das Paket nicht nennt -> weg; die WP-Sperre motor/wp_anhalten.json -> weg, ausser die Bruecke fuehrt sie (eigen); Marken -> weg, ausser
    marken.json nennt sie; jeder andere Wert bleibt als eigener Stand liegen (sein Eintrag geht). Eine Marke aus marken.json, die die Datei nicht
    mehr nennt -> weg. saat: nichts. -> Info wie stuetze_abgleichen (von 'paket'). Wirft SchattenFehler."""
    eigen = frozenset(eigen or ())
    L = paket_verzeichnis()   # zuerst: ein Fehler des Pakets laesst das Kettenheim unberuehrt
    reste_raeumen()
    quellen, hinweise = konfig_quellen()
    stand = _stand_lesen()
    G = stand['geliefert']
    Q = stand.get('konfig') if isinstance(stand.get('konfig'), dict) else {}
    stand['konfig'] = Q
    jetzt_da = {e['pfad'] for e in L}
    weg = 0
    for rel in sorted(G):
        art = G[rel]
        if art == 'code' and rel in jetzt_da:
            continue
        if art == 'code' or (art == 'wert' and rel == WP_BRUECKE_REL and rel not in eigen) or (art == 'marke' and rel not in quellen):
            if isinstance(rel, str) and '..' not in rel.split('/') and not rel.startswith('/'):
                weg += 1 if _loeschen(rel) else 0
        del G[rel]   # ein Wert bleibt als eigener Stand liegen -- nur sein Eintrag geht (die Stuetze fuehrt ihn nicht mehr)
        _atomar_json(KETTE_STAND, stand)
    for rel in sorted(Q):
        if rel not in quellen:
            if rel in MARKEN_ERLAUBT:
                weg += 1 if _loeschen(rel) else 0
            del Q[rel]
            _atomar_json(KETTE_STAND, stand)
    basis_echt = any(e['pfad'].startswith('basis/') for e in L)
    verweise_heim(basis_echt)
    geholt = 0
    for e in L:
        rel = e['pfad']
        if _md5_lokal(rel) != e['md5']:
            with open(os.path.join(APP_KETTE, *rel.split('/')), 'rb') as fh:
                b = fh.read(STUETZE_DATEI_MAX + 1)
            if hashlib.md5(b).hexdigest() != e['md5']:
                raise SchattenFehler('Paket: %s hat sich beim Lesen geaendert' % rel[:80])
            G[rel] = 'code'
            _atomar_json(KETTE_STAND, stand)
            _schreiben(rel, b, basis_echt)
            geholt += 1
        elif G.get(rel) != 'code':
            G[rel] = 'code'
            _atomar_json(KETTE_STAND, stand)
    for rel, b in sorted(quellen.items()):
        m = hashlib.md5(b).hexdigest()
        if Q.get(rel) != m:
            Q[rel] = m
            _atomar_json(KETTE_STAND, stand)
        if _md5_lokal(rel) != m:
            _schreiben(rel, b, basis_echt)
            geholt += 1
    falsch = [e['pfad'] for e in L if _md5_lokal(e['pfad']) != e['md5']]
    if falsch:
        raise SchattenFehler('Code unvollstaendig: %d von %d code-Dateien ohne richtige md5' % (len(falsch), len(L)))
    stand.update(fassung='KETTE_STAND_V2', saat_fertig=True, quelle=PAKET_QUELLE)
    _atomar_json(KETTE_STAND, stand)
    return {'von': PAKET_QUELLE, 'adresse': None, 'stand': VERSION, 'code_md5': code_md5(L), 'n_code': len(L),
            'n_eigen': len(eigen), 'n_wert': sum(1 for r_ in quellen if r_ not in MARKEN_ERLAUBT), 'n_marke': sum(1 for r_ in quellen if r_ in MARKEN_ERLAUBT),
            'n_saat': 0, 'geholt': geholt, 'geloescht': weg, 'ausgelassen': 0, 'fehler': None, 'quelle': PAKET_QUELLE,
            'konfig': sorted(quellen), 'hinweise': hinweise,
            'zulieferer_fehlen': [n + '.py' for n in ZULIEFERER if not any(e['pfad'] == n + '.py' for e in L)]}


def startwerte_abgleichen():
    """STARTWERTE_KONFIG_V1 (mit Stuetze; ohne Stuetze macht es eigen_abgleichen): KONFIG_IMMER aus dem Konfigurationsordner ins Kettenheim, wenn
    die md5 anders ist. -> ([Hinweise], geholt). Fehlt die Datei im Konfigurationsordner: die im Kettenheim bleibt. Wirft SchattenFehler."""
    q, h = konfig_quellen(KONFIG_IMMER)
    geholt = 0
    for rel, b in sorted(q.items()):
        if _md5_lokal(rel) != hashlib.md5(b).hexdigest():
            _schreiben(rel, b, False)
            geholt += 1
    return h, geholt


def startwerte_lage():
    """STARTWERTE_KONFIG_V1: -> {'an': Startwerte im Kettenheim, 'grund': None oder Text ohne Wert}."""
    rel = next(iter(KONFIG_IMMER))
    if _md5_lokal(rel) is not None:
        return {'an': True, 'grund': None}
    return {'an': False, 'grund': '%s fehlt im Konfigurationsordner der App -- modell lernt ohne Startwerte des Standorts' % KONFIG_IMMER[rel]}


def eta_lage():
    """ETA_KONFIG_V1: KONFIG/eta.json = {"url": "http://host[:port]"} -> (url oder None, Grund oder None). Pruefung wie evcc_lage; nie ein
    Wert im Grund."""
    p = os.path.join(KONFIG, ETA_DATEI)
    if not os.path.isfile(p):
        return None, 'eta.json fehlt im Konfigurationsordner der App -- waermefelder liest den Kessel nicht'
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.read(4096))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, 'eta.json unlesbar (%s) -- waermefelder liest den Kessel nicht' % type(x).__name__
    u = d.get('url') if isinstance(d, dict) else None
    m = EVCC_URL.match(u) if isinstance(u, str) else None
    h = m.group(1) if m else ''
    try:
        ip_ = ipaddress.IPv4Address(h)
    except ValueError:
        ip_ = None
    if not m or (ip_ is None and (not HOST_NAME.match(h) or re.fullmatch(r'[0-9.]+', h))) or (m.group(2) and not 1 <= int(m.group(2)) <= 65535):
        return None, 'eta.json ungueltig (erwartet {"url": "http://host[:port]"} ohne Pfad und Zugangsdaten) -- waermefelder liest den Kessel nicht'
    return u, None


def heim_pruefen():
    """vor jedem Lauf: kein Marker, kein Stellweg-Test im Kettenheim (T4 zaehlt sie unter /data), Groesse unter HEIM_MAX_MB -- OHNE das Kernheim
    (KERN_GRENZE_V1: dessen Groesse steht danach in KERN_MB, seine eigene Grenze KERN_MAX_MB haelt nur den Kern an). -> MB"""
    n, nk = 0, 0
    kw = os.path.join(KETTE, KERN_REL)
    te_ = os.path.join(KETTE, TEST_EIGEN_ORDNER_REL)   # TEST_EIGEN_HEIM_V1: Berichtsordner der App-eigenen Tests (TEST_EIGEN_V1)
    for w, dirs, files in os.walk(KETTE):
        im_kern = w == kw or w.startswith(kw + os.sep)   # KERN_GRENZE_V1: Marker gelten auch dort, die Groesse zaehlt getrennt
        for x in files + dirs:
            if TEST_EIGEN_HEIM and x in dirs and os.path.join(w, x) == te_ and not os.path.islink(te_):
                continue   # TEST_EIGEN_HEIM_V1: den legt die App selbst an (Berichte ihrer Tests) -- kein fremder Rest, sperrt die Kette nicht
            if x in ('SCHARF_OK', 'Z4_OK', 'stellweg_test') and not (STELLEN and x in files and abgeleitet_rel(os.path.join(w, x), KETTE)):   # STELLEN_V1
                raise SchattenFehler('Marker oder Stellweg-Test im Kettenheim (%s)' % x)
        for f in files:
            try:
                g_ = os.lstat(os.path.join(w, f)).st_size
            except OSError:
                continue
            if im_kern:
                nk += g_
            else:
                n += g_
    KERN_MB[0] = round(nk / 1048576.0, 1)
    mb = round(n / 1048576.0, 1)
    if mb > HEIM_MAX_MB:
        raise SchattenFehler('Kettenheim %.0f MB > %d MB' % (mb, HEIM_MAX_MB))
    return mb


def pfad_ohne_influx():
    """PATH der Skripte: die ueblichen Ordner des Abbilds, ohne einen Ordner, in dem ein Programm 'influx' liegt."""
    return os.pathsep.join(d for d in ('/usr/local/bin', '/usr/bin', '/bin') if not os.path.exists(os.path.join(d, 'influx')))


def plaene_jetzt():
    """PLAN_EIGEN_V1: {Name: (Groesse, mtime_ns)} der plan_*.json im Kettenheim"""
    d = os.path.join(KETTE, 'verteiler')
    out = {}
    try:
        for x in os.listdir(d):
            if re.fullmatch(r'plan_[A-Za-z0-9_]+\.json', x) and os.path.isfile(os.path.join(d, x)) and not os.path.islink(os.path.join(d, x)):
                s_ = os.stat(os.path.join(d, x))
                out[x] = (s_.st_size, s_.st_mtime_ns)
    except OSError:
        pass
    return out


def ha_seit():
    """NEUSTART_ABSICHT_V1 (26.12.2026): seit wann der Motor ohne Unterbrechung mit HA verbunden ist (Unix-Sekunden als Text), getrennt: seit wann. Der Verteiler laesst
    kurz danach bei einem gescheiterten Lauf die letzte gute Absicht liegen. Unbekannt -> '' (dann gilt nur, was der Verteiler selbst sieht). Wirft nie."""
    try:
        v_ = str((http_json(MOTOR_URL[0] + 'zustand', zeit=5)[1].get('mitschnitt') or {}).get('verbindung') or '')
        return '%.0f' % datetime.datetime.fromisoformat(v_.split(' seit ', 1)[1]).timestamp()
    except Exception:   # noqa: BLE001
        return ''


def zeitreihe_ohne_preise():
    """PREIS_ZUERST_V1: rechnete der juengste Plan der Zeitreihe (hoechstens eine Stunde alt) mit dem festen Ersatzpreis? Wirft nie."""
    d = os.path.join(KETTE, 'zeitreihe')
    try:
        L = [x for x in (os.path.join(d, n) for n in os.listdir(d) if re.fullmatch(r'plan_[A-Za-z0-9_]+\.json', n)) if os.path.isfile(x) and not os.path.islink(x)]
        p = max(L, key=os.path.getmtime)
        if time.time() - os.path.getmtime(p) > 3600:
            return False
        with os.fdopen(os.open(p, os.O_RDONLY | _O_HEIM), encoding='utf-8') as f:
            return str(json.loads(f.read(4000000)).get('preis_quelle')).startswith('FALLBACK')
    except (OSError, ValueError, AttributeError):
        return False


def plan_eigen(vorher, rc):
    """PLAN_EIGEN_V1: der Plan, den DIESER Verteiler-Lauf neu geschrieben hat (rc 0, neu oder geaendert, kein Saat-Name) -> Kopie nach
    /data/kette_plan.json (atomar) und {plan_datei, plan_md5}; sonst beide None (die Kopie des letzten eigenen Plans bleibt)."""
    if rc != 0 or vorher is None:
        return {'plan_datei': None, 'plan_md5': None}
    try:
        saat = {x.rsplit('/', 1)[-1] for x in json.load(open(KETTE_SAAT, encoding='ascii'))}
    except (OSError, ValueError, TypeError):
        saat = set()
    neu = sorted(n for n, w in plaene_jetzt().items() if vorher.get(n) != w and n not in saat)
    if not neu:
        return {'plan_datei': None, 'plan_md5': None}
    try:
        b = _heim_lesen('verteiler/' + neu[-1])   # HEIM_FD_V1: nie ueber einen Verweis (root kopierte sonst eine fremde Datei in die Auskunft)
    except (OSError, SchattenFehler):
        return {'plan_datei': None, 'plan_md5': None}
    with open(KETTE_PLAN + '.neu', 'wb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.replace(KETTE_PLAN + '.neu', KETTE_PLAN)
    return {'plan_datei': neu[-1], 'plan_md5': hashlib.md5(b).hexdigest()}


def ablage_stand():
    """ABLAGE_WEG_V1: {Dateiname: (Groesse, mtime_ns)} der regulaeren <eid>.json in der Ablage des Lesetors, ohne die eigenen der App (EIGEN_ABLAGE_V1)"""
    out = {}
    try:
        for x in os.listdir(LT_ABLAGE):
            p = os.path.join(LT_ABLAGE, x)
            if x.endswith('.json') and not x.startswith('.') and EID_ABLAGE.match(x[:-5]) and not EIGEN_ABLAGE.match(x[:-5]) and os.path.isfile(p) and not os.path.islink(p):
                s_ = os.stat(p)
                out[x] = (s_.st_size, s_.st_mtime_ns)
    except OSError:
        pass
    return out


def zl_ablage_merken(vorher):
    """ABLAGE_WEG_V1: nach einem Zulieferer-Schritt die eids, deren Ablage er neu schrieb, in /data/kette_zulieferer_ablage.json (Vereinigung)"""
    neu = {x[:-5] for x, w in ablage_stand().items() if vorher.get(x) != w}
    if not neu:
        return
    try:
        alt = json.load(open(KETTE_ZL_ABLAGE, encoding='ascii'))
        alt = {x for x in alt if isinstance(x, str) and EID_ABLAGE.match(x)} if isinstance(alt, list) else set()
    except (OSError, ValueError):
        alt = set()
    if not neu <= alt:
        _atomar_json(KETTE_ZL_ABLAGE, sorted(alt | neu))


# ---------------------------------------------------------------- vorab uebersetzter Code (VORAB_V1)
VORAB = True   # VORAB_V1 (30.12.2026): Rueckweg: sed -i 's/^VORAB = True/VORAB = False/' start.py -- jeder Lauf uebersetzt seinen Code wieder selbst
VORAB_LAGE = {'ordner': None, 'n': 0, 'grund': 'noch nicht uebersetzt'}
VORAB_ZEIT_S = 600       # laenger darf das Uebersetzen beim Start nicht dauern, dann bleibt es wie ohne
VORAB_FREI_MB = 100     # so viel muss bei /tmp und /data frei sein (der Vorrat braucht rund 16 MB, die App faehrt unter PLATZ_MIN herunter)
VORAB_NIE = re.compile(r'(^|/)(verteiler_test|standorte_test|einmal_test|gemeinsam_\w+_test)\.py$')
# als eigener Prozess (sein Speicher ist danach frei). Quelle ist nur das Abbild; die Pruefsumme der Quelle steht in jeder Datei, Python uebersetzt eine
# Datei mit anderem Inhalt selbst (Code vom Rechner, Rueckweg-Schalter) -- alter Code laeuft nie.
_VORAB_CODE = """import sys,os
os.nice(10)
import importlib.util as u,importlib._bootstrap_external as b
von,heim,ziel=sys.argv[1:4]
n=0
for rel in sys.argv[4:]:
    try:
        with open(os.path.join(von,rel),'rb') as f: q=f.read()
        p=os.path.join(heim,rel)
        d=os.path.join(ziel,rel)+'c'
        os.makedirs(os.path.dirname(d),mode=0o755,exist_ok=True)
        c=b._code_to_hash_pyc(compile(q,p,'exec',dont_inherit=True),u.source_hash(q),True)
        with open(d+'.neu','wb') as f: f.write(c)
        os.chmod(d+'.neu',0o644)
        os.replace(d+'.neu',d)
        n+=1
    except (SyntaxError,ValueError): pass
print(n)
"""
# startet ein Skript wie `python -B <skript> ...` (argv, sys.path[0], __main__, __file__), holt seinen Code aber aus dem Vorrat, wenn er zur Quelle passt.
# Umgelenkt wird nur, was im Kettenheim liegt: PYTHONPYCACHEPREFIX naehme auch Python selbst und requests ihren fertigen Code (gemessen: kein Gewinn mehr).
# Er liegt als Datei `start` im Vorrat: die Kommandozeile bleibt kurz (pgrep sieht Skript und Argumente). Eine beschaedigte Datei im Vorrat uebersetzt er neu.
_VORAB_STARTER = """import sys
def _start():
    import os,importlib.machinery as m,importlib._bootstrap_external as b
    ziel=os.path.dirname(sys.argv[0])
    heim,alt,hole=os.environ['PYTHONPATH']+'/',b.cache_from_source,b.SourceLoader.get_code
    b.cache_from_source=lambda p,*a,**k: os.path.join(ziel,p[len(heim):])+'c' if isinstance(p,str) and p.startswith(heim) else alt(p,*a,**k)
    def get_code(s,n):
        try: return hole(s,n)
        except (EOFError,ValueError,TypeError,ImportError): return s.source_to_code(s.get_data(s.path),s.path)
    b.SourceLoader.get_code=get_code
    del sys.argv[0]
    p=sys.argv[0]
    sys.path[0]=os.path.dirname(os.path.realpath(p))
    return m.SourceFileLoader('__main__',p).get_code('__main__'),p
_code,__file__=_start()
__cached__=None
del _start
exec(globals().pop('_code'))
"""


def vorab_raeumen():
    """VORAB_V1: Vorraete frueherer Starts weg (nur eigene echte Ordner), bevor die App nach freiem Platz sieht. Wirft nie."""
    try:
        for n_ in os.listdir(tempfile.gettempdir()):
            p_ = os.path.join(tempfile.gettempdir(), n_)
            if n_.startswith('dewo_vorab_') and p_ != VORAB_LAGE['ordner'] and not os.path.islink(p_) and os.path.isdir(p_) and os.lstat(p_).st_uid == os.getuid():
                shutil.rmtree(p_, ignore_errors=True)
    except OSError:
        pass


def vorab_uebersetzen():
    """VORAB_V1: jeder Lauf der Kette ist ein neuer Prozess und uebersetzte bisher mehrere MB Quelltext neu, rund alle zehn Sekunden einer. Einmal je Start der App
    uebersetzen, in einen eigenen Ordner, den nur root schreibt und jeder liest. Scheitert es, laufen die Skripte wie ohne. Wirft nie. -> Zeile fuers Protokoll"""
    if not VORAB:
        return 'VORAB aus'
    d = None
    try:
        t0 = time.time()
        frei = min(shutil.disk_usage(o_).free for o_ in (tempfile.gettempdir(), DATA)) // 1048576
        if frei < VORAB_FREI_MB:
            VORAB_LAGE.update(ordner=None, n=0, grund='zu wenig Platz')
            return 'VORAB nicht: nur %d MB frei, ab %d MB -- die Skripte uebersetzen sich selbst' % (frei, VORAB_FREI_MB)
        o_ = os.path.realpath(tempfile.gettempdir())
        while o_ != '/':   # die Skripte laufen als eigener Nutzer: kommt er nicht bis zum Vorrat, scheiterte jeder Lauf
            if not os.stat(o_).st_mode & 0o001:
                VORAB_LAGE.update(ordner=None, n=0, grund='Ordner nicht fuer alle erreichbar')
                return 'VORAB nicht: der Ordner fuer Zwischendateien ist nicht fuer alle erreichbar -- die Skripte uebersetzen sich selbst'
            o_ = os.path.dirname(o_)
        rel = [e['pfad'] for e in paket_verzeichnis() if not VORAB_NIE.search(e['pfad'])]
        d = tempfile.mkdtemp(prefix='dewo_vorab_')
        os.chmod(d, 0o755)
        r = subprocess.run([PY, '-I', '-B', '-c', _VORAB_CODE, APP_KETTE, KETTE, d] + rel, env={'PATH': pfad_ohne_influx(), 'LANG': 'C.UTF-8'}, cwd='/',
                           capture_output=True, text=True, timeout=VORAB_ZEIT_S, stdin=subprocess.DEVNULL)
        n = int((r.stdout.strip() or '0').splitlines()[-1]) if r.returncode == 0 else 0
        if n != len(rel):   # auch eine volle Platte: lieber gar keinen Vorrat
            raise RuntimeError('%d von %d uebersetzt (rc %s)' % (n, len(rel), r.returncode))
        with open(os.path.join(d, 'start'), 'w', encoding='ascii') as f:
            f.write(_VORAB_STARTER)
        os.chmod(f.name, 0o644)
        VORAB_LAGE.update(ordner=d, n=n, grund=None)
        return 'VORAB %d von %d Dateien uebersetzt in %.1f s' % (n, len(rel), time.time() - t0)
    except Exception as x:   # noqa: BLE001
        if d:
            shutil.rmtree(d, ignore_errors=True)
        VORAB_LAGE.update(ordner=None, n=0, grund=type(x).__name__)
        return 'VORAB geht nicht (%s) -- die Skripte uebersetzen sich selbst' % type(x).__name__


def skript_befehl(pfad, env, py_opt=()):
    """VORAB_V1: der Aufruf eines Skripts im Kettenheim -> Liste. Ist der Vorrat da, setzt er ihn in env und startet ueber _VORAB_STARTER, sonst wie bisher."""
    d = VORAB_LAGE['ordner']
    if d and os.path.isfile(os.path.join(d, 'start')) and env.get('PYTHONPATH') == KETTE:
        env['ES_VORAB'] = d
        return [PY, '-B'] + list(py_opt) + [os.path.join(d, 'start'), pfad]
    return [PY, '-B'] + list(py_opt) + [pfad]


def skript_umgebung(tz, ids=None):
    """Umgebung der Planungs-Skripte -- neu gebaut, nichts aus der Umgebung der App (kein SUPERVISOR_TOKEN, HASSIO_TOKEN, MQTT_*, TIBBER_TOKEN, EVCC_URL).
    KETTE_NUTZER_V1 (ids): LOGNAME/USER = der Nutzer, TMPDIR im Kettenheim. PROTOKOLL_V1: PYTHONUNBUFFERED -- jede Zeile kommt beim Entstehen durch
    die Pipe, ihr Zeitstempel im Protokoll ist ihre Zeit (sonst trugen alle Zeilen eines Laufs das Laufende; Zweitpruefer e7512a)."""
    env = {'HOME': KETTE, 'PATH': pfad_ohne_influx(), 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'PYTHONPATH': KETTE,
           'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1', 'PYTHONUNBUFFERED': '1', 'HASS_URL': 'http://127.0.0.1:%d' % TOR_PORT, 'HASS_TOKEN': 'lesetor',
           'ANLAGE_DIR': os.path.join(DATA, 'anlage'), 'LOGNAME': 'root', 'USER': 'root',
           'ES_SCHATTEN': '1'}   # KETTE_SCHATTEN_V2: die Zulieferer schreiben im Schatten ueber das Lesetor statt ueber MQTT (nur hier gesetzt)
    if tz:
        env['TZ'] = tz
    if ids:
        env.update(LOGNAME=NUTZER_NAME, USER=NUTZER_NAME, TMPDIR=os.path.join(KETTE, 'tmp'))
    return env


def tz_gueltig(tz):
    if not isinstance(tz, str) or not tz or not re.fullmatch(r'[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)*', tz):
        return False
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(tz)
        return True
    except Exception:   # noqa: BLE001
        return False


class Schatten:
    """Der Planer im Schatten: Lesetor (Kindprozess), Abgleich der Stuetze, Laeufe von verteiler.py und zeitstrahl.py, Status. Wirft nie in den
    Dienst hinein -- der Motor der App merkt nichts davon (eigene Prozesse, eigenes Heim)."""

    def __init__(self, host, port, tk, stopp):
        self.host, self.port, self.tk, self.stopp = host, port, tk, stopp
        self.tor = None
        self.tor_start = 0.0
        self.tor_zuletzt = None
        self.tor_letzte, self.tor_startfehler, self.tor_pause = None, None, TOR_NEUSTART_S
        self.plan = {'plan_datei': None, 'plan_md5': None}
        self.kind = None
        self.sperre = threading.RLock()   # ein zweites Signal mitten in ende() blockiert sich nie selbst
        self.stuetze = {'von': ('%s:%d' % (host, port)) if host is not None else PAKET_QUELLE,   # KETTE_EIGEN_CODE_V1: ohne stuetze_von der Code aus dem Paket
                        'stand': None, 'code_md5': None, 'n_code': 0, 'n_wert': 0, 'n_saat': 0, 'fehler': KEIN_ABGLEICH}
        self.eta = {'an': None, 'grund': 'noch kein Lauf von waermefelder'}   # ETA_KONFIG_V1
        self.startwerte = {'an': None, 'grund': 'noch kein Abgleich'}   # STARTWERTE_KONFIG_V1
        self.schritte = {}
        self.tz, self.tz_quelle = None, None
        self.letzt_log = {}
        self.zuliefer = {'an': None, 'grund': 'noch kein Abgleich'}   # KETTE_SCHATTEN_V2
        self.rollen_cache = None                                       # ABLAGE_WEG_V2: eids der Zulieferer-Rollen
        self.zl_hinweis = None                                         # ABLAGE_WEG_V2: letzter Hinweis zur Liste (bleibt im Fehlerweg sichtbar)
        self.zyklus = {'begonnen': 0, 'fertig': 0}                    # KETTE_SCHATTEN_V2: Ketten-Durchgaenge (int)
        self.ids, self.nutzer, self.gesperrt = (nutzer_bestimmen() if KETTE_NUTZER else (None, None, None))   # KETTE_NUTZER_V1
        self.probe_pid = None
        self.ae = {'p': None, 'schluessel': None, 'seit': None, 'starts': 0, 'halten': False}   # AKKU_EVCC_APP_V1: der Dauerlauf am Hausakku
        self.evcc = None                                               # EVCC_APP_V2: {an, grund} beim letzten Start des Tors
        self.kette_sperre = threading.RLock()                          # STELLEN_V1: ein Skript des Nutzers zugleich (Kette ODER Manager)
        self.st = {'lage': None, 'manager': None, 'ausgelassen': 0, 'mqtt': None, 'schreibtor': None}   # STELLEN_V1
        self.st_tor = None                                             # STELLEN_V1: Prozess des Schreibtors
        self.st_tor_start, self.st_tor_pause = 0.0, TOR_NEUSTART_S
        self.mqtt_cache = (0.0, None, None)                            # STELLEN_V1: (Zeit, env, Grund)
        self.seit_mono, self.pl_letzt = time.monotonic(), (None, 0.0)   # PLAN_LAGE_V1
        self.preis_nachlauf_um = None   # PREIS_ZUERST_V1
        self.neustart_n, self.neustart_ab = (None, 0), None   # NEUSTART_ABSICHT_V1: (Start von HA, Nachlaeufe seither); der naechste nicht vor (monotonic)
        self.mw = {'weg': meldeweg_lesen(), 'um': 0.0, 'grund': None, 'ohne_seit': None}   # MELDEWEG_V1
        self.erst = {'offen': False, 'versuche': 0, 'mono': None}   # ERST_PLAN_V1
        self.kette_laeuft = None   # START_KETTE_V1: {seit, warum}, solange die Kette gleich nach dem Start laeuft
        self.gr = {'lage': None, 'laeufe': {}, 'ausgelassen': 0, 'uebernahme': None, 'laeuft': None}   # GRUPPE_GEN24_V1; laeuft: LAEUFT_V1 (V10)
        self.kern = {'heim': None, 'paket': None, 'laeufe': {}, 'ausgelassen': 0, 'tag': {}, 'gesperrt': None, 'laeuft': None,   # KERN_SCHATTEN_V1
                     'mitschnitt': None, 'kopien': None, 'erster': 0, 'erster_nein': 0}   # erster: LERNT_SELBST_V1, gestartete erste Laeufe
        self.lern_versuch = (None, 0)   # LERN_AUSNAHME_V1
        self.mitapp = (None, 0)   # MIT_APP_V1: (Tag, Laeufe an diesem Tag)
        self.kern_sofort = os.environ.get('ES_KERN_SOFORT') == '1'    # nur Proben: modell und lernen gleich nach dem ersten Abgleich
        self.kern_bild = (None, 0.0)
        self.rs = None                                                 # RUECKSETZEN_V1: Ergebnis des Auftrags beim Start
        self.gen24_probe, self.probe_halt = None, None                 # ANMELDEPROBE_V1
        self.gen24 = {'an': False, 'grund': 'Schreibtor noch nicht gestartet'}   # GRUPPE_GEN24_V1: Gen24-Ziel des Schreibtors beim letzten Start
        self.flock_ok = None                                           # GRUPPE_GEN24_V1: flock -w im Abbild (einmal gemessen)
        self.seit_um = time.monotonic()   # MOTOR_KOMMT_V1
        self.geraet_kind, self.stopp_um = None, None   # GERAET_ZU_ENDE_V1: der laufende Geraete-Treiber (ein Startbefehl geht beim Stopp der App nie halb hinaus)
        self.stellt = False                                            # ZP S2: ein stellender Lauf haelt gerade die scharf-Datei
        self.tl = None                                                 # TEST_LAEUFT_V1: der Test der App, der gerade laeuft {stellweg, bis}
        self.te = {}                                                   # TEST_EIGEN_V1: je Stellweg {versuch (epoch), letzt, rc, dauer_s, ergebnis, grund}
        self.le = {n_: {'seit': None, 'lauf': None, 'ausgelassen': 0, 'antritt': False, 'raeumen': False, 'offen': None, 'nachholen_um': 0.0,
                        'hindernisse': ['schalter'], 'grund': None, 'erfolg': False} for n_ in SCHREIBER_NAMEN}   # LESER_V1 je Schreiber
        self.le_schalter = (False, [], None)                          # LESER_V1: (datei da, an, Grund) beim letzten Blick
        self.le_rechner = (0.0, False, None)                          # LESER_V1 (d): (Zeit, gelesen, info) -- hoechstens eine Abfrage je Minute
        self.le_eids = (None, None)                                   # LESER_V1: (code_md5, {Ziel: entity_id}) der Rollen-Ziele
        self.le_auskunft_um = 0.0                                      # LESER_V1: letzte Auskunft
        self.eq = {'um': 0.0, 'stand': None, 'n': 0, 'eids': [], 'gruende': [], 'fehler': None}   # EVCC_QUELLE_APP_V1: letzter Lauf
        self.pe = {'um': 0.0, 'stand': None, 'n': 0, 'eids': [], 'gruende': [], 'fehler': None, 'daecher': 0, 'laeuft': False}   # PV_ERSATZ_APP_V1
        self.pp = {'um': 0.0, 'stand': None, 'n': 0, 'gilt': None, 'grund': None, 'vergleich': None, 'abruf': None, 'fehler': None, 'laeuft': False}   # PREIS_PROGNOSE_APP_V1
        self.pn = {'um': 0.0, 'stand': None, 'n': 0, 'st': None, 'wetter': None, 'laeuft': False}   # PV_SCHNEE_APP_V1
        self.pf = {'um': 0.0, 'stand': None, 'n': 0, 'status': None, 'faktor': None, 'fehler': None, 'laeuft': False}   # PV_FAKTOR_APP_V1
        self.bp = {'um': 0.0, 'stand': None, 'n': 0, 'eids': [], 'gruende': [], 'fehler': None, 'geholt': False, 'speicher': None, 'laeuft': False}   # BOERSENPREIS_APP_V1
        self.le_nachholen_minute = None                               # NACHHOLEN_V1: einmal je Minute fragen
        self.le_uhr = time.localtime                                  # LESER_V1: Uhr des Zeitbudgets (Proben setzen eine eigene)
        self.le_auskunft_sperre = threading.Lock()                    # WAECHTER_MELDET_APP_V1: die Auskunft schreiber schreiben zwei Faeden
        self.abw = {'minute': None, 'ausgelassen': 0, 'ausgeloest': 0, 'lauf': None, 'letzt_auftrag': None}   # ABWEICHUNG_APP_V1 (V12)
        self.pg = {'auftrag': None, 'laeufe': 0, 'letzt': None, 'ausgelassen': 0, 'fehler': None}   # PLAN_NACH_GERAET_V1 (V22)
        self.pg_erledigt = None      # PLAN_NACH_GERAET_V1: Schluessel (mtime_ns, md5) des zuletzt erledigten Auftrags
        self.pg_lauf_um = 0.0        # PLAN_NACH_GERAET_V1: Beginn des letzten Laufs aus einem Auftrag
        self.vt_start = None         # PLAN_NACH_GERAET_V1: Beginn des letzten verteiler-Laufs (time.time())
        self.vt_gut = None           # GUTER_PLAN_V1: Beginn des letzten verteiler-Laufs, der meldete und mit rc 0 endete
        self.pg_versuche = {}        # GUTER_PLAN_V1: {Schluessel des Auftrags: Laeufe aus ihm}
        self.kz = None                                                # ABWEICHUNG_APP_V1: (Start iso, t0, [Schritte]) des laufenden Viertel-Durchgangs
        self.gl = {'erledigt': None, 'minute': 0.0, 'um': 0.0, 'laeufe': 0, 'lauf': None}   # GLEICH_V1: letzter Auftrag, Beginn des letzten Laufs der Minute, letzter eigener Lauf
        self.ge = {'lage': None, 'lauf': None, 'ausgelassen': 0, 'laeufe': 0}   # GERAETE_TREIBER_V1: Lage, letzter Lauf, Zaehler

    def melde(self, schluessel, text, immer=False):
        if immer or self.letzt_log.get(schluessel) != text:
            log(text)
        self.letzt_log[schluessel] = text

    # ---- Lesetor
    def tor_starten(self):
        os.makedirs(LT_ABLAGE, exist_ok=True)
        env = {'LESETOR_TOKEN': self.tk, 'PATH': pfad_ohne_influx(), 'HOME': os.path.join(DATA, 'lesetor'), 'PYTHONDONTWRITEBYTECODE': '1', 'LANG': 'C.UTF-8'}
        if self.tz:
            env['TZ'] = self.tz
        cmd = [PY, '-B', os.path.join(APP, 'basis', 'lesetor.py'), '--dienst', '--ziel', SUP + '/core', '--ablage', LT_ABLAGE,
               '--port', str(TOR_PORT), '--port-auskunft', str(AUSKUNFT_PORT), '--bind-auskunft', AUSKUNFT_BIND,
               '--datei', 'verteiler_plan=' + KETTE_PLAN,   # PLAN_EIGEN_V1: nur ein Plan, den die App selbst gerechnet hat
               '--datei', 'plan_anzeige=' + os.path.join(KETTE, 'zeitstrahl', 'plan_anzeige.json'),
               '--datei', 'kette_status=' + KETTE_STATUS]
        if STELLEN:   # STELLEN_V1: Auskunft je Stellweg (APP_STELLWEGE_V1) fuer den Waechter des Rechners
            cmd += ['--datei', 'stellwege=' + STELLWEGE_DATEI]
        if KERN:   # KERN_SCHATTEN_V1: Status und Ergebnisse des Kerns (Kopien ausserhalb des Kettenheims)
            cmd += ['--datei', 'kern_status=' + KERN_STATUS]
            for n_, _r in KERN_KOPIEN:
                cmd += ['--datei', '%s=%s' % (n_, os.path.join(DATA, n_ + '.json'))]
        if STELLEN and LESER:   # LESER_V1: Auskunft APP_SCHREIBER_V1
            cmd += ['--datei', 'schreiber=' + SCHREIBER_STATUS]
        if EVCC_APP:   # EVCC_APP_V2: nur mit gueltiger evcc.json oeffnet das Tor den lesenden evcc-Weg (127.0.0.1:EVCC_PORT)
            u_, g_ = evcc_lage()
            try:   # EVCC_DATEI_V1: die URL geht als Datei 0600 ans Tor, nie auf die Kommandozeile
                evcc_datei(u_)
            except OSError as x:
                u_, g_ = None, 'evcc-Datei des Lesetors nicht geschrieben (%s) -- Lesetor ohne evcc' % type(x).__name__
            self.evcc = {'an': u_ is not None, 'grund': g_}
            if u_:
                cmd += ['--evcc-datei', EVCC_DATEI, '--evcc-port', str(EVCC_PORT)]
                cmd += ['--evcc-geraete', os.path.join(KETTE, 'verteiler', 'evcc_geraete.json')]   # KEIN_AUTO_V1
            self.melde('evcc', 'SCHATTEN evcc an: der Verteiler liest evcc ueber das Lesetor (127.0.0.1:%d, nur GET /api/state)' % EVCC_PORT if u_
                       else 'SCHATTEN evcc aus: %s' % g_)
        if NORM_APP:   # NORM_APP_V1: das Lesetor rechnet die Norm-Entities des Standorts (anlage.json normierung; nur gelesen, ohne Eintrag nichts)
            cmd += ['--norm-anlage', os.path.join(DATA, 'anlage')]
        r_ = w_ = None
        if ZUGANG_FD:   # ZUGANG_FD_V1: der Zugang geht ueber eine Pipe, nie ueber die Umgebung (die Kernel-Kopie in /proc/<pid>/environ bleibt leer)
            del env['LESETOR_TOKEN']
            r_, w_ = os.pipe()
            cmd += ['--zugang-fd', str(r_)]
        try:
            self.tor = subprocess.Popen(cmd, env=env, cwd=os.path.join(DATA, 'lesetor'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        stdin=subprocess.DEVNULL, text=True, errors='replace', pass_fds=(r_,) if r_ is not None else ())
        except BaseException:
            if w_ is not None:
                os.close(w_)
            raise
        finally:
            if r_ is not None:
                os.close(r_)
        if w_ is not None:
            try:
                b_ = self.tk.encode('utf-8')
                while b_:
                    b_ = b_[os.write(w_, b_):]
            except OSError:
                pass   # das Tor ist schon weg (rc 2): die Tor-Wache meldet es
            finally:
                os.close(w_)
        self.tor_start = time.time()

        def weiterreichen(p):
            for z in p.stdout:
                z = z.rstrip('\n')
                if z:
                    self.tor_letzte = z[:200]
                    log('LESETOR %s' % z[:300], quelle='lesetor')   # PROTOKOLL_V1
        threading.Thread(target=weiterreichen, args=(self.tor,), name='lesetor_log', daemon=True).start()

    def tor_zustand(self):
        """-> Zustand des Lesetors (dict) oder None (tot / antwortet nicht)."""
        if self.tor is None or self.tor.poll() is not None:
            return None
        try:
            with _OHNE_PROXY.open('http://127.0.0.1:%d/lesetor/zustand' % TOR_PORT, timeout=5) as r:
                d = json.loads(r.read().decode('utf-8'))
            return d if isinstance(d, dict) and str(d.get('fassung', '')).startswith('LESETOR') else None
        except Exception:   # noqa: BLE001
            return None

    def tor_wache(self):
        """stirbt das Tor, wird es neu gestartet (hoechstens alle TOR_NEUSTART_S); -> Zustand oder None. KETTE_NUTZER_V1: nach jedem neuen
        Tor-Prozess die Probe als der Nutzer; scheitert sie, ist der Schatten gesperrt (kein Tor, kein Lauf)."""
        if self.stopp.is_set() or self.gesperrt:
            return None
        if self.tor is not None and self.tor.poll() is not None:
            if self.tor.returncode == 2:   # Startfehler (Ziel, Zugang, Port belegt): Neustart erst nach wachsender Pause (10, 30, 90 ... 600 s)
                self.tor_startfehler = 'Lesetor startet nicht (rc 2): %s' % (self.tor_letzte or '-')
                self.tor_pause = min(self.tor_pause * 3, TOR_PAUSE_MAX_S)
                self.melde('tor', 'SCHATTEN %s -- kein Lauf, naechster Versuch in %d s' % (self.tor_startfehler, self.tor_pause))
            else:
                self.melde('tor', 'SCHATTEN Lesetor beendet (rc %s) -- kein Lauf ohne Tor, Neustart' % self.tor.returncode)
            self.tor = None
        if self.tor is None and time.time() - self.tor_start >= self.tor_pause:
            self.tor_starten()
            for _i in range(50):
                if self.tor_zustand() is not None or self.tor.poll() is not None or self.stopp.is_set():
                    break
                time.sleep(0.2)
        z = self.tor_zustand()
        self.melde('tor', 'SCHATTEN Lesetor laeuft (Tor 127.0.0.1:%d, Auskunft %s:%d)' % (TOR_PORT, AUSKUNFT_BIND, AUSKUNFT_PORT) if z
                   else 'SCHATTEN Lesetor antwortet nicht -- kein Lauf')
        if z:
            self.tor_zuletzt = z
            self.tor_startfehler, self.tor_pause = None, TOR_NEUSTART_S
            if self.ids and self.tor is not None and self.probe_pid != self.tor.pid:   # KETTE_NUTZER_V1
                with self.kette_sperre:   # STELLEN_V1: die Probe laeuft als der Nutzer (danach Reste beendet)
                    self.nutzer_pruefen()
                if self.gesperrt:
                    return None
        return z

    def nutzer_pruefen(self):
        """KETTE_NUTZER_V1: die Probe als der Nutzer gegen DIESEN Tor-Prozess. Gut -> probe 'ok' (Protokoll einmal); sonst Grund, gesperrt, eine
        Protokoll-Zeile, das Tor wird beendet -- der Schatten laeuft nicht (fail closed)."""
        t_ = self.tor
        g, bef = nutzer_probe(self.ids, t_.pid)
        if t_.poll() is not None:
            return   # das Tor ging waehrend der Probe: der naechste Start prueft erneut
        self.probe_pid = t_.pid
        self.nutzer['befund'] = bef   # EVCC_DATEI_V1: lesbare evcc.json im Konfigurationsordner -- gemeldet, nicht still hingenommen
        if bef:
            self.melde('nutzer_befund', 'SCHATTEN BEFUND Nutzer: %s' % bef)
        if g is None:
            self.nutzer['probe'] = 'ok'
            self.melde('nutzer', 'SCHATTEN Nutzer %s (uid %d): die Skripte laufen ohne Rechte -- Probe ok (Umgebung von PID 1, App und Lesetor, '
                                 '.wp_env verschlossen)' % (NUTZER_NAME, self.ids[0]))
            return
        self.nutzer['probe'] = g
        self.gesperrt = g
        log('SCHATTEN NUTZER-PROBE FEHL: %s -- der Schatten laeuft nicht (fail closed)' % g)
        t_.terminate()
        try:
            t_.wait(timeout=5)
        except subprocess.TimeoutExpired:
            t_.kill()
            t_.wait()

    # ---- Zeitzone
    def zeitzone(self):
        """Zeitzone der Skripte (zeitstrahl rechnet in Ortszeit): die, die Home Assistant meldet (GET /api/config time_zone ueber das Tor);
        sonst TZ der App (der Supervisor setzt TZ = seine Zeitzone, supervisor/docker/app.py); nie fest im Code."""
        try:
            with _OHNE_PROXY.open('http://127.0.0.1:%d/api/config' % TOR_PORT, timeout=10) as r:
                tz = (json.loads(r.read().decode('utf-8')) or {}).get('time_zone')
        except Exception:   # noqa: BLE001
            tz = None
        if tz_gueltig(tz):
            self.tz, self.tz_quelle = tz, 'Home Assistant /api/config'
            return
        tz = os.environ.get('TZ') or ''
        if tz_gueltig(tz):
            self.tz, self.tz_quelle = tz, 'Umgebung der App (Supervisor)'
        else:
            self.tz, self.tz_quelle = None, 'keine (HA ohne time_zone, TZ fehlt) -- die Skripte rechnen Ortszeit als UTC'

    # ---- Status
    def status_schreiben(self):
        """-> True, wenn der Status geschrieben ist (S3: sonst kein Lauf; Reste raeumt der naechste Abgleich)."""
        z = self.tor_zustand() or self.tor_zuletzt or {}
        d = {'fassung': 'KETTE_SCHATTEN_V2', 'stand': jetzt_iso(), 'app': VERSION, 'stuetze': dict(self.stuetze),
             'schritte': [self.schritte[s_[0]] for s_ in KETTE_SCHRITTE if s_[0] in self.schritte],
             'zulieferer': dict(self.zuliefer), 'zyklus': dict(self.zyklus),
             'lesetor': dict((z.get('zaehler') or {}), lebt=self.tor_zustand() is not None, fassung=z.get('fassung')),
             'tz': {'wert': self.tz, 'quelle': self.tz_quelle}, 'plan_datei': self.plan['plan_datei'], 'plan_md5': self.plan['plan_md5'],
             'eta': dict(self.eta), 'startwerte': dict(self.startwerte)}   # ETA_KONFIG_V1: nur an/Grund, nie die Adresse; STARTWERTE_KONFIG_V1 ebenso
        d['lesetor'] = {k_: (int(v_) if isinstance(v_, int) and not isinstance(v_, bool) else v_) for k_, v_ in d['lesetor'].items()}
        if self.tor_startfehler:
            d['lesetor']['startfehler'] = self.tor_startfehler
        if EVCC_APP:   # EVCC_APP_V2: was die App dem Tor gab (an, Grund) und was das Tor meldet (ohne URL)
            ev_ = dict(self.evcc or {'an': None, 'grund': 'Lesetor noch nicht gestartet'})
            te_ = z.get('evcc') if isinstance(z.get('evcc'), dict) else None
            ev_['tor'] = {k_: te_.get(k_) for k_ in ('fassung', 'an', 'port', 'anfragen', 'gesperrt', 'fehler', 'letzter')} if te_ else None
            d['lesetor']['evcc'] = ev_
            if EVCC_QUELLE and self.eq.get('stand'):   # EVCC_QUELLE_APP_V1: was zuletzt aus evcc ins Lesetor ging (nur eids, Zahl, Gruende)
                d['lesetor']['evcc_quelle'] = {k_: self.eq.get(k_) for k_ in ('stand', 'n', 'eids', 'gruende', 'fehler')}
        if PV_ERSATZ_APP and self.pe.get('stand'):   # PV_ERSATZ_APP_V1: die eigene PV-Prognose (Daecher, Zahl, Gruende)
            d['lesetor']['pv_ersatz'] = {k_: self.pe.get(k_) for k_ in ('stand', 'n', 'eids', 'gruende', 'fehler', 'daecher')}
        if PV_SCHNEE_APP and self.pn.get('stand'):   # PV_SCHNEE_APP_V1: der Schnee je Modulflaeche
            d['lesetor']['pv_schnee'] = {k_: self.pn.get(k_) for k_ in ('stand', 'n', 'zustand', 'flaechen', 'gemessen', 'grund', 'fehler')}
        if PV_FAKTOR_APP and self.pf.get('stand'):   # PV_FAKTOR_APP_V1: der eigene 7-Tage-Faktor der PV-Prognose
            d['lesetor']['pv_faktor'] = {k_: self.pf.get(k_) for k_ in ('stand', 'n', 'status', 'faktor', 'fehler', 'schatten')}
        if PREIS_PROGNOSE_APP and self.pp.get('stand'):   # PREIS_PROGNOSE_APP_V1: gilt die Vorhersage, warum nicht, wie gut trifft sie
            d['lesetor']['preis_prognose'] = {k_: self.pp.get(k_) for k_ in ('stand', 'n', 'gilt', 'grund', 'vergleich', 'abruf', 'fehler')}
        if BOERSENPREIS_APP and self.bp.get('stand'):   # BOERSENPREIS_APP_V1: der eigene Abruf (wann zuletzt geholt, Gruende)
            d['lesetor']['boersenpreis'] = dict({k_: self.bp.get(k_) for k_ in ('stand', 'n', 'eids', 'gruende', 'fehler')}, abruf=(self.bp.get('speicher') or {}).get('abruf'))
        if GERAETE_APP:   # GERAETE_APP_V1: an/Grund des Starts und das letzte Ergebnis des Motors (nur Status je Stellweg)
            d['geraete'] = geraete_auskunft()
        if ZUGANG_FD:   # ZUGANG_FD_V1 / NICHT_AUSLESBAR_V1 (Tor V3): schutz {dumpable, zugang_weg} aus der Auskunft
            d['lesetor']['schutz'] = z.get('schutz') if isinstance(z.get('schutz'), dict) else None
        if self.nutzer is not None:   # KETTE_NUTZER_V1
            d['nutzer'] = dict(self.nutzer)
        try:
            if os.path.isfile(KETTE_STATUS + '.neu') and not os.path.islink(KETTE_STATUS + '.neu'):
                os.remove(KETTE_STATUS + '.neu')   # Rest eines abgebrochenen Schreibens
            _atomar_json(KETTE_STATUS, d)
            if str(self.letzt_log.get('status') or '').startswith('SCHATTEN Status nicht'):
                self.melde('status', 'SCHATTEN Status wieder schreibbar')
            return True
        except OSError as x:
            self.melde('status', 'SCHATTEN Status nicht geschrieben (%s) -- kein Lauf, bis er wieder geschrieben werden kann' % type(x).__name__)
            return False

    # ---- ein Lauf
    def skript(self, name, zeit, logrel, modus='a', py_opt=(), argumente=('--apply', '--cron'), env=None, vor=()):
        """ein Skript des Kettenheims mit Zeitlimit (Prozessgruppe). KETTE_SCHATTEN_V2: Log-Modus, Interpreter-Optionen und Argumente je
        Schritt (wie takt.py); ein ueberschriebenes Log ('w') eines Laufs mit rc != 0 bleibt als <log>.fehler bzw. <log>.timeout liegen."""
        try:   # HEIM_FD_V1: das Log liegt im Kettenheim des Nutzers -- root oeffnet es nie ueber einen Verweis
            fd = _heim_datei_fd(logrel, os.O_RDWR, anlegen=True)
            with os.fdopen(fd, 'r+b') as f:
                if modus == 'a' and os.fstat(f.fileno()).st_size > LOG_MAX_B:
                    n_alt = os.fstat(f.fileno()).st_size
                    f.seek(-LOG_REST_B, 2)
                    rest = f.read()
                    if PROTOKOLL:   # PROTOKOLL_V1: nie still -- ganze Zeilen und eine Zeile GEKUERZT oben, eine Marke im Protokoll
                        rest = rest[rest.find(b'\n') + 1:]
                        rest = (b'[energiesteuerung] GEKUERZT %s: %d B vorne weg (Log groesser als %d B)\n'
                                % (time.strftime('%Y-%m-%dT%H:%M:%S%z').encode('ascii'), n_alt - len(rest), LOG_MAX_B)) + rest
                        p_ = prot()
                        if p_ is not None:
                            p_.marke(name, 'GEKUERZT Log %s: %d B vorne weg' % (logrel, n_alt - len(rest)))
                    f.seek(0)
                    f.truncate()
                    f.write(rest)
        except (OSError, SchattenFehler):
            pass
        try:
            fd = _heim_datei_fd(logrel, os.O_WRONLY | os.O_CREAT | (os.O_APPEND if modus == 'a' else 0), anlegen=True)
        except (OSError, SchattenFehler):   # ein Verweis oder harter Verweis an der Stelle des Logs: weg (unlink folgt nie), neu
            _heim_weg(logrel)
            fd = _heim_datei_fd(logrel, os.O_WRONLY | os.O_CREAT | (os.O_APPEND if modus == 'a' else 0), anlegen=True)
        if modus == 'w':
            os.ftruncate(fd, 0)
        if self.ids:
            os.fchown(fd, self.ids[0], self.ids[1])
        env_ = dict(env) if env is not None else skript_umgebung(self.tz, self.ids)
        if ANMELDUNG_KETTE and name == 'verteiler':   # ANMELDUNG_KETTE_V1: der Planer (vt_09) liest anmeldung.json im Ordner des Motors der App
            env_['TREIBER_MOTOR_ORDNER'] = GERAETE_MOTOR_ORDNER
        if name == 'verteiler':   # PLAN_FRIST_V1: der Planer kennt sein Zeitlimit
            env_['ES_PLAN_FRIST_S'] = str(int(zeit))
            env_['ES_HA_SEIT'] = ha_seit()   # NEUSTART_ABSICHT_V1
        if name in ETA_SCHRITTE:   # ETA_KONFIG_V1: die Adresse des Kessels nur fuer waermefelder, nie im Protokoll
            eta_, g_eta = eta_lage()
            self.eta = {'an': eta_ is not None, 'grund': g_eta}
            if eta_:
                env_['ETA_URL'] = eta_
            else:
                env_.pop('ETA_URL', None)
        t0 = time.time()
        p_ = prot()   # PROTOKOLL_V1 (TEE_V1)
        quelle_ = name.replace('/', '_')
        lid = lauf_id(quelle_) if p_ is not None else '-'
        tee = None
        with os.fdopen(fd, modus, encoding='utf-8') as f:
            with self.sperre:
                if self.stopp.is_set():
                    return 'gestoppt', 0.0
                ziel = f
                if p_ is not None:
                    r_fd, w_fd = os.pipe()
                    ziel = w_fd
                    p_.marke(quelle_, 'LAUF %s start %s' % (lid, ' '.join(argumente)[:120]), lid)
                try:
                    self.kind = subprocess.Popen(list(vor) + skript_befehl(os.path.join(KETTE, name + '.py'), env_, py_opt) + list(argumente),   # GRUPPE_GEN24_V1: vor = flock . VORAB_V1
                                                 env=env_, cwd=KETTE, stdout=ziel, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                                 start_new_session=True, **nutzer_kw(self.ids))   # KETTE_NUTZER_V1
                    self.geraet_kind = self.kind if name == GERAETE_SKRIPT else None   # GERAET_ZU_ENDE_V1
                finally:
                    if p_ is not None:
                        os.close(w_fd)
                        tee = _Tee(r_fd, f, quelle_, lid)
            try:
                rc = self.kind.wait(timeout=zeit)
            except subprocess.TimeoutExpired:
                self.beende_kind()
                rc = 'Zeit %d s' % zeit
            finally:
                with self.sperre:
                    self.kind = None
            if tee is not None:
                tee.ende()
        self.reste_beenden(name)   # NUTZER_RESTE_V1
        if p_ is not None:
            p_.marke(quelle_, 'LAUF %s ende rc=%s dauer=%.1f' % (lid, str(rc).replace(' ', '_'), time.time() - t0), lid)
        if modus == 'w' and rc != 0:
            try:   # HEIM_FD_V1: Quelle und Ziel nie ueber einen Verweis
                b_ = _heim_lesen(logrel)
                z_ = logrel + ('.fehler' if isinstance(rc, int) else '.timeout')
                try:
                    fz = _heim_datei_fd(z_, os.O_WRONLY | os.O_CREAT)
                except (OSError, SchattenFehler):
                    _heim_weg(z_)
                    fz = _heim_datei_fd(z_, os.O_WRONLY | os.O_CREAT)
                with os.fdopen(fz, 'wb') as f:
                    f.truncate()
                    f.write(b_)
                    if self.ids:
                        os.fchown(f.fileno(), self.ids[0], self.ids[1])
            except (OSError, SchattenFehler):
                pass
        return rc, round(time.time() - t0, 1)

    def reste_beenden(self, wo):
        """NUTZER_RESTE_V1: nach jedem Schritt (und dem Rollen-Aufruf) alle Prozesse des Nutzers beenden; gezaehlt in nutzer.reste_beendet,
        Protokoll bei jedem Fund (das ist nie der Normalfall). Bleibt einer uebrig: gesperrt (fail closed)."""
        if not self.ids:
            return
        n, uebrig = nutzer_reste_beenden(self.ids[0], self.ids[1])
        if n or uebrig:
            self.nutzer['reste_beendet'] = int(self.nutzer.get('reste_beendet') or 0) + n
            log('SCHATTEN Nutzer: %d Prozess(e) nach %s beendet (hinterlassen)%s' % (n, wo, '' if not uebrig else ' -- %d bleiben, Schatten gesperrt' % uebrig))
            if uebrig:
                self.gesperrt = 'Prozesse des Nutzers lassen sich nicht beenden (%d) -- der Schatten laeuft nicht' % uebrig

    def beende_kind(self):
        k = self.kind
        if k is None or k.poll() is not None:
            return
        try:
            os.killpg(k.pid, signal.SIGTERM)
        except OSError:
            pass
        try:
            k.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(k.pid, signal.SIGKILL)
            except OSError:
                pass
            k.wait()

    def lauf(self, schritt):
        """STELLEN_V1: jeder Ketten-Lauf haelt die Sperre (der Manager laeuft nie zugleich; NUTZER_RESTE_V1 beendete ihn sonst).
        PROTOKOLL_V1: die Schritte eines Viertels teilen die Eltern-ID kette.<JJJJMMTTTHHMM> (Beginn des Viertels)."""
        lt_ = time.localtime()
        alt_id = getattr(_LAUF, 'id', None)
        _LAUF.id = alt_id or 'kette.%s%02d' % (time.strftime('%Y%m%dT%H', lt_), lt_.tm_min // 15 * 15)
        try:
            return self._lauf_gesperrt(schritt)
        finally:
            _LAUF.id = alt_id

    def _lauf_gesperrt(self, schritt):
        with self.kette_sperre:
            if schritt[0] == 'verteiler':   # PLAN_NACH_GERAET_V1: ab hier liest der verteiler den Standort (V23: auch ein Lauf im Schatten erledigte
                self.vt_start = time.time()   # einen Auftrag; V24 GUTER_PLAN_V1: nur noch vt_gut zaehlt; nach einem App-Neustart laeuft ein Auftrag < 30 min einmal nach)
            alt_vt = self.schritte.get('verteiler') if schritt[0] == 'verteiler' else None
            r_ = self._lauf(schritt)
            if schritt[0] == 'verteiler':   # GUTER_PLAN_V1: nur ein Lauf, der meldete und mit rc 0 endete, bringt den Plan in die Absicht
                n_ = self.schritte.get('verteiler')
                if n_ is not alt_vt and isinstance(n_, dict) and n_.get('rc') == 0 and n_.get('meldet') is True:
                    self.vt_gut = self.vt_start
                    if self.neustart_ab is not None:   # NEUSTART_ABSICHT_V1: der gute Plan ist da, kein Nachlauf mehr
                        self.neustart_ab, self.le['verteiler']['nachholen_jetzt'] = None, False
                elif n_ is not alt_vt and isinstance(n_, dict) and n_.get('rc') != 0:
                    self.neustart_nachlauf()
            if GRUPPE and schritt[0] == 'verteiler' and not self.stopp.is_set():   # GRUPPE_GEN24_V1: byd nach der Kette (takt.py: nach dem Verteiler,
                self.gruppe_lauf('byd', 'nach der Kette')                           # auch bei rc != 0)
            return r_

    def _lauf(self, schritt):
        """Abgleich der Stuetze, Tor, Heim pruefen, dann das Skript. Nie zwei Laeufe zugleich (ein Faden). Ein Fehler -> kein Lauf, Status mit Grund.
        KETTE_SCHATTEN_V2: schritt = ein Eintrag von KETTE_SCHRITTE; ein Zulieferer laeuft nur, wenn die Stuetze beide liefert (sonst: kein
        Eintrag in schritte, zulieferer.an false mit Grund -- die App rechnet wie V4)."""
        name, _ab, _bis, zeit, logrel, modus, py_opt, argumente = schritt
        ende = None
        if name == 'verteiler':
            self.plan = {'plan_datei': None, 'plan_md5': None}   # S1: plan_datei/plan_md5 gelten nur fuer einen Plan DIESES Verteiler-Schritts
        try:
            if self.gesperrt:   # KETTE_NUTZER_V1: fail closed
                raise SchattenFehler(self.gesperrt)
            if KERN:   # KERN_SCHATTEN_V1: nie ein Lauf der Kette mit einer Ablage des Kerns (Rest eines Absturzes)
                self.kern_ablage_pflicht()
            if not self.status_schreiben():   # S3: ohne schreibbaren Status nie ein Lauf (der alte Status sagte sonst rc 0)
                raise SchattenFehler('Status nicht schreibbar (Platte voll?) -- kein Lauf')
            try:
                eig_, eg_ = eigen_lesen() if MELDEN else ({}, None)   # EIGEN_V1 (V12); MELDEN aus: die Stuetze liefert wieder alles
                if eg_:
                    self.melde('eigen', 'EIGEN %s -- die Stuetze liefert wieder alles' % eg_)
                if MELDEN:   # WP_BRUECKE_V1: die WP-Sperre des Motors der App gilt im Kettenheim (vor dem Abgleich; sie geht der Stuetze vor)
                    eig_ = dict(eig_, **{r_: 'wp_bruecke' for r_ in self.wp_bruecke()})
                try:
                    info = stuetze_abgleichen(self.host, self.port, eig_) if self.host is not None else eigen_abgleichen(eig_)   # KETTE_EIGEN_CODE_V1
                except SchattenFehler as x:   # ein Log kann seit dem Verzeichnis gewachsen sein (X-Stuetze-MD5 anders): einmal neu, dann gilt der Fehler
                    if 'md5 oder Groesse falsch' not in str(x) or self.stopp.is_set() or self.host is None:
                        raise
                    time.sleep(1)
                    info = stuetze_abgleichen(self.host, self.port, eig_)
                if self.host is not None:   # STARTWERTE_KONFIG_V1: die Startwerte kommen nie von der Stuetze, sondern aus dem Konfigurationsordner
                    h_sw, _n_sw = startwerte_abgleichen()
                    info = dict(info, hinweise=list(info.get('hinweise') or []) + h_sw)
                self.startwerte = startwerte_lage()
            except Exception as x:   # noqa: BLE001 -- K: jeder Fehler des Abgleichs (auch ohne Praefix, auch OSError) steht in stuetze.fehler
                g_ = str(x)[:200] if isinstance(x, SchattenFehler) else 'Abgleich: %s: %s' % (type(x).__name__, str(x)[:160])
                self.stuetze = dict(self.stuetze, fehler=g_)
                raise SchattenFehler(g_)
            if self.ids:   # KETTE_NUTZER_V1: nach jedem Abgleich gehoert das Kettenheim dem Nutzer
                try:
                    heim_dem_nutzer(self.ids)
                except OSError as x:
                    raise SchattenFehler('Kettenheim nicht dem Nutzer uebergeben (%s) -- kein Lauf' % type(x).__name__)
            if info.get('geloescht'):
                log('SCHATTEN Stuetze: %d Dateien geloescht (das Verzeichnis nennt sie nicht mehr)' % info['geloescht'])
            alt = self.stuetze.get('code_md5')
            self.stuetze = info
            if alt != info['code_md5']:
                self.rollen_cache = None   # ABLAGE_WEG_V2: basis kann aus der Stuetze kommen -- die eids neu bestimmen
                self.melde('code', 'SCHATTEN Code %s %s: %d code-, %d wert-, %d saat-Dateien, code_md5 %s' % (
                    'der Stuetze' if self.host is not None else 'aus dem Paket', 'geholt' if alt is None else 'neu', info['n_code'], info['n_wert'], info['n_saat'], info['code_md5']), immer=True)
            self.melde('stuetze', 'SCHATTEN Stuetze ok' if self.host is not None else 'SCHATTEN Paket ok (eigener Code, Werte aus dem Konfigurationsordner: %s)' % (
                ', '.join(info.get('konfig') or []) or 'keine'))   # KETTE_EIGEN_CODE_V1
            if info.get('hinweise'):   # EIGEN_QUELLE_V1: unbrauchbare Dateien im Konfigurationsordner -- sichtbar, nie still
                self.melde('konfig', 'SCHATTEN Konfigurationsordner: %s' % '; '.join(info['hinweise'])[:300])
            fehlen = info.get('zulieferer_fehlen') or []   # KETTE_SCHATTEN_V2: Fehlerweg der Zulieferer
            if fehlen:
                self.zuliefer = {'an': False, 'grund': 'Stuetze ohne %s (Rechner noch auf stuetze_bilden V1) -- 48-h-Reihe und Waermeplan kommen weiter '
                                                         'vom Rechner, die App rechnet wie 0.4.0 (Verteiler, Zeitstrahl)' % ' und '.join(fehlen)}
                self.melde('zuliefer', 'SCHATTEN Zulieferer aus: %s' % self.zuliefer['grund'])
                hw_ = self.zl_ablage_raeumen()   # ABLAGE_WEG_V2: in JEDEM Lauf im Fehlerweg -- die Wahrheit ist das Tor, nicht die Liste
                if hw_:
                    self.zl_hinweis = '%s (%s)' % (hw_, jetzt_iso())
                if self.zl_hinweis:
                    self.zuliefer['hinweis'] = self.zl_hinweis
            else:
                self.zuliefer, self.zl_hinweis = {'an': True, 'grund': None}, None
                self.melde('zuliefer', 'SCHATTEN Zulieferer an: %s rechnen im Schatten mit (Ablage ueber das Lesetor, nie MQTT)'
                           % ' und '.join(n + '.py' for n in ZULIEFERER))
            if name in ZULIEFERER and fehlen:
                for z_ in ZULIEFERER:
                    self.schritte.pop(z_, None)   # kein alter Stand eines Zulieferers im Status, der nicht mehr laeuft
                self.status_schreiben()
                return
            if self.tor_wache() is None:
                raise SchattenFehler(self.tor_startfehler or 'Lesetor lebt nicht -- kein Lauf ohne Tor')
            mb = heim_pruefen()
            self.stuetze['heim_mb'] = mb
            vorher = plaene_jetzt() if name == 'verteiler' else None
            ab_vorher = ablage_stand() if name in ZULIEFERER else None
            if name == 'zeitreihe':
                self.grundlast_vorab()   # GRUNDLAST_ZUERST_V1
            le_env = self.leser_zeitstrahl_env(zeit) if (STELLEN and LESER and name == 'zeitstrahl') else None   # LESER_V1 (3a): frei -> dieser Schritt schreibt
            km_ = STELLEN and LESER and MELDEN and name in ('zeitreihe', 'waermefelder', 'verteiler')
            if km_:   # KETTE_MELDET_V1 (V12): frei -> dieser Schritt meldet (MQTT bzw. Schreibtor), sonst wie bisher im Schatten
                le_env = self.kette_meldet_env(name, zeit)
            try:
                rc, dauer = self.skript(name, zeit, logrel, modus, py_opt, argumente, env=le_env)
            finally:
                if le_env is not None:
                    schreiber_datei_weg()   # LESER_V1: die Schreiber-Datei nur fuer die Dauer des Schritts
                if ab_vorher is not None:
                    zl_ablage_merken(ab_vorher)   # ABLAGE_WEG_V1: auch nach rc != 0 oder Zeitlimit (ein Teil kann abgelegt sein)
            if le_env is not None and name in ('zeitstrahl', 'verteiler'):   # LESER_V1: der Lauf steht auch in der Auskunft der Schreiber (V12: verteiler)
                self.leser_vermerk(name, 'Kette', rc, dauer, zeit)
            elif le_env is not None:   # KETTE_MELDET_V1: ein Zulieferer meldete -- im Status des Schritts sichtbar
                self.melde('melde_' + name, 'KETTE %s meldet (%s): rc %s' % (name, 'Schreibtor' if le_env.get('ES_MELDEWEG') == 'tor' else 'MQTT', rc))
            ende = jetzt_iso()
            zg = None
            if not isinstance(rc, int):   # Zeitlimit: rc bleibt eine Zahl oder null (Pflicht-Zahlen des Vergleichs), der Grund steht in fehler
                zg, rc = 'Zeitlimit %d s ueberschritten -- beendet, nicht nachgeholt' % zeit, None
            elif rc != 0:   # KETTE_SCHATTEN_V2: Grund je Schritt (nie Inhalt des Logs)
                zg = 'rc %d -- Protokoll im Kettenheim %s' % (rc, logrel)
            self.schritte[name] = {'name': name, 'rc': rc, 'dauer_s': dauer, 'ende': ende, 'fehler': zg, 'meldet': le_env is not None}   # V12: meldet
            if name == 'verteiler':   # PLAN_EIGEN_V1
                self.plan = plan_eigen(vorher, rc)
                self.schritte[name].update(self.plan)
            self.melde('lauf_' + name, 'SCHATTEN %s rc %s' % (name, rc) if zg is None else 'SCHATTEN %s %s' % (name, zg), immer=False if rc == 0 else True)
            if zg is not None and name == 'verteiler':   # LOG_ENDE_V1 (APP_START_V17, Befund Paket 6 live 10:52): das Ende des Protokolls ins Log der App
                for z_ in log_ende(logrel):
                    log('  %s| %s' % (name, z_))
        except SchattenFehler as x:
            g = str(x)[:200]
            self.schritte[name] = {'name': name, 'rc': None, 'dauer_s': 0.0, 'ende': None, 'fehler': g}
            self.melde('stuetze' if g.startswith(('Stuetze', 'Code')) else 'lauf_' + name, 'SCHATTEN kein Lauf %s: %s' % (name, g))
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein
            g = '%s: %s' % (type(x).__name__, str(x)[:160])
            self.schritte[name] = {'name': name, 'rc': None, 'dauer_s': 0.0, 'ende': None, 'fehler': g}
            self.melde('lauf_' + name, 'SCHATTEN kein Lauf %s: %s' % (name, g))
        self.status_schreiben()

    def tor_neu(self):
        """ABLAGE_WEG_V1: Lesetor beenden und sofort neu starten (es liest seine Overlays beim Start aus der Ablage). -> Zustand oder None"""
        t_ = self.tor
        if t_ is not None and t_.poll() is None:
            t_.terminate()
            try:
                t_.wait(timeout=5)
            except subprocess.TimeoutExpired:
                t_.kill()
                t_.wait()
        self.tor, self.tor_start, self.tor_pause = None, 0.0, TOR_NEUSTART_S
        return self.tor_wache()

    def rollen_eids(self):
        """ABLAGE_WEG_V2: die eids der Zulieferer-Rollen, gebildet wie die Zulieferer selbst (basis.anlage.ent im Kettenheim, Standort der App).
        Nicht bestimmbar -> SchattenFehler (nie still: sonst laese der Verteiler womoeglich eine alte Ablage)."""
        if self.rollen_cache is not None and MERGE_APP and getattr(self, 'rollen_stand', None) != standort_stand():   # MERGE_APP_V1: anderer Standort -> neu
            self.rollen_cache = None
        if self.rollen_cache is None:
            self.rollen_stand = standort_stand() if MERGE_APP else None   # MERGE_APP_V1
            L = None
            try:
                r = subprocess.run([PY, '-B', '-c', _ROLLEN_CODE] + list(ROLLEN_ZULIEFERER), env=skript_umgebung(self.tz, self.ids), cwd=KETTE,
                                   capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL, **nutzer_kw(self.ids))   # KETTE_NUTZER_V1: Code des Kettenheims nie als root
                self.reste_beenden('dem Rollen-Aufruf')   # NUTZER_RESTE_V1
                L = json.loads((r.stdout.strip().splitlines() or [''])[-1]) if r.returncode == 0 else None
            except Exception:   # noqa: BLE001
                L = None
            if not (isinstance(L, list) and len(L) == len(ROLLEN_ZULIEFERER) and all(isinstance(e, str) and EID_ABLAGE.match(e) for e in L)):
                raise SchattenFehler('eids der Zulieferer-Rollen nicht bestimmbar (basis.anlage im Kettenheim) -- kein Lauf, eine alte Ablage koennte gelten')
            self.rollen_cache = L
        return list(self.rollen_cache)

    @staticmethod
    def ov_eids(z):
        return set(((z or {}).get('overlay') or {}).get('eids') or {}) if isinstance((z or {}).get('overlay'), dict) else set()

    def zl_ablage_raeumen(self):
        """ABLAGE_WEG_V2 (Nacharbeit e3612c): die Zulieferer laufen nicht (mehr). Die Wahrheit ist das Tor: liegt eine Ablage-Datei einer
        Zulieferer-eid (Rollen-eids, dazu gueltige Namen aus /data/kette_zulieferer_ablage.json) oder zeigt die Auskunft eine davon im Overlay,
        werden die Dateien entfernt, das Tor neu gestartet und die Auskunft gefragt: nur wenn keine dieser eids mehr im Overlay ist, Protokoll
        "GET liefert wieder ..." und die Liste geloescht; sonst SchattenFehler (kein Lauf, Liste bleibt, der naechste Lauf versucht es erneut).
        Eine unlesbare oder fremde Liste wird nicht still leer: sie wird ignoriert, der Grund kommt als Hinweis in den Status. -> Hinweis oder None"""
        eids = set(self.rollen_eids())
        hinweis = None
        if os.path.lexists(KETTE_ZL_ABLAGE):
            try:
                L = json.load(open(KETTE_ZL_ABLAGE, encoding='ascii'))
                if not isinstance(L, list):
                    raise ValueError('keine Liste')
                gut = {x for x in L if isinstance(x, str) and EID_ABLAGE.match(x)}
                if len(gut) != len(L):
                    hinweis = 'Liste der Ablagen: %d ungueltige Namen ignoriert -- die Rollen-eids werden trotzdem geraeumt' % (len(L) - len(gut))
                eids |= {x for x in gut if not EIGEN_ABLAGE.match(x)}   # EIGEN_ABLAGE_V1: was die App selbst ablegt, raeumt sie auch selbst
            except (OSError, ValueError, UnicodeDecodeError) as x:
                hinweis = 'Liste der Ablagen unlesbar (%s) -- ignoriert, die Rollen-eids werden trotzdem geraeumt' % type(x).__name__
        dateien = sorted(e for e in eids if os.path.lexists(os.path.join(LT_ABLAGE, e + '.json')))
        if not dateien and not (self.ov_eids(self.tor_zustand()) & eids):
            if os.path.lexists(KETTE_ZL_ABLAGE):
                try:
                    os.remove(KETTE_ZL_ABLAGE)
                except OSError:
                    pass
            return hinweis
        for e in dateien:
            try:
                os.remove(os.path.join(LT_ABLAGE, e + '.json'))
            except OSError as x:
                raise SchattenFehler('Ablage der Zulieferer nicht entfernt (%s) -- kein Lauf mit alter Ablage' % type(x).__name__)
        z = self.tor_neu()
        if z is None:
            raise SchattenFehler(self.tor_startfehler or 'Lesetor nach dem Entfernen der Ablagen nicht wieder da -- kein Lauf ohne Tor')
        rest = self.ov_eids(z) & eids
        if rest:
            raise SchattenFehler('Lesetor zeigt nach dem Neustart noch %d Ablage(n) der Zulieferer im Overlay -- kein Lauf, naechster Versuch im '
                                 'naechsten Lauf' % len(rest))
        try:
            os.remove(KETTE_ZL_ABLAGE)
        except OSError:
            pass
        log('SCHATTEN Zulieferer aus: %d Ablagen der Zulieferer entfernt, Lesetor neu gestartet, Auskunft ohne sie -- GET liefert wieder den '
            'Zustand von Home Assistant' % len(dateien))
        return hinweis

    def zyklus_zaehlen(self, wie):
        """KETTE_SCHATTEN_V2: Zaehler der Ketten-Durchgaenge im Status (begonnen vor dem ersten Schritt, fertig nach dem letzten)."""
        self.zyklus[wie] += 1
        self.status_schreiben()

    def verpasst(self, schritt):
        """KETTE_SCHATTEN_V2: das Fenster dieses Schritts ist vorbei, weil der davor ueberzog -- im Status, im Protokoll, nie nachgeholt."""
        name, ab, bis = schritt[:3]
        self.schritte[name] = {'name': name, 'rc': None, 'dauer_s': 0.0, 'ende': None,
                               'fehler': 'Fenster verpasst (Minute %d bis %d des Viertels; der Schritt davor ueberzog) -- nicht nachgeholt' % (ab, bis - 1)}
        self.melde('lauf_' + name, 'SCHATTEN kein Lauf %s: %s' % (name, self.schritte[name]['fehler']), immer=True)
        self.status_schreiben()

    def viertel_takt(self, letzte):
        """KETTE_SCHATTEN_V2: ein Durchgang ueber die Fenster je Viertel (Minute % 15 in [ab, bis), je Schritt hoechstens einmal je Viertel).
        Nach jedem Lauf zaehlt die Uhr neu: ueberzieht ein Schritt, beginnt der naechste sofort, solange sein Fenster offen ist; ist es
        vorbei (oder schon das naechste Viertel), steht er als verpasst im Status."""
        def lage():
            lt = time.localtime()
            return lt.tm_min % 15, (lt.tm_year, lt.tm_yday, lt.tm_hour, lt.tm_min // 15)
        qm, qk = lage()
        for i, s_ in enumerate(KETTE_SCHRITTE):
            if self.stopp.is_set():
                return
            name, ab, bis = s_[:3]
            if letzte.get(name) == qk or not ab <= qm < bis:
                continue
            if name == 'zeitstrahl' and qm > ab and letzte.get('verteiler') != qk:   # PLAN_FRIST_V1: spaeter als Minute 9 nur nach einem langen Plan dieses Viertels, nie allein (App-Start, erster Plan)
                continue
            if not any(letzte.get(t_[0]) == qk for t_ in KETTE_SCHRITTE):
                self.zyklus_zaehlen('begonnen')   # der erste Schritt dieses Viertels
                self.kz = (datetime.datetime.now().astimezone().isoformat(timespec='seconds'), time.time(), [])   # ABWEICHUNG_APP_V1
            letzte[name] = qk
            self.lauf(s_)
            self.stopp.wait(KETTE_PLATZ_S)   # PLAN_FRIST_V1: wer auf die Sperre wartet (Treiber der Geraete), kommt zwischen zwei Schritten dran
            if self.kz is not None:
                self.kz[2].append(name)
            qm2, qk2 = lage()
            for t_ in KETTE_SCHRITTE[i + 1:]:
                if letzte.get(t_[0]) != qk and (qk2 != qk or qm2 >= t_[2]):
                    letzte[t_[0]] = qk
                    self.verpasst(t_)
                    if self.kz is not None:
                        self.kz[2].append(t_[0])
            if letzte.get(KETTE_SCHRITTE[-1][0]) == qk:
                self.zyklus_zaehlen('fertig')   # der letzte Schritt dieses Viertels lief oder ist verpasst
                if self.kz is not None and MELDEN:   # ABWEICHUNG_APP_V1: wie takt.py kette() -- nur wenn der verteiler meldet
                    with self.kette_sperre:
                        self.kette_status_schreiben(self.kz[0], self.kz[2], time.time() - self.kz[1])
                self.kz = None
            if qk2 != qk:
                return   # ein neues Viertel: der naechste Durchgang beginnt vorn
            qm = qm2

    def takt(self):
        """Faden: Tor starten, dann je Viertel die Fenster der Kette (KETTE_SCHATTEN_V2) bzw. im Proben-Takt alle Schritte nacheinander;
        das Tor wird alle 5 s bewacht."""
        try:
            os.makedirs(KETTE, exist_ok=True)
            if self.nutzer is not None:   # KETTE_NUTZER_V1
                if self.gesperrt:
                    log('SCHATTEN NUTZER %s' % self.gesperrt)
                    self.status_schreiben()
                    return
                if self.ids:
                    data_verschliessen()
                else:
                    log('SCHATTEN Nutzer: %s' % self.nutzer['probe'])
            self.ruecksetzen()   # RUECKSETZEN_V1: vor allem anderen (kein Skript laeuft, kein Tor)
            if KERN:
                self.kern_start()
            self.tor_starten()
            for _i in range(50):
                if self.tor_zustand() is not None or self.stopp.is_set():
                    break
                time.sleep(0.2)
            self.zeitzone()
            log('SCHATTEN Zeitzone der Skripte %s (%s)' % (self.tz or '-', self.tz_quelle))
            self.tor_wache()
            self.status_schreiben()
            if STELLEN:   # STELLEN_V1: eigener Faden, gleiche Sperre wie die Kette
                self.stellen_raeumen('App-Start', alle=True)
                if LESER:   # LESER_V1: die Auskunft gleich beim Start (stellen_raeumen nahm eine alte Schreiber-Datei schon weg)
                    self.leser_auskunft()
                threading.Thread(target=self.stellen_takt, name='steller', daemon=True).start()
            sofort = os.environ.get('ES_KETTE_SOFORT') == '1'
            takt_s = float(os.environ.get('ES_KETTE_TAKT_S') or 0)
            start_kette = self.kette_sofort(takt_s, sofort)   # START_KETTE_V1: der erste Lauf der Kette gleich nach dem Start
            letzte, naechster = {}, time.time() + takt_s
            self.erst['offen'] = self.erst_fehlt(takt_s, sofort)   # ERST_PLAN_V1
            if start_kette and not self.stopp.is_set() and not self.gesperrt:
                self.start_kette_fahren()
            while not self.stopp.is_set() and not self.gesperrt:
                if sofort or (takt_s and time.time() >= naechster):
                    sofort = False
                    self.zyklus_zaehlen('begonnen')
                    for s_ in KETTE_SCHRITTE:
                        if not self.stopp.is_set():
                            self.lauf(s_)
                    if not self.stopp.is_set():
                        self.zyklus_zaehlen('fertig')
                    naechster = time.time() + takt_s
                elif not takt_s:
                    self.erst_plan_takt(letzte)   # ERST_PLAN_V1
                    self.viertel_takt(letzte)
                    if MELDEN and STELLEN and LESER and not self.stopp.is_set():   # ABWEICHUNG_APP_V1 / NACHHOLEN_V1 (V12)
                        self.abweichung_takt()
                    if PLAN_NACH_GERAET and MELDEN and STELLEN and LESER and not self.stopp.is_set():   # PLAN_NACH_GERAET_V1 (V22)
                        self.geraet_plan_takt()
                self.tor_wache_frei()   # TOR_EIN_FADEN_V1
                self.stopp.wait(2 if takt_s else 5)
            if self.gesperrt:
                self.status_schreiben()
        except Exception as x:   # noqa: BLE001
            log('SCHATTEN Faden beendet: %s' % type(x).__name__)

    def kette_sofort(self, takt_s, sofort, jetzt=None):
        """START_KETTE_V1 (21.12.2026): -> True, wenn die Kette gleich nach dem Start einmal laufen soll. Vorher lief sie erst in Minute 7 des
        Viertels: bis dahin hatte die App ihren Code nicht abgeglichen und stellte nichts (d2, Hausakku, Ladeziel, Geraete im Grundzustand, Leser
        ohne Lauf), gemessen 21.12. nach jedem App-Neustart rund 5 min. Nur in der echten App (Daten unter /data) oder mit ES_KETTE_START=1 (Proben;
        ES_KETTE_START=0 schaltet ab), nie im Proben-Takt (ES_KETTE_SOFORT, ES_KETTE_TAKT_S) und nur in START_KETTE_MINUTEN -- sonst laeuft die
        Kette ohnehin gleich in ihrem Fenster bzw. der Kern hat das Fenster. Der regulaere Lauf des Viertels bleibt."""
        if not START_KETTE or sofort or takt_s:
            return False
        e_ = os.environ.get('ES_KETTE_START')
        if e_ == '0' or (e_ != '1' and DATA != '/data'):
            return False
        qm = (jetzt or time.localtime()).tm_min % 15
        if qm not in START_KETTE_MINUTEN:
            log('START_KETTE kein Lauf gleich nach dem Start: Minute %d des Viertels -- die Kette laeuft im Fenster ab Minute 7' % qm)
            return False
        log('START_KETTE Lauf gleich nach dem Start (Minute %d des Viertels): Abgleich, Plan, danach stellt die App' % qm)
        return True

    def erst_fehlt(self, takt_s, sofort):
        """ERST_PLAN_V1: nur beim Start der App gefragt (vorher rechnet sie noch am alten Standort) -> True, wenn das Uebernehmen juenger ist als jeder Plan.
        Wie START_KETTE_V1 nur in der echten App oder mit ES_KETTE_START=1. Wirft nie."""
        e_ = os.environ.get('ES_KETTE_START')
        if not ERST_PLAN or sofort or takt_s or e_ == '0' or (e_ != '1' and DATA != '/data'):
            return False
        try:
            um = os.lstat(os.path.join(DATA, 'anlage', UEB_MARKE)).st_mtime_ns
        except OSError:
            return False   # nichts uebernommen (Beispielhaus, oder der Standort kommt vom Rechner)
        return not any(m_ > um for _g, m_ in plaene_jetzt().values())

    def erst_plan_takt(self, letzte):
        """ERST_PLAN_V1: im Faden der Kette vor dem Durchgang des Viertels. Fehlt der erste Plan nach dem Uebernehmen noch, laeuft die ganze Kette jetzt.
        Unter der Sperre am Stueck, damit kein Lauf des Kerns dazwischenkommt. -> True, wenn sie lief."""
        E = self.erst
        if not E['offen']:
            return False
        v_ = self.schritte.get('verteiler') or {}
        if (v_.get('rc') == 0 and v_.get('meldet')) or E['versuche'] >= ERST_VERSUCHE:
            E['offen'] = False
            return False
        lt = time.localtime()
        if lt.tm_min % 15 not in ERST_MINUTEN or (E['mono'] is not None and time.monotonic() - E['mono'] < ERST_ABSTAND_S):
            return False
        if not self.kette_sperre.acquire(blocking=False):
            return False
        E['versuche'] += 1
        self.kette_laeuft = {'seit': jetzt_iso(), 'warum': 'erster Plan'}
        try:
            self.stellen_auskunft()
            if lt.tm_min % 15 in (8, 9):   # das Fenster dieses Viertels ist damit erledigt
                letzte.update({s_[0]: (lt.tm_year, lt.tm_yday, lt.tm_hour, lt.tm_min // 15) for s_ in KETTE_SCHRITTE})
            self.kette_ganz('Erster Plan nach dem Uebernehmen (Versuch %d)' % E['versuche'])
            return True
        finally:
            E['mono'], self.kette_laeuft = time.monotonic(), None
            self.kette_sperre.release()
            self.stellen_auskunft()

    def start_kette_fahren(self):
        """START_KETTE_V1: die Schritte der Kette einmal nacheinander; in START_KETTE_NICHT beginnt kein weiterer. Solange sie laeuft, nennt die
        Auskunft stellwege kette.laeuft {seit, warum} -- u5_takt (RUHE_V3) stoppt die App dann nicht. Kein kette_status (Nachholen und Abweichung
        gehoeren zum regulaeren Lauf des Viertels, der folgt). -> Namen der gelaufenen Schritte."""
        getan = []
        self.kette_laeuft = {'seit': jetzt_iso(), 'warum': 'App-Start'}
        self.stellen_auskunft()
        try:
            self.zyklus_zaehlen('begonnen')
            for s_ in KETTE_SCHRITTE:
                if self.stopp.is_set() or self.gesperrt:
                    return getan
                if time.localtime().tm_min % 15 in START_KETTE_NICHT:
                    log('START_KETTE bricht vor %s ab: Minute %d des Viertels -- die regulaere Kette folgt' % (s_[0], time.localtime().tm_min % 15))
                    return getan
                self.lauf(s_)
                self.stopp.wait(KETTE_PLATZ_S)   # PLAN_FRIST_V1: wie im Viertel
                getan.append(s_[0])
            self.zyklus_zaehlen('fertig')
            return getan
        finally:
            self.kette_laeuft = None
            self.stellen_auskunft()

    def tor_wache_frei(self):
        """TOR_EIN_FADEN_V1 (V10): die Wache des Lesetors nur, wenn gerade kein Skript laeuft (Sperre frei) -- seit KERN_SCHATTEN_V1 startet auch
        der Faden des Stellers das Lesetor neu (kern_ablage_raeumen, unter der Sperre); ohne diese Regel starteten zwei Faeden zugleich ein Tor
        (das zweite scheitert am Port, das erste bliebe verwaist). -> True, wenn die Wache lief."""
        if not self.kette_sperre.acquire(blocking=False):
            return False
        try:
            self.tor_wache()
        finally:
            self.kette_sperre.release()
        return True

    def signalisieren(self):
        """aus dem Signal-Handler (blockiert nicht): laufendes Skript (Prozessgruppe) und Tor bekommen SIGTERM."""
        with self.sperre:
            k = self.kind
            zu_ende = self.geraet_kind is not None and self.geraet_kind is k and k.poll() is None   # GERAET_ZU_ENDE_V1
        self.stopp_um = time.monotonic()
        for p_, gruppe in ((self.ae['p'], False),) if zu_ende else ((k, True), (self.ae['p'], False), (self.tor, False), (self.st_tor, False)):   # STELLEN_V1: das Schreibtor mit; AKKU_EVCC_APP_V1
            if p_ is not None and p_.poll() is None:
                try:
                    if gruppe:
                        os.killpg(p_.pid, signal.SIGTERM)
                    else:
                        p_.terminate()
                except OSError:
                    pass

    def ende(self):
        """nach dem Motor: warten, wer nicht endet, bekommt SIGKILL (hoechstens 5 s je Prozess)."""
        self.stopp.set()
        with self.sperre:
            k = self.kind if self.geraet_kind is self.kind else None   # ein Start, der gerade laeuft, sieht danach stopp und startet nichts mehr
        if k is not None:   # GERAET_ZU_ENDE_V1: er stellt hoechstens GERAETE_ZEIT_S; dann ist es ein Haenger
            try:
                k.wait(timeout=max(0.0, GERAETE_ZEIT_S + 1 - (time.monotonic() - (self.stopp_um or time.monotonic()))))
            except subprocess.TimeoutExpired:
                pass
        self.beende_kind()
        self.akku_evcc_aus('App-Ende')   # vor dem Lesetor: der Treiber nimmt seinen Modus zurueck
        if STELLEN:   # STELLEN_V1: nie scharf zuruecklassen
            self.stellen_raeumen('App-Ende', alle=True)
            self.st_tor_stoppen()
        t = self.tor
        if t is not None and t.poll() is None:
            t.terminate()
            try:
                t.wait(timeout=5)
            except subprocess.TimeoutExpired:
                t.kill()
                t.wait()


    # ---- STELLEN_V1 (APP_START_V7): der Zusatzakku in der App -- je Lauf frisch (a)-(d), sonst nichts scharf
    def stellen_takt(self):
        """STELLEN_V1: Faden -- jede Minute in Sekunde MANAGER_SEKUNDE ein Lauf --live, zu den Minuten 1-59/15 davor der 15-min-Lauf."""
        letzte = None
        try:
            while not self.stopp.is_set() and not self.gesperrt:
                lt = time.localtime()
                k_ = (lt.tm_year, lt.tm_yday, lt.tm_hour, lt.tm_min)
                if k_ != letzte and lt.tm_sec >= MANAGER_SEKUNDE:
                    letzte = k_
                    for art in (('cron', 'live_nach_cron') if lt.tm_min % 15 == 1 else ('live',)):   # ZP_V1 (SOLL-3)
                        if not self.stopp.is_set():
                            self.stellen_lauf(art)
                    if GERAETE_TREIBER and not self.stopp.is_set():   # GERAETE_TREIBER_V1: der Geraete-Treiber je Minute, direkt nach d2
                        self.geraete_lauf()
                    if GRUPPE:   # GRUPPE_GEN24_V1: die Takte der Gruppe in dieser Minute, nach d2
                        self.gruppe_minute(lt)
                        self.gen24_anmeldeprobe(lt)   # ANMELDEPROBE_V1
                    if TEST_EIGEN and not self.stopp.is_set():   # TEST_EIGEN_V1: nach d2 und der Gruppe (deren Lage ist frisch)
                        self.test_eigen_minute(lt)
                    if LESER and not self.stopp.is_set():   # LESER_V1 (3a): nach d2, Gruppe und Anmeldeprobe, VOR dem Kern
                        self.leser_minute(lt)
                        self.plan_lage()   # PLAN_LAGE_V1
                    if KERN and not self.stopp.is_set():   # KERN_SCHATTEN_V1: nach den Stellern
                        self.kern_minute(lt)
                elif GLEICH and GERAETE_TREIBER:   # GLEICH_V1
                    self.nachsehen_takt(lt.tm_sec)
                self.stopp.wait(0.5)
        except Exception as x:   # noqa: BLE001
            log('STELLEN Faden beendet: %s' % type(x).__name__)
        finally:
            self.stellen_raeumen('Faden beendet', alle=True)

    def stellen_lage(self):
        """STELLEN_V1: (a)-(d) und die Wege (Code, Lesetor, Schreibtor) -> {eingerichtet, scharf, grund, rechner, teile}. Wirft nie."""
        L = {'eingerichtet': False, 'scharf': False, 'gesperrt': False, 'grund': None, 'rechner': None, 'teile': {}}
        try:
            ok_, g_ = lage_eingerichtet(os.path.join(DATA, 'anlage'))
            L['teile']['ab'] = g_ or 'ok'
            if not ok_:
                L['grund'] = g_
                if not self.gruppe_braucht_tor() and not self.leser_braucht_tor():   # GRUPPE_GEN24_V1: das Tor gehoert dann auch der Gruppe; LESER_V1: und den Schreibern
                    self.st_tor_stoppen()
                return L
            L['eingerichtet'] = True
            gruende = []
            ok_, g_, L['gesperrt'] = lage_motor(DATA)   # gesperrt: Not-Aus bzw. "nicht nach Plan" (Nutzer-Sperre, kein Fehler -- platte meldet nichts)
            L['teile']['c'] = g_ or 'ok'
            if not ok_:
                gruende.append(g_)
            ok_, info = lage_rechner(self.host, self.port)
            L['rechner'] = info
            L['teile']['d'] = info.get('grund') or 'ok'
            if not ok_:
                gruende.append('Rechner: %s' % info.get('grund'))
            try:
                c_ok = stat.S_ISREG(os.lstat(os.path.join(KETTE, MANAGER_APP + '.py')).st_mode) and not self.stuetze.get('fehler')
            except OSError:
                c_ok = False
            if not c_ok:
                gruende.append('Stuetze ohne %s.py oder Abgleich mit Fehler' % MANAGER_APP)
            if self.tor_zustand() is None:
                gruende.append('Lesetor lebt nicht')
            if not self.st_tor_wache():
                gruende.append('Schreibtor lebt nicht')
            L['scharf'] = not gruende
            L['grund'] = '; '.join(gruende)[:300] if gruende else None
        except Exception as x:   # noqa: BLE001 -- fail-safe: nicht scharf
            L['scharf'], L['grund'] = False, 'Lage nicht bestimmbar (%s)' % type(x).__name__
        return L

    def stellen_raeumen(self, warum, alle=False, scharf=True):
        """STELLEN_V1: alle abgeleiteten Freigaben und die scharf-Datei weg -> Liste der Namen, die bleiben (sollte leer sein). Wirft nie.
        GRUPPE_GEN24_V1: der d2-Weg raeumt nur die Freigaben von d2 (alle=False); Start, Ende und ein beendeter Faden raeumen alle."""
        bleibt = stellen_reste_raeumen(None if alle else ABGELEITET, scharf=scharf)
        if bleibt:
            self.melde('stellen_raeumen', 'STELLEN nicht weggeraeumt (%s): %s' % (warum, ', '.join(bleibt)), immer=True)
        return bleibt

    def stellen_freigaben_an(self):
        """STELLEN_V1: die abgeleiteten Freigaben im Kettenheim (einfache Dateien, root legt an; das Heim gehoert danach wieder dem Nutzer)."""
        for rel in ABGELEITET:
            fd = _heim_datei_fd(rel, os.O_WRONLY | os.O_CREAT, anlegen=True)
            os.close(fd)
        if self.ids:
            heim_dem_nutzer(self.ids)   # der Manager schreibt seinen Kanal in treiber/d2 (eben als root angelegt)

    def stellen_mqtt(self):
        """STELLEN_V1 (N4 Variante 1): Zugang des Brokers vom Supervisor (services: mqtt) -> (env oder {}, Grund oder None); hoechstens alle MQTT_NEU_S."""
        t_, env_, g_ = self.mqtt_cache
        if env_ is None and g_ is None or time.time() - t_ > (MQTT_NEU_S if env_ or g_ in (MQTT_KEINER, MQTT_TLS) else 60):   # MELDEWEG_V1: eine unklare Antwort gilt nur eine Minute
            env_, g_ = mqtt_zugang(self.tk)
            self.mqtt_cache = (time.time(), env_, g_)
        return dict(env_ or {}), g_

    def melde_weg(self):
        """MELDEWEG_V1: -> ('mqtt'|'tor'|None, Grund). Der gewaehlte Weg steht in /data/meldeweg.json; ohne ihn wird hoechstens alle MELDEWEG_FRAGEN_S gefragt."""
        M = self.mw
        if M['weg'] == 'tor' and 0 <= time.time() - M['um'] < MELDEWEG_PRUEFEN_S:
            return 'tor', None
        env_, g_ = self.stellen_mqtt()
        if env_ and M['weg'] == 'mqtt':
            M['ohne_seit'] = None
            return 'mqtt', None
        if 0 <= time.time() - M['um'] < MELDEWEG_FRAGEN_S and M['grund']:
            return None, M['grund']
        if env_ or g_ not in (MQTT_KEINER, MQTT_TLS):
            M['ohne_seit'] = None
        elif M['ohne_seit'] is None:
            M['ohne_seit'] = time.monotonic()

        def lage():
            m_ = self.leser_ziel_eids()
            return ha_sensoren_lage(self.tk, [m_[r_] for r_ in MELDEWEG_ROLLEN if m_.get(r_)])
        try:
            frueher = 'verteiler' in eigen_lesen()[0].values() and not (M['weg'] is None and os.path.lexists(MELDEWEG_DATEI))   # Merkdatei kaputt: HA fragen, nicht raten
            weg, g = meldeweg_waehlen(M['weg'], frueher, bool(env_), g_, lage, time.monotonic() - M['ohne_seit'] if M['ohne_seit'] is not None else 0)
            if weg and weg != M['weg']:
                _atomar_json(MELDEWEG_DATEI, {'fassung': 'MELDEWEG_V1', 'weg': weg, 'seit': jetzt_iso(), 'vorher': M['weg'], 'grund': g_})
                self.melde('meldeweg', 'MELDEWEG %s (vorher %s)%s' % (weg, M['weg'] or '-', ': ' + g_ if g_ else ''), immer=True)
                M['weg'] = weg
        except Exception as x:   # noqa: BLE001 -- nie geraten
            weg, g = ('tor', None) if M['weg'] == 'tor' else (None, 'Meldeweg nicht bestimmbar (%s)' % type(x).__name__)
        M.update(um=time.time(), grund=g)
        return weg, g

    def stellen_lauf(self, art):
        """STELLEN_V1: ein Lauf des Managers (art cron|live) -- nur unter der Sperre, nur wenn die frische Lage scharf ist."""
        if not self.kette_sperre.acquire(timeout=MANAGER_WARTE_S):
            self.st['ausgelassen'] += 1
            self.st['manager'] = {'letzt': jetzt_iso(), 'art': art, 'rc': None, 'dauer_s': 0.0,
                                  'fehler': 'ausgelassen: die Kette lief laenger als %d s' % MANAGER_WARTE_S}
            self.stellen_raeumen('Minute ausgelassen', scharf=not self.stellt)   # ZP_V1 (SOLL-1): kein Lauf -> kein offenes Tor; ZP S2 (e4812d): nie die eines laufenden
            self.stellen_auskunft()
            return
        try:
            L = self.stellen_lage()
            self.st['lage'] = L
            if not L['scharf']:
                bleibt = self.stellen_raeumen(L['grund'] or 'nicht scharf')
                if bleibt:
                    L['grund'] = '%s; nicht weggeraeumt: %s' % (L['grund'], ', '.join(bleibt))
                self.melde('stellen', 'STELLEN d2 nicht scharf: %s' % (L['grund'] or '-'))
                return
            env = skript_umgebung(self.tz, self.ids)
            env.pop('ES_SCHATTEN', None)   # der Manager stellt -- kein Schatten
            env['SCHREIB_URL'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT
            menv, mg = self.stellen_mqtt()   # ZP_V1 (SOLL-3): vor der letzten Pruefung (bis 5 s am Supervisor)
            env.update(menv)   # NUR dieser Lauf bekommt MQTT_* (Sperre K: nie die Zulieferer)
            self.st['mqtt'] = {'an': bool(menv), 'grund': mg}
            ok_c, g_c, sp_c = lage_motor(DATA)   # ZP_V1 (SOLL-3): (c) und (d) unmittelbar vor dem Start (das Schreibtor laeuft schon)
            ok_d, info_d = lage_rechner(self.host, self.port) if ok_c else (False, L.get('rechner'))
            t_pruef = time.time()
            if not (ok_c and ok_d):
                L['scharf'], L['gesperrt'] = False, bool(sp_c) and not ok_c
                L['grund'] = 'letzte Pruefung vor dem Start: %s' % (g_c if not ok_c else 'Rechner: %s' % (info_d or {}).get('grund'))
                if ok_c:
                    L['rechner'] = info_d
                self.stellen_raeumen(L['grund'])
                self.melde('stellen', 'STELLEN d2 nicht scharf: %s' % L['grund'])
                return
            try:
                self.stellen_freigaben_an()
                scharf_datei_schreiben('Lauf %s' % art)
            except Exception as x:   # noqa: BLE001
                L['scharf'], L['grund'] = False, 'Freigaben nicht angelegt (%s)' % type(x).__name__
                self.stellen_raeumen(L['grund'])
                return
            self.melde('stellen', 'STELLEN d2 scharf: der Manager stellt aus der App (Schreibtor 127.0.0.1:%d)' % SCHREIBTOR_PORT)
            fenster = round(time.time() - t_pruef, 3)   # ZP_V1: Zeit von der letzten Pruefung bis zum Start (gemessen je Lauf, in der Auskunft)
            try:
                self.stellt = True   # ZP S2
                rc, dauer = self.skript(MANAGER_APP, MANAGER_ZEIT_S, MANAGER_APP + '/cron.log', 'a', (), MANAGER_ARGUMENTE[art], env=env)
            finally:
                self.stellt = False
                scharf_datei_weg()   # ZP_V1 (SOLL-2): das Schreibtor ist nur offen, solange der Manager laeuft
            self.st['manager'] = {'letzt': jetzt_iso(), 'art': art, 'rc': rc if isinstance(rc, int) else None, 'dauer_s': dauer, 'fenster_s': fenster,
                                  'fehler': None if rc == 0 else ('gestoppt' if rc == 'gestoppt' else 'Zeitlimit %d s' % MANAGER_ZEIT_S if not isinstance(rc, int) else 'rc %s' % rc)}
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein; fail-safe
            self.stellen_raeumen('Fehler %s' % type(x).__name__)
            self.st['manager'] = {'letzt': jetzt_iso(), 'art': art, 'rc': None, 'dauer_s': 0.0, 'fehler': '%s: %s' % (type(x).__name__, str(x)[:120])}
        finally:
            self.kette_sperre.release()
            self.stellen_auskunft()

    def stellen_auskunft(self):
        """STELLEN_V1: /data/stellwege.json (APP_STELLWEGE_V1) atomar. Wirft nie."""
        try:
            L = self.st.get('lage') or {}
            try:
                k_ = json.loads(_heim_lesen('treiber/d2/kanal.json')[:65536].decode('utf-8'))
            except Exception:   # noqa: BLE001
                k_ = None
            try:
                with open(os.path.join(SCHREIBTOR_DIR, 'schreibtor_zustand.json'), encoding='utf-8') as f:
                    t_ = json.loads(f.read(65536))
            except Exception:   # noqa: BLE001
                t_ = None
            m_ = self.st.get('manager')
            d = {'fassung': 'APP_STELLWEGE_V1', 'stand': jetzt_iso(), 'version': VERSION,
                 'stellwege': {STELLWEG_APP: {'eingerichtet': bool(L.get('eingerichtet')), 'scharf': bool(L.get('scharf')),
                                              'gesperrt': bool(L.get('gesperrt')) and not L.get('scharf'), 'grund': L.get('grund'), 'gesperrt_seit': gesperrt_seit(DATA, STELLWEG_APP) if L.get('gesperrt') else None,
                                              'rechner': L.get('rechner'), 'kanal': k_ if isinstance(k_, dict) else None,
                                              'manager': dict(m_, ausgelassen=self.st['ausgelassen'], mqtt=self.st.get('mqtt')) if m_ else None,
                                              'schreibtor': t_ if isinstance(t_, dict) else None}}}
            d['kette'] = {'laeuft': self.kette_laeuft}   # START_KETTE_V1
            if GRUPPE:   # GRUPPE_GEN24_V1: je Stellweg der Gruppe wie d2, dazu 'gruppe'
                self.gruppe_auskunft(d, t_)
            if TEST_EIGEN:   # TEST_EIGEN_V1: die Tests der App je Stellweg (letzter Versuch, Ergebnis, juengster bestandener, faellig ab)
                te_ = {}
                for s_ in TEST_EIGEN_FENSTER:
                    b_ = test_eigen_best(s_)
                    te_[s_] = dict((k_, v_) for k_, v_ in (self.te.get(s_) or {}).items() if k_ not in ('versuch', 'schlecht'))
                    n_ = max(test_eigen_schlecht(s_) or 0, (self.te.get(s_) or {}).get('schlecht') or 0)   # TEST_SCHLECHT_V1; schlecht: auch ein Fehlschlag ohne Bericht
                    if n_:
                        te_[s_]['nicht_bestanden_am'] = datetime.datetime.fromtimestamp(n_).astimezone().isoformat(timespec='seconds')
                    te_[s_].update(bestanden_am=datetime.datetime.fromtimestamp(b_).astimezone().isoformat(timespec='seconds') if b_ else None,
                                   faellig_ab=datetime.datetime.fromtimestamp(b_ + TEST_EIGEN_AB_TAGE * 86400).astimezone().isoformat(timespec='seconds') if b_ else 'jetzt',
                                   fenster='%d-%d Uhr' % TEST_EIGEN_FENSTER[s_])
                d['tests_eigen'] = te_
            if GERAETE_TREIBER and (self.ge.get('lage') or {}).get('zeigen'):   # GERAETE_TREIBER_V1: nur mit Geraeten oder Schalter an
                d['geraete'] = dict(self.ge['lage'], lauf=self.ge.get('lauf'), ausgelassen=self.ge['ausgelassen'], laeufe=self.ge['laeufe'], **({'gleich': {'laeufe': self.gl['laeufe'], 'lauf': self.gl['lauf']}} if self.gl['laeufe'] else {}))
                d['geraete'].pop('zeigen', None)
            d['test_laeuft'] = test_laeuft(self.tl)   # TEST_LAEUFT_V1, zuletzt: u5_takt (RUHE_V4) startet die App dann nicht neu
            _atomar_json(STELLWEGE_DATEI, d)
        except Exception as x:   # noqa: BLE001
            self.melde('stellen_auskunft', 'STELLEN Auskunft nicht geschrieben (%s)' % type(x).__name__)

    # ---- GERAETE_TREIBER_V1 (APP_START_V16): der Geraete-Treiber -- je Lauf frisch, sonst kein Lauf und keine Marker
    def geraete_lage(self, an=True, g_schalter=None):
        """GERAETE_TREIBER_V1: (a)-(f) und je Geraet Marker ja/nein -> {an, laeuft, grund, rueckzug, rueckzug_grund, geraete: {stellweg: {id, name,
        steller, marker, test, grund}}, marker: [stellweg], schatten: [stellweg], zeigen, um}. RUECKZUG_V1: rueckzug = der Lauf ist technisch
        moeglich (eigener Standort, ein Geraet mit Steller ha_profil, kein Rechner, die App stoppt nicht, Treiber im Kettenheim, Lesetor und
        Schreibtor ab V5 leben) -- auch mit Schalter aus. Ohne Geraet mit Steller ha_profil keine Anfrage an Tore oder Rechner. Wirft nie."""
        G = {'fassung': 'GERAETE_TREIBER_V1', 'an': bool(an), 'laeuft': False, 'grund': None, 'geraete': {}, 'marker': [], 'schatten': [],
             'zeigen': bool(an), 'um': jetzt_iso(), 'rueckzug': False, 'rueckzug_grund': None}
        gr = []
        try:
            ad = os.path.join(DATA, 'anlage')
            T = geraete_tab(ad)
            if T is None:
                gr.append('Standort der App nicht lesbar (Geraete)')
            for e in (T or {}).get('geraete') or []:
                if e.get('stellweg'):
                    G['geraete'][e['stellweg']] = {'id': e.get('id'), 'name': e.get('name'), 'steller': e.get('steller'), 'marker': False, 'test': None,
                                                   'grund': e.get('grund') or e.get('nicht_scharf') and 'nicht_scharf: %s' % e['nicht_scharf'] or None}
            app = [e for e in (T or {}).get('geraete') or [] if e.get('app')]
            EV = evcc_waerme_stellwege(ad)   # EVCC_WAERME_APP_V1: Stellwege, die evcc allein stellt -- im selben Lauf, eigener Treiber
            for sw_, ns_ in EV.items():
                G['geraete'][sw_] = {'id': 'evcc_' + sw_, 'name': 'W\u00e4rmepumpe \u00fcber evcc' if sw_ == 'sg_ready' else 'Rahmen f\u00fcr evcc' if sw_ == EVCC_RAHMEN_STELLWEG else 'Hausakku \u00fcber evcc' if sw_ == AKKU_EVCC_STELLWEG else '%s \u00fcber evcc' % sw_,
                                     'steller': evcc_steller(sw_), 'marker': False, 'test': None, 'grund': ns_ and 'nicht_scharf: %s' % ns_ or None}
            if EV:   # ZP 7: ohne evcc-Stellweg kein Schluessel (Auskunft wie vorher)
                G['evcc'] = sorted(EV)
            G['zeigen'] = bool(an) or bool(G['geraete'])
            if not an and not app and not EV:
                G['grund'] = g_schalter or 'Schreiber %s nicht an' % GERAETE
                return G
            rz = []   # RUECKZUG_V1: Gruende gegen den Rueckzug (technisch); gr: gegen das Stellen
            try:
                with open(os.path.join(ad, 'anlage.json'), encoding='utf-8') as f:
                    art_ = t4_art(json.loads(f.read()))
                if art_ != 'eigen':
                    rz.append('Pruefstandort: dort stellt die App nie ein Geraet')
            except (OSError, ValueError) as x:
                rz.append('Standort der App nicht lesbar (%s)' % type(x).__name__)
            if self.stopp.is_set() or self.gesperrt:
                rz.append(self.gesperrt or 'die App stoppt')
            if not app and not EV:
                rz.append('kein Geraet mit Steller %s am Standort' % GERAETE_STELLER)
            if EV:   # EVCC_WAERME_APP_V1: ohne evcc-Adresse kein evcc-Lauf (auch kein Rueckzug) -- die Geraete betrifft das nicht
                u_, g_ = evcc_lage()
                G['evcc_grund'] = None if u_ is not None else 'evcc: %s' % (g_ or 'keine Adresse')
            if self.host is not None or rechner_adresse() is not None:
                rz.append('Geraete stellt die App nur ohne Rechner (Option stuetze_von leer und keine rechner.json -- nach U5)')
            try:
                os.close(_heim_datei_fd(GERAETE_SKRIPT + '.py'))
            except (OSError, SchattenFehler):
                rz.append('%s.py fehlt im Kettenheim (Paket kette/ bzw. Stuetze)' % GERAETE_SKRIPT)
            if not rz:   # ohne Grundlage keine Anfrage an die Tore
                if self.tor_zustand() is None:
                    rz.append('Lesetor lebt nicht')
                if not app:   # EVCC_WAERME_APP_V1: nur evcc -- das Schreibtor braucht der evcc-Treiber nicht
                    pass
                elif tor_fassung() < TOR_GERAETE_AB:
                    rz.append('Schreibtor im Abbild aelter als V%d (kennt die Glieder der Geraete nicht)' % TOR_GERAETE_AB)
                elif not self.st_tor_wache():
                    rz.append('Schreibtor lebt nicht')
            G['rueckzug'] = not rz
            G['rueckzug_grund'] = '; '.join(rz)[:300] if rz else None
            if not an:
                G['grund'] = g_schalter or 'Schreiber %s nicht an' % GERAETE
                return G
            gr.extend(rz)
            if self.stuetze.get('stand') is None or self.stuetze.get('fehler'):
                gr.append('Code der Kette: %s' % (self.stuetze.get('fehler') or 'noch kein Abgleich'))
            try:
                if not stat.S_ISREG(os.lstat(os.path.join(DATA, 'motor', '.schluessel')).st_mode):
                    gr.append('Schluessel des Motors ist keine Datei')
            except OSError:
                gr.append('kein Schluessel des Motors der App (ohne ihn wirken Not-Aus und "scharf" der Seite nicht)')
            if gr:
                G['grund'] = '; '.join(gr)[:300]
                return G
            n_t = geraete_tests_holen([e['stellweg'] for e in app] + sorted(EV))   # EVCC_WAERME_APP_V1   # GERAETE_TEST_KONFIG_V1: Berichte aus dem Konfigurationsordner
            if n_t:
                self.melde('geraete_tests', 'GERAETE %d Bericht(e) eines Stellweg-Tests aus dem Konfigurationsordner uebernommen' % n_t, immer=True)
            for e in app:
                sw = e['stellweg']
                E = G['geraete'][sw]
                E['test'] = geraet_test_bestanden(sw)
                if e.get('nicht_scharf'):
                    E['grund'] = 'nicht_scharf: %s' % e['nicht_scharf']
                elif E['test'] is None:
                    E['grund'] = 'kein bestandener Stellweg-Test (Steller %s, %d Tage) -- der Treiber rechnet im Schatten' % (GERAETE_STELLER, GERAETE_TEST_TAGE)
                else:
                    E['marker'] = True
                    G['marker'].append(sw)
            for sw_, ns_ in EV.items():   # EVCC_WAERME_APP_V1: derselbe Weg wie ein Geraet, Test mit Steller evcc
                E = G['geraete'][sw_]
                E['test'] = geraet_test_bestanden(sw_, steller=evcc_steller(sw_))   # EVCC_RAHMEN_APP_V1: der Rahmen mit Steller eigen
                if ns_:
                    E['grund'] = 'nicht_scharf: %s' % ns_
                elif G.get('evcc_grund'):
                    E['grund'] = G['evcc_grund']
                elif E['test'] is None:
                    E['grund'] = 'kein bestandener Stellweg-Test (Steller %s, %d Tage) -- der Treiber rechnet im Schatten' % (evcc_steller(sw_), GERAETE_TEST_TAGE)
                elif sw_ == AKKU_EVCC_STELLWEG and not motor_eintrag_an(sw_):   # AKKU_EVCC_APP_V1: wie ein Geraet -- an nur nach dem Test UND von Hand
                    E['grund'] = 'noch nicht eingeschaltet -- der Treiber rechnet im Schatten'
                else:
                    E['marker'] = True
                    G['marker'].append(sw_)
            G['marker'] = sorted(G['marker'])
            G['schatten'] = sorted([e['stellweg'] for e in app if e['stellweg'] not in G['marker']] + [s_ for s_ in EV if s_ not in G['marker']])
            G['laeuft'] = not gr
            G['grund'] = '; '.join(gr)[:300] if gr else None
        except Exception as x:   # noqa: BLE001 -- fail-safe: kein Lauf, keine Marker
            G['laeuft'], G['marker'], G['rueckzug'], G['grund'] = False, [], False, 'Lage nicht bestimmbar (%s)' % type(x).__name__
        return G

    def geraete_marker(self, marker):
        """GERAETE_TREIBER_V1: die Marker der Stellwege in marker an, alle anderen Geraete-Marker weg -> Namen, die nicht weg gingen."""
        bleibt = []
        an_ = {'treiber/%s/SCHARF_OK' % s_ for s_ in marker}
        alt = geraete_merker()
        if an_ - alt:
            geraete_merker_setzen(alt | an_)   # VERMERK_ZUERST: erst der Merker, dann die Datei (nie ein Marker, den T4 fremd faende)
        for rel in sorted(set(geraete_marker_rels()) | alt | an_):   # MARKER_GETEILT_V1: alt -- auch hausakku, solange der Merker ihn als Geraet nennt
            if rel in an_:
                os.close(_heim_datei_fd(rel, os.O_WRONLY | os.O_CREAT, anlegen=True))
            else:
                bleibt.extend(x for x in stellen_reste_raeumen((rel,)) if x != 'schreibtor/scharf.json')
        if geraete_merker() != an_ | set(bleibt):
            geraete_merker_setzen(an_ | set(bleibt))
        if an_ and self.ids:
            heim_dem_nutzer(self.ids)   # der Treiber schreibt Kanal und Zustand in treiber/<stellweg> (eben als root angelegt)
        return bleibt

    def geraete_raeumen(self, warum):
        """GERAETE_TREIBER_V1: alle Geraete-Marker weg. Wirft nie."""
        try:
            bleibt = self.geraete_marker([])
            if bleibt:
                self.melde('geraete_raeumen', 'GERAETE nicht weggeraeumt (%s): %s' % (warum, ', '.join(bleibt)), immer=True)
        except Exception as x:   # noqa: BLE001
            self.melde('geraete_raeumen', 'GERAETE Raeumen gescheitert (%s, %s)' % (warum, type(x).__name__), immer=True)

    def geraete_marken(self):
        """GERAETE_TREIBER_V1, RUECKZUG_V1: welche Marken traegt basis/treiber_geraet.py im Kettenheim? -> {einmal, rueckzug, grund}. Wirft nie."""
        try:
            b = _heim_lesen(GERAETE_SKRIPT + '.py')[:4 * 1024 * 1024]
        except (OSError, SchattenFehler) as x:
            return {'einmal': False, 'rueckzug': False, 'grund': '%s.py nicht lesbar (%s)' % (GERAETE_SKRIPT, type(x).__name__)}
        M = {'einmal': GERAETE_MARKE_EINMAL.encode('ascii') in b, 'rueckzug': GERAETE_MARKE_RUECKZUG.encode('ascii') in b, 'grund': None}
        fehlt = [n_ for n_, k_ in ((GERAETE_MARKE_EINMAL, 'einmal'), (GERAETE_MARKE_RUECKZUG, 'rueckzug')) if not M[k_]]
        if fehlt:
            M['grund'] = ('der Treiber traegt %s nicht (ohne EINMAL_OHNE_BEENDEN_V1 stellte sein geordnetes Beenden jede Minute den Normalzustand, ohne '
                          'RUECKZUG_V1 blieben eigene Werte nach dem Wegfall des Markers stehen) -- er laeuft nur im Schatten' % ' und '.join(fehlt))
        return M

    def akku_evcc_marken(self):
        """AKKU_EVCC_APP_V1: wie evcc_marken, fuer den Dauerlauf am Hausakku"""
        M = self.evcc_marken()
        try:
            b = _heim_lesen(EVCC_WAERME_SKRIPT + '.py')[:4 * 1024 * 1024]
            fehlt = [m_ for m_ in AKKU_EVCC_MARKEN if m_.encode('ascii') not in b]
        except (OSError, SchattenFehler):
            fehlt = list(AKKU_EVCC_MARKEN)
        if M['scharf'] and fehlt:
            M = dict(M, scharf=False, grund='der evcc-Treiber kennt den Dauerlauf am Hausakku nicht (AKKU_EVCC_APP_V1) -- er laeuft nur im Schatten')
        return M

    def akku_evcc_lebt(self):
        p = self.ae['p']
        return p is not None and p.poll() is None

    def akku_evcc_aus(self, warum):
        """AKKU_EVCC_APP_V1: den Dauerlauf geordnet beenden (SIGTERM: der Treiber nimmt seinen Modus in evcc zurueck). Wirft nie."""
        p = self.ae['p']
        if p is None:
            return
        rc = p.poll()
        if rc is None:
            try:
                p.terminate()
                rc = p.wait(timeout=AKKU_EVCC_ENDE_S)
            except subprocess.TimeoutExpired:
                p.kill()
                rc = p.wait()
            except OSError:
                pass
        _DAUER_PIDS.discard(p.pid)
        self.ae.update(p=None, schluessel=None, seit=None)
        log('GERAETE Hausakku ueber evcc: Dauerlauf beendet (%s, rc %s)' % (warum, rc))

    def akku_evcc_an(self, env, url):
        """AKKU_EVCC_APP_V1: der Dauerlauf laeuft mit genau diesem Code, dieser Adresse und dieser Umgebung -- sonst neu starten. Aufrufer: geraete_lauf (haelt
        die Kettensperre, Marker liegt). -> rc wie skript: 0 laeuft, sonst Text."""
        import hashlib
        h = hashlib.md5(repr(sorted(env.items())).encode('utf-8'))
        for n_ in sorted(x for x in os.listdir(os.path.join(KETTE, 'basis')) if x.endswith('.py')):
            h.update(n_.encode('utf-8') + _heim_lesen('basis/' + n_))
        k_ = h.hexdigest()
        if self.akku_evcc_lebt():
            alt = None
            if self.ae['schluessel'] != k_:
                alt = 'neuer Code oder neue Adresse'
            elif time.time() - self.ae['seit'] > AKKU_EVCC_FRISCH_S:
                try:
                    if time.time() - os.lstat(os.path.join(KETTE, 'treiber', AKKU_EVCC_STELLWEG, 'kanal.json')).st_mtime > AKKU_EVCC_FRISCH_S:
                        alt = 'sein Kanal steht still'
                except OSError:
                    alt = 'sein Kanal fehlt'
            if alt is None:
                self.akku_evcc_log()
                return 0
            self.akku_evcc_aus(alt)
        elif self.ae['p'] is not None:
            self.akku_evcc_aus('er endete von selbst')
        if self.stopp.is_set():
            return 'gestoppt'
        try:
            fd = _heim_datei_fd(AKKU_EVCC_LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, anlegen=True)
        except (OSError, SchattenFehler):
            _heim_weg(AKKU_EVCC_LOG)
            fd = _heim_datei_fd(AKKU_EVCC_LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, anlegen=True)
        try:
            if self.ids:
                os.fchown(fd, self.ids[0], self.ids[1])
            skript_ = [os.path.join(KETTE, EVCC_WAERME_SKRIPT + '.py'), '--lauf', '--stellweg', AKKU_EVCC_STELLWEG, '--scharf', '--takt', str(AKKU_EVCC_TAKT_S), '--mit-eltern']
            vor_ = []
            if self.ids:
                belegt = {self.ids[0], os.getuid()}
                try:
                    belegt |= {x.pw_uid for x in pwd.getpwall()}
                except Exception:   # noqa: BLE001
                    pass
                fremd = next(x for x in range(64100, 64200) if x not in belegt)
                vor_ = ['-u', '-I', '-S', '-c', _DAUER_STARTER, str(self.ids[0]), str(self.ids[1]), str(fremd)]
            with self.sperre:
                if self.stopp.is_set():
                    return 'gestoppt'
                p = subprocess.Popen([PY, '-B'] + vor_ + skript_, env=env, cwd='/' if vor_ else KETTE, stdout=fd, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
                _DAUER_PIDS.add(p.pid)
                self.ae.update(p=p, schluessel=k_, seit=time.time(), starts=self.ae['starts'] + 1)
        finally:
            os.close(fd)
        self.akku_evcc_log()
        log('GERAETE Hausakku ueber evcc: Dauerlauf gestartet (Start %d)' % self.ae['starts'])
        try:   # endet er gleich wieder (Sperre, falscher Aufruf), steht das in diesem Lauf
            return 'Dauerlauf endete sofort (rc %s)' % p.wait(timeout=1.5)
        except subprocess.TimeoutExpired:
            return 0

    def akku_evcc_log(self):
        """das Log des Dauerlaufs bleibt unter LOG_MAX_B (er haengt an, auch nach dem Kuerzen)"""
        try:
            fd = _heim_datei_fd(AKKU_EVCC_LOG, os.O_RDWR)
            with os.fdopen(fd, 'r+b') as f:
                n = os.fstat(f.fileno()).st_size
                if n > LOG_MAX_B:
                    f.seek(-LOG_REST_B, 2)
                    rest = f.read()
                    rest = rest[rest.find(b'\n') + 1:]
                    f.seek(0)
                    f.truncate()
                    f.write(('[energiesteuerung] GEKUERZT %s: %d B vorne weg\n' % (time.strftime('%Y-%m-%dT%H:%M:%S%z'), n - len(rest))).encode('ascii') + rest)
        except (OSError, SchattenFehler):
            pass

    def evcc_marken(self, rahmen_=False):
        """EVCC_WAERME_APP_V1: traegt basis/treiber_evcc.py im Kettenheim EVCC_WAERME_MARKEN (mit dem Rahmen, EVCC_RAHMEN_APP_V1: auch EVCC_RAHMEN_MARKEN)?
        -> {scharf, rueckzug, grund}. Wirft nie."""
        try:
            b = _heim_lesen(EVCC_WAERME_SKRIPT + '.py')[:4 * 1024 * 1024]
        except (OSError, SchattenFehler) as x:
            return {'scharf': False, 'rueckzug': False, 'grund': '%s.py nicht lesbar (%s)' % (EVCC_WAERME_SKRIPT, type(x).__name__)}
        fehlt = [m_.strip() for m_ in EVCC_WAERME_MARKEN + (EVCC_RAHMEN_MARKEN if rahmen_ and EVCC_RAHMEN_APP else ()) if m_.encode('ascii') not in b]
        return {'scharf': not fehlt, 'rueckzug': 'RUECKZUG_V1' not in fehlt and 'EINMAL_OHNE_BEENDEN_V1' not in fehlt,
                'grund': ('der evcc-Treiber traegt %s nicht -- er laeuft nur im Schatten' % ', '.join(fehlt)) if fehlt else None}

    def geraete_scharf_marke(self):
        """GERAETE_TREIBER_V1: traegt der Treiber GERAETE_MARKE_EINMAL und (RUECKZUG_V1) GERAETE_MARKE_RUECKZUG? -> (bool, Grund oder None). Wirft nie."""
        M = self.geraete_marken()
        return M['einmal'] and M['rueckzug'], M['grund']

    def nachsehen_lesen(self):
        """GLEICH_V1: -> (Schluessel, mtime, [stellwege]) oder None (keine Datei, unlesbar, falsche Fassung). Ohne Verweis, hoechstens 4 KB. Wirft nie."""
        try:
            fd = os.open(os.path.join(GERAETE_MOTOR_ORDNER, GLEICH_DATEI), os.O_RDONLY | os.O_NOFOLLOW)
            with os.fdopen(fd, 'rb') as f:
                st = os.fstat(f.fileno())
                b = f.read(4097) if stat.S_ISREG(st.st_mode) and st.st_size <= 4096 else b''
            A = json.loads(b.decode('ascii'))
            L = A['stellwege'] if A.get('fassung') == GLEICH_FASSUNG else []
            L = [s_ for s_ in L if isinstance(s_, str) and re.match(r'^[A-Za-z0-9_]{1,64}\Z', s_)][:8]
            return ((st.st_mtime_ns, st.st_ino), st.st_mtime, L) if L else None
        except Exception:   # noqa: BLE001 -- keine Datei ist der Normalfall; sonst bleibt der Lauf der Minute
            return None

    def nachsehen_takt(self, sek):
        """GLEICH_V1: Faden des Stellers, zwischen den Minuten -- liegt ein frischer Auftrag des Motors da, laeuft der Geraete-Treiber fuer dieses Geraet jetzt.
        Hat der Lauf der Minute nach dem Ablegen begonnen, ist er erledigt; haelt ein anderes Skript die Sperre, versucht er es gleich noch einmal. Wirft nie."""
        try:
            A = self.nachsehen_lesen()
            if A is None or A[0] == self.gl['erledigt']:
                return False
            jetzt = time.time()
            if self.gl['minute'] > A[1] or not 0 <= jetzt - A[1] + 2 <= GLEICH_ALTER_S + 2:
                self.gl['erledigt'] = A[0]
                return False
            if (MANAGER_SEKUNDE - sek) % 60 <= GLEICH_VOR_TAKT_S or jetzt - self.gl['um'] < GLEICH_PAUSE_S:
                return False
            if not self._geraete_lauf(A[2]):
                return False
            self.gl.update(erledigt=A[0], um=time.time(), laeufe=self.gl['laeufe'] + 1)
            return True
        except Exception as x:   # noqa: BLE001 -- nie in den Faden hinein
            self.melde('nachsehen', 'NACHSEHEN %s' % type(x).__name__)
            return False

    def geraete_lauf(self):
        """GERAETE_TREIBER_V1: ein Lauf des Geraete-Treibers (Faden des Stellers, nach d2) -- Schalter frisch, unter der Sperre (hoechstens
        GERAETE_WARTE_S) die frische Lage, Marker, scharf-Datei, Lauf, Aufraeumen. RUECKZUG_V1: ist der Lauf technisch moeglich (Lage rueckzug), ruft
        die App den Treiber JEDE Minute mit --alle --einmal --rueckzug (eigene Werte einmal zurueck auf normal), --scharf und Marker nur, wenn alles
        frei ist und der Treiber beide Marken traegt; ohne RUECKZUG_V1 im Treiber wie bisher (Schalter an: Schatten, sonst kein Lauf). Wirft nie.
        AKKU_EVCC_APP_V1: der Dauerlauf am Hausakku bleibt nur, wenn dieser Lauf ihn bestaetigt (oder wegen der Sperre ausfiel)."""
        self.ae['halten'] = False
        self.gl['minute'] = time.time()   # GLEICH_V1
        try:
            self._geraete_lauf()
        finally:
            if not self.ae['halten']:
                try:
                    self.akku_evcc_aus('nicht mehr frei: %s' % str((self.ge.get('lage') or {}).get('grund') or 'siehe Lage der Geraete')[:160])
                except Exception as x:   # noqa: BLE001
                    log('GERAETE Hausakku ueber evcc: Ende gescheitert (%s)' % type(x).__name__)

    def motor_kommt_noch(self):
        """MOTOR_KOMMT_V1: die App ist eben gestartet, ihr Motor noch nicht. Der Treiber hielte ihn fuer weg und stellte alles auf den Normalzustand (eine wartende
        Waschmaschine liefe los). Hoechstens MOTOR_KOMMT_S, danach urteilt der Treiber. Wirft nie."""
        if time.monotonic() - self.seit_um > MOTOR_KOMMT_S or os.path.lexists(os.path.join(GERAETE_MOTOR_ORDNER, 'not_aus.json')):   # der Not-Aus wartet nie
            return False
        try:
            with open(os.path.join(GERAETE_MOTOR_ORDNER, 'lauf', 'zustand.json'), encoding='utf-8') as f:
                z = json.load(f)
            return z.get('laeuft') is not True or time.time() - datetime.datetime.fromisoformat(z['um']).timestamp() > MOTOR_KOMMT_S
        except FileNotFoundError:   # nie ein Motor gelaufen: hier wartet auch kein Geraet
            return False
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return True

    def _geraete_lauf(self, nur=None):
        """nur [stellwege] (GLEICH_V1): zwischen den Minuten nur diese Geraete des Geraete-Treibers; die evcc-Treiber, der Dauerlauf am Hausakku und die Auskunft
        ueber den letzten Lauf bleiben, wie sie sind. -> True, wenn der Lauf stattfand oder nicht sein darf, False: Sperre belegt."""
        an, g_s = geraete_schalter()
        if nur is not None and not an:
            return True
        if an and self.motor_kommt_noch():
            self.ae['halten'] = True
            self.melde('geraete', 'GERAETE wartet auf den Motor (App eben gestartet)')
            return False
        if not an:   # wie SCHALTER_LEER_V1: ohne Geraet mit Steller ha_profil keine Anfrage an Tore oder Rechner
            self.ge['lage'] = self.geraete_lage(False, g_s)
            if not (self.ge['lage'].get('rueckzug') and (self.geraete_marken()['rueckzug'] or (self.ge['lage'].get('evcc') and self.evcc_marken()['rueckzug']))):   # EVCC_WAERME_APP_V1
                if self.kette_sperre.acquire(blocking=False):
                    try:
                        if any(os.path.lexists(os.path.join(KETTE, r_)) for r_ in set(geraete_marker_rels()) | geraete_merker()):   # MARKER_GETEILT_V1: auch der Hausakku, solange der Merker ihn nennt
                            self.geraete_raeumen('Schalter aus')
                    finally:
                        self.kette_sperre.release()
                if self.ge['lage'].get('zeigen'):
                    self.stellen_auskunft()
                return
        rec = {'letzt': jetzt_iso(), 'rc': None, 'dauer_s': 0.0, 'fehler': None, 'marker': [], 'schatten': []}
        if not self.kette_sperre.acquire(timeout=GERAETE_WARTE_S if nur is None else GLEICH_WARTE_S):
            if nur is not None:   # GLEICH_V1
                return False
            self.ge['ausgelassen'] += 1
            self.ae['halten'] = True   # die Lage ist unbekannt, nicht schlecht; Marker, nicht_scharf und Not-Aus prueft der Treiber je Lauf selbst
            rec['fehler'] = 'ausgelassen: ein anderes Skript hielt die Sperre laenger als %d s' % GERAETE_WARTE_S
            self.ge['lauf'] = rec
            self.stellen_auskunft()
            return
        geschrieben = False
        try:
            G = self.geraete_lage(an, g_s)
            self.ge['lage'] = G
            M = self.geraete_marken()
            EV = list(G.get('evcc') or [])   # EVCC_WAERME_APP_V1
            ha_ = [s_ for s_, E_ in G['geraete'].items() if s_ not in EV and E_.get('steller') == GERAETE_STELLER]
            ME = self.evcc_marken() if EV else {'scharf': False, 'rueckzug': False, 'grund': None}
            MR = self.evcc_marken(EVCC_RAHMEN_STELLWEG in EV) if EVCC_RAHMEN_STELLWEG in EV else ME   # EVCC_RAHMEN_APP_V1 (Zweitpruefer 6): die Marken je Stellweg
            rz_ = bool(G.get('rueckzug') and M['rueckzug'])   # RUECKZUG_V1: der Treiber kennt --rueckzug und der Lauf ist moeglich
            rz_e = bool(EV and G.get('rueckzug') and ME['rueckzug'] and not G.get('evcc_grund'))   # EVCC_WAERME_APP_V1
            if nur is not None and not (G['laeuft'] and M['einmal'] and M['rueckzug'] and all(s_ in G['marker'] and os.path.isfile(os.path.join(KETTE, 'treiber/%s/SCHARF_OK' % s_)) for s_ in nur)):
                # GLEICH_V1: nur, was der Lauf der Minute schon frei gegeben hat; Marker setzt und raeumt allein er
                return True
            if not G['laeuft'] and not rz_ and not rz_e:
                self.geraete_raeumen(G['grund'] or 'nicht frei')
                rec['fehler'] = 'kein Lauf: %s' % (G['grund'] or '-')
                self.melde('geraete', 'GERAETE kein Lauf: %s' % (G['grund'] or '-'))
                return
            ok_m = bool(G['laeuft'] and M['einmal'] and M['rueckzug'])
            ok_e = bool(G['laeuft'] and ME['scharf'])   # EVCC_WAERME_APP_V1: der evcc-Treiber traegt alle drei Marken
            ok_r = bool(G['laeuft'] and MR['scharf'])   # EVCC_RAHMEN_APP_V1: fuer den Rahmen dazu seine Marken
            MA = self.akku_evcc_marken() if AKKU_EVCC_STELLWEG in EV else ME   # AKKU_EVCC_APP_V1
            ok_ev = {s_: (ok_r if s_ == EVCC_RAHMEN_STELLWEG else bool(G['laeuft'] and MA['scharf']) if s_ == AKKU_EVCC_STELLWEG else ok_e) for s_ in EV}
            weg_ = [s_ for s_ in G['marker'] if (s_ in EV and not ok_ev[s_]) or (s_ not in EV and not ok_m)]
            if weg_:   # ohne Marken bzw. ohne freie Lage nie scharf: keine Marker, kein --scharf, keine scharf-Datei (je Treiber)
                G['schatten'], G['marker'] = sorted(set(G['schatten']) | set(weg_)), [s_ for s_ in G['marker'] if s_ not in weg_]
            if (ha_ and not ok_m) or (EV and not all(ok_ev.values())):   # ZP 6: der Grund wie vorher, auch ohne Marker zum Raeumen
                G['scharf_grund'] = ((M['grund'] if (ha_ and not ok_m) else ME['grund'] if not ME['scharf'] else MR['grund'] or MA['grund']) or '-') if G['laeuft'] else 'nur Rueckzug: %s' % (G['grund'] or '-')
            bleibt = self.geraete_marker(G['marker']) if nur is None else []
            if bleibt:
                raise SchattenFehler('Marker nicht weggeraeumt: %s' % ', '.join(bleibt)[:120])
            env = skript_umgebung(self.tz, self.ids)
            env.pop('ES_SCHATTEN', None)   # der Treiber stellt (hinter der Dreifach-Sperre des Rahmens) -- kein Schatten der Kette
            env['SCHREIB_URL'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT   # basis/ha.py SCHREIB_URL_HA_V1: Dienste nur ueber das Schreibtor
            env['ES_IN_APP'] = '1'
            env['TREIBER_MOTOR_ORDNER'] = GERAETE_MOTOR_ORDNER   # Rahmen SPERRE_V1/MOTOR_STOPP_V1: der Motor der App (Zustand, Not-Aus, scharf.json)
            argumente = tuple(a_ for a_ in GERAETE_ARGUMENTE if (a_ != '--scharf' or ok_m) and (a_ != '--rueckzug' or M['rueckzug']))
            m_ha = [s_ for s_ in G['marker'] if s_ not in EV and (nur is None or s_ in nur)]   # EVCC_WAERME_APP_V1: das Schreibtor oeffnet nur fuer die Glieder der Geraete
            if m_ha:
                scharf_datei_schreiben('Geraete', stellwege=m_ha, bis_s=GERAETE_ZEIT_S + GERAETE_BIS_PLUS_S)
                geschrieben = True
            rec['marker'], rec['schatten'], rec['argumente'] = list(G['marker']), list(G['schatten']), list(argumente)
            self.melde('geraete', 'GERAETE Lauf: %d Geraet(e) mit Marker (%s), %d im Schatten%s' % (len(G['marker']), ', '.join(G['marker']) or '-', len(G['schatten']),
                                                                                                     '' if G['laeuft'] else ', nur Rueckzug'))
            rc, dauer = 0, 0.0
            if nur is not None:   # GLEICH_V1: nur diese Geraete, je ein Lauf
                try:
                    self.stellt = bool(m_ha)
                    for s_ in [x_ for x_ in nur if x_ in ha_]:
                        rc, d_ = self.skript(GERAETE_SKRIPT, GERAETE_ZEIT_S, GERAETE_LOG, 'a', (), ('--stellweg', s_) + tuple(a_ for a_ in argumente if a_ != '--alle'), env=env)
                        dauer += d_ or 0.0
                finally:
                    self.stellt = False
                rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer, argumente=list(nur), fehler=None if rc == 0 else 'rc %s' % rc if isinstance(rc, int) else str(rc))
                return True
            if ha_ and (G['laeuft'] or rz_):   # EVCC_WAERME_APP_V1: der Geraete-Treiber nur mit Geraeten mit Steller ha_profil
                try:
                    self.stellt = bool(m_ha)   # ZP S2: die scharf-Datei gehoert diesem Lauf
                    rc, dauer = self.skript(GERAETE_SKRIPT, GERAETE_ZEIT_S, GERAETE_LOG, 'a', (), argumente, env=env)
                finally:
                    self.stellt = False
                    if geschrieben:   # ZP 8: das Schreibtor schliesst gleich nach dem Geraete-Treiber, nicht erst nach dem evcc-Lauf
                        scharf_datei_weg()
                        geschrieben = False
            if EV and (G['laeuft'] or rz_e):   # EVCC_WAERME_APP_V1: danach der evcc-Treiber je Stellweg (eigener Prozess, eigenes Zeitlimit)
                u_, _g = evcc_lage()
                if u_ is None:   # ZP 5: nie still -- der evcc-Lauf fiel aus
                    rec['evcc_fehler'] = 'evcc: kein Lauf (%s)' % (_g or 'Adresse fehlt')
                else:
                    env_e = dict(env, EVCC_URL=u_)   # die Adresse nie auf der Kommandozeile (wie EVCC_DATEI_V1 des Lesetors)
                    env_e.pop('SCHREIB_URL', None)
                    if self.ids and treiber_ordner_fremd(self.ids[0]):   # AKKU_EVCC_APP_V1: eben erst als root angelegt (neues Haus, vor der ersten Kette) -- der Treiber legte seinen Kanal dort nicht an
                        heim_dem_nutzer(self.ids)
                    if AKKU_EVCC_STELLWEG in EV:
                        env_e['EVCC_AKKU_LADEN'] = 'ja' if akku_laden_geprueft() else 'nein'   # ein neuer Test wechselt die Umgebung: der Dauerlauf startet damit neu
                    for sw_ in EV:
                        if sw_ == AKKU_EVCC_STELLWEG and sw_ in G['marker']:   # AKKU_EVCC_APP_V1: scharf im Dauerlauf
                            rc_e = self.akku_evcc_an(env_e, u_)
                            self.ae['halten'] = rc_e == 0
                            rec.setdefault('evcc', {})[sw_] = rc_e
                            if rc_e != 0:
                                rec['evcc_fehler'] = 'evcc: Hausakku: %s' % rc_e
                                rc = rc if rc != 0 else 1
                            continue
                        if sw_ == AKKU_EVCC_STELLWEG:   # nie zwei Treiber an einem evcc: erst der Dauerlauf zu Ende, dann der Schatten
                            self.akku_evcc_aus('kein Marker')
                        arg_e = ('--lauf', '--stellweg', sw_, '--einmal', '--rueckzug') + (('--scharf',) if ok_ev[sw_] and sw_ != AKKU_EVCC_STELLWEG else ())
                        rc_e, d_e = self.skript(EVCC_WAERME_SKRIPT, GERAETE_ZEIT_S, EVCC_WAERME_LOG, 'a', (), arg_e, env=env_e)
                        dauer = (dauer or 0.0) + (d_e or 0.0)
                        rec.setdefault('evcc', {})[sw_] = rc_e if isinstance(rc_e, int) else str(rc_e)
                        if rc == 0 and rc_e != 0:
                            rc = rc_e
            self.ge['laeufe'] += 1
            rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer,
                       fehler=None if rc == 0 else ('gestoppt' if rc == 'gestoppt' else 'Zeitlimit %d s' % GERAETE_ZEIT_S if not isinstance(rc, int) else 'rc %s' % rc))
            if rec.get('evcc_fehler'):   # ZP 5
                rec['fehler'] = rec['evcc_fehler']
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein; fail-safe: Marker weg
            if nur is None:   # GLEICH_V1: ein Fehler dazwischen nimmt den anderen Geraeten nichts weg
                self.geraete_raeumen('Fehler %s' % type(x).__name__)
            rec['fehler'] = '%s: %s' % (type(x).__name__, str(x)[:120])
        finally:
            if geschrieben:
                scharf_datei_weg()   # das Schreibtor ist nur offen, solange der Treiber laeuft
            if nur is None:
                self.ge['lauf'] = rec
            else:   # GLEICH_V1: eine eigene Auskunft, die ueber den Lauf der Minute bleibt
                self.gl['lauf'] = rec
            self.kette_sperre.release()
            self.stellen_auskunft()

    # ---- GRUPPE_GEN24_V1 (APP_START_V9): die Gen24-Gruppe in der App -- je Lauf frisch (a)-(d) je Stellweg, sonst nichts scharf
    def gruppe_braucht_tor(self):
        """GRUPPE_GEN24_V1: ist am eigenen Standort ein Stellweg der Gruppe eingerichtet (dann bleibt das Schreibtor an)? Wirft nie."""
        if not GRUPPE:
            return False
        try:
            ad = os.path.join(DATA, 'anlage')
            d = json.load(open(os.path.join(ad, 'anlage.json'), encoding='utf-8'))
            k = json.load(open(os.path.join(ad, 'katalog.json'), encoding='utf-8'))
            return isinstance(d, dict) and isinstance(k, dict) and t4_art(d) == 'eigen' and bool(t4_gruppe(d, k))
        except Exception:   # noqa: BLE001
            return False

    def gen24_verschlossen(self):
        """GRUPPE_GEN24_V1: -> Grund oder None. Die Skripte laufen unter dem Nutzer, und die Probe als er fand gen24.json verschlossen."""
        if not self.ids:
            return 'die Skripte laufen nicht unter eigenem Nutzer -- das Gen24-Passwort waere fuer sie lesbar'
        if _GEN24_PROBE[0] != 'PermissionError':
            return 'gen24.json im Konfigurationsordner ist fuer %s nicht verschlossen (%s) -- Rechte dort 0600 setzen, App neu starten' % (
                NUTZER_NAME, _GEN24_PROBE[0] or 'nicht geprueft')
        return None

    def flock_pruefen(self):
        """GRUPPE_GEN24_V1: flock(1) mit -w im Abbild (busybox kennt -w nicht; deckel_manager und die Polls brauchen es). Einmal gemessen."""
        if self.flock_ok is None:
            self.flock_ok = flock_probe()
        return self.flock_ok

    def gruppe_lage(self):
        """GRUPPE_GEN24_V1: (a)-(d) je Stellweg der Gruppe und die gemeinsamen Wege -> {stellwege: {s: {eingerichtet, scharf, gesperrt, grund}},
        rechner, grund}. Ohne eingerichteten Stellweg keine Netzanfrage. Wirft nie."""
        G = {'stellwege': {s_: {'eingerichtet': False, 'scharf': False, 'gesperrt': False, 'grund': None} for s_ in GRUPPE_KENNT},
             'rechner': None, 'grund': None, 'um': jetzt_iso()}
        try:
            ad = os.path.join(DATA, 'anlage')
            for s_ in GRUPPE_KENNT:
                ok_, g_ = lage_eingerichtet_sw(ad, s_)
                G['stellwege'][s_].update(eingerichtet=ok_, grund=g_)
            ein = [s_ for s_ in GRUPPE_KENNT if G['stellwege'][s_]['eingerichtet']]
            if not ein:
                G['grund'] = 'kein Stellweg der Gruppe in der App eingerichtet'
                return G
            gemeinsam = []
            g_ = self.gen24_verschlossen()
            if g_:
                gemeinsam.append(g_)
            ok_r, info_r = lage_rechner_gruppe(self.host, self.port)   # (d) fuer die ganze Gruppe
            G['rechner'] = info_r
            if not ok_r:
                gemeinsam.append('Rechner: %s' % info_r.get('grund'))
            fehlt = gruppe_code_fehlt()
            if fehlt or self.stuetze.get('fehler'):
                gemeinsam.append('Stuetze ohne Code der Gruppe (%s) oder Abgleich mit Fehler' % (', '.join(fehlt[:3]) or '-'))
            if self.tor_zustand() is None:
                gemeinsam.append('Lesetor lebt nicht')
            if not self.st_tor_wache():
                gemeinsam.append('Schreibtor lebt nicht')
            elif not self.gen24.get('an'):
                gemeinsam.append('Schreibtor ohne Gen24-Ziel: %s' % self.gen24.get('grund'))
            for s_ in ein:
                gr_ = list(gemeinsam)
                ok_c, g_c, sp_ = lage_motor_sw(DATA, s_)
                if not ok_c:
                    gr_.append(g_c)
                if s_ == 'ladeziel' and not self.flock_pruefen():
                    gr_.append('flock ohne -w im Abbild (deckel_manager braucht flock -w)')
                if s_ == 'hausakku' and uebernahme_fertig() and not original_da():   # Save-once: nach der Uebernahme nie ohne die Sicherung
                    gr_.append('keine Sicherung %s im Kettenheim (Save-once)' % GRUPPE_ORIGINAL)
                G['stellwege'][s_].update(scharf=not gr_, gesperrt=bool(sp_) and not ok_c, grund='; '.join(gr_)[:300] if gr_ else None)
        except Exception as x:   # noqa: BLE001 -- fail-safe: nicht scharf
            for s_ in GRUPPE_KENNT:
                G['stellwege'][s_].update(scharf=False, grund='Lage nicht bestimmbar (%s)' % type(x).__name__)
        return G

    def gruppe_freigaben(self, scharf, anlegen=True):
        """GRUPPE_GEN24_V1: die abgeleiteten Freigaben jedes scharfen Stellwegs der Gruppe an (nur mit anlegen), die aller anderen weg -> Namen, die
        nicht weg gingen."""
        bleibt = []
        geraete_ = geraete_merker() if GERAETE_TREIBER else set()   # MARKER_GETEILT_V1 (Paket 44): stellt der Geraete-Treiber den Hausakku (Steller ha_profil), gehoert der
        for s_ in GRUPPE_KENNT:                                     # Marker ihm -- vorher nahm ihn die Gruppe jede Minute gleich wieder weg (Anzeige und Not-Aus-Liste ohne Akku)
            for rel in GRUPPE_ABGELEITET[s_]:
                if s_ not in scharf and rel in geraete_:
                    continue
                if s_ in scharf and not (rel == NETZLADEN_REL and not netzladen_erklaert()):   # NETZLADEN_BEDINGT_V1: sonst weg wie nicht scharf
                    if not anlegen:
                        continue
                    os.close(_heim_datei_fd(rel, os.O_WRONLY | os.O_CREAT, anlegen=True))
                else:
                    bleibt += [x for x in stellen_reste_raeumen((rel,)) if x != 'schreibtor/scharf.json']
        if scharf and anlegen and self.ids:
            heim_dem_nutzer(self.ids)
        return bleibt

    def gruppe_uebernahme(self):
        """GRUPPE_GEN24_V1: die Zustaende der Gruppe (GRUPPE_ZUSTAENDE) EINMAL aus der Stuetze ins Kettenheim, beim ersten scharfen Lauf; danach
        nie wieder (GRUPPE_UEBERNAHME, ausserhalb des Kettenheims). -> None (erledigt) oder Grund (dann kein Lauf). Wirft nie."""
        try:
            with open(GRUPPE_UEBERNAHME, encoding='ascii') as f:
                u_ = json.loads(f.read(65536))
            if isinstance(u_, dict) and u_.get('fassung') == 'GRUPPE_UEBERNAHME_V1' and u_.get('fertig') is True:
                return None
            return 'gruppe_uebernahme.json fremd -- keine zweite Uebernahme, kein Lauf'
        except FileNotFoundError:
            pass
        except (OSError, ValueError, UnicodeDecodeError) as x:
            return 'gruppe_uebernahme.json unlesbar (%s) -- keine zweite Uebernahme, kein Lauf' % type(x).__name__
        if self.host is None:   # OHNE_RECHNER_V1: ohne Rechner keine erste Uebernahme (fail-safe: kein scharfer Lauf der Gruppe)
            return 'Uebernahme: ohne Rechner (Option stuetze_von leer) keine Zustaende der Gruppe -- einmal mit stuetze_von uebernehmen; kein Lauf'
        try:
            frist = time.time() + STUETZE_ABGLEICH_S
            ip = adresse_pruefen(self.host)
            basis_url = 'http://%s:%d/api/v1/stuetze' % (_env_json('ES_VERBINDE').get(ip, ip), self.port)
            _st, _k, b = _hole(basis_url, STUETZE_LISTE_MAX, frist)
            d = json.loads(b.decode('utf-8'))
            if not isinstance(d, dict) or d.get('schnittstelle') != 1 or d.get('fassung') != 'STUETZE_V1' or not isinstance(d.get('dateien'), list):
                return 'Uebernahme: Stuetze nicht STUETZE_V1 -- kein Lauf'
            E = {e['pfad']: e for e in d['dateien'] if isinstance(e, dict) and isinstance(e.get('pfad'), str)}
            fehlen = [r for r in GRUPPE_ZUSTAENDE if r not in E]
            if fehlen:
                return 'Uebernahme: die Stuetze nennt %s nicht (stuetze_bilden V4 auf dem Rechner) -- kein Lauf' % ', '.join(fehlen)
            basis_echt = any(p_.startswith('basis/') and e_.get('art') == 'code' for p_, e_ in E.items())
            md5s = {}
            for rel in GRUPPE_ZUSTAENDE:
                e = E[rel]
                n = e.get('bytes')
                if pfad_pruefen(rel) or isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= STUETZE_DATEI_MAX \
                        or not isinstance(e.get('md5'), str) or not re.fullmatch(r'[0-9a-f]{32}', e['md5']):
                    return 'Uebernahme: Eintrag %s unzulaessig -- kein Lauf' % rel
                _st, kopf, b = _hole(basis_url + '/datei?' + urllib.parse.urlencode({'pfad': rel}), STUETZE_DATEI_MAX, frist)
                m = hashlib.md5(b).hexdigest()
                if m != e['md5'] or len(b) != n or kopf.get('x-stuetze-md5', m) != m:
                    return 'Uebernahme: md5 oder Groesse von %s falsch -- kein Lauf' % rel
                mt = e.get('mtime')
                _schreiben(rel, b, basis_echt, mt if isinstance(mt, (int, float)) and not isinstance(mt, bool) and 0 <= mt < 4102444800 else None)
                md5s[rel] = m
            if self.ids:
                heim_dem_nutzer(self.ids)
            _atomar_json(GRUPPE_UEBERNAHME, {'fassung': 'GRUPPE_UEBERNAHME_V1', 'fertig': True, 'um': jetzt_iso(), 'von': '%s:%d' % (self.host, self.port),
                                             'dateien': md5s})
            self.melde('gruppe_uebernahme', 'STELLEN Gruppe: %d Zustaende einmal vom Rechner uebernommen (%s)' % (len(md5s), ', '.join(sorted(md5s))), immer=True)
            return None
        except urllib.error.HTTPError as x:
            return 'Uebernahme: Stuetze HTTP %s -- kein Lauf' % x.code
        except Exception as x:   # noqa: BLE001
            return 'Uebernahme gescheitert (%s) -- kein Lauf' % (str(x)[:120] if isinstance(x, SchattenFehler) else type(x).__name__)

    def gruppe_minute(self, lt):
        """GRUPPE_GEN24_V1: die Laeufe der Gruppe, die in dieser Minute faellig sind (gruppe_faellig); ohne eingerichteten Stellweg eine Lage je Minute."""
        if not self.gruppe_braucht_tor():   # ZP S5: ohne eingerichtete Gruppe nie auf die Sperre warten -- eine Lage ohne Netz, Reste nur, wenn frei
            self.gr['lage'] = self.gruppe_lage()
            if self.kette_sperre.acquire(blocking=False):
                try:
                    self.gruppe_freigaben([], anlegen=False)
                finally:
                    self.kette_sperre.release()
            self.stellen_auskunft()
            return
        for job in gruppe_faellig(lt):
            if self.stopp.is_set():
                return
            self.gruppe_lauf(job, 'Takt %02d:%02d' % (lt.tm_hour, lt.tm_min))
            if not any(e_.get('eingerichtet') for e_ in (((self.gr.get('lage') or {}).get('stellwege')) or {}).values()):
                return

    def gruppe_lauf(self, job, warum='Takt'):
        """GRUPPE_GEN24_V1: ein Lauf der Gruppe (GRUPPE_JOBS) -- nur unter der Sperre, nur wenn die frische Lage die noetigen Stellwege scharf nennt."""
        skript, braucht, argumente, zeit, logrel, mit_flock, mit_mqtt = GRUPPE_JOBS[job]
        rec = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0, 'fehler': None, 'stellwege': []}
        if not self.kette_sperre.acquire(timeout=MANAGER_WARTE_S):
            self.gr['ausgelassen'] += 1
            rec['fehler'] = 'ausgelassen: ein anderes Skript lief laenger als %d s' % MANAGER_WARTE_S
            self.gr['laeufe'][job] = rec
            if not self.stellt:   # ZP S2: nie die scharf-Datei eines laufenden Laufs (byd nach der Kette laeuft im Ketten-Faden)
                scharf_datei_weg()
            self.stellen_auskunft()
            return
        try:
            G = self.gruppe_lage()
            self.gr['lage'] = G
            scharf = [s_ for s_ in GRUPPE_KENNT if G['stellwege'][s_]['scharf']]
            self.gruppe_freigaben(scharf, anlegen=False)   # wer nicht scharf ist, verliert seine Freigaben sofort (angelegt wird erst vor dem Start)
            ein = [s_ for s_ in GRUPPE_KENNT if G['stellwege'][s_]['eingerichtet']]
            if not ein:
                rec['fehler'] = 'nicht scharf: %s' % G.get('grund')
                return
            noetig = scharf if braucht == 'gruppe' else list(braucht)
            if not noetig or not all(s_ in scharf for s_ in noetig):
                rec['fehler'] = 'nicht scharf: %s' % '; '.join('%s: %s' % (s_, G['stellwege'][s_]['grund'] or 'nicht eingerichtet')
                                                              for s_ in (noetig or ein) if s_ not in scharf)[:300]
                self.melde('gruppe_' + job, 'STELLEN Gruppe %s nicht scharf: %s' % (job, rec['fehler']))
                return
            g_ = self.gruppe_uebernahme()
            self.gr['uebernahme'] = g_ or 'fertig'
            if g_:
                self.gruppe_freigaben([])
                for s_ in noetig:   # ZP S1: die Auskunft sagt es je Stellweg, nicht nur im Lauf
                    G['stellwege'][s_].update(scharf=False, grund=g_[:300])
                rec['fehler'] = g_
                self.melde('gruppe_' + job, 'STELLEN Gruppe %s: %s' % (job, g_))
                return
            if 'hausakku' in noetig:   # Save-once: byd_manager legte die Sicherung sonst frisch an (dann waere der gestellte Stand das Original)
                if not original_da():
                    self.gruppe_freigaben([])
                    rec['fehler'] = 'keine Sicherung %s im Kettenheim (Save-once) -- kein Lauf' % GRUPPE_ORIGINAL
                    G['stellwege']['hausakku'].update(scharf=False, grund=rec['fehler'])   # ZP S1
                    return
            if mit_flock and not self.flock_pruefen():
                rec['fehler'] = 'flock ohne -w im Abbild -- kein Lauf'
                return
            env = skript_umgebung(self.tz, self.ids)
            env.pop('ES_SCHATTEN', None)   # die Gruppe stellt -- kein Schatten
            env['SCHREIB_URL'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT   # basis/ha.py SCHREIB_URL_HA_V1: Dienste nur ueber das Schreibtor
            env['GEN24_TOR'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT     # basis/gen24.py GEN24_TOR_V1: der Gen24 nur ueber das Schreibtor
            if mit_mqtt:
                menv, mg = self.stellen_mqtt()
                env.update(menv)   # GRUPPE_GEN24_V1: MQTT_* nur fuer die Manager (Sperre K: nie die Zulieferer)
                rec['mqtt'] = {'an': bool(menv), 'grund': mg}
            gr_ = []   # (c) und (d) unmittelbar vor dem Start (wie ZP_V1 bei d2)
            for s_ in noetig:
                ok_c, g_c, _sp = lage_motor_sw(DATA, s_)
                if not ok_c:
                    gr_.append(g_c)
            if not gr_:
                ok_d, info_d = lage_rechner_gruppe(self.host, self.port)
                if not ok_d:
                    gr_.append('Rechner: %s' % info_d.get('grund'))
            t_pruef = time.time()
            if gr_:
                for s_ in noetig:
                    G['stellwege'][s_].update(scharf=False, grund=('letzte Pruefung vor dem Start: %s' % '; '.join(gr_))[:300])
                self.gruppe_freigaben([])
                rec['fehler'] = 'letzte Pruefung vor dem Start: %s' % '; '.join(gr_)[:200]
                return
            try:
                self.gruppe_freigaben(scharf)
                scharf_datei_schreiben('Gruppe %s' % job, stellwege=noetig, bis_s=zeit + GRUPPE_BIS_PLUS_S)
            except Exception as x:   # noqa: BLE001
                self.gruppe_freigaben([])
                scharf_datei_weg()
                rec['fehler'] = 'Freigaben nicht angelegt (%s)' % type(x).__name__
                return
            rec['stellwege'] = list(noetig)
            rec['fenster_s'] = round(time.time() - t_pruef, 3)
            self.melde('gruppe_scharf', 'STELLEN Gruppe scharf (%s): die App stellt den Gen24 ueber das Schreibtor' % ', '.join(scharf))
            vor = ['flock', '-w', '120', os.path.join(KETTE, 'gen24.lock')] if mit_flock else []
            try:
                self.stellt = True   # ZP S2
                self.gr['laeuft'] = {'lauf': job, 'skript': skript, 'seit': jetzt_iso(), 'zeitlimit_s': zeit, 'stellwege': list(noetig)}   # LAEUFT_V1
                self.stellen_auskunft()
                rc, dauer = self.skript(skript, zeit, logrel, 'a', (), argumente, env=env, vor=vor)
            finally:
                self.stellt = False
                self.gr['laeuft'] = None
                scharf_datei_weg()   # das Schreibtor ist nur offen, solange das Skript laeuft
            rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer,
                       fehler=None if rc == 0 else ('gestoppt' if rc == 'gestoppt' else 'Zeitlimit %d s' % zeit if not isinstance(rc, int) else 'rc %s' % rc))
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein; fail-safe
            scharf_datei_weg()
            try:
                self.gruppe_freigaben([])
            except Exception:   # noqa: BLE001
                stellen_reste_raeumen(tuple(r for s_ in GRUPPE_KENNT for r in GRUPPE_ABGELEITET[s_]))
            rec['fehler'] = '%s: %s' % (type(x).__name__, str(x)[:120])
        finally:
            self.gr['laeufe'][job] = rec
            if GERAETE_APP and job == 'poll_config':   # GERAETE_APP_V1: die Feldnamen fuer den Selbsttest des Motors (oder die Kopie weg)
                try:
                    t_ = felder_ablegen(rec.get('rc') == 0 and bool(rec.get('stellwege')))
                    if t_:
                        self.melde('geraete_felder', 'GERAETE ' + t_)
                except Exception as x:   # noqa: BLE001
                    self.melde('geraete_felder', 'GERAETE Gen24-Felder: %s' % type(x).__name__)
            self.kette_sperre.release()
            self.stellen_auskunft()

    def gruppe_auskunft(self, d, t_):
        """GRUPPE_GEN24_V1: die Stellwege der Gruppe in der Auskunft APP_STELLWEGE_V1 (Felder wie d2) und 'gruppe'. Nie ein Passwort."""
        G = self.gr.get('lage') or {}
        R = (G.get('rechner') or {})
        for s_, jobs in (('hausakku', ('byd', 'wecker')), ('ladeziel', ('deckel',))):
            E = (G.get('stellwege') or {}).get(s_) or {}
            try:
                k_ = json.loads(_heim_lesen('treiber/%s/kanal.json' % s_)[:65536].decode('utf-8'))
            except Exception:   # noqa: BLE001
                k_ = None
            m_ = [dict(self.gr['laeufe'][j_], lauf=j_) for j_ in jobs if j_ in self.gr['laeufe']]
            d['stellwege'][s_] = {'eingerichtet': bool(E.get('eingerichtet')), 'scharf': bool(E.get('scharf')),
                                  'gesperrt': bool(E.get('gesperrt')) and not E.get('scharf'), 'grund': E.get('grund'), 'gesperrt_seit': gesperrt_seit(DATA, s_) if E.get('gesperrt') else None,
                                  'rechner': (R.get('stellwege') or {}).get(s_), 'kanal': k_ if isinstance(k_, dict) else None,
                                  'manager': dict(max(m_, key=lambda x: x.get('letzt') or ''), ausgelassen=self.gr['ausgelassen']) if m_ else None,
                                  'schreibtor': t_ if isinstance(t_, dict) else None}
        try:
            with open(GRUPPE_UEBERNAHME, encoding='ascii') as f:
                u_ = json.loads(f.read(65536))
            u_ = {'fertig': u_.get('fertig') is True, 'um': u_.get('um'), 'dateien': sorted(u_.get('dateien') or {})} if isinstance(u_, dict) else None
        except Exception:   # noqa: BLE001
            u_ = None
        d['gruppe'] = {'fassung': 'GRUPPE_GEN24_V1', 'stellwege': list(GRUPPE_KENNT), 'gen24': dict(self.gen24), 'rechner': {'takte': R.get('takte'),
                       'grund': R.get('grund'), 'um': R.get('um')} if R else None, 'uebernahme': u_, 'uebernahme_grund': self.gr.get('uebernahme'),
                       'laeufe': self.gr['laeufe'], 'ausgelassen': self.gr['ausgelassen'], 'flock': self.flock_ok, 'lage_um': G.get('um'),
                       'laeuft': self.gr.get('laeuft'),   # LAEUFT_V1: der Lauf der Gruppe, der gerade laeuft (sonst null)
                       'anmeldeprobe': self.gen24_probe,   # ANMELDEPROBE_V1
                       'netzladen': {'abgeleitet': netzladen_grund() is None, 'grund': netzladen_grund(), 'regel': 'Baustein netzladen im Standort der App ist true'},   # NETZLADEN_BEDINGT_V1
                       'ruecksetzen': self.rs}   # RUECKSETZEN_V1

    # ---- KERN_SCHATTEN_V1 (APP_START_V10): modell, lernen, grundlast im Schatten -- eigenes Heim, kein MQTT, kein Schreibtor, HA nur ueber das Lesetor
    # ---- TEST_EIGEN_V1 (APP_START_V43, Paket 34): Stellweg-Tests von d2, hausakku und ladeziel in der App (Werkzeug werkzeug/stellweg_test.py)
    def test_eigen_kandidaten(self):
        """TEST_EIGEN_V1: die Stellwege, die die App gerade stellt (Lage des letzten Laufs scharf) -- nur sie testet sie selbst. Wirft nie."""
        try:
            k = []
            if STELLEN and (self.st.get('lage') or {}).get('scharf'):
                k.append(STELLWEG_APP)
            G = (self.gr.get('lage') or {}).get('stellwege') or {} if GRUPPE else {}
            k += [s_ for s_ in GRUPPE_KENNT if (G.get(s_) or {}).get('scharf')]
            return [s_ for s_ in k if s_ in TEST_EIGEN_FENSTER]
        except Exception:   # noqa: BLE001
            return []

    def test_eigen_minute(self, lt):
        """TEST_EIGEN_V1: je Minute (Faden des Stellers): hoechstens EIN faelliger Test (test_eigen_faellig), dann neue Berichte uebernehmen. Wirft nie."""
        try:
            jetzt = time.time()
            for sw in self.test_eigen_kandidaten():
                t_ = self.te.get(sw) or {}
                ok_, g_ = test_eigen_faellig(sw, lt, jetzt, t_.get('versuch'), test_eigen_best(sw, jetzt),
                                             TEST_EIGEN_FEHL_S if t_.get('ergebnis') == 'nicht bestanden' else TEST_EIGEN_ABSTAND_S)
                if ok_:
                    self.test_eigen_lauf(sw, g_)   # versuch setzt der Lauf erst, wenn das Werkzeug startet (Zweitpruefer 7)
                    return
        except Exception as x:   # noqa: BLE001
            self.melde('test_eigen', 'TEST Stellweg-Test der App: %s' % type(x).__name__)

    def test_eigen_lauf(self, sw, warum):
        """TEST_EIGEN_V1: ein Stellweg-Test von sw -- unter der Sperre (kein Manager laeuft zugleich; das Werkzeug haelt den Manager ueber
        treiber/<sw>/test.json still), nur wenn (a)-(d) wie vor einem Lauf gelten, mit derselben Umgebung wie der Manager (Lesetor, Schreibtor, beim
        Gen24 dessen Ziel) und der scharf-Datei NUR fuer sw, solange das Werkzeug laeuft. Danach die bestandenen Berichte nach /data. Wirft nie."""
        rec = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0, 'ergebnis': None, 'grund': None}
        if not self.kette_sperre.acquire(timeout=MANAGER_WARTE_S):
            rec['grund'] = 'ausgelassen: ein anderes Skript lief laenger als %d s' % MANAGER_WARTE_S
            self.te.setdefault(sw, {}).update(rec)
            return
        try:
            gr_ = []
            if sw == STELLWEG_APP:
                L = self.stellen_lage()
                if not L['scharf']:
                    gr_.append(L.get('grund') or 'd2 nicht scharf')
                ok_c, g_c, _sp = lage_motor(DATA)
                if ok_c:
                    ok_d, info_d = lage_rechner(self.host, self.port)
                    if not ok_d:
                        gr_.append('Rechner: %s' % (info_d or {}).get('grund'))
                elif g_c:
                    gr_.append(g_c)
            else:
                G = self.gruppe_lage()
                if not (G['stellwege'].get(sw) or {}).get('scharf'):
                    gr_.append((G['stellwege'].get(sw) or {}).get('grund') or '%s nicht scharf' % sw)
                elif not (((self.gr.get('lage') or {}).get('stellwege') or {}).get(sw) or {}).get('scharf'):   # Zweitpruefer 9: der letzte Lauf der Gruppe
                    gr_.append('%s im letzten Lauf der Gruppe nicht scharf' % sw)                               # (Uebernahme, Save-once) zaehlt mit
                else:
                    g_u = self.gruppe_uebernahme()
                    if g_u:
                        gr_.append(g_u)
                    elif sw == 'hausakku' and not original_da():
                        gr_.append('keine Sicherung %s im Kettenheim (Save-once)' % GRUPPE_ORIGINAL)
                    elif not self.flock_pruefen():
                        gr_.append('flock ohne -w im Abbild')
                ok_c, g_c, _sp = lage_motor_sw(DATA, sw)
                if not ok_c:
                    gr_.append(g_c)
                elif not gr_:
                    ok_d, info_d = lage_rechner_gruppe(self.host, port=self.port)   # Schluesselwort: der Ausdruck bleibt eindeutig fuer die Mutanten der Gruppe
                    if not ok_d:
                        gr_.append('Rechner: %s' % (info_d or {}).get('grund'))
            if not os.path.isfile(os.path.join(KETTE, TEST_EIGEN_SKRIPT + ".py")):
                gr_.append('%s.py fehlt im Kettenheim (Stuetze)' % TEST_EIGEN_SKRIPT)
            if gr_:
                rec['grund'] = ('kein Test: %s' % '; '.join(str(x) for x in gr_))[:300]
                return
            env = skript_umgebung(self.tz, self.ids)
            env.pop('ES_SCHATTEN', None)   # der Test stellt -- kein Schatten
            env['SCHREIB_URL'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT
            if sw in GRUPPE_KENNT:
                env['GEN24_TOR'] = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT
            try:
                os.close(_heim_ordner_fd(TEST_EIGEN_ORDNER_REL, anlegen=True))
                if self.ids:
                    heim_dem_nutzer(self.ids)   # der Test schreibt seinen Bericht ins Kettenheim
                self.melde('test_eigen', 'TEST Stellweg-Test %s beginnt (%s)' % (sw, warum), immer=True)
                scharf_datei_schreiben('Stellweg-Test %s' % sw, stellwege=[sw], bis_s=TEST_EIGEN_ZEIT_S + GRUPPE_BIS_PLUS_S)
            except Exception as x:   # noqa: BLE001
                scharf_datei_weg()
                rec['grund'] = 'scharf-Datei nicht angelegt (%s)' % type(x).__name__
                return
            try:
                self.stellt = True
                t0_ = time.time()
                rec['versuch'] = t0_
                self.tl = {'stellweg': sw, 'bis': datetime.datetime.fromtimestamp(t0_ + TEST_EIGEN_ZEIT_S).astimezone().isoformat(timespec='seconds')}   # TEST_LAEUFT_V1
                self.stellen_auskunft()   # vor dem Start: waehrend des Tests schreibt dieser Faden keine Auskunft
                rc, dauer = self.skript(TEST_EIGEN_SKRIPT, TEST_EIGEN_ZEIT_S, 'einrichtung/stellweg_test_%s.log' % sw, 'a', (), ('--stellweg', sw, '--ausfuehren'), env=env)
            finally:
                self.stellt = False
                self.tl = None   # TEST_LAEUFT_V1
                scharf_datei_weg()   # das Schreibtor ist nur offen, solange das Werkzeug laeuft
            n = test_eigen_holen(sw, seit=t0_ - 2) if rc == 0 else 0   # Zweitpruefer 3: nur Berichte dieses Laufs, nur bei rc 0
            kt_ = test_eigen_kein_test(sw) if rc != 0 else None   # KEIN TEST ist kein Fehlschlag
            rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer, neu=n,
                       ergebnis='bestanden' if (rc == 0 and n) else ('kein Test' if kt_ is not None else 'nicht bestanden'),
                       grund=None if (rc == 0 and n) else ('kein Test: %s' % kt_ if kt_ is not None else ('rc %s' % rc if rc != 0 else 'kein neuer bestandener Bericht')))
            if rec['ergebnis'] == 'nicht bestanden':
                rec['schlecht'] = time.time()   # bleibt stehen, auch wenn der naechste Versuch 'kein Test' ist
            self.melde('test_eigen', 'TEST Stellweg-Test %s: %s (rc %s, %.0f s)' % (sw, rec['ergebnis'], rc, dauer or 0.0), immer=True)
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein
            scharf_datei_weg()
            rec['grund'] = '%s: %s' % (type(x).__name__, str(x)[:120])
        finally:
            try:
                self.te.setdefault(sw, {}).update(rec)
            finally:
                self.kette_sperre.release()   # Zweitpruefer 8: die Sperre geht in jedem Fall frei
            self.stellen_auskunft()

    def kern_start(self):
        """beim Start des Schattens, vor dem Lesetor (kein Skript laeuft): Kernheim anlegen, das Kern-Paket einmal einlesen. Wirft nie."""
        try:
            self.kern['heim'] = kern_heim(self.ids)
            if self.kern['heim']:
                self.melde('kern_heim', 'KERN %s' % self.kern['heim'], immer=True)
            else:
                P = kern_einlesen(self.ids, rechner=self.host is not None or rechner_adresse() is not None)   # LERNT_SELBST_V1
                self.kern['paket'] = P
                self.melde('kern_paket', ('KERN lernt an diesem Standort von selbst (kein Kern-Paket, nichts uebernommen)%s' % ', begonnen' if P.get('neu') else ' -- ' + P['hinweis'] if P.get('hinweis') else '') if P.get('eigen')
                           else 'KERN Paket %s' % ('%s: kennung %s, %d Mitschnitt-Dateien vorgefuellt, %d Saat-Dateien' % (
                    'eingelesen' if P.get('neu') else 'schon eingelesen', P.get('kennung'), P.get('n_mitschnitt') or 0, P.get('n_saat') or 0)
                    if P['fertig'] else P['grund']), immer=True)
        except Exception as x:   # noqa: BLE001
            self.kern['heim'] = 'Kern-Start gescheitert (%s) -- kein Lauf' % type(x).__name__
            log('KERN %s' % self.kern['heim'])
        self.kern_auskunft()

    def kern_umgebung(self):
        """Umgebung der Kern-Skripte: wie die der Kette (Lesetor, ES_SCHATTEN=1, kein MQTT_*, kein SCHREIB_URL), aber HOME und TMPDIR im Kernheim --
        was der Kern unter ~ schreibt, liegt nie dort, wo der Planer liest."""
        env = skript_umgebung(self.tz, self.ids)
        k = os.path.join(KETTE, KERN_REL)
        env.update(HOME=k, TMPDIR=os.path.join(k, 'tmp'))
        return env

    def kern_lage(self, job):
        """-> None (der Lauf darf starten) oder der Grund, warum nicht. Frisch je Lauf."""
        if self.gesperrt:
            return self.gesperrt
        if self.kern.get('gesperrt'):
            return self.kern['gesperrt']
        if self.kern.get('heim'):
            self.kern['heim'] = kern_heim(self.ids)
            if self.kern['heim']:
                return self.kern['heim']
        if KERN_MB[0] > KERN_MAX_MB:   # KERN_GRENZE_V1: nur der Kern ruht, die Kette laeuft weiter
            return 'Kernheim %.0f MB > %d MB -- der Kern laeuft nicht (ruecksetzen.json mit kern_paket raeumt es)' % (KERN_MB[0], KERN_MAX_MB)
        if self.stuetze.get('stand') is None or self.stuetze.get('fehler'):
            return 'Stuetze: %s -- der Kern laeuft erst nach einem Abgleich ohne Fehler' % (self.stuetze.get('fehler') or 'noch kein Abgleich')
        fehlt = []
        for rel in KERN_CODE:
            try:
                os.close(_heim_datei_fd(rel))
            except (OSError, SchattenFehler):
                fehlt.append(rel)
        if fehlt:
            return 'die Stuetze liefert %s nicht (stuetze_bilden V6 auf dem Rechner) -- der Kern laeuft nicht' % ', '.join(fehlt)
        if self.tor_zustand() is None:
            return 'Lesetor antwortet nicht -- kein Lauf'
        if job != 'grundlast':
            P = self.kern.get('paket') or {}
            if not P.get('fertig'):
                return P.get('grund') or 'Kern-Paket nicht eingelesen -- modell und lernen laufen nicht'
            g = kern_mitschnitt_lesbar(self.ids)
            if g:
                return g
        return None

    def kern_ablage_raeumen(self):
        """Der Kern legt am Lesetor ab (modell.py POSTet seinen Sensor). Eine Ablage waere ein Overlay fuer eine Entity, die der Rechner schreibt
        (Sperre K) -- und waermefelder laese sie. Darum nach JEDEM Tageslauf unter der Sperre: jede Ablage-Datei, die seit dem Merker neu oder
        anders ist, weg; Lesetor neu; die Auskunft darf keine davon mehr im Overlay zeigen. Der Merker (KERN_MERKER) bleibt bis dahin liegen --
        nach einem Absturz raeumt der naechste Lauf (auch jeder Lauf der Kette, vor seinem Start). -> Zahl der entfernten; wirft SchattenFehler."""
        try:
            with open(KERN_MERKER, encoding='ascii') as f:
                v = json.loads(f.read(4 * 1048576))
            vorher = {k: tuple(w) for k, w in v['ablage'].items()}
        except FileNotFoundError:
            return 0
        except Exception:   # noqa: BLE001 -- ein kaputter Merker: alles in der Ablage gilt als neu? Nein: dann liefe die Kette ohne ihre Zulieferer-Ablagen.
            raise SchattenFehler('Merker der Kern-Ablage unlesbar -- kein Lauf, bis %s entfernt oder lesbar ist' % os.path.basename(KERN_MERKER))
        neu = sorted(x for x, w in ablage_stand().items() if vorher.get(x) != w)
        eids = {x[:-5] for x in neu}
        for x in neu:
            try:
                os.remove(os.path.join(LT_ABLAGE, x))
            except OSError as e_:
                raise SchattenFehler('Ablage des Kerns nicht entfernt (%s) -- kein Lauf mit ihr' % type(e_).__name__)
        if neu:
            z = self.tor_neu()
            if z is None:
                raise SchattenFehler(self.tor_startfehler or 'Lesetor nach dem Entfernen der Kern-Ablage nicht wieder da -- kein Lauf ohne Tor')
            if self.ov_eids(z) & eids:
                raise SchattenFehler('Lesetor zeigt nach dem Neustart noch eine Ablage des Kerns im Overlay -- kein Lauf')
        os.remove(KERN_MERKER)
        return len(neu)

    def kern_ablage_pflicht(self):
        """vor jedem Lauf der Kette: liegt noch ein Merker (Absturz mitten in einem Tageslauf des Kerns), erst raeumen; wirft SchattenFehler."""
        if os.path.lexists(KERN_MERKER):
            n = self.kern_ablage_raeumen()
            log('KERN Rest eines abgebrochenen Laufs: %d Ablage(n) des Kerns entfernt' % n)

    def kern_kopien(self):
        """die Ergebnisse des Kerns als Kopie nach /data/<Name>.json (Auskunft des Lesetors) -- gelesen ohne einem Verweis zu folgen, nur JSON-Objekte
        bis KERN_KOPIE_MAX. -> {Name: {bytes, md5} | None}"""
        out = {}
        for name, rel in KERN_KOPIEN:
            ziel = os.path.join(DATA, name + '.json')
            try:
                fd = _heim_datei_fd(rel)
                with os.fdopen(fd, 'rb') as f:
                    b = f.read(KERN_KOPIE_MAX + 1)
                if len(b) > KERN_KOPIE_MAX or not isinstance(json.loads(b.decode('utf-8')), dict):
                    raise ValueError('kein JSON-Objekt')
                m_ = hashlib.md5(b).hexdigest()
                if (self.kern.get('kopien') or {}).get(name) != {'bytes': len(b), 'md5': m_} or not os.path.isfile(ziel):   # nur bei neuem Inhalt schreiben
                    with open(ziel + '.neu', 'wb') as f:
                        f.write(b)
                    os.replace(ziel + '.neu', ziel)
                out[name] = {'bytes': len(b), 'md5': m_}
            except Exception:   # noqa: BLE001 -- fehlt die Quelle (noch kein Lauf) oder ist sie kaputt: keine alte Kopie als Wahrheit
                try:
                    os.remove(ziel)
                except OSError:
                    pass
                out[name] = None
        return out

    def kern_auskunft(self):
        """/data/kern_status.json (KERN_STATUS_V1) atomar. Wirft nie."""
        try:
            K = self.kern
            _atomar_json(KERN_STATUS, {'fassung': 'KERN_STATUS_V1', 'stand': jetzt_iso(), 'app': VERSION, 'an': bool(KERN), 'heim': K.get('heim'),
                                       'gesperrt': K.get('gesperrt'), 'paket': K.get('paket'), 'mitschnitt': K.get('mitschnitt'),
                                       'laeufe': K['laeufe'], 'laeuft': K.get('laeuft'), 'ausgelassen': K['ausgelassen'], 'kopien': K.get('kopien'),
                                       'takte': {j: ('%02d:%02d' % KERN_JOBS[j][4] if KERN_JOBS[j][4] else 'jede Minute') for j in sorted(KERN_JOBS)},
                                       'ruecksetzen': self.rs})
        except Exception as x:   # noqa: BLE001
            self.melde('kern_auskunft', 'KERN Auskunft nicht geschrieben (%s)' % type(x).__name__)

    def kern_lauf(self, job, warum='Takt', zeit=None):
        """ein Lauf des Kerns unter der einen Sperre (nie neben einem Skript der Kette oder einem Steller). -> True, wenn das Skript gestartet ist.
        zeit (ZEITBUDGET_V1): das Zeitlimit dieses Laufs aus kern_budget -- nie mehr als das Zeitlimit des Jobs; None nur aus Proben."""
        skript, argumente, zeit_job, logrel, um = KERN_JOBS[job]
        zeit = zeit_job if zeit is None else max(1, min(zeit_job, int(zeit)))
        rec = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0, 'fehler': None}
        if not (self.kette_sperre.acquire(timeout=KERN_WARTE_S) if um else self.kette_sperre.acquire(blocking=False)):
            self.kern['ausgelassen'] += 1
            if um:   # grundlast: eine ausgelassene Minute ist nur gezaehlt (der letzte Lauf bleibt stehen)
                self.kern['laeufe'][job] = dict(rec, fehler='ausgelassen: ein anderes Skript haelt die Sperre -- naechste Minute')
                self.kern_auskunft()
            return False
        gestartet = False
        try:
            g = self.kern_lage(job)
            if g:
                rec['fehler'] = g[:300]
                self.melde('kern_' + job, 'KERN %s laeuft nicht: %s' % (job, g))
                return False
            aussen, ae_ = None, self.akku_evcc_lebt()
            if um:   # Tageslauf: Mitschnitt-Verweise, Merker der Ablage, Stand ausserhalb des Kernheims
                self.kern_ablage_raeumen()
                self.kern['mitschnitt'] = kern_mitschnitt(self.ids)
                _atomar_json(KERN_MERKER, {'fassung': 'KERN_ABLAGE_V1', 'um': jetzt_iso(), 'lauf': job, 'ablage': ablage_stand()})
                aussen = kern_aussen()
            vor_abl = None if um else ablage_stand()
            env, meldet = self.kern_umgebung(), False
            if job == 'modell':
                starts_ = kern_app_starts(os.path.join(DATA, 'anlage'))   # APP_START_LERN_V1
                if starts_:
                    env['ES_APP_STARTS'] = json.dumps(starts_)
                offen_ = kern_app_starts(os.path.join(DATA, 'anlage'), offen=True) if START_OHNE_ANTWORT else {}
                if offen_:
                    env['ES_APP_STARTS_OFFEN'] = json.dumps(offen_)
                stellt_ = kern_app_stellt()   # KOSTEN_V1
                if stellt_:
                    env['ES_APP_STELLT'] = json.dumps(stellt_)
                env['ES_APP_KOSTEN_TAGE'] = os.path.join(KETTE, 'modell', 'kosten_tage.csv')   # KOSTEN_JAHR_V1: die Kopie im Kettenheim; aus ihr holt ein neues Kernheim die alten Tage
                env['ES_APP_FAHRTEN'] = os.path.join(KETTE, 'verteiler', 'fahrten.json')   # LADEZIEL_KOSTEN_V1: der Verteiler merkt sich die Fahrten im Kettenheim; der Lernkern liest sie nur
            if MELDEN and STELLEN and LESER:   # KERN_MELDET_V1 (V12): der Kern meldet, wenn der Schreiber modell frei ist
                if job == 'grundlast':   # jede Minute: die Lage dieser Minute (leser_minute lief eben davor; Takte des Rechners hoechstens 60 s alt)
                    frei = (not self.le['modell']['hindernisse'] and 0 <= time.time() - float(self.le['modell'].get('lage_um') or 0.0) < GL_LAGE_S
                            and (self.host is None or 0 <= time.time() - float(self.le_rechner[0] or 0.0) < GL_TAKTE_S))
                else:   # Tageslauf: frisch unmittelbar vor dem Start (FRISCH_VOR_START_V1)
                    frei = self.melde_frei('modell', warum)
                if frei and job in ('modell', 'grundlast'):   # lernen schreibt nichts nach HA -- es rechnet wie im Schatten, seine Dateien gehen mit
                    env2 = self.meldet_umgebung(env, job == 'grundlast')
                    if env2 is None:
                        rec['fehler'] = 'MQTT: kein Zugang vom Supervisor -- %s rechnet im Schatten' % job
                    else:
                        env, meldet = env2, True
                rec['meldet'] = meldet
                frei_kern = frei
            else:
                frei_kern = False
            self.kern['laeuft'] = {'lauf': job, 'seit': rec['letzt'], 'zeitlimit_s': zeit}
            if um:
                self.kern_auskunft()
            gestartet = True
            if meldet and job == 'modell':
                schreiber_datei_schreiben('modell', zeit + LESER_BIS_PLUS_S)   # nur fuer die Dauer des Laufs und nur fuer modell
            tor_gl = meldet and env.get('ES_MELDEWEG') == 'tor'   # MELDEWEG_V1: grundlast ohne MQTT-Broker
            if tor_gl:
                schreiber_datei_schreiben('grundlast', zeit + LESER_BIS_PLUS_S)
            try:
                rc, dauer = self.skript(skript, zeit, logrel, 'a', (), argumente, env=env)
            finally:
                self.kern['laeuft'] = None
                if meldet and job == 'modell' or tor_gl:
                    schreiber_datei_weg()
            rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer,
                       fehler=None if rc == 0 else ('gestoppt' if rc == 'gestoppt' else 'Zeitlimit %d s' % zeit if not isinstance(rc, int) else 'rc %s' % rc))
            if um:
                rec['ablage_entfernt'] = self.kern_ablage_raeumen()
                nachher = kern_aussen()
                anders = sorted(k for k in set(aussen) | set(nachher) if aussen.get(k) != nachher.get(k))
                if ae_ or self.akku_evcc_lebt():   # KERN_AUSSEN_V3: der Dauerlauf des Hausakkus ueber evcc schreibt alle AKKU_EVCC_TAKT_S seinen Kanal, sein Marker bleibt geprueft
                    anders = [k for k in anders if not k.startswith('treiber/%s/' % AKKU_EVCC_STELLWEG) or k.endswith('/SCHARF_OK')]
                if anders:
                    self.kern['gesperrt'] = ('Lauf %s aenderte %d Datei(en) ausserhalb des Kernheims (%s) -- der Kern laeuft nicht mehr, bis die App '
                                             'neu startet' % (job, len(anders), ', '.join(anders[:3])))[:300]
                    rec['fehler'] = self.kern['gesperrt']
                    log('KERN %s' % self.kern['gesperrt'])
            elif ablage_stand() != vor_abl:   # grundlast legt im Schatten nie ab (SCHATTEN_DATEI_V1) -- tut es das doch: Kern aus, Ablage weg
                _atomar_json(KERN_MERKER, {'fassung': 'KERN_ABLAGE_V1', 'um': jetzt_iso(), 'lauf': job, 'ablage': vor_abl})
                rec['ablage_entfernt'] = self.kern_ablage_raeumen()
                self.kern['gesperrt'] = 'grundlast legte am Lesetor ab (grundlast.py aelter als V6?) -- der Kern laeuft nicht mehr, bis die App neu startet'
                rec['fehler'] = self.kern['gesperrt']
                log('KERN %s' % self.kern['gesperrt'])
            self.kern['kopien'] = self.kern_kopien()
            if rc == 0 and um and frei_kern:   # KERN_MELDET_V1: die Ergebnisse von modell und lernen dorthin, wo der Planer liest
                rec['uebergeben'] = self.kern_uebergeben(job)
            if rc == 0 and job == 'lernen' and MELDEN:   # KERN_ANZEIGE: der Lernzustand fuer die Anzeige (Motor der App), auch im Schatten
                self.kern_uebergeben(job, KERN_ANZEIGE)
            if job == 'modell' and meldet:   # der Lauf steht auch in der Auskunft der Schreiber
                self.leser_vermerk('modell', warum, rc, dauer, zeit)
            self.melde('kern_' + job, 'KERN %s: %s' % (job, 'rc 0' if rc == 0 else rec['fehler']))
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein
            rec['fehler'] = (str(x)[:200] if isinstance(x, SchattenFehler) else '%s: %s' % (type(x).__name__, str(x)[:120]))
            self.melde('kern_' + job, 'KERN %s: %s' % (job, rec['fehler']))
        finally:
            self.kern['laeufe'][job] = rec
            self.kette_sperre.release()
            bild = (rec['rc'], rec['fehler'])
            if um or bild != self.kern_bild[0] or time.time() - self.kern_bild[1] >= 300:   # grundlast: Status bei Aenderung, sonst alle 5 min
                if not um:
                    self.kern_bild = (bild, time.time())
                self.kern_auskunft()
        return gestartet

    def grundlast_vorab(self):
        """GRUNDLAST_ZUERST_V1 (23.12.2026): nach einem Start der App in Minute 5 bis 14 kommt der erste Abgleich erst mit der Kette in Minute 7. Bis dahin
        darf die Grundlast nicht rechnen, und ihr Sensor ist abgelaufen (expire_after 300 s) oder fehlt an einem neuen Haus noch: die Zeitreihe brach ab,
        der Plan kam 15 min spaeter. Darum rechnet und meldet die Grundlast hier einmal, nach dem Abgleich und vor der Zeitreihe -- nur, solange sie seit dem
        Start noch nie gemeldet hat und der Kern melden darf; im Alltag geschieht nichts. Laeuft unter der Sperre der Kette (RLock).
        -> True, wenn sie gelaufen ist. Wirft nie."""
        try:
            L = self.kern['laeufe'].get('grundlast') or {}
            if not (KERN and STELLEN and LESER and MELDEN) or (L.get('rc') == 0 and L.get('meldet')) or not self.melde_frei('modell', 'Kette'):
                return False
            if not self.kern_lauf('grundlast', 'vor der Kette', zeit=GL_VORAB_S):
                return False
            L = self.kern['laeufe'].get('grundlast') or {}
            if L.get('rc') == 0 and L.get('meldet'):
                self.grundlast_warten()
            return True
        except Exception as x:   # noqa: BLE001 -- die Kette laeuft weiter, die Zeitreihe nennt selbst, was ihr fehlt
            self.melde('gl_vorab', 'KERN grundlast vor der Kette: %s' % type(x).__name__)
            return False

    def grundlast_warten(self):
        """GRUNDLAST_ZUERST_V1: ueber den Broker braucht HA einen Augenblick, bis der Sensor steht -- hoechstens GL_DA_S warten. -> True, wenn er eine Zahl traegt."""
        eid, ende = self.leser_ziel_eids().get('haus.grundlast_kw'), time.monotonic() + GL_DA_S
        while eid and not self.stopp.is_set():
            try:
                rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), headers={'Authorization': 'Bearer lesetor'})
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    float(json.loads(r.read(1048576).decode('utf-8'))['state'])
                return True
            except (OSError, ValueError, KeyError, TypeError):
                pass
            if time.monotonic() >= ende:
                break
            self.stopp.wait(0.5)
        return False

    def lern_eilig(self):
        """LERN_AUSNAHME_V1: der letzte Lauf von modell kennt die Ausnahmen des Nutzers noch nicht (er nennt in parameter.json die mtime, die er gelesen hat:
        so faellt auch auf, was waehrend des Laufs kam) -> ihre mtime, sonst None. Je Stand hoechstens LERN_VERSUCHE Laeufe (kern_minute zaehlt). Wirft nie."""
        try:
            a = os.lstat(os.path.join(KETTE, LERN_AUSNAHMEN))
            if not stat.S_ISREG(a.st_mode) or (self.lern_versuch[0] == a.st_mtime_ns and self.lern_versuch[1] >= LERN_VERSUCHE):
                return None
            with open(os.path.join(KETTE, KERN_REL, 'modell', 'parameter.json'), encoding='utf-8') as f:
                return a.st_mtime_ns if json.load(f).get('ausnahmen_ns') != a.st_mtime_ns else None
        except (OSError, ValueError, AttributeError):
            return None   # keine Ausnahme oder noch nie gelernt: der Tageslauf reicht

    def kern_erster(self, lt=None):
        """LERNT_SELBST_V1: hat der Kern an einem Standort, der von selbst lernt, noch nie gerechnet? Dann laeuft modell im naechsten Slot statt erst um
        09:41 -- hoechstens KERN_ERSTER_VERSUCHE mal je Start der App, danach bleibt der Tageslauf. Nie im Fenster von lernen; startet er
        KERN_ERSTER_VERSUCHE mal gar nicht erst, versucht er es nur noch im ersten Viertel jeder Stunde. Wirft nie."""
        if lt is not None:
            um, ab = lt.tm_hour * 60 + lt.tm_min, KERN_JOBS['lernen'][4][0] * 60 + KERN_JOBS['lernen'][4][1]
            if ab <= um < ab + KERN_FENSTER_MIN or (self.kern['erster_nein'] >= KERN_ERSTER_VERSUCHE and lt.tm_min >= 15):
                return False
        return (LERNT_SELBST and (self.kern.get('paket') or {}).get('eigen') is True and self.kern['erster'] < KERN_ERSTER_VERSUCHE
                and not os.path.lexists(os.path.join(KETTE, KERN_REL, 'modell', 'parameter.json')))

    def mitapp_faellig(self, tag, jetzt):
        """MIT_APP_V1: einmal am Tag nach modell; bleiben Tage offen (mitapp.json 'offen'), auch auf den naechsten Plaetzen bis Mitternacht. Wirft nie."""
        n = self.mitapp[1] if self.mitapp[0] == tag else 0
        ab = KERN_JOBS['mitapp'][4][0] * 60 + KERN_JOBS['mitapp'][4][1]
        if not MITAPP or self.kern_sofort or self.stopp.is_set() or jetzt < ab:
            return False
        if n == 0:
            return True
        try:
            with os.fdopen(_heim_datei_fd(KERN_REL + '/' + MITAPP_REL), 'rb') as f:
                o = json.loads(f.read(KERN_UEBERGABE_MAX)).get('offen')
            return isinstance(o, int) and o > 0
        except Exception:   # noqa: BLE001 -- keine Datei, nichts offen
            return False

    def kern_minute(self, lt, nun=None):
        """KERN_SCHATTEN_V1: im Faden des Stellers, nach d2 und der Gruppe -- grundlast jede Minute; modell und lernen einmal je Tag ab ihrer
        Minute (nachgeholt im naechsten Slot bis KERN_FENSTER_MIN danach). ZEITBUDGET_V1: lt ist die Minute des Stellers, nun die ECHTE Uhr jetzt
        (d2 und die Gruppe liefen davor; None = time.localtime()) -- jeder Lauf bekommt sein Zeitlimit aus kern_budget(nun) oder faellt aus;
        ist die Minute des Stellers schon vorbei, laeuft nichts. Nach einem gestarteten Tageslauf in dieser Minute keine grundlast."""
        nun = time.localtime() if nun is None else nun
        if (nun.tm_hour, nun.tm_min) != (lt.tm_hour, lt.tm_min):
            self.kern['ausgelassen'] += 1
            return
        tag, jetzt = time.strftime('%Y%m%d', lt), lt.tm_hour * 60 + lt.tm_min
        tageslauf = False
        for job in ('modell', 'lernen'):
            ab = KERN_JOBS[job][4][0] * 60 + KERN_JOBS[job][4][1]
            nh_ = (MELDEN and job == 'modell' and bool(self.le['modell'].get('nachholen_jetzt')) and not self.le['modell']['hindernisse'])   # NACHHOLEN_V1 (V12)
            eil_ = self.lern_eilig() if MELDEN and job == 'modell' and not nh_ and not self.le['modell']['hindernisse'] else None   # LERN_AUSNAHME_V1
            erst_ = job == 'modell' and not nh_ and eil_ is None and self.kern_erster(lt)   # LERNT_SELBST_V1
            nh_ = nh_ or eil_ is not None or erst_
            if (self.kern_sofort or nh_ or ab <= jetzt < ab + KERN_FENSTER_MIN) and (nh_ or self.kern['tag'].get(job) != tag) and not self.stopp.is_set() \
                    and not tageslauf:
                z = KERN_JOBS[job][2] if self.kern_sofort else kern_budget(job, nun)   # ES_KERN_SOFORT (nur Proben): ohne Slot
                if z is None:
                    continue
                tageslauf = True   # ob gestartet oder nicht: in dieser Minute kein zweiter Tageslauf und keine grundlast mehr (die Zeit ist verplant)
                if eil_ is not None:
                    self.lern_versuch = (eil_, self.lern_versuch[1] + 1 if self.lern_versuch[0] == eil_ else 1)
                elif nh_ and not erst_:
                    self.le['modell']['nachholen_jetzt'] = False   # einmal (NACHHOLEN_ABSTAND_S gilt in leser_nachholen)
                if self.kern_lauf(job, ('Ausnahme beim Lernen' if eil_ is not None else 'erster Lauf' if erst_ else 'Nachholen' if nh_ else 'Takt %02d:%02d' % (lt.tm_hour, lt.tm_min)), zeit=z):
                    if erst_:
                        self.kern['erster'] += 1
                    elif not nh_:
                        self.kern['tag'][job] = tag
                elif erst_:
                    self.kern['erster_nein'] += 1
        if self.kern_sofort and all(self.kern['tag'].get(j_) == tag for j_ in ('modell', 'lernen')):
            self.kern_sofort = False   # ES_KERN_SOFORT (nur Proben): bis beide einmal gestartet sind
        if not tageslauf and self.mitapp_faellig(tag, jetzt):   # MIT_APP_V1
            z = kern_budget('mitapp', nun)
            if z is not None:
                tageslauf = True
                self.mitapp = (tag, self.mitapp[1] + 1 if self.mitapp[0] == tag else 1)
                self.kern_lauf('mitapp', 'Takt %02d:%02d' % (lt.tm_hour, lt.tm_min), zeit=z)
        if tageslauf or self.stopp.is_set():
            return
        z = kern_budget('grundlast', nun)
        if z is None:
            self.kern['ausgelassen'] += 1   # die Minute ist zu weit fortgeschritten (d2 oder die Gruppe liefen lange): grundlast faellt aus, nie der Steller
            return
        self.kern_lauf('grundlast', 'Takt %02d:%02d' % (lt.tm_hour, lt.tm_min), zeit=z)

    # ---- LESER_V1 (APP_START_V11): die Laeufe der Leser -- je Lauf frisch (a)-(d), Schreiber-Datei nur waehrend des Laufs und nur fuer ihn
    def leser_braucht_tor(self):
        """LESER_V1: ist ein Schreiber an (dann bleibt das Schreibtor an, auch ohne eingerichteten Stellweg)? Wirft nie."""
        if not LESER:
            return False
        try:
            return bool(schalter_lesen()[1]) or geraete_schalter()[0] or geraete_tor_noetig()   # GERAETE_TREIBER_V1: auch der Schreiber geraete braucht das Tor; RUECKZUG_V1: und jedes Geraet mit Steller ha_profil
        except Exception:   # noqa: BLE001
            return False

    def leser_rechner(self):
        """LESER_V1 (d): die Takte des Rechners -- hoechstens eine Abfrage je LESER_TAKTE_MERKEN_S fuer alle Schreiber -> (gelesen, info)."""
        t_, ok_, info_ = self.le_rechner
        if info_ is None or not 0 <= time.time() - t_ < LESER_TAKTE_MERKEN_S:
            ok_, info_ = lage_rechner_leser(self.host, self.port)
            self.le_rechner = (time.time(), ok_, info_)
        return ok_, info_

    def leser_ziel_eids(self):
        """LESER_V1: {Ziel: entity_id oder None} -- Rollen ueber basis.anlage im Kettenheim (wie rollen_eids, als der Nutzer), feste Namen direkt;
        einmal je Code der Stuetze. Nicht bestimmbar -> SchattenFehler (kein Lauf: eine alte Ablage koennte den echten Zustand verdecken)."""
        cm = self.stuetze.get('code_md5')
        if MERGE_APP:   # MERGE_APP_V1: auch je Stand von anlage.json
            cm = (cm, standort_stand())
        if self.le_eids[1] is None or self.le_eids[0] != cm:
            rollen = sorted({z_[1] for n_ in SCHREIBER_NAMEN for z_ in LESER_ZIELE[n_] if z_[0] == 'rolle'})
            try:
                r = subprocess.run([PY, '-B', '-c', _LESER_ROLLEN_CODE] + rollen, env=skript_umgebung(self.tz, self.ids), cwd=KETTE, capture_output=True,
                                   text=True, timeout=30, stdin=subprocess.DEVNULL, **nutzer_kw(self.ids))
                self.reste_beenden('dem Rollen-Aufruf der Leser')
                m = json.loads((r.stdout.strip().splitlines() or [''])[-1]) if r.returncode == 0 else None
            except Exception:   # noqa: BLE001
                m = None
            if not (isinstance(m, dict) and set(m) == set(rollen) and all(v_ is None or (isinstance(v_, str) and EID_ABLAGE.match(v_)) for v_ in m.values())):
                raise SchattenFehler('eids der Schreiber nicht bestimmbar (basis.anlage im Kettenheim) -- kein Lauf, eine alte Ablage koennte gelten')
            m.update({z_[1]: z_[1] for n_ in SCHREIBER_NAMEN for z_ in LESER_ZIELE[n_] if z_[0] == 'eid'})
            self.le_eids = (cm, m)
        m2 = dict(self.le_eids[1])
        m2.update({z_[1]: waechter_ziel(z_[1])[0] for n_ in SCHREIBER_NAMEN for z_ in LESER_ZIELE[n_] if z_[0] == 'wnamen'})   # V13: frisch aus der Tabelle
        return m2

    def leser_lage(self, name, an=None, wache=True):
        """LESER_V1 (3, 3a, 3b): (a)-(d) fuer einen Schreiber -> (hindernisse, gruende). schreibt == (hindernisse == []). Wirft nie.
        V13: wache False -- das Schreibtor nur fragen, nie starten (der Faden des Waechters; gestartet wird nur unter der einen Sperre)."""
        h, g = [], []

        def nein(wort, grund):
            if wort not in h:
                h.append(wort)
            g.append(str(grund)[:160])
        try:
            an = self.le_schalter[1] if an is None else an
            if self.gesperrt or self.stopp.is_set():
                nein('gesperrt', self.gesperrt or 'die App stoppt')
            try:
                with open(os.path.join(DATA, 'anlage', 'anlage.json'), encoding='utf-8') as f:
                    if t4_art(json.loads(f.read())) != 'eigen':
                        nein('gesperrt', 'Pruefstandort: dort schreibt nie ein Schreiber')
            except (OSError, ValueError) as x:
                nein('gesperrt', 'Standort der App nicht lesbar (%s)' % type(x).__name__)
            if name not in an:
                nein('schalter', self.le_schalter[2] or 'nicht an in %s' % SCHREIBER_KONFIG)
            if name == WAECHTER:   # WAECHTER_MELDET_APP_V1 (V13): eigener Weg -- Code der App, Ziel aus der Standort-Tabelle; weder Stuetze noch Kettenheim noch Lesetor
                self.waechter_lage(an, nein, wache)
                return h, g
            if self.stuetze.get('stand') is None or self.stuetze.get('fehler'):
                nein('stuetze', 'Stuetze: %s' % (self.stuetze.get('fehler') or 'noch kein Abgleich'))
            skript = MELDE_SKRIPT[name] if name in MELDE_SKRIPT else LESER_JOBS[name][0]   # V12: zeitstrahl, verteiler, modell sind keine LESER_JOBS
            if name in MELDE_TAKT_RE and not MELDEN:   # MELDEN_APP_V1: Rueckweg-Schalter -- Kette und Kern nur im Schatten
                nein('gesperrt', 'MELDEN aus (start.py) -- %s rechnet nur im Schatten' % name)
            if name in MELDE_MQTT:   # MELDEN_APP_V1: nie ein halber Weg; MELDEWEG_V1: MQTT oder Schreibtor, solange keiner feststeht, meldet keiner
                weg_, gw_ = self.melde_weg()
                if not weg_:
                    nein('zugang', gw_ or 'MQTT: kein Zugang vom Supervisor')
            if name == 'verteiler':   # Zweitpruefer SOLL 6: ohne die Zulieferer meldete der Planer ohne 48-h-Reihe und Waermeplan
                for z_ in ZULIEFERER:
                    try:
                        os.close(_heim_datei_fd(z_ + '.py'))
                    except (OSError, SchattenFehler):
                        nein('code', '%s.py fehlt im Kettenheim (Stuetze)' % z_)
            if name == 'modell' and KERN:   # Zweitpruefer SOLL 7: was den Kern dauerhaft anhaelt, haelt auch sein Melden an
                for rel_ in KERN_CODE:
                    try:
                        os.close(_heim_datei_fd(rel_))
                    except (OSError, SchattenFehler):
                        nein('code', '%s fehlt im Kettenheim (Stuetze) -- der Kern laeuft nicht' % rel_)
                if not (self.kern.get('paket') or {}).get('fertig'):
                    nein('gesperrt', 'Kern-Paket nicht eingelesen -- modell und lernen laufen nicht')
                if KERN_MB[0] > KERN_MAX_MB:
                    nein('gesperrt', 'Kernheim %.0f MB > %d MB' % (KERN_MB[0], KERN_MAX_MB))
            if name == 'modell' and not KERN:
                nein('gesperrt', 'KERN aus (start.py) -- kein Kern, der melden koennte')
            elif name == 'modell' and (self.kern.get('heim') or self.kern.get('gesperrt')):   # KERN_MELDET_V1: ein gesperrter Kern meldet nie
                nein('gesperrt', 'Kern: %s' % (self.kern.get('gesperrt') or self.kern.get('heim')))
            try:
                os.close(_heim_datei_fd(skript + '.py'))
            except (OSError, SchattenFehler):
                nein('code', '%s.py fehlt im Kettenheim (Stuetze)' % skript)
            if self.tor_zustand() is None:
                nein('lesetor', 'Lesetor antwortet nicht')
            if not tor_fassung_ok():   # TOR_FASSUNG_V1: das Tor kennt --schreiber-datei nicht -- es laeuft fuer die Steller wie in V10
                nein('schreibtor', 'Schreibtor im Abbild aelter als V3')
            if not (self.st_tor_wache() if name in an else self.st_tor_zustand() is not None):   # nur ein Schreiber, der an ist, startet das Schreibtor
                nein('schreibtor', 'Schreibtor lebt nicht')
            elif name != 'deckel_zeuge' and not isinstance((self.st_tor_zustand() or {}).get('schreiber'), dict):
                nein('schreibtor', 'Schreibtor ohne Schreiber (ZUSTAND_V1, schreibtor.py V3)')
            if name == 'deckel_zeuge':   # LESER_V1: schreibt an Stellglieder des Ladeziels -- nur, wenn es in der App scharf ist
                e_ = ((self.gr.get('lage') or {}).get('stellwege') or {}).get(LESER_LADEZIEL) or {}
                if not e_.get('scharf'):
                    nein('schreibtor', 'Ladeziel in der App nicht scharf (%s)' % (e_.get('grund') or 'keine Lage'))
            if name == 'tibber':
                tok_, gz_ = tibber_lage()
                if tok_ is None:
                    nein('zugang', gz_)
                elif self.ids and _TIBBER_PROBE[0] != 'PermissionError':   # wie gen24_verschlossen
                    nein('zugang', '%s ist fuer %s nicht verschlossen (%s)' % (TIBBER_KONFIG, NUTZER_NAME, _TIBBER_PROBE[0] or 'nicht geprueft'))
                tok_ = None
            if self.host is not None and (name in an or self.le_rechner[2] is not None):   # (d) nur mit stuetze_von
                ok_r, info_r = self.leser_rechner() if name in an else self.le_rechner[1:]
                if not ok_r:
                    nein('rechner_unbekannt', info_r.get('grund'))
                elif (info_r.get('takte') or {}).get(name):
                    nein('rechner_takt', 'der Rechner fuehrt %d Takt(e) fuer %s.py' % (info_r['takte'][name], skript))
            elif self.host is not None:
                nein('rechner_unbekannt', 'Takte des Rechners noch nicht gefragt')
        except Exception as x:   # noqa: BLE001 -- fail-safe: nicht frei
            nein('gesperrt', 'Lage nicht bestimmbar (%s)' % type(x).__name__)
        return h, g

    def leser_stand(self, name, h, g):
        """LESER_V1 / ANTRITT_V1: Hindernisse merken; wird ein Schreiber frei, beginnt 'seit', der Antritt und das Raeumen der Ablage."""
        E = self.le[name]
        E['hindernisse'], E['grund'] = list(h), ('; '.join(g)[:300] or None)
        E['lage_um'] = time.time()   # V12 (Zweitpruefer SOLL 3): wann diese Lage galt -- grundlast meldet nur mit einer Lage dieser Minute
        if MELDEN and name in EIGEN_DATEIEN and (not h or 'rechner_takt' in h):   # SOLL 5: EIGEN nur mit MELDEN   # EIGEN_V1: frei -> eigen; der Rechner fuehrt den Takt wieder -> nicht mehr
            eigen_setzen(name, not h)
        if h:
            E.update(seit=None, antritt=False, offen=None, nachholen_jetzt=False)
        elif E['seit'] is None:
            E.update(seit=jetzt_iso(), antritt=True, raeumen=True, erfolg=False, antritt_n=0, antritt_um=0.0)   # ANTRITT_V1: Versuche je Freiwerden

    @staticmethod
    def antritt_faellig(E):
        """ANTRITT_V1 (Nacharbeit): frei geworden, noch kein Lauf mit rc 0, weniger als ANTRITT_MAX Versuche, der letzte mindestens ANTRITT_ABSTAND_S her."""
        return bool(E.get('antritt')) and int(E.get('antritt_n') or 0) < ANTRITT_MAX and not 0 <= time.time() - float(E.get('antritt_um') or 0.0) < ANTRITT_ABSTAND_S

    def leser_umgebung(self, name, token=None):
        """LESER_V1 (Abschnitt 1): wie die Kette, aber ohne ES_SCHATTEN; ZUSTAND_URL und SCHREIB_URL = Schreibtor, ES_IN_APP=1; nur tibber TIBBER_TOKEN.
        Kein MQTT_*."""
        env = skript_umgebung(self.tz, self.ids)
        env.pop('ES_SCHATTEN', None)
        tor_ = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT
        env.update(ZUSTAND_URL=tor_, SCHREIB_URL=tor_, ES_IN_APP='1')   # Vertrag: ES_IN_APP (ES_APP ist der Ordner der App)
        if name == 'tibber' and token:
            env['TIBBER_TOKEN'] = token
        return env

    def leser_ablage_raeumen(self, name):
        """LESER_V1 (3a): vor dem ersten Lauf eines frei gewordenen Schreibers die Ablage-Dateien des Lesetors fuer seine eids weg (ein altes Overlay
        verdeckte den echten Zustand), Lesetor neu, die Auskunft darf keine mehr zeigen. Wie zl_ablage_raeumen; wirft SchattenFehler."""
        m = self.leser_ziel_eids()
        eids = {m[z_[1]] for z_ in LESER_ZIELE[name] if m.get(z_[1])}
        dateien = sorted(e for e in eids if os.path.lexists(os.path.join(LT_ABLAGE, e + '.json')))
        if dateien or (self.ov_eids(self.tor_zustand()) & eids):
            for e in dateien:
                try:
                    os.remove(os.path.join(LT_ABLAGE, e + '.json'))
                except OSError as x:
                    raise SchattenFehler('Ablage von %s nicht entfernt (%s) -- kein Lauf' % (name, type(x).__name__))
            z = self.tor_neu()
            if z is None:
                raise SchattenFehler(self.tor_startfehler or 'Lesetor nach dem Entfernen der Ablage nicht wieder da -- kein Lauf')
            if self.ov_eids(z) & eids:
                raise SchattenFehler('Lesetor zeigt nach dem Neustart noch eine Ablage von %s -- kein Lauf' % name)
            log('LESER %s frei: %d Ablage(n) des Lesetors entfernt, Lesetor neu gestartet' % (name, len(dateien)))
        self.le[name]['raeumen'] = False

    def leser_vermerk(self, name, warum, rc, dauer, zeit, rec=None):
        """LESER_V1: ein Lauf in die Auskunft; rc 0 beendet den Antritt (ANTRITT_V1)."""
        rec = rec or {'letzt': jetzt_iso(), 'warum': warum}
        rec.update(rc=rc if isinstance(rc, int) else None, dauer_s=dauer,
                   fehler=None if rc == 0 else ('gestoppt' if rc == 'gestoppt' else 'Zeitlimit %d s' % zeit if not isinstance(rc, int) else 'rc %s' % rc))
        E = self.le[name]
        E['lauf'] = rec
        if rc == 0:
            E.update(erfolg=True, antritt=False)
            if name == 'tibber':
                self.preise_wieder_da()
        self.melde('leser_' + name, 'LESER %s: %s' % (name, 'rc 0' if rc == 0 else rec['fehler']))

    def leser_lauf(self, name, warum, zeit):
        """LESER_V1: ein Lauf eines Schreibers unter der einen Sperre (nie neben einem anderen Skript), nur wenn die frische Lage frei ist.
        -> True, wenn das Skript gestartet ist."""
        skript, argumente, zeit_job, logrel, _re = LESER_JOBS[name]
        zeit = max(1, min(zeit_job, int(zeit)))
        E = self.le[name]
        rec = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0, 'fehler': None}
        if not self.kette_sperre.acquire(blocking=False):
            E['ausgelassen'] += 1
            E['lauf'] = dict(rec, fehler='ausgelassen: ein anderes Skript haelt die Sperre')
            if name != 'poll_guard' and warum.startswith('Takt') and not E.get('offen'):
                E['offen'] = (warum, time.time() + LESER_NACHHOLEN_MIN * 60)
            self.leser_auskunft()
            return False
        gestartet, stellt = False, False
        try:
            self.le_rechner = (0.0, False, None)   # FRISCH_VOR_START_V1: die Takte des Rechners frisch, nie der Merkwert
            h, g = self.leser_lage(name)   # frisch, unmittelbar vor dem Start
            tok = None
            if not h and name == 'deckel_zeuge':   # das Ladeziel frisch (wie gruppe_lauf)
                G = self.gruppe_lage()
                self.gr['lage'] = G
                if not G['stellwege'][LESER_LADEZIEL]['scharf']:
                    h, g = ['schreibtor'], ['Ladeziel in der App nicht scharf (%s)' % (G['stellwege'][LESER_LADEZIEL]['grund'] or '-')]
            if not h and name == 'tibber':
                tok, gz_ = tibber_lage()
                if tok is None:
                    h, g = ['zugang'], [gz_]
            self.leser_stand(name, h, g)
            if h:
                E['lauf'] = dict(rec, fehler=('nicht frei: %s' % E['grund'])[:300])
                return False
            if E['raeumen']:
                self.leser_ablage_raeumen(name)
            u2_ = self.le_uhr()
            z2 = leser_budget(name, u2_)   # BUDGET_VOR_START_V1: nach der Vorbereitung neu, mit frischer Uhr
            if z2 is None:
                E['ausgelassen'] += 1
                E['lauf'] = dict(rec, fehler='ausgelassen: nach der Vorbereitung reicht die Minute nicht mehr (Zeitbudget bis Sekunde %d)' % leser_ende(u2_))   # RAND_KERN_V1
                if name != 'poll_guard' and warum.startswith('Takt') and not E.get('offen'):
                    E['offen'] = (warum, time.time() + LESER_NACHHOLEN_MIN * 60)
                return False
            zeit = min(zeit, z2)
            env = self.leser_umgebung(name, tok)
            tok = None
            schreiber_datei_schreiben(name, zeit + LESER_BIS_PLUS_S)
            if name == 'deckel_zeuge':
                scharf_datei_schreiben('Leser deckel_zeuge', stellwege=[LESER_LADEZIEL], bis_s=zeit + LESER_BIS_PLUS_S)
                self.stellt = stellt = True   # ZP S2: kein anderer Weg raeumt die scharf-Datei eines laufenden Laufs
            gestartet = True
            E['fehlt_seit'] = None   # PREIS_ZUERST_V1: die Sperre haelt die Kette, bis der Lauf zu Ende ist
            E['offen'], E['nachholen_jetzt'] = None, False   # ANTRITT_V1: der Antritt endet erst mit rc 0 (leser_vermerk) oder nach ANTRITT_MAX Versuchen
            if warum.startswith('Antritt'):
                E['antritt_n'], E['antritt_um'] = int(E.get('antritt_n') or 0) + 1, time.time()
                if E['antritt_n'] >= ANTRITT_MAX:
                    E['antritt'] = False   # danach gilt nur noch sein Takt
            try:
                rc, dauer = self.skript(skript, zeit, logrel, 'a', (), argumente, env=env)
            finally:
                schreiber_datei_weg()
                if stellt:
                    self.stellt = False
                    scharf_datei_weg()
            self.leser_vermerk(name, warum, rc, dauer, zeit, rec)
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein; fail-safe
            schreiber_datei_weg()
            if stellt:
                self.stellt = False
                scharf_datei_weg()
            E['lauf'] = dict(rec, fehler=(str(x)[:200] if isinstance(x, SchattenFehler) else '%s: %s' % (type(x).__name__, str(x)[:120])))
            self.melde('leser_' + name, 'LESER %s: %s' % (name, E['lauf']['fehler']))
        finally:
            self.kette_sperre.release()
            self.leser_auskunft()
        return gestartet

    def leser_nachholen(self):
        """NACHHOLEN_V1 (Ersatz fuer rest_wiederkehr.py): je freiem Schreiber mit Zustands-Zielen einmal je Minute GET /api/states/<erste eid> ueber
        das Lesetor; 404 und HA meldet unter /api/config state RUNNING -> der Job laeuft im naechsten freien Slot, hoechstens einmal je 5 Minuten."""
        def hole(pfad):
            rq = urllib.request.Request('http://127.0.0.1:%d%s' % (TOR_PORT, pfad), headers={'Authorization': 'Bearer lesetor'})
            try:
                with _OHNE_PROXY.open(rq, timeout=5) as r:
                    return r.status, json.loads(r.read(1048576).decode('utf-8') or 'null')
            except urllib.error.HTTPError as x:
                return x.code, None
        preis_fehlt = False
        for n_ in tuple(LESER_JOBS) + (('zeitstrahl', 'verteiler', 'modell') if MELDEN else ()):   # V12: die Kette (abweichung_takt) und der Kern (kern_minute)
            E = self.le[n_]
            z_ = [z for z in LESER_ZIELE[n_] if z[2] == 'z']
            if E['hindernisse'] or not z_ or E.get('nachholen_jetzt') or 0 <= time.time() - E['nachholen_um'] < NACHHOLEN_ABSTAND_S:
                continue
            try:
                eid = self.leser_ziel_eids().get(z_[0][1])
                if not eid:
                    continue
                st_, _d = hole('/api/states/' + eid)
                if n_ == 'verteiler' and self.mw['weg'] == 'tor':   # MELDEWEG_V1: nach einem Neustart von HA fehlen auch die Sensoren der Zulieferer
                    m_ = self.leser_ziel_eids()
                    if st_ == 200 and m_.get('aus.zeitreihe_plan_48h'):
                        st_, _d = hole('/api/states/' + m_['aus.zeitreihe_plan_48h'])
                    if st_ == 404 and m_.get('haus.grundlast_kw') and hole('/api/states/' + m_['haus.grundlast_kw'])[0] != 200:
                        continue   # die Kette braucht zuerst die Grundlast (laeuft jede Minute)
                if st_ != 404:
                    continue
                if n_ == 'verteiler' and preis_fehlt and not self.le['tibber'].get('nachholen_jetzt'):
                    continue   # PREIS_ZUERST_V1: HA wurde erst zwischen den beiden Fragen fertig -- in der naechsten Minute, nach den Preisen
                preis_fehlt = preis_fehlt or n_ == 'tibber'
                st2, c_ = hole('/api/config')
                if st2 == 200 and isinstance(c_, dict) and c_.get('state') == 'RUNNING':
                    E['nachholen_jetzt'], E['nachholen_um'], E['fehlt_seit'] = True, time.time(), time.monotonic()
                    self.melde('leser_nachholen_' + n_, 'LESER %s: %s fehlt in Home Assistant (404, HA laeuft) -- Lauf im naechsten Slot' % (n_, eid), immer=True)
            except Exception:   # noqa: BLE001
                continue

    def neustart_nachlauf(self):
        """NEUSTART_ABSICHT_V1: gleich nach dem Start von HA fehlen noch Geraete, der Plan ist gescheitert, die Absicht des letzten guten gilt weiter. HA kennt die Sensoren der App
        dann schon wieder (kein 404), das Nachholen griffe nicht: die Kette laeuft nach NEUSTART_NACHLAUF_AB_S noch einmal, je Start hoechstens NEUSTART_NACHLAUF_MAX-mal. Wirft nie."""
        E, seit = self.le['verteiler'], ha_seit()
        if E['hindernisse'] or not seit or not 0 <= time.time() - float(seit) < NEUSTART_NACHLAUF_S or not self.ha_laeuft():
            return
        n = self.neustart_n[1] if self.neustart_n[0] == seit else 0
        if n < NEUSTART_NACHLAUF_MAX:
            self.neustart_n, self.neustart_ab = (seit, n + 1), time.monotonic() + NEUSTART_NACHLAUF_AB_S
            E['nachholen_jetzt'] = True
            self.melde('neustart_nachlauf', 'KETTE noch einmal: kein Plan, Home Assistant ist gerade erst gestartet (%d von %d)' % (n + 1, NEUSTART_NACHLAUF_MAX), immer=True)

    def preise_wieder_da(self):
        """PREIS_ZUERST_V1: der Leser hat Preise nach HA gelegt. Rechnete die Zeitreihe zuletzt ohne sie (nach einem Neustart: die Kette des Viertels wartet nicht, und in ihren
        Minuten laeuft kein Leser), wird die Kette gleich noch einmal gefahren -- sonst stuende bis zum naechsten Viertel ein Plan mit dem festen Ersatzpreis da."""
        jetzt = time.monotonic()
        if not zeitreihe_ohne_preise() or self.le['verteiler']['hindernisse'] or self.preis_nachlauf_um is not None and jetzt - self.preis_nachlauf_um < PREIS_NACHLAUF_S:
            return
        self.preis_nachlauf_um = jetzt
        self.le['verteiler'].update(nachholen_jetzt=True, nachholen_um=time.time())
        self.melde('preise_wieder_da', 'KETTE noch einmal: die Zeitreihe rechnete ohne die Preise, jetzt sind sie da', immer=True)

    def preise_kommen(self):
        """PREIS_ZUERST_V1 (26.12.2026): nach einem Neustart von HA fehlt auch die Preisreihe, die die App selbst dort hinlegt. Die nachgeholte Kette lief 22 s vor ihr
        und rechnete die Zeitreihe mit dem festen Ersatzpreis. -> True, solange der Leser der Preise noch laufen muss, hoechstens PREIS_ZUERST_S."""
        E = self.le['tibber']
        return not E['hindernisse'] and bool(E.get('fehlt_seit')) and time.monotonic() - E['fehlt_seit'] < PREIS_ZUERST_S

    def ha_laeuft(self):
        """PLAN_LAGE_V1: meldet HA sich fertig gestartet? Unklar = nein. Wirft nie."""
        try:
            return http_json(SUP + '/core/api/config', tk=self.tk, zeit=5)[1].get('state') == 'RUNNING'
        except Exception:   # noqa: BLE001
            return False

    def plan_lage(self):
        """PLAN_LAGE_V1: warum gerade kein Plan entsteht, als ein Satz nach /data/plan_lage.json. Fragt HA nur nach einem gescheiterten Schritt. Wirft nie."""
        try:
            E, wann, tot, hinweis, schritt = self.le['verteiler'], plan_lage_naechster(time.localtime()), [], None, None
            schritt = next((s_ for s_ in KETTE_SCHRITTE if (self.schritte.get(s_[0]) or {}).get('fehler')), None)
            hind_, grund_ = E['hindernisse'], str(E['grund'] or '')
            if self.stuetze.get('stand') is None and self.stuetze.get('fehler') in (None, KEIN_ABGLEICH) and time.monotonic() - self.seit_mono < PLAN_LAGE_START_S * 2:
                # ANLAUF_V1: vor dem ersten Lauf der Kette (Minute 7 des Viertels) fehlen Code, Tor und Meldeweg immer -- das ist kein Ausfall von Home Assistant
                hind_, grund_, t_ = ['anlauf'], '', time.time()
                wann = plan_lage_naechster(time.localtime(t_ + (180 if time.localtime(t_).tm_min % 15 in (8, 9) else 0)))   # Minute 8 und 9: diese Kette ist schon vorbei
            if schritt is not None:
                eigen, text = set(), ' '.join(log_ende(schritt[4]))   # KALT_WEITER_V1: ohne gemessenen Verbrauch plant die App weiter, sein Ausfall ist kein Grund mehr
                try:
                    eigen = {e for e in self.leser_ziel_eids().values() if e}
                except Exception:   # noqa: BLE001
                    pass
                for eid in dict.fromkeys(_PLAN_LAGE_EID.findall(text)):
                    if eid in eigen or EIGEN_ABLAGE.match(eid) or len(tot) >= 6:
                        continue
                    try:
                        _c, z = http_json(SUP + '/core/api/states/' + eid, tk=self.tk, zeit=5)
                        if str(z.get('state')) in ('unavailable', 'unknown', ''):
                            tot.append((str((z.get('attributes') or {}).get('friendly_name') or eid)[:60], 'tot'))
                    except urllib.error.HTTPError as x:
                        if x.code == 404:
                            tot.append((eid[:80], 'fehlt'))
                if any(x_[1] == 'fehlt' for x_ in tot) and not self.ha_laeuft():   # waehrend HA startet, fehlt vieles nur kurz
                    tot, hind_, grund_ = [], ['zugang'], 'Home Assistant startet noch'
                hinweis = 'verbrauch' if 'kein Lastprofil' in text and 'Angabe des Standorts' in text else 'verlauf' if 'unknown_command' in text and 'recorder/' in text else \
                    'wetter' if 'Open-Meteo' in text else 'preis' if re.search(r'Tibber|Preis', text) else None
                if schritt[0] == 'verteiler' and str(self.schritte['verteiler'].get('fehler')).startswith('Zeitlimit'):   # PLAN_FRIST_V1
                    tot, hinweis = [], 'langsam'
            if self.erst['offen']:   # ERST_PLAN_V1
                wann = erst_plan_wann(time.localtime())
            satz = plan_lage_satz(hind_, grund_, schritt[0] if schritt else None, tot, hinweis, time.monotonic() - self.seit_mono, wann)
            genau = bool(tot or hinweis or 'zugang' in hind_)   # der Satz nennt die Ursache; start: gleich nach dem Start ist ohne Plan nichts faul (beides fuer den Waechter)
            if satz != self.pl_letzt[0] or not 0 <= time.time() - self.pl_letzt[1] < 300:   # der Motor nimmt ihn bis 15 min alt
                _atomar_json(PLAN_LAGE_DATEI, {'fassung': 'PLAN_LAGE_V1', 'um': time.time(), 'grund': satz, 'schritt': schritt[0] if schritt else None,
                                              'genau': genau, 'start': not genau and time.monotonic() - self.seit_mono < PLAN_LAGE_START_S * 3})
                self.pl_letzt = (satz, time.time())
        except Exception as x:   # noqa: BLE001
            self.melde('plan_lage', 'PLAN_LAGE nicht geschrieben (%s)' % type(x).__name__)

    def leser_minute(self, lt, nun=None):
        """LESER_V1 (3a): im Faden des Stellers nach d2, Gruppe und Anmeldeprobe, vor dem Kern. Schalter frisch, Lage je Schreiber, NACHHOLEN_V1,
        dann die faelligen Laeufe (Takt, Nachholen eines ausgefallenen Takts binnen 3 Minuten, Antritt, Nachholen nach 404) mit Zeitbudget."""
        try:
            nun = time.localtime() if nun is None else nun
            self.le_schalter = schalter_lesen()
            an = self.le_schalter[1]
            if not self.kette_sperre.acquire(blocking=False):   # die Lage startet ggf. das Schreibtor -- nur unter der einen Sperre (wie TOR_EIN_FADEN_V1)
                for n_ in leser_faellig(lt):
                    E = self.le[n_]
                    if not E['hindernisse']:
                        E['ausgelassen'] += 1
                        E['lauf'] = {'letzt': jetzt_iso(), 'warum': 'Takt', 'rc': None, 'dauer_s': 0.0, 'fehler': 'ausgelassen: ein anderes Skript haelt die Sperre'}
                        if n_ != 'poll_guard' and not E.get('offen'):
                            E['offen'] = ('Takt %02d:%02d' % (lt.tm_hour, lt.tm_min), time.time() + LESER_NACHHOLEN_MIN * 60)
                return
            try:
                self._leser_minute(lt, nun, an)
            finally:
                self.kette_sperre.release()
        except Exception as x:   # noqa: BLE001
            self.melde('leser', 'LESER Minute: %s' % type(x).__name__)

    def evcc_quelle_minute(self):
        """EVCC_QUELLE_APP_V1: je EVCC_QUELLE_TAKT_S, nur wenn das Tor mit evcc laeuft: evcc_quelle_lauf ueber den lesenden evcc-Weg des Tors, Overlay
        mit Verfall. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not (EVCC_QUELLE and EVCC_APP and isinstance(self.evcc, dict) and self.evcc.get('an')) or time.time() - self.eq['um'] < EVCC_QUELLE_TAKT_S:
            return
        self.eq['um'] = time.time()
        try:
            import zoneinfo
            tz_ = zoneinfo.ZoneInfo(self.tz) if tz_gueltig(self.tz) else datetime.timezone.utc
        except Exception:   # noqa: BLE001
            tz_ = datetime.timezone.utc

        def hole():
            rq = urllib.request.Request('http://127.0.0.1:%d/api/state' % EVCC_PORT)
            with _OHNE_PROXY.open(rq, timeout=5) as r:   # Zweitpruefer 20: laeuft unter der Sperre des Lesers -- kurz
                return json.loads(r.read(4194304).decode('utf-8') or 'null')

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(EVCC_QUELLE_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code
        r_ = evcc_quelle_lauf(hole, lege, datetime.datetime.now(tz_), tz_)
        self.eq.update(r_, stand=jetzt_iso())
        if r_['fehler'] or not r_['n']:
            self.melde('evcc_quelle', 'EVCC_QUELLE: %s' % (r_['fehler'] or '; '.join(r_['gruende'])[:200] or 'nichts abgelegt'))

    def pv_ersatz_minute(self):
        """PV_ERSATZ_APP_V1: je PV_ERSATZ_TAKT_S (nach einem Fehlschlag je PV_ERSATZ_NOCHMAL_S) in einem eigenen Faden -- die Abrufe an Open-Meteo
        halten nie die Sperre des Lesers. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not PV_ERSATZ_APP or self.pe['laeuft']:
            return
        warte_ = PV_ERSATZ_TAKT_S if (self.pe['n'] or not self.pe['stand']) else PV_ERSATZ_NOCHMAL_S
        try:   # PV_ERSATZ_SOFORT_V1 (22.12.2026): Module geaendert (Konfigurieren, ohne Neustart) -> gleich rechnen, nicht erst nach einer Stunde
            m_ = os.stat(os.path.join(DATA, 'anlage', 'anlage.json')).st_mtime_ns
        except OSError:
            m_ = None
        neu_ = m_ != self.pe.get('mt')
        if 0 <= time.time() - self.pe['um'] < warte_ and not neu_:
            return
        self.pe['mt'] = m_
        um_, self.pe['um'] = self.pe['um'], time.time()
        kw_ = pv_ersatz_kennwerte(os.path.join(DATA, 'anlage'))
        unl_ = kw_.pop('_unlesbar', None)
        if unl_:
            self.pe.update(gruende=unl_[:3], stand=jetzt_iso(), n=0)   # n 0: nach PV_ERSATZ_NOCHMAL_S noch einmal
            self.melde('pv_ersatz', 'PV_ERSATZ: Kennwert unlesbar %s' % '; '.join(unl_)[:200])
        if not any(k_.endswith('_kwp') for k_ in kw_):
            self.pe['kw'] = None
            return
        if neu_ and kw_ == self.pe.get('kw') and 0 <= time.time() - um_ < warte_:   # der Standort ist neu, die Module nicht
            self.pe['um'] = um_
            return
        self.pe['kw'] = dict(kw_)
        self.pe['laeuft'] = True
        try:
            import zoneinfo
            tz_ = zoneinfo.ZoneInfo(self.tz) if tz_gueltig(self.tz) else datetime.timezone.utc
        except Exception:   # noqa: BLE001
            tz_ = datetime.timezone.utc

        def hole_ort():
            rq = urllib.request.Request('http://127.0.0.1:%d/api/config' % TOR_PORT, headers={'Authorization': 'Bearer lesetor'})
            with _OHNE_PROXY.open(rq, timeout=5) as r:
                c_ = json.loads(r.read(1048576).decode('utf-8') or 'null')
            if not (float(c_['latitude']) or float(c_['longitude'])):   # ORT_ZEIGEN_V1: 0/0 heisst in Home Assistant 'nicht eingetragen'
                raise ValueError('in Home Assistant ist kein Ort eingetragen')
            return float(c_['latitude']), float(c_['longitude'])

        def hole_om(u):
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'energiesteuerung'}), timeout=10) as r:
                return json.loads(r.read(4194304).decode('utf-8'))

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(PV_ERSATZ_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code

        def lauf():
            try:
                r_ = pv_ersatz_lauf(kw_, hole_ort, hole_om, lege, datetime.datetime.now(tz_), tz_, (lambda d_, a_: self.pn.update(wetter=(d_, a_, time.time()), um=0.0)) if PV_SCHNEE_APP else None)
                self.pe.update(r_, stand=jetzt_iso())
                if r_['fehler'] or not r_['n']:
                    self.melde('pv_ersatz', 'PV_ERSATZ: %s' % (r_['fehler'] or '; '.join(r_['gruende'])[:200] or 'nichts abgelegt'))
            finally:
                self.pe['laeuft'] = False
        try:
            threading.Thread(target=lauf, name='pv_ersatz', daemon=True).start()
        except Exception as x:   # noqa: BLE001   ohne Faden nie dauerhaft "laeuft"
            self.pe.update(laeuft=False, fehler=type(x).__name__)

    def pv_schnee_minute(self):
        """PV_SCHNEE_APP_V1: je PV_SCHNEE_TAKT_S in einem eigenen Faden wie pv_ersatz_minute. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not PV_SCHNEE_APP or self.pn['laeuft'] or 0 <= time.time() - self.pn['um'] < PV_SCHNEE_TAKT_S:
            return
        self.pn['um'] = time.time()
        ad_ = os.path.join(DATA, 'anlage')
        kw_ = pv_ersatz_kennwerte(ad_, PV_SCHNEE_KENNWERTE)
        kw_.pop('_unlesbar', None)   # meldet schon pv_ersatz_minute
        if not any(k_.endswith('_kwp') and kw_[k_] for k_ in kw_):
            self.pn.update(stand=None, n=0, wetter=None)
            return
        akku_ = pv_schnee_akku(ad_)
        self.pn['laeuft'] = True
        try:
            import zoneinfo
            tz_ = zoneinfo.ZoneInfo(self.tz) if tz_gueltig(self.tz) else datetime.timezone.utc
        except Exception:   # noqa: BLE001
            tz_ = datetime.timezone.utc

        def hole(eid):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), headers={'Authorization': 'Bearer lesetor'})
            with _OHNE_PROXY.open(rq, timeout=5) as r:
                return json.loads(r.read(1048576).decode('utf-8') or 'null')

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(PV_SCHNEE_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code

        def lauf():
            try:
                self.pn['st'], r_ = pv_schnee_lauf(self.pn['st'], os.path.join(DATA, 'pv_schnee.json'), kw_, self.pn['wetter'], akku_, hole, lege, datetime.datetime.now(tz_), tz_)
                self.pn.update(r_, stand=jetzt_iso())
                if r_['fehler']:
                    self.melde('pv_schnee', 'PV_SCHNEE: %s' % r_['fehler'])
            finally:
                self.pn['laeuft'] = False
        try:
            threading.Thread(target=lauf, name='pv_schnee', daemon=True).start()
        except Exception as x:   # noqa: BLE001
            self.pn.update(laeuft=False, stand=jetzt_iso(), fehler=type(x).__name__)

    def pv_faktor_minute(self):
        """PV_FAKTOR_APP_V1: je PV_FAKTOR_TAKT_S in einem eigenen Faden wie pv_ersatz_minute. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not PV_FAKTOR_APP or self.pf['laeuft'] or 0 <= time.time() - self.pf['um'] < PV_FAKTOR_TAKT_S:
            return
        self.pf['um'] = time.time()
        so_ = pv_faktor_standort(os.path.join(DATA, 'anlage'))
        if so_ is None:
            self.pf.update(stand=None, n=0, status=None, faktor=None, fehler=None, schatten=None)
            return
        self.pf['laeuft'] = True
        try:
            import zoneinfo
            tz_ = zoneinfo.ZoneInfo(self.tz) if tz_gueltig(self.tz) else datetime.timezone.utc
        except Exception:   # noqa: BLE001
            tz_ = datetime.timezone.utc

        def hole(eid):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), headers={'Authorization': 'Bearer lesetor'})
            with _OHNE_PROXY.open(rq, timeout=5) as r:
                return json.loads(r.read(4194304).decode('utf-8') or 'null')

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(PV_FAKTOR_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code

        def lauf():
            try:
                r_ = pv_faktor_lauf(so_, os.path.join(DATA, 'pv_faktor.json'), hole, lege, datetime.datetime.now(tz_), tz_)
                self.pf.update(r_, stand=jetzt_iso())
                if r_['fehler']:
                    self.melde('pv_faktor', 'PV_FAKTOR: %s' % r_['fehler'])
                if (r_.get('schatten') or {}).get('fehler'):
                    self.melde('pv_schatten', 'PV_SCHATTEN: %s' % r_['schatten']['fehler'])
            finally:
                self.pf['laeuft'] = False
        try:
            threading.Thread(target=lauf, name='pv_faktor', daemon=True).start()
        except Exception as x:   # noqa: BLE001
            self.pf.update(laeuft=False, stand=jetzt_iso(), fehler=type(x).__name__)

    def boersenpreis_minute(self):
        """BOERSENPREIS_APP_V1: je BOERSENPREIS_TAKT_S (nach einem Fehlschlag je BOERSENPREIS_NOCHMAL_S) und sofort, wenn die Normierung neu dazukommt, in einem
        eigenen Faden wie pv_ersatz_minute. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not BOERSENPREIS_APP or self.bp['laeuft']:
            return
        gut_ = self.bp['n'] and not self.bp['gruende'] and not self.bp['fehler']
        if 0 <= time.time() - self.bp['um'] < (BOERSENPREIS_TAKT_S if gut_ else BOERSENPREIS_NOCHMAL_S if self.bp['stand'] else 0):
            return
        nm_ = boersenpreis_normierung(os.path.join(DATA, 'anlage'))
        try:
            if APP not in sys.path:
                sys.path.insert(0, APP)
            from basis import boersenpreis as bp_
            if not bp_.gewollt(nm_):
                self.bp.update(um=0.0, stand=None, n=0, eids=[], gruende=[], fehler=None)   # nichts gewollt: jede Minute nur diese Frage, kein Abruf
                return
        except Exception as x:   # noqa: BLE001
            self.bp.update(um=time.time(), stand=jetzt_iso(), fehler=type(x).__name__)
            return
        self.bp['um'] = time.time()
        self.bp['laeuft'] = True

        def hole_land():
            rq = urllib.request.Request('http://127.0.0.1:%d/api/config' % TOR_PORT, headers={'Authorization': 'Bearer lesetor'})
            with _OHNE_PROXY.open(rq, timeout=5) as r:
                return json.loads(r.read(1048576).decode('utf-8') or 'null').get('country')

        def hole(u):
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'energiesteuerung'}), timeout=10) as r:
                return json.loads(r.read(4194304).decode('utf-8'))

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(BOERSENPREIS_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code

        def lauf():
            try:
                import zoneinfo
                tz_ = zoneinfo.ZoneInfo('Europe/Berlin')   # der Handelstag der Zone DE-LU
                r_ = boersenpreis_lauf(nm_, self.bp['speicher'], hole_land, hole, lege, datetime.datetime.now(tz_), tz_)
                self.bp.update(r_, stand=jetzt_iso())
                if r_['fehler'] or r_['gruende']:
                    self.melde('boersenpreis', 'BOERSENPREIS: %s' % (r_['fehler'] or '; '.join(r_['gruende'])[:200]))
            except Exception as x:   # noqa: BLE001
                self.bp.update(stand=jetzt_iso(), fehler=type(x).__name__)
            finally:
                self.bp['laeuft'] = False
        try:
            threading.Thread(target=lauf, name='boersenpreis', daemon=True).start()
        except Exception as x:   # noqa: BLE001
            self.bp.update(laeuft=False, stand=jetzt_iso(), fehler=type(x).__name__)

    def preis_prognose_minute(self):
        """PREIS_PROGNOSE_APP_V1: je PREIS_PROGNOSE_TAKT_S in einem eigenen Faden wie boersenpreis_minute. Wirft nie; ein Fehler steht in der Auskunft und einmal im Log."""
        if not PREIS_PROGNOSE_APP or self.pp['laeuft'] or 0 <= time.time() - self.pp['um'] < PREIS_PROGNOSE_TAKT_S:
            return
        self.pp['um'] = time.time()
        eid_ = preis_prognose_standort(os.path.join(DATA, 'anlage'))
        self.pp['laeuft'] = True
        try:
            import zoneinfo
            tz_ = zoneinfo.ZoneInfo(self.tz) if tz_gueltig(self.tz) else datetime.timezone.utc
        except Exception:   # noqa: BLE001
            tz_ = datetime.timezone.utc

        def tor(pfad_):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/%s' % (TOR_PORT, pfad_), headers={'Authorization': 'Bearer lesetor'})
            with _OHNE_PROXY.open(rq, timeout=5) as r:
                return json.loads(r.read(4194304).decode('utf-8') or 'null')

        def hole(u):
            bis, L, n = time.monotonic() + 90, [], 0   # die Frist gilt fuer die ganze Antwort, nicht je Lesevorgang
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'energiesteuerung'}), timeout=60) as r:
                while True:
                    b = r.read1(65536)
                    if not b:
                        return json.loads(b''.join(L).decode('utf-8'))
                    L.append(b)
                    n += len(b)
                    if n > 4194304 or time.monotonic() > bis:
                        raise ValueError('Antwort zu gross oder zu langsam')

        def lege(eid, koerper):
            rq = urllib.request.Request('http://127.0.0.1:%d/api/states/%s' % (TOR_PORT, eid), data=json.dumps(koerper).encode('utf-8'), method='POST',
                                        headers={'Authorization': 'Bearer lesetor', 'Content-Type': 'application/json', 'X-Lesetor-Verfall-S': str(PREIS_PROGNOSE_VERFALL_S)})
            try:
                with _OHNE_PROXY.open(rq, timeout=2) as r:
                    return r.status
            except urllib.error.HTTPError as x:
                return x.code

        def lauf():
            try:
                if eid_ is None:   # fester Tarif oder abgewaehlt: nichts holen; eine Vorhersage von vorher sofort zuruecknehmen
                    if self.pp['n']:
                        lege('sensor.es_preis_prognose', {'state': 'unavailable', 'attributes': {'grund': 'abgeschaltet'}})
                    self.pp.update(stand=None, n=0, gilt=None, grund=None, vergleich=None, abruf=None, fehler=None)
                    return
                r_ = preis_prognose_lauf(eid_, os.path.join(DATA, 'preis_prognose.json'), lambda e_: tor('states/' + e_), lambda: tor('config').get('country'), hole, lege,
                                         datetime.datetime.now(tz_), tz_, self.pp.setdefault('mem', {}))
                self.pp.update(r_, stand=jetzt_iso())
                if r_['fehler']:
                    self.melde('preis_prognose', 'PREIS_PROGNOSE: %s' % r_['fehler'])
            except Exception as x:   # noqa: BLE001
                self.pp.update(stand=jetzt_iso(), fehler=type(x).__name__)
            finally:
                self.pp['laeuft'] = False
        try:
            threading.Thread(target=lauf, name='preis_prognose', daemon=True).start()
        except Exception as x:   # noqa: BLE001
            self.pp.update(laeuft=False, stand=jetzt_iso(), fehler=type(x).__name__)

    def _leser_minute(self, lt, nun, an):
        """LESER_V1: der Teil von leser_minute unter der Sperre."""
        self.evcc_quelle_minute()   # EVCC_QUELLE_APP_V1
        self.pv_ersatz_minute()   # PV_ERSATZ_APP_V1
        self.pv_schnee_minute()   # PV_SCHNEE_APP_V1
        self.boersenpreis_minute()   # BOERSENPREIS_APP_V1
        self.preis_prognose_minute()   # PREIS_PROGNOSE_APP_V1
        self.pv_faktor_minute()   # PV_FAKTOR_APP_V1
        bild = []
        if not an and MELDEN and self.host is not None:   # Zweitpruefer SOLL 8: nichts an, aber eigene Dateien -- fuehrt der Rechner den Takt wieder, austragen
            eig_ = eigen_lesen()[0]
            if eig_:
                ok_r, info_r = self.leser_rechner()
                for n_ in sorted(set(eig_.values())):
                    if ok_r and (info_r.get('takte') or {}).get(n_):
                        eigen_setzen(n_, False)
        for n_ in SCHREIBER_NAMEN:
            if not an:   # SCHALTER_LEER_V1: nichts an -- nur das Hindernis schalter, keine Anfrage an Lesetor, Schreibtor oder Rechner
                h, g = ['schalter'], [self.le_schalter[2] or 'nicht an in %s' % SCHREIBER_KONFIG]
            else:
                h, g = self.leser_lage(n_, an)
            self.leser_stand(n_, h, g)
            bild.append((n_, tuple(h)))
        if an:
            mk_ = (lt.tm_year, lt.tm_yday, lt.tm_hour, lt.tm_min)
            if self.le_nachholen_minute != mk_:
                self.le_nachholen_minute = mk_
                self.leser_nachholen()
        faellig = leser_faellig(lt)
        vorbei = (nun.tm_hour, nun.tm_min) != (lt.tm_hour, lt.tm_min)
        for n_ in LESER_JOBS:
            E = self.le[n_]
            if E.get('offen') and time.time() > E['offen'][1]:
                E['offen'] = None
            if E['hindernisse'] or self.stopp.is_set():
                continue
            warum = ('Takt %02d:%02d' % (lt.tm_hour, lt.tm_min) if n_ in faellig else 'Nachholen %s' % E['offen'][0] if E.get('offen')
                     else ('Antritt' if not E.get('antritt_n') else 'Antritt %d' % (E['antritt_n'] + 1)) if self.antritt_faellig(E)
                     else 'Nachholen' if E.get('nachholen_jetzt') else None)
            if warum is None:
                continue
            if not warum.startswith('Takt') and lt.tm_min % 15 in (7, 8, 9, KERN_SLOT):   # Fenster der Kette und KERN_SLOT_FREI_V1: nur Takte
                continue
            uhr = self.le_uhr()   # die ECHTE Uhr vor jedem Lauf (Proben: le_uhr)
            vorbei = vorbei or (uhr.tm_hour, uhr.tm_min) != (lt.tm_hour, lt.tm_min)   # BUDGET_VOR_START_V1: vor JEDEM Job; vorbei bleibt vorbei
            z = None if vorbei else leser_budget(n_, uhr)
            if z is None:   # ZEITBUDGET: faellt aus, gezaehlt, Grund im Status; ein Takt wird binnen 3 Minuten nachgeholt (ausser poll_guard)
                E['ausgelassen'] += 1
                E['lauf'] = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0,
                             'fehler': 'ausgelassen: die Minute reicht nicht (Zeitbudget bis Sekunde %d)' % leser_ende(uhr)}   # RAND_KERN_V1
                if n_ != 'poll_guard' and warum.startswith('Takt') and not E.get('offen'):
                    E['offen'] = (warum, time.time() + LESER_NACHHOLEN_MIN * 60)
                continue
            self.leser_lauf(n_, warum, z)
        if bild != getattr(self, '_le_bild', None) or not 0 <= time.time() - self.le_auskunft_um < LESER_AUSKUNFT_S:
            self._le_bild = bild
            self.leser_auskunft()

    def leser_zeitstrahl_env(self, zeit):
        """LESER_V1 (3a): ist der Schreiber zeitstrahl frei, bekommt NUR dieser Schritt der Kette die schreibende Umgebung und die Schreiber-Datei
        (fuer die Dauer des Schritts) -> env oder None (wie bisher im Schatten). Wirft nie."""
        E = self.le['zeitstrahl']
        try:
            self.le_schalter = schalter_lesen()
            if 'zeitstrahl' not in self.le_schalter[1]:   # SCHALTER_LEER_V1: nicht an -- keine Anfrage
                self.leser_stand('zeitstrahl', ['schalter'], [self.le_schalter[2] or 'nicht an in %s' % SCHREIBER_KONFIG])
                return None
            self.le_rechner = (0.0, False, None)   # FRISCH_VOR_START_V1: auch vor dem schreibenden Kettenschritt
            h, g = self.leser_lage('zeitstrahl')
            self.leser_stand('zeitstrahl', h, g)
            if h:
                return None
            if E['raeumen']:
                self.leser_ablage_raeumen('zeitstrahl')
            schreiber_datei_schreiben('zeitstrahl', zeit + LESER_BIS_PLUS_S)
            return self.leser_umgebung('zeitstrahl')
        except Exception as x:   # noqa: BLE001
            schreiber_datei_weg()
            E['lauf'] = {'letzt': jetzt_iso(), 'warum': 'Kette', 'rc': None, 'dauer_s': 0.0,
                         'fehler': ('%s -- der Schritt lief im Schatten' % (str(x)[:160] if isinstance(x, SchattenFehler) else type(x).__name__))[:300]}
            return None

    # ---- MELDEN_APP_V1 (V12, SCHNITT_48): die Kette und der Kern melden
    def meldet_umgebung(self, env, mqtt):
        """MELDEN_APP_V1 (SCHNITT_48 Abschnitt 1): env (Umgebung der Kette oder des Kerns, mit ES_SCHATTEN=1) + ES_MELDET=1, ES_IN_APP=1, ZUSTAND_URL,
        SCHREIB_URL; mqtt: dazu MQTT_* vom Supervisor. -> env oder None (kein Zugang zum Broker: dann meldet der Lauf nicht)."""
        if env.get('ES_SCHATTEN') != '1':
            return None   # ES_MELDET gilt nur zusammen mit ES_SCHATTEN (Vertrag) -- nie ein Lauf ohne die Weichen der App
        tor_ = 'http://127.0.0.1:%d' % SCHREIBTOR_PORT
        env = dict(env, ES_MELDET='1', ES_IN_APP='1', ZUSTAND_URL=tor_, SCHREIB_URL=tor_)
        if mqtt and self.melde_weg()[0] == 'tor':   # MELDEWEG_V1: kein MQTT_* -- dieselben Zustaende durch das Schreibtor
            env['ES_MELDEWEG'] = 'tor'
        elif mqtt:
            menv, _g = self.stellen_mqtt()
            if not menv:
                return None
            env.update(menv)   # MQTT_* NUR fuer diesen Lauf (wie die Manager)
        return env

    def melde_frei(self, name, warum):
        """KETTE_MELDET_V1 / KERN_MELDET_V1: frische Lage (a)-(d) des Schreibers name unmittelbar vor einem meldenden Lauf (FRISCH_VOR_START_V1)
        -> True, wenn er frei ist; beim ersten Lauf nach dem Freiwerden wird die Ablage des Lesetors fuer seine Ziele geraeumt. Wirft nie."""
        E = self.le[name]
        try:
            self.le_schalter = schalter_lesen()
            if name not in self.le_schalter[1]:   # SCHALTER_LEER_V1: nicht an -- keine Anfrage
                self.leser_stand(name, ['schalter'], [self.le_schalter[2] or 'nicht an in %s' % SCHREIBER_KONFIG])
                return False
            self.le_rechner = (0.0, False, None)   # FRISCH_VOR_START_V1
            h, g = self.leser_lage(name)
            self.leser_stand(name, h, g)
            if h:
                return False
            if E['raeumen']:
                self.leser_ablage_raeumen(name)
            return True
        except Exception as x:   # noqa: BLE001 -- fail-safe: dann im Schatten
            E['lauf'] = {'letzt': jetzt_iso(), 'warum': warum, 'rc': None, 'dauer_s': 0.0,
                         'fehler': ('%s -- der Lauf rechnet im Schatten' % (str(x)[:160] if isinstance(x, SchattenFehler) else type(x).__name__))[:300]}
            return False

    def kette_meldet_env(self, name, zeit):
        """KETTE_MELDET_V1: ist der Schreiber verteiler frei, bekommt dieser Schritt der Kette die meldende Umgebung (zeitreihe, waermefelder mit
        MQTT; der verteiler mit der Schreiber-Datei 'verteiler' fuer die Dauer des Schritts) -> env oder None (wie bisher im Schatten). Wirft nie."""
        try:
            if not self.melde_frei('verteiler', 'Kette'):
                return None
            env = self.meldet_umgebung(skript_umgebung(self.tz, self.ids), name in ZULIEFERER)
            if env is None:
                self.leser_stand('verteiler', ['zugang'], ['MQTT: kein Zugang vom Supervisor'])
                return None
            if name == 'verteiler':
                schreiber_datei_schreiben('verteiler', zeit + LESER_BIS_PLUS_S)
            elif env.get('ES_MELDEWEG') == 'tor':   # MELDEWEG_V1
                schreiber_datei_schreiben('zulieferer', zeit + LESER_BIS_PLUS_S)
            return env
        except Exception as x:   # noqa: BLE001
            schreiber_datei_weg()
            self.le['verteiler']['lauf'] = {'letzt': jetzt_iso(), 'warum': 'Kette', 'rc': None, 'dauer_s': 0.0,
                                            'fehler': ('%s -- der Schritt lief im Schatten' % type(x).__name__)[:300]}
            return None

    def wp_bruecke(self):
        """WP_BRUECKE_V1 (V12): 'WP anhalten' der Seite geht an den Hauptmotor. Ist das der Motor der App, liegt die Sperre unter /data/motor; der
        Planer der App liest sie aber im Kettenheim (~/motor/wp_anhalten.json, bis U4 von der Stuetze = vom Rechner). Regel ODER: liegt die Datei
        des App-Motors, steht genau sie im Kettenheim (eigen -- die Stuetze ueberschreibt sie nicht); liegt sie nicht, verwaltet die Stuetze die Datei
        wie bisher, und eine frueher hierher gebrachte Kopie geht weg (nur, wenn sie noch unveraendert ist). -> Menge der eigenen Pfade. Wirft nie
        nach aussen; ein Fehler steht im Protokoll und die Stuetze bleibt zustaendig."""
        try:
            try:
                st_ = os.lstat(MOTOR_WP)
            except FileNotFoundError:
                st_ = None
            if st_ is not None and stat.S_ISREG(st_.st_mode) and st_.st_size <= WP_BRUECKE_MAX:
                with open(MOTOR_WP, 'rb') as f:
                    b = f.read(WP_BRUECKE_MAX + 1)
                m_ = hashlib.md5(b).hexdigest()
                if _md5_lokal(WP_BRUECKE_REL) != m_:
                    _schreiben(WP_BRUECKE_REL, b, False)
                    self.melde('wp_bruecke', 'WP_BRUECKE Sperre des Motors der App im Kettenheim (md5 %s)' % m_[:8], immer=True)
                _atomar_json(WP_BRUECKE_MERKER, {'fassung': 'WP_BRUECKE_V1', 'md5': m_})
                return {WP_BRUECKE_REL}
            if st_ is not None:
                self.melde('wp_bruecke', 'WP_BRUECKE %s ist keine Datei bis %d Bytes -- nicht uebernommen' % (MOTOR_WP, WP_BRUECKE_MAX))
            if os.path.lexists(WP_BRUECKE_MERKER):
                try:
                    m0 = json.load(open(WP_BRUECKE_MERKER, encoding='ascii')).get('md5')
                except (OSError, ValueError, AttributeError):
                    m0 = None
                if m0 and _md5_lokal(WP_BRUECKE_REL) == m0:
                    _loeschen(WP_BRUECKE_REL)
                    self.melde('wp_bruecke', 'WP_BRUECKE Sperre des Motors der App aufgehoben -- die Kopie im Kettenheim ist weg', immer=True)
                os.remove(WP_BRUECKE_MERKER)
        except Exception as x:   # noqa: BLE001
            self.melde('wp_bruecke', 'WP_BRUECKE nicht moeglich (%s)' % type(x).__name__)
        return set()

    def kette_status_schreiben(self, start, namen, dauer):
        """ABWEICHUNG_APP_V1: ~/takt/kette_status.txt im Format von takt.py kette() ('<iso> OK|FEHLER <n_ok>/<n> <dauer> s[ . <name> rc=<rc>]...'),
        damit takt.py nachholen() einen gescheiterten Lauf der Kette sieht wie auf dem Rechner. Nur wenn der verteiler meldet. Wirft nie."""
        try:
            if self.le['verteiler']['hindernisse']:
                return
            ok_, fehl = 0, []
            namen = [n_ for n_ in namen if n_ != 'zeitstrahl']   # Zweitpruefer SOLL 4: wie takt.py kette() -- zeitstrahl ist dort kein Schritt
            for n_ in namen:
                r_ = (self.schritte.get(n_) or {}).get('rc')
                if r_ == 0:
                    ok_ += 1
                else:
                    fehl.append('%s rc=%s' % (n_, r_ if isinstance(r_, int) else 'TIMEOUT'))
            t_ = '%s %s %d/%d %.1f s%s\n' % (start, 'OK' if not fehl else 'FEHLER', ok_, len(namen), dauer, (' . ' + ' . '.join(fehl)) if fehl else '')
            _schreiben(ABW_STATUS, t_.encode('ascii', 'replace'), False)
            if self.ids:
                heim_dem_nutzer(self.ids)
        except Exception as x:   # noqa: BLE001
            self.melde('abw_status', 'ABWEICHUNG Status der Kette nicht geschrieben (%s)' % type(x).__name__)

    def kette_ganz(self, warum):
        """ABWEICHUNG_APP_V1 / NACHHOLEN_V1: die ganze Kette sofort (zeitreihe, waermefelder, verteiler -- danach byd wie nach jedem Verteiler --,
        zeitstrahl), unter der Sperre, ausserhalb der Fenster des Viertels; Status im Format von takt.py. Der Aufrufer haelt die Sperre."""
        start = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
        t0 = time.time()
        self.melde('kette_ganz', 'KETTE %s: die ganze Kette jetzt' % warum, immer=True)
        self.zyklus_zaehlen('begonnen')
        namen = []
        for s_ in KETTE_SCHRITTE:
            if self.stopp.is_set():
                break
            self.lauf(kette_ganz_grenze(s_, time.time() - t0))
            namen.append(s_[0])
        if not self.stopp.is_set():
            self.zyklus_zaehlen('fertig')
        self.kette_status_schreiben(start, namen, time.time() - t0)

    def plan_auftrag_lesen(self):
        """PLAN_NACH_GERAET_V1: -> (Schluessel (mtime_ns, md5), mtime, um_ts, grund) | None (keine Datei) | raise ValueError(Grund). Ohne Verweis,
        nur eine Datei bis PLAN_AUFTRAG_MAX, Fassung PLAN_AUFTRAG_V1, um als ISO-Zeit."""
        p = os.path.join(GERAETE_MOTOR_ORDNER, PLAN_AUFTRAG_DATEI)
        try:
            fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:
            return None
        except OSError as x:
            raise ValueError('%s nicht lesbar (%s)' % (PLAN_AUFTRAG_DATEI, type(x).__name__))
        with os.fdopen(fd, 'rb') as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_size > PLAN_AUFTRAG_MAX:
                raise ValueError('%s ist keine Datei bis %d Bytes' % (PLAN_AUFTRAG_DATEI, PLAN_AUFTRAG_MAX))
            b = f.read(PLAN_AUFTRAG_MAX + 1)
        try:
            A = json.loads(b.decode('ascii'))
            um = datetime.datetime.fromisoformat(str(A.get('um'))).timestamp() if isinstance(A, dict) else None
        except (ValueError, UnicodeDecodeError, TypeError):
            raise ValueError('%s kein JSON mit Zeit' % PLAN_AUFTRAG_DATEI) from None
        if not isinstance(A, dict) or A.get('fassung') != PLAN_AUFTRAG_FASSUNG or um is None:
            raise ValueError('%s: Fassung nicht %s' % (PLAN_AUFTRAG_DATEI, PLAN_AUFTRAG_FASSUNG))
        g = ''.join(c for c in str(A.get('grund') or '') if 32 <= ord(c) < 127)[:120]
        return (st.st_mtime_ns, hashlib.md5(b).hexdigest()), st.st_mtime, um, g

    def geraet_plan_takt(self):
        """PLAN_NACH_GERAET_V1: im Faden der Kette nach abweichung_takt. Ein frischer, noch nicht erledigter Auftrag des Motors -> die ganze Kette
        jetzt (nie in den Fenstern 7..9, nie wartend auf die Sperre, hoechstens einmal je PLAN_GERAET_ABSTAND_S, nur wenn der verteiler meldet).
        Erledigt: ein verteiler-Lauf begann nach dem Ablegen. Wirft nie."""
        try:
            try:
                A = self.plan_auftrag_lesen()
            except ValueError as x:
                if self.pg.get('fehler') != str(x):
                    self.melde('plan_auftrag', 'PLAN NACH GERAET: %s' % x)
                self.pg['fehler'] = str(x)
                return
            self.pg['fehler'] = None
            if A is None:
                return
            key, mt, um, g = A
            self.pg['auftrag'] = {'um': datetime.datetime.fromtimestamp(um).astimezone().isoformat(timespec='seconds'), 'grund': g}
            if key == self.pg_erledigt:
                return
            vt_ = self.vt_gut if PLAN_GUT else self.vt_start   # GUTER_PLAN_V1: nur ein guter Lauf (meldete, rc 0) erledigt
            if vt_ is not None and vt_ > mt:   # der verteiler las den Standort nach dem Ablegen (auch der des Viertels)
                self.pg_erledigt = key
                return
            jetzt = time.time()
            if jetzt - um > PLAN_AUFTRAG_ALTER_S:
                self.pg_erledigt = key
                return
            lt_ = time.localtime()
            bis7 = ((7 - lt_.tm_min % 15) % 15) * 60 - lt_.tm_sec   # Sekunden bis zum Fenster der Viertelkette
            if lt_.tm_min % 15 in PLAN_GERAET_FENSTER or bis7 < PLAN_GERAET_VORLAUF_S or jetzt - self.pg_lauf_um < PLAN_GERAET_ABSTAND_S:
                return
            if self.le['verteiler']['hindernisse']:
                return
            if not self.kette_sperre.acquire(blocking=False):
                self.pg['ausgelassen'] += 1
                return
            try:
                self.pg_lauf_um = time.time()   # auch ein Versuch ohne Lauf zaehlt: melde_frei hoechstens einmal je PLAN_GERAET_ABSTAND_S
                if not self.melde_frei('verteiler', 'Plan nach Geraet'):   # ZP MUSS 1: nur unter der Sperre (startet ggf. Tore, TOR_EIN_FADEN_V1)
                    return
                if PLAN_GUT:   # GUTER_PLAN_V1: erledigt erst ein guter Lauf; hoechstens PLAN_GERAET_VERSUCHE Laeufe je Auftrag
                    n_ = self.pg_versuche.get(key, 0) + 1
                    self.pg_versuche = {key: n_}
                    if n_ >= PLAN_GERAET_VERSUCHE:
                        self.pg_erledigt = key
                else:
                    self.pg_erledigt = key
                self.pg['laeufe'] += 1
                self.pg['letzt'] = {'um': jetzt_iso(), 'grund': g}
                t_ = time.time()
                self.kette_ganz('Plan nach Geraet: %s' % g)
                if PLAN_GUT and self.vt_gut is not None and self.vt_gut >= t_:
                    self.pg_erledigt = key
                elif PLAN_GUT:   # ohne guten Plan: der Auftrag bleibt (noch ein Versuch) oder ist nach dem letzten Versuch erledigt -- nie still
                    w_ = 'kein Versuch mehr, es gilt der Plan des Viertels' if self.pg_erledigt == key else 'noch ein Versuch'
                    self.pg['ohne_plan'] = {'um': jetzt_iso(), 'grund': g, 'versuche': self.pg_versuche.get(key, 0), 'weiter': w_}
                    self.melde('plan_auftrag', 'PLAN NACH GERAET: Lauf ohne guten Plan (%s) -- %s' % (g[:80], w_))
            finally:
                self.kette_sperre.release()
        except Exception as x:   # noqa: BLE001 -- nie in den Faden hinein
            self.melde('plan_auftrag', 'PLAN NACH GERAET %s' % type(x).__name__)

    def abweichung_takt(self):
        """ABWEICHUNG_APP_V1: im Faden der Kette nach dem Durchgang des Viertels. Minute % 15 in ABW_MINUTEN ab Sekunde ABW_SEKUNDE, hoechstens
        einmal je Minute, nur ohne Wartezeit auf die Sperre und nur, wenn der verteiler (frisch) meldet: takt.py --abweichung entscheidet (Nachholen,
        Last, Ereignis); liegt danach ein frischer Auftrag (KETTE_AUFTRAG_V1), faehrt die App die ganze Kette. NACHHOLEN_V1: fehlt aus.verteiler
        oder aus.zeitstrahl in HA (404, HA laeuft), dieselbe Kette sofort (hoechstens einmal je 5 Minuten, nie in den Fenstern 7..9). Wirft nie."""
        try:
            lt = time.localtime()
            qm, mk = lt.tm_min % 15, (lt.tm_year, lt.tm_yday, lt.tm_hour, lt.tm_min)
            nh = [n_ for n_ in ('verteiler', 'zeitstrahl') if self.le[n_].get('nachholen_jetzt') and not self.le[n_]['hindernisse']]
            abw = qm in ABW_MINUTEN and lt.tm_sec >= ABW_SEKUNDE and self.abw.get('minute') != mk and not self.le['verteiler']['hindernisse']
            nh_ok = bool(nh) and qm not in (7, 8, 9) and not self.preise_kommen() and (self.neustart_ab is None or time.monotonic() >= self.neustart_ab)   # NACHHOLEN_V1: nie in den Fenstern der Kette (dort laeuft sie ohnehin)
            if not (abw or nh_ok):
                return
            if not self.kette_sperre.acquire(blocking=False):
                if abw:
                    self.abw['minute'] = mk
                    self.abw['ausgelassen'] += 1
                return
            try:
                if nh_ok:   # Nachholen geht vor (die ganze Kette); die Abweichung fragt fruehestens in der naechsten Minute
                    self.abw['minute'] = mk
                    for n_ in nh:
                        self.le[n_]['nachholen_jetzt'] = False
                    if 'verteiler' in nh or self.melde_frei('verteiler', 'Nachholen'):
                        self.kette_ganz('Nachholen (%s fehlt in Home Assistant)' % ' und '.join(nh))
                    else:   # nur zeitstrahl meldet: nur sein Schritt
                        self.lauf(KETTE_SCHRITTE[-1])
                    return
                self.abw['minute'] = mk
                if not self.melde_frei('verteiler', 'Abweichung'):
                    return
                _heim_weg(ABW_AUFTRAG)   # ein alter Auftrag (oder ein Verweis an seiner Stelle) gilt nie -- unlink folgt nie
                env = dict(skript_umgebung(self.tz, self.ids), ES_IN_APP='1')   # takt.py liest nur (HA ueber das Lesetor); kein Zugang zum Schreibtor
                t0 = time.time()
                rc, dauer = self.skript('takt/takt', ABW_ZEIT_S, 'takt/cron.log', 'a', (), ('--abweichung',), env=env)
                self.abw['lauf'] = {'letzt': jetzt_iso(), 'rc': rc if isinstance(rc, int) else None, 'dauer_s': dauer,
                                    'fehler': None if rc == 0 else ('Zeitlimit %d s' % ABW_ZEIT_S if not isinstance(rc, int) else 'rc %s' % rc)}
                A = None
                try:
                    with os.fdopen(_heim_datei_fd(ABW_AUFTRAG), 'rb') as f_:
                        b_ = f_.read(ABW_AUFTRAG_MAX + 1)   # Zweitpruefer KANN 12: begrenzt lesen
                    _heim_weg(ABW_AUFTRAG)
                    A = json.loads(b_.decode('ascii')) if len(b_) <= ABW_AUFTRAG_MAX else None
                except (OSError, SchattenFehler, ValueError, UnicodeDecodeError):
                    A = None
                if rc == 0 and isinstance(A, dict) and A.get('fassung') == 'KETTE_AUFTRAG_V1' and A.get('art') in ('abweichung', 'nachholen'):
                    try:
                        um = datetime.datetime.fromisoformat(str(A.get('um'))).timestamp()
                    except (TypeError, ValueError):
                        um = None
                    if um is not None and t0 - 5 <= um <= time.time() + 5:   # nur ein Auftrag DIESES Laufs
                        g_ = ''.join(c for c in str(A.get('grund') or '') if 32 <= ord(c) < 127)[:120]
                        self.abw['ausgeloest'] += 1
                        self.abw['letzt_auftrag'] = {'um': A.get('um'), 'art': A['art'], 'grund': g_}
                        self.kette_ganz('%s: %s' % ('Abweichung' if A['art'] == 'abweichung' else 'Nachholen (takt.py)', g_))
            finally:
                self.kette_sperre.release()
        except Exception as x:   # noqa: BLE001 -- nie in den Faden hinein
            self.melde('abweichung', 'ABWEICHUNG %s' % type(x).__name__)

    def kern_uebergeben(self, job, rels=None):
        """KERN_MELDET_V1: nach einem Lauf rc 0, wenn der Kern meldet -- die Ergebnisse des Kerns (EIGEN_DATEIEN['modell']) aus dem Kernheim ins
        Kettenheim, wo der Planer liest (gelesen ohne einem Verweis zu folgen, nur bei neuem Inhalt geschrieben). -> Zahl der kopierten. Wirft nie."""
        n = 0
        for rel in (EIGEN_DATEIEN['modell'] + KERN_DAZU if rels is None else rels):
            try:
                fd = _heim_datei_fd(KERN_REL + '/' + rel)
                with os.fdopen(fd, 'rb') as f:
                    b = f.read(KERN_UEBERGABE_MAX + 1)
                if len(b) > KERN_UEBERGABE_MAX:
                    raise ValueError('zu gross')
                if _md5_lokal(rel) != hashlib.md5(b).hexdigest():
                    _schreiben(rel, b, False)
                    n += 1
            except FileNotFoundError:
                continue   # noch kein Ergebnis dieses Laufs (z. B. buchung.csv) -- der Stand im Kettenheim bleibt
            except Exception as x:   # noqa: BLE001
                self.melde('kern_ueber_' + rel, 'KERN %s: %s nicht ins Kettenheim (%s)' % (job, rel, type(x).__name__))
        if n and self.ids:
            try:
                heim_dem_nutzer(self.ids)
            except (OSError, SchattenFehler) as x:
                self.melde('kern_ueber', 'KERN Kettenheim nicht dem Nutzer (%s)' % type(x).__name__)
        return n

    # ---- WAECHTER_MELDET_APP_V1 (V13, SCHNITT_49 Abschnitt 1): der Waechter meldet aus der App
    def waechter_lage(self, an, nein, wache=True):
        """WAECHTER_MELDET_APP_V1: (a)-(d) des Schreibers waechter (aus leser_lage) -- nein(wort, grund) je Hindernis. Wirft (leser_lage: gesperrt)."""
        if not WAECHTER_MELDET:   # Rueckweg-Schalter
            nein('gesperrt', 'WAECHTER_MELDET aus (start.py) -- der Waechter rechnet nur')
        try:
            with open(os.path.join(APP, 'motor', 'waechter.py'), encoding='utf-8', errors='replace') as f:
                kennt = WAECHTER_CODE_KENNUNG in f.read(8 << 20)
        except OSError:
            kennt = False
        if not kennt:
            nein('code', 'motor/waechter.py der App kennt den Marker waechter_meldet.json nicht (vor WAECHTER_V4)')
        eid, gz = waechter_ziel()
        if eid is None:
            nein('gesperrt', gz)
        if tor_fassung() < TOR_WNAMEN_AB:
            nein('schreibtor', 'Schreibtor im Abbild aelter als V4 (kennt das Ziel des Waechters nicht)')
        elif not (self.st_tor_wache() if (WAECHTER in an and wache) else self.st_tor_zustand() is not None):
            nein('schreibtor', 'Schreibtor lebt nicht')
        elif eid is not None:
            w_ = ((self.st_tor_zustand() or {}).get('schreiber') or {}).get(WAECHTER)
            zl = [z_.get('entity_id') for z_ in ((w_ or {}).get('ziele') or []) if isinstance(z_, dict)]
            if zl != [eid]:
                nein('schreibtor', 'Schreibtor kennt das Ziel %s des Waechters nicht (%s)' % (eid, str((w_ or {}).get('ziele'))[:120]))
        if self.host is not None and (WAECHTER in an or self.le_rechner[2] is not None):   # (d) wie die Leser
            ok_r, info_r = self.leser_rechner() if WAECHTER in an else self.le_rechner[1:]
            nt = (info_r.get('takte') or {}).get(WAECHTER) if ok_r else None
            if not ok_r:
                nein('rechner_unbekannt', info_r.get('grund'))
            elif not isinstance(nt, int):
                nein('rechner_unbekannt', 'Takte des Rechners ohne Zahl fuer waechter.py -- zaehlt wie ein Takt')
            elif nt:
                nein('rechner_takt', 'der Rechner fuehrt %d Takt(e) fuer motor/waechter.py' % nt)
        elif self.host is not None:
            nein('rechner_unbekannt', 'Takte des Rechners noch nicht gefragt')

    def waechter_frei(self):
        """WAECHTER_MELDET_APP_V1: frische Lage unmittelbar vor einem Lauf des Waechters, aus seinem eigenen Faden (FRISCH_VOR_START_V1): Schalter
        frisch, Takte des Rechners frisch, das Schreibtor nur gefragt (nie gestartet). -> (frei, Grund). Wirft nie."""
        try:
            sch_ = schalter_lesen()
            if WAECHTER not in sch_[1]:   # SCHALTER_LEER_V1: nicht an -- keine Anfrage
                g_ = sch_[2] or 'nicht an in %s' % SCHREIBER_KONFIG
                self.leser_stand(WAECHTER, ['schalter'], [g_])
                return False, g_
            if self.host is not None:
                self.le_rechner = (time.time(),) + tuple(lage_rechner_leser(self.host, self.port))   # FRISCH_VOR_START_V1
            h, g = self.leser_lage(WAECHTER, sch_[1], wache=False)
            self.leser_stand(WAECHTER, h, g)
            return (not h), ('; '.join(g)[:300] or None)
        except Exception as x:   # noqa: BLE001
            return False, 'Lage nicht bestimmbar (%s)' % type(x).__name__

    def waechter_vermerk(self, warum, rc, dauer, meldet, grund):
        """WAECHTER_MELDET_APP_V1: ein Lauf (auch ein rechnender) in die Auskunft: lauf {letzt, warum, rc, dauer_s, fehler, meldet, gesendet}. Wirft nie."""
        try:
            rec = {'letzt': jetzt_iso(), 'warum': warum, 'meldet': bool(meldet), 'grund': (grund or None) if not meldet else None,
                   'gesendet': waechter_gesendet() if rc is not None else None}
            if rc is None:   # kein Lauf (der Marker liess sich nicht entfernen)
                rec.update(rc=None, dauer_s=0.0, fehler=str(grund)[:300])
                self.le[WAECHTER]['lauf'] = rec
            else:
                self.leser_vermerk(WAECHTER, warum, rc, round(float(dauer), 1), WAECHTER_ZEIT_S, rec)
            self.leser_auskunft()
        except Exception as x:   # noqa: BLE001
            self.melde('waechter_vermerk', 'WAECHTER Vermerk nicht geschrieben (%s)' % type(x).__name__)

    def leser_auskunft(self):
        """LESER_V1: die Auskunft schreiber; V13 unter einer eigenen Sperre (auch der Faden des Waechters schreibt sie). Wirft nie."""
        with self.le_auskunft_sperre:
            self._leser_auskunft()

    def _leser_auskunft(self):
        """LESER_V1 (3a, 3b): /data/schreiber.json (APP_SCHREIBER_V1) atomar. Nie ein Zugang. Wirft nie."""
        try:
            da, an, sg = self.le_schalter
            _t, ok_r, info_r = self.le_rechner
            try:
                with open(os.path.join(SCHREIBTOR_DIR, 'schreibtor_zustand.json'), encoding='utf-8') as f:
                    tz_ = json.loads(f.read(1048576)).get('schreiber')
            except Exception:   # noqa: BLE001
                tz_ = None
            S, R = {}, {}
            for n_ in SCHREIBER_NAMEN:
                E = self.le[n_]
                nt = ((info_r or {}).get('takte') or {}).get(n_) if ok_r else None
                zl = [z_[1] for z_ in LESER_ZIELE[n_]]
                t_ = (tz_ or {}).get(n_) if isinstance(tz_, dict) else None
                zz = (t_ or {}).get('zaehler') if isinstance(t_, dict) else None
                S[n_] = {'an': n_ in an, 'schreibt': not E['hindernisse'], 'hindernisse': list(E['hindernisse']), 'grund': E['grund'], 'seit': E['seit'],
                         'rechner': {'takte': nt, 'um': (info_r or {}).get('um') if info_r else None}, 'lauf': E['lauf'], 'ausgelassen': E['ausgelassen'],
                         'ziele': zl, 'tor': {k_: zz.get(k_) for k_ in ('durch', 'gesperrt', 'fehler', 'letzter_durch')} if isinstance(zz, dict) else None,
                         'antritt': {'versuche': int(E.get('antritt_n') or 0), 'fertig': bool(E.get('erfolg'))}}   # ANTRITT_V1
                for z_ in zl:
                    R[z_] = 'rechner' if nt else ('app' if not E['hindernisse'] else 'niemand')
            eig_, eg_ = eigen_lesen()
            _atomar_json(SCHREIBER_STATUS, {'fassung': 'APP_SCHREIBER_V1', 'stand': jetzt_iso(), 'version': VERSION,
                                            'schalter': {'datei': bool(da), 'an': list(an), 'grund': sg}, 'schreiber': S, 'rollen': R,
                                            'melden': {'an': bool(MELDEN), 'abweichung': dict(self.abw), 'plan_nach_geraet': dict(self.pg),   # V12 MELDEN_APP_V1, ABWEICHUNG_APP_V1, EIGEN_V1; V22 PLAN_NACH_GERAET_V1
                                                       'eigen': sorted(eig_), 'eigen_grund': eg_, 'weg': self.mw['weg']}})   # weg: MELDEWEG_V1
            self.le_auskunft_um = time.time()
        except Exception as x:   # noqa: BLE001
            self.melde('leser_auskunft', 'LESER Auskunft nicht geschrieben (%s)' % type(x).__name__)

    # ---- RUECKSETZEN_V1 (Lehre P4: kein Einmal-Vermerk ohne Ruecksetzweg)
    def ruecksetzen(self):
        """beim Start des Schattens, vor allem anderen: ein Auftrag KONFIG/ruecksetzen.json wird je kennung EINMAL ausgefuehrt (erledigte Kennungen
        in /data/ruecksetzen_erledigt.json; der Konfigurationsordner ist nur lesbar). Ergebnis in self.rs (Auskunft kern_status und stellwege)."""
        try:
            a, g = ruecksetzen_lesen()
            if g:
                self.rs = {'stand': 'ungueltig', 'grund': g}
                log('RUECKSETZEN %s' % g)
                return
            if a is None:
                return
            E = ruecksetzen_erledigt()
            if E is None:
                self.rs = {'stand': 'verweigert', 'kennung': a['kennung'], 'grund': 'ruecksetzen_erledigt.json unlesbar -- nichts zurueckgesetzt'}
                log('RUECKSETZEN %s' % self.rs['grund'])
                return
            if a['kennung'] in E:
                halb = any(str(v_).startswith('begonnen') for v_ in (E[a['kennung']].get('ergebnis') or {}).values())
                self.rs = dict(E[a['kennung']], stand='abgebrochen' if halb else 'schon erledigt', kennung=a['kennung'])   # abgebrochen: neue kennung
                return
            # VERMERK_ZUERST_V1 (Nacharbeit Zweitpruefer): erst der Vermerk 'begonnen' -- laesst er sich nicht schreiben (/data voll), geschieht NICHTS
            # (die Ausnahme unten); so wirkt ein liegengebliebener Auftrag nie bei jedem Start neu.
            E[a['kennung']] = {'um': jetzt_iso(), 'ergebnis': {w: 'begonnen -- nicht zu Ende gefuehrt (neue kennung fuer einen neuen Versuch)' for w in a['was']}}
            for k in sorted(E, key=lambda k_: str(E[k_].get('um')))[:-20]:
                if k != a['kennung']:
                    del E[k]
            _atomar_json(RUECKSETZEN_ERLEDIGT, {'fassung': 'RUECKSETZEN_ERLEDIGT_V1', 'erledigt': E})
            erg = {w: (self.rs_kern() if w == 'kern_paket' else self.rs_gruppe()) for w in a['was']}
            E[a['kennung']] = {'um': jetzt_iso(), 'ergebnis': erg}
            try:
                _atomar_json(RUECKSETZEN_ERLEDIGT, {'fassung': 'RUECKSETZEN_ERLEDIGT_V1', 'erledigt': E})
            except OSError:
                pass   # die Handlung ist geschehen, der Vermerk 'begonnen' steht: kein zweites Mal
            self.rs = dict(E[a['kennung']], stand='ausgefuehrt', kennung=a['kennung'])
            for w in sorted(erg):
                log('RUECKSETZEN %s (kennung %s): %s' % (w, a['kennung'], erg[w]))
        except Exception as x:   # noqa: BLE001
            self.rs = {'stand': 'fehler', 'grund': 'Ruecksetzen gescheitert (%s)' % type(x).__name__}
            log('RUECKSETZEN %s' % self.rs['grund'])

    def rs_kern(self):
        """das Einlesen des Kern-Pakets ungeschehen machen: Kernheim (Saat, Vorfuellung, Ergebnisse, Logs), Vermerk und Auskunft-Kopien weg. Der
        Mitschnitt der App wurde nie angefasst. Derselbe Start liest danach ein vorhandenes Paket neu."""
        try:
            for p_ in [KERN_VERMERK, KERN_VERMERK + '.neu', KERN_STATUS] + [os.path.join(DATA, n_ + '.json') for n_, _r in KERN_KOPIEN]:
                if os.path.lexists(p_):   # erst der Vermerk: ein Absturz danach laesst 'nicht leer, kein Vermerk' (klarer Fehler), nie 'fertig' mit leerem Heim
                    os.remove(p_)
            kern_leeren()
            return 'zurueckgesetzt: Kernheim, Vermerk und Kopien entfernt -- ein Kern-Paket im Konfigurationsordner wird neu eingelesen'
        except OSError as x:
            return 'gescheitert (%s)' % type(x).__name__

    def rs_gruppe(self):
        """den Vermerk der einmaligen Uebernahme der Gruppe entfernen -- nur, wenn der Rechner die Gruppe nachweislich haelt (ein Marker oder ein Takt
        der Gruppe dort): dann stellt die App nichts der Gruppe und ihre Zustaende sind nicht die gueltigen. Sonst verweigert (die Zustaende der
        App gelten; eine zweite Uebernahme ueberschriebe sie, auch die Sicherung des Hausakkus)."""
        if not GRUPPE:
            return 'verweigert: die Gruppe ist in dieser App aus'
        if not os.path.lexists(GRUPPE_UEBERNAHME):
            return 'nichts zu tun: kein Vermerk'
        if self.host is None:   # OHNE_RECHNER_V1
            return 'verweigert: ohne Rechner (Option stuetze_von leer) gibt es keine Zustaende zum neu Uebernehmen -- die Zustaende der App gelten'
        try:
            _ok, info = lage_rechner_gruppe(self.host, self.port)
            haelt = any(e_.get('hindernis') is True for e_ in info['stellwege'].values()) or ((info.get('takte') or {}).get('gruppe') or 0) > 0
            if not haelt:
                return ('verweigert: der Rechner haelt die Gruppe nicht nachweislich (%s) -- die Zustaende der App gelten' % (
                    info.get('grund') or 'kein Marker, kein Takt der Gruppe'))[:300]
            os.remove(GRUPPE_UEBERNAHME)
            return 'zurueckgesetzt: Vermerk entfernt -- beim naechsten scharfen Lauf uebernimmt die App die Zustaende der Gruppe neu vom Rechner'
        except Exception as x:   # noqa: BLE001
            return 'gescheitert (%s)' % type(x).__name__

    # ---- ANMELDEPROBE_V1 (N5): lesende Anmeldung am Wechselrichter ueber das Schreibtor (GET /gen24/api/commands/Login ist dort immer erlaubt)
    def gen24_anmeldeprobe(self, lt):
        """Zur Minute % 15 == PROBE_MINUTE, solange die Gruppe eingerichtet ist und das Schreibtor ein Gen24-Ziel hat: eine Anmeldung, lesend.
        Ergebnis in der Auskunft (gruppe.anmeldeprobe {um, ok, status, grund}). Nach einer Ablehnung (401) keine weitere Probe bis zum Neustart
        des Schreibtors (kein Aussperren am Geraet durch wiederholte Fehlversuche). Wirft nie."""
        try:
            if lt.tm_min % 15 != PROBE_MINUTE or not self.gen24.get('an') or self.probe_halt == self.st_tor_start:
                return
            if not self.kette_sperre.acquire(blocking=False):
                return
            try:
                if self.st_tor_zustand() is None:   # nie selbst starten: ohne eingerichteten Stellweg haelt stellen_lage das Tor aus
                    self.gen24_probe = {'um': jetzt_iso(), 'ok': False, 'status': None, 'grund': 'Schreibtor laeuft nicht'}
                    return
                try:
                    with _OHNE_PROXY.open('http://127.0.0.1:%d/gen24/api/commands/Login' % SCHREIBTOR_PORT, timeout=PROBE_ZEIT_S) as r:
                        r.read(65536)
                        st_ = r.status
                except urllib.error.HTTPError as x:
                    st_ = x.code
                ok = st_ == 200
                self.gen24_probe = {'um': jetzt_iso(), 'ok': ok, 'status': st_, 'grund': None if ok else (
                    'Anmeldung abgelehnt (401) -- Zugang in gen24.json pruefen; keine weitere Probe bis zum Neustart des Schreibtors' if st_ == 401
                    else 'Gen24-Ziel nicht eingerichtet (403)' if st_ == 403 else 'HTTP %s' % st_)}
                if st_ == 401:
                    self.probe_halt = self.st_tor_start
            except Exception as x:   # noqa: BLE001
                self.gen24_probe = {'um': jetzt_iso(), 'ok': False, 'status': None, 'grund': 'nicht erreichbar (%s)' % type(x).__name__}
            finally:
                self.kette_sperre.release()
            self.melde('gen24_probe', 'STELLEN Gruppe Anmeldeprobe am Wechselrichter: %s' % ('gelungen' if self.gen24_probe['ok'] else self.gen24_probe['grund']))
            self.stellen_auskunft()
        except Exception:   # noqa: BLE001
            pass

    # ---- Schreibtor (basis/schreibtor.py, eigener Prozess, Zugang ueber eine Pipe wie das Lesetor)
    def st_tor_zustand(self):
        if self.st_tor is None or self.st_tor.poll() is not None:
            return None
        try:
            with _OHNE_PROXY.open('http://127.0.0.1:%d/schreibtor/zustand' % SCHREIBTOR_PORT, timeout=5) as r:
                d = json.loads(r.read().decode('utf-8'))
            return d if isinstance(d, dict) and str(d.get('version', '')).startswith('SCHREIBTOR') else None
        except Exception:   # noqa: BLE001
            return None

    def st_tor_starten(self):
        os.makedirs(SCHREIBTOR_DIR, mode=0o700, exist_ok=True)
        os.chmod(SCHREIBTOR_DIR, 0o700)
        env = {'PATH': pfad_ohne_influx(), 'HOME': SCHREIBTOR_DIR, 'PYTHONDONTWRITEBYTECODE': '1', 'LANG': 'C.UTF-8', 'PYTHONPATH': APP}
        if self.tz:
            env['TZ'] = self.tz
        r_, w_ = os.pipe()
        cmd = [PY, '-B', os.path.join(APP, 'basis', 'schreibtor.py'), '--dienst', '--ziel', SUP + '/core', '--zugang-fd', str(r_),
               '--anlage', os.path.join(DATA, 'anlage'), '--scharf-datei', SCHREIBTOR_SCHARF, '--kanal', SCHREIBTOR_DIR, '--port', str(SCHREIBTOR_PORT)]
        if GERAETE_TREIBER and tor_fassung() >= TOR_GERAETE_AB:   # RUECKZUG_V1: das Tor (V5) liest die Basis des Treibers fuer den Rueckzug einer Zahl
            cmd += ['--geraete-heim', KETTE]
        if LESER and tor_fassung_ok():   # LESER_V1: Schreibtor V3 (ZUSTAND_V1) liest die Schreiber-Datei je Anfrage frisch; TOR_FASSUNG_V1: ein aelteres Tor startet wie in V10
            cmd += ['--schreiber-datei', SCHREIBTOR_SCHREIBER]
            if WAECHTER_MELDET and tor_fassung() >= TOR_WNAMEN_AB:   # WAECHTER_MELDET_APP_V1: das Tor (V4, WNAMEN_V1) kennt das Ziel des Waechters
                cmd += ['--waechter-namen', WAECHTER_NAMEN]
        g24, g24_grund = gen24_lage() if GRUPPE else (None, 'Schalter GRUPPE aus')   # GRUPPE_GEN24_V1: Zugang bei jedem Start des Tors frisch
        gr_, gw_ = (os.pipe() if g24 else (None, None))
        if g24:   # das Passwort nur ueber eine zweite Pipe (--gen24-fd), nie Umgebung, Argument, Datei oder Log
            cmd += ['--gen24-host', g24['host'], '--gen24-user', g24['user'], '--gen24-fd', str(gr_)]
        self.gen24 = {'an': bool(g24), 'grund': g24_grund}
        try:
            self.st_tor = subprocess.Popen(cmd, env=env, cwd=SCHREIBTOR_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                           text=True, errors='replace', pass_fds=(r_,) + ((gr_,) if gr_ is not None else ()))
        except BaseException:
            os.close(w_)
            if gw_ is not None:
                os.close(gw_)
            raise
        finally:
            os.close(r_)
            if gr_ is not None:
                os.close(gr_)
        try:
            b_ = self.tk.encode('utf-8')
            while b_:
                b_ = b_[os.write(w_, b_):]
        except OSError:
            pass
        finally:
            os.close(w_)
        if gw_ is not None:   # GRUPPE_GEN24_V1
            try:
                b_ = g24.pop('passwort').encode('ascii')
                while b_:
                    b_ = b_[os.write(gw_, b_):]
            except OSError:
                pass
            finally:
                os.close(gw_)
            self.melde('gen24', 'STELLEN Schreibtor mit Gen24-Ziel (Zugang aus %s, Passwort ueber eine Pipe)' % GEN24_KONFIG)
        else:
            self.melde('gen24', 'STELLEN Schreibtor ohne Gen24-Ziel: %s' % g24_grund)
        self.st_tor_start = time.time()

        def weiterreichen(p):
            for z in p.stdout:
                z = z.rstrip('\n')
                if z:
                    log('SCHREIBTOR %s' % z[:300], quelle='schreibtor')   # PROTOKOLL_V1
        threading.Thread(target=weiterreichen, args=(self.st_tor,), name='schreibtor_log', daemon=True).start()

    def st_tor_wache(self):
        """-> True, wenn das Schreibtor lebt und antwortet; startet es (Pause waechst bei Startfehlern wie beim Lesetor)."""
        if self.stopp.is_set():
            return False
        if self.st_tor is not None and self.st_tor.poll() is not None:
            self.st_tor_pause = min(self.st_tor_pause * 3, TOR_PAUSE_MAX_S) if self.st_tor.returncode == 2 else TOR_NEUSTART_S
            self.melde('schreibtor', 'STELLEN Schreibtor beendet (rc %s) -- Neustart in %d s' % (self.st_tor.returncode, self.st_tor_pause))
            self.st_tor = None
        if self.st_tor is None and time.time() - self.st_tor_start >= self.st_tor_pause:
            self.st_tor_starten()
            for _i in range(50):
                if self.st_tor_zustand() is not None or self.st_tor.poll() is not None or self.stopp.is_set():
                    break
                time.sleep(0.2)
        z = self.st_tor_zustand()
        if z is not None:
            self.st_tor_pause = TOR_NEUSTART_S
        return z is not None

    def st_tor_stoppen(self):
        t = self.st_tor
        self.st_tor = None
        self.st_tor_start, self.st_tor_pause = 0.0, TOR_NEUSTART_S   # gewollt gestoppt: der naechste Bedarf startet sofort (keine Pause)
        if t is not None and t.poll() is None:
            t.terminate()
            try:
                t.wait(timeout=5)
            except subprocess.TimeoutExpired:
                t.kill()
                t.wait()


# ---------------------------------------------------------------- STELLEN_V1: Lage (a)-(d), scharf-Datei, MQTT (Module, fuer die Proben einzeln)
def lage_eingerichtet(ad):
    """(a) d2 nicht in nicht_scharf des App-Standorts, (b) Steller eigen (basis.anlage.stellweg) -> (bool, Grund oder None)."""
    try:
        d = json.load(open(os.path.join(ad, 'anlage.json'), encoding='utf-8'))
        ns = t4_nicht_scharf(d, ad)   # T4_NIEMAND_V1
        if not isinstance(d, dict) or not isinstance(ns, dict):
            return False, 'Standort ohne nicht_scharf'
        if STELLWEG_APP in ns:
            return False, 'd2 ist in der App nicht scharf eingerichtet (nicht_scharf)'
        os.environ['ANLAGE_DIR'] = ad
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import anlage as a_
        a_.neu_laden()
        st_ = a_.stellweg(STELLWEG_APP).get('steller')
        if st_ != 'eigen':
            return False, 'Steller von d2 ist %s, nicht eigen' % str(st_)[:20]
        return True, None
    except Exception as x:   # noqa: BLE001
        return False, 'Standort nicht lesbar (%s)' % type(x).__name__


def lage_motor(data):
    """(c) Schluessel des App-Motors liegt; kein Not-Aus; scharf.json laesst d2 nach Plan (basis.treiber.sperre_lesen, kaputt = aus).
    -> (ok, Grund oder None, gesperrt): gesperrt nur bei Not-Aus oder "nicht nach Plan" (Nutzer-Sperre); ein fehlender Schluessel ist keine Sperre."""
    try:
        if not stat.S_ISREG(os.lstat(os.path.join(data, 'motor', '.schluessel')).st_mode):
            return False, 'Schluessel des Motors ist keine Datei', False
    except OSError:
        return False, 'kein Schluessel des Motors der App (ohne ihn wirkt der Not-Aus der Seite nicht)', False
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import treiber as t_
        sp = t_.sperre_lesen(home=data)
    except Exception as x:   # noqa: BLE001
        return False, 'Sperre nicht lesbar (%s)' % type(x).__name__, False
    if sp.get('not_aus'):   # ZP_V1: eine kaputte Not-Aus-Datei (seit None) ist ein Fehler, keine Nutzer-Sperre
        return False, 'Akku-Steuerung angehalten (%s)' % ('Not-Aus' if sp['not_aus'].get('seit') else str(sp['not_aus'].get('grund') or 'Not-Aus')[:60]), bool(sp['not_aus'].get('seit'))
    if sp.get('alle_aus'):   # kaputte oder fremde scharf.json: alle aus (fail-safe), ein Fehler -- keine Nutzer-Sperre
        return False, 'nicht nach Plan: %s' % str(sp['alle_aus'])[:80], False
    if STELLWEG_APP in (sp.get('aus') or {}):
        return False, 'd2 nicht nach Plan (Seite)', True
    return True, None, False


RECHNER_DATEI = 'rechner.json'   # OHNE_RECHNER_V2: {"adresse": "host:port"} des Rechners, der bis U4 die Stuetze war (C2 ohne-stuetze legt sie ab)


def evcc_da():
    """EVCC_WEG_V1: gibt es eine evcc-Adresse? 'ja' (auch eine kaputte Datei) | 'nein' -- dann meldet motor/waechter.py (V16) kein 'evcc antwortet nicht'. Geht als ES_EVCC an ihn."""
    return 'ja' if os.path.lexists(konfig_datei('evcc.json')) else 'nein'


def rechner_da(o):
    """WAECHTER_OHNE_TABELLE_V1 (Paket P2): gibt es an diesem Standort einen Rechner? -> 'ja' (Option stuetze_von gesetzt oder KONFIG/rechner.json
    liegt, auch kaputt -- dann meldet der Rechner, nie zwei Melder) | 'nein' (die Integration meldet). Geht als ES_RECHNER an motor/waechter.py (V13)."""
    return 'ja' if str(o.get('stuetze_von') or '').strip() or rechner_adresse() is not None else 'nein'


def rechner_adresse():
    """OHNE_RECHNER_V2: KONFIG/rechner.json -> (host, port), None (keine Datei: an diesem Standort kein Rechner) oder 'kaputt'. Wirft nie."""
    p = os.path.join(KONFIG, RECHNER_DATEI)
    if not os.path.lexists(p):
        p = os.path.join(KONFIG, UMZUG_DIR, RECHNER_DATEI)   # UMZUG_APP_V1: mitverschoben heisst nicht abgeschaltet -- der Rechner zaehlt weiter
        if not os.path.lexists(p):
            return None
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.read(4096))
        m = re.fullmatch(r'([A-Za-z0-9.-]{1,253}):([0-9]{1,5})', str(d.get('adresse') if isinstance(d, dict) else ''))
        if not m or not 1 <= int(m.group(2)) <= 65535:
            return 'kaputt'
        return m.group(1), int(m.group(2))
    except (OSError, ValueError, UnicodeDecodeError):
        return 'kaputt'


def lage_rechner(host, port):
    """(d) mit stuetze_von wie V13 (_lage_rechner_echt). OHNE_RECHNER_V3 (Zweitpruefer MUSS 1/2): ohne stuetze_von (U4 erklaert) fragt die App den
    Rechner aus rechner.json wie V13 -- jede Ablehnung, jeder Timeout, eine kaputte Datei zaehlt wie ein Marker. Frei ohne ihn nur, wenn keine
    rechner.json liegt: die nimmt erst der Akt U5 (e5812d, nach dem Stopp seines Motors) weg -- mit Grund in der Auskunft."""
    if host is not None:
        return _lage_rechner_echt(host, port)
    info = {'hindernis': None, 'grund': None, 'um': jetzt_iso(), 'ohne_rechner': True}
    ra = rechner_adresse()
    if ra is None:
        return True, dict(info, hindernis=False, grund='OHNE_RECHNER_V3: kein Rechner (keine rechner.json -- nach U5 oder Standort ohne Rechner) -- (d) gilt als erfuellt')
    if ra == 'kaputt':
        return False, dict(info, grund='rechner.json unbrauchbar -- zaehlt wie ein Marker')
    ok, inf = _lage_rechner_echt(*ra)   # OHNE_RECHNER_V3: jede Ablehnung, jeder Timeout zaehlt wie ein Marker (Motor-Neustart, Firewall, neue Adresse)
    return ok, dict(inf, rechner_aus_datei=True)


def _lage_rechner_echt(host, port):
    """(d) MARKER_V1 des Rechners, frisch -> (ok, {hindernis, grund, um}). ok nur bei 200, Schnittstelle 1, fassung MARKER_V1 und
    stellwege.d2.hindernis is False; alles andere zaehlt wie ein Marker (fail-safe)."""
    info = {'hindernis': None, 'grund': None, 'um': None}
    try:
        with _OHNE_PROXY.open('http://%s:%d/api/v1/marker' % (host, port), timeout=MARKER_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('HTTP %s' % r.status)
            d = json.loads(r.read(262144).decode('utf-8'))
        if not isinstance(d, dict) or d.get('schnittstelle') != 1 or d.get('fassung') != 'MARKER_V1':
            raise ValueError('keine Auskunft MARKER_V1')
        e = (d.get('stellwege') or {}).get(STELLWEG_APP) if isinstance(d.get('stellwege'), dict) else None
        if not isinstance(e, dict) or not isinstance(e.get('hindernis'), bool):
            raise ValueError('d2 fehlt in der Auskunft')
        info['um'] = d.get('um') if isinstance(d.get('um'), str) else None
        info['hindernis'] = e['hindernis']
        if e['hindernis'] is not False:
            info['grund'] = 'Hindernis: %s' % ''.join(c for c in str(e.get('grund') or 'Marker da') if c.isprintable())[:120]
            return False, info
        return True, info
    except urllib.error.HTTPError as x:
        info['grund'] = 'Auskunft unbekannt (HTTP %s) -- zaehlt wie ein Marker' % x.code
    except Exception as x:   # noqa: BLE001
        info['grund'] = 'Auskunft unbekannt (%s) -- zaehlt wie ein Marker' % (str(x)[:80] if isinstance(x, ValueError) else type(x).__name__)
    return False, info


def scharf_datei_weg():
    """ZP_V1 (SOLL-2): die scharf-Datei des Schreibtors weg -> True, wenn sie nicht (mehr) da ist. Wirft nie."""
    try:
        os.unlink(SCHREIBTOR_SCHARF)
    except FileNotFoundError:
        pass
    except OSError:
        return False
    return not os.path.lexists(SCHREIBTOR_SCHARF)


def stellen_reste_raeumen(rels=None, scharf=True):
    """STELLEN_V1 / ZP_V1 (KANN-1): scharf-Datei und alle abgeleiteten Freigaben im Kettenheim weg (auch Verweise; unlink folgt nie) -> Liste der
    Namen, die bleiben. Unabhaengig von STELLEN und vom Schatten -- dienst() ruft sie VOR T4 (Reste eines Absturzes zaehlen sonst als Marker). Wirft nie."""
    bleibt = [] if (not scharf or scharf_datei_weg()) else ['schreibtor/scharf.json']   # ZP S2: scharf=False laesst sie dem laufenden Lauf
    if LESER and rels is None and scharf and not schreiber_datei_weg():   # LESER_V1: Start, Stopp, Faden beendet, dienst() vor T4 -- nie eine Schreiber-Datei zurueck
        bleibt.append('schreibtor/schreiber.json')
    if not os.path.isdir(KETTE) or os.path.islink(KETTE):
        return bleibt
    if rels is None and GERAETE_TREIBER:   # GERAETE_TREIBER_V1: alle -- dazu die Marker der Geraete
        alle_ = tuple(ABGELEITET_ALLE) + tuple(geraete_marker_rels())
    else:
        alle_ = ABGELEITET_ALLE
    for rel in (alle_ if rels is None else rels):   # GRUPPE_GEN24_V1: ohne rels auch die der Gruppe
        try:
            _heim_weg(rel)
        except Exception:   # noqa: BLE001
            pass
        try:
            os.lstat(os.path.join(KETTE, rel))
            bleibt.append(rel)
        except FileNotFoundError:
            pass
        except OSError:
            bleibt.append(rel)
    if rels is None and GERAETE_TREIBER and geraete_merker():   # GERAETE_TREIBER_V1: der Merker nennt danach nur, was noch liegt
        try:
            geraete_merker_setzen({r_ for r_ in bleibt if _GERAETE_MARKER.match(r_)})
        except OSError:
            pass
    return bleibt


def eigen_schluessel_lage(d, konfig=None):
    """EIGEN_SCHLUESSEL_V1: (an, Grund). an genau dann, wenn der Standort ein eigener ist (t4_art 'eigen'; am Pruefstandort rechnet und stellt
    die App nie -- dort bleibt T4 ohne Schluessel) und es KEINEN Rechner gibt: im
    Konfigurationsordner weder .motor_schluessel noch rechner.json -- beide legt nur ein eigener Rechner dorthin (schluessel_anlegen --app,
    app_standort). Dann gibt es niemanden, der den Schluessel des Schreibwegs anlegt: die App legt ihn selbst an. Mit Rechner (Referenzstandort)
    gilt SCHLUESSEL_APP_V1 unveraendert. Liest nur zwei lexists, wirft nie."""
    konfig = konfig or KONFIG
    if not EIGEN_SCHLUESSEL:
        return False, 'Schalter aus'
    if not (isinstance(d, dict) and (t4_art(d) == 'eigen' or (UEBERNAHME_APP and t4_art(d) == 'pruefstandort'))):   # UEBERNAHME_APP_V1: auch am Pruefstandort
        return False, 'kein eigener Standort'
    try:
        if os.path.lexists(os.path.join(konfig, '.motor_schluessel')):
            return False, 'Schluessel vom Rechner im Konfigurationsordner'
        if os.path.lexists(os.path.join(konfig, 'rechner.json')):
            return False, 'eigener Rechner (rechner.json)'
    except (OSError, ValueError):
        return False, 'Konfigurationsordner nicht lesbar'
    return True, 'Standort ohne Rechner'


def eigen_schluessel_legen(data):
    """EIGEN_SCHLUESSEL_V1: data/motor/eigen.schluessel einmal anlegen (64 Hex aus secrets + Zeilenende, 0600, O_EXCL) und behalten; dieselben
    Bytes nach data/motor/.schluessel (0600, atomar). -> (Bytes oder None, Klartext fuers Protokoll -- nie der Inhalt)."""
    import secrets
    md = os.path.join(data, 'motor')
    os.makedirs(md, exist_ok=True)
    e, z = os.path.join(md, EIGEN_SCHLUESSEL_DATEI), os.path.join(md, '.schluessel')
    if UMZUG_LAGE['offen']:   # UMZUG_APP_V1: der Umzug blieb stecken -- der liegende Schluessel des letzten Starts gilt weiter, nicht der eines frueheren Umzugs
        try:
            with open(z, 'rb') as f:
                b_ = f.read(200)
            if SCHLUESSEL_FORM.match(b_):
                _umzug_ablegen(e, b_, 0o600)
        except OSError:
            pass
    neu, b, da = False, None, os.path.lexists(e)
    if da and stat.S_ISREG(os.lstat(e).st_mode):   # SCHLUESSEL_HEILT_V1 (P1-C44): nach einem Stromausfall leer oder halb -- aus der zweiten Datei, sonst ein neuer (die Discovery gibt ihn weiter)
        with open(e, 'rb') as f:
            if SCHLUESSEL_FORM.match(f.read(200)) is None:
                os.unlink(e)
                da = False
                try:
                    with open(z, 'rb') as g:
                        b = g.read(200)
                except OSError:
                    pass
                b = b if b and SCHLUESSEL_FORM.match(b) else None
    if da:
        if not stat.S_ISREG(os.lstat(e).st_mode):
            return None, 'eigener Schluessel: %s ist keine Datei (bleibt; kein Schluessel)' % EIGEN_SCHLUESSEL_DATEI
        with open(e, 'rb') as f:
            b = f.read(200)
    else:
        if b is None and UMZUG_LAGE['offen']:   # nie ein neuer: die Integration kennte ihn nicht
            return None, 'Umzug offen und kein liegender Schluessel'
        b = b or (secrets.token_hex(32) + '\n').encode('ascii')
        fd = os.open(e, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, 'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        neu = True
    try:
        with open(z, 'rb') as f:
            if f.read(200) == b and stat.S_IMODE(os.lstat(z).st_mode) == 0o600 and stat.S_ISREG(os.lstat(z).st_mode):
                return b, 'Schluessel des Motors: eigener der App liegt (Standort ohne Rechner)'
    except OSError:
        pass
    if os.path.islink(z):
        os.unlink(z)
    try:
        os.unlink(z + '.neu')
    except FileNotFoundError:
        pass
    fd = os.open(z + '.neu', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(b)
    os.replace(z + '.neu', z)
    return b, 'Schluessel des Motors: eigener der App %s (Standort ohne Rechner; die Discovery gibt ihn an die Integration)' % ('neu angelegt' if neu else 'gelegt')


def eigen_schluessel_t4(d, data_dir, konfig=None):
    """EIGEN_SCHLUESSEL_V1 fuer T4: der Schluessel unter data_dir/motor ist der eigene der App (Lage an, beide Dateien regulaer und gleich)."""
    if not eigen_schluessel_lage(d, konfig)[0]:
        return False
    try:
        e, z = os.path.join(data_dir, 'motor', EIGEN_SCHLUESSEL_DATEI), os.path.join(data_dir, 'motor', '.schluessel')
        if not (stat.S_ISREG(os.lstat(e).st_mode) and stat.S_ISREG(os.lstat(z).st_mode)):
            return False
        with open(e, 'rb') as f1, open(z, 'rb') as f2:
            a = f1.read(200)
            return a == f2.read(200) and bool(SCHLUESSEL_FORM.match(a))
    except OSError:
        return False


def schluessel_ableiten(ad, data=None, konfig=None):
    """SCHLUESSEL_APP_V1: data/motor/.schluessel = konfig/.motor_schluessel, genau wenn d2 in der App eingerichtet ist (APP_T4_V5 am Standort ad);
    sonst weg. -> Klartext fuers Protokoll (nie der Inhalt). Wirft nie; im Zweifel kein Schluessel (dann stellt die App nicht, (c))."""
    data, konfig = data or DATA, konfig or KONFIG
    z = os.path.join(data, 'motor', '.schluessel')
    EIGEN_LAGE['an'] = False   # EIGEN_SCHLUESSEL_V1: je Ableitung neu

    def weg(grund):
        try:
            if os.path.lexists(z):
                if os.path.isdir(z) and not os.path.islink(z):
                    return 'Schluessel des Motors: %s -- dort liegt ein Ordner (bleibt; T4 entscheidet)' % grund
                os.unlink(z)
                return 'Schluessel des Motors entfernt: %s' % grund
        except OSError as x:
            return 'Schluessel des Motors nicht entfernt (%s): %s' % (type(x).__name__, grund)
        return 'kein Schluessel des Motors: %s' % grund
    try:
        if not (STELLEN and SCHLUESSEL_APP):
            return weg('Schalter aus')
        try:
            d = json.load(open(os.path.join(ad, 'anlage.json'), encoding='utf-8'))
            k = json.load(open(os.path.join(ad, 'katalog.json'), encoding='utf-8'))
        except (OSError, ValueError) as x:
            return weg('Standort nicht lesbar (%s)' % type(x).__name__)
        e_an, _e_grund = eigen_schluessel_lage(d, konfig)   # EIGEN_SCHLUESSEL_V1: Standort ohne Rechner -- der eigene Schluessel der App
        if e_an:
            b_, txt_ = eigen_schluessel_legen(data)
            if b_ is None:
                return weg(txt_)
            EIGEN_LAGE['an'] = True
            return txt_
        if not (isinstance(d, dict) and isinstance(k, dict) and isinstance(t4_nicht_scharf(d, ad), dict) and t4_art(d) == 'eigen'
                and (t4_eingerichtet(d, k) or (GRUPPE and t4_gruppe(d, k)))):   # ZP K2; GRUPPE_GEN24_V1: auch fuer die Gruppe: ohne nicht_scharf-Objekt verweigert T4 ohnehin -- dann auch kein Schluessel
            return weg('d2 ist in der App nicht eingerichtet')
        q = os.path.join(konfig, '.motor_schluessel')
        try:
            if not stat.S_ISREG(os.lstat(q).st_mode):
                return weg('im Konfigurationsordner keine Datei .motor_schluessel')
            with open(q, 'rb') as f:
                b = f.read(200)
        except OSError:
            return weg('im Konfigurationsordner kein .motor_schluessel (schluessel_anlegen.py --app)')
        if not SCHLUESSEL_FORM.match(b):
            return weg('.motor_schluessel im Konfigurationsordner in falscher Form')
        try:
            with open(z, 'rb') as f:
                if f.read(200) == b and stat.S_IMODE(os.lstat(z).st_mode) == 0o600 and stat.S_ISREG(os.lstat(z).st_mode):
                    return 'Schluessel des Motors: liegt (d2 eingerichtet)'
        except OSError:
            pass
        os.makedirs(os.path.dirname(z), exist_ok=True)
        if os.path.islink(z):
            os.unlink(z)
        try:
            os.unlink(z + '.neu')   # ZP K3: eine alte .neu (fremder Modus) nie weiterverwenden
        except FileNotFoundError:
            pass
        fd = os.open(z + '.neu', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        os.fchmod(fd, 0o600)   # ZP K3: Modus vor dem Schreiben
        with os.fdopen(fd, 'wb') as f:
            f.write(b)
        os.replace(z + '.neu', z)
        return 'Schluessel des Motors gelegt (d2 eingerichtet; derselbe wie Rechner und Integration)'
    except Exception as x:   # noqa: BLE001
        return weg('Fehler beim Ableiten (%s)' % type(x).__name__)


def scharf_datei_schreiben(grund, stellwege=None, bis_s=None):
    """STELLEN_V1: scharf-Datei des Schreibtors (Fassung 1), bis = jetzt + SCHARF_BIS_S (<= 1800), atomar, 0600 root.
    GRUPPE_GEN24_V1: stellwege (Vorgabe d2) und bis_s (Zeitlimit des Laufs + Rand, <= 1800)."""
    os.makedirs(SCHREIBTOR_DIR, mode=0o700, exist_ok=True)
    bis = time.time() + min(SCHARF_BIS_S, 1800.0)
    if bis_s is not None:   # GRUPPE_GEN24_V1
        bis = time.time() + min(float(bis_s), 1800.0)
    d = {'fassung': 1, 'stellwege': {s_: {'scharf': True, 'bis': bis, 'grund': grund} for s_ in (stellwege or (STELLWEG_APP,))}}
    fd = os.open(SCHREIBTOR_SCHARF + '.neu', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        f.write(json.dumps(d, ensure_ascii=True) + '\n')
    os.replace(SCHREIBTOR_SCHARF + '.neu', SCHREIBTOR_SCHARF)


# ---------------------------------------------------------------- GRUPPE_GEN24_V1: Lage, Takte, Zugang (Module, fuer die Proben einzeln)
def gruppe_faellig(lt):
    """GRUPPE_GEN24_V1: die Laeufe der Gruppe in dieser Minute, wie ~/motor/takte.txt des Rechners (Reihenfolge: byd, deckel, Polls, Wecker)."""
    m_, h_ = lt.tm_min, lt.tm_hour
    jobs = []
    if m_ % 15 == 0:
        jobs.append('byd')        # 0-59/15 byd_manager --scharf --cron
    if m_ % 5 == 0:
        jobs.append('deckel')     # */5 deckel_manager --cron
    if h_ == 6 and m_ in (15, 20, 25):
        jobs.append({15: 'poll_byd', 20: 'poll_config', 25: 'poll_backup'}[m_])   # 06:15 / 06:20 / 06:25
    jobs.append('wecker')         # * * * * * auto_wecker --cron (er selbst laesst die Minute 0 je Viertel aus)
    return jobs


def gen24_lage():
    """GRUPPE_GEN24_V1: KONFIG/gen24.json = {"host": "HOST[:PORT]", "user": "customer", "passwort": "..."} (0600) -> (dict oder None, Grund oder None).
    Host: privates IPv4 (RFC 1918) oder ein Name, ohne Schema, Pfad oder Zugang (Sperre H: die Adresse nie im Code); das Passwort ASCII 33..126
    (so nimmt es das Schreibtor, --gen24-fd). Nie ein Wert im Grund."""
    p = os.path.join(KONFIG, GEN24_KONFIG)
    try:
        st_ = os.lstat(p)
    except FileNotFoundError:
        return None, '%s fehlt im Konfigurationsordner der App -- die Gruppe ist nicht stellbar' % GEN24_KONFIG
    except OSError as x:
        return None, '%s nicht lesbar (%s) -- die Gruppe ist nicht stellbar' % (GEN24_KONFIG, type(x).__name__)
    if not stat.S_ISREG(st_.st_mode):
        return None, '%s ist keine Datei (Verweis?) -- die Gruppe ist nicht stellbar' % GEN24_KONFIG
    if st_.st_mode & 0o077:
        return None, '%s ist fuer andere lesbar -- Rechte 0600 setzen; die Gruppe ist nicht stellbar' % GEN24_KONFIG
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.read(4096))
    except (OSError, ValueError, UnicodeDecodeError) as x:
        return None, '%s unlesbar (%s) -- die Gruppe ist nicht stellbar' % (GEN24_KONFIG, type(x).__name__)
    if not isinstance(d, dict) or set(d) - {'host', 'user', 'passwort'}:
        return None, '%s ungueltig (erwartet {"host", "user", "passwort"}) -- die Gruppe ist nicht stellbar' % GEN24_KONFIG
    h, u, pw = d.get('host'), d.get('user', 'customer'), d.get('passwort')
    m = GEN24_HOST.match(h) if isinstance(h, str) else None
    ok_h = False
    if m and (not m.group(2) or 1 <= int(m.group(2)) <= 65535):
        try:
            ip_ = ipaddress.IPv4Address(m.group(1))
        except ValueError:
            ip_ = None
        if ip_ is not None:
            ok_h = any(ip_ in n_ for n_ in PRIVAT) or (os.environ.get('ES_GEN24_LOOPBACK') == '1' and ip_.is_loopback)   # ES_: nur Proben
        else:
            ok_h = bool(HOST_NAME.match(m.group(1))) and not re.fullmatch(r'[0-9.]+', m.group(1))
    if not ok_h:
        return None, '%s: host ungueltig (privates IPv4 oder Name, ohne Schema und Pfad) -- die Gruppe ist nicht stellbar' % GEN24_KONFIG
    if not isinstance(u, str) or not GEN24_USER.match(u):
        return None, '%s: user ungueltig -- die Gruppe ist nicht stellbar' % GEN24_KONFIG
    if not isinstance(pw, str) or not 1 <= len(pw) <= 200 or any(not 33 <= ord(c) <= 126 for c in pw):
        return None, ('%s: passwort fehlt oder hat Zeichen ausserhalb ASCII 33..126 (das Schreibtor nimmt es so nicht) -- die Gruppe ist nicht '
                      'stellbar' % GEN24_KONFIG)
    return {'host': h, 'user': u, 'passwort': pw}, None


def lage_eingerichtet_sw(ad, sw):
    """GRUPPE_GEN24_V1: (a) sw nicht in nicht_scharf, (b) Steller eigen (basis.anlage.stellweg), dazu Adapter GRUPPE_ADAPTER im Katalog und vom
    Schreibtor gekannt -> (bool, Grund oder None)."""
    try:
        if sw not in GRUPPE_KENNT:
            return False, '%s kennt das Schreibtor nicht' % sw
        d = json.load(open(os.path.join(ad, 'anlage.json'), encoding='utf-8'))
        k = json.load(open(os.path.join(ad, 'katalog.json'), encoding='utf-8'))
        ns = t4_nicht_scharf(d, ad)   # T4_NIEMAND_V1
        if not isinstance(d, dict) or not isinstance(ns, dict):
            return False, 'Standort ohne nicht_scharf'
        if t4_art(d) != 'eigen':
            return False, 'kein eigener Standort'
        if ((k.get('stellwege') or {}).get(sw) or {}).get('adapter') != GRUPPE_ADAPTER:
            return False, '%s hat im Katalog nicht den Adapter %s' % (sw, GRUPPE_ADAPTER)
        if sw in ns:
            return False, '%s ist in der App nicht scharf eingerichtet (nicht_scharf)' % sw
        os.environ['ANLAGE_DIR'] = ad
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import anlage as a_
        a_.neu_laden()
        st_ = a_.stellweg(sw).get('steller')
        if st_ != 'eigen':
            return False, 'Steller von %s ist %s, nicht eigen' % (sw, str(st_)[:20])
        return True, None
    except Exception as x:   # noqa: BLE001
        return False, 'Standort nicht lesbar (%s)' % type(x).__name__


def gesperrt_seit(data, sw):
    """SPERRE_SEIT_V1 (25.12.2026): seit wann der Stellweg sw angehalten ist (Not-Aus oder einzeln aus, das Fruehere) -> ISO-Zeit oder None. platte.py meldet nur einen
    Manager, der DANACH noch nach Plan stellte; ohne die Zeit hielt sie seinen letzten Lauf davor fuer Ungehorsam. Wirft nie."""
    try:
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import treiber as t_
        sp = t_.sperre_lesen(home=data)
        z = [x for x in ((sp.get('not_aus') or {}).get('seit'), ((sp.get('eintraege') or {}).get(sw) or {}).get('seit')) if isinstance(x, str)]
        return min(z, key=datetime.datetime.fromisoformat) if z else None
    except Exception:   # noqa: BLE001
        return None


def lage_motor_sw(data, sw):
    """GRUPPE_GEN24_V1: (c) fuer den Stellweg sw -> (ok, Grund oder None, gesperrt). Schluessel, Not-Aus und kaputte Dateien genau wie bei d2
    (lage_motor); nur "nicht nach Plan" gilt je Stellweg."""
    ok_, g_, sp_ = lage_motor(data)
    if not ok_ and g_ != '%s nicht nach Plan (Seite)' % STELLWEG_APP:
        return ok_, g_, sp_
    try:
        from basis import treiber as t_
        aus_ = t_.sperre_lesen(home=data).get('aus') or {}
    except Exception as x:   # noqa: BLE001
        return False, 'Sperre nicht lesbar (%s)' % type(x).__name__, False
    if sw in aus_:
        return False, '%s nicht nach Plan (Seite)' % sw, True
    return True, None, False


def lage_rechner_gruppe(host, port, gruppe=GRUPPE_KENNT):
    """(d) der Gruppe mit stuetze_von wie V13; OHNE_RECHNER_V3 wie lage_rechner: ohne stuetze_von der Rechner aus rechner.json wie V13, frei nur ohne
    rechner.json (U5) -- mit Grund."""
    if host is not None:
        return _lage_rechner_gruppe_echt(host, port, gruppe)
    frei = {s_: {'hindernis': False, 'grund': 'ohne Rechner'} for s_ in gruppe}
    info = {'stellwege': {}, 'takte': None, 'grund': None, 'um': jetzt_iso(), 'ohne_rechner': True}
    ra = rechner_adresse()
    if ra is None:
        return True, dict(info, stellwege=frei, takte={'gesamt': 0, 'gruppe': 0, 'quelle': 'ohne Rechner'},
                          grund='OHNE_RECHNER_V3: kein Rechner (keine rechner.json -- nach U5 oder Standort ohne Rechner) -- (d) gilt als erfuellt')
    if ra == 'kaputt':
        return False, dict(info, grund='rechner.json unbrauchbar -- zaehlt wie ein Marker')
    ok, inf = _lage_rechner_gruppe_echt(ra[0], ra[1], gruppe)   # OHNE_RECHNER_V3: nie frei ohne Antwort
    return ok, dict(inf, rechner_aus_datei=True)


def _lage_rechner_gruppe_echt(host, port, gruppe=GRUPPE_KENNT):
    """GRUPPE_GEN24_V1 (d) fuer die Gruppe, frisch: MARKER_V1 jedes Stellwegs der Gruppe ohne Hindernis UND GET /api/v1/takte ohne einen Takt, der
    ein Skript der Gruppe startet (deckel_manager stellt ohne Marke). -> (ok, {stellwege, takte, grund, um}). Alles Unbekannte zaehlt wie ein Marker.
"""
    info = {'stellwege': {}, 'takte': None, 'grund': None, 'um': None}
    gr = []
    try:
        with _OHNE_PROXY.open('http://%s:%d/api/v1/marker' % (host, port), timeout=MARKER_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('HTTP %s' % r.status)
            d = json.loads(r.read(262144).decode('utf-8'))
        if not isinstance(d, dict) or d.get('schnittstelle') != 1 or d.get('fassung') != 'MARKER_V1' or not isinstance(d.get('stellwege'), dict):
            raise ValueError('keine Auskunft MARKER_V1')
        info['um'] = d.get('um') if isinstance(d.get('um'), str) else None
        for s_ in gruppe:
            e = d['stellwege'].get(s_)
            if not isinstance(e, dict) or not isinstance(e.get('hindernis'), bool):
                info['stellwege'][s_] = {'hindernis': None, 'grund': 'fehlt in der Auskunft'}
                gr.append('%s fehlt in der Auskunft -- zaehlt wie ein Marker' % s_)
                continue
            g_ = ''.join(c for c in str(e.get('grund') or 'Marker da') if c.isprintable())[:120]
            info['stellwege'][s_] = {'hindernis': e['hindernis'], 'grund': g_}
            if e['hindernis'] is not False:
                gr.append('%s: Hindernis: %s' % (s_, g_))
    except urllib.error.HTTPError as x:
        gr.append('Auskunft unbekannt (HTTP %s) -- zaehlt wie ein Marker' % x.code)
    except Exception as x:   # noqa: BLE001
        gr.append('Auskunft unbekannt (%s) -- zaehlt wie ein Marker' % (str(x)[:80] if isinstance(x, ValueError) else type(x).__name__))
    try:
        with _OHNE_PROXY.open('http://%s:%d/api/v1/takte' % (host, port), timeout=TAKTE_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('HTTP %s' % r.status)
            t = json.loads(r.read(1048576).decode('utf-8'))
        if not isinstance(t, dict) or t.get('schnittstelle') != 1 or not isinstance(t.get('takte'), list) \
                or not all(isinstance(x_, dict) and isinstance(x_.get('befehl'), str) for x_ in t['takte']):
            raise ValueError('keine Takt-Auskunft')
        c_ = t.get('crontab') if isinstance(t.get('crontab'), dict) else {}
        if not isinstance(c_.get('gelesen_um'), str) or not isinstance(c_.get('md5'), str):   # ZP M1: frisch gestarteter Motor -- takte [] ungelesen
            raise ValueError('Takte noch nicht gelesen')
        with _OHNE_PROXY.open('http://%s:%d/api/v1/zustand' % (host, port), timeout=TAKTE_ZEIT_S) as r:
            if r.status != 200:
                raise ValueError('Zustand HTTP %s' % r.status)
            z = json.loads(r.read(1048576).decode('utf-8'))
        zc = z.get('crontab') if isinstance(z, dict) and isinstance(z.get('crontab'), dict) else {}
        zf = z.get('fuehrt') if isinstance(z, dict) and isinstance(z.get('fuehrt'), dict) else {}
        if not (zc.get('quelle') == 'crontab -l' or (z.get('betrieb') == 'fuehrt' and zf.get('crontab_zeilen') == 0 and not zf.get('crontab_fehler'))):
            raise ValueError('cron koennte Takte starten, die die Liste nicht nennt')   # ZP M1: Crontab wieder mit Zeilen (Rueckweg) -> Liste = takte.txt
        n_ = sum(1 for x_ in t['takte'] if GRUPPE_SKRIPT_RE.search(x_['befehl']))
        info['takte'] = {'gesamt': len(t['takte']), 'gruppe': n_, 'quelle': str(zc.get('quelle'))[:40]}
        if n_:
            gr.append('der Rechner fuehrt %d Takt(e) der Gruppe' % n_)
    except urllib.error.HTTPError as x:
        gr.append('Takte unbekannt (HTTP %s) -- zaehlt wie ein Takt der Gruppe' % x.code)
    except Exception as x:   # noqa: BLE001
        gr.append('Takte unbekannt (%s) -- zaehlt wie ein Takt der Gruppe' % (str(x)[:80] if isinstance(x, ValueError) else type(x).__name__))
    info['grund'] = '; '.join(gr)[:300] if gr else None
    return not gr, info


def uebernahme_fertig():
    """GRUPPE_GEN24_V1: hat die App die Zustaende der Gruppe schon uebernommen (GRUPPE_UEBERNAHME fertig)?"""
    try:
        with open(GRUPPE_UEBERNAHME, encoding='ascii') as f:
            u_ = json.loads(f.read(65536))
        return isinstance(u_, dict) and u_.get('fassung') == 'GRUPPE_UEBERNAHME_V1' and u_.get('fertig') is True
    except (OSError, ValueError, UnicodeDecodeError):
        return False


def original_da():
    """GRUPPE_GEN24_V1: liegt die Sicherung des Hausakkus (Save-once) als einfache Datei im Kettenheim?"""
    try:
        return stat.S_ISREG(os.lstat(os.path.join(KETTE, *GRUPPE_ORIGINAL.split('/'))).st_mode)
    except OSError:
        return False


def gruppe_code_fehlt():
    """GRUPPE_GEN24_V1: -> die Dateien von GRUPPE_CODE, die nicht als einfache Datei im Kettenheim liegen."""
    out = []
    for rel in GRUPPE_CODE:
        try:
            if not stat.S_ISREG(os.lstat(os.path.join(KETTE, *rel.split('/'))).st_mode):
                out.append(rel)
        except OSError:
            out.append(rel)
    return out


def flock_probe():
    """GRUPPE_GEN24_V1: kann flock(1) im Abbild -w (util-linux; busybox nicht)? -> bool. Wirft nie."""
    try:
        os.makedirs(SCHREIBTOR_DIR, mode=0o700, exist_ok=True)
        r = subprocess.run(['flock', '-w', '1', os.path.join(SCHREIBTOR_DIR, 'flock_probe.lock'), 'true'], capture_output=True, timeout=10,
                           stdin=subprocess.DEVNULL, env={'PATH': pfad_ohne_influx(), 'LANG': 'C.UTF-8'})
        return r.returncode == 0
    except Exception:   # noqa: BLE001
        return False


def mqtt_zugang(tk):
    """STELLEN_V1 (N4 Variante 1): GET <supervisor>/services/mqtt (config.yaml services: mqtt:want) -> (env MQTT_* oder None, Grund oder None).
    Ohne Broker, mit TLS oder ohne Antwort: (None, Grund) -- der Manager laeuft dann ohne MQTT (sein Sensor fehlt, der Waechter liest den Kanal)."""
    try:
        rq = urllib.request.Request(SUP + '/services/mqtt', headers={'Authorization': 'Bearer ' + tk})
        with _OHNE_PROXY.open(rq, timeout=5) as r:
            d = json.loads(r.read(65536).decode('utf-8'))
        m = d.get('data') if isinstance(d, dict) else None
        if not isinstance(m, dict) or not m.get('host') or not m.get('username'):
            return None, MQTT_KEINER
        if m.get('ssl'):
            return None, MQTT_TLS
        return {'MQTT_HOST': str(m['host']), 'MQTT_PORT': str(int(m.get('port') or 1883)), 'MQTT_USER': str(m['username']),
                'MQTT_PASS': str(m.get('password') or '')}, None
    except Exception as x:   # noqa: BLE001
        if getattr(x, 'code', None) == 400:   # MELDEWEG_V1: so antwortet der Supervisor, wenn kein Add-on den Dienst mqtt anbietet -- und solange er selbst noch startet
            try:
                bereit = b'not ready' not in x.read(4096).lower()
            except Exception:   # noqa: BLE001
                bereit = False
            if bereit:
                return None, MQTT_KEINER
        return None, 'MQTT: keine Antwort des Supervisors (%s)' % type(x).__name__


def meldeweg_lesen():
    """MELDEWEG_V1: der gewaehlte Weg ('mqtt', 'tor') oder None. Wirft nie."""
    try:
        with open(MELDEWEG_DATEI, encoding='ascii') as f:
            w = json.loads(f.read(4096)).get('weg')
        return w if w in ('mqtt', 'tor') else None
    except Exception:   # noqa: BLE001
        return None


# PLAN_LAGE_V1 (V55, Paket 46): solange kein Plan da ist, sagt die Seite in Klartext, warum. Die App schreibt den Satz jede Minute nach
# /data/plan_lage.json; der Motor (plan_lesen, MOTOR_V45) liefert ihn nur dann aus, wenn er wirklich keinen Plan hat.
PLAN_LAGE_DATEI = os.path.join(DATA, 'plan_lage.json')
KEIN_ABGLEICH = 'noch kein Abgleich'   # so steht self.stuetze['fehler'] vom Start der App bis zum ersten Lauf der Kette
PLAN_LAGE_START_S = 600   # so lange nach dem Start sind fehlende Teile der App (Tore, Code) normal
_PLAN_LAGE_EID = re.compile(r'\b((?:sensor|binary_sensor|number|input_number|weather|sun|switch|climate|water_heater)\.[a-z0-9_]+)')


def plan_lage_naechster(lt):
    """PLAN_LAGE_V1: wann der naechste Plan da sein sollte (die Kette beginnt in Minute 7 des Viertels, die Anzeige ist in Minute 10 fertig) -> 'HH:MM'."""
    m = lt.tm_hour * 60 + lt.tm_min
    q = m - m % 15 + 10
    q += 15 if q <= m else 0
    return '%02d:%02d' % (q // 60 % 24, q % 60)


def erst_plan_wann(lt):
    """ERST_PLAN_V1: der erste Plan nach dem Uebernehmen kommt gleich: zwei Minuten nach jetzt, in Minute 5 bis 7 und 14 nach dem Beginn der Kette -> 'HH:MM'."""
    q = lt.tm_min % 15
    m = lt.tm_hour * 60 + lt.tm_min + (3 if q == 14 else 9 - q if q in (5, 6, 7) else 2)
    return '%02d:%02d' % (m // 60 % 24, m % 60)


def plan_lage_satz(hind, grund, schritt, tot, hinweis, alter_s, wann):
    """PLAN_LAGE_V1, rein: hind/grund = Hindernisse des Planers; schritt = erster gescheiterter Schritt der Kette oder None; tot = [(Name, 'fehlt'|'tot')] der
    Messwerte, an denen er scheiterte; hinweis = 'verbrauch'|'verlauf'|'wetter'|'preis'|'langsam'|None; alter_s seit dem Start der App; wann 'HH:MM' -> ein Satz fuer Laien."""
    if 'anlauf' in hind:
        return 'Die App startet noch. Der erste Plan kommt gegen %s Uhr.' % wann
    if 'zugang' in hind:
        if 'startet noch' in grund:
            return 'Home Assistant startet noch. Sobald es l\u00e4uft, kommt der Plan.'
        if 'kommt noch von MQTT' in grund or 'ohne ihn' in grund:
            return 'Die App erreicht den Nachrichtendienst von Home Assistant nicht (MQTT). Starte unter Einstellungen, Apps den \u201eMosquitto broker\u201c neu, dann kommt der Plan.'
        return 'Home Assistant antwortet der App gerade nicht. Sie fragt jede Minute neu.'
    if 'schalter' in hind:
        return 'Das Planen ist in der App ausgeschaltet, solange gibt es keinen Plan. Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.'
    if 'rechner_takt' in hind:
        return 'Den Plan rechnet dein eigener Rechner. Von dort kam zuletzt keiner.'
    if hind and set(hind) != {'rechner_unbekannt'} and not (schritt and (tot or hinweis)):
        if alter_s < PLAN_LAGE_START_S:
            return 'Die App startet noch. Der erste Plan kommt gegen %s Uhr.' % wann
        return 'Die App kann gerade nicht planen: Ein Teil von ihr l\u00e4uft nicht. Starte die App in Home Assistant neu.'
    if tot:
        n = ' und '.join('\u201e%s\u201c' % x[0] for x in tot[:2]) + (' und %d weitere' % (len(tot) - 2) if len(tot) > 2 else '')
        viele = len(tot) > 1
        if all(x[1] == 'fehlt' for x in tot):
            return '%s gibt es in Home Assistant nicht mehr. Ordne %s unter Konfigurieren neu zu, dann kommt der Plan.' % (n, 'die Werte' if viele else 'den Wert')
        return 'Der Plan wartet: %s %s gerade keinen Wert. Ist er wieder da, kommt der Plan von selbst. Dauert es l\u00e4nger, sieh nach Batterie und Verbindung.' % (n, 'liefern' if viele else 'liefert')
    if schritt and hinweis == 'verbrauch':
        return 'F\u00fcr den Plan fehlt, wie viel Strom dein Haus braucht. Trage unter Konfigurieren bei \u201eAngaben zum Haus\u201c den Stromverbrauch im Jahr ein.'
    if schritt and hinweis == 'verlauf':
        return 'Home Assistant speichert keinen Verlauf der Messwerte, ohne ihn kann die App nicht planen. In der Datei configuration.yaml muss \u201erecorder:\u201c oder \u201edefault_config:\u201c stehen.'
    if schritt and hinweis == 'wetter':
        return 'Die Wettervorhersage aus dem Internet fehlt gerade. Der n\u00e4chste Versuch ist gegen %s Uhr.' % wann
    if schritt and hinweis == 'langsam':   # PLAN_FRIST_V1
        return 'Dein Rechner hat den Plan nicht rechtzeitig fertig bekommen. Der n\u00e4chste Versuch ist gegen %s Uhr. Bleibt es dabei, ist er f\u00fcr deine Anlage zu langsam.' % wann
    if schritt and hinweis == 'preis':
        return 'Der Strompreis fehlt gerade. Der n\u00e4chste Versuch ist gegen %s Uhr.' % wann
    if schritt and alter_s >= PLAN_LAGE_START_S * 3:
        return 'Der letzte Plan ist nicht zustande gekommen. Der n\u00e4chste Versuch ist gegen %s Uhr. Warum, steht im Protokoll der App.' % wann
    return 'Der erste Plan kommt gegen %s Uhr.' % wann if alter_s < PLAN_LAGE_START_S * 3 else 'Der n\u00e4chste Plan kommt gegen %s Uhr.' % wann


def ha_sensoren_lage(tk, eids):
    """MELDEWEG_V1: direkt bei HA (nie ueber das Lesetor: dort kann eine Ablage liegen) -> (laeuft, mqtt, {eid: 'frei'|'app'|'fremd'}) oder None (HA
    antwortet nicht sicher). Wirft nie."""
    try:
        code, d = http_json(SUP + '/core/api/config', tk=tk, zeit=5)
        k = d.get('components') if code == 200 and isinstance(d, dict) else None
        if not isinstance(k, list) or not k:
            return None
        L = {}
        for eid in eids:
            try:
                _c, z = http_json(SUP + '/core/api/states/' + eid, tk=tk, zeit=5)
                L[eid] = 'app' if (z.get('attributes') or {}).get('herkunft') == 'app' else 'fremd'
            except urllib.error.HTTPError as x:
                if x.code != 404:
                    return None
                L[eid] = 'frei'
        return d.get('state') == 'RUNNING', 'mqtt' in k, L
    except Exception:   # noqa: BLE001
        return None


def meldeweg_waehlen(weg, frueher, broker, grund, lage, ruhe_s):
    """MELDEWEG_V1, rein: weg bisher gewaehlt oder None; frueher: diese App hat schon ueber MQTT gemeldet; broker: Zugang da; grund: warum nicht; lage: Aufruf
    -> ha_sensoren_lage; ruhe_s: so lange steht 'kein Broker' schon. -> (Weg oder None, Grund oder None)."""
    if weg == 'tor':   # bleibt -- ausser alle vorhandenen Sensoren gehoeren schon MQTT (Rueckweg auf eine alte Fassung, alte Discovery): dann schriebe das Tor nie mehr
        L = lage() if broker else None
        if L is not None and L[0] and L[1] and 'fremd' in L[2].values() and 'app' not in L[2].values():
            return 'mqtt', None
        return 'tor', None
    if broker and (weg == 'mqtt' or frueher):
        return 'mqtt', None
    if not broker and grund not in (MQTT_KEINER, MQTT_TLS):
        return None, grund or 'MQTT: kein Zugang vom Supervisor'
    L = lage()
    if L is None or not L[0]:
        return None, 'Home Assistant startet noch oder antwortet nicht'
    fremd = sorted(e for e, x in L[2].items() if x == 'fremd')
    if broker and L[1] and 'app' not in L[2].values():
        return 'mqtt', None
    if fremd:
        return None, ('%s -- %s kommt noch von MQTT' % (grund or 'MQTT: die Integration MQTT laeuft nicht', fremd[0]))
    if (weg == 'mqtt' or frueher) and ruhe_s < MELDEWEG_RUHE_S:
        return None, '%s -- seit %d s, nach %d s meldet die App ohne ihn' % (grund, ruhe_s, MELDEWEG_RUHE_S)
    return 'tor', None


# ---------------------------------------------------------------- Dienst
def prot_pflege(stopp):
    """PROTOKOLL_V1: alle PROT_PFLEGE_S Tage packen, Alter und Budget halten (eine Zeile je Kuerzung im Protokoll)."""
    while not stopp.is_set():
        p_ = prot()
        if p_ is not None:
            p_.pflege()
        stopp.wait(PROT_PFLEGE_S)


def dienst():
    p_ = prot()   # PROTOKOLL_V1
    if p_ is not None:
        p_.marke('app', 'START %s pid %d' % (VERSION, os.getpid()))
    log('%s startet . Daten %s . Protokoll %s' % (VERSION, DATA, PROT_ORDNER if p_ is not None else 'aus'))
    o = optionen()
    ad = os.path.join(DATA, 'anlage')
    for x_ in umzug_erben(ad):   # UMZUG_APP_V1: vor dem Standort
        log(x_)
    grund = standort(o, ad)
    if grund:
        log('VERWEIGERT: %s' % grund)
        return 1
    rest_ = stellen_reste_raeumen()   # ZP_V1 (KANN-1): Reste eines Absturzes (abgeleitete Freigaben, scharf-Datei) vor T4 weg -- immer, ohne Schatten auch
    if rest_:
        log('STELLEN Reste nicht weggeraeumt: %s' % ', '.join(rest_))
    log(schluessel_ableiten(ad))   # SCHLUESSEL_APP_V1: vor T4 (T4 V5 laesst ihn nur bei eingerichtetem d2 gelten)
    if GERAETE_APP:   # GERAETE_APP_V1: vor T4 (T4 laesst den Selbsttest nur am eigenen Standort mit staende.json gelten)
        log(geraete_app(ad))
    art, g = t4_lage(ad, DATA)
    if g and MERGE_APP and STANDORT_LAGE.get('angewandt'):   # MERGE_APP_V1: das Overlay darf den Start nie kosten -- ohne es noch einmal
        g_ov = list(g)
        log(standort_mischen(ad, ohne_overlay='T4 mit Overlay: %s' % '; '.join(g_ov)[:200]))
        art, g = t4_lage(ad, DATA)
    if g:
        for x in g:
            log('VERWEIGERT (T4): %s' % x)
        log('VERWEIGERT: %s -- Motor startet nicht' % ('der Pruefstandort ist nicht sauber' if art == 'pruefstandort' else
                                                       'ein eigener Standort nur im Leselauf, ohne Geraeteadresse und ohne Schreibweg'
                                                       if art == 'eigen' else 'der Standort ist nicht lesbar'))
        return 1
    if art == 'eigen':
        log('T4 OK: eigener Standort im Leselauf -- liest und zeichnet auf, stellt nichts; ohne Geraeteadresse, %s, '
            'jeder Stellweg nicht scharf, kein Marker, kein Stellweg-Test, %s' % ('mit Geraete-Selbsttest (staende.json)' if GERAETE_LAGE.get('an') else 'ohne Geraete-Selbsttest',
                                                                                 'eigener Schluessel (Standort ohne Rechner)' if EIGEN_LAGE.get('an') else 'kein Schluessel'))
    else:
        log('T4 OK: Pruefstandort aus Attrappen, jeder Stellweg nicht scharf, kein Marker, kein Stellweg-Test')
    n, erster = pruefe_basis(ad)
    log('Standort pruefe(): %s' % ('%d Befunde%s' % (n, (' . erster: ' + erster) if erster else '') if n is not None else 'nicht lesbar: ' + erster))
    tk = os.environ.get('SUPERVISOR_TOKEN') or ''
    if tk:
        env_schreiben(tk)
        log('.wp_env geschrieben (0600, HASS_URL Supervisor-Proxy)')
    else:
        log('FEHLER: kein SUPERVISOR_TOKEN -- homeassistant_api in config.yaml? Mitschnitt ohne Zugang')
    basis_verweis()
    port = motor_json()
    log('Crontab: in der App keine (der Motor liest im Leselauf 0 Takte); Journal und systemd: nicht da')
    messung_b3(str(o.get('lan_probe') or '').strip())
    m_env = motor_umgebung(ad, evcc=True)   # EVCC_MOTOR_V1
    if prot() is not None:   # PROTOKOLL_V1 (TEE_V1): die Ausgabe des Motors weiter auf stdout und ins Protokoll (Quelle motor)
        r_m, w_m = os.pipe()
        try:
            kind = subprocess.Popen([PY, '-B', os.path.join(APP, 'motor', 'motor.py'), '--dienst'], env=m_env, cwd=DATA, stdout=w_m, stderr=subprocess.STDOUT)
        except BaseException:
            os.close(r_m)
            raise
        finally:
            os.close(w_m)
        _Tee(r_m, None, 'motor', 'motor.%d' % kind.pid, echo=True)
    else:
        kind = subprocess.Popen([PY, '-B', os.path.join(APP, 'motor', 'motor.py'), '--dienst'], env=m_env, cwd=DATA)
    log('Motor gestartet (pid %d, Port %d)' % (kind.pid, port))
    if EVCC_MOTOR:   # EVCC_MOTOR_V1: nie die Adresse im Log
        log('Motor: evcc-Adresse aus evcc.json (EVCC_URL, Selbsttest Steller evcc)' if 'EVCC_URL' in m_env else 'Motor: ohne evcc-Adresse (%s)' % evcc_lage()[1])
    stopp = threading.Event()
    sch = []   # KETTE_SCHATTEN_V1: der Schatten (falls an) -- bekommt das Signal mit

    def weiter(nr, _f):
        erst = not stopp.is_set()   # Nachpruefung 3a KANN A: stopp zuerst -- ein Fehler in log() unten laesst ihn nie ungesetzt
        stopp.set()
        STOPP_DA.set()   # PLATZ_WARTET_V1
        if os.path.lexists(WAECHTER_MARKER):   # MARKER_APP_V2 (Zweitpruefer 3a SOLL 1b): der Marker zuerst weg, vor jedem Warten
            log('WAECHTER Marker beim Stopp %s' % ('entfernt' if waechter_marker_weg() else 'NICHT entfernbar'))
        if erst:
            log('Signal %d -> Motor stoppt' % nr)
        try:
            kind.send_signal(signal.SIGTERM)
        except OSError:
            pass
        for s_ in sch:
            s_.signalisieren()
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, weiter)

    def beobachten():
        url = MOTOR_URL[0] = 'http://127.0.0.1:%d/api/v1/' % port
        ende = time.time() + int(os.environ.get('ES_WARTE_GESUND') or 60)
        version = None
        while not stopp.is_set() and kind.poll() is None:
            try:
                _c, d = http_json(url + 'gesund', zeit=3)
                version = d.get('version')
                break
            except Exception:   # noqa: BLE001
                if time.time() > ende:
                    log('FEHLER: Motor antwortet nicht binnen %s s -- keine Discovery' % os.environ.get('ES_WARTE_GESUND', 60))
                    return
                stopp.wait(2)
        if version is None:
            return
        log('Motor lebt (%s)' % version)
        optionen_aufraeumen(tk)   # OPTIONEN_AUFGERAEUMT_V1
        if o.get('discovery', True) is False:   # DISCOVERY_OPTION_V1
            log('DISCOVERY aus (Option discovery: false) -- die App meldet sich nicht bei der Integration, in Home Assistant aendert sich nichts')
        else:
            discovery(tk, port, version)
            if HINFUEHREN and tk:   # HINFUEHREN_V1: nur mit Discovery
                threading.Thread(target=hinfuehren, args=(tk, stopp), name='hinfuehren', daemon=True).start()
        alt = None
        while not stopp.is_set() and kind.poll() is None:
            try:
                _c, d = http_json(url + 'zustand', zeit=5)
                ms = d.get('mitschnitt') or {}
                neu = (d.get('status'), d.get('grund'), ms.get('verbindung'))
                if neu != alt:
                    log('MOTOR status %s . grund %s . scharf %s . betrieb %s . Takte %s . Mitschnitt %s' % (
                        neu[0], neu[1], d.get('scharf'), d.get('betrieb'), (d.get('crontab') or {}).get('zeilen'), neu[2]))
                    alt = neu
            except Exception as x:   # noqa: BLE001
                log('MOTOR Zustand nicht lesbar: %s' % type(x).__name__)
            stopp.wait(60)
    threading.Thread(target=beobachten, name='beobachten', daemon=True).start()
    threading.Thread(target=prot_pflege, args=(stopp,), name='protokoll', daemon=True).start()   # PROTOKOLL_V1
    w_tab = os.path.isfile(os.path.join(DATA, 'motor', 'waechter_namen.json'))
    if art == 'eigen' and (w_tab or WAECHTER_OHNE_TABELLE):   # WAECHTER_TAKT_V1; WAECHTER_OHNE_TABELLE_V1: auch ohne Standort-Tabelle
        waechter_verweis()
        w_env = dict(motor_umgebung(ad), ES_RECHNER=rechner_da(o))   # WAECHTER_OHNE_TABELLE_V1: wer meldet (motor/waechter.py V13, Feld melder)
        w_env['ES_EVCC'] = evcc_da()   # EVCC_WEG_V1
        log('Waechter des Motors laeuft lesend zu den Minuten %d-59/%d (%s; Rechner: %s -- %s)' % (
            WAECHTER_VERSATZ, WAECHTER_TAKT_MIN, 'Standort-Tabelle da' if w_tab else 'ohne Standort-Tabelle',
            w_env['ES_RECHNER'], 'es meldet der Rechner' if w_env['ES_RECHNER'] == 'ja' else 'es meldet die Integration'))
        if WAECHTER_MELDET and w_tab:   # WAECHTER_MELDET_APP_V1 (V13): ohne Tabelle kein Ziel -- er rechnet nur
            log('Waechter des Motors meldet aus der App, sobald sein Schreiber frei ist (schreiber.json: waechter, kein Takt des Rechners) -- sonst rechnet er nur')
        threading.Thread(target=waechter_takt, args=(stopp, w_env, kind, sch), name='waechter', daemon=True).start()
    elif art == 'eigen':
        log('Waechter des Motors: nicht da (keine Standort-Tabelle waechter_namen.json im Konfigurationsordner der App)')
    an, sh, sp, satz = schatten_lage(o, art)   # KETTE_SCHATTEN_V1 / APP_T4_V4
    if an and not tk:
        an, satz = False, 'aus: kein SUPERVISOR_TOKEN (das Lesetor braucht den Zugang der App)'
    elif an and len(tk) < TOR_MIN_ZUGANG:
        an, satz = False, 'aus: Zugang der App kuerzer als %d Zeichen -- das Lesetor startet damit nicht' % TOR_MIN_ZUGANG
    log('SCHATTEN %s' % satz)
    if an:
        sch.append(Schatten(sh, sp, tk, stopp))
        threading.Thread(target=lambda: log(vorab_uebersetzen()), name='vorab', daemon=True).start()   # VORAB_V1: daneben, der erste Lauf wartet nicht darauf
        threading.Thread(target=sch[0].takt, name='schatten', daemon=True).start()
    while kind.poll() is None:
        try:
            kind.wait(timeout=1)
        except subprocess.TimeoutExpired:
            pass
        if stopp.is_set():
            try:
                kind.wait(timeout=STOPP_S)
            except subprocess.TimeoutExpired:
                log('Motor nach %d s nicht gestoppt -> SIGKILL' % STOPP_S)
                kind.kill()
                kind.wait()
    rc = kind.returncode
    log('Motor beendet rc %s%s' % (rc, ' (nach Signal)' if stopp.is_set() else ''))
    if prot() is not None:   # PROTOKOLL_V1
        prot().marke('app', 'STOPP Motor rc %s%s' % (rc, ' nach Signal' if stopp.is_set() else ''))
    nach_signal = stopp.is_set()
    for s_ in sch:
        s_.ende()
        log('SCHATTEN beendet (Lesetor und laufende Skripte gestoppt)')
    schreiber_neben(WAECHTER, None)   # WAECHTER_MELDET_APP_V1: nie ein Eintrag oder Marker des Waechters zurueck
    waechter_marker_weg()
    if not nach_signal:
        stopp.clear()
    return 0 if stopp.is_set() and rc in (0, -signal.SIGTERM) else (rc if rc and rc > 0 else 1)


PLATZ_WARTET = True   # PLATZ_WARTET_V1 (Paket 49): Speicher voll -- die App wartet und startet von selbst neu, sobald Platz ist. Rueckweg: sed -i 's/^PLATZ_WARTET = True/PLATZ_WARTET = False/' start.py
PLATZ_MIN = 20 * 1024 * 1024   # Bytes: darunter schriebe sie schon beim Start halbe Dateien
PLATZ_TAKT_S = 15


def platz():
    """PLATZ_WARTET_V1: freie Bytes, wo die Daten der App liegen, oder None. Wirft nie."""
    try:
        v = os.statvfs(DATA)
        return v.f_bavail * v.f_frsize
    except OSError:
        return None


def platz_warten():
    """PLATZ_WARTET_V1: -> True, wenn gewartet wurde. Vorher endete die App bei vollem Speicher, und ohne eingeschalteten Watchdog (so steht er nach dem
    Installieren) blieb sie weg, auch als laengst wieder Platz war. Die Geraete gibt derweil die Integration frei, sie hoert nichts von der App."""
    VORAB_LAGE.update(ordner=None, n=0, grund='die App startet')   # VORAB_V1: die App wartet nie auf Platz, den ihr eigener Vorrat belegt
    vorab_raeumen()
    n, zuletzt = platz(), 0
    if n is None or n >= PLATZ_MIN:
        return False
    for s_ in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s_, signal.SIG_DFL)   # beim Warten gibt es nichts geordnet zu beenden
    while n is not None and n < PLATZ_MIN:
        if not zuletzt or time.time() - zuletzt >= 600:
            zuletzt = time.time()
            log('SPEICHER VOLL: noch %d MB frei, gebraucht werden %d -- die App stellt nichts und startet von selbst, sobald Platz ist' % (n // 1048576, PLATZ_MIN // 1048576))
        time.sleep(PLATZ_TAKT_S)
        n = platz()
    log('SPEICHER: wieder Platz, die App startet')
    return True


def dienst_mit_platz():
    """PLATZ_WARTET_V1: dienst(), davor und nach einem Ende bei vollem Speicher erst Platz abwarten, dann als neuer Prozess von vorn. Ein Stopp von
    aussen bleibt ein Stopp."""
    platz_warten()
    try:
        rc = dienst()
    except OSError as x:
        if x.errno != errno.ENOSPC:
            raise
        log('Start abgebrochen: kein Platz (%s)' % type(x).__name__)
        rc = 1
    if rc and not STOPP_DA.is_set() and platz_warten():
        os.execv(sys.executable, sys.orig_argv)
    return rc


STOPP_DA = threading.Event()   # PLATZ_WARTET_V1: ein Signal kam


def main(argv):
    if len(argv) >= 2 and argv[1] == '--t4':
        sv = None
        if '--stuetze-von' in argv:   # APP_T4_V4: die Option wie in der App pruefen (eigener Standort, nie Pruefstandort)
            i = argv.index('--stuetze-von')
            sv = argv[i + 1] if i + 1 < len(argv) else ''
            argv = argv[:i] + argv[i + 2:]
        ad = argv[2]
        dd = argv[3] if len(argv) > 3 else os.path.dirname(os.path.abspath(ad))
        art, g = t4_lage(ad, dd)
        for x in g:
            print('  ' + x)
        if sv is not None:
            an, _h, _p, satz = schatten_lage({'stuetze_von': sv}, art)
            print('SCHATTEN %s' % satz)
        print('ART %s' % (art or '-'))
        print('T4 %s' % ('VERWEIGERT' if g else 'OK'))
        return 1 if g else 0
    return dienst_mit_platz() if PLATZ_WARTET else dienst()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
