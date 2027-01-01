// ZEITSTRAHL_V8 (23.12.2026): HANDY_KLAR_V1 -- am Handy liegt nichts mehr uebereinander (Nutzer 23.12.: "am handy ist teilweise bissl ueberlagert"): Linien fuer
//   jetzt, Ablesen, Tage und Stunden laufen nur durch Kopf und Spuren, nie durch Namen, Werte und Liste, und liegen unter den Woertern; die Uhrzeit-Marke
//   verdraengt Rueckschau/Vorschau; schmale Handys (unter 326 px Seite) werden nicht mehr gestaucht. NETZ_ANTEIL_V1 -- am Verbrauch steht, wie viel aus dem Netz kommt.
//   dazu HAUS_AC_V1 -- der Haushalt stimmt auch, wenn ein Akku ohne Leistung und zwei PV-Werte da sind (P6-B1); "Was die App vorhat"
//   statt "Absicht je Stellweg", nur Dinge, die das Haus hat (P6-C6, C7); am Handy verdeckt nichts mehr "Plan in kWh" (P6-C2, C4).
// ZEITSTRAHL_V7 (22.12.2026): ZEITSTRAHL_KLAR_V1 -- dasselbe Bild, leichter zu lesen (Nutzer 22.12. 09:55-09:57: "hellgruen und ueber Untergrenze verstehe ich
//   nicht", "wenn er geladen wird, sieht man am Akku selber nicht", "leicht erfassbar und trotzdem stark an Informationen", an das Bisherige angelehnt).
//   Links an jeder Zeile stehen Name, Wert und Zustand zur gewaehlten Zeit; die Teile von "Strom" tragen dort ihre Farbe (Legende und Ablese-Leiste in einem).
//   ZUSTAND_BAND_V1: Akku, Puffer und Warmwasser zeigen an ihrer eigenen Zeile, was sie tun (laedt mit Sonne, laedt aus dem Netz, versorgt das Haus,
//   ruht, gesperrt, voll, leer; Waermepumpe/Holz/Sonne laedt, gibt Waerme ab); beim Akku auch als Farbe unter der Kurve. Einzelne Viertel sind geglaettet.
//   Weggefallen: Untergrenze und "ueber Untergrenze" (die Reserve der Waermepumpe, gemessen 30 %, im Plan 96-100 % -- zwei verschiedene Groessen unter einem Namen).
//   ANSCHLUSS_V1: Plan-Kurven beginnen am Messwert (vorher Sprung an der Jetzt-Linie). PREIS_GESCHAETZT_V1: angenommene Preise blass und benannt.
//   EINSPEISUNG_V1: eingespeister Strom ist sichtbar und zaehlt im Plan nicht mehr als "Akku laedt" (Reihen akku_leistung, einspeisung aus zeitstrahl.py V18).
//   Die Zeilen der Geraete zeichnet baender.js (<energiesteuerung-baender>), auf derselben Achse eingehaengt; ohne die Datei bleiben die Balken wie bisher.
// ZEITSTRAHL_V6 (22.12.2026): DASHBOARD_SCHEMA_V1 -- Verlauf und Plan zeigen dasselbe Energieschema wie Bild und Einrichtung. Gemessen an vier fremden Haeusern:
//   Akku, Puffer, Waermepumpe, Auto und Solar standen auch dort, wo es sie nicht gibt (der Plan liefert ihre Reihen mit lauter Nullen), der Heizstab fehlte.
//   SCHEMA_SPUREN_V1: eine Plan-Reihe ohne Messung erscheint nur, wenn das Haus das Ding hat (Feld platz der Reihe); ein Festpreis bekommt keine Preis-Spur.
//   HEIZSTAB_SPUR_V1: der Heizstab ist eine Lage im Verbrauch (gemessen heizstab.w, Plan-Reihe heizstab) und zaehlt zur Summe Verbrauch; vorher war er nur vom
//   Haushalt abgezogen. Ohne Vorlage holz.brennt gilt die Abgastemperatur wie im Bild, ohne PV am Haus ist der Haushalt der Netzbezug.
//   Nach "Konfigurieren" holt die Seite den Verlauf neuer Entities sofort (vorher bis zu 5 min leer).
// ZEITSTRAHL_V5 (08.12.2026, Buendel e4912a, Nutzer 07.12. 20:59 "die Anzeige mit der Maus liegt ... ausserhalb des Scrollbereichs", "mobil geht
//   diese Anzeige vermutlich gar nicht", "viele Zahlen; Puffer waere in Prozent hilfreicher", "Netzbezug, waehrend aus dem Netz der Akku geladen
//   wird, ist als solcher nicht zu erkennen", "insgesamt mal komplett durchdenken"; Rueckweg: ein --zurueck e4912a):
//   ABLESE_LEISTE_V1 -- statt des schwebenden Kastens und des Dialogs EINE Ablese-Leiste direkt ueber dem Bild (position sticky, dazu eine Klemme
//   an den sichtbaren Bereich des Fensters und der scrollenden Vorfahren): Zeit, gemessen/Plan und drei Gruppen Strom / Akku / Waerme in
//   Klartext, nur was man zum Verstehen braucht. Ohne Zeiger steht "jetzt". Maus: Ueberfahren zeigt, Klick haelt fest; Touch/Stift: Tippen und
//   waagrecht Ziehen setzen den Zeitpunkt, er bleibt stehen; ein Tipp ausserhalb des Bildes, x oder Esc loest. Tastatur: Pfeile +-15 min
//   (Umschalt 1 h), Pos1 = jetzt. Senkrechte am Zeitpunkt. Verlauf einer Reihe weiter ueber die Legende.
//   STROM_STAPEL_V1 -- Verbrauch gestapelt (Haushalt, Geraete, Waermepumpe, Auto; Hoehe = Summe), PV als Linie darueber; Netzbezug nach unten,
//   der Anteil, der den Akku laedt, schraffiert und benannt (gemessen: min(Akku-Ladung, Netzbezug) ab 0,05 kW -- bei Bezug ist alle PV im
//   Haus; Plan: Reihe netzladen von zeitstrahl.py V12); die untere Achse ohne Minus, hoechstens 3 Marken je Seite.
//   PUFFER_PROZENT_V1 -- Puffer in % (0 = leer = 0 kWh, 100 = voll = puffer_voll.voll_kwh der Plan-Datei, die Decke, bis zu der die
//   Waermepumpe laedt); ohne Feld wie bisher kWh. Waermepumpe EINE Bandzeile (hell = darf laufen, dunkel = laeuft), Bandzeilen beschriftet
//   im Bild. Legende gruppiert unter dem Bild (Strom / Akku / Waerme), Schraffuren erklaert; Farben nach Okabe-Ito (farbenblind-tauglich),
//   jede Bedeutung auch als Form oder Wort. Handy (schmal): Fenster -24 h .. +24 h statt -24 .. +48, Leiste als festes Raster.
//   Nach dem unabhaengigen Blick (08.12.): Leiste mit festen Plaetzen (huepft nicht), Ablese-Linie gestrichelt mit Uhrzeit, "jetzt" an der
//   Jetzt-Linie, Namen im linken Rand, Spur-Titel ueber der Spur, Netz-Anteil "laedt den Akku" unten an der Saeule, Akku-Leistung im Plan
//   aus der Bilanz, Untergrenze als Linie, Woerter (aufgespart, nichts aus dem Netz), Legende am Handy einklappbar.
// ZEITSTRAHL_V4 (04.12.2026, Buendel e3712b): ZEILEN_MIT_WERT_V1, ZEIT_GLEICH_V1 (bleibt: Zeit der Ablese-Leiste = Slot/Viertel), LIVE_SPITZE_V1 (bleibt).
// ZEITSTRAHL_V3 (04.12.2026, Buendel e3612f): PREIS_FARBE_V1 (bleibt), NETZ_UNTEN_V1 (bleibt: EINE Skala oben = unten), MAUS_WERTE_V1 (abgeloest
//   durch ABLESE_LEISTE_V1).
// ZEITSTRAHL_V2 (03.12.2026, Buendel e3412f): AKKU_HALTEN_ANZEIGE_V1 (Schraffur, Baender grau/hellgruen; die Legende steht jetzt unter dem Bild),
//   PV_OHNE_ZUSATZAKKU_V1 (bleibt).
// ZEITSTRAHL_V1 (+ ableitungen) (24.11.2026, Bau-Helfer Z) -- Energiesteuerung: Zeitstrahl (Messung + Plan auf EINER Achse) und Absicht je Stellweg.
// Custom Element <energiesteuerung-zeitstrahl>: Vanilla-JS, eigenes SVG, keine Fremd-Bibliothek, keine ha-*-Elemente.
// Eigenschaften (setzt die Rahmen-Seite): anzeige (ANZEIGE_V1, einmal) . hass (bei jeder Zustandsaenderung) . narrow . plan (PLAN_V1 | null).
// Achse -24 h .. jetzt .. +48 h (schmal -12 .. +36 h); je Reihe EIN <path> (Messung links, Plan rechts unter einem hellen Schleier).
// Welche Entity: nur ueber anzeige (Rolle = Katalog-Schluessel der Rolle; Listen werden summiert); was der Standort nicht hat, faellt weg.
// Verlauf: recorder/statistics_during_period (5 min); Entities ohne Statistik ueber history/history_during_period. Abruf beim ersten
// Mal, dann alle 5 min, nie bei verborgener Seite; dazwischen haengt hass.states die juengsten Werte an (nur die betroffenen Pfade).
// Liest nur: callWS ausschliesslich fuer recorder/* und history/*; keine Regler, kein Schreiben.
// Reines ASCII: Umlaute als \u-Escapes.

const ZS_VERSION = "ZEITSTRAHL_V8";
const ZEILEN_MIT_WERT = true;      // ZEILEN_MIT_WERT_V1: die Ablese-Leiste nennt nur, was einen Wert hat
const ZEIT_GLEICH = true;          // ZEIT_GLEICH_V1: Zeit = Beginn des 5-min-Slots / der Minute / des Viertels, EINE Jetzt-Grenze je Abfrage
const LIVE_SPITZE = true;          // LIVE_SPITZE_V1 (aus = V3: Live-Wert ueber der Skala bis zum naechsten Bild abgeschnitten)
const VIERTEL = 900000;
const SLOT = 300000;                 // 5 min, Raster der Statistik
const VOR_MS = 24 * 3600000;
const NACH_MS = 48 * 3600000;
const VOR_SCHMAL_MS = 24 * 3600000;  // ABLESE_LEISTE_V1: am Handy kuerzen statt quetschen -- 48 h: die letzte Nacht (gemessen) und die naechste (Plan)
const NACH_SCHMAL_MS = 24 * 3600000;
const ABRUF_ALLE = 300000;           // Verlauf alle 5 min neu
const NEU_NACH_FEHLER = [5000, 15000, 45000, 60000];   // nach einem Fehler gleich wieder versuchen, dann jede Minute
const VERLAUF_GILT = 1800000;        // STAND_BLEIBT_V1: so lange ist ein stehen gebliebener Verlauf nur ein Hinweis, danach ein Fehler
const LUECKE = 20 * 60000;           // Messluecke > 20 min: Linie bricht ab
const LIVE_MAX = 120;
// TAGE_BLAETTERN_V1 (Wunsch vom Nutzer 28.12.2026): ein vergangener Kalendertag statt "jetzt". Geladen wird er erst beim Blaettern, immer nur dieser eine; solange die Seite offen ist, bleibt er da.
const TAGE_MERKEN = 20;
const TAG_FERTIG_MS = 30 * 60000;    // so lange nach Mitternacht rechnet Home Assistant noch an den letzten Abschnitten
const BLAETTER_WARTE_MS = 200;
// SICHER_STREIFEN_V1 (Nutzer 30.12.2026: das Verblassen "sieht aus wie ein kaputter Monitor"): Kurven und Flaechen bleiben durchgehend klar. Wie sicher der Plan ist, steht nur an EINER Stelle: in einem
// schmalen Streifen unter den Uhrzeiten, dazu als Satz im Kopf und beim Ablesen.
// SICHER_KLAMMER_V1 (Nutzer 30.12.2026: "sicher, voraussichtlich so und noch sehr unsicher"): im Streifen stehen Klammern: volle mit Haken = sicher, gestrichelt = voraussichtlich, ohne = noch offen.
// Was wo steht, rechnet die App (basis/plan_sicher.py, Feld sicher.klammer der Plan-Datei) aus den Treffern dieses Hauses; unter dem Bild steht, was die Klammern heissen und wie oft es bisher so blieb.
// Ohne das Feld (auch: aeltere App) gibt es keinen Streifen und keinen Satz: dann wird auch nichts behauptet.
const SICHER_FASSUNG = "PLAN_SICHER_V1";
const SICHER_WORT = ["noch offen", "voraussichtlich so", "sicher"], SICHER_IM_BILD = [[], ["voraussichtlich"], ["\u2713 sicher", "\u2713"]];
const PLAN_ALT_MS = 45 * 60000;   // ein aelterer Plan heisst im Kopf alt, dann gilt auch keine Klammer mehr
const SICHER_H = 15;   // Hoehe in Pixeln
// WW_QUELLE_V1 (Frage vom Nutzer 29.12.2026: "wo soll das Warmwasser um 18 Uhr herkommen?"): das Band am Warmwasser nennt im Plan die Quelle, solange sie den Speicher heizt oder warm haelt, auch
// bevor der Puffer voller wird. Feld ww_quelle der Plan-Datei (zeitstrahl.py), je Viertel h geplantes Holz, b laufendes Feuer, s Sonne, e Heizstab, w Waermepumpe, p Puffer, - keine davon
const WW_QUELLE_FASSUNG = "WW_QUELLE_V1", WW_QUELLE = { h: "holzplan", b: "holz", s: "solar", e: "heizstab", w: "wp", p: "auspuffer" };
const DECKUNG = 0.95;                // fehlt mehr vom Tag, steht keine Summe da
const AUS_MERKER = "energiesteuerung.zeitstrahl.aus";   // LEGENDE_SCHALTET_V1: was auf diesem Geraet ausgeblendet ist
const MIT_AUS = { netzladen: "netz", einspeisung: "pv" };   // haengt im Bild an der anderen Flaeche und geht mit ihr
const MONAT = ["Januar", "Februar", "M\u00e4rz", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];
const TAG_GANZ = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"];
function tagAb(t, plus) { const d = new Date(t); return new Date(d.getFullYear(), d.getMonth(), d.getDate() + (plus || 0)).getTime(); }   // Mitternacht, auch bei Zeitumstellung
function stundeAb(t) { const o = t - new Date(t).getTimezoneOffset() * 60000; return t - (((o % 3600000) + 3600000) % 3600000); }   // Beginn der Ortsstunde: es gibt Orte mit halben Stunden, und die Vorhersage zaehlt Ortsstunden
export function dauerWort(min) { const m = Math.round(min), h = Math.floor(m / 60); return !h ? m + " min" : m % 60 ? h + " h " + (m % 60) + " min" : h + " h"; }
// PV_RUECKBLICK_V1: Summe der Vorhersage ueber den Tag; NaN, sobald eine Stunde fehlt, in der die Sonne haette scheinen koennen (davor und danach nicht beide 0)
export function vorSumme(vor, T0, T1) {
  const w = [];
  for (let t = T0; t < T1; t += 3600000) w.push(vor.has(t) ? vor.get(t) : NaN);
  if (!w.some((v) => isFinite(v))) return NaN;
  const nah = (i, r) => { while (i >= 0 && i < w.length && !isFinite(w[i])) i += r; return i >= 0 && i < w.length ? w[i] : 0; };
  return w.every((v, i) => isFinite(v) || (nah(i, -1) === 0 && nah(i, 1) === 0)) ? w.reduce((a, v) => a + (isFinite(v) ? v : 0), 0) : NaN;
}
const PLAN_NULL = "kein Plan geliefert";
// FEHLER_KLAR_V1: was Home Assistant ablehnt, als Satz. Bricht die Verbindung ab, liefert es {type, success, error: {code: 3, message}} -- daraus wurde "[object Object]"
function fehlerText(e) {
  const f = e && typeof e === "object" && e.error && typeof e.error === "object" ? e.error : e;
  if (f === 3 || (f && f.code === 3)) return "die Verbindung zu Home Assistant war kurz weg";
  if (f && typeof f === "object") return typeof f.message === "string" && f.message ? f.message : typeof f.code === "string" || typeof f.code === "number" ? "Fehler " + f.code : "unbekannter Fehler";
  return String(f);
}
const KLEIN_KW = 0.05;               // darunter gilt eine Leistung in der Ablese-Leiste als 0 (Rauschen der Zaehler)
const PUFFER_LUECKE_MS = 45 * 60000;   // PUFFER_BILD_V1
const PUFFER_FASSUNG = "PUFFER_VOLL_V1";   // PUFFER_PROZENT_V1: Feld puffer_voll der Plan-Datei (zeitstrahl.py V12)

// Reihen. rollen = Alternativen; jede Alternative = Liste von Rollen-Schluesseln, deren Entities summiert werden ('-' davor: abziehen).
// Die erste Alternative, die der Standort ganz hat, gilt. spur: strom | preis | akku | puffer | band | intern (nur gerechnet) | null (nur Ablesen).
// platz: das Ding (Platz des Katalogs), zu dem die Reihe gehoert (SCHEMA_SPUREN_V1; "verbraucher" = irgendein gemessenes Geraet); ab: Schwelle, ab der eine Zahl
// "an" heisst (zweite Alternative einer Bandreihe).
// stapel: Lage im Verbrauchs-Stapel (STROM_STAPEL_V1); zeile: Bandzeile (zwei Reihen teilen eine Zeile: hell = frei, dunkel = laeuft).
const ABGAS_BRENNT_C = 80;           // wie anlagenbild.js: ohne die Vorlage "Holz brennt" gilt der Kessel ab dieser Abgastemperatur als brennend
const REIHEN = [
  { name: "pv", titel: "Sonne (PV)", platz: ["pv", "pv_zusatzakku"], spur: "strom", art: "flaeche", ziel: "kW", rollen: [["pv.w"], ["pv.ac_w"]] },
  { name: "haus", titel: "Haushalt", spur: "strom", art: "flaeche", stapel: 1, ziel: "kW", abgeleitet: "haus" },
  { name: "geraete", titel: "Ger\u00e4te", spur: "strom", art: "flaeche", stapel: 2, ziel: "kW", verbraucher: true, platz: "verbraucher" },
  { name: "wp", titel: "W\u00e4rmepumpe", spur: "strom", art: "flaeche", stapel: 3, ziel: "kW", betrag: true, platz: "waermepumpe", rollen: [["wp.el_w"]] },
  { name: "auto", titel: "Auto", spur: "strom", art: "flaeche", stapel: 4, ziel: "kW", platz: "auto", rollen: [["auto.w"]] },
  { name: "heizstab", titel: "Heizstab", spur: "strom", art: "flaeche", stapel: 5, ziel: "kW", platz: "heizstab", rollen: [["heizstab.w"]] },   // HEIZSTAB_SPUR_V1
  { name: "wwstrom", titel: "Warmwasser", spur: "strom", art: "flaeche", stapel: 6, ziel: "kW", strom: "wwstrom" },   // STROM_WAERME_V1: Warmwasser-Waermepumpe, Elektroboiler (Geraete mit Block wasser)
  { name: "heizstrom", titel: "Elektroheizung", spur: "strom", art: "flaeche", stapel: 7, ziel: "kW", strom: "heizstrom" },   // STROM_WAERME_V1: Infrarot, Nachtspeicher, Klima (Geraete mit Block waerme)
  { name: "netz", titel: "aus dem Netz", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, unten: true, rollen: [["netz.w"]] },   // NETZ_UNTEN_V1
  { name: "netzladen", titel: "davon in den Akku", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, unten: true, platz: "hausakku", abgeleitet: "netzladen" },   // STROM_STAPEL_V1
  { name: "vorhersage", titel: "vorhergesagt", spur: "strom", art: "linie", ziel: "kW", platz: ["pv","pv_zusatzakku"], abgeleitet: "vorhersage" },   // PV_RUECKBLICK_V1: was der Plan 24 h vorher erwartet hatte
  { name: "einspeisung", titel: "eingespeist", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, platz: ["pv", "pv_zusatzakku", "hausakku"], abgeleitet: "einspeisung" },   // EINSPEISUNG_V1
  { name: "akku", titel: "Akku", spur: "akku", art: "linie", ziel: "%", platz: "hausakku", rollen: [["akku.soc"]] },
  { name: "puffer", titel: "Puffer", spur: "puffer", art: "linie", ziel: null, platz: "puffer",
    rollen: [["puffer.inhalt_kwh"], ["puffer.mitte_c"], ["puffer.oben_c"], ["puffer.unten_c"]] },
  { name: "preis", titel: "Strompreis", spur: "preis", art: "stufe", ziel: "ct", rollen: [["preis.jetzt_eur_kwh"]] },
  { name: "wp_laeuft", titel: "W\u00e4rmepumpe l\u00e4uft", spur: "band", art: "band", zeile: "wp", platz: "waermepumpe", rollen: [["wp.verdichter"]] },
  { name: "wp_frei", titel: "W\u00e4rmepumpe darf laufen", spur: "band", art: "band", zeile: "wp", hell: true, platz: "waermepumpe", rollen: [["wp.sg4"]] },
  { name: "solar", titel: "Solar liefert", spur: "band", art: "band", zeile: "solar", platz: "solarthermie", rollen: [["solar.pumpe_an"], ["solar.pumpe"]] },
  { name: "holz", titel: "Holz brennt", spur: "band", art: "band", zeile: "holz", platz: "holzkessel", ab: ABGAS_BRENNT_C, rollen: [["holz.brennt"], ["kessel.abgas_c"], ["kessel.brennt"]] },
  { name: "hk_haus", titel: "Heizkreis Haus an", spur: "band", art: "band", zeile: "hk_haus", rollen: [["hk.pumpe"]] },
  { name: "hk_ng", titel: "Heizkreis Nebengeb\u00e4ude an", spur: "band", art: "band", zeile: "hk_ng", rollen: [["ng.pumpe"]] },
  { name: "aussen", titel: "Au\u00dfen", spur: null, art: "linie", ziel: null, rollen: [["aussen.kessel_c"]] },
  { name: "warmwasser", titel: "Warmwasser", spur: "extra", art: "linie", ziel: null, platz: "warmwasser", rollen: [["ww.unten_c"], ["ww.oben_c"], ["ww.eta_c"]] },   // WW_SPUR_V1: Messung und Plan (zeitstrahl.py V15)
  { name: "_akku", titel: "Akku-Leistung", spur: "intern", ziel: "kW", rollen: [["akku.w_evcc"], ["akku.entlade_w", "-akku.lade_w"]] },
  { name: "_hausakku", titel: "Hausakku-Leistung", spur: "intern", ziel: "kW", rollen: [["akku.w_evcc"], ["akku.entlade_w", "-akku.lade_w"]] },   // ZUSTAND_BAND_V1: ohne die Abgabe des Zusatzakkus
  { name: "_pv_ac", titel: "Wechselrichter-Ausgang", spur: "intern", ziel: "kW", rollen: [["pv.ac_w"]] },   // HAUS_AC_V1: nur fuer den Haushalt, wenn die Akku-Leistung fehlt
  { name: "_zusatz", titel: "Zusatzakku-Abgabe", spur: "intern", ziel: "kW", rollen: [["d2.batterie_w"]] },   // PV_OHNE_ZUSATZAKKU_V1 (> 0 gibt ab)
];
// Bandzeilen in dieser Reihenfolge, Beschriftung im Bild
const ZEILEN = [["wp", "W\u00e4rmepumpe"], ["holz", "Holz"], ["solar", "Solarthermie"], ["hk_haus", "Heizkreis Haus"], ["hk_ng", "Heizkreis Neben"]];   // Namen links an der Zeile
const HALTEN_FASSUNG = "AKKU_HALTEN_ANZEIGE_V1";   // AKKU_HALTEN_ANZEIGE_V1: Feld akku_halten der Plan-Datei (zeitstrahl.py V10)
const ZUSATZ_PLATZ = "pv_zusatzakku";               // PV_OHNE_ZUSATZAKKU_V1: Katalog-Platz "PV am Zusatzakku"
// PV_OHNE_ZUSATZAKKU_V1: (pv, akku, abgabe) in kW -> [pv, akku]; Abgabe tot oder <= 0: unver\u00e4ndert; sonst PV = max(0, pv - Abgabe), das
// Abgezogene z\u00e4hlt zur Akku-Leistung (pv + akku bleibt gleich).
function ohneAbgabe(pv, akku, abg) {
  if (!isFinite(abg) || abg <= 0 || !isFinite(pv)) return [pv, akku];
  const neu = Math.max(0, pv - abg);
  return [neu, (isFinite(akku) ? akku : 0) + (pv - neu)];
}
// STROM_STAPEL_V1: Netzbezug, der den Akku laedt (kW) aus Netz (> 0 Bezug) und Akku-Leistung (> 0 gibt ab, < 0 laedt). Bei Bezug geht alle PV
// schon ins Haus (sonst flosse sie ins Netz) -- der Akku laedt also mit min(Ladung, Bezug) aus dem Netz. Unter KLEIN_KW: 0. Ohne Zahl: NaN.
function netzLaedt(netz, akku) {
  if (!isFinite(netz) || !isFinite(akku)) return NaN;
  const v = Math.min(Math.max(0, -akku), Math.max(0, netz));
  return v >= KLEIN_KW ? v : 0;
}
// Farben auf Farbfehlsichtigkeit geprueft (Nachbarn im Stapel); die Bedeutung steht zusaetzlich als Form (Linie, Flaeche, Schraffur) oder Wort.
// FARBEN_V1: eine Farbe je Sache, ueberall gleich. Woher die Energie kommt: Sonne gelb, Netz orange, Akku gruen, Holz braun. Wer sie braucht: Haushalt und Geraete blau, Auto tuerkis, Waerme aus Strom violett bis pink.
const FARBE = { vorhersage: "#d99a00",
  pv: "#f2b233", pv_linie: "#d99a00", haus: "#2f6db9", geraete: "#96c2fb", wp: "#9469f1", auto: "#03b5be", heizstab: "#cb0a96", wwstrom: "#f77cad", heizstrom: "#95365c", netz: "#f45d1a", netzladen: "#f45d1a", einspeisung: "#d99a00",
  akku: "#219c54", puffer: "#b03a2e", preis: "#4a5560", wp_laeuft: "#9469f1", wp_frei: "#9469f1", solar: "#f2b233", holz: "#885e27",
  hk_haus: "#4f6d8a", hk_ng: "#8fa6bd", aussen: "#4f6d8a", warmwasser: "#f77cad", extra: "#868e96",
};
// LADEPUNKTE_V1: je Ladepunkt eine Linie (Plan), Toene der Auto-Farbe, Reihenfolge nach Nummer
const LP_FARBE = ["#03b5be", "#067a82", "#7fdce1", "#0a5359"];
function lpFarbe(n) { const m = /^ladepunkt_(\d+)$/.exec(n || ""); return m ? LP_FARBE[(Number(m[1]) - 1 + LP_FARBE.length) % LP_FARBE.length] : null; }
const AN = { on: 1, ein: 1, an: 1, "true": 1, laeuft: 1, "l\u00e4uft": 1, open: 1, heat: 1 };
const AUS = { off: 0, aus: 0, "false": 0, steht: 0, closed: 0, idle: 0 };
const TAG = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];

