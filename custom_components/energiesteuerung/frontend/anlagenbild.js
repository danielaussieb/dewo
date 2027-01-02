// AUFRUECKEN_V1, DANEBEN_V1 (29.12.2026): am Handy schliesst sich beim Anordnen ein frei gewordener Platz von selbst, der Knopf "Luecken schliessen" raeumt alle auf, und was beim
//   Loslassen nur knapp nicht neben ein anderes Stueck passt, wird mit ihm schmaler. Der PC (waagrechte Schiene) rueckt weiter wie bisher.
// ANLAGENBILD_V19 (28.12.2026): PV_EINE_KACHEL_V1 -- alle Module stehen in der PV-Kachel, auch die am Zusatzakku, jede Flaeche einmal; im Anordnen bekommt jeder Wechselrichter mit
//   Messwert auf Wunsch seine eigene (Kennung pv#... in der Anordnung), die PV-Kachel behaelt die Summe. ALTER_EHRLICH_V1 -- was nichts beitraegt, macht eine Summe nicht alt.
// ANLAGENBILD_V17 (26.12.2026): KOPF_OBEN_V1 -- das Bild beginnt ganz oben (Nutzer 26.12.: Auswahl "Bild zuerst"). Setzt die Rahmen-Seite kopfZiel, traegt sie
//   Zustand, Wetter und Menue; hier entfallen die Marken ueber dem Bild. Umgebungs-Fuehler stehen im Fenster des Teils, zu dem sie gehoeren (UMGEBUNG_ZU), die
//   Aussentemperatur im Kopf. Kennzahlen und "Geraete einschalten" stehen unter dem Bild, Zusatzkacheln ohne Leitung in einer Reihe (Bereich zusatz). Eine
//   gespeicherte Anordnung bleibt: nur der leere Platz der Marken oben faellt weg (anordnungOhneMarken). Ohne kopfZiel alles wie V16.
// ANLAGENBILD_V16 (23.12.2026): NETZ_WENIG_V1 -- kommt aus Sonne und Akkus mindestens das Vierfache des Bezugs (bis 500 W), sagt die Netz-Kachel "wenig Bezug" und ist nicht rot.
//   dazu AUTO_LEISTUNG_V1 -- meldet die Wallbox nur ihre Leistung, sagt die Auto-Kachel "laedt", sobald sie fliesst (P6-B3); lange Namen
//   brechen an der Silbe (P6-C3).
// ANLAGENBILD_V15 (22.12.2026, Paket 43): STELLJOURNAL_V1 -- im Fenster einer Kachel steht unter "Zuletzt gestellt", was die App dort zuletzt gemacht hat.
// ANLAGENBILD_V14 (22.12.2026): DASHBOARD_SCHEMA_V1 -- das Bild zeigt das ganze Energieschema, das die Einrichtung versteht (Nutzer 22.12.: "am Ende auf dem
//   Dashboard das gleiche Prinzip"). Gemessen an vier fremden Haeusern: was keinen Messwert hatte, fehlte samt seinen Linien. Jetzt: OHNE_MESSWERT_V1 -- jedes
//   Ding hat seine Kachel; ohne zugeordneten Wert steht dort "ohne Messwert" (nie "nicht verfuegbar": das heisst weiter, dass ein zugeordneter Wert tot ist),
//   auch die Kaesten, die der Plan nicht rechnet (art gezeigt). HAUS_GESAMT_V1 -- ohne die Vorlage haus.ac_bus_w gilt die Bilanz des Grundlast-Rechners
//   (teile.bus_w), damit laeuft der Stich Verbrauch an jedem Haus. FESTPREIS_V1, WW_REICHT_V2 (Boiler ohne Fuehler: Reichweite geschaetzt), Heizkreis ohne
//   Pumpe und Sollwert: aktiv nach der Vorlauftemperatur. Referenzstandort: Bild unveraendert.
// ANLAGENBILD_V13 (21.12.2026): WW_REICHT_V1 -- die Warmwasser-Kachel sagt, bis wann das Warmwasser laut Plan reicht (eigene Ausgabe aus.verteiler, Attribut warmwasser,
//   nur frischer Plan), mit "Holz noetig", wenn das Holz-Signal vom Warmwasser kommt; orange, wenn es binnen 12 h knapp wird.
// ANLAGENBILD_V12 (19.12.2026, Integration 1.22.1): PV_OHNE_ZUSATZAKKU_V1 -- die Rolle pv.w (am Referenzstandort die PV-Summe aus evcc) enthaelt den Ausgang des
//   Wechselrichters am Zusatzakku und damit dessen Abgabe (Nutzer 19.12. 20:14: "PV 501 W liefert", Sonne lange weg, der Zusatzakku entlaedt 521 W).
//   Wie zeitstrahl.py PV_OHNE_ZUSATZAKKU_V1: hat der Standort ein Ding am Platz pv_zusatzakku und die Rolle d2.batterie_w (> 0 gibt ab), ist
//   PV = max(0, pv.w - max(0, d2.batterie_w)) -- in Kachel, Gruppe, Linie PV -> Hausnetz, Verlauf im Fenster und Zahnrad-Zeile. Ist d2.batterie_w
//   tot, bleibt pv.w roh (wie der Zeitstrahl). Die Abgabe zeigt der Zusatzakku (NETTO_V1). Rueckweg: PV_OHNE_ZUSATZAKKU = false.
// ANLAGENBILD_V11 (15.12.2026, Paket 13): GRUND_KLARTEXT_V1 -- das Fenster eines Geraets zeigt den Grund wieder (GRUND_ZEIGEN an), aber nur den
//   Klartext aus dem Motor (Attribut grund_klartext, geraet_satz.grund_klartext, Vertrag BAU2B_V1 E7), nie den rohen Grund des Treibers; ohne das
//   Attribut (aeltere App) kein Grund -- wie V10. Rueckweg: GRUND_ZEIGEN = false.
// ANLAGENBILD_V10 (14.12.2026, Paket 11): SATZ_ANZEIGE_V1 -- das Fenster eines Geraets (GERAET_V1: ein Ding mit Sensor je Geraet der
//   Integration, GESICHT_V19) zeigt oben die Regel als ein Satz (Attribut satz, im Motor aus GERAET_SATZ_V1 gebildet),
//   darunter das Wort (l\u00e4uft \u00b7 wartet auf Sonne \u00b7 gesperrt \u00b7 aus \u00b7 Fehler) mit dem Alter des Stands (Attribut stand, sonst
//   'ohne Zeitstempel') und den Grund als einen Satz (Attribut grund). Wo: (a) ein Ding mit eigener Kachel (Waermepumpe, Gebaeude) -- im Fenster
//   seiner Kachel ganz oben; (b) ein Verbraucher-Ding (keine eigene Kachel, steht in der Kachel Verbrauch) -- im Fenster der Kachel Verbrauch
//   steht je solches Geraet eine Zeile (Name, Wort, Alter) unter "Gesteuerte Ger\u00e4te"; Antippen oeffnet sein eigenes Fenster (Muster
//   GRUPPE_V1: ein Teil antippen = sein Fenster) mit Satz, Wort, Grund, Verlauf und allen Werten. Ohne Sensor (das Geraet stellt die App nicht):
//   alles wie V9. Liest nur hass.states und hass.entities (Registry, wie panel.js); kein neues Kommando, kein Dienst. geraetTexte() ist rein (node-Probe).
// ANLAGENBILD_V9 (14.12.2026, Paket 10): GRUNDLAST_KACHEL_V1 -- die Kachel Verbrauch zeigt gross die Grundlast (D-08; Rolle grundlast aus der
//   Ableitung haus.grundlast_kw, die anzeige_bilden V3 traegt), darunter "Grundlast - Haus gesamt x"; was der Rechner abzieht (WP, Heizstab, Auto)
//   zaehlt bei "Geraet laeuft" mit (teile.abzug_je). Ohne die Rolle wie V8.
// ANLAGENBILD_V8 (01.12.2026, Buendel e3312b, REKONF_V1; Auftrag 01.12.: Zahnrad Stufe 2): AENDERN_V1 -- im Zahnrad-Fenster steht bei jeder
//   Zeile einer Rolle (nicht bei den Gliedern einer Liste, nicht bei den gerechneten Werten) ein Knopf "\u00c4ndern \u2026", nur fuer Admins
//   und nur, solange das Zahnrad an ist. Er merkt die Rolle fuer den naechsten Neu-konfigurieren-Flow dieses Admins vor (AENDERN_TYP =
//   energiesteuerung/aendern_vormerken: nur Admin, nur im Speicher, 10 min, kein Motor, keine Datei) und fuehrt auf die Seite der Integration
//   (der Eintrag hervorgehoben); dort "Neu konfigurieren" -- der Dialog geht nach Stufe 1 und 2 direkt zur Seite dieser Rolle, Ergebnis ist
//   nur ein Entwurf. Sagt der Eintrag nein, steht sein Grund im Knopf. Sonst unveraendert.
// ANLAGENBILD_V7 (27.11.2026, Optik B, Nutzer 27.11. 09:49 "so hochwertig und sauber wie vorher", "Felder entweder riesig oder zu klein"):
// e3112a (01.12.2026, Nutzer 30.11./01.12.: "warmwasserspeicher zeigt fuehler oben nicht", "der uebergang von blau auf rot sieht grau aus",
//   "wenn ich die pv kacheln zusammenschiebe verliere ich informationen statt sie gerafft auf der karte zu haben", Zahnrad Stufe 1):
//   WW_OBEN_V1 -- der Warmwasserspeicher zeigt die Fuehler oben/Mitte/unten wie der Puffer; der Fuehler ohne Hoehe (Feld c, Referenzstandort: am
//   Holzkessel, tot seit Juli) steht fuer oben und nur noch, wenn der Standort kein oben_c hat (Ersatz). TANK_VERLAUF_V1 -- Verlauf im
//   Tank laeuft ueber die Temperaturskala (Zwischenstufen aus der Temperatur, gleichmaessig zwischen zwei Fuehlern angenommen) statt
//   die Farben direkt zu mischen (Orange + Blau gemischt = Grau); die Stufen sitzen auf der Hoehe der Fuehler-Marken. GRUPPE_ALLES_V1 (27.12.2026) --
//   eine Gruppe zeigt je Teil alles, was seine eigene Kachel zeigt (Zahl, Zustand, Zeilen, Alter, PV-Flaechen, Autos)
//   -- nie summiert: die PV-Prognose enthaelt am Referenzstandort die Fassaden schon. QUELLEN_V1 -- im Fenster einer Kachel zeigt ein Admin mit
//   dem Zahnrad je Wert Rolle, Entity und ob sie liefert (nur lesen; aendern kommt mit der Einrichtung am Eintrag).
// NETTO_V1 (30.11.2026, Buendel e3012a; Nutzer 30.11. "ecoflow zeigt wieder entlaedt beim laden"): ein Speicher mit dem Feld netto_w
//   (Leistung der Batterie mit Vorzeichen, > 0 gibt ab, < 0 laedt -- so zaehlt der EcoFlow-Sensor) wird so gelesen; lade_w/entlade_w bleiben Betraege.
//   ZUSATZ_PV_V1: die Kachel Zusatz-PV zeigt mit der Rolle w die Leistung jetzt und die Erzeugung heute (wie PV); ohne w die Prognose wie vorher.
// HOCH_RASTER_V1 (29.11.2026, Optik B Schritt 4; Vergleich: altes Handy-Bild 420 x 1976, dash2/zonen_mobil.py): Hochformat ohne eigene Anordnung
//   wie das alte Handy-Bild -- Schiene links, die Strom-Kacheln in EINER Spalte rechts davon in voller Breite (Zahl und Wort links, Zeilen rechts),
//   16 px Abstand (= NACHRUECK_PX: das Anordnen verschiebt nichts); die Waerme zweispaltig, Puffer und Warmwasser ueber beide Spalten und quer
//   liegend (Bild links, Text rechts) ab 320 px Breite, schmaler untereinander wie am Desktop. Quer unveraendert.
// GESTALT_V1 -- die Gestaltungswerte des alten Bildes an EINER Stelle (const GESTALT, gemessen im alten Bild-JS, Herkunft je Wert dort);
// ALTMASS_V1 -- die Zeilen des alten Bildes behalten Groesse und Staerke ihrer Schrift (quer 1:1, das alte Bild zeichnete im Massstab 1);
// NIE_ABSCHNEIDEN_V1 -- in der Anzeige wird kein Text abgeschnitten: er bricht um, die Kachel waechst (KOMPAKT_V1 stellt die Hoehe);
// FLUSS_STIL_V1 -- Fluesse wie im alten Bild: Strichbreite, Strich und Luecke wachsen mit der Leistung (flowStyle);
// REIHEN_V1 -- beim Zusammenruecken bleiben Reihen (gleiche Oberkante) Reihen: ein Streifen unter ungleich langen Spalten bleibt gerade.
// KPI_STUECK_V1 -- die KPI-Kacheln (bisher eine feste Leiste unter dem Bild) sind Stuecke des Bildes: im Raster eine Reihe unter der Waerme,
//   frei verschieb- und groessenveraenderbar wie jede Kachel (Kennung #kpi<n>), Linien, Griff, Automatisch, Zusammenruecken (Nutzer 27.11. 17:38). [BEREINIGT_V1]
// ZUSAMMENRUECKEN_V1 -- im Bearbeiten-Modus rueckt nach jeder Aenderung alles nach oben zusammen (keine Luft, die man aufblaehen kann).
// AUTOMATISCH_V1 -- Knopf "Automatisch" (statt "Groesse an Inhalt"): thematisch wie der Standard, jede Kachel so gross wie ihr Inhalt, dicht.
// BEARBEITEN_GERAFFT_V1 -- "Anordnen" startet in der Ansicht der Anzeige (gerafft: jede Kachel so hoch wie ihr Inhalt, nichts abgeschnitten);
//   der Entwurf ist das, was zu sehen ist (ersetzt KOMPAKT_V1 "im Bearbeiten-Modus exakt das Gespeicherte"; Nutzer 27.11. 17:22 Bild).
// EINRASTEN_V1 -- im Bearbeiten-Modus beim Ziehen und beim Groesse-Aendern (Griff unten rechts): Hilfslinien an Kanten und Mitten der anderen
//   Stuecke, an Bildrand und Bildmitte, und gleiche Abstaende zu Nachbarn; naeher als EINRAST_PX rastet ein. Alt haelt die Linien aus (dann wie
//   vorher nur das 8-px-Raster). Groesse-Aendern: Breite nie unter den Inhalt (nichts schneidet ab), Hoehe folgt dem Inhalt (der Tank und die
//   senkrechte Schiene lassen sich auch in der Hoehe ziehen). Alles nur im Entwurf; gespeichert wird weiter nur ueber "Speichern".
// GROESSE_AN_INHALT_V1 -- im Bearbeiten-Modus Knopf "Groesse an Inhalt" (alle Stuecke) bzw. Doppelklick auf ein Stueck: Breite und Hoehe
// aus dem Inhalt, was darunter steht rueckt nach; nur der Entwurf aendert sich, gespeichert wird erst mit "Speichern".
// SINNBILD_KASTEN_V1: jedes Sinnbild steht in einem farbigen Kasten (32 px, hoch 28 px), wie der WP-Kasten des
// alten Bildes (Nutzer 27.11. 13:20 "die symbole ... praesenter je kachel").
// KOMPAKT_PACKEN_V1 -- der Knopf rueckt danach alles nach oben zusammen (keine Luecken); KOMPAKT_RASTER_V1 -- ohne gespeicherte Anordnung
// (Standard) ist jede Kachel so hoch wie ihr Inhalt und der Puffer so hoch wie der alte (300 px), nicht die ganze Spalte.
// ANLAGENBILD_V5 (25.11.2026; V4 e2312a, V3 e2212a, V2 e2012a/e2112a, V1 24.11.2026 e1912b) -- Anlagenbild der Seite "Strom + Waerme": Strom und Waerme in EINEM Bild.
// V4 (Nutzer 25.11. 13:18: "zwischenfuegen und der Rest rueckt nach", "Zusatzakku und Zusatz-PV auf Wunsch mit Hauptakku und Haupt-PV mergen"):
// NACHRUECKEN_V1 -- im Bearbeiten-Modus auf einen belegten Platz ablegen (Ziehen oder Pfeiltaste): jedes Stueck, das dem abgelegten naeher
// kommt als 4 px, rueckt unter es (16 px Abstand, aufs Raster), kettenweise, bis nichts mehr ueberlappt. Nur senkrecht, je Ausrichtung;
// eine Luecke bleibt stehen (kein Hochrutschen). Ersetzt "zurueck an den alten Platz".
// GRUPPE_V1 -- im Bearbeiten-Modus ein Stueck mitten auf ein Stueck gleicher Art ziehen (Art des Katalogs: Stromspeicher, Quelle mit
// Leistung in einer Richtung; nie aus dem Namen) -> eine Kachel; "trennen" auf der Kachel loest sie wieder. Nur Anzeige: Plan, Lieferplan
// und Stellwege bleiben getrennt. Kachel: Leistung = Summe (nie eine halbe Summe), Wort = das schlechteste der Teile, sonst aus der Summe,
// Alter = das aelteste, darunter je Teil seine eigene Zahl; Antippen zeigt die Teile (ein Teil antippen = sein Fenster); ein Strang zur
// Schiene. Kein Ladestand der Gruppe: die Kapazitaeten stehen nicht im Anzeige-Modell (erst nach BILANZ GLEICH). Gespeichert je Ausrichtung
// als gruppen (Liste von Listen der Ding-Kennungen) neben kacheln; die Gruppe steht am Rechteck ihres ersten Teils. Fehlt ein Teil am
// Standort oder passt seine Art nicht mehr, bleibt der Rest eine Gruppe, wenn es noch zwei sind, sonst steht er einzeln.
// V3 ANORDNUNG_V1 (Nutzer 25.11. 11:08: "verschiebbar", Anordnung in HA fuer alle Geraete): ein Admin schaltet mit "Anordnen" den
// Bearbeiten-Modus ein, zieht Kacheln, Marken und die Schiene (Maus oder Finger; oder antippen und Pfeiltasten, Umschalt = 4 Schritte),
// die Wege legen sich neu; "Speichern" schickt die Anordnung der Ausrichtung (quer/hoch je fuer sich) an energiesteuerung/anordnung_speichern
// (nur Admin, schreibt nur /config/energiesteuerung/anordnung.json), "Standard" nimmt sie fuer diese Ausrichtung zurueck, "Abbrechen" verwirft.
// Gespeichert: je Kachel [x, y, Breite, Hoehe] -- x und Breite als Anteil der Bildbreite (passt sich an), y und Hoehe in px. Eine Kachel,
// die in der Anordnung fehlt (neues Ding), steht unten; ein Name ohne Kachel bleibt unbeachtet. Ohne Anordnung: das Raster wie V2.
// V2: Prinzipbild wie das bisherige Dashboard -- oben die Strom-Schiene (Hausnetz) mit den Strom-Kacheln darunter, darunter die Waerme:
// links die Erzeuger, in der Mitte der Puffer als Speicherbild (Temperaturverlauf, Fuehler), daneben Heizstab und Warmwasser, rechts die
// Gebaeude. Fluesse laufen rechtwinklig um die Kacheln herum (Wegsuche auf einem Gitter aus den Kachel-Kanten; jede Anordnung geht).
// SCHIENE_FLUSS_V1 (25.11.2026, e2112a, Nutzer 10:35: der Stromverlauf soll im Ganzen erkennbar sein, nicht nur als Stich am Geraet): auf der
// Schiene laeuft der Strom sichtbar von den Quellen zu den Abnehmern -- je Abschnitt zwischen zwei Anschluessen Richtung, Tempo und die Farbe
// der Quelle, die dort den groessten Anteil hat (Anteile werden entlang der Schiene mitgefuehrt; die Abnahme wird auf die Einspeisung skaliert).
// Antippen einer Kachel = eigenes Fenster: Zahl + Wort, Verlauf der letzten 24 h, alle Werte des Dings (Zeile antippen = HA-Detaildialog).
// Custom Element <energiesteuerung-anlagenbild>. Die Rahmen-Seite (panel.js) legt es einmal an und setzt:
//   anzeige  (einmal, ANZEIGE_V1 aus anzeige_bilden.py) -- erst dann wird gezeichnet,
//   hass     (bei jeder Zustandsaenderung ein neues Objekt; verfolgt wird per Referenzvergleich je Entity),
//   narrow   (bool; nur Startwert -- umgeschaltet wird per ResizeObserver auf die eigene Breite).
// Regeln: Vanilla-JS, keine Fremd-Bibliothek, keine ha-*-Elemente. DOM einmal bauen, danach nur textContent/setAttribute an den
// betroffenen Knoten (keine HTML-Zeichenketten, kein Code aus Text). Fluesse: SVG-Pfade, wandernde Punkte nur per CSS
// (stroke-dasharray + Animation von stroke-dashoffset), pausiert bei unsichtbarem Element, document.hidden und prefers-reduced-motion.
// Liest: hass.states und callWS fuer recorder/* und history/* (Verlauf im Fenster). Schreibt nur ueber energiesteuerung/anordnung_speichern
// (ANORDNUNG_V1, nur mit "Speichern" eines Admins). Kein Dienst.
// Fehlerkanal: wirft nie in den Rahmen; ein kaputtes anzeige -> eine Zeile Klartext im Element.
// Reines ASCII: Umlaute und Sonderzeichen als \u-Escapes.

const KEINE_ANTWORT = "Home Assistant hat nicht geantwortet. Bitte gleich noch einmal versuchen.";   // ROHFEHLER_V1 (Paket 56): nie ein roher Fehlertext auf der Seite
const fehlerWort = (e) => { console.warn("DEWO Energiesteuerung", e); return e && e.code === "unauthorized" ? "Das darf nur ein Administrator." : KEINE_ANTWORT; };
const VERSION = "ANLAGENBILD_V21";   // V21 WW_STROM_V1, NAME_GANZ_V1. V20 AUFRUECKEN_V1, DANEBEN_V1, ABLEGEN_V1, PV_TAG_GANZ_V1. V19 PV_EINE_KACHEL_V1. V18 SEITE_KOMPAKT_V1. V17 KOPF_OBEN_V1. V16 NETZ_WENIG_V1. V15 STELLJOURNAL_V1 ("Zuletzt gestellt" im Fenster einer Kachel). V14 DASHBOARD_SCHEMA_V1. V13 WW_REICHT_V1 (Paket nach 27). V12 PV_OHNE_ZUSATZAKKU_V1 (1.22.1). V11 GRUND_KLARTEXT_V1 (Paket 13). V10:   // V10 SATZ_ANZEIGE_V1 (V9 GRUNDLAST_KACHEL_V1 trug die Konstante noch als V8)
const ANORDNUNG_VERSION = "ANORDNUNG_V1";
const SPEICHERN_TYP = "energiesteuerung/anordnung_speichern";
const AENDERN_TYP = "energiesteuerung/aendern_vormerken";   // AENDERN_V1 (REKONF_V1): nur Admin, merkt die Rolle vor, schreibt nichts
const AENDERN_SEITE = "/config/integrations/integration/energiesteuerung?config_entry=";   // AENDERN_V1: dort "Neu konfigurieren"
const EINRICHTEN_PFAD = "energiesteuerung-einrichtung";   // BLAETTERN_V1: gibt es die Seite Einrichtung, geht es dort gleich zu diesem Wert
// ZAHNRAD_ZIEL_V1 (26.12.2026): das Zahnrad im Fenster einer Kachel fuehrt in der Einrichtung genau dorthin, wo dieser Teil steht. Fenster ohne eigenen Teil: hier ihr Bereich;
// was hier fehlt (Zisterne, Trinkwasser), kann man nicht einstellen und hat darum kein Zahnrad. Ohne die Seite Einrichtung zeigt das Zahnrad wie frueher die Quellen.
const EINST_BEREICH = { "#haus": "geraete" };
const AENDERN_WORT = "\u00c4ndern \u2026";
const RASTER_PX = 8;               // Kacheln rasten beim Loslassen auf dieses Raster ein
const ABSTAND_MIN_PX = 4;          // naeher als so darf eine Kachel einer anderen nicht kommen (sonst rueckt die andere nach, NACHRUECKEN_V1)
const KOPF_LUFT_PX = 20;           // KOPF_OBEN_V1: Platz ueber dem obersten Stueck (dort steht "Hausnetz")
const NACHRUECK_PX = 16;           // NACHRUECKEN_V1: ein verdraengtes Stueck steht so weit unter dem, das es verdraengt (aufs Raster gerundet)
const TANK_OBEN_PX = 30;           // TANK_VERLAUF_V1: Innenabstand oben/unten des Tank-Koerpers (die Fuehler-Marken sitzen dazwischen gleich verteilt)
const TANK_UNTEN_PX = 10;
const TANK_STUFEN = 8;            // TANK_VERLAUF_V1: Zwischenstufen je Fuehler-Paar
const GRUPPE_INNEN = 0.25;         // GRUPPE_V1: zusammenlegen nur, wenn der Zeiger so weit (Anteil je Seite) innerhalb des Ziels losgelassen wird
const GRUPPEN_MAX = 50, GRUPPE_TEILE_MAX = 50;   // GRUPPE_V1: dieselben Grenzen wie gesicht.py gruppen_pruefen
const HEIL_MS = [0, 5000, 15000, 60000];   // FEHLER_GEHT_V1: Abstand bis zum naechsten ganzen Zeichnen nach einem Fehler; der letzte gilt weiter
const UHR_MS = 30000;              // Alter-Angaben laufen mit dieser Uhr weiter (ohne Neuzeichnen)
const HOCH_UNTER_PX = 760;         // eigene Breite darunter: Hochformat (Handy)
const QUER_JE_STROM_PX = 134;      // ... oder wenn die Strom-Kacheln nebeneinander schmaler wuerden als etwa 118 px
const SCHWELLE_W = 25;             // Fluss sichtbar ab |Leistung| > 25 W (altes Bild: BUS_SICHTBAR_W)
const SCHWELLE_AKKU_FLUSS_W = 50;  // Akku-Stich wie im alten Bild erst ueber 50 W (passt zum Wort 'Ruhe')
const NETZ_WENIG_FAKTOR = 4;   // NETZ_WENIG_V1 (23.12.2026): kommt aus Sonne und Akkus mindestens das Vierfache, ist es "wenig Bezug" ohne Rot -- ein paar Watt Nachregeln sind kein Netzbezug auf den ersten Blick
const NETZ_WENIG_MAX_W = 500;   // darueber ist Bezug Bezug, auch neben viel Sonne
const SCHWELLE_NETZ_BEZUG_W = 50;  // Netzbezug zaehlt erst ueber 50 W (altes Bild: BUS_NETZ_W, Netz-Kachel 'kein Bezug')
const SCHWELLE_WORT_AKKU_W = 50;   // Akku-Wort 'l\u00e4dt'/'entl\u00e4dt' erst ueber 50 W (altes Bild: akkuLage)
const SCHWELLE_WORT_GERAET_W = 20; // Heizstab/Geraete 'aus' bis 20 W (altes Bild: Heizstab- und Bad-Strang)
const LEISE_W = 100;               // darunter arbeitet ein Geraet, das die App nur misst, vielleicht gar nicht (Gastherme: nur die Umwaelzpumpe) -- "zieht Strom" wie im Zeitband (baender.js LEISE_W)
const ABGAS_BRENNT_C = 80;         // Rueckfall: Holzkessel 'brennt' ab dieser Abgastemperatur, nur ohne Rolle 'brennt'
// Rolle 'brennt' (Ableitung holz.brennt des Standorts, HA-Vorlage) geht vor der Schwelle (Hauptsitzung 24.11.)
const RAFF_MIN_PX = 40;   // KOMPAKT_V1: so niedrig wird eine Kachel hoechstens
const EINRAST_PX = 6;     // EINRASTEN_V1: so nah rastet eine Kante, Mitte oder ein gleicher Abstand ein (Auftrag Optik B "z. B. 6 px"; gewaehlt, nicht gemessen)
const EINRAST_NAH_PX = 160;   // EINRASTEN_V1: Kanten zaehlen nur von Stuecken, die quer hoechstens so weit weg sind (Zweitpruefer e2712d)
const NACHBAR_MAX_PX = 64;    // EINRASTEN_V1: Abstaende bis hierhin gelten als Abstand zwischen Nachbarn (weiter weg ist kein Nachbar; Bild 27.11.: 143 px zog weg)
// FEHLER_KLAR_V1: was Home Assistant ablehnt, als Satz. Bricht die Verbindung ab, liefert es {type, success, error: {code: 3, message}} -- daraus wurde "[object Object]"
function fehlerText(e) {
  const f = e && typeof e === "object" && e.error && typeof e.error === "object" ? e.error : e;
  if (f === 3 || (f && f.code === 3)) return "die Verbindung zu Home Assistant war kurz weg";
  if (f && typeof f === "object") return typeof f.message === "string" && f.message ? f.message : typeof f.code === "string" || typeof f.code === "number" ? "Fehler " + f.code : "unbekannter Fehler";
  return String(f);
}
// ZAHL_GANZ_V1: auch in den kleinen Zeilen bleiben Zahl und Einheit beisammen ("Untergrenze 0 %"); umgebrochen wird davor
function einheitFest(t) { return typeof t === "string" ? t.replace(/(\d) (?=(?:kWh|kW|Wh|W|%|\u00b0C|l|m\u00b3|\u20ac|ct|Uhr|min|h)(?![\w\u00e4\u00f6\u00fc]))/g, "$1\u00a0") : t; }

// KESSEL_V1: dieselbe Reihenfolge wie der Plan -- die Vorlage des Standorts, sonst die Abgastemperatur, erst ohne sie der Zustand, den der Kessel meldet
function holzBrennt(v) {
  const vorlage = v.hat("brennt") && v.ding && v.ding.rollen.brennt.ableitung;
  return v.hat("brennt") && (vorlage || v.st("abgas_c") !== "ok") ? v.s("brennt") === "on" : v.n("abgas_c") >= ABGAS_BRENNT_C;
}
// KESSEL_V1: Stundenwerte eines Zaehlers [{start, max, min}] und sein Stand jetzt -> der Zuwachs heute und im Monat und wie viele Abbraende heute begannen. Ein
// zurueckgestellter Zaehler zaehlt nicht. Zwei Stunden ohne Zuwachs trennen zwei Abbraende (wie abbraende() in vergangenheit.py). null = keine Aufzeichnung.
const kesselZahl = (v) => (/_c$/.test(v.hf) ? fC(v.n(v.hf)) : (isFinite(v.n(v.hf)) ? zk(Math.round(v.n(v.hf)), 0) : "\u2013") + " " + (v.w(v.hf).einheit || ""));   // ohne Temperatur der Zaehlerstand
const KESSEL_ZAEHLER = ["verbrauch_kwh", "verbrauch_m3", "volllast_h"];   // der erste, den es gibt, sagt die kWh; die Stunden stehen daneben
const KWH_JE_M3 = 10;   // ohne Angabe von der Gasrechnung
export function kesselSummen(liste, standJetzt, jetzt) {
  const L = (Array.isArray(liste) ? liste : []).map((e) => ({ t: typeof e.start === "number" ? (e.start < 1e11 ? e.start * 1000 : e.start) : Date.parse(e.start), v: Number(e.state !== null && e.state !== undefined ? e.state : e.max), min: e.min === null || e.min === undefined ? NaN : Number(e.min) }))
    .filter((e) => isFinite(e.t) && isFinite(e.v)).sort((a, b) => a.t - b.t);
  if (!L.length) return null;
  if (isFinite(standJetzt)) L.push({ t: Math.floor(jetzt / 3600000) * 3600000, v: standJetzt, min: NaN });   // die laufende Stunde, wie die anderen mit ihrem Anfang
  const d = new Date(jetzt), tag = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime(), monat = new Date(d.getFullYear(), d.getMonth(), 1).getTime();
  const aus = { heute: 0, monat: 0, abbraende: 0, ab: Math.max(monat, L[0].t) };
  // ein Aussetzer, kein neuer Zaehler: der alte Stand ist binnen sechs Stunden wieder da, unter 1000 schon in der naechsten (so viel verbraucht kein Kessel in einer Stunde). Unter 50 kann er auch jeden Tag neu beginnen
  const gross = (i, v) => L.slice(i + 1, i + 7).some((x, n) => x.v >= Math.max(v, 50) && (n === 0 || x.v >= 1000));
  while (L.length > 1 && L[0].v < 1 && gross(0, 0)) L.shift();
  let vor = isFinite(L[0].min) && (L[0].min >= L[0].v / 2 || L[0].v < 50) ? L[0].min : L[0].v, letzt = -Infinity;
  for (const [i, e] of L.entries()) {
    if (vor >= 50 && e.v < vor / 2 && gross(i, vor)) continue;
    const z = e.v - vor;
    vor = e.v;
    if (!(z > 0)) continue;
    if (e.t >= monat) aus.monat += z;
    if (e.t >= tag) aus.heute += z;
    if (e.t >= tag && e.t - letzt > 2.5 * 3600000) aus.abbraende++;
    letzt = e.t;
  }
  return aus;
}
// TAGE_V1: "Je Tag" im Fenster eines Teils: Strom, Laufzeit und Starts der letzten sieben Tage, gerechnet aus den eingerichteten Messwerten (keine Tageszaehler noetig).
// Je Platz die Reihen: [Name, Rolle ("#haupt" = die Zahl der Kachel), Anteil: 1 nur plus, -1 nur minus, true = nachts darf der Messwert fehlen]; lauf = Rolle, aus der Laufzeit und Starts kommen.
const TAGE_N = 7, TAGE_SLOT_MS = 300000;   // so lange hebt Home Assistant die Fuenf-Minuten-Werte auf (zehn Tage)
const TAGE = {
  netz: { reihen: [["Bezug", "w", 1], ["Einspeisung", "w", -1]] },
  pv: { reihen: [["Erzeugt", "#haupt", 1, true]] },
  pv_zusatzakku: { reihen: [["Erzeugt", "w", 1, true]] },
  pv_teil: { reihen: [["Erzeugt", "w", 1, true]] },   // PV_EINE_KACHEL_V1
  hausakku: { reihen: [["Geladen", "lade_w", 1], ["Entladen", "entlade_w", 1]] },
  zusatzakku: { reihen: [["Geladen", "netto_w", -1], ["Entladen", "netto_w", 1]] },
  auto: { reihen: [["Geladen", "lade_kw", 1]] },
  waermepumpe: { reihen: [["Strom", "#haupt", 1]], lauf: ["#haupt", SCHWELLE_W] },
  heizstab: { reihen: [["Strom", "el_w", 1]] },
  solarthermie: { reihen: [], lauf: ["pumpe", 0], laufName: "Pumpe" },
  "#haus": { reihen: [["Verbrauch", "w", 1], ["Grundlast", "grundlast", 1]] },
};
const TAGE_FEHLT = 3;             // so viele Abschnitte (15 Minuten) duerfen an einem vollstaendigen Tag fehlen, sonst traegt die Zahl einen Stern und fehlt an der Kachel
const HEUTE_TAKT_MS = 300000, HEUTE_ALT_MS = 1800000;   // HEUTE_V1: neu geholt alle fuenf Minuten; aelter als eine halbe Stunde steht es nicht mehr da
// L = [[Reihen je Messwert: {start -> Wert}]], alle Messwerte einer Rolle zusammen; -> [{t, plus, minus, stunden, starts, da}] je Kalendertag (Ortszeit), da = es gibt Werte, voll = es fehlen hoechstens TAGE_FEHLT (die letzten Minuten sind noch nicht aufgezeichnet)
function tageLeer(jetzt) {
  const T = [], d = new Date(jetzt);
  for (let k = TAGE_N - 1; k >= 0; k--) {
    const a = new Date(d.getFullYear(), d.getMonth(), d.getDate() - k).getTime(), b = Math.min(jetzt, new Date(d.getFullYear(), d.getMonth(), d.getDate() - k + 1).getTime());
    T.push({ t: a, bis: b, plus: 0, minus: 0, stunden: 0, starts: 0, n: 0 });
  }
  return T;
}
// Laufzeit und Starts aus dem Zustand "laeuft" (an/aus): dieselbe Quelle wie das Wort der Kachel. liste = [[Zeit, Zustand]], der erste gilt ab Beginn der Abfrage
export function laufSummen(liste, jetzt) {
  const T = tageLeer(jetzt), L = liste.slice().sort((x, y) => x[0] - y[0]);
  let an = null, letzt = 0;
  L.forEach(([t, z], i) => {
    if (z !== "on" && z !== "off") return;
    const bis = i + 1 < L.length ? L[i + 1][0] : jetzt;
    for (const x of T) {
      const h = Math.min(bis, x.bis) - Math.max(t, x.t);
      if (h <= 0) continue;
      x.n += h;
      if (z === "on") x.stunden += h / 3600000;
      if (z === "on" && an === false && t >= x.t && t - letzt <= TAGE_FEHLT * TAGE_SLOT_MS) x.starts++;
    }
    an = z === "on";
    letzt = bis;
  });
  return T.map((x) => ({ t: x.t, plus: 0, minus: 0, stunden: x.stunden, starts: x.starts, da: x.n > 0, voll: x.n > 0 && x.bis - x.t - x.n <= TAGE_FEHLT * TAGE_SLOT_MS }));
}
// Ein Wechselrichter meldet nachts oft nichts: eine Luecke, vor und nach der er unter 100 W lag, zaehlt als null -- nie zwischen 10:30 und 14:30 Uhr und nie laenger als 18 Stunden
function nachtFuellen(W, je, von, jetzt) {
  const Z = Array.from(W.keys()).sort((a, b) => a - b), aus = new Map(W);
  if (!Z.length) return aus;
  const klein = (t) => Math.abs(W.get(t) * je) < 0.1, S = TAGE_SLOT_MS;
  const mittag = (a, b) => { const d = new Date(a); for (let k = 0; k < 2; k++) { const m = (h) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + k, h, 30).getTime(); if (m(10) < b && m(14) > a) return true; } return false; };
  const fuelle = (a, b) => { if (b > a && b - a <= 18 * 3600000 && !mittag(a, b)) for (let t = a; t < b; t += S) aus.set(t, 0); };
  if (klein(Z[0])) fuelle(Math.ceil(von / S) * S, Z[0]);
  for (let i = 1; i < Z.length; i++) if (Z[i] - Z[i - 1] > S && klein(Z[i - 1]) && klein(Z[i])) fuelle(Z[i - 1] + S, Z[i]);
  if (klein(Z[Z.length - 1])) fuelle(Z[Z.length - 1] + S, Math.floor(jetzt / S) * S);
  return aus;
}
export function tageSummen(werte, jetzt, je, ueber) {
  const T = tageLeer(jetzt);
  let i = 0, an = null, letzt = 0;
  for (const [t, v, halb] of werte.slice().sort((x, y) => x[0] - y[0])) {   // halb: ein Teil des Werts ist unbekannt, er zaehlt mit, der Tag gilt aber nicht als vollstaendig
    if (!isFinite(t) || !isFinite(v)) continue;
    while (i < T.length && t >= T[i].bis) i++;
    if (i >= T.length) break;
    const laeuft = v > ueber;
    if (t >= T[i].t) {
      const x = T[i], h = TAGE_SLOT_MS / 3600000;
      if (halb) x.halb = true; else x.n++;
      if (v > 0) x.plus += v * je * h; else x.minus -= v * je * h;
      if (laeuft) x.stunden += h;
      if (laeuft && an === false && t - letzt <= 3 * TAGE_SLOT_MS) x.starts++;   // nach einer Luecke weiss niemand, ob es ein Start war
    }
    an = laeuft;
    letzt = t;
  }
  return T.map((x) => ({ t: x.t, plus: x.plus, minus: x.minus, stunden: x.stunden, starts: x.starts, da: x.n > 0 || !!x.halb, voll: x.n > 0 && (x.bis - x.t) / TAGE_SLOT_MS - x.n - (x.bis === jetzt ? 3 : 0) <= TAGE_FEHLT }));
}
const tageIds = (art) => Array.from(new Set([].concat.apply([], art.reihen.concat(art.lauf || [], art.netz || []).map((r) => r.ids.concat(r.abzug || [], r.hoch || [])))));
const FLUSS_REF_W = 10000;         // Leistung fuer die schnellste Animation
const KURVE_H = 24;                // Verlauf im Fenster: Stunden zurueck
const KURVE_LANG_H = 72;           // KURVE_LANG_V1: der Umschalter "3 Tage"
// SATZ_ANZEIGE_V1: der Sensor je Geraet (GESICHT_V16/V19) wird ueber die Registry der Seite gefunden (hass.entities wie panel.js _eigene):
// Plattform der Integration, translation_key "geraet", Kennung endet auf "_geraet_<id des Dings>" -- keine Entity-ID im Code.
const GERAET_PLATTFORM = "energiesteuerung";
const GERAET_SCHLUESSEL = "geraet";
const GERAET_ENDE = "_geraet_";
const GERAET_ID = /^[a-z0-9_]{1,40}$/;                     // SATZ_ANZEIGE_V1: wie GERAET_ID in gesicht.py (Teil der entity_id)
const GERAET_TON = { "l\u00e4uft": "gruen", "gesperrt": "orange", "Fehler": "rot" };   // SATZ_ANZEIGE_V1: Farbe des Worts (sonst neutral)
const KURVE_SLOT_MS = 300000;      // 5 min

const WORT = {
  unavailable: "Messwert fehlt",
  unknown: "unbekannt",
  fehlt: "Messwert fehlt",
  uneinheitlich: "nicht summierbar",
  ohne: "ohne Messwert",   // OHNE_MESSWERT_V1: dem Ding ist kein Wert zugeordnet -- kein Fehler
};
const NUR_GEZEIGT_WORT = "steuert die App nicht";   // DASHBOARD_SCHEMA_V1: Kaesten der Art gezeigt (der Plan rechnet sie nicht)
const OHNE_MESSWERT_SATZ = "F\u00fcr dieses Ger\u00e4t ist kein Messwert zugeordnet. Zuordnen: DEWO Energiesteuerung \u2192 Konfigurieren \u2192 Anlage \u00e4ndern.";
// QUELLEN_V1: eine Zeile "Rolle \u2192 Entity \u00b7 liefert | tot | fehlt in HA"
const QUELLE_WORT = { ok: "liefert", unavailable: "tot (nicht verf\u00fcgbar)", unknown: "tot (unbekannt)", fehlt: "fehlt in HA", uneinheitlich: "nicht summierbar" };
const PV_OHNE_ZUSATZAKKU = true;   // PV_OHNE_ZUSATZAKKU_V1: false = pv.w roh wie V11
const ABZUG_SCHLUESSEL = "d2.batterie_w";   // PV_OHNE_ZUSATZAKKU_V1: Leistung der Batterie des Zusatzakkus (> 0 gibt ab), wie zeitstrahl.py
const DAZU_WORT = " \u00b7 mit dem, was gerade in den Zusatzakku geht";   // PV_EINE_KACHEL_V1
const ABZUG_WORT = " \u00b7 ohne Abgabe des Zusatzakkus";   // PV_OHNE_ZUSATZAKKU_V1: Zahnrad-Zeile der korrigierten Rolle
function quelleText(schluessel, eid, st) {
  return (schluessel ? schluessel + " \u2192 " : "") + (eid || "?") + " \u00b7 " + (QUELLE_WORT[st] || st);
}
// HERKUNFT_V1 (27.12.2026): woher ein Wert kommt, im Fenster hinter seinem Alter. Gelesen aus dem Verzeichnis von Home Assistant (platform) und den Namen, unter denen die App ihre
// eigenen Werte ablegt; ist beides stumm, steht nichts da. N: Normierung des Standorts (eid -> Form mit quelle, summe oder paar), titel: Name einer Integration.
export function herkunft(eid, H, N, titel) {
  const f = (N || {})[eid] || {}, Q = typeof f.quelle === "string" ? [f.quelle] : Array.isArray(f.summe) ? f.summe : Array.isArray(f.paar) ? f.paar : [eid], W = [];
  for (const id of Q) {
    const e = ((H && H.entities) || {})[id], p = e && e.platform, g = p === GERAET_PLATTFORM && ((H && H.devices) || {})[e.device_id];   // evcc_ha.py: was die Integration selbst aus evcc holt, haengt am Geraet evcc
    const w = /^sensor\.es_(evcc_|pv_evcc$)/.test(id) || (g && g.manufacturer === "evcc.io") ? "direkt aus evcc" : id === "sensor.es_boersenpreis" ? "B\u00f6rsenpreis, holt die App selbst" : id === "sensor.es_pv_ersatz" ? "berechnet die App aus dem Wetter"
      : p === GERAET_PLATTFORM ? "berechnet die App" : p === "evcc_intg" ? "aus evcc, \u00fcber Home Assistant" : p ? "aus Home Assistant (" + ((titel && titel(p)) || p) + ")" : ((H && H.states) || {})[id] ? "aus Home Assistant" : "";
    if (w && W.indexOf(w) < 0) W.push(w);
  }
  return W.join(" und ");
}
const ROH_WORT = { on: "an", off: "aus", Ein: "an", Aus: "aus", true: "ja", false: "nein", online: "erreichbar", offline: "nicht erreichbar" };
const AUTO_MODUS = { off: "Aus", smart: "Smart", now: "Schnell", pv: "PV", minpv: "Min+PV" };

// ---- EINE Platz-Quelle: [bereich, platz] in fester Reihenfolge je Bereich. Der Bereich sagt, wo im Bild ein Ding steht:
// kopf (kleine Marken oben), strom (an der Schiene), quellen (Waerme-Erzeuger links), speicher (Puffer), mitte (Heizstab, Warmwasser),
// gebaeude (rechts). '#haus' ist die Kachel fuer den Hausverbrauch mit den gemessenen Geraeten.
const PLATZ_QUELLE = [
  ["kopf", "aussen"], ["kopf", "heizraum"],
  ["strom", "netz"], ["strom", "pv"], ["strom", "pv_zusatzakku"], ["strom", "hausakku"], ["strom", "zusatzakku"], ["strom", "auto"], ["strom", "#haus"],
  ["quellen", "holzkessel"], ["quellen", "heizkessel"], ["quellen", "waermepumpe"], ["quellen", "solarthermie"],
  ["speicher", "puffer"],
  ["mitte", "heizstab"], ["mitte", "warmwasser"],
  ["gebaeude", "haus"], ["gebaeude", "nebengebaeude"],
];
// Ableitungen des Standorts, die eine Kachel als Rolle bekommt: Katalog-Schluessel -> [Ding, Feld]
const ABLEITUNG_ZU = { "puffer.inhalt_kwh": ["puffer", "inhalt_kwh"], "haus.ac_bus_w": ["#haus", "w"], "haus.grundlast_kw": ["#haus", "grundlast"], "aus.verteiler": ["warmwasser", "plan"] };   // WW_REICHT_V1: der Plan an der Warmwasser-Kachel (nur gelesen, nie als Wert gezeigt)   // GRUNDLAST_KACHEL_V1

// Bereich eines Dings: zuerst nach Platz, sonst nach Klasse/Seite (unbekannte Plaetze hinten in ihrem Bereich)
function bereichFuer(d) {
  for (const q of PLATZ_QUELLE) if (q[1] === d.platz) return q[0];
  if (d.klasse === "umgebung") return "kopf";
  if ((d.klasse === "quelle" || d.klasse === "speicher") && d.seite === "strom") return "strom";
  if (d.klasse === "speicher") return "speicher";
  if (d.klasse === "gebaeude") return "gebaeude";
  if (d.klasse === "wandler" && d.seite === "beide") return "quellen";
  return d.seite === "strom" ? "strom" : "quellen";
}
function rangFuer(schluessel) {
  for (let i = 0; i < PLATZ_QUELLE.length; i++) if (PLATZ_QUELLE[i][1] === schluessel) return i;
  return 1000;
}
// Tabelle: je Ansicht {bereich, folge} -- nur was es gibt, ohne Luecke. Beide Ausrichtungen lesen dieselbe Tabelle.
function tabelle(ansichten) {
  const je = {};
  for (const a of ansichten) (je[a.bereich] = je[a.bereich] || []).push(a);
  const tab = {};
  for (const z of Object.keys(je)) {
    je[z].sort((a, b) => a.rang - b.rang || a.folge - b.folge);
    je[z].forEach((a, i) => { tab[a.id] = { bereich: z, folge: i, anzahl: je[z].length }; });
  }
  return tab;
}

// ---- KOPF_OBEN_V1 ----
const UMGEBUNG_ZU = ["holzkessel", "heizkessel", "puffer", "waermepumpe", "warmwasser"];   // ein Raumfuehler der Heizung steht im Fenster des ersten Teils, das es gibt
// KENNZAHLEN_V1: dieselbe Reihe in jedem Haus. Holz und Hausakku aus dem Plan (aus.verteiler), Autarkie und Ersparnis von der Rahmen-Seite (energiesteuerung/kosten). Was es im Haus nicht gibt, hat keine Kachel.
const KPI_HAUS = [["#kpi5", "holz", "holzkessel"], ["#kpi6", "akku", "hausakku"], ["#kpi7", "autark", "netz"], ["#kpi8", "geld", ""]];   // Kennung, Inhalt, Fenster beim Antippen
const KPI_MIN_PX = 140;
const kpiFrueher = (i, weg) => /^#kpi[0-4]$/.test(i) || i === "+einschalten" && weg.has(i);
// Gespeicherte Anordnung aus der Zeit vor KOPF_OBEN_V1 und vor den heutigen Kennzahlen: Marken ueber dem Bild fallen weg, alles andere behaelt seinen Platz und rueckt
// gemeinsam um den leeren Streifen nach oben. Die heutigen Kennzahlen uebernehmen die Plaetze der frueheren (kpiFrueher), der Reihe nach; stehen die allein in einer
// Reihe, wird sie fuer sie gleich breit geteilt. Ohne beides unveraendert. weg = Kennungen, die keine Kachel mehr haben.
const MARKE_HOCH_PX = 70;   // Marken sind 27 hoch, "Geraete einschalten" 60, die kleinste Kachel 87
export function anordnungOhneMarken(d, weg) {
  if (!d) return d;
  const out = Object.assign({}, d);
  for (const art of ["quer", "hoch"]) {
    const K = d[art] && d[art].kacheln;
    if (!K || !Object.keys(K).some((i) => weg.has(i) || kpiFrueher(i, weg))) continue;
    const N = {}, vor = Object.keys(K).filter((i) => kpiFrueher(i, weg)), eins = vor.filter((i) => i[0] === "#").map((i) => K[i])[0];
    const alt = eins ? vor.filter((i) => i[0] === "#" || Math.abs(K[i][1] - eins[1]) <= 8).map((i) => K[i]).sort((a, b) => a[1] - b[1] || a[0] - b[0]) : [];
    for (const i of Object.keys(K)) if (!weg.has(i) && !vor.includes(i)) N[i] = K[i].slice();
    const gross = Object.keys(K).filter((i) => weg.has(i) && K[i][3] >= MARKE_HOCH_PX).map((i) => K[i][1]);   // faellt eine ganze Kachel weg, rueckt der Rest nicht hoch: nur die flache Zeile ganz oben gibt ihren Platz frei
    const oben = Math.min(...Object.keys(N).map((i) => N[i][1]), ...alt.map((q) => q[1]), ...gross), hoch = isFinite(oben) ? Math.max(0, oben - KOPF_LUFT_PX) : 0;
    const neu = KPI_HAUS.map((q) => q[0]).filter((i) => !N[i]);
    const frei = alt.length > 2 && alt.every((q) => Math.abs(q[1] - alt[0][1]) <= 8) && !Object.values(N).some((q) => alt.some((y) => q[1] < y[1] + y[3] && y[1] < q[1] + q[3]));
    if (frei && neu.length) {
      const l = alt[0][0], e = alt[alt.length - 1], luft = Math.max(0, alt[1][0] - alt[0][0] - alt[0][2]), b = (e[0] + e[2] - l - (neu.length - 1) * luft) / neu.length;
      neu.forEach((i, n) => { N[i] = [l + n * (b + luft), alt[0][1], b, Math.max(...alt.map((q) => q[3]))]; });
    } else neu.slice(0, alt.length).forEach((i, n) => { N[i] = alt[n].slice(); });
    for (const i of Object.keys(N)) N[i][1] = Math.max(0, N[i][1] - hoch);
    out[art] = Object.keys(N).length ? Object.assign({}, d[art], { kacheln: N }) : null;
  }
  return out;
}

// SEITE_KOMPAKT_V1: gespeicherte Anordnung ohne die Kaesten, die jetzt in der Zeile stehen. Der Rest bleibt, wo ihn der Mensch hingelegt hat.
function anordnungOhne(d, weg) {
  if (!d || !weg.size) return d;
  const out = Object.assign({}, d);
  for (const art of ["quer", "hoch"]) {
    const K = d[art] && d[art].kacheln;
    if (!K || !Object.keys(K).some((i) => weg.has(i))) continue;
    const N = {};
    for (const i of Object.keys(K)) if (!weg.has(i)) N[i] = K[i];
    out[art] = Object.keys(N).length ? Object.assign({}, d[art], { kacheln: N }) : null;
  }
  return out;
}

// ---- Anordnung (ANORDNUNG_V1): '' = gut, sonst der Grund -- dieselben Grenzen wie gesicht.py anordnung_pruefen ----
function anordnungPruefen(d) {
  if (!d || typeof d !== "object" || Array.isArray(d)) return "keine Anordnung";
  if (d.version !== ANORDNUNG_VERSION) return "Version " + String(d.version) + " statt " + ANORDNUNG_VERSION;
  for (const k of Object.keys(d)) if (["version", "um", "quer", "hoch"].indexOf(k) < 0) return "unbekannter Schl\u00fcssel " + k;
  if (d.um !== undefined && typeof d.um !== "string") return "um ist kein Text";
  for (const art of ["quer", "hoch"]) {
    const f = d[art];
    if (f === undefined || f === null) continue;
    if (typeof f !== "object" || Array.isArray(f) || Object.keys(f).some((k) => k !== "kacheln" && k !== "gruppen") || !f.kacheln || typeof f.kacheln !== "object" || Array.isArray(f.kacheln)) return art + ": Form falsch";
    const ids = Object.keys(f.kacheln);
    if (ids.length < 1 || ids.length > 200) return art + ": " + ids.length + " Kacheln";
    for (const i of ids) {
      const r = f.kacheln[i];
      if (i.length < 1 || i.length > 80) return art + ": Name einer Kachel unbrauchbar";
      if (!Array.isArray(r) || r.length !== 4 || !r.every((v) => typeof v === "number" && isFinite(v))) return art + ": " + i + " ist kein Rechteck";
      const x = r[0], y = r[1], w = r[2], h = r[3];
      if (!(x >= 0 && x <= 1 && w > 0 && w <= 1 && x + w <= 1.001 && y >= 0 && y <= 20000 && h >= 4 && h <= 2000)) return art + ": " + i + " au\u00dferhalb des Bildes";
    }
    if (f.gruppen !== undefined) { const g = gruppenPruefen(f.gruppen); if (g) return art + ": " + g; }
  }
  return "";
}
// GRUPPE_V1: Form der Gruppen einer Ausrichtung (Liste von Listen der Ding-Kennungen, jede Kennung hoechstens einmal)
function gruppenPruefen(g) {
  if (!Array.isArray(g) || g.length > GRUPPEN_MAX) return "Gruppen: keine Liste";
  const schon = new Set();
  for (const t of g) {
    if (!Array.isArray(t) || t.length < 2 || t.length > GRUPPE_TEILE_MAX) return "Gruppen: eine Gruppe braucht 2 bis " + GRUPPE_TEILE_MAX + " Teile";
    for (const i of t) {
      if (typeof i !== "string" || i.length < 1 || i.length > 80) return "Gruppen: Name eines Teils unbrauchbar";
      if (schon.has(i)) return "Gruppen: " + i + " steht zweimal";
      schon.add(i);
    }
  }
  return "";
}
// NACHRUECKEN_V1: R = [{l, t, w, h}], fest = Indizes, die stehen bleiben (das Abgelegte). Was einem festen oder schon verschobenen Stueck
// naeher kommt als ABSTAND_MIN_PX, rueckt unter es (NACHRUECK_PX, aufs Raster), kettenweise; nur t aendert sich, nichts rutscht hoch;
// von oben nach unten abgearbeitet, so bleibt die Reihenfolge zweier Stuecke, die an dieselbe Stelle ruecken wuerden.
// -> true, oder false, wenn ein Stueck unter 20000 px fiele (dann nichts uebernehmen).
// REIHEN_V1 (Zweitpruefer e2812a MUSS): reihen (aus reihenBilden) -- rueckt ein Glied einer Reihe, rueckt die ganze Reihe auf dieselbe Oberkante;
// Glieder derselben Reihe schieben einander nie.
function nachruecken(R, fest, reihen) {
  const m = ABSTAND_MIN_PX;
  const nah = (a, b) => a.l < b.l + b.w + m && b.l < a.l + a.w + m && a.t < b.t + b.h + m && b.t < a.t + a.h + m;
  const zu = new Map();
  if (reihen) for (const r of reihen) if (r.m.length > 1) for (const i of r.m) zu.set(i, r.m);
  const istFest = new Set(fest);
  const arbeit = fest.slice();
  const folge = R.map((_, i) => i).sort((a, b) => R[a].t - R[b].t || R[a].l - R[b].l);   // von oben nach unten: die Reihenfolge bleibt
  for (let n = 0; arbeit.length; n++) {
    if (n > 20000) return false;
    const qi = arbeit.shift();
    const q = R[qi], qr = zu.get(qi);
    for (const i of folge) {
      if (istFest.has(i) || i === qi || (qr && qr.indexOf(i) >= 0) || !nah(q, R[i])) continue;
      R[i].t = Math.ceil((q.t + q.h + NACHRUECK_PX) / RASTER_PX) * RASTER_PX;
      if (R[i].t + R[i].h > 20000) return false;
      arbeit.push(i);
      const ri = zu.get(i);
      if (ri) for (const j of ri) if (j !== i && !istFest.has(j) && R[j].t < R[i].t) { R[j].t = R[i].t; arbeit.push(j); }
    }
  }
  return true;
}
// REIHEN_V1: nach einem Nachruecken, das die Reihen nicht kannte (Groesse an Inhalt), jede Reihe wieder auf die Oberkante ihres tiefsten Glieds
function reihenAngleichen(R, reihen) {
  for (const r of reihen) {
    if (r.m.length < 2) continue;
    const T = Math.max(...r.m.map((i) => R[i].t));
    for (const i of r.m) if (R[i].t < T) { R[i].t = T; if (!nachruecken(R, [i], reihen)) return false; }
  }
  return true;
}
// GROESSE_AN_INHALT_V1: nur von den geaenderten Stuecken aus -- kommt ein Stueck einem geaenderten oder schon gerueckten Stueck darueber
// (Oberkante kleiner) naeher als ABSTAND_MIN_PX, rueckt es mit NACHRUECK_PX Abstand darunter (aufs Raster); bis nichts mehr rueckt (Fixpunkt,
// Zweitpruefer e2712a). Nur senkrecht, die Reihenfolge bleibt, eine Luecke bleibt stehen; Paare, die vorher schon eng standen, bleiben.
// Ein festes Stueck (senkrechte Schiene) rueckt nie allein: kommt ihm ein Stueck von oben zu nah, rueckt es mit allem, was nicht ueber ihm
// begann, um denselben Betrag nach unten -- der untere Teil bleibt in sich gleich, nichts rutscht neben der Schiene darunter.
function inhaltNachruecken(R, aktiv, fest) {
  const m = ABSTAND_MIN_PX;
  const nah = (a, b) => a.l < b.l + b.w + m && b.l < a.l + a.w + m && a.t < b.t + b.h + m && b.t < a.t + a.h + m;
  const t0 = R.map((r) => r.t);
  const akt = new Set(aktiv);
  const unter = (a) => Math.ceil((a.t + a.h + NACHRUECK_PX) / RASTER_PX) * RASTER_PX;
  for (let runde = 0; runde < 2000; runde++) {
    let bewegt = false;
    for (const i of akt) {
      const a = R[i];
      for (let f = 0; f < R.length; f++) {   // zuerst die festen: Block mit allem darunter
        if (f === i || !(fest && fest[f]) || t0[f] <= t0[i] || !nah(a, R[f])) continue;
        const d = unter(a) - R[f].t;
        if (d <= 0) continue;
        for (let j = 0; j < R.length; j++) if (t0[j] >= t0[f]) { R[j].t += d; if (R[j].t + R[j].h > 20000) return false; akt.add(j); }
        bewegt = true;
      }
      for (let j = 0; j < R.length; j++) {
        if (j === i || (fest && fest[j]) || t0[j] <= t0[i] || !nah(a, R[j])) continue;
        const t = unter(a);
        if (t > R[j].t) {
          R[j].t = t;
          if (R[j].t + R[j].h > 20000) return false;
          akt.add(j); bewegt = true;
        }
      }
    }
    if (!bewegt) return true;
  }
  return false;
}
// KOMPAKT_PACKEN_V1: von oben nach unten (nach Oberkante) -- jedes Stueck steht so hoch wie moeglich: NACHRUECK_PX unter dem tiefsten schon
// gestellten Stueck, das waagrecht mit ihm ueberlappt (die Schiene gilt als bildbreit), unter der waagrechten Schiene SCHIENE_LUFT_PX (Platz fuer die
// Anschluesse), sonst ganz oben. So bleibt die Reihenfolge je Spalte, und es entsteht keine Ueberlappung.
const SCHIENE_LUFT_PX = 28;   // wie die gespeicherte Anordnung 25.11. (Schiene 47 + 12, Kacheln ab 87)
// REIHEN_V1 (Nutzer 28.11. 17:30: "man kann keinen streifen mit den kpi kacheln drunter bauen, weil's dann immer oben ran rutscht"): Stuecke mit
// gleicher Oberkante bilden eine Reihe und ruecken gemeinsam -- beim Zusammenruecken steht die Reihe unter dem tiefsten Stueck darueber, das mit
// irgendeinem ihrer Glieder waagrecht ueberlappt; in der Anzeige (Raffen) verschiebt sich die Reihe um das Groesste ihrer Glieder. Gleich heisst
// genau gleich (bis REIHE_TOL_PX = Rundung): das Einrasten (6 px) und das Raster (8 px) bringen ein Stueck genau auf die Oberkante, und gepackte
// Reihen bleiben beim naechsten Packen dieselben. Waagrecht ueberlappende Stuecke sind nie eine Reihe; die Schiene steht immer allein.
const REIHE_TOL_PX = 0.5;
function reihenBilden(R, istSchiene) {
  const folge = R.map((_, i) => i).sort((a, b) => R[a].t - R[b].t || R[a].l - R[b].l);
  const reihen = [];
  for (const i of folge) {
    const r = reihen.length ? reihen[reihen.length - 1] : null;
    const p = R[i];
    if (r && !r.schiene && !istSchiene[i] && p.t - R[r.m[0]].t <= REIHE_TOL_PX && r.m.every((j) => !(R[j].l < p.l + p.w && p.l < R[j].l + R[j].w))) r.m.push(i);
    else reihen.push({ m: [i], schiene: !!istSchiene[i] });
  }
  // nur Nachbarn (Zweitpruefer e2812a): steht zwischen zwei Gliedern ein fremdes Stueck quer ueber ihrer Oberkante (z. B. der Puffer zwischen
  // Holzkessel und Heizstab), ist es keine Reihe mehr -- zufaellig gleiche Oberkanten in fremden Spalten koppeln nicht
  const out = [];
  for (const g of reihen) {
    if (g.m.length < 2) { out.push(g); continue; }
    const T = R[g.m[0]].t;
    const m = g.m.slice().sort((a, b) => R[a].l - R[b].l);
    let cur = [m[0]];
    for (let k = 1; k < m.length; k++) {
      const lo = R[m[k - 1]].l + R[m[k - 1]].w, hi = R[m[k]].l;
      const sperrt = R.some((c, ci) => g.m.indexOf(ci) < 0 && !istSchiene[ci] && c.t < T - REIHE_TOL_PX && c.t + c.h > T + REIHE_TOL_PX && c.l < hi && lo < c.l + c.w);
      if (sperrt) { out.push({ m: cur, schiene: false }); cur = [m[k]]; } else cur.push(m[k]);
    }
    out.push({ m: cur, schiene: false });
  }
  return out;
}
function inhaltPacken(R, istSchiene) {
  const reihen = reihenBilden(R, istSchiene);
  const fertig = [];
  for (const r of reihen) {
    let t = 0;
    for (const j of fertig) {
      const q = R[j];
      for (const i of r.m) {
        const p = R[i];
        // waagrecht ohne Toleranz (eng nebeneinander bleibt nebeneinander); die waagrechte Schiene gilt als bildbreit (Zweitpruefer e2712b)
        if (!istSchiene[j] && !istSchiene[i] && !(q.l < p.l + p.w && p.l < q.l + q.w)) continue;
        t = Math.max(t, q.t + q.h + (istSchiene[j] ? SCHIENE_LUFT_PX : NACHRUECK_PX));
      }
    }
    const T = Math.ceil(t / RASTER_PX) * RASTER_PX;
    for (const i of r.m) { R[i].t = T; if (T + R[i].h > 20000) return false; }
    for (const i of r.m) fertig.push(i);
  }
  return true;
}
// AUFRUECKEN_V1 (Nutzer 29.12.2026: "schlechtes Handling ... wenn man dann alles nachruecken muss, damit eine Luecke geschlossen wird"): Hochformat, senkrechte Schiene.
// R = [{l, t, w, h, a, u}] wie es jetzt steht, a und u = Ober- und Unterkante vor der Aenderung; beides fehlt bei dem, was neu ist oder woanders hingelegt wurde.
// weg = [{l, t, w, h, luft}]: Stuecke, die von dort verschwunden sind, luft = ihr Abstand, der mitgeht.
// Regel: Jedes Stueck behaelt den Abstand zu dem, was unmittelbar ueber ihm stand (tiefste alte Unterkante). So rueckt nach, was unter einem frei gewordenen Platz steht, und
// eine Luecke, die jemand gelassen hat, bleibt. Naeher als NACHRUECK_PX kommt sich dabei nichts, was vorher weiter weg stand.
// opt: bewegt = Index des Hingelegten (was unter ihm steht, weicht nur, wenn es muss), paar = [Hingelegtes, Nachbar] nebeneinander, die gemeinsam ruecken, teile = Map
// Index -> Indizes der Teile, die aus dem Stueck herausgeloest wurden, sch = Index der Schiene, rand = Indizes neben ihr, randUnten = deren tiefste Unterkante vorher:
// die Schiene waechst und schrumpft mit ihnen. Aendert nur t (und h der Schiene).
export function aufruecken(R, weg, opt) {
  const { bewegt, paar, teile, sch, rand, randUnten } = Object.assign({ bewegt: -1, paar: null, teile: new Map(), sch: -1, rand: [], randUnten: 0 }, opt);
  const neben = (a, b) => a.l < b.l + b.w && b.l < a.l + a.w;
  const t0 = R.map((r) => r.t), S = sch >= 0 ? R[sch] : null;
  const folge = R.map((_, i) => i).filter((i) => i !== sch).sort((a, b) => t0[a] - t0[b] || R[a].l - R[b].l);
  const schub = (j) => {   // um so viel steht die Unterkante von j jetzt tiefer als vorher
    const d = Math.max(R[j].t + R[j].h, ...(teile.get(j) || []).map((k) => R[k].t + R[k].h)) - R[j].u;
    return j === bewegt ? Math.min(0, d) : d;
  };
  // Schub dessen, was unmittelbar ueber p stand; darueber(j) sagt, welche Stuecke ueber p stehen
  const folgt = (p, oben, darueber, ohne) => {
    let u = -1, d = 0;
    for (let j = 0; j < R.length; j++) if (R[j].u !== undefined && darueber(j) && neben(R[j], p) && R[j].u >= u) { u = R[j].u; d = schub(j); }
    for (const q of weg) if (q !== ohne && q.t < oben && neben(q, p) && q.t + q.h >= u) { u = q.t + q.h; d = folgt(q, q.t, (j) => R[j].a < q.t, q) - q.h - q.luft; }
    return d;
  };
  const grenze = (i) => {
    let g = 0;
    for (let j = 0; j < R.length; j++) {
      if (j === i || t0[j] >= t0[i] || !neben(R[j], R[i])) continue;
      const eng = R[i].a !== undefined && R[j].u !== undefined ? R[i].a - R[j].u : NACHRUECK_PX;   // was schon enger stand, darf so eng bleiben
      g = Math.max(g, R[j].t + R[j].h + (eng >= 0 && eng < NACHRUECK_PX ? eng : NACHRUECK_PX));
    }
    return g;
  };
  const ziel = (i) => {
    const p = R[i], ueber = (j) => j !== i && t0[j] < t0[i];
    // das Hingelegte und Neue bleibt, wo es liegt; rueckt das Stueck darueber hoch, geht es mit (getauscht)
    if (i === bewegt || p.a === undefined) return Math.max(grenze(i), t0[i] + Math.min(0, i === bewegt ? hochMit(i) : 0));
    return Math.max(grenze(i), p.a + folgt(p, p.a, ueber, null));
  };
  const hochMit = (i) => {
    let u = -1, d = 0;
    for (let j = 0; j < R.length; j++) if (j !== i && t0[j] < t0[i] && R[j].u !== undefined && neben(R[j], R[i]) && R[j].u >= u) { u = R[j].u; d = R[j].t + R[j].h - R[j].u; }
    return d;
  };
  let schFertig = !S;
  const schiene = () => {
    schFertig = true;
    const alt = S.t + S.h;
    S.t = ziel(sch);
    const u = rand.length ? (S.u === undefined ? alt : S.u) + Math.max(...rand.map((i) => R[i].t + R[i].h)) - randUnten : S.t + S.h;
    S.h = Math.max(RAFF_MIN_PX, u - S.t);
  };
  let erst = -1;
  for (const i of folge) {
    if (!schFertig && !rand.includes(i) && t0[i] >= t0[sch] && neben(R[i], S)) schiene();   // was unter der Schiene steht, folgt ihr
    if (paar && paar.includes(i)) {
      if (erst < 0) { erst = i; continue; }
      const [k, n] = paar, t = ziel(n), d = Math.max(t - t0[n], Math.min(0, grenze(k) - t0[k]));   // nebeneinander gelegt: beide um dasselbe
      for (const m of paar) R[m].t = t0[m] + d;
      continue;
    }
    R[i].t = ziel(i);
  }
  if (!schFertig) schiene();
}
// ---- EINRASTEN_V1: reine Rechnung (ohne Seite), je Achse gleich ----
// Ein Rechteck je Achse: p = Lage, n = Laenge auf der Achse, q/m = Lage/Laenge quer dazu. X: p=l n=w q=t m=h; Y: p=t n=h q=l m=w.
function achsRe(r, x) { return x ? { p: r.l, n: r.w, q: r.t, m: r.h } : { p: r.t, n: r.h, q: r.l, m: r.w }; }
function quer(a, b) { return a.q < b.q + b.m && b.q < a.q + a.m; }
// Ziele einer Achse aus den anderen Stuecken: Anfang, Mitte, Ende (mit ihrer Spanne quer dazu; a = null: ueber das ganze Bild) und die
// Abstaende zwischen direkten Nachbarn (quer ueberlappend, nichts dazwischen), dazu der Standardabstand ohne Paar
function einrastAchsZiele(R, x, laenge) {
  const A = R.map((r) => achsRe(r, x));
  const kanten = x ? [{ v: 0, a: null, b: null }, { v: laenge / 2, a: null, b: null }, { v: laenge, a: null, b: null }] : [{ v: 0, a: null, b: null }];
  for (const a of A) [a.p, a.p + a.n / 2, a.p + a.n].forEach((v, k) => kanten.push({ v: v, a: a.q, b: a.q + a.m, oben: k === 0 }));
  const abst = [{ g: GESTALT.abstand_px, a: null, b: null }];
  for (const a of A) {
    let nb = null;
    for (const b of A) if (b !== a && quer(a, b) && b.p >= a.p + a.n && (!nb || b.p < nb.p)) nb = b;
    if (nb) { const g = nb.p - (a.p + a.n); if (g > 0 && g <= NACHBAR_MAX_PX) abst.push({ g: g, a: a, b: nb }); }
  }
  return { A: A, kanten: kanten, abst: abst };
}
function einrastZiele(R, W, H) { return { X: einrastAchsZiele(R, true, W), Y: einrastAchsZiele(R, false, H), W: W, H: H }; }
// naechster Nachbar vor (Ende <= Anfang + tol) bzw. hinter (Anfang >= Ende - tol) dem Rechteck s, quer ueberlappend
function nachbarVor(s, Z, tol) { let v = null; for (const a of Z.A) if (quer(s, a) && a.p + a.n <= s.p + tol && a.p < s.p && (!v || a.p + a.n > v.p + v.n)) v = a; return v; }
function nachbarHinter(s, Z, tol) { let h = null; for (const a of Z.A) if (quer(s, a) && a.p >= s.p + s.n - tol && a.p + a.n > s.p + s.n && (!h || a.p < h.p)) h = a; return h; }
// beste Verschiebung d einer Achse (|d| <= tol) oder null. enden = Versatz der eigenen Kanten zu s.p; mitAnfang: Abstand nach vorn zaehlt
// (beim Ziehen), sonst nur das Ende (beim Groesse-Aendern bleibt der Anfang). Kanten gehen vor: ein gleicher Abstand zaehlt nur, wenn keine
// Kante in Reichweite ist (sonst stuende das Stueck 1-2 px neben der Kante, die man sieht)
// Kante eines Stuecks in der Naehe (quer hoechstens EINRAST_NAH_PX entfernt) oder Bildrand/-mitte
function kanteNah(s, z) { return z.a === null || Math.max(0, z.a - (s.q + s.m), s.q - z.b) <= EINRAST_NAH_PX; }
// buendig (Abstand 0 bis unter ABSTAND_MIN_PX) an einem quer ueberlappenden Stueck: beim Loslassen ruecke der Nachbar weg -- kein Ziel.
// nurEnde (Griff): nur die bewegte Kante zaehlt; an der festen Kante aendert sich nichts (Zweitpruefer e2712d)
function stoesst(s, Z, nurEnde) {
  for (const a of Z.A) {
    if (!quer(s, a)) continue;
    const g1 = a.p - (s.p + s.n), g2 = s.p - (a.p + a.n);
    if ((g1 > -0.5 && g1 < ABSTAND_MIN_PX) || (!nurEnde && g2 > -0.5 && g2 < ABSTAND_MIN_PX)) return true;
  }
  return false;
}
function einrastAchse(s, Z, enden, mitAnfang, tol) {
  let best = null;
  const nimm = (d) => {
    if (Math.abs(d) > tol || (best !== null && Math.abs(d) >= Math.abs(best) - 1e-9)) return;
    if (stoesst(mitAnfang ? { p: s.p + d, n: s.n, q: s.q, m: s.m } : { p: s.p, n: s.n + d, q: s.q, m: s.m }, Z, !mitAnfang)) return;
    best = d;
  };
  for (const o of enden) for (const z of Z.kanten) if (kanteNah(s, z)) nimm(z.v - (s.p + o));
  if (best !== null) return best;
  const v = mitAnfang ? nachbarVor(s, Z, tol) : null, h = nachbarHinter(s, Z, tol);
  for (const a of Z.abst) {
    if (v) nimm(v.p + v.n + a.g - s.p);
    if (h) nimm(h.p - a.g - (s.p + s.n));
  }
  return best;
}
// was nach dem Einrasten passt, als Linien: Kanten (senkrecht "v" bei x, waagrecht "w" bei y, mit Spanne) und gleiche Abstaende ("ab")
function einrastLinien(r, Z, ziehen) {
  const out = [];
  const eps = 0.5;
  for (const x of [true, false]) {
    const S = x ? Z.X : Z.Y, s = achsRe(r, x), voll = x ? Z.H : Z.W;
    const enden = ziehen ? [0, s.n / 2, s.n] : [s.n];
    const gesehen = new Map();
    for (const o of enden) for (const z of S.kanten) {
      if (Math.abs(z.v - (s.p + o)) >= eps || !kanteNah(s, z)) continue;
      const a0 = z.a === null ? 0 : Math.min(z.a, s.q), a1 = z.a === null ? voll : Math.max(z.b, s.q + s.m);
      const k = Math.round(z.v * 2);
      const g = gesehen.get(k);
      if (g) { g.a0 = Math.min(g.a0, a0); g.a1 = Math.max(g.a1, a1); } else { const l = { art: x ? "v" : "w", v: z.v, a0: a0, a1: a1 }; gesehen.set(k, l); out.push(l); }
    }
    // gleiche Abstaende: der eigene Abstand zu einem Nachbarn, der als Abstand zwischen anderen Nachbarn (oder als Standard) vorkommt
    const eig = [];
    const v = ziehen ? nachbarVor(s, S, eps) : null, h = nachbarHinter(s, S, eps);
    if (v) eig.push({ g: s.p - (v.p + v.n), von: v.p + v.n, q: Math.max(s.q, v.q) / 2 + Math.min(s.q + s.m, v.q + v.m) / 2 });
    if (h) eig.push({ g: h.p - (s.p + s.n), von: s.p + s.n, q: Math.max(s.q, h.q) / 2 + Math.min(s.q + s.m, h.q + h.m) / 2 });
    for (const e of eig) {
      if (e.g <= 0) continue;
      const paare = S.abst.filter((a) => Math.abs(a.g - e.g) < eps);
      if (!paare.length) continue;
      out.push({ art: "ab", x: x, von: e.von, bis: e.von + e.g, q: e.q, g: e.g });
      for (const a of paare.slice(0, 6)) if (a.a) out.push({ art: "ab", x: x, von: a.a.p + a.a.n, bis: a.b.p, q: Math.max(a.a.q, a.b.q) / 2 + Math.min(a.a.q + a.a.m, a.b.q + a.b.m) / 2, g: a.g });
    }
  }
  return out;
}
function r4(x) { return Math.round(x * 10000) / 10000; }

// ---- Zahlen und Woerter ----
function zk(x, n) { return x.toFixed(n).replace(".", ",").replace("-", "\u2212"); }
// LISTE_EINHEIT_V1: mehrere Sensoren einer Rolle (Ausgaenge der Wechselrichter) rechnet niemand vorher um, und der eine nennt W, der andere kW. Faktor von der
// Einheit des Sensors zur Einheit der Rolle; 1, wo es nichts umzurechnen gibt oder die Einheit unbekannt ist (dann bleibt es bei "uneinheitlich").
const EINHEIT_FAKTOR = { W: ["w", 1], kW: ["w", 1000], MW: ["w", 1000000], Wh: ["wh", 1], kWh: ["wh", 1000], MWh: ["wh", 1000000],
  s: ["zeit", 1], min: ["zeit", 60], h: ["zeit", 3600], d: ["zeit", 86400], L: ["l", 1], "m\u00b3": ["l", 1000] };   // KESSEL_EINHEIT_V1: ein Kessel (ETA) zaehlt seine Volllaststunden in Sekunden
export function aufEinheit(von, nach) {
  const a = EINHEIT_FAKTOR[von], b = EINHEIT_FAKTOR[nach];
  return a && b && a[0] === b[0] ? a[1] / b[1] : 1;
}
function fW(w) { if (!isFinite(w)) return "\u2013"; const a = Math.abs(w); return a >= 1000 ? zk(a / 1000, 1) + " kW" : Math.round(a) + " W"; }
function fWs(w) { return (isFinite(w) && Math.round(w) < 0 ? "\u2212" : "") + fW(w); }
function fC(t, n) { if (!isFinite(t)) return "\u2013"; return (n ? zk(t, n) : zk(Math.round(t), 0)) + " \u00b0C"; }
function fGrad(t) { return isFinite(t) ? zk(Math.round(t), 0) + "\u00b0" : "\u2013"; }
function kwhT(v) { return !isFinite(v) ? "\u2013" : (Math.abs(v) < 10 ? zk(v, 1) : zk(Math.round(v), 0)); }
function fPct(v) { return isFinite(v) ? zk(Math.round(v), 0) + " %" : "\u2013"; }
function fDauer(s) {
  if (!isFinite(s)) return "\u2013";
  const m = Math.round(s / 60);
  return m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min";
}
function fCt(n, einheit) {
  if (!isFinite(n)) return "\u2013";
  const ct = einheit === "EUR/kWh" || (einheit !== "ct/kWh" && n < 2) ? n * 100 : n;
  return zk(ct, 1) + " ct";
}
// Wert mit Einheit fuer Fenster und Unterzeilen (Vorzeichen bleibt)
function fEinheit(w) {
  if (w.st !== "ok") return WORT[w.st] || w.st;
  if (!isFinite(w.n)) return ROH_WORT[w.s] !== undefined ? ROH_WORT[w.s] : w.s;
  const e = w.einheit || "";
  if (e === "W") return fWs(w.n);
  if (e === "kW") return zk(w.n, 1) + " kW";
  if (e === "kWh") return kwhT(w.n) + " kWh";
  if (e === "Wh") return zk(Math.round(w.n), 0) + " Wh";
  if (e === "\u00b0C") return fC(w.n, 1);
  if (e === "%") return fPct(w.n);
  if (e === "EUR/kWh" || e === "ct/kWh") return fCt(w.n, e) + "/kWh";
  if (e === "s") return fDauer(w.n);
  const r = Math.round(w.n * 100) / 100;
  return zk(r, Number.isInteger(r) ? 0 : 2) + (e ? " " + e : "");
}
const seitT = (s) => (s.ruht ? alterT(s.lc).replace(/^vor /, "seit ") : alterT(s.lc));   // ALTER_EHRLICH_V1: "Ruhe, seit 82 min" -- es hat sich nichts geaendert, der Wert ist nicht veraltet
function alterT(iso) {
  const ms = Date.parse(iso || "");
  if (!isFinite(ms)) return "ohne Zeitstempel";
  const a = (Date.now() - ms) / 60000;
  if (a < 1) return "gerade eben";
  if (a < 120) return "vor " + Math.round(a) + " min";
  if (a < 48 * 60) return "vor " + Math.round(a / 60) + " h";
  return "vor " + Math.round(a / 1440) + " Tagen";
}
// SATZ_ANZEIGE_V1: Zustand des Sensors je Geraet -> {satz, wort, ton, stand, grund} fuer das Fenster (rein, wirft nie; node-Probe).
// Motor tot oder Geraet weg (unavailable/unknown): Wort 'nicht verfuegbar', Alter seit der letzten Aenderung des Sensors, kein Grund.
// Der Grund kommt als ein Satz: erster Buchstabe gross, Punkt am Ende (der Text selbst kommt unveraendert vom Motor).
// GRUND_AUS_V1 (Zweitpruefer Paket 11 SOLL 2): der Grund kommt roh vom Treiber (Umschrift, Fachwoerter) -- bis er Klartext ist, zeigt das
// Fenster ihn nicht (Satz, Wort, Alter genuegen). GRUND_KLARTEXT_V1 (Paket 13): an -- gezeigt wird nur grund_klartext (Klartext aus dem Motor),
// nie der rohe Grund. Rueckweg: GRUND_ZEIGEN = false.
const GRUND_ZEIGEN = true;
function geraetTexte(o) {
  if (!o || typeof o !== "object") return null;
  const at = o.attributes && typeof o.attributes === "object" ? o.attributes : {};
  const s = o.state === undefined || o.state === null ? "" : String(o.state);
  const tot = s === "" || s === "unavailable" || s === "unknown";
  const txt = (v) => (typeof v === "string" && v.trim() ? v.trim() : "");
  let g = tot || !GRUND_ZEIGEN ? "" : txt(at.grund_klartext);   // GRUND_KLARTEXT_V1: nie at.grund
  if (g) g = g.charAt(0).toUpperCase() + g.slice(1) + (/[.!?]$/.test(g) ? "" : ".");
  return { satz: txt(at.satz), wort: tot ? WORT.unavailable : s, ton: tot ? "rot" : (GERAET_TON[s] || ""),
    stand: tot ? (o.last_changed || null) : (txt(at.stand) || null), grund: g };
}
// TEILSUMME_V1 (01.01.2027, frischer Blick 67): fehlt einer von mehreren Wechselrichtern, gibt es keine Summe, aber die uebrigen messen weiter. Rueckweg: TEILSUMME = false.
const TEILSUMME = true;
function teilSumme(o) {
  const at = (TEILSUMME && o && o.state === "unavailable" && o.attributes) || {}, n = Array.isArray(at.fehlt) ? at.fehlt.length : 0;
  return !n || typeof at.teilsumme !== "number" ? "" : n + " von " + Object.keys(at.quellen || {}).length + (n === 1 ? " antwortet" : " antworten") + " nicht, \u00fcbrige " + fW(at.teilsumme);
}
function tempFarbe(t) {   // Temperaturfarbe wie im alten Bild (heiss = orange, Rot nur Alarm)
  const stops = [[18, [24, 100, 171]], [27, [34, 139, 230]], [34, [32, 201, 151]], [40, [250, 214, 30]], [50, [245, 159, 0]], [60, [236, 118, 14]], [70, [214, 92, 8]], [85, [158, 64, 14]]];
  if (!isFinite(t)) return "#9aa5b1";
  if (t <= 18) return "rgb(" + stops[0][1].join(",") + ")";
  if (t >= 85) return "rgb(" + stops[stops.length - 1][1].join(",") + ")";
  for (let i = 0; i < stops.length - 1; i++) {
    const t0 = stops[i][0], c0 = stops[i][1], t1 = stops[i + 1][0], c1 = stops[i + 1][1];
    if (t >= t0 && t <= t1) { const f = (t - t0) / (t1 - t0); return "rgb(" + c0.map((v, k) => Math.round(v + f * (c1[k] - v))).join(",") + ")"; }
  }
  return "#9aa5b1";
}

// TANK_VERLAUF_V1: Temperaturen der Fuehler (oben nach unten, NaN = tot) -> CSS-Verlauf. Stufe i sitzt auf der Mitte der i-ten Marke
// (justify-content: space-around bei gleich hohen Marken); zwischen zwei lesbaren Fuehlern TANK_STUFEN Zwischenstufen aus der
// Temperaturskala, nie gemischte Farben. Ein toter Fuehler steht grau ohne Zwischenstufen.
function tankVerlauf(temps) {
  const n = temps.length;
  if (!n) return "#9aa5b1";
  if (n === 1) return tempFarbe(temps[0]);
  const pos = (f) => "calc(" + TANK_OBEN_PX + "px + " + (f / n).toFixed(4) + " * (100% - " + (TANK_OBEN_PX + TANK_UNTEN_PX) + "px))";
  const st = [];
  for (let i = 0; i < n; i++) {
    st.push(tempFarbe(temps[i]) + " " + pos(i + 0.5));
    if (i < n - 1 && isFinite(temps[i]) && isFinite(temps[i + 1])) {
      for (let j = 1; j < TANK_STUFEN; j++) {
        const a = j / TANK_STUFEN;
        st.push(tempFarbe(temps[i] + (temps[i + 1] - temps[i]) * a) + " " + pos(i + 0.5 + a));
      }
    }
  }
  return "linear-gradient(180deg, " + st.join(", ") + ")";
}

// ---- Sinnbilder (24 x 24, nur Linien) ----
const SINNBILD = {
  netz: ["M12 3 7 21M12 3l5 18M8.6 15h6.8M9.9 10h4.2M5 7.5h14"],
  pv: ["M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z", "M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"],
  akku: ["M7 5.5h10v15.5H7z", "M10 3h4v2.5h-4z", "M9.5 17.5h5M9.5 14.5h5"],
  auto: ["M4 16v-3l2-5h12l2 5v3z", "M5.2 13h13.6M6.5 16v2.3M17.5 16v2.3"],
  haus: ["M4 11l8-7 8 7", "M6 9.5V20h12V9.5", "M10 20v-6h4v6"],
  wp: ["M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z", "M12 12c0-3.6 1.6-5.4 3.6-5.4 0 2.7-1 4.5-3.6 5.4zM12 12c3.6 0 5.4 1.6 5.4 3.6-2.7 0-4.5-1-5.4-3.6zM12 12c0 3.6-1.6 5.4-3.6 5.4 0-2.7 1-4.5 3.6-5.4zM12 12c-3.6 0-5.4-1.6-5.4-3.6 2.7 0 4.5 1 5.4 3.6z"],
  flamme: ["M12 3c1 4 5.2 5.2 5.2 10.2a5.2 5.2 0 0 1-10.4 0c0-2 1-3.2 2-4.2 0 2 1 3 2 3 0-3-1-5 1.2-9z"],
  solar: ["M4 8.5l13.5-3 2.5 10-13.5 3z", "M8.6 7.5l2.4 10M13.2 6.5l2.4 10M5.2 13.3l13.6-3"],
  blitz: ["M13 2 5 14h6l-1 8 8-12h-6z"],
  tropfen: ["M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z"],
  geb: ["M4 20V9l8-5 8 5v11z", "M9 20v-5h6v5M8 11h2M14 11h2"],
  // Sinnbilder fuer eigene Kacheln (kacheln.py BILDER)
  zisterne: ["M5 6.5c0-1.4 3.1-2.5 7-2.5s7 1.1 7 2.5v11c0 1.4-3.1 2.5-7 2.5s-7-1.1-7-2.5z", "M5 6.5c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5",
    "M7.5 13.5c1.5-1 3-1 4.5 0s3 1 4.5 0"],
  zirkulation: ["M19 12a7 7 0 0 1-12 4.9", "M5 12a7 7 0 0 1 12-4.9", "M17 3.5v3.6h-3.6", "M7 20.5v-3.6h3.6"],
  wasserhahn: ["M4 9h8a3 3 0 0 1 3 3v2", "M4 7v4", "M8 9V6.5M6 6.5h4", "M13.5 18.4c0 .9.7 1.6 1.5 1.6s1.5-.7 1.5-1.6c0-.9-1.5-2.6-1.5-2.6s-1.5 1.7-1.5 2.6z"],
  heizkoerper: ["M5 6v13M9.5 6v13M14 6v13M18.5 6v13", "M3.5 9h17M3.5 16h17"],
};

// NETTO_V1: Ladeleistung eines Speichers in W (> 0 laedt) aus netto_w (Vorzeichen: > 0 gibt ab) oder lade_w - entlade_w (Betraege).
function ladeW(v) {
  if (v.hat("netto_w")) return -v.n("netto_w");
  return v.n("lade_w") - (v.hat("entlade_w") ? v.n("entlade_w") : 0);
}
function netzWenig(v) { const p = v.n("w"); return p <= NETZ_WENIG_MAX_W && v.eigen() >= NETZ_WENIG_FAKTOR * p; }   // NETZ_WENIG_V1
function zusatzPvLiest(v) { return v.hat("w"); }   // Rolle da = Messung zeigen (tot -> "nicht verfuegbar" wie ueberall)   // ZUSATZ_PV_V1
const FUEHLER_WORT = { oben_c: "oben", mitte_c: "Mitte", unten_c: "unten" };
// HEUTE_V1: "heute 15 kWh bezogen" aus den aufgezeichneten Messwerten; null, solange nichts geholt ist oder heute Werte fehlen
const heuteT = (v, name, wort) => { const h = v.heute(name); return h === null ? null : "heute " + kwhT(h) + " kWh " + wort; };
// GESAMT_TAG_V1 (27.12.2026, fremdes Haus: "22489 kWh erzeugt"): ueber 1000 kWh an einem Tag erzeugt keine Anlage an einem Haus -- das ist der Gesamtzaehler. Dann gilt die Summe aus der Leistung.
const GESAMT_AB_KWH = 1000;
const istGesamt = (w) => w.st === "ok" && w.n * (w.einheit === "Wh" ? 0.001 : 1) > GESAMT_AB_KWH;
// PV_TAG_GANZ_V1: gehoeren Module am Zusatzakku zur PV, weiss niemand, ob ihr Tageszaehler sie enthaelt. Dann gilt die Summe aus der Leistung, die alles zaehlt, was die grosse Zahl zaehlt; der Zaehler nur, wenn sie fehlt
const pvHeute = (v) => {
  const z = () => (istGesamt(v.w("heute_kwh")) ? null : v.t("heute_kwh", (w) => kwhT(w.n) + " kWh erzeugt", "heute")), r = () => heuteT(v, "Erzeugt", "erzeugt");
  return v.zusatz ? r() || (v.geholt() ? z() : null) : z() || r();
};
const wpHeute = (v) => { const h = v.heute("Laufzeit"), n = v.heute("Starts"); return h === null || n === null ? null : "heute " + zk(h, 1) + " h \u00b7 " + n + (n === 1 ? " Start" : " Starts"); };
// PLAN_KACHEL_V1: was der Plan der App noch erwartet, wenn der Standort keinen eigenen Messwert dafuer hat; nur aus einem frischen Plan, sonst null
const PLAN_ALT_MS = 7200000;
function planReihe(v, name) {
  const P = v.plan(), alt = P ? Date.now() - Date.parse(P.um) : NaN, r = alt < PLAN_ALT_MS && Array.isArray(P.reihen) ? P.reihen.find((x) => x && x.name === name) : null;
  return r && Array.isArray(r.punkte) && r.punkte.length > 1 ? r.punkte.map((q, i, L) => ({ a: q[0] * 1000, b: (i + 1 < L.length ? L[i + 1][0] : 2 * q[0] - L[i - 1][0]) * 1000, n: Number(q[1]), leer: q[1] === null })) : null;
}
function pvPlan(v, tag) {   // tag 0 = der Rest von heute, 1 = morgen; reicht der Plan nicht bis zum Ende des Tages, keine Zahl
  const R = planReihe(v, "pv");
  if (!R || !R.some((x) => x.n > 0)) return null;   // zwei Tage ganz ohne Sonne plant niemand: dann kennt der Plan keine Prognose
  const jetzt = Date.now(), d = new Date(jetzt), t = (k) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + k).getTime(), von = tag ? t(1) : jetzt, bis = t(tag + 1);
  if (R[0].a > von || R[R.length - 1].b < bis || R.some((x) => !isFinite(x.n))) return null;
  const kwh = R.reduce((s, x) => s + x.n * Math.max(0, Math.min(x.b, bis) - Math.max(x.a, von)) / 3600000, 0);
  return tag ? "morgen ~" + zk(Math.round(kwh), 0) + " kWh" : "noch ~" + kwhT(kwh) + " kWh";
}
function preisPlan(v) {   // PREIS_JETZT_V1: kein eigener Preis-Sensor (B\u00f6rsenpreis der App, Tag- und Nachtpreis): der Preis, mit dem der Plan jetzt rechnet; ein fester Preis hei\u00dft weiter so
  const R = planReihe(v, "preis"), jetzt = Date.now(), n = R && R.find((x) => x.a <= jetzt && x.b > jetzt);
  return n && !n.leer && isFinite(n.n) && R.some((x) => !x.leer && x.n !== n.n) ? "Preis " + fCt(n.n, "ct/kWh") : null;
}
function wpPlan(v) {
  if (!v.puffer() || !planReihe(v, "puffer")) return null;   // ohne Puffer rechnet der Plan ihren Strom nur als Last, die Reihe ist dann immer null
  // steht sie: wann der Plan sie als Naechstes laufen laesst
  const R = wpLaeuft(v) ? null : planReihe(v, "wp_laeuft"), jetzt = Date.now(), n = R && R.find((x) => x.b > jetzt && x.n > 0);
  if (!R || R[R.length - 1].b < jetzt + 86400000) return null;
  if (!n) return "kein Lauf geplant";
  const d = new Date(Math.max(n.a, jetzt)), h = new Date(jetzt), tage = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(h.getFullYear(), h.getMonth(), h.getDate())) / 86400000);
  return n.a <= jetzt ? "Lauf jetzt geplant" : "l\u00e4uft ab " + ["", "morgen "][tage > 1 ? 0 : tage] + (tage > 1 ? ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][d.getDay()] + " " : "") + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
}
// ---- Kacheln je Platz: kurz (Name), haupt (Rolle der Zahl), zahl, was (kleines Wort an der Zahl), wort (Zustand), unter (bis 3 Zeilen),
// bild (Sinnbild), zf (Farbe der Zahl), kurve (Rollen fuer den Verlauf im Fenster), form ('tank' = Speicherbild, 'klein' = flache Kachel)
// v.n(f) Zahl oder NaN, v.s(f) Rohwort oder null, v.hat(f) Rolle am Standort, v.t(f, fmt) formatiert / 'nicht verfuegbar' / null.
const KACHEL = {
  netz: { kurz: "Netz", haupt: "w", streifen: "#f45d1a", bild: "netz", kurve: ["w"],
    zahl: (v) => { const p = v.n("w"); return Math.abs(p) > SCHWELLE_NETZ_BEZUG_W ? fW(p) : Math.round(Math.max(0, p)) + " W"; },
    wort: (v) => { const p = v.n("w"); return p > SCHWELLE_NETZ_BEZUG_W ? (netzWenig(v) ? "wenig Bezug" : "Bezug") : p < -SCHWELLE_NETZ_BEZUG_W ? "Einspeisung" : "kein Bezug"; },
    ton: (v) => { const p = v.n("w"); return p > SCHWELLE_NETZ_BEZUG_W ? (netzWenig(v) ? "" : "netz") : p < -SCHWELLE_NETZ_BEZUG_W ? "gruen" : ""; },
    unter: [(v) => v.t("preis_jetzt", (w) => "Preis " + fCt(w.n, w.einheit), "Preis") || preisPlan(v) || (v.ding && v.ding.festpreis_ct > 0 ? "Preis fest " + fCt(v.ding.festpreis_ct, "ct/kWh") : null),   // FESTPREIS_V1
            (v) => heuteT(v, "Bezug", "bezogen"),   // HEUTE_V1
            (v) => heuteT(v, "Einspeisung", "eingespeist")] },
  pv: { kurz: "PV", haupt: "w", ersatz: "ac_w", streifen: "#f2b233", bild: "pv", kurve: ["#haupt"],
    zahl: (v) => fW(pvPlus(v.n(v.hf))),
    wort: (v) => PV_WORT(v.n(v.hf)),
    ton: (v) => (v.n(v.hf) < 5 ? "" : "gelb"),
    unter: [pvHeute,
            (v) => v.t("prognose_rest_kwh", (w) => "noch ~" + kwhT(w.n) + " kWh", "noch") || pvPlan(v, 0),
            (v) => v.t("prognose_morgen_kwh", (w) => "morgen ~" + zk(Math.round(w.n), 0) + " kWh", "morgen") || pvPlan(v, 1)] },
  pv_zusatzakku: { kurz: "PV am Zusatzakku", haupt: "w", ersatz: "prognose_rest_kwh", streifen: "#f2b233", bild: "pv", kurve: ["w"],
    zahl: (v) => (zusatzPvLiest(v) ? fW(v.n("w")) : kwhT(v.n("prognose_rest_kwh")) + " kWh"),
    wort: (v) => (!zusatzPvLiest(v) ? "heute noch" : Math.round(v.n("w") / 10) === 0 ? "aus" : "liefert"),
    ton: (v) => (zusatzPvLiest(v) && Math.round(v.n("w") / 10) !== 0 ? "gelb" : ""),
    unter: [pvHeute,
            (v) => (zusatzPvLiest(v) ? v.t("prognose_rest_kwh", (w) => "noch ~" + kwhT(w.n) + " kWh", "noch") : null),
            (v) => v.t("prognose_morgen_kwh", (w) => "morgen ~" + kwhT(w.n) + " kWh", "morgen")] },
  hausakku: { kurz: "Akku", haupt: "soc", streifen: "#219c54", bild: "akku", zf: "#219c54", kurve: ["soc"], kurve2: ["lade_w", "entlade_w"],
    zahl: (v) => fPct(v.n("soc")),
    wort: (v) => akkuWort(ladeW(v)),
    ohne: (v) => akkuWort(ladeW(v)),
    ton: (v) => akkuTon(ladeW(v)),
    unter: [] },
  zusatzakku: { kurz: "Zusatzakku", haupt: "soc", streifen: "#219c54", bild: "akku", zf: "#219c54", kurve: ["soc"], kurve2: ["netto_w"],
    zahl: (v) => fPct(v.n("soc")),
    ohne: (v) => akkuWort(ladeW(v)),
    wort: (v) => (v.s("erreichbar") === "offline" ? "nicht erreichbar" : akkuWort(ladeW(v))),
    ton: (v) => akkuTon(ladeW(v)),
    unter: [(v) => v.t("ladegrenze", (w) => "Ladeziel " + fPct(w.n), "Ladeziel"),
            (v) => v.t("entladegrenze", (w) => "Untergrenze " + fPct(w.n), "Untergrenze")] },
  auto: { kurz: "Auto", haupt: "lade_kw", streifen: "#03b5be", bild: "auto", kurve: ["lade_kw"],
    zahl: (v) => zk(Math.max(0, v.n("lade_kw")), 1) + " kW",
    ohne: (v) => (v.s("verbunden") === "off" ? "kein Auto" : v.s("laedt") === "on" ? "l\u00e4dt" : v.s("verbunden") === "on" ? "wartet" : ""),
    wort: (v) => {
      const vb = v.s("verbunden");
      if (v.hat("verbunden") && vb !== "on" && vb !== "off") return "nicht erreichbar";
      if (vb === "off") return "kein Auto";
      if (autoLaedt(v)) return "l\u00e4dt";
      if (v.s("betriebsart") === "off") return "Laden aus";
      return v.hat("verbunden") || v.hat("laedt") ? "wartet" : "l\u00e4dt nicht";   // ohne beide weiss niemand, ob ein Auto da steht
    },
    ton: (v) => (autoLaedt(v) ? "gruen" : ""),
    unter: [(v) => (v.s("betriebsart") === null ? v.t("betriebsart", () => "", "Modus") : "Lademodus " + (AUTO_MODUS[v.s("betriebsart")] || v.s("betriebsart"))),
            (v) => (v.s("verbunden") === "on" && v.st("rest_kwh") !== "unknown" ? v.t("rest_kwh", (w) => "noch " + kwhT(w.n) + " kWh", "Rest") : null),
            (v) => (v.s("verbunden") === "on" && v.st("rest_dauer") !== "unknown" ? v.t("rest_dauer", (w) => "fertig in " + fDauer(w.n), "Restdauer") : null)] },
  waermepumpe: { kurz: "W\u00e4rmepumpe", haupt: "el_phasen_w", ersatz: "el_w", was: "Strom", streifen: "#9469f1", bild: "wp", kurve: ["#haupt"],
    zahl: (v) => fW(v.n(v.hf)),
    wort: (v) => (!wpLaeuft(v) ? "steht" : v.s("kuehlt") === "on" ? "k\u00fchlt" : "l\u00e4uft"),   // KUEHLT_WORT_V1
    ton: (v) => (wpLaeuft(v) ? "gruen" : ""),
    ohne: (v) => (v.s("laeuft") === "on" && v.s("kuehlt") === "on" ? "k\u00fchlt" : ({ on: "l\u00e4uft", off: "steht" })[v.s("laeuft")] || ""),
    unter: [(v) => v.t("speicher_c", (w) => "F\u00fchler an der W\u00e4rmepumpe " + fC(w.n), "F\u00fchler an der W\u00e4rmepumpe"),
            (v) => wpHeute(v) || v.t("ruecklauf_c", (w) => "R\u00fccklauf " + fC(w.n), "R\u00fccklauf"),
            (v) => wpPlan(v) || v.t("freigabe", (w) => "Freigabe " + (ROH_WORT[w.s] || w.s), "Freigabe")] },
  heizstab: { kurz: "Heizstab", haupt: "el_w", streifen: "#cb0a96", bild: "blitz", form: "klein", kurve: ["el_w"],
    zahl: (v) => fW(v.n("el_w")),
    wort: (v) => (v.n("el_w") > SCHWELLE_WORT_GERAET_W ? "heizt" : "aus"),
    ton: (v) => (v.n("el_w") > SCHWELLE_WORT_GERAET_W ? "gruen" : ""),
    unter: [] },
  holzkessel: { kurz: "Holzkessel", haupt: "abgas_c", ersatz: ["kessel_c", "volllast_h"], was: (hf) => ({ kessel_c: "Kessel", volllast_h: "Volllast" }[hf] || "Abgas"), streifen: "#885e27", bild: "flamme", kurve: ["abgas_c", "kessel_c"],
    zahl: (v) => kesselZahl(v),
    wort: (v) => (holzBrennt(v) ? ["brennt", v.laedt()].filter(Boolean).join(" \u00b7 ") : "aus"),
    ton: (v) => (holzBrennt(v) ? "gruen" : ""),
    ohne: (v) => (v.st("brennt") === "ok" ? (holzBrennt(v) ? ["brennt", v.laedt()].filter(Boolean).join(" \u00b7 ") : "aus") : ""),
    unter: [(v) => (v.hf === "kessel_c" ? null : v.t("kessel_c", (w) => "Kessel " + fC(w.n), "Kessel"))] },   // KESSEL_V1
  heizkessel: { kurz: "Heizkessel", haupt: "kessel_c", ersatz: ["verbrauch_kwh", "verbrauch_m3", "volllast_h"], was: (hf) => ({ kessel_c: "Kessel", volllast_h: "Laufzeit" }[hf] || "Z\u00e4hler"), streifen: "#885e27", bild: "flamme", kurve: ["kessel_c"],   // KESSEL_V1: Gas, Oel, Pellets, Fernwaerme
    zahl: (v) => kesselZahl(v),
    wort: (v) => (v.hat("brennt") ? v.t("brennt", (w) => (w.s === "on" ? ["l\u00e4uft", v.laedt()].filter(Boolean).join(" \u00b7 ") : "aus"), "") : v.s("ww_laedt") === "on" ? v.laedt() : v.s("ww_laedt") === "off" ? "Warmwasser aus" : ""),
    ton: (v) => (v.s(v.hat("brennt") ? "brennt" : "ww_laedt") === "on" ? "gruen" : ""),
    ohne: (v) => (v.st("brennt") === "ok" ? (v.s("brennt") === "on" ? ["l\u00e4uft", v.laedt()].filter(Boolean).join(" \u00b7 ") : "aus") : !v.hat("brennt") && v.st("ww_laedt") === "ok" ? (v.s("ww_laedt") === "on" ? v.laedt() : "Warmwasser aus") : v.ding && Object.keys(v.ding.rollen).length ? "" : NUR_GEZEIGT_WORT),
    unter: [] },
  solarthermie: { kurz: "Solarthermie", haupt: "kollektor_c", was: "Kollektor", streifen: "#f2b233", bild: "solar", kurve: ["kollektor_c"],
    zahl: (v) => fC(v.n("kollektor_c")),
    wort: (v) => (!v.hat("pumpe") ? "" : solarPumpe(v) ? v.laedt() || "Pumpe l\u00e4uft" : v.t("pumpe", () => "Pumpe aus", "Pumpe")),
    ton: (v) => (solarPumpe(v) ? "gruen" : ""),
    ohne: (v) => (v.st("pumpe") === "ok" ? (solarPumpe(v) ? v.laedt() || "Pumpe l\u00e4uft" : "Pumpe aus") : ""),
    unter: [] },
  puffer: { kurz: "Puffer", haupt: "inhalt_kwh", ersatz: ["oben_c", "mitte_c", "unten_c", "oben_mitte_c", "mitte_unten_c"], streifen: "temp", form: "tank", kurve: ["oben_c", "oben_mitte_c", "mitte_c", "mitte_unten_c", "unten_c"],
    fuehler: [["oben_c", "oben"], ["oben_mitte_c", "dazwischen"], ["mitte_c", "Mitte"], ["mitte_unten_c", "dazwischen"], ["unten_c", "unten"]],
    was: (hf) => (hf === "inhalt_kwh" ? "W\u00e4rme" : FUEHLER_WORT[hf] || "oben"),
    wasJetzt: (v) => (pufferJetzt(v) ? "W\u00e4rme" : null),   // PUFFER_BILD_V1
    schichten: (v) => (pufferJetzt(v) || {}).schichten,
    zahl: (v) => { const p = pufferJetzt(v); return p ? kwhT(p.kwh) + " kWh" : v.hf === "inhalt_kwh" ? kwhT(v.n("inhalt_kwh")) + " kWh" : fC(v.n(v.hf)); },
    wort: (v) => { const p = pufferJetzt(v); if (p) return (p.schichten[0] > p.schichten[7] + 2 ? "gut geschichtet" : "durchmischt") + " \u00b7 \u00b1\u00a0" + zk(Math.max(1, p.unsicher_kwh), 0) + "\u00a0kWh"; const o = v.n("oben_c"), u = v.n("unten_c"); return !isFinite(o) || !isFinite(u) ? "" : o > u + 2 ? "gut geschichtet" : "durchmischt"; },
    unter: [] },
  warmwasser: { kurz: "Warmwasser", haupt: "unten_c", ersatz: ["c", "oben_c"], was: (hf) => FUEHLER_WORT[hf] || "", streifen: "temp", form: "tank", kurve: ["oben_c", "mitte_c", "unten_c", "c"],
    fuehler: [["oben_c", "oben"], ["c", "am Kessel", "oben_c"], ["mitte_c", "Mitte"], ["unten_c", "unten"]],   // WW_OBEN_V1: c steht fuer oben, nur ohne oben_c
    zahl: (v) => fC(v.n(v.hf)),
    wort: (v) => wwWort(v),   // WW_REICHT_V1: bis wann das Warmwasser laut Plan reicht
    ton: (v) => (wwLaedt(v) ? "gruen" : wwReicht(v).ton),
    ohne: (v) => wwWort(v),   // WW_REICHT_V2: ohne Fuehler die geschaetzte Reichweite des Plans
    unter: [] },
  haus: { kurz: "Wohnhaus", haupt: "raum_c", ersatz: "mittel_c", was: "Wohnraum", streifen: "#2f6db9", bild: "haus", kurve: ["raum_c", "vorlauf_c"],
    zahl: (v) => fC(v.n(v.hf), 1),
    wort: (v) => heizkreisWort(v, true),
    ton: (v) => (pumpeAn(v) ? "gruen" : ""),
    ohne: (v) => heizkreisWort(v, true),
    unter: [(v) => (v.hf === "mittel_c" ? null : v.t("mittel_c", (w) => "Mittel aller R\u00e4ume " + fC(w.n, 1), "Mittel aller R\u00e4ume")),
            (v) => (pumpeAn(v) && Math.abs(v.n("vorlauf_soll_c") - v.n("vorlauf_c")) < 1 || v.n("vorlauf_soll_c") <= 0.5 ? null : v.t("vorlauf_soll_c", (w) => "Ziel Vorlauf " + fC(w.n), "Ziel Vorlauf"))] },   // KREIS_AUS_V1: das Ziel nur, wo es etwas anderes sagt als der Heizkreis
  nebengebaeude: { kurz: "Nebengeb\u00e4ude", haupt: "vorlauf_soll_c", was: "Ziel Vorlauf", streifen: "#2f6db9", bild: "geb", kurve: ["vorlauf_soll_c"],
    zahl: (v) => fC(v.n("vorlauf_soll_c")),
    aus: (v) => (v.n("vorlauf_soll_c") <= 0.5 && !pumpeAn(v) ? "Heizkreis aus" : ""),   // KREIS_AUS_V1: 0 Grad Ziel heisst abgeschaltet, nie eine Temperatur
    wort: (v) => heizkreisWort(v, false),
    ton: (v) => (pumpeAn(v) ? "gruen" : ""),
    ohne: (v) => heizkreisWort(v, false),
    unter: [] },
  aussen: { kurz: "au\u00dfen", haupt: "c", kurve: ["c"], zahl: (v) => fC(v.n("c"), 1) },
  heizraum: { kurz: "Heizraum", haupt: "c", kurve: ["c"], zahl: (v) => fC(v.n("c"), 1) },
};
// WW_REICHT_V1 (21.12.2026, Plan V151 WW_WIRKT_V1): Attribut warmwasser der eigenen Ausgabe aus.verteiler (Rolle plan aus der Ableitung) {min_c, reicht_bis (ISO | null), holz, geschaetzt}. Nur ein frischer
// Plan (Attribut stand hoechstens WW_PLAN_MAX_MIN alt) spricht; ohne Attribut (Plan ohne Warmwasser) bleibt das Wort leer. Orange, wenn es binnen WW_KNAPP_H knapp wird.
const WW_PLAN_MAX_MIN = 45, WW_KNAPP_H = 12;
// PUFFER_BILD_V1: Inhalt und Schichten des Puffers aus der Plan-Datei (Feld puffer_jetzt), wie der Plan sie rechnet: ein Fuehler sieht nur seine Hoehe. Ohne frischen Plan null, dann gelten die Fuehler
function pufferJetzt(v) {
  const P = v && v.plan ? v.plan() : null, p = P && P.ok === true ? P.puffer_jetzt : null;
  if (!p || typeof p !== "object" || !isFinite(Number(p.kwh)) || !isFinite(Number(p.unsicher_kwh)) || !Array.isArray(p.schichten) || p.schichten.length !== 8 || !p.schichten.every((x) => typeof x === "number")) return null;
  const alt = (Date.now() - new Date(P.um).getTime()) / 60000;
  return isFinite(alt) && alt <= WW_PLAN_MAX_MIN ? p : null;
}
function wwReicht(v) {
  const x = v.hat("plan") ? v.w("plan") : null;
  const s = x && x.eid && v.aus ? v.aus(x.eid) : null;
  const a = (s && s.attributes) || {}; const w = a.warmwasser;
  if (!w || typeof w !== "object") return { wort: "", ton: "" };
  const alt = a.stand ? (Date.now() - new Date(a.stand).getTime()) / 60000 : NaN;
  if (!isFinite(alt) || alt > WW_PLAN_MAX_MIN) return { wort: "", ton: "" };
  const ohneF = !["oben_c", "mitte_c", "unten_c", "c"].some((f) => v.hat(f));   // WW_REICHT_V2: ein Boiler ohne Fuehler hat nur die Schaetzung des Plans
  if (w.geschaetzt && !ohneF) return { wort: "", ton: "" };   // F\u00fchler unlesbar: keine Reichweite aus einem angenommenen Wert
  if (ohneF && !w.reicht_bis) return { wort: "", ton: "" };
  const etwa = ohneF ? " (gesch\u00e4tzt)" : "";
  const wt = (d) => ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][d.getDay()] + " " + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  const holz = w.holz ? " \u00b7 Holz\u00a0n\u00f6tig" : "";
  if (!w.reicht_bis) {   // \u00fcber den Horizont: dessen Ende nennen, wenn der Plan es sagt
    const z = Array.isArray(a.zeiten_h) && a.zeiten_h.length ? new Date(a.zeiten_h[a.zeiten_h.length - 1]) : null;
    return { wort: z && isFinite(z.getTime()) ? "reicht wohl \u00fcber " + wt(z) + " hinaus" : "reicht \u00fcber den Plan hinaus", ton: "" };
  }
  const d = new Date(w.reicht_bis); if (!isFinite(d.getTime())) return { wort: "", ton: "" };
  const h = (d.getTime() - Date.now()) / 3600000;
  if (h <= 0.25) return { wort: "zu kalt (unter " + Math.round(w.min_c) + "\u00a0\u00b0C)" + etwa + holz, ton: "orange" };
  // KLAR_WORT_V1 (23.12.2026): weit voraus ist die Uhrzeit nicht zu halten (im Pruefhaus um Stunden daneben, kurz vorher unter einer) -- dann nur die Tageszeit
  const tz = (x) => ["fr\u00fch", "morgens", "mittags", "nachmittags", "abends"][x < 5 ? 0 : x < 11 ? 1 : x < 14 ? 2 : x < 18 ? 3 : 4];
  return { wort: (h > WW_KNAPP_H ? "reicht wohl bis " + wt(d).slice(0, 2) + " " + tz(d.getHours()) : "reicht bis " + wt(d)) + etwa + holz, ton: h <= WW_KNAPP_H ? "orange" : "" };
}
// ---- SEITE_KOMPAKT_V1 (27.12.2026, Rueckmeldung aus dem zweiten Haus: "kompakt und sinnvoll strukturiert") ----
// Das Warmwasser, das ein Geraet der App waermt (Modell: geraet = seine id, Rolle c = sein Fuehler), ist eine Kachel wie jede andere; wie lange es reicht und wann geladen
// wird, sagt der Plan (Feld wasser) in den Worten von wasser.js. Ohne frischen Plan steht nur die Temperatur da.
const AUTOS_FRISCH_MS = 15 * 60000, AUTOS_ZEILEN = 4;
const WT_KURZ = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];
function uhrWort(d) { return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); }
function tageBis(d, j) { return Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(j.getFullYear(), j.getMonth(), j.getDate())) / 86400000); }
function tagKurz(d, j) { const n = tageBis(d, j); return n === 0 ? "" : n === 1 ? "morgen " : n > -7 && n < 7 ? WT_KURZ[d.getDay()] + " " : d.getDate() + "." + (d.getMonth() + 1) + ". "; }
// FAHRTAG_V1: was die App ueber die naechste Fahrt weiss (Feld fahrtag, aus Wecker, Kalender, Arbeitstag oder Schalter) und was sie dafuer an den Ladeplaenen in evcc geaendert hat (Feld ladeplan)
// LADEZIEL_V1 (Rueckmeldung aus dem zweiten Haus: "morgen keine Fahrt" neben einem Ladeplan): der naechste Ladeplan aus evcc steht immer da (Feld ladeziel, gleich wer ihn eintrug; nur eine App vor Paket 73 kennt es nicht, dann der eigene). Das Signal
// ist nur eine Erwartung; soll das Auto bis zum Ende von morgen geladen sein, widerspraeche "keine Fahrt" dem, was jemand in evcc eingetragen hat, und bleibt weg.
function fahrtagText(a, j) {
  const f = a.fahrtag && a.fahrtag.tage ? a.fahrtag : null, p = a.ladeplan || {}, m = new Date(j.getFullYear(), j.getMonth(), j.getDate() + 1), T = [];
  const d = m.getFullYear() + "-" + String(m.getMonth() + 1).padStart(2, "0") + "-" + String(m.getDate()).padStart(2, "0"), um = f && f.um && f.um[d];
  const Z = [a.ladeziel === undefined ? p.einmal : a.ladeziel].map((x) => (x && x.um ? { soc: x.soc, kwh: x.kwh, um: new Date(x.um) } : null)).filter((x) => x && x.um > j && (x.soc > 0 || x.kwh > 0)).sort((x, y) => x.um - y.um)[0];
  if (f && f.tage[d] === false && !(Z && tageBis(Z.um, j) <= 1)) T.push("morgen keine Fahrt erwartet");
  if (f && f.tage[d] === true) T.push("morgen " + (um ? "ab " + um + " " : "") + "Fahrt erwartet");
  if (f && (f.fehlt || []).length) T.push("Fahrtage: eine Quelle fehlt in Home Assistant");
  if (p.aus) T.push("Ladeplan ausgesetzt");
  if (Z) T.push((p.aus ? "n\u00e4chster " : "") + "Ladeplan " + (Z.soc > 0 ? fPct(Z.soc) : kwhT(Z.kwh) + "\u00a0kWh") + " bis " + tagKurz(Z.um, j) + uhrWort(Z.um));
  if (f && p.hand) T.push("Ladeplan von Hand ge\u00e4ndert, er gilt");
  return T;
}
// Je Auto eine Zeile: Ladestand, Name, was es gerade tut. A = Feld autos des Plans {stand, autos} (grundlast.py AUTOS_V1, jede Minute aus evcc), v = die Rollen der Kachel:
// fuer das Auto an diesem Ladepunkt gelten sie, sie sind frischer. Ein Ladestand, der nicht von jetzt ist, steht nie ohne seine Uhrzeit da.
export function autoZeilen(v, A) {
  if (!A || !Array.isArray(A.autos) || !A.autos.length) return null;
  const j = new Date(), frisch = j - new Date(A.stand) < AUTOS_FRISCH_MS, Z = [], zahl = (x) => (typeof x === "number" ? x : NaN);
  const kabel = v.hat("verbunden"), kwOk = v.hat("lade_kw") && v.st("lade_kw") === "ok" && isFinite(v.n("lade_kw")), misst = kabel || v.hat("lade_kw") || v.hat("laedt");
  const vb = kabel ? v.s("verbunden") : (kwOk && v.n("lade_kw") > 0.05) || (v.hat("laedt") && v.s("laedt") === "on") ? "on" : null;   // ohne Sensor am Kabel zeigt es die Ladung
  // welches Auto an diesem Ladepunkt haengt, weiss nur eine frische Liste; ein einziges Auto ist es, solange sie es nicht an einem anderen nennt
  // rolle: true = an diesem, false = an einem anderen, null = niemand weiss, welcher Ladepunkt aus evcc dieser hier ist; dann ist es das einzige angesteckte
  const dran = frisch ? A.autos.filter((a) => a.angesteckt === true) : [], offen = dran.length === 1 && dran[0].rolle !== false && vb === "on" ? dran[0] : null;
  const woanders = (a) => dran.includes(a) && (a.rolle === false || vb === "off");
  const meines = !misst ? null : dran.find((a) => a.rolle === true) || offen || (A.autos.length === 1 && !woanders(A.autos[0]) ? A.autos[0] : null);
  const eines = !meines && vb === "on" && !dran.some((a) => a.rolle === null);   // hier steckt eines, das die Liste noch nicht nennt
  const raetsel = eines || dran.some((a) => !a.id && !(a === meines && vb === "off"));   // ein Auto steckt, und niemand weiss, welches: es kann jedes der uebrigen sein, also sagt keines etwas zum Stecker
  const weg = () => [["lade_kw", "Ladeleistung"], ["laedt", "Ladezustand"], ["betriebsart", "Modus"], ["rest_kwh", "Rest"], ["rest_dauer", "Restdauer"]].filter(([f]) => v.hat(f) && v.st(f) !== "ok" && !(f.startsWith("rest_") && v.st(f) === "unknown"))
    .slice(0, 1).map(([f, n]) => n + ": " + (WORT[v.st(f)] || v.st(f)));   // ein Ausfall steht da, nie nur "wartet"
  const zeile = (a, meins) => {   // meins: es haengt an dem Ladepunkt, den die Kachel misst; dann gelten deren Sensoren, die Liste kommt nur alle paar Minuten
    const steckt = meins && (kabel || vb === "on") ? (vb === "on" ? true : vb === "off" ? false : null) : frisch && !a.nur ? a.angesteckt === true : null, kwDa = meins && kwOk;
    const sagt = kwDa || (meins && v.s("laedt") !== null) || (frisch && a.angesteckt === true);   // weiss ueberhaupt jemand, ob es laedt?
    const laedt = steckt === true && (kwDa ? autoLaedt(v) : meins && v.s("laedt") !== null ? v.s("laedt") === "on" : frisch && a.laedt === true);
    const kw = kwDa ? v.n("lade_kw") : frisch ? zahl(a.w) / 1000 : NaN, rest = meins && v.hat("rest_kwh") ? v.n("rest_kwh") : frisch ? zahl(a.rest_kwh) : NaN, dauer = meins && v.hat("rest_dauer") ? v.n("rest_dauer") : NaN, T = [];
    let st = new Date(a.stand || NaN), soc = zahl(a.soc);
    const s = a.soc_eid ? v.aus(a.soc_eid) : null, sn = s && String(s.state).trim() !== "" ? Number(s.state) : NaN, su = s ? new Date(s.last_updated || s.last_changed) : NaN;   // der gewaehlte Sensor in Home Assistant; es gilt, was juenger ist
    if (sn >= 0 && sn <= 100 && !(isFinite(soc) && (st > su || (steckt === true && j - st < AUTOS_FRISCH_MS)))) { soc = sn; st = su; }   // am Kabel misst evcc selbst; ein Neustart von Home Assistant macht alte Werte scheinbar neu
    if (meins || steckt === true || !raetsel) T.push(steckt === null ? "gerade nicht lesbar" : !steckt ? "nicht angesteckt" : laedt ? "l\u00e4dt" + (kw >= 0.05 ? " mit " + zk(kw, 1) + "\u00a0kW" : "") : meins && v.s("betriebsart") === "off" ? "angesteckt, Laden aus" : sagt ? "angesteckt, wartet" : "angesteckt");
    if (steckt && !laedt && kwDa && kw >= 0.05) T.push("nimmt " + zk(kw, 1) + "\u00a0kW");   // die Sensoren widersprechen sich: beides steht da
    if (steckt && rest >= 0.1) T.push("noch " + kwhT(rest) + "\u00a0kWh");
    if (laedt && dauer > 0) T.push("fertig in " + fDauer(dauer));
    if (meins && (steckt || !kabel)) T.push(...weg());
    if (isFinite(soc) && isFinite(st.getTime()) && (!steckt || j - st > AUTOS_FRISCH_MS)) T.push("Stand " + tagKurz(st, j) + uhrWort(st));
    if (!T.length) T.push("Ladestand nicht bekannt");
    if (!a.kein_auto) T.push(...fahrtagText(a, j));
    return { soc: a.nur || a.kein_auto ? "" : fPct(soc), name: String(a.name || "Auto"), text: T.join(" \u00b7 "), fern: !steckt, laedt: laedt };
  };
  if (misst && !meines && (eines || (vb === null && (kabel || weg().length)))) Z.push(zeile({ nur: true, name: vb === "on" ? "Auto an der Wallbox" : "Wallbox" }, true));   // gerade angesteckt, und noch sagt niemand, welches es ist; oder die Wallbox meldet nichts
  for (const a of A.autos) if (a.id || a === meines || frisch) Z.push(zeile(a, a === meines));   // ein unerkanntes Auto aus einer alten Liste gibt es vielleicht nicht mehr
  if (!Z.length) return null;
  return Z.length > AUTOS_ZEILEN ? Z.slice(0, AUTOS_ZEILEN - 1).concat({ soc: "", name: "+" + (Z.length - AUTOS_ZEILEN + 1) + " weitere", text: "", fern: true, laedt: false }) : Z;
}
// Was der Haushalt hat, die App aber weder misst noch plant, steht als eine Zeile unter dem Bild statt als je ein Kasten "ohne Messwert, steuert die App nicht". Im Bild
// bleibt, was etwas Sichtbares waermt: sonst hinge dessen Linie in der Luft. -> Set der ids, die in die Zeile gehen
export function nurZeile(dinge, kanten, hatWert) {
  const da = new Set(dinge.map((d) => d.id)), weg = new Set(dinge.filter((d) => d.art === "gezeigt" && !d.wort && !d.geraet && !hatWert(d)).map((d) => d.id));
  for (let neu = true; neu;) {
    neu = false;
    for (const k of kanten || []) if (k && k.seite === "waerme" && weg.has(k.nach) && !weg.has(k.von) && da.has(k.von)) { weg.delete(k.nach); neu = true; }
  }
  return weg;
}
// KENNZAHLEN_V1: Zeitpunkt des Plans in Worten; weit voraus nur die Tageszeit (KLAR_WORT_V1)
function wannWort(iso) {
  const d = new Date(iso), j = new Date();
  if (!iso || !isFinite(d.getTime())) return "";
  const h = (d.getTime() - j.getTime()) / 3600000, u = d.getHours();
  if (h <= 0.25) return "jetzt";
  const n = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(j.getFullYear(), j.getMonth(), j.getDate())) / 86400000);
  const tag = n === 0 ? "heute" : n === 1 ? "morgen" : ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][d.getDay()];
  if (h <= WW_KNAPP_H) return tag + " " + String(u).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  return n === 1 && u < 5 && j.getHours() >= 5 ? "heute Nacht" : tag + " " + (u < 5 ? "nachts" : u < 11 ? "fr\u00fch" : u < 14 ? "Mittag" : u < 18 ? "Nachmittag" : "Abend");
}
// Attribute von aus.verteiler -> {holz, akku}, je {titel, wert, unter, art} oder null (der Plan sagt nichts dazu)
function planKennzahlen(a) {
  const aus = { holz: null, akku: null }, alt = a && a.stand ? (Date.now() - new Date(a.stand).getTime()) / 60000 : NaN;
  if (!isFinite(alt)) return aus;
  const R = a.akku_reicht, akku = R && typeof R === "object" && /^OK/.test(R.status || "") && typeof R.min_pct === "number" ? R : null;
  if (alt > WW_PLAN_MAX_MIN) {
    const u = "letzte Berechnung vor " + (alt < 120 ? Math.round(alt) + "\u00a0min" : Math.round(alt / 60) + "\u00a0h");
    if ("holz_ab" in a) aus.holz = { titel: "Holz", wert: "\u2013", unter: u, art: "" };
    if (akku) aus.akku = { titel: "Akku reicht", wert: "\u2013", unter: u, art: "" };
    return aus;
  }
  if ("holz_ab" in a) {
    const z = Array.isArray(a.zeiten_h) && a.zeiten_h.length ? wannWort(a.zeiten_h[a.zeiten_h.length - 1]) : "", k = Number(a.holz_kwh_48h);
    // holz_ab ist nur die Reichweite des Puffers: braucht (auch oder frueher) das Warmwasser Holz, sagt es warmwasser.holz, und reicht_bis sagt ab wann
    const zwei = a.holz_ladung && a.holz_ladung.fuellungen === 2 ? "am besten zwei F\u00fcllungen nacheinander" : "", w = a.warmwasser && a.warmwasser.holz ? a.warmwasser : null, wann = a.holz_ab ? wannWort(a.holz_ab) : "", ww = w && w.reicht_bis ? wannWort(w.reicht_bis) : "";
    if (w && !(wann && (!ww || new Date(a.holz_ab) <= new Date(w.reicht_bis)))) aus.holz = ww ? { titel: "Holz n\u00f6tig ab", wert: ww, unter: zwei || "f\u00fcrs Warmwasser", art: "schlecht" } : { titel: "Holz", wert: "n\u00f6tig", unter: zwei || "f\u00fcrs Warmwasser", art: "schlecht" };
    else if (wann) aus.holz = { titel: "Holz n\u00f6tig ab", wert: wann, unter: zwei ? zwei : k >= 1 ? "rund " + Math.round(k) + "\u00a0kWh Holz in zwei Tagen" : "", art: "schlecht" };
    else if (!a.holz_ab) aus.holz = { titel: "Holz", wert: "nicht n\u00f6tig", unter: z ? "die W\u00e4rme reicht bis " + z : "", art: "gut" };
  }
  if (akku) {
    const netz = akku.netz_um ? wannWort(akku.netz_um) : "", sonne = akku.sonne_um ? wannWort(akku.sonne_um) : "", pct = Math.round(akku.min_pct) + "\u00a0%";
    aus.akku = akku.laedt ? { titel: "Akku", wert: "l\u00e4dt", unter: "mit \u00fcbersch\u00fcssigem Solarstrom", art: "gut" }
      : netz === "jetzt" ? { titel: "Akku", wert: akku.min_pct <= 15 ? "fast leer" : "auf Reserve", unter: "bei " + pct + " h\u00f6rt er auf, das Haus nimmt Strom aus dem Netz", art: "schlecht" }
      : netz ? { titel: "Akku reicht bis", wert: netz, unter: "danach Strom aus dem Netz", art: "" }
      : sonne ? { titel: "Akku reicht", wert: "bis zur Sonne", unter: "sie l\u00e4dt ihn " + (sonne === "jetzt" ? "gleich" : "ab " + sonne) + ", bis dahin bleiben " + pct + " oder mehr", art: "gut" }
      : akku.netz_um || akku.sonne_um ? null : { titel: "Akku reicht mindestens", wert: "zwei Tage", unter: "es bleiben " + pct + " oder mehr", art: "gut" };
  }
  return aus;
}
const gruppenKennung = (ids) => "@" + ids.slice().sort().join("+");   // KACHEL_NAME_V1: wie gruppe() in kacheln.py
const SCHALTER_ART = /^(switch|input_boolean|light|fan)\./, SCHALTER_WARTET_MS = 20000, SCHALTER_FEHLER_MS = 8000, SCHALTER_RUHE_MS = 1200;   // KACHEL_SCHALTER_V1: Arten wie SCHALTER_ARTEN in kacheln.py
const eigenEids = (k) => Array.from(new Set([k.haupt].concat(k.werte || [], k.pegel, k.schalter).filter((e) => typeof e === "string" && e)));   // EIGENE_KACHEL_V1: alles, was eine eigene Kachel zeigt, der grosse Wert zuerst
const HAUPT_VORRANG = ["w", "soc", "el_w", "el_phasen_w", "c", "oben_c", "raum_c", "unten_c", "kollektor_c", "abgas_c", "vorlauf_c", "lade_kw"];
const HERKUNFT_FARBEN = ["#f45d1a", "#f2b233", "#868e96"];   // LADE_HERKUNFT_V1: Netz, Sonne, unbekannt
const RUHE_LADEN_W = 50;   // darunter laedt der Akku nicht
// FARBEN_V1: eine Kachel ohne festen Platz traegt die Farbe dessen, was das Geraet laut Einrichtung ist; was keinen Strom braucht, bleibt grau
const SACHE_FARBE = { wwstrom: "#f77cad", heizstrom: "#95365c", heizstab: "#cb0a96", geraete: "#96c2fb" };
function sacheFarbe(d) { const s = (d.strom && d.strom.in) || d.sache; return SACHE_FARBE[s] || (d.klasse === "verbraucher" && d.seite === "strom" ? SACHE_FARBE.geraete : "#b9c2cc"); }
// Die erste Linie im Fenster einer Kachel hat deren Farbe (Geraete dunkler, Sonne satter: duenn waeren sie auf Weiss zu blass); die uebrigen aus der Liste, ohne die, die ihr gleicht
const LINIE_STATT = { "#96c2fb": "#2f6db9", "#f2b233": "#d99a00" };
const LINIE_NAH = { "#f45d1a": ["#e8820c"], "#d99a00": ["#e8820c"], "#219c54": ["#2f9e44"], "#2f6db9": ["#1c7ed6"], "#9469f1": ["#7048e8"], "#03b5be": ["#0c8599"], "#cb0a96": ["#d6336c"], "#f77cad": ["#d6336c"], "#95365c": ["#d6336c"], "#885e27": ["#e8820c"] };
function kurvenFarben(streifen) {
  if (!/^#[0-9a-f]{6}$/.test(streifen || "") || streifen === "#b9c2cc") return KURVE_FARBEN;
  const f = LINIE_STATT[streifen] || streifen;
  return [f].concat(KURVE_FARBEN.filter((c) => (LINIE_NAH[f] || []).indexOf(c) < 0));
}
const KURVE_FARBEN = ["#e8820c", "#2f9e44", "#1c7ed6", "#7048e8", "#d6336c", "#0c8599", "#868e96"];

// PV_FLAECHEN_ZEIGEN_V1 (27.12.2026): je eingerichteter Flaeche Name und Leistung. F = Feld flaechen des Dings pv (basis/anzeige.py pv_flaechen), lies(ids) = {st, n, lc}
// einer Liste von Entities in Watt. -> [{name, n, st, lc, kwp, eid, wort, hinweis}]; ohne Messwert ist n NaN, nie 0.
const PV_PASST_W = 150, PV_PASST_ANTEIL = 0.2, PV_NACHTS_W = 100;   // so weit duerfen Summe und Gesamtleistung auseinanderliegen (Umwandlung, Messzeitpunkte)
const PV_PASST_NACH_MS = 120000, PV_PASST_STUMM_MS = 600000, PV_LUECKE_MS = 300000;   // (zehn, solange einer der beteiligten Sensoren seither nichts Neues gemeldet hat: mancher Sensor kommt nur alle paar Minuten) eine Wolke zieht durch, bevor alle Sensoren sie melden: erst nach zwei Minuten ein Widerspruch; nach einer Luecke (Seite im Hintergrund) neu zaehlen
const PV_WORT = (n) => (n >= 5 ? "liefert" : n <= -PV_NACHTS_W ? "zieht Strom" : "aus");
const pvPlus = (n) => (n < 0 && n > -PV_NACHTS_W ? 0 : n);   // nachts zieht ein Wechselrichter ein paar Watt: 0 W. Mehr ist keins von beidem und bleibt sichtbar (falsches Vorzeichen, Akku aus dem Netz geladen)
// PV_SCHLAEFT_V1: ohne Sonne schaltet mancher Wechselrichter ab und meldet nichts mehr. Das ist kein fehlender Messwert. Ohne sun.sun weiss es niemand, dann bleibt es bei "Messwert fehlt"
const PV_MODULE = new Set(["pv", "pv_zusatzakku", "pv_teil"]);   // was mit der Sonne schlafen geht
const PV_WACH_GRAD = 3;   // so hoch muss die Sonne stehen, vorher gehen sie morgens nicht an und abends schon aus
export function pvSchlaeft(st, states) {
  const o = (states || {})["sun.sun"], a = (o && o.attributes) || {};
  return (st === "unavailable" || st === "unknown") && !!o && (o.state === "below_horizon" || o.state === "above_horizon" && typeof a.elevation === "number" && a.elevation < PV_WACH_GRAD);
}
// schlafende Glieder zaehlen als 0, der Rest wie gemessen; ein anderes fehlendes Glied laesst den Wert fehlen. w: Ergebnis von _wertRoh
export function pvWach(w, states) {
  const T = (w && w.teile) || [], zu = T.filter((t) => pvSchlaeft(t.st, states)), da = T.filter((t) => t.st === "ok" && isFinite(t.n));
  if (!zu.length || zu.length + da.length !== T.length || new Set(da.map((t) => t.einheit)).size > 1) return w;
  const wach = zu.map((t) => ((states[t.id] || {}).attributes || {}).teilsumme).filter((x) => TEILSUMME && typeof x === "number");   // TEILSUMME_V1: von mehreren Wechselrichtern schlaeft erst einer
  const n = da.reduce((a, t) => a + t.n, 0) + wach.reduce((a, x) => a + x, 0);
  return Object.assign({}, w, { st: "ok", n: n, s: String(n), schlaeft: !da.length && !wach.length });
}
export function pvFlaechen(F, lies) {
  return (Array.isArray(F) ? F : []).filter((f) => f && Array.isArray(f.nr) && f.nr.length).map((f) => {
    const nm = f.namen || {}, wr = Object.keys(nm).find((k) => k.indexOf("wr") === 0);
    const teile = f.nr.map((nr) => nm["dach" + nr + "_name"] || "Fl\u00e4che " + nr);
    const ids = Array.isArray(f.ids) ? f.ids : [], z = { name: f.nr.length > 1 && wr ? nm[wr] : teile.join(" + "), teile: teile, kwp: f.kwp, eid: ids[0] || null, n: NaN, st: "fehlt", lc: null, wort: "", hinweis: "" };
    if (!ids.length) return Object.assign(z, { wort: "kein Messwert" });
    if (f.grund) return Object.assign(z, { wort: "nicht nutzbar", hinweis: f.grund });
    const w0 = lies(ids), w = w0.wach || w0;
    if (w0.fremd) return Object.assign(z, { fremd: true, wort: "nicht nutzbar", hinweis: "Der Messwert nennt keine Leistung in W oder kW." });
    if (w.schlaeft) return Object.assign(z, { st: "ok", n: 0, lc: w.lc, wort: "schl\u00e4ft, keine Sonne" });
    Object.assign(z, { st: w.st, n: w.st === "ok" ? w.n : NaN, lc: w.lc, wort: w.st === "ok" ? "" : WORT[w.st] || w.st });
    if (Array.isArray(f.akku) && z.st === "ok") {   // Ausgang eines Hybrid-Wechselrichters: was der Akku laedt, kam von den Modulen, was er abgibt, nicht
      const l = lies([f.akku[0]]), e = lies([f.akku[1]]);
      if (l.st !== "ok" || e.st !== "ok" || l.fremd || e.fremd || !isFinite(l.n) || !isFinite(e.n)) return Object.assign(z, { n: NaN, st: "fehlt", fremd: !!(l.fremd || e.fremd), wort: "Akkuleistung fehlt" });
      z.n = Math.max(0, z.n + Math.max(0, l.n) - Math.max(0, e.n));
    }
    if (f.offen) z.hinweis = "Ob in diesem Wert der Hausakku steckt, ist noch nicht angegeben. Beantworte die Frage am Wechselrichter in der Einrichtung.";
    else if (typeof f.hinweis === "string") z.hinweis = f.hinweis;   // AKKU_PRUEF_V1: was die Messung ueber diesen Messwert sagt
    z.n = pvPlus(z.n);
    return z;
  });
}
// Summe der Flaechen gegen die Gesamtleistung -> null ohne beide Zahlen, sonst {summe, gesamt, alle, passt, samt, unklar, streit}. Genau eins davon gilt:
// passt = nah genug (fehlt eine Flaeche, ist eine zu kleine Summe kein Widerspruch). klein = nur, weil der Zusatzakku den Unterschied macht. samt = der Hausakku macht ihn, er
// steckt in der Gesamtleistung. unklar = eine Akkuleistung, die ihn erklaeren koennte, fehlt gerade. streit = nichts erklaert ihn.
// um = {akku: null = steckt sicher nicht in der Gesamtleistung, sonst [Laden, Entladen] in W, NaN = fehlt gerade; auf, ab: um so viel W darf die Summe wegen des Zusatzakkus
// groesser oder kleiner sein; aufMax, abMax: dasselbe, wenn seine Leistung gerade fehlt, hoechstens}. Umwandeln kostet: der Spielraum waechst auch mit der Leistung des Hausakkus.
export function pvSumme(Z, gesamt, um) {
  const da = Z.filter((z) => isFinite(z.n)), alle = da.length === Z.length;
  if (!da.length || !isFinite(gesamt)) return null;
  const s = da.reduce((a, z) => a + z.n, 0), u = Object.assign({ akku: null, auf: 0, ab: 0, aufMax: 0, abMax: 0 }, um), ak = u.akku, kennt = !!ak && isFinite(ak[0]) && isFinite(ak[1]);
  const nah = (g, auf, ab) => {
    const spiel = Math.max(PV_PASST_W, PV_PASST_ANTEIL * Math.max(Math.abs(s), Math.abs(g), kennt ? Math.max(ak[0], ak[1]) : 0)), d = s - g;
    return d > 0 ? d <= auf + spiel : !alle || -d <= ab + spiel;
  };
  const o = { summe: s, gesamt: gesamt, alle: alle, passt: nah(gesamt, u.auf, u.ab), klein: false, samt: false, unklar: false, streit: false }, g2 = kennt ? gesamt + ak[0] - ak[1] : gesamt;
  if (o.passt) { o.klein = !nah(gesamt, 0, 0); return o; }
  o.samt = kennt && nah(g2, u.auf, u.ab);
  if (!o.samt) o.unklar = (!!ak && !kennt) || nah(gesamt, u.aufMax, u.abMax) || nah(g2, u.aufMax, u.abMax);
  o.streit = !o.samt && !o.unklar;
  return o;
}
// AUTO_LEISTUNG_V1: "Auto laedt" entscheidet; ohne diesen Sensor (oder solange er nichts sagt) die Leistung allein.
function autoLaedt(v) { return v.n("lade_kw") > 0.05 && (v.s("laedt") === null || v.s("laedt") === "on"); }
function akkuWort(p) {   // p > 0 laedt
  if (!isFinite(p)) return "";
  return p > SCHWELLE_WORT_AKKU_W ? "l\u00e4dt " + fW(p) : p < -SCHWELLE_WORT_AKKU_W ? "entl\u00e4dt " + fW(p) : "Ruhe";
}
function akkuTon(p) { return !isFinite(p) ? "" : p > SCHWELLE_WORT_AKKU_W ? "gruen" : ""; }
function wpLaeuft(v) {
  if (v.hat("laeuft") && (v.s("laeuft") === "on" || v.s("laeuft") === "off")) return v.s("laeuft") === "on";
  return v.n(v.hf) > SCHWELLE_W;
}
const istWasser = (x) => !!(x && x.ding && (x.def && x.def.wasser || x.ding.platz === "warmwasser"));   // WW_STROM_V1: die Kachel Warmwasser, vom Geraet der App oder als Speicher der Heizung
const wwWort = (v) => [wwLaedt(v) ? "l\u00e4dt " + fW(v.n("w")) : "", wwReicht(v).wort].filter(Boolean).join(" \u00b7 ");
function wwLaedt(v) { return v.n("w") >= LEISE_W; }   // WW_STROM_V1: weniger zieht auch ein Geraet, das nur bereitsteht
function solarPumpe(v) { const s = v.s("pumpe"); return s === "on" || s === "Ein" || v.n("pumpe") > 0; }
function pumpeAn(v) { const s = v.s("pumpe"); return s === "on" || s === "Ein"; }
function heizkreisWort(v, mitVorlauf) {
  if (!v.hat("pumpe")) return "";
  const s = v.s("pumpe");
  if (s === null) return "Heizkreis " + WORT[v.st("pumpe")];
  if (!pumpeAn(v)) return "Heizkreis aus";
  if (mitVorlauf && isFinite(v.n("vorlauf_c"))) return "Heizkreis " + zk(Math.round(v.n("vorlauf_c")), 0) + "\u00b0";
  return "Heizkreis an";
}

// ---- Fluss je Kante: Leistung in Richtung von -> nach (W), NaN = unbekannt; waerme: aktiv ja/nein ----
// Strom ohne Feld: Leistung vom Ding zum Hausnetz (am Ding gemessen)
const FLUSS_ZUM_NETZ = {
  hausakku: (v) => -ladeW(v),
  zusatzakku: (v) => -ladeW(v),
  auto: (v) => -Math.max(0, v.n("lade_kw")) * 1000,
  waermepumpe: (v) => -v.n(v.hf),
  heizstab: (v) => -v.n("el_w"),
};
// Waerme: aktiv nach Quelle (bzw. beim Gebaeude nach seinem Heizkreis, wie das alte Bild: Mischer-Soll > 0,5)
// HAUS_STICH_V1: Plaetze mit eigenem Strom-Stich, die Haus gesamt (Rolle w des Hauses) enthalten kann
const HAUS_DOPPELT_PLATZ = new Set(["waermepumpe", "heizstab", "auto"]);
const LADE_WORT = { warmwasser: "Warmwasser", puffer: "Puffer" };   // LADEWEG_V1
const FLUSS_WAERME = {
  waermepumpe: (q) => wpLaeuft(q),
  heizstab: (q) => q.n("el_w") > SCHWELLE_WORT_GERAET_W,
  holzkessel: (q) => holzBrennt(q),
  heizkessel: (q) => q.s(q.hat("brennt") ? "brennt" : "ww_laedt") === "on",
  solarthermie: (q) => solarPumpe(q),
};
// ---- GRUPPE_V1: Arten des Katalogs, die sich zu einer Kachel zusammenlegen lassen. leistung(v) -> {n: W zum Hausnetz (> 0 gibt ab), lc}
// oder null (das Teil hat keine Leistung am Standort); ein toter Wert macht n NaN und damit die Summe unbekannt (nie eine halbe Summe).
// PV_EINE_KACHEL_V1 (28.12.2026): alle Module stehen in einer Kachel, jede Flaeche einmal, auch die am Zusatzakku. Im Anordnen bekommt jeder Wechselrichter auf Wunsch seine eigene.
// die Glieder einer Gruppe; faellt sie aus, laesst Home Assistant das Attribut weg: dann gelten die zuletzt gesehenen, auch nach dem Neuladen
const GLIEDER_KEY = "energiesteuerung-glieder";
let GLIEDER = null;
function gruppenGlieder(id, o) {
  const lebt = !!o && o.state !== "unavailable" && o.state !== "unknown", von = ((o || {}).attributes || {}).entity_id;
  if (!GLIEDER) { try { GLIEDER = JSON.parse(localStorage.getItem(GLIEDER_KEY)); } catch (e) { /* ohne Speicher gilt, was seit dem Laden zu sehen war */ } }
  if (!GLIEDER || typeof GLIEDER !== "object" || Array.isArray(GLIEDER)) GLIEDER = {};
  const da = Object.prototype.hasOwnProperty.call(GLIEDER, id) && Array.isArray(GLIEDER[id]) ? GLIEDER[id] : [];
  const neu = Array.isArray(von) && von.length ? von.slice() : lebt ? [] : da;   // lebt sie ohne Glieder, ist sie keine Gruppe mehr
  if (neu.join() === da.join()) return da;
  if (neu.length) GLIEDER[id] = neu; else delete GLIEDER[id];
  try { localStorage.setItem(GLIEDER_KEY, JSON.stringify(GLIEDER)); } catch (e) { /* siehe oben */ }
  return neu;
}
const PV_TEIL = "pv#";   // so beginnt die Kennung der eigenen Kachel eines Wechselrichters in der Anordnung
// Leistung der Module: v ohne das, was der Zusatzakku abgibt (akku > 0), dazu, was seine Module (hoch) gerade in ihn laden (akku < 0). Unbekanntes aendert nichts.
export function pvModule(v, akku, hoch) {
  if (!isFinite(v) || !isFinite(akku)) return v;
  return akku > 0 ? Math.max(0, v - akku) : isFinite(hoch) ? v + Math.min(-akku, Math.max(0, hoch)) : v;
}
// die Flaechen je Wechselrichter -> [{id, name, nr: [Stelle in F], zusatz}]; ohne Wechselrichter steht eine Flaeche fuer sich, die Module am Zusatzakku immer. Nur was gemessen wird.
export function pvTeile(F) {
  const T = [];
  pvFlaechen(F, () => ({ st: "ok", n: 0, lc: null })).forEach((z, i) => {
    const f = F[i], w = f.wr && f.wr.nr > 0 ? f.wr.nr : 0, id = PV_TEIL + (f.zusatz ? "zusatz" : w ? "wr" + w : "f" + f.nr[0]);
    if (!z.eid || f.grund) return;
    const da = T.find((x) => x.id === id);
    if (!da) { T.push({ id: id, name: z.name, wr: w ? f.wr["wr" + w + "_name"] || "" : "", nr: [i], zusatz: !!f.zusatz }); return; }
    da.nr.push(i);
    da.name = da.wr || da.name + " + " + z.name;
  });
  return T;
}
// zwei Kacheln einer Reihe ohne etwas dazwischen -> das Rechteck ueber beide, sonst null
function nebenVereint(K, a, b) {
  const p = K[a], q = K[b];
  if (!p || !q || !(p[1] < q[1] + q[3] / 2 && q[1] < p[1] + p[3] / 2)) return null;
  const l = Math.min(p[0], q[0]), re = Math.max(p[0] + p[2], q[0] + q[2]), oben = Math.min(p[1], q[1]), unten = Math.max(p[1] + p[3], q[1] + q[3]);
  const luecke = re - l - p[2] - q[2], frei = !Object.keys(K).some((i) => i !== a && i !== b && i !== "hausnetz" && K[i][0] < re && K[i][0] + K[i][2] > l && K[i][1] < unten && K[i][1] + K[i][3] > oben);
  return frei && luecke < Math.min(p[2], q[2]) ? [l, oben, r4(Math.min(re, 1) - l), p[3]] : null;
}
// eine Anordnung von frueher: die Kachel der Module am Zusatzakku (von) geht in der PV-Kachel (nach) auf, die bekommt ihren Platz dazu
export function anordnungPv(d, von, nach) {
  if (!d) return d;
  const out = Object.assign({}, d);
  for (const art of ["quer", "hoch"]) {
    const f = d[art], K = f && f.kacheln;
    if (!K || !(K[von] || (f.gruppen || []).some((g) => g.includes(von)))) continue;
    const G = f.gruppen || [], N = Object.assign({}, K), mit = G.find((g) => g.includes(von)), allein = !G.some((g) => g.includes(nach));
    if (K[von] && mit && mit[0] === von && !mit.includes(nach)) N[mit[1]] = K[von];   // die uebrigen Teile behalten ihren Platz
    else if (K[von] && !mit) N[nach] = (K[nach] && allein && art === "quer" && nebenVereint(K, nach, von)) || K[nach] || K[von];
    else if (K[von] && (!K[nach] || mit[0] === von && mit.includes(nach))) N[nach] = K[von];   // eine Gruppe steht am Platz ihres ersten Teils
    delete N[von];
    const rest = G.map((g) => (g[0] === von && g.includes(nach) ? [nach].concat(g.filter((i) => i !== von && i !== nach)) : g.filter((i) => i !== von))).filter((g) => g.length > 1);
    out[art] = Object.assign({ kacheln: N }, rest.length ? { gruppen: rest } : {});
  }
  return out;
}
// ebenso die Namen: hatte die PV-Kachel keinen eigenen oder ist sie mit den Modulen am Zusatzakku in der Anordnung noch zusammengelegt (gilt), heisst sie wie diese Gruppe (wie namen_pv in kacheln.py)
export function namenPv(N, von, nach, gilt) {
  const out = {}, dazu = [];
  for (const k of Object.keys(N)) {
    const t = k[0] === "@" ? k.slice(1).split("+") : [];
    if (!t.includes(von)) { out[k] = N[k]; continue; }
    const neu = Array.from(new Set(t.map((i) => (i === von ? nach : i))));
    dazu.push([neu.length > 1 ? gruppenKennung(neu) : nach, N[k]]);
  }
  for (const [k, n] of dazu) if (!out[k] || gilt && k === nach) out[k] = n;
  return out;
}
// ALTER_EHRLICH_V1 (28.12.2026): eine Summe ist so alt wie ihr aeltester Teil, der etwas beitraegt; traegt keiner etwas bei, zaehlt der juengste. L = [[W, seit]]
export function lcBeitrag(L, ab = SCHWELLE_WORT_AKKU_W) {
  const da = L.filter((x) => x[1]), mit = da.filter((x) => !(Math.abs(x[0]) <= ab));
  return mit.length ? mit.reduce((a, x) => lcAelter(a, x[1]), null) : da.reduce((a, x) => (a && Date.parse(a) > Date.parse(x[1]) ? a : x[1]), null);
}
function lcAelter(a, b) { return !a ? b : !b ? a : (Date.parse(b) < Date.parse(a) ? b : a); }
const STOER_WORT = new Set(["nicht erreichbar", WORT.unavailable, WORT.unknown, WORT.uneinheitlich]);
const GRUPPE_ART = {
  stromspeicher: {
    leistung: (v) => {
      if (v.hat("netto_w")) return { n: v.n("netto_w"), lc: v.w("netto_w").lc };   // NETTO_V1
      if (v.hat("lade_w")) {
        const ew = v.hat("entlade_w");
        return { n: (ew ? v.n("entlade_w") : 0) - v.n("lade_w"), lc: lcBeitrag([[v.n("lade_w"), v.w("lade_w").lc]].concat(ew ? [[v.n("entlade_w"), v.w("entlade_w").lc]] : [])) };
      }
      if (v.hat("lade_kw")) return { n: -Math.max(0, v.n("lade_kw")) * 1000, lc: v.w("lade_kw").lc };
      return null;
    },
    wort: (p) => (p < -SCHWELLE_WORT_AKKU_W ? "l\u00e4dt" : p > SCHWELLE_WORT_AKKU_W ? "entl\u00e4dt" : "Ruhe"),
    ton: (p) => akkuTon(-p),
  },
  quelle: {
    leistung: (v) => (v.hat("w") ? { n: pvPlus(v.n("w")), lc: v.w("w").lc } : null),
    wort: (p) => PV_WORT(p),
    ton: (p) => (p < 5 ? "" : "gelb"),
  },
};
// ALTER_EHRLICH_V1: ruht der Akku, bleibt sein Ladestand stehen, ohne alt zu sein; dass er noch lebt, zeigt seine Leistung
function akkuRuht(v) { const l = GRUPPE_ART.stromspeicher.leistung(v); return !!l && Math.abs(l.n) <= SCHWELLE_WORT_AKKU_W; }
function socSeit(v, lc) {
  const l = GRUPPE_ART.stromspeicher.leistung(v);
  return lc && l && l.lc && akkuRuht(v) && Date.parse(l.lc) > Date.parse(lc) ? l.lc : lc;
}
const VORLAUF_WARM_C = 24, VORLAUF_UEBER_K = 3;   // ein Heizkreis ohne Pumpe und Sollwert heizt, wenn sein Vorlauf so warm ist (ein stehender kuehlt auf Raumtemperatur)
function waermeZiel(z) {
  if (z.hat("vorlauf_soll_c")) return z.n("vorlauf_soll_c") > 0.5;
  if (z.hat("pumpe")) return pumpeAn(z);
  if (z.hat("vorlauf_c") && isFinite(z.n("vorlauf_c"))) return z.n("vorlauf_c") > Math.max(VORLAUF_WARM_C, (isFinite(z.n("raum_c")) ? z.n("raum_c") : 21) + VORLAUF_UEBER_K);   // DASHBOARD_SCHEMA_V1
  return null;
}

// GESTALT_V1 (27.11.2026): Gestaltungswerte des alten Bildes -- gemessen im alten Bild-JS (dash2/schema_v2_template.js, Stand vor dem
// Abbau 27.11.; im Spiegel): C (Farben), rect() (Radius 14, Rahmen 1,5 C.stroke), Filter cardShadow (dy 2, stdDeviation 4, #0b1f33 8 %),
// card() (Streifen 5 px rx 2,5; Titel 12/700 C.sub, Sperrung 0,4, x+18 / Grundlinie y+24), Kacheltexte (Zahl 28/800 bei y+60, Akku 30,
// Wort 13/600 bei +24, Zeilen 12 und 11 im Abstand 17, rechts buendig bei x+w-16), Handy (Titel 13/700 GROSS, Zahl 19/800, Wort 15/600,
// Zeile 13), flowStyle (Breite 3,2..12,7, Strich 6..16, Luecke 8..14, Dauer 2,2..0,7 s), Rohr 3,5 px C.pipe, Bus C.lane, Seite C.page,
// KPI_GAP 16, Schrift txt(). Das alte Bild stand quer im Massstab 1 (1200 Einheiten = 1200 px Karte, Breiten-Regel schema_picture.py),
// daher gelten die Werte in px. Abweichung mit Grund: die Schiene bleibt 12 px hoch (Hoehe der gespeicherten Anordnung; alt 24).
const GESTALT = {
  schrift: 'Inter, "Segoe UI", Arial, sans-serif',
  seite: "#eef1f5", karte: "#ffffff", rahmen: "#d9dfe7", rahmen_px: 1.5, radius_px: 14, schatten: "0 2px 8px rgba(11, 31, 51, .08)",
  tinte: "#2b3440", grau: "#7a8794", blass: "#b9c2cc",
  streifen_px: 5, streifen_r_px: 2.5, innen_links_px: 18, innen_rechts_px: 16, innen_oben_px: 10, innen_unten_px: 10,
  titel_px: 12, titel_gewicht: 700, titel_sperrung_px: 0.4, zahl_px: 28, zahl_gewicht: 800, wort_px: 13, wort_gewicht: 600,
  zeile_px: 12, klein_px: 11, zeilen_abstand_px: 17,
  hoch_titel_px: 13, hoch_zahl_px: 19, hoch_wort_px: 15, hoch_zeile_px: 13,
  hoch_tank_bild_px: 150, hoch_tank_text_px: 170,     // HOCH_RASTER_V1: Puffer und Warmwasser liegen ab 320 px Breite quer (alter Handy-Puffer 308 x 258)
  rohr_px: 3.5, rohr: "#c9d3dd", schiene: "#e4ebf2",
  fluss_min_px: 3.2, fluss_max_px: 12.7, strich_min: 6, strich_max: 16, luecke_min: 8, luecke_max: 14,
  abstand_px: 16,
  hoch_tank_min_breite_px: 144,                       // DANEBEN_V1: am Handy muss neben dem Puffer eine Kachel Platz haben
  tank_min_breite_px: 190, tank_min_hoehe_px: 300,   // alter Puffer (SLOT.puffer 190 x 300)
  inhalt_min_breite_px: 112,                          // schmalste alte Kachel (SLOT.netz 112)
  hilfe: "#d6336c",                                   // EINRASTEN_V1: Hilfslinien (nur im Bearbeiten-Modus; hebt sich vom blauen Rahmen ab)
};
// FLUSS_STIL_V1: Breite, Strich, Luecke und Dauer aus dem Anteil an der Bezugsleistung (wie flowStyle des alten Bildes)
function flussStil(frac) {
  const f = Math.max(0, Math.min(1, frac || 0)), g = GESTALT;
  return { b: r1(g.fluss_min_px + (g.fluss_max_px - g.fluss_min_px) * Math.sqrt(f)), s: r1(g.strich_min + (g.strich_max - g.strich_min) * f),
    l: r1(g.luecke_min + (g.luecke_max - g.luecke_min) * f), d: (2.2 - 1.5 * Math.sqrt(f)).toFixed(1) + "s" };
}
const STIL = `
:host { display: block; position: relative; color: ${GESTALT.tinte}; font-family: ${GESTALT.schrift};
  background: ${GESTALT.seite}; border-radius: 12px; padding: 8px 0 12px; }   /* GESTALT_V1: die Flaeche des alten Bildes */
* { box-sizing: border-box; }
.bild { position: relative; max-width: 1180px; margin: 0 auto; padding: 2px 18px 10px; }
/* KOPF_OBEN_V1: das Bild ist immer hell, auch im dunklen Thema. FENSTER_THEMA_V1: die Fenster liegen im Bild, haben aber den Grund des Themas -- sie behalten auch dessen Schrift */
.bild > :not(dialog) { --primary-text-color: ${GESTALT.tinte}; --secondary-text-color: #6b7785; --disabled-text-color: #9aa5b1; }
.bild.hoch { max-width: 600px; padding: 6px 12px 10px; }
.fehler { padding: 10px 12px; border-left: 6px solid var(--error-color, #c62828); background: ${GESTALT.karte}; color: ${GESTALT.tinte};
  border-radius: 8px; font-size: 14px; margin: 4px auto 8px; width: calc(100% - 24px); max-width: 1144px; }
.fehler:empty { display: none; }
.oben { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 16px; max-width: 1180px; margin: 0 auto 6px; padding: 4px 18px 0; }
.werkzeug { display: flex; justify-content: flex-end; align-items: center; flex-wrap: wrap; gap: 6px 8px; margin-left: auto; font-size: 12px; }
.werkzeug:empty { display: none; }
.werkzeug button { font: inherit; font-size: 12px; min-height: 28px; padding: 2px 12px; border-radius: 17px; cursor: pointer; color: inherit;
  border: 1px solid ${GESTALT.rahmen}; background: ${GESTALT.karte}; color: ${GESTALT.tinte}; }   /* feste Flaeche: auch im dunklen HA-Thema lesbar */
.werkzeug button.haupt { background: var(--primary-color, #03a9f4); border-color: transparent; color: var(--text-primary-color, #fff); }
@media (pointer: coarse) { .werkzeug button { min-height: 34px; } }
.werkzeug .w-satz { flex: 1 1 auto; color: ${GESTALT.grau}; }
.bild.frei .kopf, .bild.frei .strom, .bild.frei .waerme, .bild.frei .sp { display: contents; }
.bild.frei .kachel, .bild.frei .chip, .bild.frei .schiene { position: absolute; z-index: 1; margin: 0; min-height: 0; }
.bild.bearbeiten .kachel, .bild.bearbeiten .chip, .bild.bearbeiten .schiene { cursor: grab; touch-action: none; user-select: none;
  outline: 2px dashed var(--primary-color, #03a9f4); outline-offset: 2px; }
.bild.bearbeiten .zieht { cursor: grabbing; opacity: .85; z-index: 3; }
.bild.bearbeiten .ziel { box-shadow: 0 0 0 3px var(--primary-color, #03a9f4); }
.k-trennen { display: none; position: absolute; right: 6px; top: 5px; z-index: 2; font: inherit; font-size: 11px; line-height: 16px; padding: 1px 9px;
  border-radius: 9px; cursor: pointer; color: ${GESTALT.tinte}; border: 1px solid ${GESTALT.rahmen}; background: ${GESTALT.karte}; }
.bild.bearbeiten .k-trennen { display: block; }
.k-griff { display: none; position: absolute; right: 0; bottom: 0; width: 16px; height: 16px; z-index: 2; cursor: nwse-resize; touch-action: none;
  border-radius: 0 0 ${GESTALT.radius_px}px 0; background: linear-gradient(135deg, transparent 50%, var(--primary-color, #03a9f4) 50%); }
.bild.bearbeiten .k-griff { display: block; }   /* EINRASTEN_V1: Groesse aendern */
.bild.bearbeiten .schiene .k-griff { width: 12px; height: 12px; border-radius: 0 0 7px 0; cursor: ew-resize; }
.bild.hoch.bearbeiten .schiene .k-griff { cursor: ns-resize; }
@media (pointer: coarse) { .k-griff { width: 24px; height: 24px; } .bild.bearbeiten .chip .k-griff { width: 20px; height: 14px; }
  .bild.bearbeiten .schiene .k-griff { width: 24px; height: 12px; } .bild.hoch.bearbeiten .schiene .k-griff { width: 12px; height: 24px; } }
.hilfen { position: absolute; left: 0; top: 0; width: 0; height: 0; pointer-events: none; z-index: 5; }
.hilfen .hl { position: absolute; background: ${GESTALT.hilfe}; }
.hilfen .hl.v { width: 1px; } .hilfen .hl.w { height: 1px; }
.hilfen .ab { position: absolute; background: ${GESTALT.hilfe}; }
.hilfen .ab.x { height: 1px; } .hilfen .ab.y { width: 1px; }
.hilfen .ab b { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font-size: 10px; line-height: 14px; font-weight: 700;
  padding: 0 4px; border-radius: 7px; color: #fff; background: ${GESTALT.hilfe}; white-space: nowrap; }
svg.fluesse { position: absolute; left: 0; top: 0; width: 100%; height: 100%; pointer-events: none; overflow: visible; z-index: 0; }
.kopf, .strom, .waerme { position: relative; z-index: 1; }
.kopf { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-bottom: 10px; }
.kopf:empty { display: none; }
.hoch .kopf { justify-content: flex-start; gap: 6px; margin-bottom: 6px; }
.hoch .kopf .chip { gap: 4px; padding: 3px 8px; }
.schiene { border-radius: 7px; position: relative; }
.rohr.sch { stroke-width: 12; stroke: ${GESTALT.schiene}; }   /* GESTALT_V1: Bus-Farbe des alten Bildes, Hoehe der Anordnung */
.fluss.sch { stroke-width: min(var(--es-fb, ${GESTALT.fluss_min_px}px), 9px); }
.schiene span { position: absolute; left: 12px; top: -15px; font-size: 10px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase;
  color: ${GESTALT.grau}; white-space: nowrap; }
.quer .strom { display: grid; grid-template-columns: repeat(var(--es-n, 6), minmax(0, 1fr)); column-gap: 12px; row-gap: 28px; margin-top: 14px;
  align-items: start; }   /* KOMPAKT_RASTER_V1: jede Kachel so hoch wie ihr Inhalt, keine gleich hohe Reihe mit Luft */
.quer .schiene { grid-column: 1 / -1; grid-row: 1; height: 12px; }
.quer .strom .kachel { grid-row: 2; }
.hoch .strom { display: grid; grid-template-columns: 12px minmax(0, 1fr); column-gap: 14px; row-gap: ${NACHRUECK_PX}px; align-items: start; }
.hoch .strom .schiene { align-self: stretch; }
.hoch .schiene { grid-column: 1; grid-row: 1 / span var(--es-reihen, 3); width: 12px; }
.hoch .schiene span { left: 0; top: -15px; }
.hoch .strom { margin-top: 22px; }
.quer .waerme { display: grid; grid-template-columns: var(--es-spalten, 1fr); justify-content: space-between; column-gap: 52px; margin-top: 44px; }
.quer .sp { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.quer .waerme { align-items: start; }
.bild:not(.frei).quer .sp.speicher .tank { flex: 0 0 auto; min-height: ${GESTALT.tank_min_hoehe_px}px; }   /* KOMPAKT_RASTER_V1: der Tank so hoch wie der alte Puffer, nicht die ganze Spalte */
.hoch .waerme { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); column-gap: 20px; row-gap: ${NACHRUECK_PX}px; margin-top: 26px; align-items: start;
  grid-auto-flow: row dense; }
.hoch .sp.quellen, .hoch .sp.speicher, .hoch .sp.mitte, .hoch .sp.gebaeude { display: contents; }
.bild:not(.frei).hoch .tank { grid-column: 1 / -1; }
.hoch .kachel.tank { flex-flow: row wrap; padding: 0; }   /* der Tank ohne den Handy-Innenabstand der Kacheln (wie am Desktop) */   /* breit genug: Bild links, Zahlen rechts (wie der alte Puffer quer); schmal: untereinander wie am Desktop */
.hoch .tank .t-koerper { flex: 1 1 ${GESTALT.hoch_tank_bild_px}px; min-width: 0; }   /* Hoehe: die des Textes daneben (quer) bzw. 96 px wie am Desktop (untereinander) */
.hoch .tank .t-fuss { flex: 1 1 ${GESTALT.hoch_tank_text_px}px; min-width: 0; padding-top: 10px; }
.hoch .tank .t-kopf { right: auto; max-width: ${GESTALT.hoch_tank_bild_px - 28}px; }
.hoch .tank .t-fuehler { max-width: calc(100% - 12px); flex-wrap: wrap; justify-content: center; }   /* lange Pille (unbekannt am Kessel) bricht statt herauszuragen */
.hoch .strom .kachel:not(.tank) { display: grid; grid-template-columns: minmax(0, max-content) minmax(0, 1fr); grid-template-rows: auto auto auto minmax(0, 1fr) auto;
  column-gap: 14px; grid-auto-flow: row dense; }   /* HOCH_RASTER_V1: Strom-Kachel in voller Breite wie das alte Handy-Bild -- links Zahl und Wort, rechts die Zeilen */
.hoch .strom .kachel:not(.tank) > .k-kopf { grid-row: 1; grid-column: 1 / -1; }
.hoch .strom .kachel:not(.tank) > .k-zahl { grid-row: 2; grid-column: 1; }
.hoch .strom .kachel:not(.tank) > .k-wort { grid-row: 3; grid-column: 1; }
.hoch .strom .kachel:not(.tank) > .k-alter { grid-row: 4 / 6; grid-column: 1; align-self: end; }
.hoch .strom .kachel:not(.tank) > .k-unter, .hoch .strom .kachel:not(.tank) > .g-zeile { grid-column: 2; text-align: right; }
.hoch .strom .kachel.haus { grid-template-columns: minmax(0, 1fr); grid-template-rows: none; }   /* HAUS_ZEILEN_V1: die laufenden Geraete unter der Zahl in voller Breite (neben "Haus gesamt" brachen ihre Namen buchstabenweise) */
.hoch .strom .kachel.haus > *:not(.streifen) { grid-row: auto; grid-column: 1; }
.hoch .strom .kachel.haus > .g-zeile { text-align: left; }
.hoch .strom .kachel.haus > .g-zeile.leer { display: none; }
.hoch .strom .kachel.messen:not(.tank) { grid-template-columns: auto auto; }   /* Groesse an Inhalt / Griff: die schmalste Breite ist die beider
  Spalten ohne Umbruch (Zweitpruefer e2912a: mit minmax(0, ..) waere sie 42 px, Zeilen braechen buchstabenweise) */
.hoch .strom .kachel.alter-rechts:not(.tank) > .k-alter { grid-row: 3; grid-column: 2; text-align: right; align-self: center; margin: 0; padding: 0; }   /* SEITE_KOMPAKT_V1: das Alter neben dem Zustand statt in einer eigenen Zeile */
.au-liste { display: none; }
.k-flaechen { display: flex; flex-direction: column; gap: 1px; margin-top: 5px; font-size: ${GESTALT.zeile_px}px; line-height: ${GESTALT.zeilen_abstand_px}px; min-width: 0; flex-shrink: 0; }   /* PV_FLAECHEN_ZEIGEN_V1: am PC je Flaeche eine Zeile, am Handy nebeneinander */
.fl { display: flex; justify-content: space-between; gap: 8px; min-width: 0; }
.fl-n { color: ${GESTALT.grau}; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.fl-w { font-weight: 600; white-space: nowrap; }
.fl .k-trennen { position: static; flex: none; min-height: 26px; padding: 1px 6px; }   /* PV_EINE_KACHEL_V1: im Anordnen statt des Werts */
.bild.bearbeiten .fl.teilbar .fl-w { display: none; }
.bild.bearbeiten .fl { align-items: center; gap: 4px; }
.fl.aus .fl-w { color: ${GESTALT.grau}; font-weight: 400; }
.k-flaechen[hidden] { display: none; }
.fl-summe { color: #b35900; overflow-wrap: anywhere; }
.fl-summe.ruhig { color: ${GESTALT.grau}; }
.hoch .strom .kachel:not(.tank) > .k-flaechen { grid-row: 6; grid-column: 1 / -1; flex-flow: row wrap; gap: 4px 12px; font-size: ${GESTALT.hoch_zeile_px}px; }
.hoch .strom .fl { flex: 1 1 auto; flex-direction: column; gap: 0; max-width: 100%; }
.hoch .strom .fl-n { max-width: 11em; }
.hoch .strom .fl-summe { flex: 1 0 100%; }
.kachel.mit-autos > :not(.streifen):not(.k-kopf):not(.au-liste):not(.k-griff) { display: none; }
.kachel.mit-autos > .au-liste, .kachel.gruppe > .au-liste { display: block; }
.au-liste { container-type: inline-size; }
.messen .au-liste { container-type: normal; }   /* die Messung nimmt die breite Form, je Angabe eine Zeile */
.messen .au small i { display: block; }
.messen.schmal .au { display: flex; flex-direction: column; }   /* AUTO_ZIEHEN_V1: die schmalste Breite ist die der schmalen Form (@container unten), nie schmaler als ein Wort */
.messen.schmal .au .au-n { white-space: normal !important; overflow-wrap: normal; }   /* ein langer Name darf zwischen den Woertern umbrechen */
.messen .au small i:not(:last-child)::after { content: none; }
.hoch .strom .kachel.mit-autos:not(.tank) { display: flex; }
.au { display: grid; grid-template-columns: minmax(48px, auto) minmax(0, 1fr); column-gap: 12px; align-items: center; padding: 4px 0; }
.au + .au { border-top: 1px solid ${GESTALT.rahmen}; margin-top: 3px; padding-top: 7px; }
.au b { font-size: 20px; line-height: 24px; font-weight: ${GESTALT.zahl_gewicht}; white-space: nowrap; }
.au.laedt b { color: #027a82; }
.au.fern b { color: ${GESTALT.grau}; }
.au span { font-size: 13px; font-weight: 600; line-height: 17px; overflow-wrap: anywhere; }
.au small { display: block; font-size: 11.5px; font-weight: 400; line-height: 15px; color: ${GESTALT.grau}; }
.hoch .au span { font-size: 14px; }
.hoch .au small { font-size: 13px; line-height: 17px; }
.au small i { font-style: normal; display: inline-block; }   /* eine Angabe bleibt zusammen ("vor 4 min") */
.au small i:not(:last-child)::after { content: " \\00b7"; }   /* der Punkt bleibt am Zeilenende, nie am Anfang */
@container (max-width: 199px) {   /* AUTO_SCHMAL_V1: neben dem Ladestand bliebe zu wenig Platz, "angesteckt" braeche mitten im Wort. Dann steht der Name oben, darunter der Wert und je Angabe eine Zeile */
  .au { display: flex; flex-direction: column; align-items: stretch; }
  .au > span { display: contents; }
  .au .au-n { order: -1; font-size: 13px; font-weight: 600; line-height: 17px; overflow-wrap: break-word; hyphens: auto; }
  .au small { overflow-wrap: break-word; }
  .au small i { display: block; }
  .au small i:not(:last-child)::after { content: none; }
  .kachel.gruppe .au { flex-flow: row wrap; justify-content: space-between; column-gap: 8px; }   /* Name und Zahl in einer Zeile, solange sie passt */
  .kachel.gruppe .au small { flex: 1 0 100%; }
}
.kachel.gruppe > .au-liste { margin-top: 4px; padding-top: 3px; border-top: 1px solid ${GESTALT.rahmen}; }   /* GRUPPE_ALLES_V1 */
.kachel.gruppe .au-teil + .au-teil { border-top: 1px solid ${GESTALT.rahmen}; margin-top: 3px; padding-top: 3px; }
.kachel.gruppe .au b { font-size: 17px; line-height: 22px; }
.kachel.gruppe .au b.leer { color: ${GESTALT.grau}; }
.kachel.gruppe .au .rot { color: #c92a2a; font-weight: 600; }
.kachel.gruppe .au-teil > .k-flaechen { margin: 0 0 5px; }
.hoch .kachel.gruppe .au-teil > .k-flaechen { flex-flow: row wrap; gap: 4px 12px; font-size: ${GESTALT.hoch_zeile_px}px; }
.hoch .strom .kachel.gruppe:not(.tank) > .k-zahl, .hoch .strom .kachel.gruppe:not(.tank) > .k-wort { grid-column: 1 / -1; }   /* neben der Summe steht nichts mehr: sonst bricht "zusammen" mitten im Wort */
.hoch .strom .kachel.gruppe:not(.tank) > .au-liste { grid-row: 6; grid-column: 1 / -1; }
.auch { margin: 0 24px 16px; border-radius: ${GESTALT.radius_px}px; border: ${GESTALT.rahmen_px}px solid ${GESTALT.rahmen}; background: ${GESTALT.karte}; color: ${GESTALT.grau}; font-size: 13px; line-height: 18px; }
.bild.hoch ~ .auch { margin: 0 12px 12px; }
.auch summary { display: flex; justify-content: space-between; align-items: center; gap: 10px; min-height: 26px; padding: 9px 14px; cursor: pointer; list-style: none; }
.auch summary::-webkit-details-marker { display: none; }
.auch summary i { width: 8px; height: 8px; margin-right: 3px; border: solid currentColor; border-width: 1.5px 1.5px 0 0; transform: rotate(45deg); flex: 0 0 auto; }
.auch[open] summary i { transform: rotate(135deg); }
.auch b { color: ${GESTALT.tinte}; font-weight: 600; }
.auch div { padding: 0 14px 8px; overflow-wrap: anywhere; }
.kachel { position: relative; overflow: hidden; cursor: pointer;   /* KOMPAKT_RASTER_V1: keine Mindesthoehe -- so hoch wie der Inhalt */
  padding: ${GESTALT.innen_oben_px}px ${GESTALT.innen_rechts_px}px ${GESTALT.innen_unten_px}px ${GESTALT.innen_links_px}px;
  background: ${GESTALT.karte}; color: ${GESTALT.tinte}; border-radius: ${GESTALT.radius_px}px;
  border: ${GESTALT.rahmen_px}px solid ${GESTALT.rahmen}; box-shadow: ${GESTALT.schatten};
  display: flex; flex-direction: column; min-width: 0; text-align: left; }
.kachel:hover { box-shadow: 0 3px 12px rgba(11, 31, 51, .14); }

.kachel:focus-visible, .chip:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); }
.streifen { position: absolute; left: 0; top: 0; bottom: 0; width: ${GESTALT.streifen_px}px; border-radius: ${GESTALT.streifen_r_px}px;
  background: var(--es-streifen, ${GESTALT.blass}); }
.k-kopf { display: flex; align-items: flex-start; gap: 4px; min-height: 20px; }
.k-name { flex: 1 1 auto; min-width: 0; font-size: ${GESTALT.titel_px}px; font-weight: ${GESTALT.titel_gewicht}; letter-spacing: ${GESTALT.titel_sperrung_px}px;
  line-height: 18px; color: ${GESTALT.grau}; overflow-wrap: break-word; hyphens: auto; hyphenate-limit-chars: 14 5 5; }   /* zu schmal: Trennung an der Silbe statt mitten im Wort; kurze Namen bleiben ganz (ZAHL_GANZ_V1) */
.quer .k-kopf .k-name { font-size: min(${GESTALT.titel_px}px, max(10px, calc((100cqi - 28px) / var(--es-nb, 5)))); }
.hoch .k-name { font-size: ${GESTALT.hoch_titel_px - 1}px; letter-spacing: .3px; text-transform: uppercase; overflow-wrap: break-word; hyphens: auto; }
.hoch .k-kopf .k-name { font-size: min(${GESTALT.hoch_titel_px - 1}px, max(10px, calc((100cqi - 28px) / (var(--es-nb, 5) * 1.2)))); }   /* Grossbuchstaben sind breiter */
.hoch .kachel { padding-left: 14px; padding-right: 12px; }   /* Handy: altes Bild x+16 bei 420 Einheiten; zwei Spalten brauchen die Breite */
.k-bild { flex: 0 0 auto; width: 19px; height: 19px; margin-top: 2px; color: var(--es-streifen, #9aa5b1); }
.k-bild path { fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.k-bild.kasten { width: 32px; height: 32px; padding: 4px; margin: -4px -6px 0 0; border-radius: 8px; border: 1.75px solid currentColor;
  background: #f3f6fa; background: color-mix(in srgb, currentColor 12%, #ffffff); }   /* erste Zeile: Rueckfall ohne color-mix */   /* SINNBILD_KASTEN_V1 (Nutzer 27.11. 13:20 "praesenter"): wie der Piktogramm-Kasten
  der WP im alten Bild (32 px, Radius 7, Rahmen 2 in der Farbe) */
.k-bild.kasten path { stroke-width: 1.9; }
.hoch .k-bild.kasten { width: 28px; height: 28px; padding: 4px; margin-right: -4px; }
.k-kopf { container-type: inline-size; }   /* schmale Kachel: kleinerer Kasten, damit der Titel nicht mitten im Wort bricht */
@container (max-width: 112px) { .k-bild.kasten { width: 24px; height: 24px; padding: 3px; margin: -2px -4px 0 0; border-width: 1.5px; } }
.messen .k-kopf { container-type: normal; }   /* Groesse an Inhalt misst ohne Containment */
.k-schalter { display: block; min-height: 44px; padding: 6px 16px; border: 1px solid var(--divider-color, #c8d0d9); border-radius: 22px; background: var(--card-background-color, #fff); color: inherit; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; }   /* KACHEL_SCHALTER_V1 */
.kachel .k-schalter { width: 100%; max-width: 260px; box-sizing: border-box; margin-top: 8px; padding: 6px 8px; overflow-wrap: anywhere; } .d-rumpf > .k-schalter { margin: 8px 14px 10px; }
.hoch .strom .kachel:not(.tank) > .k-schalter { grid-column: 1 / -1; }
.k-schalter.an { border-color: #237a36; background: #237a36; color: #fff; } .k-schalter:disabled { opacity: .6; cursor: default; } .k-schalter.fehler { border-color: var(--error-color, #c92a2a); background: none; color: var(--error-color, #c92a2a); opacity: 1; }
.k-pegel { height: 8px; margin: 2px 0 6px; border-radius: 4px; background: #dcecfb; background: color-mix(in srgb, var(--es-streifen, #4dabf7) 18%, #ffffff); overflow: hidden; }
.k-pegel i { display: block; height: 100%; width: 0; border-radius: 4px; background: var(--es-streifen, #4dabf7); }
.k-pegel.ohne { opacity: .4; }   /* ZUSATZ_PEGEL_V1: wie die Balken des alten Bildes (8 px, Radius 4, Grund 18 %) */
.k-zahl { min-height: 36px; margin-top: 2px; display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 6px; }
.k-zahl .z { font-size: ${GESTALT.zahl_px}px; font-weight: ${GESTALT.zahl_gewicht}; line-height: 36px; white-space: normal; color: var(--es-zf, inherit); }
.hoch .k-zahl { min-height: 26px; }
.hoch .k-zahl .z { font-size: ${GESTALT.hoch_zahl_px}px; line-height: 26px; }
.k-zahl .z.lang, .d-stand .z.lang { font-size: 15px; line-height: 20px; font-weight: 600; overflow-wrap: anywhere; } .k-zahl .z.lang { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; overflow: hidden; }   /* EIGENE_KACHEL_V1: ein Satz statt einer Zahl; ganz steht er im Fenster */
.k-zahl { container-type: inline-size; }   /* ZAHL_GANZ_V1: zu schmal -> kleinere Schrift; die Einheit bleibt bei der Zahl, abgeschnitten wird nichts */
.bild:not(.frei).hoch .strom .k-zahl, .messen .k-zahl { container-type: normal; }   /* dort richtet sich die Spalte bzw. die Messung nach dem Inhalt */
.k-zahl .z.ganz { white-space: nowrap; }
.quer .k-zahl .z { font-size: min(${GESTALT.zahl_px}px, max(12px, calc(100cqi / var(--es-zb, 3)))); }
.hoch .k-zahl .z { font-size: min(${GESTALT.hoch_zahl_px}px, max(12px, calc(100cqi / var(--es-zb, 3)))); }
.bild .k-zahl .z.leer { font-size: 15px; font-weight: 600; color: ${GESTALT.grau}; }
.k-zahl .was { font-size: ${GESTALT.zeile_px}px; color: ${GESTALT.grau}; overflow-wrap: anywhere; }
.k-wort { min-height: 20px; font-size: ${GESTALT.wort_px}px; font-weight: ${GESTALT.wort_gewicht}; line-height: 20px; overflow-wrap: anywhere; }
.hoch .k-wort { font-size: ${GESTALT.hoch_wort_px}px; }
.k-unter { min-height: ${GESTALT.zeilen_abstand_px}px; font-size: ${GESTALT.zeile_px}px; line-height: ${GESTALT.zeilen_abstand_px}px; color: ${GESTALT.grau};
  overflow-wrap: anywhere; }
.hoch .k-unter { font-size: ${GESTALT.hoch_zeile_px}px; }
.k-unter.ohne, .kachel > .k-wort.ohne { display: none; }   /* KOMPAKT_V1, seit KOMPAKT_RASTER_V1 auch im Raster: leere Zeilen tragen keine Hoehe */   /* KOMPAKT_V1: leere Unterzeilen tragen keine Hoehe */

.messen, .messen * { white-space: nowrap !important; }   /* GROESSE_AN_INHALT_V1: nur waehrend der Messung */
.kennzahlen:empty { display: none; }
.kennzahlen { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: ${GESTALT.abstand_px}px; margin: 28px 0 0;
  position: relative; z-index: 1; align-items: start; }   /* KPI_STUECK_V1: im Raster eine Reihe im Bild */
.bild.frei .kennzahlen { display: contents; }
.kachel.kpi { padding: 12px ${GESTALT.innen_rechts_px}px 12px ${GESTALT.innen_links_px}px; gap: 4px; cursor: default; }
.e-gross.gut { color: var(--success-color, #2f9e44); } .e-gross.schlecht { color: #e8820c; }   /* KENNZAHLEN_V1 */
.kachel.kpi.auf { cursor: pointer; }   /* KOPF_OBEN_V1 */
.e-name { font-size: 12.5px; font-weight: 700; color: var(--secondary-text-color); }
.e-gross { font-size: 20px; line-height: 1.2; font-weight: 700; overflow-wrap: anywhere; } .e-gross.netz { color: #f45d1a; }
.e-unter { font-size: 12px; line-height: 1.35; color: var(--secondary-text-color); } .e-unter:empty { display: none; }
.zusatz { position: relative; z-index: 1; display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: ${GESTALT.abstand_px}px; margin-top: 28px; align-items: stretch; }
.hoch .zusatz, .bild.oben-leer.hoch .kennzahlen { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: ${NACHRUECK_PX}px 20px; margin-top: 26px; }
.bild.frei .zusatz { display: contents; }
.bild.oben-leer { padding-top: 18px; }
.bild.oben-leer .kennzahlen { align-items: stretch; }
.bild.oben-leer.hoch .kennzahlen > :first-child:nth-last-child(odd) { grid-column: 1 / -1; }   /* ungerade Zahl: keine Luecke am Ende */
.k-alter { margin-top: auto; padding-top: 2px; min-height: 15px; font-size: ${GESTALT.klein_px}px; line-height: 15px; color: ${GESTALT.blass}; }
.ton-rot .z, .ton-rot .k-wort { color: var(--error-color, #e03131); }
.ton-gruen .k-wort { color: var(--success-color, #2f9e44); }
.ton-orange .k-wort { color: #e8820c; }
.ton-gelb .z { color: #c99a06; }
.ton-netz .z, .ton-netz .k-wort { color: #d9480f; }
.g-zeile { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 0 6px; min-height: ${GESTALT.zeilen_abstand_px}px; font-size: ${GESTALT.zeile_px}px; line-height: ${GESTALT.zeilen_abstand_px}px; }
.g-name { flex: 1 1 0; min-width: min-content; max-width: 100%; overflow-wrap: break-word; color: ${GESTALT.grau}; }
.g-wert { flex: 0 0 auto; font-weight: 600; }
.tank { height: auto; padding: 0; }
.t-kopf { position: absolute; left: ${GESTALT.innen_links_px}px; right: 10px; top: 10px; z-index: 2; font-size: ${GESTALT.titel_px}px; font-weight: 800;
  letter-spacing: .5px; text-transform: uppercase; color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,.35); overflow-wrap: anywhere; }
.t-koerper { position: relative; flex: 1 1 auto; min-height: 96px; background: var(--es-verlauf, #9aa5b1); display: flex; flex-direction: column;
  justify-content: space-around; align-items: center; padding: ${TANK_OBEN_PX}px 8px ${TANK_UNTEN_PX}px; }
.t-fuehler { display: flex; align-items: baseline; gap: 6px; padding: 3px 12px; border-radius: 13px; background: rgba(20, 30, 45, .42); color: #fff;
  white-space: nowrap; }
.t-fuehler .f-w { font-size: 15px; font-weight: 700; }
.t-fuehler .f-n { font-size: 11px; opacity: .85; }
.t-fuss { flex: 0 0 auto; padding: 8px ${GESTALT.innen_rechts_px}px ${GESTALT.innen_unten_px}px ${GESTALT.innen_links_px}px; display: flex; flex-direction: column;
  background: ${GESTALT.karte}; }
.chip { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 6px; padding: 5px 12px; border-radius: ${GESTALT.radius_px}px; cursor: pointer;
  background: ${GESTALT.karte}; color: ${GESTALT.tinte}; border: ${GESTALT.rahmen_px}px solid ${GESTALT.rahmen}; box-shadow: ${GESTALT.schatten};
  font-size: ${GESTALT.zeile_px}px; min-width: 0; }
.chip .c-name { color: ${GESTALT.grau}; }
.chip .c-wert { font-weight: 800; font-size: 14px; white-space: nowrap; }
.chip .c-alter { color: ${GESTALT.blass}; font-size: ${GESTALT.klein_px}px; }
.rohr { fill: none; stroke: ${GESTALT.rohr}; stroke-width: ${GESTALT.rohr_px}; stroke-linecap: round; stroke-linejoin: round; }
.fluss { fill: none; stroke-width: var(--es-fb, ${GESTALT.fluss_min_px}px); stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: var(--es-fs, ${GESTALT.strich_min}px) var(--es-fl, ${GESTALT.luecke_min}px); opacity: .95;
  animation: es-lauf var(--d, 1.6s) linear infinite; }   /* FLUSS_STIL_V1: wie flowStyle des alten Bildes */
.fluss.rueck { animation-direction: reverse; }
.fluss.aus { visibility: hidden; animation: none; }
:host(.ruhe) .fluss { animation-play-state: paused; }
@keyframes es-lauf { from { stroke-dashoffset: 0px; } to { stroke-dashoffset: calc(-1 * (var(--es-fs, ${GESTALT.strich_min}px) + var(--es-fl, ${GESTALT.luecke_min}px))); } }   /* mit px: ohne Einheit springt die Animation (Zweitpruefer e2712a) */
@media (prefers-reduced-motion: reduce) { .fluss { animation: none; } }
.f-gelb { stroke: #f2b233; } .f-rot { stroke: #f45d1a; } .f-gruen { stroke: #219c54; } .f-violett { stroke: #9469f1; } .f-tuerkis { stroke: #03b5be; } .f-braun { stroke: #885e27; } .f-rosa { stroke: #f77cad; } .f-pink { stroke: #cb0a96; }
.f-blau { stroke: #2f6db9; } .f-orange { stroke: #c8574a; }   /* FARBEN_V1: rot = Netz, gelb = Sonne, orange = Waerme ohne bekannte Quelle */
dialog { border: none; border-radius: 14px; padding: 0; width: min(620px, 94vw); max-height: 88vh; overflow: hidden;
  background: var(--card-background-color, #fff); color: var(--primary-text-color, #2b3440); }
dialog[open] { display: flex; flex-direction: column; }
dialog::backdrop { background: rgba(0,0,0,.35); }
.d-kopf { flex: 0 0 auto; display: flex; align-items: center; gap: 8px; padding: 12px 14px; border-bottom: 1px solid var(--divider-color, #d9dfe7); }
.d-titel { flex: 1 1 auto; font-size: 17px; font-weight: 700; }
.d-zu { border: none; background: none; font-size: 22px; cursor: pointer; color: inherit; width: 36px; height: 36px; border-radius: 8px; }
.d-rumpf { flex: 1 1 auto; overflow: auto; }
.d-stand { display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 12px; padding: 12px 14px 4px; }
.d-stand .z { font-size: 30px; font-weight: 700; }
.d-stand .w { font-size: 15px; font-weight: 600; }
.d-stand .a { font-size: 12px; color: var(--secondary-text-color, #9aa5b1); }
.d-kurve { padding: 4px 10px 6px; }
.d-kurve svg { display: block; width: 100%; height: auto; }
.d-kurve .achse { stroke: var(--divider-color, #d9dfe7); stroke-width: 1; }
.d-kurve text { font-size: 11px; fill: var(--secondary-text-color, #7a8794); }
.d-kurve .linie { fill: none; stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
.d-satz { padding: 2px 4px 6px; font-size: 12px; color: var(--secondary-text-color, #7a8794); }
.d-legende { display: flex; flex-wrap: wrap; gap: 4px 14px; padding: 0 4px 4px; font-size: 12px; color: var(--secondary-text-color, #7a8794); }
.d-legende i { display: inline-block; width: 12px; height: 3px; border-radius: 2px; margin-right: 5px; vertical-align: middle; }
.d-abschnitt { padding: 8px 14px 4px; font-size: 11px; font-weight: 700; letter-spacing: .5px; text-transform: uppercase; color: var(--secondary-text-color, #7a8794);
  border-top: 1px solid var(--divider-color, #d9dfe7); }
.d-zeile { display: grid; grid-template-columns: 1fr auto; gap: 2px 10px; width: 100%; text-align: left; padding: 8px 14px;
  border: none; background: none; color: inherit; font: inherit; cursor: pointer; border-bottom: 1px solid var(--divider-color, #eef1f5); }
.d-zeile:hover { background: var(--secondary-background-color, #f4f6f8); }
.d-zeile.glied { padding-left: 30px; }
.d-zeile.fest { cursor: default; box-sizing: border-box; }
.d-zeile.fest:hover { background: none; }
.d-spanne { display: flex; justify-content: flex-end; gap: 6px; padding: 6px 12px 0; }
.d-spanne button { min-height: 32px; padding: 4px 12px; border: 1px solid var(--divider-color, #d9dfe7); border-radius: 16px; background: none; color: inherit; font: inherit; font-size: 12px; cursor: pointer; }
.d-spanne button[aria-pressed="true"] { border-color: currentColor; font-weight: 700; }
.d-tage-r { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0 4px; padding: 4px 12px 2px; }
.d-tage-r > div { display: flex; flex-direction: column; justify-content: flex-end; align-items: center; min-width: 0; height: 88px; font-size: 11px; }
.d-tage-r i { display: block; width: 70%; max-width: 34px; border-radius: 3px 3px 0 0; }
.d-tage-r b { font-weight: 600; white-space: nowrap; }
.d-tage-r small { font-size: 11px; color: var(--secondary-text-color, #7a8794); }
.d-tage-n { padding: 6px 14px 0; font-size: 12px; color: var(--secondary-text-color, #7a8794); }
.d-kessel .d-satz, .d-flaechen .d-satz { padding: 6px 14px 10px; }
.d-flaechen .d-satz.ohne { display: none; }
.d-name { font-size: 13px; }
.d-wert { font-size: 14px; font-weight: 700; text-align: right; white-space: nowrap; }
.d-alter { grid-column: 1 / 3; font-size: 11px; color: var(--secondary-text-color, #9aa5b1); }
.d-quelle { display: none; grid-column: 1 / 3; font-size: 11px; font-family: monospace; overflow-wrap: anywhere; color: var(--secondary-text-color, #5c6b7a); }
.d.quellen .d-quelle { display: block; }
.d-aendern { display: none; margin: 2px 14px 8px auto; padding: 4px 12px; border: 1px solid var(--divider-color, #c8d0d9); border-radius: 8px;
  background: var(--card-background-color, #fff); color: var(--primary-color, #03a9f4); font: inherit; font-size: 13px; cursor: pointer; }
.d-aendern:disabled { opacity: .6; cursor: default; }
.d.quellen .d-aendern { display: block; }   /* AENDERN_V1: nur mit dem Zahnrad */
.d-quellen { border: none; background: none; font-size: 18px; cursor: pointer; color: inherit; width: 36px; height: 36px; border-radius: 8px; margin-left: auto; opacity: .6; }
.d-quellen + .d-quellen { margin-left: 0; }
.d-quellen.an { opacity: 1; background: var(--secondary-background-color, #eef1f5); }
/* SATZ_ANZEIGE_V1: Regel als ein Satz, darunter Wort + Alter und Grund -- Schrift wie d-stand / d-zeile */
.d-geraet { padding: 12px 14px 8px; border-bottom: 1px solid var(--divider-color, #d9dfe7); }
.d-geraet .g-satz { font-size: 14px; line-height: 1.4; }
.d-geraet .g-stand { display: flex; align-items: baseline; flex-wrap: wrap; gap: 2px 10px; padding-top: 6px; }
.d-geraet .g-stand .w { font-size: 15px; font-weight: 600; }
.d-geraet .g-stand .a, .d-geraet .g-grund { font-size: 12px; color: var(--secondary-text-color, #7a8794); }
.d-geraet .g-grund { padding-top: 2px; }
.g-ton-gruen { color: var(--success-color, #2f9e44); } .g-ton-orange { color: #e8820c; } .g-ton-rot { color: var(--error-color, #e03131); }
`;

const SVGNS = "http://www.w3.org/2000/svg";
// Trennstellen im Namen: Grossgeschriebenes trennt der Browser nicht von selbst an der Silbe
function trennbar(n) { return String(n == null ? "" : n).replace(/\//g, "/\u200b").replace(/(durchlauf)(erhitzer)/gi, "$1\u00ad$2"); }
// NAME_GANZ_V1 (30.12.2026, zweites Haus: "Brauchwasserwaermepumpe" lief links aus der Kachel): ein langes Wort bekommt weiche Trennstellen vor der letzten Mitlautgruppe
// jeder Silbe; der Browser trennt nur, wo es noetig ist. Was sich so nicht teilen laesst (Kennungen), darf ueberall umbrechen.
function silben(n) {
  return trennbar(n).replace(/[^\s\u200b\u00ad-]{13,}/g, (w) => w.replace(/([aeiouy\u00e4\u00f6\u00fc][^aeiouy\u00e4\u00f6\u00fc]*?)(?=(?:sch[lmnrw]|sch|ch|ck|ph|qu|str|sp[lr]?|[bdfgkpt]r|[bfgkp]l|[^\Waeiouy_\d]|\u00df)[aeiouy\u00e4\u00f6\u00fc])/gi,
    (t, _a, i) => (i + t.length < 3 || w.length - i - t.length < 3 ? t : t + "\u00ad")).replace(/[^\u00ad]{11}(?=[^\u00ad]{2})/gu, "$&\u200b"));
}
function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = text;
  return e;
}
function svgEl(tag, attr) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k of Object.keys(attr || {})) e.setAttribute(k, attr[k]);
  return e;
}
let raffAnstoss = false;   // KOMPAKT_V1: eine Zeile ist leer geworden oder gefuellt -> nach dem Update neu raffen (nicht erst im Uhr-Takt)
function setzeText(e, t) {
  const leer = t === null || t === undefined || t === "";
  const s = leer ? "\u00a0" : String(t);
  if (e.textContent !== s) e.textContent = s;
  if (e.classList.contains("ohne") !== leer) { e.classList.toggle("ohne", leer); raffAnstoss = true; }   // KOMPAKT_V1: eine leere Unterzeile traegt in der Anordnung keine Hoehe (Zweitpruefer e2512c: eigene Klasse, "leer" hat .z schon)
}
// ZAHL_GANZ_V1 (26.12.2026, Nutzer: "hier skaliert einiges nicht gut"): in einer schmalen Kachel wird die Schrift kleiner, statt "623" und "W" auf zwei Zeilen zu
// legen; ebenso der Name statt "Zusatz-/akku". Hier die geschaetzte Breite in em, den Rest rechnet CSS aus der Breite der Kachel.
function breiteEm(s) {
  let b = 0;
  for (const c of String(s)) b += /[.,:;'|!]/.test(c) ? 0.34 : /[\s\u00a0]/.test(c) ? 0.3 : /[WMm%\u2013\u2014]/.test(c) ? 0.99 : 0.67;
  return b;
}
function setzeZahl(e, t) {
  setzeText(e, t);
  const s = e.textContent, ganz = /^\S+[\s\u00a0]\S{1,5}$/.test(s) && /\d/.test(s);   // Zahl mit Einheit
  if (e.classList.contains("ganz") !== ganz) e.classList.toggle("ganz", ganz);
  if (e.classList.contains("lang") !== s.length > 40) e.classList.toggle("lang", s.length > 40);   // EIGENE_KACHEL_V1
  const b = String(r1(Math.max(1, ...(ganz ? [s] : s.split(/\s+/)).map(breiteEm))));
  if (e.style.getPropertyValue("--es-zb") !== b) e.style.setProperty("--es-zb", b);
}
// eine Zeile in der Liste einer Kachel (je Auto, je Teil einer Gruppe): {soc (die Zahl), name, text (Angaben, mit " \u00b7 " getrennt), fern, laedt, leer, rot (Angabe, die auffallen soll)}
function teilZeile(a) {
  const z = el("div", "au" + (a.fern ? " fern" : "") + (a.laedt ? " laedt" : "")), t = el("span"), b = el("b", a.leer ? "leer" : null, a.soc);
  t.appendChild(el("span", "au-n", a.name));
  if (a.text) {
    const m = el("small");
    a.text.split(" \u00b7 ").forEach((w) => m.append(el("i", w === a.rot ? "rot" : null, w), " "));   // AUTO_SCHMAL_V1: den Punkt dazwischen setzt das Bild nur, wo sie nebeneinander stehen
    t.appendChild(m);
  }
  z.append(b, t);
  return z;
}
function nameEl(name) {
  const e = el("span", "k-name", trennbar(name));
  e.style.setProperty("--es-nb", String(r1(Math.max(1, ...e.textContent.split(/[\s\u200b\u00ad-]+/).map((w) => breiteEm(w))))));
  return e;
}
function setzeAttr(e, k, w) { if (e.getAttribute(k) !== w) e.setAttribute(k, w); }
function r1(x) { return Math.round(x * 10) / 10; }
function zahlAus(s) {
  if (s === "on" || s === "Ein") return 1;
  if (s === "off" || s === "Aus") return 0;
  if (s === null || s === undefined || String(s).trim() === "") return NaN;
  return Number(s);
}

// ---- Wegsuche: rechtwinklig auf einem Gitter aus den Kanten und Mitten aller Kacheln, um die Kacheln herum ----
const WEG_ABSTAND = 10;   // Gitterlinie so weit neben jeder Kachelkante
const WEG_SPERRE = 5;     // naeher kommt kein Weg an eine fremde Kachel
const WEG_KNICK = 34;     // ein Knick kostet so viel wie dieser Umweg (px)
const WEG_DOPPELT = 3;    // ein schon belegtes Stueck kostet das Mehrfache seiner Laenge
const WEG_KREUZ = 46;     // einen fremden Weg kreuzen kostet so viel wie dieser Umweg (px)

function gitter(rechtecke, breite, hoehe, sperren) {
  const xs = new Set([3, breite - 3]), ys = new Set([3, hoehe - 3]);
  for (const q of rechtecke) {
    for (const x of [q.l - WEG_ABSTAND, q.cx, q.r + WEG_ABSTAND]) if (x > 1 && x < breite - 1) xs.add(Math.round(x * 2) / 2);
    for (const y of [q.t - WEG_ABSTAND, q.cy, q.b + WEG_ABSTAND]) if (y > 1 && y < hoehe - 1) ys.add(Math.round(y * 2) / 2);
  }
  // Gasse zwischen zwei Kacheln, die enger ist als zwei Abstaende: eine Linie in ihrer Mitte
  for (const a of rechtecke) for (const b of rechtecke) {
    const dx = b.l - a.r, dy = b.t - a.b;
    if (dx > 2 * WEG_SPERRE && dx < 2 * WEG_ABSTAND + 2 * WEG_SPERRE) xs.add(Math.round((a.r + b.l)) / 2);
    if (dy > 2 * WEG_SPERRE && dy < 2 * WEG_ABSTAND + 2 * WEG_SPERRE) ys.add(Math.round((a.b + b.t)) / 2);
  }
  const X = Array.from(xs).sort((a, b) => a - b), Y = Array.from(ys).sort((a, b) => a - b);
  const nx = X.length, ny = Y.length;
  const zu = new Uint8Array(nx * ny);
  for (const q of rechtecke) {
    for (let j = 0; j < ny; j++) {
      if (Y[j] <= q.t - WEG_SPERRE || Y[j] >= q.b + WEG_SPERRE) continue;
      for (let i = 0; i < nx; i++) if (X[i] > q.l - WEG_SPERRE && X[i] < q.r + WEG_SPERRE) zu[j * nx + i] = 1;
    }
  }
  // gerade Verbindungen direkt benachbarter Kacheln: kein anderer Weg laeuft quer durch sie hindurch
  for (const q of (sperren || [])) {
    for (let j = 0; j < ny; j++) {
      if (Y[j] < q.t || Y[j] > q.b) continue;
      for (let i = 0; i < nx; i++) if (X[i] >= q.l && X[i] <= q.r) zu[j * nx + i] = 1;
    }
  }
  return { X: X, Y: Y, nx: nx, ny: ny, zu: zu, R: rechtecke, masse: [breite, hoehe], gassen: [new Array(nx * ny), new Array(nx * ny)], belegt: new Map(), knoten: new Map() };   // belegt: Stueck -> Marken der Kanten, die dort laufen
}
// SPUREN_V1: die Gasse, in der ein Stueck des Gitters liegt: alle gleichlaufenden Stuecke zwischen denselben Kacheln teilen sich {frei: so viele Linien passen, linien: so viele laufen schon}
function gasse(G, senkrecht, i, j) {
  const T = G.gassen[senkrecht ? 1 : 0], id = j * G.nx + i;
  let g = T[id];
  if (g) return g;
  const A = senkrecht ? G.X : G.Y, B = senkrecht ? G.Y : G.X, n = senkrecht ? i : j, m = senkrecht ? j : i;
  const [av, ab, bv, bb] = senkrecht ? ["l", "r", "t", "b"] : ["t", "b", "l", "r"];
  let lo = 3 - SPUR_RAND, hi = G.masse[senkrecht ? 0 : 1] - 3 + SPUR_RAND;
  for (const q of G.R) {
    if (q[bb] <= B[m] + 1 || q[bv] >= B[m + 1] - 1) continue;
    if (q[ab] <= A[n] + 0.5) lo = Math.max(lo, q[ab]); else if (q[av] >= A[n] - 0.5) hi = Math.min(hi, q[av]);
  }
  g = { frei: Math.floor((hi - lo - 2 * SPUR_RAND) / SPUR_ENG) + 1, linien: 0 };
  for (let k = 0; k < A.length; k++) if (A[k] > lo && A[k] < hi) T[senkrecht ? m * G.nx + k : k * G.nx + m] = g;
  T[id] = g;
  return g;
}
// Anschluesse eines Rechtecks: Punkte auf seinem Rand, von denen ein Weg senkrecht nach aussen auf den ersten freien Gitterknoten geht
function anschluesse(G, q, lang) {
  const out = [];
  const rand = (seite) => (lang ? Math.min(8, seite * 0.45) : Math.min(26, seite * 0.22));
  const mitteKosten = (ab, halb) => (lang ? 0 : (Math.abs(ab) / Math.max(1, halb)) * 18);
  const ix = rand(q.w), iy = rand(q.h);
  for (let i = 0; i < G.nx; i++) {
    const x = G.X[i];
    if (x < q.l + ix || x > q.r - ix) continue;
    let j = -1;   // nach oben
    for (let k = G.ny - 1; k >= 0; k--) if (G.Y[k] <= q.t - WEG_SPERRE) { j = k; break; }
    if (j >= 0 && !G.zu[j * G.nx + i] && q.t - G.Y[j] < 40) out.push({ x: x, y: q.t, i: i, j: j, dir: 3, k: (q.t - G.Y[j]) + mitteKosten(x - q.cx, q.w / 2) });
    j = -1;       // nach unten
    for (let k = 0; k < G.ny; k++) if (G.Y[k] >= q.b + WEG_SPERRE) { j = k; break; }
    if (j >= 0 && !G.zu[j * G.nx + i] && G.Y[j] - q.b < 40) out.push({ x: x, y: q.b, i: i, j: j, dir: 1, k: (G.Y[j] - q.b) + mitteKosten(x - q.cx, q.w / 2) });
  }
  for (let j = 0; j < G.ny; j++) {
    const y = G.Y[j];
    if (y < q.t + iy || y > q.b - iy) continue;
    let i = -1;   // nach links
    for (let k = G.nx - 1; k >= 0; k--) if (G.X[k] <= q.l - WEG_SPERRE) { i = k; break; }
    if (i >= 0 && !G.zu[j * G.nx + i] && q.l - G.X[i] < 40) out.push({ x: q.l, y: y, i: i, j: j, dir: 2, k: (q.l - G.X[i]) + mitteKosten(y - q.cy, q.h / 2) });
    i = -1;       // nach rechts
    for (let k = 0; k < G.nx; k++) if (G.X[k] >= q.r + WEG_SPERRE) { i = k; break; }
    if (i >= 0 && !G.zu[j * G.nx + i] && G.X[i] - q.r < 40) out.push({ x: q.r, y: y, i: i, j: j, dir: 0, k: (G.X[i] - q.r) + mitteKosten(y - q.cy, q.h / 2) });
  }
  return out;
}
// Zwei Kacheln direkt neben- oder uebereinander (Luecke bis 30 px, genug gemeinsame Kante): gerades Stueck, ohne Suche
function direkt(S, T) {
  const xa = Math.max(S.l, T.l), xb = Math.min(S.r, T.r), ya = Math.max(S.t, T.t), yb = Math.min(S.b, T.b);
  if (xb - xa >= 24) {
    const x = (xa + xb) / 2;
    if (T.t >= S.b && T.t - S.b <= 30) return [[x, S.b], [x, T.t]];
    if (S.t >= T.b && S.t - T.b <= 30) return [[x, S.t], [x, T.b]];
  }
  if (yb - ya >= 24) {
    const y = (ya + yb) / 2;
    if (T.l >= S.r && T.l - S.r <= 30) return [[S.r, y], [T.l, y]];
    if (S.l >= T.r && S.l - T.r <= 30) return [[S.l, y], [T.r, y]];
  }
  return null;
}
const DX = [1, 0, -1, 0], DY = [0, 1, 0, -1];
// Kuerzester Weg (Dijkstra ueber Knoten x Richtung) von einem Anschluss der Quelle zu einem Anschluss des Ziels; null, wenn keiner geht
function suche(G, start, ziel, marken) {
  // marken: [Quelle, Ziel] dieser Kante -- ein Stueck, auf dem schon eine Kante mit derselben Quelle oder demselben Ziel laeuft, ist ein
  // gemeinsamer Strang und kostet nichts extra; jedes andere belegte Stueck kostet (Wege verschiedener Dinge laufen nicht uebereinander)
  const fremd = (stueck) => { const b = G.belegt.get(stueck); return !!b && !(b.has(marken[0]) || b.has(marken[1])); };
  const kreuzt = (kn) => { const b = G.knoten.get(kn); return !!b && !(b.has(marken[0]) || b.has(marken[1])); };
  if (!start.length || !ziel.length) return null;
  const nx = G.nx, ny = G.ny, N = nx * ny * 4;
  const kost = new Float64Array(N).fill(Infinity);
  const vor = new Int32Array(N).fill(-1);
  const anf = new Int32Array(N).fill(-1);
  const zielBei = new Map();   // Zustand, in dem ein Ziel-Anschluss erreicht ist: Knoten + Ankunftsrichtung (entgegen seiner Aussenrichtung)
  ziel.forEach((z, n) => { const s = (z.j * nx + z.i) * 4 + ((z.dir + 2) % 4); if (!zielBei.has(s) || ziel[zielBei.get(s)].k > z.k) zielBei.set(s, n); });
  const heap = [];
  const rein = (s, c) => { heap.push([c, s]); let a = heap.length - 1; while (a > 0) { const p = (a - 1) >> 1; if (heap[p][0] <= heap[a][0]) break; const t = heap[p]; heap[p] = heap[a]; heap[a] = t; a = p; } };
  const raus = () => {
    const top = heap[0], letzt = heap.pop();
    if (heap.length) {
      heap[0] = letzt;
      let a = 0;
      for (;;) {
        const l = 2 * a + 1, r = l + 1;
        let m = a;
        if (l < heap.length && heap[l][0] < heap[m][0]) m = l;
        if (r < heap.length && heap[r][0] < heap[m][0]) m = r;
        if (m === a) break;
        const t = heap[m]; heap[m] = heap[a]; heap[a] = t; a = m;
      }
    }
    return top;
  };
  start.forEach((p, n) => { const s = (p.j * nx + p.i) * 4 + p.dir; if (p.k < kost[s]) { kost[s] = p.k; anf[s] = n; vor[s] = -1; rein(s, p.k); } });
  let best = Infinity, bestS = -1, bestZ = -1;
  while (heap.length) {
    const e = raus();
    const c = e[0], s = e[1];
    if (c > kost[s]) continue;
    if (c >= best) break;
    if (zielBei.has(s)) { const z = ziel[zielBei.get(s)]; if (c + z.k < best) { best = c + z.k; bestS = s; bestZ = zielBei.get(s); } }
    const dir = s & 3, kn = s >> 2, i = kn % nx, j = (kn - i) / nx;
    for (let d = 0; d < 4; d++) {
      if (d === ((dir + 2) & 3)) continue;
      const i2 = i + DX[d], j2 = j + DY[d];
      if (i2 < 0 || j2 < 0 || i2 >= nx || j2 >= ny || G.zu[j2 * nx + i2]) continue;
      const len = Math.abs(G.X[i2] - G.X[i]) + Math.abs(G.Y[j2] - G.Y[j]);
      const stueck = (d === 0 || d === 2 ? "h" : "v") + Math.min(i, i2) + ":" + Math.min(j, j2);
      const eng = gasse(G, d === 1 || d === 3, Math.min(i, i2), Math.min(j, j2)), voll = eng.linien >= eng.frei;   // SPUREN_V1: lieber eine andere Gasse als eine, in der kein Platz mehr ist
      const c2 = c + len + (voll ? len * WEG_DOPPELT + 6 : 0) + (d !== dir ? WEG_KNICK : 0) + (fremd(stueck) ? len * WEG_DOPPELT + 6 : kreuzt(j2 * nx + i2) ? WEG_KREUZ : 0);
      const s2 = (j2 * nx + i2) * 4 + d;
      if (c2 < kost[s2]) { kost[s2] = c2; vor[s2] = s; anf[s2] = anf[s]; rein(s2, c2); }
    }
  }
  if (bestS < 0) return null;
  const pkt = [];
  let s = bestS;
  const z = ziel[bestZ];
  pkt.push([z.x, z.y]);
  while (s >= 0) {
    const kn = s >> 2, i = kn % nx, j = (kn - i) / nx;
    pkt.push([G.X[i], G.Y[j]]);
    if (!G.knoten.has(kn)) G.knoten.set(kn, new Set());
    G.knoten.get(kn).add(marken[0]).add(marken[1]);
    const v = vor[s];
    if (v >= 0) {
      const kv = v >> 2, iv = kv % nx, jv = (kv - iv) / nx;
      const st = (iv === i ? "v" : "h") + Math.min(i, iv) + ":" + Math.min(j, jv);
      gasse(G, iv === i, Math.min(i, iv), Math.min(j, jv)).linien++;
      if (!G.belegt.has(st)) G.belegt.set(st, new Set());
      G.belegt.get(st).add(marken[0]).add(marken[1]);
    } else { const a = start[anf[s]]; pkt.push([a.x, a.y]); }
    s = v;
  }
  pkt.reverse();
  return pkt;
}
// SPUREN_V1: jede Linie hat ihre eigene Spur. Die Wegsuche legt Linien auf dieselbe oder eine sehr nahe Gitterlinie (gemeinsame Quelle, enge Gasse);
// hier ruecken gleichlaufende Stuecke auseinander, so weit die Gasse zwischen den Kacheln reicht, in der Reihenfolge mit den wenigsten Kreuzungen.
// W: [{p: Punktfolge, S, T: Rechtecke an den Enden}], R: alle Rechtecke. Aendert p; w.neben = [[Nachbar, Abstand]], w.rand = Abstand zur naechsten Kachel (px): sie begrenzen die Breite des Flusses.
const SPUR_PX = 10;       // gewuenschter Abstand zweier Linien
const SPUR_RAND = 4;      // Abstand zur Kachel, wenn es eng ist
const SPUR_ENG = 3;       // naeher kommen sich zwei Linien nicht (schmalster Fluss 3.2)
function begradigt(pkt) {
  const p = [];
  for (const q of pkt) {
    const n = p.length;
    if (n && Math.abs(p[n - 1][0] - q[0]) < 0.3 && Math.abs(p[n - 1][1] - q[1]) < 0.3) continue;
    if (n >= 2 && [0, 1].some((k) => Math.abs(p[n - 2][k] - p[n - 1][k]) < 0.3 && Math.abs(p[n - 1][k] - q[k]) < 0.3)) p[n - 1] = q.slice();
    else p.push(q.slice());
  }
  return p;
}
function stuecke(W, k) {   // k = 0: senkrechte Stuecke (ihre Lage ist x), k = 1: waagrechte
  const out = [];
  W.forEach((w, n) => { for (let i = 0; i + 1 < w.p.length; i++) {
    const a = w.p[i], b = w.p[i + 1];
    if (Math.abs(a[k] - b[k]) < 0.3 && Math.abs(a[1 - k] - b[1 - k]) >= 0.3) out.push({ w: w, n: n, i: i, c: a[k], a: Math.min(a[1 - k], b[1 - k]), b: Math.max(a[1 - k], b[1 - k]) });
  } });
  return out;
}
const nebeneinander = (a, b) => a.n !== b.n && Math.min(a.b, b.b) - Math.max(a.a, b.a) > 1;
function spuren(W, R, masse) {
  const VON = ["l", "t"], BIS = ["r", "b"];
  for (const w of W) w.p = begradigt(w.p);
  for (let lauf = 0; lauf < 4; lauf++) {
    const k = lauf % 2, L = stuecke(W, k);
    for (const s of L) {
      const p = s.w.p;
      s.lo = 3; s.hi = masse[k] - 3;
      for (const q of R) {
        if (q[BIS[1 - k]] <= s.a + 1 || q[VON[1 - k]] >= s.b - 1) continue;
        if (q[BIS[k]] <= s.c + 0.5) s.lo = Math.max(s.lo, q[BIS[k]] + SPUR_RAND);
        else if (q[VON[k]] >= s.c - 0.5) s.hi = Math.min(s.hi, q[VON[k]] - SPUR_RAND);
      }
      for (const q of [s.i === 0 ? s.w.S : null, s.i === p.length - 2 ? s.w.T : null]) if (q) {   // das Ende bleibt an seiner Kachel
        const rand = Math.min(12, (q[BIS[k]] - q[VON[k]]) / 4);
        s.lo = Math.max(s.lo, q[VON[k]] + rand); s.hi = Math.min(s.hi, q[BIS[k]] - rand);
      }
      s.lo = Math.min(s.lo, s.c); s.hi = Math.max(s.hi, s.c);
      const ende = (j, m) => { const q = p[m]; return q ? { u: p[j][1 - k], zu: Math.sign(q[k] - s.c) } : null; };   // wohin die Linie an diesem Ende abbiegt
      s.enden = [ende(s.i, s.i - 1), ende(s.i + 1, s.i + 2)].filter(Boolean);
    }
    const offen = new Set(L);
    for (const erstes of L) {
      if (!offen.has(erstes)) continue;
      const G = [erstes];
      offen.delete(erstes);
      for (let i = 0; i < G.length; i++) for (const s of offen) if (nebeneinander(G[i], s) && Math.abs(G[i].c - s.c) < 3 * SPUR_PX) { offen.delete(s); G.push(s); }
      if (G.length > 1) spurenLegen(G, k);
    }
  }
  for (const w of W) { w.neben = new Map(); w.rand = 2 * SPUR_PX; }
  for (const k of [0, 1]) {
    const L = stuecke(W, k);
    for (const s of L) {
      for (const t of L) if (nebeneinander(s, t) && Math.abs(s.c - t.c) >= 1) s.w.neben.set(t.w, Math.min(Math.abs(s.c - t.c), s.w.neben.has(t.w) ? s.w.neben.get(t.w) : Infinity));
      for (const q of R) if (q[BIS[1 - k]] > s.a + 1 && q[VON[1 - k]] < s.b - 1) {
        const d = q[BIS[k]] <= s.c ? s.c - q[BIS[k]] : q[VON[k]] >= s.c ? q[VON[k]] - s.c : NaN;
        if (d > 0) s.w.rand = Math.min(s.w.rand, d);
      }
    }
  }
}
function spurenLegen(G, k) {
  const n = G.length;
  // Kreuzungen, wenn a vor b (links bzw. oben) liegt: ein Ende von a mitten in b, das nach hinten abbiegt, und umgekehrt
  const preis = (a, b) => {
    if (!nebeneinander(a, b)) return 0;
    let c = a.lo > b.hi ? 1000 : a.c > b.c + 0.5 ? 0.3 : 0;
    for (const e of a.enden) if (e.zu > 0 && e.u > b.a + 0.5 && e.u < b.b - 0.5) c++;
    for (const e of b.enden) if (e.zu < 0 && e.u > a.a + 0.5 && e.u < a.b - 0.5) c++;
    // ECKE_V1: biegt a am selben Ort nach hinten ab, an dem b von vorn kommt, liegen beide zwischen a und b aufeinander: schlimmer als jede Kreuzung
    if (!verwandt(a, b)) for (const e of a.enden) for (const f of b.enden) if (e.zu > 0 && f.zu < 0 && Math.abs(e.u - f.u) < SPUR_ENG - 0.01) c += 20;
    return c;
  };
  const P = G.map((a) => G.map((b) => (a === b ? 0 : preis(a, b))));
  let folge = G.map((_s, i) => i).sort((a, b) => G[a].c - G[b].c || a - b);
  if (n <= 10) {   // beste Reihenfolge ueber alle Teilmengen
    const best = new Float64Array(1 << n).fill(Infinity), letzt = new Int8Array(1 << n).fill(-1);
    best[0] = 0;
    for (let m = 0; m < 1 << n; m++) for (const i of folge) if (!(m & (1 << i))) {
      let c = best[m];
      for (let j = 0; j < n; j++) if (m & (1 << j)) c += P[j][i];
      if (c < best[m | (1 << i)] - 1e-9) { best[m | (1 << i)] = c; letzt[m | (1 << i)] = i; }
    }
    folge = [];
    for (let m = (1 << n) - 1; m; m &= ~(1 << letzt[m])) folge.unshift(letzt[m]);
  }
  let F = folge.map((i) => G[i]), L = lagen(F);
  if (L.strang || L.eng < SPUR_ENG - 0.01) {   // die billigste Reihenfolge passt nicht: gibt es eine andere, in der jede Linie ihre Spur bekommt?
    const N = passende(G, P, folge);
    if (N) { F = N; L = lagen(F); }
  }
  if (L.eng < SPUR_ENG - 0.01) {   // Fremde kaemen sich zu nah: Verwandte nebeneinander, damit sie sich zu Straengen buendeln lassen
    const rest = F.slice(), N = [];
    while (rest.length) {
      N.push(rest.shift());
      for (let i = 0; i < rest.length;) if (verwandt(N[N.length - 1], rest[i])) N.push(rest.splice(i, 1)[0]); else i++;
    }
    const M = lagen(N);
    if (M.eng > L.eng) { F = N; L = M; }
  }
  if (L.x) F.forEach((s, i) => { s.w.p[s.i][k] = L.x[i]; s.w.p[s.i + 1][k] = L.x[i]; });
}
// die Reihenfolge mit den wenigsten Kreuzungen, in der alle mit dem kleinsten Abstand in ihre Grenzen passen; null, wenn keine gefunden ist (begrenzte Suche, das Bild muss beim Ziehen fluessig bleiben)
function passende(G, P, folge) {
  const n = G.length, x = new Array(n), dran = [], frei = new Set(folge);
  let best = Infinity, fund = null, schritte = 4000;
  const weiter = (preis) => {
    if (dran.length === n) { best = preis; fund = dran.slice(); return; }
    for (const i of folge) {
      if (!frei.has(i) || --schritte < 0) continue;
      let lo = G[i].lo, c = preis;
      for (const j of dran) { c += P[j][i]; if (nebeneinander(G[j], G[i])) lo = Math.max(lo, x[j] + SPUR_ENG); }
      if (c >= best - 1e-9 || lo > G[i].hi + 0.01) continue;
      x[i] = lo;
      if (folge.some((j) => j !== i && frei.has(j) && nebeneinander(G[i], G[j]) && lo + SPUR_ENG > G[j].hi + 0.01)) continue;   // danach passte einer nicht mehr
      dran.push(i); frei.delete(i);
      weiter(c);
      dran.pop(); frei.add(i);
    }
  };
  weiter(0);
  return fund && fund.map((i) => G[i]);
}
const verwandt = (a, b) => a.w.S === b.w.S || a.w.T === b.w.T || a.w.S === b.w.T || a.w.T === b.w.S;
const gemeinsam = (a, b) => Math.min(a.b, b.b) - Math.max(a.a, b.a);
// Lagen fuer eine feste Reihenfolge: {x: Lagen (null: geht nicht), eng: kleinster Abstand zweier fremder Linien, strang: liegen Verwandte aufeinander}
function lagen(F) {
  const n = F.length;
  // Je Paar ein eigener Abstand: zu eng wird nur die Kette, die nicht in ihre Gasse passt. Hilft auch der kleinste nicht (mehr Linien als Platz), laufen dort zwei Linien mit
  // derselben Quelle oder demselben Ziel als ein Strang, zuerst die mit dem kuerzesten gemeinsamen Stueck; fremde ruecken noch naeher zusammen.
  const ab = F.map((a, i) => F.map((b, j) => (i < j && nebeneinander(a, b) ? SPUR_PX : null)));
  let frueh = [];
  for (let mal = 0; mal < 40 * n; mal++) {
    const vor = [];
    let eng = -1;
    frueh = [];
    for (let i = 0; i < n && eng < 0; i++) {
      frueh.push(F[i].lo);
      vor.push(-1);
      for (let j = 0; j < i; j++) if (ab[j][i] !== null && frueh[j] + ab[j][i] > frueh[i]) { frueh[i] = frueh[j] + ab[j][i]; vor[i] = j; }
      if (frueh[i] > F[i].hi + 0.01) eng = i;
    }
    if (eng < 0) break;
    const kette = [], fehlt = frueh[eng] - F[eng].hi;
    for (let i = eng; vor[i] >= 0; i = vor[i]) kette.push([vor[i], i]);
    const weit = kette.filter(([a, b]) => ab[a][b] > SPUR_ENG);
    if (weit.length) { for (const [a, b] of weit) ab[a][b] = Math.max(SPUR_ENG, ab[a][b] - Math.max(0.1, fehlt / weit.length)); continue; }
    const kin = kette.filter(([a, b]) => ab[a][b] > 0 && verwandt(F[a], F[b])).sort((x, y) => gemeinsam(F[x[0]], F[x[1]]) - gemeinsam(F[y[0]], F[y[1]]));
    if (kin.length) { ab[kin[0][0]][kin[0][1]] = 0; continue; }
    const rest = kette.filter(([a, b]) => ab[a][b] > 0);
    if (!rest.length) return { x: null, eng: -1 };   // schon die Anschluesse liegen verkehrt: nichts verschieben
    for (const [a, b] of rest) ab[a][b] = Math.max(0, ab[a][b] - Math.max(0.1, fehlt / rest.length));
  }
  if (frueh.length < n) return { x: null, eng: -1 };
  const spaet = new Array(n), x = [];
  for (let i = n - 1; i >= 0; i--) { spaet[i] = F[i].hi; for (let j = i + 1; j < n; j++) if (ab[i][j] !== null) spaet[i] = Math.min(spaet[i], spaet[j] - ab[i][j]); }
  for (let i = 0; i < n; i++) {
    let lo = F[i].lo;
    for (let j = 0; j < i; j++) if (ab[j][i] !== null) lo = Math.max(lo, x[j] + ab[j][i]);
    let v = Math.max(lo, Math.min(spaet[i], F[i].c));
    for (let j = 0; j < i; j++) if (ab[j][i] === 0 && verwandt(F[j], F[i]) && x[j] >= lo - 0.01 && v - x[j] < SPUR_ENG) v = Math.max(lo, x[j]);   // ein Strang ist genau eine Linie
    x.push(v);
  }
  let eng = SPUR_PX, strang = false;
  for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) if (ab[j][i] !== null) { if (verwandt(F[j], F[i]) && x[i] - x[j] < 0.01) strang = true; else eng = Math.min(eng, x[i] - x[j]); }
  return { x: x, eng: eng, strang: strang };
}
// Punktfolge -> Pfad mit runden Ecken (gerade Stuecke zusammengefasst)
function pfad(pkt) {
  const p = begradigt(pkt);
  if (p.length < 2) return "";
  let d = "M" + r1(p[0][0]) + " " + r1(p[0][1]);
  for (let i = 1; i < p.length - 1; i++) {
    const a = p[i - 1], b = p[i], c = p[i + 1];
    const la = Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]), lc = Math.abs(c[0] - b[0]) + Math.abs(c[1] - b[1]);
    const r = Math.min(9, la / 2, lc / 2);
    const ax = b[0] + Math.sign(a[0] - b[0]) * r, ay = b[1] + Math.sign(a[1] - b[1]) * r;
    const cx = b[0] + Math.sign(c[0] - b[0]) * r, cy = b[1] + Math.sign(c[1] - b[1]) * r;
    d += " L" + r1(ax) + " " + r1(ay) + " Q" + r1(b[0]) + " " + r1(b[1]) + " " + r1(cx) + " " + r1(cy);
  }
  const e = p[p.length - 1];
  return d + " L" + r1(e[0]) + " " + r1(e[1]);
}

class EnergiesteuerungAnlagenbild extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._anzeige = null;
    this._narrow = false;
    this._art = null;            // 'quer' | 'hoch'
    this._modell = null;         // geprueftes Anzeige-Modell
    this._ansichten = new Map(); // id -> Ansicht (Kachel, Marke, Hausverbrauch)
    this._eidZu = new Map();     // entity_id -> Set(Ansicht-id)
    this._letzte = new Map();    // entity_id -> letztes Zustandsobjekt (Referenz)
    this._kanten = [];
    this._dlg = null;
    this._uhr = null;
    this._sichtbar = true;
    this._ro = null;
    this._io = null;
    this._sichtHandler = () => this._sicher(() => this._ruhe());
    this._rafId = 0;
    this._fertig = false;        // FEHLER_GEHT_V1: das Bild ist ganz gebaut
    this._gestoert = false;      // seit dem letzten ganzen Zeichnen gab es einen Fehler
    this._heilUm = 0;
    this._heilMal = 0;
    this._fehlerZeile = null;
    this._kurveNr = 0;
    this._heuteT = 0;            // HEUTE_V1
    this._heute = null;
    this._heuteDa = false;
    this._anordnung = null;      // gespeicherte Anordnung (ANORDNUNG_V1, geprueft) oder null = Raster
    this._anordnungGrund = "";
    this._entwurf = null;        // im Bearbeiten-Modus: die Anordnung, die "Speichern" schicken wuerde
    this._bearbeiten = false;
    this._zug = null;            // laufendes Ziehen
    this._werkzeug = null;
    this._werkzeugSig = "";
    this._breiteAlt = 0;
    this._satzUhr = 0;
    this._satz = "";
    this._speichertGerade = false;
    this._gruppen = [];          // GRUPPE_V1: die Gruppen der Ausrichtung, die gerade gilt ({x, rid, glieder, art, kante})
    this._gruppenSig = "";
    this._dlgGeraet = null;      // SATZ_ANZEIGE_V1: {kasten, zeilen, letzt} des offenen Fensters
    this._eigen = [];            // EIGENE_KACHEL_V1: [{id, name, bild, bei, haupt, pegel, werte}] aus der Einrichtung (kacheln.py)
    this._eigenGrund = "";
    this._schaltet = new Map();   // KACHEL_SCHALTER_V1
    this._dlgSchalter = [];
    this._namen = {};            // KACHEL_NAME_V1: {Kennung: Name} aus der Einrichtung (kacheln.py)
    this._eigenBei = new Map();  // Kennung eines Teils -> Kacheln, die in seinem Fenster stehen
    this.attachShadow({ mode: "open" });
  }

  // ---- Eigenschaften ----
  set anzeige(a) { this._sicher(() => { this._anzeige = a; this._bauen(); }); }
  get anzeige() { return this._anzeige; }
  set hass(h) { this._sicher(() => { this._hass = h; if (this._modell && this._pvZusatzIds && !this._bearbeiten && this._pvQuellenSig() !== this._pvQuellen) this._bauen(); else if (this._modell) { raffAnstoss = false; this._aktualisieren(false); if (raffAnstoss) { raffAnstoss = false; this._raffenPruefen(); this._planeWege(); } this._werkzeugZeichnen(); this._heuteTakt(); } }); this._sicher(() => this._heilen()); }
  // STELLJOURNAL_V1: von der Rahmen-Seite (stellt.js); ohne sie kein Abschnitt "Zuletzt gestellt"
  set stellt(s) { this._stellt = s && typeof s.fenster === "function" ? s : null; }
  // EIGENE_KACHEL_V1: von der Rahmen-Seite, vor dem Modell; geprueft hat sie die Integration (kacheln.py)
  set kacheln(q) {
    this._sicher(() => {
      const L = q && Array.isArray(q.kacheln) ? q.kacheln.filter((k) => k && typeof k.id === "string" && eigenEids(k).length) : [], g = q && q.grund ? String(q.grund) : "";
      const N = q && q.namen && typeof q.namen === "object" ? q.namen : {};
      if (JSON.stringify([L, N, g]) === JSON.stringify([this._eigen, this._namen, this._eigenGrund])) return;
      this._namen = N;
      this._eigen = L;
      this._eigenGrund = g;
      if (this._modell) this._bauen();
    });
  }
  _ohneMarken() {   // dazu die Kacheln, die ein Haus einmal hatte ("+...") und nicht mehr hat
    const d = this._anordnungRoh || null, weg = new Set(this._weg);
    for (const art of ["quer", "hoch"]) for (const i of Object.keys((d && d[art] && d[art].kacheln) || {})) if (i[0] === "+" && !this._daIds.has(i)) weg.add(i);
    return anordnungOhneMarken(d, weg);
  }
  _anordnungPv(d) { return this._pvPaar ? anordnungPv(d, this._pvPaar[0], this._pvPaar[1]) : d; }   // PV_EINE_KACHEL_V1
  // ANORDNUNG_V1: von der Rahmen-Seite (energiesteuerung/anzeige, Feld anordnung); null oder kaputt = Raster
  set anordnung(a) {
    this._sicher(() => {
      const g = a === null || a === undefined ? "" : anordnungPruefen(a);
      this._anordnungRoh = a && !g ? a : null;
      this._anordnung = this._kopfZiel && this._weg ? this._ohneMarken() : this._anordnungRoh;   // KOPF_OBEN_V1
      if (this._zeileIds) this._anordnung = this._anordnungPv(anordnungOhne(this._anordnung, this._zeileIds));   // SEITE_KOMPAKT_V1
      this._anordnungGrund = g;
      if (this._modell && !this._bearbeiten) this._anordnungAnwenden();
    });
  }
  get anordnung() { return this._anordnung; }
  // KOPF_OBEN_V1: die Rahmen-Seite hat einen eigenen Kopf (Zustand, Wetter, Menue) -- vor dem Modell gesetzt
  set kopfZiel(f) { this._kopfZiel = !!f; }
  get kopfZiel() { return this._kopfZiel; }
  darfAnordnen() { return this._darfAnordnen() && !!this._modell && !this._bearbeiten; }
  anordnen() { this._sicher(() => this._knopf("anordnen")); }
  // KENNZAHLEN_V1: {autark, geld}, je {titel, wert, unter, art} oder null, ohneAkku (Laden und Entladen sind in der Autarkie nicht gemessen: falsch, wo es einen Hausakku gibt) und geldAuf() beim Antippen der Ersparnis
  set kennzahlen(k) { this._sicher(() => { this._kennz = k || null; if (this._modell) this._hausKpis(); }); }
  // SEITE_KOMPAKT_V1: der Plan der Seite, wie ihn auch der Zeitstrahl bekommt -- fuer Warmwasser (Feld wasser) und Autos (Feld autos)
  set plan(p) {
    this._sicher(() => {
      this._planP = p && typeof p === "object" ? p : null;
      this._socVerfolgen();
      if (!this._modell || !this._hass) return;
      for (const x of this._modell.ansichten) if (x.ding && (x.ding.geraet || ["auto", "pv", "waermepumpe", "netz", "puffer"].indexOf(x.ding.platz) >= 0) && x.knoten) this._zeichneAnsicht(x);
      for (const g of this._gruppen) this._zeichneAnsicht(g.x);   // GRUPPE_ALLES_V1
      if (raffAnstoss) { raffAnstoss = false; this._raffenPruefen(); this._planeWege(); }
    });
  }
  get plan() { return this._planP || null; }
  _socVerfolgen() {   // aendert sich der gewaehlte Sensor eines Autos, aendert sich die Kachel
    const x = this._modell && this._modell.ansichten.find((y) => y.ding && y.ding.platz === "auto"), A = this._planP && this._planP.autos;
    if (!x || !A || !Array.isArray(A.autos)) return;
    for (const a of A.autos) if (typeof a.soc_eid === "string") this._eidZu.set(a.soc_eid, (this._eidZu.get(a.soc_eid) || new Set()).add(x.id));
  }
  set wasser(m) { this._ww = m || null; }   // das Modul wasser.js, von der Seite geladen
  _wwWorte(d) { return this._ww ? this._ww.worte(this._ww.ausPlan(this._planP, d.geraet)) : { wort: "", unter: "" }; }
  // gemessene Aussentemperatur fuer den Kopf, wo es kein Wetter gibt: {text, eid} oder null
  aussen() {
    const d = this._aussenDing;
    if (!d || !this._modell) return null;
    const w = this._wert(d, "c");
    return w.st === "ok" ? { text: fC(w.n, 1), eid: w.eid } : null;
  }
  // Grund vom Gesicht, wenn die gespeicherte Datei unbrauchbar ist (sie kommt dann als null); vor dem Modell gesetzt, im Bild als Zeile
  set anordnungGrund(g) { this._sicher(() => { if (g) this._anordnungGrund = String(g); }); }
  get hass() { return this._hass; }
  set narrow(n) { this._sicher(() => { this._narrow = !!n; if (this._modell && this._art === null) this._ausrichten(this._narrow ? "hoch" : "quer"); }); }
  get narrow() { return this._narrow; }

  connectedCallback() {
    this._sicher(() => {
      if (!this._uhr) this._uhr = window.setInterval(() => { this._sicher(() => this._uhrTick()); this._sicher(() => this._heilen()); }, UHR_MS);
      if (!this._ro && typeof ResizeObserver !== "undefined") {
        this._ro = new ResizeObserver((e) => this._sicher(() => this._groesse(e)));
        this._ro.observe(this);
      }
      if (!this._io && typeof IntersectionObserver !== "undefined") {
        this._io = new IntersectionObserver((e) => this._sicher(() => {
          const x = e[e.length - 1];
          this._sichtbar = !!(x && x.isIntersecting);
          this._ruhe();
        }));
        this._io.observe(this);
      }
      document.addEventListener("visibilitychange", this._sichtHandler);
      this._ruhe();
    });
  }
  disconnectedCallback() {
    this._sicher(() => {
      if (this._uhr) window.clearInterval(this._uhr);
      this._uhr = null;
      if (this._ro) this._ro.disconnect();
      this._ro = null;
      if (this._io) this._io.disconnect();
      this._io = null;
      document.removeEventListener("visibilitychange", this._sichtHandler);
      this._dialogZu();   // ein offenes Fenster geht mit dem Element (sonst steht es nach dem Wieder-Einhaengen als Block im Bild)
      if (this._satzUhr) window.clearTimeout(this._satzUhr);
      this._satzUhr = 0;
      if (this._rafId) cancelAnimationFrame(this._rafId);
      this._rafId = 0;
      if (this._stellRaf) cancelAnimationFrame(this._stellRaf);
      this._stellRaf = 0;
    });
  }

  // ---- Fehlerkanal: nie in den Rahmen werfen ----
  _sicher(f) {
    try { return f(); } catch (e) {
      try {
        if (Date.now() - this._heilUm > 2 * HEIL_MS[HEIL_MS.length - 1]) this._heilMal = 0;   // lange her: ein neuer Fehler
        this._gestoert = true;
        const t = "Ein Teil des Bildes lie\u00df sich gerade nicht zeichnen. Die Seite versucht es von selbst noch einmal. (" + (e && e.message ? e.message : String(e)) + ")";
        if (this._fehlerZeile && this._fehlerZeile.parentNode) setzeText(this._fehlerZeile, t); else this._zeile(t);
        if (window.console) console.warn(VERSION, e);
      } catch (e2) { /* nichts mehr zu tun */ }
      return undefined;
    }
  }
  _zeile(t) {
    const root = this.shadowRoot;
    const s = el("style", null, STIL);
    const z = el("div", "fehler", t);
    z.setAttribute("data-rolle", "fehler");
    root.replaceChildren(s, z);
    this._fehlerZeile = z;
  }
  // FEHLER_GEHT_V1 (01.01.2027, Echtfall): eine Fehlerzeile gilt nur, solange der Fehler da ist. Nach einem Fehler wird mit den naechsten Werten (oder der Uhr)
  // alles neu gezeichnet -- gelingt es, geht die Zeile; bleibt er, in wachsendem Abstand. War schon das Bauen gescheitert, wird neu gebaut, nie unter einem offenen Fenster.
  _heilen() {
    if (!this._gestoert || this._zug || !this._fertig && (this._dlg || this._bearbeiten)) return;
    if (Date.now() - this._heilUm < HEIL_MS[Math.min(this._heilMal, HEIL_MS.length - 1)]) return;
    this._heilUm = Date.now();
    this._heilMal++;
    if (!this._fertig) { this._bauen(); return; }
    this._allesNeu();
    this._wege();
    this._werkzeugZeichnen();
    this._heuteTakt();
    this._gestoert = false;
    this._fehlerZeile.textContent = this._hinweisText();   // nicht setzeText: dort wird Leeres zum festen Leerzeichen, der rote Kasten bliebe
  }
  _hinweisText() {
    return this._anordnungGrund ? "Gespeicherte Anordnung nicht verwendet: " + this._anordnungGrund + " \u2013 das Bild steht im Standard."
      : this._eigenGrund ? this._eigenGrund + " \u2013 sie fehlen im Bild, alles andere gilt." : "";   // EIGENE_KACHEL_V1
  }
  _ruhe() {
    const ruhe = !this._sichtbar || document.hidden;
    if (this.classList.contains("ruhe") !== ruhe) this.classList.toggle("ruhe", ruhe);
  }

  // ---- Modell pruefen ----
  _pruefen(a) {
    if (!a || typeof a !== "object" || Array.isArray(a)) return "kein Objekt";
    if (a.version !== "ANZEIGE_V1") return "Version " + (a.version === undefined ? "fehlt" : String(a.version)) + " statt ANZEIGE_V1";
    if (!Array.isArray(a.dinge)) return "Liste der Dinge fehlt";
    if (a.kanten !== undefined && !Array.isArray(a.kanten)) return "Kanten sind keine Liste";
    return "";
  }

  // ---- einmal bauen ----
  _bauen() {
    const root = this.shadowRoot;
    this._fertig = false;   // FEHLER_GEHT_V1
    this._gestoert = false;
    this._ansichten = new Map();
    this._eidZu = new Map();
    this._letzte = new Map();
    this._kanten = [];
    this._gruppen = [];
    this._gruppenSig = "";
    this._art = null;
    this._modell = null;
    this._heuteT = 0;
    this._heute = null;
    this._heuteDa = false;
    this._bearbeiten = false;
    this._entwurf = null;
    this._zug = null;
    this._werkzeugSig = "";
    this._satz = "";
    this._breiteAlt = 0;
    this._dialogZu();
    const grund = this._pruefen(this._anzeige);
    if (grund) { this._zeile("Anlagenbild: Anzeige-Modell unbrauchbar (" + grund + ")."); return; }
    const a = this._anzeige;
    // Ableitungen des Standorts, die eine Kachel als Rolle bekommt (nur wenn das Ding die Rolle nicht selbst hat)
    const dazu = {};
    const abl = a.ableitungen && typeof a.ableitungen === "object" && !Array.isArray(a.ableitungen) ? a.ableitungen : {};
    for (const key of Object.keys(ABLEITUNG_ZU)) {
      const r = abl[key];
      if (r && typeof r === "object" && this._ids(r).length) (dazu[ABLEITUNG_ZU[key][0]] = dazu[ABLEITUNG_ZU[key][0]] || {})[ABLEITUNG_ZU[key][1]] = r;
    }
    const dinge = a.dinge.filter((d) => d && typeof d === "object" && typeof d.id === "string" && d.rollen && typeof d.rollen === "object")
      .map((d, i) => {
        const mehr = d.platz && dazu[d.platz] ? dazu[d.platz] : null;
        return Object.assign({}, d, { _folge: i, rollen: mehr ? Object.assign({}, mehr, d.rollen) : d.rollen });
      });
    const teile = this._pvZusammen(dinge);   // PV_EINE_KACHEL_V1
    const hausDa = !!dazu["#haus"] || dinge.some((d) => d.klasse === "verbraucher" && d.art !== "gezeigt" && d.rollen.w && this._ids(d.rollen.w).length);
    const zeile = nurZeile(dinge, a.kanten, (d) => Object.keys(d.rollen).some((f) => this._ids(d.rollen[f]).length));   // SEITE_KOMPAKT_V1
    this._eigenBei = new Map();   // ein Teil, das nur in der Zeile unter dem Bild steht, hat kein Fenster: dann steht die Kachel fuer sich
    for (const roh of this._eigen) { const k = this._pvPaar && roh.bei === this._pvPaar[0] ? Object.assign({}, roh, { bei: this._pvPaar[1] }) : roh; if (k.bei === "#haus" ? hausDa : dinge.some((d) => d.id === k.bei && !zeile.has(d.id) && d.klasse !== "umgebung" && bereichFuer(d) !== "kopf" && (d.klasse !== "verbraucher" || d.art === "gezeigt"))) this._eigenBei.set(k.bei, (this._eigenBei.get(k.bei) || []).concat(k)); }
    dinge.push(...this._eigeneDinge(a.dinge.length));
    const ansichten = [];
    const geraete = [];
    this._aussenDing = null;
    const umgebung = [];
    this._weg = new Set(this._kopfZiel ? dinge.filter((d) => !d._eigen && bereichFuer(d) === "kopf").map((d) => d.id) : []);
    this._daIds = new Set(dinge.map((d) => d.id));
    if (this._kopfZiel) this._anordnung = this._ohneMarken();
    this._zeileIds = zeile;
    this._anordnung = this._anordnungPv(anordnungOhne(this._anordnung, zeile));
    for (const d of dinge) {
      if (zeile.has(d.id)) continue;
      const felder = Object.keys(d.rollen).filter((f) => this._ids(d.rollen[f]).length);
      if (!felder.length && !d._eigen && (d.klasse === "umgebung" || (d.klasse === "verbraucher" && d.art !== "gezeigt"))) continue;   // OHNE_MESSWERT_V1: nur ein Fuehler oder Geraet ohne Wert erscheint nicht
      if (d.klasse === "verbraucher" && d.art !== "gezeigt") { if (d.rollen.w && this._ids(d.rollen.w).length) geraete.push(d); continue; }
      const bereich = this._kopfZiel && d._eigen ? "zusatz" : bereichFuer(d);
      if (this._kopfZiel && bereich === "kopf") {
        if (d.platz === "aussen" && !this._aussenDing) this._aussenDing = d; else umgebung.push(d);
        continue;
      }
      ansichten.push({ id: d.id, art: bereich === "kopf" ? "chip" : "kachel", ding: d, bereich: bereich,
        rang: rangFuer(d.platz), folge: d._folge, def: this._def(d) });
    }
    const pvX = teile.length ? ansichten.find((x) => x.ding.platz === "pv" && !x.def.form) : null;
    if (pvX) {
      pvX.teile = teile.map((d) => ({ id: d.id, art: "kachel", ding: d, bereich: pvX.bereich, rang: pvX.rang, folge: pvX.folge, def: this._def(d), teilVon: pvX, ruht: true }));
      ansichten.push(...pvX.teile);
      for (const y of pvX.teile) this._kanten.push({ von: y.id, nach: pvX.id, seite: "strom", feld: null, beide: false });   // sein Strom laeuft ueber die PV-Kachel, dort steht die Summe
    }
    if (umgebung.length) {   // KOPF_OBEN_V1: ohne passendes Teil am ersten Gebaeude, sonst an der ersten Kachel -- ein Fuehler geht nie verloren
      const zu = UMGEBUNG_ZU.map((p) => ansichten.find((x) => x.ding.platz === p)).find(Boolean) || ansichten.find((x) => x.bereich === "gebaeude") || ansichten[0];
      if (zu) zu.umgebung = umgebung;
    }
    const hausRolle = dazu["#haus"] || null;
    if (geraete.length || hausRolle) {
      const ding = { id: "#haus", platz: "#haus", klasse: "verbraucher", seite: "strom", rollen: hausRolle || {} };
      ansichten.push({ id: "#haus", art: "haus", ding: ding, geraete: geraete, bereich: "strom", rang: rangFuer("#haus"), folge: -1,
        def: { name: this._nameVon("#haus") || (hausRolle ? "Verbrauch" : "Ger\u00e4te"), hf: "w", streifen: "#2f6db9", bild: "haus", zf: "#2f6db9", kurve: hausRolle ? ["w"] : [] } });
    }
    // Kanten: Enden aufloesen ('hausnetz' -> Schiene, Verbraucher -> Hausverbrauch; ohne Ansicht -> keine Kante)
    const hat = new Map(ansichten.map((x) => [x.id, x]));
    const istGeraet = new Set(geraete.map((d) => d.id));
    let netzNoetig = false;
    const gk = { von: "hausnetz", nach: "#haus", seite: "strom", geraete: [] };
    for (const k of (a.kanten || []).concat(this._pvKante || [])) {
      if (!k || typeof k !== "object") continue;
      const ende = (x) => (x === "hausnetz" ? "hausnetz" : istGeraet.has(x) ? "#haus" : hat.has(x) ? x : null);
      const von = ende(k.von), nach = ende(k.nach);
      if (!von || !nach || von === nach) continue;
      if (nach === "#haus" || von === "#haus") { gk.geraete.push(von === "#haus" ? k.von : k.nach); netzNoetig = true; continue; }
      if (von === "hausnetz" || nach === "hausnetz") netzNoetig = true;
      this._kanten.push({ von: von, nach: nach, seite: k.seite === "waerme" ? "waerme" : "strom", feld: typeof k.feld === "string" ? k.feld : null,
        beide: !!k.beide_richtungen, rohVon: k.von, rohNach: k.nach, bisC: typeof k.bis_c === "number" ? k.bis_c : NaN, abC: typeof k.ab_c === "number" ? k.ab_c : NaN, ohneWw: k.ohne_ww === true });
    }
    if (hat.has("#haus") && (gk.geraete.length || (hausRolle && netzNoetig))) { this._kanten.push(Object.assign(gk, { feld: "w", beide: false })); netzNoetig = true; }
    // GRUPPE_V1: wer an einer Strom-Kante in beide Richtungen haengt (Netzanschluss), legt sich als Quelle mit keiner Erzeugung zusammen
    const zwei = new Set();
    for (const k of this._kanten) if (k.beide && k.seite === "strom") { zwei.add(k.von); zwei.add(k.nach); }
    for (const x of ansichten) x.zweiwege = zwei.has(x.id);
    this._modell = { ansichten: ansichten, netz: netzNoetig, tab: tabelle(ansichten.filter((x) => !x.ruht)) };

    // DOM
    const stil = el("style", null, STIL);
    const bild = el("div", "bild");
    const fehler = el("div", "fehler");
    fehler.setAttribute("data-rolle", "fehler");
    const svg = svgEl("svg", { "class": "fluesse", "aria-hidden": "true" });
    bild.appendChild(svg);
    const kopf = el("div", "kopf"), strom = el("div", "strom"), waerme = el("div", "waerme");
    kopf.setAttribute("data-bereich", "kopf");
    strom.setAttribute("data-bereich", "strom");
    const orte = { kopf: kopf, strom: strom };
    const zusatz = el("div", "zusatz"), kennzahl = el("div", "kennzahlen");   // KOPF_OBEN_V1
    zusatz.setAttribute("data-bereich", "zusatz");
    orte.zusatz = zusatz; orte.kennzahl = kennzahl;
    const spalten = {};
    for (const b of ["quellen", "speicher", "mitte", "gebaeude"]) {
      const sp = el("div", "sp " + b);
      sp.setAttribute("data-bereich", b);
      spalten[b] = sp;
      orte[b] = sp;
    }
    if (netzNoetig) {
      const l = el("div", "schiene");
      l.setAttribute("data-rolle", "hausnetz");
      l.appendChild(el("span", null, "Hausnetz"));
      this._ziehbar("hausnetz", l);
      strom.appendChild(l);
      this._leiste = l;
    } else this._leiste = null;
    const sortiert = ansichten.slice().sort((x, y) => x.rang - y.rang || x.folge - y.folge);
    for (const x of sortiert) {
      const knoten = x.art === "chip" ? this._chipBauen(x) : x.art === "haus" ? this._hausBauen(x) : x.def.form === "tank" ? this._tankBauen(x) : this._kachelBauen(x);
      x.knoten = knoten;
      if (x.ruht) knoten.style.display = "none";
      orte[x.bereich].appendChild(knoten);
    }
    const da = ["quellen", "speicher", "mitte", "gebaeude"].filter((b) => spalten[b].childNodes.length);
    for (const b of da) waerme.appendChild(spalten[b]);
    const breiten = { quellen: "minmax(150px, 215px)", speicher: "minmax(170px, 230px)", mitte: "minmax(150px, 205px)", gebaeude: "minmax(150px, 235px)" };
    waerme.style.setProperty("--es-spalten", da.map((b) => breiten[b]).join(" "));
    const nStrom = sortiert.filter((x) => x.bereich === "strom" && !x.ruht).length;
    strom.style.setProperty("--es-n", String(Math.max(1, nStrom)));
    strom.style.setProperty("--es-reihen", String(Math.max(1, nStrom)));   // HOCH_RASTER_V1: je Strom-Stueck eine Reihe
    if (kopf.childNodes.length) bild.appendChild(kopf);
    if (strom.childNodes.length) bild.appendChild(strom);
    if (da.length) bild.appendChild(waerme);
    if (zusatz.childNodes.length) bild.appendChild(zusatz);
    // Fluss-Pfade. SPUREN_V1: alle ruhenden Rohre in einer eigenen Ebene unter allen Fluessen -- was fliesst, liegt nie hinter etwas Ruhendem
    this._rohrEbene = svgEl("g", { "data-rolle": "rohre" });
    svg.appendChild(this._rohrEbene);
    for (const k of this._kanten) {
      const rohr = svgEl("path", { "class": "rohr" });
      const fl = svgEl("path", { "class": "fluss aus", "data-kante": k.von + ">" + k.nach });
      this._rohrEbene.appendChild(rohr);
      svg.appendChild(fl);
      k.rohr = rohr;
      k.fluss = fl;
      k.cls = "fluss aus";
    }
    // Schiene: das Rohr und die Abschnitte dazwischen liegen im SVG (die Abschnitte entstehen mit den Wegen)
    this._schRohr = null;
    this._schGruppe = null;
    this._schSeg = [];
    this._schKnoten = [];
    if (this._leiste) {
      this._schRohr = svgEl("path", { "class": "rohr sch" });
      this._schGruppe = svgEl("g", { "data-rolle": "schiene-fluss" });
      svg.insertBefore(this._schRohr, svg.firstChild);
      svg.appendChild(this._schGruppe);
    }
    this._svg = svg;
    this._bild = bild;
    this._werkzeug = el("div", "werkzeug");
    this._werkzeug.setAttribute("data-rolle", "werkzeug");
    this._kpiOrt = kennzahl;
    this._kpiOrt.setAttribute("data-rolle", "kennzahlen");
    this._kpiHaus = new Map();   // KENNZAHLEN_V1: Kennung -> {k, sig}
    const vt = abl["aus.verteiler"];
    this._planEid = this._kopfZiel && vt && typeof vt === "object" ? this._ids(vt)[0] || "" : "";
    const oben = el("div", "oben");   // KOMPAKT_V1: Statuszeile, Wetter und Anordnen in einer Zeile
    oben.append(this._werkzeug);
    bild.appendChild(this._kpiOrt);   // KPI_STUECK_V1: die KPI-Kacheln sind Stuecke des Bildes
    if (this._kopfZiel) bild.classList.add("oben-leer");
    this._fehlerZeile = fehler;
    root.replaceChildren(stil, oben, fehler, bild);   // ueber dem Bild: darin laege die Zeile hinter den Kacheln
    const auch = this._auchBauen(dinge.filter((d) => zeile.has(d.id)));
    if (auch) root.appendChild(auch);
    // verfolgte Entities
    for (const x of ansichten) {
      const ds = (x.art === "haus" ? [x.ding].concat(x.geraete) : [x.ding]).concat(x.umgebung || [], x.ding._zusatz || []);
      for (const d of ds) for (const f of Object.keys(d.rollen)) for (const id of this._ids(d.rollen[f])) {
        if (!this._eidZu.has(id)) this._eidZu.set(id, new Set());
        this._eidZu.get(id).add(x.id);
      }
      if (x.art === "haus" && x.ding.rollen.grundlast) for (const d of dinge) if (d.strom && d.strom.name) for (const id of this._ids(d.strom)) this._eidZu.set(id, (this._eidZu.get(id) || new Set()).add(x.id));   // WW_STROM_V1: die Liste zeigt ihren Wert von jetzt
      for (const d of ds) {   // PV_OHNE_ZUSATZAKKU_V1: aendert sich die Abgabe des Zusatzakkus, aendert sich die PV
        const ab = this._pvAbzug(d, "w");
        if (!ab) continue;
        if (!this._eidZu.has(ab.eid)) this._eidZu.set(ab.eid, new Set());
        this._eidZu.get(ab.eid).add(x.id);
      }
      for (const k of x.ding && x.ding._eigen ? [x.ding._eigen] : this._eigenBei.get(x.id) || []) for (const id of eigenEids(k)) this._eidZu.set(id, (this._eidZu.get(id) || new Set()).add(x.id));   // EIGENE_KACHEL_V1
      for (const d of ds) for (const id of x.teilVon ? [].concat(...d.flaechen.map((f) => f.ids.concat(f.akku || []))) : this._pvEids(d)) this._eidZu.set(id, (this._eidZu.get(id) || new Set()).add(x.id));   // PV_FLAECHEN_ZEIGEN_V1
      if (ds.some((d) => d && PV_MODULE.has(d.platz))) this._eidZu.set("sun.sun", (this._eidZu.get("sun.sun") || new Set()).add(x.id));   // PV_SCHLAEFT_V1: geht die Sonne auf oder unter, gilt ein stummer Wert anders
    }
    this._socVerfolgen();
    this._querAb = Math.max(HOCH_UNTER_PX, nStrom * QUER_JE_STROM_PX);
    const b = this.getBoundingClientRect ? this.getBoundingClientRect().width : 0;
    this._ausrichten(b > 0 ? (b < this._querAb ? "hoch" : "quer") : (this._narrow ? "hoch" : "quer"));
    this._hausKpis();
    this._allesNeu();   // Autos und Flaechen bekommen ihre Zeilen erst hier, die Hoehe war vorher gemessen
    this._werkzeugZeichnen();
    fehler.textContent = this._hinweisText();
    this._fertig = true;
  }

  // SEITE_KOMPAKT_V1: die Zeile unter dem Bild; angetippt steht je Teil da, warum die App es nicht steuert
  _auchBauen(L) {
    const N = L.filter((d) => !/^(haus$|dusche$|gezeigt_)/.test(d.id)), Z = N.length ? N : L;   // "Heizung im Haus" ist kein eigenes Teil, solange da steht, was es waermt
    if (!Z.length) return null;
    const k = el("details", "auch"), s = el("summary"), t = el("span", null, "Auch im Haus, ohne Steuerung: "), name = (d) => String(d.name || d.text || d.id);
    k.setAttribute("data-rolle", "auch");
    k.setAttribute("data-dinge", L.map((d) => d.id).join(" "));
    t.appendChild(el("b", null, Z.map(name).join(", ")));
    s.append(t, el("i"));
    k.appendChild(s);
    for (const d of Z) { const z = el("div"); z.append(el("b", null, name(d)), ": " + (d.grund || "die App plant und steuert es nicht")); k.appendChild(z); }
    return k;
  }

  _ids(r) {
    if (!r || typeof r !== "object") return [];
    if (Array.isArray(r.entity_ids)) return r.entity_ids.filter((x) => typeof x === "string" && x);
    return typeof r.entity_id === "string" && r.entity_id ? [r.entity_id] : [];
  }

  // Kachel-Definition: fester Platz oder allgemeine Regel (erste Rolle nach Vorrang)
  _def(d) {   // KACHEL_NAME_V1: darauf der Name, den der Mensch der Kachel gab
    const f = this._defRoh(d), n = this._nameVon(d.id);
    return n && !d._eigen ? Object.assign({}, f, { kurz: n, name: n, eigenerName: true }) : f;
  }
  _nameVon(id) { const N = this._namenGilt || this._namen, n = Object.prototype.hasOwnProperty.call(N, id) ? N[id] : null; return typeof n === "string" && n.trim() ? n.trim() : ""; }
  _defRoh(d) {
    if (d._eigen) return { kurz: d.name, name: d.name, hf: "haupt", haupt: "haupt", streifen: "#96c2fb", kurve: [],
      bild: typeof d._eigen.bild === "string" && Object.prototype.hasOwnProperty.call(SINNBILD, d._eigen.bild) ? d._eigen.bild : "",
      pegel: !!(d.rollen.pegel),   // ZUSATZ_PEGEL_V1: Balken fuer einen Fuellstand in % (0..100)
      zahl: () => this._eigenText(d.rollen.haupt.entity_id), wort: () => "", unter: [] };
    if (d._pvTeil) return { kurz: d.name, name: d.name, hf: "w", haupt: "w", streifen: KACHEL.pv.streifen, bild: "pv", kurve: [], unter: d._pvTeil.zusatz ? KACHEL.pv_zusatzakku.unter : [pvHeute] };   // PV_EINE_KACHEL_V1
    if (d.geraet && d.art === "gezeigt") return { kurz: "Warmwasser", name: "Warmwasser", hf: "c", haupt: "c", streifen: "#f77cad", bild: "tropfen", kurve: ["c"], wasser: true,   // SEITE_KOMPAKT_V1
      zahl: (v) => fC(v.n("c")), wort: (v) => (wwLaedt(v) ? "l\u00e4dt " + fW(v.n("w")) : this._wwWorte(d).wort), ton: (v) => (wwLaedt(v) ? "gruen" : ""),   // WW_STROM_V1: was es gerade zieht, geht dem Plan vor
      unter: [(v) => (wwLaedt(v) ? this._wwWorte(d).wort : ""), () => this._wwWorte(d).unter] };
    let k = KACHEL[d.platz];
    const hat = (f) => !!(d.rollen[f] && this._ids(d.rollen[f]).length);
    if (k) {
      const hf = hat(k.haupt) ? k.haupt : ([].concat(k.ersatz || []).find(hat) || k.haupt);
      if (d.platz === "heizkessel" && d.text) k = Object.assign({}, k, { kurz: d.name || d.text });   // KESSEL_V1: "Fernw\u00e4rme", "Pelletkessel" -- wie die Einrichtung ihn nennt
      if (d.platz === "heizstab" && ((d.strom && d.strom.in) || d.sache) === "wwstrom") k = Object.assign({}, k, { streifen: SACHE_FARBE.wwstrom });   // FARBEN_V1: ein Elektroboiler ist Warmwasser, wie im Verlauf
      return Object.assign({}, k, { hf: hf, name: k.kurz, was: !hat(hf) ? "" : typeof k.was === "function" ? k.was(hf) : k.was });   // OHNE_MESSWERT_V1: ohne Zahl auch kein Wort an der Zahl
    }
    const felder = Object.keys(d.rollen).filter(hat);
    if (!felder.length) return { kurz: d.name || d.text || d.id, name: d.name || d.text || d.id, hf: "", haupt: "", streifen: sacheFarbe(d), form: d.klasse === "speicher" && d.seite === "waerme" ? "" : "klein", kurve: [],   // DASHBOARD_SCHEMA_V1
      bild: d.seite === "strom" ? "blitz" : d.klasse === "speicher" ? "tropfen" : "flamme", zahl: () => WORT.ohne, wort: () => "", ohne: () => (d.art === "gezeigt" ? d.wort || NUR_GEZEIGT_WORT : ""), unter: [] };
    const hf = HAUPT_VORRANG.find(hat) || felder[0];
    return { kurz: d.name || d.text || d.id, name: d.name || d.text || d.id, hf: hf, haupt: hf, streifen: sacheFarbe(d), kurve: ["#haupt"],
      zahl: (v) => fEinheit(v.w(hf)), wort: () => "", unter: [] };
  }

  // ---- Werte lesen ----
  // GRUNDLAST_KACHEL_V1: der angezeigte Name des Dings, das eine Rolle (Schluessel des Katalogs) traegt -- sonst "weiteres Geraet" (nie eine Kennung)
  _nameZuSchluessel(k) {
    const dinge = (this._anzeige && Array.isArray(this._anzeige.dinge)) ? this._anzeige.dinge : [];
    for (const d of dinge) {
      if (!d || !d.rollen || typeof d.rollen !== "object") continue;
      for (const f of Object.keys(d.rollen)) if (d.rollen[f] && d.rollen[f].schluessel === k) return d.name || String(d.text || "").replace(/\s*\(.*$/, "") || "weiteres Ger\u00e4t";   // ohne den Zusatz in Klammern ("Heizstab oder Elektro-Boiler (im ...")
    }
    return k.indexOf(".") < 0 || dinge.some((d) => d && d.strom && d.strom.name === k) ? k : "weiteres Ger\u00e4t";   // GERAET_LESEN_V1: Warmwasser- und Heizgeraete nennt der Rechner mit ihrem Namen, die Rollen haben einen Punkt
  }
  // EIN_WERT_V1: der Rechner nennt die Leistung von seinem letzten Lauf (bis eine Minute alt), die Kachel des Geraets die von jetzt -- in der Liste steht dieselbe Zahl
  // wie auf der Kachel. NaN, wenn die Rolle keiner, mehrere oder gerade kein lesbarer Messwert traegt (dann gilt der Rechner)
  _jetztZuSchluessel(k) {
    const T = [];
    for (const d of (this._anzeige && Array.isArray(this._anzeige.dinge)) ? this._anzeige.dinge : []) for (const f of Object.keys((d && d.rollen) || {})) if (d.rollen[f] && d.rollen[f].schluessel === k) T.push([d, f]);
    const D = T.length ? [] : ((this._anzeige && Array.isArray(this._anzeige.dinge)) ? this._anzeige.dinge : []).filter((d) => d && d.strom && d.strom.name === k && this._ids(d.strom).length);
    if (D.length === 1) { const g = this._wert({ id: D[0].id, rollen: { w: { entity_ids: D[0].strom.entity_ids, einheit: "W", betrag: D[0].strom.entity_ids.length > 1 } } }, "w"); return g.st === "ok" ? g.n : NaN; }   // WW_STROM_V1: ein Geraet der App
    const w = T.length === 1 && k !== "auto.w" ? this._wert(T[0][0], T[0][1]) : null;   // beim Auto zaehlt der Rechner alle Ladepunkte zusammen, der Messwert nur einen
    return w && w.st === "ok" ? w.n * aufEinheit(T[0][0].rollen[T[0][1]].einheit || w.einheit, "W") : NaN;
  }
  // PV_OHNE_ZUSATZAKKU_V1: {ding, feld} der Rolle d2.batterie_w, wenn (d, feld) die Rolle pv.w ist und der Standort ein Ding am Platz
  // pv_zusatzakku hat (dann speist der Zusatzakku ueber den Wechselrichter seiner PV, und pv.w enthaelt seine Abgabe) -- sonst null.
  _pvAbzug(d, feld) {
    if (!PV_OHNE_ZUSATZAKKU || feld !== "w" || !d || d.platz !== "pv" || !d.rollen || !d.rollen.w || d.rollen.w.schluessel !== "pv.w") return null;
    const dinge = (this._anzeige && Array.isArray(this._anzeige.dinge)) ? this._anzeige.dinge : [];
    if (!dinge.some((x) => x && x.platz === "pv_zusatzakku")) return null;
    for (const x of dinge) {
      if (!x || !x.rollen || typeof x.rollen !== "object" || x === d) continue;
      for (const f of Object.keys(x.rollen)) {
        const r = x.rollen[f];
        if (r && r.schluessel === ABZUG_SCHLUESSEL && this._ids(r).length === 1) {
          const m = dinge.find((y) => y && y.platz === "pv_zusatzakku"), hoch = m.rollen && m.rollen.w ? this._ids(m.rollen.w) : [];   // PV_EINE_KACHEL_V1: seine Module
          return { ding: x, feld: f, eid: this._ids(r)[0], module: m, hoch: hoch.length === 1 ? hoch[0] : null };
        }
      }
    }
    return null;
  }
  _wert(d, feld) {
    const roh = this._wertRoh(d, feld), w = feld === "w" && PV_MODULE.has(d.platz) ? pvWach(roh, this._hass && this._hass.states) : roh;   // PV_SCHLAEFT_V1; nicht am Ausgang (ac_w), dort kann der Akku liefern
    const ab = this._pvAbzug(d, feld);   // PV_OHNE_ZUSATZAKKU_V1
    if (!ab || w.st !== "ok" || w.schlaeft) return w;
    const z = this._wertRoh(ab.ding, ab.feld);
    if (z.st !== "ok" || !isFinite(z.n)) return w;   // tot: pv.w roh (wie zeitstrahl.py)
    const m = z.n < 0 && ab.hoch ? this._wertRoh(ab.module, "w") : null, n = pvModule(w.n, z.n, m && m.st === "ok" ? m.n : NaN);   // PV_EINE_KACHEL_V1: was die Module am Zusatzakku in ihn laden, kommt nicht am Haus an, ist aber Sonne
    if (n === w.n) return w;
    const lc = lcBeitrag([[Infinity, w.lc], [z.n, z.lc]].concat(m ? [[m.n, m.lc]] : []));   // ALTER_EHRLICH_V1: ein paar Watt am ruhenden Zusatzakku machen die PV nicht alt
    return Object.assign({}, w, { n: n, s: String(n), lc: lc, roh_n: w.n, abzug_w: z.n, abzug_eid: ab.eid });
  }
  _wertRoh(d, feld) {
    const r = d.rollen[feld];
    const ids = this._ids(r);
    const states = (this._hass && this._hass.states) || {};
    const leer = { st: "fehlt", n: NaN, s: null, lc: null, eid: ids[0] || null, einheit: (r && r.einheit) || "" };
    if (!ids.length) return leer;
    const teile = ids.map((id) => {
      const o = states[id];
      if (!o || typeof o !== "object") return { st: "fehlt", id: id };
      const s = o.state === undefined || o.state === null ? "" : String(o.state);
      const st = s === "unavailable" ? "unavailable" : (s === "unknown" || s === "") ? "unknown" : "ok";
      const at = o.attributes || {}, von = at.unit_of_measurement || "", mal = aufEinheit(von, r.einheit);   // LISTE_EINHEIT_V1
      const n = s.trim() === "" ? NaN : Number(s) * mal;
      return { st: st, id: id, s: mal === 1 || !isFinite(n) ? s : String(n), n: n, lc: o.last_changed || o.last_updated || null, einheit: mal === 1 ? von : r.einheit, name: at.friendly_name || id };
    });
    const einheit = (r && r.einheit) || teile[0].einheit || "";
    let lc = null;
    for (const t of teile) if (t.lc && (!lc || Date.parse(t.lc) > Date.parse(lc))) lc = t.lc;
    if (!Array.isArray(r.entity_ids)) {
      const t = teile[0];
      return { st: t.st, n: t.st === "ok" ? t.n : NaN, s: t.st === "ok" ? t.s : null, lc: t.lc || null, eid: t.id, einheit: einheit, teile: teile };
    }
    // Liste: summieren; ein fehlendes Glied macht die Summe 'nicht verfuegbar' (nie eine halbe Summe)
    const schlecht = teile.find((t) => t.st !== "ok");
    if (schlecht) return { st: schlecht.st, n: NaN, s: null, lc: lc, eid: ids[0], einheit: einheit, teile: teile };
    const einh = new Set(teile.map((t) => t.einheit));
    if (teile.some((t) => !isFinite(t.n)) || einh.size > 1) return { st: "uneinheitlich", n: NaN, s: null, lc: lc, eid: ids[0], einheit: einheit, teile: teile };
    const betrag = feld === "el_phasen_w" || !!r.betrag;   // WW_STROM_V1: auch ein Geraet der App kann je Phase messen
    const n = teile.reduce((a, t) => a + (betrag ? Math.abs(t.n) : t.n), 0);
    return { st: "ok", n: n, s: String(n), lc: lc, eid: ids[0], einheit: einheit, teile: teile, summe: true };
  }
  _v(d, def) {
    const self = this;
    const cache = {};
    const w = (f) => (cache[f] || (cache[f] = (d.rollen[f] ? self._wert(d, f) : { st: "fehlt", n: NaN, s: null, lc: null, eid: null, einheit: "", nichtDa: true })));
    return {
      hf: def ? def.hf : null,
      ding: d,
      hat: (f) => !!(d.rollen[f] && self._ids(d.rollen[f]).length),
      aus: (eid) => ((self._hass && self._hass.states) || {})[eid] || null,   // WW_REICHT_V1: eine feste eigene Ausgabe (Katalog eigen), z. B. der Plan
      eigen: () => self._eigenW(),   // NETZ_WENIG_V1
      laedt: () => self._ladeWort(d.id),   // LADEWEG_V1
      puffer: () => !!self._modell && self._modell.ansichten.some((x) => x.ding && x.ding.platz === "puffer"),
      plan: () => self._planP,   // PLAN_KACHEL_V1
      heute: (name) => self._heuteWert(d.id, name),   // HEUTE_V1
      zusatz: !!d._zusatz && self._ids(d._zusatz.rollen.w).length > 0 && (self._ids(d.rollen.w).length > 0 || !self._ids(d.rollen.ac_w).length),
      geholt: () => new Date().setHours(0, 15, 0, 0) < Date.now() && self._heuteDa || !(self._hass && typeof self._hass.callWS === "function"),   // die Abfrage dazu ist beantwortet; kurz nach Mitternacht ist noch nichts aufgezeichnet
      w: w,
      st: (f) => w(f).st,
      n: (f) => { const x = w(f); return x.st === "ok" ? x.n : NaN; },
      s: (f) => { const x = w(f); return x.st === "ok" ? x.s : null; },
      t: (f, fmt, label) => {
        if (!(d.rollen[f] && self._ids(d.rollen[f]).length)) return null;
        const x = w(f);
        if (x.st !== "ok") return (label ? label + " " : "") + (WORT[x.st] || x.st);
        return fmt(x);
      },
    };
  }

  // ---- Bauen der Ansichten ----
  _sinnbild(name) {
    const teile = SINNBILD[name];
    if (!teile) return null;
    const s = svgEl("svg", { "class": "k-bild kasten", viewBox: "0 0 24 24", "aria-hidden": "true" });   // SINNBILD_KASTEN_V1: jedes Sinnbild im Kasten
    for (const d of teile) s.appendChild(svgEl("path", { d: d }));
    return s;
  }
  _antippbar(k, x) {
    k.setAttribute("data-ding", x.id);
    k.setAttribute("role", "button");
    k.setAttribute("tabindex", "0");
    k.addEventListener("click", () => this._sicher(() => { if (!this._bearbeiten) this._dialog(x); }));
    k.addEventListener("keydown", (ev) => this._sicher(() => {
      if (!this._bearbeiten && ev.target === k && (ev.key === "Enter" || ev.key === " ")) { ev.preventDefault(); this._dialog(x); }
    }));
    this._ziehbar(x.id, k);
  }
  _kachelBauen(x) {
    const klein = x.def.form === "klein";
    const k = el("div", "kachel" + (klein ? " klein" : ""));
    const streifen = el("div", "streifen");
    if (x.def.streifen && x.def.streifen !== "temp") k.style.setProperty("--es-streifen", x.def.streifen);
    if (x.def.zf) k.style.setProperty("--es-zf", x.def.zf);
    const kopf = el("div", "k-kopf");
    kopf.appendChild(nameEl(x.def.name));
    const sb = this._sinnbild(x.def.bild);
    if (sb) kopf.appendChild(sb);
    const zahl = el("div", "k-zahl");
    const z = el("span", "z", "\u2013");
    zahl.appendChild(z);
    const wasE = x.def.was ? el("span", "was", x.def.was) : null;
    if (wasE) zahl.appendChild(wasE);
    const wort = el("div", "k-wort", "\u00a0");
    let pegel = null;
    if (x.def.pegel) { pegel = el("div", "k-pegel"); pegel.setAttribute("data-rolle", "pegel"); pegel.appendChild(el("i")); }   // ZUSATZ_PEGEL_V1
    const unter = klein ? [] : [el("div", "k-unter", "\u00a0"), el("div", "k-unter", "\u00a0"), el("div", "k-unter", "\u00a0")];
    const alter = el("div", "k-alter", "\u00a0");
    k.appendChild(streifen);
    k.appendChild(kopf);
    k.appendChild(zahl);
    if (pegel) k.appendChild(pegel);
    k.appendChild(wort);
    for (const u of unter) k.appendChild(u);
    k.appendChild(alter);
    x.el = { streifen: streifen, z: z, wasE: wasE, wort: wort, unter: unter, alter: alter, pegel: pegel };
    if (x.ding.platz === "auto") { const l = el("div", "au-liste"); l.setAttribute("data-rolle", "autos"); k.appendChild(l); x.autos = { ort: l, sig: "", name: kopf.querySelector(".k-name") }; }   // SEITE_KOMPAKT_V1
    if (!klein && (x.teilVon ? x.ding.flaechen.length > 1 : this._pvZeigen(x.ding))) { const l = el("div", "k-flaechen"); l.setAttribute("data-rolle", "flaechen"); k.appendChild(l); x.flaechen = { ort: l, sig: "" }; }   // PV_FLAECHEN_ZEIGEN_V1
    if (x.teilVon) k.appendChild(this._pvKnopf("zur PV", x.def.name + " wieder in die Kachel " + x.teilVon.def.name, () => this._pvZurueck(x)));   // PV_EINE_KACHEL_V1
    if (x.ding._eigen && this._schalterDa(x.ding._eigen)) { x.schalter = this._schalterBauen(x.ding._eigen); k.appendChild(x.schalter.b); }   // KACHEL_SCHALTER_V1
    x.tonAlt = "";
    this._antippbar(k, x);
    return k;
  }
  _pvKnopf(wort, sagt, tut) {
    const b = el("button", "k-trennen", wort);
    b.type = "button";
    b.title = sagt;
    b.setAttribute("aria-label", sagt);
    b.addEventListener("pointerdown", (ev) => ev.stopPropagation());   // kein Zug von der Taste aus
    b.addEventListener("click", (ev) => this._sicher(() => { ev.stopPropagation(); tut(); }));
    return b;
  }
  // WW_OBEN_V1: die Fuehler, die der Standort hat; ein Ersatz-Fuehler (dritter Eintrag = das Feld, fuer das er steht) nur, wenn es fehlt
  _fuehlerPaare(x) {
    if (!x || !x.ding) return [];
    const hat = (f) => !!(x.ding.rollen[f] && this._ids(x.ding.rollen[f]).length);
    return (x.def.fuehler || []).filter((p) => hat(p[0]) && !(p[2] && hat(p[2])));
  }
  // Speicherbild: oben der Temperaturverlauf mit den Fuehlern, unten Zahl + Wort + Alter
  _tankBauen(x) {
    const k = el("div", "kachel tank");
    k.appendChild(el("div", "t-kopf", x.def.name));
    const koerper = el("div", "t-koerper");
    const fuehler = [];
    for (const paar of this._fuehlerPaare(x)) {   // WW_OBEN_V1
      const p = el("div", "t-fuehler");
      p.setAttribute("data-fuehler", paar[0]);
      const w = el("span", "f-w", "\u2013");
      p.appendChild(w);
      p.appendChild(el("span", "f-n", paar[1]));
      koerper.appendChild(p);
      fuehler.push({ feld: paar[0], w: w });
    }
    const fuss = el("div", "t-fuss");
    const zahl = el("div", "k-zahl");
    const z = el("span", "z", "\u2013");
    zahl.appendChild(z);
    const was = x.def.was ? el("span", "was", x.def.was) : null;
    if (was) zahl.appendChild(was);
    const wort = el("div", "k-wort", "\u00a0");
    const alter = el("div", "k-alter", "\u00a0");
    fuss.appendChild(zahl);
    fuss.appendChild(wort);
    fuss.appendChild(alter);
    k.appendChild(koerper);
    k.appendChild(fuss);
    x.el = { z: z, was: was, wort: wort, unter: [], alter: alter, koerper: koerper, fuehler: fuehler };
    x.tonAlt = "";
    x.verlaufAlt = "";
    this._antippbar(k, x);
    return k;
  }
  _chipBauen(x) {
    const c = el("div", "chip");
    const n = el("span", "c-name", x.def.name);
    const w = el("span", "c-wert", "\u2013");
    const a = el("span", "c-alter", "\u00a0");
    c.appendChild(n);
    c.appendChild(w);
    c.appendChild(a);
    x.el = { z: w, alter: a };
    this._antippbar(c, x);
    return c;
  }
  _kpiAlle() { return Array.from(this._kpiHaus.values()).map((q) => q.k); }
  // KENNZAHLEN_V1
  _hausKpis() {
    if (!this._kopfZiel || !this._modell || !this._kpiOrt || this._zug) return;   // im Zug nichts wegnehmen, der naechste Takt holt es nach
    const K = this._kennz || {};
    const hat = (platz) => this._modell.ansichten.some((x) => x.ding && x.ding.platz === platz);
    const s = this._planEid && this._hass && this._hass.states && this._hass.states[this._planEid];
    const P = planKennzahlen((s && s.attributes) || null);
    const da = { holz: hat("holzkessel") ? P.holz : null, akku: hat("hausakku") ? P.akku : null, autark: K.ohneAkku && hat("hausakku") ? null : K.autark, geld: K.geld };
    let neu = false;
    for (const [id, was, platz] of KPI_HAUS) {
      const d = da[was], q = this._kpiHaus.get(id), sig = d ? JSON.stringify([d.titel, d.wert, d.unter, d.art]) : "";
      if (!d && !q || q && q.sig === sig) continue;
      let k = q && q.k;
      if (!d) { k.remove(); this._kpiHaus.delete(id); neu = true; continue; }
      if (!k) {
        k = el("div", "kachel kpi auf");
        k.setAttribute("data-ding", id);
        k.setAttribute("tabindex", "0");
        k.setAttribute("role", "button");
        k.append(el("div", "e-name"), el("div", "e-gross"), el("div", "e-unter"));
        this._ziehbar(id, k);
        const auf = () => {
          if (this._bearbeiten) return;
          const x = platz && this._modell.ansichten.find((y) => y.ding && y.ding.platz === platz);
          this._sicher(() => { if (x) this._dialog(x); else if (!platz && this._kennz && this._kennz.geldAuf) this._kennz.geldAuf(); });
        };
        k.addEventListener("click", auf);
        k.addEventListener("keydown", (ev) => { if (!this._bearbeiten && ev.target === k && (ev.key === "Enter" || ev.key === " ")) { ev.preventDefault(); auf(); } });
        const danach = KPI_HAUS.slice(KPI_HAUS.findIndex((y) => y[0] === id) + 1).map((y) => this._kpiHaus.get(y[0])).find((y) => y);
        this._kpiOrt.insertBefore(k, danach ? danach.k : null);
        this._kpiReiheHalten();
      }
      const hoch = q ? k.offsetHeight : -1, [t, g, u] = k.children;
      this._kpiHaus.set(id, { k: k, sig: sig });
      t.textContent = d.titel; g.textContent = d.wert; u.textContent = d.unter || "";
      g.className = "e-gross" + (d.art === "gut" || d.art === "schlecht" ? " " + d.art : "");
      if (this._bild.classList.contains("frei") || k.offsetHeight !== hoch) neu = true;   // frei ist die Hoehe fest gesetzt
    }
    if (neu && !this._stellRaf) this._stellRaf = requestAnimationFrame(() => { this._stellRaf = 0; this._sicher(() => { if (!this._zug) this._anordnungAnwenden(); else this._nachZug = true; }); });
  }
  // kommt eine Kennzahl erst im Anordnen dazu, ist die Reihe inzwischen vielleicht auseinandergerueckt: standen alle nebeneinander und hat sie niemand verschoben, stehen sie es wieder
  _kpiReiheHalten() {
    const K = this._bearbeiten ? this._aktiv() : null, A = K && this._anordnung && this._anordnung[this._art] ? this._anordnung[this._art].kacheln : null;
    const L = A ? KPI_HAUS.map((q) => q[0]).filter((i) => K[i] && A[i]) : [];
    if (L.length < 2 || L.some((i) => Math.abs(A[i][1] - A[L[0]][1]) > 8 || Math.abs(K[i][0] - A[i][0]) > 0.005)) return;
    const y = Math.max(...L.map((i) => K[i][1]));
    for (const i of L) K[i][1] = y;
  }
  // Hausverbrauch: Zahl aus der Ableitung des Standorts, darunter die gemessenen Geraete, die gerade laufen
  _hausBauen(x) {
    const k = el("div", "kachel haus");
    k.style.setProperty("--es-streifen", x.def.streifen);
    k.style.setProperty("--es-zf", x.def.zf);
    const kopf = el("div", "k-kopf");
    kopf.appendChild(nameEl(x.def.name));
    const sb = this._sinnbild(x.def.bild);
    if (sb) kopf.appendChild(sb);
    const zahl = el("div", "k-zahl");
    const z = el("span", "z", "\u2013");
    zahl.appendChild(z);
    const was = el("span", "was", "");
    zahl.appendChild(was);
    const wort = el("div", "k-wort", "\u00a0");
    const zeilen = [];
    for (let i = 0; i < 3; i++) {
      const g = el("div", "g-zeile");
      const n = el("span", "g-name", "\u00a0"), w = el("span", "g-wert", "");
      g.appendChild(n);
      g.appendChild(w);
      zeilen.push({ g: g, n: n, w: w });
    }
    const alter = el("div", "k-alter", "\u00a0");
    k.appendChild(el("div", "streifen"));
    k.appendChild(kopf);
    k.appendChild(zahl);
    k.appendChild(wort);
    for (const g of zeilen) k.appendChild(g.g);
    k.appendChild(alter);
    x.el = { z: z, was: was, wort: wort, zeilen: zeilen, alter: alter };
    this._antippbar(k, x);
    return k;
  }

  // ---- Ausrichtung (beide lesen dieselbe Tabelle) ----
  _ausrichten(art) {
    if (!this._modell || art === this._art) return;
    this._art = art;
    this._bild.classList.remove(art === "hoch" ? "quer" : "hoch");   // nur die Ausrichtung tauschen: frei und bearbeiten bleiben (Zweitpruefer e2212a)
    this._bild.classList.add(art);
    const tab = this._modell.tab;
    for (const x of this._modell.ansichten) {
      const p = tab[x.id];
      if (!p || !x.knoten) continue;
      if (p.bereich !== "strom") continue;
      if (art === "hoch") {
        x.knoten.style.gridRow = String(p.folge + 1);   // HOCH_RASTER_V1: eine Spalte rechts der Schiene, wie das alte Handy-Bild
        x.knoten.style.gridColumn = "2";
      } else {
        x.knoten.style.gridRow = "";
        x.knoten.style.gridColumn = String(p.folge + 1);
      }
    }
    if (this._zug) this._zugLoesen(true);
    this._anordnungAnwenden();
    this._werkzeugZeichnen("");
  }
  _groesse(eintraege) {
    if (!this._modell) return;
    const e = eintraege[eintraege.length - 1];
    const b = e && e.contentRect ? e.contentRect.width : 0;
    const artVor = this._art;
    if (b > 0) this._ausrichten(b < (this._querAb || HOCH_UNTER_PX) ? "hoch" : "quer");
    const W = this._bild ? this._bild.clientWidth : 0;
    if (this._art === artVor && W && W !== this._breiteAlt && this._aktiv()) this._anordnungAnwenden();   // x und Breite gehen mit der Breite
    this._planeWege();
  }

  // ---- Anordnung (ANORDNUNG_V1) ----
  // alles, was sich ziehen laesst: die Ansichten mit Knoten und die Schiene
  _stuecke() {
    const out = [];
    for (const x of this._modell.ansichten) if (x.knoten && !x.inGruppe && !x.ruht) out.push({ id: x.id, k: x.knoten });
    for (const g of this._gruppen) out.push({ id: g.rid, k: g.x.knoten });   // GRUPPE_V1: die Gruppe steht am Rechteck ihres ersten Teils
    if (this._leiste) out.push({ id: "hausnetz", k: this._leiste });
    if (this._kpiOrt) for (const k of this._kpiAlle()) if (!k.hidden) out.push({ id: k.getAttribute("data-ding"), k: k });   // KPI_STUECK_V1
    return out;
  }
  // die Rechtecke der Ausrichtung, die gerade gilt (im Bearbeiten-Modus der Entwurf), sonst null = Raster
  _aktiv() {
    const q = this._bearbeiten ? this._entwurf : this._anordnung;
    return q && q[this._art] && q[this._art].kacheln ? q[this._art].kacheln : null;
  }
  // KENNZAHLEN_V1: eine neue Kennzahl kommt in die Reihe der Kennzahlen, die dafuer gleich breit neu geteilt wird -- nur, wenn es eine Reihe gibt (mindestens drei
  // nebeneinander) und jede danach noch KPI_MIN_PX breit ist. Nur Anzeige; gespeichert wird erst im Anordnen.
  _kpiEinreihen(K, W) {
    const neu = Array.from(this._kpiHaus.keys()).filter((i) => !K[i]), da = this._stuecke().map((s) => s.id).filter((i) => K[i] && /^#kpi/.test(i));
    if (!neu.length || da.length < 3) return {};
    const L = da.sort((a, b) => K[a][0] - K[b][0]).concat(neu), y = K[L[0]][1], l = K[L[0]][0], e = K[da[da.length - 1]], b = (e[0] + e[2] - l - (L.length - 1) * GESTALT.abstand_px / W) / L.length;
    const h = Math.max(...da.map((i) => K[i][3])), fremd = this._stuecke().some((s) => !L.includes(s.id) && K[s.id] && K[s.id][1] < y + h && K[s.id][1] + K[s.id][3] > y && K[s.id][0] < e[0] + e[2] && K[s.id][0] + K[s.id][2] > l);   // steht etwas anderes in der Reihe, bleibt sie, wie sie ist
    if (fremd || b * W < KPI_MIN_PX || da.some((i) => Math.abs(K[i][1] - y) > 8)) return {};
    const out = {};
    L.forEach((i, n) => { out[i] = [l + n * (b + GESTALT.abstand_px / W), y, b, h]; });
    return out;
  }
  _anordnungAnwenden() {
    if (!this._modell || !this._bild || !this._art) return;
    this._gruppenAnwenden();
    this._pvTeileAnwenden();
    const K = this._aktiv();
    const W = this._bild.clientWidth;
    if (!K || !W) {
      if (!K) {   // Raster: immer alle Inline-Masse weg (auch wenn frei schon fehlt)
        this._bild.classList.remove("frei");
        for (const s of this._stuecke()) for (const p of ["left", "top", "width", "height"]) s.k.style.removeProperty(p);
        this._bild.style.removeProperty("height");
      }
      this._breiteAlt = 0;
      this._planeWege();
      return;
    }
    if (!this._bild.classList.contains("frei")) this._bild.classList.add("frei");
    let unten = 0;
    const fehlen = [], dazu = this._zug ? {} : this._kpiEinreihen(K, W);
    if (this._bearbeiten) Object.assign(K, dazu);   // KENNZAHLEN_V1: der Entwurf ist das Gezeigte, auch wenn eine Kachel erst jetzt dazukommt
    for (const s of this._stuecke()) {
      const r = dazu[s.id] || K[s.id];
      if (!r) { fehlen.push(s); continue; }
      this._rechteck(s.k, Math.round(r[0] * W), r[1], Math.round(r[2] * W), r[3]);
      unten = Math.max(unten, r[1] + r[3]);
    }
    // neue Dinge (nicht in der Anordnung): unten nebeneinander
    let x = 0, zeile = unten + 24, zh = 0;
    const bw = Math.round(W * (this._art === "hoch" ? 0.48 : 0.18));
    for (const s of fehlen) {
      const h = s.id === "hausnetz" ? 12 : 148;
      if (x > 0 && x + bw > W) { x = 0; zeile += zh + 16; zh = 0; }
      this._rechteck(s.k, x, zeile, bw, h);
      x += bw + 16;
      zh = Math.max(zh, h);
      unten = Math.max(unten, zeile + h);
    }
    this._bild.style.height = Math.ceil(unten + 16) + "px";
    // KOMPAKT_V1 ; BEARBEITEN_GERAFFT_V1: im Anordnen ebenso (beim Start, nach Breiten- oder Ausrichtungswechsel,
    // bei neuen Zeilen) -- der Entwurf ist dann das Gezeigte; nie waehrend eines Zugs (Zweitpruefer e2712e)
    if (!this._bearbeiten) this._raffen();
    else if (!this._zug && this._raffen(true) && this._entwurf && this._entwurf[this._art]) {
      this._zusammenruecken();   // ZUSAMMENRUECKEN_V1: schon beim Start dicht, nicht erst beim ersten Griff (Zweitpruefer e2712e)
      this._entwurf[this._art] = this._entwurfMessen();
    }
    this._breiteAlt = W;
    this._planeWege();
  }
  // ---- GRUPPE_V1 ----
  // Art des Katalogs, unter der sich eine Kachel mit anderen zusammenlegen laesst ("" = gar nicht)
  _gruppenArt(x) {
    if (!x || x.art !== "kachel" || x.def.form || !x.ding || x.teilVon || !GRUPPE_ART[x.ding.art]) return "";
    if (x.ding.art === "quelle" && x.zweiwege) return "";   // Bezug und Einspeisung summieren sich nicht mit einer Erzeugung
    return x.ding.art;
  }
  _gruppenListe() {
    const q = this._bearbeiten ? this._entwurf : this._anordnung;
    const f = q && q[this._art];
    return f && f.kacheln && Array.isArray(f.gruppen) ? f.gruppen : [];
  }
  // die Gruppen der Ausrichtung, die gerade gilt, aufbauen (nur wenn sie sich geaendert haben); die Teile stehen solange verborgen
  _gruppenAnwenden() {
    const soll = [];
    const vergeben = new Set();
    for (const liste of this._gruppenListe()) {
      const gl = [];
      for (const id of liste) { const x = this._ansicht(id); if (x && !vergeben.has(id) && this._gruppenArt(x) && gl.indexOf(x) < 0) gl.push(x); }
      const art = gl.length ? this._gruppenArt(gl[0]) : "";
      const passt = gl.filter((x) => this._gruppenArt(x) === art);
      if (passt.length < 2) continue;   // eine Gruppe mit einem Ding ist keine
      for (const x of passt) vergeben.add(x.id);
      soll.push(passt);
    }
    const sig = soll.map((g) => g.map((x) => x.id).join(",")).join("|");
    if (sig === this._gruppenSig) return;
    for (const g of this._gruppen) {
      for (const m of g.glieder) if (m.flaechen) m.knoten.appendChild(m.flaechen.ort);   // GRUPPE_ALLES_V1: zurueck auf die eigene Kachel
      g.x.knoten.remove();
      if (g.kante) { g.kante.rohr.remove(); g.kante.fluss.remove(); }
      if (this._dlgStand && this._dlgStand.x === g.x) this._dialogZu();
    }
    this._kanten = this._kanten.filter((k) => !k.gruppe);
    for (const k of this._kanten) if (k.inGruppe) { k.inGruppe = false; k.fluss.removeAttribute("data-in-gruppe"); }
    for (const x of this._modell.ansichten) if (x.inGruppe) { x.inGruppe = null; x.knoten.style.removeProperty("display"); }
    this._gruppen = soll.map((gl) => this._gruppeBauen(gl));
    this._gruppenSig = sig;
    for (const g of this._gruppen) this._zeichneAnsicht(g.x);
    this._fluesse(null);
  }
  _gruppeBauen(gl) {
    const art = this._gruppenArt(gl[0]);
    const id = "@" + gl[0].id;
    const def = { name: this._nameVon(gruppenKennung(gl.map((m) => m.id))) || gl.map((m) => m.def.name).join(" + "), streifen: gl[0].def.streifen, zf: gl[0].def.zf, bild: gl[0].def.bild, kurve: [] };
    const x = { id: id, art: "gruppe", gruppenArt: art, glieder: gl, def: def, ding: null };
    const g = { x: x, rid: gl[0].id, glieder: gl, art: art, kante: null };
    const k = el("div", "kachel gruppe");
    if (def.streifen && def.streifen !== "temp") k.style.setProperty("--es-streifen", def.streifen);
    if (def.zf) k.style.setProperty("--es-zf", def.zf);
    k.setAttribute("data-gruppe", gl.map((m) => m.id).join(","));
    const streifen = el("div", "streifen");
    const kopf = el("div", "k-kopf");
    kopf.appendChild(nameEl(def.name));
    const sb = this._sinnbild(def.bild);
    if (sb) kopf.appendChild(sb);
    const zahl = el("div", "k-zahl");
    const z = el("span", "z", "\u2013"), was = el("span", "was", "");
    zahl.appendChild(z);
    zahl.appendChild(was);
    const wort = el("div", "k-wort", "\u00a0");
    const liste = el("div", "au-liste");   // GRUPPE_ALLES_V1: je Teil dieselben Angaben wie auf seiner eigenen Kachel
    liste.setAttribute("data-rolle", "teile");
    const teile = gl.map((m) => {
      const o = el("div", "au-teil"), z = el("div");
      o.setAttribute("data-teil", m.id);
      o.appendChild(z);
      if (m.flaechen) o.appendChild(m.flaechen.ort);   // die Flaechen ziehen mit um, gezeichnet werden sie weiter von ihrer Kachel
      liste.appendChild(o);
      return { m: m, ort: z, sig: "" };
    });
    const tr = el("button", "k-trennen", "trennen");
    tr.type = "button";
    tr.setAttribute("data-rolle", "gruppe-trennen");
    tr.addEventListener("pointerdown", (ev) => ev.stopPropagation());   // kein Zug von der Taste aus
    tr.addEventListener("click", (ev) => this._sicher(() => { ev.stopPropagation(); this._trennen(g); }));
    k.appendChild(streifen);
    k.appendChild(kopf);
    k.appendChild(zahl);
    k.appendChild(wort);
    k.appendChild(liste);
    k.appendChild(tr);
    x.el = { streifen: streifen, z: z, was: was, wort: wort };
    x.teile = teile;
    x.tonAlt = "";
    x.knoten = k;
    this._antippbar(k, x);
    gl[0].knoten.parentNode.insertBefore(k, gl[0].knoten);
    for (const m of gl) { m.inGruppe = g; m.knoten.style.display = "none"; }
    // die Stiche der Teile laufen als ein Strang von der Gruppe zur Schiene; jede Kante eines Teils ist solange verborgen
    const ids = new Set(gl.map((m) => m.id));
    const stiche = [];
    for (const kt of this._kanten) {
      if (kt.gruppe || !(ids.has(kt.von) || ids.has(kt.nach))) continue;
      kt.inGruppe = true;
      kt.anSchiene = null;
      kt.fluss.setAttribute("data-in-gruppe", id);
      if (kt.seite === "strom" && (kt.von === "hausnetz" || kt.nach === "hausnetz")) stiche.push(kt);
    }
    if (stiche.length) {
      const vor = this._schGruppe && this._schGruppe.parentNode === this._svg ? this._schGruppe : null;
      const rohr = svgEl("path", { "class": "rohr" }), fl = svgEl("path", { "class": "fluss aus", "data-kante": id + ">hausnetz" });
      this._rohrEbene.appendChild(rohr);
      this._svg.insertBefore(fl, vor);
      g.kante = { von: id, nach: "hausnetz", seite: "strom", feld: null, beide: stiche.some((t) => t.beide), gruppe: g, teile: stiche,
        rohr: rohr, fluss: fl, cls: "fluss aus" };
      this._kanten.push(g.kante);
    }
    return g;
  }
  // was laesst sich mit diesem Stueck zusammenlegen: {ids, art, rid} oder null (Marke, Speicherbild, Schiene, Netz, Art ohne Summe)
  _stueckInfo(k) {
    const t = this._modell.ansichten.find((x) => x.teilVon && x.knoten === k);   // PV_EINE_KACHEL_V1: geht nur zurueck in seine PV-Kachel
    if (t) return { ids: [t.id], art: "quelle", rid: t.id, teil: t };
    for (const g of this._gruppen) if (g.x.knoten === k) return { ids: g.glieder.map((m) => m.id), art: g.art, rid: g.rid };
    for (const x of this._modell.ansichten) if (x.knoten === k && !x.inGruppe) { const a = this._gruppenArt(x); return a ? { ids: [x.id], art: a, rid: x.id } : null; }
    return null;
  }
  // Zeiger mitten auf einem Stueck derselben Art -> dessen Info, sonst null
  _gruppenZiel(z, cx, cy) {
    if (!z || !z.info || !isFinite(cx) || !isFinite(cy)) return null;
    for (const s of this._stuecke()) {
      if (s.k === z.k) continue;
      const info = this._stueckInfo(s.k);
      if (!info || info.art !== z.info.art) continue;
      const teil = info.teil || z.info.teil;
      if (teil && !(info.teil ? z.info : info).ids.includes(teil.teilVon.id)) continue;
      const r = s.k.getBoundingClientRect();
      const ix = r.width * GRUPPE_INNEN, iy = r.height * GRUPPE_INNEN;
      if (cx > r.left + ix && cx < r.right - ix && cy > r.top + iy && cy < r.bottom - iy) return Object.assign({ k: s.k }, info);
    }
    return null;
  }
  _zusammenlegen(ziel, quelle) {
    if (!this._bearbeiten || !ziel || !quelle || ziel.art !== quelle.art) return;
    if (ziel.teil || quelle.teil) { this._pvZurueck(ziel.teil || quelle.teil); return; }
    const ids = ziel.ids.concat(quelle.ids.filter((i) => ziel.ids.indexOf(i) < 0));
    const gruppen = this._gruppen.map((g) => g.glieder.map((m) => m.id)).filter((g) => !g.some((i) => ids.indexOf(i) >= 0));
    gruppen.push(ids);
    const vor = this._lage(), K = this._messen(), beide = this._art === "quer" ? nebenVereint(K, ziel.rid, quelle.rid) : null;
    if (beide) K[ids[0]] = beide;   // GRUPPE_ALLES_V1: standen beide nebeneinander, bekommt die gemeinsame Kachel den Platz beider
    this._entwurf[this._art] = { kacheln: K, gruppen: gruppen };
    this._anordnungAnwenden();
    const g = this._gruppen.find((h) => h.rid === ids[0]);
    this._aufruecken(vor, null);   // AUFRUECKEN_V1: der Platz des anderen Teils ist frei
    this._entwurfNachziehen(g ? "Zusammengelegt: " + g.x.def.name + " \u2013 \u201etrennen\u201c auf der Kachel l\u00f6st sie wieder" : "");
  }
  // eine Gruppe loesen: das erste Teil an ihrem Platz, die anderen darunter; was dort steht, rueckt nach
  _trennen(g) {
    if (!this._bearbeiten || this._speichertGerade || this._zug || this._gruppen.indexOf(g) < 0) return;
    const k = g.x.knoten;
    const l = parseFloat(k.style.left) || 0, t0 = parseFloat(k.style.top) || 0, w = k.offsetWidth, h = k.offsetHeight;
    const rest = this._gruppen.filter((x) => x !== g).map((x) => x.glieder.map((m) => m.id));
    const vor = this._lage(), kacheln = this._messen();
    this._entwurf[this._art] = rest.length ? { kacheln: kacheln, gruppen: rest } : { kacheln: kacheln };
    this._anordnungAnwenden();
    const ok = this._aufteilen(g.glieder.map((m) => m.knoten), l, t0, w, h, this._art === "hoch");   // AUFRUECKEN_V1: am Handy jedes Teil so hoch wie sein Inhalt
    this._aufruecken(vor, null);
    this._entwurfNachziehen(ok ? "Getrennt: " + g.x.def.name : "Getrennt \u2013 unten ist kein Platz mehr, die Teile stehen am Ende des Bildes");
  }
  // der Platz einer Kachel fuer mehrere: nebeneinander, wenn er breit genug ist, sonst untereinander
  _aufteilen(knoten, l, t0, w, h, knapp) {   // knapp: nur so hoch wie ihr Inhalt
    const liste = [];
    const n = knoten.length, je = (w - (n - 1) * NACHRUECK_PX) / n, neben = this._art === "quer" && je >= GESTALT.inhalt_min_breite_px;   // GRUPPE_ALLES_V1: breit genug, dann stehen die Teile wieder nebeneinander
    let t = t0;
    knoten.forEach((k, i) => {
      if (neben) {
        k.style.width = Math.round(je) + "px";
        k.style.height = "auto";
        liste.push({ k: k, l: l + i * (je + NACHRUECK_PX), t: t0, w: Math.round(je), h: k.offsetHeight });
        return;
      }
      k.style.width = Math.round(w) + "px";
      k.style.height = knapp ? "auto" : Math.round(h) + "px";
      const hk = knapp ? k.offsetHeight : h;
      liste.push({ k: k, l: l, t: t, w: w, h: hk });
      t = Math.ceil((t + hk + NACHRUECK_PX) / RASTER_PX) * RASTER_PX;
    });
    return this._platzieren(liste);
  }
  // PV_EINE_KACHEL_V1: ein Wechselrichter bekommt seine eigene Kachel, solange er einen Platz in der Anordnung dieser Ausrichtung hat
  _pvTeileAnwenden() {
    const K = this._aktiv() || {};
    let neu = false;
    for (const x of this._modell.ansichten) {
      const ruht = !Object.prototype.hasOwnProperty.call(K, x.id);
      if (!x.teilVon || x.ruht === ruht) continue;
      x.ruht = ruht;
      if (ruht) x.knoten.style.display = "none"; else x.knoten.style.removeProperty("display");
      if (ruht && this._dlgStand && this._dlgStand.x === x) this._dialogZu();
      this._zeichneAnsicht(x);
      this._zeichneAnsicht(x.teilVon);
      neu = true;
    }
    if (neu) this._fluesse(null);
  }
  _pvHeraus(id) {
    const x = this._ansicht(id);
    if (!this._bearbeiten || this._speichertGerade || this._zug || !x || !x.ruht) return;
    const k = x.teilVon.inGruppe ? x.teilVon.inGruppe.x.knoten : x.teilVon.knoten, vor = this._lage(), K = this._messen();
    const l = parseFloat(k.style.left) || 0, t0 = parseFloat(k.style.top) || 0, w = k.offsetWidth, h = k.offsetHeight;
    K[id] = (K[x.teilVon.inGruppe ? x.teilVon.inGruppe.rid : x.teilVon.id] || [0, 0, 0.2, 120]).slice();
    this._entwurf[this._art] = Object.assign({}, this._entwurf[this._art], { kacheln: K });
    this._zug = {};   // die neue Kachel liegt noch auf der alten: erst aufteilen, dann raffen
    try { this._anordnungAnwenden(); } finally { this._zug = null; }
    const ok = this._aufteilen([k, x.knoten], l, t0, w, h, true);
    this._aufruecken(vor, null);
    this._entwurfNachziehen(ok ? "Eigene Kachel: " + x.def.name + " \u2013 auf die PV-Kachel gezogen geht sie wieder darin auf" : "Unten ist kein Platz mehr, die Kachel steht am Ende des Bildes");
  }
  _pvZurueck(x) {
    if (!this._bearbeiten || this._speichertGerade || this._zug) return;
    const vor = this._lage(), K = this._messen(), rid = x.teilVon.inGruppe ? x.teilVon.inGruppe.rid : x.teilVon.id, beide = this._art === "quer" ? nebenVereint(K, rid, x.id) : null;
    if (beide) K[rid] = beide;
    delete K[x.id];
    this._entwurf[this._art] = Object.assign({}, this._entwurf[this._art], { kacheln: K });
    this._anordnungAnwenden();
    this._aufruecken(vor, null);
    this._entwurfNachziehen(x.def.name + " steht wieder in der Kachel " + x.teilVon.def.name);
  }
  // NACHRUECKEN_V1: Stuecke an ihren Ort (im Bild gehalten); was sie beruehrt, rueckt nach unten. Eine Liste zaehlt als ein Block.
  _platzieren(liste, einzeln) {   // einzeln (DANEBEN_V1): jedes fuer sich statt als ein Block, unter dem kuerzeren bleibt Platz
    const W = this._bild.clientWidth;
    const neu = new Map();
    for (const e of liste) {
      const w = e.w !== undefined ? e.w : e.k.offsetWidth, h = e.h !== undefined ? e.h : e.k.offsetHeight;
      neu.set(e.k, { l: Math.max(0, Math.min(W - w, e.l)), t: Math.max(0, Math.min(20000 - h, e.t)), w: w, h: h });
    }
    const andere = this._stuecke().filter((s) => !neu.has(s.k));
    const R = andere.map((s) => ({ l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: s.k.offsetWidth, h: s.k.offsetHeight }));
    const reihen = this._packtAktiv() ? reihenBilden(R, andere.map((s) => s.id === "hausnetz")) : null;   // REIHEN_V1: Reihen ruecken gemeinsam
    const n0 = R.length;
    let bl = Infinity, bt = Infinity, br = -Infinity, bb = -Infinity;
    for (const q of neu.values()) { bl = Math.min(bl, q.l); bt = Math.min(bt, q.t); br = Math.max(br, q.l + q.w); bb = Math.max(bb, q.t + q.h); }
    if (einzeln) R.push(...neu.values()); else R.push({ l: bl, t: bt, w: br - bl, h: bb - bt });
    if (!nachruecken(R, R.map((_, i) => i).slice(n0), reihen)) return false;
    for (const [k, q] of neu) { k.style.left = Math.round(q.l) + "px"; k.style.top = Math.round(q.t) + "px"; }
    andere.forEach((s, i) => { const t = Math.round(R[i].t) + "px"; if (s.k.style.top !== t) s.k.style.top = t; });
    this._hoeheNachziehen();
    this._planeWege();
    return true;
  }
  // was "Speichern" fuer die Ausrichtung schickt: die Rechtecke, wie sie stehen, und die Gruppen, die gerade gelten
  _entwurfMessen() {
    const k = this._messen();
    const g = this._gruppen.map((x) => x.glieder.map((m) => m.id));
    return g.length ? { kacheln: k, gruppen: g } : { kacheln: k };
  }
  _rechteck(k, l, t, w, h) {
    k.style.left = Math.round(l) + "px";
    k.style.top = Math.round(t) + "px";
    k.style.width = Math.round(w) + "px";
    k.style.height = Math.round(h) + "px";
  }
  // Rechtecke wie sie gerade stehen (Raster oder frei) -> {id: [x, y, Breite, Hoehe]}
  _messen() {
    const b = this._bild.getBoundingClientRect();
    const W = this._bild.clientWidth || b.width || 1;
    const alt = this._aktiv() || {};
    const out = {};
    for (const s of this._stuecke()) {
      const r = s.k.getBoundingClientRect();
      if (!r.width || !r.height) { if (alt[s.id]) out[s.id] = alt[s.id]; continue; }   // gerade unsichtbar: der alte Wert bleibt
      const x = Math.min(1, Math.max(0, r4((r.left - b.left) / W)));
      const w = Math.max(0.0001, Math.min(r4(r.width / W), r4(1 - x)));
      out[s.id] = [x, Math.max(0, Math.round(r.top - b.top)), w, Math.max(4, Math.min(2000, Math.round(r.height)))];
    }
    // KPI_STUECK_V1: eine KPI, die (noch) kein Stueck ist (Texte noch nicht da oder gerade leer), behaelt ihren Platz (Zweitpruefer e2712f)
    for (const id of Object.keys(alt)) if (id.indexOf("#kpi") === 0 && !(id in out)) out[id] = alt[id];
    return out;
  }
  _hoeheNachziehen() {
    let unten = 0;
    for (const s of this._stuecke()) unten = Math.max(unten, (parseFloat(s.k.style.top) || 0) + s.k.offsetHeight);
    this._bild.style.height = Math.ceil(unten + 16) + "px";
  }
  // im Bearbeiten-Modus: steht die Ausrichtung im Raster, wird sie erst frei (gemessen wie sie steht)
  _freiSicher() {
    if (!this._entwurf[this._art]) { this._entwurf[this._art] = { kacheln: this._messen() }; this._anordnungAnwenden(); }
  }
  _istAdmin() {   // QUELLEN_V1
    const u = this._hass && this._hass.user;
    return !!(u && u.is_admin);
  }
  _darfAnordnen() {
    const u = this._hass && this._hass.user;
    return !!(u && u.is_admin && this._hass.callWS);
  }
  _werkzeugZeichnen(satz) {
    const w = this._werkzeug;
    if (!w || !this._modell) return;
    if (satz !== undefined) this._satz = satz;
    const knoepfe = this._bearbeiten ? [["speichern", "Speichern", true], ...(this._art === "hoch" && this._leiste && this._leiste.offsetHeight > this._leiste.offsetWidth ? [["luecken", "L\u00fccken schlie\u00dfen", false]] : []), ["automatisch", "Automatisch", false], ["standard", "Standard", false],
      ["abbrechen", "Abbrechen", false]]
      : this._darfAnordnen() && !this._kopfZiel ? [["anordnen", "Anordnen", false]] : [];
    const text = this._satz || (this._bearbeiten ? "Kacheln ziehen (oder antippen und Pfeiltasten), Doppelklick = Gr\u00f6\u00dfe an Inhalt \u00b7 " + (this._art === "hoch" ? "Hochformat" : "Querformat") +
      " \u00b7 gilt nach dem Speichern auf allen Ger\u00e4ten" : "");
    const sig = text + "|" + knoepfe.map((k) => k[0]).join(",");
    if (sig === this._werkzeugSig) return;
    this._werkzeugSig = sig;
    const kinder = [];
    if (text) { const s = el("span", "w-satz", text); s.setAttribute("data-rolle", "anordnung-satz"); kinder.push(s); }
    for (const k of knoepfe) {
      const b = el("button", k[2] ? "haupt" : null, k[1]);
      b.type = "button";
      b.setAttribute("data-rolle", "anordnung-" + k[0]);
      b.addEventListener("click", () => this._sicher(() => this._knopf(k[0])));
      kinder.push(b);
    }
    w.replaceChildren(...kinder);
  }
  _satzKurz(t) {   // ein Satz nach dem Speichern verschwindet von selbst
    this._werkzeugZeichnen(t);
    if (this._satzUhr) window.clearTimeout(this._satzUhr);
    this._satzUhr = window.setTimeout(() => this._sicher(() => { this._satzUhr = 0; if (!this._bearbeiten) this._werkzeugZeichnen(""); }), 8000);
  }
  _knopf(was) {
    if (was === "anordnen") {
      if (this._bearbeiten || !this._darfAnordnen()) return;
      this._dialogZu();
      this._entwurf = { version: ANORDNUNG_VERSION };
      for (const art of ["quer", "hoch"]) if (this._anordnung && this._anordnung[art]) this._entwurf[art] = JSON.parse(JSON.stringify(this._anordnung[art]));
      this._bearbeiten = true;
      this._bild.classList.add("bearbeiten");
      this._anordnungAnwenden();   // BEARBEITEN_GERAFFT_V1: rafft wie die Anzeige, der Entwurf ist das Gezeigte
      if (this._leiste) this._leiste.setAttribute("tabindex", "0");
      this._freiSicher();
      this._werkzeugZeichnen("");
    } else if (was === "abbrechen") {
      this._bearbeitenEnde("");
    } else if (was === "standard") {
      if (!this._bearbeiten || this._speichertGerade) return;
      if (this._zug) this._zugLoesen(true);   // ein halber Zug zaehlt nicht (sonst schiebt sein Ende das Raster; Zweitpruefer e2312a)
      this._entwurf[this._art] = null;
      this._anordnungAnwenden();
      this._werkzeugZeichnen("Standard f\u00fcr das " + (this._art === "hoch" ? "Hochformat" : "Querformat") + " \u2013 gilt nach dem Speichern auf allen Ger\u00e4ten");
    } else if (was === "speichern") {
      this._speichern();
    } else if (was === "luecken") {
      this._lueckenZu();
    } else if (was === "automatisch") {
      this._automatisch();
    }
  }
  // ---- AUTOMATISCH_V1 (Nutzer 27.11. 17:40: "groesse an inhalt ... eher automatisch optimieren ... thematisch und platztechnisch") ----
  // Knopf "Automatisch": das Bild thematisch neu (die Ordnung des Standards: Marken oben, Strom an der Schiene, Quellen links, Speicher Mitte,
  // Verbraucher rechts), jedes Stueck so gross wie sein Inhalt, alles dicht zusammengerueckt; Gruppen bleiben. Nur im Entwurf -- gilt erst nach
  // "Speichern", "Abbrechen" holt die alte Anordnung zurueck.
  _automatisch() {
    if (!this._bearbeiten || this._speichertGerade || this._zug) return;
    const alt = this._entwurf[this._art];
    const gruppen = alt && Array.isArray(alt.gruppen) ? alt.gruppen.map((g) => g.slice()) : [];
    this._entwurf[this._art] = null;
    this._anordnungAnwenden();   // die Ordnung des Standards (Raster)
    this._freiSicher();          // gemessen wie es steht -> frei
    if (gruppen.length) { this._entwurf[this._art].gruppen = gruppen; this._anordnungAnwenden(); }
    // Hochformat: das Raster steht schon so hoch wie der Inhalt in zwei Spalten an der senkrechten Schiene -- Breiten aendern wuerde es nur
    // verlaengern (gemessen 412 px: 1562 -> 1648 px); dort bleibt es beim Raster
    if (this._art === "hoch") { this._hoeheNachziehen(); this._planeWege(); this._anInhaltSatz(); return; }
    this._anInhalt(null, true);   // Groesse an Inhalt fuer alle, zusammenruecken
  }
  _anInhaltSatz() {
    this._entwurfNachziehen("Automatisch angeordnet \u2013 nach Themen, jede Kachel so gro\u00df wie ihr Inhalt; gilt erst nach dem Speichern, \u201eAbbrechen\u201c holt die alte zur\u00fcck");
  }
  // ---- GROESSE_AN_INHALT_V1 ----
  // Groesse, die ein Stueck fuer seinen Inhalt braucht. Breite: so breit wie jetzt, aber nie breiter als der Inhalt in einer Zeile je Angabe
  // (max-content: "riesig") und nie so schmal, dass eine einzelne Angabe umbricht (min-content ohne Umbruch in den Angaben: "zu klein");
  // dazu zwischen der schmalsten alten Kachel und der Bildbreite, aufs Raster gerundet. Hoehe = Inhalt bei dieser Breite; der Tank
  // (Puffer, Warmwasser) nie kleiner als der alte Puffer.
  // Passt die Breite schon (zwischen beiden Grenzen), bleibt sie genau; sonst die naechste Grenze, aufs Raster gerundet. platz = hoechste Breite
  // bis zum waagrechten Nachbarn bzw. Bildrand (die Kachel waechst nie in einen Nachbarn und verschiebt sich nie seitlich).
  _inhaltMass(k, platz) {
    const alt = [k.style.width, k.style.height];
    const tank = k.classList.contains("tank"), chip = k.classList.contains("chip");
    const jetzt = Math.round(k.getBoundingClientRect().width);
    try {
      k.style.height = "auto";
      k.classList.add("messen");   // ohne Containment des Kopfs (SINNBILD_KASTEN_V1) und ohne Umbruch in den Angaben; max-content bleibt gleich
      k.style.width = "max-content";
      const hi = Math.ceil(k.getBoundingClientRect().width);
      k.classList.add("schmal");
      k.style.width = "min-content";
      const lo = Math.ceil(k.getBoundingClientRect().width);
      k.classList.remove("messen", "schmal");
      const min = chip ? 40 : tank ? this._tankMin() : GESTALT.inhalt_min_breite_px;
      let w = jetzt;
      if (jetzt > Math.max(hi, lo, min) + 1) w = Math.ceil(Math.max(hi, lo, min) / RASTER_PX) * RASTER_PX;   // "riesig"
      else if (jetzt < Math.max(lo, min) - 1) w = Math.ceil(Math.max(lo, min) / RASTER_PX) * RASTER_PX;      // "zu klein"
      w = Math.max(1, Math.min(w, Math.floor(platz)));
      k.style.width = w + "px";
      let h = Math.ceil(k.getBoundingClientRect().height);
      if (tank) h = Math.max(h, GESTALT.tank_min_hoehe_px);
      return { w: w, h: Math.max(chip ? 12 : RAFF_MIN_PX, h) };
    } finally {
      k.classList.remove("messen", "schmal");
      k.style.width = alt[0];
      k.style.height = alt[1];
    }
  }
  // ein Stueck (k) oder alle (null) an ihren Inhalt anpassen; was darunter steht und nun zu nah kommt, rueckt nach (Reihenfolge bleibt)
  _anInhalt(nur, auto) {
    if (!this._bearbeiten || this._speichertGerade || this._zug) return;
    this._freiSicher();
    const vor = nur ? this._lage() : null;   // AUFRUECKEN_V1
    const W = this._bild.clientWidth || 1;
    const st = this._stuecke();
    const R = st.map((s) => ({ l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: s.k.offsetWidth, h: s.k.offsetHeight }));
    // die Schiene ist kein Inhalt; senkrecht (Hochformat) steht sie fest, waagrecht rueckt sie wie jedes Stueck nach unten
    const fest = st.map((s, i) => s.id === "hausnetz" && R[i].h > R[i].w);
    const reihen0 = !fest.some(Boolean) && this._packtAktiv() ? reihenBilden(R.map((r) => Object.assign({}, r)), st.map((s) => s.id === "hausnetz")) : null;   // REIHEN_V1
    const neu = [], geaendert = new Set();
    st.forEach((s, i) => {
      if (s.id === "hausnetz" || (nur && s.k !== nur)) return;
      const r = R[i];
      let platz = W - r.l;   // bis zum naechsten Stueck rechts daneben (senkrecht ueberlappend), dessen Abstand bleibt, hoechstens 16 px
      R.forEach((q, j) => {
        if (j === i || q.l < r.l + r.w - 1 || q.t >= r.t + r.h || r.t >= q.t + q.h) return;
        platz = Math.min(platz, q.l - r.l - Math.min(Math.max(0, q.l - r.l - r.w), GESTALT.abstand_px));
      });
      const m = this._inhaltMass(s.k, Math.max(r.w, platz));
      if (Math.abs(m.w - r.w) > 1 || Math.abs(m.h - r.h) > 1) { neu.push(s.id); geaendert.add(i); }
      r.w = m.w; r.h = m.h;
    });
    if (!inhaltNachruecken(R, geaendert, fest)) { this._werkzeugZeichnen("Gr\u00f6\u00dfe an Inhalt: kein Platz"); return; }
    if (reihen0 && !reihenAngleichen(R, reihen0)) { this._werkzeugZeichnen("Gr\u00f6\u00dfe an Inhalt: kein Platz"); return; }   // REIHEN_V1
    // KOMPAKT_PACKEN_V1 (Nutzer 27.11. 11:52 "kompakt ohne sinnlose Freiraeume"): der Knopf (alle Stuecke) rueckt danach alles nach oben
    // zusammen -- Luecken schliessen sich, die Reihenfolge von oben nach unten bleibt; nicht beim Doppelklick und nicht mit senkrechter Schiene
    let gepackt = 0;
    if (!nur && !fest.some(Boolean)) {
      const t1 = R.map((r) => r.t);
      if (!inhaltPacken(R, st.map((s) => s.id === "hausnetz"))) { this._werkzeugZeichnen("Gr\u00f6\u00dfe an Inhalt: kein Platz"); return; }
      gepackt = R.filter((r, i) => Math.abs(r.t - t1[i]) > 1).length;
    }
    st.forEach((s, i) => this._rechteck(s.k, R[i].l, R[i].t, R[i].w, R[i].h));
    this._hoeheNachziehen();
    this._planeWege();
    this._aufruecken(vor, null);
    if (auto) { this._anInhaltSatz(); return; }
    this._entwurfNachziehen(neu.length || gepackt ? "Gr\u00f6\u00dfe an Inhalt: " + neu.length + (neu.length === 1 ? " St\u00fcck" : " St\u00fccke") +
      " angepasst" + (gepackt ? ", " + gepackt + " zusammenger\u00fcckt" : "") + " \u2013 gilt erst nach dem Speichern" : "Gr\u00f6\u00dfe an Inhalt: alles passt schon");
  }
  _bearbeitenEnde(satz) {
    if (this._zug) this._zugLoesen(true);
    this._bearbeiten = false;
    this._entwurf = null;
    this._bild.classList.remove("bearbeiten");
    if (this._leiste) this._leiste.removeAttribute("tabindex");
    this._anordnungAnwenden();
    if (satz) this._satzKurz(satz); else this._werkzeugZeichnen("");
  }
  _speichern() {
    if (!this._bearbeiten || this._speichertGerade) return;
    if (this._zug) this._zugLoesen(true);   // ein halber Zug zaehlt nicht
    if (this._entwurf[this._art]) this._entwurf[this._art] = this._entwurfMessen();
    const d = { version: ANORDNUNG_VERSION };
    for (const art of ["quer", "hoch"]) if (this._entwurf[art]) d[art] = this._entwurf[art];
    const g = anordnungPruefen(d);
    if (g) { this._werkzeugZeichnen("Nicht gespeichert: " + g); return; }
    if (!this._darfAnordnen()) { this._werkzeugZeichnen("Nicht gespeichert. Das darf nur ein Administrator \u00e4ndern."); return; }
    this._speichertGerade = true;
    this._werkzeugZeichnen("speichert \u2026");
    this._hass.callWS({ type: SPEICHERN_TYP, anordnung: d }).then((r) => this._sicher(() => {
      this._speichertGerade = false;
      if (!r || !r.ok) { this._werkzeugZeichnen("Nicht gespeichert: " + ((r && r.grund) || KEINE_ANTWORT)); return; }
      this._anordnung = this._anordnungRoh = Object.assign({}, d, { um: r.um });
      this._anordnungGrund = "";
      this._bearbeitenEnde("Gespeichert \u2013 gilt auf allen Ger\u00e4ten");
    }), (e) => this._sicher(() => {
      this._speichertGerade = false;
      this._werkzeugZeichnen("Nicht gespeichert: " + fehlerWort(e));
    }));
  }
  // ---- Ziehen (Maus, Finger) und Pfeiltasten ----
  _ziehbar(id, k) {
    k.addEventListener("pointerdown", (ev) => this._sicher(() => this._zugStart(id, k, ev)));
    k.addEventListener("pointermove", (ev) => this._sicher(() => this._zugLauf(ev)));
    k.addEventListener("pointerup", (ev) => this._sicher(() => this._zugEnde(ev, false)));
    k.addEventListener("pointercancel", (ev) => this._sicher(() => this._zugEnde(ev, true)));
    k.addEventListener("lostpointercapture", (ev) => this._sicher(() => this._zugEnde(ev, true)));   // Zug ohne pointerup
    k.addEventListener("keydown", (ev) => this._sicher(() => this._taste(k, ev)));
    k.addEventListener("dblclick", (ev) => this._sicher(() => { if (this._bearbeiten && id !== "hausnetz") { ev.preventDefault(); this._anInhalt(k); } }));   // GROESSE_AN_INHALT_V1
    const g = el("i", "k-griff");   // EINRASTEN_V1: Griff unten rechts (nur im Bearbeiten-Modus sichtbar)
    g.setAttribute("data-rolle", "groesse");
    g.setAttribute("aria-hidden", "true");
    g.addEventListener("pointerdown", (ev) => this._sicher(() => { ev.stopPropagation(); this._zugStart(id, k, ev, "groesse"); }));
    g.addEventListener("dblclick", (ev) => ev.stopPropagation());   // Doppelklick auf den Griff ist nicht "Groesse an Inhalt"
    k.appendChild(g);
  }
  _zugStart(id, k, ev, art) {
    if (!this._bearbeiten || this._speichertGerade || (ev.button !== undefined && ev.button > 0) || this._zug) return;
    ev.preventDefault();
    this._freiSicher();
    const z = { k: k, x0: ev.clientX, y0: ev.clientY, l0: parseFloat(k.style.left) || 0, t0: parseFloat(k.style.top) || 0, pid: ev.pointerId, bewegt: false,
      info: this._stueckInfo(k), ziel: null, art: art === "groesse" ? "groesse" : "lage", ex: false, ey: false,
      w0: k.offsetWidth, h0: k.offsetHeight, sw: k.style.width, sh: k.style.height };
    if (z.art === "groesse") this._griffGrenzen(z, id);
    // EINRASTEN_V1: die Ziele aus den anderen Stuecken einmal je Zug (sie bewegen sich waehrend des Zugs nicht)
    const R = this._stuecke().filter((s) => s.k !== k && s.k.offsetWidth > 0 && s.k.offsetHeight > 0)
      .map((s) => ({ l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: s.k.offsetWidth, h: s.k.offsetHeight }));
    z.ziele = einrastZiele(R, this._bild.clientWidth, this._bild.clientHeight);
    this._zug = z;
    try { k.setPointerCapture(ev.pointerId); } catch (e) { /* ohne Capture geht es auch */ }
    k.classList.add("zieht");
  }
  // EINRASTEN_V1: was der Griff aendern darf -- Breite nie unter den Inhalt einer Zeile je Angabe (wie "zu klein" bei Groesse an Inhalt) und nie
  // naeher als 16 px (bzw. den Abstand von jetzt) an den rechten Nachbarn oder ueber den Bildrand; Hoehe nur beim Tank (nie unter Inhalt und alten Puffer) und bei der senkrechten Schiene
  _griffGrenzen(z, id) {
    const k = z.k, W = this._bild.clientWidth;
    const schiene = id === "hausnetz", senkrecht = schiene && z.h0 > z.w0, tank = k.classList.contains("tank");
    z.mitW = !senkrecht;
    z.mitH = senkrecht || tank;
    z.autoH = !schiene && !tank;
    z.tank = tank;
    let platz = W - z.l0;
    for (const s of this._stuecke()) {
      if (s.k === k || !s.k.offsetWidth) continue;
      const l = parseFloat(s.k.style.left) || 0, t = parseFloat(s.k.style.top) || 0;
      if (l < z.l0 + z.w0 - 1 || t >= z.t0 + z.h0 || z.t0 >= t + s.k.offsetHeight) continue;
      platz = Math.min(platz, l - z.l0 - Math.min(Math.max(0, l - z.l0 - z.w0), GESTALT.abstand_px));   // dessen Abstand bleibt, hoechstens 16 px
    }
    z.wMax = Math.max(z.w0, Math.floor(platz));
    if (schiene) { z.wMin = senkrecht ? z.w0 : 40; z.hMin = senkrecht ? 40 : z.h0; return; }
    z.wMin = Math.min(z.wMax, this._minBreite(k));
    const alt = [k.style.width, k.style.height];
    try {
      k.style.height = "auto";
      z.hMin = tank ? Math.max(GESTALT.tank_min_hoehe_px, Math.ceil(k.getBoundingClientRect().height)) : 0;
    } finally {
      k.style.width = alt[0];
      k.style.height = alt[1];
    }
  }
  _tankMin() { return this._art === "hoch" ? GESTALT.hoch_tank_min_breite_px : GESTALT.tank_min_breite_px; }
  // so schmal darf ein Stueck hoechstens werden, ohne dass eine Angabe umbricht
  _minBreite(k) {
    const alt = [k.style.width, k.style.height], tank = k.classList.contains("tank"), chip = k.classList.contains("chip");
    try {
      k.style.height = "auto";
      k.classList.add("messen", "schmal");
      k.style.width = "min-content";
      return Math.max(Math.ceil(k.getBoundingClientRect().width), chip ? 40 : tank ? this._tankMin() : GESTALT.inhalt_min_breite_px);
    } finally {
      k.classList.remove("messen", "schmal");
      k.style.width = alt[0];
      k.style.height = alt[1];
    }
  }
  // ---- AUFRUECKEN_V1 ----
  _senkrecht() { return !!(this._bearbeiten && this._art === "hoch" && this._leiste && this._leiste.offsetHeight > this._leiste.offsetWidth && this._bild.classList.contains("frei")); }
  _lage() { return this._stuecke().filter((s) => s.k.offsetWidth).map((s) => ({ id: s.id, k: s.k, l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: s.k.offsetWidth, h: s.k.offsetHeight })); }
  // vor = _lage() vor der Aenderung, bewegt = was der Mensch gerade hingelegt hat, neben = das Stueck, neben das es gelegt wurde (DANEBEN_V1). Was seither fehlt oder woanders
  // steht, hat seinen Platz frei gemacht; was noch an seinem Platz steht, nur das Stueck, um das seine Unterkante hoeher liegt (ein paar Punkte zur Seite: nichts).
  _aufruecken(vor, bewegt, neben) {
    if (!vor || !this._senkrecht()) return;
    const R = this._lage(), S = vor.find((q) => q.id === "hausnetz"), weg = [], ix = (k) => R.findIndex((q) => q.k === k);
    const alt = new Map(vor.map((q) => [q.id, q])), am = S ? vor.filter((q) => q !== S && q.t < S.t + S.h && q.t + q.h > S.t) : [], neu = R.map((q, i) => i).filter((i) => !alt.has(R[i].id)), teile = new Map();
    // der Abstand nach oben geht mit, wenn er der uebliche ist (das Raster rundet ihn bis 23 auf); eine groessere Luecke hat jemand gelassen
    const luft = (v) => { const g = v.t - Math.max(...vor.filter((q) => q.t < v.t && q.l < v.l + v.w && v.l < q.l + q.w).map((q) => q.t + q.h)); return g > NACHRUECK_PX && g < NACHRUECK_PX + RASTER_PX ? g : NACHRUECK_PX; };
    for (const v of vor) {
      const i = R.findIndex((q) => q.id === v.id), n = R[i];
      if (n && (n.k !== bewegt || (Math.min(n.l + n.w, v.l + v.w) - Math.max(n.l, v.l) > Math.min(n.w, v.w) / 2 && n.t < v.t + v.h && v.t < n.t + n.h))) {
        n.a = v.t; n.u = v.t + v.h;
        if (v !== S) teile.set(i, neu.filter((j) => R[j].l < v.l + v.w && v.l < R[j].l + R[j].w && R[j].t >= n.t && R[j].t < Math.max(n.u, n.t + n.h) + 2 * NACHRUECK_PX));   // der Rest kann beim Trennen selbst eine Zeile hoeher werden
      } else if (v !== S) weg.push(Object.assign({}, v, { luft: luft(v) }));
    }
    const rand = R.map((q, i) => i).filter((i) => R[i].id !== "hausnetz" && (alt.has(R[i].id) && R[i].k !== bewegt ? am.includes(alt.get(R[i].id)) : S && R[i].t < S.t + S.h));
    const sch = R.findIndex((q) => q.id === "hausnetz");
    aufruecken(R, weg, { bewegt: ix(bewegt), paar: neben ? [ix(bewegt), ix(neben)] : null, teile: teile, sch: S && bewegt !== S.k ? sch : -1, rand: rand, randUnten: Math.max(0, ...am.map((q) => q.t + q.h)) });
    for (const q of R) this._rechteck(q.k, q.l, q.t, q.w, q.h);
    this._hoeheNachziehen();
    this._planeWege();
  }
  // Knopf "Luecken schliessen": alles nach oben, die Reihenfolge je Spalte bleibt, auch die Schiene; sie reicht nie tiefer als die Kacheln
  _lueckenZu() {
    if (!this._bearbeiten || this._speichertGerade || this._zug) return;
    this._freiSicher();
    if (!this._senkrecht()) return;
    const R = this._lage(), oben = Math.min(...R.map((q) => q.t)), vor = R.map((q) => [q.t, q.h]), S = R.find((q) => q.id === "hausnetz");
    const packen = (L, t) => { if (!inhaltPacken(L, L.map(() => false))) return false; for (const q of L) q.t += t; return true; };
    for (let n = 0; n < 4; n++) {   // die Schiene reicht nur so weit wie die Kacheln neben ihr; erst dann kann hoch, was unter ihr steht
      if (!packen(R, oben)) return;
      const am = R.filter((q) => q !== S && q.t < S.t + S.h && q.t + q.h > S.t), u = am.length ? Math.max(...am.map((q) => q.t + q.h)) : 0;
      if (!u || u >= S.t + S.h) break;
      S.h = Math.max(RAFF_MIN_PX, u - S.t);
    }
    for (const q of R) this._rechteck(q.k, q.l, q.t, q.w, q.h);
    this._hoeheNachziehen();
    this._planeWege();
    this._entwurfNachziehen(R.some((q, i) => Math.abs(q.t - vor[i][0]) > 1 || Math.abs(q.h - vor[i][1]) > 1) ? "L\u00fccken geschlossen \u2013 gilt erst nach dem Speichern" : "Es gibt keine L\u00fccken");
  }
  // DANEBEN_V1: am Handy fehlen neben dem Puffer oft nur wenige Punkte. Liegt das Losgelassene neben einem Stueck und ueberlappt es hoechstens zu einem Drittel, werden beide so
  // viel schmaler wie noetig (zuerst das Losgelassene, nie unter _minBreite). -> {l, w, s, sl, sw} oder null
  _daneben(k, l, t) {
    if (!this._senkrecht() || k === this._leiste) return null;
    const w = k.offsetWidth, h = k.offsetHeight, W = this._bild.clientWidth;
    let s = null, tief = 0;
    for (const q of this._lage()) {
      if (q.k === k || q.id === "hausnetz") continue;
      const x = Math.min(l + w, q.l + q.w) - Math.max(l, q.l), y = Math.min(t + h, q.t + q.h) - Math.max(t, q.t);
      if (x <= -ABSTAND_MIN_PX || x > Math.min(w, q.w) / 3 || y < Math.min(h, q.h) / 2 || y <= tief) continue;
      s = q; tief = y;
    }
    if (!s) return null;
    const rechts = l + w / 2 > s.l + s.w / 2, a = rechts ? s.l : l, b = rechts ? l + w : s.l + s.w, mk = this._minBreite(k), ms = this._minBreite(s.k);
    const ende = Math.min(W, b);
    for (const luft of [NACHRUECK_PX, RASTER_PX]) {
      const platz = ende - a - luft;
      if (platz < mk + ms) continue;
      const nw = Math.max(mk, Math.min(w, platz - s.w)), sw = Math.min(s.w, platz - nw);
      return rechts ? { l: ende - nw, w: nw, s: s.k, sl: s.l, sw: sw } : { l: a, w: nw, s: s.k, sl: ende - sw, sw: sw };
    }
    return null;
  }
  // ABLEGEN_V1: die senkrechte Schiene weicht keiner Kachel, die neben oder unter sie gehoert -- frueher drueckte schon ein Versatz von ein paar Punkten sie weg, und sie schob alles
  // unter sich her. Neben ihr liegt eine Kachel rechts von ihr (notfalls schmaler), am unteren Ende darunter; nur wer ueber ihren Anfang legt, schiebt sie. -> {l, t, w}
  _ablegen(k, l, t) {
    const S = this._senkrecht() && k !== this._leiste ? this._lage().find((q) => q.id === "hausnetz") : null, w = k.offsetWidth, h = k.offsetHeight, m = ABSTAND_MIN_PX;
    if (!S || l >= S.l + S.w + m || l + w + m <= S.l || t >= S.t + S.h + m || t + h + m <= S.t) return { l: l, t: t, w: 0 };
    const y = Math.min(t + h, S.t + S.h) - Math.max(t, S.t);
    if (y < h / 2 && t + h / 2 < S.t) return { l: l, t: t, w: 0 };
    if (y < h / 2 && t > S.t) return { l: l, t: S.t + S.h + NACHRUECK_PX, w: 0 };
    const x = S.l + S.w + RASTER_PX, platz = this._bild.clientWidth - x;
    if (w <= platz) return { l: x, t: t, w: 0 };
    return platz >= this._minBreite(k) ? { l: x, t: t, w: platz } : { l: l, t: t, w: 0 };
  }
  // liegt die Mitte des Losgelassenen unter der Mitte eines Stuecks, das es beruehrt, gehoert es darunter: das andere weicht nicht aus, sondern rueckt gegebenenfalls hoch
  _darunter(k, l, t) {
    if (!this._senkrecht() || k === this._leiste) return t;
    const w = k.offsetWidth, h = k.offsetHeight, mitte = t + h / 2, m = ABSTAND_MIN_PX;
    for (const q of this._lage().sort((a, b) => a.t - b.t)) {
      if (q.k === k || q.id === "hausnetz" || l >= q.l + q.w + m || q.l >= l + w + m || t >= q.t + q.h + m || q.t >= t + h + m || mitte < q.t + q.h / 2) continue;
      t = q.t + q.h + NACHRUECK_PX;
    }
    return t;
  }
  _breiteSetzen(k, l, w) {   // die Hoehe folgt dem Inhalt, der Tank wird dabei nie niedriger
    const h = k.offsetHeight;
    k.style.left = Math.round(l) + "px";
    k.style.width = Math.round(w) + "px";
    k.style.height = "auto";
    const n = Math.ceil(k.getBoundingClientRect().height);
    k.style.height = (k.classList.contains("tank") ? Math.max(h, n) : Math.max(RAFF_MIN_PX, n)) + "px";
  }
  _nameVomStueck(k) { const n = k.querySelector(".k-name"); return n ? n.textContent.trim() : ""; }
  // EINRASTEN_V1: Rechteck r (l, t, w, h) an Kanten, Mitten und gleiche Abstaende ziehen und die Linien zeigen; ohne (Alt) nur zeigen, dass nichts gilt
  _einrasten(z, r, aus) {
    z.ex = false; z.ey = false;
    if (aus || !z.ziele) { this._hilfenZeichnen([]); return r; }
    const Z = z.ziele, ziehen = z.art === "lage";
    if (ziehen || z.mitW) {
      const d = einrastAchse(achsRe(r, true), Z.X, ziehen ? [0, r.w / 2, r.w] : [r.w], ziehen, EINRAST_PX);
      if (d !== null && (ziehen || (r.w + d >= z.wMin && r.w + d <= z.wMax))) { if (ziehen) r.l += d; else r.w += d; z.ex = true; }
    }
    // REIHEN_V1: beim Ziehen zaehlt die Oberkante (sie bestimmt die Reihe) -- mit Packen nur eigene Oberkante an fremde Oberkante (alles andere
    // ueberschriebe das Packen; Zweitpruefer e2812a)
    const packt = ziehen && this._packtAktiv();
    const ZY = packt ? { A: Z.Y.A, kanten: Z.Y.kanten.filter((k) => k.oben), abst: [] } : Z.Y;
    if (ziehen || z.mitH) {
      const d = einrastAchse(achsRe(r, false), ZY, packt ? [0] : ziehen ? [0, r.h / 2, r.h] : [r.h], ziehen, EINRAST_PX);
      if (d !== null && (ziehen ? r.t + d >= 0 : r.h + d >= z.hMin)) { if (ziehen) r.t += d; else r.h += d; z.ey = true; }
    }
    const lin = einrastLinien(r, packt ? { X: Z.X, Y: ZY, W: Z.W, H: Z.H } : Z, ziehen);
    this._hilfenZeichnen(lin);
    return r;
  }
  _hilfenZeichnen(lin) {
    let h = this._hilfen;
    if (!lin.length) { if (h) h.replaceChildren(); return; }
    if (!h || h.parentNode !== this._bild) { h = this._hilfen = el("div", "hilfen"); h.setAttribute("data-rolle", "hilfen"); this._bild.appendChild(h); }
    const px = (v) => Math.round(v) + "px";
    const neu = [];
    for (const l of lin) {
      const e = el("div", l.art === "ab" ? "ab " + (l.x ? "x" : "y") : "hl " + l.art);
      if (l.art === "v") { e.style.left = px(l.v); e.style.top = px(l.a0); e.style.height = px(l.a1 - l.a0); }
      else if (l.art === "w") { e.style.top = px(l.v); e.style.left = px(l.a0); e.style.width = px(l.a1 - l.a0); }
      else {
        if (l.x) { e.style.left = px(l.von); e.style.width = px(l.bis - l.von); e.style.top = px(l.q); }
        else { e.style.top = px(l.von); e.style.height = px(l.bis - l.von); e.style.left = px(l.q); }
        e.appendChild(el("b", null, String(Math.round(l.g))));
      }
      neu.push(e);
    }
    h.replaceChildren(...neu);
  }
  _zugLauf(ev) {
    const z = this._zug;
    if (!z || ev.pointerId !== z.pid) return;
    const dx = ev.clientX - z.x0, dy = ev.clientY - z.y0;
    if (!z.bewegt && Math.abs(dx) + Math.abs(dy) < 4) return;
    z.bewegt = true;
    if (z.art === "groesse") { this._griffLauf(z, dx, dy, ev.altKey); return; }
    const W = this._bild.clientWidth, w = z.k.offsetWidth, h = z.k.offsetHeight;
    const r = this._einrasten(z, { l: Math.max(0, Math.min(W - w, z.l0 + dx)), t: Math.max(0, z.t0 + dy), w: w, h: h }, ev.altKey);
    this._setzeOrt(z.k, r.l, r.t);
    const ziel = this._gruppenZiel(z, ev.clientX, ev.clientY);   // GRUPPE_V1: das Ziel zeigt, dass hier zusammengelegt wuerde
    const zielK = ziel ? ziel.k : null;
    if (zielK !== z.ziel) { if (z.ziel) z.ziel.classList.remove("ziel"); if (zielK) zielK.classList.add("ziel"); z.ziel = zielK; }
  }
  _zugEnde(ev, abbruch) {
    const z = this._zug;
    if (!z || ev.pointerId !== z.pid) return;
    if (abbruch || !z.bewegt) { this._zugLoesen(true); return; }
    if (z.art === "groesse") { this._griffEnde(z); return; }   // EINRASTEN_V1: ein Griff-Zug legt nie zusammen (Zweitpruefer e2712d MUSS)
    const ziel = this._gruppenZiel(z, ev.clientX, ev.clientY);
    if (ziel) { const q = z.info; this._zugLoesen(true); this._zusammenlegen(ziel, q); return; }   // GRUPPE_V1
    // EINRASTEN_V1: eingerastet bleibt es genau an der Linie, sonst (und mit Alt) aufs Raster
    const lj = parseFloat(z.k.style.left) || 0, tj = parseFloat(z.k.style.top) || 0;
    const l = z.ex ? lj : Math.round(lj / RASTER_PX) * RASTER_PX;
    const t = z.ey ? tj : Math.round(tj / RASTER_PX) * RASTER_PX;
    this._zugLoesen(false);
    const vor = this._lage(), ich = vor.find((q) => q.k === z.k);
    if (ich) { ich.l = z.l0; ich.t = z.t0; }   // AUFRUECKEN_V1: wie es vor dem Zug stand
    const alt = vor.map((q) => [q.k, q.k.style.left, q.k.style.width, q.k.style.height]);
    const hin = this._ablegen(z.k, l, t);
    if (hin.w) this._breiteSetzen(z.k, hin.l, hin.w);
    const d = this._daneben(z.k, hin.l, hin.t), liste = [{ k: z.k, l: d ? d.l : hin.l, t: hin.t }];
    if (d) {
      this._breiteSetzen(z.k, d.l, d.w);
      this._breiteSetzen(d.s, d.sl, d.sw);
      liste.push({ k: d.s, l: d.sl, t: parseFloat(d.s.style.top) || 0 });
    }
    const legen = () => this._platzieren(liste, !!d) && (this._aufruecken(vor, z.k, d ? d.s : null), true);   // NACHRUECKEN_V1
    const unter = d ? hin.t : this._darunter(z.k, hin.l, hin.t);
    let gut = legen();
    if (unter !== hin.t) {   // darueber oder darunter: es gilt, was die uebrigen Kacheln weniger verschiebt
      const vorher = this._lage(), unruhe = () => this._lage().reduce((n, q) => { const v = vor.find((p) => p.k === q.k); return q.k === z.k || q.id === "hausnetz" || !v ? n : n + Math.abs(q.t - v.t); }, 0);
      const zurueck = (L) => { for (const q of L) this._rechteck(q.k, q.l, q.t, q.w, q.h); this._hoeheNachziehen(); this._planeWege(); };
      const a = gut ? unruhe() : Infinity;
      zurueck(vor);
      if (hin.w) this._breiteSetzen(z.k, hin.l, hin.w);
      liste[0].t = unter;
      if (legen() && unruhe() < a) gut = true; else zurueck(gut ? vorher : vor);
    }
    if (gut) {
      const schmal = d || hin.w ? [z.k, d ? d.s : z.k].filter((k, i, a) => a.indexOf(k) === i).filter((k) => k.offsetWidth < vor.find((q) => q.k === k).w - 1).map((k) => this._nameVomStueck(k)).filter(Boolean) : [];
      this._entwurfNachziehen(schmal.length ? (d ? "Schmaler gemacht, damit beides nebeneinander passt: " : "Schmaler gemacht, damit es neben das Hausnetz passt: ") + schmal.join(" und ") : "");
    } else { for (const q of alt) { q[0].style.left = q[1]; q[0].style.width = q[2]; q[0].style.height = q[3]; } this._setzeOrt(z.k, z.l0, z.t0); this._entwurfNachziehen("Dort ist kein Platz mehr \u2013 zur\u00fcck an den alten Platz"); }
  }
  _zugLoesen(zurueck) {
    const z = this._zug;
    this._zug = null;
    if (!z) return;
    this._hilfenZeichnen([]);
    z.k.classList.remove("zieht");
    if (z.ziel) z.ziel.classList.remove("ziel");
    try { z.k.releasePointerCapture(z.pid); } catch (e) { /* schon frei */ }
    if (zurueck && z.art === "groesse") { z.k.style.width = z.sw; z.k.style.height = z.sh; }
    if (zurueck) this._setzeOrt(z.k, z.l0, z.t0);
    if (this._nachZug) {   // KPI_STUECK_V1: was waehrend des Zugs auftauchte oder verschwand, nach dem Zug neu stellen (Zweitpruefer e2712f)
      this._nachZug = false;
      requestAnimationFrame(() => this._sicher(() => { if (!this._zug) this._anordnungAnwenden(); else this._nachZug = true; }));
    }
  }
  // EINRASTEN_V1: Groesse aendern -- die rechte (und beim Tank/der senkrechten Schiene die untere) Kante folgt dem Zeiger
  _griffLauf(z, dx, dy, aus) {
    const w = z.mitW ? Math.max(z.wMin, Math.min(z.wMax, z.w0 + dx)) : z.w0;
    const h = z.mitH ? Math.max(z.hMin, z.h0 + dy) : z.h0;
    const r = this._einrasten(z, { l: z.l0, t: z.t0, w: w, h: h }, aus);
    z.k.style.width = Math.round(r.w) + "px";
    if (z.mitH) z.k.style.height = Math.round(r.h) + "px";
    else if (z.autoH) z.k.style.height = "auto";   // die Hoehe folgt dem Inhalt (wie in der Anzeige)
    this._hoeheNachziehen();
    this._planeWege();
  }
  _griffEnde(z) {
    const k = z.k, l = z.l0, t = z.t0;
    let w = parseFloat(k.style.width) || z.w0, h = parseFloat(k.style.height) || z.h0;
    if (z.mitW && !z.ex) {   // nicht eingerastet: die rechte Kante aufs Raster, ohne die Grenzen zu verlassen
      w = Math.round((l + w) / RASTER_PX) * RASTER_PX - l;
      if (w < z.wMin) w += RASTER_PX;
      if (w > z.wMax) w -= RASTER_PX;
      w = Math.max(z.wMin, Math.min(z.wMax, w));
    }
    if (z.mitH && !z.ey) { h = Math.round((t + h) / RASTER_PX) * RASTER_PX - t; if (h < z.hMin) h += RASTER_PX; h = Math.max(z.hMin, h); }
    this._zugLoesen(false);
    k.style.width = Math.round(w) + "px";
    if (z.autoH || z.tank) {   // Hoehe: was der Inhalt bei dieser Breite braucht (der Tank nie weniger als gezogen)
      k.style.height = "auto";
      const need = Math.ceil(k.getBoundingClientRect().height);
      h = z.autoH ? Math.max(k.classList.contains("chip") ? 12 : RAFF_MIN_PX, need) : Math.max(h, need);
    }
    k.style.height = Math.round(h) + "px";
    const vor = this._lage(), ich = vor.find((q) => q.k === k);
    if (ich) { ich.w = z.w0; ich.h = z.h0; }
    if (this._platzieren([{ k: k, l: l, t: t, w: Math.round(w), h: Math.round(h) }])) { this._aufruecken(vor, k); this._entwurfNachziehen(""); }   // AUFRUECKEN_V1
    else { k.style.width = z.sw; k.style.height = z.sh; this._setzeOrt(k, l, t); this._entwurfNachziehen("Dort ist kein Platz mehr \u2013 Gr\u00f6\u00dfe wie vorher"); }
  }
  _taste(k, ev) {
    if (!this._bearbeiten || this._speichertGerade || this._zug || ev.target !== k) return;   // nicht waehrend eines Zugs (Zweitpruefer e2312a)
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key];
    if (!d) return;
    ev.preventDefault();
    this._freiSicher();
    const n = (ev.shiftKey ? 4 : 1) * RASTER_PX;
    const l = (parseFloat(k.style.left) || 0) + d[0] * n;
    let t = (parseFloat(k.style.top) || 0) + d[1] * n;
    if (d[1] && this._packtAktiv()) {   // ZUSAMMENRUECKEN_V1: hoch/runter tauscht den Platz mit dem Stueck darueber/darunter (Zweitpruefer e2712e)
      const kt = parseFloat(k.style.top) || 0, kl = parseFloat(k.style.left) || 0, kw = k.offsetWidth;
      let nb = null;
      for (const x of this._stuecke()) {
        if (x.k === k || !x.k.offsetWidth) continue;
        const q = { l: parseFloat(x.k.style.left) || 0, t: parseFloat(x.k.style.top) || 0, w: x.k.offsetWidth };
        if (x.id !== "hausnetz" && !(q.l < kl + kw && kl < q.l + q.w)) continue;   // die waagrechte Schiene gilt als bildbreit
        if (d[1] < 0 ? q.t < kt && (!nb || q.t > nb.t) : q.t > kt && (!nb || q.t < nb.t)) nb = q;
      }
      if (!nb) { this._werkzeugZeichnen(d[1] < 0 ? "Steht schon ganz oben" : "Steht schon ganz unten"); return; }
      t = d[1] < 0 ? nb.t - 1 : nb.t + 1;
    }
    if (this._platzieren([{ k: k, l: l, t: t }])) this._entwurfNachziehen("");   // NACHRUECKEN_V1: was dort steht, rueckt nach unten
    else this._werkzeugZeichnen("Dort ist kein Platz mehr");
  }
  // Ort setzen, im Bild gehalten (links/rechts/oben); die Wege folgen im naechsten Bild
  _setzeOrt(k, l, t) {
    const W = this._bild.clientWidth;
    k.style.left = Math.round(Math.max(0, Math.min(W - k.offsetWidth, l))) + "px";
    k.style.top = Math.round(Math.max(0, Math.min(20000 - k.offsetHeight, t))) + "px";
    this._hoeheNachziehen();
    this._planeWege();
  }
  _entwurfNachziehen(satz) {
    this._zusammenruecken();   // ZUSAMMENRUECKEN_V1
    this._entwurf[this._art] = this._entwurfMessen();
    this._breiteAlt = this._bild.clientWidth;
    this._werkzeugZeichnen(satz);
  }
  // ZUSAMMENRUECKEN_V1 (Nutzer 27.11. 17:48: "beim manuellen anordnen ... gleich nachrueckt, sonst kann man das beliebig aufblaehen"): nach jedem
  // Ziehen, Groesse-Aendern, jeder Pfeiltaste und jedem Zusammenlegen/Trennen rueckt alles nach oben zusammen (KOMPAKT_PACKEN_V1: die Reihenfolge
  // von oben nach unten bleibt, 16 px Abstand, unter der waagrechten Schiene 28 px). Nicht mit senkrechter Schiene (Hochformat: sie steht fest).
  // _ohneZusammenruecken: nur das Pruefgeruest (aeltere Proben messen die Lage vor dem Zusammenruecken); die Seite setzt es nie.
  _packtAktiv() {
    if (!this._bearbeiten || this._ohneZusammenruecken === true || !this._bild || !this._bild.classList.contains("frei")) return false;
    return !(this._leiste && this._leiste.offsetHeight > this._leiste.offsetWidth);   // senkrechte Schiene: sie steht fest, nichts wird gepackt
  }
  _zusammenruecken() {
    if (!this._packtAktiv()) return;
    const st = this._stuecke();
    const R = st.map((s) => ({ l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: s.k.offsetWidth, h: s.k.offsetHeight }));
    if (!inhaltPacken(R, st.map((s) => s.id === "hausnetz"))) return;
    st.forEach((s, i) => { const t = Math.round(R[i].t) + "px"; if (s.k.style.top !== t) s.k.style.top = t; });
    this._hoeheNachziehen();
    this._planeWege();
  }
  _planeWege() {
    if (this._rafId) return;
    this._rafId = requestAnimationFrame(() => { this._rafId = 0; this._sicher(() => this._wege()); });
  }

  // ---- Werte zeichnen (nur betroffene Ansichten) ----
  _aktualisieren(alle) {
    const states = (this._hass && this._hass.states) || {};
    const betroffen = new Set();
    if (this._planEid && states[this._planEid] !== this._planStand) { this._planStand = states[this._planEid]; this._hausKpis(); }   // KENNZAHLEN_V1
    for (const [eid, ids] of this._eidZu) {
      const o = states[eid];
      if (alle || o !== this._letzte.get(eid)) {
        this._letzte.set(eid, o);
        for (const i of ids) betroffen.add(i);
      }
    }
    if (alle) for (const x of this._modell.ansichten) betroffen.add(x.id);   // DETAIL_V1: auch Ansichten ohne Entity (Zusatzkachel ohne Hauptwert)
    for (const k of this._kanten) if (isFinite(k.bisC)) for (const z of this._kanten) if (z.seite === "waerme" && z.von === k.von && betroffen.has(z.nach)) betroffen.add(k.von);   // LADEWEG_V1: der Weg haengt an der Temperatur im Speicher
    const gNeu = this._dlg ? this._geraetNeu() : false;   // SATZ_ANZEIGE_V1: die Sensoren je Geraet stehen nicht in _eidZu
    if (!betroffen.size) { if (gNeu) this._dialogWerte(); return; }
    for (const x of this._modell.ansichten) {
      if (betroffen.has(x.id) || x.art === "haus" || (x.ding && x.ding.platz === "netz" && x.el.wort && this._stand(x).wort !== x.el.wort.textContent)) this._zeichneAnsicht(x);   // NETZ_WENIG_V1: das Wort am Netz haengt auch an Sonne und Akkus
    }
    for (const g of this._gruppen) if (g.glieder.some((m) => betroffen.has(m.id))) this._zeichneAnsicht(g.x);
    this._fluesse(alle ? null : betroffen);
    if (this._dlg) this._dialogWerte();
  }
  // Stand einer Ansicht als Texte -- dieselbe Quelle fuer Kachel und Fenster
  _stand(x) {
    if (x.art === "gruppe") return this._gruppeStand(x);
    if (x.art === "haus") {
      const laufen = [];
      let lc = null, summe = 0, gemessen = false;
      for (const d of x.geraete) {
        const w = this._wert(d, "w");
        if (w.lc && (!lc || Date.parse(w.lc) > Date.parse(lc))) lc = w.lc;
        if (w.st === "ok" && isFinite(w.n)) { gemessen = true; summe += Math.max(0, w.n); if (w.n > SCHWELLE_WORT_GERAET_W || this._laeuftSelbst(d)) laufen.push({ name: this._dingName(d), n: Math.max(0, w.n), zieht: w.n < LEISE_W && !this._geraetEid(d) }); }
      }
      // GRUNDLAST_KACHEL_V1 (Paket 10, D-08): mit der Rolle grundlast (Rechner grundlast.py) ist die grosse Zahl die Grundlast; was der Rechner
      // abzieht (WP, Heizstab, Auto: Attribut teile.abzug_je) laeuft als Geraet mit -- die Verbraucher-Dinge stehen schon oben in der Liste.
      const hatGl = !!(x.ding.rollen.grundlast && this._ids(x.ding.rollen.grundlast).length);
      const gl = hatGl ? this._wert(x.ding, "grundlast") : null;
      let sicher = false;   // ZP SOLL 2: "kein Geraet laeuft" nur, wenn der Rechner alle Abzuege lesen konnte
      if (hatGl && gl.st === "ok") {
        const o = ((this._hass && this._hass.states) || {})[gl.eid];
        const at = (o && o.attributes) || {};
        const je = at.teile && at.teile.abzug_je;
        if (je && typeof je === "object" && !Array.isArray(je)) {
          sicher = String(at.status || "").indexOf("AUSFALL") < 0;
          for (const k of Object.keys(je)) {
            const jetzt = this._jetztZuSchluessel(k), n = isFinite(jetzt) ? jetzt : Number(je[k]);   // EIN_WERT_V1
            if (k.indexOf("verbraucher ") === 0 || x.geraete.some((d) => d.strom && d.strom.name === k && this._wert(d, "w").st === "ok") || !isFinite(n) || n <= SCHWELLE_WORT_GERAET_W) continue;
            laufen.push({ name: this._nameZuSchluessel(k), n: n });
          }
        }
      }
      laufen.sort((a, b) => b.n - a.n);
      const hg = this._hausGesamt(x), hatRolle = !!hg;   // HAUS_GESAMT_V1
      const hw = hatRolle ? hg : { st: gemessen ? "ok" : "fehlt", n: summe, lc: lc };
      const wort = (!x.geraete.length && !hatGl) || (hatGl && !sicher) ? "" : laufen.length === 0 ? "kein Ger\u00e4t l\u00e4uft" : (laufen.length === 1 ? "1 Ger\u00e4t " : laufen.length + " Ger\u00e4te ") + (laufen.some((g) => g.zieht) ? (laufen.length === 1 ? "zieht Strom" : "ziehen Strom") : laufen.length === 1 ? "l\u00e4uft" : "laufen"), hv = this._heuteWert(x.id, "Verbrauch");
      if (hatGl && this._passtNicht(x)) return { st: gl.st, zahl: "unklar", was: "Messwerte passen nicht zusammen", wort: "antippen: was zu tun ist", laufen: laufen, lc: gl.lc, p: NaN };   // BILANZ_V1
      if (hatGl) {   // eine Wahrheit je Groesse: gross die Grundlast, darunter das Haus gesamt (Rolle w), wenn lesbar
        return { st: gl.st, zahl: gl.st === "ok" ? fWs(gl.n) : (WORT[gl.st] || gl.st),
          was: "Grundlast" + (hatRolle && hw.st === "ok" && !(gl.st === "ok" && hw.n - gl.n < Math.max(20, 0.03 * hw.n)) ? " \u00b7 Haus gesamt " + fW(hw.n) : ""), wort: [wort, hv === null ? "" : "Haus heute " + kwhT(hv) + " kWh"].filter(Boolean).join(" \u00b7 "), laufen: laufen, lc: gl.lc, p: hatRolle && hw.st === "ok" ? hw.n : NaN };
      }
      return { st: hw.st, zahl: hw.st === "ok" ? fWs(hw.n) : (WORT[hw.st] || hw.st), was: hatRolle ? "" : "gemessene Ger\u00e4te", wort: [wort, hv === null ? "" : "Haus heute " + kwhT(hv) + " kWh"].filter(Boolean).join(" \u00b7 "), laufen: laufen,
        lc: hatRolle ? hw.lc : lc, p: hw.st === "ok" ? hw.n : NaN };
    }
    const def = x.def, v = this._v(x.ding, def);
    if (x.teilVon) {   // PV_EINE_KACHEL_V1: gerechnet wie die Zeilen in der PV-Kachel; nachts meldet mancher Wechselrichter nichts
      const Z = this._pvZeilen(x.ding), z = Z.find((q) => !isFinite(q.n)), n = Z.reduce((a, q) => a + q.n, 0);
      return { st: !z ? "ok" : z.st === "ok" ? "unknown" : z.st === "fehlt" && z.wort !== WORT.fehlt ? "ohne" : z.st, zahl: z ? "\u2013" : fW(n), wort: z ? z.wort : PV_WORT(n), lc: lcBeitrag(Z.map((q) => [q.n, q.lc]), 5), v: v, ton: !z && n >= 5 ? "gelb" : "" };
    }
    if (def.wasser && !v.hat("c")) {   // SEITE_KOMPAKT_V1: ohne Fuehler, was der Plan annimmt -- und das steht dabei
      const g = this._ww ? this._ww.ausPlan(this._planP, x.ding.geraet) : null, t = g && !g.fehler && typeof g.t_c === "number" ? g.t_c : NaN;
      return { st: isFinite(t) ? "ok" : "ohne", was: isFinite(t) ? "gerechnet" : "", zahl: isFinite(t) ? "etwa " + fC(t) : WORT.ohne, wort: def.wort(v), lc: null, v: v, ton: def.ton(v), ohneAlter: true };
    }
    if (!v.hat(def.hf) && this._pvZeigen(x.ding)) {   // PV_EINE_KACHEL_V1: ohne eigene Gesamtleistung zaehlt, was die Flaechen messen
      const g = this._pvGemessen(x.ding, () => true);
      if (isFinite(g.n)) return { st: "ok", zahl: fW(g.n), wort: PV_WORT(g.n) + (g.alle ? "" : ", soweit gemessen"), lc: g.lc, v: v, ton: g.n >= 5 ? "gelb" : "" };
      if (g.tot) return { st: g.tot, zahl: WORT[g.tot] || g.tot, wort: "", lc: null, v: v, ton: "", ohneAlter: true };
    }
    if (!v.hat(def.hf)) return this._ohneMesswert(x, def, v);
    const hw = v.w(def.hf);
    const ok = hw.st === "ok", aus = ok && def.aus ? def.aus(v) : "";
    if (aus) return { st: "ohne", zahl: aus, was: "", wort: "", lc: hw.lc, v: v, ton: "" };
    return { st: hw.st, was: def.was, zahl: ok ? def.zahl(v) : (WORT[hw.st] || hw.st), wort: (ok || istWasser(x) && wwLaedt(v)) && def.wort ? def.wort(v) : ok ? "" : teilSumme(((this._hass && this._hass.states) || {})[hw.eid]), lc: ok && def.hf === "soc" ? socSeit(v, hw.lc) : hw.lc, ruht: ok && def.hf === "soc" && akkuRuht(v) && socSeit(v, hw.lc) === hw.lc, v: v,
      ton: def.ton ? def.ton(v) : "" };
  }
  // OHNE_MESSWERT_V1: dem Ding fehlt der Messwert fuer die grosse Zahl. "ohne Messwert" heisst: nie zugeordnet. Ein zugeordneter Sensor, der gerade
  // tot ist (die Waermepumpe hat nur "laeuft"), bleibt eine Stoerung und steht so da; lebt er, ist sein Wort die Auskunft ("laeuft", "laedt 2,0 kW").
  // Der Plan der App (Rolle plan, WW_REICHT_V1) ist kein Messwert des Dings.
  _ohneMesswert(x, def, v) {
    const da = Object.keys((x.ding && x.ding.rollen) || {}).filter((f) => f !== "plan" && !(f === "w" && istWasser(x)) && v.hat(f)), tot = da.map((f) => v.st(f)).filter((s) => s !== "ok");
    const wort = (def.ohne && def.ohne(v)) || "", ton = def.ton ? def.ton(v) : "";
    if (tot.length && (!wort || tot.length === da.length)) return { st: tot[0], zahl: WORT[tot[0]] || tot[0], wort: "", lc: null, v: v, ton: "", ohneAlter: true };
    if (wort && da.length) return { st: "ohne", zahl: wort, wort: "", lc: null, v: v, ton: ton, ohneAlter: true };
    return { st: "ohne", zahl: WORT.ohne, wort: wort, lc: null, v: v, ton: ton, ohneAlter: true };
  }
  // GRUPPE_V1: Leistung = Summe der Teile mit Leistung (ein toter Wert -> nicht verfuegbar), Wort = das schlechteste Teil, sonst aus der
  // Summe. Kein Ladestand (Kapazitaeten nicht im Modell). GRUPPE_ALLES_V1: teile = je Teil seine Zeilen; summiert wird darin nichts, denn ob die Prognose
  // eines Teils die eines anderen schon enthaelt, weiss das Anzeige-Modell nicht.
  _gruppeStand(x) {
    const ga = GRUPPE_ART[x.gruppenArt];
    let p = 0, mitP = 0, lc = null, schlecht = "", halb = false;
    const ohne = [], teile = [];
    for (const m of x.glieder) {
      const s = this._stand(m), v = s.v || this._v(m.ding, m.def), g = this._pvZeigen(m.ding) && !this._ids(m.ding.rollen.ac_w).length ? this._pvGemessen(m.ding, () => true) : null, l = ga.leistung(v) || (g && (isFinite(g.n) || g.tot) ? g : null);
      halb = halb || (!!l && l === g && !g.alle);
      if (l === null) ohne.push(m.def.name);
      else { mitP++; p += l.n; lc = lcAelter(lc, l.lc); }
      lc = lcAelter(lc, s.lc);
      if (!schlecht) schlecht = s.st !== "ok" && s.st !== "ohne" ? m.def.name + " " + (WORT[s.st] || s.st) : STOER_WORT.has(s.wort) ? m.def.name + " " + s.wort
        : l !== null && !isFinite(l.n) ? m.def.name + " Leistung " + WORT.unavailable : "";
      teile.push(this._teilZeilen(m, s, v, l));
    }
    const ok = mitP > 0 && isFinite(p);
    const st = !mitP ? "fehlt" : ok ? "ok" : "unavailable";
    return { st: st, zahl: ok ? fW(p) : (WORT[st] || st), was: ohne.length ? "ohne " + ohne.join(", ") : "zusammen",
      wort: schlecht || (ok ? ga.wort(p) + (halb ? ", soweit gemessen" : "") : ""), ton: schlecht ? "rot" : ok ? ga.ton(p) : "", lc: lc, p: ok ? p : NaN, teile: teile };
  }
  // GRUPPE_ALLES_V1: was die eigene Kachel dieses Teils zeigt -- Zahl, Zustand, ihre Zeilen und das Alter; beim Auto je Auto eine Zeile
  _teilZeilen(m, s, v, l) {
    const A = m.autos ? autoZeilen(v, this._planP && this._planP.autos) : null;
    if (A) return A;
    const zahl = s.st === "ok", T = [];   // steht statt der Zahl ein Wort da ("nicht verfuegbar"), kommt es zu den Angaben
    if (!zahl) T.push(s.zahl);
    if (s.wort) T.push(s.wort);
    else if (!zahl && s.st !== "ohne" && m.def.haupt === "soc" && l && isFinite(l.n)) T.push(akkuWort(-l.n));   // ohne Ladestand zaehlt die Leistung in der Summe trotzdem
    for (const f of m.def.unter || []) { const z = f(v); if (z) T.push(einheitFest(z)); }
    const a = s.st === "fehlt" || s.ohneAlter ? "" : alterT(l && Math.abs(l.n) > SCHWELLE_WORT_AKKU_W ? lcAelter(s.lc, l.lc) : s.lc).replace(/^vor /, s.ruht ? "seit " : "$&");   // steht eine Leistung da, zaehlt das Aeltere; eine Null darf lange stehen
    if (a) T.push(a);
    return [{ soc: zahl ? s.zahl : "\u2013", leer: !zahl, name: m.def.name, text: T.join(" \u00b7 "), rot: !zahl && s.st !== "ohne" ? s.zahl : STOER_WORT.has(s.wort) ? s.wort : "" }];
  }
  _zeichneAnsicht(x) {
    if (x.art === "gruppe") { this._zeichneGruppe(x); return; }
    const s = this._stand(x);
    x.lc = s.lc;
    setzeZahl(x.el.z, s.zahl);
    const leer = s.st !== "ok";
    if (x.el.z.classList.contains("leer") !== leer) x.el.z.classList.toggle("leer", leer);
    setzeText(x.el.alter, s.st === "fehlt" ? "nicht gefunden" : s.ohneAlter ? "" : seitT(s));
    if (x.art === "chip") return;
    if (x.el.wasE) setzeText(x.el.wasE, s.was === undefined ? x.def.was : s.was);
    setzeText(x.el.wort, s.wort);   // ohne Hauptwert kein Wort (nie ein falsches 'kein Bezug')
    if (x.art === "haus") {
      setzeText(x.el.was, s.was);
      for (let i = 0; i < x.el.zeilen.length; i++) {
        const g = s.laufen[i], zl = x.el.zeilen[i];
        const rest = i === x.el.zeilen.length - 1 && s.laufen.length > x.el.zeilen.length;
        setzeText(zl.n, rest ? "+" + (s.laufen.length - i) + " weitere" : g ? silben(g.name) : null);   // NAME_GANZ_V1
        const wt = rest || !g ? "" : fW(g.n);
        if (zl.w.textContent !== wt) zl.w.textContent = wt;
        if (zl.g.classList.contains("leer") === !!g) zl.g.classList.toggle("leer", !g);   // HAUS_ZEILEN_V1
      }
      return;
    }
    const def = x.def, v = s.v;
    if (x.el.pegel) {   // ZUSATZ_PEGEL_V1: Breite = Fuellstand (auf 0..100 geklemmt); ohne gueltigen Wert blass und leer (nie eine erfundene 0)
      const p = v ? v.n("pegel") : NaN, ok = isFinite(p);
      const b = ok ? r1(Math.max(0, Math.min(100, p))) + "%" : "0%";
      if (x.el.pegel.firstChild.style.width !== b) x.el.pegel.firstChild.style.width = b;
      if (x.el.pegel.classList.contains("ohne") === ok) x.el.pegel.classList.toggle("ohne", !ok);
      const st = v ? v.st("pegel") : "fehlt";
      setzeAttr(x.el.pegel, "title", ok ? "F\u00fcllstand " + zk(p, 0) + " %" : "F\u00fcllstand " + (WORT[st] || "ohne Wert"));
    }
    if (x.schalter) this._schalterZeichnen(x.schalter);   // KACHEL_SCHALTER_V1
    const un = def.unter || [];
    for (let i = 0; i < x.el.unter.length; i++) setzeText(x.el.unter[i], un[i] ? einheitFest(un[i](v)) : null);
    if (x.art === "kachel" && !def.form && x.el.unter.length) {   // SEITE_KOMPAKT_V1
      const rechts = x.el.unter.filter((u) => !u.classList.contains("ohne")).length < 2;
      if (x.knoten.classList.contains("alter-rechts") !== rechts) x.knoten.classList.toggle("alter-rechts", rechts);
    }
    if (x.autos) this._autosZeichnen(x, v);
    if (x.flaechen) this._flaechenZeichnen(x, v);
    if (s.ton !== x.tonAlt) {
      if (x.tonAlt) x.knoten.classList.remove("ton-" + x.tonAlt);
      if (s.ton) x.knoten.classList.add("ton-" + s.ton);
      x.tonAlt = s.ton;
    }
    if (def.form === "tank") {
      const temps = [];
      for (const f of x.el.fuehler) {
        const w = v.w(f.feld);
        setzeText(f.w, w.st === "ok" ? fGrad(w.n) : (WORT[w.st] || w.st));
        temps.push(w.st === "ok" ? w.n : NaN);
      }
      const lagen = def.schichten ? def.schichten(v) : null, was = def.wasJetzt ? def.wasJetzt(v) : null;   // PUFFER_BILD_V1
      if (x.el.was) setzeText(x.el.was, was || x.def.was || "");
      const verlauf = tankVerlauf(lagen || temps);   // TANK_VERLAUF_V1
      if (verlauf !== x.verlaufAlt) { x.el.koerper.style.setProperty("--es-verlauf", verlauf); x.verlaufAlt = verlauf; }
    } else if (def.streifen === "temp") {
      const f = tempFarbe(v.n(def.hf));
      if (x.knoten.style.getPropertyValue("--es-streifen") !== f) x.knoten.style.setProperty("--es-streifen", f);
    }
  }
  _autosZeichnen(x, v) {   // SEITE_KOMPAKT_V1: ohne Auskunft der App bleibt die Kachel, wie sie war
    const Z = v ? autoZeilen(v, this._planP && this._planP.autos) : null, sig = JSON.stringify(Z);
    if (sig === x.autos.sig) return;
    x.autos.sig = sig;
    x.knoten.classList.toggle("mit-autos", !!Z);
    if (x.autos.name) x.autos.name.textContent = Z && Z.length > 1 && !x.def.eigenerName ? "Autos" : x.def.name;
    x.autos.ort.replaceChildren(...(Z || []).map(teilZeile));
    raffAnstoss = true;
  }
  // PV_FLAECHEN_ZEIGEN_V1: sobald eine Flaeche gemessen wird. Bei einer einzigen Zeile zeigt die Kachel nur den Widerspruch, ihre Leistung steht ja schon oben
  _pvZeigen(d) { return !!d && d.platz === "pv" && Array.isArray(d.flaechen) && d.flaechen.some((f) => f && Array.isArray(f.ids) && f.ids.length); }
  _pvEids(d, hf) {
    if (!this._pvZeigen(d)) return [];
    const u = this._pvUm(d, hf), ids = [].concat(...d.flaechen.map((f) => (f && Array.isArray(f.ids) ? f.ids : [])));   // Laden und Entladen des Hausakkus stehen in u
    return ids.concat(u.eids).filter((e) => typeof e === "string" && e);
  }
  _pvLies(ids) {   // Summe der Entities in W; fremd = eine davon nennt keine Leistung
    const w = this._wertRoh({ rollen: { w: { entity_ids: ids, einheit: "W" } } }, "w"), st = (this._hass && this._hass.states) || {};
    return Object.assign(w, { wach: pvWach(w, st), fremd: ids.some((id) => { const u = ((st[id] || {}).attributes || {}).unit_of_measurement; return u ? !/^(W|kW|MW)$/.test(u) : w.st === "ok"; }) });
  }
  // zaehlt diese Flaeche fuer den Strom ins Haus? Nicht, wenn darin der Hausakku stecken kann (der hat seine eigene Linie), und neben einem Wechselrichter-Ausgang nur die Module am Zusatzakku
  _pvInsHaus(f, d) { return !f.offen && !f.grund && (!!f.zusatz || !this._ids(d.rollen.ac_w).length); }
  // was die Flaechen zusammen messen, fuer eine PV ohne eigene Gesamtleistung -> {n (NaN: keine misst gerade), lc, alle, tot: der Zustand der ersten toten}
  _pvGemessen(d, mit) {
    const Z = this._pvZeilen(d).filter((z, i) => mit(d.flaechen[i])), da = Z.filter((z) => isFinite(z.n)), tot = Z.find((z) => z.eid && z.wort && z.wort === WORT[z.st]);
    return { n: da.length ? da.reduce((a, z) => a + z.n, 0) : NaN, lc: lcBeitrag(da.map((z) => [z.n, z.lc]), 5), alle: da.length === d.flaechen.length && !d.flaechen.some((f) => f.dazu), tot: tot ? tot.st : "" };
  }
  // die Rolle f eines Dings; hat eine PV keine eigene Gesamtleistung und misst jede Flaeche ihre Module, sind Verlauf und Tageswerte deren Summe
  _pvRolle(d, f) {
    if (f !== "w" || this._ids(d.rollen.w).length || !this._pvZeigen(d) || this._ids(d.rollen.ac_w).length || !d.flaechen.every((x) => x.ids.length && !x.grund && !x.akku && !x.offen && !x.dazu && !this._pvLies(x.ids).fremd)) return d.rollen[f];
    return { entity_ids: Array.from(new Set([].concat(...d.flaechen.map((x) => x.ids)))), einheit: "W", anzeige: "gesamt" };
  }
  _pvZeilen(d) { return pvFlaechen(d.flaechen, (ids) => this._pvLies(ids)); }
  // was den Unterschied zwischen Summe und Gesamtleistung erklaeren kann (pvSumme um), dazu die Entities dafuer. Der Hausakku kann nur in der Gesamtleistung stecken, wenn sie der
  // Ausgang ist oder die Einrichtung ihn an einem Wechselrichter nennt (auch ueber einen Summen-Sensor, dessen Teile hier niemand kennt).
  _pvUm(d, hf) {
    const dinge = ((this._anzeige && this._anzeige.dinge) || []).filter((q) => q && q.rollen && typeof q.rollen === "object"), eids = [];
    const lies = (q, f) => { const ids = q && q.rollen[f] ? this._ids(q.rollen[f]) : []; eids.push(...ids); if (!ids.length) return NaN; const w = this._pvLies(ids); return w.st === "ok" && !w.fremd ? w.n : NaN; };
    const u = { akku: null, fehlt: false, auf: 0, ab: 0, aufMax: 0, abMax: 0, eids: eids };
    const h = dinge.find((q) => q.platz === "hausakku");
    if (h && (hf === "ac_w" || hf === undefined || d.flaechen.some((f) => f && (f.akku || f.offen || f.grund)))) {
      const l = lies(h, "lade_w"), e = lies(h, "entlade_w"), n = lies(h, "netto_w"), hat = (f) => !!h.rollen[f] && this._ids(h.rollen[f]).length > 0;   // netto_w > 0 gibt ab
      u.akku = isFinite(l) && isFinite(e) ? [Math.max(0, l), Math.max(0, e)] : [Math.max(0, -n), Math.max(0, n)];
      u.fehlt = !hat("netto_w") && !(hat("lade_w") && hat("entlade_w"));
    }
    for (const q of dinge) for (const f of Object.keys(q.rollen)) if ((q.rollen[f] || {}).schluessel === ABZUG_SCHLUESSEL) {
      const n = lies(q, f), pv = lies(dinge.find((p) => p.platz === "pv_zusatzakku"), "w"), hoch = isFinite(pv) ? Math.max(0, pv) : Infinity;   // was er aus der Steckdose laedt, kommt nicht von den Flaechen
      if (n < 0) u.auf += isFinite(pv) && this._pvAbzug(d, hf) ? 0 : Math.min(-n, hoch);   // sonst steckt es schon in der Gesamtleistung (_wert)
      else if (n > 0 && !this._pvAbzug(d, hf)) u.ab += n;   // sonst ist seine Abgabe schon aus der Gesamtleistung heraus
      else if (!isFinite(n)) { u.aufMax += hoch; u.abMax = Infinity; }
    }
    u.aufMax += u.auf; u.abMax += u.ab;
    return u;
  }
  // die Summe gegen die grosse Zahl der Kachel; warnt = der Widerspruch haelt seit zwei Minuten an. Der Beginn haengt am Bild, nicht an der Kachel: Kachel und Fenster teilen ihn.
  _pvVergleich(x, v, Z) {
    const d = x.ding, hf = x.def.hf, r = d.rollen[hf] || {}, w = v ? v.w(hf) : { st: "fehlt", n: NaN }, um = this._pvUm(d, hf), jetzt = Date.now();
    const s = d.flaechen.every((f) => f.dazu) ? null : pvSumme(Z, w.st === "ok" ? pvPlus(w.n * aufEinheit(r.einheit || w.einheit, "W")) : NaN, um), P = this._pvStreit || { ab: 0, zuletzt: 0 }, st = (this._hass && this._hass.states) || {};
    const wann = this._pvEids(d, hf).concat(this._ids(r)).map((id) => Date.parse((st[id] || {}).last_changed)).filter(isFinite);
    // seit wann etwas gilt: seit dem juengsten Messwert hat sich nichts geaendert, also mindestens so lange. Neu gezaehlt wird nach einer Luecke und mit einer neuen Einrichtung.
    const neu = jetzt - P.zuletzt > PV_LUECKE_MS || P.anzeige !== this._anzeige, seit = (an, ab) => (!an ? 0 : ab && !neu ? ab : Math.min(jetzt, wann.length ? Math.max(...wann) : jetzt));
    const reif = (ab) => !!ab && jetzt - ab >= (Math.min(...wann) > ab ? PV_PASST_NACH_MS : PV_PASST_STUMM_MS);
    P.ab = seit(!!s && s.streit, P.ab);
    P.samtAb = seit(!!s && s.samt, P.samtAb);
    if (reif(P.samtAb) || (s && s.samt && hf === "ac_w" && d.flaechen.some((f) => f && f.akku))) P.samtBis = jetzt + PV_PASST_STUMM_MS;   // nennt die Einrichtung den Akku an diesem Ausgang, steckt er sicher darin; sonst (eigenes Akkugeraet?) sagen es nur die Zahlen, und die muessen halten. Der Hinweis auf den Hausakku bleibt danach zehn Minuten, sonst springt die Kachel, wenn der Unterschied um die Grenze pendelt
    else if (neu) P.samtBis = 0;
    P.zuletzt = jetzt;
    P.anzeige = this._anzeige;
    this._pvStreit = P;
    if (s) {
      s.warnt = reif(P.ab);
      s.fehlt = um.fehlt;
      s.hinweis = (s.samt || s.passt) && jetzt < (P.samtBis || 0);
    }
    return s;
  }
  _flaechenZeichnen(x, v) {
    const Z = this._pvZeilen(x.ding), s = x.teilVon ? null : this._pvVergleich(x, v, Z), eigen = (x.teile || []).filter((y) => !y.ruht), O = x.flaechen;
    const teil = (i) => (x.teile || []).find((y) => y.ding._pvTeil.nr.includes(i)), allein = !x.teilVon && x.ding.flaechen.some((f) => f.dazu);
    const T = Z.map((z, i) => [z.name, isFinite(z.n) ? fWs(z.n) : "\u2013", z.wort || z.hinweis || "", isFinite(z.n) && z.n >= 5, teil(i)]).filter((t) => !t[4] || t[4].ruht);   // PV_EINE_KACHEL_V1: was seine eigene Kachel hat, steht hier nicht noch einmal
    const h = s && s.warnt ? (Z.length > 1 ? "Fl\u00e4chen zusammen " : "An der Fl\u00e4che gemessen: ") + fWs(s.summe) + ", das passt nicht zur Zahl oben" : s && s.hinweis ? "Die Zahl oben enth\u00e4lt den Hausakku" : "";
    const S = [eigen.length ? ["Eigene Kachel: " + eigen.map((y) => y.def.name).join(", "), false] : null, h ? [h, !!(s && s.warnt)] : null].filter(Boolean);
    const zeilen = Z.length < 2 && !allein ? [] : T, form = JSON.stringify([zeilen.map((t) => [t[0], t[4] ? t[4].id : ""]), S]), sig = JSON.stringify([zeilen.map((t) => t.slice(1, 4)), form]);
    if (sig === O.sig) return;
    if (form !== O.form) {
      if (!O.sig || O.ort.childElementCount !== zeilen.length + S.length) raffAnstoss = true;   // eine Zeile mehr oder weniger
      O.form = form;
      O.ort.hidden = !zeilen.length && !S.length;
      O.zeilen = zeilen.map((t) => {
        const c = el("div", "fl" + (t[4] ? " teilbar" : "")), w = el("span", "fl-w");
        c.append(el("span", "fl-n", t[0]), w, ...(t[4] ? [this._pvKnopf("trennen", "Eigene Kachel f\u00fcr " + t[4].def.name, () => this._pvHeraus(t[4].id))] : []));
        return { c: c, w: w };
      });
      O.ort.replaceChildren(...O.zeilen.map((z) => z.c), ...S.map((t) => el("div", "fl-summe" + (t[1] ? "" : " ruhig"), t[0])));
    }
    O.sig = sig;
    O.zeilen.forEach((z, i) => {
      const t = zeilen[i];
      setzeText(z.w, t[1]);
      z.c.classList.toggle("aus", !t[3]);
      z.c.title = t[0] + (t[2] ? ": " + t[2] : "");
    });
  }
  _zeichneGruppe(x) {
    const s = this._stand(x);
    x.lc = s.lc;
    setzeZahl(x.el.z, s.zahl);
    const leer = s.st !== "ok";
    if (x.el.z.classList.contains("leer") !== leer) x.el.z.classList.toggle("leer", leer);
    setzeText(x.el.was, s.was);
    setzeText(x.el.wort, s.wort);
    this._teileZeichnen(x, s);
    if (s.ton !== x.tonAlt) {
      if (x.tonAlt) x.knoten.classList.remove("ton-" + x.tonAlt);
      if (s.ton) x.knoten.classList.add("ton-" + s.ton);
      x.tonAlt = s.ton;
    }
  }
  _teileZeichnen(x, s) {   // GRUPPE_ALLES_V1
    x.teile.forEach((t, i) => {
      const sig = JSON.stringify(s.teile[i]);
      if (sig === t.sig) return;
      t.sig = sig;
      t.ort.replaceChildren(...s.teile[i].map(teilZeile));
      raffAnstoss = true;
    });
  }
  _uhrTick() {
    if (!this._modell) return;
    for (const g of this._gruppen) this._teileZeichnen(g.x, this._stand(g.x));
    for (const x of this._modell.ansichten) {
      if (!x.el || !x.el.alter) continue;
      const s = this._stand(x);
      setzeText(x.el.alter, s.st === "fehlt" ? "nicht gefunden" : s.ohneAlter ? "" : seitT(s));
      if (x.flaechen) this._flaechenZeichnen(x, s.v);   // PV_FLAECHEN_ZEIGEN_V1: ein Widerspruch wird auch ohne neuen Messwert zwei Minuten alt
    }
    if (this._dlg) this._dialogWerte();
    this._hausKpis();   // KENNZAHLEN_V1: "heute" und "Plan 2 h alt" wandern mit der Uhr
    this._heuteTakt();   // HEUTE_V1
    this._raffenPruefen();   // KOMPAKT_V1
  }

  // KOMPAKT_V1 (26.11., Nutzer 16:55: "aufm ersten blick seh ich viel zu wenig, das muss also insgesamt gerafft und kompakter werden aber
  // natuerlich sichtbar und aussagekraeftig"): in der gespeicherten Anordnung steht jede Kachel und Marke so hoch wie ihr Inhalt (kleiner
  // oder groesser als gespeichert; der Tank nur groesser, das Hausnetz bleibt), alles darunter rueckt um genau das Gewonnene bzw. Fehlende nach --
  // jeder Abstand der Anordnung bleibt. Nur Anzeige, nichts wird gespeichert; im Bearbeiten-Modus nicht (dort steht, was gespeichert wird).
  // Hoehe des Inhalts je Stueck (Hoehe "auto" schlaegt die feste Hoehe der Kachel im Stil; einmal schreiben, einmal lesen)
  _bedarf(st) {
    const h = st.map((s) => s.k.style.height);
    st.forEach((s) => { if (s.id !== "hausnetz") s.k.style.height = "auto"; });
    const n = st.map((s) => (s.id === "hausnetz" ? null : Math.max(s.k.classList.contains("chip") ? 0 : RAFF_MIN_PX, Math.ceil(s.k.getBoundingClientRect().height))));
    st.forEach((s, i) => { s.k.style.height = h[i]; });
    if (this._kopfZiel) {   // KENNZAHLEN_V1: Kennzahlen einer Reihe sind gleich hoch
      const kpi = (s) => s.k.classList.contains("kpi"), je = new Map();
      st.forEach((s, i) => { if (kpi(s)) je.set(s.k.style.top, Math.max(je.get(s.k.style.top) || 0, n[i])); });
      st.forEach((s, i) => { if (kpi(s)) n[i] = je.get(s.k.style.top); });
    }
    return n;
  }
  _raffen(auchBearbeiten) {
    if ((this._bearbeiten && !auchBearbeiten) || !this._bild.classList.contains("frei")) return false;
    const st = this._stuecke();
    const R = st.map((s) => ({ l: parseFloat(s.k.style.left) || 0, t: parseFloat(s.k.style.top) || 0, w: parseFloat(s.k.style.width) || 0,
      h: parseFloat(s.k.style.height) || 0 }));
    const n = this._bedarf(st);
    this._raffSig = n.join(",");
    // der Tank (Puffer, Warmwasser) ist ein Bild: er waechst, wenn sein Inhalt mehr braucht, wird aber nie kleiner als gespeichert
    const H = R.map((r, i) => (n[i] === null ? r.h : st[i].k.classList.contains("tank") ? Math.max(r.h, n[i]) : n[i]));
    // Verschiebung je Stueck: das Groesste aus (Verschiebung + Hoehenaenderung) der Stuecke, die waagrecht ueberlappen und ganz darueber stehen
    const ord = R.map((r, i) => i).sort((a, b) => R[a].t - R[b].t || R[a].l - R[b].l);
    const d = R.map(() => 0);
    // REIHEN_V1: je Reihe (gleiche Oberkante) dieselbe Verschiebung -- das Groesste ihrer Glieder; eine Reihe bleibt gerade
    for (const r of reihenBilden(R, st.map((s) => s.id === "hausnetz"))) {
      let dr = null;   // auch nach oben (Inhalt darueber kleiner geworden)
      for (const i of r.m) {
        let v = null;
        for (const j of ord) {
          if (j === i) continue;
          const a = R[j], b = R[i];
          if (a.t + a.h > b.t + 4 || a.t >= b.t) continue;                 // nicht darueber
          if (a.l + a.w <= b.l + 4 || b.l + b.w <= a.l + 4) continue;       // waagrecht ohne Ueberlappung
          const w = d[j] + (H[j] - a.h);
          if (v === null || w > v) v = w;
        }
        const vi = v === null ? 0 : v;
        dr = dr === null ? vi : Math.max(dr, vi);
      }
      for (const i of r.m) d[i] = dr;
    }
    let unten = 0;
    st.forEach((s, i) => { this._rechteck(s.k, R[i].l, R[i].t + d[i], R[i].w, H[i]); unten = Math.max(unten, R[i].t + d[i] + H[i]); });
    this._bild.style.height = Math.ceil(unten + 16) + "px";
    return true;
  }
  // mit der Uhr (30 s): hat sich ein Inhalt in der Hoehe geaendert, neu stellen
  // alles neu zeichnen; kommt oder geht dabei eine Zeile, passen die Kacheln ihre Hoehe sofort an
  _allesNeu() {
    this._aktualisieren(true);
    if (raffAnstoss) { raffAnstoss = false; this._raffenPruefen(); this._planeWege(); }
  }
  _raffenPruefen() {
    if (this._zug || this._speichertGerade || !this._bild || !this._bild.classList.contains("frei") || !this._modell || !this._bild.clientWidth) return;
    const n = this._bedarf(this._stuecke()).join(",");
    if (n !== this._raffSig) this._anordnungAnwenden();
  }

  // ---- Fluesse: Zustand ----
  _ansicht(id) { return this._modell.ansichten.find((x) => x.id === id) || null; }
  _flussZustand(k) {
    // liefert {p (W, von->nach), farbe}
    if (k.gruppe) {   // GRUPPE_V1: die Summe der Stiche der Teile (Richtung Teil -> Schiene); ein unbekannter Teil macht sie unbekannt
      let p = 0, akku = false, farbe = "", best = -1;
      for (const t of k.teile) {
        const zt = this._flussZustand(t);
        if (zt.ohne) continue;
        const pt = t.nach === "hausnetz" ? zt.p : -zt.p;
        p += pt;
        akku = akku || !!zt.akku;
        if (isFinite(pt) && Math.abs(pt) > best) { best = Math.abs(pt); farbe = zt.farbe; }
      }
      return { p: p, farbe: farbe || "blau", akku: akku };
    }
    if (k.nach === "#haus") {   // HAUS_STICH_V1: ohne die Geraete, die Haus gesamt schon enthaelt und die einen eigenen Stich haben
      const x = this._ansicht("#haus");
      const hw = x ? this._stand(x).p : NaN;
      return { p: isFinite(hw) ? Math.max(0, hw - this._hausDoppelt(x, k, hw)) : NaN, farbe: "blau" };
    }
    if (k.seite === "waerme") {
      const q = this._ansicht(k.von), z = this._ansicht(k.nach);
      if (!q || !z || !q.ding || !z.ding) return { p: NaN, farbe: "orange" };
      const vq = this._v(q.ding, q.def), vz = this._v(z.ding, z.def);
      let aktiv = null;
      if (FLUSS_WAERME[q.ding.platz]) {
        aktiv = FLUSS_WAERME[q.ding.platz](vq);
        if (!aktiv && this._ladeMerk) delete this._ladeMerk[k.von];
        const zu = aktiv ? this._ladeZiel(k.von) : null;
        if (zu !== null) aktiv = zu === k.nach;
      }
      else if (z.ding.klasse === "gebaeude") aktiv = waermeZiel(vz);
      let strich = null;   // zum Gebaeude: Farbe nach der Vorlauftemperatur (wie das alte Bild)
      if (z.ding.klasse === "gebaeude") { const tv = isFinite(vz.n("vorlauf_c")) ? vz.n("vorlauf_c") : vz.n("vorlauf_soll_c"); if (isFinite(tv)) strich = tempFarbe(tv); }
      return { p: aktiv === null ? NaN : aktiv ? 1500 : 0, farbe: ({ waermepumpe: "violett", heizstab: ((q.ding.strom && q.ding.strom.in) || q.ding.sache) === "wwstrom" ? "rosa" : "pink", holzkessel: "braun", heizkessel: "braun", solarthermie: "gelb" })[q.ding.platz] || "orange", nennwert: true, strich: strich };
    }
    const dingEnde = k.von === "hausnetz" ? k.nach : k.von;
    const x = this._ansicht(dingEnde);
    if (!x || !x.ding) return { p: NaN, farbe: "blau" };
    const v = this._v(x.ding, x.def);
    const platz = x.ding.platz;
    let p;   // Richtung von -> nach
    if (x.teilVon) return { p: x.ruht ? 0 : this._pvZeilen(x.ding).reduce((a, z) => a + z.n, 0), farbe: "gelb" };   // PV_EINE_KACHEL_V1
    if (k.feld === "flaechen") {   // PV_EINE_KACHEL_V1
      const g = this._pvGemessen(x.ding, (f) => this._pvInsHaus(f, x.ding));
      if (!isFinite(g.n) && !g.tot) return { p: NaN, farbe: "gelb", ohne: true };   // kein Sensor nennt eine Leistung
      p = g.n;
    } else if (k.feld) p = v.n(k.feld);
    else if (FLUSS_ZUM_NETZ[platz]) { const zn = FLUSS_ZUM_NETZ[platz](v); p = k.von === "hausnetz" ? -zn : zn; }
    else p = NaN;
    let farbe = "blau";
    if (platz === "netz") farbe = p > 0 ? "rot" : "gelb";
    else if (platz === "pv" || platz === "pv_zusatzakku") farbe = "gelb";
    else if (platz === "hausakku" || platz === "zusatzakku") farbe = "gruen";
    else if (platz === "auto") farbe = "tuerkis";
    return { p: p, farbe: farbe, netz: platz === "netz", akku: platz === "hausakku" || platz === "zusatzakku" };
  }
  // LADEWEG_V1 (27.12.2026, Nutzer: "Er zeigt an, dass er gleichzeitig in den grossen und in den Warmwasserspeicher fuellt"): wohin die Waerme eines Erzeugers geht,
  // der das Warmwasser und noch ein zweites Ziel hat -> id des Ziels, null = nur ein Ziel. Die Grenze kommt aus der Einrichtung (bis_c an der Kante) und ist die,
  // nach der der Plan rechnet: ist das Warmwasser so warm, geht die Waerme weiter. Gemessen wird wie im Plan (unten, sonst oben). Holz und Sonne: ohne Messwert gilt, was
  // der Plan dann annimmt (ohne_ww). Waermepumpe und Heizkessel laden nach Solltemperatur: unter ab_c das Warmwasser, ab bis_c das andere Ziel; dazwischen und ohne
  // Messwert zaehlt, womit sie angefangen haben, sonst der Heizkreis (steht er, bleibt nur das Warmwasser), sonst "" = unbekannt, dann leuchtet keine Linie.
  // Ein Erzeuger, der kaelter ist als das Warmwasser, waermt es nicht.
  _ladeZiel(von) {
    const K = this._kanten.filter((k) => k.seite === "waerme" && k.von === von);
    const ww = K.find((k) => isFinite(k.bisC)), sonst = K.find((k) => k !== ww);
    if (!ww || !sonst) return null;
    const qx = this._ansicht(von), sagt = qx && qx.ding ? this._v(qx.ding, qx.def).s("ww_laedt") : null;   // LADEWEG_V2: der Erzeuger sagt es selbst
    if (sagt === "on" || sagt === "off") return sagt === "on" ? ww.nach : sonst.nach;
    const grad = (id, F) => { const x = this._ansicht(id); if (!x || !x.ding) return NaN; const v = this._v(x.ding, x.def), f = F.find((g) => v.hat(g)); return f ? v.n(f) : NaN; };
    const mess = grad(ww.nach, ["unten_c", "oben_c", "c"]), solltemp = isFinite(ww.abC);
    const kreis = () => {   // heizt der Erzeuger das Haus direkt: laeuft dessen Heizkreis? null = unbekannt
      const x = this._ansicht(sonst.nach);
      if (!x || !x.ding || x.ding.klasse !== "gebaeude") return null;
      const v = this._v(x.ding, x.def);
      return ["vorlauf_soll_c", "pumpe"].some((f) => v.hat(f) && v.s(f) === null) ? null : waermeZiel(v);   // stumm ist nicht aus
    };
    const h = solltemp ? kreis() : null;
    const M = this._ladeMerk || (this._ladeMerk = {}), offen = h === true ? sonst.nach : "";
    if (h === false) return (M[von] = ww.nach);
    if (!isFinite(mess)) return solltemp ? offen : ww.ohneWw ? ww.nach : sonst.nach;
    const q = grad(von, ["kollektor_c", "kessel_c"]), p = grad(sonst.nach, ["unten_c"]);
    if (mess >= ww.bisC) return (M[von] = sonst.nach);
    if (q <= mess && !(q <= p)) return sonst.nach;   // kein Merker: beim Anheizen ist jeder Kessel kaelter
    if (mess > ww.abC) return M[von] || offen;
    return (M[von] = ww.nach);
  }
  _ladeWort(von) {
    const id = this._ladeZiel(von), x = id ? this._ansicht(id) : null;
    return !x || !x.ding ? "" : x.ding.id === "haus" || x.ding.klasse === "gebaeude" ? "heizt das Haus" : "l\u00e4dt " + (LADE_WORT[x.ding.platz || x.ding.id.replace("gezeigt_", "")] || x.def.name);
  }
  // HAUS_STICH_V1 (21.12.2026, Nutzer: "die Stromflussgrafik passt nicht"; gemessen: Haus gesamt 3,9 kW enthaelt die WP 2,0 kW, die ihren eigenen
  // Stich hat -> die WP stand zweimal auf der Schiene, der Ausgleich unten stauchte alles, PV schien allein die WP zu speisen): Leistung (W), die
  // der Stich "Verbrauch" weglassen muss = Summe der Strom-Stiche von WP, Heizstab und Auto, die in Haus gesamt schon stecken. Woher das
  // bekannt ist: 1. der Grundlast-Rechner nennt in teile.abzug_je, was er von Haus gesamt abzieht (Schluessel der Rolle) -- genau das steckt
  // darin; 2. ohne ihn die Bilanz der Schiene: abziehen, wenn Haus gesamt ohne die Geraete besser zu dem passt, was die anderen Stiche
  // einspeisen. Unbekannt -> 0 (wie vorher).
  // HAUS_GESAMT_V1: Haus gesamt (W) -- die Rolle w (Vorlage des Standorts); wo es sie nicht gibt, die Bilanz des Grundlast-Rechners (teile.bus_w: Netz + PV +
  // Akku), sonst null
  _passtNicht(x) {   // BILANZ_V1 (grundlast.py V19): die gemessenen Geraete ziehen mehr, als aus Netz, PV und Akku uebrig bleibt -- dann nennt der Rechner keinen Verbrauch
    const o = ((this._hass && this._hass.states) || {})[this._ids(x.ding.rollen.grundlast)[0]];
    return !!o && o.state === "unknown" && String((o.attributes || {}).status || "").indexOf("PASST NICHT") === 0;
  }
  _hausGesamt(x) {
    if (this._ids(x.ding.rollen.w).length) return this._wert(x.ding, "w");
    if (!this._ids(x.ding.rollen.grundlast).length) return null;
    const gl = this._wert(x.ding, "grundlast");
    const o = ((this._hass && this._hass.states) || {})[gl.eid], t = o && o.attributes && o.attributes.teile;
    const n = gl.st === "ok" && t && typeof t === "object" && typeof t.bus_w === "number" ? t.bus_w : NaN;
    return isFinite(n) ? { st: "ok", n: Math.max(0, n), lc: gl.lc } : null;
  }
  // NETZ_WENIG_V1: was Sonne und Akkus gerade in die Schiene geben (W); unbekannte Stiche zaehlen nicht mit, Gruppen je Teil
  // PV_EINE_KACHEL_V1: die Module am Zusatzakku gehoeren in die PV-Kachel. Nimmt ihr Ding aus der Liste und haengt es an das der PV; stehen sie dort noch nicht als Flaeche, kommen
  // sie dazu. -> je Wechselrichter ein Ding fuer seine eigene Kachel (erst ab zweien)
  _pvZusammen(dinge) {
    this._pvPaar = null;
    this._pvZusatzIds = null;
    this._pvKante = null;
    this._namenGilt = null;
    const hat = (d) => Object.keys(d.rollen).some((f) => this._ids(d.rollen[f]).length), P = dinge.find((d) => d.platz === "pv" && (hat(d) || this._pvZeigen(d))), Z = P && dinge.find((d) => d.platz === "pv_zusatzakku");
    this._pvDing = P || null;
    if (!P) return [];
    if (Array.isArray(P.flaechen)) P.flaechen = P.flaechen.filter((f) => f && Array.isArray(f.nr) && f.nr.length && Array.isArray(f.ids));
    if (Z) {
      dinge.splice(dinge.indexOf(Z), 1);
      this._pvPaar = [Z.id, P.id];
      this._namenGilt = namenPv(this._namen, Z.id, P.id, ["quer", "hoch"].some((a) => (((this._anordnungRoh || {})[a] || {}).gruppen || []).some((g) => g.includes(Z.id) && g.includes(P.id))));
      P._zusatz = Z;
      const ids = this._ids(Z.rollen.w), F = P.flaechen || [], da = this._pvZusatzNr(F, ids);
      this._pvZusatzIds = ids;
      if (da.length) P.flaechen = F.map((f, n) => (da.includes(n) ? Object.assign({}, f, { zusatz: true }) : f));
      else if (ids.length) P.flaechen = F.concat({ nr: ["zusatz"], namen: { dachzusatz_name: this._namen[Z.id] || "Am Zusatzakku" }, ids: ids, zusatz: true, dazu: !F.length });
    }
    const F = P.flaechen || [], misst = (f) => this._ids(P.rollen[f]).length > 0;
    if (!misst("w") && F.some((f) => f.ids.length && this._pvInsHaus(f, P))) this._pvKante = { von: P.id, nach: "hausnetz", seite: "strom", feld: "flaechen" };   // das Modell legt die Kante nur mit einer Gesamtleistung an
    this._pvIds = F.map((f) => f.ids).concat([this._pvZusatzIds || []]).reduce((a, x) => a.concat(x), []);
    this._pvQuellen = this._pvQuellenSig();
    const T = pvTeile(F);
    if (T.length < 2 && !(T.length && T[0].zusatz && (P.flaechen.length > 1 || P.flaechen[0].dazu) && (misst("w") || misst("ac_w")))) return [];   // allein nur, wenn die PV-Kachel dann noch eine Zahl hat
    return T.map((t) => {
      const F = t.nr.map((n) => P.flaechen[n]), ids = Array.from(new Set([].concat(...F.map((f) => f.ids))));
      const w = F.some((f) => f.akku) ? {} : { w: { entity_ids: ids, einheit: "W", anzeige: "Leistung jetzt" } }, r = t.zusatz ? Object.assign({}, Z.rollen) : {};
      delete r.w;
      return { id: t.id, art: "quelle", platz: "pv_teil", klasse: "quelle", seite: "strom", name: (t.zusatz && this._namen[Z.id]) || t.name, text: t.name, rollen: Object.assign(w, r), flaechen: F, _pvTeil: t, _folge: P._folge };
    });
  }
  // an welcher Stelle der Flaechen die Module am Zusatzakku schon stehen, sonst []: derselbe Sensor, oder einer rechnet mit dem anderen
  _pvZusatzNr(F, ids) {
    const alle = this._quellen(ids);
    return F.map((f, i) => (f && Array.isArray(f.ids) && this._quellen(f.ids).some((id) => alle.includes(id)) ? i : -1)).filter((i) => i >= 0);
  }
  _pvQuellenSig() { return JSON.stringify(this._pvIds.map((id) => this._quellen([id]))); }
  // die Entities samt denen, aus denen sie gerechnet sind: ein umgerechneter Sensor nennt sie in normierung, eine Gruppe in Home Assistant im Attribut entity_id
  _quellen(ids) {
    const st = (this._hass && this._hass.states) || {}, N = (this._anzeige || {}).normierung || {}, out = new Set(ids);
    for (const id of out) {
      const von = gruppenGlieder(id, st[id]);
      for (const m of (JSON.stringify(N[id] || null).match(/"sensor\.[a-z0-9_]+"/g) || []).map((q) => q.slice(1, -1)).concat(von)) if (typeof m === "string") out.add(m);
    }
    return Array.from(out);
  }
  _eigenW() {
    let s = 0;
    for (const k of this._kanten || []) {
      if (k.seite !== "strom" || k.gruppe || k.nach === "#haus" || (k.von !== "hausnetz" && k.nach !== "hausnetz")) continue;
      const z = this._flussZustand(k), p = k.nach === "hausnetz" ? z.p : -z.p;
      if (!z.netz && p > 0) s += p;
    }
    return s;
  }
  _hausDoppelt(x, hk, hw) {
    if (!this._hausGesamt(x)) return this._wwImHaus(x);   // ohne Rolle w: Summe der Haus-Geraete, nie mit WP/Heizstab/Auto
    const eigen = [];
    for (const k of this._kanten) {
      if (k === hk || k.seite !== "strom" || k.gruppe) continue;
      const id = k.von === "hausnetz" ? k.nach : k.nach === "hausnetz" ? k.von : null;
      const a = id ? this._ansicht(id) : null;
      if (!a || !a.ding || !(istWasser(a) || !k.feld && HAUS_DOPPELT_PLATZ.has(a.ding.platz))) continue;   // WW_STROM_V1: das Warmwasser hat seinen eigenen Stich
      const z = this._flussZustand(k);
      const zieht = k.von === "hausnetz" ? z.p : -z.p;   // was das Geraet aus der Schiene nimmt
      if (isFinite(zieht) && zieht > 0) eigen.push({ ding: a.ding, w: zieht });
    }
    if (!eigen.length) return 0;
    const je = this._hausAbzugJe(x);
    if (je) {
      let w = 0;
      for (const e of eigen) {
        const r = e.ding.rollen || {};
        if (istWasser({ ding: e.ding, def: this._ansicht(e.ding.id).def }) || Object.keys(r).some((f) => r[f] && typeof r[f].schluessel === "string" && Object.prototype.hasOwnProperty.call(je, r[f].schluessel))) w += e.w;
      }
      return w;
    }
    // 2. Bilanz: was alle anderen Stiche (ohne Verbrauch) netto einspeisen, muss der Verbrauch nehmen
    // (nur mit gemessenem Netz: ohne Netz-Stich fehlt der Bilanz eine Quelle)
    const P = this._pvDing;   // PV_EINE_KACHEL_V1: ist von der PV nur ein Teil bekannt, sagt die Bilanz nichts
    if (P && !this._ids(P.rollen.w).length && !this._ids(P.rollen.ac_w).length && !(this._pvZeigen(P) && this._pvGemessen(P, (f) => this._pvInsHaus(f, P)).alle)) return 0;
    let rest = 0, netz = false;
    for (const k of this._kanten) {
      if (k === hk || k.seite !== "strom" || k.inGruppe || (k.von !== "hausnetz" && k.nach !== "hausnetz")) continue;
      const z = this._flussZustand(k);
      if (!isFinite(z.p)) { const a = this._ansicht(k.nach); if (istWasser(a) || a && a.ding && (a.ding.art === "gezeigt" || HAUS_DOPPELT_PLATZ.has(a.ding.platz))) continue; return 0; }   // WW_STROM_V1, ZAEHLER_TOT_V1: ein stummer Verbraucher zieht hoechstens Strom. Steckt er in Haus gesamt, stimmt die Bilanz genau, sonst liegt sie nur noch hoeher: die Antwort bleibt dieselbe
      if (z.netz) netz = true;
      rest += k.nach === "hausnetz" ? z.p : -z.p;
    }
    if (!netz) return 0;
    const g = eigen.reduce((a, e) => a + e.w, 0);
    if (hw < g) return 0;   // kleiner als die Geraete: kann sie nicht enthalten
    return Math.abs(rest - (hw - g)) < Math.abs(rest - hw) ? g : 0;
  }
  _wwImHaus(x) {   // WW_STROM_V1: was die Kachel Warmwasser zeigt und die Summe der gemessenen Geraete schon enthaelt
    const E = new Set(x.geraete.reduce((a, d) => a.concat(this._ids(d.rollen.w)), [])), y = this._modell.ansichten.find((z) => istWasser(z) && this._ids(z.ding.rollen.w).length);
    const L = y && this._kanten.some((k) => k.nach === y.id && k.seite === "strom") ? this._ids(y.ding.rollen.w).filter((e) => E.has(e)) : [];
    const w = L.length ? this._wert({ id: y.id, rollen: { w: { entity_ids: L, einheit: "W", betrag: L.length > 1 } } }, "w") : null;
    return w && w.st === "ok" ? Math.max(0, w.n) : 0;
  }
  // teile.abzug_je des Grundlast-Rechners (Rolle grundlast des Hauses), ohne die Haus-Geraete ("verbraucher ..."); null, wenn nicht lesbar
  _hausAbzugJe(x) {
    if (!x.ding.rollen.grundlast || !this._ids(x.ding.rollen.grundlast).length) return null;
    const gl = this._wert(x.ding, "grundlast");
    if (gl.st !== "ok") return null;
    const o = ((this._hass && this._hass.states) || {})[gl.eid];
    const at = (o && o.attributes) || {};
    const je = at.teile && at.teile.abzug_je;
    if (!je || typeof je !== "object" || Array.isArray(je) || String(at.status || "").indexOf("AUSFALL") >= 0) return null;
    const o2 = {};
    for (const k of Object.keys(je)) if (k.indexOf("verbraucher ") !== 0) o2[k] = je[k];
    return o2;
  }
  _fluesse(betroffen) {
    // HAUS_STICH_V1: der Stich Verbrauch haengt auch an den anderen Strom-Stichen -- neu, sobald einer von ihnen betroffen ist
    const stromNeu = !!betroffen && this._kanten.some((k) => k.seite === "strom" && k.nach !== "#haus" && (betroffen.has(k.von) || betroffen.has(k.nach)
      || (k.gruppe && k.gruppe.glieder.some((m) => betroffen.has(m.id)))));
    for (const k of this._kanten) {
      if (betroffen && !(stromNeu && k.nach === "#haus") && !betroffen.has(k.von) && !betroffen.has(k.nach) && !(k.gruppe && k.gruppe.glieder.some((m) => betroffen.has(m.id)))) {
        // Waerme-Kanten haengen an beiden Enden; Strom an seinem Ding -- beides ist von/nach
        continue;
      }
      const z = this._flussZustand(k);
      let richtung = "aus";
      if (isFinite(z.p)) {
        if (z.netz) richtung = z.p > SCHWELLE_NETZ_BEZUG_W ? "vor" : z.p < -SCHWELLE_W ? "rueck" : "aus";
        else if (z.nennwert) richtung = z.p > 0 ? "vor" : "aus";
        else { const sw = z.akku ? SCHWELLE_AKKU_FLUSS_W : SCHWELLE_W; richtung = z.p > sw ? "vor" : z.p < -sw ? (k.beide ? "rueck" : "aus") : "aus"; }
      }
      const cls = "fluss f-" + z.farbe + (richtung === "aus" ? " aus" : richtung === "rueck" ? " rueck" : "");
      if (cls !== k.cls) { k.fluss.setAttribute("class", cls); k.cls = cls; }
      // fuer die Schiene: Leistung, die diese Kante in die Schiene speist (> 0) oder ihr entnimmt (< 0); 0, wenn ihr Stich nicht laeuft
      k.rein = richtung === "aus" || k.seite !== "strom" ? 0 : (k.nach === "hausnetz" ? z.p : k.von === "hausnetz" ? -z.p : 0);
      k.farbe = z.farbe;
      const strich = z.strich || "";
      if (strich !== (k.strich || "")) { k.fluss.style.stroke = strich; k.strich = strich; }
      if (richtung !== "aus") {
        const frac = z.nennwert ? 0.15 : Math.min(Math.abs(z.p), FLUSS_REF_W) / FLUSS_REF_W;
        const fs = flussStil(frac), d = fs.d;   // FLUSS_STIL_V1
        if (k.dauer !== d) { k.fluss.style.setProperty("--d", d); k.dauer = d; }
        k.fs = fs;
      }
    }
    for (const k of this._kanten) this._flussBreite(k);   // SPUREN_V1: haengt auch daran, was nebenan fliesst
    this._schieneFluss();
  }
  // Strom auf der Schiene: je Abschnitt die Leistung, die ueber ihn laeuft, ihre Richtung und die Quelle mit dem groessten Anteil
  _schieneFluss() {
    const K = this._schKnoten || [], S = this._schSeg || [];
    if (!K.length || !S.length) return;
    const p = K.map((kn) => kn.kanten.reduce((a, k) => a + (isFinite(k.rein) ? k.rein : 0), 0));
    let ein = 0, ab = 0;
    for (const v of p) { if (v > 0) ein += v; else ab -= v; }
    // Messungen gehen nie genau auf: die groessere Seite wird auf die kleinere skaliert, damit an den Enden nichts uebrig bleibt
    const fe = ein > 0 && ab > 0 ? Math.min(1, ab / ein) : 0, fa = ein > 0 && ab > 0 ? Math.min(1, ein / ab) : 0;
    const q = p.map((v) => (v > 0 ? v * fe : v * fa));
    const F = [];   // F[i]: Leistung von Knoten i nach i+1 (> 0) bzw. zurueck (< 0)
    let lauf = 0;
    for (let i = 0; i < K.length - 1; i++) { lauf += q[i]; F.push(lauf); }
    const memo = {};
    const anteile = (m) => { let s = 0; for (const f of Object.keys(m)) s += m[f]; const o = {}; if (s > 0) for (const f of Object.keys(m)) o[f] = m[f] / s; return o; };
    const mixKnoten = (i) => {
      if (memo[i]) return memo[i];
      const m = {};
      const dazu = (o, w) => { for (const f of Object.keys(o)) m[f] = (m[f] || 0) + o[f] * w; };
      for (const k of K[i].kanten) if (k.rein > 0) m[k.farbe] = (m[k.farbe] || 0) + k.rein * fe;
      if (i > 0 && F[i - 1] > 0) dazu(anteile(mixKnoten(i - 1)), F[i - 1]);
      if (i < K.length - 1 && F[i] < 0) dazu(anteile(mixKnoten(i + 1)), -F[i]);
      memo[i] = m;
      return m;
    };
    const staerkste = (m) => { let farbe = null, best = 0; for (const c of Object.keys(m)) if (m[c] > best) { best = m[c]; farbe = c; } return farbe; };
    // ein Stich, der aus der Schiene nimmt, traegt die Farbe dessen, was an seinem Anschluss ankommt (PV-Strom bleibt gelb bis ins Geraet)
    for (let i = 0; i < K.length; i++) {
      for (const k of K[i].kanten) {
        if (!(k.rein < 0) || !k.fluss) continue;
        const farbe = staerkste(mixKnoten(i)) || k.farbe;
        const cls = k.cls.replace(/f-[a-z]+/, "f-" + farbe);
        if (cls !== k.cls) { k.fluss.setAttribute("class", cls); k.cls = cls; }
      }
    }
    for (let i = 0; i < S.length; i++) {
      const f = F[i], s = S[i];
      let cls = "fluss sch aus";
      if (isFinite(f) && Math.abs(f) > SCHWELLE_W) {
        const farbe = staerkste(mixKnoten(f > 0 ? i : i + 1)) || "blau";
        cls = "fluss sch f-" + farbe + (f < 0 ? " rueck" : "");
        const fs = flussStil(Math.min(Math.abs(f), FLUSS_REF_W) / FLUSS_REF_W), d = fs.d;   // FLUSS_STIL_V1
        if (s.dauer !== d) { s.el.style.setProperty("--d", d); s.dauer = d; }
        const sig = fs.b + "/" + fs.s + "/" + fs.l;
        if (s.stil !== sig) { s.el.style.setProperty("--es-fb", fs.b + "px"); s.el.style.setProperty("--es-fs", fs.s + "px"); s.el.style.setProperty("--es-fl", fs.l + "px"); s.stil = sig; }
      }
      if (cls !== s.cls) { s.el.setAttribute("class", cls); s.cls = cls; }
    }
  }

  // ---- Fluesse: Wege (nach dem Layout, neu bei Groessenwechsel) ----
  _wege() {
    if (!this._modell || !this._bild) return;
    const basis = this._bild.getBoundingClientRect();
    if (!basis.width) return;
    const rect = (e) => {
      const r = e.getBoundingClientRect();
      if (!r.width && !r.height) return null;
      const l = r.left - basis.left, t = r.top - basis.top;
      return { l: l, t: t, r: l + r.width, b: t + r.height, w: r.width, h: r.height, cx: l + r.width / 2, cy: t + r.height / 2 };
    };
    const R = new Map();
    for (const x of this._modell.ansichten) if (x.knoten) { const q = rect(x.knoten); if (q) R.set(x.id, q); }
    for (const g of this._gruppen) { const q = rect(g.x.knoten); if (q) R.set(g.x.id, q); }
    if (this._leiste) { const q = rect(this._leiste); if (q) R.set("hausnetz", q); }
    if (this._kpiOrt) for (const k of this._kpiAlle()) if (!k.hidden) { const q = rect(k); if (q) R.set(k.getAttribute("data-ding"), q); }   // KPI_STUECK_V1: Wege meiden sie
    const nahe = new Map(), sperren = [];
    for (const k of this._kanten) {
      const S = R.get(k.von), T = R.get(k.nach);
      const n = S && T ? direkt(S, T) : null;
      if (!n) continue;
      nahe.set(k, n);
      sperren.push({ l: Math.min(n[0][0], n[1][0]) - WEG_SPERRE, r: Math.max(n[0][0], n[1][0]) + WEG_SPERRE,
        t: Math.min(n[0][1], n[1][1]) - WEG_SPERRE, b: Math.max(n[0][1], n[1][1]) + WEG_SPERRE });
    }
    const G = gitter(Array.from(R.values()), basis.width, basis.height, sperren);
    const ports = new Map();
    const port = (id) => { if (!ports.has(id)) ports.set(id, R.has(id) ? anschluesse(G, R.get(id), id === "hausnetz") : []); return ports.get(id); };
    const abstand = (k) => { const a = R.get(k.von), b = R.get(k.nach); return a && b ? Math.abs(a.cx - b.cx) + Math.abs(a.cy - b.cy) : 1e9; };
    const folge = this._kanten.slice().sort((a, b) => (a.seite === b.seite ? abstand(a) - abstand(b) : a.seite === "strom" ? -1 : 1));
    const W = new Map();
    for (const k of folge) {
      const S = R.get(k.von), T = R.get(k.nach), p = S && T ? nahe.get(k) || suche(G, port(k.von), port(k.nach), ["von:" + k.seite + ":" + k.von, "nach:" + k.seite + ":" + k.nach]) : null;
      if (p) W.set(k, { k: k, p: p, S: S, T: T });
    }
    spuren(Array.from(W.values()), Array.from(R.values()), [basis.width, basis.height]);   // SPUREN_V1
    for (const k of folge) {
      let d = "";
      const S = R.get(k.von), T = R.get(k.nach), w = W.get(k);
      k.spur = w || null;
      if (S && T) {
        if (w) d = pfad(w.p);
        else {   // kein Weg auf dem Gitter (Kacheln stossen aneinander): gerade Verbindung der naechsten Kanten
          const x = Math.max(Math.min(S.cx, T.r), T.l), y = Math.max(Math.min(S.cy, T.b), T.t);
          const x0 = Math.max(Math.min(x, S.r), S.l), y0 = Math.max(Math.min(y, S.b), S.t);
          d = "M" + r1(x0) + " " + r1(y0) + " L" + r1(x) + " " + r1(y);
        }
      }
      setzeAttr(k.rohr, "d", d || "M0 0");
      setzeAttr(k.fluss, "d", d || "M0 0");
      const z = d ? d.match(/-?\d+(\.\d+)?/g).map(Number) : null;   // Anschluss an der Schiene: Anfang bzw. Ende des Wegs
      k.anSchiene = !z ? null : k.von === "hausnetz" ? [z[0], z[1]] : k.nach === "hausnetz" ? [z[z.length - 2], z[z.length - 1]] : null;
    }
    for (const k of this._kanten) this._flussBreite(k);
    this._schieneWege(R.get("hausnetz"));
  }
  _flussBreite(k) {   // SPUREN_V1: neben einer fliessenden Linie nie breiter als die Spur; eine ruhende darf er am Rand ueberdecken, nie ueber ihre Mitte hinaus
    if (!k.fs) return;
    let b = k.fs.b;
    if (k.spur) { b = Math.min(b, 2 * k.spur.rand); for (const [w, d] of k.spur.neben) b = Math.min(b, w.k.cls.endsWith(" aus") ? 2 * d - 1 : d - 0.5); }
    b = r1(Math.max(GESTALT.fluss_min_px, b));
    const sig = b + "/" + k.fs.s + "/" + k.fs.l;
    if (k.stil === sig) return;
    k.fluss.style.setProperty("--es-fb", b + "px"); k.fluss.style.setProperty("--es-fs", k.fs.s + "px"); k.fluss.style.setProperty("--es-fl", k.fs.l + "px"); k.stil = sig;
  }
  // Schiene: Rohr und je ein Abschnitt zwischen zwei benachbarten Anschluessen (waagrecht am Desktop, senkrecht am Handy)
  _schieneWege(Q) {
    if (!this._schRohr || !this._schGruppe) return;
    this._schSeg = [];
    this._schKnoten = [];
    this._schGruppe.replaceChildren();
    if (!Q) { setzeAttr(this._schRohr, "d", "M0 0"); return; }
    const quer = Q.w >= Q.h;
    const rand = (quer ? Q.h : Q.w) / 2;
    const a0 = (quer ? Q.l : Q.t) + rand, a1 = (quer ? Q.r : Q.b) - rand;
    const pt = (c) => (quer ? r1(c) + " " + r1(Q.cy) : r1(Q.cx) + " " + r1(c));
    setzeAttr(this._schRohr, "d", "M" + pt(a0) + " L" + pt(a1));
    const nach = new Map();
    for (const k of this._kanten) {
      if (!k.anSchiene) continue;
      const c = Math.round(Math.max(a0, Math.min(a1, quer ? k.anSchiene[0] : k.anSchiene[1])));
      if (!nach.has(c)) nach.set(c, []);
      nach.get(c).push(k);
    }
    const cs = Array.from(nach.keys()).sort((x, y) => x - y);
    this._schKnoten = cs.map((c) => ({ c: c, kanten: nach.get(c) }));
    for (let i = 0; i < cs.length - 1; i++) {
      const e = svgEl("path", { "class": "fluss sch aus", "data-schiene": String(i), d: "M" + pt(cs[i]) + " L" + pt(cs[i + 1]) });
      this._schGruppe.appendChild(e);
      this._schSeg.push({ el: e, cls: "fluss sch aus", dauer: null });
    }
    this._schieneFluss();
  }

  // ---- Antippen ----
  _mehrInfo(entityId) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: entityId } }));
  }

  _eigeneDinge(n0) {
    const bei = new Set([].concat(...this._eigenBei.values())), out = [];
    let i = 0;
    for (const k of this._eigen) {   // EIGENE_KACHEL_V1: gibt es das Teil nicht (mehr), in dessen Fenster sie gehoert, steht sie fuer sich da
      if (bei.has(k)) continue;
      const rollen = { haupt: { entity_id: eigenEids(k)[0], anzeige: k.name } };
      if (k.pegel) rollen.pegel = { entity_id: k.pegel, anzeige: "F\u00fcllstand" };
      out.push({ id: "+" + k.id, platz: "+" + k.id, name: k.name, text: k.name, klasse: "gebaeude", seite: "beide", rollen: rollen, _eigen: k, _folge: n0 + (i++) });
    }
    return out;
  }
  // EIGENE_KACHEL_V1: jeder Zustand, den Home Assistant kennt, als Wort oder Zahl
  _eigenText(eid) {
    const h = this._hass || {}, o = (h.states || {})[eid];
    if (!o) return "nicht gefunden";
    const s = String(o.state === undefined || o.state === null ? "" : o.state), at = o.attributes || {};
    if (s === "unavailable") return WORT.unavailable;
    if (s === "unknown" || s === "") return /^(button|input_button)\./.test(eid) ? "bereit" : WORT.unknown;
    if (/^-?\d+(\.\d+)?(e[+-]?\d+)?$/i.test(s) && (at.unit_of_measurement || at.state_class || s.replace(/\D/g, "").length < 7)) return fEinheit({ st: "ok", n: Number(s), s: s, einheit: at.unit_of_measurement || "" });   // eine Seriennummer bleibt, wie sie ist
    const zwei = (x) => String(x).padStart(2, "0"), z = /^(\d\d):(\d\d)(:\d\d)?$/.exec(s), t = isFinite(Date.parse(s)) && /^(\d{4})-(\d\d)-(\d\d)(?:[ T](\d\d):(\d\d)(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:?\d\d)?)?$/.exec(s);
    if (z) return Number(z[1]) + ":" + z[2] + " Uhr";
    if (t) {
      const d = new Date(s);
      return t[4] === undefined ? Number(t[3]) + "." + Number(t[2]) + "." + t[1] : d.getDate() + "." + (d.getMonth() + 1) + ". " + d.getHours() + ":" + zwei(d.getMinutes()) + " Uhr";
    }
    let w = ROH_WORT[s] || s;
    try { if (typeof h.formatEntityState === "function") w = h.formatEntityState(o) || w; } catch (e) { /* dann das Wort von hier */ }
    return w + (isFinite(parseFloat(at.current_temperature)) ? " \u00b7 " + fC(Number(at.current_temperature), 1) : "");
  }
  _eigenKurven(k) {   // je Einheit ein Verlauf, hoechstens drei und je so viele Linien wie Farben; nur Messwerte, keine Einstellungen, keine Zaehler und keine Batterie eines Fuehlers
    const je = new Map(), S = (this._hass && this._hass.states) || {};
    for (const eid of eigenEids(k)) {
      const o = S[eid], at = (o && o.attributes) || {}, e = at.unit_of_measurement || "";
      if (eid.indexOf("sensor.") !== 0 || !o || !(e || at.state_class) || !(isFinite(parseFloat(o.state)) || /^(unavailable|unknown)$/.test(o.state)) || /^(timestamp|battery)$/.test(at.device_class || "") && eid !== k.pegel || /^total/.test(at.state_class || "")) continue;
      const L = je.get(e) || je.set(e, [[]]).get(e);
      if (L[L.length - 1].length >= KURVE_FARBEN.length) L.push([]);
      L[L.length - 1].push({ feld: eid, ids: [eid], einheit: e, name: at.friendly_name || eid });
    }
    return [].concat(...je.values()).slice(0, 3);
  }
  // ---- KACHEL_SCHALTER_V1 (28.12.2026): ein Schalter, den der Mensch auf der Kachel selbst bedient. Geschaltet wird ueber Home Assistant mit seinen Rechten; der Knopf sagt, was
  // Antippen tut, und zeigt den neuen Stand erst, wenn das Geraet ihn meldet. _schaltet: Entity -> {ziel, bis} solange gewartet wird, dazu fehler danach; ab: vorher bleibt der Knopf gesperrt, auch wenn das
  // Geraet schon gemeldet hat (sonst schaltet ein Doppelklick ein und gleich wieder aus).
  _schalterDa(k) { return typeof k.schalter === "string" && SCHALTER_ART.test(k.schalter); }
  _schalterBauen(k) {
    const b = el("button", "k-schalter"), q = { eid: k.schalter, name: k.name, b: b };
    b.type = "button";
    b.setAttribute("data-rolle", "schalter");
    b.addEventListener("pointerdown", (ev) => { if (!this._bearbeiten) ev.stopPropagation(); });
    b.addEventListener("click", (ev) => this._sicher(() => { if (this._bearbeiten) return; ev.stopPropagation(); this._schalten(q.eid); }));
    this._schalterZeichnen(q);
    return q;
  }
  _schalterZeichnen(q) {
    const o = ((this._hass && this._hass.states) || {})[q.eid], s = o ? String(o.state) : "", w = this._schaltet.get(q.eid);
    if (w && w.ziel === s) w.da = true;   // einmal gemeldet genuegt: ein Impulsschalter ist gleich wieder aus
    if (w && (w.bis <= Date.now() || w.da && w.ab <= Date.now())) { this._schaltet.delete(q.eid); return this._schalterZeichnen(q); }
    const da = s === "on" || s === "off", t = w && !w.da ? w.fehler || (w.ziel === "on" ? "Schaltet ein \u2026" : "Schaltet aus \u2026") : s === "on" ? "Ausschalten" : s === "off" ? "Einschalten" : o ? "Nicht erreichbar" : "Nicht gefunden";
    if (q.b.textContent !== t) { q.b.textContent = t; q.b.setAttribute("aria-label", q.name + ": " + t); raffAnstoss = true; }
    q.b.disabled = !da || !!w;
    q.b.classList.toggle("an", s === "on" && (!w || w.da));
    q.b.classList.toggle("fehler", !!(w && w.fehler && !w.da));
  }
  _schalterAlle() {
    for (const x of (this._modell && this._modell.ansichten) || []) if (x.schalter) this._schalterZeichnen(x.schalter);
    for (const q of (this._dlg && this._dlgSchalter) || []) this._schalterZeichnen(q);
  }
  _schalten(eid) {
    const h = this._hass, o = h && h.states && h.states[eid], s = o && o.state;
    if (!(s === "on" || s === "off")) return;   // solange gewartet wird, ist jeder Knopf dafuer gesperrt
    const w = { ziel: s === "on" ? "off" : "on", ab: Date.now() + SCHALTER_RUHE_MS, bis: Date.now() + SCHALTER_WARTET_MS };
    const nein = (wort) => this._sicher(() => {
      if (this._schaltet.get(eid) !== w || w.da) return;   // inzwischen gemeldet
      this._schaltet.set(eid, { ziel: w.ziel, ab: w.ab, fehler: wort, bis: Date.now() + SCHALTER_FEHLER_MS });
      this._schalterAlle();
      setTimeout(() => this._sicher(() => this._schalterAlle()), SCHALTER_FEHLER_MS + 50);
    });
    this._schaltet.set(eid, w);
    this._schalterAlle();
    setTimeout(() => this._sicher(() => this._schalterAlle()), SCHALTER_RUHE_MS + 50);
    setTimeout(() => { nein("Keine R\u00fcckmeldung"); }, SCHALTER_WARTET_MS - 50);
    try { Promise.resolve(h.callService(eid.split(".")[0], "turn_" + w.ziel, { entity_id: eid })).catch(() => nein("Hat nicht geschaltet")); } catch (e) { nein("Hat nicht geschaltet"); }
  }
  _eigenKasten(rumpf, x, kasten) {   // -> [[Kasten, Reihen], ...] zum Laden; ein Wert angetippt oeffnet ihn in Home Assistant
    this._dlgSchalter = [];
    const aus = [], S = (this._hass && this._hass.states) || {};
    for (const k of x.ding && x.ding._eigen ? [x.ding._eigen] : this._eigenBei.get(x.id) || []) {
      if (!x.ding._eigen) rumpf.appendChild(el("div", "d-abschnitt", k.name));
      if (this._schalterDa(k)) { const q = this._schalterBauen(k); this._dlgSchalter.push(q); rumpf.appendChild(q.b); }   // KACHEL_SCHALTER_V1
      for (const R of this._eigenKurven(k)) aus.push([kasten("eigene-kurve"), R]);
      for (const eid of eigenEids(k)) {
        const o = S[eid], name = k.pegel === eid && !(k.haupt === eid) ? "F\u00fcllstand" : (o && o.attributes && o.attributes.friendly_name) || eid;
        this._dlgZeilen.push(Object.assign(this._dlgZeile(rumpf, name, eid, null, null, -1, false), { eigen: eid }));
      }
    }
    return aus;
  }
  // ---- Fenster einer Kachel: Zahl + Wort + Alter, Verlauf 24 h, alle Werte (erst beim Oeffnen gebaut, beim Schliessen entfernt) ----
  _dialog(x) {
    this._dialogZu();
    const dlg = el("dialog", "d");
    dlg.setAttribute("data-rolle", "dialog");
    dlg.setAttribute("data-fenster", x.id);
    const kopf = el("div", "d-kopf");
    kopf.appendChild(el("span", "d-titel", x.art === "geraet" ? this._dingName(x.ding) : x.def.name));
    if (this._einstSeite()) {   // ZAHNRAD_ZIEL_V1
      const rad = this._einstRad(x), stift = this._namensStift(x);
      if (stift) kopf.appendChild(stift);
      if (rad) kopf.appendChild(rad);
    } else if (x.art !== "gruppe" && this._istAdmin()) {   // QUELLEN_V1: Zahnrad = Rolle, Entity und ob sie liefert (nur lesen)
      const q = el("button", "d-quellen", "\u2699");
      q.type = "button";
      q.setAttribute("data-rolle", "quellen");
      q.setAttribute("aria-label", "Quellen zeigen");
      q.title = "Woher die Werte kommen (Rolle, Entity, liefert sie?)";
      q.addEventListener("click", () => this._sicher(() => { dlg.classList.toggle("quellen"); q.classList.toggle("an", dlg.classList.contains("quellen")); }));
      kopf.appendChild(q);
    }
    const zu = el("button", "d-zu", "\u00d7");
    zu.setAttribute("autofocus", "");   // QUELLEN_V1: der Startfokus bleibt auf Schliessen (nicht auf dem Zahnrad)
    zu.setAttribute("aria-label", "Schlie\u00dfen");
    kopf.appendChild(zu);
    const rumpf = el("div", "d-rumpf");
    // SATZ_ANZEIGE_V1: im Fenster eines Geraets ganz oben die Regel als ein Satz, darunter Wort + Alter und der Grund
    const geid = x.art !== "gruppe" && x.art !== "haus" ? this._geraetEid(x.ding.geraet ? { id: x.ding.geraet } : x.ding) : null;
    const gk = geid ? this._geraetKasten(rumpf, geid) : null;
    const stand = el("div", "d-stand");
    const sz = el("span", "z", "\u2013"), sw = el("span", "w", ""), sa = el("span", "a", "");
    stand.appendChild(sz);
    stand.appendChild(sw);
    stand.appendChild(sa);
    rumpf.appendChild(stand);
    if (this._stellt && x.art !== "gruppe") {   // STELLJOURNAL_V1: was die App hier zuletzt gestellt hat
      const ids = [x.ding.id].concat(x.art === "haus" ? x.geraete.map((d) => d.id) : []);
      const st_ = this._stellt.fenster(ids);
      if (st_) rumpf.appendChild(st_);
    }
    const fl = x.ding && (x.ding.platz === "pv" || (x.teilVon && (x.ding.flaechen.length > 1 || !x.ding.rollen.w))) && Array.isArray(x.ding.flaechen) && x.ding.flaechen.length ? this._flaechenKasten(rumpf, x) : null;   // PV_FLAECHEN_ZEIGEN_V1
    // Verlauf
    const reihen = this._kurvenReihen(x);
    let kurve = null;
    // KURVE_LANG_V1: 24 Stunden oder 3 Tage; beim Akku darunter Laden und Entladen, andere Einheit und darum ein eigener Verlauf
    const reihen2 = x.def.kurve2 ? this._kurvenReihen(x, x.def.kurve2) : [];
    let kurve2 = null, eigene = [];
    if (reihen.length || reihen2.length || (x.ding && x.ding._eigen ? [x.ding._eigen] : this._eigenBei.get(x.id) || []).some((k) => this._eigenKurven(k).length)) {
      const wahl = el("div", "d-spanne");
      const knoepfe = [["24 h", KURVE_H], ["3 Tage", KURVE_LANG_H]].map(([wort, std]) => {
        const b = el("button", null, wort);
        b.type = "button";
        b.setAttribute("aria-pressed", String(std === KURVE_H));
        b.addEventListener("click", () => this._sicher(() => {
          for (const k of knoepfe) k.setAttribute("aria-pressed", String(k === b));
          if (kurve) this._kurveLaden(dlg, kurve, reihen, std);
          if (kurve2) this._kurveLaden(dlg, kurve2, reihen2, std);
          for (const [k, R] of eigene) this._kurveLaden(dlg, k, R, std);
        }));
        wahl.appendChild(b);
        return b;
      });
      rumpf.appendChild(wahl);
    }
    const kasten = (rolle) => {
      const k = el("div", "d-kurve");
      k.setAttribute("data-rolle", rolle);
      k.appendChild(el("div", "d-satz", "Verlauf l\u00e4dt \u2026"));
      rumpf.appendChild(k);
      return k;
    };
    if (reihen.length) kurve = kasten("kurve");
    if (reihen2.length) kurve2 = kasten("kurve2");
    this._dlgZeilen = [];
    if (x.art !== "gruppe") eigene = this._eigenKasten(rumpf, x, kasten);   // EIGENE_KACHEL_V1
    const nEigen = this._dlgZeilen.length;
    const tageArt = this._tageArt(x);
    let tage = null;
    if (x.art === "haus" && this._passtNicht(x)) {   // BILANZ_V1
      const minus = /zusammen -\d/.test(String(this._hass.states[this._ids(x.ding.rollen.grundlast)[0]].attributes.status));
      rumpf.appendChild(el("div", "d-satz", minus ? "Netz, PV und Hausakku ergeben zusammen weniger als nichts. Bei einem dieser Werte ist vermutlich Plus und Minus vertauscht, oder es steht der falsche Sensor da."
        : "Netz, PV und Hausakku ergeben zusammen fast keinen Verbrauch. Gemessene Ger\u00e4te ziehen aber gerade Strom. Einer dieser Werte ist vermutlich dem falschen Sensor zugeordnet."));
      rumpf.appendChild(el("div", "d-satz", "Bis das stimmt, zeigt die App keinen Verbrauch. Der Plan rechnet mit dem, was sie vorher gelernt hat."));
      rumpf.appendChild(el("div", "d-satz", "Zu tun: Pr\u00fcfe, ob bei Netz, PV und Hausakku der richtige Sensor steht" + (minus ? " und die Richtung stimmt (Bezug und Einspeisung, Laden und Entladen)" : "") + ". Oft ist es \u201ePV: Leistung ins Haus (Ausgang, AC)\u201c. Dort geh\u00f6rt hinein, was der Wechselrichter ins Haus abgibt, nicht die Leistung der Module."
        + (this._istAdmin() ? " \u00c4ndern kannst du sie unter Konfigurieren, \u201eSensor austauschen\u201c." : "")));
    }
    if (x.ding && x.art !== "gruppe" && x.ding.klasse !== "verbraucher" && x.ding.rollen && x.ding.rollen.heute_kwh && istGesamt(this._wert(x.ding, "heute_kwh")))   // GESAMT_TAG_V1
      rumpf.appendChild(el("div", "d-satz", "Bei \u201eErzeugung heute\u201c steht ein Gesamtz\u00e4hler: Er z\u00e4hlt seit der Inbetriebnahme. Die App rechnet den Tag solange aus der Leistung."
        + (this._istAdmin() ? " Zu tun: Unter Konfigurieren, \u201eSensor austauschen\u201c denselben Z\u00e4hler noch einmal w\u00e4hlen. Dann bildet die App daraus den Wert von heute." : "")));
    if (tageArt) { tage = el("div", "d-tage"); tage.setAttribute("data-rolle", "tage"); rumpf.appendChild(tage); }   // TAGE_V1: leer, bis es Werte gibt
    // KESSEL_V1: was der Kessel gebracht oder verbraucht hat, aus seinen Zaehlern. Auch neben einem eigenen Fenster des Standorts: so stehen beide Rechnungen nebeneinander, bis das eigene entfaellt.
    let kessel = null;
    if (x.ding && x.ding.rollen && KESSEL_ZAEHLER.some((f) => this._ids(x.ding.rollen[f]).length)) {
      kessel = el("div", "d-kessel");
      kessel.setAttribute("data-rolle", "kessel");
      rumpf.appendChild(kessel);
    }
    // Werte
    const dinge = (x.art === "gruppe" ? [] : x.art === "haus" ? [x.ding].concat(x.geraete) : [x.ding]).concat(x.umgebung || [], (x.ding && x.ding._zusatz) || []).filter((d) => !d._eigen);   // PV_EINE_KACHEL_V1: auch die Werte der Module am Zusatzakku; KOPF_OBEN_V1: der Heizraum steht hier
    // SATZ_ANZEIGE_V1: Verbraucher-Geraete haben keine eigene Kachel -- im Fenster Verbrauch je Geraet eine Zeile, Antippen = sein Fenster
    const gz = [];
    const gesteuert = x.art === "haus" ? x.geraete.map((d) => [d, this._geraetEid(d)]).filter((p) => p[1]) : [];
    if (gesteuert.length) {
      rumpf.appendChild(el("div", "d-abschnitt", "Gesteuerte Ger\u00e4te"));
      for (const p of gesteuert) gz.push(this._geraetZeile(rumpf, p[0], p[1]));
    }
    rumpf.appendChild(el("div", "d-abschnitt", x.art === "gruppe" ? "Teile \u2013 nur in der Anzeige zusammen, gesteuert wird jedes f\u00fcr sich"
      : x.art === "haus" && x.geraete.length ? "Gemessene Ger\u00e4te und Werte" : "Alle Werte"));
    if (x.art === "gruppe") for (const m of x.glieder) this._dlgZeilen.push(this._teilZeile(rumpf, m));   // GRUPPE_V1: ein Teil antippen = sein Fenster
    for (const d of dinge) {
      const felder = Object.keys(d.rollen).filter((f) => this._ids(d.rollen[f]).length);
      felder.sort((a, b) => (a === x.def.hf ? -1 : b === x.def.hf ? 1 : 0));
      for (const f of felder) {
        if (f === "plan") continue;   // WW_REICHT_V1: der Plan traegt nur das Wort der Kachel, kein eigener Wert
        const r = d.rollen[f];
        const ids = this._ids(r);
        const name = d === x.ding || d === x.ding._zusatz ? (r.anzeige || r.schluessel || (f === "w" ? "Leistung" : f)) : this._dingName(d);
        const liste2 = Array.isArray(r.entity_ids);
        this._dlgZeilen.push(this._dlgZeile(rumpf, name + (liste2 ? " (zusammen)" : ""), ids[0], d, f, -1, false));
        if (liste2) ids.forEach((id, i) => this._dlgZeilen.push(this._dlgZeile(rumpf, null, id, d, f, i, true)));
      }
    }
    if (x.ding && x.ding._eigen && this._dlgZeilen.length === nEigen) rumpf.lastChild.remove();   // FENSTER_KLAR_V1: keine Ueberschrift ohne Inhalt
    if (x.teilVon && this._dlgZeilen.length === nEigen) rumpf.lastChild.remove();   // PV_EINE_KACHEL_V1: seine Werte stehen oben je Flaeche
    else if (x.art !== "gruppe" && x.art !== "haus" && !x.ding._eigen && this._dlgZeilen.length === nEigen) {   // OHNE_MESSWERT_V1: sagen, warum nichts dasteht
      rumpf.lastChild.remove();
      const g = x.ding.art === "gezeigt" && !x.ding.geraet;
      if (!this._pvZeigen(x.ding)) rumpf.appendChild(el("div", "d-satz", g ? "Dieses Ger\u00e4t geh\u00f6rt zum Haus, die App plant und steuert es nicht" + (x.ding.grund ? ": " + x.ding.grund : "") + "." : this._einstSeite() ? "F\u00fcr dieses Ger\u00e4t ist kein Messwert zugeordnet. Zuordnen kannst du ihn \u00fcber das Zahnrad oben." : OHNE_MESSWERT_SATZ));
    }
    dlg.appendChild(kopf);
    dlg.appendChild(rumpf);
    zu.addEventListener("click", () => this._sicher(() => this._dialogZu()));
    dlg.addEventListener("click", (ev) => this._sicher(() => { if (ev.target === dlg) this._dialogZu(); }));
    dlg.addEventListener("close", () => this._sicher(() => { dlg.remove(); if (this._dlg === dlg) { this._dlg = null; this._dlgSchalter = []; this._dlgZeilen = []; this._dlgStand = null; this._dlgGeraet = null; } }));
    this._bild.appendChild(dlg);
    this._dlg = dlg; dlg._farben = kurvenFarben(x && x.def && x.def.streifen);   // FARBEN_V1
    this._dlgStand = { x: x, z: sz, w: sw, a: sa, fl: fl };
    this._dlgGeraet = { kasten: gk, zeilen: gz, letzt: new Map() };   // SATZ_ANZEIGE_V1
    this._dialogWerte();
    if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
    if (kurve) this._kurveLaden(dlg, kurve, reihen, KURVE_H);
    if (kurve2) this._kurveLaden(dlg, kurve2, reihen2, KURVE_H);
    for (const [k, R] of eigene) this._kurveLaden(dlg, k, R, KURVE_H);
    if (tage) this._tageLaden(dlg, tage, tageArt);
    if (kessel) this._kesselLaden(dlg, kessel, x.ding);
  }
  _dialogZu() {   // schliessen und sofort entfernen (das close-Ereignis kommt spaeter und findet nichts mehr)
    const dlg = this._dlg;
    if (!dlg) return;
    this._dlg = null;
    this._dlgSchalter = [];
    this._dlgZeilen = [];
    this._dlgStand = null;
    this._dlgGeraet = null;   // SATZ_ANZEIGE_V1
    this._kurveNr++;
    try { if (dlg.open) dlg.close(); } catch (e) { /* schon zu */ }
    dlg.remove();
  }
  // ---- SATZ_ANZEIGE_V1: Geraete (Sensor je Geraet) im Fenster ----
  _dingName(d) {   // DING_NAME_V1: ein Geraet, das die App stellt, heisst im Fenster wie in Zeitband und Einrichtung (Name seines Sensors), sonst wie im Standort
    const eid = this._geraetEid(d), o = eid && this._hass.states[eid], n = o && o.attributes && o.attributes.friendly_name;
    return (typeof n === "string" && n.trim()) || d.name || d.text || d.id;
  }
  _laeuftSelbst(d) {   // STATUS_LAEUFT_V1: ein Haushaltsgeraet mitten im Programm laeuft, auch wenn es gerade kaum Strom braucht (Trocknen) -- wie Zeitband und Geraete-Fenster
    const eid = this._geraetEid(d), o = eid && this._hass.states[eid], e = o && o.attributes && o.attributes.einmal;
    return !!e && e.phase === "laeuft";
  }
  _geraetEid(d) {   // die Entity des Sensors je Geraet, nur wenn es sie gibt (das Geraet stellt die App) -- sonst null
    if (!d || typeof d.id !== "string" || !GERAET_ID.test(d.id)) return null;
    const h = this._hass || {};
    const ents = h.entities && typeof h.entities === "object" ? h.entities : null;
    const st = h.states && typeof h.states === "object" ? h.states : null;
    if (!ents || !st) return null;
    const ende = GERAET_ENDE + d.id;
    for (const eid of Object.keys(ents)) {
      const e = ents[eid];
      if (e && e.platform === GERAET_PLATTFORM && e.translation_key === GERAET_SCHLUESSEL && eid.slice(-ende.length) === ende
          && st[eid] && typeof st[eid] === "object") return eid;
    }
    return null;
  }
  _geraetKasten(rumpf, eid) {
    const k = el("div", "d-geraet");
    k.setAttribute("data-rolle", "geraet");
    const satz = el("div", "g-satz", ""), st = el("div", "g-stand"), w = el("span", "w", ""), a = el("span", "a", ""), grund = el("div", "g-grund", "");
    satz.setAttribute("data-rolle", "geraet-satz");
    w.setAttribute("data-rolle", "geraet-wort");
    grund.setAttribute("data-rolle", "geraet-grund");
    st.appendChild(w);
    st.appendChild(a);
    k.appendChild(satz);
    k.appendChild(st);
    k.appendChild(grund);
    rumpf.appendChild(k);
    return { eid: eid, satz: satz, w: w, a: a, grund: grund, ton: "" };
  }
  _geraetZeile(liste, d, eid) {
    const b = el("button", "d-zeile");
    b.setAttribute("type", "button");
    b.setAttribute("data-geraet", d.id);
    const n = el("span", "d-name", this._dingName(d)), w = el("span", "d-wert", "\u2013"), a = el("span", "d-alter", "\u00a0");
    b.appendChild(n);
    b.appendChild(w);
    b.appendChild(a);
    liste.appendChild(b);
    b.addEventListener("click", () => this._sicher(() => this._dialog({ id: d.id, art: "geraet", ding: d, bereich: "strom", def: this._def(d) })));
    return { eid: eid, w: w, a: a, ton: "" };
  }
  _geraetWerte() {   // die Texte aus dem Sensor (nur lesen); ein Sensor, der verschwindet, zeigt 'nicht verfuegbar'
    const G = this._dlgGeraet;
    if (!G) return;
    const st = (this._hass && this._hass.states) || {};
    const ton = (z, t) => { if (z.ton) z.w.classList.remove("g-ton-" + z.ton); if (t) z.w.classList.add("g-ton-" + t); z.ton = t; };
    const leer = { satz: "", wort: WORT.unavailable, ton: "rot", stand: null, grund: "" };
    if (G.kasten) {
      const t = geraetTexte(st[G.kasten.eid]) || leer;
      setzeText(G.kasten.satz, t.satz);
      G.kasten.satz.hidden = !t.satz;
      setzeText(G.kasten.w, t.wort);
      setzeText(G.kasten.a, alterT(t.stand));
      setzeText(G.kasten.grund, t.grund);
      G.kasten.grund.hidden = !t.grund;
      ton(G.kasten, t.ton);
    }
    for (const z of G.zeilen) {
      const t = geraetTexte(st[z.eid]) || leer;
      setzeText(z.w, t.wort);
      setzeText(z.a, alterT(t.stand));
      ton(z, t.ton);
    }
  }
  _geraetNeu() {   // hat sich ein Sensor des offenen Fensters geaendert? (sie stehen nicht in _eidZu)
    const G = this._dlgGeraet;
    if (!G) return false;
    const st = (this._hass && this._hass.states) || {};
    let neu = false;
    for (const eid of (G.kasten ? [G.kasten.eid] : []).concat(G.zeilen.map((z) => z.eid))) {
      if (G.letzt.get(eid) !== st[eid]) { G.letzt.set(eid, st[eid]); neu = true; }
    }
    return neu;
  }
  _teilZeile(liste, m) {
    const b = el("button", "d-zeile");
    b.setAttribute("type", "button");
    b.setAttribute("data-teil", m.id);
    const n = el("span", "d-name", m.def.name), w = el("span", "d-wert", "\u2013"), a = el("span", "d-alter", "\u00a0");
    b.appendChild(n);
    b.appendChild(w);
    b.appendChild(a);
    liste.appendChild(b);
    b.addEventListener("click", () => this._sicher(() => this._dialog(m)));
    return { teil: m, n: n, w: w, a: a };
  }
  _dlgZeile(liste, name, eid, d, f, glied, istGlied) {
    const b = el("button", "d-zeile" + (istGlied ? " glied" : ""));
    b.setAttribute("type", "button");
    if (eid) b.setAttribute("data-entity", eid);
    const n = el("span", "d-name", name || "\u2013");
    const w = el("span", "d-wert", "\u2013");
    const a = el("span", "d-alter", "\u00a0");
    const q = el("span", "d-quelle", "");   // QUELLEN_V1: nur mit dem Zahnrad sichtbar
    b.appendChild(n);
    b.appendChild(w);
    b.appendChild(a);
    b.appendChild(q);
    liste.appendChild(b);
    const rs = !istGlied && d && d.rollen && d.rollen[f] ? d.rollen[f].schluessel : null;
    if (rs && typeof rs === "string" && !ABLEITUNG_ZU[rs] && this._istAdmin() && !this._einstSeite()) {   // AENDERN_V1: je Rolle ein Knopf, nur Admin, sichtbar nur mit dem Zahnrad
      const k = el("button", "d-aendern", AENDERN_WORT);
      k.type = "button";
      k.setAttribute("data-rolle", "aendern");
      k.setAttribute("data-schluessel", rs);
      k.addEventListener("click", () => this._sicher(() => this._aendern(rs, k)));
      liste.appendChild(k);
    }
    b.addEventListener("click", () => this._sicher(() => {
      if (!eid) return;
      this._dialogZu();
      this._mehrInfo(eid);
    }));
    return { d: d, f: f, glied: glied, n: n, w: w, a: a, q: q, eid: eid, istGlied: istGlied };
  }
  // ---- ZAHNRAD_ZIEL_V1 ----
  _einstSeite() { return this._istAdmin() && !!(this._hass.panels && this._hass.panels[EINRICHTEN_PFAD]); }
  _einstZiel(x) {   // wohin das Zahnrad dieses Fensters fuehrt; null: hier gibt es nichts einzustellen
    if (x.art === "gruppe") return "?teil=*";   // mehrere Teile: die Uebersicht zeigt sie alle, das Fenster jedes Teils fuehrt genau zu ihm
    if (EINST_BEREICH[x.id]) return "?teil=" + encodeURIComponent(EINST_BEREICH[x.id]);
    const d = x.ding;
    if (d._eigen) return "?punkt=kacheln";   // EIGENE_KACHEL_V1
    if (d.geraet) return "?geraet=" + encodeURIComponent(d.geraet);   // SEITE_KOMPAKT_V1
    if (d.art === "gezeigt" && /^(haus$|dusche$|gezeigt_)/.test(d.id)) return null;   // Heizkreis ohne Messwert, den die App nicht plant: die Einrichtung hat dafuer keinen Teil
    return d.klasse === "verbraucher" && d.art !== "gezeigt" ? "?geraet=" + encodeURIComponent(d.id) : "?platz=" + encodeURIComponent(d._pvTeil ? "pv" : d.platz || d.id);
  }
  _namensStift(x) {   // KACHEL_NAME_V1: zu den Namen in der Einrichtung; Marken und Geraete heissen, wie sie dort heissen, eine eigene Kachel fuehrt mit dem Zahnrad dorthin
    if (x.art === "geraet" || x.art === "chip" || x.teilVon || (x.ding && (x.ding._eigen || x.ding.klasse === "umgebung"))) return null;
    const q = el("button", "d-quellen", "\u270e");
    q.type = "button";
    q.setAttribute("data-rolle", "umbenennen");
    q.setAttribute("aria-label", "Kachel umbenennen: " + x.def.name);
    q.title = "Kachel umbenennen";
    q.addEventListener("click", () => this._sicher(() => this._hin("/" + EINRICHTEN_PFAD + "?punkt=kacheln_namen", { einrichtungVon: 1 })));
    return q;
  }
  _einstRad(x) {
    const ziel = this._einstSeite() ? this._einstZiel(x) : null;
    if (ziel === null) return null;
    const q = el("button", "d-quellen", "\u2699"), name = x.art === "geraet" ? this._dingName(x.ding) : x.def.name;
    q.type = "button";
    q.setAttribute("data-rolle", "einstellen");
    q.setAttribute("aria-label", "Einstellungen: " + name);
    q.title = "Einstellungen: " + name;
    q.addEventListener("click", () => this._sicher(() => this._hin("/" + EINRICHTEN_PFAD + ziel, { einrichtungVon: 1 })));
    return q;
  }
  _hin(ziel, z) {
    this._dialogZu();
    window.history.pushState(z || null, "", ziel);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }
  _aendern(schluessel, knopf) {   // AENDERN_V1 (REKONF_V1): Rolle vormerken (nur Admin), dann zur Seite der Integration -- dort "Neu konfigurieren"
    if (!this._istAdmin() || !this._hass || typeof this._hass.callWS !== "function" || knopf.disabled) return;
    knopf.disabled = true;
    setzeText(knopf, "\u00d6ffnet \u2026");
    const nein = (t) => { knopf.disabled = false; setzeText(knopf, "Das ging nicht. " + String(t || KEINE_ANTWORT).slice(0, 120)); };
    this._hass.callWS({ type: AENDERN_TYP, rolle: schluessel }).then((r) => this._sicher(() => {
      if (!r || r.ok !== true || typeof r.eintrag !== "string" || !/^[0-9A-Za-z]{1,64}$/.test(r.eintrag)) { nein(r && r.grund); return; }
      this._hin(AENDERN_SEITE + encodeURIComponent(r.eintrag));
    }), (e) => this._sicher(() => nein(fehlerWort(e))));
  }
  _mitHerkunft(alter, ids) {   // HERKUNFT_V1; eine Summe nennt sie an ihren Teilen
    const N = (this._anzeige && this._anzeige.normierung) || {}, w = ids.map((i) => herkunft(i, this._hass, N, (p) => this._intTitel(p))).filter(Boolean).join(" und "), a = String(alter).trim();
    return w ? (a ? a + " \u00b7 " : "") + w : alter;
  }
  _intTitel(p) {   // der Name der Integration, wie Home Assistant ihn anzeigt; geladen wird er einmal
    const h = this._hass, T = this._intTitel_ || (this._intTitel_ = {});
    const t = h && h.localize && h.localize("component." + p + ".title");
    if (t) return t;
    if (T[p] === undefined && h && h.loadBackendTranslation) {
      T[p] = "";
      Promise.resolve(h.loadBackendTranslation("title", p)).then((l) => this._sicher(() => { T[p] = (typeof l === "function" && l("component." + p + ".title")) || ""; if (T[p]) this._dialogWerte(); }), () => {});
    }
    return T[p] || "";
  }
  _dialogWerte() {
    for (const q of this._dlgSchalter) this._schalterZeichnen(q);   // KACHEL_SCHALTER_V1
    this._geraetWerte();   // SATZ_ANZEIGE_V1
    const ds = this._dlgStand;
    if (ds) {
      const s = this._stand(ds.x);
      setzeText(ds.z, s.zahl);
      setzeText(ds.w, s.wort);
      setzeText(ds.a, s.st === "fehlt" ? "nicht gefunden" : s.ohneAlter ? "" : seitT(s));
      if (ds.fl) this._flaechenWerte(ds.x, ds.fl, s.v);
    }
    for (const z of this._dlgZeilen || []) {
      if (z.teil) { const s = this._stand(z.teil); setzeText(z.w, s.zahl + (s.wort ? " \u00b7 " + s.wort : "")); setzeText(z.a, s.st === "fehlt" ? "nicht gefunden" : seitT(s)); continue; }
      if (z.eigen) { const o = ((this._hass && this._hass.states) || {})[z.eigen]; setzeText(z.w, this._eigenText(z.eigen)); setzeText(z.a, o ? alterT(o.last_changed || o.last_updated) : ""); setzeText(z.q, z.eigen); continue; }   // EIGENE_KACHEL_V1
      const w = this._wert(z.d, z.f);
      if (z.glied >= 0) {
        const t = w.teile && w.teile[z.glied];
        if (!t) continue;
        setzeText(z.n, t.name || t.id);
        setzeText(z.w, fEinheit({ st: t.st, n: t.n, s: t.s, einheit: t.einheit || z.d.rollen[z.f].einheit || "" }));
        setzeText(z.a, this._mitHerkunft(t.st === "fehlt" ? "nicht gefunden" : alterT(t.lc), [t.id]));
        setzeText(z.q, quelleText(null, t.id, t.st));
      } else {
        setzeText(z.w, fEinheit(w));
        setzeText(z.a, this._mitHerkunft(w.st === "fehlt" ? "nicht gefunden" : alterT(w.lc) + (w.abzug_w > 0 ? ABZUG_WORT : w.abzug_w < 0 ? DAZU_WORT : ""), Array.isArray((z.d.rollen[z.f] || {}).entity_ids) ? [] : [z.eid]));   // PV_OHNE_ZUSATZAKKU_V1, ZAHNRAD_ZIEL_V1: der Hinweis stand nur hinter dem Zahnrad
        const r = z.d.rollen[z.f] || {};
        setzeText(z.q, (Array.isArray(r.entity_ids) ? quelleText(r.schluessel || z.f, r.entity_ids.length + " Entities zusammen", w.st) : quelleText(r.schluessel || z.f, z.eid, w.st)));
      }
    }
  }

  // ---- Verlauf im Fenster: 24 h aus recorder/statistics (5 min), ohne Statistik aus history ----
  _kurvenReihen(x, liste) {
    const out = [];
    const felder = (liste || x.def.kurve || []).map((f) => (f === "#haupt" ? x.def.hf : f));
    const gezeigt = new Set(this._fuehlerPaare(x).map((p) => p[0]));   // WW_OBEN_V1
    const ersatz = new Set((x.def.fuehler || []).filter((p) => p[2]).map((p) => p[0]));
    for (const f of felder) {
      if (ersatz.has(f) && !gezeigt.has(f)) continue;
      const r = this._pvRolle(x.ding, f);
      const ids = this._ids(r);
      if (!ids.length) continue;
      const fu = (x.def.fuehler || []).find((p) => p[0] === f);
      const ab = this._pvAbzug(x.ding, f);   // PV_OHNE_ZUSATZAKKU_V1: die Abgabe je Abschnitt abziehen
      out.push({ wasser: !!x.def.wasser || x.def.form === "tank", netz: f === "lade_w" && x.ding.platz === "hausakku" ? this._ladeNetz() : null, abzug: ab ? ab.eid : null, hoch: ab ? ab.hoch : null, feld: f, ids: ids, betrag: f === "el_phasen_w" || !!(r && r.betrag), einheit: (r && r.einheit) || this._wert(x.ding, f).einheit || "", name: fu ? fu[1] : (felder.filter((g) => this._ids(x.ding.rollen[g]).length).length > 1 ? (r.anzeige || f) : "") });
    }
    if (x.ding && (x.teilVon || x.ding.platz === "pv") && Array.isArray(x.ding.flaechen) && x.ding.flaechen.length > (x.teilVon ? 0 : 1)) {   // PV_FLAECHEN_ZEIGEN_V1: je gemessener Flaeche eine Linie
      const Z = this._pvZeilen(x.ding), vor = out.length;
      x.ding.flaechen.forEach((f, i) => {
        if (Z[i] && f.ids.length && !Z[i].fremd && !f.grund) out.push({ feld: "flaeche" + f.nr[0], ids: f.ids, akku: Array.isArray(f.akku) ? f.akku : null, nurPlus: true, einheit: "W", name: Z[i].name });
      });
      if (vor === 1 && out.length > 1 && out[0].einheit === "W") out[0].name = "gesamt";
      else if (vor && out.length > vor) out.length = vor;   // andere Einheit: zwei Masse an einer Achse gehen nicht
    }
    return out;
  }
  // LADE_HERKUNFT_V1 (28.12.2026): woher der Ladestrom kam. Aus dem Netz ist, was gleichzeitig bezogen wurde, hoechstens die Ladeleistung -- dieselbe Regel wie in der Kostenrechnung
  // (basis/nutzen.py). "Sonne" heisst der Rest nur, wo es PV gibt und keinen zweiten Akku, der ihn geliefert haben kann. Ohne Messwert am Netz: null, dann bleibt die Kurve einfarbig.
  _ladeNetz() {
    const A = ((this._anzeige && this._anzeige.dinge) || []).filter((d) => d && d.rollen), n = A.find((d) => d.platz === "netz"), hat = (d) => Object.keys(d.rollen).some((f) => this._ids(d.rollen[f]).length);
    const ids = n ? this._ids(n.rollen.w) : [];
    return ids.length ? { ids: ids, sonne: A.some((d) => d.platz === "pv" && (hat(d) || this._pvZeigen(d))) && !A.some((d) => d.platz === "zusatzakku" && hat(d)) } : null;
  }
  // PV_FLAECHEN_ZEIGEN_V1: die eingerichteten Flaechen im Fenster, antippen = ihr Messwert; darunter Summe gegen Gesamtleistung
  _flaechenKasten(rumpf, x) {
    const o = el("div", "d-flaechen");
    o.setAttribute("data-rolle", "d-flaechen");
    o.appendChild(el("div", "d-abschnitt", "Je Fl\u00e4che"));
    const Z = this._pvZeilen(x.ding).map((z) => {
      const b = el(z.eid ? "button" : "div", "d-zeile" + (z.eid ? "" : " fest"));
      const n = el("span", "d-name", z.name + (z.kwp > 0 ? " \u00b7 " + zk(z.kwp, z.kwp % 1 ? (Math.round(z.kwp * 100) % 10 ? 2 : 1) : 0) + " kWp" : "")), w = el("span", "d-wert", "\u2013"), a = el("span", "d-alter", "\u00a0");
      b.append(n, w, a);
      if (z.eid) { b.type = "button"; b.setAttribute("data-entity", z.eid); b.addEventListener("click", () => this._sicher(() => { this._dialogZu(); this._mehrInfo(z.eid); })); }
      o.appendChild(b);
      if (z.teile.length > 1) o.appendChild(el("div", "d-satz", "Zusammen gemessen: " + z.teile.join(", ") + "."));
      if (z.hinweis) o.appendChild(el("div", "d-satz", z.hinweis));
      return { w: w, a: a };
    });
    const summe = el("div", "d-satz", "");
    summe.setAttribute("data-rolle", "flaechen-summe");
    o.appendChild(summe);
    rumpf.appendChild(o);
    return { zeilen: Z, summe: summe };
  }
  _flaechenWerte(x, fl, v) {
    const Z = this._pvZeilen(x.ding), s = x.teilVon ? null : this._pvVergleich(x, v, Z);
    Z.forEach((z, i) => {
      const q = fl.zeilen[i];
      if (!q) return;
      setzeText(q.w, isFinite(z.n) ? fWs(z.n) : z.wort || "\u2013");
      setzeText(q.a, z.lc && isFinite(z.n) ? alterT(z.lc) : "");
    });
    const satz = !Z.some((z) => z.eid) ? "Welche Fl\u00e4che gerade wie viel liefert, steht hier, sobald in der Einrichtung an der Fl\u00e4che oder ihrem Wechselrichter ein Messwert eingetragen ist."
      : !s ? "" : Z.length === 1 && s.passt && !s.klein ? "" : (Z.length > 1 ? "Zusammen " : "An der Fl\u00e4che gemessen: ") + fWs(s.summe) + (s.alle ? "" : " (ohne die Fl\u00e4chen, f\u00fcr die ein Messwert fehlt)") + (s.samt ? ". Die gro\u00dfe Zahl oben ist die Leistung am Ausgang, darin steckt auch der Hausakku. Darum gehen die beiden auseinander." : ", die ganze Anlage " + (s.gesamt < 0 ? "zieht " : "liefert ") + fW(s.gesamt) + ".")
        + (s.unklar ? (s.fehlt ? " Ob das zusammenpasst, l\u00e4sst sich nicht sagen: In der Einrichtung fehlt, wie viel der Hausakku l\u00e4dt oder abgibt." : " Ob das zusammenpasst, l\u00e4sst sich gerade nicht sagen, weil ein Messwert am Akku fehlt.")
        : s.klein ? " Der Unterschied kann vom Zusatzakku und seinen Modulen kommen." : !s.warnt ? "" : (" Das passt nicht zusammen. Pr\u00fcf in der Einrichtung, ob " + (s.summe < s.gesamt ? "eine Fl\u00e4che fehlt und ob an jeder Fl\u00e4che der richtige Messwert steht." : "an jeder Fl\u00e4che der richtige Messwert steht und keiner doppelt z\u00e4hlt oder einen Akku enth\u00e4lt.")));
    setzeText(fl.summe, satz);
  }
  // KESSEL_V1: Holz: Volllaststunden mal Leistung ist die Waerme, die der Kessel gebracht hat. Gas, Oel, Pellets, Fernwaerme: der Verbrauch aus dem Zaehler, sonst aus
  // Betriebsstunden mal Leistung; mit dem Preis auch die Kosten. Je heute und diesen Monat.
  async _kesselLaden(dlg, ort, ding) {
    const zeile = (n, w) => { const z = el("div", "d-zeile fest"); z.appendChild(el("span", "d-name", n)); z.appendChild(el("span", "d-wert", w)); return z; };
    const holz = ding.platz === "holzkessel", titel = el("div", "d-abschnitt", holz ? "W\u00e4rme aus Holz" : "Verbrauch");
    const satz = (t) => ort.replaceChildren(titel, el("div", "d-satz", t));
    const zahl = (n) => zk(n, n % 1 ? (Math.round(n * 100) % 10 ? 2 : 1) : 0);
    try {
      const jetzt = Date.now(), d = new Date(jetzt), kw = ding.leistung_kw;
      const id = {}, S = {};
      for (const f of KESSEL_ZAEHLER) { const i = this._ids(ding.rollen[f])[0]; if (i) id[f] = i; }
      const start = new Date(d.getFullYear(), d.getMonth(), 1, -3).toISOString();
      const stat = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: d.toISOString(), statistic_ids: Object.values(id), period: "hour", types: ["state", "max", "min"], units: {} }) || {};
      if (this._dlg !== dlg) return;
      for (const f of Object.keys(id)) {   // KESSEL_EINHEIT_V1: die Aufzeichnung steht in der Einheit des Sensors, gerechnet wird in der Einheit der Rolle
        const mal = aufEinheit((((this._hass.states || {})[id[f]] || {}).attributes || {}).unit_of_measurement, ding.rollen[f].einheit), n = (v) => (v === null || v === undefined ? v : Number(v) * mal);
        S[f] = kesselSummen((stat[id[f]] || []).map((e) => Object.assign({}, e, { state: n(e.state), max: n(e.max), min: n(e.min) })), this._wert(ding, f).n, jetzt);
      }
      const f = KESSEL_ZAEHLER.find((x) => S[x]), s = f && S[f], h = S.volllast_h;
      const ohneArt = Object.values(id).filter((i) => { const z = this._hass.states && this._hass.states[i]; return z && !(z.attributes || {}).state_class; });
      if (!s && ohneArt.length && ohneArt.length === Object.keys(id).length) { satz("Home Assistant zeichnet den Z\u00e4hler des Kessels nicht auf, dem Sensor fehlt die Angabe \u201estate_class\u201c. Darum gibt es hier keine Summen."); return; }
      if (!s) { satz("Noch keine Aufzeichnung " + (holz ? "der Volllaststunden" : "vom Kessel") + ". Home Assistant sammelt sie ab der ersten vollen Stunde."); return; }
      const m3 = ding.kwh_je_m3 > 0 ? ding.kwh_je_m3 : KWH_JE_M3, je = f === "verbrauch_kwh" ? 1 : f === "verbrauch_m3" ? m3 : kw > 0 ? kw : 0, ct = ding.preis_ct_kwh;
      const w = (n) => (je ? kwhT(n * je) + " kWh" + (!holz && ct > 0 ? " \u00b7 " + zk(n * je * ct / 100, 2) + " \u20ac" : "") : zk(n, 1) + " h" + (holz ? " Volllast" : ""));
      const erst = new Date(s.ab), monat = erst.getDate() === 1 ? "Diesen Monat" : "Seit " + erst.getDate() + "." + (erst.getMonth() + 1) + ".";
      ort.replaceChildren(titel, zeile("Heute", w(s.heute)), zeile(monat, w(s.monat)));
      if (holz) ort.appendChild(zeile("Abbr\u00e4nde heute", String(s.abbraende)));
      else if (h && je) ort.appendChild(zeile("Betriebsstunden heute", zk(h.heute, 1) + " h"));
      ort.appendChild(el("div", "d-satz", holz ? (je ? "Gerechnet aus den Volllaststunden und " + zahl(kw) + " kW Leistung." : "Trag in der Einrichtung bei den Angaben die Leistung des Kessels ein, dann steht hier die W\u00e4rme in kWh.")
        : f === "verbrauch_kwh" ? "Vom Z\u00e4hler gemessen."
        : f === "verbrauch_m3" ? "Vom Gasz\u00e4hler gemessen, gerechnet mit " + zahl(m3) + " kWh je Kubikmeter" + (ding.kwh_je_m3 > 0 ? "." : " (\u00fcblicher Wert; der genaue steht auf der Gasrechnung).")
        : je ? "Gerechnet aus den Betriebsstunden und " + zahl(kw) + " kW Leistung. Regelt der Kessel herunter, ist es weniger."
        : "Trag in der Einrichtung bei den Angaben die Leistung des Kessels ein, dann steht hier der Verbrauch in kWh."));
      if (!holz && je && !(ct > 0)) ort.appendChild(el("div", "d-satz", "Mit dem Preis je kWh in den Angaben stehen hier auch die Kosten."));
    } catch (e) {
      if (this._dlg === dlg) satz("Nicht lesbar (" + fehlerText(e) + ").");
    }
  }
  // TAGE_V1: welche Reihen dieses Fenster je Tag zeigt -> {reihen: [{name, ids, teil, je, abzug}], lauf} oder null (Gruppe, kein Messwert)
  _tageArt(x) {
    if (!x.ding || !x.ding.rollen || x.art === "gruppe" || x.ding._eigen) return null;
    const def = TAGE[x.art === "haus" ? "#haus" : x.ding.platz] || (x.art === "geraet" && x.ding.rollen.w ? { reihen: [["Verbrauch", "w", 1]] } : null);
    if (!def) return null;
    const rolle = (f, von) => {
      const y = von || x, feld = f === "#haupt" ? y.def.hf : f, r = this._pvRolle(y.ding, feld), ids = this._ids(r), ab = this._pvAbzug(y.ding, feld);
      const eh = r && (r.einheit || ((((this._hass && this._hass.states) || {})[ids[0]] || {}).attributes || {}).unit_of_measurement);
      return ids.length ? { ids: ids, einheit: eh || "", je: aufEinheit(eh, "kW"), leistung: aufEinheit(eh, "kW") !== 1 || eh === "kW", abzug: ab ? ab.eid : null, hoch: ab ? ab.hoch : null, betrag: feld === "el_phasen_w" } : null;
    };
    const reihen = def.reihen.map(([name, f, teil, nacht]) => { const r = rolle(f); return r && r.leistung ? Object.assign(r, { name: name, teil: teil, nacht: !!nacht }) : null; }).filter(Boolean);
    const z = def.lauf && !def.laufName ? this._ids(x.ding.rollen.laeuft) : [], l = def.lauf && !z.length && rolle(def.lauf[0]);
    const lauf = l ? Object.assign(l, { ueber: l.leistung ? def.lauf[1] / 1000 / l.je : def.lauf[1], name: def.laufName || "" }) : z.length === 1 ? { ids: [], zustand: z[0], name: "" } : null;
    const n = x.art === "haus" && this._modell ? this._modell.ansichten.find((y) => y.ding && y.ding.platz === "netz") : null, netz = n && rolle("w", n);
    return reihen.length || lauf ? { reihen: reihen, lauf: lauf, netz: netz && netz.leistung ? netz : null } : null;
  }
  // -> je Reihe {name, einheit, ganz, T: [{t, v, da}] je Tag}
  _tageZeilen(art, stat, jetzt, von) {
    const st = this._hass.states || {}, W = {}, ids = tageIds(art);
    for (const id of ids) W[id] = new Map((stat[id] || []).filter((e) => e.mean !== null && e.mean !== undefined).map((e) => [typeof e.start === "number" ? (e.start < 1e11 ? e.start * 1000 : e.start) : Date.parse(e.start), Number(e.mean)]));
    const summen = (r) => {
      const mal = (id) => aufEinheit((((st[id] || {}).attributes) || {}).unit_of_measurement, r.einheit), M = r.ids.map(mal), am = r.abzug ? mal(r.abzug) : 1, hm = r.hoch ? mal(r.hoch) : 1, L = [];
      const X = r.ids.map((id, i) => (r.nacht ? nachtFuellen(W[id], r.je * M[i], von, jetzt) : W[id]));
      const H = r.hoch ? nachtFuellen(W[r.hoch], r.je * hm, von, jetzt) : null;
      for (const t of X[0].keys()) {
        let v = 0, halb = false;
        r.ids.forEach((id, i) => { const n = X[i].has(t) ? X[i].get(t) * M[i] : NaN; v += r.betrag ? Math.abs(n) : n; });   // fehlt ein Glied, fehlt der Abschnitt
        if (r.abzug) {   // PV_TAG_GANZ_V1: weiss niemand, was der Zusatzakku gab oder seine Module luden, ist der Abschnitt nur halb bekannt; steht die PV, ist es egal
          const a = W[r.abzug].get(t) * am, h = H ? H.get(t) * hm : NaN, steht = v * r.je < 0.005;
          halb = !steht && (!isFinite(a) || (a < 0 && !!H && !isFinite(h)));
          v = pvModule(v, a, h);
        }
        L.push([t, v, halb]);
      }
      return tageSummen(L, jetzt, r.je, r.ueber === undefined ? 0 : r.ueber);
    };
    const zeilen = art.reihen.map((r) => ({ name: r.name, einheit: "kWh", T: summen(r).map((x) => ({ t: x.t, v: r.teil < 0 ? x.minus : x.plus, da: x.da, voll: x.voll })) }));
    if (art.lauf) {
      const T = art.lauf.zustand ? laufSummen(stat["#" + art.lauf.zustand] || [], jetzt) : summen(art.lauf), n = art.lauf.name ? art.lauf.name + " " : "";
      zeilen.push({ name: n ? n + "l\u00e4uft" : "Laufzeit", einheit: "h", T: T.map((x) => ({ t: x.t, v: x.stunden, da: x.da, voll: x.voll })) });
      if (!n) zeilen.push({ name: "Starts", einheit: "", ganz: true, T: T.map((x) => ({ t: x.t, v: x.starts, da: x.da, voll: x.voll })) });
    }
    const vb = zeilen.find((r) => r.name === "Verbrauch");
    if (art.netz && vb) {   // was nicht aus dem Netz kam; an Tagen, an denen das Netz mehr lieferte, als das Haus brauchte (Akku geladen), 0
      const N = summen(art.netz);
      zeilen.push({ name: "Nicht aus dem Netz", einheit: "%", ganz: true, T: vb.T.map((x, i) => ({ t: x.t, v: x.v > 0.05 ? Math.round(100 * Math.max(0, 1 - N[i].plus / x.v)) : 0, da: x.v > 0.05 && x.da && N[i].da, voll: x.voll && N[i].voll })) });
    }
    return zeilen;
  }
  // die Fuenf-Minuten-Werte aller Messwerte und, wo das Geraet selbst sagt, ob es laeuft, dessen Zustaende ("#<entity>")
  async _tageHolen(arten, von, jetzt) {
    const ids = Array.from(new Set([].concat.apply([], arten.map(tageIds)))), zu = Array.from(new Set(arten.map((a) => a.lauf && a.lauf.zustand).filter(Boolean)));
    const start = new Date(von).toISOString(), ende = new Date(jetzt).toISOString(), aus = {};
    if (ids.length) Object.assign(aus, await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: ende, statistic_ids: ids, period: "5minute", types: ["mean"], units: {} }) || {});
    if (zu.length) {
      let hist = {};   // scheitert nur diese Abfrage, bleiben die anderen Zahlen stehen
      try { hist = await this._hass.callWS({ type: "history/history_during_period", start_time: start, end_time: ende, entity_ids: zu, minimal_response: true, no_attributes: true, significant_changes_only: false }) || {}; } catch (e) { aus.fehler = fehlerText(e); }
      for (const id of zu) aus["#" + id] = (Array.isArray(hist[id]) ? hist[id] : []).map((z) => [Math.max(von, z.lc !== undefined ? z.lc * 1000 : z.lu !== undefined ? z.lu * 1000 : Date.parse(z.last_changed || z.last_updated)), z.s !== undefined ? z.s : z.state]).filter((z) => isFinite(z[0]));
    }
    return aus;
  }
  // HEUTE_V1: dieselbe Rechnung fuer die Kacheln, eine Abfrage fuer alle, nur solange das Bild zu sehen ist
  _heuteTakt() {
    const h = this._hass, jetzt = Date.now(), H = this._heute;
    if (H && this._modell && !this._heuteGilt(H)) { this._heute = null; this._heuteDa = false; this._heuteT = 0; this._allesNeu(); }   // veraltet oder von gestern: die Zeilen gehen
    if (!h || typeof h.callWS !== "function" || !this._modell || !this._sichtbar || document.hidden || jetzt - this._heuteT < HEUTE_TAKT_MS) return;
    this._heuteT = jetzt;
    const arten = this._modell.ansichten.map((x) => [x, this._tageArt(x)]).filter((p) => p[1]);
    if (!arten.length) { this._heuteDa = true; return; }
    const d = new Date(jetzt), modell = this._modell;
    const von = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() - TAGE_SLOT_MS;
    this._tageHolen(arten.map((p) => p[1]), von, jetzt).then((stat) => this._sicher(() => {
      if (this._modell !== modell) return;
      const N = { t: jetzt, tag: d.getDate(), je: new Map() };
      for (const [x, art] of arten) for (const r of this._tageZeilen(art, stat, jetzt, von)) { const z = r.T[TAGE_N - 1]; if (z.voll) N.je.set(x.id + "|" + r.name, z.v); }
      this._heute = N;
      this._heuteDa = true;
      this._allesNeu();
    })).catch(() => this._sicher(() => { if (this._modell === modell) { this._heuteDa = true; this._allesNeu(); } }));   // ohne Aufzeichnung keine Zeile oder der Zaehler; dass der Verlauf fehlt, sagt das Fenster
  }
  _heuteGilt(H) { return Date.now() - H.t < HEUTE_ALT_MS && H.tag === new Date().getDate(); }
  _heuteWert(id, name) {
    const H = this._heute, v = H && this._heuteGilt(H) ? H.je.get(id + "|" + name) : undefined;
    return v === undefined ? null : v;
  }
  async _tageLaden(dlg, ort, art) {
    try {
      const jetzt = Date.now(), d = new Date(jetzt);
      const start = new Date(d.getFullYear(), d.getMonth(), d.getDate() - TAGE_N + 1).getTime() - TAGE_SLOT_MS;   // einen Abschnitt davor: lief es um Mitternacht schon?
      const stat = await this._tageHolen([art], start, jetzt);
      if (this._dlg !== dlg) return;
      const zeilen = this._tageZeilen(art, stat, jetzt, start);
      const mit = zeilen.filter((r) => r.T.some((x) => x.da));
      if (!mit.length && !stat.fehler) return;   // ohne Aufzeichnung kein leerer Abschnitt; dass der Verlauf fehlt, sagt die Kurve
      const wt = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"], aus = [el("div", "d-abschnitt", "Je Tag")];
      let luecke = false;
      const farben = (this._dlg && this._dlg._farben) || KURVE_FARBEN;   // FARBEN_V1
      mit.forEach((r, k) => {
        const hoch = Math.max.apply(null, r.T.map((x) => x.v).concat(1e-9)), box = el("div", "d-tage-r");
        box.setAttribute("data-reihe", r.name);
        for (const x of r.T) {
          const s = el("div"), da = x.da, halb = da && !x.voll;
          luecke = luecke || halb;
          const b = el("i");
          b.style.height = da ? Math.max(x.v > 0 ? 2 : 0, Math.round(48 * x.v / hoch)) + "px" : "0";
          b.style.background = farben[k % farben.length];
          s.append(el("b", null, !da ? "\u2013" : (r.ganz ? String(x.v) : zk(x.v, x.v < 10 ? 1 : 0)) + (halb ? "*" : "")), b, el("small", null, x.t === r.T[TAGE_N - 1].t ? "heute" : wt[new Date(x.t).getDay()]));
          box.appendChild(s);
        }
        aus.push(el("div", "d-tage-n", r.name + (r.einheit ? " (" + r.einheit + ")" : "")), box);
      });
      if (stat.fehler) aus.push(el("div", "d-satz", "Laufzeit und Starts sind nicht lesbar (" + stat.fehler + ")."));
      if (luecke) aus.push(el("div", "d-satz", "* An diesem Tag fehlen Messwerte, die Zahl ist ungenau."));
      ort.replaceChildren.apply(ort, aus);
    } catch (e) {
      if (this._dlg === dlg) ort.replaceChildren(el("div", "d-abschnitt", "Je Tag"), el("div", "d-satz", "Nicht lesbar (" + fehlerText(e) + ")."));
    }
  }
  async _kurveLaden(dlg, kasten, reihen, std) {
    const nr = kasten._nr = ++this._kurveNr;   // je Verlauf die eigene Nummer: umgeschaltet zaehlt nur die letzte Abfrage
    const satz = (t) => { const s = el("div", "d-satz", t); s.setAttribute("data-rolle", "kurve-satz"); kasten.replaceChildren(s); };
    try {
      const hass = this._hass;
      if (!hass || typeof hass.callWS !== "function") { satz("Verlauf nicht lesbar (keine Verbindung)."); return; }
      const jetzt = Date.now();
      const T0 = Math.floor((jetzt - std * 3600000) / KURVE_SLOT_MS) * KURVE_SLOT_MS;
      const n = Math.max(1, Math.ceil((jetzt - T0) / KURVE_SLOT_MS));
      const ids = Array.from(new Set([].concat.apply([], reihen.map((r) => r.ids.concat(r.abzug ? [r.abzug] : [], r.hoch ? [r.hoch] : [], r.akku || [], r.netz ? r.netz.ids : [])))));   // PV_OHNE_ZUSATZAKKU_V1
      const start = new Date(T0).toISOString(), ende = new Date(jetzt).toISOString();
      const roh = {}, wasser = new Set([].concat(...reihen.filter((r) => r.wasser).map((r) => r.ids)));
      const zuKalt = (id, v) => wasser.has(id) && v < (/F$/.test((((hass.states || {})[id] || {}).attributes || {}).unit_of_measurement || "") ? 33.8 : 1);   // AUSSETZER_V1: im Speicher gibt es kein Eis, 0 Grad meldet ein Fuehler, der ausfaellt
      const mitStat = ids.filter((id) => id.indexOf("sensor.") === 0);
      if (mitStat.length) {
        const stat = await hass.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: ende,
          statistic_ids: mitStat, period: "5minute", types: ["mean", "state", "min"], units: {} }) || {};
        for (const id of mitStat) {
          const liste = stat[id];
          if (!Array.isArray(liste) || !liste.length) continue;
          const a = new Float64Array(n).fill(NaN);
          for (const e of liste) {
            const t = typeof e.start === "number" ? e.start : Date.parse(e.start);
            const i = Math.round((t - T0) / KURVE_SLOT_MS);
            if (i < 0 || i >= n) continue;
            const v = e.mean !== undefined && e.mean !== null ? Number(e.mean) : Number(e.state);
            if (isFinite(v) && !zuKalt(id, typeof e.min === "number" ? e.min : v)) a[i] = v;
          }
          roh[id] = a;
        }
      }
      const ohne = ids.filter((id) => !roh[id]);
      if (ohne.length) {
        const hist = await hass.callWS({ type: "history/history_during_period", start_time: start, end_time: ende,
          entity_ids: ohne, minimal_response: true, no_attributes: true, significant_changes_only: false }) || {};
        for (const id of ohne) {
          const liste = hist[id];
          if (!Array.isArray(liste) || !liste.length) continue;
          const p = [];
          for (const e of liste) {
            if (!e || typeof e !== "object") continue;
            const t = e.lu !== undefined ? e.lu * 1000 : (e.lc !== undefined ? e.lc * 1000 : Date.parse(e.last_updated !== undefined ? e.last_updated : e.last_changed));
            if (isFinite(t)) p.push([t, zahlAus(e.s !== undefined ? e.s : e.state)]);
          }
          p.sort((a, b) => a[0] - b[0]);
          const a = new Float64Array(n).fill(NaN);
          let q = 0, letzter = NaN;
          for (let i = 0; i < n; i++) {   // letzter bekannter Wert am Ende des Abschnitts
            const bis = T0 + (i + 1) * KURVE_SLOT_MS;
            while (q < p.length && p[q][0] <= bis) { letzter = p[q][1]; q++; }
            a[i] = zuKalt(id, letzter) ? NaN : letzter;
          }
          roh[id] = a;
        }
      }
      if (nr !== kasten._nr || this._dlg !== dlg) return;   // Fenster ist inzwischen zu oder ein anderes
      const linien = [];
      for (const r of reihen) {
        if (r.ids.concat(r.akku || []).some((id) => !roh[id])) continue;
        const a = new Float64Array(n).fill(NaN), mal = {};
        for (const id of r.ids.concat(r.akku || [], r.abzug || [], r.hoch || [])) mal[id] = aufEinheit((((hass.states || {})[id] || {}).attributes || {}).unit_of_measurement, r.einheit);   // LISTE_EINHEIT_V1: der Verlauf traegt dieselbe Einheit wie der Wert
        for (let i = 0; i < n; i++) {
          let s = 0;
          for (const id of r.ids) { const v = roh[id][i] * mal[id]; s += r.betrag ? Math.abs(v) : v; }
          if (r.akku) s += Math.max(0, roh[r.akku[0]][i] * mal[r.akku[0]]) - Math.max(0, roh[r.akku[1]][i] * mal[r.akku[1]]);   // PV_FLAECHEN_ZEIGEN_V1: Hybrid
          if (r.nurPlus) s = r.akku ? Math.max(0, s) : pvPlus(s);
          const ab = r.abzug && roh[r.abzug] ? roh[r.abzug][i] * mal[r.abzug] : NaN;   // PV_OHNE_ZUSATZAKKU_V1: tot oder ohne Verlauf -> roh
          a[i] = r.abzug ? pvModule(s, ab, r.hoch && roh[r.hoch] ? roh[r.hoch][i] * mal[r.hoch] : NaN) : s;
        }
        let netz = null;   // LADE_HERKUNFT_V1
        if (r.netz && r.netz.ids.every((id) => roh[id])) {
          const je = r.netz.ids.map((id) => aufEinheit((((hass.states || {})[id] || {}).attributes || {}).unit_of_measurement, r.einheit));
          netz = a.map((v, i) => Math.min(Math.max(0, v), Math.max(0, r.netz.ids.reduce((s, id, k) => s + roh[id][i] * je[k], 0))));   // fehlt eins von beiden, NaN
          if (!netz.some((v) => isFinite(v))) netz = null;
        }
        if (a.some((v) => isFinite(v))) linien.push({ r: r, a: a, netz: netz });
      }
      if (!linien.length) { satz("F\u00fcr die letzten " + (std > 48 ? std / 24 + " Tage" : std + " h") + " ist kein Verlauf gespeichert."); return; }
      const breite = Math.round(kasten.getBoundingClientRect().width) - 20;
      kasten.replaceChildren.apply(kasten, this._kurveZeichnen(linien, n, reihen.length - linien.length, breite > 200 ? breite : 600, std));
    } catch (e) {
      if (nr === kasten._nr && this._dlg === dlg) satz("Verlauf nicht lesbar (" + fehlerText(e) + ").");
    }
  }
  _kurveZeichnen(linien, n, fehlen, W, std) {
    const H = 190, L = 52, Rr = 10, O = 10, U = 22;
    let lo = Infinity, hi = -Infinity;
    for (const l of linien) for (const v of l.a) if (isFinite(v)) { if (v < lo) lo = v; if (v > hi) hi = v; }
    const einheit = linien[0].r.einheit;
    if (einheit === "W" || einheit === "kW" || einheit === "%") lo = Math.min(lo, 0);
    if (einheit === "W" && hi - lo < 10) hi = lo + 10;   // ACHSE_NULL_V1: durchgehend (fast) 0 W -> 0/5/11 W statt 0/1/1 W
    if (hi - lo < 1e-9) { hi = lo + 1; }
    const rand = (hi - lo) * 0.06;
    hi = einheit === "%" && hi <= 100 ? Math.min(hi + rand, 100) : hi + rand;   // KURVE_PROZENT_V1: nie "101 %" an der Achse
    if (!(lo === 0 && (einheit === "W" || einheit === "kW" || einheit === "%"))) lo -= rand;
    const xf = (i) => L + ((i + 0.5) / n) * (W - L - Rr), yf = (v) => O + (1 - (v - lo) / (hi - lo)) * (H - O - U);
    const svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "aria-label": "Verlauf der letzten " + std + " Stunden" });
    const fmt = (v) => fEinheit({ st: "ok", n: hi - lo >= 20 ? Math.round(v) : v, s: String(v), einheit: einheit });   // sonst "6366,62 L", breiter als der Rand
    for (const v of [lo, (lo + hi) / 2, hi]) {
      svg.appendChild(svgEl("line", { "class": "achse", x1: L, x2: W - Rr, y1: r1(yf(v)), y2: r1(yf(v)) }));
      const t = svgEl("text", { x: L - 5, y: r1(yf(v) + 4), "text-anchor": "end" });
      t.textContent = fmt(v);
      svg.appendChild(t);
    }
    const marken = std > 48 ? [[0, "vor 3 Tagen", "start"], [1 / 3, "2 Tagen", "middle"], [2 / 3, "1 Tag", "middle"], [1, "jetzt", "end"]] : [[0, "vor " + std + " h", "start"], [0.5, "vor " + (std / 2) + " h", "middle"], [1, "jetzt", "end"]];
    for (const m of marken) {
      const t = svgEl("text", { x: r1(L + m[0] * (W - L - Rr)), y: H - 6, "text-anchor": m[2] });
      t.textContent = m[1];
      svg.appendChild(t);
    }
    const legende = el("div", "d-legende"), her = linien.find((l) => l.netz && l.a.some((v, i) => v >= RUHE_LADEN_W * aufEinheit("W", einheit) && isFinite(l.netz[i])));
    let herSatz = null;
    if (her) {   // LADE_HERKUNFT_V1: die Flaeche unter der Ladekurve, unten das Netz, darueber der Rest
      const F = ["", ""], kwh = [0, 0], f = aufEinheit(einheit, "kW") * KURVE_SLOT_MS / 3600000, da = (i) => i < n && isFinite(her.a[i]) && isFinite(her.netz[i]), auf = (i) => Math.max(0, her.a[i]);
      let fehlt = false;   // die letzten 20 min nicht: die Statistik des Netzes haengt ein paar Minuten nach, das ist kein Ausfall
      for (let i = 0; i < n - 4; i++) if (isFinite(her.a[i]) && !da(i) && auf(i) * aufEinheit(einheit, "W") >= RUHE_LADEN_W) fehlt = true;
      for (let i = 0; i < n; i++) {
        if (!da(i)) continue;
        let j = i;
        while (da(j + 1)) j++;
        const zug = (oben, unten) => { let d = ""; for (let q = i; q <= j; q++) d += (d ? " L" : "M") + r1(xf(q)) + " " + r1(yf(oben(q))); for (let q = j; q >= i; q--) d += " L" + r1(xf(q)) + " " + r1(yf(unten(q))); return d + " Z "; };
        F[0] += zug((q) => her.netz[q], () => 0);
        F[1] += zug(auf, (q) => her.netz[q]);
        for (let q = i; q <= j; q++) { kwh[0] += her.netz[q] * f; kwh[1] += (auf(q) - her.netz[q]) * f; }
        i = j;
      }
      const worte = ["aus dem Netz", her.r.netz.sonne ? "aus der Sonne" : "nicht aus dem Netz"];
      const farben = [HERKUNFT_FARBEN[0], HERKUNFT_FARBEN[her.r.netz.sonne ? 1 : 2]];
      worte.forEach((w, k) => {
        const p = svgEl("path", { d: F[k].trim(), "data-herkunft": k ? "rest" : "netz" }), e = el("span", null, "geladen " + w), q = el("i");
        p.style.fill = farben[k]; p.style.fillOpacity = "0.55"; p.style.stroke = "none";
        q.style.background = farben[k]; q.style.height = "10px";
        svg.appendChild(p); e.prepend(q); legende.appendChild(e);
      });
      herSatz = el("div", "d-satz", "In dieser Zeit geladen: " + kwhT(kwh[0]) + " kWh " + worte[0] + ", " + kwhT(kwh[1]) + " kWh " + worte[1] + ". Nimmt das Haus w\u00e4hrend des Ladens Strom aus dem Netz, z\u00e4hlt er zuerst zum Ladestrom." + (fehlt ? " Zeitweise fehlt der Messwert am Netz, dort ist die Kurve nicht gef\u00e4rbt und die Ladung nicht mitgez\u00e4hlt." : ""));
      herSatz.setAttribute("data-rolle", "herkunft");
    }
    const reihenFarben = (this._dlg && this._dlg._farben) || KURVE_FARBEN;   // FARBEN_V1
    linien.forEach((l, k) => {
      let d = "", offen = false;
      for (let i = 0; i < n; i++) {
        const v = l.a[i];
        if (!isFinite(v)) { offen = false; continue; }
        d += (offen ? " L" : " M") + r1(xf(i)) + " " + r1(yf(v));
        offen = true;
      }
      const c = reihenFarben[k % reihenFarben.length];
      const p = svgEl("path", { "class": "linie", d: d.trim(), "data-reihe": l.r.feld });
      p.style.stroke = c;
      svg.appendChild(p);
      if (l.r.name) { const e = el("span", null, l.r.name); const i = el("i"); i.style.background = c; e.prepend(i); legende.appendChild(e); }
    });
    const out = [svg];
    if (legende.childNodes.length) out.push(legende);
    if (herSatz) out.push(herSatz);
    if (fehlen > 0) out.push(el("div", "d-satz", fehlen === 1 ? "F\u00fcr einen Wert ist kein Verlauf gespeichert." : "F\u00fcr " + fehlen + " Werte ist kein Verlauf gespeichert."));
    return out;
  }
}

if (!customElements.get("energiesteuerung-anlagenbild")) {
  customElements.define("energiesteuerung-anlagenbild", EnergiesteuerungAnlagenbild);
}