// PREIS_FARBE_V1: Farbformel des alten Bildes (dash2/zeitstrahl_karte.js V7 ampel): HSL gruen 120 -> rot 0 als rgb; u = Rang 0 (billig) .. 1 (teuer)
function ampel(u) {
  const h = 120 * (1 - u) / 60, l = 0.46 + 0.06 * (1 - Math.abs(2 * u - 1)), c = (1 - Math.abs(2 * l - 1)) * 0.62;
  const xx = c * (1 - Math.abs(h % 2 - 1)), m = l - c / 2, f = h < 1 ? [c, xx, 0] : [xx, c, 0];
  return "rgb(" + f.map((v) => Math.round((v + m) * 255)).join(",") + ")";
}
// PREIS_FARBE_V1: Rang eines Werts in der sortierten Liste wie das alte Bild -- gleiche Werte gemittelt, 0 = billigster, 1 = teuerster;
// weniger als 2 Werte oder alle gleich: 0,5 (Mitte).
function rangIn(so) {
  const n = so.length;
  return (v) => {
    if (n < 2 || !(so[n - 1] > so[0])) return 0.5;
    let lo = 0, hi = n;
    while (lo < hi) { const m = (lo + hi) >> 1; if (so[m] < v) lo = m + 1; else hi = m; }
    let k = lo;
    while (k < n && so[k] === v) k++;
    return Math.max(0, Math.min(1, ((lo + k - 1) / 2) / (n - 1)));
  };
}
function zweistellig(n) { return n < 10 ? "0" + n : "" + n; }
function hm(ms) { const d = new Date(ms); return zweistellig(d.getHours()) + ":" + zweistellig(d.getMinutes()); }
function zeitText(ms) {
  if (!isFinite(ms)) return "?";
  const d = new Date(ms), j = new Date(Date.now());
  return d.toDateString() === j.toDateString() ? hm(ms) : zweistellig(d.getDate()) + "." + zweistellig(d.getMonth() + 1) + ". " + hm(ms);
}
function isoMs(x) {
  if (typeof x === "number") return x < 1e11 ? x * 1000 : x;
  const t = Date.parse(x);
  return isFinite(t) ? t : NaN;
}
function zahlAus(s) {
  if (s === null || s === undefined) return NaN;
  if (typeof s === "number") return isFinite(s) ? s : NaN;
  if (typeof s === "boolean") return s ? 1 : 0;
  const t = String(s).trim().toLowerCase();
  if (t in AN) return 1;
  if (t in AUS) return 0;
  if (t === "") return NaN;
  const n = Number(t.replace(",", "."));
  return isFinite(n) ? n : NaN;
}
// Faktor von einer Einheit in die Ziel-Einheit der Reihe; NaN = nicht umrechenbar.
function faktor(von, ziel) {
  const v = von === null || von === undefined ? "" : String(von).trim();
  if (!ziel) return 1;
  if (ziel === "kW") return v === "W" ? 0.001 : v === "kW" ? 1 : v === "MW" ? 1000 : NaN;
  if (ziel === "ct") return v === "EUR/kWh" || v === "\u20ac/kWh" ? 100 : v === "ct/kWh" || v === "ct" ? 1 : NaN;
  if (ziel === "%") return v === "%" || v === "" ? 1 : NaN;
  return v === ziel ? 1 : NaN;
}
function zahlText(v, stellen) {
  if (!isFinite(v)) return "\u2013";
  const s = stellen === undefined ? (Math.abs(v) >= 10 ? 0 : 1) : stellen;
  return v.toFixed(s).replace(".", ",");
}
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
function schritt(spanne) {
  for (const s of [0.5, 1, 2, 4, 5, 10, 20, 50, 100]) if (spanne / s <= 5) return s;
  return 200;
}

// Achsen-Schritt fuer hoechstens drei Marken (ABLESE_LEISTE_V1: weniger Zahlen an der Achse)
function schritt3(spanne) {
  for (const s of [0.5, 1, 2, 5, 10, 20, 50, 100, 200]) if (spanne / s < 3.5) return s;
  return 500;
}

// ZEITSTRAHL_KLAR_V1
const RAND = 236, RAND_SCHMAL = 34;   // linker Rand (px): am Rechner Name, Wert und Zustand, am Handy nur die Achsenzahlen
const BAENDER = "energiesteuerung-baender";
const ZUSTAND_KW = 0.1;               // darunter ruht ein Akku (Eigenverbrauch und Rauschen)
const ANSCHLUSS = ["akku", "puffer", "warmwasser"];
const PLAN_OHNE = ["untergrenze"];    // Plan-Reihen, die die Seite absichtlich nicht zeigt
const VERBRAUCH = ["haus", "geraete", "wp", "auto", "heizstab", "wwstrom", "heizstrom"];
const GRAU = "#aab4bf";
// Zustaende der Speicher: f Farbe, w Woerter (lang, kurz), pf Pfeil fuer schmale Abschnitte, leise = Ruhezustand, muster = schraffiert
const ZUSTAND = {
  sonne: { f: "#f2b233", w: ["l\u00e4dt mit Sonne", "l\u00e4dt"], pf: "\u25b2" }, netz: { f: "#f45d1a", w: ["l\u00e4dt aus dem Netz", "Netz"], pf: "\u25b2" },
  laedt: { f: "#219c54", w: ["l\u00e4dt"], pf: "\u25b2" }, haus: { f: "#219c54", w: ["versorgt das Haus", "Haus"], pf: "\u25bc" }, ruht: { f: GRAU, w: ["ruht"], leise: true },
  voll: { f: GRAU, w: ["voll"], leise: true }, leer: { f: GRAU, w: ["leer"], leise: true }, gesperrt: { f: "#5f6b78", w: ["gesperrt, spart auf", "gesperrt"], muster: true },
  wp: { f: "#9469f1", w: ["W\u00e4rmepumpe l\u00e4dt", "W\u00e4rmepumpe"], pf: "\u25b2" }, holz: { f: "#885e27", w: ["Holz l\u00e4dt", "Holz"], pf: "\u25b2" },
  holzplan: { f: "#885e27", w: ["Holz, wenn angeheizt", "anheizen", "Holz"], pf: "\u25b2" }, solar: { f: "#f2b233", w: ["Sonne l\u00e4dt", "Sonne"], pf: "\u25b2" },
  heizstab: { f: "#cb0a96", w: ["Heizstab l\u00e4dt", "Heizstab"], pf: "\u25b2" }, warm: { f: "#c8574a", w: ["wird warm"], pf: "\u25b2" },
  auspuffer: { f: "#b03a2e", w: ["Puffer l\u00e4dt", "Puffer"], pf: "\u25b2" },
  ab: { f: "#c8574a", w: ["gibt W\u00e4rme ab", "gibt ab"], pf: "\u25bc" }, haelt: { f: GRAU, w: ["h\u00e4lt warm", "warm"], leise: true }, zapf: { f: "#5b8fc0", w: ["wird genutzt"], pf: "\u25bc" },
};
// kurze Abschnitte (hoechstens min) in den laengeren Nachbarn: ein Zustand, der 15 min flackert, ist keiner
function glaetten(l, min) {
  const r = [];
  const an = (s) => { const v = r[r.length - 1]; if (v && v.k === s.k) v.b = s.b; else r.push({ a: s.a, b: s.b, k: s.k, plan: s.plan }); };
  for (const s of l) an(s);
  while (r.length > 1) {
    let i = 0;
    for (let k = 1; k < r.length; k++) if (r[k].b - r[k].a < r[i].b - r[i].a) i = k;   // immer der kuerzeste zuerst
    if (r[i].b - r[i].a > min + 1) break;
    const v = r[i - 1], n = r[i + 1], z = !v ? n : !n ? v : (v.b - v.a >= n.b - n.a ? v : n);
    z.a = Math.min(z.a, r[i].a); z.b = Math.max(z.b, r[i].b);
    r.splice(i, 1);
    if (v && n && v.k === n.k) { v.b = n.b; r.splice(i, 1); }
  }
  return r;
}
function uhrVoll(t) { return new Date(t + 1800000).getHours(); }   // volle Stunde reicht einem Menschen
const sym = (d) => '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">' + d + "</svg>";
const SYMBOL = {
  preis: sym('<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5a4.5 4.5 0 1 0 0 7M7 11h6M7 13.5h6"/>'),
  strom: sym('<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>'),
  puffer: sym('<rect x="6" y="3" width="12" height="18" rx="4"/><path d="M6 14c2-1.5 4 1.5 6 0s4-1.5 6 0"/>'),
  flamme: sym('<path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 1-3-1-6 1-10z"/>'),
  warmwasser: sym('<path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z"/>'),
};
function symAkku(p) { const h = isFinite(p) ? 14 * Math.max(0, Math.min(100, p)) / 100 : 0; return sym('<rect x="6" y="5" width="12" height="16" rx="2"/><path d="M10 3h4"/><rect x="7" y="' + (20 - h).toFixed(1) + '" width="10" height="' + h.toFixed(1) + '" fill="#219c54" stroke="none"/>'); }

class EnergiesteuerungZeitstrahl extends HTMLElement {
  static mitBaendern = true;   // panel.js: dieses Bild haengt die Geraetebaender selbst ein
  constructor() {
    super();
    this._hass = null;
    this._anzeige = null;
    this._plan = null;
    this._narrow = false;
    this._reihen = [];         // aufgeloeste Reihen (aus anzeige)
    this._roh = {};            // entity_id -> Float64Array je 5-min-Slot (Rohwert in der Einheit der Entity)
    this._quelleId = {};       // entity_id -> statistik | verlauf | leer
    this._T0 = NaN;            // Beginn des Slot-Rasters (ms)
    this._jetzt = NaN;         // Zeitpunkt des letzten Abrufs (Ende der Messung)
    this._standMs = NaN;       // letzter erfolgreicher Abruf
    this._fehler = null;       // {grund, um}
    this._holt = false;
    this._naechster = 0;       // fruehester Zeitpunkt des naechsten Abrufs
    this._abrufe = 0;
    this._alt = {};            // entity_id -> zuletzt gesehenes State-Objekt (fuer den Live-Diff)
    this._geo = null;          // Geometrie des letzten Bildes
    this._breite = 0;
    this._takt = null;
    this._ro = null;
    this._tag = null;          // TAGE_BLAETTERN_V1: {T0, T1, roh, quelle, vor, ...} oder null (= jetzt)
    this._fort = null;         // was "jetzt" zeigt, solange ein Tag offen ist
    this._tage = new Map();
    this._tagNr = 0;
    this._tagLaedt = NaN;      // Beginn des Tages, der gerade geladen wird
    this._tagFehler = "";
    this._vor = new Map();     // PV_RUECKBLICK_V1: Beginn der Stunde (ms) -> kWh
    this._vorStunde = 0;
    this._aus = new Set();
    try { for (const n of JSON.parse(window.localStorage.getItem(AUS_MERKER) || "[]")) this._aus.add(String(n)); } catch (e) { /* ohne Speicher gilt es bis zum Neuladen */ }
    this._zeigt = null;        // ABLESE_LEISTE_V1: {t (Zeigerlage ms), fest} oder null (= jetzt)
    this._sichtbar = () => { if (!document.hidden) this._pruefeAbruf(); };
    this._aussen = (e) => {   // ABLESE_LEISTE_V1: ein Tipp/Klick ausserhalb des Bildes und der Leiste loest den festen Zeitpunkt
      const ab = this._aussenAb;   // Wischen (die Seite scrollt) laesst den Zeitpunkt stehen, erst ein Tipp loest ihn
      this._aussenAb = null;
      if (!this._zeigt || !this._zeigt.fest) return;
      if (e.type === "pointerup") { if (ab && ab.id === e.pointerId && Math.abs(ab.x - e.clientX) < 8 && Math.abs(ab.y - e.clientY) < 8) this._loesen(); return; }
      const pfad = typeof e.composedPath === "function" ? e.composedPath() : [];
      if (pfad.indexOf(this._elBild) >= 0 || pfad.indexOf(this._elAblese) >= 0 || pfad.indexOf(this._elLinks) >= 0 || (this._elBaender && pfad.indexOf(this._elBaender) >= 0)) return;
      this._aussenAb = { id: e.pointerId, x: e.clientX, y: e.clientY };
    };
    this.attachShadow({ mode: "open" });
    this._bauen();
  }

  // ---- Eigenschaften ----
  set anzeige(a) {
    this._anzeige = a || null; this._aufloesen(); this._neueIds(); this._planEinhaengen(); this._pruefeAbruf(); this._zeichnen();
    if (this._tag && this._ids().some((id) => this._quelleId[id] === undefined)) { this._tage.clear(); this._zuTag(isFinite(this._tagLaedt) ? this._tagLaedt : this._tag.T0); }
  }
  get anzeige() { return this._anzeige; }
  set hass(h) {
    const erstes = !this._hass;
    this._hass = h || null;
    if (erstes) this._zeichnen();
    if (this._elBaender) {
      this._elBaender.hass = this._hass;
      if (this._baenderDa === !!this._elBaender.leer) this._zeichnen();   // Stand gekommen oder ausgeblieben: Balken weg oder wieder da
    }
    this._live();
    this._pruefeAbruf();
  }
  get hass() { return this._hass; }
  set narrow(n) { const v = !!n; if (v !== this._narrow) { this._narrow = v; this._zeichnen(); } }
  get narrow() { return this._narrow; }
  set plan(p) {   // nur bei geaendertem Inhalt neu zeichnen (Zweitpruefer e1912b Nr. 2)
    const neu = p === undefined ? null : p;
    let k = null;
    try { k = JSON.stringify(neu); } catch (e) { k = null; }
    if (k !== null && k === this._planKey) return;
    this._planKey = k;
    if (this._tag) { this._fort.plan = neu; return; }   // er gilt fuer "jetzt"; der Tag davor bleibt stehen
    this._plan = neu; this._rechnen(); this._planEinhaengen(); this._zeichnen();   // PUFFER_BILD_V1: der Verlauf des Puffers kommt mit dem Plan
  }
  get plan() { return this._plan; }

  connectedCallback() {
    this._takt = window.setInterval(() => { if (!document.hidden) { this._pruefeAbruf(); if (this._elStand) this._kopfZeichnen(); } }, 30000);   // Alter laeuft mit der Uhr
    document.addEventListener("visibilitychange", this._sichtbar);
    window.addEventListener("pointerdown", this._aussen, true);
    window.addEventListener("pointerup", this._aussen, true);
    if (window.ResizeObserver && !this._ro) {
      this._ro = new ResizeObserver(() => {
        const b = Math.round(this.clientWidth || 0);
        if (b && Math.abs(b - this._breite) > 2) this._zeichnen();
      });
      this._ro.observe(this);
    }
    this._pruefeAbruf();
    this._zeichnen();
  }
  disconnectedCallback() {
    if (this._takt) window.clearInterval(this._takt);
    this._takt = null;
    document.removeEventListener("visibilitychange", this._sichtbar);
    window.removeEventListener("pointerdown", this._aussen, true);
    window.removeEventListener("pointerup", this._aussen, true);
    if (this._ro) { this._ro.disconnect(); this._ro = null; }
  }

  // Fuer Pruefungen: was das Element zeichnet (ohne DOM zu lesen).
  reihen() {
    return this._reihen.filter((r) => r.def.spur !== "intern").map((r) => ({
      name: r.def.name, titel: r.def.titel, spur: r.def.spur, einheit: r.einheit, haupt: r.haupt, quelle: this._quelle(r),
      nurPlan: !r.terme && !r.abgeleitet, mess: r.mess ? Array.from(r.mess) : [], live: r.live.slice(),
      plan: r.plan ? (r.plan.roh || r.plan.punkte).slice() : [], eigen: !!(r.plan && r.plan.eigen),
    }));
  }
  get abrufe() { return this._abrufe; }
  fehlende() { return (this._alleDefs || []).filter((r) => r.fehlt && r.def.spur !== "intern").map((r) => r.def.name); }
  raster() { return { T0: this._T0, jetzt: this._jetzt, slot: SLOT, version: ZS_VERSION }; }
  // ABLESE_LEISTE_V1 fuer Pruefungen: was die Leiste fuer die Zeit t zeigt (ohne t: was sie gerade zeigt)
  ablesen(t, nun) {
    if (t === undefined) return this._abl || null;
    const n = nun === undefined ? Date.now() : nun;
    return this._ablesen(this._werteZeit(t, n), n);
  }
  pufferVoll() { return this._pufferVoll(); }

  // ---- Grundgeruest (einmal) ----
  _bauen() {
    const root = this.shadowRoot;
    const stil = document.createElement("style");
    stil.textContent = `
      :host { display: block; color: var(--primary-text-color); font-family: var(--ha-font-family-body, Roboto, sans-serif); }
      .karte { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
        border: 1px solid var(--divider-color, rgba(0,0,0,.12)); box-shadow: var(--ha-card-box-shadow, none);
        padding: 12px; box-sizing: border-box; max-width: 100%; position: relative; }
      .kopf { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 14px; margin-bottom: 8px; }
      .kopf h2 { font-size: 18px; font-weight: 500; margin: 0; }
      .stand { font-size: 12px; color: var(--secondary-text-color); }
      .alt { color: var(--error-color, #c62828); font-weight: 600; }
      .fehler { font-size: 14px; color: var(--error-color, #c62828); margin: 0 0 6px; }
      .fehler:empty { display: none; }
      .fehler.hinweis { color: var(--secondary-text-color); }
      .flaeche, .bw { position: relative; }
      /* ABLESE_ZWEI_ZEILEN_V1: Zeit und Art in der ersten, Sicherheit oder Hinweis in der zweiten Zeile; beide fest hoch und nie umbrochen, sonst rutscht der Text auf den Preis */
      .ablese { position: absolute; left: 0; top: 0; width: 226px; z-index: 2; display: flex; flex-direction: column; align-items: flex-start; gap: 1px; box-sizing: border-box; min-height: 42px; }
      .ablese .zeit { flex: 1 1 auto; min-width: 0; max-width: 100%; }
      .ablese .z1 { height: 21px; line-height: 21px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .ablese .zeit b { font-size: 17px; font-weight: 600; white-space: nowrap; }
      .ablese .art { font-size: 12px; margin-left: 6px; color: var(--secondary-text-color); }
      .ablese .art.alt { color: var(--error-color, #c62828); }
      .ablese .tipp { display: block; height: 15px; line-height: 15px; font-size: 12px; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .ablese .los { font: inherit; font-size: 12px; min-height: 22px; padding: 0 10px; border-radius: 16px; border: 1px solid var(--divider-color, #ccc);
        background: var(--card-background-color, #fff); color: inherit; cursor: pointer; white-space: nowrap; }
      .ablese .los[hidden] { display: none; }
      .schmal .ablese { position: static; width: auto; min-height: 36px; flex-direction: row; align-items: center; }
      .schmal .ablese .los { min-height: 34px; }
      .links { position: absolute; left: 0; top: 0; width: 0; height: 0; z-index: 1; }
      .zl { position: absolute; left: 0; width: 200px; box-sizing: border-box; padding-left: 26px; font-size: 13px; line-height: 17px; }
      .zl > svg { position: absolute; left: 0; top: 1px; width: 19px; height: 19px; }
      .zl .kz { display: flex; align-items: baseline; gap: 6px; white-space: nowrap; }
      .zl .na, .zl button { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin: 0; text-align: left; }
      .zl button { cursor: pointer; }
      .zl button:hover { text-decoration: underline; }
      .zl .kz .na { font-weight: 600; font-size: 14px; }
      .zl .kz b { font-size: 17px; font-weight: 700; line-height: 20px; }
      .zl .neben { color: var(--secondary-text-color); font-weight: 400; }
      .zl .zu { white-space: nowrap; }
      .zl .grund { font-size: 12px; line-height: 15px; color: var(--secondary-text-color); }
      .zl i { display: inline-block; width: 11px; height: 11px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; box-sizing: border-box; flex: none; }
      .zl .sz { display: flex; align-items: center; height: 17px; white-space: nowrap; }
      .zl .sz .wo { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; margin-right: 4px; }
      .zl .sz .wo .na { display: block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; }
      .zl .sz .za { flex: none; font-variant-numeric: tabular-nums; }
      .zl .sz.null { color: var(--secondary-text-color); }
      .zl.bz { padding-left: 26px; display: flex; gap: 6px; line-height: 18px; white-space: nowrap; }
      .zl.bz .na { flex: 1 1 auto; }
      .schmal .zl { width: var(--zsb, 100%); padding-left: 22px; }
      .schmal .zl > svg { width: 17px; height: 17px; }
      .schmal .zl .kopfz { display: flex; align-items: baseline; gap: 0 7px; white-space: nowrap; overflow: hidden; height: 20px; }
      .schmal .zl .kz b { font-size: 15px; }
      .schmal .zl .kopfz > * { flex: none; }
      .schmal .zl .kopfz .zu { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
      /* neben "Holz morgen 10 Uhr" steht das Wort zum Zustand ganz oder gar nicht: passt es nicht, rutscht es in die verdeckte zweite Zeile (die Farbe bleibt, das Wort steht auch im Band) */
      .schmal .zl .kopfz .knapp { display: flex; flex-wrap: wrap; align-items: baseline; height: 17px; }
      .schmal .zl .kopfz .knapp::before { content: "\\200b"; width: 0; }
      .schmal .zl .kopfz .knapp i { margin-bottom: -1px; }
      .schmal .zl .kopfz .knapp span { max-width: 100%; overflow: hidden; }
      .schmal .zl .kopfz { width: max-content; max-width: 100%; background: var(--card-background-color, #fff); border-radius: 4px; padding-right: 6px; }
      .zl .qu { font-size: 12px; color: var(--secondary-text-color); height: 18px; }
      .zl .heizen { display: flex; align-items: center; gap: 3px; color: inherit; font-weight: 600; white-space: nowrap; }
      .zl .heizen svg { display: none; width: 15px; height: 15px; flex: none; }
      .schmal .zl .qu { grid-column: 1 / -1; height: 16px; }
      .schmal .zl .grund { display: none; }
      .schmal .zl .heizen { display: flex; align-items: baseline; }
      .schmal .zl .heizen svg { display: block; align-self: center; }
      .zl .heizen .wann { font-weight: 400; margin-left: 1px; white-space: pre; }
      .schmal .zl .heizen .wann { display: none; }
      .schmal .zl .raster { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 16px; margin-left: -22px; font-size: 12px; }
      .schmal .zl .sz { height: 24px; }
      .schmal .zl .sz .wo { margin-right: 4px; }
      .schmal.eng .zl .raster { gap: 0 10px; font-size: 11px; }
      .schmal .zl .raster.tw { grid-template-columns: repeat(2, auto); gap: 0 10px; }
      .schmal.eng .zl .sz i { margin-right: 4px; }
      .schmal .zl.bz { padding-left: 0; font-size: 12px; line-height: 14px; }
      .schmal .zl.bz .na { flex: none; }
      .legende { font-size: 12px; color: var(--secondary-text-color); margin-top: 4px; }
      .legende:empty { display: none; }
      .bild { width: 100%; outline: none; }
      .bild:focus-visible { box-shadow: 0 0 0 2px var(--primary-color, #03a9f4); border-radius: 4px; }
      .bild svg { display: block; width: 100%; height: auto; touch-action: pan-y; user-select: none; -webkit-user-select: none; cursor: ew-resize; }
      svg text.t, svg text.tl, svg text.tw { paint-order: stroke; stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-opacity: .75; stroke-linejoin: round; }
      svg .t { fill: var(--secondary-text-color, #66727f); font-size: 11px; }
      svg .tl { fill: var(--primary-text-color, #2b3440); font-size: 12px; font-weight: 600; }
      svg .tz { fill: var(--secondary-text-color, #66727f); font-size: 12px; }
      svg .tw { fill: var(--primary-text-color, #2b3440); font-size: 11px; }
      svg .tk { fill: var(--primary-text-color, #2b3440); font-size: 11px; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-opacity: .85; stroke-linejoin: round; }
      svg .tp { fill: var(--primary-text-color, #2b3440); font-size: 13px; }
      svg .tpb { fill: var(--primary-text-color, #2b3440); font-size: 13px; font-weight: 700; }
      svg .gitter { stroke: var(--divider-color, #e4ebf2); fill: none; }
      svg .tag { stroke: var(--secondary-text-color, #b9c2cc); stroke-opacity: .5; fill: none; }
      svg .jetzt { stroke: var(--primary-text-color, #2b3440); stroke-width: 1.5; }
      svg g.jetztp rect { fill: var(--primary-text-color, #2b3440); }
      svg g.jetztp text { fill: var(--card-background-color, #fff); font-size: 12px; font-weight: 600; }
      svg .schleier { fill: var(--secondary-background-color, #eef1f5); fill-opacity: .5; pointer-events: none; }
      svg .zukunft { fill: var(--secondary-background-color, #eef1f5); fill-opacity: .7; }
      svg .si { pointer-events: none; } svg .si path { fill: none; stroke: var(--success-color, #2e7d32); } svg .si path.s2 { stroke-width: 2.5; } svg .si path.s1 { stroke-width: 1.6; stroke-dasharray: 4 3; }
      svg .si text { font-size: 11px; fill: var(--secondary-text-color, #66727f); } svg .si text.w2 { fill: var(--success-color, #2e7d32); font-weight: 600; }
      svg .si text.nm { fill: var(--secondary-text-color, #66727f); paint-order: stroke; stroke: var(--card-background-color, #fff); stroke-width: 4px; }
      svg path.r { pointer-events: none; }
      svg line.mauslinie { stroke: #1565c0; stroke-width: 1.5; pointer-events: none; }
      svg g.fahne rect { fill: #1565c0; }
      svg g.fahne text { fill: #fff; font-size: 12px; font-weight: 600; }
      svg .null { stroke: var(--primary-text-color, #2b3440); stroke-opacity: .7; stroke-width: 1.2; }
      .absicht { margin-top: 10px; border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); padding-top: 8px; }
      .absicht[hidden] { display: none; }
      .absicht h3 { font-size: 15px; font-weight: 500; margin: 0 0 6px; }
      .absicht h3 span { font-weight: 400; font-size: 13px; color: var(--secondary-text-color); margin-left: 8px; }
      .az { display: grid; grid-template-columns: minmax(120px, 1.2fr) minmax(90px, .8fr) 110px minmax(100px, .9fr) minmax(150px, 2fr);
        gap: 2px 10px; padding: 5px 0; border-bottom: 1px solid var(--divider-color, rgba(0,0,0,.06)); font-size: 14px; }
      .az > span { overflow-wrap: anywhere; }
      .az .wort { font-weight: 600; }
      .az .scharf { color: var(--success-color, #2e7d32); }
      .az .nicht { color: var(--secondary-text-color); }
      .az .klein { font-size: 13px; color: var(--secondary-text-color); }
      .schmal .az { grid-template-columns: 1fr auto; }
      .schmal .az .grund, .schmal .az .zeit { grid-column: 1 / -1; }
      .satz { font-size: 14px; color: var(--secondary-text-color); }
      .tage { display: flex; align-items: center; gap: 8px; margin: 2px 0 6px; }
      .tage button { font: inherit; flex: none; min-width: 44px; height: 44px; padding: 0; border: 0; border-radius: 12px; background: var(--secondary-background-color, #eef1f4); color: var(--primary-text-color, #1f2933); font-size: 24px; line-height: 40px; cursor: pointer; }
      .tage .zj { font-size: 14px; font-weight: 600; padding: 0 14px; }
      .tage button[hidden] { display: none; }
      .tagw { position: relative; flex: 1; min-width: 0; min-height: 44px; display: flex; flex-direction: column; justify-content: center; text-align: center; font-size: 17px; font-weight: 600; line-height: 1.25; cursor: pointer; border-radius: 12px; }
      .tagw small { font-size: 12.5px; font-weight: 400; color: var(--secondary-text-color); }
      .tagw input { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; border: 0; padding: 0; margin: 0; }
      .tagw:focus-within, .tage button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); }
      .tagsatz { display: flex; flex-wrap: wrap; gap: 2px 18px; background: var(--secondary-background-color, #eef1f4); border-radius: 12px; padding: 9px 12px; margin-bottom: 6px; font-size: 14px; }
      .tagsatz[hidden] { display: none; } .tagsatz b { font-size: 16px; } .tagsatz .neben { flex-basis: 100%; font-size: 13px; color: var(--secondary-text-color); }
      .sz[data-legende] { cursor: pointer; } .sz.weg { opacity: .5; } .sz.weg .na, .sz.weg .za { text-decoration: line-through; }
    `;
    const karte = document.createElement("div");
    karte.className = "karte";
    const kopf = document.createElement("div");
    kopf.className = "kopf";
    const h2 = document.createElement("h2");
    h2.textContent = "Verlauf und Plan";   // SEITE_KOMPAKT_V1: eine Ueberschrift, die der Seite faellt weg
    this._elStand = document.createElement("span");
    this._elStand.className = "stand";
    this._elStand.setAttribute("data-rolle", "verlauf-stand");
    this._elPlanStand = document.createElement("span");
    this._elPlanStand.className = "stand";
    this._elPlanStand.setAttribute("data-rolle", "plan-stand");
    kopf.append(h2, this._elStand, this._elPlanStand);
    this._elTage = this._tageBauen();   // TAGE_BLAETTERN_V1
    this._elTagSatz = document.createElement("div");
    this._elTagSatz.className = "tagsatz";
    this._elTagSatz.setAttribute("data-rolle", "tag-satz");
    this._elTagSatz.setAttribute("aria-live", "polite");
    this._elFehler = document.createElement("div");
    this._elFehler.className = "fehler";
    this._elFehler.setAttribute("data-rolle", "fehler");
    this._elAblese = document.createElement("div");   // ABLESE_LEISTE_V1
    this._elAblese.className = "ablese";
    this._elAblese.setAttribute("data-rolle", "ablese");
    this._elAblese.setAttribute("aria-live", "polite");
    this._elAblese.addEventListener("click", (e) => {
      const b = e.target.closest ? e.target.closest("button.los") : null;
      if (b) this._loesen();
    });
    this._elLegende = document.createElement("div");
    this._elLegende.className = "legende";
    this._elLegende.setAttribute("data-rolle", "legende");
    this._elLinks = document.createElement("div");   // Name, Wert und Zustand je Zeile
    this._elLinks.className = "links";
    this._elLinks.setAttribute("data-rolle", "zeilen");
    this._elLinks.addEventListener("click", (e) => {
      const l = e.target.closest ? e.target.closest("[data-legende]") : null;
      if (l) { this._umschalten(l.getAttribute("data-legende")); return; }   // LEGENDE_SCHALTET_V1
      const b = e.target.closest ? e.target.closest("button[data-haupt]") : null;
      if (b) this._mehrInfo(b.getAttribute("data-haupt"));
    });
    this._elBild = document.createElement("div");
    this._elBild.className = "bild";
    this._elBild.tabIndex = 0;
    this._elBild.setAttribute("role", "group");
    this._elBild.setAttribute("aria-label", "Zeitstrahl: mit der Maus oder dem Finger ablesen, Pfeiltasten verschieben, Esc l\u00f6st");
    this._zieht = null;   // pointerId, solange der Finger auf dem Bild ist oder die Maustaste gedrueckt
    this._mausRaf = 0;
    this._wartet = null;
    this._elBild.addEventListener("pointermove", (e) => {
      if (e.pointerType === "mouse" && this._zieht === e.pointerId && !(e.buttons & 1)) this._zieht = null;   // ausserhalb des Fensters losgelassen
      if (e.pointerType === "mouse" && this._zieht !== e.pointerId) {
        if (this._zeigt && this._zeigt.fest) return;   // fest gesetzt: Ueberfahren aendert nichts (Druecken setzt neu)
        const z = this._zeitBei(e.clientX);
        if (z === null) { this._zeigenJetzt(); return; }
        this._wartet = { t: z.t, fest: false };
        if (!this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; const w = this._wartet; this._wartet = null;
          if (w && !(this._zeigt && this._zeigt.fest && !w.fest)) this._zeigen(w.t, w.fest); });
        return;
      }
      if (this._zieht !== e.pointerId) return;   // nur solange der Finger auf dem Bild liegt oder die Maustaste gedrueckt ist (waagrecht ziehen)
      const z = this._zeitBei(e.clientX, true);
      if (z) { this._wartet = { t: z.t, fest: true }; if (!this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; const w = this._wartet; this._wartet = null; if (w) this._zeigen(w.t, true); }); }
    });
    this._elBild.addEventListener("pointerdown", (e) => {
      if (e.button) return;
      const z = this._zeitBei(e.clientX);
      if (!z) return;
      this._zieht = e.pointerId;
      // MAUS_ZIEHT_V1: ueberall im Bild druecken und ziehen, auch wenn die Zeit schon feststeht; die Linie folgt auch neben dem Bild
      if (e.pointerType === "mouse") { this._wartet = null; try { this._elBild.setPointerCapture(e.pointerId); } catch (x) { /* schon losgelassen */ } }
      this._zeigen(z.t, true);
    });
    const ende = (e) => { if (this._zieht === e.pointerId) this._zieht = null; };
    this._zeiger = null;
    this._elBild.addEventListener("pointerup", (e) => { if (e.pointerType === "mouse") { this._zeiger = { x: e.clientX, y: e.clientY }; if (this._zieht === e.pointerId) { this._wartet = null; const z = this._zeitBei(e.clientX, true); if (z) this._zeigen(z.t, true); } } ende(e); });
    this._elBild.addEventListener("pointercancel", ende);   // senkrecht gewischt: die Seite scrollt, der Zeitpunkt bleibt
    this._elBild.addEventListener("pointerleave", (e) => { this._wartet = null; if (e.pointerType === "mouse" && !(this._zeigt && this._zeigt.fest)) this._zeigenJetzt(); });
    this._elBild.addEventListener("click", (e) => {
      if (e.pointerType && e.pointerType !== "mouse") return;
      this._wartet = null;   // ein noch ausstehendes Ueberfahren ueberschreibt den Klick nicht
      const zg = this._zeiger;   // ZEIT_GLEICH_V1: click traegt ganze Pixel, pointerup die gebrochene Lage
      this._zeiger = null;
      const z = this._zeitBei(zg && Math.abs(zg.x - e.clientX) <= 1 && Math.abs(zg.y - e.clientY) <= 1 ? zg.x : e.clientX);
      if (z) this._zeigen(z.t, true);
    });
    this._elBild.addEventListener("keydown", (e) => this._taste(e));
    this._elAbsicht = document.createElement("div");
    this._elAbsicht.className = "absicht";
    this._elAbsicht.setAttribute("data-rolle", "absicht");
    this._elFlaeche = document.createElement("div");
    this._elFlaeche.className = "flaeche";
    const bw = document.createElement("div");
    bw.className = "bw";
    bw.append(this._elBild, this._elLinks);
    this._elFlaeche.append(this._elAblese, bw);
    karte.append(kopf, this._elTage, this._elTagSatz, this._elFehler, this._elFlaeche, this._elLegende, this._elAbsicht);
    this._karte = karte;
    root.append(stil, karte);
  }

  // ---- Rollen -> Entities (nur aus anzeige) ----
  _aufloesen() {
    const idx = {}, verbr = [], einh = {};
    const dinge = (this._anzeige && Array.isArray(this._anzeige.dinge)) ? this._anzeige.dinge : [];
    for (const d of dinge) {
      const ro = (d && d.rollen) || {};
      for (const feld of Object.keys(ro)) {
        const r = ro[feld];
        if (!r || typeof r !== "object") continue;
        const ids = Array.isArray(r.entity_ids) ? r.entity_ids.filter((s) => typeof s === "string" && s)
          : (typeof r.entity_id === "string" && r.entity_id ? [r.entity_id] : []);
        if (!ids.length) continue;
        for (const id of ids) if (r.einheit && !einh[id]) einh[id] = r.einheit;
        if (typeof r.schluessel === "string" && r.schluessel) {
          const e = idx[r.schluessel] || (idx[r.schluessel] = { ids: [], einheit: r.einheit || null });
          for (const id of ids) if (e.ids.indexOf(id) < 0) e.ids.push(id);
        }
        if (d.art === "verbraucher" && feld === "w") for (const id of ids) if (!verbr.some((v) => v.id === id)) verbr.push({ id: id, in: "geraete" });
      }
    }
    // STROM_WAERME_V1 (Fund an einem fremden Haus, 29.12.2026: die Warmwasser-Waermepumpe stand im "Haushalt"): ein Geraet, das die App plant, traegt seinen Zaehler nicht als Rolle, sondern im Feld strom
    // {in, entity_ids}. Wer fuers Warmwasser oder zum Heizen Strom nimmt, hat seine eigene Lage; der Rest gehoert zu den Geraeten. Was schon Waermepumpe oder Auto ist, zaehlt nur dort;
    // ein Boiler am Platz Heizstab ist Warmwasser, wie im Plan. Mehrere Sensoren an einem Geraet sind Phasen: der Betrag, wie im Plan und in den Baendern
    const schon = ["wp.el_w", "auto.w"].flatMap((k) => (idx[k] ? idx[k].ids : []));
    for (const d of dinge) for (const id of (d && d.strom && Array.isArray(d.strom.entity_ids) ? d.strom.entity_ids : [])) {
      if (typeof id !== "string" || !id || schon.indexOf(id) >= 0) continue;
      const v = verbr.find((x) => x.id === id);
      if (!v && d.strom.in === "geraete" && idx["heizstab.w"] && idx["heizstab.w"].ids.indexOf(id) >= 0) continue;
      if (!v) verbr.push({ id: id, in: d.strom.in, betrag: d.strom.entity_ids.length > 1 }); else if (v.in === "geraete") v.in = d.strom.in;
      if (v && d.strom.entity_ids.length > 1) v.betrag = true;
      if (!einh[id]) einh[id] = d.strom.einheit || null;
    }
    // ANZEIGE_V1 ableitungen (Katalog-Gruppe ableitung, feste HA-Vorlagen des Standorts): {schluessel: {entity_id, einheit}}
    const abl = (this._anzeige && this._anzeige.ableitungen && typeof this._anzeige.ableitungen === "object") ? this._anzeige.ableitungen : {};
    for (const k of Object.keys(abl)) {
      const r = abl[k];
      if (!r || typeof r.entity_id !== "string" || !r.entity_id || idx[k]) continue;
      idx[k] = { ids: [r.entity_id], einheit: r.einheit || null };
      if (r.einheit && !einh[r.entity_id]) einh[r.entity_id] = r.einheit;
    }
    this._einheitId = einh;
    // SCHEMA_SPUREN_V1: was das Haus hat; ohne ein Ding mit Platz (kein Modell) wird nichts weggelassen
    this._plaetze = new Set(dinge.filter((d) => d && typeof d.platz === "string" && d.platz).map((d) => d.platz));
    if (dinge.some((d) => d && d.art === "verbraucher")) this._plaetze.add("verbraucher");
    const liste = [], lage = (f) => { const V = verbr.filter(f); return V.length ? V.map((v) => ({ id: v.id, vz: 1, betrag: !!v.betrag })) : null; };
    for (const def of REIHEN) {
      let terme = null, einheit = null, altIdx = -1;
      if (def.verbraucher) {
        terme = lage((v) => ["wwstrom", "heizstrom", "heizstab"].indexOf(v.in) < 0);
      } else if (def.strom) {
        terme = lage((v) => v.in === def.strom);
      } else if (def.rollen) {
        for (const a of def.rollen) {
          const t = [];
          let ok = true, e1 = null;
          for (const k of a) {
            const neg = k.charAt(0) === "-";
            const e = idx[neg ? k.slice(1) : k];
            if (!e || !e.ids.length) { ok = false; break; }
            if (!neg && !e1) e1 = e.einheit;
            for (const id of e.ids) t.push({ id: id, vz: neg ? -1 : 1 });
          }
          if (ok && t.length) { terme = t; einheit = e1; altIdx = def.rollen.indexOf(a); break; }
        }
        if (def.name === "heizstab") {   // ohne den Zaehler, der schon Warmwasser ist
          const T = (terme || []).filter((t) => !verbr.some((v) => v.id === t.id && v.in !== "geraete")).concat(lage((v) => v.in === "heizstab") || []);
          terme = T.length ? T : null;
        }
      }
      if (!terme && !def.abgeleitet) { liste.push({ def: def, terme: null, fehlt: true }); continue; }
      const r = { def: def, terme: terme, abgeleitet: def.abgeleitet || null, live: [], mess: null, plan: null, pfad: null, fehlt: false, altIdx: altIdx };
      r.einheit = def.ziel || einheit || "";
      r.haupt = terme ? (terme.find((t) => t.vz > 0) || terme[0]).id : null;
      liste.push(r);
    }
    // PV_OHNE_ZUSATZAKKU_V1: die Korrektur nur mit einem Ding am Platz pv_zusatzakku UND der Rolle d2.batterie_w; sonst wird sie nicht gelesen.
    this._zusatzAn = dinge.some((d) => d && d.platz === ZUSATZ_PLATZ) && liste.some((r) => r.def.name === "_zusatz" && r.terme);
    for (const r of liste) if (r.def.name === "_zusatz" && !this._zusatzAn) r.fehlt = true;
    // HAUS_AC_V1 (P6-B1): ein Akku ohne gemessene Leistung steckt in pv.w (Gleichstrom) unsichtbar drin -- dann rechnet der Haushalt mit dem Ausgang des
    // Wechselrichters, wie der Grundlast-Rechner. Sonst wird die Reihe nicht gelesen.
    const reihe = (n) => liste.find((r) => r.def.name === n && r.terme);
    this._hausAc = !!(this._plaetze.has("hausakku") && !reihe("_akku") && reihe("_pv_ac") && (reihe("pv") || {}).altIdx === 0);
    for (const r of liste) if (r.def.name === "_pv_ac" && !this._hausAc) r.fehlt = true;
    // Haus braucht PV und Netz; fehlt eins, faellt Haus weg.
    const hat = (n) => liste.some((r) => r.def.name === n && r.terme);
    for (const r of liste) if (r.def.abgeleitet === "haus" && !((hat("pv") || this._ohnePv()) && hat("netz"))) r.fehlt = true;
    for (const r of liste) if (r.def.abgeleitet === "netzladen" && !(hat("netz") && hat("_akku") && this._hatPlatz(r.def.platz))) r.fehlt = true;   // STROM_STAPEL_V1: gemessen nur mit Netz und Akku-Leistung
    for (const r of liste) if (r.def.abgeleitet === "vorhersage" && !hat("pv")) r.fehlt = true;   // PV_RUECKBLICK_V1
    for (const r of liste) if (r.def.abgeleitet === "einspeisung" && !(hat("netz") && this._hatPlatz(r.def.platz))) r.fehlt = true;   // EINSPEISUNG_V1
    this._alleDefs = liste;
    this._reihen = liste.filter((r) => !r.fehlt);
    this._rechnen();
  }

  _hatPlatz(p) { return !p || !this._plaetze || !this._plaetze.size || [].concat(p).some((x) => this._plaetze.has(x)); }   // SCHEMA_SPUREN_V1
  _ohnePv() { return !!(this._plaetze && this._plaetze.size && !this._plaetze.has("pv") && !this._plaetze.has("pv_zusatzakku")); }

  _ids() {
    const s = [];
    for (const r of this._reihen) if (r.terme) for (const t of r.terme) if (s.indexOf(t.id) < 0) s.push(t.id);
    return s;
  }

  _quelle(r) {
    if (r.abgeleitet) return "abgeleitet";
    if (!r.terme) return "plan";
    const q = r.terme.map((t) => this._quelleId[t.id] || "");
    if (q.every((x) => x === "statistik")) return "statistik";
    if (q.every((x) => x === "verlauf")) return "verlauf";
    if (q.every((x) => x === "")) return "";
    return "gemischt";
  }

  _faktorId(id, ziel) {
    let e = this._einheitId && this._einheitId[id];
    if (!e && this._hass && this._hass.states && this._hass.states[id]) {
      const a = this._hass.states[id].attributes;
      e = a && a.unit_of_measurement;
    }
    return faktor(e, ziel);
  }

  // Wert einer Reihe aus Rohwerten (get(id) -> Zahl in der Einheit der Entity)
  _kombi(r, get) {
    if (!r.terme) return NaN;
    let s = 0, n = 0;
    for (const t of r.terme) {
      let v = get(t.id);
      const f = this._faktorId(t.id, r.def.ziel);
      if (!isFinite(v) || !isFinite(f)) continue;
      if (r.def.betrag || t.betrag) v = Math.abs(v);
      s += t.vz * f * v;
      n++;
    }
    if (n && r.def.ab !== undefined && r.altIdx === 1) return s >= r.def.ab ? 1 : 0;   // DASHBOARD_SCHEMA_V1: Abgas statt "brennt"
    return n ? s : NaN;
  }
  // akkuTot: die Akku-Leistung ist zugeordnet, fehlt aber gerade -- dann keine Zahl statt einer falschen (Laden gaelte sonst als Haushalt)
  _haus(wert, akkuTot) {
    const pv = this._ohnePv() ? 0 : wert(this._hausAc ? "_pv_ac" : "pv"), netz = wert("netz");
    if (!isFinite(pv) || !isFinite(netz)) return NaN;
    const z = (n) => { const v = wert(n); return isFinite(v) ? v : 0; };
    const pvR = this._reihen.find((r) => r.def.name === "pv"), ac = this._hausAc || (pvR && pvR.terme && pvR.altIdx === 1);   // nur die AC-Leistung des Wechselrichters: der Akku steckt darin
    if (akkuTot && !ac) return NaN;
    return Math.max(0, pv + netz + (ac ? 0 : z("_akku")) - z("wp") - z("geraete") - z("auto") - z("heizstab") - z("wwstrom") - z("heizstrom"));
  }

  // Rohwerte -> Reihen (Messung)
  _rechnen() {
    if (!isFinite(this._T0)) return;
    const n = Math.max(0, Math.ceil((this._jetzt - this._T0) / SLOT));
    const nach = {};
    for (const r of this._reihen) {
      if (!r.terme) { r.mess = null; continue; }
      const m = new Float64Array(n).fill(NaN);
      for (let i = 0; i < n; i++) m[i] = this._kombi(r, (id) => { const a = this._roh[id]; return a && i < a.length ? a[i] : NaN; });
      r.mess = m;
      nach[r.def.name] = r;
    }
    const akM = nach._akku ? nach._akku.mess : null, akDa = akM ? Math.max(0, akM.findIndex((v) => isFinite(v))) : 0;   // vor dem ersten Wert (Aufzeichnung begann spaeter) wie bisher
    const akTot = akM ? Array.from(akM, (v, i) => i >= akDa && !isFinite(v)) : null;
    if (this._zusatzAn && nach.pv && nach._zusatz) {   // PV_OHNE_ZUSATZAKKU_V1: Abgabe des Zusatzakkus aus der PV in die Akku-Leistung
      const pv = nach.pv.mess, zu = nach._zusatz.mess;
      if (!nach._akku) nach._akku = { mess: new Float64Array(n).fill(NaN) };
      const ak = nach._akku.mess;
      for (let i = 0; i < n; i++) { const k = ohneAbgabe(pv[i], ak[i], zu[i]); if (k[0] !== pv[i]) { pv[i] = k[0]; ak[i] = k[1]; } }
    }
    for (const r of this._reihen) {
      if (r.abgeleitet !== "haus") continue;
      const m = new Float64Array(n).fill(NaN);
      for (let i = 0; i < n; i++) m[i] = this._haus((nm) => (nach[nm] && nach[nm].mess ? nach[nm].mess[i] : NaN), !!akTot && akTot[i]);
      r.mess = m;
    }
    for (const r of this._reihen) {   // STROM_STAPEL_V1: Netzbezug, der den Akku laedt (nach der Zusatzakku-Korrektur, wie Haus)
      if (r.abgeleitet !== "netzladen") continue;
      const m = new Float64Array(n).fill(NaN), nz = nach.netz && nach.netz.mess, ak = nach._akku && nach._akku.mess;
      if (nz && ak) for (let i = 0; i < n; i++) m[i] = netzLaedt(nz[i], ak[i]);
      r.mess = m;
    }
    for (const r of this._reihen) if (r.abgeleitet === "vorhersage") {   // PV_RUECKBLICK_V1
      r.mess = new Float64Array(n).fill(NaN);
      if (this._vor.size) for (let i = 0; i < n; i++) { const v = this._vor.get(stundeAb(this._T0 + i * SLOT)); if (v !== undefined) r.mess[i] = v; }
    }
    for (const r of this._reihen) if (r.abgeleitet === "einspeisung" && nach.netz) r.mess = nach.netz.mess.map((v) => (isFinite(v) ? Math.max(0, -v) : NaN));   // EINSPEISUNG_V1
    this._pufferVerlauf(n);
  }
  // PUFFER_BILD_V1: der Inhalt des Puffers, wie ihn der Plan zu seiner Zeit rechnete (Feld puffer_jetzt.verlauf), statt der Fuehler: sie zeigen nur ihre Hoehe, die Linie fiele sonst in Stufen. Deckt er den
  // gezeigten Tag nicht ab (weiter zurueck, App neu), bleiben die Fuehler
  _pufferVerlauf(n) {
    const r = this._reihen.find((x) => x.def.name === "puffer" && !x.nurPlan);
    if (!r || !r.mess) return;
    const war = !!r.altFuehler;
    this._pufferQuelle(r, n);
    if (!!r.altFuehler !== war) r.live = [];   // die Live-Werte gehoeren zur alten Quelle (Fuehler oder Plan): sonst ein falscher Zacken
  }
  _pufferQuelle(r, n) {
    if (r.altFuehler) { r.altIdx = r.altFuehler[0]; r.einheit = r.altFuehler[1]; r.altFuehler = null; }
    const P = this._tag ? this._fort && this._fort.plan : this._plan, V = P && P.ok === true && P.puffer_jetzt && P.puffer_jetzt.verlauf;
    if (!Array.isArray(V) || !n) return;
    const pk = V.filter((x) => Array.isArray(x) && isFinite(Number(x[0])) && isFinite(Number(x[1]))).map((x) => [Number(x[0]) * 1000, Number(x[1])]), m = new Float64Array(n).fill(NaN);
    let k = -1, da = 0;
    for (let i = 0; i < n; i++) {
      const t = this._T0 + (i + 0.5) * SLOT;
      while (k + 1 < pk.length && pk[k + 1][0] <= t) k++;
      const a = pk[k], b = pk[k + 1];
      if (a && b && b[0] - a[0] <= PUFFER_LUECKE_MS) m[i] = a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]);
      else if (a && t - a[0] <= PUFFER_LUECKE_MS / 2) m[i] = a[1];
      if (isFinite(m[i])) da++;
    }
    if (da < 0.8 * n) return;
    r.altFuehler = [r.altIdx, r.einheit]; r.altIdx = 0; r.einheit = "kWh"; r.mess = m; r.pufferNeu = pk[pk.length - 1][1];
  }

  // ---- Plan ----
  _planOk() { return !!(this._plan && this._plan.ok === true); }
  _planGrund() {
    if (!this._plan) return PLAN_NULL;
    if (this._plan.ok === true) return "";
    return (this._plan.grund && String(this._plan.grund)) || "Plan nicht lesbar";
  }
  // PUFFER_PROZENT_V1: voll (kWh) aus dem Feld puffer_voll der Plan-Datei, sonst NaN (die Seite zeigt dann kWh wie bisher)
  _pufferVoll() {
    const P = this._tag ? this._fort.plan : this._plan;   // wie viel hineinpasst, galt auch gestern
    if (!P || P.ok !== true) return NaN;
    const p = P.puffer_voll;
    if (!p || typeof p !== "object" || p.fassung !== PUFFER_FASSUNG) return NaN;
    const v = Number(p.voll_kwh), l = Number(p.leer_kwh === undefined ? 0 : p.leer_kwh);
    return isFinite(v) && v > 0 && l === 0 ? v : NaN;
  }
  _planEinhaengen() {
    for (const r of this._reihen) r.plan = null;
    this._reihen = this._reihen.filter((r) => !r.nurPlan);
    this._pVoll = this._pufferVoll();
    const pzt = () => { for (const r of this._reihen) r.pzt = r.def.name === "puffer" && (r.altIdx === 0 || (r.nurPlan && r.plan && r.plan.einheit === "kWh")); };
    pzt();
    if (!this._planOk() || !Array.isArray(this._plan.reihen)) return;
    for (const pr of this._plan.reihen) {
      if (!pr || typeof pr.name !== "string" || !Array.isArray(pr.punkte) || PLAN_OHNE.indexOf(pr.name) >= 0) continue;
      const pk = pr.punkte.filter((p) => Array.isArray(p) && p.length > 1 && isFinite(Number(p[0])))
        .map((p) => [Number(p[0]) * 1000, zahlAus(p[1])]).sort((a, b) => a[0] - b[0]);
      const intern = pr.name === "akku_leistung" ? "_hausakku" : "";   // ZUSTAND_BAND_V1: was der Akku im Plan tut (> 0 gibt ab), nie eine eigene Linie
      let r = this._reihen.find((x) => (intern ? x.def.name === intern : x.def.name === pr.name && x.def.spur !== "intern"));
      if (!r && intern) {
        if (!this._hatPlatz("hausakku")) continue;
        r = { def: REIHEN.find((d) => d.name === intern), terme: null, abgeleitet: null, live: [], mess: null, plan: null, pfad: null, nurPlan: true, einheit: "kW", haupt: null };
        this._reihen.push(r);
      }
      if (!r) {
        // Reihe, die der Standort nicht misst: Plan allein (bekannte Reihe oder neue Plan-Reihe)
        const def0 = REIHEN.find((d) => d.name === pr.name && d.spur !== "intern");
        const ein = pr.einheit || "";
        const spur = def0 ? def0.spur : (isFinite(faktor(ein, "kW")) ? "strom" : ein === "%" ? "akku" : "extra");
        const def = def0 || { name: pr.name, titel: pr.titel || pr.name, spur: spur, art: "linie", ziel: spur === "strom" ? "kW" : (ein === "%" ? "%" : ein) };
        r = { def: def, terme: null, abgeleitet: null, live: [], mess: null, plan: null, pfad: null, nurPlan: true,
          einheit: def.ziel || ein, haupt: null };
        if (def.spur === null) continue;
        if (!this._hatPlatz(def.platz)) continue;   // SCHEMA_SPUREN_V1: das Haus hat dieses Ding nicht
        if (def.name === "preis" && pk.length && pk.every((p) => p[1] === pk[0][1])) continue;   // Festpreis: steht an der Kachel Netz, eine Spur sagte nichts
        this._reihen.push(r);
      }
      const f = faktor(pr.einheit, r.def.ziel || r.einheit);
      const eigen = !isFinite(f) && !(r.def.art === "band");
      const ff = isFinite(f) ? f : 1;
      r.plan = {
        art: r.def.art === "band" ? "band" : (r.def.unten && !eigen ? "flaeche" : (pr.art === "stufe" || pr.art === "flaeche" ? pr.art : "linie")),   // NETZ_UNTEN_V1: Plan wie Messung
        einheit: pr.einheit || "", eigen: eigen, punkte: pk.map((p) => [p[0], p[1] * ff]),
      };
    }
    for (const r of this._reihen) if (r.plan) r.plan.roh = r.plan.punkte;   // ANSCHLUSS_V1: die Zahlen des Plans; gezeichnet wird punkte
    pzt();
  }

  // ---- Abruf ----
  _neueIds() {   // DASHBOARD_SCHEMA_V1: nach "Konfigurieren" kennt das Modell Entities ohne Verlauf -- gleich holen statt bis zu 5 min spaeter
    if (!this._fehler && this._ids().some((id) => !this._quelleId || this._quelleId[id] === undefined)) this._naechster = 0;
  }
  _pruefeAbruf() {
    if (!this._hass || !this._anzeige || this._holt || !this.isConnected || this._tag) return;   // ein vergangener Tag aendert sich nicht
    if (document.hidden) return;
    if (Date.now() < this._naechster) return;
    this._abrufen();
  }

  // Verlauf von T0 bis jetzt (= Ende) je 5-min-Slot: Statistik, wo es sie gibt, sonst die Zustaende. stunden: davor, wo Home Assistant die feinen Werte schon geloescht hat, die
  // Stundenwerte (die bleiben fuer immer); wo es auch die nicht gibt, bleibt eine Luecke
  async _holen(hass, ids, T0, jetzt, n, stunden) {
    const st = (hass && hass.states) || {};
    const mitStat = ids.filter((id) => id.indexOf("sensor.") === 0 &&
      !(st[id] && st[id].attributes && st[id].attributes.state_class === undefined && st[id].attributes.unit_of_measurement === undefined));
    const start = new Date(T0).toISOString(), ende = new Date(jetzt).toISOString();
    const roh = {}, quelle = {};
    let grob = false;
    {
      let stat = {};
      if (mitStat.length) {
        stat = await hass.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: ende,
          statistic_ids: mitStat, period: "5minute", types: ["mean", "state"], units: {} }) || {};
      }
      for (const id of mitStat) {
        const liste = stat[id];
        if (!Array.isArray(liste) || !liste.length) continue;
        const a = new Float64Array(n).fill(NaN);
        for (const e of liste) {
          const t = isoMs(e.start);
          const i = Math.round((t - T0) / SLOT);
          if (i < 0 || i >= n) continue;
          const v = e.mean !== undefined && e.mean !== null ? Number(e.mean) : Number(e.state);
          if (isFinite(v)) a[i] = v;
        }
        roh[id] = a;
        quelle[id] = "statistik";
      }
      const kurz = !stunden ? [] : mitStat.filter((id) => !roh[id] || roh[id].slice(0, 12).every((v) => !isFinite(v)));
      if (kurz.length) {
        const h = await hass.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: ende,
          statistic_ids: kurz, period: "hour", types: ["mean", "state"], units: {} }) || {};
        for (const id of kurz) {
          if (!Array.isArray(h[id]) || !h[id].length) continue;
          const a = roh[id] || new Float64Array(n).fill(NaN), ab = a.findIndex((v) => isFinite(v)), bis = ab < 0 ? n : ab;
          let da = ab >= 0;
          for (const e of h[id]) {
            const v = e.mean !== undefined && e.mean !== null ? Number(e.mean) : Number(e.state), i = Math.round((isoMs(e.start) - T0) / SLOT);
            if (isFinite(v)) for (let k = Math.max(0, i); k < Math.min(bis, i + 12); k++) { a[k] = v; da = grob = true; }
          }
          if (da) { roh[id] = a; quelle[id] = "statistik"; }
        }
      }
      const ohne = ids.filter((id) => !roh[id]);
      if (ohne.length) {
        const hist = await hass.callWS({ type: "history/history_during_period", start_time: start, end_time: ende,
          entity_ids: ohne, minimal_response: true, no_attributes: true, significant_changes_only: false }) || {};
        for (const id of ohne) {
          const liste = hist[id];
          if (!Array.isArray(liste) || !liste.length) { quelle[id] = "leer"; continue; }
          roh[id] = this._gewichtet(liste, T0, n, jetzt);
          quelle[id] = "verlauf";
        }
      }
    }
    return { roh, quelle, grob };
  }

  // ---- TAGE_BLAETTERN_V1 ----
  _tageBauen() {
    const z = document.createElement("div"), k = (kl, t, wort, tun) => { const b = document.createElement("button"); b.type = "button"; b.className = kl; b.textContent = t; b.setAttribute("aria-label", wort); b.addEventListener("click", tun); return b; };
    z.className = "tage";
    z.setAttribute("data-rolle", "tage");
    const hier = () => (isFinite(this._tagLaedt) ? this._tagLaedt : this._tag ? this._tag.T0 : tagAb(Date.now()));   // schnell hintereinander getippt zaehlt jeder Tipp
    this._elZurueck = k("zz", "\u2039", "einen Tag zur\u00fcck", () => this._zuTag(tagAb(hier(), -1)));
    this._elVor = k("zv", "\u203a", "einen Tag weiter", () => this._zuTag(tagAb(hier(), 1)));
    this._elZuJetzt = k("zj", "jetzt", "zur\u00fcck zu jetzt", () => this._zuTag(NaN));
    const w = document.createElement("label");
    w.className = "tagw";
    this._elTagWort = document.createElement("span");
    this._elTagWort.setAttribute("data-rolle", "tag-wort");
    this._elTagNeben = document.createElement("small");
    this._elTagWahl = document.createElement("input");
    this._elTagWahl.type = "date";
    this._elTagWahl.setAttribute("aria-label", "Tag w\u00e4hlen");
    this._elTagWahl.addEventListener("click", () => { try { this._elTagWahl.showPicker(); } catch (e) { /* aeltere Browser: das Feld selbst */ } });
    this._elTagWahl.addEventListener("change", () => { const t = new Date(this._elTagWahl.value + "T00:00:00").getTime(); if (t > Date.UTC(2015, 0, 1)) this._zuTag(t); });
    w.append(this._elTagWort, this._elTagNeben, this._elTagWahl);
    z.append(this._elZurueck, w, this._elVor, this._elZuJetzt);
    return z;
  }
  async _zuTag(t) {   // Beginn des Tages (ms); heute, spaeter oder NaN: zurueck zu jetzt
    const nr = ++this._tagNr, T0 = isFinite(t) ? tagAb(t) : NaN;
    this._tagFehler = "";
    if (!(T0 < tagAb(Date.now()))) { this._tagLaedt = NaN; this._tagEin(null); return; }
    const da = this._tage.get(T0), passt = (x) => this._ids().every((id) => x.ids.indexOf(id) >= 0);   // vor einem neuen Sensor geholt: gilt nicht mehr
    if (da && passt(da)) { this._tagLaedt = NaN; this._tagEin(da); return; }
    this._tagLaedt = T0;
    this._tageZeichnen();
    await new Promise((r) => window.setTimeout(r, BLAETTER_WARTE_MS));
    if (nr !== this._tagNr) return;   // schnell weitergetippt: der Tag dazwischen wird gar nicht erst geholt
    try {
      const x = await this._tagHolen(T0, tagAb(T0, 1));
      if (nr === this._tagNr && !passt(x)) { this._zuTag(T0); return; }   // der Sensor kam dazu, waehrend der Tag geladen wurde
      if (Date.now() - x.T1 > TAG_FERTIG_MS && x.vorDa && (!this._name("pv") || isFinite(vorSumme(x.vor, x.T0, x.T1)) || Date.now() - x.T1 > 48 * 3600000)) {   // ein Tag, an dem noch etwas dazukommen kann, wird beim naechsten Mal neu gefragt
        this._tage.set(T0, x);
        if (this._tage.size > TAGE_MERKEN) this._tage.delete(this._tage.keys().next().value);
      }
      if (nr !== this._tagNr) return;   // inzwischen weitergeblaettert
      this._tagLaedt = NaN;
      this._tagEin(x);
    } catch (e) {
      if (nr !== this._tagNr) return;
      this._tagLaedt = NaN;
      this._tagFehler = "Dieser Tag ist gerade nicht lesbar: " + fehlerText(e);
      this._tageZeichnen();
    }
  }
  async _tagHolen(T0, T1) {
    const hass = this._hass, ids = this._ids();
    if (!hass || typeof hass.callWS !== "function") throw new Error("keine Verbindung zu Home Assistant");
    const [h, v] = await Promise.all([this._holen(hass, ids, T0, T1, Math.round((T1 - T0) / SLOT), true), this._vorFragen(T0, T1)]);
    return { T0: T0, T1: T1, ids: ids, roh: h.roh, quelle: h.quelle, grob: h.grob, vor: v.vor, vorAb: v.ab, vorAlt: v.alt, vorDa: v.ok || v.alt || !(this._name("pv") || this._name("akku")), halten: v.halten, leer: !Object.keys(h.roh).some((id) => h.roh[id].some((x) => isFinite(x))) };
  }
  _tagEin(x) {
    if (!x && !this._tag) { this._tageZeichnen(); return; }
    if (x && !this._tag) this._fort = { roh: this._roh, quelle: this._quelleId, T0: this._T0, jetzt: this._jetzt, plan: this._plan, vor: this._vor };
    this._tag = x;
    const f = x ? { roh: x.roh, quelle: x.quelle, T0: x.T0, jetzt: x.T1, plan: null, vor: x.vor } : this._fort;
    this._roh = f.roh; this._quelleId = f.quelle; this._T0 = f.T0; this._jetzt = f.jetzt; this._plan = f.plan; this._vor = f.vor;
    this._zeigt = null; this._zieht = null; this._wartet = null; this._spitze = null;
    for (const r of this._reihen) r.live = [];
    this._planEinhaengen();
    this._rechnen();
    if (!x) { this._fort = null; this._alt = {}; this._naechster = 0; }
    this._zeichnen();
    if (!x) { this._live(); this._pruefeAbruf(); }
  }
  // PV_RUECKBLICK_V1 -> {vor: Map, ab (ms oder NaN), ok, alt}. Wirft nie: ohne Vorhersage bleibt der Verlauf
  async _vorFragen(T0, T1) {
    const leer = { vor: new Map(), ab: NaN, ok: false, alt: false, halten: null };
    if (!this._name("pv") && !this._name("akku")) return leer;
    try {
      const d = await this._hass.callWS({ type: "energiesteuerung/pv_rueckblick", von: Math.round(T0 / 1000), bis: Math.round(T1 / 1000) });
      if (!d || d.ok !== true || !Array.isArray(d.stunden)) return Object.assign(leer, { alt: !!(d && d.alt) });
      for (const q of d.stunden) if (Array.isArray(q) && typeof q[1] === "number" && isFinite(q[1])) leer.vor.set(Number(q[0]) * 1000, q[1]);
      return Object.assign(leer, { ok: true, ab: typeof d.ab === "number" ? d.ab * 1000 : NaN, halten: d.akku_halten });   // RUECKBLICK_GANZ_V1: wann der Akku an diesem Tag gesperrt war
    } catch (e) { return Object.assign(leer, { alt: !!(e && e.code === "unknown_command") }); }
  }
  async _vorJetzt() {   // die letzten 24 Stunden, einmal je Stunde und erst nach dem Verlauf
    const h = Math.floor(Date.now() / 3600000);
    if (this._tag || h === this._vorStunde || !this._name("pv") || !isFinite(this._T0)) return;
    this._vorStunde = h;
    const v = await this._vorFragen(stundeAb(this._T0), stundeAb(Date.now()) + 3600000);
    if (!v.ok) { if (!v.alt) this._vorStunde = 0; return; }   // der naechste Abruf fragt wieder
    if (this._tag) { this._fort.vor = v.vor; return; }
    this._vor = v.vor;
    if (v.vor.size) { this._rechnen(); this._zeichnen(); }
  }
  _tageZeichnen() {
    const nun = Date.now(), laedt = isFinite(this._tagLaedt), T = laedt ? this._tagLaedt : this._tag ? this._tag.T0 : tagAb(nun), d = new Date(T), n = this._tagName(T, nun);
    const wort = (this._schmal ? TAG[d.getDay()] : TAG_GANZ[d.getDay()]) + ", " + d.getDate() + ". " + (this.clientWidth > 0 && this.clientWidth < 370 && MONAT[d.getMonth()].length > 5 ? MONAT[d.getMonth()].slice(0, 3) + "." : MONAT[d.getMonth()]) + (d.getFullYear() !== new Date(nun).getFullYear() ? " " + d.getFullYear() : "");
    const vorTagen = Math.round((tagAb(nun) - T) / 86400000), wann = laedt ? "wird geladen \u2026" : !this._tag ? "heute, bis jetzt gemessen" : n === "gestern" ? n : "vor " + vorTagen + " Tagen";
    this._elTagWort.textContent = wort;
    this._elTagNeben.textContent = wann + (this._schmal || laedt ? "" : " \u00b7 antippen f\u00fcr den Kalender");
    const iso = (t) => { const x = new Date(t); return x.getFullYear() + "-" + String(x.getMonth() + 1).padStart(2, "0") + "-" + String(x.getDate()).padStart(2, "0"); };
    if (this.shadowRoot.activeElement !== this._elTagWahl) this._elTagWahl.value = iso(T);
    this._elTagWahl.max = iso(nun);
    const heute = !this._tag && !laedt;
    this._elVor.hidden = this._elZuJetzt.hidden = heute;
    this._tagSatz();
  }
  _tagSatz() {   // die Antwort auf "wie gut war die Vorhersage", als Zahl
    const el = this._elTagSatz, x = this._tag, L = [], teil = (vorn, zahl, hinten) => { const s = document.createElement("span"); s.append(vorn); if (zahl) { const b = document.createElement("b"); b.textContent = zahl; s.append(b); } if (hinten) s.append(hinten); L.push(s); };
    const neben = (t) => { teil(t); L[L.length - 1].className = "neben"; }, pv = this._name("pv");
    if (this._tagFehler) neben(this._tagFehler);
    if (x && x.leer) neben("Von diesem Tag hat Home Assistant keine Aufzeichnung.");
    else if (x) {
      if (pv) {
        const ist = this._summe(pv), soll = vorSumme(x.vor, x.T0, x.T1), ab = new Date(x.vorAb);
        if (isFinite(ist)) teil("Sonne: ", zahlText(ist, 1) + " kWh", " erzeugt"); else teil("Sonne: nicht den ganzen Tag gemessen");
        if (isFinite(soll)) teil("am Tag davor vorhergesagt: ", zahlText(soll, 1) + " kWh");
        else if (x.vorAlt) teil("Die Vorhersage zeigt erst eine neuere Fassung der App.");
        else if (!x.vorDa) teil("Die Vorhersage ist gerade nicht lesbar.");
        else if (x.vor.size) teil("Die Vorhersage ist nicht f\u00fcr den ganzen Tag gespeichert.");
        else if (isFinite(x.vorAb) && x.vorAb >= x.T1) teil("Vorhersagen sind ab dem " + ab.getDate() + ". " + MONAT[ab.getMonth()] + " gespeichert.");
        else teil("F\u00fcr diesen Tag ist keine Vorhersage gespeichert.");
      }
      if (x.grob) neben("So weit zur\u00fcck hebt Home Assistant nur Stundenwerte auf.");
    }
    el.hidden = !L.length;
    if (el.textContent !== L.map((q) => q.textContent).join("")) el.replaceChildren(...L);
  }
  _summe(r) { return this._kwh(Array.from(r.mess || [], (v) => this._anzeigeWert(r, v))); }   // kWh ueber den gezeigten Tag
  _kwh(W) {
    let s = 0, n = 0;
    for (const w of W) if (isFinite(w)) { s += w; n++; }
    return n && n >= DECKUNG * W.length ? s * SLOT / 3600000 : NaN;
  }
  _verbrauch(vt) {   // je Zeitpunkt wie _ablesen: ein Geraet mit Luecken fehlt nur dort, wo es fehlt (dort steckt es im Haushalt); ohne Haushalt gilt der Zeitpunkt nicht. Hat das Haus keine solche Reihe, zaehlt nur, wo alle Geraete gemessen sind
    const haus = this._name("haus"), M = vt.filter((r) => r.mess), n = Math.max(0, ...M.map((r) => r.mess.length));
    return this._kwh(Array.from({ length: n }, (_, i) => {
      const w = M.map((r) => this._anzeigeWert(r, r.mess[i])).filter((v) => isFinite(v));
      return w.length && (haus ? haus.mess && isFinite(haus.mess[i]) : w.length === vt.length) ? w.reduce((a, v) => a + v, 0) : NaN;
    }));
  }
  _laufMin(r) {   // Minuten, die eine An-aus-Reihe am gezeigten Tag an war
    let s = 0, n = 0;
    for (const v of r.mess || []) if (isFinite(v)) { s += Math.min(1, Math.max(0, v)); n++; }
    return n ? s * SLOT / 60000 : NaN;
  }
  _tagesWerte() {   // was die Zeilen ohne gewaehlte Uhrzeit sagen: Form wie _ablesen
    const out = { t: this._jetzt - 1, art: "tag", zeit: "ganzer Tag", strom: [], akku: [], waerme: [] };
    const zeile = (g, wort, w, platz) => out[g].push([wort, w || "\u2013", "", platz, !w]);
    const kwh = (r) => { const s = this._tag.grob && ["netz", "netzladen", "einspeisung"].indexOf(r.def.name) >= 0 ? NaN : this._summe(r); return isFinite(s) ? zahlText(s, 1) + " kWh" : ""; };   // aus Stundenwerten hoeben sich Bezug und Einspeisung auf
    const spanne = (r, ein) => { const v = Array.from(r.mess || [], (x) => this._anzeigeWert(r, x)).filter((x) => isFinite(x)); if (!v.length) return ""; const a = zahlText(Math.min(...v), 0), b = zahlText(Math.max(...v), 0); return (a === b ? a : a + " bis " + b) + (ein ? " " + ein : ""); };
    const vt = VERBRAUCH.map((n) => this._name(n)).filter((r) => r && r.terme || r && r.abgeleitet);
    const vb = this._verbrauch(vt);
    if (vt.length) zeile("strom", "Verbrauch", isFinite(vb) ? zahlText(vb, 1) + " kWh" : "", "verbrauch");
    for (const r of this._reihen) if (r.def.spur === "strom") {
      const v = r.def.name === "vorhersage" ? vorSumme(this._tag.vor, this._tag.T0, this._tag.T1) : NaN;
      zeile("strom", lpFarbe(r.def.name) && r.def.titel.indexOf("Ladepunkt") ? "Ladepunkt " + r.def.titel : r.def.titel, r.def.name === "vorhersage" ? (isFinite(v) ? zahlText(v, 1) + " kWh" : "") : kwh(r), r.def.name);
    }
    const f = (n) => this._name(n), pr = f("preis"), ak = f("akku"), pu = f("puffer"), wp = f("wp_laeuft");
    if (pr) zeile("strom", "Strompreis", spanne(pr, "ct"), "preis");
    if (ak) { zeile("akku", "Akku", spanne(ak, "%"), "akku"); out.soc = this._juengster(ak); }
    if (pu) zeile("waerme", "Puffer", spanne(pu, pu.pzt && this._pVoll > 0 ? "%" : pu.einheit || (pu.altIdx === 0 ? "kWh" : "")), "puffer");
    for (const r of this._reihen) if (r.def.spur === "extra") zeile("waerme", r.def.titel, spanne(r, r.einheit), r.def.name);
    if (wp) { const m = this._laufMin(wp); zeile("waerme", !isFinite(m) ? "W\u00e4rmepumpe" : m < 1 ? "W\u00e4rmepumpe lief nicht" : "W\u00e4rmepumpe lief " + dauerWort(m), "", "wp"); out.waerme[out.waerme.length - 1][4] = !isFinite(m); }
    return out;
  }
  // ---- LEGENDE_SCHALTET_V1 ----
  _istAus(n) { return this._aus.has(n) || (MIT_AUS[n] !== undefined && this._aus.has(MIT_AUS[n])); }
  _umschalten(n) {
    if (this._istAus(n)) { this._aus.delete(n); this._aus.delete(MIT_AUS[n]); } else this._aus.add(n);
    try { window.localStorage.setItem(AUS_MERKER, JSON.stringify([...this._aus])); } catch (e) { /* gilt bis zum Neuladen */ }
    this._spitze = null;
    const fk = this.shadowRoot.activeElement && this.shadowRoot.activeElement.closest("[data-legende]");
    this._zeichnen();
    if (fk) { const b = this._elLinks.querySelector('[data-legende="' + n + '"] button'); if (b) b.focus({ preventScroll: true }); }
  }

  async _abrufen() {
    const hass = this._hass;
    if (!hass || typeof hass.callWS !== "function") return;
    this._holt = true;
    this._abrufe++;
    const jetzt = Date.now();
    const T0 = Math.floor((jetzt - VOR_MS) / SLOT) * SLOT;
    const n = Math.max(1, Math.ceil((jetzt - T0) / SLOT));
    const ids = this._ids();
    try {
      const { roh, quelle } = await this._holen(hass, ids, T0, jetzt, n);
      if (this._tag) { this._naechster = 0; return; }   // inzwischen wurde geblaettert
      this._roh = roh;
      this._quelleId = quelle;
      this._T0 = T0;
      this._jetzt = jetzt;
      this._fehler = null;
      for (const r of this._reihen) r.live = [];
      this._spitze = null;   // LIVE_SPITZE_V1: regulaeres Neuzeichnen -- die Skala folgt wieder den Daten
      this._naechster = jetzt + ABRUF_ALLE;
      this._neueIds();   // das Modell kann sich waehrend des Abrufs geaendert haben
      this._rechnen();
      this._standMs = jetzt;   // erst jetzt: scheitert das Rechnen, ist das ein Fehler und kein frischer Stand
      this._fehltMal = 0;
    } catch (e) {
      const g = fehlerText(e);
      this._fehltMal = (this._fehltMal || 0) + 1;
      this._fehler = { grund: String(g), um: Date.now() };
      this._naechster = Date.now() + NEU_NACH_FEHLER[Math.min(this._fehltMal, NEU_NACH_FEHLER.length) - 1];
    } finally {
      this._holt = false;
    }
    this._zeichnen();
    if (!this._fehler) this._vorJetzt();
    if (!this._fehler) { this._alt = {}; this._live(); }   // der Abruf leert die Live-Werte: den heutigen Zustand gleich wieder anhaengen
  }

  // STAND_BLEIBT_V1: Home Assistant baut die Seite nach fuenf Minuten im Hintergrund neu; der letzte Verlauf geht so an das naechste Element weiter
  get stand() { const f = this._fort || { roh: this._roh, quelle: this._quelleId, T0: this._T0, jetzt: this._jetzt }; return isFinite(this._standMs) ? { roh: f.roh, quelle: f.quelle, T0: f.T0, jetzt: f.jetzt, um: this._standMs } : null; }
  uebernehmen(s) {
    if (!s || isFinite(this._standMs) || !(Date.now() - s.um < VERLAUF_GILT)) return;
    this._roh = s.roh; this._quelleId = s.quelle; this._T0 = s.T0; this._jetzt = s.jetzt; this._standMs = s.um;   // vor dem Modell gesetzt: _aufloesen rechnet damit, der Abruf laeuft trotzdem sofort
  }

  // STAND_BLEIBT_V1: der letzte Verlauf steht noch da, nur kein neuer kommt an -> ein ruhiger Satz; sonst ""
  _verlaufSteht() {
    if (!this._fehler || !this._standMs || Date.now() - this._standMs > VERLAUF_GILT) return "";
    return "Gerade kommt kein neuer Verlauf an, zu sehen ist der bis " + hm(this._standMs) + ".";
  }

  // Zustandswechsel -> zeitgewichtetes Mittel je Slot (an/aus wird zum Anteil 0..1)
  _gewichtet(liste, T0, n, jetzt) {
    const p = [];
    for (const e of liste) {
      if (!e || typeof e !== "object") continue;
      const t = e.lu !== undefined ? e.lu * 1000 : (e.lc !== undefined ? e.lc * 1000 :
        isoMs(e.last_updated !== undefined ? e.last_updated : e.last_changed));
      const v = zahlAus(e.s !== undefined ? e.s : e.state);
      if (isFinite(t)) p.push([t, v]);
    }
    p.sort((a, b) => a[0] - b[0]);
    const a = new Float64Array(n).fill(NaN);
    for (let i = 0; i < n; i++) {
      const s0 = T0 + i * SLOT, s1 = Math.min(s0 + SLOT, jetzt);
      if (s1 <= s0) continue;
      let sum = 0, dauer = 0;
      for (let k = 0; k < p.length; k++) {
        const a0 = Math.max(p[k][0], s0), a1 = Math.min(k + 1 < p.length ? p[k + 1][0] : jetzt, s1);
        if (a1 <= a0 || !isFinite(p[k][1])) continue;
        sum += p[k][1] * (a1 - a0);
        dauer += a1 - a0;
      }
      if (dauer > 0) a[i] = sum / dauer;
    }
    return a;
  }

  // ---- Live aus hass.states: nur die Pfade, deren Entities sich geaendert haben ----
  _live() {
    const h = this._hass;
    if (!h || !h.states || !isFinite(this._T0) || !this._geo || this._tag) { this._merkeAlt(); return; }
    const jetzt = Date.now();
    const neu = (id) => h.states[id] !== this._alt[id];
    const geaendert = new Set();
    const wert = {};
    let akkuTot = false;
    for (const r of this._reihen) {
      if (!r.terme) continue;
      const v = this._kombi(r, (id) => (h.states[id] ? zahlAus(h.states[id].state) : NaN));
      wert[r.def.name] = v;
      if (r.def.name === "_akku") akkuTot = !isFinite(v);
      if (r.terme.some((t) => neu(t.id))) geaendert.add(r);
    }
    const pvR = this._reihen.find((x) => x.def.name === "pv");
    if (this._zusatzAn && pvR && "_zusatz" in wert) {   // PV_OHNE_ZUSATZAKKU_V1: live wie in der Messung
      const k = ohneAbgabe(wert.pv, wert._akku, wert._zusatz);
      wert.pv = k[0]; wert._akku = k[1];
      if (this._reihen.some((x) => x.def.name === "_zusatz" && geaendert.has(x))) geaendert.add(pvR);
    }
    const hatGeaendert = (namen) => this._reihen.some((x) => geaendert.has(x) && namen.indexOf(x.def.name) >= 0);
    for (const r of this._reihen) {
      if (r.abgeleitet === "haus" && hatGeaendert(["pv", "_pv_ac", "netz", "_akku", "wp", "geraete", "auto", "heizstab", "wwstrom", "heizstrom", "_zusatz"])) {
        wert.haus = this._haus((nm) => wert[nm], akkuTot);
        geaendert.add(r);
      }
      if (r.abgeleitet === "netzladen" && hatGeaendert(["netz", "_akku", "_zusatz"])) {   // STROM_STAPEL_V1
        wert.netzladen = netzLaedt(wert.netz, wert._akku);
        geaendert.add(r);
      }
      if (r.abgeleitet === "einspeisung" && hatGeaendert(["netz"])) { wert.einspeisung = isFinite(wert.netz) ? Math.max(0, -wert.netz) : NaN; geaendert.add(r); }   // EINSPEISUNG_V1
    }
    const sp = LIVE_SPITZE ? this._geo.spuren.strom : null;
    if (sp) {   // LIVE_SPITZE_V1: ein Wert (oder die Summe des Stapels) ueber der Skala der Strom-Spur -> EIN neues Bild, die Skala merkt sich die Spitze
      let summe = 0, stapelNeu = false;
      for (const r of this._lagen()) {
        const v = this._anzeigeWert(r, geaendert.has(r) ? wert[r.def.name] : (r.live.length ? r.live[r.live.length - 1][1] : NaN));
        if (isFinite(v)) summe += v;
        if (geaendert.has(r)) stapelNeu = true;
      }
      const s0 = () => this._spitze || (this._spitze = { oben: 0, unten: 0 });
      if (stapelNeu && summe > sp.vo) { this._neuBild = true; s0().oben = Math.max(s0().oben, summe); }
      for (const r of geaendert) {
        const v = this._anzeigeWert(r, wert[r.def.name]);
        if (r.def.spur === "strom" && r.pfad && v > (r.def.unten ? sp.vu : sp.vo)) {
          this._neuBild = true;
          if (r.def.unten) s0().unten = Math.max(s0().unten, v); else s0().oben = Math.max(s0().oben, v);
        }
      }
    }
    for (const r of geaendert) {
      const l = r.live;
      const v = r.altFuehler ? r.pufferNeu : wert[r.def.name];   // PUFFER_BILD_V1: bis zum naechsten Plan gilt der Inhalt des letzten
      if (l.length && jetzt - l[l.length - 1][0] < 30000) l[l.length - 1] = [jetzt, v];
      else l.push([jetzt, v]);
      if (l.length > LIVE_MAX) l.splice(0, l.length - LIVE_MAX);
    }
    if (this._geo.eintraege) for (const r of geaendert) if (r.def.spur === "strom" && this._geo.eintraege.indexOf(r.def.name) < 0 && this._anzeigeWert(r, wert[r.def.name]) >= KLEIN_KW) this._neuBild = true;   // es fliesst zum ersten Mal: eigene Zeile
    if (this._neuBild) { this._neuBild = false; this._merkeAlt(); this._zeichnen(); return; }
    let gezeichnet = false;
    if ([...geaendert].some((r) => r.def.spur === "strom")) {   // STROM_STAPEL_V1: der Stapel haengt an allen Lagen -- alle Strom-Pfade neu
      this._stapel = this._stapelSeg(this._lagen());
      for (const r of this._reihen) if (r.def.spur === "strom" && r.pfad) { r.pfad.setAttribute("d", this._d(r, r.def.name === "pv")); gezeichnet = true; }
      if (this._pvFlaeche && pvR) this._pvFlaeche.setAttribute("d", this._d(pvR));
    }
    for (const r of geaendert) {
      if (r.def.spur === "strom" || r.def.spur === "preis" || !r.pfad) continue;
      r.pfad.setAttribute("d", this._d(r, false, "m")); gezeichnet = true;
    }
    if (gezeichnet && this._elJetzt) {
      const x = this._x(jetzt).toFixed(1);
      this._elJetzt.setAttribute("x1", x);
      this._elJetzt.setAttribute("x2", x);
    }
    this._merkeAlt();
    if (geaendert.size) { this._datenStand = (this._datenStand || 0) + 1; this._ableseZeichnen(); }
  }
  _merkeAlt() {
    const h = this._hass;
    if (!h || !h.states) return;
    for (const id of this._ids()) this._alt[id] = h.states[id];
  }

  // ---- Zeichnen ----
  _x(t) {
    const g = this._geo;
    const c = Math.max(g.T0, Math.min(g.T1, t));
    return g.L + (c - g.T0) / (g.T1 - g.T0) * (g.W - g.L - g.R);
  }

  // Segmente einer Reihe: [a, b, v] (Messung je Slot, Live, Plan)
  _segMess(r) {
    const s = [];
    if (r.mess) for (let i = 0; i < r.mess.length; i++) s.push([this._T0 + i * SLOT, this._T0 + (i + 1) * SLOT, r.mess[i]]);
    const l = r.live;
    for (let k = 0; k < l.length; k++) {
      const a = Math.max(l[k][0], s.length ? s[s.length - 1][1] : l[k][0]);
      const b = k + 1 < l.length ? l[k + 1][0] : Math.max(a + 1, Date.now());
      if (b > a) s.push([a, b, l[k][1]]);
    }
    return s;
  }
  _segPlan(r) {
    const p = r.plan ? r.plan.punkte : [];
    const s = [];
    let schrittMs = 900000;
    if (p.length > 1) schrittMs = p[1][0] - p[0][0];
    for (let k = 0; k < p.length; k++) s.push([p[k][0], k + 1 < p.length ? p[k + 1][0] : p[k][0] + schrittMs, p[k][1]]);
    return s;
  }
  // Was gezeichnet und abgelesen wird: Netz nur als Bezug (>= 0); Puffer in % der Decke, wenn die Plan-Datei sie traegt (PUFFER_PROZENT_V1)
  _anzeigeWert(r, v) {
    if (!isFinite(v)) return v;
    if (r.def.nurPositiv) return Math.max(0, v);
    if (r.pzt && this._pVoll > 0) return Math.max(0, v / this._pVoll * 100);
    return v;
  }

  _dTeil(r, seg, art, y, y0) {
    const g = this._geo;
    let d = "";
    const fx = (t) => this._x(t).toFixed(1);
    const fy = (v) => y(v).toFixed(1);
    if (art === "band") {
      let st = null;
      for (let k = 0; k <= seg.length; k++) {
        const an = k < seg.length && isFinite(seg[k][2]) && seg[k][2] > 0 && seg[k][1] > g.T0 && seg[k][0] < g.T1;
        if (an && st === null) st = seg[k][0];
        const weiter = an && k + 1 < seg.length && seg[k + 1][0] - seg[k][1] < LUECKE;
        if (st !== null && (!an || !weiter)) {
          const e = an ? seg[k][1] : seg[k - 1][1];
          const xa = this._x(st), xb = Math.max(xa + 1.2, this._x(e));
          d += "M" + xa.toFixed(1) + "," + y0[0] + "H" + xb.toFixed(1) + "V" + y0[1] + "H" + xa.toFixed(1) + "Z";
          st = null;
        }
      }
      return d;
    }
    let lauf = [];
    const zu = () => {
      if (!lauf.length) return;
      if (art === "flaeche") {
        d += "M" + lauf[0][0] + "," + fy(0);
        for (const p of lauf) d += "L" + p[0] + "," + p[1];
        d += "L" + lauf[lauf.length - 1][0] + "," + fy(0) + "Z";
      } else {
        d += "M" + lauf[0][0] + "," + lauf[0][1];
        for (let k = 1; k < lauf.length; k++) d += "L" + lauf[k][0] + "," + lauf[k][1];
      }
      lauf = [];
    };
    let vorEnde = NaN;
    for (const s of seg) {
      const v = this._anzeigeWert(r, s[2]);
      if (!isFinite(v) || s[1] <= g.T0 || s[0] >= g.T1 || (art === "pvlinie" && v < 0.01)) { zu(); vorEnde = NaN; continue; }
      if (isFinite(vorEnde) && s[0] - vorEnde > LUECKE) zu();
      if (art === "stufe" || art === "flaeche" || art === "pvlinie") {
        lauf.push([fx(s[0]), fy(v)]);
        lauf.push([fx(s[1]), fy(v)]);
      } else {
        lauf.push([fx((s[0] + s[1]) / 2), fy(v)]);
      }
      vorEnde = s[1];
    }
    zu();
    return d;
  }

  // STROM_STAPEL_V1: die Lagen des Verbrauchs-Stapels (Haushalt unten, dann Geraete, Waermepumpe, Auto, Heizstab, Warmwasser, Elektroheizung), nur die der Standort zeigt
  _lagen() {
    return this._reihen.filter((r) => r.def.stapel && r.def.spur === "strom" && !this._istAus(r.def.name)).sort((a, b) => a.def.stapel - b.def.stapel);
  }
  // Gemeinsame Zeitabschnitte aller Lagen: {a, b, v: [kW je Lage], plan}. Messung je Slot, Live ab dem Ende der Messung (jede Lage mit ihrem
  // juengsten Wert), Plan je Viertel erst hinter der Messung (keine Doppelung um jetzt).
  _stapelSeg(lagen) {
    const out = [];
    let n = 0;
    for (const r of lagen) if (r.mess) n = Math.max(n, r.mess.length);
    for (let i = 0; i < n; i++) out.push({ a: this._T0 + i * SLOT, b: this._T0 + (i + 1) * SLOT, plan: false,
      v: lagen.map((r) => this._anzeigeWert(r, r.mess && i < r.mess.length ? r.mess[i] : NaN)) });
    const ts = new Set();
    for (const r of lagen) for (const l of r.live) ts.add(l[0]);
    const tl = [...ts].sort((a, b) => a - b), nun = Date.now();
    for (let k = 0; k < tl.length; k++) {
      const a = Math.max(tl[k], out.length ? out[out.length - 1].b : tl[k]), b = k + 1 < tl.length ? tl[k + 1] : Math.max(a + 1, nun);
      if (b <= a) continue;
      out.push({ a: a, b: b, plan: false, v: lagen.map((r) => {
        let v = NaN;
        for (const l of r.live) if (l[0] <= tl[k]) v = l[1];
        if (!isFinite(v) && r.mess && r.mess.length) v = r.mess[r.mess.length - 1];
        return this._anzeigeWert(r, v);
      }) });
    }
    const ende = out.length ? out[out.length - 1].b : -Infinity;
    const pt = new Set(), idx = lagen.map((r) => {
      const m = new Map();
      if (r.plan && !r.plan.eigen) for (const p of r.plan.punkte) { m.set(p[0], p[1]); pt.add(p[0]); }
      return m;
    });
    const pl = [...pt].sort((a, b) => a - b);
    const schrittMs = pl.length > 1 ? pl[1] - pl[0] : VIERTEL;
    for (let k = 0; k < pl.length; k++) {
      const a = Math.max(pl[k], ende), b = k + 1 < pl.length ? pl[k + 1] : pl[k] + schrittMs;
      if (b <= a) continue;
      out.push({ a: a, b: b, plan: true, v: lagen.map((r, j) => this._anzeigeWert(r, idx[j].has(pl[k]) ? idx[j].get(pl[k]) : NaN)) });
    }
    return out;
  }
  _dStapel(r, y) {
    const g = this._geo, lagen = this._lagen(), k = lagen.indexOf(r);
    if (k < 0 || !this._stapel) return "";
    let d = "", lauf = [], dick = false, vorEnde = NaN;
    const fx = (t) => this._x(t).toFixed(1), fy = (v) => y(v).toFixed(1);
    const zu = () => {
      if (lauf.length && dick) {
        d += "M" + fx(lauf[0][0]) + "," + fy(lauf[0][3]);
        for (const q of lauf) d += "L" + fx(q[0]) + "," + fy(q[3]) + "L" + fx(q[1]) + "," + fy(q[3]);
        for (let i = lauf.length - 1; i >= 0; i--) d += "L" + fx(lauf[i][1]) + "," + fy(lauf[i][2]) + "L" + fx(lauf[i][0]) + "," + fy(lauf[i][2]);
        d += "Z";
      }
      lauf = []; dick = false;
    };
    for (const q of this._stapel) {
      if (q.b <= g.T0 || q.a >= g.T1 || !q.v.some((x) => isFinite(x))) { zu(); vorEnde = NaN; continue; }
      if (isFinite(vorEnde) && q.a - vorEnde > LUECKE) zu();
      let lo = 0;
      for (let j = 0; j < k; j++) if (isFinite(q.v[j])) lo += q.v[j];
      const vk = isFinite(q.v[k]) ? q.v[k] : 0;
      if (vk > 0) dick = true;
      lauf.push([q.a, q.b, lo, lo + vk]);
      vorEnde = q.b;
    }
    zu();
    return d;
  }

  // STROM_STAPEL_V1: der Anteil "laedt den Akku" haengt UNTEN an der Netz-Saeule (der Haus-Anteil bleibt an der Null-Linie): von (Netz - Anteil) bis Netz
  _dNetzladen(r, y) {
    const g = this._geo, nz = this._reihen.find((x) => x.def.name === "netz");
    const netzBei = (t, plan) => {
      if (!nz) return NaN;
      if (!plan) { if (nz.mess) { const i = Math.floor((t - this._T0) / SLOT); if (i >= 0 && i < nz.mess.length) return nz.mess[i]; }
        let v = NaN; for (const l of nz.live) if (l[0] <= t) v = l[1]; return v; }
      let v = NaN; if (nz.plan) for (const p of nz.plan.punkte) if (p[0] <= t) v = p[1]; else break; return v;
    };
    let d = "";
    const teil = (seg, plan) => {
      for (const s of seg) {
        const v = this._anzeigeWert(r, s[2]);
        if (!isFinite(v) || v <= 0 || s[1] <= g.T0 || s[0] >= g.T1) continue;
        const n = Math.max(v, this._anzeigeWert(nz || r, netzBei(s[0], plan)) || v);
        const xa = this._x(s[0]).toFixed(1), xb = this._x(s[1]).toFixed(1);
        d += "M" + xa + "," + y(n - v).toFixed(1) + "H" + xb + "V" + y(n).toFixed(1) + "H" + xa + "Z";
      }
    };
    if (r.mess || r.live.length) teil(this._segMess(r), false);
    if (r.plan) teil(this._segPlan(r), true);
    return d;
  }

  // teil: "m" nur Messung, "p" nur Plan, sonst beides in einem Pfad (Strom-Spur)
  _d(r, linieNull, teil) {
    const sp = this._geo.spuren[r.def.spur === "extra" ? "x_" + r.def.name : r.def.spur];
    if (!sp || !sp.y) return "";
    const y = r.def.unten && sp.yUnten ? sp.yUnten : sp.y, yb = r.band || null;   // NETZ_UNTEN_V1: Bezug unter der Nulllinie
    if (r.def.stapel && r.def.spur === "strom") return this._dStapel(r, y);   // STROM_STAPEL_V1
    if (r.def.name === "netzladen" && sp.yUnten) return this._dNetzladen(r, sp.yUnten);
    if (r.def.name === "einspeisung") return this._dEinspeisung(r, sp.y);
    if (r.def.art === "band" && !yb) return "";
    let d = "";
    const linie = linieNull === true;   // PV-Linie: eine Stufenlinie nur, wo PV > 0 (nachts keine Linie auf der Null)
    if (teil !== "p" && (r.mess || r.live.length)) d += this._dTeil(r, this._segMess(r), linie ? "pvlinie" : (r.def.art === "band" ? "band" : r.def.art), y, yb);
    if (teil !== "m" && r.plan) {
      const yp = r.plan.eigen && sp.yPlan ? sp.yPlan : y;
      let seg = this._segPlan(r);
      const art = linie ? "pvlinie" : r.plan.art;
      const ab = r.terme || r.abgeleitet ? this._jetzt : -Infinity;   // der Plan beginnt an der Jetzt-Linie, nie unter der Messung
      seg = seg.filter((q) => q[1] > ab).map((q) => [Math.max(q[0], ab), q[1], q[2]]);
      if (art === "linie" && isFinite(r.plan.start) && seg.length) seg.unshift([ab, ab, r.plan.start]);   // ANSCHLUSS_V1
      d += this._dTeil(r, seg, art, yp, yb);
    }
    return d;
  }
  // EINSPEISUNG_V1: der Teil der Sonne, den niemand im Haus nimmt -- oben unter der Sonnenlinie, von (Sonne - Einspeisung) bis Sonne
  _dEinspeisung(r, y) {
    const g = this._geo, pv = this._name("pv");
    let d = "";
    const teil = (seg, von) => {
      for (const s of seg) {
        const v = this._anzeigeWert(r, s[2]);
        if (!isFinite(v) || v < KLEIN_KW || s[1] <= g.T0 || s[0] >= g.T1) continue;
        const p = von(s[0]), o = Math.max(v, isFinite(p) ? p : v);
        d += "M" + this._x(s[0]).toFixed(1) + "," + y(o - v).toFixed(1) + "H" + this._x(s[1]).toFixed(1) + "V" + y(o).toFixed(1) + "H" + this._x(s[0]).toFixed(1) + "Z";
      }
    };
    const pm = (t) => (pv ? this._wertBei(pv, t).v : NaN);
    if (r.mess || r.live.length) teil(this._segMess(r), pm);
    if (r.plan) teil(this._segPlan(r).filter((q) => q[1] > this._jetzt).map((q) => [Math.max(q[0], this._jetzt + 1), q[1], q[2]]), pm);
    return d;
  }

  // eigen = false: Messung, Live und Plan in derselben Einheit; eigen = true: nur ein Plan in fremder Einheit (eigene Skala)
  _werteVon(r, eigen) {
    const v = [];
    const nimm = (x) => { const w = this._anzeigeWert(r, x); if (isFinite(w)) v.push(w); };
    if (!eigen) {
      if (r.mess) for (const x of r.mess) nimm(x);
      for (const l of r.live) nimm(l[1]);
    }
    if (r.plan && !!r.plan.eigen === !!eigen) for (const p of r.plan.punkte) nimm(p[1]);
    return v;
  }

  _zeichnen() {
    if (!this.shadowRoot) return;
    const schmal = this._narrow || (this.clientWidth > 0 && this.clientWidth < 600);
    this._karte.classList.toggle("schmal", schmal);
    this._schmal = schmal;
    this._kopfZeichnen();
    this._absichtZeichnen(schmal);
    this._elAbsicht.hidden = this._mitBaendern() || !!this._tag;   // nie kurz beim Laden
    if (!this._anzeige) {
      this._elLegende.replaceChildren();
      if (this._elBaender) { this._elBaender.remove(); this._elBaender = null; }
      this._elBild.replaceChildren(this._satz("Zeitstrahl: keine Anzeige-Daten (anzeige fehlt)"));
      this._geo = null;
      this._ableseZeichnen();
      return;
    }
    if (!isFinite(this._T0)) {
      this._legendeZeichnen();
      this._elBild.replaceChildren(this._satz(this._fehler ? "kein Verlauf" : "Verlauf wird geladen \u2026"));
      this._geo = null;
      this._ableseZeichnen();
      return;
    }
    try {
      this._bildZeichnen(schmal);
    } catch (e) {
      this._geo = null;
      this._elBild.replaceChildren(this._satz("Zeitstrahl nicht zeichenbar: " + ((e && e.message) || e)));
    }
    this._legendeZeichnen();
    this._datenStand = (this._datenStand || 0) + 1;
    this._ableseZeichnen();
  }

  _satz(t) { const d = document.createElement("div"); d.className = "satz"; d.textContent = t; return d; }

  _kopfZeichnen() {
    this._tageZeichnen();
    if (this._tag) { this._elStand.textContent = this._elPlanStand.textContent = this._elFehler.textContent = ""; return; }
    let s = isFinite(this._standMs) ? "gemessen bis " + zeitText(this._standMs) : "Verlauf noch nicht geladen";
    this._elStand.textContent = s;
    const alt = isFinite(this._standMs) ? Math.round((Date.now() - this._standMs) / 60000) : 0;
    if (alt > 15) {
      const b = document.createElement("span");
      b.className = "alt";
      b.textContent = " (" + alt + " min alt)";
      this._elStand.appendChild(b);
    }
    if (this._planOk()) {
      const um = isoMs(this._plan.um);
      this._elPlanStand.textContent = "Plan von " + zeitText(um);
      const pa = Math.round((Date.now() - um) / 60000);
      if (isFinite(pa) && pa > PLAN_ALT_MS / 60000) {
        const b = document.createElement("span");
        b.className = "alt";
        b.textContent = " (" + (pa < 120 ? pa + " min" : Math.round(pa / 60) + " h") + " alt)";
        this._elPlanStand.appendChild(b);
      } else {
        const satz = this._sicherSatz();   // PLAN_SICHER_V1
        if (satz) { const b = document.createElement("span"); b.setAttribute("data-rolle", "plan-sicher"); b.textContent = " \u00b7 " + satz; this._elPlanStand.appendChild(b); }
      }
    } else {
      this._elPlanStand.textContent = "Plan: " + this._planGrund();
    }
    const ruhig = this._verlaufSteht();
    this._elFehler.classList.toggle("hinweis", !this._fehler || !!ruhig);
    this._elFehler.textContent = ruhig ? [ruhig, this._planHinweis()].filter(Boolean).join(" ") : this._fehler ? "Verlauf nicht lesbar: " + this._fehler.grund + " (" + hm(this._fehler.um) + ")" + (this._planHinweis() ? ". " + this._planHinweis() : "") : this._planHinweis();   // AKKU_BLIND_ANZEIGE_V1: was dem Plan fehlt, in einem Satz
  }

  // was der Plan einschraenkt, in ruhigen Saetzen: AKKU_BLIND_ANZEIGE_V1 und GEMEINSAM_TEXT_V1 (Rueckfall der gemeinsamen Rechnung, mit seinem Alter)
  _planHinweis() {
    if (!this._planOk()) return "";
    const p = this._plan, g = p.gemeinsam, L = [];
    if (p.stumm) L.push("Gerade kommt kein neuer Plan an, zu sehen ist der von " + zeitText(isoMs(p.um)) + ". " + String(p.stumm) + (/[.!?]$/.test(p.stumm) ? "" : "."));   // PLAN_BLEIBT_V1
    if (typeof p.hinweis === "string" && p.hinweis) L.push(p.hinweis);
    if (g && typeof g.hinweis === "string" && g.hinweis) {
      const um = isoMs(g.stand), min = Math.round((Date.now() - um) / 60000);
      L.push(g.hinweis + (isFinite(um) ? " (Stand " + zeitText(um) + (min < 1 ? "" : min < 120 ? ", vor " + min + " min" : ", vor " + Math.round(min / 60) + " h") + ")" : ""));
    }
    return L.join(" ");
  }

  // ZEITSTRAHL_KLAR_V1: unter dem Bild steht nur noch, was nicht stimmt, und was die Klammern am Strom-Plan heissen (SICHER_KLAMMER_V1) -- Farben und Muster erklaeren sich links an der Zeile und im Band selbst
  _legendeZeichnen() {
    const h = this._halten();
    const t = h && h.status && h.status.indexOf("OK") !== 0 ? "Akku-Protokoll: " + h.status.split(":")[0] : "";   // Fehlerkanal des Protokolls
    const s = this._sicherLegende(), neu = t + (t && s ? " \u00b7 " : "") + s;
    if (this._elLegende.textContent !== neu) this._elLegende.textContent = neu;
  }

  // ---- ANSCHLUSS_V1: Ladestand, Puffer und Warmwasser im Plan beginnen dort, wo die Messung steht ----
  // Der Plan rechnet mit eigenen Startwerten (gemessen 22.12.: Puffer 28 kWh, Plan 14 kWh; nachts umgekehrt 57 zu 96). An der Jetzt-Linie sprang die
  // Kurve, obwohl nichts passiert. Hier wird die Plan-Kurve stueckweise linear auf die Messung gezogen: Planstart -> Messwert, leer bleibt leer, voll
  // bleibt voll, steigen bleibt steigen. reihen() liefert weiter die Zahlen des Plans.
  _juengster(r) {
    for (let k = r.live.length - 1; k >= 0; k--) if (isFinite(r.live[k][1])) return r.live[k][1];
    if (r.mess) for (let i = r.mess.length - 1; i >= Math.max(0, r.mess.length - 9); i--) if (isFinite(r.mess[i])) return r.mess[i];
    return NaN;
  }
  _anschliessen() {
    for (const r of this._reihen) {
      if (!r.plan || !r.plan.roh) continue;
      r.plan.punkte = r.plan.roh;
      r.plan.start = NaN;
      if (ANSCHLUSS.indexOf(r.def.name) < 0 || r.plan.eigen || !r.terme) continue;
      const m0 = this._juengster(r), v = r.plan.roh.map((p) => p[1]).filter((x) => isFinite(x));
      let p0 = NaN;
      for (const p of r.plan.roh) if (isFinite(p[1]) && (!isFinite(p0) || p[0] <= this._jetzt)) p0 = p[1];
      if (!isFinite(m0) || !isFinite(p0)) continue;
      r.plan.start = m0;
      if (Math.abs(m0 - p0) < 1e-9) continue;
      const grad = r.def.name === "warmwasser" || (r.def.name === "puffer" && !r.pzt);
      const lo = grad ? Math.min(20, m0, p0) : 0;
      const hi = r.def.name === "akku" ? 100 : Math.max(r.pzt && this._pVoll > 0 ? this._pVoll : -Infinity, ...v, m0);
      const f = (x) => {
        if (!isFinite(x)) return x;
        if (x <= p0) return p0 - lo > 1e-6 ? lo + (x - lo) * (m0 - lo) / (p0 - lo) : m0;
        return hi - p0 > 1e-6 ? m0 + (x - p0) * (hi - m0) / (hi - p0) : m0;
      };
      r.plan.punkte = r.plan.roh.map((p) => [p[0], f(p[1])]);
    }
  }

  // ---- ZUSTAND_BAND_V1: was ein Speicher gerade tut, je Viertel, an seiner eigenen Zeile ----
  _name(n) { return this._reihen.find((r) => r.def.name === n) || null; }
  // Mittel einer Reihe im Viertel ab a: gemessen aus den Slots, sonst Plan
  _imViertel(r, a, plan) {
    if (!r) return NaN;
    if (!plan) {
      let s = 0, n = 0;
      if (r.mess) for (let i = Math.max(0, Math.round((a - this._T0) / SLOT)); i < r.mess.length && this._T0 + i * SLOT < a + VIERTEL; i++) if (isFinite(r.mess[i])) { s += r.mess[i]; n++; }
      return n ? s / n : NaN;
    }
    if (!r.plan) return NaN;
    for (const p of r.plan.punkte) if (p[0] <= a && a - p[0] < 2 * VIERTEL) { if (p[0] + VIERTEL > a) return p[1]; } else if (p[0] > a) break;
    return NaN;
  }
  _viertel(g, f, min) {   // -> Abschnitte [{a, b, k, plan, ...}] geglaettet; Messung und Plan getrennt (die Jetzt-Linie bleibt eine Grenze)
    const mess = [], pl = [];
    for (let t = Math.floor(g.T0 / VIERTEL) * VIERTEL; t < g.T1; t += VIERTEL) {
      const plan = t + VIERTEL / 2 > this._jetzt, z = f(t, plan);
      (plan ? pl : mess).push({ a: t, b: t + VIERTEL, k: z || "", plan: plan });
    }
    const out = glaetten(mess, min).concat(glaetten(pl, min));
    for (const s of out) { if (s.plan) s.a = Math.max(s.a, this._jetzt); else s.b = Math.min(s.b, this._jetzt); }
    if (pl.length && mess.length && out.length) for (let i = 1; i < out.length; i++) if (out[i].plan && !out[i - 1].plan) { out[i - 1].b = this._jetzt; out[i].a = this._jetzt; }
    return out.filter((s) => s.k && s.b > s.a);
  }
  _steigung(r, a) {   // Aenderung je Stunde rund um das Viertel (Messung und angeschlossener Plan sind EINE Kurve), in der Einheit der Anzeige
    const w = (t) => { const p = t + VIERTEL / 2 > this._jetzt; return this._anzeigeWert(r, this._imViertel(r, t, p)); };
    let v0 = w(a - VIERTEL), v1 = w(a + VIERTEL), h = 0.5;
    if (!isFinite(v0)) { v0 = w(a); h -= 0.25; }
    if (!isFinite(v1)) { v1 = w(a); h -= 0.25; }
    return h > 0 && isFinite(v0) && isFinite(v1) ? (v1 - v0) / h : NaN;
  }
  _zustaende(g) {
    this._zst = {};
    const ak = this._name("akku");
    if (ak) {
      const le = this._name("_hausakku"), pv = this._name("pv"), nl = this._name("netzladen"), halt = {};
      for (const h of this.haltViertel()) if (!(h.w > 0)) halt[Math.floor(h.a / VIERTEL)] = h;   // w > 0: nur begrenzt, er gibt weiter ab
      const alle = this._werteVon(ak, false), tief = alle.length ? Math.min(...alle) : NaN;
      this._akkuTief = tief;
      this._zst.akku = this._viertel(g, (t, plan) => {
        const soc = this._imViertel(ak, t, plan);
        let p = this._imViertel(le, t, plan);
        const n = this._imViertel(nl, t, plan);
        if (!isFinite(p)) { if (!isFinite(soc)) return ""; const s = this._steigung(ak, t); p = !isFinite(s) ? 0 : s > 1.5 ? -1 : s < -1.5 ? 1 : 0; }   // ohne Leistung: aus dem Ladestand
        return this._akkuWort(p, n, !!halt[Math.floor(t / VIERTEL)], soc, this._imViertel(pv, t, plan));
      }, VIERTEL);
    }
    const quelle = (t, plan) => {
      const an = (n, ab) => { const v = this._imViertel(this._name(n), t, plan); return isFinite(v) && v > ab; };
      return an("holz", 0.3) ? (plan && this._holzBitte(t) ? "holzplan" : "holz") : an("wp_laeuft", 0.3) || an("wp", 0.3) ? "wp" : an("heizstab", 0.3) ? "heizstab" : an("solar", 0.3) ? "solar" : "";
    };
    const pu = this._name("puffer");
    if (pu && !(pu.plan && pu.plan.eigen && !pu.mess)) this._zst.puffer = this._viertel(g, (t, plan) => {
      if (plan && pu.plan && pu.plan.eigen) return "";
      const s = this._steigung(pu, t);
      return !isFinite(s) ? "" : s > 0.8 ? quelle(t, plan) || "warm" : s < -0.8 ? "ab" : "ruht";
    }, 3 * VIERTEL);
    const ww = this._name("warmwasser");
    if (ww) this._zst.warmwasser = this._viertel(g, (t, plan) => {
      const steigt = (a) => this._imViertel(ww, a, true) > this._imViertel(ww, a - VIERTEL, true) + 0.05;   // die Steigung sieht schon das naechste Viertel: das vor dem Feuer hiesse sonst "wird warm" ohne Quelle
      const s = this._steigung(ww, t), q = plan && s >= -1.5 ? this._wwQuelle(t) : "";
      return !isFinite(s) ? "" : q ? q : s > 1.5 && !(plan && this._wwQuelle(t) === null && !steigt(t)) ? "warm" : s < -4 ? "zapf" : "haelt";
    }, 0);
  }
  _wwQuelle(t) {   // WW_QUELLE_V1: "" = nicht bekannt (dann bleibt "wird warm"), null = in diesem Viertel heizt nichts
    const f = this._planOk() ? this._plan.ww_quelle : null, i = f ? Math.floor((t + VIERTEL / 2 - f.ab * 1000) / VIERTEL) : -1;
    return f && f.fassung === WW_QUELLE_FASSUNG && f.schritt === 900 && typeof f.viertel === "string" && i >= 0 && i < f.viertel.length ? WW_QUELLE[f.viertel[i]] || null : "";
  }
  // Holz im Plan ist eine Bitte an einen Menschen, kein Ereignis: der naechste geplante Abbrand als Satz am Puffer ("" = keiner oder es brennt schon)
  // HOLZ_BRENNT_V1: in der Reihe steckt auch das Feuer, das gerade noch brennt; gebeten wird nur, wo der Plan Holz verlangt
  _holzBitte(t) {
    const L = (this._plan && this._plan.geplant && this._plan.geplant.liste) || [], e = Array.isArray(L) ? L.find((x) => x && x.platz === "holzkessel" && Array.isArray(x.fenster)) : null;
    return !e || !e.fenster.some((f) => f[2] === "laeuft" && t >= f[0] * 1000 && t < f[1] * 1000);
  }
  _anheizen() {
    const h = this._name("holz");
    if (!h || !h.plan || this._juengster(h) > 0) return "";
    const p = h.plan.punkte.filter((q) => q[0] + VIERTEL > this._jetzt), i = p.findIndex((q) => q[1] > 0 && this._holzBitte(q[0]));
    if (i < 0) return "";
    let j = i;
    while (j < p.length && p[j][1] > 0) j++;
    const uhr = (t) => uhrVoll(t) + " Uhr", gl = (this._plan && this._plan.geplant && this._plan.geplant.liste) || [];
    const zwei = Array.isArray(gl) && gl.some((x) => x && x.fuellungen === 2);   // HOLZ_ZWEI_V1: der Plan bittet um zwei nacheinander; am Handy steht es in der Zeile "Holz" und auf der Kachel
    const ab = p[i][0], bis = j < p.length ? " bis " + uhr(p[j][0]) : "";
    if (ab <= this._jetzt + VIERTEL) return "Holz anheizen|" + (zwei ? ", zwei F\u00fcllungen" : bis);
    const tag = this._tagName(ab + 1800000, this._jetzt), heute = this._tagName(ab, this._jetzt) === "heute";
    const wann = heute ? "ab " + (new Date(ab).getMinutes() ? hm(ab) : uhr(ab)) : tag + " " + uhr(ab);   // HOLZ_UHR_V1: heute auf das Viertel genau wie in der Zeile "Holz" darunter
    // ANHEIZEN_WANN_V1: am Handy heisst "Holz anheizen" jetzt; spaeter steht die Zeit statt "anheizen" da, hinter dem Bildrand nichts
    if (this._schmal) return ab < this._geo.T1 ? "Holz " + wann + "|" : "";
    return (zwei ? "2 F\u00fcllungen Holz| " : "Holz anheizen| ") + wann;
  }
  // EINE Regel fuer Band und Wort: laden schlaegt gesperrt (eine Sperre haelt nur das Entladen an)
  _akkuWort(p, n, halt, soc, pv) {
    if (p <= -ZUSTAND_KW) return isFinite(n) ? (n >= -p / 2 ? "netz" : "sonne") : pv >= ZUSTAND_KW ? "sonne" : "laedt";   // woher unbekannt: nur "laedt"
    if (halt) return "gesperrt";
    if (p >= ZUSTAND_KW) return "haus";
    if (soc >= 98) return "voll";
    if (soc <= 15 && soc <= this._akkuTief + 1) return "leer";
    return "ruht";
  }
  _bandZeichnen(name, y0, h) {
    const l = this._zst[name];
    if (!l) return "";
    let s = "";
    for (const q of l) {
      const xa = this._x(q.a), xb = this._x(q.b), z = ZUSTAND[q.k], b = xb - xa;
      if (b < 0.5) continue;
      const luft = b > 4 ? 0.75 : 0;   // schmale Fuge zwischen den Abschnitten
      s += '<rect class="zb" data-zustand="' + q.k + (q.plan ? '" data-plan="1' : "") + '" x="' + (xa + luft).toFixed(1) + '" y="' + y0.toFixed(1) + '" width="' + (b - 2 * luft).toFixed(1) + '" height="' + h +
        '" rx="2" fill="' + (z.muster ? "url(#zsP)" : z.f) + '" fill-opacity="' + (z.muster ? (q.plan ? 0.6 : 1) : z.leise ? (q.plan ? 0.2 : 0.35) : (q.plan ? 0.3 : 0.6)) + '"' +
        (q.plan && !z.leise && b > 10 ? ' stroke="' + (z.muster ? "#5f6b78" : z.f) + '" stroke-width="1" stroke-dasharray="3 2"' : "") + "/>";
      const grundlos = q.k === "gesperrt" && q.a <= this._jetzt && this._jetzt <= q.b && this._gemeinsamArt("hausakku", "spaeter_teurer") !== "spaeter_teurer";   // GEMEINSAM_TEXT_V1: leer oder Reserve ist kein Aufsparen
      const wort = (grundlos ? z.w.slice(1) : z.w).find((w) => w && w.length * 5.9 + 8 <= b) || (b >= 10 && z.pf) || "";
      if (wort) {
        const xm = ((xa + xb) / 2).toFixed(1), yt = (y0 + h / 2 + 4).toFixed(1);
        if (z.muster) s += '<rect x="' + ((xa + xb) / 2 - wort.length * 3 - 4).toFixed(1) + '" y="' + (y0 + 1).toFixed(1) + '" width="' + (wort.length * 6 + 8).toFixed(1) + '" height="' + (h - 2) + '" rx="2" class="wl" fill="var(--card-background-color, #fff)" fill-opacity=".85"/>';
        s += '<text class="tw" text-anchor="middle" x="' + xm + '" y="' + yt + '">' + esc(wort) + "</text>";
      }
    }
    return '<g class="zustand" data-band="' + name + '" pointer-events="none">' + s + "</g>";
  }
  // die Klammern je Viertel aus der Plan-Datei (Spur Strom; ob jemand Holz anheizt, plant keine App, darum steht ueberall Strom dabei), nur in bekannter Form und nur zu einem Plan, der gilt; sonst null.
  // lernt > 0: so viele Tage vergleicht die App noch ihre eigenen Plaene, bis dahin steht nur das da
  _sicher() {
    const s = this._planOk() && !this._tag && !(Date.now() - isoMs(this._plan.um) > PLAN_ALT_MS) ? this._plan.sicher : null, k = s && s.klammer;
    if (!k || s.fassung !== SICHER_FASSUNG || !isFinite(s.ab) || s.schritt !== 900 || typeof k.z !== "string" || !/^[012]+$/.test(k.z)) return null;
    return { ab: s.ab * 1000, st: Array.from(k.z, Number), lernt: Number.isInteger(k.lernt) && k.lernt > 0 ? k.lernt : 0, traf: (Array.isArray(k.traf) ? k.traf : []).map((x) => (Number.isInteger(x) && x >= 0 && x <= 100 ? x : null)) };
  }
  // Stufe zur Zeit t (ms); undefined = nicht bekannt
  _sicherStufe(t) {
    const s = this._sicher();
    return s && !s.lernt ? s.st[Math.floor((t - s.ab) / VIERTEL)] : undefined;
  }
  // die Klammern unter den Uhrzeiten
  _sicherStreifen(g) {
    const s = this._sicher();
    if (!s || !g.sicher) return "";
    const y = g.sicher.y0, xj = this._x(this._jetzt), ende = g.W - g.R, o = ["", "", ""];
    for (let i = 0; i < s.st.length;) {
      let j = i + 1;
      while (j < s.st.length && s.st[j] === s.st[i]) j++;
      const a = Math.max(xj, this._x(s.ab + i * VIERTEL)), b = Math.min(ende, this._x(s.ab + j * VIERTEL)), k = s.st[i];
      if (k && b - a >= 0.5) {
        o[k] += '<path class="s' + k + '" d="M' + a.toFixed(1) + "," + (y + SICHER_H).toFixed(1) + "v-5H" + b.toFixed(1) + 'v5"/>';
        const w = SICHER_IM_BILD[k].find((x) => x.length * 5.8 + 6 <= b - a);
        if (w) o[k] += '<text class="w' + k + '" text-anchor="middle" x="' + ((a + b) / 2).toFixed(1) + '" y="' + (y + 7).toFixed(1) + '">' + w + "</text>";
      }
      i = j;
    }
    return '<g class="si" data-rolle="sicher"><text class="nm" text-anchor="end" x="' + (xj - 6).toFixed(1) + '" y="' + (y + SICHER_H / 2 + 4).toFixed(1) + '">Strom-Plan</text>' + o[1] + o[2] + "</g>";
  }
  // unter dem Bild: was die Klammern heissen. Die Prozente sind die Treffer dieses Hauses (Plan von frueher gegen den Plan, als es so weit war)
  _sicherLegende() {
    const s = this._sicher();
    if (!s) return "";
    if (s.lernt) return "Wie sicher der Strom-Plan ist, steht hier in etwa " + (s.lernt === 1 ? "einem Tag" : s.lernt + " Tagen") + ": Die App vergleicht noch ihre eigenen Pl\u00e4ne.";
    const bis = this._geo ? this._geo.T1 : Infinity, da = (k) => s.st.some((x, i) => x === k && s.ab + (i + 1) * VIERTEL > this._jetzt && s.ab + i * VIERTEL < bis), proz = (x, t) => (x === null || x === undefined ? "" : " (" + t + x + " %)");
    if (!da(2) && !da(1)) return "Strom-Plan: in diesem Zeitraum noch offen.";
    return "Strom-Plan: " + (da(2) ? "\u2713 sicher" + proz(s.traf[0], "blieb bisher so: ") + ", " : "") + (da(1) ? "gestrichelt voraussichtlich" + proz(s.traf[1], da(2) ? "" : "blieb bisher so: ") + ", " : "") + "ohne Klammer noch offen.";
  }
  // "Strom sicher bis 21 Uhr" oder "Strom sicher erst ab 15 Uhr": was im naechsten Viertel gilt und wann es sich im Streifen aendert
  _sicherSatz() {
    const s = this._sicher(), i0 = s ? Math.max(0, Math.floor((this._jetzt - s.ab) / VIERTEL) + 1) : 0;
    if (!s || s.lernt || s.st.length < i0 + 8) return "";
    const fest = s.st[i0] === 2;
    let i = i0;
    while (i < s.st.length && (s.st[i] === 2) === fest) i++;
    if (i >= s.st.length) return fest ? "Strom sicher" : "Strom noch nicht sicher";
    const e = s.ab + i * VIERTEL, d = new Date(e), tag = this._tagName(e, this._jetzt);
    return (fest ? "Strom sicher bis " : "Strom sicher erst ab ") + (tag === "heute" ? "" : tag + " ") + (d.getMinutes() ? hm(e) : d.getHours()) + " Uhr";
  }
  // Flaeche unter der Kurve in der Farbe des Zustands (Akku): man sieht am Fuellstand selbst, was er tut
  _unterKurve(name, sp) {
    const l = this._zst[name], r = this._name(name);
    if (!l || !r) return "";
    const pk = this._kurve(r);
    let s = "";
    for (const q of l) {
      const z = ZUSTAND[q.k];
      const bei = (t) => { for (let i = 1; i < pk.length; i++) if (pk[i][0] >= t) { const a = pk[i - 1], b = pk[i]; return b[0] > a[0] && t >= a[0] ? a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) : b[1]; } return pk.length ? pk[pk.length - 1][1] : NaN; };
      const p = [[q.a, bei(q.a)]].concat(pk.filter((x) => x[0] > q.a && x[0] < q.b), [[q.b, bei(q.b)]]).filter((x) => isFinite(x[1]));
      if (p.length < 2) continue;
      const y0 = sp.y1.toFixed(1);
      s += '<path class="uk" data-zustand="' + q.k + '" fill="' + (z.muster ? "url(#zsP)" : z.f) + '" fill-opacity="' + (z.muster ? (q.plan ? 0.4 : 0.75) : z.leise ? (q.plan ? 0.15 : 0.25) : (q.plan ? 0.16 : 0.32)) + '" d="M' + this._x(p[0][0]).toFixed(1) + "," + y0 +
        p.map((x) => "L" + this._x(x[0]).toFixed(1) + "," + sp.y(x[1]).toFixed(1)).join("") + "L" + this._x(p[p.length - 1][0]).toFixed(1) + "," + y0 + 'Z"/>';
    }
    return '<g class="fuellung" pointer-events="none">' + s + "</g>";
  }
  _kurve(r) {   // [[t, Anzeigewert]] Messung und angeschlossener Plan als EINE Folge
    const p = [];
    if (r.mess) for (let i = 0; i < r.mess.length; i++) { const v = this._anzeigeWert(r, r.mess[i]); if (isFinite(v)) p.push([this._T0 + (i + 0.5) * SLOT, v]); }
    if (r.plan && !r.plan.eigen) for (const q of r.plan.punkte) { const v = this._anzeigeWert(r, q[1]); if (isFinite(v) && q[0] + VIERTEL / 2 > this._jetzt) p.push([q[0] + VIERTEL / 2, v]); }
    return p;
  }

  _bildZeichnen(schmal) {
    const W = Math.max(220, Math.round(this.clientWidth || (schmal ? 380 : 1000)) - 26);
    this._breite = Math.round(this.clientWidth || 0);
    const baender = this._mitBaendern();   // die Geraetebaender (baender.js) zeichnen ihre Zeilen selbst; ohne Stand von der App bleiben die Balken
    this._baenderDa = baender;
    const L = schmal ? RAND_SCHMAL : RAND, R = baender && !schmal ? 26 : 8;   // links Name, Wert und Zustand jeder Zeile (am Handy ueber der Spur), daneben die Achsenzahlen
    const jetzt = this._jetzt;
    const g = { W: W, L: L, R: R, T0: this._tag ? this._tag.T0 : jetzt - (schmal ? VOR_SCHMAL_MS : VOR_MS), T1: this._tag ? this._tag.T1 : jetzt + (schmal ? NACH_SCHMAL_MS : NACH_MS), spuren: {}, schmal: schmal };
    this._geo = g;
    this._anschliessen();
    this._zustaende(g);
    const alle = this._reihen.filter((r) => r.def.spur && r.def.spur !== "intern" && !(baender && r.def.spur === "band"));
    const sicht = alle.filter((r) => r.def.spur !== "strom" || !this._istAus(r.def.name));   // LEGENDE_SCHALTET_V1: die Skala folgt dem, was zu sehen ist
    const hatSpur = (s) => alle.some((r) => r.def.spur === s);
    const extras = sicht.filter((r) => r.def.spur === "extra");
    const zeilen = ZEILEN.filter((z) => sicht.some((r) => r.def.spur === "band" && r.def.zeile === z[0]));
    const KOPF = 44, NAME = schmal ? 28 : 0, BAND = schmal ? 15 : 16;   // NAME: am Handy die Zeile mit Name, Wert und Zustand ueber der Spur
    let y = KOPF;
    if ((this._sicher() || { lernt: 1 }).lernt === 0) { g.sicher = { y0: y, y1: y + SICHER_H }; y += SICHER_H + (schmal ? 6 : 4); }   // SICHER_STREIFEN_V1: direkt unter den Uhrzeiten
    const spur = (name, h, lu, kopfH) => { y += lu; const k0 = y; y += kopfH === undefined ? NAME : kopfH; g.spuren[name] = { k0: k0, y0: y, y1: y + h }; y += h; };
    if (hatSpur("preis")) spur("preis", schmal ? 34 : 38, 4);
    // NETZ_UNTEN_V1 + STROM_STAPEL_V1: EINE Skala fuer die ganze Strom-Spur (Pixel je kW oben = unten). Oben die Summe des Stapels und die PV,
    // unten der groesste Bezug (hoechstens 45 % der Spur; reicht das nicht, wird die ganze Spur gemeinsam gestaucht).
    const oben = schmal ? 125 : 165;
    // die Skala folgt nur dem, was im Fenster zu sehen ist: am Handy (24 h) staucht ein Netzladen in 30 h sonst das ganze Bild
    const imBild = (r) => this._segMess(r).concat(this._segPlan(r)).filter((q) => q[1] > g.T0 && q[0] < g.T1).map((q) => this._anzeigeWert(r, q[2])).concat(r.live.map((l) => this._anzeigeWert(r, l[1]))).filter((w) => isFinite(w));
    let vmax = 1, bmax = 0, unterH = 0, kpx = 0, obenH = oben;
    this._stapel = this._stapelSeg(this._lagen());
    if (hatSpur("strom")) {
      for (const q of this._stapel) { let s = 0; for (const v of q.v) if (isFinite(v)) s += v; if (q.b > g.T0 && q.a < g.T1 && s > vmax) vmax = s; }
      for (const r of sicht) if (r.def.spur === "strom" && !r.def.unten && !r.def.stapel) for (const w of imBild(r)) if (w > vmax) vmax = w;
      if (LIVE_SPITZE && this._spitze) vmax = Math.max(vmax, this._spitze.oben);   // LIVE_SPITZE_V1: die Skala waechst nur bis zum naechsten Abruf
      vmax *= 1.08;
      kpx = oben / vmax;
      const nz = sicht.filter((r) => r.def.spur === "strom" && r.def.unten);
      if (nz.length) {
        for (const r of nz) for (const w of imBild(r)) if (w > bmax) bmax = w;
        if (LIVE_SPITZE && this._spitze) bmax = Math.max(bmax, this._spitze.unten);
        bmax *= 1.08;
        const umax = oben * 0.45 / 0.55;
        if (bmax * kpx > umax) kpx = umax / bmax;   // gemeinsam stauchen, nie nur unten
        unterH = Math.max(schmal ? 16 : 20, bmax * kpx);
      }
      obenH = Math.max(schmal ? 56 : 72, Math.min(oben, vmax * kpx));   // gestaucht: oben nur so hoch, wie die Daten auf dieser Skala brauchen
      g.eintraege = this._stromEintraege(alle, g);
      const nE = g.eintraege.length;
      g.teile = g.eintraege.filter((n) => VERBRAUCH.indexOf(n) >= 0 || lpFarbe(n)).length;   // erst wer verbraucht, dann woher der Strom kommt
      spur("strom", obenH + unterH, 16, schmal ? 22 + (Math.ceil(g.teile / 2) + Math.ceil((nE - g.teile) / 2)) * 24 + 28 : 0);
      if (!schmal) y = Math.max(y, g.spuren.strom.k0 + 22 + nE * 17 + 18);   // die Werteliste links braucht ihren Platz
    }
    const mitBand = (n) => { if (this._zst[n] && this._zst[n].length) { g.spuren[n === "warmwasser" ? "x_warmwasser" : n].band = y + 3; y += 3 + BAND; } };
    if (hatSpur("akku")) { spur("akku", schmal ? 56 : 66, 18); mitBand("akku"); }
    if (hatSpur("puffer")) { spur("puffer", schmal ? 48 : 54, 18); mitBand("puffer"); }
    for (const r of extras) { const n = "x_" + r.def.name; spur(n, schmal ? 36 : 40, 18); g.spuren[n].eine = r; if (r.def.name === "warmwasser") mitBand("warmwasser"); }
    const zH = schmal ? 28 : 19;
    if (zeilen.length) spur("band", zeilen.length * zH, 14, 0);
    const unten = y + 4;
    g.unten = unten;
    const H = unten + 18;
    g.H = H;
    let svg = "", nullLinie = "";
    const lin = (lo, hi, y0, y1) => { const sp = hi - lo || 1; return (v) => y1 - (Math.max(lo, Math.min(hi, v)) - lo) / sp * (y1 - y0); };
    const sammeln = (filter, eigen) => { const v = []; for (const r of sicht) if (filter(r)) for (const w of this._werteVon(r, eigen)) v.push(w); return v; };
    const achse = [];
    const text = (x, yy, t, kl, anker, rolle) => achse.push('<text x="' + (+x).toFixed(1) + '" y="' + (+yy).toFixed(1) + '" class="' + (kl || "t") + '"' +
      (anker ? ' text-anchor="' + anker + '"' : "") + (rolle ? ' data-rolle="' + rolle + '"' : "") + ">" + esc(t) + "</text>");
    let gitter = "", strich = "";
    const hlinie = (yy) => { gitter += "M" + L + "," + yy.toFixed(1) + "H" + (W - R); };
    if (g.spuren.strom) {
      const sp = g.spuren.strom;
      const z0 = sp.y1 - unterH;
      sp.z0 = z0; sp.kpx = kpx;
      const vo = obenH / kpx;
      sp.vo = vo; sp.vu = 0;   // LIVE_SPITZE_V1
      sp.y = lin(0, vo, sp.y0, z0);
      const st = schritt3(vo);
      let letzte = 0;
      for (let k = st; k < vo * 0.97; k += st) letzte = k;
      for (let k = st; k < vo * 0.97; k += st) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, zahlText(k, k % 1 ? 1 : 0) + (k === letzte && !schmal ? " kW" : ""), "t", "end", "achse-strom"); }
      text(L - 5, z0 + 4, "0", "t", "end", "achse-strom");
      if (unterH) {   // Bezug nach unten auf DERSELBEN Skala; die Marken ohne Minus (die Liste links sagt "aus dem Netz")
        const vu = unterH / kpx;
        sp.vu = vu;
        sp.yUnten = (v) => z0 + Math.max(0, Math.min(vu, v)) * kpx;
        const su = schritt3(vu);
        if (su * kpx >= 14) for (let k = su; k <= vu + 1e-9; k += su) { hlinie(sp.yUnten(k)); text(L - 5, sp.yUnten(k) + 4, zahlText(k, k % 1 ? 1 : 0), "t", "end", "achse-netz"); }
      }
      hlinie(sp.y1);
      nullLinie = '<line class="null" x1="' + L + '" x2="' + (W - R) + '" y1="' + z0.toFixed(1) + '" y2="' + z0.toFixed(1) + '"/>';
      const ev = sammeln((r) => r.def.spur === "strom", true);
      if (ev.length) sp.yPlan = lin(Math.min(0, ...ev), Math.max(...ev) || 1, sp.y0, z0);
    }
    const vollLeer = (sp, hi) => {
      hlinie(sp.y(0)); hlinie(sp.y(50));
      strich += "M" + L + "," + sp.y(100).toFixed(1) + "H" + (W - R);
      text(L - 5, sp.y(100) + 4, "voll", "t", "end", "achse-voll");
      text(L - 5, sp.y(0) + 3, "leer", "t", "end", "achse-leer");
      if (hi > 100 && sp.y(100) - sp.y0 > 16) text(L - 5, sp.y0 + 9, hi + " %", "t", "end");
    };
    if (g.spuren.akku) {
      const sp = g.spuren.akku;
      sp.y = lin(0, 100, sp.y0, sp.y1);
      vollLeer(sp, 100);
      const ev = sammeln((r) => r.def.spur === "akku", true);
      if (ev.length) sp.yPlan = lin(Math.min(...ev), Math.max(...ev) + 1e-9, sp.y0, sp.y1);
    }
    const freieSkala = (name, filter, einheit) => {
      const sp = g.spuren[name];
      if (!sp) return;
      const v = sammeln(filter, false);
      let lo = v.length ? Math.min(...v) : 0, hi = v.length ? Math.max(...v) : 1;
      const pad = Math.max(0.5, (hi - lo) * 0.1);
      lo -= pad; hi += pad;
      sp.y = lin(lo, hi, sp.y0, sp.y1);
      hlinie(sp.y1);
      const rund = (x) => zahlText(x, hi - lo < 5 ? 1 : 0) + (einheit === "\u00b0C" ? "\u00b0" : "");
      text(L - 5, sp.y(hi - pad) + 4, rund(hi - pad), "t", "end");
      if (sp.y(lo + pad) - sp.y(hi - pad) > 12) text(L - 5, sp.y(lo + pad) + 4, rund(lo + pad), "t", "end");
      const ev = sammeln(filter, true);
      if (ev.length) {
        const er = sicht.find((r) => filter(r) && r.plan && r.plan.eigen);
        const a = Math.min(...ev), b = Math.max(...ev), p2 = Math.max(0.5, (b - a) * 0.1);
        const u = a >= 0 && er.plan.einheit === "kWh" ? Math.max(0, a - p2) : a - p2;   // eine Waermemenge ist nie negativ
        sp.yPlan = lin(u, b + p2, sp.y0, sp.y1);
        const ende = er.plan.punkte.filter((p) => p[0] < g.T1).slice(-24).map((p) => sp.yPlan(p[1])), mitte = (sp.y0 + sp.y1) / 2;
        const ty = !schmal ? sp.y0 - 5 : ende.length && Math.max(...ende) > mitte ? sp.y0 + 11 : sp.y1 - 5;   // am Handy steht oben schon "Holz anheizen": im Feld, wo die Linie nicht ist
        text(W - R - 4, ty, "Plan in " + (er.plan.einheit || "?") + ": " + zahlText(u, 0) + "\u2013" + zahlText(b + p2, 0), "t", "end");
      }
    };
    const pr = sicht.find((r) => r.def.spur === "puffer");
    if (g.spuren.puffer && pr && pr.pzt && this._pVoll > 0) {   // PUFFER_PROZENT_V1: 0 = leer, 100 = voll
      const sp = g.spuren.puffer;
      const v = sammeln((r) => r.def.spur === "puffer", false);
      const hi = Math.max(100, Math.ceil((v.length ? Math.max(...v) : 0) * 1.05 / 10) * 10);
      sp.y = lin(0, hi, sp.y0, sp.y1);
      vollLeer(sp, hi);
    } else freieSkala("puffer", (r) => r.def.spur === "puffer", pr && pr.einheit);
    for (const r of extras) freieSkala("x_" + r.def.name, (x) => x === r, r.einheit);
    g.zeilen = [];
    if (g.spuren.band) {
      const sp = g.spuren.band;
      sp.y = () => sp.y0;
      zeilen.forEach((z, k) => {
        const yy = sp.y0 + k * zH;
        for (const r of sicht) if (r.def.spur === "band" && r.def.zeile === z[0]) r.band = schmal ? [yy + 15, yy + 26] : [yy + 3, yy + 16];
        if (k && !schmal) gitter += "M" + L + "," + yy.toFixed(1) + "H" + (W - R);
        g.zeilen.push({ z: z[0], titel: z[1], y: yy });
      });
    }
    // Zeitraster: Stunden (6 h) und Mitternacht; oben Tage und Stunden, unten noch einmal die Stunden
    let tage = "", senk = "", ersterTag = NaN;
    const belegt = [], std = [];   // Tagesnamen gehen vor Stunden
    for (let t = Math.ceil(g.T0 / 3600000) * 3600000; t <= g.T1; t += 3600000) {
      const d = new Date(t);
      if (d.getMinutes() !== 0) continue;
      const x = this._x(t), xx = x.toFixed(1);
      if (d.getHours() === 0) {
        tage += "M" + xx + ",26V" + (unten + 2);
        if (isNaN(ersterTag)) ersterTag = x;
        if (x < W - R - 42) { const n = this._tagName(t, jetzt); text(x + 4, 38, n, "tl", null, "tag"); belegt.push([x, x + 8 + n.length * 7]); }
      } else if (d.getHours() % 6 === 0) {
        senk += "M" + xx + "," + (g.sicher ? g.sicher.y1 + 2 : KOPF) + "V" + unten;
        if (x > L + 8 && x < W - R - 8) { std.push([x, "" + d.getHours()]); text(x, unten + 13, "" + d.getHours(), "t", "middle", "stunde"); }
      }
    }
    if (ersterTag > L + 60) { const n = this._tagName(g.T0, jetzt); text(L + 2, 38, n, "tl", null, "tag"); belegt.push([L, L + 6 + n.length * 7]); }
    const xj = this._x(jetzt);
    for (const q of std) if (Math.abs(q[0] - xj) > 9 && !belegt.some((b) => q[0] > b[0] - 8 && q[0] < b[1] + 8)) text(q[0], 38, q[1], "t", "middle", "stunde");
    // HANDY_KLAR_V1: am Handy stehen Name, Werte und Liste UEBER der Spur -- alles Senkrechte (Gitter, Tag, jetzt, Ablese-Linie, Vorschau-Grund) nur in Kopf und Spuren
    const bahn = schmal ? [[19, g.sicher ? g.sicher.y1 + 2 : KOPF]].concat(Object.keys(g.spuren).map((n) => { const s = g.spuren[n]; return [s.y0 - 2, (s.band ? s.band + BAND : s.y1) + 2]; })) : [[0, H]];
    if (g.spuren.band && schmal) { bahn.pop(); for (const z of g.zeilen) bahn.push([z.y + 15, z.y + 26]); }
    const nurBahn = (s) => '<g clip-path="url(#zsB)">' + s + "</g>";
    svg += '<defs><clipPath id="zsB">' + bahn.map((b) => '<rect x="0" y="' + b[0].toFixed(1) + '" width="' + W + '" height="' + (b[1] - b[0]).toFixed(1) + '"/>').join("") + "</clipPath>" +
      '<pattern id="zsN" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fde0d3"/><rect width="2.4" height="6" fill="' + FARBE.netz + '"/></pattern>' +
      '<pattern id="zsP" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2" height="6" fill="#5f6b78" opacity=".75"/></pattern>' +
      '<pattern id="zsE" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/><circle cx="2.5" cy="2.5" r="1.3" fill="' + FARBE.einspeisung + '"/></pattern></defs>';
    svg += nurBahn('<rect class="zukunft" x="' + xj.toFixed(1) + '" y="26" width="' + (W - R - xj).toFixed(1) + '" height="' + (unten - 24) + '"/>');
    svg += this._preisFarbe(g, text);   // PREIS_FARBE_V1
    svg += '<path class="gitter" d="' + gitter + '"/>' + nurBahn('<path class="gitter" d="' + senk + '"/><path class="tag" d="' + tage + '"/>');
    if (strich) svg += '<path class="voll" d="' + strich + '" stroke="var(--secondary-text-color, #66727f)" stroke-opacity=".5" stroke-dasharray="2 3" fill="none"/>';
    if (g.spuren.akku) svg += this._unterKurve("akku", g.spuren.akku);
    // Reihen: je Reihe EIN Pfad fuer Messung (und beim Stapel auch Plan), Linien mit eigenem gestrichelten Plan-Pfad
    const pfad = (r, attr, d) => '<path data-reihe="' + esc(r.def.name) + '"' + (r.haupt ? ' data-haupt="' + esc(r.haupt) + '"' : "") + " " + attr + ' d="' + (d === undefined ? this._d(r) : d) + '"/>';
    const pvR = sicht.find((r) => r.def.name === "pv"), exR = sicht.find((r) => r.def.name === "einspeisung");
    if (g.spuren.strom) {
      if (pvR) svg += '<path class="pvf" pointer-events="none" fill="' + FARBE.pv + '" fill-opacity=".38" stroke="none" d="' + this._d(pvR) + '"/>';
      if (exR) svg += pfad(exR, 'class="r ex" fill="url(#zsE)" stroke="' + FARBE.einspeisung + '" stroke-width=".8"');
      for (const r of this._lagen()) svg += pfad(r, 'class="r stapel" fill="' + FARBE[r.def.name] + '" fill-opacity=".85" stroke="var(--card-background-color, #fff)" stroke-opacity=".7" stroke-width=".5"');
      const nz = sicht.find((r) => r.def.name === "netz"), nl = sicht.find((r) => r.def.name === "netzladen");
      if (nz) svg += pfad(nz, 'class="r" fill="' + FARBE.netz + '" fill-opacity=".6" stroke="' + FARBE.netz + '" stroke-width="1"');
      if (nl) svg += pfad(nl, 'class="r netzladen" fill="url(#zsN)" stroke="' + FARBE.netz + '" stroke-width="1"');   // haengt unten an der Netz-Saeule
      if (pvR) svg += pfad(pvR, 'class="r pvl" fill="none" stroke="' + FARBE.pv_linie + '" stroke-width="2" stroke-linejoin="round"', this._d(pvR, true));
      svg += '<rect class="schleier" x="' + xj.toFixed(1) + '" y="' + (g.spuren.strom.y0 - 4).toFixed(1) + '" width="' + (W - R - xj).toFixed(1) + '" height="' + (g.spuren.strom.y1 - g.spuren.strom.y0 + 6).toFixed(1) + '"/>';
    }
    for (const r of sicht) {
      if (r.def.spur === "preis" || (r.def.spur === "strom" && (r.def.stapel || ["pv", "netz", "netzladen", "einspeisung", "vorhersage"].indexOf(r.def.name) >= 0))) continue;
      const f = FARBE[r.def.name] || lpFarbe(r.def.name) || FARBE.extra;
      if (r.def.art === "band") {
        const a = r.def.hell ? 'fill="none" stroke="' + f + '" stroke-width="1.4"' : 'fill="' + f + '" stroke="none"';   // darf laufen = Rahmen, laeuft = gefuellt
        svg += r.nurPlan ? pfad(r, 'class="r band plan" opacity=".45" ' + a) : pfad(r, 'class="r band" ' + a, this._d(r, false, "m")) + '<path class="r band plan" ' + a + ' opacity=".45" d="' + this._d(r, false, "p") + '"/>';
        continue;
      }
      const a = 'fill="none" stroke="' + f + '" stroke-width="2.2" stroke-linejoin="round"';
      svg += r.nurPlan ? pfad(r, 'class="r plan" stroke-dasharray="5 3" stroke-opacity=".8" ' + a) : pfad(r, 'class="r" ' + a, this._d(r, false, "m")) + '<path class="r plan" data-plan="' + esc(r.def.name) + '" ' + a + ' stroke-dasharray="5 3" stroke-opacity=".8" d="' + this._d(r, false, "p") + '"/>';
    }
    svg += this._vorPfad(g, sicht) + nullLinie;
    // die Linien fuer jetzt und Ablesen liegen unter den Woertern, nie darueber
    svg += nurBahn('<line class="jetzt"' + (this._tag ? ' style="display:none"' : "") + ' x1="' + xj.toFixed(1) + '" x2="' + xj.toFixed(1) + '" y1="19" y2="' + (unten + 2) + '"/><line class="mauslinie" x1="0" x2="0" y1="19" y2="' + (unten + 2) + '" style="display:none"/>');
    for (const n of ["akku", "puffer", "warmwasser"]) { const sp = g.spuren[n === "warmwasser" ? "x_warmwasser" : n]; if (sp && sp.band) svg += this._bandZeichnen(n, sp.band, BAND); }
    if (!this._planOk() && !this._tag) {
      const sp = g.spuren.strom || g.spuren.akku || { y0: 40, y1: 80 };
      const mitte = (xj + W - R) / 2, breite = W - R - xj - 12;
      const zeilen2 = this._umbrechen(this._planGrund(), Math.max(12, Math.floor(breite / 7.2)));
      let yy = (sp.y0 + sp.y1) / 2 - (zeilen2.length * 16) / 2;
      text(mitte, yy, "Plan", "tpb", "middle");
      for (const z of zeilen2) { yy += 16; text(mitte, yy, z, "tp", "middle"); }
    }
    // Kopfzeile ueber dem Bild: links Rueckschau (gemessen), rechts Vorschau (geplant)
    if (!this._tag) text(xj - 44, 14, schmal ? "R\u00fcckschau" : "R\u00fcckschau (gemessen)", "tz", "end", "kopf-gemessen");
    if (!this._tag) text(xj + 44, 14, schmal ? "Vorschau" : "Vorschau (geplant)", "tz", null, "kopf-plan");
    svg += this._sicherStreifen(g) + achse.join("");
    this._legendeZeichnen();   // SICHER_KLAMMER_V1: der Satz gehoert zu den Klammern, die gerade zu sehen sind
    if (!this._tag) svg += '<g class="jetztp" data-rolle="kopf-jetzt"><rect x="' + (xj - 37).toFixed(1) + '" y="1" width="74" height="18" rx="9"/><text x="' + xj.toFixed(1) + '" y="14" text-anchor="middle">jetzt ' + hm(jetzt) + "</text></g>";
    svg += '<g class="fahne" data-y="1" style="display:none"><rect x="-24" y="0" width="48" height="18" rx="9"/><text x="0" y="13" text-anchor="middle"></text></g>';
    this._elBild.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Zeitstrahl">' + svg + "</svg>";
    this._svg = this._elBild.firstChild;
    this._elJetzt = this._svg.querySelector("line.jetzt");
    this._elLinie = this._svg.querySelector("line.mauslinie");
    this._elKopf = Array.from(this._svg.querySelectorAll('[data-rolle^="kopf-"]'));
    this._elFahnen = Array.from(this._svg.querySelectorAll("g.fahne"));
    this._pvFlaeche = this._svg.querySelector("path.pvf");
    for (const r of this._reihen) r.pfad = null;
    for (const p of this._svg.querySelectorAll("path[data-reihe]")) {
      const r = this._reihen.find((x) => x.def.name === p.getAttribute("data-reihe"));
      if (r) r.pfad = p;
    }
    this._baenderSetzen(g, !!customElements.get(BAENDER));
  }
  // PV_RUECKBLICK_V1: gestrichelt durch die Mitte jeder Stunde; vor Sonnenaufgang und nach Sonnenuntergang nichts, eine fehlende Stunde unterbricht
  _vorPfad(g, sicht) {
    const sp = g.spuren.strom;
    if (!sp || !this._vor.size || !sicht.some((r) => r.def.name === "vorhersage")) return "";
    const v = (t) => this._vor.get(t);
    let d = "", vor = null;
    for (let t = stundeAb(g.T0); t < Math.min(g.T1, this._jetzt); t += 3600000) {
      const m = t + 1800000;
      if (v(t) === undefined || m < g.T0 || m > g.T1 || !(v(t) > 0 || v(t - 3600000) > 0 || v(t + 3600000) > 0)) { vor = null; continue; }
      const x = this._x(m), y = sp.y(v(t)), c = vor && ((vor[0] + x) / 2).toFixed(1);
      d += vor ? "C" + c + "," + vor[1].toFixed(1) + " " + c + "," + y.toFixed(1) + " " + x.toFixed(1) + "," + y.toFixed(1) : "M" + x.toFixed(1) + "," + y.toFixed(1);
      vor = [x, y];
    }
    return d && '<g data-rolle="vorhersage" pointer-events="none" fill="none" stroke-linecap="round"><path stroke="var(--card-background-color, #fff)" stroke-width="5" stroke-opacity=".6" d="' + d + '"/><path stroke="' + FARBE.vorhersage + '" stroke-width="2.4" stroke-dasharray="7 4" d="' + d + '"/></g>';
  }
  // Die Geraetebaender (eigenes Element, baender.js) haengen direkt darunter auf derselben Zeitachse
  _mitBaendern() { return !!customElements.get(BAENDER) && !(this._elBaender && this._elBaender.leer); }
  _baenderSetzen(g, da) {
    if (!da) { if (this._elBaender) { this._elBaender.remove(); this._elBaender = null; } this._elAbsicht.hidden = false; return; }
    if (!this._elBaender) {
      this._elBaender = document.createElement(BAENDER);
      this._elBaender.addEventListener("energiesteuerung-zeit", (e) => { e.preventDefault(); const t = e.detail && e.detail.t; if (typeof t === "number") this._zeigen(t, true); else this._loesen(); });   // ZEITLINIE_UEBERALL_V1
      this._elAbsicht.before(this._elBaender);
    }
    const b = this._elBaender;
    b.anzeige = this._anzeige;
    b.plan = this._tag ? this._fort.plan : this._plan;
    b.achse = { T0: g.T0, T1: g.T1, jetzt: this._jetzt, links: g.L, rechts: g.R, breite: g.W, schmal: g.schmal, tag: !!this._tag, sperre: this._tag ? this._sperreDa() : "" };
    b.hass = this._hass;
    this._elAbsicht.hidden = this._baenderDa || !!this._tag;   // der Zustand je Geraet steht an seinem Band
  }
  // Zeilen der Liste "Strom": was der Standort misst; Auto, Heizstab, Einspeisung und Netzladen nur, wenn im Fenster etwas fliesst
  _stromEintraege(sicht, g) {
    const da = (n) => sicht.find((r) => r.def.name === n);
    const fliesst = (r) => this._segMess(r).concat(this._segPlan(r)).some((s) => s[1] > g.T0 && s[0] < g.T1 && this._anzeigeWert(r, s[2]) >= KLEIN_KW);
    const immer = ["haus", "geraete", "wp", "pv", "netz"], out = [];
    for (const n of [...VERBRAUCH, "pv", "vorhersage", "einspeisung", "netz", "netzladen"]) {
      const r = da(n);
      if (r && (immer.indexOf(n) >= 0 || (n === "vorhersage" ? !!r.mess && r.mess.some((v) => isFinite(v)) : fliesst(r)))) out.push(n);
    }
    const lp = sicht.filter((r) => r.def.spur === "strom" && lpFarbe(r.def.name) && fliesst(r)).map((r) => r.def.name);   // LADEPUNKTE_V1; SEITE_KOMPAKT_V1: wie das Auto nur, wenn im Fenster etwas fliesst
    const k = out.filter((n) => VERBRAUCH.indexOf(n) >= 0).length;
    out.splice(k, 0, ...lp);
    return out;
  }
  _tagName(t, jetzt) {
    if (this._tag) jetzt = Date.now();   // TAGE_BLAETTERN_V1: "gestern" zaehlt ab heute, nicht ab dem gezeigten Tag
    const d = new Date(t), j = new Date(jetzt), um = (n) => { const x = new Date(jetzt); x.setHours(12); x.setDate(x.getDate() + n); return x.toDateString(); };   // Kalendertage, auch bei Zeitumstellung
    if (d.toDateString() === j.toDateString()) return "heute";
    if (d.toDateString() === um(1)) return "morgen";
    if (d.toDateString() === um(-1)) return "gestern";
    return TAG[d.getDay()] + " " + d.getDate() + "." + (d.getMonth() + 1) + ".";
  }

  // ---- AKKU_HALTEN_ANZEIGE_V1: wann der Akku gesperrt ist ----
  // Feld akku_halten der Plan-Datei, nur in bekannter Form; sonst null (die Seite kennt dann keine Sperre).
  _halten() {
    if (!this._tag && !this._planOk()) return null;
    const h = this._tag ? this._tag.halten : this._plan.akku_halten;
    if (!h || typeof h !== "object" || (!this._tag && h.fassung !== HALTEN_FASSUNG) || typeof h.gemessen !== "string") return null;
    const sch = Number(h.schritt), ab = Number(h.ab);
    if (!(sch > 0) || typeof h.ab !== "number" || !isFinite(ab)) return null;
    return { sch: sch * 1000, ab: ab * 1000, codes: h.gemessen, w: Array.isArray(h.gemessen_w) ? h.gemessen_w : [],
      plan: Array.isArray(h.plan) ? h.plan : [], status: typeof h.status === "string" ? h.status : "" };
  }
  // RUECKBLICK_GANZ_V1: weiss das Protokoll fuer den vergangenen Tag, wann der Akku gesperrt war? "ganz" | "teils" | "nichts" | "unlesbar" (App antwortet nicht) | "" (App kennt die Frage nicht oder das Haus fuehrt kein solches Protokoll, dann sagt es nur "Geregelt")
  _sperreDa() {
    if (this._tag.vorAlt || this._tag.halten === false) return "";
    if (!this._tag.vorDa) return "unlesbar";
    const h = this._halten(), n = h ? h.codes.replace(/\?/g, "").length * h.sch / (Math.min(this._tag.T1, this._jetzt) - this._tag.T0) : 0;
    return n >= 0.95 ? "ganz" : n > 0 ? "teils" : "nichts";
  }
  // Viertel, in denen der Akku h\u00e4lt: [{a, b, g (P|K|H), w (W), plan}] -- gemessen aus den Codes ('?' und '-' nie), Plan aus der Grenze,
  // wo das Protokoll f\u00fcr das Viertel nichts wei\u00df.
  haltViertel() {
    const h = this._halten();
    if (!h) return [];
    const out = [], bekannt = {};
    for (let k = 0; k < h.codes.length; k++) {
      const c = h.codes.charAt(k), t = h.ab + k * h.sch;
      if (c !== "?") bekannt[t] = 1;
      if ("PKH".indexOf(c) < 0) continue;
      const w = Number(h.w[k]);
      out.push({ a: t, b: t + h.sch, g: c, w: isFinite(w) ? w : 0, plan: false });
    }
    for (const p of h.plan) {
      if (!Array.isArray(p) || p.length < 2) continue;
      const t = Number(p[0]) * 1000, w = Number(p[1]);
      if (!isFinite(t) || !isFinite(w) || bekannt[t]) continue;
      out.push({ a: t, b: t + h.sch, g: "P", w: w, plan: true });
    }
    return out;
  }

  // ---- PREIS_FARBE_V1: Preis als Linie auf einem Band, gruen (billig) -> rot (teuer), Rang im gezeigten Fenster (Messung und Plan gemeinsam) ----
  // PREIS_GESCHAETZT_V1: hinter dem letzten Boersenpreis rechnet der Plan mit einer Annahme -- blass und als "geschaetzt" beschriftet.
  _preisAb() { const v = this._planOk() ? Number(this._plan.preis_geschaetzt_ab) : NaN; return isFinite(v) && v > 0 ? v * 1000 : Infinity; }
  // PREIS_ART_V1: Vorhersage, oder mangels Vorhersage die Preise des letzten bekannten Tages; eine aeltere App nennt es nicht
  _preisArt(t) { const w = this._plan.preis_wiederholt; return !Array.isArray(w) ? "gesch\u00e4tzt" : w.some((x) => t >= x[0] * 1000 && t < x[1] * 1000) ? "wie am Vortag" : "Vorhersage"; }
  _preisFarbe(g, text) {
    const sp = g.spuren.preis;
    const r = this._reihen.find((x) => x.def.name === "preis" && x.def.spur === "preis");
    this._preisRang = null;
    if (!sp || !r) return "";
    const seg = [], ge = this._preisAb();   // [a, b, ct, plan]
    for (const q of this._segMess(r)) if (isFinite(q[2])) seg.push([q[0], q[1], q[2], false]);
    if (r.plan && !r.plan.eigen) {   // Plan erst hinter der Messung (keine Doppelung um jetzt)
      const ende = seg.length ? seg[seg.length - 1][1] : -Infinity;
      for (const q of this._segPlan(r)) { const a = Math.max(q[0], ende); if (isFinite(q[2]) && q[1] > a) seg.push([a, q[1], q[2], true]); }
    }
    const im = seg.filter((q) => q[1] > g.T0 && q[0] < g.T1);
    if (!im.length) return "";
    // je Viertel ein Wert: Messung = Mittel der Slots im Viertel, Plan = sein Wert je ueberdecktem Viertel
    // PREIS_WORT_V1: verglichen wird mit dem Tag davor und danach, am Handy wie am Computer -- sonst hiesse derselbe Preis hier "teuer" und dort "mittel"
    const vt = {}, von = this._tag ? g.T0 : Math.max(g.T0, this._jetzt - VOR_SCHMAL_MS), bis = Math.min(g.T1, this._jetzt + NACH_SCHMAL_MS);
    for (const q of im) for (let t = Math.max(q[0], von); t < Math.min(q[1], bis); t = (Math.floor(t / 900000) + 1) * 900000) {
      const k = Math.floor(t / 900000);
      (vt[k] = vt[k] || []).push(q[2]);
    }
    const rang = rangIn(Object.keys(vt).map((k) => vt[k].reduce((a, b) => a + b, 0) / vt[k].length).sort((a, b) => a - b));
    this._preisRang = rang;   // dasselbe Wort wie die Farbe (guenstig / mittel / teuer)
    const hoch = im.reduce((a, q) => q[2] > a[2] ? q : a), tief = im.reduce((a, q) => q[2] < a[2] ? q : a);
    const lo = tief[2], hi = Math.max(lo + 1, hoch[2]);
    const y = (v) => sp.y1 - 3 - (v - lo) / (hi - lo) * (sp.y1 - sp.y0 - 18);   // die Linie fuellt das Band, die Marken nennen Hoch und Tief
    let s = "", lauf = null, linie = "";
    const aus = () => {
      if (!lauf) return;
      const xa = this._x(lauf[0]), xb = this._x(lauf[1]), yv = y(lauf[5]);
      s += '<rect class="pf" data-rang="' + lauf[3].toFixed(3) + '"' + (lauf[4] ? ' data-plan="' + (lauf[6] ? "geschaetzt" : "1") + '"' : "") + ' x="' + xa.toFixed(1) + '" y="' + sp.y0.toFixed(1) +
        '" width="' + (xb - xa + 0.4).toFixed(1) + '" height="' + (sp.y1 - sp.y0).toFixed(1) + '" fill="' + lauf[2] + '" fill-opacity="' + (lauf[6] ? 0.16 : lauf[4] ? 0.32 : 0.55) + '"/>';
      linie += (linie ? "L" : "M") + xa.toFixed(1) + "," + yv.toFixed(1) + "H" + xb.toFixed(1);
      lauf = null;
    };
    for (const q of im) {
      const u = rang(q[2]), f = ampel(u), gs = q[0] >= ge;
      if (lauf && lauf[5] === q[2] && lauf[4] === q[3] && lauf[6] === gs && q[0] - lauf[1] < 1000) lauf[1] = q[1];
      else { aus(); lauf = [q[0], q[1], f, u, q[3], q[2], gs]; }
    }
    aus();
    const voll = [];   // [x von, x bis, y] der gesetzten Marken
    const marke = (q) => { const x = Math.max(g.L + 16, Math.min(g.W - g.R - 16, (this._x(q[0]) + this._x(q[1])) / 2)); voll.push([x - 18, x + 18, y(q[2]) - 4]); text(x, y(q[2]) - 4, zahlText(q[2], 0) + " ct", "tk", "middle", "preis-marke"); };
    marke(hoch);
    if (hoch[2] - tief[2] >= 1) marke(tief);
    if (ge < g.T1) {   // an den Anfang des geschaetzten Teils, sonst daneben; ist kein Platz, sagt es die Zeile darueber
      const xg = Math.max(this._x(ge), this._x(this._jetzt)) + 4, frei = (x, b) => x + b <= g.W - g.R && !voll.some((m) => x < m[1] && x + b > m[0] && Math.abs(m[2] - sp.y0 - 11) < 12), art = this._preisArt(ge);
      for (const [wort, b] of ({ "Vorhersage": [["Vorhersage", 57]], "wie am Vortag": [["wie am Vortag", 71], ["Vortag", 36]] })[art] || [[art, 49]]) {   // [Wort, Breite]; am Handy das kurze
        const x = [xg].concat(voll.map((m) => m[1] + 3)).find((x) => x >= xg && frei(x, b));
        if (x !== undefined) { text(x, sp.y0 + 11, wort, "tk", null, "preis-geschaetzt"); break; }
      }
    }
    return '<g class="preisfarbe" pointer-events="none">' + s + '<path data-reihe="preis"' + (r.haupt ? ' data-haupt="' + esc(r.haupt) + '"' : "") + ' fill="none" stroke="#4a5560" stroke-width="1.6" d="' + linie + '"/></g>';
  }

  _umbrechen(t, max) {
    const w = String(t).split(/\s+/), z = [];
    let a = "";
    for (const x of w) { if (a && (a + " " + x).length > max) { z.push(a); a = x; } else a = a ? a + " " + x : x; }
    if (a) z.push(a);
    return z;
  }

  // GEMEINSAM_TEXT_V1: warum die gemeinsame Rechnung ein Geraet gerade so stellt (Kennung); ohne sie das Uebliche. Den Satz dazu traegt die Absicht (Feld grund)
  _gemeinsamArt(geraet, sonst) {
    const g = this._plan && this._plan.gemeinsam, e = g && g.status === "OK" && g.geraete && g.geraete[geraet];
    return (e && e.weil && typeof e.weil.art === "string" && e.weil.art) || sonst;
  }

  // ---- Absicht je Stellweg (lesend) ----
  _absichtZeichnen(schmal) {
    const k = [];
    const h3 = document.createElement("h3");
    h3.textContent = "Was die App vorhat";
    if (this._planOk()) {
      const s = document.createElement("span");
      s.textContent = "Stand " + zeitText(isoMs(this._plan.um));
      h3.appendChild(s);
    }
    k.push(h3);
    if (!this._planOk()) {
      k.push(this._satz(this._planGrund()));
    } else {
      const liste = (Array.isArray(this._plan.absicht) ? this._plan.absicht : []).filter((a) => a && !/AUS: kein [^\u00b7]* an diesem Standort/.test(a.grund || ""));   // was das Haus nicht hat, steht nicht da
      if (!liste.length) k.push(this._satz(typeof this._plan.absicht_satz === "string" && this._plan.absicht_satz ? this._plan.absicht_satz : "Die App stellt hier gerade nichts."));
      for (const a of liste) {
        if (!a || typeof a !== "object") continue;
        const z = document.createElement("div");
        z.className = "az";
        z.setAttribute("data-stellweg", String(a.stellweg || ""));
        const sp = (kl, t) => { const e = document.createElement("span"); e.className = kl; e.textContent = t; z.appendChild(e); };
        sp("name", a.anzeige || a.stellweg || "?");
        sp("wort", a.wort || "\u2013");
        sp(a.scharf === true ? "scharf" : "nicht", a.scharf === true ? "schaltet" : "zeigt nur");
        const ab = isoMs(a.ab), bis = isoMs(a.bis);
        const zeit = (isFinite(ab) ? "ab " + zeitText(ab) : "") + (isFinite(bis) ? (isFinite(ab) ? " " : "") + "bis " + zeitText(bis) : "");
        sp("zeit klein", zeit);
        sp("grund", String(a.grund || "").replace(/ *\(Baustein [^)]*\)/g, ""));
        k.push(z);
      }
    }
    void schmal;
    this._elAbsicht.replaceChildren(...k);
  }

  // ---- Verlauf einer Reihe (Legende) ----
  _mehrInfo(id) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: id } }));
  }

  // ---- ABLESE_LEISTE_V1: Zeitpunkt waehlen ----
  // Bildschirm-x -> {t} auf der Zeitachse (ausserhalb der Achse: null). Die gebrochene Zeigerlage zaehlt (ZEIT_GLEICH_V1).
  _zeitBei(cx, klemmen) {
    const g = this._geo;
    if (!g || !this._svg || !this._svg.isConnected) return null;
    const box = this._svg.getBoundingClientRect();
    if (!box.width) return null;
    let xs = (cx - box.left) / box.width * g.W;
    if (klemmen) xs = Math.max(g.L, Math.min(g.W - g.R, xs));
    if (xs < g.L || xs > g.W - g.R) return null;
    return { t: g.T0 + (xs - g.L) / (g.W - g.L - g.R) * (g.T1 - g.T0) };
  }
  _taste(e) {
    const g = this._geo;
    if (!g) return;
    if (e.key === "Escape" || e.key === "Home") { if (this._zeigt) { this._loesen(); e.preventDefault(); } else if (this._tag) { this._zuTag(NaN); e.preventDefault(); } return; }
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const basis = this._zeigt ? this._zeigt.t : Date.now();
    const schritt = (e.shiftKey ? 60 : 15) * 60000 * (e.key === "ArrowLeft" ? -1 : 1);
    this._zeigen(Math.max(g.T0, Math.min(g.T1, basis + schritt)), true);
    e.preventDefault();
  }
  _zeigen(t, fest) { if (this._tag) t = Math.min(t, this._tag.T1 - 1); this._zeigt = { t: t, fest: !!fest }; this._ableseZeichnen(); }
  _zeigenJetzt() { if (!this._zeigt) return; this._zeigt = null; this._ableseZeichnen(); }
  _loesen() { this._zeigt = null; this._zieht = null; this._ableseZeichnen(); }

  _wertBei(r, t, nun) {
    if (t <= this._jetzt + 1) {
      if (r.mess) { const i = Math.floor((t - this._T0) / SLOT); if (i >= 0 && i < r.mess.length) return { v: r.mess[i], plan: false }; }
    }
    if (t > this._jetzt && r.live.length) {
      let v = NaN;
      for (const l of r.live) if (l[0] <= t) v = l[1];
      if (isFinite(v) && t <= (nun === undefined ? Date.now() : nun)) return { v: v, plan: false };
    }
    if (r.plan) {
      if (t <= this._jetzt) return { v: NaN, plan: true };   // vor jetzt gilt nur Gemessenes, nie ein alter Plan
      let v = NaN, pk = r.plan.punkte;
      for (let i = 0; i < pk.length && pk[i][0] <= t; i++) v = t < (i + 1 < pk.length ? pk[i + 1][0] : pk[i][0] + VIERTEL) ? pk[i][1] : NaN;   // hinter dem Plan-Ende: nichts
      return { v: v, plan: true };
    }
    return { v: NaN, plan: false };
  }

  // ZEIT_GLEICH_V1: EINE Zeit fuer die Leiste -- der Beginn dessen, woran die Werte haengen: Messung der 5-min-Slot, Live die Minute,
  // Plan das Viertel (nie vor jetzt, damit "Plan" bleibt, was es war). nun = die EINE Jetzt-Grenze der Abfrage.
  _werteZeit(t, nun) {
    if (!ZEIT_GLEICH || !isFinite(t)) return t;
    const j = this._jetzt;
    if (isFinite(this._T0) && t <= j + 1) return this._T0 + Math.max(0, Math.floor((t - this._T0) / SLOT)) * SLOT;
    const ab = Math.floor(j) + 2;
    if (t <= nun) return Math.min(t, Math.max(ab, Math.floor(t / 60000) * 60000));
    return Math.max(Math.floor(nun) + 1, Math.floor(t / VIERTEL) * VIERTEL);
  }

  // NETZ_ANTEIL_V1: wie viel vom Verbrauch aus dem Netz kommt (ohne das, was in den Akku geht) -- ein paar Watt Bezug sollen nicht wie Netzstrom aussehen
  _netzAnteil(verbrauch, netz, laden) {
    if (!(verbrauch >= KLEIN_KW) || !isFinite(netz)) return "";
    const w = Math.max(0, netz - (isFinite(laden) ? laden : 0)), p = w >= KLEIN_KW ? Math.round(Math.min(1, w / verbrauch) * 100) : 0;   // dieselbe Schwelle wie die Liste
    if (p < 1) return netz >= KLEIN_KW ? "" : "ohne Netz";   // laedt das Netz nur den Akku, steht das schon in der Liste
    return (p <= 25 ? "nur " : "") + p + " % aus dem Netz";
  }
  // Was die Zeilen links zur Zeit t sagen: {t, zeit, art (jetzt | gemessen | Plan), strom: [...], akku: [...], waerme: [...]}; je Eintrag
  // [Wort, Zahl mit Einheit oder "", Zusatz oder "", Platz, leer]. FESTE PLAETZE (nach dem Blick 08.12.: nichts huepft): Strom verbrauch, die
  // Teile des Verbrauchs, pv, einspeisung, netz, netzladen, preis; Akku akku, akku_leistung; Waerme puffer, puffer_zustand, warmwasser,
  // warmwasser_zustand, wp, an. Ohne Wert steht der Platz mit "\u2013" (leer true); ein Platz, den der Standort nicht hat, faellt ganz weg.
  // Leistungen unter KLEIN_KW zaehlen als 0. jetzt = true: der juengste gemessene Wert (Live, sonst der letzte Slot), nie der Plan.
  _ablesen(t, nun, jetzt) {
    const kw = (v) => zahlText(v, 1) + " kW";
    const W = (n) => {
      const r = this._reihen.find((x) => x.def.name === n);
      if (!r) return null;
      let w = this._wertBei(r, t, nun);
      if (jetzt && n === "preis" && r.nurPlan) w = this._wertBei(r, Math.max(Date.now(), this._jetzt + 2));   // PREIS_JETZT_V1: ohne eigenen Preis-Sensor steht der Preis von jetzt nur im Plan; der Tarif ist bekannt, keine Vorhersage
      else if (jetzt && (w.plan || !isFinite(w.v))) {   // jetzt: nie der Plan -- der juengste gemessene Wert (Live, sonst der letzte Slot)
        let v = NaN;
        if (r.live.length) v = r.live[r.live.length - 1][1];
        else if (r.mess) for (let i = r.mess.length - 1; i >= Math.max(0, r.mess.length - 4) && !isFinite(v); i--) v = r.mess[i];
        w = { v: v, plan: false };
      }
      return { v: this._anzeigeWert(r, w.v), roh: w.v, plan: w.plan, r: r };
    };
    const hat = (n) => this._reihen.some((x) => x.def.name === n);
    const zk = (n) => { const x = W(n); return x && isFinite(x.v) ? x.v : NaN; };
    const an = (n) => { const x = W(n); return x && isFinite(x.v) ? x.v > 0 : null; };
    const plan = !jetzt && t > nun;
    const out = { t: t, art: jetzt ? "jetzt" : (plan ? "Plan" : "gemessen"), strom: [], akku: [], waerme: [] };
    const leer = (g, wort, platz) => out[g].push([wort, "\u2013", "", platz, true]);
    out.zeit = (jetzt ? "jetzt" : this._tagName(t, isFinite(this._jetzt) ? this._jetzt : nun)) + " " + hm(t);
    if (jetzt) {   // was angezeigt wird, zeigt sein Alter: der juengste Wert (Abruf oder Live) aelter als 15 min -> "Stand hh:mm (n min alt)"
      let neu = isFinite(this._standMs) ? this._standMs : -Infinity;
      for (const r of this._reihen) if (r.live.length) neu = Math.max(neu, r.live[r.live.length - 1][0]);
      const alt = Math.round((nun - neu) / 60000);
      if (isFinite(neu) && alt > 15) { out.zeit = "Stand " + hm(neu); out.alt = alt + " min alt"; }
    }
    // Strom
    const vt = VERBRAUCH.filter(hat);
    const teile = vt.map((n) => zk(n)).filter((v) => isFinite(v));
    const ganz = !hat("haus") || isFinite(zk("haus"));   // ohne den Haushalt ist die Summe der Geraete nicht der Verbrauch
    if (vt.length) {
      const summe = teile.reduce((a, v) => a + v, 0);
      if (ganz && teile.length) out.strom.push(["Verbrauch", kw(summe), hat("haus") && (hat("pv") || hat("akku")) ? this._netzAnteil(summe, zk("netz"), zk("netzladen")) : "", "verbrauch"]); else leer("strom", "Verbrauch", "verbrauch");
    }
    const lp = this._reihen.filter((r) => r.def.spur === "strom" && lpFarbe(r.def.name)).map((r) => r.def.name);
    for (const n of vt.concat(lp, ["pv", "vorhersage", "einspeisung", "netz", "netzladen"].filter(hat))) {
      const v = zk(n), wort = this._name(n).def.titel;
      if (isFinite(v)) out.strom.push([lpFarbe(n) && wort.indexOf("Ladepunkt") ? "Ladepunkt " + wort : wort, kw(v >= KLEIN_KW ? v : 0), "", n]); else leer("strom", wort, n);
    }
    const ct = zk("preis");
    if (hat("preis")) {
      const u = isFinite(ct) && this._preisRang ? this._preisRang(ct) : NaN;
      if (isFinite(ct)) out.strom.push(["Strompreis", zahlText(ct, 0) + " ct", plan && t >= this._preisAb() ? this._preisArt(t) : isFinite(u) ? (u < 1 / 3 ? "g\u00fcnstig" : u > 2 / 3 ? "teuer" : "mittel") : "", "preis"]);
      else leer("strom", "Strompreis", "preis");
    }
    const zustand = (n) => {   // dasselbe Wort wie das Band
      const l = (this._zst && this._zst[n]) || [];
      const tt = jetzt ? this._jetzt - 1 : t, q = l.find((s) => s.a <= tt && tt < s.b);
      return q ? q.k : "";
    };
    const gesperrtBis = () => {   // HALT_UHR_V1: Ende der Sperre auf das Viertel genau, wie im Satz am Akku; kurze Unterbrechungen beenden sie
      const tt = jetzt ? this._jetzt + 1 : t, q = ((this._zst && this._zst.akku) || []).find((s) => s.k === "gesperrt" && s.a <= tt && tt < s.b);
      return q && q.b - tt > 1800000 && q.b < this._geo.T1 ? " bis " + (new Date(q.b).getMinutes() ? hm(q.b) : uhrVoll(q.b) + " Uhr") : "";
    };
    // Akku
    if (hat("akku")) {
      const soc = zk("akku");
      if (isFinite(soc)) out.akku.push(["Akku", zahlText(soc, 0) + " %", "", "akku"]); else leer("akku", "Akku", "akku");
      const p = zk("_hausakku"), hv = this.haltViertel().find((v) => v.a <= t && t < v.b && !(v.w > 0));
      const k = jetzt && isFinite(p) ? this._akkuWort(p, zk("netzladen"), !!hv, soc, zk("pv")) : zustand("akku");
      if (k) {
        const passt = isFinite(p) && Math.abs(p) >= KLEIN_KW && (k === "haus" ? p > 0 : k === "sonne" || k === "netz" || k === "laedt" ? p < 0 : false);
        out.akku.push([k === "gesperrt" ? "gesperrt" + gesperrtBis() : ZUSTAND[k].w[0], passt ? kw(Math.abs(p)) : "", k === "gesperrt" ? (hv && hv.g === "K" ? "nicht ins Auto" : jetzt && this._gemeinsamArt("hausakku", "spaeter_teurer") !== "spaeter_teurer" ? "" : "spart f\u00fcr teurere Stunden") : "", "akku_leistung", false, k]);
      } else leer("akku", "Akku Leistung", "akku_leistung");
    }
    // Waerme
    if (hat("puffer")) {
      const pu = W("puffer");
      if (pu && isFinite(pu.v)) {
        if (pu.r.pzt && this._pVoll > 0) out.waerme.push(["Puffer", zahlText(pu.v, 0) + " %", zahlText(pu.roh, 0) + " kWh", "puffer"]);
        else if (pu.plan && pu.r.plan && pu.r.plan.eigen) out.waerme.push(["Puffer", zahlText(pu.v, 0) + " " + pu.r.plan.einheit, "", "puffer"]);   // gemessen in \u00b0C, geplant in kWh: die Einheit des Plans
        else out.waerme.push(["Puffer", zahlText(pu.v) + (pu.r.einheit ? " " + pu.r.einheit : (pu.r.altIdx === 0 ? " kWh" : "")) + (["", " Mitte", " oben", " unten"][pu.r.altIdx] || ""), "", "puffer"]);   // welcher Fuehler, wie an der Kachel (P6-C1)
      } else leer("waerme", "Puffer", "puffer");
      const k = zustand("puffer");
      if (k) out.waerme.push([ZUSTAND[k].w[0], "", jetzt ? this._anheizen() : "", "puffer_zustand", false, k]);
    }
    for (const r of this._reihen) if (r.def.spur === "extra") {   // Warmwasser und Plan-Reihen, die die Seite nicht kennt
      const x = W(r.def.name);
      if (x && isFinite(x.v)) out.waerme.push([r.def.titel, zahlText(x.v) + (r.einheit ? " " + r.einheit : ""), "", r.def.name]); else leer("waerme", r.def.titel, r.def.name);
      const k = r.def.name === "warmwasser" ? zustand("warmwasser") : "";
      if (k) out.waerme.push([ZUSTAND[k].w[0], "", "", "warmwasser_zustand", false, k]);
    }
    if (hat("wp_laeuft") || hat("wp_frei") || hat("wp")) {
      const lauf = an("wp_laeuft"), frei = an("wp_frei"), wpkw = zk("wp");   // aus nur mit einem Wert (Verdichter, Freigabe oder Leistung)
      if (lauf || (lauf === null && isFinite(wpkw) && wpkw >= KLEIN_KW)) out.waerme.push(["W\u00e4rmepumpe l\u00e4uft", isFinite(wpkw) && wpkw >= KLEIN_KW ? kw(wpkw) : "", "", "wp"]);
      else if (plan && !frei && wpkw >= KLEIN_KW) out.waerme.push(["W\u00e4rmepumpe heizt nach eigener Regelung", kw(wpkw), "", "wp"]);   // WP_STROM_V1: ohne Puffer heizt sie von sich aus, der Plan hebt sie nur an
      else if (frei) out.waerme.push(["W\u00e4rmepumpe darf laufen", "", "", "wp"]);
      else if (lauf === false || frei === false) out.waerme.push(["W\u00e4rmepumpe aus", "", "", "wp"]);
      else if (isFinite(wpkw)) out.waerme.push(["W\u00e4rmepumpe zieht", kw(0), "", "wp"]);   // nur die Leistung ist gemessen: aus ihr benennen, nicht "aus"
      else leer("waerme", "W\u00e4rmepumpe", "wp");
    }
    const ans = [["holz", "Holz brennt"], ["solar", "Solar liefert"], ["hk_haus", "Heizkreis Haus"], ["hk_ng", "Heizkreis Nebengeb\u00e4ude"]].filter((p) => hat(p[0]));
    if (ans.length) {   // ein fehlender Verlauf heisst nie "aus": ohne Wert -> "keine Daten"
      const kurz = (p) => p[0].indexOf("hk_") === 0 ? "Heizkreise" : p[1].split(" ")[0], kurz2 = kurz;
      const nieGemessen = (n) => { const x = this._reihen.find((y) => y.def.name === n); return !!(x && !x.terme && !x.abgeleitet); };   // nur im Plan: das Haus misst es nicht
      const jaw = ans.filter((p) => an(p[0]) === true).map((p) => p[0] === "holz" && plan && this._holzBitte(t) ? "Holz anheizen" : p[1] + (p[0].indexOf("hk_") === 0 ? " an" : ""));
      const nein = [...new Set(ans.filter((p) => an(p[0]) === false).map(kurz))], ohne = [...new Set(ans.filter((p) => an(p[0]) === null && !nieGemessen(p[0])).map(kurz2))];
      const ohneSensor = [...new Set(ans.filter((p) => an(p[0]) === null && nieGemessen(p[0])).map(kurz2))];
      const teil = [];
      if (jaw.length) teil.push(jaw.join(" \u00b7 "));
      else if (nein.length) teil.push("aus: " + nein.join(", "));
      if (ohne.length) teil.push("keine Daten: " + ohne.join(", "));
      if (ohneSensor.length) teil.push("ohne Messwert: " + ohneSensor.join(", "));
      out.waerme.push([teil.join(" \u00b7 "), "", "", "an", !jaw.length && !nein.length]);
    }
    return out;
  }

  // Zeit, Zeilen links und Senkrechte zeichnen (kein Neuzeichnen des Bildes); Inhalt nur neu, wenn sich Zeit, Art, fest oder die Daten aendern.
  _ableseZeichnen() {
    const el = this._elAblese;
    if (!el) return;
    const z = this._zeigt;
    if (!this._geo || !isFinite(this._T0)) {
      el.replaceChildren();
      this._elLinks.replaceChildren();
      this._abl = null; this._ableseSchl = null;
      return;
    }
    const nun = Date.now(), g = this._geo;
    const t = z ? this._werteZeit(z.t, nun) : nun;
    const schl = (z ? Math.floor(t / 60000) + "|" + (z.fest ? 1 : 0) + "|" + (t > nun ? "p" : "m") : "jetzt|" + Math.floor(nun / 60000)) + "|" + (this._datenStand || 0) + "|" + (this._schmal ? 1 : 0) + "|" + (this._tag ? this._tag.T0 : "");
    if (this._elLinie) {
      // HANDY_KLAR_V1: was die Uhrzeit-Marke im Kopf verdecken wuerde (Rueckschau, Vorschau, jetzt), tritt solange zurueck
      const xf = z ? Math.max(g.L + 24, Math.min(g.W - g.R - 24, this._x(z.t))) : NaN, xj = this._x(this._jetzt);
      for (const k of this._elKopf) {
        const n = k.getAttribute("data-rolle"), b = k.textContent.length * 6.6;
        const [a, e] = n === "kopf-jetzt" ? [xj - 37, xj + 37] : n === "kopf-plan" ? [xj + 44, xj + 44 + b] : [xj - 44 - b, xj - 44];
        k.style.display = xf + 27 > a && xf - 27 < e ? "none" : "";
      }
      if (z) {
        const x = this._x(z.t);
        this._elLinie.setAttribute("x1", x.toFixed(1)); this._elLinie.setAttribute("x2", x.toFixed(1)); this._elLinie.style.display = "";
        for (const f of this._elFahnen) {   // Uhrzeit oben an der Ablese-Linie, im Bild gehalten
          f.style.display = "";
          f.setAttribute("transform", "translate(" + xf.toFixed(1) + "," + f.getAttribute("data-y") + ")");
          f.querySelector("text").textContent = hm(this._werteZeit(z.t, nun));
        }
      } else {
        this._elLinie.style.display = "none";
        for (const f of this._elFahnen) f.style.display = "none";
      }
    }
    if (this._elBaender) { this._elBaender.uhr = z ? hm(t) : ""; this._elBaender.zeiger = z ? z.t : null; }   // die Linie steht am Finger, die Uhrzeit ist die des Werts
    if (schl === this._ableseSchl) return;
    this._ableseSchl = schl;
    const a = this._tag && !z ? this._tagesWerte() : this._ablesen(t, nun, !z);
    this._abl = a;
    const schmal = !!this._schmal;
    const stufe = a.art === "Plan" ? SICHER_WORT[this._sicherStufe(t)] : "", art = a.art === "Plan" ? "geplant" : a.art === "jetzt" || a.art === "tag" ? "" : "gemessen";
    const tipp = z && z.fest ? "" : a.art === "tag" ? "ins Bild tippen: eine Uhrzeit" : schmal ? "ins Bild tippen: andere Zeit" : z ? "Klick h\u00e4lt fest" : "Maus ins Bild: andere Zeit";
    el.innerHTML = '<div class="zeit"><div class="z1"><b data-rolle="ablese-zeit">' + esc(a.zeit) + "</b>" + (art ? '<span class="art" data-rolle="ablese-art">' + art + "</span>" : "") +
      (a.alt ? '<span class="art alt" data-rolle="ablese-alt">' + esc(a.alt) + "</span>" : "") + "</div>" +
      (stufe ? '<span class="tipp" data-rolle="ablese-sicher">Strom ' + stufe + "</span>" : tipp ? '<span class="tipp">' + tipp + "</span>" : "") + "</div>" +
      '<button class="los" aria-label="' + (this._tag ? "ganzer Tag" : "zur\u00fcck zu jetzt") + '"' + (z && z.fest ? "" : " hidden") + ">" + (this._tag ? "ganzer Tag" : "zur\u00fcck zu jetzt") + "</button>";
    el.classList.toggle("fest", !!(z && z.fest));
    this._linksZeichnen(a, g, schmal);
  }

  // Links je Zeile: Symbol, Name (Knopf = Verlauf), Wert, Zustand; bei "Strom" die Teile mit ihrer Farbe -- das ist zugleich die Legende
  _linksZeichnen(a, g, schmal) {
    const eng = schmal && g.W < 290;   // kleinste Handys: kuerzere Worte statt abgeschnittener
    const alle = a.strom.concat(a.akku, a.waerme), e = (p) => alle.find((x) => x[3] === p);
    const nameVon = (n, wort) => { const r = this._name(n); return r && r.haupt ? '<button type="button" class="na" data-reihe="' + esc(n) + '" data-haupt="' + esc(r.haupt) + '" title="Verlauf">' + esc(wort) + "</button>" : '<span class="na" data-reihe="' + esc(n) + '">' + esc(wort) + "</span>"; };
    const feld = (x) => '<b class="za" data-wert="' + esc(x[3]) + '">' + esc(x[1]) + "</b>";
    const muster = (k) => { const q = ZUSTAND[k]; return q.muster ? "repeating-linear-gradient(135deg, #5f6b78 0 2px, transparent 2px 4px);border:1px solid #5f6b78" : q.f; };
    const zust = (x, knapp) => x && !x[4] ? '<div class="zu' + (knapp ? " knapp" : "") + '" data-wert="' + esc(x[3]) + '">' + (x[5] ? '<i style="background:' + muster(x[5]) + '"></i>' : "") + "<span>" + esc(x[0]) + (x[1] && !x[4] ? " \u00b7 " + esc(x[1]) : "") + "</span></div>" + (x[2] ? '<div class="grund">' + esc(x[2]) + "</div>" : "") : "";
    const pz = e("puffer_zustand"), heizen = pz && pz[2] ? '<div class="grund heizen" data-rolle="anheizen">' + SYMBOL.flamme + "<span>" + esc(pz[2].split("|")[0]) + '</span><span class="wann">' + esc(pz[2].split("|")[1] || "") + "</span></div>" : "";
    const zeile = (sp, kopf, rest, kl) => '<div class="zl' + (kl || "") + '" style="top:' + Math.round((schmal ? sp.k0 : sp.k0 - 4)) + 'px">' + kopf + rest + "</div>";
    const block = (sp, sym, n, wort, w, neben, z) => zeile(sp, sym, schmal
      ? '<div class="kopfz kz">' + nameVon(n, wort) + (w ? feld(w) : "") + (neben ? '<span class="neben">' + esc(neben) + "</span>" : "") + (z || "") + "</div>"
      : '<div class="kz">' + nameVon(n, wort) + (w ? feld(w) : "") + (neben ? '<span class="neben">' + esc(neben) + "</span>" : "") + "</div>" + (z || ""));
    let h = "";
    const pr = e("preis");
    if (g.spuren.preis && pr) h += block(g.spuren.preis, SYMBOL.preis, "preis", schmal ? "Strompreis" : "Preis", pr, pr[2]);
    if (g.spuren.strom) {
      const vb = e("verbrauch");
      let l = "", offen = true;
      for (const n of g.eintraege) {
        const x = e(n);
        if (!x) continue;
        if (offen && VERBRAUCH.indexOf(n) < 0 && !lpFarbe(n)) { offen = false; l += '<div class="sz qu">' + (g.eintraege.indexOf("pv") >= 0 ? "Sonne und Netz" : "Netz") + '</div>'; }
        const f = n === "vorhersage" ? "repeating-linear-gradient(90deg," + FARBE.vorhersage + " 0 4px,transparent 4px 6px) 0 50%/100% 4px no-repeat" : n === "netzladen" ? "repeating-linear-gradient(135deg," + FARBE.netz + " 0 2px,#fde0d3 2px 5px)" : n === "einspeisung" ? "radial-gradient(" + FARBE.einspeisung + " 35%, #fff 40%) 0 0/4px 4px;border:1px solid " + FARBE.einspeisung : (FARBE[n] || lpFarbe(n));
        const weg = this._istAus(n), tg = !!this._tag, wo = n === "netzladen" && (tg || (schmal && g.W < 350)) ? "in den Akku" : x[0];
        l += '<div class="sz' + (weg ? " weg" : x[4] || x[1] === "0,0 kW" ? " null" : "") + '" data-legende="' + esc(n) + '"><i style="background:' + f + '"></i><span class="wo"><button type="button" class="na" data-reihe="' + esc(n) + '" aria-pressed="' + !weg + '" title="' + (weg ? "einblenden" : "ausblenden") + '">' + esc(wo) + "</button></span>" + '<span class="za" data-wert="' + esc(n) + '">' + esc(x[1]) + "</span></div>";
      }
      h += zeile(g.spuren.strom, SYMBOL.strom, '<div class="kz' + (schmal ? " kopfz" : "") + '"><span class="na">' + (vb ? "Verbrauch" : "Strom") + "</span>" + (vb ? feld(vb) : "") + (schmal && vb && vb[2] ? '<span class="neben" data-rolle="netz-anteil">' + esc(eng ? vb[2].replace("aus dem ", "") : vb[2]) + "</span>" : "") + "</div>" + (schmal ? '<div class="raster' + (this._tag ? " tw" : "") + '">' + l + "</div>" : l));
    }
    const ak = e("akku");
    if (g.spuren.akku && ak) {
      const v = this._name("akku"), soc = a.art === "tag" ? a.soc : parseFloat(ak[1]);
      void v;
      h += block(g.spuren.akku, symAkku(soc), "akku", "Akku", ak, a.art === "jetzt" || a.art === "tag" || (schmal && g.W < 330) ? "" : "um " + hm(a.t), zust(e("akku_leistung")));
    }
    const pu = e("puffer");
    if (g.spuren.puffer && pu) h += block(g.spuren.puffer, SYMBOL.puffer, "puffer", "Puffer", pu, schmal ? "" : pu[2], (pz ? zust([heizen && eng ? "" : heizen && schmal && g.W < 330 ? ZUSTAND[pz[5]].w[1] || pz[0] : pz[0], pz[1]].concat(["", pz[3], pz[4], pz[5]]), heizen) : "") + heizen);
    for (const n of Object.keys(g.spuren)) if (n.indexOf("x_") === 0) {
      const x = e(n.slice(2));
      if (x) h += block(g.spuren[n], n === "x_warmwasser" ? SYMBOL.warmwasser : "", n.slice(2), x[0], x, "", zust(e(n.slice(2) + "_zustand")));
    }
    for (const zl of g.zeilen) {   // Rueckfall ohne baender.js: Name und an/aus je Geraet
      const an = zl.z === "wp" ? a.waerme.find((x) => x[3] === "wp") : null, r = this._reihen.find((x) => x.def.zeile === zl.z);
      let wort = "";
      if (an) wort = an[4] ? "keine Daten" : an[0].replace("W\u00e4rmepumpe ", "");
      else if (r && a.art === "tag") { const m = this._laufMin(r); wort = !isFinite(m) ? "keine Daten" : m < 1 ? "aus" : dauerWort(m); }
      else if (r) { const w = this._wertBei(r, a.art === "jetzt" ? Math.min(a.t, this._jetzt - 1) : a.t); wort = !isFinite(w.v) ? (a.art === "Plan" ? "kein Plan" : r.terme && !r.nurPlan ? "keine Daten" : "ohne Messwert") : w.v > 0 ? (zl.z === "holz" && w.plan && this._holzBitte(a.t) ? "anheizen" : zl.z === "holz" ? "brennt" : zl.z === "solar" ? "liefert" : "an") : "aus"; }
      h += '<div class="zl bz" style="top:' + Math.round(zl.y) + 'px">' + nameVon(r ? r.def.name : zl.z, zl.titel) + '<span class="neben" data-wert="' + esc(zl.z) + '">' + esc(wort) + "</span></div>";
    }
    this._karte.classList.toggle("eng", eng);
    this._elLinks.style.setProperty("--zsb", (g.W - g.R) + "px");
    if (h !== this._linksAlt || !this._elLinks.firstChild) { this._linksAlt = h; this._elLinks.innerHTML = h; }
  }

}

if (!customElements.get("energiesteuerung-zeitstrahl")) {
  customElements.define("energiesteuerung-zeitstrahl", EnergiesteuerungZeitstrahl);
}
